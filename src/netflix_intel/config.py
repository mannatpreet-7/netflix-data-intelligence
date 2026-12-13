"""Project-wide configuration: paths, palette and shared constants.

Everything the dashboard needs to know about *where* files live and *how*
things should look is declared here so no other module hardcodes a path.
"""

from __future__ import annotations

from pathlib import Path

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
# config.py -> netflix_intel -> src -> <project root>
PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = PROJECT_ROOT / "data"
RAW_DATA_PATH = DATA_DIR / "raw" / "netflix_titles.csv"
PROCESSED_DIR = DATA_DIR / "processed"
PROCESSED_CSV_PATH = PROCESSED_DIR / "netflix_clean.csv"
CLEANING_REPORT_PATH = PROCESSED_DIR / "cleaning_report.json"

ASSETS_DIR = PROJECT_ROOT / "assets"

#: Public mirror of the Kaggle "Netflix Movies and TV Shows" dataset.
DATASET_KAGGLE_URL = "https://www.kaggle.com/datasets/shivamb/netflix-shows"
DATASET_DOWNLOAD_URL = (
    "https://www.kaggle.com/api/v1/datasets/download/shivamb/netflix-shows"
)
#: Direct-CSV mirrors of the exact same 8,807-row / 12-column public file.
#: Used only as a fallback when the bundled CSV is missing and Kaggle is
#: unavailable (the Kaggle API may require credentials).
DATASET_CSV_MIRRORS = (
    "https://github.com/japnitahuja/netflix-data-analysis/raw/refs/heads/main/netflix_titles.csv",
    "https://github.com/susmnty/Netflix-dataset/raw/refs/heads/main/netflix_titles.csv",
)

# ---------------------------------------------------------------------------
# Brand palette (Netflix-inspired, dark UI)
# ---------------------------------------------------------------------------
NETFLIX_RED = "#E50914"
RED_BRIGHT = "#FF2A3A"
RED_DEEP = "#8E0009"
INK = "#0B0B0F"
PANEL = "#14141A"
PANEL_ALT = "#1B1B23"
TEXT_PRIMARY = "#F5F5F7"
TEXT_SECONDARY = "#A5A5B0"
GRIDLINE = "rgba(255, 255, 255, 0.07)"

#: Ordered colourway used by every Plotly chart.
COLORWAY = [
    "#E50914",
    "#FF6B6B",
    "#F5B700",
    "#4CC9F0",
    "#B388EB",
    "#FF8FA3",
    "#7AE582",
    "#FFA45B",
    "#8D99AE",
    "#FF3D71",
]

#: Fixed semantic colours so the same concept keeps the same colour everywhere.
TYPE_COLORS = {"Movie": NETFLIX_RED, "TV Show": "#4CC9F0"}

RATING_COLORS = {
    "TV-MA": "#E50914",
    "TV-14": "#FF6B6B",
    "TV-PG": "#F5B700",
    "R": "#B388EB",
    "PG-13": "#4CC9F0",
    "PG": "#7AE582",
    "TV-Y7": "#FFA45B",
    "TV-Y": "#8D99AE",
    "TV-G": "#59C3C3",
    "G": "#FFD166",
    "TV-Y7-FV": "#C77DFF",
    "NC-17": "#FF3D71",
    "Not Rated": "#6C757D",
}

# ---------------------------------------------------------------------------
# Content rules
# ---------------------------------------------------------------------------
MOVIE = "Movie"
TV_SHOW = "TV Show"
CONTENT_TYPES = [MOVIE, TV_SHOW]

#: Ratings grouped into audience buckets used for the "maturity mix" analysis.
KIDS_RATINGS = {"TV-Y", "TV-Y7", "TV-Y7-FV", "TV-G", "G", "PG", "TV-PG"}
TEEN_RATINGS = {"PG-13", "TV-14"}
ADULT_RATINGS = {"TV-MA", "R", "NC-17"}
UNRATED_LABEL = "Not Rated"

#: Minimum number of titles before a country / genre is treated as notable.
MIN_TITLES_FOR_RANKING = 5

#: Year the catalogue snapshot ends (the Kaggle export was taken in 2021).
SNAPSHOT_YEAR = 2021

#: Colour scale used for the world choropleth (dark red ramp).
CHOROPLETH_SCALE = [
    [0.0, "#1A1A22"],
    [0.25, "#4A0A10"],
    [0.5, "#8E0009"],
    [0.75, "#D40A12"],
    [1.0, "#FF3B48"],
]
