"""Les pages « récupération » et « Q1 » (AN2-3, annexe C.4 du brief) : les descriptions
Vega-Lite lues comme des données, puis les pages par ``AppTest.from_function``, sans
navigateur ni serveur. Les tables du monde inventé (``fixtures.recovery_world``) sont
écrites sous ``data_dir()``, le dossier neuf de ``tests/conftest.py`` ; le cache des
tables est vidé avant et après chaque test. Sautés sans les extras ``tableau`` et
``analyse``."""

from __future__ import annotations

import dataclasses
import json
import shutil
from collections.abc import Callable, Iterator, Mapping, Sequence
from datetime import date
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

pytest.importorskip("streamlit")
pytest.importorskip("pyarrow")

import streamlit as st
from streamlit.testing.v1 import AppTest

from fixtures.recovery_world import (
    FIRST_DAY,
    base_tables,
    world_rows,
    world_tables,
    write_world,
)
from mountain_perf.analyse import parquet
from mountain_perf.analyse.normals import NormalMeasure
from mountain_perf.analyse.recovery import (
    MeasurePanel,
    RecoveryView,
    recovery_view,
)
from mountain_perf.analyse.results import FIGURE_FILE, PROVENANCE_FILE, RESULTS_DIR
from mountain_perf.analyse.tables import Tables
from mountain_perf.analyse.window import data_span
from mountain_perf.config import data_dir
from mountain_perf.schemas.processed import DayRow
from mountain_perf.ui.piste import (
    CHOICE_WIDGET,
    RANGE_FIRST_KEY,
    RANGE_LAST_KEY,
    WINDOW_KEY,
)
from mountain_perf.ui.recuperation import (
    COLORS,
    MEASURES_CAPTION,
    garmin_spec,
    measure_spec,
    page_specs,
)

TIMEOUT_S = 30
SCHEMA_V6 = "https://vega.github.io/schema/vega-lite/v6.json"
GARMIN_TITLE = "HRV selon Garmin (ms) : moyenne de la semaine et bornes de Garmin"
MEASURE_TITLES = [
    "HRV de la nuit (ms)",
    "FC de repos (bpm)",
    "Sommeil mesuré (h)",
    "Stress de la nuit",
    "Respiration de la nuit (resp./min)",
    "SpO2 de la nuit (%) ; 56 nuits sans valeur sur la Fenêtre",
]
VALUE_SUFFIXES = (
    "-valeurs-pleines",
    "-valeurs-creuses",
    "-valeurs-hors-etendue",
    "-valeurs-en-pied",
)
OTHER_COMMIT = "d" * 40


@pytest.fixture(scope="module")
def base(tmp_path_factory: pytest.TempPathFactory) -> Tables:
    return base_tables(tmp_path_factory.mktemp("base"))


@pytest.fixture(autouse=True)
def _empty_cache() -> Iterator[None]:
    st.cache_resource.clear()
    yield
    st.cache_resource.clear()


def _other(tables: Tables) -> Tables:
    """Les mêmes tables, d'une autre provenance (un autre commit)."""
    provenance = dataclasses.replace(tables.provenance, commit=OTHER_COMMIT)
    return dataclasses.replace(tables, provenance=provenance)


def _written(
    base: Tables, folder: Path | None = None, *, climbs: bool = True, **changes: Any
) -> Tables:
    """Les tables du monde, écrites sous ``folder`` (``data_dir()`` par défaut) et
    rendues ; sans ``climbs``, sans montée ni variante (§ 7.3 du brief AN4-1 : les
    montées de base, en 2024, porteraient l'ancre de la Fenêtre)."""
    tables = world_tables(base, **changes)
    if not climbs:
        tables = dataclasses.replace(tables, climbs=(), variants=())
    write_world(data_dir() if folder is None else folder, tables)
    return tables


def _view(
    base: Tables,
    *,
    whole: bool = False,
    rows: Sequence[DayRow] | None = None,
    journal: bool = True,
) -> RecoveryView:
    """La vue du monde (ou de ``rows``) ; ``whole`` : sur l'étendue des lignes,
    ``data_span(tables.days, ())``, sinon sans Fenêtre (les 56 derniers jours)."""
    tables = world_tables(base, rows=rows, journal=journal)
    window = data_span(tables.days, ()) if whole else None
    return recovery_view(tables.days, tables.provenance, window=window)


def _charts(view: RecoveryView) -> list[dict[str, Any]]:
    """Les graphiques de la page, dans l'ordre, Garmin à la fin."""
    return [*page_specs(view), garmin_spec(view)]


def _layers(charts: Sequence[Mapping[str, Any]]) -> list[dict[str, Any]]:
    return [layer for chart in charts for layer in chart["layer"]]


def _named(chart: Mapping[str, Any], suffix: str) -> list[dict[str, Any]]:
    return [layer for layer in chart["layer"] if layer["name"].endswith(suffix)]


def _walk(value: object) -> Iterator[dict[str, Any]]:
    """Chaque objet d'une description, en profondeur."""
    if isinstance(value, dict):
        yield value
        for item in value.values():
            yield from _walk(item)
    elif isinstance(value, list):
        for item in value:
            yield from _walk(item)


