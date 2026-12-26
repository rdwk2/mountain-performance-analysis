"""La page « Montée » (AN4-2b, ``docs/decisions/0024``, section AN4-2b) : le modèle de
la montée sur la Fenêtre choisie dans la barre latérale (``mountain_perf.ui.piste``),
sans rien calculer (règle 7 de ``CLAUDE.md``) — la VAM à FC égale au fil des jours (G1),
la VAM selon la FC (G2), ce qui change avec l'altitude (G6).

La vue vient de ``mountain_perf.analyse.ascent.view`` ; ce module n'écrit que les
descriptions Vega-Lite et la mise en page. L'étage 1 et les tranches d'altitude restent
en mémoire tant que la provenance des tables et les régimes ne changent pas ; le reste
se refait à chaque affichage. ``mountain_perf.analyse`` ne s'importe que dans les
fonctions (``tests/test_ui_imports.py``, ``PISTE_PAGES``).

Le rendu suit ce que la page « récupération » a appris (sa docstring) : un graphique par
panneau, sans ``vconcat`` ; ``autosize`` en ``fit-x`` ; des noms de couche uniques sur
la page ; le schéma Vega-Lite v6 ; le domaine des dates sur la première couche datée
seulement ; aucune couche sans donnée. Et : une courbe relie les deux bords d'un jour
absent, d'où ``suite`` dans le ``detail`` des couches de G1 ; l'échelle d'un trait écrit
son domaine entier, sinon une seule valeur présente se trace en plein.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import date
from pathlib import Path
from typing import Any, Final

import streamlit as st

from mountain_perf.ui.components import data_folder
from mountain_perf.ui.piste import (
    EMPTY_RANGE,
    ascent_controls,
    cached_tables,
    hr_control,
    window_control,
)

COLORS: dict[str, str] = {
    "courbe": "#4e79a7",
    "rupture": "#b07aa1",
    "tranche": "#9c755f",
    "point": "#bab0ac",
    "proportionnelle": "#9d9d9d",
    "texte": "#9d9d9d",
}
"""Les couleurs des marques."""

TREND_COLORS: dict[str, str] = {
    "hausse": "#4a8bd6",
    "baisse": "#f28e2b",
    "neutre": "#9d9d9d",
}
"""La couleur de la courbe de G2, par l'état de la tendance."""

HEIGHT: Final = 280
"""La hauteur d'un graphique, en pixels."""

Y_AXIS_EXTENT: Final = 48
"""La marge de l'axe des valeurs, la même sur chaque graphique."""

AUTOSIZE: dict[str, str] = {"type": "fit-x", "contains": "padding"}
LOCALE: dict[str, Any] = {
    "number": {
        "decimal": ",",
        "thousands": "\N{NARROW NO-BREAK SPACE}",
        "grouping": [3],
        "currency": ["", "\N{NO-BREAK SPACE}\N{EURO SIGN}"],
    }
}
"""La virgule décimale, des espaces fines insécables entre les milliers."""

NO_CLIMB: Final = "Aucune montée dans la Fenêtre"
NOTHING_TO_DRAW: Final = (
    "Rien à tracer : ni droite, ni tranche, ni sortie à deux montées ou plus dans la "
    "Fenêtre"
)

_SCHEMA = "https://vega.github.io/schema/vega-lite/v6.json"
_VAM = "VAM (m/h)"
_DASH = {"domain": ["plein", "pointillé"], "range": [[1, 0], [5, 4]]}
_SHAPES = {
    "domain": ["longue", "intermédiaire"],
    "range": ["circle", "triangle-up"],
}
_BOUND_DASH = [2, 3]
_OPACITY = 0.2

type Layer = dict[str, Any]


def _number(field: str, title: str) -> dict[str, str]:
    """Un nombre d'une infobulle, à l'entier."""
    return {"field": field, "type": "quantitative", "format": ".0f", "title": title}


