"""Les tranches d'altitude de G6 (AN4-2b, ``docs/decisions/0024``, section AN4-2b) : ce
qui change avec l'altitude, lu dans la sortie sur toute l'histoire, sans supposer une
droite.

Une tranche ``k`` va de ``k·STEP_KM`` (compris) à ``(k + 1)·STEP_KM``. Elle passe quand
``MIN_STEP_SORTIES`` sorties au moins y ont une montée et une autre hors d'elle ; la
règle se répète sur les tranches retenues. L'ajustement est celui de l'étage 1 dans la
sortie (``structure.py``), où les indicatrices des tranches, sauf la référence,
remplacent la colonne de l'altitude.

Python pur : les matrices passent à ``analyse/inference/`` en listes.
"""

from __future__ import annotations

import math
import statistics
from collections import Counter
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from types import MappingProxyType

from mountain_perf.analyse.ascent.parameters import MIN_STEP_SORTIES, STEP_KM
from mountain_perf.analyse.ascent.selection import AscentClimb
from mountain_perf.analyse.ascent.states import AscentState, Unavailable
from mountain_perf.analyse.ascent.structure import CARRIED, LEVEL, Structure
from mountain_perf.analyse.inference.base import InferenceError, Interval
from mountain_perf.analyse.inference.clusters import cr2_interval
from mountain_perf.analyse.inference.linear import ols


@dataclass(frozen=True)
class AltitudeStep:
    """Une tranche retenue, de ``low_m`` (compris) à ``high_m``, en mètres :
    ``n_climbs``, ses montées dans l'ajustement ; ``n_sorties``, les sorties qui la
    portent au dernier tour de la règle ; ``offset``, son écart à la référence (en
    ``ln(VAM)``), son intervalle à 95 % (CR2 par sortie) et ses degrés de
    Bell-McCaffrey. La référence a ``offset = 0.0``, sans intervalle ni degrés."""

    low_m: int
    high_m: int
    reference: bool
    n_climbs: int
    n_sorties: int
    offset: float
    interval: Interval | None
    df: float | None


@dataclass(frozen=True)
class AltitudeSteps:
    """Les tranches retenues, par ``low_m`` croissant, et les effectifs de leur
    ajustement."""

    steps: tuple[AltitudeStep, ...]
    n_sorties: int
    n_climbs: int


def step_of(altitude_km: float) -> int:
    """La tranche ``k`` de l'altitude : ``k·STEP_KM ≤ altitude_km <
    (k + 1)·STEP_KM``."""
    return math.floor(altitude_km / STEP_KM)


def passing_steps(
    sorties: Sequence[Sequence[float]],
) -> tuple[tuple[int, ...], Mapping[int, int]]:
    """Les tranches retenues, croissantes, et le nombre de sorties qui portent chacune.

    ``sorties`` : les altitudes (km) des montées de chaque sortie. À chaque tour, les
    montées hors des tranches courantes sortent, puis les sorties à moins de deux
    montées ; une tranche reste quand ``MIN_STEP_SORTIES`` sorties au moins y ont une
    montée et une autre hors d'elle ; on répète tant que l'ensemble change. Les comptes
    sont ceux du dernier tour."""
    ranks = [[step_of(altitude) for altitude in sortie] for sortie in sorties]
    current = {k for sortie in ranks for k in sortie}
    while True:
        kept = [[k for k in sortie if k in current] for sortie in ranks]
        carried = Counter(
            k
            for sortie in kept
            if len(sortie) >= 2
            for k in set(sortie)
            if any(other != k for other in sortie)
        )
        passing = {k for k in current if carried[k] >= MIN_STEP_SORTIES}
        if passing == current:
            steps = tuple(sorted(passing))
            return steps, MappingProxyType({k: carried[k] for k in steps})
        current = passing


def _multi_sorties(climbs: Sequence[AscentClimb]) -> list[list[AscentClimb]]:
    """Les sorties à deux montées ou plus, triées par ``(day, activity_ref)``."""
    groups: dict[str, list[AscentClimb]] = {}
    for climb in climbs:
        groups.setdefault(climb.activity_ref, []).append(climb)
    multi = [group for group in groups.values() if len(group) >= 2]
    return sorted(multi, key=lambda g: (g[0].day, g[0].activity_ref))


