"""La vue de la page « Montée » (AN4-2b, ``docs/decisions/0024``, section AN4-2b) : les
enregistrements et les phrases de ses trois graphiques, depuis l'étage 1, les tranches
d'altitude et la Fenêtre. La page n'en calcule aucun (règle 7 de ``CLAUDE.md``).

- **G1** : la VAM à FC égale au fil des jours, l'étage 3 à la FC de référence et aux
  deux quartiles ; les montées de la Fenêtre, leur VAM mesurée ; les ruptures
  d'appareil.
- **G2** : la VAM selon la FC, l'étage 2 ; la proportionnelle à la FC en repère ; la
  lecture de β − 1 et la couleur de la tendance.
- **G6** : ce qui change avec l'altitude : la droite de λ, les tranches de
  ``altitude.py``, les montées l'effet de la sortie retiré.

Les VAM des enregistrements sont en m/h, sans arrondi ; les bandes, ponctuelles, à 95 %.

Python pur : bibliothèque standard ; ``analyse/inference/`` par des listes.
"""

from __future__ import annotations

import math
import statistics
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date, timedelta
from types import MappingProxyType
from typing import Any, Final

from mountain_perf.analyse.ascent.altitude import AltitudeSteps
from mountain_perf.analyse.ascent.daily import Band, Z, band, daily_level
from mountain_perf.analyse.ascent.parameters import (
    BETA_DELTA,
    MIN_STEP_SORTIES,
    STEP_KM,
)
from mountain_perf.analyse.ascent.selection import (
    AscentClimb,
    AscentMotif,
    AscentSelection,
)
from mountain_perf.analyse.ascent.speed import HabitualSpeed, habitual_speed
from mountain_perf.analyse.ascent.states import AscentState, Unavailable
from mountain_perf.analyse.ascent.structure import Structure
from mountain_perf.analyse.ascent.window_fit import WindowFit, fit_window, g2_band
from mountain_perf.analyse.inference.base import Interval
from mountain_perf.analyse.inference.readings import Reading, reading
from mountain_perf.analyse.window import Window

type Record = Mapping[str, Any]
"""Un enregistrement d'un graphique : nombres, textes, booléens ou ``None``."""

SECONDS_PER_HOUR: Final = 3600
CURVE_STEPS: Final = 40
"""Les pas d'une courbe tracée (G2, la droite de G6) : 41 points."""

NOT_SEPARABLE_TEXT: Final = (
    "Non séparable : dans la sortie, l'effet de la FC ou le déclin selon le D+ se "
    "confond avec les autres effets (facteur d'inflation de la variance au-dessus de "
    "10) ; à lire avec prudence."
)
"""Ce que G1 et G2 disent de l'état « non séparable » de l'étage 1."""

POINTWISE_TEXT: Final = "Bande ponctuelle à 95 %."

MOTIF_LABELS: Mapping[AscentMotif, str] = MappingProxyType(
    {
        AscentMotif.SESSIONS: "plusieurs sessions",
        AscentMotif.REGIME: "régime non retenu",
        AscentMotif.FLAG: "drapeau exclu",
        AscentMotif.NO_SPEED: "vitesse absente",
        AscentMotif.NO_ALTITUDE: "altitude absente",
        AscentMotif.NO_HEART_RATE: "FC indéfinie",
    }
)
"""Le libellé de chaque motif d'exclusion."""

BETA_READINGS: Mapping[Reading, str] = MappingProxyType(
    {
        Reading.ESTABLISHED: "la VAM s'écarte de la proportionnelle à la FC",
        Reading.NO_USEFUL_EFFECT: (
            "la VAM est proportionnelle à la FC, à ± 0,25 près sur β"
        ),
        Reading.UNDECIDED: (
            "les données ne tranchent pas entre une VAM proportionnelle à la FC et une "
            "VAM qui s'en écarte de plus de ± 0,25 sur β"
        ),
    }
)
"""Les trois lectures de la charte (§ 6), dites de β − 1."""