def _temporal(chart: Mapping[str, Any]) -> list[dict[str, Any]]:
    """Les encodages ``x`` temporels, couche après couche."""
    return [
        layer["encoding"]["x"]
        for layer in chart["layer"]
        if layer["encoding"].get("x", {}).get("type") == "temporal"
    ]


def _y_axes(chart: Mapping[str, Any]) -> list[dict[str, Any]]:
    return [
        layer["encoding"]["y"]["axis"]
        for layer in chart["layer"]
        if "axis" in layer["encoding"].get("y", {})
    ]


def _index(text: str) -> int:
    return (date.fromisoformat(text[:10]) - FIRST_DAY).days


def _replaced(changes: Callable[[DayRow], dict[str, Any]]) -> list[DayRow]:
    """Le monde, les 56 dernières lignes changées par ``changes``."""
    rows = list(world_rows())
    for i in range(len(rows) - 56, len(rows)):
        rows[i] = dataclasses.replace(rows[i], **changes(rows[i]))
    return rows


def _recovery() -> None:
    from mountain_perf.ui.recuperation import recuperation_page

    recuperation_page()


def _q1() -> None:
    from mountain_perf.ui.q1 import q1_page

    q1_page()


def _app(page: Callable[[], None]) -> AppTest:
    return AppTest.from_function(page, default_timeout=TIMEOUT_S).run()


def _specs(at: AppTest) -> list[dict[str, Any]]:
    return [json.loads(element.proto.spec) for element in at.get("vega_lite_chart")]


@pytest.mark.parametrize("whole", [False, True])
def test_every_mark_rule_and_text_has_a_color(base: Tables, whole: bool) -> None:
    charts = _charts(_view(base, whole=whole))
    assert len(charts) == 10
    for layer in _layers(charts):
        mark = layer["mark"]
        encoded = layer["encoding"].get("color", {})
        assert "color" in mark or "scale" in encoded, layer["name"]


def test_no_line_in_the_value_layers(base: Tables) -> None:
    count = 0
    for whole in (False, True):
        for layer in _layers(_charts(_view(base, whole=whole))):
            if layer["name"].endswith(VALUE_SUFFIXES):
                count += 1
                assert layer["mark"]["type"] != "line", layer["name"]
                assert "line" not in layer["mark"], layer["name"]
    assert count >= 12


def test_no_invalid_setting_and_no_zero_in_the_scales(base: Tables) -> None:
    for whole in (False, True):
        view = _view(base, whole=whole)
        charts = _charts(view)
        for item in _walk(charts):
            assert "invalid" not in item
            if item.get("type") == "quantitative" and "scale" in item:
                assert item["scale"]["zero"] is False
        for panel, chart in zip(view.panels, page_specs(view)[1:7], strict=True):
            for layer in chart["layer"]:
                y = layer["encoding"].get("y", {})
                if "scale" in y and panel.domain is not None:
                    assert y["scale"]["domain"] == list(panel.domain)


def test_the_normal_is_drawn_per_run_and_dashed_by_the_view(base: Tables) -> None:
    charts = _charts(_view(base, whole=True))
    normals = [layer for c in charts for layer in _named(c, "-normale")]
    ranges = [
        layer
        for c in charts
        for layer in _named(c, "-plage")
        if not layer["name"].endswith("-isolee-plage")
    ]
    assert normals
    assert ranges
    for layer in normals:
        assert layer["encoding"]["detail"]["field"] == "suite"
        assert layer["encoding"]["strokeDash"]["field"] == "trait"
    for layer in ranges:
        assert layer["encoding"]["detail"]["field"] == "suite"


def test_the_charts_share_the_dates_and_the_axis_margin(base: Tables) -> None:
    for whole in (False, True):
        view = _view(base, whole=whole)
        assert view.x_domain is not None
        for chart in _charts(view):
            assert chart["autosize"] == {"type": "fit-x", "contains": "padding"}
            dated = _temporal(chart)
            assert dated, chart["title"]["text"]
            assert dated[0]["scale"] == {"type": "utc", "domain": list(view.x_domain)}
            assert all(x["scale"] == {"type": "utc"} for x in dated[1:])
            axes = _y_axes(chart)
            assert axes
            assert all(a["minExtent"] == a["maxExtent"] == 48 for a in axes)


def test_the_layer_names_are_unique_on_the_page(base: Tables) -> None:
    for whole in (False, True):
        names = [layer["name"] for layer in _layers(_charts(_view(base, whole=whole)))]
        assert len(names) == len(set(names))


def test_the_page_charts_in_order(base: Tables) -> None:
    tail = ["Activité du jour, par famille (h)", "Charge selon Garmin", GARMIN_TITLE]
    titles = [chart["title"]["text"] for chart in _charts(_view(base))]
    assert titles == ["Journal", *MEASURE_TITLES, *tail]
    titles = [chart["title"]["text"] for chart in _charts(_view(base, journal=False))]
    assert titles == [*MEASURE_TITLES, *tail]


def test_the_garmin_hrv_has_its_own_color(base: Tables) -> None:
    chart = garmin_spec(_view(base))
    colors = {
        item["color"]
        for item in _walk(chart["layer"])
        if isinstance(item.get("color"), str)
    }
    assert colors == {COLORS["garmin"]}
    assert COLORS["garmin"] != COLORS["normale"]


