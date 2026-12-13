"""Shared Streamlit data access with caching."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import streamlit as st

# Make the local ``src`` folder importable when running ``streamlit run app/main.py``.
APP_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = APP_DIR.parent
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from netflix_intel.data_loader import load_clean_data as _load_clean_data  # noqa: E402


@st.cache_data(show_spinner="Loading Netflix catalogue…", ttl=3600)
def get_dataset() -> pd.DataFrame:
    """Load, clean and cache the catalogue for the lifetime of the server."""
    df = _load_clean_data()
    df.attrs["cleaning_report"] = dict(df.attrs.get("cleaning_report", {}))
    # Tuple-based list columns keep Streamlit's dataframe hashing fast and
    # warning-free; the rest of the app treats them as plain sequences.
    for column in ("country_list", "cast_list", "director_list", "genre_list"):
        if column in df.columns:
            df[column] = df[column].map(tuple)
    return df


@st.cache_data(show_spinner=False)
def get_filter_options(df: pd.DataFrame) -> dict:
    """Pre-compute the filter option lists shared by every page."""
    countries = sorted({c for lst in df["country_list"] for c in lst})
    genres = sorted({g for lst in df["genre_list"] for g in lst})
    ratings = df["rating"].value_counts().index.tolist()
    years = df["release_year"].dropna().astype(int)
    added_years = df["added_year"].dropna().astype(int)
    return {
        "countries": countries,
        "genres": genres,
        "ratings": ratings,
        "min_year": int(years.min()) if not years.empty else 1925,
        "max_year": int(years.max()) if not years.empty else 2021,
        "min_added": int(added_years.min()) if not added_years.empty else 2008,
        "max_added": int(added_years.max()) if not added_years.empty else 2021,
    }


def apply_filters(
    df: pd.DataFrame,
    content_types: list[str] | None = None,
    countries: list[str] | None = None,
    genres: list[str] | None = None,
    ratings: list[str] | None = None,
    year_range: tuple[int, int] | None = None,
    added_range: tuple[int, int] | None = None,
) -> pd.DataFrame:
    """Apply the global sidebar filters to the catalogue.

    Country and genre filters match titles that contain *any* selected value,
    which mirrors how Netflix tags its own catalogue.
    """
    out = df
    if content_types:
        out = out[out["type"].isin(content_types)]
    if ratings:
        out = out[out["rating"].isin(ratings)]
    if countries:
        wanted = set(countries)
        out = out[out["country_list"].map(lambda lst: bool(wanted.intersection(lst)))]
    if genres:
        wanted = set(genres)
        out = out[out["genre_list"].map(lambda lst: bool(wanted.intersection(lst)))]
    if year_range:
        low, high = year_range
        out = out[out["release_year"].notna() & out["release_year"].between(low, high)]
    if added_range:
        low, high = added_range
        out = out[out["added_year"].notna() & out["added_year"].between(low, high)]
    return out
