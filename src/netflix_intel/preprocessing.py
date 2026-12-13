"""Data cleaning and feature engineering.

The Kaggle export is mostly tidy but contains a handful of well-known
problems that this module fixes explicitly (and documents in a report):

* three rows where ``rating`` and ``duration`` were swapped
  (e.g. ``rating="74 min"`` for Louis C.K. specials),
* ``date_added`` values padded with leading spaces (88 rows),
* empty strings instead of true nulls in ``country`` / ``cast`` / ``director``,
* multi-value fields (``country``, ``cast``, ``listed_in``) that must be split,
* duration stored as free text (``"90 min"`` vs ``"2 Seasons"``).

Every step is counted in :class:`CleaningReport` so the dashboard can show the
real, measured cleaning numbers rather than invented ones.
"""

from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Iterable

import numpy as np
import pandas as pd

from .config import (
    ADULT_RATINGS,
    CLEANING_REPORT_PATH,
    KIDS_RATINGS,
    MOVIE,
    SNAPSHOT_YEAR,
    TEEN_RATINGS,
    TV_SHOW,
    UNRATED_LABEL,
)

#: Columns that hold comma separated lists in the raw file.
LIST_COLUMNS = ("country", "cast", "director", "listed_in")

#: Normalised rating aliases -> canonical label.
RATING_ALIASES = {
    "UR": UNRATED_LABEL,
    "NR": UNRATED_LABEL,
    "NOT RATED": UNRATED_LABEL,
    "UNRATED": UNRATED_LABEL,
}

_MONTH_LOOKUP = {
    name.lower(): index
    for index, name in enumerate(
        [
            "January", "February", "March", "April", "May", "June",
            "July", "August", "September", "October", "November", "December",
        ],
        start=1,
    )
}

_DURATION_RE = re.compile(r"^\s*(\d+)\s*(min|mins|minute|minutes|season|seasons)\s*$", re.I)


@dataclass
class CleaningReport:
    """Measured, reproducible record of everything the pipeline changed."""

    raw_rows: int = 0
    raw_columns: int = 0
    duplicates_removed: int = 0
    rows_after_dedup: int = 0
    missing_before: dict[str, int] = field(default_factory=dict)
    missing_after: dict[str, int] = field(default_factory=dict)
    swapped_rating_duration_rows: int = 0
    unparsed_dates: int = 0
    date_added_min: str | None = None
    date_added_max: str | None = None
    unparsed_movie_durations: int = 0
    unparsed_show_seasons: int = 0
    final_rows: int = 0
    movies: int = 0
    tv_shows: int = 0
    unique_countries: int = 0
    unique_genres: int = 0
    release_year_min: int | None = None
    release_year_max: int | None = None

    def to_dict(self) -> dict:
        return asdict(self)

    def save(self, path: Path = CLEANING_REPORT_PATH) -> Path:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(self.to_dict(), indent=2), encoding="utf-8")
        return path

    @property
    def missing_repaired(self) -> int:
        """Total blank cells that were filled or de-duplicated."""
        return sum(
            max(0, self.missing_before.get(col, 0) - self.missing_after.get(col, 0))
            for col in self.missing_before
        )


# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------
def _split_multi(value: object) -> list[str]:
    """Split a comma separated cell into cleaned, de-duplicated tokens."""
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return []
    tokens = [part.strip() for part in str(value).split(",")]
    seen: dict[str, None] = {}
    for token in tokens:
        if token:
            seen.setdefault(token, None)
    return list(seen)


def _first(values: Iterable[str], fallback: str = "Unknown") -> str:
    for value in values:
        if value:
            return value
    return fallback


def parse_duration(value: object) -> tuple[float, float, str]:
    """Return ``(runtime_minutes, seasons, unit)`` for a raw duration cell.

    ``unit`` is ``"min"``, ``"season"`` or ``"unknown"``. Values that cannot be
    parsed come back as ``(nan, nan, "unknown")`` so they are visible in the
    report instead of being silently turned into zero.
    """
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return (np.nan, np.nan, "unknown")
    match = _DURATION_RE.match(str(value))
    if not match:
        return (np.nan, np.nan, "unknown")
    amount = float(match.group(1))
    unit = match.group(2).lower()
    if unit.startswith("min"):
        return (amount, np.nan, "min")
    return (np.nan, amount, "season")