def test_an_empty_panel_says_so_and_keeps_the_margin(base: Tables) -> None:
    chart = page_specs(_view(base))[6]
    assert (
        chart["title"]["text"]
        == "SpO2 de la nuit (%) ; 56 nuits sans valeur sur la Fenêtre"
    )
    names = [layer["name"] for layer in chart["layer"]]
    assert "night_spo2-axe-vide" in names
    assert "night_spo2-panneau-vide" in names
    assert names.index("night_spo2-axe-vide") < names.index("night_spo2-panneau-vide")
    for suffix in ("-valeurs-pleines", "-valeurs-creuses", "-normale", "-plage"):
        assert not _named(chart, suffix)


def test_without_tables_the_error_of_read_tables_is_shown() -> None:
    at = _app(_recovery)
    assert not at.exception
    assert [error.value for error in at.error] == [
        "aucune table dans processed/ : lancer just process"
    ]
    assert not at.get("vega_lite_chart")


def test_the_page_shows_the_ten_charts(base: Tables) -> None:
    _written(base, climbs=False)
    at = _app(_recovery)
    assert not at.exception
    assert len(_specs(at)) == 10
    assert not at.error
    assert not at.info
    assert at.caption[0].value.startswith(
        "Données au 21/05/2000 à 21 h 15 (heure de Paris)."
    )
    at.sidebar.radio(key=CHOICE_WIDGET).set_value("tout").run()
    assert not at.exception
    assert len(_specs(at)) == 10
    assert "Du 03/01/2000 au 21/05/2000." in [caption.value for caption in at.caption]


def test_without_journal_the_page_says_so(base: Tables) -> None:
    _written(base, journal=False, climbs=False)
    at = _app(_recovery)
    assert [info.value for info in at.info] == [
        "Pas de journal.csv : aucun événement n'est marqué. Un jour sans événement "
        "n'est pas un jour sans maladie."
    ]
    assert len(_specs(at)) == 9


def test_an_empty_table_is_said(base: Tables) -> None:
    _written(base, rows=(), climbs=False)
    at = _app(_recovery)
    assert not at.exception
    assert [info.value for info in at.info] == [
        "La table jours n'a aucune ligne : aucun export ne porte de données "
        "journalières (une archive Strava n'en a pas), ou interim/ n'est pas à jour : "
        "lancer just process."
    ]
    assert [caption.value for caption in at.caption] == [
        "Données au 21/05/2000 à 21 h 15 (heure de Paris). Exploratoire : aucune "
        "alerte, aucun verdict."
    ]
    assert not at.get("vega_lite_chart")


def test_s1_a_window_without_any_day_is_said(base: Tables) -> None:
    """S1 du brief AN4-2b : des montées plus récentes que le dernier jour de ``jours``
    (celles de base, en 2024), une plage entre les deux : la page le dit et s'arrête,
    sans graphique vide."""
    _written(base)
    at = AppTest.from_function(_recovery, default_timeout=TIMEOUT_S)
    at.session_state[WINDOW_KEY] = "plage"
    at.session_state[RANGE_FIRST_KEY] = date(2000, 5, 22)
    at.session_state[RANGE_LAST_KEY] = date(2000, 6, 30)
    at.run()
    assert not at.exception
    assert [info.value for info in at.info] == [
        "La Fenêtre ne contient aucun jour de la table jours, qui va du 03/01/2000 au "
        "21/05/2000 : choisir une autre Fenêtre."
    ]
    assert not at.get("vega_lite_chart")


def test_the_tables_are_read_once_while_their_provenance_holds(
    base: Tables, monkeypatch: pytest.MonkeyPatch
) -> None:
    tables = _written(base, climbs=False)
    reads: list[Path] = []
    read = parquet.read_tables

    def counted(folder: Path) -> Tables:
        reads.append(folder)
        return read(folder)

    monkeypatch.setattr(parquet, "read_tables", counted)
    at = _app(_recovery)
    at.run()
    at.sidebar.radio(key=CHOICE_WIDGET).set_value("tout").run()
    assert not at.exception
    assert len(reads) == 1
    write_world(data_dir(), _other(tables))
    at.run()
    assert not at.exception
    assert len(reads) == 2


def test_the_key_of_the_cache_is_the_provenance(base: Tables) -> None:
    assert parquet.tables_key(data_dir()) is None
    tables = _written(base)
    key = parquet.tables_key(data_dir())
    assert key is not None
    assert key.count(b"\n") == 3
    write_world(data_dir(), _other(tables))
    other = parquet.tables_key(data_dir())
    assert other is not None
    assert other != key


def test_the_key_changes_when_any_table_is_rewritten(base: Tables) -> None:
    first, second = data_dir() / "premieres", data_dir() / "autres"
    tables = _written(base, first)
    write_world(second, _other(tables))
    key = parquet.tables_key(first)
    assert key is not None
    for name in (
        parquet.ACTIVITIES_FILE,
        parquet.CLIMBS_FILE,
        parquet.VARIANTS_FILE,
        parquet.DAYS_FILE,
    ):
        mixed = data_dir() / f"melange-{name}"
        shutil.copytree(first / parquet.PROCESSED_DIR, mixed / parquet.PROCESSED_DIR)
        shutil.copy(
            second / parquet.PROCESSED_DIR / name, mixed / parquet.PROCESSED_DIR / name
        )
        changed = parquet.tables_key(mixed)
        assert changed is not None
        assert changed != key, name


