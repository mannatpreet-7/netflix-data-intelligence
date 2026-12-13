"""Plotly chart builders with a shared dark, Netflix-inspired theme.

Each function returns a ``plotly.graph_objects.Figure`` so the Streamlit layer
stays declarative. Colours come from :mod:`netflix_intel.config` to guarantee
the whole dashboard looks like one product.
"""

from __future__ import annotations

from typing import Sequence

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from .config import (
    CHOROPLETH_SCALE,
    COLORWAY,
    GRIDLINE,
    INK,
    MOVIE,
    NETFLIX_RED,
    PANEL,
    PANEL_ALT,
    RATING_COLORS,
    RED_BRIGHT,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    TV_SHOW,
    TYPE_COLORS,
)

FONT_FAMILY = "Inter, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"
PLOTLY_CONFIG = {
    "displayModeBar": False,
    "displaylogo": False,
    "responsive": True,
    "scrollZoom": False,
}

#: Country names in the Kaggle file that differ from Plotly's ISO-3 lookup.
COUNTRY_ALIASES = {
    "United States": "United States",
    "United Kingdom": "United Kingdom",
    "South Korea": "South Korea",
    "Russia": "Russia",
    "Vietnam": "Vietnam",
    "Taiwan": "Taiwan",
    "Czech Republic": "Czechia",
    "West Germany": "Germany",
    "East Germany": "Germany",
    "Soviet Union": "Russia",
    "Vatican City": "Vatican",
    "Côte D'Ivoire": "Côte d'Ivoire",
    "Palestine": "Palestine",
    "Myanmar": "Myanmar",
    "Puerto Rico": "Puerto Rico",
    "Hong Kong": "Hong Kong",
}


# ---------------------------------------------------------------------------
# Theme plumbing
# ---------------------------------------------------------------------------
def apply_theme(fig: go.Figure, *, height: int = 400, showlegend: bool | None = None,
                margin: dict | None = None, title: str | None = None) -> go.Figure:
    """Apply the shared dark theme to any figure."""
    fig.update_layout(
        template=None,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family=FONT_FAMILY, color=TEXT_PRIMARY, size=14),
        colorway=COLORWAY,
        height=height,
        margin=margin or dict(l=10, r=10, t=52 if title else 28, b=10),
        hoverlabel=dict(
            bgcolor=PANEL_ALT,
            bordercolor=NETFLIX_RED,
            font=dict(family=FONT_FAMILY, color=TEXT_PRIMARY, size=13),
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            bgcolor="rgba(0,0,0,0)",
            font=dict(size=12.5, color=TEXT_SECONDARY),
        ),
    )
    if showlegend is not None:
        fig.update_layout(showlegend=showlegend)
    if title:
        fig.update_layout(
            title=dict(
                text=title,
                font=dict(size=17, color=TEXT_PRIMARY, family=FONT_FAMILY),
                x=0,
                xanchor="left",
                y=0.98,
            )
        )
    fig.update_xaxes(
        showgrid=False,
        zeroline=False,
        linecolor=GRIDLINE,
        tickfont=dict(color=TEXT_SECONDARY, size=12.5),
        title_font=dict(color=TEXT_SECONDARY, size=12.5),
    )
    fig.update_yaxes(
        showgrid=True,
        gridcolor=GRIDLINE,
        griddash="dot",
        zeroline=False,
        linecolor="rgba(0,0,0,0)",
        tickfont=dict(color=TEXT_SECONDARY, size=12.5),
        title_font=dict(color=TEXT_SECONDARY, size=12.5),
    )
    return fig


def empty_figure(message: str = "No data for the current filters") -> go.Figure:
    """Placeholder figure used when a filter produces an empty frame."""
    fig = go.Figure()
    fig.add_annotation(
        text=message,
        x=0.5, y=0.5, xref="paper", yref="paper",
        showarrow=False,
        font=dict(color=TEXT_SECONDARY, size=14, family=FONT_FAMILY),
    )
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False)
    return apply_theme(fig, height=320, showlegend=False)


def _fade(hex_color: str, alpha: float = 0.25) -> str:
    hex_color = hex_color.lstrip("#")
    r, g, b = (int(hex_color[i:i + 2], 16) for i in (0, 2, 4))
    return f"rgba({r},{g},{b},{alpha})"


