"""La vue de la page « Montée » (``mountain_perf.analyse.ascent.view``, AN4-2b) : V1 à
V17 du brief. Les valeurs du monde F viennent de la seconde implémentation de la
conception (§ 6.6 et § 9.1), à ses tolérances ; les phrases sont celles du brief.
Valeurs inventées (règle 1). Sautés sans numpy ou scipy (extra ``analyse``)."""

from __future__ import annotations

import dataclasses
import math
import statistics
from collections.abc import Mapping, Sequence
from datetime import date, timedelta
from typing import Any, NamedTuple

import pytest

pytest.importorskip("numpy")
pytest.importorskip("scipy")

from fixtures.ascent_world import (
    WORLD_F_LAST_DAY,
    ascent_climb,
    exact_world,
    spread_offsets,
    world_f_tables,
)
from fixtures.q2_world import at, q2_activity, q2_tables
from mountain_perf.analyse.ascent.altitude import AltitudeSteps, altitude_steps
from mountain_perf.analyse.ascent.parameters import ASCENT_REGIMES
from mountain_perf.analyse.ascent.references import References, references
from mountain_perf.analyse.ascent.selection import (
    AscentMotif,
    AscentSelection,
    select_climbs,
)
from mountain_perf.analyse.ascent.speed import HabitualSpeed
from mountain_perf.analyse.ascent.states import AscentState, Unavailable
from mountain_perf.analyse.ascent.structure import Structure, fit_structure
from mountain_perf.analyse.ascent.view import (
    NOT_SEPARABLE_TEXT,
    AscentSettings,
    AscentView,
    ascent_view,
    beta_reading,
    counts_text,
    decimal_text,
    percent_text,
    stage_one_text,
)
from mountain_perf.analyse.ascent.window_fit import Trend, WindowFit, fit_window
from mountain_perf.analyse.inference.base import Interval
from mountain_perf.analyse.tables import Tables
from mountain_perf.analyse.window import Window
from mountain_perf.schemas.processed import ClimbRegime

VIEW = "mountain_perf.analyse.ascent.view"
WINDOW = Window(date(2001, 3, 25), WORLD_F_LAST_DAY)
SETTINGS = AscentSettings(56, 145.0, True)
POINTWISE = "Bande ponctuelle à 95 %."


class World(NamedTuple):
    """Un monde passé par l'étage 1 et les tranches."""

    selection: AscentSelection
    structure: Structure
    steps: AltitudeSteps | Unavailable
    last_day: date


def _world(
    tables: Tables,
    last_day: date,
    regimes: Sequence[ClimbRegime] = ASCENT_REGIMES,
) -> World:
    selection = select_climbs(tables, regimes)
    refs = references(selection.climbs, last_day)
    assert isinstance(refs, References)
    structure = fit_structure(selection.climbs, refs)
    assert isinstance(structure, Structure)
    steps = altitude_steps(selection.climbs, structure)
    return World(selection, structure, steps, last_day)


@pytest.fixture(scope="module")
def world_f() -> World:
    return _world(world_f_tables(), WORLD_F_LAST_DAY)


def _view(
    world: World, window: Window = WINDOW, settings: AscentSettings = SETTINGS
) -> AscentView:
    return ascent_view(*world[:3], window, world.last_day, settings)


def _day(view: AscentView, day: str) -> dict[str, Mapping[str, Any]]:
    return {r["fc"]: r for r in view.g1_days if r["jour"] == day}


def _close(record: Mapping[str, Any], names: Sequence[str], *values: float) -> None:
    assert [record[name] for name in names] == pytest.approx(list(values), rel=1e-6)


BAND = ("vam", "bas", "haut")


def _fit(world: World, window: Window = WINDOW) -> WindowFit:
    fit = fit_window(world.structure, world.selection.climbs, window)
    assert isinstance(fit, WindowFit)
    return fit


def _with_fit(
    world: World, monkeypatch: pytest.MonkeyPatch, **changes: Any
) -> AscentView:
    """La vue du monde, l'étage 2 remplacé par une copie changée par ``changes``."""
    fit = dataclasses.replace(_fit(world), **changes)
    monkeypatch.setattr(f"{VIEW}.fit_window", lambda *_: fit)
    return _view(world)