def test_every_layer_of_a_chart_has_the_same_date_labels(base: Tables) -> None:
    for whole in (False, True):
        for chart in _charts(_view(base, whole=whole)):
            settings = {
                (x["axis"]["labels"], x["axis"]["ticks"]) for x in _temporal(chart)
            }
            assert len(settings) <= 1, chart["title"]["text"]


def test_the_normal_layer_data_never_crosses_a_gap(base: Tables) -> None:
    view = _view(base, whole=True)
    rows = world_rows()
    for panel, chart in zip(view.panels, page_specs(view)[1:7], strict=True):
        p = panel.measure.value
        for layer in _named(chart, "-normale"):
            runs: dict[str, list[dict[str, Any]]] = {}
            for record in layer["data"]["values"]:
                assert record["normale"] is not None
                runs.setdefault(record["suite"], []).append(record)
            for run in runs.values():
                assert len({record["trait"] for record in run}) == 1
                days = [_index(record["midi"]) for record in run]
                assert days == list(range(days[0], days[0] + len(days)))
                if run[0]["trait"] == "pointillé":
                    straddles = [
                        getattr(rows[d], f"{p}_normal_straddles") for d in days
                    ]
                    assert all(straddles[1:-1])


def test_each_day_is_in_one_value_layer_and_the_foot_at_the_bottom(
    base: Tables,
) -> None:
    for whole in (False, True):
        view = _view(base, whole=whole)
        for panel, chart in zip(view.panels, page_specs(view)[1:7], strict=True):
            days = sorted(
                record["midi"]
                for suffix in VALUE_SUFFIXES
                for layer in _named(chart, panel.measure.value + suffix)
                for record in layer["data"]["values"]
            )
            assert days == [point["midi"] for point in panel.points]
            for layer in _named(chart, "-valeurs-en-pied"):
                assert layer["encoding"]["y"] == {"value": 106}


def test_the_garmin_layers_are_drawn_per_run(base: Tables) -> None:
    chart = garmin_spec(_view(base, whole=True))
    for name, field in (
        ("garmin-bornes", "suite_bornes"),
        ("garmin-moyenne", "suite_moyenne"),
    ):
        (layer,) = [layer for layer in chart["layer"] if layer["name"] == name]
        assert layer["encoding"]["detail"]["field"] == field
        assert all(record[field] is not None for record in layer["data"]["values"])


def test_empty_activity_and_garmin_charts_say_so(base: Tables) -> None:
    rows = _replaced(
        lambda row: {
            "activity_count": 0,
            "garmin_training_load": 0.0,
            "activities_without_load": 0,
            "foot_elapsed_s": 0.0,
            "mtb_elapsed_s": 0.0,
            "ski_touring_elapsed_s": 0.0,
            "other_elapsed_s": 0.0,
            "other_activity_count": 0,
            "activities_without_elapsed": 0,
            "hrv_weekly_avg_ms": None,
            "hrv_baseline_balanced_low_ms": None,
            "hrv_baseline_balanced_upper_ms": None,
        }
    )
    charts = _charts(_view(base, rows=rows))
    for chart, prefix in zip(charts[-3:], ("durees", "charge", "garmin"), strict=True):
        assert [layer["name"] for layer in chart["layer"]] == [
            f"{prefix}-axe-vide",
            f"{prefix}-vide",
        ]
    assert _sentence(charts[-2]) == "Aucune activité sur la Fenêtre"


def _sentence(chart: Mapping[str, Any]) -> str | None:
    texts = [
        layer["encoding"]["text"]["value"]
        for layer in chart["layer"]
        if layer["mark"]["type"] == "text"
    ]
    return texts[0] if texts else None


def test_a_chart_with_nothing_to_draw_is_empty(base: Tables) -> None:
    rows = _replaced(
        lambda row: {
            "hrv_weekly_avg_ms": None,
            "hrv_baseline_balanced_upper_ms": None,
            "activities_without_elapsed": row.activity_count,
            "foot_elapsed_s": 0.0,
            "mtb_elapsed_s": 0.0,
            "ski_touring_elapsed_s": 0.0,
            "other_elapsed_s": 0.0,
        }
    )
    durations, loads, garmin = _charts(_view(base, rows=rows))[-3:]
    assert _sentence(durations) == "Aucune durée d'activité sur la Fenêtre"
    assert _sentence(loads) is None
    assert _sentence(garmin) == "Pas de HRV selon Garmin sur la Fenêtre"


def test_no_layer_without_data(base: Tables) -> None:
    for whole in (False, True):
        for journal in (False, True):
            view = _view(base, whole=whole, journal=journal)
            for layer in _layers(_charts(view)):
                assert layer["data"]["values"], layer["name"]


def test_the_chart_settings_are_written_values(base: Tables) -> None:
    for chart in _charts(_view(base)):
        assert chart["$schema"] == SCHEMA_V6
        assert chart["autosize"] == {"type": "fit-x", "contains": "padding"}
        assert chart["config"]["locale"]["number"]["decimal"] == ","
        assert chart["width"] == "container"
        axes = _y_axes(chart)
        assert axes
        assert all(a["minExtent"] == 48 and a["maxExtent"] == 48 for a in axes)


