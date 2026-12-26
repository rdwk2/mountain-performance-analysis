"""Les tranches d'altitude de G6 (``mountain_perf.analyse.ascent.altitude``, AN4-2b) :
A1 à A7 du brief. Les cas de la règle sont faits à la main ; les valeurs du monde F
viennent de la seconde implémentation de la conception (§ 5.4 et § 9.1 du brief), à ses
tolérances. Valeurs inventées (règle 1). Sautés sans numpy ou scipy (extra
``analyse``)."""

from __future__ import annotations

import dataclasses
from collections.abc import Mapping, Sequence
from datetime import date

import pytest

pytest.importorskip("numpy")
pytest.importorskip("scipy")

from fixtures.ascent_world import WORLD_F_LAST_DAY, ascent_climb, world_f_tables
from fixtures.q2_world import at, q2_activity, q2_tables
from mountain_perf.analyse.ascent.altitude import (
    AltitudeStep,
    AltitudeSteps,
    altitude_steps,
    passing_steps,
    step_of,
)
from mountain_perf.analyse.ascent.references import References, references
from mountain_perf.analyse.ascent.selection import AscentClimb, select_climbs
from mountain_perf.analyse.ascent.states import AscentState, Unavailable
from mountain_perf.analyse.ascent.structure import Structure, fit_structure

S1, S2, S3 = (1200, 1700), (1300, 1800), (1400, 1600)


@pytest.fixture(scope="module")
def world_f() -> tuple[tuple[AscentClimb, ...], Structure]:
    climbs = select_climbs(world_f_tables()).climbs
    refs = references(climbs, WORLD_F_LAST_DAY)
    assert isinstance(refs, References)
    structure = fit_structure(climbs, refs)
    assert isinstance(structure, Structure)
    return climbs, structure


def _at_altitude(structure: Structure, altitude_km: float) -> Structure:
    """``structure``, son altitude de référence remplacée."""
    refs = dataclasses.replace(structure.references, altitude_km=altitude_km)
    return dataclasses.replace(structure, references=refs)


def _steps(climbs: Sequence[AscentClimb], structure: Structure) -> AltitudeSteps:
    found = altitude_steps(climbs, structure)
    assert isinstance(found, AltitudeSteps)
    return found


def _check(
    step: AltitudeStep, offset: float, low: float, high: float, df: float
) -> None:
    assert not step.reference
    assert step.interval is not None
    assert step.offset == pytest.approx(offset, rel=1e-6)
    assert step.interval.low == pytest.approx(low, rel=1e-6)
    assert step.interval.high == pytest.approx(high, rel=1e-6)
    assert step.df == pytest.approx(df, abs=1e-6)


@pytest.mark.parametrize(
    ("sorties", "steps", "counts"),
    [
        (
            [S1, S2, S3, (1700, 2600), (2100, 2700), (2200, 1900), (2300, 1600)],
            (2, 3),
            {2: 3, 3: 3},
        ),
        ([S1, S2, S3, (2200,)], (2, 3), {2: 3, 3: 3}),
        ([S1, S1], (), {}),
        ([S1, S2, S3, (1100, 1450)], (2, 3), {2: 3, 3: 3}),
    ],
    ids=["C-T1", "C-T2", "C-T3", "C-T4"],
)
def test_a1_the_rule_of_the_steps(
    sorties: Sequence[Sequence[int]], steps: tuple[int, ...], counts: Mapping[int, int]
) -> None:
    found, carried = passing_steps([[m / 1000 for m in s] for s in sorties])
    assert found == steps
    assert dict(carried) == counts


@pytest.mark.parametrize(
    ("altitude_km", "step"),
    [(1.4999, 2), (1.5, 3), (0.0, 0), (2.0, 4), (1.7499, 3)],
)
def test_a2_the_step_of_an_altitude(altitude_km: float, step: int) -> None:
    found = step_of(altitude_km)
    assert found == step
    assert type(found) is int