# ---------------------------------------------------------------------------
# Overview charts
# ---------------------------------------------------------------------------
def donut_content_type(frame: pd.DataFrame) -> go.Figure:
    """Movie vs TV show share as a donut."""
    if frame.empty:
        return empty_figure()
    fig = go.Figure(
        go.Pie(
            labels=frame["type"],
            values=frame["titles"],
            hole=0.68,
            marker=dict(
                colors=[TYPE_COLORS.get(t, NETFLIX_RED) for t in frame["type"]],
                line=dict(color=PANEL, width=3),
            ),
            textinfo="percent",
            textfont=dict(size=13, color="#FFFFFF"),
            hovertemplate="<b>%{label}</b><br>%{value:,} titles<br>%{percent}<extra></extra>",
            sort=False,
            direction="clockwise",
        )
    )
    total = int(frame["titles"].sum())
    fig.add_annotation(
        text=f"<b>{total:,}</b><br><span style='font-size:11px;color:{TEXT_SECONDARY}'>TITLES</span>",
        x=0.5, y=0.5, showarrow=False,
        font=dict(size=26, color=TEXT_PRIMARY, family=FONT_FAMILY),
    )
    fig = apply_theme(fig, height=340, showlegend=True)
    fig.update_layout(margin=dict(l=10, r=10, t=40, b=10))
    return fig


def bar_ratings(frame: pd.DataFrame, by_type: bool | None = None, title: str | None = None) -> go.Figure:
    """Rating distribution, optional stacked bars by content type.

    When ``by_type`` is left as ``None`` the chart stacks automatically if the
    frame carries a ``type`` column.
    """
    if frame.empty:
        return empty_figure()
    if by_type is None:
        by_type = "type" in frame.columns
    if by_type:
        if "type" not in frame.columns:
            raise ValueError("by_type=True requires a 'type' column in the data")
        fig = go.Figure()
        for content_type in (MOVIE, TV_SHOW):
            subset = frame[frame["type"] == content_type]
            if subset.empty:
                continue
            fig.add_bar(
                x=subset["rating"].astype(str),
                y=subset["titles"],
                name=content_type,
                marker_color=TYPE_COLORS[content_type],
                marker_line_width=0,
                hovertemplate="<b>%{x}</b><br>" + content_type + ": %{y:,}<extra></extra>",
            )
        fig.update_layout(barmode="stack")
    else:
        totals = frame.groupby("rating", observed=True)["titles"].sum().sort_values(ascending=False)
        fig = go.Figure(
            go.Bar(
                x=totals.index.astype(str),
                y=totals.values,
                marker=dict(
                    color=totals.values,
                    colorscale=[[0, "#4A0A10"], [0.5, NETFLIX_RED], [1, RED_BRIGHT]],
                    line_width=0,
                ),
                text=totals.values,
                texttemplate="%{text:,}",
                textposition="outside",
                textfont=dict(size=10, color=TEXT_SECONDARY),
                hovertemplate="<b>%{x}</b><br>%{y:,} titles<extra></extra>",
            )
        )
    fig.update_xaxes(title=None, tickangle=-35)
    fig.update_yaxes(title="Titles")
    return apply_theme(fig, height=380, title=title)


def bar_yoy_change(frame: pd.DataFrame, title: str | None = None) -> go.Figure:
    """Year-over-year change in additions, coloured by direction."""
    data = frame.dropna(subset=["yoy_pct"])
    if data.empty:
        return empty_figure("Not enough years to compare")
    colors = [NETFLIX_RED if v >= 0 else "#4CC9F0" for v in data["yoy_pct"]]
    fig = go.Figure(
        go.Bar(
            x=data["year"].astype(int),
            y=data["yoy_pct"],
            marker=dict(color=colors, line_width=0),
            text=[f"{v:+.0f}%" for v in data["yoy_pct"]],
            textposition="outside",
            textfont=dict(size=10, color=TEXT_SECONDARY),
            hovertemplate="<b>%{x}</b><br>%{y:+.1f}% vs previous year<extra></extra>",
        )
    )
    fig.update_xaxes(title=None, type="category")
    fig.update_yaxes(title="Change (%)", zeroline=True, zerolinecolor=GRIDLINE)
    return apply_theme(fig, height=380, title=title, showlegend=False)


def bar_months(frame: pd.DataFrame, title: str | None = None) -> go.Figure:
    """Additions per calendar month across all years."""
    if frame.empty:
        return empty_figure()
    peak = int(frame["titles"].max())
    colors = [
        RED_BRIGHT if value == peak else "rgba(229, 9, 20, 0.45)"
        for value in frame["titles"]
    ]
    fig = go.Figure(
        go.Bar(
            x=frame["month"].str[:3],
            y=frame["titles"],
            marker=dict(color=colors, line_width=0, cornerradius=4),
            text=frame["titles"],
            texttemplate="%{text:,}",
            textposition="outside",
            textfont=dict(size=10, color=TEXT_SECONDARY),
            hovertemplate="<b>%{x}</b><br>%{y:,} titles added<extra></extra>",
        )
    )
    fig.update_xaxes(title=None)
    fig.update_yaxes(title="Titles added")
    return apply_theme(fig, height=380, title=title, showlegend=False)


