"""La page « Montée » (AN4-2b, § 7 et § 9.1 du brief), U1 à U12, par
``AppTest.from_function``, sans navigateur ni serveur. Les tables des mondes inventés
(``fixtures.ascent_world``) sont écrites sous ``data_dir()``, le dossier neuf de
``tests/conftest.py`` ; les caches sont vidés avant et après chaque test. Sautés sans
les extras ``tableau`` et ``analyse``."""

from __future__ import annotations

import json
from collections.abc import Callable, Iterator, Mapping
from datetime import date
from pathlib import Path
from typing import Any

import pytest

pytest.importorskip("streamlit")
pytest.importorskip("pyarrow")
pytest.importorskip("numpy")
pytest.importorskip("scipy")

import streamlit as st
from streamlit.testing.v1 import AppTest

from fixtures.ascent_world import (
    ascent_climb,
    exact_world,
    spread_offsets,
    world_f_tables,
)
from fixtures.q2_world import at as instant
from fixtures.q2_world import q2_activity, q2_day_row, q2_tables
from fixtures.recovery_world import write_world
from mountain_perf.analyse.ascent import structure
from mountain_perf.config import data_dir
from mountain_perf.ui.piste import (
    CHOICE_WIDGET,
    EMPTY_RANGE,
    HR_KEY,
    HR_WIDGET,
    INTERVAL_WIDGET,
    RANGE_FIRST_KEY,
    RANGE_LAST_KEY,
    REGIMES_KEY,
    REGIMES_WIDGET,
    SMOOTHING_KEY,
    SMOOTHING_WIDGET,
    WINDOW_KEY,
)

TIMEOUT_S = 30
SECTIONS = [
    "La VAM à FC égale, au fil des jours",
    "La VAM selon la FC",
    "Ce qui change avec l'altitude",
]
DASH_SCALE = {"domain": ["plein", "pointillé"], "range": [[1, 0], [5, 4]]}


@pytest.fixture(autouse=True)
def _empty_cache() -> Iterator[None]:
    st.cache_resource.clear()
    yield
    st.cache_resource.clear()


def _montee() -> None:
    from mountain_perf.ui.montee import montee_page

    montee_page()


def _app(state: Mapping[str, object] | None = None) -> AppTest:
    at = AppTest.from_function(_montee, default_timeout=TIMEOUT_S)
    for key, value in (state or {}).items():
        at.session_state[key] = value
    return at.run()


def _world_f(state: Mapping[str, object] | None = None) -> AppTest:
    write_world(data_dir(), world_f_tables())
    at = _app(state)
    assert not at.exception
    return at


def _range(first: date, last: date) -> dict[str, object]:
    """La session d'une plage déjà choisie."""
    return {WINDOW_KEY: "plage", RANGE_FIRST_KEY: first, RANGE_LAST_KEY: last}


def _layers(at: AppTest) -> list[dict[str, dict[str, Any]]]:
    """Les couches de chaque graphique, par nom, dans leur ordre."""
    specs = [json.loads(e.proto.spec) for e in at.get("vega_lite_chart")]
    return [{layer["name"]: layer for layer in spec["layer"]} for spec in specs]


def _values(layer: Mapping[str, Any]) -> list[dict[str, Any]]:
    values: list[dict[str, Any]] = layer["data"]["values"]
    return values


def _detail(layer: Mapping[str, Any]) -> list[str]:
    return [item["field"] for item in layer["encoding"]["detail"]]


def _captions(at: AppTest) -> list[str]:
    return [caption.value for caption in at.caption]


def _heart(at: AppTest, reference: int) -> Any:
    return at.sidebar.number_input(key=f"{HR_WIDGET}.{reference}")


def _centre_sentence(at: AppTest) -> str:
    (sentence,) = [c for c in _captions(at) if c.startswith("Au centre, ")]
    return sentence


@pytest.fixture
def fits(monkeypatch: pytest.MonkeyPatch) -> list[int]:
    """Un élément par ajustement de l'étage 1."""
    calls: list[int] = []
    fit = structure.fit_structure

    def counted(*args: Any) -> Any:
        calls.append(1)
        return fit(*args)

    monkeypatch.setattr(structure, "fit_structure", counted)
    return calls


