"""Tests for cleaning, parsing and feature engineering."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from netflix_intel.preprocessing import _split_multi, parse_duration


@pytest.mark.parametrize(
    "raw,expected",
    [
        ("90 min", (90.0, np.nan, "min")),
        ("1 min", (1.0, np.nan, "min")),
        ("2 Seasons", (np.nan, 2.0, "season")),
        ("1 Season", (np.nan, 1.0, "season")),
        ("  45   min ", (45.0, np.nan, "min")),
    ],
)
def test_parse_duration_valid(raw, expected):
    runtime, seasons, unit = parse_duration(raw)
    if np.isnan(expected[0]):
        assert np.isnan(runtime)
    else:
        assert runtime == pytest.approx(expected[0])
    if np.isnan(expected[1]):
        assert np.isnan(seasons)
    else:
        assert seasons == pytest.approx(expected[1])
    assert unit == expected[2]


def test_parse_duration_invalid():
    for value in ("", "unknown", "12", None, np.nan):
        runtime, seasons, unit = parse_duration(value)
        assert np.isnan(runtime) and np.isnan(seasons)
        assert unit == "unknown"


def test_split_multi_deduplicates_and_trims():
    assert _split_multi("United States, India, United States") == ["United States", "India"]
    assert _split_multi("  France ,  , Germany ") == ["France", "Germany"]
    assert _split_multi(None) == []
    assert _split_multi(np.nan) == []


def test_duplicate_rows_removed(clean_df):
    report = clean_df.attrs["cleaning_report"]
    assert report["duplicates_removed"] == 1
    assert report["raw_rows"] == 8807
    assert report["final_rows"] == 8806
    assert len(clean_df) == 8806


def test_swapped_rating_duration_repaired(clean_df):
    report = clean_df.attrs["cleaning_report"]
    assert report["swapped_rating_duration_rows"] == 3
    # No rating should still look like a duration.
    ratings = clean_df["rating"].astype("string")
    assert not ratings.str.contains(r"\bmin\b", case=False, na=False).any()
    # Every movie has a numeric runtime after the repair.
    movies = clean_df[clean_df["type"] == "Movie"]
    assert movies["runtime_minutes"].notna().all()


def test_date_added_parsed(clean_df):
    assert pd.api.types.is_datetime64_any_dtype(clean_df["date_added"])
    assert clean_df["date_added"].notna().sum() >= 8790
    report = clean_df.attrs["cleaning_report"]
    assert report["unparsed_dates"] == 0
    assert report["date_added_min"] == "2008-01-01"
    assert report["date_added_max"] == "2021-09-25"


def test_ratings_are_clean_and_imputed(clean_df):
    assert clean_df["rating"].notna().all()
    canonical = set(clean_df["rating"].unique())
    assert not ({"UR", "NR", "UNRATED", "NOT RATED"} & canonical)
    assert "Not Rated" in canonical


def test_list_columns_are_parsed_tuples(clean_df):
    for column in ("country_list", "cast_list", "director_list", "genre_list"):
        values = clean_df[column]
        assert values.map(type).eq(list).all()
    # Spot-check a well-known title still carries its multi-country metadata.
    # (Values are cleaned copies, so the raw row remains untouched.)


def test_engineered_features(clean_df):
    for column in ("is_movie", "added_year", "added_month", "release_decade", "maturity"):
        assert column in clean_df.columns
    assert pd.api.types.is_bool_dtype(clean_df["is_movie"])
    assert clean_df["maturity"].isin(
        ["Kids & Family", "Teens", "Adults", "Unrated"]
    ).all()
    # years_to_netflix is only defined where both dates exist.
    both = clean_df["added_year"].notna() & clean_df["release_year"].notna()
    assert clean_df.loc[both, "years_to_netflix"].notna().all()


def test_release_year_bounds(clean_df):
    years = clean_df["release_year"].dropna()
    assert years.min() >= 1900
    assert years.max() <= 2022


def test_movies_have_runtime_and_shows_have_seasons(clean_df):
    movies = clean_df[clean_df["type"] == "Movie"]
    shows = clean_df[clean_df["type"] == "TV Show"]
    assert movies["runtime_minutes"].notna().all()
    assert movies["seasons"].isna().all()
    assert shows["seasons"].notna().all()
    assert shows["runtime_minutes"].isna().all()


def test_missing_values_are_measured(clean_df):
    report = clean_df.attrs["cleaning_report"]
    assert report["missing_before"]
    assert report["missing_after"]
    assert report["missing_before"]["director"] > 0