def bar_top_countries(frame: pd.DataFrame, title: str | None = None) -> go.Figure:
    """Horizontal bar chart of the busiest countries."""
    if frame.empty:
        return empty_figure()
    data = frame.iloc[::-1]
    fig = go.Figure(
        go.Bar(
            x=data["titles"],
            y=data["country"],
            orientation="h",
            marker=dict(
                color=data["titles"],
                colorscale=[[0, "#4A0A10"], [1, RED_BRIGHT]],
                line_width=0,
            ),
            text=data["titles"],
            texttemplate="%{text:,}",
            textposition="outside",
            textfont=dict(size=11, color=TEXT_SECONDARY),
            hovertemplate="<b>%{y}</b><br>%{x:,} titles (%{customdata}% of catalogue)<extra></extra>",
            customdata=data["share_pct"],
        )
    )
    fig.update_xaxes(title="Titles", showgrid=True, gridcolor=GRIDLINE, griddash="dot")
    fig.update_yaxes(title=None)
    return apply_theme(fig, height=max(320, 34 * len(data) + 60), title=title, showlegend=False)


def area_additions_timeline(frame: pd.DataFrame, title: str | None = None) -> go.Figure:
    """Stacked area of monthly additions over time."""
    if frame.empty:
        return empty_figure()
    fig = go.Figure()
    for content_type in (MOVIE, TV_SHOW):
        if content_type not in frame.columns:
            continue
        fig.add_scatter(
            x=frame["added_year_month"],
            y=frame[content_type],
            name=content_type,
            mode="lines",
            stackgroup="one",
            line=dict(width=0.6, color=TYPE_COLORS[content_type]),
            fillcolor=_fade(TYPE_COLORS[content_type], 0.35),
            hovertemplate="<b>%{x}</b><br>" + content_type + ": %{y}<extra></extra>",
        )
    fig.update_xaxes(title=None, showgrid=False, nticks=12)
    fig.update_yaxes(title="Titles added")
    return apply_theme(fig, height=380, title=title)


def line_release_trend(frame: pd.DataFrame, title: str | None = None) -> go.Figure:
    """Movies vs TV shows released per year."""
    if frame.empty:
        return empty_figure()
    fig = go.Figure()
    for content_type in (MOVIE, TV_SHOW):
        fig.add_scatter(
            x=frame["year"],
            y=frame[content_type],
            name=content_type,
            mode="lines",
            line=dict(width=2.6, color=TYPE_COLORS[content_type], shape="spline", smoothing=0.6),
            fill="tozeroy",
            fillcolor=_fade(TYPE_COLORS[content_type], 0.14),
            hovertemplate="<b>%{x}</b><br>" + content_type + ": %{y:,}<extra></extra>",
        )
    fig.update_xaxes(title=None)
    fig.update_yaxes(title="Titles released")
    return apply_theme(fig, height=380, title=title)


def bar_type_by_year(frame: pd.DataFrame, title: str | None = None) -> go.Figure:
    """Grouped bars of additions per year and type."""
    if frame.empty:
        return empty_figure()
    fig = go.Figure()
    for content_type in (MOVIE, TV_SHOW):
        fig.add_bar(
            x=frame["year"],
            y=frame[content_type],
            name=content_type,
            marker_color=TYPE_COLORS[content_type],
            marker_line_width=0,
            hovertemplate="<b>%{x}</b><br>" + content_type + ": %{y:,}<extra></extra>",
        )
    fig.update_layout(barmode="group", bargap=0.25, bargroupgap=0.08)
    fig.update_xaxes(title=None, type="category")
    fig.update_yaxes(title="Titles added")
    return apply_theme(fig, height=380, title=title)


# ---------------------------------------------------------------------------
# Duration / distribution charts
# ---------------------------------------------------------------------------
def histogram_duration(frame: pd.DataFrame, title: str | None = None) -> go.Figure:
    """Binned movie runtime distribution."""
    if frame.empty:
        return empty_figure()
    fig = go.Figure(
        go.Bar(
            x=frame["bin_start"],
            y=frame["titles"],
            marker=dict(
                color=frame["titles"],
                colorscale=[[0, "#4A0A10"], [0.65, NETFLIX_RED], [1, RED_BRIGHT]],
                line_width=0,
            ),
            customdata=frame["bin_label"],
            width=8.5,
            hovertemplate="<b>%{customdata} min</b><br>%{y:,} movies<extra></extra>",
        )
    )
    fig.update_xaxes(title="Runtime (minutes)", dtick=20)
    fig.update_yaxes(title="Movies")
    return apply_theme(fig, height=380, title=title, showlegend=False)


