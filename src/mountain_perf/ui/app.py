"""Le point d'entrée de l'interface (M5, ``docs/decisions/0016``), lancé par
``just ui``.

Une page par usage : un module de ``ui/`` (jamais dans un dossier ``ui/pages/``, que
Streamlit prendrait pour ses pages), qui expose une fonction ``<nom>_page() -> None``,
déclarée par une ligne de ``PAGES``.
"""

import streamlit as st

from mountain_perf.ui.fenetre import window_page
from mountain_perf.ui.montee import montee_page
from mountain_perf.ui.projection import projection_page
from mountain_perf.ui.q1 import q1_page
from mountain_perf.ui.q2 import q2_page
from mountain_perf.ui.recuperation import recuperation_page
from mountain_perf.ui.sortie import outing_page

PAGES = [
    st.Page(projection_page, title="Projection", url_path="projection"),
    st.Page(outing_page, title="Sortie", url_path="sortie"),
    st.Page(window_page, title="La fenêtre", url_path="fenetre"),
    st.Page(recuperation_page, title="Récupération", url_path="recuperation"),
    st.Page(montee_page, title="Montée", url_path="montee"),
    st.Page(q1_page, title="Q1", url_path="q1"),
    st.Page(q2_page, title="Q2", url_path="q2"),
]

st.set_page_config(page_title="mountain-performance-analysis", layout="wide")
st.navigation(PAGES).run()