def _parse_date_series(series: pd.Series) -> pd.Series:
    """Parse ``date_added`` values, tolerating stray whitespace and case."""
    cleaned = series.astype("string").str.strip()
    parsed = pd.to_datetime(cleaned, format="%B %d, %Y", errors="coerce")
    # Fallback for any rows the strict format rejected.
    unresolved = parsed.isna() & cleaned.notna()
    if unresolved.any():
        parsed.loc[unresolved] = pd.to_datetime(
            cleaned.loc[unresolved], errors="coerce", format="mixed"
        )
    return parsed


def _maturity_bucket(rating: str) -> str:
    if rating in KIDS_RATINGS:
        return "Kids & Family"
    if rating in TEEN_RATINGS:
        return "Teens"
    if rating in ADULT_RATINGS:
        return "Adults"
    return "Unrated"


def _decade(year: int) -> str:
    if pd.isna(year):
        return "Unknown"
    decade_start = int(year) // 10 * 10
    return f"{decade_start}s"


# ---------------------------------------------------------------------------
# Main pipeline
# ---------------------------------------------------------------------------
def clean_data(raw: pd.DataFrame) -> pd.DataFrame:
    """Run the full cleaning + feature engineering pipeline.

    The input frame is not mutated; a new frame with extra engineered columns
    is returned. Original columns keep their raw meanings where possible.
    """
    df = raw.copy()

    # 1. Column names and obvious whitespace noise -------------------------
    df.columns = [str(col).strip().lower() for col in df.columns]
    for col in df.columns:
        if pd.api.types.is_string_dtype(df[col]) or df[col].dtype == object:
            df[col] = df[col].map(lambda v: v.strip() if isinstance(v, str) else v)

    # Convert empty strings to real nulls for every text column.
    df = df.replace(r"^\s*$", np.nan, regex=True)

    report = CleaningReport(
        raw_rows=int(len(df)),
        raw_columns=int(df.shape[1]),
        missing_before={c: int(df[c].isna().sum()) for c in df.columns},
    )

    # 2. Duplicates --------------------------------------------------------
    before = len(df)
    df = df.drop_duplicates()
    if {"title", "type", "release_year"}.issubset(df.columns):
        df = df.drop_duplicates(subset=["title", "type", "release_year"], keep="first")
    report.duplicates_removed = int(before - len(df))
    report.rows_after_dedup = int(len(df))
    df = df.reset_index(drop=True)

    # 3. Repair the three rows where rating/duration were swapped ----------
    if {"rating", "duration"}.issubset(df.columns):
        rating_txt = df["rating"].astype("string")
        swapped = rating_txt.str.contains(r"\bmin\b", case=False, na=False)
        # Only treat it as swapped when duration is genuinely empty.
        swapped &= df["duration"].isna()
        if swapped.any():
            df.loc[swapped, "duration"] = df.loc[swapped, "rating"]
            df.loc[swapped, "rating"] = np.nan
            report.swapped_rating_duration_rows = int(swapped.sum())

    # 4. Rated flag / canonical rating -------------------------------------
    df["rating"] = (
        df["rating"]
        .astype("string")
        .str.strip()
        .str.upper()
        .replace(RATING_ALIASES)
    )
    df["rating"] = df["rating"].fillna(UNRATED_LABEL)

    # 5. Dates -------------------------------------------------------------
    if "date_added" in df.columns:
        non_null_before = int(df["date_added"].notna().sum())
        df["date_added"] = _parse_date_series(df["date_added"])
        report.unparsed_dates = max(
            0, non_null_before - int(df["date_added"].notna().sum())
        )
        valid = df["date_added"].dropna()
        if not valid.empty:
            report.date_added_min = valid.min().date().isoformat()
            report.date_added_max = valid.max().date().isoformat()

    # 6. Release year ------------------------------------------------------
    if "release_year" in df.columns:
        df["release_year"] = pd.to_numeric(df["release_year"], errors="coerce")
        df.loc[(df["release_year"] < 1900) | (df["release_year"] > SNAPSHOT_YEAR + 1), "release_year"] = np.nan
        df["release_year"] = df["release_year"].astype("Int64")

    # 7. Duration ----------------------------------------------------------
    parsed = df["duration"].map(parse_duration) if "duration" in df.columns else None
    if parsed is not None:
        units = parsed.map(lambda t: t[2])
        df["runtime_minutes"] = pd.Series([t[0] for t in parsed], index=df.index, dtype="float64")
        df["seasons"] = pd.Series([t[1] for t in parsed], index=df.index, dtype="float64")
        report.unparsed_movie_durations = int(
            ((df["type"] == MOVIE) & units.eq("unknown")).sum()
        )
        report.unparsed_show_seasons = int(
            ((df["type"] == TV_SHOW) & units.eq("unknown")).sum()
        )
        # Year-based sanity guard: a 5-minute "movie" is a parsing artefact.
        df.loc[df["runtime_minutes"] <= 0, "runtime_minutes"] = np.nan
    else:  # pragma: no cover - defensive
        df["runtime_minutes"] = np.nan
        df["seasons"] = np.nan

    # 8. Multi-value fields ------------------------------------------------
    for col, out in (
        ("country", "country_list"),
        ("cast", "cast_list"),
        ("director", "director_list"),
        ("listed_in", "genre_list"),
    ):
        if col in df.columns:
            df[out] = df[col].map(_split_multi)
        else:  # pragma: no cover - defensive
            df[out] = [[] for _ in range(len(df))]

    # 9. Feature engineering ----------------------------------------------
    df["type"] = df["type"].astype("string").str.strip()
    df["is_movie"] = df["type"].eq(MOVIE)

    added_year = df["date_added"].dt.year
    df["added_year"] = added_year.astype("Int64")
    df["added_month"] = df["date_added"].dt.month.astype("Int64")
    df["added_month_name"] = df["date_added"].dt.month_name()
    df["added_quarter"] = df["date_added"].dt.quarter.astype("Int64")
    df["added_day_of_week"] = df["date_added"].dt.day_name()
    df["added_year_month"] = df["date_added"].dt.to_period("M").astype("string")

    df["release_decade"] = df["release_year"].map(_decade)
    df["content_age_years"] = (SNAPSHOT_YEAR - df["release_year"]).astype("Int64")
    df["years_to_netflix"] = (
        added_year - df["release_year"].astype("Float64")
    ).astype("Float64")

    df["country_count"] = df["country_list"].map(len)
    df["genre_count"] = df["genre_list"].map(len)
    df["cast_count"] = df["cast_list"].map(len)

    df["primary_country"] = df["country_list"].map(lambda v: _first(v))
    df["primary_genre"] = df["genre_list"].map(lambda v: _first(v))
    df["primary_director"] = df["director_list"].map(lambda v: _first(v))
    df["has_director"] = df["director_list"].map(bool)

    df["maturity"] = df["rating"].map(_maturity_bucket)
    df["country"] = df["country_list"].map(lambda v: ", ".join(v) if v else np.nan)
    df["listed_in"] = df["genre_list"].map(lambda v: ", ".join(v) if v else np.nan)
    df["cast"] = df["cast_list"].map(lambda v: ", ".join(v) if v else np.nan)
    df["director"] = df["director_list"].map(lambda v: ", ".join(v) if v else np.nan)

    df["duration"] = np.where(
        df["is_movie"],
        df["runtime_minutes"].map(lambda m: f"{int(m)} min" if pd.notna(m) else np.nan),
        df["seasons"].map(lambda s: f"{int(s)} Season" + ("s" if pd.notna(s) and s != 1 else "") if pd.notna(s) else np.nan),
    )

    # 10. Report -----------------------------------------------------------
    report.missing_after = {
        c: int(df[c].isna().sum())
        for c in ["director", "cast", "country", "date_added", "rating", "duration"]
        if c in df.columns
    }
    report.final_rows = int(len(df))
    report.movies = int((df["type"] == MOVIE).sum())
    report.tv_shows = int((df["type"] == TV_SHOW).sum())
    report.unique_countries = len({c for lst in df["country_list"] for c in lst})
    report.unique_genres = len({g for lst in df["genre_list"] for g in lst})
    if df["release_year"].notna().any():
        report.release_year_min = int(df["release_year"].min())
        report.release_year_max = int(df["release_year"].max())

    df.attrs["cleaning_report"] = report.to_dict()
    return df


def save_processed(df: pd.DataFrame, path: Path) -> Path:
    """Persist the cleaned frame as CSV (lists joined with ``;``)."""
    export = df.copy()
    for col in ("country_list", "cast_list", "director_list", "genre_list"):
        if col in export.columns:
            export[col] = export[col].map(lambda v: ";".join(v))
    path.parent.mkdir(parents=True, exist_ok=True)
    export.to_csv(path, index=False)
    return path