def box_duration_by_type(df: pd.DataFrame, title: str | None = None) -> go.Figure:
    """Runtime box plot for movies only (TV shows have no minute runtime)."""
    data = df[(df["type"] == MOVIE) & df["runtime_minutes"].notna()]
    if data.empty:
        return empty_figure()
    fig = px.box(
        data,
        x="maturity",
        y="runtime_minutes",
        color="maturity",
        color_discrete_sequence=COLORWAY,
        points="outliers",
        category_orders={"maturity": ["Kids & Family", "Teens", "Adults", "Unrated"]},
    )
    fig.update_traces(marker=dict(size=3, opacity=0.55), line=dict(width=1.6))
    fig.update_xaxes(title=None)
    fig.update_yaxes(title="Runtime (minutes)")
    return apply_theme(fig, height=380, title=title, showlegend=False)


def bar_runtime_by_genre(frame: pd.DataFrame, title: str | None = None) -> go.Figure:
    """Median runtime per genre."""
    if frame.empty:
        return empty_figure()
    data = frame.sort_values("median")
    fig = go.Figure(
        go.Bar(
            x=data["median"],
            y=data["genre"],
            orientation="h",
            marker=dict(color=data["median"], colorscale=[[0, "#4A0A10"], [1, RED_BRIGHT]], line_width=0),
            text=data["median"],
            texttemplate="%{text:.0f} min",
            textposition="outside",
            textfont=dict(size=10, color=TEXT_SECONDARY),
            customdata=data["count"],
            hovertemplate="<b>%{y}</b><br>Median: %{x:.0f} min<br>Movies: %{customdata:,}<extra></extra>",
        )
    )
    fig.update_xaxes(title="Median runtime (minutes)", showgrid=True, gridcolor=GRIDLINE, griddash="dot")
    fig.update_yaxes(title=None)
    return apply_theme(fig, height=390, title=title, showlegend=False)


def bar_gap_to_netflix(frame: pd.DataFrame, title: str | None = None) -> go.Figure:
    """How long after release titles arrive on Netflix."""
    if frame.empty:
        return empty_figure()
    fig = go.Figure(
        go.Bar(
            x=frame["gap"].astype(str),
            y=frame["titles"],
            marker=dict(color=COLORWAY[: len(frame)], line_width=0),
            text=frame["titles"],
            texttemplate="%{text:,}",
            textposition="outside",
            textfont=dict(size=10, color=TEXT_SECONDARY),
            hovertemplate="<b>%{x}</b><br>%{y:,} titles<extra></extra>",
        )
    )
    fig.update_xaxes(title="Release-to-Netflix gap", tickangle=-20)
    fig.update_yaxes(title="Titles")
    return apply_theme(fig, height=360, title=title, showlegend=False)


# ---------------------------------------------------------------------------
# Genre charts
# ---------------------------------------------------------------------------
def bar_genres(frame: pd.DataFrame, title: str | None = None, x: str = "titles",
               y: str = "genre", label: str | None = None) -> go.Figure:
    """Horizontal genre ranking bar chart."""
    if frame.empty:
        return empty_figure()
    data = frame.iloc[::-1]
    fig = go.Figure(
        go.Bar(
            x=data[x],
            y=data[y],
            orientation="h",
            marker=dict(color=data[x], colorscale=[[0, "#4A0A10"], [0.6, NETFLIX_RED], [1, RED_BRIGHT]], line_width=0),
            text=data[x],
            texttemplate=label or "%{text:,}",
            textposition="outside",
            textfont=dict(size=10, color=TEXT_SECONDARY),
            hovertemplate="<b>%{y}</b><br>%{x:,}<extra></extra>",
        )
    )
    fig.update_xaxes(title=None, showgrid=True, gridcolor=GRIDLINE, griddash="dot")
    fig.update_yaxes(title=None)
    return apply_theme(fig, height=max(340, 30 * len(data) + 60), title=title, showlegend=False)