def _trend(world: World, direction: int) -> Trend:
    trend = _fit(world).trend
    assert isinstance(trend, Trend)
    return dataclasses.replace(trend, direction=direction)


# V1, V2, V10 : les textes.


@pytest.mark.parametrize(
    ("fraction", "text"),
    [
        (0.010688, "+1,1 %"),
        (-0.049159, "−4,9 %"),
        (0.0004, "0,0 %"),
        (-0.0004, "0,0 %"),
    ],
)
def test_v1_percent_text(fraction: float, text: str) -> None:
    assert percent_text(fraction) == text


@pytest.mark.parametrize(
    ("value", "digits", "text"),
    [
        (1.113004, 2, "1,11"),
        (0.730003, 2, "0,73"),
        (-0.5, 1, "−0,5"),
        (100 * 0.03, 1, "3,0"),
        (-0.004, 2, "0,00"),
    ],
)
def test_v1_decimal_text(value: float, digits: int, text: str) -> None:
    assert decimal_text(value, digits) == text


def test_v2_counts_text(world_f: World) -> None:
    assert counts_text(world_f.selection) == "Montées gardées : 44 ; écartées : aucune."
    excluded = dict.fromkeys(AscentMotif, 0)
    excluded[AscentMotif.NO_HEART_RATE] = 2
    excluded[AscentMotif.NO_SPEED] = 1
    some = AscentSelection(world_f.selection.climbs[:10], excluded)
    assert counts_text(some) == (
        "Montées gardées : 10 ; écartées : vitesse absente 1, FC indéfinie 2."
    )


@pytest.mark.parametrize(
    ("state", "reason", "missing", "start"),
    [
        (
            AscentState.INSUFFICIENT,
            "1 montée(s) dans l'année écoulée, 2 au moins.",
            True,
            "Pas assez de montées dans l'année écoulée : ",
        ),
        (
            AscentState.NOT_SEPARABLE,
            "Le plan dans la sortie : rang incomplet.",
            False,
            "Les effets ne se séparent pas dans la sortie : ",
        ),
        (
            AscentState.INSUFFICIENT,
            "9 sorties à deux montées ou plus, 10 au moins.",
            False,
            "Pas assez de sorties à deux montées ou plus pour lire l'effet de la FC : ",
        ),
        (
            AscentState.INSUFFICIENT,
            "β non estimé : sa colonne varie dans 1 sortie(s) à deux montées ou plus, "
            "2 au moins.",
            False,
            "L'effet de la FC ne s'estime pas : ",
        ),
    ],
)
def test_v2_stage_one_text(
    state: AscentState, reason: str, missing: bool, start: str
) -> None:
    text = stage_one_text(Unavailable(state, reason), references_missing=missing)
    assert text == start + reason


@pytest.mark.parametrize(
    ("interval", "text"),
    [
        (Interval(1.30, 1.60), "la VAM s'écarte de la proportionnelle à la FC"),
        (
            Interval(0.80, 1.20),
            "la VAM est proportionnelle à la FC, à ± 0,25 près sur β",
        ),
        (
            Interval(0.73, 1.50),
            "les données ne tranchent pas entre une VAM proportionnelle à la FC et une "
            "VAM qui s'en écarte de plus de ± 0,25 sur β",
        ),
    ],
)
def test_v10_beta_reading(interval: Interval, text: str) -> None:
    assert beta_reading(interval) == text


# V3 : G2.


