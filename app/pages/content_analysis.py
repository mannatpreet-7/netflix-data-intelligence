"""Page 2 — Content Analysis: release trends, additions, durations and ratings."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from components.formatting import fmt_float, fmt_int, fmt_minutes, fmt_pct
from components.page import bootstrap
from components.ui import (
    callout,
    chart_panel,
    empty_state,
    metric_row,
    page_header,
    section_header,
)
from netflix_intel import analytics as an
from netflix_intel import visuals as vz
from netflix_intel.visuals import PLOTLY_CONFIG

df = bootstrap()

page_header(
    "Content analysis",
    "Release Trends & Runtime",
    "Track how Netflix's catalogue evolved: when titles were produced, when they joined the "
    "platform, how long films run and how ratings are spread across formats.",
    pills=[f"{fmt_int(len(df))} titles in scope"],
)

if df.empty:
    empty_state("Nothing to analyse", "Your current filters exclude every title.")
    st.stop()

callout(
    "How to read this page",
    "The cards on top are the headline numbers. Below them, the tabs switch between "
    "<b>annual additions</b>, <b>monthly seasonality</b> and <b>release-to-Netflix lag</b>. "
    "In every chart, a longer bar or higher line simply means <b>more titles</b>.",
    icon="📈",
)

# ---------------------------------------------------------------------------
# Headline numbers
# ---------------------------------------------------------------------------
trend = an.release_year_trend(df)
additions = an.additions_by_year(df)
runtime_stats = an.movie_duration_stats(df)
rating_info = an.rating_insight_numbers(df)

peak_release = int(trend.loc[trend["total"].idxmax(), "year"]) if not trend.empty else None
peak_release_count = int(trend["total"].max()) if not trend.empty else 0
peak_add = additions.loc[additions["total"].idxmax()] if not additions.empty else None
median_year = int(df["release_year"].median()) if df["release_year"].notna().any() else None

metric_row([
    {
        "label": "Most productive year",
        "value": str(peak_release) if peak_release else "—",
        "icon": "🏆",
        "sub": f"{fmt_int(peak_release_count)} titles released",
    },
    {
        "label": "Median release year",
        "value": str(median_year) if median_year else "—",
        "icon": "📅",
        "sub": "Half the library is newer",
    },
    {
        "label": "Busiest addition year",
        "value": str(int(peak_add["year"])) if peak_add is not None else "—",
        "icon": "📥",
        "sub": f"{fmt_int(peak_add['total'])} titles added" if peak_add is not None else "No additions",
    },
    {
        "label": "Median movie runtime",
        "value": fmt_minutes(runtime_stats.get("median")),
        "icon": "⏱",
        "sub": (
            f"IQR {fmt_float(runtime_stats.get('q1'), 0)}–{fmt_float(runtime_stats.get('q3'), 0)} min"
            if runtime_stats else "No movies in scope"
        ),
    },
    {
        "label": "Longest film",
        "value": fmt_minutes(runtime_stats.get("max")),
        "icon": "🎞",
        "sub": f"{fmt_int(runtime_stats.get('long_films', 0))} films over 150 min",
    },
    {
        "label": "Adult-rated share",
        "value": fmt_pct(rating_info.get("adult_share")),
        "icon": "🔞",
        "sub": f"{rating_info.get('top_rating')} is the top rating",
    },
])

# ---------------------------------------------------------------------------
# Release trends
# ---------------------------------------------------------------------------
section_header("Release trends", "The year each title was originally released.")

min_year_data = int(df["release_year"].min()) if df["release_year"].notna().any() else 1925
max_year_data = int(df["release_year"].max()) if df["release_year"].notna().any() else 2021
if max_year_data <= min_year_data:
    # Streamlit sliders require min_value < max_value; widen a flat range by one.
    max_year_data = min_year_data + 1
default_start = max(min_year_data, 1990)
if default_start >= max_year_data:
    default_start = min_year_data

window = st.slider(
    "Focus window (release year)",
    min_value=min_year_data,
    max_value=max_year_data,
    value=(default_start, max_year_data),
    key="content_year_window",
)

trend_windowed = an.release_year_trend(df, min_year=window[0])
if trend_windowed.empty:
    empty_state("No releases in this window", "Widen the release-year window above.")
else:
    with chart_panel(
        f"Titles released per year ({window[0]}–{window[1]})",
        "Movies and TV shows by original release year",
    ):
        st.plotly_chart(vz.line_release_trend(trend_windowed), config=PLOTLY_CONFIG, key="content_analysis_chart_1", width="stretch")

# ---------------------------------------------------------------------------
# Additions
# ---------------------------------------------------------------------------
section_header("When titles joined Netflix", "The year each title was added to the platform.")

tab1, tab2, tab3 = st.tabs(["Annual additions", "Monthly seasonality", "Release-to-Netflix lag"])

with tab1:
    left, right = st.columns([1.4, 1], gap="medium")
    with left:
        with chart_panel("Titles added per year", "Movies vs TV shows added to the platform"):
            st.plotly_chart(
                vz.bar_type_by_year(an.additions_by_year(df)),
                config=PLOTLY_CONFIG, key="content_analysis_chart_2",
                width="stretch",
            )
    with right:
        with chart_panel("Year-over-year change", "Growth rate of annual additions"):
            st.plotly_chart(
                vz.bar_yoy_change(an.additions_by_year(df)),
                config=PLOTLY_CONFIG, key="content_analysis_chart_3",
                width="stretch",
            )

with tab2:
    months = an.additions_by_month(df)
    with chart_panel("Additions by month", "Aggregated across every year in the snapshot"):
        st.plotly_chart(vz.bar_months(months), config=PLOTLY_CONFIG, key="content_analysis_chart_4", width="stretch")
    if months["titles"].sum() > 0:
        st.caption(
            f"Busiest month: **{months.loc[months['titles'].idxmax(), 'month']}** "
            f"({fmt_int(months['titles'].max())} titles) · quietest: "
            f"**{months.loc[months['titles'].idxmin(), 'month']}** ({fmt_int(months['titles'].min())} titles)."
        )

with tab3:
    left, right = st.columns([1.2, 1], gap="medium")
    with left:
        with chart_panel("Release-to-Netflix gap", "How long after release a title was added"):
            st.plotly_chart(
                vz.bar_gap_to_netflix(an.years_to_netflix(df)),
                config=PLOTLY_CONFIG, key="content_analysis_chart_5",
                width="stretch",
            )
    with right:
        with chart_panel("Same-year additions", "Titles that joined Netflix in their release year"):
            gap = an.years_to_netflix(df)
            same_year = int(gap.loc[gap["gap"].astype(str) == "Same year", "titles"].sum())
            share = same_year / len(df) * 100 if len(df) else 0
            lag = df["years_to_netflix"].dropna()
            lag_html = ""
            if not lag.empty:
                lag_html = (
                    f"Median lag: <b style='color:#fff'>{lag.median():.0f} year(s)</b><br>"
                    f"Average lag: <b style='color:#fff'>{lag.mean():.1f} year(s)</b><br>"
                    f"Oldest title added: <b style='color:#fff'>{int(lag.max())} years</b> after release"
                )
            else:
                lag_html = "No release dates available for this selection."
            st.markdown(
                f"""
                <div style="padding:18px 8px 10px 8px;">
                    <div style="font-size:2.4rem;font-weight:800;color:#fff;line-height:1.1;">
                        {share:.1f}%</div>
                    <div style="color:#9A9AA6;font-size:0.85rem;margin-top:4px;">
                        {fmt_int(same_year)} of {fmt_int(len(df))} titles were added within the
                        same calendar year they were released.
                    </div>
                </div>
                <div class="nf-panel" style="padding:14px 16px;">
                    <div class="nf-panel-desc" style="padding:0;line-height:1.7;">
                        {lag_html}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