def test_u1_the_page_on_the_world_f() -> None:
    at = _world_f()
    assert [title.value for title in at.title] == ["Montée"]
    assert [s.value for s in at.main.subheader] == SECTIONS
    assert [s.value for s in at.sidebar.subheader] == ["La montée"]
    captions = _captions(at)
    assert captions[0].endswith("Exploratoire : aucune alerte, aucun verdict.")
    assert captions[1:3] == [
        "Montées gardées : 44 ; écartées : aucune.",
        "Du 25/03/2001 au 19/05/2001.",
    ]
    assert not at.error
    assert not at.warning
    assert not at.info
    assert _heart(at, 145).value == 145.0
    assert _heart(at, 145).proto.format == "%.0f"


def test_u2_the_layers_of_the_three_charts() -> None:
    g1, g2, g6 = _layers(_world_f())
    assert list(g1) == [
        "g1-bande",
        "g1-centre",
        "g1-autres-fc",
        "g1-points",
        "g1-ruptures",
    ]
    assert list(g2) == ["g2-bande", "g2-courbe", "g2-proportionnelle", "g2-points"]
    assert list(g6) == [
        "g6-bande",
        "g6-droite",
        "g6-tranches",
        "g6-intervalles",
        "g6-points",
    ]
    assert len(_values(g1["g1-centre"])) == 56
    assert {v["fc"] for v in _values(g1["g1-centre"])} == {"ref"}
    assert {v["fc"] for v in _values(g1["g1-bande"])} == {"ref"}
    assert {v["fc"] for v in _values(g1["g1-autres-fc"])} == {"q25", "q75"}
    assert _detail(g1["g1-bande"]) == ["suite"]
    assert _detail(g1["g1-centre"]) == ["suite"]
    assert _detail(g1["g1-autres-fc"]) == ["suite", "fc"]
    assert len(_values(g2["g2-courbe"])) == 41
    assert len(_values(g6["g6-tranches"])) == 3
    assert len(_values(g6["g6-intervalles"])) == 2
    assert g1["g1-bande"]["encoding"]["x"]["scale"]["domain"] == [
        "2001-03-25T00:00:00Z",
        "2001-05-19T23:59:59Z",
    ]
    assert "domain" not in g1["g1-centre"]["encoding"]["x"]["scale"]
    assert g2["g2-courbe"]["mark"]["color"] == "#9d9d9d"


def test_u3_the_bounds_replace_the_bands() -> None:
    at = _world_f()
    at.sidebar.radio(key=INTERVAL_WIDGET).set_value("pointillés").run()
    assert not at.exception
    g1, g2, g6 = _layers(at)
    for prefix, layers in (("g1", g1), ("g2", g2), ("g6", g6)):
        assert next(iter(layers)) == f"{prefix}-bornes"
        assert f"{prefix}-bande" not in layers
    assert {v["fc"] for v in _values(g1["g1-bornes"])} == {"ref"}
    assert _detail(g1["g1-bornes"]) == ["suite", "borne"]
    assert _detail(g2["g2-bornes"]) == ["borne"]
    assert _detail(g6["g6-bornes"]) == ["borne"]


def test_u4_the_heart_rate_does_not_refit_the_stage_one(fits: list[int]) -> None:
    at = _world_f()
    assert "à 145 bpm (la FC de référence)" in _centre_sentence(at)
    assert len(fits) == 1
    _heart(at, 145).set_value(150.0).run()
    assert not at.exception
    assert "à 150 bpm (la FC de référence)" in _centre_sentence(at)
    assert len(fits) == 1