def test_v3_g2_of_the_world_f(world_f: World) -> None:
    view = _view(world_f)
    names = ("fc_bpm", *BAND, "proportionnelle")
    assert len(view.g2_curve) == 41
    _close(
        view.g2_curve[0],
        names,
        *(138.0, 493.021476, 475.038941, 511.684738, 495.785888),
    )
    _close(
        view.g2_curve[20],
        names,
        *(146.4, 526.535580, 509.865987, 543.750170, 525.964160),
    )
    _close(
        view.g2_curve[40],
        names,
        *(154.8, 560.267803, 537.973278, 583.486250, 556.142431),
    )
    fit = _fit(world_f)
    assert math.exp(fit.level) * 3600 == pytest.approx(520.934448, rel=1e-6)
    assert fit.beta.value == pytest.approx(1.113003538, rel=1e-6)
    assert fit.beta.weight == pytest.approx(0.2610753, rel=1e-6)
    assert view.g2_colour == "neutre"
    assert view.g2_sentences == (
        "La courbe : la VAM attendue selon la FC sur la Fenêtre, en montée longue, au "
        "D+ et à l'altitude de référence, entre les centiles 5 et 95 des FC de ses "
        "montées (138 et 155 bpm) ; en tirets, la VAM proportionnelle à la FC.",
        "Effet de la FC : β = 1,11 [0,73 ; 1,50] ; les données ne tranchent pas entre "
        "une VAM proportionnelle à la FC et une VAM qui s'en écarte de plus de ± 0,25 "
        "sur β.",
        "β : 26 % de la Fenêtre, le reste de l'histoire.",
        "Tendance de la Fenêtre : +1,1 % par mois [−4,9 % ; +7,4 %] : pas de tendance "
        "lisible.",
        POINTWISE,
    )


# V4, V13, V14, V15, V17 : G1.


def test_v4_the_days_of_g1(world_f: World) -> None:
    view = _view(world_f)
    assert len(view.g1_days) == 56 * 3
    last = _day(view, "2001-05-19")
    assert list(last) == ["ref", "q25", "q75"]
    assert [r["fc_bpm"] for r in last.values()] == [145.0, 140.0, 150.0]
    _close(last["ref"], BAND, 523.084584, 498.322087, 549.077572)
    _close(last["q25"], BAND, 503.269227, 477.884147, 530.002757)
    _close(last["q75"], BAND, 542.968741, 517.057820, 570.178117)
    other = _day(view, "2001-04-21")
    _close(other["ref"], BAND, 520.159472, 495.716263, 545.807948)
    _close(other["q25"], BAND, 500.454923, 475.353268, 526.882105)
    _close(other["q75"], BAND, 539.932436, 514.375670, 566.758990)
    assert view.g1_ruptures == ({"jour": "2001-03-31"},)
    assert view.g1_sentences == (
        "Au centre, la VAM attendue à 145 bpm (la FC de référence), en montée longue, "
        "au D+ et à l'altitude de référence (665 m, 1900 m) ; en traits fins, à 140 et "
        "150 bpm (les quartiles de l'année écoulée).",
        "Lissage sur 56 jours ; vitesse habituelle du niveau τ = 3,0 % par mois (par "
        "défaut).",
        "Bande ponctuelle à 95 % ; après la dernière sortie, la valeur reste gelée, en "
        "pointillé, 28 jours au plus.",
        "Les points : les montées de la Fenêtre, leur VAM mesurée (couleur : la FC, "
        "claire si basse, foncée si haute ; forme : le régime) ; au survol, la VAM "
        "ramenée au D+, à l'altitude et au régime de référence.",
        "Trait vertical : un changement d'appareil.",
    )


def test_v4_no_record_before_the_first_sortie(world_f: World) -> None:
    view = _view(world_f, Window(date(2000, 12, 20), WORLD_F_LAST_DAY))
    assert len(view.g1_days) == 402
    assert view.g1_days[0]["jour"] == "2001-01-06"
    assert {r["suite"] for r in view.g1_days} == {0}


@pytest.mark.parametrize(
    ("products", "ruptures"),
    [((1, None, 1), ()), ((1, None, 2), ({"jour": "2001-04-15"},))],
)
def test_v4_a_climb_without_device_is_no_rupture(
    world_f: World,
    products: tuple[int | None, ...],
    ruptures: tuple[Mapping[str, str], ...],
) -> None:
    days = (date(2001, 4, 1), date(2001, 4, 8), date(2001, 4, 15))
    tables = q2_tables(
        [q2_activity(f"r{j}", at(day, 9)) for j, day in enumerate(days)],
        [
            ascent_climb(f"r{j}", day, 0, product=product)
            for j, (day, product) in enumerate(zip(days, products, strict=True))
        ],
    )
    view = _view(world_f._replace(selection=select_climbs(tables)))
    assert view.g1_ruptures == ruptures
    said = "Trait vertical : un changement d'appareil." in view.g1_sentences
    assert said is bool(ruptures)


