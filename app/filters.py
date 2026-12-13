"""Sidebar global filters shared by every dashboard page.

With ``st.navigation`` the entrypoint script is re-executed as a wrapper, so all
shared chrome (brand + filters) is drawn by :func:`render_sidebar`, which every
page calls at the top. Widget state persists across pages through the widget
``key`` values, so filters survive navigation.
"""

from __future__ import annotations

import pandas as pd
import streamlit as st

from data import apply_filters, get_dataset, get_filter_options

FILTER_KEYS = (
    "f_type",
    "f_years",
    "f_added",
    "f_countries",
    "f_genres",
    "f_ratings",
)

ALL_TYPES = "All content"


def _reset_filters() -> None:
    for key in FILTER_KEYS:
        st.session_state.pop(key, None)


def _brand(total_titles: int, snapshot: str) -> None:
    st.sidebar.markdown(
        f"""
        <div style="padding: 4px 6px 10px 6px;">
            <div style="display:flex;align-items:center;gap:10px;">
                <div style="width:36px;height:36px;border-radius:10px;display:flex;align-items:center;
                            justify-content:center;background:linear-gradient(135deg,#E50914,#7A0007);
                            font-weight:900;font-size:15px;color:#fff;
                            box-shadow:0 6px 18px rgba(229,9,20,.35);">N</div>
                <div>
                    <div style="font-weight:800;font-size:0.95rem;letter-spacing:-0.02em;color:#fff;">
                        Netflix Data</div>
                    <div style="font-weight:800;font-size:0.95rem;letter-spacing:-0.02em;color:#E50914;">
                        Intelligence</div>
                </div>
            </div>
            <div style="margin-top:10px;font-size:10.5px;letter-spacing:0.1em;text-transform:uppercase;
                        color:#6E6E7A;">
                {total_titles:,} titles · snapshot {snapshot}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_sidebar() -> pd.DataFrame:
    """Draw brand + filters in the sidebar and return the filtered catalogue."""
    df = get_dataset()
    options = get_filter_options(df)

    _brand(len(df), f"{df['release_year'].max()}")

    with st.sidebar:
        st.caption("🎛️ Filters apply to every page instantly — leave them empty to see everything.")

        content_type = st.radio(
            "Content type",
            [ALL_TYPES, "Movies", "TV Shows"],
            key="f_type",
            horizontal=True,
        )

        st.markdown(
            '<div class="nf-tagline" style="margin:14px 0 2px 0;">Release year</div>',
            unsafe_allow_html=True,
        )
        year_range = st.slider(
            "Release year",
            min_value=options["min_year"],
            max_value=options["max_year"],
            value=(options["min_year"], options["max_year"]),
            key="f_years",
            label_visibility="collapsed",
        )

        st.markdown(
            '<div class="nf-tagline" style="margin:8px 0 2px 0;">Year added to Netflix</div>',
            unsafe_allow_html=True,
        )
        added_range = st.slider(
            "Year added to Netflix",
            min_value=options["min_added"],
            max_value=options["max_added"],
            value=(options["min_added"], options["max_added"]),
            key="f_added",
            label_visibility="collapsed",
        )

        countries = st.multiselect(
            "Countries",
            options=options["countries"],
            placeholder="All countries",
            key="f_countries",
        )
        genres = st.multiselect(
            "Genres",
            options=options["genres"],
            placeholder="All genres",
            key="f_genres",
        )
        ratings = st.multiselect(
            "Age ratings",
            options=options["ratings"],
            placeholder="All ratings",
            key="f_ratings",
        )

        st.button("↺ Reset filters", on_click=_reset_filters, width="stretch")

        year_active = year_range != (options["min_year"], options["max_year"])
        added_active = added_range != (options["min_added"], options["max_added"])

        filtered = apply_filters(
            df,
            content_types={"Movies": ["Movie"], "TV Shows": ["TV Show"]}.get(content_type),
            countries=countries or None,
            genres=genres or None,
            ratings=ratings or None,
            # Only apply a date filter when the user actually narrows the range,
            # otherwise titles with a missing date would disappear from the
            # default "all data" view.
            year_range=year_range if year_active else None,
            added_range=added_range if added_active else None,
        )

        active = sum(
            [
                content_type != ALL_TYPES,
                bool(countries),
                bool(genres),
                bool(ratings),
                year_active,
                added_active,
            ]
        )
        pct = len(filtered) / len(df) * 100 if len(df) else 0
        st.markdown(
            f"""
            <div style="margin-top:14px;padding:12px 14px;border-radius:12px;
                        background:rgba(229,9,20,0.08);border:1px solid rgba(229,9,20,0.25);">
                <div style="font-size:10px;letter-spacing:.14em;text-transform:uppercase;color:#9A9AA6;">
                    Selection</div>
                <div style="font-size:1.25rem;font-weight:800;color:#fff;line-height:1.3;">
                    {len(filtered):,}
                    <span style="font-size:.8rem;font-weight:500;color:#9A9AA6;">titles</span>
                </div>
                <div style="font-size:11px;color:#9A9AA6;">{pct:.1f}% of catalogue
                    {'· ' + str(active) + ' filter(s) active' if active else '· no filters'}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.session_state["_filtered_df"] = filtered
    return filtered


def current_data() -> pd.DataFrame:
    """Return the filtered catalogue, falling back to the full dataset."""
    cached = st.session_state.get("_filtered_df")
    if isinstance(cached, pd.DataFrame):
        return cached
    return get_dataset()