def test_u5_other_regimes_refit_the_stage_one(fits: list[int]) -> None:
    """« longues seules » : un ajustement de plus, et la FC de référence, jamais
    réglée, suit celle des montées longues ; les deux entrées du cache restent."""
    at = _world_f()
    assert len(fits) == 1
    at.sidebar.radio(key=REGIMES_WIDGET).set_value("longues seules").run()
    assert not at.exception
    assert len(fits) == 2
    assert _captions(at)[1] == (
        "Montées gardées : 31 ; écartées : régime non retenu 13."
    )
    assert "à 150 bpm (la FC de référence)" in _centre_sentence(at)
    at.sidebar.radio(key=REGIMES_WIDGET).set_value("longues et intermédiaires").run()
    assert not at.exception
    assert "à 145 bpm (la FC de référence)" in _centre_sentence(at)
    assert len(fits) == 2


def test_u6_too_few_sorties() -> None:
    write_world(data_dir(), exact_world(spread_offsets(9)))
    at = _app()
    assert not at.exception
    assert [info.value for info in at.info] == [
        "Pas assez de sorties à deux montées ou plus pour lire l'effet de la FC : 9 "
        "sorties à deux montées ou plus, 10 au moins."
    ]
    assert not at.get("vega_lite_chart")


def test_u7_without_climb() -> None:
    write_world(data_dir(), q2_tables([], [], [q2_day_row(date(2001, 5, 1))]))
    at = _app()
    assert not at.exception
    assert [info.value for info in at.info] == [
        "La table montees n'a aucune ligne : lancer just process."
    ]
    assert not at.get("vega_lite_chart")


def test_u8_no_verdict() -> None:
    at = _world_f()
    assert not at.success
    texts = [e.value for e in (*at.caption, *at.subheader, *at.title, *at.markdown)]
    assert texts
    assert not any("significati" in str(text).lower() for text in texts)


PAGE_FILE = "page_montee.py"
OTHER_FILE = "page_recuperation.py"
APP_FILES = {
    PAGE_FILE: "from mountain_perf.ui.montee import montee_page\n\nmontee_page()\n",
    OTHER_FILE: (
        "from mountain_perf.ui.recuperation import recuperation_page\n\n"
        "recuperation_page()\n"
    ),
    "appli.py": (
        "import streamlit as st\n\n"
        "page = st.navigation(\n"
        f'    [st.Page("{PAGE_FILE}", title="Montée"),'
        f' st.Page("{OTHER_FILE}", title="Récupération")]\n'
        ")\n"
        "page.run()\n"
    ),
}
"""Une appli jetable à deux pages, le patron de P13 (``tests/test_ui_piste.py``)."""


def test_u9_the_settings_survive_a_change_of_page(tmp_path: Path) -> None:
    write_world(data_dir(), world_f_tables())
    folder = tmp_path / "appli"
    folder.mkdir()
    for name, text in APP_FILES.items():
        (folder / name).write_text(text, encoding="utf-8")
    at = AppTest.from_file(str(folder / "appli.py"), default_timeout=TIMEOUT_S).run()
    at.sidebar.radio(key=REGIMES_WIDGET).set_value("longues seules").run()
    at.sidebar.radio(key=SMOOTHING_WIDGET).set_value(28).run()
    _heart(at, 150).set_value(160.0).run()
    assert not at.exception
    at.switch_page(OTHER_FILE).run()
    assert not at.exception
    assert [title.value for title in at.title] == ["Récupération"]
    assert REGIMES_WIDGET not in at.session_state
    assert at.session_state[REGIMES_KEY] == "longues seules"
    assert at.session_state[SMOOTHING_KEY] == 28
    assert at.session_state[HR_KEY] == 160.0
    at.switch_page(PAGE_FILE).run()
    assert not at.exception
    assert at.sidebar.radio(key=REGIMES_WIDGET).value == "longues seules"
    assert at.sidebar.radio(key=SMOOTHING_WIDGET).value == 28
    assert _heart(at, 150).value == 160.0
    assert "à 160 bpm" in _centre_sentence(at)
    at.sidebar.radio(key=REGIMES_WIDGET).set_value("longues et intermédiaires").run()
    assert _heart(at, 145).value == 160.0