def test_the_dates_are_written_on_the_first_chart_the_load_and_garmin(
    base: Tables,
) -> None:
    for journal, labelled in (
        (True, {"Journal", "Charge selon Garmin", GARMIN_TITLE}),
        (False, {"HRV de la nuit (ms)", "Charge selon Garmin", GARMIN_TITLE}),
    ):
        shown = set()
        for chart in _charts(_view(base, journal=journal)):
            dated = _temporal(chart)
            if dated and dated[0]["axis"]["labels"]:
                assert dated[0]["axis"]["ticks"]
                shown.add(chart["title"]["text"])
        assert shown == labelled


def test_the_dash_of_the_normal_is_written(base: Tables) -> None:
    dashes = [
        layer["encoding"]["strokeDash"]
        for layer in _layers(_charts(_view(base, whole=True)))
        if "strokeDash" in layer["encoding"]
    ]
    assert dashes
    for dash in dashes:
        assert dash["scale"] == {
            "domain": ["plein", "pointillé"],
            "range": [[1, 0], [5, 4]],
        }


def test_the_durations_are_stacked_by_their_order(base: Tables) -> None:
    (layer,) = [
        layer for layer in _layers(_charts(_view(base))) if layer["name"] == "durees"
    ]
    assert layer["transform"] == [
        {
            "stack": "heures",
            "groupby": ["debut"],
            "sort": [{"field": "ordre"}],
            "as": ["h0", "h1"],
        }
    ]
    assert layer["mark"]["type"] == "rect"


def test_the_value_tooltip_and_the_edge_shapes_are_written(base: Tables) -> None:
    fields = [
        "Jour",
        "Valeur",
        "Admission",
        "Nuit",
        "FC de repos",
        "Normale",
        "Plage",
        "Jours admis",
    ]
    layers = _layers(_charts(_view(base)))
    values = [layer for layer in layers if layer["name"].endswith(VALUE_SUFFIXES)]
    assert values
    for layer in values:
        assert [t["field"] for t in layer["encoding"]["tooltip"]] == fields
    edges = [
        layer for layer in layers if layer["name"].endswith("-valeurs-hors-etendue")
    ]
    assert edges
    for layer in edges:
        assert layer["encoding"]["shape"]["scale"] == {
            "domain": ["dessous", "dessus"],
            "range": ["triangle-down", "triangle-up"],
        }


def test_the_journal_legend_lists_the_present_types_only(base: Tables) -> None:
    (layer,) = [
        layer for layer in _layers(_charts(_view(base))) if layer["name"] == "rubans"
    ]
    assert layer["encoding"]["color"]["legend"]["values"] == [
        "Maladie",
        "Blessure",
        "Course",
        "Séjour en altitude",
    ]


def test_the_empty_panel_sentence_is_written(base: Tables) -> None:
    sentences = [
        layer["encoding"]["text"]["value"]
        for layer in _layers(_charts(_view(base)))
        if layer["name"].endswith("-panneau-vide")
    ]
    assert sentences == [
        "SpO2 de la nuit (%) : aucune valeur ni normale sur la Fenêtre"
    ]


# Les tests qui ouvrent la page « Q1 » (commit 4).


def _result(
    name: str,
    tables: object,
    *,
    generated: str | None = None,
    figure: bool = True,
) -> Path:
    """Un dossier ``resultats/Q1/<name>/`` sous ``data_dir()``."""
    folder = data_dir() / RESULTS_DIR / name
    folder.mkdir(parents=True)
    document = {
        "genere_le": name.split("_")[0] if generated is None else generated,
        "tables": tables,
    }
    (folder / PROVENANCE_FILE).write_text(json.dumps(document), encoding="utf-8")
    if figure:
        (folder / FIGURE_FILE).write_text("<p>figure</p>", encoding="utf-8")
    return folder


def _as_json(tables: Tables) -> object:
    return json.loads(json.dumps(dataclasses.asdict(tables.provenance)))


def _iframes(at: AppTest) -> list[Any]:
    return list(at.get("iframe"))


UNREADABLE_1 = "Dossiers de résultats illisibles, ignorés : 1."


def test_q1_without_result_asks_for_just_q1() -> None:
    at = _app(_q1)
    assert not at.exception
    assert [info.value for info in at.info] == [
        "Aucun résultat de Q1 dans resultats/Q1/ : lancer just q1."
    ]
    assert not at.caption
    assert not _iframes(at)


def test_q1_of_the_current_tables_shows_no_warning(base: Tables) -> None:
    tables = _written(base)
    _result("2000-01-05_ffffffffffff", _as_json(tables))
    at = _app(_q1)
    assert not at.exception
    assert not at.warning
    assert not at.error
    assert [caption.value for caption in at.caption] == [
        "Figure du 05/01/2000 (resultats/Q1/2000-01-05_ffffffffffff/), telle que just "
        "q1 l'a écrite."
    ]
    assert len(_iframes(at)) == 1


def test_q1_of_other_tables_warns(base: Tables) -> None:
    tables = _written(base)
    _result("2000-01-05_ffffffffffff", _as_json(_other(tables)))
    at = _app(_q1)
    assert [warning.value for warning in at.warning] == [
        "Cette figure ne vient pas des tables actuelles : just process a été relancé "
        "depuis (autre commit, autres paramètres, journal.csv retouché…). Relancer "
        "just q1 pour la refaire."
    ]