_POINT_TOOLTIP: list[dict[str, str]] = [
    {"field": "Jour", "type": "nominal"},
    _number("vam", "VAM mesurée (m/h)"),
    _number("ramenee", "VAM ramenée (m/h)"),
    _number("fc_bpm", "FC (bpm)"),
    _number("dplus_m", "D+ (m)"),
    _number("altitude_m", "Altitude (m)"),
    {"field": "regime", "type": "nominal", "title": "Régime"},
]
"""Le survol d'un point de G1 et de G2."""

_G6_TOOLTIP: list[dict[str, str]] = [
    {"field": "Jour", "type": "nominal"},
    {"field": "sortie", "type": "nominal", "title": "Sortie"},
    _number("altitude_m", "Altitude (m)"),
    _number("vam", "VAM, l'effet de la sortie retiré (m/h)"),
]
"""Le survol d'un point de G6."""


def _layer(
    name: str,
    records: Sequence[Mapping[str, Any]],
    mark: dict[str, Any],
    encoding: dict[str, Any],
    transform: Sequence[dict[str, Any]] = (),
) -> Layer | None:
    """Une couche ; ``None`` sans donnée (aucune couche vide n'est émise)."""
    if not records:
        return None
    layer: Layer = {
        "name": name,
        "data": {"values": [dict(record) for record in records]},
        "mark": mark,
        "encoding": encoding,
    }
    if transform:
        layer["transform"] = list(transform)
    return layer


def _x_day() -> dict[str, Any]:
    """L'axe des dates, sans domaine (posé par :func:`g1_spec`)."""
    return {
        "field": "jour",
        "type": "temporal",
        "scale": {"type": "utc"},
        "axis": {"title": None, "format": "%d/%m", "grid": True},
    }


def _x(field: str, title: str) -> dict[str, Any]:
    return {
        "field": field,
        "type": "quantitative",
        "scale": {"zero": False},
        "axis": {"title": title},
    }


def _y(field: str) -> dict[str, Any]:
    """L'axe des VAM, sans zéro."""
    return {
        "field": field,
        "type": "quantitative",
        "scale": {"zero": False},
        "axis": {
            "title": _VAM,
            "minExtent": Y_AXIS_EXTENT,
            "maxExtent": Y_AXIS_EXTENT,
        },
    }


def _detail(*fields: str) -> list[dict[str, str]]:
    return [{"field": field, "type": "nominal"} for field in fields]


def _interval(
    prefix: str,
    records: Sequence[Mapping[str, Any]],
    x: dict[str, Any],
    color: str,
    *,
    band: bool,
    detail: Sequence[str] = (),
) -> Layer | None:
    """L'intervalle à 95 % : une bande (``<préfixe>-bande``), ou ses deux bornes en
    pointillés dans une seule couche (``<préfixe>-bornes``)."""
    if band:
        encoding: dict[str, Any] = {"x": x, "y": _y("bas"), "y2": {"field": "haut"}}
        if detail:
            encoding["detail"] = _detail(*detail)
        mark = {"type": "area", "color": color, "opacity": _OPACITY}
        return _layer(f"{prefix}-bande", records, mark, encoding)
    return _layer(
        f"{prefix}-bornes",
        records,
        {"type": "line", "color": color, "strokeWidth": 1, "strokeDash": _BOUND_DASH},
        {"x": x, "y": _y("valeur"), "detail": _detail(*detail, "borne")},
        [{"fold": ["bas", "haut"], "as": ["borne", "valeur"]}],
    )


def _empty(prefix: str, sentence: str) -> list[Layer | None]:
    """Les deux couches d'un graphique vide : l'axe, invisible, qui garde la marge,
    puis la phrase."""
    datum = [{"vide": 0}]
    axis = {
        "title": None,
        "minExtent": Y_AXIS_EXTENT,
        "maxExtent": Y_AXIS_EXTENT,
        "labels": False,
        "ticks": False,
        "domain": False,
        "grid": False,
    }
    return [
        _layer(
            f"{prefix}-axe-vide",
            datum,
            {"type": "point", "color": COLORS["texte"], "opacity": 0},
            {"y": {"field": "vide", "type": "quantitative", "axis": axis}},
        ),
        _layer(
            f"{prefix}-vide",
            datum,
            {
                "type": "text",
                "align": "left",
                "baseline": "middle",
                "color": COLORS["texte"],
            },
            {
                "x": {"value": 4},
                "y": {"value": HEIGHT / 2},
                "text": {"value": sentence},
            },
        ),
    ]


