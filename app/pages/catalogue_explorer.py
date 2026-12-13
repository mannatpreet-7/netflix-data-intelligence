"""Page 5 — Catalogue Explorer: search, filter and inspect individual titles."""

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
    title_card,
)
from netflix_intel import analytics as an  # noqa: E402
from netflix_intel import visuals as vz  # noqa: E402
from netflix_intel.visuals import PLOTLY_CONFIG  # noqa: E402

df = bootstrap()

page_header(
    "Catalogue explorer",
    "Find Any Title",
    "Search the full catalogue by title, director, cast or description, then narrow by genre, "
    "rating, format and year. Open any title for its complete metadata.",
    pills=[f"{len(df):,} titles searchable"],
)

if df.empty:
    empty_state("Nothing to search", "Your current filters exclude every title.")
    st.stop()

callout(
    "How to search",
    "Type any word into the search box to match a <b>title, director, actor, genre or description</b>. "
    "Use the filters and the sort menu to narrow the list. Scroll to <b>Title inspector</b> to open any "
    "result and see its full details, or download the results as a CSV.",
    icon="🔎",
)

# ---------------------------------------------------------------------------
# Search controls
# ---------------------------------------------------------------------------
search_col, sort_col = st.columns([2.2, 1], gap="medium")

with search_col:
    query = st.text_input(
        "Search",
        placeholder="Search titles, directors, cast or descriptions…",
        key="catalogue_query",
        label_visibility="collapsed",
    )

with sort_col:
    sort_mode = st.selectbox(
        "Sort by",
        ["Newest additions", "Oldest additions", "Release year (newest)", "Release year (oldest)",
         "Title A→Z", "Longest runtime", "Shortest runtime"],
        key="catalogue_sort",
        label_visibility="collapsed",
    )

advanced_cols = st.columns([1, 1, 1, 1], gap="small")
with advanced_cols[0]:
    genre_filter = st.multiselect("Genre", sorted({g for lst in df["genre_list"] for g in lst}),
                                  placeholder="Any genre", key="cat_genres")
with advanced_cols[1]:
    rating_filter = st.multiselect("Rating", df["rating"].value_counts().index.tolist(),
                                   placeholder="Any rating", key="cat_ratings")
with advanced_cols[2]:
    type_filter = st.segmented_control("Format", ["All", "Movie", "TV Show"], default="All",
                                       key="cat_type") or "All"
with advanced_cols[3]:
    runtime_values = df["runtime_minutes"].dropna()
    if runtime_values.empty:
        min_runtime, max_runtime = 0, 300
    else:
        min_runtime = int(runtime_values.min())
        max_runtime = int(runtime_values.max())
    if max_runtime <= min_runtime:
        # Streamlit sliders require min_value < max_value.
        max_runtime = min_runtime + 1
    runtime_range = st.slider("Movie runtime (min)", min_value=min_runtime, max_value=max_runtime,
                              value=(min_runtime, max_runtime), key="cat_runtime",
                              disabled=(type_filter == "TV Show"))

result = df

if query and query.strip():
    needle = query.strip()
    mask = (
        df["title"].astype("string").str.contains(needle, case=False, na=False, regex=False)
        | df["director"].astype("string").str.contains(needle, case=False, na=False, regex=False)
        | df["cast"].astype("string").str.contains(needle, case=False, na=False, regex=False)
        | df["description"].astype("string").str.contains(needle, case=False, na=False, regex=False)
        | df["listed_in"].astype("string").str.contains(needle, case=False, na=False, regex=False)
    )
    result = result[mask]

if genre_filter:
    wanted = set(genre_filter)
    result = result[result["genre_list"].map(lambda lst: bool(wanted.intersection(lst)))]
if rating_filter:
    result = result[result["rating"].isin(rating_filter)]
if type_filter != "All":
    result = result[result["type"] == type_filter]