def test_v13_the_frozen_end_is_provisional(world_f: World) -> None:
    view = _view(world_f, Window(date(2001, 5, 10), date(2001, 6, 20)))
    assert len(view.g1_days) == 114
    assert {r["jour"] for r in view.g1_days if not r["provisoire"]} == {
        f"2001-05-{d}" for d in range(10, 20)
    }
    late = sorted({r["jour"] for r in view.g1_days if r["provisoire"]})
    assert (late[0], late[-1], len(late)) == ("2001-05-20", "2001-06-16", 28)
    assert not any(r["provisoire"] for r in _view(world_f).g1_days)


def test_v14_the_chosen_heart_rate(world_f: World) -> None:
    view = _view(world_f, settings=AscentSettings(56, 150.0, True))
    for day in {r["jour"] for r in view.g1_days}:
        records = _day(view, day)
        for name in BAND:
            assert records["ref"][name] == records["q75"][name]
    assert "à 150 bpm (la FC de référence)" in view.g1_sentences[0]


def test_v15_the_chosen_smoothing(world_f: World) -> None:
    view = _view(world_f, settings=AscentSettings(28, 145.0, True))
    ref = _day(view, "2001-05-19")["ref"]
    _close(ref, BAND, 522.677619, 495.909564, 550.890550)
    assert view.g1_sentences[1] == (
        "Lissage sur 28 jours ; vitesse habituelle du niveau τ = 3,0 % par mois (par "
        "défaut)."
    )


def test_v17_a_gap_in_the_middle_splits_the_runs() -> None:
    tables = world_f_tables()
    removed = {f"f{j:02d}" for j in range(9, 14)}
    world = _world(
        q2_tables(
            [a for a in tables.activities if a.activity_ref not in removed],
            [c for c in tables.climbs if c.activity_ref not in removed],
        ),
        WORLD_F_LAST_DAY,
    )
    view = _view(world, Window(date(2001, 1, 6), WORLD_F_LAST_DAY))
    assert len(view.g1_days) == 363
    days = {r["jour"] for r in view.g1_days}
    assert len(days) == 121
    gap = {(date(2001, 3, 25) + timedelta(days=i)).isoformat() for i in range(13)}
    assert max(gap) == "2001-04-06"
    assert not days & gap
    for record in view.g1_days:
        assert record["suite"] == (0 if record["jour"] <= "2001-03-24" else 1)


# V5 : les points.


def test_v5_the_points(world_f: World) -> None:
    points = _view(world_f).points
    assert len(points) == 17
    names = ("vam", "ramenee")
    assert [p["sortie"] for p in points[:3]] == ["f13"] * 3
    _close(points[0], names, 600, 587.363271)
    _close(points[1], names, 588, 593.893336)
    _close(points[2], names, 557, 580.812860)
    sixth = points[5]
    _close(sixth, names, 417, 463.673311)
    assert (sixth["sortie"], sixth["regime"]) == ("f14", "intermédiaire")
    assert dict(points[0], vam=0, ramenee=0) == {
        "jour": "2001-03-31",
        "sortie": "f13",
        "vam": 0,
        "fc_bpm": 154.0,
        "dplus_m": 250,
        "altitude_m": 1900,
        "regime": "longue",
        "ramenee": 0,
    }


# V6, V7, V8 : G6.