def _chart(
    prefix: str, layers: Sequence[Layer | None], empty_sentence: str
) -> dict[str, Any]:
    """Un graphique autonome : ses couches non vides, ou le graphique vide."""
    kept = [layer for layer in layers if layer is not None]
    if not kept:
        kept = [layer for layer in _empty(prefix, empty_sentence) if layer is not None]
    return {
        "$schema": _SCHEMA,
        "autosize": dict(AUTOSIZE),
        "config": {"locale": LOCALE},
        "width": "container",
        "height": HEIGHT,
        "layer": kept,
    }


def _with_day(records: Sequence[Mapping[str, Any]]) -> list[dict[str, Any]]:
    """Les enregistrements, leur jour écrit en plus « JJ/MM/AAAA » pour le survol."""
    return [
        {**record, "Jour": f"{date.fromisoformat(record['jour']):%d/%m/%Y}"}
        for record in records
    ]


def _centre(days: Sequence[Mapping[str, Any]]) -> list[dict[str, Any]]:
    """La courbe du centre et son ``trait`` : pointillé après la dernière sortie. Le
    jour de la dernière sortie est répété en pointillé, pour que la courbe ne se coupe
    pas ; pas de jonction s'il est hors de la Fenêtre."""
    solid = [{**day, "trait": "plein"} for day in days if not day["provisoire"]]
    dashed = [{**day, "trait": "pointillé"} for day in days if day["provisoire"]]
    if solid and dashed:
        dashed.insert(0, {**solid[-1], "trait": "pointillé"})
    return solid + dashed


def g1_spec(view: Any, *, band: bool) -> dict[str, Any]:
    """G1 : la VAM à FC égale, au fil des jours."""
    color = COLORS["courbe"]
    centre = [day for day in view.g1_days if day["fc"] == "ref"]
    others = [day for day in view.g1_days if day["fc"] != "ref"]
    layers = [
        _interval("g1", centre, _x_day(), color, band=band, detail=("suite",)),
        _layer(
            "g1-centre",
            _centre(centre),
            {"type": "line", "color": color},
            {
                "x": _x_day(),
                "y": _y("vam"),
                "detail": _detail("suite"),
                "strokeDash": {
                    "field": "trait",
                    "type": "nominal",
                    "scale": _DASH,
                    "legend": None,
                },
            },
        ),
        _layer(
            "g1-autres-fc",
            others,
            {"type": "line", "color": color, "strokeWidth": 1},
            {
                "x": _x_day(),
                "y": _y("vam"),
                "detail": _detail("suite", "fc"),
                "tooltip": [_number("fc_bpm", "FC (bpm)")],
            },
        ),
        _layer(
            "g1-points",
            _with_day(view.points),
            {"type": "point", "filled": True, "size": 60},
            {
                "x": _x_day(),
                "y": _y("vam"),
                "color": {
                    "field": "fc_bpm",
                    "type": "quantitative",
                    "scale": {"scheme": "purples", "zero": False},
                    "legend": {"title": "FC (bpm)"},
                },
                "shape": {
                    "field": "regime",
                    "type": "nominal",
                    "scale": _SHAPES,
                    "legend": {"title": "Régime"},
                },
                "tooltip": _POINT_TOOLTIP,
            },
        ),
        _layer(
            "g1-ruptures",
            _with_day(view.g1_ruptures),
            {"type": "rule", "color": COLORS["rupture"]},
            {"x": _x_day(), "tooltip": [{"field": "Jour", "type": "nominal"}]},
        ),
    ]
    first = next((layer for layer in layers if layer is not None), None)
    if first is not None:
        first["encoding"]["x"]["scale"]["domain"] = [
            f"{view.window.first.isoformat()}T00:00:00Z",
            f"{view.window.last.isoformat()}T23:59:59Z",
        ]
    return _chart("g1", layers, NO_CLIMB)