def bar_genres_stacked(frame: pd.DataFrame, title: str | None = None) -> go.Figure:
    """Genre counts split by content type."""
    if frame.empty:
        return empty_figure()
    data = frame.iloc[::-1]
    fig = go.Figure()
    for content_type in (MOVIE, TV_SHOW):
        fig.add_bar(
            x=data[content_type],
            y=data["genre"],
            orientation="h",
            name=content_type,
            marker_color=TYPE_COLORS[content_type],
            marker_line_width=0,
            hovertemplate="<b>%{y}</b><br>" + content_type + ": %{x:,}<extra></extra>",
        )
    fig.update_layout(barmode="stack", bargap=0.28)
    fig.update_xaxes(title="Titles", showgrid=True, gridcolor=GRIDLINE, griddash="dot")
    fig.update_yaxes(title=None)
    return apply_theme(fig, height=max(360, 38 * len(data) + 70), title=title)


def heatmap_genre_country(matrix: pd.DataFrame, title: str | None = None) -> go.Figure:
    """Country x genre heatmap."""
    if matrix.empty:
        return empty_figure()
    fig = go.Figure(
        go.Heatmap(
            z=matrix.values,
            x=matrix.columns.tolist(),
            y=matrix.index.tolist(),
            colorscale=[[0, "#101016"], [0.35, "#5A0A12"], [1, RED_BRIGHT]],
            hovertemplate="<b>%{y}</b> · %{x}<br>%{z} titles<extra></extra>",
            xgap=2,
            ygap=2,
            colorbar=dict(
                title=dict(text="Titles", font=dict(size=10, color=TEXT_SECONDARY)),
                thickness=10,
                len=0.75,
                tickfont=dict(size=9, color=TEXT_SECONDARY),
                outlinewidth=0,
            ),
        )
    )
    fig.update_xaxes(title=None, tickangle=-32)
    fig.update_yaxes(title=None, autorange="reversed")
    return apply_theme(fig, height=430, title=title, showlegend=False)


def line_genre_growth(frame: pd.DataFrame, title: str | None = None) -> go.Figure:
    """Release-year trajectories for the leading genres."""
    if frame.empty:
        return empty_figure()
    fig = go.Figure()
    genres = [c for c in frame.columns if c != "year"]
    for index, genre in enumerate(genres):
        fig.add_scatter(
            x=frame["year"],
            y=frame[genre],
            name=genre,
            mode="lines",
            line=dict(width=2.2, color=COLORWAY[index % len(COLORWAY)], shape="spline", smoothing=0.6),
            hovertemplate="<b>%{x}</b><br>" + genre + ": %{y:,}<extra></extra>",
        )
    fig.update_xaxes(title=None)
    fig.update_yaxes(title="Titles released")
    return apply_theme(fig, height=400, title=title)


def treemap_genres(frame: pd.DataFrame, title: str | None = None) -> go.Figure:
    """Treemap sized by genre frequency."""
    if frame.empty:
        return empty_figure()
    fig = px.treemap(
        frame,
        path=["genre"],
        values="titles",
        color="titles",
        color_continuous_scale=[[0, "#2A0A0E"], [0.5, NETFLIX_RED], [1, "#FF5A66"]],
    )
    fig.update_traces(
        texttemplate="<b>%{label}</b><br>%{value:,}",
        textfont=dict(size=12, family=FONT_FAMILY),
        marker=dict(line=dict(width=2, color=INK)),
        hovertemplate="<b>%{label}</b><br>%{value:,} titles<extra></extra>",
    )
    fig.update_layout(coloraxis_showscale=False)
    return apply_theme(fig, height=400, title=title, showlegend=False)


# ---------------------------------------------------------------------------
# Geography
# ---------------------------------------------------------------------------
def choropleth_countries(frame: pd.DataFrame, title: str | None = None) -> go.Figure:
    """World map of titles per country."""
    if frame.empty:
        return empty_figure()
    data = frame.copy()
    data["map_name"] = data["country"].map(lambda c: COUNTRY_ALIASES.get(c, c))
    fig = px.choropleth(
        data,
        locations="map_name",
        locationmode="country names",
        color="titles",
        hover_name="country",
        hover_data={"titles": ":,", "share_pct": ":.2f", "map_name": False},
        color_continuous_scale=CHOROPLETH_SCALE,
    )
    fig.update_traces(
        marker=dict(line=dict(color="#2A2A33", width=0.5)),
        hovertemplate="<b>%{hovertext}</b><br>%{customdata[0]:,} titles<br>%{customdata[1]:.2f}% of catalogue<extra></extra>",
    )
    fig.update_geos(
        bgcolor="rgba(0,0,0,0)",
        showframe=False,
        showcoastlines=True,
        coastlinecolor="#2E2E38",
        showland=True,
        landcolor="#16161D",
        showocean=True,
        oceancolor="#0B0B10",
        showlakes=False,
        showcountries=True,
        countrycolor="#2A2A33",
        projection_type="natural earth",
    )
    fig.update_layout(
        coloraxis_colorbar=dict(
            title=dict(text="Titles", font=dict(size=10, color=TEXT_SECONDARY)),
            thickness=10,
            len=0.7,
            x=1.0,
            tickfont=dict(size=9, color=TEXT_SECONDARY),
            outlinewidth=0,
        )
    )
    fig = apply_theme(fig, height=470, title=title, showlegend=False)
    fig.update_layout(margin=dict(l=0, r=0, t=48 if title else 10, b=0))
    return fig