_COLOURS: Mapping[int, str] = MappingProxyType({1: "hausse", -1: "baisse", 0: "neutre"})
_TREND_ENDS: Mapping[int, str] = MappingProxyType(
    {1: " : en hausse.", -1: " : en baisse.", 0: " : pas de tendance lisible."}
)


@dataclass(frozen=True)
class AscentSettings:
    """Les réglages de la page : ``n_days``, le lissage de l'étage 3 (un de
    ``N_DAYS_CHOICES``) ; ``hr_bpm``, la FC de référence affichée (> 0) ; ``band``,
    l'intervalle en bande (vrai) ou en pointillés, que la page seule lit."""

    n_days: int
    hr_bpm: float
    band: bool


@dataclass(frozen=True)
class AscentView:
    """Ce que la page affiche : les enregistrements de chaque graphique et ses phrases,
    dans leur ordre. ``points`` sert à G1 et à G2 ; ``g2_curve`` est vide sans étage 2,
    ``g6_line`` sans λ estimé, ``g6_steps`` sans tranche ; ``g2_colour`` vaut
    ``"hausse"``, ``"baisse"`` ou ``"neutre"``."""

    window: Window
    hr_bpm: float
    hr_low_bpm: float
    hr_high_bpm: float
    counts: str
    g1_days: tuple[Record, ...]
    g1_ruptures: tuple[Record, ...]
    points: tuple[Record, ...]
    g1_sentences: tuple[str, ...]
    g2_curve: tuple[Record, ...]
    g2_colour: str
    g2_sentences: tuple[str, ...]
    g6_line: tuple[Record, ...]
    g6_steps: tuple[Record, ...]
    g6_points: tuple[Record, ...]
    g6_sentences: tuple[str, ...]


def decimal_text(value: float, digits: int) -> str:
    """``value`` à ``digits`` décimales, virgule décimale, « − » pour un négatif ; une
    valeur qui s'arrondit à zéro s'écrit sans signe."""
    rounded = round(value, digits)
    text = f"{abs(rounded):.{digits}f}".replace(".", ",")
    return f"−{text}" if rounded < 0 else text


def percent_text(fraction: float) -> str:
    """``fraction`` en pour cent signé, à une décimale (« +1,1 % », « −4,9 % ») ;
    « 0,0 % » quand elle s'y arrondit."""
    percent = round(100 * fraction, 1)
    sign = "+" if percent > 0 else ""
    return f"{sign}{decimal_text(percent, 1)} %"


def _slope_text(slope: float) -> str:
    """Une pente en log, en pour cent : ``exp(slope) − 1``."""
    return percent_text(math.exp(slope) - 1)


def _slope_interval_text(slope: float, interval: Interval, unit: str) -> str:
    return (
        f"{_slope_text(slope)} {unit} [{_slope_text(interval.low)} ; "
        f"{_slope_text(interval.high)}]"
    )


def counts_text(selection: AscentSelection) -> str:
    """Les montées gardées, et les écartées par motif (les seuls motifs non nuls)."""
    excluded = [
        f"{MOTIF_LABELS[motif]} {selection.excluded[motif]}"
        for motif in AscentMotif
        if selection.excluded.get(motif, 0)
    ]
    return (
        f"Montées gardées : {len(selection.climbs)} ; écartées : "
        f"{', '.join(excluded) or 'aucune'}."
    )


def stage_one_text(unavailable: Unavailable, *, references_missing: bool) -> str:
    """Ce que dit la page quand l'étage 1 manque : les références
    (``references_missing``), un plan non séparable, un compte de sorties trop court
    (sa raison commence par un chiffre), ou un autre refus."""
    reason = unavailable.reason
    if references_missing:
        return f"Pas assez de montées dans l'année écoulée : {reason}"
    if unavailable.state is AscentState.NOT_SEPARABLE:
        return f"Les effets ne se séparent pas dans la sortie : {reason}"
    if reason[:1].isdigit():
        return (
            "Pas assez de sorties à deux montées ou plus pour lire l'effet de la FC : "
            f"{reason}"
        )
    return f"L'effet de la FC ne s'estime pas : {reason}"