def _reference_step(
    altitude_km: float, steps: Sequence[int], counts: Mapping[int, int]
) -> int:
    """La tranche de l'altitude de référence si elle est retenue ; sinon celle qui a le
    plus de montées, la plus basse à égalité."""
    wanted = step_of(altitude_km)
    if wanted in steps:
        return wanted
    return min(steps, key=lambda k: (-counts[k], k))


def _centered(
    sorties: Sequence[Sequence[AscentClimb]], hr_ref_bpm: float, others: Sequence[int]
) -> tuple[list[list[float]], list[float], list[int]]:
    """Les colonnes ``[x, D, I]`` puis une indicatrice par tranche de ``others``, et la
    réponse, centrées par sortie ; l'étiquette (le rang) de la sortie de chaque
    ligne."""
    rows: list[list[float]] = []
    response: list[float] = []
    labels: list[int] = []
    for rank, sortie in enumerate(sorties):
        columns = [
            [
                math.log(climb.hr_bpm / hr_ref_bpm),
                climb.d_plus_km,
                1.0 if climb.intermediate else 0.0,
                *(1.0 if step_of(climb.altitude_km) == k else 0.0 for k in others),
            ]
            for climb in sortie
        ]
        means = [statistics.fmean(values) for values in zip(*columns, strict=True)]
        y_bar = statistics.fmean(climb.log_speed for climb in sortie)
        for climb, column in zip(sortie, columns, strict=True):
            rows.append([v - mean for v, mean in zip(column, means, strict=True)])
            response.append(climb.log_speed - y_bar)
            labels.append(rank)
    return rows, response, labels


def altitude_steps(
    climbs: Sequence[AscentClimb], structure: Structure
) -> AltitudeSteps | Unavailable:
    """Les tranches d'altitude de ``climbs`` (toute l'histoire), aux références de
    ``structure``. ``INSUFFICIENT`` quand aucune tranche ne passe, ou quand
    l'intervalle se refuse (moins de dix sorties, un levier de 1) ; ``NOT_SEPARABLE``
    pour un plan que les moindres carrés refusent."""
    multi = _multi_sorties(climbs)
    steps, carried = passing_steps([[c.altitude_km for c in s] for s in multi])
    if not steps:
        return Unavailable(
            AscentState.INSUFFICIENT,
            f"Aucune tranche de {round(STEP_KM * 1000)} m portée par "
            f"{MIN_STEP_SORTIES} sorties ou plus (une montée dedans, une autre hors "
            "d'elle).",
        )
    inside = [[c for c in s if step_of(c.altitude_km) in steps] for s in multi]
    sorties = [s for s in inside if len(s) >= 2]
    counts = Counter(step_of(c.altitude_km) for s in sorties for c in s)
    reference = _reference_step(structure.references.altitude_km, steps, counts)
    others = [k for k in steps if k != reference]
    rows, response, labels = _centered(sorties, structure.references.hr_bpm, others)
    kept = [
        p
        for p in range(len(rows[0]))
        if len({labels[i] for i, row in enumerate(rows) if abs(row[p]) > CARRIED}) >= 2
    ]
    design = [[row[p] for p in kept] for row in rows]
    try:
        coef = [float(c) for c in ols(design, response).coef.tolist()]
    except InferenceError as error:
        return Unavailable(
            AscentState.NOT_SEPARABLE, f"Le plan des tranches : {error}."
        )
    first = len(kept) - len(others)  # les indicatrices ne sortent jamais du plan
    fitted: dict[int, tuple[float, Interval, float]] = {}
    try:
        for p, k in enumerate(others, start=first):
            interval, df = cr2_interval(design, response, labels, p, LEVEL)
            fitted[k] = (coef[p], interval, float(df))
    except InferenceError as error:
        return Unavailable(AscentState.INSUFFICIENT, f"Les tranches : {error}.")
    return AltitudeSteps(
        steps=tuple(
            AltitudeStep(
                low_m=round(k * STEP_KM * 1000),
                high_m=round((k + 1) * STEP_KM * 1000),
                reference=k == reference,
                n_climbs=counts[k],
                n_sorties=carried[k],
                offset=fitted[k][0] if k in fitted else 0.0,
                interval=fitted[k][1] if k in fitted else None,
                df=fitted[k][2] if k in fitted else None,
            )
            for k in steps
        ),
        n_sorties=len(sorties),
        n_climbs=len(rows),
    )