def bar_country_breakdown(frame: pd.DataFrame, title: str | None = None) -> go.Figure:
    """Movie vs TV split for the top countries."""
    if frame.empty:
        return empty_figure()
    data = frame.iloc[::-1]
    fig = go.Figure()
    for content_type in (MOVIE, TV_SHOW):
        fig.add_bar(
            x=data[content_type],
            y=data["country"],
            orientation="h",
            name=content_type,
            marker_color=TYPE_COLORS[content_type],
            marker_line_width=0,
            hovertemplate="<b>%{y}</b><br>" + content_type + ": %{x:,}<extra></extra>",
        )
    fig.update_layout(barmode="stack", bargap=0.3)
    fig.update_xaxes(title="Titles", showgrid=True, gridcolor=GRIDLINE, griddash="dot")
    fig.update_yaxes(title=None)
    return apply_theme(fig, height=max(360, 36 * len(data) + 70), title=title)


def donut_categories(frame: pd.DataFrame, label_col: str, value_col: str,
                     center_label: str = "TOTAL", title: str | None = None,
                     height: int = 320) -> go.Figure:
    """Donut chart for arbitrary category counts (insight themes, etc.)."""
    if frame.empty:
        return empty_figure()
    fig = go.Figure(
        go.Pie(
            labels=frame[label_col],
            values=frame[value_col],
            hole=0.62,
            marker=dict(colors=COLORWAY, line=dict(color=PANEL, width=2)),
            textinfo="percent",
            textfont=dict(size=12, color="#FFFFFF"),
            hovertemplate="<b>%{label}</b><br>%{value:,} " + center_label.lower() + "<extra></extra>",
        )
    )
    fig.add_annotation(
        text=(
            f"<b>{int(frame[value_col].sum()):,}</b><br>"
            f"<span style='font-size:10px;color:{TEXT_SECONDARY}'>{center_label}</span>"
        ),
        x=0.5, y=0.5, showarrow=False,
        font=dict(size=22, color=TEXT_PRIMARY, family=FONT_FAMILY),
    )
    return apply_theme(fig, height=height, title=title, showlegend=True)


def histogram_two_genres(frame: pd.DataFrame, title: str | None = None) -> go.Figure:
    """Overlaid release-year histograms for two genres."""
    if frame.empty:
        return empty_figure()
    genres = frame["genre"].unique().tolist()
    fig = go.Figure()
    for index, genre in enumerate(genres):
        subset = frame[frame["genre"] == genre]
        fig.add_histogram(
            x=subset["year"],
            name=genre,
            nbinsx=35,
            opacity=0.62,
            marker_color=COLORWAY[index % 2],
            hovertemplate="<b>" + genre + "</b><br>%{x}: %{y} titles<extra></extra>",
        )
    fig.update_layout(barmode="overlay", bargap=0.03)
    fig.update_xaxes(title="Release year")
    fig.update_yaxes(title="Titles")
    return apply_theme(fig, height=320, title=title)


def bar_country_runtime(frame: pd.DataFrame, title: str | None = None) -> go.Figure:
    """Average movie runtime for the busiest countries."""
    if frame.empty:
        return empty_figure()
    data = frame.sort_values("avg_runtime")
    fig = go.Figure(
        go.Bar(
            x=data["avg_runtime"],
            y=data["country"],
            orientation="h",
            marker=dict(color=data["avg_runtime"], colorscale=[[0, "#4A0A10"], [1, RED_BRIGHT]], line_width=0),
            text=data["avg_runtime"],
            texttemplate="%{text:.0f} min",
            textposition="outside",
            textfont=dict(size=10, color=TEXT_SECONDARY),
            customdata=data["movies"],
            hovertemplate="<b>%{y}</b><br>Avg runtime: %{x:.1f} min<br>Movies: %{customdata:,}<extra></extra>",
        )
    )
    fig.update_xaxes(title="Average runtime (minutes)", showgrid=True, gridcolor=GRIDLINE, griddash="dot")
    fig.update_yaxes(title=None)
    return apply_theme(fig, height=max(300, 34 * len(data) + 60), title=title, showlegend=False)


