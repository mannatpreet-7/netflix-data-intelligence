"""Tests for the raw-data loader."""

from __future__ import annotations

import pandas as pd

RAW_COLUMNS = {
    "show_id", "type", "title", "director", "cast", "country",
    "date_added", "release_year", "rating", "duration", "listed_in", "description",
}

ENGINEERED_COLUMNS = {
    "runtime_minutes", "seasons", "country_list", "cast_list", "director_list",
    "genre_list", "is_movie", "added_year", "added_month", "added_year_month",
    "release_decade", "years_to_netflix", "maturity", "primary_country",
    "primary_genre", "country_count", "genre_count",
}


def test_raw_dataset_shape(raw_df):
    assert len(raw_df) == 8807
    assert raw_df.shape[1] == 12


def test_raw_dataset_columns(raw_df):
    assert RAW_COLUMNS.issubset(set(raw_df.columns))


def test_raw_dataset_is_text(raw_df):
    # The loader deliberately reads every column as text so no value is coerced.
    for column in ("show_id", "release_year", "duration"):
        assert not pd.api.types.is_numeric_dtype(raw_df[column])


def test_dataset_validation_accepts_real_csv(raw_df):
    from netflix_intel.data_loader import _is_valid_dataset

    assert _is_valid_dataset(raw_df.to_csv(index=False).encode("utf-8"))


def test_dataset_validation_rejects_junk():
    from netflix_intel.data_loader import _is_valid_dataset

    assert not _is_valid_dataset(b"<html><body>404 Not Found</body></html>")
    assert not _is_valid_dataset(b"a,b,c\n1,2,3\n")


def test_clean_dataset_columns(clean_df):
    assert ENGINEERED_COLUMNS.issubset(set(clean_df.columns))


def test_clean_dataset_is_not_larger_than_raw(raw_df, clean_df):
    assert 0 < len(clean_df) <= len(raw_df)
    assert clean_df["show_id"].is_unique


def test_clean_dataset_content_types(clean_df):
    assert set(clean_df["type"].unique()) == {"Movie", "TV Show"}