# ---------------------------------------------------------------------------
# Durations
# ---------------------------------------------------------------------------
section_header("Movie durations", "How long Netflix films are, in minutes.")

movies = df[df["type"] == "Movie"]
if movies.empty:
    empty_state("No movies in the current selection", "Remove the TV-show filter to see runtime analysis.")
else:
    left, right = st.columns([1.45, 1], gap="medium")
    with left:
        with chart_panel("Runtime distribution", f"{fmt_int(len(movies))} movies, 10-minute bins"):
            st.plotly_chart(
                vz.histogram_duration(an.duration_histogram(df)),
                config=PLOTLY_CONFIG, key="content_analysis_chart_6",
                width="stretch",
            )
    with right:
        with chart_panel("Runtime by audience", "Box plot of movie length per maturity band"):
            st.plotly_chart(vz.box_duration_by_type(df), config=PLOTLY_CONFIG, key="content_analysis_chart_7", width="stretch")

    with chart_panel("Longest movies by genre", "Median runtime per genre (genres with 5+ films)"):
        st.plotly_chart(
            vz.bar_runtime_by_genre(an.runtime_by_genre(df, 12)),
            config=PLOTLY_CONFIG, key="content_analysis_chart_8",
            width="stretch",
        )

    with st.expander("Show detailed runtime statistics"):
        stats_frame = pd.DataFrame(
            {
                "Statistic": [
                    "Count", "Mean", "Median", "Std. deviation", "Minimum", "Q1", "Q3",
                    "Maximum", "Trimmed mean (IQR)", "Outliers removed",
                    "Films < 60 min", "Films > 150 min",
                ],
                "Value": [
                    fmt_int(runtime_stats.get("count")),
                    fmt_float(runtime_stats.get("mean")),
                    fmt_float(runtime_stats.get("median")),
                    fmt_float(runtime_stats.get("std")),
                    fmt_float(runtime_stats.get("min"), 0),
                    fmt_float(runtime_stats.get("q1")),
                    fmt_float(runtime_stats.get("q3")),
                    fmt_float(runtime_stats.get("max"), 0),
                    fmt_float(runtime_stats.get("trimmed_mean")),
                    fmt_int(runtime_stats.get("outliers")),
                    fmt_int(runtime_stats.get("short_films")),
                    fmt_int(runtime_stats.get("long_films")),
                ],
            }
        )
        st.dataframe(stats_frame, width="stretch", hide_index=True)

# ---------------------------------------------------------------------------
# Ratings
# ---------------------------------------------------------------------------
section_header("Ratings landscape", "Which audience ratings the titles carry.")

left, right = st.columns([1.1, 1], gap="medium")

with left:
    with chart_panel("Rating composition by format", "100% stacked share of ratings per content type"):
        st.plotly_chart(vz.bar_rating_share_by_type(df), config=PLOTLY_CONFIG, key="content_analysis_chart_9", width="stretch")

with right:
    with chart_panel("Rating volume heatmap", "Titles per rating and format"):
        st.plotly_chart(
            vz.heatmap_rating_type(an.rating_type_matrix(df)),
            config=PLOTLY_CONFIG, key="content_analysis_chart_10",
            width="stretch",
        )

with st.expander("Show decade-by-decade numbers"):
    decades = an.decades_summary(df)
    if decades.empty:
        empty_state("No release years available")
    else:
        st.dataframe(
            decades.rename(columns={
                "decade": "Decade", "Movie": "Movies", "TV Show": "TV shows", "total": "Total",
            }),
            width="stretch",
            hide_index=True,
        )
