"""Tests for the automatic insight engine."""

from __future__ import annotations

from netflix_intel import analytics as an


def test_insights_are_generated(clean_df):
    insights = an.generate_insights(clean_df)
    assert len(insights) >= 8
    for insight in insights:
        assert isinstance(insight, an.Insight)
        assert insight.title.strip()
        assert insight.detail.strip()
        assert insight.metric.strip()
        assert insight.category.strip()


def test_every_insight_is_data_backed(clean_df):
    insights = an.generate_insights(clean_df)
    # Each generated observation includes at least one measured number.
    for insight in insights:
        assert any(character.isdigit() for character in insight.detail), insight.detail


def test_insight_categories(clean_df):
    categories = {insight.category for insight in an.generate_insights(clean_df)}
    assert {"Catalogue", "Growth", "Geography", "Genres", "Audience", "Content"} <= categories


def test_empty_selection_returns_no_insights(clean_df):
    assert an.generate_insights(clean_df.iloc[0:0]) == []


def test_insights_react_to_filtering(clean_df):
    movies = clean_df[clean_df["type"] == "Movie"]
    shows = clean_df[clean_df["type"] == "TV Show"]
    movie_insights = an.generate_insights(movies)
    show_insights = an.generate_insights(shows)
    assert movie_insights and show_insights
    assert movie_insights[0].title != show_insights[0].title


def test_as_text_helper(clean_df):
    insight = an.generate_insights(clean_df)[0]
    assert insight.title in insight.as_text()
    assert insight.detail in insight.as_text()