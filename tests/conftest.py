"""Shared pytest fixtures.

Adds the project's ``src`` and ``app`` folders to ``sys.path`` so tests can
import both the analytics package and the Streamlit components.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
for _path in (PROJECT_ROOT, PROJECT_ROOT / "src", PROJECT_ROOT / "app"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))


@pytest.fixture(scope="session")
def raw_df():
    """The untouched Kaggle CSV (parsed with all columns as text)."""
    from netflix_intel.data_loader import load_raw_data

    return load_raw_data()


@pytest.fixture(scope="session")
def clean_df(raw_df):
    """The fully cleaned and feature-engineered catalogue."""
    from netflix_intel.preprocessing import clean_data

    return clean_data(raw_df)