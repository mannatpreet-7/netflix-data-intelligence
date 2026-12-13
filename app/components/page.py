"""Per-page bootstrap: import paths, theme, sidebar and filtered data.

Every page starts with ``df = bootstrap()`` which guarantees:

* ``netflix_intel`` is importable whether Streamlit runs ``app/main.py`` or the
  page file directly,
* the dark theme CSS is installed,
* the shared sidebar (brand + global filters) is rendered,
* the page receives the globally filtered catalogue.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

APP_DIR = Path(__file__).resolve().parents[1]
PROJECT_ROOT = APP_DIR.parent
SRC_DIR = PROJECT_ROOT / "src"
for _path in (APP_DIR, SRC_DIR):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

from components.ui import inject_css  # noqa: E402
from filters import render_sidebar  # noqa: E402


def bootstrap() -> pd.DataFrame:
    """Install theme, render the sidebar and return the filtered catalogue."""
    inject_css()
    return render_sidebar()