def beta_reading(interval: Interval) -> str:
    """La lecture de β sur son intervalle : les trois lectures de la charte sur β − 1,
    au seuil ``BETA_DELTA``."""
    shifted = Interval(interval.low - 1, interval.high - 1)
    return BETA_READINGS[reading([shifted], BETA_DELTA)]


def _speed_mh(log_speed: float) -> float:
    """La VAM en m/h d'un log de VAM en m/s."""
    return math.exp(log_speed) * SECONDS_PER_HOUR


def _band_record(found: Band) -> dict[str, float]:
    return {
        "vam": _speed_mh(found.centre),
        "bas": _speed_mh(found.low),
        "haut": _speed_mh(found.high),
    }


def _grid(low: float, high: float) -> list[float]:
    """``CURVE_STEPS + 1`` valeurs également espacées, bornes comprises."""
    return [low + (high - low) * i / CURVE_STEPS for i in range(CURVE_STEPS + 1)]


def _g1_days(
    structure: Structure, window: Window, settings: AscentSettings, tau: float
) -> tuple[Record, ...]:
    """L'étage 3 chaque jour de la Fenêtre, aux trois FC ; un jour sans valeur n'a pas
    d'enregistrement. ``suite`` : le rang, depuis 0, de sa suite de jours consécutifs
    qui ont une valeur ; ``provisoire`` : après la dernière sortie de l'histoire."""
    refs = structure.references
    hearts = (
        ("ref", settings.hr_bpm),
        ("q25", refs.hr_low_bpm),
        ("q75", refs.hr_high_bpm),
    )
    last_sortie = max(s.day for s in structure.summaries)
    records: list[Record] = []
    run = -1
    previous = False
    for offset in range(window.days):
        day = window.first + timedelta(days=offset)
        found = [
            (name, level)
            for name, heart in hearts
            if (level := daily_level(structure, day, settings.n_days, tau, heart))
            is not None
        ]
        if found and not previous:
            run += 1
        previous = bool(found)
        records.extend(
            {
                "jour": day.isoformat(),
                "fc": name,
                "fc_bpm": level.hr_bpm,
                **_band_record(level.band),
                "provisoire": day > last_sortie,
                "suite": run,
            }
            for name, level in found
        )
    return tuple(records)


def _ruptures(climbs: Sequence[AscentClimb], window: Window) -> tuple[Record, ...]:
    """Les jours de la Fenêtre où l'appareil change : celui d'une montée diffère du
    dernier appareil connu avant elle, lu sur toute la sélection."""
    days: list[date] = []
    known: tuple[str, int] | None = None
    for climb in climbs:
        if climb.device is None:
            continue
        changed = known is not None and climb.device != known
        known = climb.device
        if changed and climb.day in window and climb.day not in days:
            days.append(climb.day)
    return tuple({"jour": day.isoformat()} for day in days)


def _points(
    structure: Structure, climbs: Sequence[AscentClimb], window: Window
) -> tuple[Record, ...]:
    """Les montées de la Fenêtre : leur VAM mesurée, et ``ramenee``, la VAM ramenée au
    D+ et au régime de référence, et à l'altitude de référence quand λ est estimé."""
    refs = structure.references
    _, g, lam, rho = structure.coef
    if structure.altitude is not None:
        lam = 0.0
    return tuple(
        {
            "jour": c.day.isoformat(),
            "sortie": c.activity_ref,
            "vam": _speed_mh(c.log_speed),
            "fc_bpm": c.hr_bpm,
            "dplus_m": round(c.d_plus_km * 1000),
            "altitude_m": round(c.altitude_km * 1000),
            "regime": "intermédiaire" if c.intermediate else "longue",
            "ramenee": _speed_mh(
                c.log_speed
                - g * (c.d_plus_km - refs.d_plus_km)
                - (rho if c.intermediate else 0.0)
                - lam * (c.altitude_km - refs.altitude_km)
            ),
        }
        for c in climbs
        if c.day in window
    )


