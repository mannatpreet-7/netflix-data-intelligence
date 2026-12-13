"""Page 3 — Genre Explorer: popular genres and cross-genre comparisons."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from components.formatting import fmt_float, fmt_int, fmt_pct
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
    "Genre explorer",
    "Genres & Storytelling",
    "Netflix tags every title with one or more genres. This page unpacks which genres dominate, "
    "how movies and TV differ, and which combinations define the catalogue.",
    pills=[f"{fmt_int(len(df))} titles in scope"],
)

if df.empty:
    empty_state("Nothing to explore", "Your current filters exclude every title.")
    st.stop()

callout(
    "How to read this page",
    "Netflix tags every title with one or more <b>genres</b>. A higher bar means a genre appears on more titles. "
    "In the comparison tool, pick any two genres to see them side by side. Remember: one title can belong to "
    "several genres, so the bars add up to more than the number of titles.",
    icon="🎭",
)

genres = an.title_counts(df, "genre_list", "genre")
total_tags = int(genres.sum())
genre_stats = an.coverage_stats(df, "genre_list", "genre")
genre_diversity = an.genre_diversity(df)
tagged = df.loc[df["genre_list"].map(len) > 0]
avg_tags = float(tagged["genre_list"].map(len).mean()) if not tagged.empty else 0.0
multi_tag_share = float((tagged["genre_list"].map(len) > 1).mean() * 100) if not tagged.empty else 0.0

metric_row([
    {
        "label": "Unique genres",
        "value": fmt_int(genre_stats["unique"]),
        "icon": "🎭",
        "sub": f"{fmt_int(total_tags)} total genre tags",
    },
    {
        "label": "Top genre",
        "value": genres.index[0] if not genres.empty else "—",
        "icon": "🥇",
        "sub": f"{fmt_int(genres.iloc[0])} titles" if not genres.empty else "",
    },
    {
        "label": "Avg genres per title",
        "value": fmt_float(avg_tags, 2),
        "icon": "🏷",
        "sub": f"{fmt_pct(multi_tag_share, 0)} carry 2+ genres",
    },
    {
        "label": "Movies vs TV tags",
        "value": f"{int(genre_diversity['movies'].sum()):,} / {int(genre_diversity['tv_shows'].sum()):,}",
        "icon": "⚖️",
        "sub": "Movie / TV genre tags",
    },
    {
        "label": "Genres with 100+ titles",
        "value": fmt_int(int((genres >= 100).sum())),
        "icon": "📊",
        "sub": "Core catalogue pillars",
    },
    {
        "label": "Niche genres",
        "value": fmt_int(int((genres < 20).sum())),
        "icon": "🔍",
        "sub": "Fewer than 20 titles",
    },
])

# ---------------------------------------------------------------------------
# Rankings
# ---------------------------------------------------------------------------
section_header("Genre rankings", "The most common genres, biggest first.")

top_n = st.slider("Number of genres to display", min_value=5, max_value=25, value=12, step=1, key="genre_top_n")

left, right = st.columns([1, 1], gap="medium")

with left:
    with chart_panel(f"Top {top_n} genres", "Titles per genre (a title can hold several genres)"):
        st.plotly_chart(
            vz.bar_genres(an.top_genres(df, top_n)),
            config=PLOTLY_CONFIG, key="genre_explorer_chart_1",
            width="stretch",
        )

with right:
    with chart_panel("Movies vs TV shows", "How the same genres split across formats"):
        st.plotly_chart(
            vz.bar_genres_stacked(an.genres_by_type(df, top_n)),
            config=PLOTLY_CONFIG, key="genre_explorer_chart_2",
            width="stretch",
        )

# ---------------------------------------------------------------------------
# Comparison tool
# ---------------------------------------------------------------------------
section_header("Compare genres", "Pick two genres to compare their catalogue footprint.")

all_genres = sorted({g for lst in df["genre_list"] for g in lst})
if not all_genres:
    empty_state("No genres in this selection", "Try widening the sidebar filters.")
    st.stop()
default_a = all_genres.index("Dramas") if "Dramas" in all_genres else 0
default_b = all_genres.index("Comedies") if "Comedies" in all_genres else min(1, len(all_genres) - 1)

compare_left, compare_right = st.columns(2, gap="medium")
with compare_left:
    genre_a = st.selectbox("Genre A", all_genres, index=default_a, key="genre_a")
with compare_right:
    genre_b = st.selectbox("Genre B", all_genres, index=default_b, key="genre_b")


def genre_profile(frame: pd.DataFrame, genre: str) -> dict:
    """Compute a comparison profile for a single genre."""
    mask = frame["genre_list"].map(lambda g: genre in g)
    subset = frame[mask]
    movies = subset[subset["type"] == "Movie"]
    shows = subset[subset["type"] == "TV Show"]
    return {
        "genre": genre,
        "titles": len(subset),
        "share": round(len(subset) / len(frame) * 100, 1) if len(frame) else 0.0,
        "movies": len(movies),
        "tv_shows": len(shows),
        "movie_pct": round(len(movies) / len(subset) * 100, 1) if len(subset) else 0.0,
        "avg_year": round(float(subset["release_year"].mean()), 0) if subset["release_year"].notna().any() else None,
        "median_runtime": round(float(movies["runtime_minutes"].median()), 0) if movies["runtime_minutes"].notna().any() else None,
        "avg_seasons": round(float(shows["seasons"].mean()), 2) if shows["seasons"].notna().any() else None,
        "adult_share": round(float((subset["maturity"] == "Adults").mean() * 100), 1) if len(subset) else 0.0,
        "top_country": an.coverage_stats(subset, "country_list", "country")["top"] if len(subset) else None,
    }


profile_a = genre_profile(df, genre_a)
profile_b = genre_profile(df, genre_b)

comparison_rows = [
    ("Titles", fmt_int(profile_a["titles"]), fmt_int(profile_b["titles"])),
    ("Share of catalogue", fmt_pct(profile_a["share"]), fmt_pct(profile_b["share"])),
    ("Movies", fmt_int(profile_a["movies"]), fmt_int(profile_b["movies"])),
    ("TV shows", fmt_int(profile_a["tv_shows"]), fmt_int(profile_b["tv_shows"])),
    ("Movie share", fmt_pct(profile_a["movie_pct"]), fmt_pct(profile_b["movie_pct"])),
    ("Avg release year", fmt_float(profile_a["avg_year"], 0), fmt_float(profile_b["avg_year"], 0)),
    ("Median movie runtime", fmt_float(profile_a["median_runtime"], 0, " min"),
     fmt_float(profile_b["median_runtime"], 0, " min")),
    ("Avg seasons (TV)", fmt_float(profile_a["avg_seasons"], 2),
     fmt_float(profile_b["avg_seasons"], 2)),
    ("Adult-rated share", fmt_pct(profile_a["adult_share"]), fmt_pct(profile_b["adult_share"])),
    ("Top country", str(profile_a["top_country"] or "—"), str(profile_b["top_country"] or "—")),
]

left, right = st.columns([1, 1.15], gap="medium")

with left:
    with chart_panel("Head-to-head", f"{genre_a} vs {genre_b}"):
        compare_columns = ["Metric", genre_a, genre_b]
        if genre_a == genre_b:
            # A single-genre selection would otherwise create duplicate columns.
            compare_columns = ["Metric", genre_a, f"{genre_b} (B)"]
        st.dataframe(
            pd.DataFrame(comparison_rows, columns=compare_columns),
            width="stretch",
            hide_index=True,
        )

with right:
    with chart_panel("Volume comparison", "Titles, movies and TV shows side by side"):
        compare_frame = pd.DataFrame(
            {
                "genre": [genre_a, genre_b],
                "titles": [profile_a["titles"], profile_b["titles"]],
            }
        )
        fig = vz.bar_genres(compare_frame)
        fig.update_traces(texttemplate="%{x:,}")
        fig.update_xaxes(title="Titles")
        st.plotly_chart(fig, config=PLOTLY_CONFIG, key="genre_explorer_chart_3", width="stretch")

    with chart_panel("Release profile", "How recently titles in each genre were produced"):
        years = []
        for genre in (genre_a, genre_b):
            values = df.loc[df["genre_list"].map(lambda g, name=genre: name in g), "release_year"].dropna()
            years.extend({"genre": genre, "year": int(y)} for y in values)
        if years:
            st.plotly_chart(
                vz.histogram_two_genres(pd.DataFrame(years)),
                config=PLOTLY_CONFIG, key="genre_explorer_chart_4",
                width="stretch",
            )
        else:
            empty_state("No release years available")

# ---------------------------------------------------------------------------
# Combinations and diversity
# ---------------------------------------------------------------------------
section_header("Genre combinations", "Most titles are tagged with more than one genre.")

left, right = st.columns([1.1, 1], gap="medium")

with left:
    with chart_panel("Most common genre pairings", "Full tag combinations found on a single title"):
        pairs = an.genre_pairings(df, 12)
        if pairs.empty:
            empty_state("No multi-genre titles in this selection")
        else:
            st.plotly_chart(
                vz.bar_genres(pairs.rename(columns={"combo": "genre"})),
                config=PLOTLY_CONFIG, key="genre_explorer_chart_5",
                width="stretch",
            )

with right:
    with chart_panel("Genre share of catalogue", "Relative weight of the top genres"):
        st.plotly_chart(
            vz.treemap_genres(an.top_genres(df, 18)),
            config=PLOTLY_CONFIG, key="genre_explorer_chart_6",
            width="stretch",
        )

# ---------------------------------------------------------------------------
# Growth and matrix
# ---------------------------------------------------------------------------
section_header("Genre momentum", "How the leading genres changed over time.")

latest_release_year = (
    int(df["release_year"].max()) if df["release_year"].notna().any() else 2021
)
growth_max = max(1991, latest_release_year - 1)
growth_default = max(1990, min(2010, growth_max))
growth_start = st.slider(
    "Start year for trend",
    min_value=1990,
    max_value=growth_max,
    value=growth_default,
    key="genre_growth_start",
)

with chart_panel(f"Genre output since {growth_start}", "Titles released per year for the leading genres"):
    growth = an.genre_growth(df, growth_start, top_n=6)
    if growth.empty:
        empty_state("No releases after this year")
    else:
        st.plotly_chart(vz.line_genre_growth(growth), config=PLOTLY_CONFIG, key="genre_explorer_chart_7", width="stretch")

with chart_panel("Genre by country", "Which genres dominate the biggest production markets"):
    st.plotly_chart(
        vz.heatmap_genre_country(an.country_genre_matrix(df)),
        config=PLOTLY_CONFIG, key="genre_explorer_chart_8",
        width="stretch",
    )

with st.expander("Show the full genre table"):
    table = genre_diversity.rename(columns={
        "genre": "Genre", "titles": "Titles", "movies": "Movies",
        "tv_shows": "TV shows", "avg_release_year": "Avg release year",
    })
    st.dataframe(table, width="stretch", hide_index=True)