def test_q1_without_readable_tables_says_the_comparison_is_impossible(
    base: Tables,
) -> None:
    _result("2000-01-05_ffffffffffff", {"commit": "autre"})
    at = _app(_q1)
    assert not at.exception
    assert len(at.warning) == 1
    assert at.warning[0].value.startswith("Comparaison impossible")
    assert len(_iframes(at)) == 1


def test_q1_without_figure_is_an_error(base: Tables) -> None:
    tables = _written(base)
    _result("2000-01-05_ffffffffffff", _as_json(tables), figure=False)
    at = _app(_q1)
    assert not at.exception
    assert [error.value for error in at.error] == [
        "figure.html manque dans resultats/Q1/2000-01-05_ffffffffffff/."
    ]
    assert not at.info
    assert not _iframes(at)


def test_q1_with_only_unreadable_results_counts_them() -> None:
    _result("2000-01-05_ffffffffffff", {}, generated="2030-01-05")
    at = _app(_q1)
    assert not at.exception
    assert [info.value for info in at.info] == [
        "Aucun résultat de Q1 dans resultats/Q1/ : lancer just q1."
    ]
    assert [caption.value for caption in at.caption] == [UNREADABLE_1]


def test_q1_counts_the_unreadable_beside_a_readable_result(base: Tables) -> None:
    tables = _written(base)
    _result("2000-01-05_ffffffffffff", _as_json(tables))
    _result("2000-01-06_eeeeeeeeeeee", {}, generated="2030-01-06")
    at = _app(_q1)
    assert not at.exception
    assert UNREADABLE_1 in [caption.value for caption in at.caption]
    assert len(_iframes(at)) == 1


def test_mixed_tables_show_the_error_of_read_tables(base: Tables) -> None:
    tables = _written(base, climbs=False)
    other = data_dir() / "autres"
    write_world(other, _other(tables))
    target = data_dir() / parquet.PROCESSED_DIR / parquet.DAYS_FILE
    shutil.copy(other / parquet.PROCESSED_DIR / parquet.DAYS_FILE, target)
    with pytest.raises(parquet.ProcessedError) as raised:
        parquet.read_tables(data_dir())
    at = _app(_recovery)
    assert not at.exception
    assert [error.value for error in at.error] == [str(raised.value)]
    assert not at.get("vega_lite_chart")
    q1 = _app(_q1)
    assert not q1.exception


def _files(root: Path) -> dict[str, tuple[int, int]]:
    return {
        path.relative_to(root).as_posix(): (
            path.stat().st_size,
            path.stat().st_mtime_ns,
        )
        for path in sorted(root.rglob("*"))
    }


def test_the_page_writes_nothing_under_the_data_dir(base: Tables) -> None:
    tables = _written(base, climbs=False)
    _result("2000-01-05_ffffffffffff", _as_json(tables))
    before = _files(data_dir())
    at = _app(_recovery)
    at.sidebar.radio(key=CHOICE_WIDGET).set_value("tout").run()
    assert not at.exception
    q1 = _app(_q1)
    assert not q1.exception
    assert _files(data_dir()) == before


# Correctifs de la PR AN2-3, lot 1 : les règles qu'aucun test ne tenait.

CHARTS_FILE = Path(__file__).parent / "fixtures" / "recovery_charts.json"


def test_the_whole_charts_are_their_written_form(base: Tables) -> None:
    """Les graphiques entiers : pour la vue de toute la table du monde inventé, et
    pour la vue d'une table sans ligne, ``page_specs(view)`` puis
    ``garmin_spec(view)``, données comprises, chacun comparé entier à sa forme écrite
    dans ``fixtures/recovery_charts.json`` (ils sont déjà des dictionnaires JSON : la
    conversion se borne à l'aller-retour JSON). Une table sans ligne n'appelle aucun
    graphique dans la page : sa forme se tire de ces fonctions.

    Le fichier a été tiré une fois du code de la PR AN2-3 (tête ``7cebef4``), par un
    script hors du dépôt, puis relu contre U1 à U13 de l'annexe A et le § 7 du brief
    avant d'être figé. Un écart futur se relit contre l'annexe A avant de toucher au
    fichier : le fichier ne se retire pas pour faire passer le test."""
    written = json.loads(CHARTS_FILE.read_text(encoding="utf-8"))
    whole = _view(base, whole=True)
    nothing = _view(base, whole=True, rows=())
    for key, view in (("toute", whole), ("vide", nothing)):
        charts = json.loads(json.dumps(_charts(view), ensure_ascii=False))
        assert len(charts) == len(written[key]), key
        for chart, form in zip(charts, written[key], strict=True):
            assert chart == form, (key, form["title"]["text"])


