"""Les outils communs aux pages de la piste analyse : la lecture des tables de
``processed/``, gardée en mémoire (``docs/decisions/0016``, section AN2-3, « Le
cache »), le contrôle de la Fenêtre (``docs/decisions/0019``, section AN4-1) et les
réglages de la montée (``docs/decisions/0016``, section AN4-2b).

Un contrôle garde son choix dans des clés de session à part, recopiées à chaque
changement : Streamlit efface l'état d'un contrôle absent de la page affichée. Les
bornes se calculent dans ``mountain_perf.analyse.window`` (règle 7 de ``CLAUDE.md``).

``mountain_perf.analyse`` ne s'importe que dans les fonctions
(``tests/test_ui_imports.py``, ``PISTE_PAGES``).
"""

from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path
from types import MappingProxyType
from typing import Any, Final

import streamlit as st

from mountain_perf.schemas.processed import ClimbRegime

WINDOW_KEY: Final = "piste.fenetre"
"""La clé à part du choix de la Fenêtre : sa valeur (``"28"``, …, ``"plage"``)."""

RANGE_FIRST_KEY: Final = "piste.fenetre.du"
"""La clé à part du premier jour de la plage (une date)."""

RANGE_LAST_KEY: Final = "piste.fenetre.au"
"""La clé à part du dernier jour de la plage (une date)."""

CHOICE_WIDGET: Final = "piste.fenetre.choix"
"""La clé du contrôle du choix ; jamais écrite par le code."""

FIRST_WIDGET: Final = "piste.fenetre.choix_du"
"""La clé du contrôle du premier jour de la plage ; jamais écrite par le code."""

LAST_WIDGET: Final = "piste.fenetre.choix_au"
"""La clé du contrôle du dernier jour de la plage ; jamais écrite par le code."""

WINDOW_LABELS: Mapping[str, str] = MappingProxyType(
    {
        "28": "28 jours",
        "56": "56 jours",
        "90": "90 jours",
        "tout": "tout l'historique",
        "plage": "plage",
    }
)
"""Le libellé de chaque choix, par sa valeur, dans l'ordre de ``WindowChoice``."""

EMPTY_RANGE: Final = (
    "La plage est vide : son premier jour vient après le second, ou elle est hors des "
    "données."
)
"""Ce que dit la page d'une plage vide."""

REGIMES_KEY: Final = "piste.montee.regimes"
"""La clé à part des régimes de la montée : un choix de ``REGIME_CHOICES``."""

SMOOTHING_KEY: Final = "piste.montee.lissage"
"""La clé à part du lissage de l'étage 3, en jours."""

INTERVAL_KEY: Final = "piste.montee.intervalle"
"""La clé à part du tracé de l'intervalle : un choix de ``INTERVAL_CHOICES``."""

HR_KEY: Final = "piste.montee.fc"
"""La clé à part de la FC de référence, en bpm ; absente tant qu'elle n'est pas
réglée."""

REGIMES_WIDGET: Final = "piste.montee.choix_regimes"
"""La clé du contrôle des régimes ; jamais écrite par le code."""

SMOOTHING_WIDGET: Final = "piste.montee.choix_lissage"
"""La clé du contrôle du lissage ; jamais écrite par le code."""

INTERVAL_WIDGET: Final = "piste.montee.choix_intervalle"
"""La clé du contrôle de l'intervalle ; jamais écrite par le code."""

HR_WIDGET: Final = "piste.montee.choix_fc"
"""Le début de la clé du contrôle de la FC, suivi de « . » et de la FC de référence
(:func:`hr_control`) ; jamais écrite par le code."""

REGIME_CHOICES: Final = ("longues et intermédiaires", "longues seules")
"""Les choix de régimes de la montée ; le premier par défaut."""

INTERVAL_CHOICES: Final = ("bande", "pointillés")
"""Les tracés de l'intervalle à 95 % ; le premier par défaut."""

HR_RANGE_BPM: Final = (80.0, 200.0)
"""Les bornes du contrôle de la FC de référence, en bpm."""

HR_STEP_BPM: Final = 5.0
"""Le pas du contrôle de la FC de référence, en bpm."""


def _read(data: Path, key: bytes) -> Any:
    """La lecture des tables, sous la clé de leur provenance ; ``read_tables`` résolu
    à l'appel."""
    from mountain_perf.analyse import parquet

    del key  # la clé ne sert qu'au cache
    return parquet.read_tables(data)


_cached_read = st.cache_resource(max_entries=1, show_spinner="Lecture des tables…")(
    _read
)
"""La lecture gardée en mémoire tant que le dossier et la clé ne changent pas ;
``st.cache_resource`` appliqué par un appel, sans décorateur (``mypy`` sans l'extra
``tableau``)."""


def cached_tables(data: Path) -> Any:
    """Les tables de ``data/processed/``, gardées en mémoire tant que leur provenance
    ne change pas ; sans clé (``tables_key`` rend ``None``), la lecture directe, qui
    lève comme ``read_tables``."""
    from mountain_perf.analyse import parquet

    key = parquet.tables_key(data)
    if key is None:
        return parquet.read_tables(data)
    return _cached_read(data, key)