def test_a3_the_steps_of_the_world_f(
    world_f: tuple[tuple[AscentClimb, ...], Structure],
) -> None:
    found = _steps(*world_f)
    assert (found.n_sorties, found.n_climbs) == (14, 36)
    assert [(s.low_m, s.high_m, s.reference) for s in found.steps] == [
        (1000, 1500, False),
        (1500, 2000, True),
        (2000, 2500, False),
    ]
    assert [(s.n_climbs, s.n_sorties) for s in found.steps] == [
        (8, 8),
        (14, 13),
        (14, 12),
    ]
    low, reference, high = found.steps
    _check(low, -0.0219702193, -0.0473716094, 0.0034311708, 5.4437539443)
    assert reference.offset == 0.0
    _check(high, -0.0159745924, -0.0481087949, 0.0161596101, 8.5360562974)


def test_a4_the_fallback_reference_is_the_lowest_of_the_fullest(
    world_f: tuple[tuple[AscentClimb, ...], Structure],
) -> None:
    """À 2 700 m, la tranche de l'altitude de référence n'est pas retenue : la
    référence est la plus fournie, la plus basse à égalité (14 montées chacune)."""
    climbs, structure = world_f
    found = _steps(climbs, _at_altitude(structure, 2.7))
    assert [s.low_m for s in found.steps if s.reference] == [1500]


def test_a4_bis_the_reference_follows_the_altitude_of_reference(
    world_f: tuple[tuple[AscentClimb, ...], Structure],
) -> None:
    climbs, structure = world_f
    found = _steps(climbs, _at_altitude(structure, 2.2))
    low, middle, reference = found.steps
    assert (reference.low_m, reference.reference) == (2000, True)
    _check(middle, 0.0159745924, -0.0161596101, 0.0481087949, 8.5360562974)
    _check(low, -0.0059956269, -0.0526200767, 0.0406288229, 3.8198238038)


def test_a5_no_step_passes(
    world_f: tuple[tuple[AscentClimb, ...], Structure],
) -> None:
    days = (date(2001, 1, 6), date(2001, 1, 13))
    tables = q2_tables(
        [q2_activity(f"d{j}", at(day, 9)) for j, day in enumerate(days)],
        [
            ascent_climb(f"d{j}", day, rank, altitude_m=altitude)
            for j, day in enumerate(days)
            for rank, altitude in enumerate((1200.0, 1700.0))
        ],
    )
    assert altitude_steps(select_climbs(tables).climbs, world_f[1]) == Unavailable(
        AscentState.INSUFFICIENT,
        "Aucune tranche de 500 m portée par 3 sorties ou plus (une montée dedans, une "
        "autre hors d'elle).",
    )


def test_a6_under_ten_sorties_the_interval_refuses(
    world_f: tuple[tuple[AscentClimb, ...], Structure],
) -> None:
    climbs, structure = world_f
    some = [c for c in climbs if c.activity_ref <= "f11"]
    steps, _ = passing_steps(
        [
            [c.altitude_km for c in some if c.activity_ref == ref]
            for ref in {c.activity_ref for c in some}
        ]
    )
    assert len(steps) == 3
    found = altitude_steps(some, structure)
    assert isinstance(found, Unavailable)
    assert found.state is AscentState.INSUFFICIENT
    assert found.reason.startswith("Les tranches : ")


@pytest.mark.parametrize("altitude_km", [1.9, 2.2, 2.7])
def test_a7_the_steps_are_the_passing_ones_in_order(
    world_f: tuple[tuple[AscentClimb, ...], Structure], altitude_km: float
) -> None:
    climbs, structure = world_f
    found = _steps(climbs, _at_altitude(structure, altitude_km))
    lows = [s.low_m for s in found.steps]
    assert lows == [1000, 1500, 2000]
    assert all(s.high_m - s.low_m == 500 for s in found.steps)
    (reference,) = [s for s in found.steps if s.reference]
    assert (reference.interval, reference.df) == (None, None)
    for step in found.steps:
        if not step.reference:
            assert step.interval is not None
            assert step.df is not None
