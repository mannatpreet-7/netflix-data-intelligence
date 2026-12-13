"""Page 1 — Overview dashboard."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from components.formatting import fmt_float, fmt_int, fmt_minutes, fmt_signed_pct
from components.page import bootstrap
from components.ui import (
    callout,
    chart_panel,
    empty_state,
    metric_row,
    page_header,
    plain_words,
    render_glossary,
    render_insights,
    section_header,
)
from netflix_intel import analytics as an
from netflix_intel import visuals as vz
from netflix_intel.visuals import PLOTLY_CONFIG

df = bootstrap()
metrics = an.overview_metrics(df)
report = metrics.get("report", {})
top_ratings = ", ".join(df["rating"].value_counts().head(3).index) if not df.empty else ""

snapshot_label = (
    f"Snapshot {df['date_added'].max():%b %Y}"
    if df["date_added"].notna().any()
    else "Snapshot n/a"
)

page_header(
    "Executive summary",
    "Netflix Data Intelligence",
    "A premium analytics workspace for the Netflix catalogue — every figure below is computed "
    "live from the cleaned Kaggle dataset, from catalogue composition to global production.",
    pills=[
        f"{fmt_int(metrics['total_titles'])} titles",
        f"{fmt_int(metrics['unique_countries'])} countries",
        f"{fmt_int(metrics['unique_genres'])} genres",
        snapshot_label,
    ],
)

if df.empty:
    empty_state("No titles match the current filters", "Relax the sidebar filters to see the overview.")
    st.stop()

callout(
    "New here? Read this first",
    "Use the <b>sidebar on the left</b> to filter by content type, year, country, genre or age rating — "
    "every number and chart below updates instantly. This page gives the <b>big picture</b>; open the other "
    "pages from the menu for more detail. Unsure what a word means? There's a glossary at the bottom.",
    icon="🧭",
)

# ---------------------------------------------------------------------------
# KPI row 1 — catalogue size
# ---------------------------------------------------------------------------
section_header("The catalogue at a glance", "Six numbers that summarise the whole Netflix library.")
metric_row([
    {
        "label": "Total titles",
        "value": fmt_int(metrics["total_titles"]),
        "icon": "🎬",
        "sub": f"{fmt_int(metrics['unique_directors'])} directors · {fmt_int(metrics['unique_actors'])} actors",
    },
    {
        "label": "Movies",
        "value": fmt_int(metrics["movies"]),
        "icon": "🍿",
        "sub": f"{fmt_float(metrics['movie_share'])}% of the catalogue",
    },
    {
        "label": "TV shows",
        "value": fmt_int(metrics["tv_shows"]),
        "icon": "📺",
        "sub": f"{fmt_float(metrics['show_share'])}% · avg {fmt_float(metrics['avg_seasons'], 2)} seasons",
    },
    {
        "label": "Countries",
        "value": fmt_int(metrics["unique_countries"]),
        "icon": "🌍",
        "sub": f"Top: {metrics['top_country']} ({fmt_int(metrics['top_country_titles'])})",
    },
    {
        "label": "Genres",
        "value": fmt_int(metrics["unique_genres"]),
        "icon": "🎭",
        "sub": f"Top: {metrics['top_genre']}",
    },
    {
        "label": "Age ratings",
        "value": fmt_int(metrics["unique_ratings"]),
        "icon": "🔖",
        "sub": f"Top: {top_ratings}",
    },
])

# ---------------------------------------------------------------------------
# KPI row 2 — growth & quality
# ---------------------------------------------------------------------------
growth = metrics["last_year_growth_pct"]
latest_year = metrics["latest_added_year"]
section_header("Growth & quality", "How much content was added recently, and how clean the data is.")
metric_row([
    {
        "label": f"Added in {latest_year}",
        "value": fmt_int(metrics["last_year_additions"]),
        "icon": "📈",
        "trend": (
            f"{fmt_signed_pct(growth)} vs {latest_year - 1}" if growth is not None else None
        ),
        "trend_up": growth is None or float(growth) >= 0,
        "sub": "Latest year in the snapshot",
    },
    {
        "label": "Avg movie runtime",
        "value": fmt_minutes(metrics["avg_movie_runtime"]),
        "icon": "⏱",
        "sub": f"Median {fmt_minutes(metrics['median_movie_runtime'])}",
    },
    {
        "label": "Release span",
        "value": (
            f"{metrics['catalogue_from']}–{metrics['catalogue_to']}"
            if metrics["catalogue_from"] and metrics["catalogue_to"]
            else "—"
        ),
        "icon": "🗓",
        "sub": (
            f"{int(metrics['catalogue_to']) - int(metrics['catalogue_from'])} years of content"
            if metrics["catalogue_from"] and metrics["catalogue_to"]
            else "No release years in scope"
        ),
    },
    {
        "label": "Multi-country titles",
        "value": f"{fmt_float(metrics['multi_country_share'])}%",
        "icon": "🤝",
        "sub": "Co-productions across borders",
    },
    {
        "label": "Clean records",
        "value": fmt_int(report.get("final_rows", len(df))),
        "icon": "✅",
        "sub": f"{fmt_int(report.get('duplicates_removed', 0))} duplicates removed",
    },
    {
        "label": "Records repaired",
        "value": fmt_int(
            int(report.get("swapped_rating_duration_rows", 0))
            + int(report.get("duplicates_removed", 0))
        ),
        "icon": "🛠",
        "sub": "Rating/duration + duplicate fixes",
    },
])

# ---------------------------------------------------------------------------
# Composition
# ---------------------------------------------------------------------------
section_header("Catalogue composition", "What kinds of titles the library contains, and who they are made for.")
plain_words("Tip: hover over any chart to see the exact numbers behind it.")

left, right = st.columns([1, 1.35], gap="medium")

with left:
    with chart_panel("Movies vs TV shows", "Share of the catalogue by format"):
        st.plotly_chart(
            vz.donut_content_type(an.content_type_split(df)),
            config=PLOTLY_CONFIG, key="overview_chart_1",
            width="stretch",
        )

with right:
    with chart_panel("Age rating distribution", "Titles per maturity rating, split by format"):
        st.plotly_chart(
            vz.bar_ratings(an.ratings_distribution(df, by_type=True)),
            config=PLOTLY_CONFIG, key="overview_chart_2",
            width="stretch",
        )

left, right = st.columns([1.1, 1], gap="medium")

with left:
    with chart_panel("Top 10 production countries", "Titles per country (co-productions counted once per country)"):
        st.plotly_chart(
            vz.bar_top_countries(an.top_countries(df, 10)),
            config=PLOTLY_CONFIG, key="overview_chart_3",
            width="stretch",
        )

with right:
    with chart_panel("Audience mix", "Catalogue share by maturity band"):
        st.plotly_chart(
            vz.bar_maturity_mix(an.maturity_mix(df)),
            config=PLOTLY_CONFIG, key="overview_chart_4",
            width="stretch",
        )

# ---------------------------------------------------------------------------
# Additions timeline
# ---------------------------------------------------------------------------
section_header("Catalogue growth", "When titles were added to Netflix over time.")

tab_month, tab_year = st.tabs(["Monthly timeline", "Annual additions"])

with tab_month:
    st.plotly_chart(
        vz.area_additions_timeline(an.additions_monthly_timeline(df)),
        config=PLOTLY_CONFIG, key="overview_chart_5",
        width="stretch",
    )

with tab_year:
    st.plotly_chart(
        vz.bar_type_by_year(an.additions_by_year(df)),
        config=PLOTLY_CONFIG, key="overview_chart_6",
        width="stretch",
    )

# ---------------------------------------------------------------------------
# Highlights
# ---------------------------------------------------------------------------
section_header("What the numbers say", "Short, automatic notes generated from the data shown above.")
render_insights(an.generate_insights(df), max_items=4)

with st.expander("See the yearly numbers"):
    additions = an.additions_by_year(df)
    if additions.empty:
        empty_state("No additions in the current selection")
    else:
        st.dataframe(
            additions.rename(columns={
                "year": "Year", "Movie": "Movies", "TV Show": "TV shows",
                "total": "Total", "yoy_pct": "YoY %",
            }).round({"YoY %": 1}),
            width="stretch",
            hide_index=True,
        )

render_glossary()
