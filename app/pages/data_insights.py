"""Page 6 — Data Insights: automatically generated, data-backed conclusions."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from components.formatting import fmt_int
from components.page import bootstrap
from components.ui import (  # noqa: E402
    callout,
    chart_panel,
    empty_state,
    insight_card,
    metric_row,
    page_header,
    render_insights,
    section_header,
)
from netflix_intel import analytics as an  # noqa: E402
from netflix_intel import visuals as vz  # noqa: E402
from netflix_intel.visuals import PLOTLY_CONFIG  # noqa: E402

df = bootstrap()
metrics = an.overview_metrics(df)
report = metrics.get("report", {})

page_header(
    "Data insights",
    "What the Data Actually Says",
    "Every statement on this page is derived programmatically from the cleaned dataset — no manually "
    "written findings, no placeholder numbers. Change the sidebar filters and the conclusions update.",
    pills=[
        f"{len(df):,} titles analysed",
        f"{len(an.generate_insights(df))} insights generated",
    ],
)

if df.empty:
    empty_state("No data to analyse", "Your current filters exclude every title.")
    st.stop()

callout(
    "What this page does",
    "It reads the data for you. Every card and note below is <b>calculated automatically</b> from the titles "
    "currently selected — nothing is typed in by hand. Change the sidebar filters and the conclusions change too.",
    icon="💡",
)

insights = an.generate_insights(df)

# ---------------------------------------------------------------------------
# Summary
# ---------------------------------------------------------------------------
category_counts = pd.Series([i.category for i in insights]).value_counts()

metric_row([
    {
        "label": "Insights generated",
        "value": fmt_int(len(insights)),
        "icon": "💡",
        "sub": f"Across {category_counts.size} categories",
    },
    {
        "label": "Titles analysed",
        "value": fmt_int(len(df)),
        "icon": "🎬",
        "sub": "Current filtered selection",
    },
    {
        "label": "Top category",
        "value": str(category_counts.index[0]) if category_counts.size else "—",
        "icon": "🏷",
        "sub": f"{int(category_counts.iloc[0])} insights" if category_counts.size else "",
    },
    {
        "label": "Countries analysed",
        "value": fmt_int(metrics["unique_countries"]),
        "icon": "🌍",
        "sub": f"Top: {metrics['top_country']}",
    },
    {
        "label": "Genres analysed",
        "value": fmt_int(metrics["unique_genres"]),
        "icon": "🎭",
        "sub": f"Top: {metrics['top_genre']}",
    },
    {
        "label": "Data quality",
        "value": fmt_int(report.get("final_rows", len(df))),
        "icon": "✅",
        "sub": "Clean rows after repair",
    },
])

# ---------------------------------------------------------------------------
# Insight feed
# ---------------------------------------------------------------------------
section_header("Insight feed", "Short findings, generated from your current selection.")

left, right = st.columns([2, 1], gap="medium")

with left:
    render_insights(insights)

with right:
    with chart_panel("Insight coverage", "How many insights each category produced"):
        cat_frame = category_counts.rename_axis("category").reset_index(name="insights")
        st.plotly_chart(
            vz.bar_genres(cat_frame.rename(columns={"category": "genre", "insights": "titles"})),
            config=PLOTLY_CONFIG, key="data_insights_chart_1",
            width="stretch",
        )

    with chart_panel("Category distribution", "Share of insights by theme"):
        st.plotly_chart(
            vz.donut_categories(cat_frame, "category", "insights", "INSIGHTS", height=310),
            config=PLOTLY_CONFIG, key="data_insights_chart_2",
            width="stretch",
        )

# ---------------------------------------------------------------------------
# Supporting evidence
# ---------------------------------------------------------------------------
section_header("Supporting evidence", "The measurements behind the headline numbers.")

tab_growth, tab_market, tab_audience = st.tabs(["Growth", "Markets", "Audience"])

with tab_growth:
    left, right = st.columns([1.3, 1], gap="medium")
    with left:
        with chart_panel("Annual additions", "Titles added to Netflix per year"):
            st.plotly_chart(
                vz.bar_type_by_year(an.additions_by_year(df)),
                config=PLOTLY_CONFIG, key="data_insights_chart_3",
                width="stretch",
            )
    with right:
        with chart_panel("Year-over-year change", "Percentage change in annual additions"):
            st.plotly_chart(
                vz.bar_yoy_change(an.additions_by_year(df)),
                config=PLOTLY_CONFIG, key="data_insights_chart_4",
                width="stretch",
            )

with tab_market:
    left, right = st.columns([1, 1], gap="medium")
    with left:
        with chart_panel("Country concentration", "Top 12 producers"):
            st.plotly_chart(
                vz.bar_top_countries(an.top_countries(df, 12)),
                config=PLOTLY_CONFIG, key="data_insights_chart_5",
                width="stretch",
            )
    with right:
        with chart_panel("Genre concentration", "Top 12 genres"):
            st.plotly_chart(
                vz.bar_genres(an.top_genres(df, 12)),
                config=PLOTLY_CONFIG, key="data_insights_chart_6",
                width="stretch",
            )

with tab_audience:
    left, right = st.columns([1, 1], gap="medium")
    with left:
        with chart_panel("Audience mix", "Titles by maturity band"):
            st.plotly_chart(
                vz.bar_maturity_mix(an.maturity_mix(df)),
                config=PLOTLY_CONFIG, key="data_insights_chart_7",
                width="stretch",
            )
    with right:
        with chart_panel("Runtime profile", "Movie length distribution"):
            st.plotly_chart(
                vz.histogram_duration(an.duration_histogram(df)),
                config=PLOTLY_CONFIG, key="data_insights_chart_8",
                width="stretch",
            )

# ---------------------------------------------------------------------------
# Data health & methodology
# ---------------------------------------------------------------------------
section_header("Data health", "How clean the raw data was, and what the pipeline fixed.")

health_cols = st.columns(4, gap="medium")
health_items = [
    ("Raw rows", f"{report.get('raw_rows', len(df)):,}", "As published on Kaggle"),
    ("Duplicates removed", f"{report.get('duplicates_removed', 0):,}", "Identical title + type + year"),
    ("Malformed records", f"{report.get('swapped_rating_duration_rows', 0):,}", "Rating/duration swapped"),
    ("Clean rows", f"{report.get('final_rows', len(df)):,}", "Used by the dashboard"),
]
for column, (label, value, note) in zip(health_cols, health_items):
    with column:
        st.markdown(
            f"""
            <div class="nf-panel" style="padding:16px 18px;">
                <div class="nf-metric-label">{label}</div>
                <div style="font-size:1.5rem;font-weight:800;color:#fff;line-height:1.4;">{value}</div>
                <div style="font-size:11px;color:#9A9AA6;">{note}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