def _g1_sentences(
    structure: Structure,
    settings: AscentSettings,
    speed: HabitualSpeed,
    *,
    rupture: bool,
) -> tuple[str, ...]:
    refs = structure.references
    points = (
        "Les points : les montées de la Fenêtre, leur VAM mesurée (couleur : la FC, "
        "claire si basse, foncée si haute ; forme : le régime) ; au survol, la VAM "
        "ramenée au D+"
    )
    sentences = [
        f"Au centre, la VAM attendue à {round(settings.hr_bpm)} bpm (la FC de "
        "référence), en montée longue, au D+ et à l'altitude de référence "
        f"({round(refs.d_plus_km * 1000)} m, {round(refs.altitude_km * 1000)} m) ; en "
        f"traits fins, à {round(refs.hr_low_bpm)} et {round(refs.hr_high_bpm)} bpm "
        "(les quartiles de l'année écoulée).",
        f"Lissage sur {settings.n_days} jours ; vitesse habituelle du niveau τ = "
        f"{decimal_text(100 * speed.value, 1)} % par mois ({speed.state.value}).",
        "Bande ponctuelle à 95 % ; après la dernière sortie, la valeur reste gelée, en "
        "pointillé, 28 jours au plus.",
        f"{points}, à l'altitude et au régime de référence."
        if structure.altitude is None
        else f"{points} et au régime de référence (λ : données insuffisantes).",
    ]
    if rupture:
        sentences.append("Trait vertical : un changement d'appareil.")
    if AscentState.NOT_SEPARABLE in structure.states:
        sentences.append(NOT_SEPARABLE_TEXT)
    return tuple(sentences)


def _g2_curve(fit: WindowFit, structure: Structure) -> tuple[Record, ...]:
    """La courbe de l'étage 2 entre les bornes de FC de la Fenêtre, et la VAM
    proportionnelle à la FC, égale à elle à la FC de référence."""
    if fit.hr_bounds_bpm is None:
        return ()
    level = _speed_mh(fit.level)
    return tuple(
        {
            "fc_bpm": heart,
            **_band_record(g2_band(fit, structure, heart)),
            "proportionnelle": level * heart / structure.references.hr_bpm,
        }
        for heart in _grid(*fit.hr_bounds_bpm)
    )


def _g2_colour(fit: WindowFit) -> str:
    if fit.colour is not None or isinstance(fit.trend, Unavailable):
        return "neutre"
    return _COLOURS[fit.trend.direction]


def _trend_text(fit: WindowFit) -> str:
    trend = fit.trend
    if isinstance(trend, Unavailable):
        return f"Pas de tendance : {trend.reason}"
    end = (
        _TREND_ENDS[trend.direction]
        if fit.colour is None
        else f" ; pas de couleur : {fit.colour.value}."
    )
    slope = _slope_interval_text(trend.slope, trend.interval, "par mois")
    return f"Tendance de la Fenêtre : {slope}{end}"