def g2_spec(view: Any, *, band: bool) -> dict[str, Any]:
    """G2 : la VAM selon la FC, la courbe de la couleur de la tendance."""
    color = TREND_COLORS[view.g2_colour]
    x = _x("fc_bpm", "FC (bpm)")
    layers = [
        _interval("g2", view.g2_curve, x, color, band=band),
        _layer(
            "g2-courbe",
            view.g2_curve,
            {"type": "line", "color": color},
            {"x": x, "y": _y("vam")},
        ),
        _layer(
            "g2-proportionnelle",
            view.g2_curve,
            {"type": "line", "color": COLORS["proportionnelle"], "strokeDash": [6, 4]},
            {"x": x, "y": _y("proportionnelle")},
        ),
        _layer(
            "g2-points",
            _with_day(view.points),
            {"type": "point", "filled": True, "color": COLORS["point"]},
            {
                "x": x,
                "y": _y("vam"),
                "size": {
                    "field": "dplus_m",
                    "type": "quantitative",
                    "legend": {"title": "D+ (m)"},
                },
                "tooltip": _POINT_TOOLTIP,
            },
        ),
    ]
    return _chart("g2", layers, NO_CLIMB)


def g6_spec(view: Any, *, band: bool) -> dict[str, Any]:
    """G6 : la VAM selon l'altitude, la droite, les tranches et les montées."""
    title = "Altitude (m)"
    x = _x("altitude_m", title)
    layers = [
        _interval("g6", view.g6_line, x, COLORS["courbe"], band=band),
        _layer(
            "g6-droite",
            view.g6_line,
            {"type": "line", "color": COLORS["courbe"]},
            {"x": x, "y": _y("vam")},
        ),
        _layer(
            "g6-tranches",
            view.g6_steps,
            {"type": "rule", "color": COLORS["tranche"], "strokeWidth": 3},
            {
                "x": _x("bas_m", title),
                "x2": {"field": "haut_m"},
                "y": _y("vam"),
                "tooltip": [
                    _number("vam", _VAM),
                    _number("montees", "Montées"),
                    _number("sorties", "Sorties"),
                ],
            },
        ),
        _layer(
            "g6-intervalles",
            [step for step in view.g6_steps if not step["reference"]],
            {"type": "rule", "color": COLORS["tranche"]},
            {
                "x": _x("milieu_m", title),
                "y": _y("vam_bas"),
                "y2": {"field": "vam_haut"},
            },
            [{"calculate": "(datum.bas_m + datum.haut_m) / 2", "as": "milieu_m"}],
        ),
        _layer(
            "g6-points",
            _with_day(view.g6_points),
            {"type": "point", "filled": True, "color": COLORS["point"]},
            {"x": x, "y": _y("vam"), "tooltip": _G6_TOOLTIP},
        ),
    ]
    return _chart("g6", layers, NOTHING_TO_DRAW)


