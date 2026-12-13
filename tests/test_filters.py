"""Tests for the shared sidebar filter logic (app/data.py)."""

from __future__ import annotations

from data import apply_filters


def test_default_filters_return_the_full_frame(clean_df):
    # No range should be passed for the default "all data" view, so titles with
    # a missing date_added are still counted (regression guard).
    assert len(apply_filters(clean_df)) == len(clean_df)


def test_content_type_filter(clean_df):
    movies = apply_filters(clean_df, content_types=["Movie"])
    assert set(movies["type"]) == {"Movie"}
    assert len(movies) < len(clean_df)


def test_release_year_range_filter(clean_df):
    windowed = apply_filters(clean_df, year_range=(2000, 2005))
    assert len(windowed) < len(clean_df)
    assert windowed["release_year"].between(2000, 2005).all()