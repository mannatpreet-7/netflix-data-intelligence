"""Page 4 — Country Analysis: global content distribution."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from components.formatting import fmt_float, fmt_int, fmt_minutes, fmt_pct
from components.page import bootstrap
from components.ui import (  # noqa: E402
    callout,
    chart_panel,
    empty_state,
    metric_row,
    page_header,
    section_header,
)
from netflix_intel import analytics as an  # noqa: E402
from netflix_intel import visuals as vz  # noqa: E402
from netflix_intel.visuals import PLOTLY_CONFIG  # noqa: E402

df = bootstrap()

page_header(
    "Country analysis",
    "Global Production Footprint",
    "Netflix is a global platform, but production is concentrated. Explore which countries supply the "
    "catalogue, how their output is composed and where international co-productions fit in.",
    pills=[f"{len(df):,} titles in scope"],
)

if df.empty:
    empty_state("Nothing to map", "Your current filters exclude every title.")
    st.stop()

callout(
    "How to read this page",
    "Each country is counted once for every title it co-produced, so one title can appear under several countries. "
    "Darker red on the map means more titles. Use the dropdown under <b>Country deep dive</b> to inspect a single "
    "country in detail.",
    icon="🌍",
)

summary = an.country_summary(df)
if summary.empty:
    empty_state(
        "No country information in this selection",
        "The titles in scope have no country metadata; widen or change the sidebar filters.",
    )
    st.stop()
coverage = an.coverage_stats(df)
unknown = int((df["country_list"].map(len) == 0).sum())
top5_share = round(float(summary.head(5)["titles"].sum() / len(df) * 100), 1) if not summary.empty else 0.0

metric_row([
    {
        "label": "Countries represented",
        "value": fmt_int(coverage["unique"]),
        "icon": "🌍",
        "sub": f"{fmt_int(coverage['titles_with_value'])} titles have country data",
    },
    {
        "label": "Top producer",
        "value": str(coverage["top"] or "—"),
        "icon": "🏅",
        "sub": f"{fmt_int(coverage['top_count'])} titles",
    },
    {
        "label": "Top 5 concentration",
        "value": fmt_pct(top5_share),
        "icon": "📌",
        "sub": "Share of catalogue from 5 countries",
    },
    {
        "label": "Multi-country titles",
        "value": fmt_int(int((df["country_list"].map(len) > 1).sum())),
        "icon": "🤝",
        "sub": f"{fmt_pct(float((df['country_list'].map(len) > 1).mean() * 100))} of titles",
    },
    {
        "label": "Missing country",
        "value": fmt_int(unknown),
        "icon": "❔",
        "sub": f"{fmt_pct(unknown / len(df) * 100)} of titles",
    },
    {
        "label": "Avg countries / title",
        "value": fmt_float(coverage["avg_per_title"], 2),
        "icon": "🧮",
        "sub": "Co-production intensity",
    },
])

# ---------------------------------------------------------------------------
# World map
# ---------------------------------------------------------------------------
section_header("World view", "How many titles each country produced.")

with chart_panel("Titles produced per country", "Hover any country for its catalogue share"):
    st.plotly_chart(vz.choropleth_countries(summary), config=PLOTLY_CONFIG, key="country_analysis_chart_1", width="stretch")

with st.expander("Countries with no mapped data"):
    unmapped = summary[summary["country"].isin(
        ["West Germany", "East Germany", "Soviet Union", "Vatican City"]
    )]
    if unmapped.empty:
        st.caption("Every country in the dataset resolves to a map location.")
    else:
        st.dataframe(unmapped, width="stretch", hide_index=True)

# ---------------------------------------------------------------------------
# Rankings
# ---------------------------------------------------------------------------
section_header("Rankings", "The busiest producing countries, in order.")

top_n = st.slider("Countries to display", min_value=5, max_value=25, value=12, key="country_top_n")

left, right = st.columns([1, 1], gap="medium")

with left:
    with chart_panel(f"Top {top_n} countries by volume", "Titles per country"):
        st.plotly_chart(
            vz.bar_top_countries(an.top_countries(df, top_n)),
            config=PLOTLY_CONFIG, key="country_analysis_chart_2",
            width="stretch",
        )

with right:
    with chart_panel("Movies vs TV shows", "Format split for the same countries"):
        st.plotly_chart(
            vz.bar_country_breakdown(an.country_type_breakdown(df, top_n)),
            config=PLOTLY_CONFIG, key="country_analysis_chart_3",
            width="stretch",
        )

# ---------------------------------------------------------------------------
# Country deep dive
# ---------------------------------------------------------------------------
section_header("Country deep dive", "Pick a country for a full profile.")

country_options = summary["country"].tolist()
selected_country = st.selectbox(
    "Country",
    country_options,
    index=0,
    key="country_focus",
    help="Only countries present in the current selection are listed.",
)

country_rows = df[df["country_list"].map(lambda lst: selected_country in lst)]
country_stats = summary.set_index("country").loc[selected_country]
country_genres = an.title_counts(country_rows, "genre_list", "genre").head(10)
country_decade = an.decades_summary(country_rows)
country_movies = country_rows[country_rows["type"] == "Movie"]
country_shows = country_rows[country_rows["type"] == "TV Show"]

metric_row([
    {
        "label": f"{selected_country} titles",
        "value": fmt_int(len(country_rows)),
        "icon": "🎬",
        "sub": f"{fmt_pct(country_stats['share_pct'])} of the catalogue",
    },
    {
        "label": "Movies",
        "value": fmt_int(country_stats["movies"]),
        "icon": "🍿",
        "sub": f"{fmt_pct(country_stats['movie_share_pct'])} of its output",
    },
    {
        "label": "TV shows",
        "value": fmt_int(country_stats["tv_shows"]),
        "icon": "📺",
        "sub": f"{fmt_pct(100 - country_stats['movie_share_pct'])} of its output",
    },
    {
        "label": "Avg release year",
        "value": fmt_float(country_stats["avg_release_year"], 0),
        "icon": "📅",
        "sub": "Production recency",
    },
    {
        "label": "Median runtime",
        "value": fmt_minutes(
            country_movies["runtime_minutes"].median()
            if country_movies["runtime_minutes"].notna().any() else None
        ),
        "icon": "⏱",
        "sub": "Movies only",
    },
    {
        "label": "Avg seasons",
        "value": fmt_float(
            country_shows["seasons"].mean() if country_shows["seasons"].notna().any() else None,
            2,
        ),
        "icon": "📼",
        "sub": "TV shows only",
    },
])

left, right = st.columns([1, 1], gap="medium")

with left:
    with chart_panel(f"{selected_country} — top genres", "Most frequent genre tags"):
        if country_genres.empty:
            empty_state("No genre information")
        else:
            st.plotly_chart(
                vz.bar_genres(
                    country_genres.rename_axis("genre").reset_index(name="titles")
                ),
                config=PLOTLY_CONFIG, key="country_analysis_chart_4",
                width="stretch",
            )

with right:
    with chart_panel(f"{selected_country} — release decades", "Titles by production decade"):
        if country_decade.empty:
            empty_state("No release-year information")
        else:
            fig = vz.bar_gap_to_netflix(
                pd.DataFrame({"gap": country_decade["decade"].astype(str) + "s", "titles": country_decade["total"]})
            )
            fig.update_xaxes(title="Decade")
            st.plotly_chart(fig, config=PLOTLY_CONFIG, key="country_analysis_chart_5", width="stretch")

# ---------------------------------------------------------------------------
# Cross analysis
# ---------------------------------------------------------------------------
section_header("Production patterns", "Extra comparisons between countries.")

left, right = st.columns([1.15, 1], gap="medium")

with left:
    with chart_panel("Country output vs average release year", "Bubble size and colour reflect catalogue shape"):
        top_for_scatter = summary.head(30)
        st.plotly_chart(
            vz.scatter_country_output(top_for_scatter),
            config=PLOTLY_CONFIG, key="country_analysis_chart_6",
            width="stretch",
        )

with right:
    with chart_panel("Average movie runtime by country", "Markets with at least 5 films"):
        runtime_frame = an.country_runtime_stats(df, 12)
        if runtime_frame.empty:
            empty_state("Not enough movies in this selection")
        else:
            st.plotly_chart(
                vz.bar_country_runtime(runtime_frame),
                config=PLOTLY_CONFIG, key="country_analysis_chart_7",
                width="stretch",
            )

with chart_panel("Genre mix by country", "Top 8 countries against the 10 leading genres"):
    st.plotly_chart(
        vz.heatmap_genre_country(an.country_genre_matrix(df)),
        config=PLOTLY_CONFIG, key="country_analysis_chart_8",
        width="stretch",
    )

with st.expander("Show the full country table"):
    table = summary.rename(columns={
        "country": "Country", "titles": "Titles", "movies": "Movies", "tv_shows": "TV shows",
        "avg_release_year": "Avg release year", "share_pct": "Share %",
        "movie_share_pct": "Movie share %",
    })
    st.dataframe(table, width="stretch", hide_index=True)