def _stage_one(
    data: Path, key: bytes | None, regimes: tuple[str, ...]
) -> tuple[Any, Any, Any, Any]:
    """La sélection, les références, l'étage 1 et les tranches d'altitude des tables de
    ``data`` : ``(selection, références ou Unavailable, étage 1, Unavailable ou None,
    tranches, Unavailable ou None)`` ; ``None`` pour ce que le refus d'avant empêche.
    Les fonctions se résolvent à l'appel."""
    from mountain_perf.analyse.ascent.altitude import altitude_steps
    from mountain_perf.analyse.ascent.references import references
    from mountain_perf.analyse.ascent.selection import select_climbs
    from mountain_perf.analyse.ascent.states import Unavailable
    from mountain_perf.analyse.ascent.structure import fit_structure
    from mountain_perf.analyse.window import data_span
    from mountain_perf.schemas.processed import ClimbRegime

    del key  # la clé ne sert qu'au cache
    tables = cached_tables(data)
    span = data_span(tables.days, tables.climbs)
    assert span is not None  # la page s'arrête avant, sans montée
    selection = select_climbs(tables, tuple(ClimbRegime(v) for v in regimes))
    refs = references(selection.climbs, span.last)
    if isinstance(refs, Unavailable):
        return selection, refs, None, None
    structure = fit_structure(selection.climbs, refs)
    if isinstance(structure, Unavailable):
        return selection, refs, structure, None
    return selection, refs, structure, altitude_steps(selection.climbs, structure)


_cached_stage_one = st.cache_resource(
    max_entries=2, show_spinner="Le modèle de la montée…"
)(_stage_one)
"""L'étage 1 gardé en mémoire, une entrée par choix de régimes ; ``st.cache_resource``
appliqué par un appel, sans décorateur (``mypy`` sans l'extra ``tableau``)."""


def _shown_stage_one(data: Path, regimes: tuple[str, ...]) -> tuple[Any, Any, Any, Any]:
    """L'étage 1, gardé tant que la provenance des tables et les régimes ne changent
    pas ; sans clé (``tables_key`` rend ``None``), le calcul direct."""
    from mountain_perf.analyse import parquet

    key = parquet.tables_key(data)
    if key is None:
        return _stage_one(data, key, regimes)
    return _cached_stage_one(data, key, regimes)


def _section(title: str, spec: dict[str, Any], sentences: Sequence[str]) -> None:
    """Un graphique sous son titre, puis ses phrases."""
    st.subheader(title)
    st.vega_lite_chart(spec=spec, width="stretch")
    for sentence in sentences:
        st.caption(sentence)


def montee_page() -> None:
    """La page « Montée »."""
    from mountain_perf.analyse.ascent.states import Unavailable
    from mountain_perf.analyse.ascent.view import (
        AscentSettings,
        ascent_view,
        counts_text,
        stage_one_text,
    )
    from mountain_perf.analyse.parquet import ProcessedError
    from mountain_perf.analyse.recovery import data_at
    from mountain_perf.analyse.window import data_span

    st.title("Montée")
    data = data_folder()
    if data is None:
        return
    try:
        tables = cached_tables(data)
    except (ProcessedError, FileNotFoundError) as error:
        st.error(str(error))
        return
    window: Any = None
    span = data_span(tables.days, tables.climbs)
    if span is not None:
        window = window_control(span)
    regimes, n_days, band = ascent_controls()
    st.caption(
        f"{data_at(tables.provenance)}. Exploratoire : aucune alerte, aucun verdict."
    )
    if span is None or not tables.climbs:
        st.info("La table montees n'a aucune ligne : lancer just process.")
        return
    if window is None:
        st.info(EMPTY_RANGE)
        return
    selection, refs, structure, steps = _shown_stage_one(
        data, tuple(regime.value for regime in regimes)
    )
    st.caption(counts_text(selection))
    if isinstance(refs, Unavailable):
        st.info(stage_one_text(refs, references_missing=True))
        return
    if isinstance(structure, Unavailable):
        st.info(stage_one_text(structure, references_missing=False))
        return
    settings = AscentSettings(n_days, hr_control(refs.hr_bpm), band)
    view = ascent_view(selection, structure, steps, window, span.last, settings)
    st.caption(f"Du {window.first:%d/%m/%Y} au {window.last:%d/%m/%Y}.")
    _section(
        "La VAM à FC égale, au fil des jours",
        g1_spec(view, band=band),
        view.g1_sentences,
    )
    _section("La VAM selon la FC", g2_spec(view, band=band), view.g2_sentences)
    _section(
        "Ce qui change avec l'altitude", g6_spec(view, band=band), view.g6_sentences
    )