with st.expander("Missing values before and after cleaning"):
    before = report.get("missing_before", {})
    after = report.get("missing_after", {})
    if before:
        rows = []
        for column in before:
            clean_value = after.get(column)
            rows.append(
                {
                    "Column": column,
                    "Missing (raw)": int(before.get(column, 0)),
                    "Missing (clean)": int(clean_value) if isinstance(clean_value, (int, float)) else None,
                    "Action": {
                        "director": "Kept as 'Not listed' in cards",
                        "cast": "Kept as 'Not listed' in cards",
                        "country": "Excluded from country aggregations",
                        "date_added": "Excluded from timeline charts",
                        "rating": "Imputed to 'Not Rated'",
                        "duration": "Repaired from swapped rating column",
                    }.get(column, "No action required"),
                }
            )
        st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)
    else:
        st.caption("Cleaning report unavailable.")

with st.expander("Methodology"):
    duplicates_removed = report.get("duplicates_removed", 0)
    swapped_rows = report.get("swapped_rating_duration_rows", 0)
    missing_country = report.get("missing_before", {}).get("country", 0)
    snapshot_end = report.get("date_added_max") or "an unknown date"
    st.markdown(
        f"""
        **Pipeline**

        1. **Load** — the raw Kaggle CSV is read with all columns as text so no
           value is silently coerced.
        2. **Clean** — whitespace stripped, empty strings converted to nulls,
           duplicate `title + type + release_year` rows dropped
           ({duplicates_removed:,} duplicate removed) and {swapped_rows:,} records
           where `rating` and `duration` were swapped repaired.
        3. **Parse** — `date_added` parsed with `%B %d, %Y` plus a tolerant
           fallback; duration split into numeric minutes and seasons.
        4. **Engineer** — `country_list`, `cast_list`, `director_list`,
           `genre_list`, `added_year`, `added_month`, `release_decade`,
           `years_to_netflix`, `maturity` and coverage counters.
        5. **Analyse** — aggregations in `netflix_intel.analytics` feed every chart.

        **Counting rules**

        * Country and genre counts explode multi-value fields, so a title tagged
          with three countries contributes once to each. Totals therefore exceed
          the number of titles.
        * The latest release year is partial — the Kaggle snapshot ends on
          {snapshot_end} — so the year-over-year decline is a snapshot artefact,
          not necessarily a real drop.
        * Missing countries ({missing_country:,} raw rows) are excluded from
          geographic rankings rather than imputed.
        """
    )
