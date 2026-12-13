"""End-to-end smoke tests for the Streamlit app.

These run the real page scripts in Streamlit's headless test runtime, so an
exception anywhere in a page (bad data slice, duplicate widget, pandas error)
fails the test.
"""

from __future__ import annotations

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
PAGES = [
    "overview",
    "content_analysis",
    "genre_explorer",
    "country_analysis",
    "catalogue_explorer",
    "data_insights",
]


@pytest.mark.parametrize("page", PAGES)
def test_page_renders_without_exception(page):
    app = AppTest.from_file(
        str(PROJECT_ROOT / "app" / "pages" / f"{page}.py"), default_timeout=180
    )
    app.run()
    assert not app.exception, [e.value for e in app.exception]


def test_entrypoint_renders_without_exception():
    app = AppTest.from_file(str(PROJECT_ROOT / "app" / "main.py"), default_timeout=180)
    app.run()
    assert not app.exception, [e.value for e in app.exception]


def test_catalogue_page_survives_tv_only_filter():
    # TV-only selections leave movie runtime entirely missing: a classic crash.
    app = AppTest.from_file(
        str(PROJECT_ROOT / "app" / "pages" / "catalogue_explorer.py"), default_timeout=180
    )
    app.run()
    app.sidebar.radio[0].set_value("TV Shows")
    app.run()
    assert not app.exception, [e.value for e in app.exception]


def test_pages_survive_empty_selection():
    # A single release year with no titles must show an empty state, not crash.
    for page in PAGES:
        app = AppTest.from_file(
            str(PROJECT_ROOT / "app" / "pages" / f"{page}.py"), default_timeout=180
        )
        app.run()
        app.sidebar.slider[0].set_value((1926, 1926))
        app.run()
        assert not app.exception, f"{page}: {[e.value for e in app.exception]}"