def test_the_q1_page_reads_the_tables_through_the_cache(
    base: Tables, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Q2 : la page « Q1 » lit la provenance actuelle par le cache des tables."""
    tables = _written(base)
    _result("2000-01-05_ffffffffffff", _as_json(tables))
    reads: list[Path] = []
    read = parquet.read_tables

    def counted(folder: Path) -> Tables:
        reads.append(folder)
        return read(folder)

    monkeypatch.setattr(parquet, "read_tables", counted)
    at = _app(_q1)
    at.run()
    assert not at.exception
    assert len(reads) == 1


def test_the_cache_keeps_one_entry(
    base: Tables, monkeypatch: pytest.MonkeyPatch
) -> None:
    """U14 : le cache garde une seule entrée (``max_entries`` vaut 1) : les tables
    d'un dossier, puis d'un autre, puis du premier, se lisent trois fois."""
    from mountain_perf.ui.piste import cached_tables

    first, second = data_dir() / "premieres", data_dir() / "secondes"
    tables = _written(base, first)
    write_world(second, _other(tables))
    reads: list[Path] = []
    read = parquet.read_tables

    def counted(folder: Path) -> Tables:
        reads.append(folder)
        return read(folder)

    monkeypatch.setattr(parquet, "read_tables", counted)
    cached_tables(first)
    cached_tables(first)
    assert reads == [first]
    cached_tables(second)
    cached_tables(first)
    assert reads == [first, second, first]


def test_the_pages_write_nothing_in_an_empty_data_dir() -> None:
    """U16, sur un dossier de données vide (ni ``processed/``, ni ``resultats/``) :
    les deux pages ouvertes, rien n'y apparaît."""
    assert not any(data_dir().iterdir())
    before = _files(data_dir())
    at = _app(_recovery)
    assert not at.exception
    q1 = _app(_q1)
    assert not q1.exception
    assert _files(data_dir()) == before
    assert not (data_dir() / RESULTS_DIR).exists()


def test_the_recovery_page_says_what_the_annex_says(base: Tables) -> None:
    """U15 : le titre, la Fenêtre, les légendes, en toutes lettres."""
    _written(base, climbs=False)
    at = _app(_recovery)
    assert not at.exception
    assert [title.value for title in at.title] == ["Récupération"]
    radio = at.sidebar.radio(key=CHOICE_WIDGET)
    assert radio.label == "Fenêtre"
    assert radio.options == [
        "28 jours",
        "56 jours",
        "90 jours",
        "tout l'historique",
        "plage",
    ]
    assert radio.proto.horizontal is True
    captions = [caption.value for caption in at.caption]
    assert captions == [
        "Données au 21/05/2000 à 21 h 15 (heure de Paris). Exploratoire : aucune "
        "alerte, aucun verdict.",
        "Du 27/03/2000 au 21/05/2000.",
        "Mesures : point plein, admis dans la normale ; point creux, valeur écartée "
        "(la raison au survol) ; triangle, valeur écartée hors de l'échelle, posée au "
        "bord ; trait gris en pied, pas de valeur. Normale : trait plein, en pointillé "
        "quand sa fenêtre mêle l'avant et l'après d'une rupture (trait vertical) ou "
        "d'un jour incertain (fond gris) ; un repère et un trait vertical seuls : une "
        "normale isolée (un seul jour de son segment sur la Fenêtre). Sur la SpO2 "
        "de la nuit, un trait gris sur toute la hauteur marque aussi chaque nuit sans "
        "valeur, et le titre en donne le compte.",
        "Charge : point plein, la somme des charges selon Garmin ; point creux, une "
        "charge minorée (des activités du jour sont sans charge) ; trait gris en "
        "pied, aucune activité du jour n'en a.",
        "Plage habituelle : médiane ± 1 écart robuste des jours valides parmi les 28 "
        "précédents (n jours : au survol). Environ un jour ordinaire sur trois en "
        "sort. Ce n'est pas un intervalle de confiance ; en sortir n'est pas une "
        "alerte.",
        "La normale suit un changement durable en deux semaines environ. Aucune bande "
        "simultanée n'est calculée : ne pas y lire une tendance.",
    ]


def test_the_q1_page_title_frame_and_unknown_warning(
    base: Tables, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Q1, Q6 : le titre « Q1 » ; le cadre de la figure (le texte de ``figure.html``,
    hauteur 1100, défilement) ; la phrase de ``MATCH_TEXTS["unknown"]`` en toutes
    lettres. La hauteur ne se lit pas dans l'arbre d'``AppTest`` : l'appel à
    ``components.html`` est enregistré."""
    import streamlit.components.v1 as components

    _result("2000-01-05_ffffffffffff", {"commit": "autre"})
    frames: list[tuple[tuple[object, ...], dict[str, object]]] = []

    def recorded(*args: object, **kwargs: object) -> None:
        frames.append((args, kwargs))

    monkeypatch.setattr(components, "html", recorded)
    at = _app(_q1)
    assert not at.exception
    assert [title.value for title in at.title] == ["Q1"]
    assert [warning.value for warning in at.warning] == [
        "Comparaison impossible : les tables actuelles ne se relisent pas. La figure "
        "est celle du dernier just q1."
    ]
    assert frames == [(("<p>figure</p>",), {"height": 1100, "scrolling": True})]


# AN3-5 : les nuits sans SpO2 visibles (§ 7 du brief), S1 à S5. Des panneaux inventés,
# passés à ``measure_spec`` ; S3 lit aussi les panneaux du monde inventé.

SPO2_TITLE = "SpO2 de la nuit (%)"
MISSING_SUFFIX = "-nuits-sans-valeur"
NEW_SENTENCE = (
    " Sur la SpO2 de la nuit, un trait gris sur toute la hauteur marque aussi chaque "
    "nuit sans valeur, et le titre en donne le compte."
)


def _point(day: int, mark: str) -> dict[str, Any]:
    return {
        "midi": f"2000-02-{day:02d}T12:00:00",
        "marque": mark,
        "hors": None,
        "y": None if mark == "pied" else 95.0,
    }


def _panel(
    marks: Sequence[str],
    *,
    measure: NormalMeasure = NormalMeasure.NIGHT_SPO2,
    empty: bool = False,
) -> MeasurePanel:
    """Un panneau inventé : un point par jour, à partir du 1er février 2000."""
    points = tuple(_point(i + 1, mark) for i, mark in enumerate(marks))
    normal = (
        {
            "midi": "2000-02-01T12:00:00",
            "normale": 95.0,
            "bas": 94.0,
            "haut": 96.0,
            "suite": 0,
            "trait": "plein",
        },
    )
    return MeasurePanel(
        measure=measure,
        title=SPO2_TITLE,
        unit="%",
        points=points,
        normal_lines=() if empty else normal,
        isolated=(),
        ruptures=(),
        domain=None if empty else (90.0, 99.0),
    )


def _fake_view(uncertain: bool = True) -> Any:
    return SimpleNamespace(
        x_domain=("2000-02-01T00:00:00", "2000-02-10T00:00:00"),
        uncertain=(
            ({"debut": "2000-02-02T00:00:00", "fin": "2000-02-03T00:00:00"},)
            if uncertain
            else ()
        ),
    )


MARKS_3 = ["plein", "pied", "creux", "pied", "plein", "pied", "plein"]


def test_s1_the_nights_without_value_on_the_spo2_panel() -> None:
    chart = measure_spec(_fake_view(), _panel(MARKS_3))
    names = [layer["name"] for layer in chart["layer"]]
    assert names[:3] == [
        "night_spo2-incertains",
        "night_spo2-nuits-sans-valeur",
        "night_spo2-plage",
    ]
    assert names.index("night_spo2-nuits-sans-valeur") < names.index(
        "night_spo2-valeurs-pleines"
    )
    (layer,) = _named(chart, MISSING_SUFFIX)
    assert [record["midi"] for record in layer["data"]["values"]] == [
        "2000-02-02T12:00:00",
        "2000-02-04T12:00:00",
        "2000-02-06T12:00:00",
    ]
    assert layer["mark"] == {"type": "rule", "color": COLORS["pied"], "opacity": 0.35}
    assert set(layer["encoding"]) == {"x", "tooltip"}
    assert layer["encoding"]["x"]["field"] == "midi"
    assert layer["encoding"]["x"]["type"] == "temporal"
    (foot,) = _named(chart, "-valeurs-en-pied")
    assert layer["data"] == foot["data"]
    assert layer["encoding"]["tooltip"] == foot["encoding"]["tooltip"]
    assert chart["title"]["text"] == (
        "SpO2 de la nuit (%) ; 3 nuits sans valeur sur la Fenêtre"
    )


def test_s1_without_uncertain_day_the_layer_is_first() -> None:
    chart = measure_spec(_fake_view(uncertain=False), _panel(MARKS_3))
    assert chart["layer"][0]["name"] == "night_spo2-nuits-sans-valeur"


def test_s1_bis_one_night_without_value() -> None:
    chart = measure_spec(_fake_view(), _panel(["plein", "pied", "plein"]))
    assert chart["title"]["text"] == (
        "SpO2 de la nuit (%) ; 1 nuit sans valeur sur la Fenêtre"
    )
    (layer,) = _named(chart, MISSING_SUFFIX)
    assert len(layer["data"]["values"]) == 1


def test_s2_without_missing_night_nothing_changes() -> None:
    chart = measure_spec(_fake_view(), _panel(["plein", "creux", "plein"]))
    assert not _named(chart, MISSING_SUFFIX)
    assert chart["title"]["text"] == SPO2_TITLE


def test_s3_the_other_panels_are_unchanged(base: Tables) -> None:
    for measure in NormalMeasure:
        if measure is NormalMeasure.NIGHT_SPO2:
            continue
        chart = measure_spec(_fake_view(), _panel(MARKS_3, measure=measure))
        assert not _named(chart, MISSING_SUFFIX), measure
        assert chart["title"]["text"] == SPO2_TITLE, measure
    for whole in (False, True):
        view = _view(base, whole=whole)
        for panel, chart in zip(view.panels, page_specs(view)[1:7], strict=True):
            missing = _named(chart, MISSING_SUFFIX)
            if panel.measure is NormalMeasure.NIGHT_SPO2:
                continue
            assert not missing, panel.measure
            assert chart["title"]["text"] == panel.title


def test_s4_the_caption_says_it() -> None:
    assert MEASURES_CAPTION.endswith(NEW_SENTENCE)


def test_s5_an_empty_spo2_panel_counts_without_a_layer() -> None:
    chart = measure_spec(_fake_view(), _panel(["pied", "pied"], empty=True))
    assert not _named(chart, MISSING_SUFFIX)
    assert chart["title"]["text"] == (
        "SpO2 de la nuit (%) ; 2 nuits sans valeur sur la Fenêtre"
    )
    assert _sentence(chart) == (
        "SpO2 de la nuit (%) : aucune valeur ni normale sur la Fenêtre"
    )