def _g2_sentences(fit: WindowFit, structure: Structure) -> tuple[str, ...]:
    if fit.hr_bounds_bpm is None:
        curve = "Pas de courbe : moins de deux montées dans la Fenêtre."
    else:
        low_bpm, high_bpm = fit.hr_bounds_bpm
        curve = (
            "La courbe : la VAM attendue selon la FC sur la Fenêtre, en montée longue, "
            "au D+ et à l'altitude de référence, entre les centiles 5 et 95 des FC de "
            f"ses montées ({round(low_bpm)} et {round(high_bpm)} bpm) ; en tirets, la "
            "VAM proportionnelle à la FC."
        )
    beta = fit.beta
    half = Z * math.sqrt(beta.variance)
    interval = Interval(beta.value - half, beta.value + half)
    sentences = [
        curve,
        f"Effet de la FC : β = {decimal_text(beta.value, 2)} "
        f"[{decimal_text(interval.low, 2)} ; {decimal_text(interval.high, 2)}] ; "
        f"{beta_reading(interval)}.",
        "β : toute l'histoire."
        if beta.weight is None
        else f"β : {round(100 * beta.weight)} % de la Fenêtre, le reste de l'histoire.",
        _trend_text(fit),
    ]
    if AscentState.DEVICE_RUPTURE in fit.states:
        sentences.append("La Fenêtre est à cheval sur une rupture d'appareil.")
    if AscentState.NOT_SEPARABLE in structure.states:
        sentences.append(NOT_SEPARABLE_TEXT)
    sentences.append(POINTWISE_TEXT)
    return tuple(sentences)


def _g6_line(
    structure: Structure,
    climbs: Sequence[AscentClimb],
    level: float,
    level_variance: float,
) -> tuple[Record, ...]:
    """La droite de λ entre les centiles 5 et 95 des altitudes de toute la sélection ;
    ``()`` quand λ n'est pas estimé."""
    if structure.altitude is not None:
        return ()
    centiles = statistics.quantiles(
        [c.altitude_km * 1000 for c in climbs], n=20, method="inclusive"
    )
    records: list[Record] = []
    for altitude_m in _grid(centiles[0], centiles[18]):
        gap = altitude_m / 1000 - structure.references.altitude_km
        found = band(
            level + structure.coef[2] * gap,
            level_variance + gap * gap * structure.cov[2][2],
        )
        records.append({"altitude_m": altitude_m, **_band_record(found)})
    return tuple(records)


def _g6_steps(steps: AltitudeSteps | Unavailable, level: float) -> tuple[Record, ...]:
    if isinstance(steps, Unavailable):
        return ()
    return tuple(
        {
            "bas_m": step.low_m,
            "haut_m": step.high_m,
            "vam": _speed_mh(level + step.offset),
            "vam_bas": None
            if step.interval is None
            else _speed_mh(level + step.interval.low),
            "vam_haut": None
            if step.interval is None
            else _speed_mh(level + step.interval.high),
            "reference": step.reference,
            "sorties": step.n_sorties,
            "montees": step.n_climbs,
        }
        for step in steps.steps
    )


def _g6_points(
    structure: Structure, climbs: Sequence[AscentClimb], window: Window, level: float
) -> tuple[Record, ...]:
    """Les montées des sorties à deux montées ou plus de la Fenêtre, l'effet de la
    sortie retiré : l'écart de chacune à sa sortie, une fois β, ``g`` et ``rho`` de
    l'étage 1 retirés, posé sur la droite à l'altitude moyenne de la sortie."""
    refs = structure.references
    beta, g, lam, rho = structure.coef
    groups: dict[str, list[AscentClimb]] = {}
    for climb in climbs:
        if climb.day in window:
            groups.setdefault(climb.activity_ref, []).append(climb)
    records: list[Record] = []
    for sortie in groups.values():
        if len(sortie) < 2:
            continue
        residuals = [
            c.log_speed
            - beta * math.log(c.hr_bpm / refs.hr_bpm)
            - g * c.d_plus_km
            - (rho if c.intermediate else 0.0)
            for c in sortie
        ]
        mean = statistics.fmean(residuals)
        altitude = statistics.fmean(c.altitude_km for c in sortie)
        centre = level + lam * (altitude - refs.altitude_km)
        records.extend(
            {
                "jour": c.day.isoformat(),
                "sortie": c.activity_ref,
                "altitude_m": c.altitude_km * 1000,
                "vam": _speed_mh(centre + residual - mean),
            }
            for c, residual in zip(sortie, residuals, strict=True)
        )
    return tuple(records)