def _copy(widget: str, kept: str) -> None:
    """Recopie la valeur du contrôle ``widget`` dans sa clé à part ``kept``."""
    st.session_state[kept] = st.session_state[widget]


def window_control(span: Any) -> Any:
    """Le contrôle de la Fenêtre, dans la barre latérale, sur l'étendue des données
    ``span`` : le choix, puis, pour une plage, ses deux jours (sans bornes : c'est
    ``date_range`` qui les ramène à l'étendue) ; chacun lu dans sa clé à part, et
    recopié dans elle à chaque changement. Rend la Fenêtre, ``None`` pour une plage
    vide."""
    from mountain_perf.analyse.window import (
        DEFAULT_CHOICE,
        DEFAULT_DAYS,
        WindowChoice,
        chosen_window,
        last_days,
    )

    options = tuple(choice.value for choice in WindowChoice)
    kept = st.session_state.get(WINDOW_KEY)
    index = options.index(kept if kept in options else DEFAULT_CHOICE.value)
    first: Any = None
    last: Any = None
    with st.sidebar:
        choice = st.radio(
            "Fenêtre",
            options,
            index=index,
            format_func=WINDOW_LABELS.__getitem__,
            key=CHOICE_WIDGET,
            horizontal=True,
            on_change=_copy,
            args=(CHOICE_WIDGET, WINDOW_KEY),
        )
        if choice == WindowChoice.RANGE.value:
            default = last_days(span, DEFAULT_DAYS)
            first = st.date_input(
                "Du",
                value=st.session_state.get(RANGE_FIRST_KEY, default.first),
                format="DD/MM/YYYY",
                key=FIRST_WIDGET,
                on_change=_copy,
                args=(FIRST_WIDGET, RANGE_FIRST_KEY),
            )
            last = st.date_input(
                "Au",
                value=st.session_state.get(RANGE_LAST_KEY, default.last),
                format="DD/MM/YYYY",
                key=LAST_WIDGET,
                on_change=_copy,
                args=(LAST_WIDGET, RANGE_LAST_KEY),
            )
    return chosen_window(span, WindowChoice(choice), first, last)


def _kept_radio(
    label: str, options: tuple[Any, ...], default: Any, widget: str, key: str
) -> Any:
    """Un choix parmi ``options``, lu dans sa clé à part ``key`` (``default`` sans elle,
    ou si elle porte autre chose), recopié dans elle à chaque changement."""
    kept = st.session_state.get(key)
    return st.radio(
        label,
        options,
        index=options.index(kept if kept in options else default),
        key=widget,
        horizontal=True,
        on_change=_copy,
        args=(widget, key),
    )


def ascent_controls() -> tuple[tuple[ClimbRegime, ...], int, bool]:
    """Les réglages de la montée, dans la barre latérale, sous la Fenêtre : les régimes
    gardés, le lissage de l'étage 3 en jours, et si l'intervalle se trace en bande."""
    from mountain_perf.analyse.ascent.parameters import (
        ASCENT_REGIMES,
        DEFAULT_N_DAYS,
        N_DAYS_CHOICES,
    )

    both, _ = REGIME_CHOICES
    band, _ = INTERVAL_CHOICES
    with st.sidebar:
        st.subheader("La montée")
        regimes = _kept_radio(
            "Régimes", REGIME_CHOICES, both, REGIMES_WIDGET, REGIMES_KEY
        )
        n_days = _kept_radio(
            "Lissage (jours)",
            N_DAYS_CHOICES,
            DEFAULT_N_DAYS,
            SMOOTHING_WIDGET,
            SMOOTHING_KEY,
        )
        interval = _kept_radio(
            "Intervalle à 95 %", INTERVAL_CHOICES, band, INTERVAL_WIDGET, INTERVAL_KEY
        )
    kept = ASCENT_REGIMES if regimes == both else (ClimbRegime.LONG_CLIMB,)
    return kept, int(n_days), interval == band


def hr_control(default: float) -> float:
    """La FC de référence affichée, en bpm, dans la barre latérale : la valeur réglée,
    gardée quand les régimes changent ; sinon ``default``, ramenée aux bornes.

    La clé du contrôle porte la FC de référence : Streamlit identifie un contrôle par sa
    seule clé et ignore un ``value`` qui change ensuite ; sans elle, une FC jamais
    réglée resterait à l'ancienne référence quand les régimes la changent."""
    low, high = HR_RANGE_BPM
    reference = min(max(default, low), high)
    widget = f"{HR_WIDGET}.{round(reference)}"
    with st.sidebar:
        value = st.number_input(
            "FC de référence (bpm)",
            min_value=low,
            max_value=high,
            value=st.session_state.get(HR_KEY, reference),
            step=HR_STEP_BPM,
            format="%.0f",
            key=widget,
            on_change=_copy,
            args=(widget, HR_KEY),
        )
    return float(value)
