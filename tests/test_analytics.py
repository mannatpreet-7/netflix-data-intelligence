"""Tests for the analytics layer — every metric must derive from the data."""

from __future__ import annotations

import pytest

from netflix_intel import analytics as an


def test_overview_metrics_totals(clean_df):
    metrics = an.overview_metrics(clean_df)
    assert metrics["total_titles"] == len(clean_df)
    assert metrics["movies"] + metrics["tv_shows"] == metrics["total_titles"]
    assert metrics["movie_share"] + metrics["show_share"] == pytest.approx(100, abs=0.2)
    assert metrics["unique_countries"] > 0
    assert metrics["unique_genres"] > 0
    assert metrics["top_country"]
    assert metrics["snapshot_note"]


def test_content_type_split(clean_df):
    split = an.content_type_split(clean_df)
    assert split["titles"].sum() == len(clean_df)
    assert split["share_pct"].sum() == pytest.approx(100, abs=0.2)
    assert set(split["type"]) == {"Movie", "TV Show"}


def test_top_countries(clean_df):
    top = an.top_countries(clean_df, 10)
    assert len(top) == 10
    assert top.iloc[0]["country"] == "United States"
    assert top["titles"].is_monotonic_decreasing
    # Country counts explode multi-country titles, so the top must be below 100%.
    assert top.iloc[0]["share_pct"] < 100


def test_country_summary_consistency(clean_df):
    summary = an.country_summary(clean_df)
    assert not summary.empty
    assert (summary["movies"] + summary["tv_shows"] == summary["titles"]).all()
    # The same title can count for several countries, so the sum exceeds the rows.
    assert summary["titles"].sum() >= len(clean_df)
    assert summary.iloc[0]["country"] == "United States"


def test_country_summary_empty_selection(clean_df):
    empty = clean_df.iloc[0:0]
    summary = an.country_summary(empty)
    assert summary.empty
    assert list(summary.columns) == [
        "country", "titles", "movies", "tv_shows",
        "avg_release_year", "share_pct", "movie_share_pct",
    ]


def test_country_summary_without_country_metadata(clean_df):
    no_country = clean_df.copy()
    no_country["country_list"] = no_country["country_list"].map(lambda _: [])
    assert an.country_summary(no_country).empty


def test_release_year_trend_total(clean_df):
    trend = an.release_year_trend(clean_df)
    expected = int(clean_df["release_year"].notna().sum())
    assert int(trend["total"].sum()) == expected
    assert trend["year"].is_monotonic_increasing


def test_additions_by_year_total(clean_df):
    additions = an.additions_by_year(clean_df)
    expected = int(clean_df["added_year"].notna().sum())
    assert int(additions["total"].sum()) == expected


def test_additions_by_month(clean_df):
    months = an.additions_by_month(clean_df)
    assert len(months) == 12
    assert months["titles"].sum() == int(clean_df["added_month_name"].notna().sum())


def test_movie_duration_stats(clean_df):
    stats = an.movie_duration_stats(clean_df)
    movies = clean_df[(clean_df["type"] == "Movie") & clean_df["runtime_minutes"].notna()]
    assert stats["count"] == len(movies)
    assert stats["min"] <= stats["median"] <= stats["max"]
    assert stats["mean"] > 0
    assert stats["trimmed_mean"] > 0


def test_duration_histogram_total(clean_df):
    histogram = an.duration_histogram(clean_df)
    expected = int(
        ((clean_df["type"] == "Movie") & clean_df["runtime_minutes"].notna()).sum()
    )
    assert int(histogram["titles"].sum()) == expected


def test_maturity_mix_shares(clean_df):
    mix = an.maturity_mix(clean_df)
    assert set(mix["maturity"]) == {"Kids & Family", "Teens", "Adults", "Unrated"}
    assert mix["share_pct"].sum() == pytest.approx(100, abs=0.5)


def test_top_genres(clean_df):
    genres = an.top_genres(clean_df, 12)
    assert len(genres) == 12
    assert genres["titles"].is_monotonic_decreasing
    assert genres.iloc[0]["genre"] == "International Movies"


def test_genre_pairings(clean_df):
    pairs = an.genre_pairings(clean_df, 10)
    assert not pairs.empty
    assert pairs["titles"].is_monotonic_decreasing


def test_years_to_netflix_total(clean_df):
    gaps = an.years_to_netflix(clean_df)
    assert int(gaps["titles"].sum()) == int(clean_df["years_to_netflix"].notna().sum())


def test_explode_list_column_raises_for_unknown_column(clean_df):
    with pytest.raises(KeyError):
        an.explode_list_column(clean_df, "not_a_column")


def test_coverage_stats(clean_df):
    stats = an.coverage_stats(clean_df)
    assert stats["unique"] == 122
    assert stats["top"] == "United States"
    assert 0 <= stats["single_country_share"] <= 100