def scatter_country_output(frame: pd.DataFrame, title: str | None = None) -> go.Figure:
    """Bubble chart: volume vs average release year."""
    if frame.empty:
        return empty_figure()
    data = frame.copy()
    fig = px.scatter(
        data,
        x="avg_release_year",
        y="titles",
        size="titles",
        color="movie_share_pct",
        hover_name="country",
        color_continuous_scale=[[0, "#4CC9F0"], [1, RED_BRIGHT]],
        size_max=46,
        custom_data=["movies", "tv_shows"],
    )
    fig.update_traces(
        marker=dict(line=dict(width=1, color="#0B0B10"), opacity=0.9),
        hovertemplate=(
            "<b>%{hovertext}</b><br>%{y:,} titles (%{customdata[0]:,} movies, "
            "%{customdata[1]:,} TV)<br>Avg release year: %{x:.0f}<extra></extra>"
        ),
    )
    fig.update_xaxes(title="Average release year")
    fig.update_yaxes(title="Titles", type="log")
    fig.update_layout(
        coloraxis_colorbar=dict(
            title=dict(text="% movies", font=dict(size=10, color=TEXT_SECONDARY)),
            thickness=10,
            len=0.7,
            tickfont=dict(size=9, color=TEXT_SECONDARY),
            outlinewidth=0,
        )
    )
    return apply_theme(fig, height=430, title=title, showlegend=False)


# ---------------------------------------------------------------------------
# Ratings & audience
# ---------------------------------------------------------------------------
def bar_maturity_mix(frame: pd.DataFrame, title: str | None = None) -> go.Figure:
    """Audience bucket distribution."""
    if frame.empty:
        return empty_figure()
    colors = {"Kids & Family": "#7AE582", "Teens": "#F5B700", "Adults": NETFLIX_RED, "Unrated": "#6C757D"}
    fig = go.Figure(
        go.Bar(
            x=frame["maturity"],
            y=frame["titles"],
            marker=dict(color=[colors.get(m, NETFLIX_RED) for m in frame["maturity"]], line_width=0),
            text=[f"{p}%" for p in frame["share_pct"]],
            textposition="outside",
            textfont=dict(size=12, color=TEXT_PRIMARY),
            customdata=frame["titles"],
            hovertemplate="<b>%{x}</b><br>%{customdata:,} titles (%{text})<extra></extra>",
        )
    )
    fig.update_xaxes(title=None)
    fig.update_yaxes(title="Titles")
    return apply_theme(fig, height=360, title=title, showlegend=False)


def heatmap_rating_type(frame: pd.DataFrame, title: str | None = None) -> go.Figure:
    """Rating x content type intensity grid."""
    if frame.empty:
        return empty_figure()
    matrix = frame.set_index("rating")[[MOVIE, TV_SHOW]]
    fig = go.Figure(
        go.Heatmap(
            z=matrix.values,
            x=matrix.columns.tolist(),
            y=matrix.index.astype(str).tolist(),
            colorscale=[[0, "#101016"], [0.4, "#5A0A12"], [1, RED_BRIGHT]],
            xgap=3,
            ygap=3,
            text=matrix.values,
            texttemplate="%{text:,}",
            textfont=dict(size=11, color=TEXT_PRIMARY),
            hovertemplate="<b>%{y}</b> · %{x}<br>%{z:,} titles<extra></extra>",
            colorbar=dict(thickness=10, len=0.8, tickfont=dict(size=9, color=TEXT_SECONDARY), outlinewidth=0, title=dict(text="Titles", font=dict(size=10, color=TEXT_SECONDARY))),
        )
    )
    fig.update_xaxes(title=None)
    fig.update_yaxes(title=None, autorange="reversed")
    return apply_theme(fig, height=430, title=title, showlegend=False)


def bar_rating_share_by_type(df: pd.DataFrame, title: str | None = None) -> go.Figure:
    """100% stacked rating composition per content type."""
    if df.empty:
        return empty_figure()
    share = (
        df.groupby(["type", "rating"], observed=True).size()
        .groupby(level=0).apply(lambda s: s / s.sum() * 100)
        .unstack(fill_value=0)
    )
    order = df["rating"].value_counts().index
    share = share.reindex(columns=[r for r in order if r in share.columns], fill_value=0)
    fig = go.Figure()
    for rating in share.columns:
        fig.add_bar(
            x=share.index.tolist(),
            y=share[rating],
            name=str(rating),
            marker_color=RATING_COLORS.get(str(rating), "#8D99AE"),
            marker_line_width=0,
            hovertemplate="<b>%{x}</b><br>" + str(rating) + ": %{y:.1f}%<extra></extra>",
        )
    fig.update_layout(barmode="stack", bargap=0.45)
    fig.update_xaxes(title=None)
    fig.update_yaxes(title="Share of titles (%)", range=[0, 100])
    return apply_theme(fig, height=400, title=title)


