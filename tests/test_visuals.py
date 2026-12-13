"""Smoke tests for every Plotly chart builder."""

from __future__ import annotations

import plotly.graph_objects as go
import pytest

from netflix_intel import analytics as an
from netflix_intel import visuals as vz

BUILDERS = {
    "donut_content_type": lambda df: vz.donut_content_type(an.content_type_split(df)),
    "bar_ratings": lambda df: vz.bar_ratings(an.ratings_distribution(df, True)),
    "bar_yoy_change": lambda df: vz.bar_yoy_change(an.additions_by_year(df)),
    "bar_months": lambda df: vz.bar_months(an.additions_by_month(df)),
    "bar_top_countries": lambda df: vz.bar_top_countries(an.top_countries(df, 10)),
    "area_additions_timeline": lambda df: vz.area_additions_timeline(an.additions_monthly_timeline(df)),
    "line_release_trend": lambda df: vz.line_release_trend(an.release_year_trend(df)),
    "bar_type_by_year": lambda df: vz.bar_type_by_year(an.additions_by_year(df)),
    "histogram_duration": lambda df: vz.histogram_duration(an.duration_histogram(df)),
    "box_duration_by_type": lambda df: vz.box_duration_by_type(df),
    "bar_runtime_by_genre": lambda df: vz.bar_runtime_by_genre(an.runtime_by_genre(df, 12)),
    "bar_gap_to_netflix": lambda df: vz.bar_gap_to_netflix(an.years_to_netflix(df)),
    "bar_genres": lambda df: vz.bar_genres(an.top_genres(df, 12)),
    "bar_genres_stacked": lambda df: vz.bar_genres_stacked(an.genres_by_type(df, 10)),
    "heatmap_genre_country": lambda df: vz.heatmap_genre_country(an.country_genre_matrix(df)),
    "line_genre_growth": lambda df: vz.line_genre_growth(an.genre_growth(df, 2010)),
    "treemap_genres": lambda df: vz.treemap_genres(an.top_genres(df, 18)),
    "choropleth_countries": lambda df: vz.choropleth_countries(an.country_summary(df)),
    "bar_country_breakdown": lambda df: vz.bar_country_breakdown(an.country_type_breakdown(df, 10)),
    "donut_categories": lambda df: vz.donut_categories(an.genre_diversity(df).head(6), "genre", "titles"),
    "bar_country_runtime": lambda df: vz.bar_country_runtime(an.country_runtime_stats(df, 12)),
    "scatter_country_output": lambda df: vz.scatter_country_output(an.country_summary(df).head(30)),
    "bar_maturity_mix": lambda df: vz.bar_maturity_mix(an.maturity_mix(df)),
    "heatmap_rating_type": lambda df: vz.heatmap_rating_type(an.rating_type_matrix(df)),
    "bar_rating_share_by_type": lambda df: vz.bar_rating_share_by_type(df),
    "bar_seasons_distribution": lambda df: vz.bar_seasons_distribution(df),
    "funnel_gap_to_netflix": lambda df: vz.funnel_gap_to_netflix(an.years_to_netflix(df)),
}


@pytest.mark.parametrize("name", sorted(BUILDERS))
def test_chart_builder_returns_populated_figure(clean_df, name):
    figure = BUILDERS[name](clean_df)
    assert isinstance(figure, go.Figure)
    assert len(figure.data) >= 1


def test_empty_figure_has_annotation_and_no_data():
    figure = vz.empty_figure("nothing here")
    assert isinstance(figure, go.Figure)
    assert len(figure.data) == 0
    assert figure.layout.annotations
    assert figure.layout.annotations[0].text == "nothing here"


def test_apply_theme_is_reusable(clean_df):
    figure = vz.bar_top_countries(an.top_countries(clean_df, 5))
    themed = vz.apply_theme(figure, height=250, title="Test")
    assert themed.layout.height == 250