def test_u10_a_window_without_sortie() -> None:
    at = _world_f(_range(date(2001, 1, 7), date(2001, 1, 12)))
    _, g2, g6 = _layers(at)
    assert list(g2) == ["g2-axe-vide", "g2-vide"]
    assert g2["g2-vide"]["encoding"]["text"]["value"] == (
        "Aucune montée dans la Fenêtre"
    )
    assert "Pas de courbe : 0 sortie dans la Fenêtre, 1 au moins." in _captions(at)
    assert list(g6) == ["g6-bande", "g6-droite", "g6-tranches", "g6-intervalles"]
    assert len(_values(g6["g6-tranches"])) == 3


def _dashes(at: AppTest) -> list[tuple[str, str]]:
    centre = _layers(at)[0]["g1-centre"]
    assert centre["encoding"]["strokeDash"]["field"] == "trait"
    assert centre["encoding"]["strokeDash"]["scale"] == DASH_SCALE
    return [(v["jour"], v["trait"]) for v in _values(centre)]


def test_u11_the_frozen_end_is_dashed_and_joined() -> None:
    at = _world_f({REGIMES_KEY: "longues seules"})
    dashes = _dashes(at)
    assert len(dashes) == 57
    assert len({day for day, _ in dashes}) == 56
    assert [d for d in dashes if d[0] == "2001-05-12"] == [
        ("2001-05-12", "plein"),
        ("2001-05-12", "pointillé"),
    ]
    assert [day for day, trait in dashes if trait == "pointillé"] == [
        f"2001-05-{d}" for d in range(12, 20)
    ]
    centre = _values(_layers(at)[0]["g1-centre"])
    first, second = (v for v in centre if v["jour"] == "2001-05-12")
    assert {**first, "trait": ""} == {**second, "trait": ""}


def test_u11_a_window_of_frozen_days_only() -> None:
    state = _range(date(2001, 5, 13), date(2001, 5, 19))
    dashes = _dashes(_world_f({REGIMES_KEY: "longues seules", **state}))
    assert dashes == [(f"2001-05-{d}", "pointillé") for d in range(13, 20)]


def test_u12_without_tables() -> None:
    at = _app()
    assert not at.exception
    assert [error.value for error in at.error] == [
        "aucune table dans processed/ : lancer just process"
    ]
    assert not at.get("vega_lite_chart")


def test_u12_an_empty_range() -> None:
    at = _world_f(_range(date(2001, 5, 12), date(2001, 5, 10)))
    assert at.sidebar.radio(key=CHOICE_WIDGET).value == "plage"
    assert [info.value for info in at.info] == [EMPTY_RANGE]
    assert not at.get("vega_lite_chart")


def test_u12_a_single_climb() -> None:
    day = date(2001, 5, 1)
    tables = q2_tables(
        [q2_activity("s1", instant(day, 9))], [ascent_climb("s1", day, 0)]
    )
    write_world(data_dir(), tables)
    at = _app()
    assert not at.exception
    assert [info.value for info in at.info] == [
        "Pas assez de montées dans l'année écoulée : 1 montée(s) dans l'année écoulée, "
        "2 au moins."
    ]
    assert not at.get("vega_lite_chart")


def _specs_of(view: Any) -> list[dict[str, Any]]:
    from mountain_perf.ui.montee import g1_spec, g2_spec, g6_spec

    builders: tuple[Callable[..., dict[str, Any]], ...] = (g1_spec, g2_spec, g6_spec)
    return [build(view, band=band) for band in (True, False) for build in builders]


def test_the_empty_charts_say_so() -> None:
    """Sans aucune donnée, chaque graphique garde son axe et dit sa phrase (§ 7.4)."""
    from types import SimpleNamespace

    names = ("g1_days", "g1_ruptures", "points", "g2_curve", "g6_line", "g6_steps")
    view = SimpleNamespace(
        **dict.fromkeys((*names, "g6_points"), ()), g2_colour="neutre", window=None
    )
    sentences = [
        chart["layer"][1]["encoding"]["text"]["value"] for chart in _specs_of(view)
    ]
    assert sentences[:3] == [
        "Aucune montée dans la Fenêtre",
        "Aucune montée dans la Fenêtre",
        "Rien à tracer : ni droite, ni tranche, ni sortie à deux montées ou plus dans "
        "la Fenêtre",
    ]