# ---------------------------------------------------------------------------
# Catalogue explorer helpers
# ---------------------------------------------------------------------------
def bar_top_directors(frame: pd.DataFrame, title: str | None = None) -> go.Figure:
    """Most prolific directors."""
    if frame.empty:
        return empty_figure()
    data = frame.iloc[::-1]
    fig = go.Figure(
        go.Bar(
            x=data["titles"],
            y=data["director"],
            orientation="h",
            marker=dict(color=data["titles"], colorscale=[[0, "#4A0A10"], [1, RED_BRIGHT]], line_width=0),
            text=data["titles"],
            texttemplate="%{text:,}",
            textposition="outside",
            textfont=dict(size=10, color=TEXT_SECONDARY),
            hovertemplate="<b>%{y}</b><br>%{x:,} titles<extra></extra>",
        )
    )
    fig.update_xaxes(title="Titles", showgrid=True, gridcolor=GRIDLINE, griddash="dot")
    fig.update_yaxes(title=None)
    return apply_theme(fig, height=max(320, 30 * len(data) + 60), title=title, showlegend=False)


def scatter_release_runtime(df: pd.DataFrame, title: str | None = None,
                            show_trendline: bool = True) -> go.Figure:
    """Movie runtime vs release year."""
    data = df[(df["type"] == MOVIE) & df["runtime_minutes"].notna() & df["release_year"].notna()].copy()
    if data.empty:
        return empty_figure()
    fig = px.scatter(
        data,
        x="release_year",
        y="runtime_minutes",
        color="maturity",
        color_discrete_sequence=COLORWAY,
        opacity=0.55,
        hover_name="title",
        custom_data=["rating", "primary_country"],
        trendline="ols" if show_trendline else None,
        trendline_color_override="rgba(255,255,255,0.5)",
    )
    fig.update_traces(marker=dict(size=5, line=dict(width=0)))
    fig.update_traces(
        hovertemplate=(
            "<b>%{hovertext}</b><br>Released: %{x}<br>Runtime: %{y} min<br>"
            "Rating: %{customdata[0]}<br>Country: %{customdata[1]}<extra></extra>"
        ),
        selector=dict(mode="markers"),
    )
    fig.update_xaxes(title="Release year")
    fig.update_yaxes(title="Runtime (minutes)")
    return apply_theme(fig, height=430, title=title)


def bar_seasons_distribution(df: pd.DataFrame, title: str | None = None) -> go.Figure:
    """How many seasons TV shows run."""
    shows = df[(df["type"] == TV_SHOW) & df["seasons"].notna()]
    if shows.empty:
        return empty_figure()
    counts = shows["seasons"].clip(upper=6).value_counts().sort_index()
    labels = [f"{int(s)} season" + ("s" if s != 1 else "") if s < 6 else "6+ seasons" for s in counts.index]
    fig = go.Figure(
        go.Bar(
            x=labels,
            y=counts.values,
            marker=dict(color=counts.values, colorscale=[[0, "#10394A"], [1, "#4CC9F0"]], line_width=0),
            text=counts.values,
            texttemplate="%{text:,}",
            textposition="outside",
            textfont=dict(size=10, color=TEXT_SECONDARY),
            hovertemplate="<b>%{x}</b><br>%{y:,} TV shows<extra></extra>",
        )
    )
    fig.update_xaxes(title=None)
    fig.update_yaxes(title="TV shows")
    return apply_theme(fig, height=360, title=title, showlegend=False)


def funnel_gap_to_netflix(frame: pd.DataFrame, title: str | None = None) -> go.Figure:
    """Horizontal funnel of release-to-Netflix lag buckets."""
    if frame.empty:
        return empty_figure()
    fig = go.Figure(
        go.Funnel(
            y=frame["gap"].astype(str),
            x=frame["titles"],
            marker=dict(color=COLORWAY[: len(frame)]),
            textinfo="value",
            hovertemplate="<b>%{y}</b><br>%{x:,} titles<extra></extra>",
            connector=dict(line=dict(color=GRIDLINE, width=1)),
        )
    )
    return apply_theme(fig, height=380, title=title, showlegend=False)