if type_filter != "TV Show":
    result = result[
        result["runtime_minutes"].isna()
        | result["runtime_minutes"].between(runtime_range[0], runtime_range[1])
    ]

sort_map = {
    "Newest additions": ("date_added", False),
    "Oldest additions": ("date_added", True),
    "Release year (newest)": ("release_year", False),
    "Release year (oldest)": ("release_year", True),
    "Title A→Z": ("title", True),
    "Longest runtime": ("runtime_minutes", False),
    "Shortest runtime": ("runtime_minutes", True),
}
sort_col_name, ascending = sort_map[sort_mode]
result = result.sort_values(sort_col_name, ascending=ascending, na_position="last")

# ---------------------------------------------------------------------------
# Result summary
# ---------------------------------------------------------------------------
matched = len(result)
share = matched / len(df) * 100 if len(df) else 0.0
result_movies = int((result["type"] == "Movie").sum())
result_shows = int((result["type"] == "TV Show").sum())
result_countries = len({c for lst in result["country_list"] for c in lst})

metric_row([
    {
        "label": "Matching titles",
        "value": fmt_int(matched),
        "icon": "🔎",
        "sub": f"{fmt_pct(share)} of the current selection",
    },
    {"label": "Movies", "value": fmt_int(result_movies), "icon": "🍿", "sub": ""},
    {"label": "TV shows", "value": fmt_int(result_shows), "icon": "📺", "sub": ""},
    {"label": "Countries", "value": fmt_int(result_countries), "icon": "🌍", "sub": "Represented in results"},
    {
        "label": "Avg runtime",
        "value": fmt_minutes(
            result["runtime_minutes"].median()
            if result["runtime_minutes"].notna().any() else None
        ),
        "icon": "⏱",
        "sub": "Median of matching movies",
    },
    {
        "label": "Avg release year",
        "value": fmt_float(
            result["release_year"].mean() if result["release_year"].notna().any() else None, 0
        ),
        "icon": "📅",
        "sub": "Matching titles",
    },
])