def _g6_sentences(
    structure: Structure, steps: AltitudeSteps | Unavailable, *, placed: bool
) -> tuple[str, ...]:
    """``placed`` : la Fenêtre a une sortie, dont le niveau pose les tracés."""
    interval = structure.intervals[2]
    if structure.altitude is None and interval is not None:
        slope = _slope_interval_text(structure.coef[2], interval, "par 1 000 m")
        line = (
            f"La droite : λ = {slope}, lue dans la sortie sur toute l'histoire, à FC, "
            "D+ et régime égaux, entre les centiles 5 et 95 des altitudes des montées."
        )
    else:
        line = "La droite n'est pas tracée : λ, données insuffisantes."
    if isinstance(steps, Unavailable):
        tranches = f"Pas de tranches : {steps.reason}"
    else:
        (reference,) = (step for step in steps.steps if step.reference)
        tranches = (
            f"Les tranches de {round(STEP_KM * 1000)} m : l'écart à la tranche de "
            f"{reference.low_m} à {reference.high_m} m (la référence), lu dans la "
            "sortie sur toute l'histoire ; une tranche n'est tracée que si "
            f"{MIN_STEP_SORTIES} sorties au moins y ont une montée et une autre hors "
            "d'elle ; ses intervalles sont larges sous peu de sorties."
        )
    points = (
        "Les points : les montées des sorties à deux montées ou plus de la Fenêtre, "
        "l'effet de la sortie retiré, au niveau de la Fenêtre."
        if placed
        else "Aucune sortie dans la Fenêtre : la droite et les tranches sont posées au "
        "niveau moyen de toute l'histoire."
    )
    return (line, tranches, points, POINTWISE_TEXT)


def ascent_view(
    selection: AscentSelection,
    structure: Structure,
    steps: AltitudeSteps | Unavailable,
    window: Window,
    last_day: date,
    settings: AscentSettings,
) -> AscentView:
    """La vue de la page sur ``window`` : ``selection`` et ``structure``, sur toute
    l'histoire ; ``steps``, les tranches ; ``last_day``, le dernier jour des données
    (l'ancre de la vitesse habituelle)."""
    climbs = selection.climbs
    refs = structure.references
    speed = habitual_speed(structure.points, settings.n_days, last_day)
    ruptures = _ruptures(climbs, window)
    fit = fit_window(structure, climbs, window)
    if isinstance(fit, Unavailable):
        level = statistics.fmean(s.value for s in structure.summaries)
        level_variance = 0.0
        g2_curve: tuple[Record, ...] = ()
        g2_colour = "neutre"
        g2_sentences: tuple[str, ...] = (f"Pas de courbe : {fit.reason}",)
    else:
        level, level_variance = fit.level, fit.level_variance
        g2_curve = _g2_curve(fit, structure)
        g2_colour = _g2_colour(fit)
        g2_sentences = _g2_sentences(fit, structure)
    return AscentView(
        window=window,
        hr_bpm=settings.hr_bpm,
        hr_low_bpm=refs.hr_low_bpm,
        hr_high_bpm=refs.hr_high_bpm,
        counts=counts_text(selection),
        g1_days=_g1_days(structure, window, settings, speed.value),
        g1_ruptures=ruptures,
        points=_points(structure, climbs, window),
        g1_sentences=_g1_sentences(structure, settings, speed, rupture=bool(ruptures)),
        g2_curve=g2_curve,
        g2_colour=g2_colour,
        g2_sentences=g2_sentences,
        g6_line=_g6_line(structure, climbs, level, level_variance),
        g6_steps=_g6_steps(steps, level),
        g6_points=_g6_points(structure, climbs, window, level),
        g6_sentences=_g6_sentences(
            structure, steps, placed=not isinstance(fit, Unavailable)
        ),
    )