def test_v6_g6_of_the_world_f(world_f: World) -> None:
    view = _view(world_f)
    names = ("altitude_m", *BAND)
    assert len(view.g6_line) == 41
    _close(view.g6_line[0], names, 1207.5, 522.686278, 499.893253, 546.518568)
    _close(view.g6_line[40], names, 2400.0, 519.673240, 499.768508, 540.370736)
    low, reference, high = view.g6_steps
    step = ("vam", "vam_bas", "vam_haut")
    _close(low, step, 509.614213, 496.832330, 522.724933)
    assert reference["vam"] == pytest.approx(520.934448, rel=1e-6)
    assert reference["reference"] is True
    assert (reference["vam_bas"], reference["vam_haut"]) == (None, None)
    _close(high, step, 512.678848, 496.466207, 529.420930)
    assert [(s["bas_m"], s["haut_m"]) for s in view.g6_steps] == [
        (1000, 1500),
        (1500, 2000),
        (2000, 2500),
    ]
    assert [(s["montees"], s["sorties"]) for s in view.g6_steps] == [
        (8, 8),
        (14, 13),
        (14, 12),
    ]
    assert len(view.g6_points) == 15
    first, last = view.g6_points[0], view.g6_points[-1]
    assert (first["sortie"], last["sortie"]) == ("f13", "f19")
    _close(first, ("altitude_m", "vam"), 1900, 525.885533)
    _close(last, ("altitude_m", "vam"), 2700, 501.100865)
    assert view.g6_sentences == (
        "La droite : λ = −0,5 % par 1 000 m [−6,4 % ; +5,8 %], lue dans la sortie sur "
        "toute l'histoire, à FC, D+ et régime égaux, entre les centiles 5 et 95 des "
        "altitudes des montées.",
        "Les tranches de 500 m : l'écart à la tranche de 1500 à 2000 m (la référence), "
        "lu dans la sortie sur toute l'histoire ; une tranche n'est tracée que si 3 "
        "sorties au moins y ont une montée et une autre hors d'elle ; ses intervalles "
        "sont larges sous peu de sorties.",
        "Les points : les montées des sorties à deux montées ou plus de la Fenêtre, "
        "l'effet de la sortie retiré, au niveau de la Fenêtre.",
        POINTWISE,
    )


def test_v7_without_an_estimated_altitude_effect() -> None:
    tables = exact_world(spread_offsets(24), noise=0.25)
    last = max(a.start_time.date() for a in tables.activities)
    world = _world(tables, last)
    structure = world.structure
    assert structure.altitude == AscentState.INSUFFICIENT
    assert structure.coef[2] != 0.0
    view = _view(world, Window(last - timedelta(days=55), last))
    assert view.g6_line == ()
    assert view.g6_sentences[0] == (
        "La droite n'est pas tracée : λ, données insuffisantes."
    )
    assert view.g6_points
    assert isinstance(world.steps, AltitudeSteps)
    assert len(view.g6_steps) == len(world.steps.steps)
    assert view.g1_sentences[3].endswith(
        "au survol, la VAM ramenée au D+ et au régime de référence (λ : données "
        "insuffisantes)."
    )
    refs = structure.references
    climbs = [c for c in world.selection.climbs if c.day in view.window]
    for climb, point in zip(climbs, view.points, strict=True):
        expected = (
            climb.log_speed
            - structure.coef[1] * (climb.d_plus_km - refs.d_plus_km)
            - structure.coef[3] * climb.intermediate
        )
        assert point["ramenee"] == pytest.approx(math.exp(expected) * 3600, rel=1e-9)


def test_v8_a_window_without_sortie(world_f: World) -> None:
    view = _view(world_f, Window(date(2001, 1, 7), date(2001, 1, 12)))
    assert view.g2_curve == ()
    assert view.g2_colour == "neutre"
    assert view.g2_sentences == (
        "Pas de courbe : 0 sortie dans la Fenêtre, 1 au moins.",
    )
    assert view.points == ()
    assert view.g6_points == ()
    assert view.g6_sentences[2] == (
        "Aucune sortie dans la Fenêtre : la droite et les tranches sont posées au "
        "niveau moyen de toute l'histoire."
    )
    mean = statistics.fmean(s.value for s in world_f.structure.summaries)
    assert math.exp(mean) * 3600 == pytest.approx(516.022967, rel=1e-6)
    assert [s["vam"] for s in view.g6_steps] == pytest.approx(
        [504.809462, 516.022967, 507.845203], rel=1e-6
    )
    _close(
        view.g6_line[0],
        ("altitude_m", *BAND),
        *(1207.5, 517.758280, 501.909069, 534.107975),
    )


def test_v9_long_climbs_only(world_f: World) -> None:
    world = _world(world_f_tables(), WORLD_F_LAST_DAY, (ClimbRegime.LONG_CLIMB,))
    assert len(world.selection.climbs) < len(world_f.selection.climbs)
    assert _view(world).counts == (
        "Montées gardées : 31 ; écartées : régime non retenu 13."
    )


# V11, V12, V16 : la couleur, les états, les branches de texte.


