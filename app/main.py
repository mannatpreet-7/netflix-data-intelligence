"""Netflix Data Intelligence — Streamlit entry point.

Run with::

    streamlit run app/main.py

The entrypoint is intentionally thin: it configures the page, builds the custom
navigation and delegates rendering to the page scripts. Every page draws the
shared sidebar (brand + global filters) via ``filters.render_sidebar`` so widget
state survives navigation between pages.
"""

from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

APP_DIR = Path(__file__).resolve().parent
SRC_DIR = APP_DIR.parent / "src"
for path in (APP_DIR, SRC_DIR):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

st.set_page_config(
    page_title="Netflix Data Intelligence",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        "About": (
            "**Netflix Data Intelligence** — an interactive analytics dashboard built with "
            "Python, Pandas, NumPy, Plotly and Streamlit. Data: Kaggle "
            "“Netflix Movies and TV Shows”."
        )
    },
)

from components.ui import footer, inject_css  # noqa: E402

# Screen-reader / no-JS fallback: Streamlit renders page titles automatically.
PAGES = [
    st.Page(APP_DIR / "pages" / "overview.py", title="Overview",
            icon=":material/space_dashboard:", default=True),
    st.Page(APP_DIR / "pages" / "content_analysis.py", title="Content Analysis",
            icon=":material/movie:"),
    st.Page(APP_DIR / "pages" / "genre_explorer.py", title="Genre Explorer",
            icon=":material/category:"),
    st.Page(APP_DIR / "pages" / "country_analysis.py", title="Country Analysis",
            icon=":material/public:"),
    st.Page(APP_DIR / "pages" / "catalogue_explorer.py", title="Catalogue Explorer",
            icon=":material/search:"),
    st.Page(APP_DIR / "pages" / "data_insights.py", title="Data Insights",
            icon=":material/lightbulb:"),
]

inject_css()
navigation = st.navigation(PAGES, position="sidebar")
navigation.run()
footer()