st.markdown("<div class='nf-divider'></div>", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Highlights
# ---------------------------------------------------------------------------
if matched == 0:
    empty_state("No titles match your search", "Try a shorter query or clear a filter.")
else:
    section_header("Top picks", "The first six results for the current search and sort order.")

    preview = result.head(6)
    columns = st.columns(3, gap="medium")
    for index, (_, row) in enumerate(preview.iterrows()):
        with columns[index % 3]:
            st.markdown(title_card(row), unsafe_allow_html=True)
            st.write("")

    # -----------------------------------------------------------------------
    # Insights about the result set
    # -----------------------------------------------------------------------
    section_header("Result insights", "Computed from the matching titles only.")

    left, right = st.columns([1, 1], gap="medium")

    with left:
        with chart_panel("Genre mix in results", "Top genres among matching titles"):
            mix = an.title_counts(result, "genre_list", "genre").head(8)
            if mix.empty:
                empty_state("No genres to show")
            else:
                st.plotly_chart(
                    vz.bar_genres(mix.rename_axis("genre").reset_index(name="titles")),
                    config=PLOTLY_CONFIG, key="catalogue_explorer_chart_1",
                    width="stretch",
                )

    with right:
        with chart_panel("Release timeline", "Matching titles by release year"):
            timeline = an.release_year_trend(result, min_year=int(result["release_year"].min()) if result["release_year"].notna().any() else None)
            if timeline.empty:
                empty_state("No release years to show")
            else:
                st.plotly_chart(vz.line_release_trend(timeline), config=PLOTLY_CONFIG, key="catalogue_explorer_chart_2", width="stretch")

    # -----------------------------------------------------------------------
    # Title inspector
    # -----------------------------------------------------------------------
    section_header("Title inspector", "Open any matching title for the full record.")

    titles = result["title"].tolist()
    selected_title = st.selectbox(
        f"Choose from {len(titles):,} matching titles",
        titles,
        index=0,
        key="catalogue_inspect",
    )
    record = result[result["title"] == selected_title].iloc[0]

    info_left, info_right = st.columns([1.6, 1], gap="medium")

    with info_left:
        st.markdown(title_card(record), unsafe_allow_html=True)
        st.markdown(
            f"""
            <div class="nf-panel" style="margin-top:12px;padding:16px 18px;">
                <div class="nf-panel-title" style="padding:0 0 8px 0;">Full description</div>
                <div style="font-size:0.86rem;color:#B9B9C4;line-height:1.65;">
                    {str(record['description'])}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        detail_rows = [
            ("Show ID", str(record["show_id"])),
            ("Type", str(record["type"])),
            ("Release year", f"{int(record['release_year'])}" if pd.notna(record["release_year"]) else "—"),
            ("Date added", f"{record['date_added']:%d %B %Y}" if pd.notna(record["date_added"]) else "Unknown"),
            ("Rating", str(record["rating"])),
            ("Duration", str(record["duration"]) if pd.notna(record["duration"]) else "—"),
            ("Directors", str(record["director"]) if pd.notna(record["director"]) else "Not listed"),
            ("Cast", str(record["cast"]) if pd.notna(record["cast"]) else "Not listed"),
            ("Countries", str(record["country"]) if pd.notna(record["country"]) else "Not listed"),
            ("Genres", str(record["listed_in"])),
        ]
        with st.expander("Complete record", expanded=False):
            st.dataframe(
                pd.DataFrame(detail_rows, columns=["Field", "Value"]),
                width="stretch",
                hide_index=True,
            )

    with info_right:
        with chart_panel("Where it sits", "This title vs the full catalogue"):
            benchmark = pd.DataFrame(
                [
                    {"Metric": "Release year",
                     "Title": int(record["release_year"]) if pd.notna(record["release_year"]) else None,
                     "Catalogue median": float(df["release_year"].median())},
                    {"Metric": "Runtime (min)",
                     "Title": float(record["runtime_minutes"]) if pd.notna(record["runtime_minutes"]) else None,
                     "Catalogue median": float(df["runtime_minutes"].median())},
                    {"Metric": "Seasons",
                     "Title": float(record["seasons"]) if pd.notna(record["seasons"]) else None,
                     "Catalogue median": float(df["seasons"].median())},
                ]
            )
            st.dataframe(benchmark, width="stretch", hide_index=True)

            same_genre = df[df["genre_list"].map(lambda g: bool(set(record["genre_list"]).intersection(g)))]
            st.markdown(
                f"""
                <div class="nf-panel" style="padding:14px 16px;margin-top:10px;">
                    <div class="nf-panel-desc" style="padding:0;line-height:1.7;">
                        Titles sharing at least one genre:
                        <b style="color:#fff">{len(same_genre):,}</b><br>
                        Same primary country:
                        <b style="color:#fff">{int((df['primary_country'] == record['primary_country']).sum()):,}</b><br>
                        Same rating:
                        <b style="color:#fff">{int((df['rating'] == record['rating']).sum()):,}</b>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    # -----------------------------------------------------------------------
    # Full results table
    # -----------------------------------------------------------------------
    section_header("All matching titles", "Sorted by your chosen order.")

    table = result[[
        "title", "type", "release_year", "rating", "duration", "primary_country",
        "primary_genre", "date_added",
    ]].rename(columns={
        "title": "Title", "type": "Type", "release_year": "Year", "rating": "Rating",
        "duration": "Duration", "primary_country": "Country", "primary_genre": "Primary genre",
        "date_added": "Added",
    })
    table["Added"] = pd.to_datetime(table["Added"], errors="coerce").dt.date

    st.dataframe(table, width="stretch", height=430, hide_index=True)

    st.download_button(
        "⬇ Download these results as CSV",
        data=table.to_csv(index=False).encode("utf-8"),
        file_name="netflix_catalogue_selection.csv",
        mime="text/csv",
    )