@pytest.mark.parametrize(
    ("direction", "colour", "expected"),
    [
        (1, None, "hausse"),
        (-1, None, "baisse"),
        (0, None, "neutre"),
        (1, AscentState.NOT_APPLICABLE, "neutre"),
        (-1, AscentState.NOT_APPLICABLE, "neutre"),
    ],
)
def test_v11_the_colour_of_the_trend(
    world_f: World,
    monkeypatch: pytest.MonkeyPatch,
    direction: int,
    colour: AscentState | None,
    expected: str,
) -> None:
    trend = _trend(world_f, direction)
    view = _with_fit(world_f, monkeypatch, trend=trend, colour=colour)
    assert view.g2_colour == expected


def test_v12_not_separable_is_said(world_f: World) -> None:
    structure = dataclasses.replace(
        world_f.structure, states=(AscentState.NOT_SEPARABLE,)
    )
    view = _view(world_f._replace(structure=structure))
    assert view.g1_sentences[-1] == NOT_SEPARABLE_TEXT
    assert view.g2_sentences[-2:] == (NOT_SEPARABLE_TEXT, POINTWISE)
    assert NOT_SEPARABLE_TEXT == (
        "Non séparable : dans la sortie, l'effet de la FC ou le déclin selon le D+ se "
        "confond avec les autres effets (facteur d'inflation de la variance au-dessus "
        "de 10) ; à lire avec prudence."
    )


def test_v12_a_window_across_two_devices(world_f: World) -> None:
    window = Window(date(2001, 3, 24), WORLD_F_LAST_DAY)
    assert AscentState.DEVICE_RUPTURE in _fit(world_f, window).states
    sentences = _view(world_f, window).g2_sentences
    trend = next(i for i, s in enumerate(sentences) if s.startswith("Tendance de la"))
    assert sentences[trend + 1] == (
        "La Fenêtre est à cheval sur une rupture d'appareil."
    )


def test_v16_beta_of_the_whole_history(
    world_f: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    beta = dataclasses.replace(_fit(world_f).beta, weight=None)
    view = _with_fit(world_f, monkeypatch, beta=beta)
    assert view.g2_sentences[2] == "β : toute l'histoire."


@pytest.mark.parametrize(
    ("direction", "colour", "end"),
    [
        (1, None, "] : en hausse."),
        (-1, None, "] : en baisse."),
        (1, AscentState.NOT_APPLICABLE, "] ; pas de couleur : sans objet."),
    ],
)
def test_v16_the_end_of_the_trend_sentence(
    world_f: World,
    monkeypatch: pytest.MonkeyPatch,
    direction: int,
    colour: AscentState | None,
    end: str,
) -> None:
    trend = _trend(world_f, direction)
    view = _with_fit(world_f, monkeypatch, trend=trend, colour=colour)
    assert view.g2_sentences[3].endswith(end)


def test_v16_without_trend(world_f: World, monkeypatch: pytest.MonkeyPatch) -> None:
    reason = "5 sorties dans la Fenêtre, 6 au moins pour une tendance."
    view = _with_fit(
        world_f,
        monkeypatch,
        trend=Unavailable(AscentState.INSUFFICIENT, reason),
        colour=AscentState.INSUFFICIENT,
    )
    assert view.g2_colour == "neutre"
    assert view.g2_sentences[3] == f"Pas de tendance : {reason}"


def test_v16_without_heart_rate_bounds(
    world_f: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Une seule montée dans la Fenêtre : pas de courbe, le reste est dit (§ 6.3)."""
    view = _with_fit(world_f, monkeypatch, hr_bounds_bpm=None)
    assert view.g2_curve == ()
    assert view.g2_sentences[0] == (
        "Pas de courbe : moins de deux montées dans la Fenêtre."
    )
    assert len(view.g2_sentences) == 5


def test_v16_an_estimated_speed(
    world_f: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    speed = HabitualSpeed(0.02, True, 12, AscentState.ESTIMATED)
    monkeypatch.setattr(f"{VIEW}.habitual_speed", lambda *_: speed)
    assert _view(world_f).g1_sentences[1].endswith("τ = 2,0 % par mois (estimé).")


def test_v16_without_steps(world_f: World) -> None:
    steps = Unavailable(AscentState.INSUFFICIENT, "Aucune tranche.")
    view = _view(world_f._replace(steps=steps))
    assert view.g6_steps == ()
    assert view.g6_sentences[1] == "Pas de tranches : Aucune tranche."
