"""Shared Streamlit UI building blocks: theme, cards, headers, insight panels."""

from __future__ import annotations

import html
from typing import Iterable, Sequence

import pandas as pd
import streamlit as st

from netflix_intel.config import NETFLIX_RED

# ---------------------------------------------------------------------------
# Global CSS
# ---------------------------------------------------------------------------
GLOBAL_CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {{
    --nf-red: {NETFLIX_RED};
    --nf-red-soft: rgba(229, 9, 20, 0.14);
    --nf-bg: #0A0A0E;
    --nf-panel: #131318;
    --nf-panel-2: #1A1A21;
    --nf-border: rgba(255, 255, 255, 0.07);
    --nf-text: #F4F4F6;
    --nf-muted: #9A9AA6;
}}

html, body, [class*="css"] {{
    font-family: 'Inter', 'Segoe UI', Roboto, -apple-system, sans-serif;
}}

.stApp {{
    background:
        radial-gradient(1100px 520px at 12% -8%, rgba(229, 9, 20, 0.10), transparent 60%),
        radial-gradient(900px 480px at 92% 0%, rgba(76, 201, 240, 0.05), transparent 55%),
        #0A0A0E;
    color: var(--nf-text);
}}

/* Remove chrome for a product-like feel */
#MainMenu, footer, header [data-testid="stToolbar"] {{ visibility: hidden; }}
[data-testid="stDecoration"] {{ display: none; }}
[data-testid="stHeader"] {{ background: transparent; }}
.block-container {{ padding-top: 2.1rem; padding-bottom: 3rem; max-width: 1500px; }}

/* Sidebar */
[data-testid="stSidebar"] {{
    background: linear-gradient(180deg, #0D0D12 0%, #0A0A0E 100%);
    border-right: 1px solid var(--nf-border);
}}
[data-testid="stSidebar"] .block-container {{ padding-top: 1.2rem; }}
[data-testid="stSidebarNav"] {{ padding-top: 0.2rem; }}
[data-testid="stSidebarNav"] a {{
    border-radius: 10px;
    margin: 2px 6px;
    transition: background 0.15s ease;
}}
[data-testid="stSidebarNav"] a:hover {{ background: rgba(229, 9, 20, 0.10); }}
[data-testid="stSidebarNav"] a[aria-current="page"] {{
    background: rgba(229, 9, 20, 0.16);
    border-left: 3px solid var(--nf-red);
}}

/* Typography */
h1, h2, h3, h4 {{ color: var(--nf-text); letter-spacing: -0.02em; }}
h1 {{ font-weight: 800; }}
p, li, label, span {{ color: #D6D6DE; }}

/* Hero */
.nf-hero {{
    position: relative;
    padding: 30px 34px;
    border-radius: 22px;
    border: 1px solid var(--nf-border);
    background:
        radial-gradient(700px 240px at 88% 0%, rgba(229, 9, 20, 0.20), transparent 62%),
        linear-gradient(135deg, #16161D 0%, #0E0E14 100%);
    overflow: hidden;
    margin-bottom: 22px;
}}
.nf-hero::before {{
    content: "";
    position: absolute; inset: 0 auto 0 0; width: 4px;
    background: linear-gradient(180deg, var(--nf-red), #7A0007);
}}
.nf-hero-eyebrow {{
    display: inline-flex; align-items: center; gap: 8px;
    font-size: 11px; font-weight: 700; letter-spacing: 0.18em;
    text-transform: uppercase; color: var(--nf-red);
    margin-bottom: 10px;
}}
.nf-hero-eyebrow::before {{
    content: ""; width: 22px; height: 2px; background: var(--nf-red);
}}
.nf-hero h1 {{
    font-size: clamp(1.7rem, 3.2vw, 2.55rem);
    line-height: 1.1; margin: 0 0 10px 0; font-weight: 800;
    background: linear-gradient(92deg, #FFFFFF 20%, #FF8E96 100%);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
}}
.nf-hero p {{ margin: 0; color: var(--nf-muted); font-size: 0.95rem; max-width: 880px; line-height: 1.6; }}
.nf-hero-meta {{ display: flex; flex-wrap: wrap; gap: 8px; margin-top: 16px; }}
.nf-pill {{
    font-size: 11.5px; font-weight: 600; color: #E8E8EE;
    padding: 5px 12px; border-radius: 999px;
    background: rgba(255, 255, 255, 0.05);
    border: 1px solid var(--nf-border);
}}
.nf-pill.accent {{ background: var(--nf-red-soft); border-color: rgba(229,9,20,0.35); color: #FF9AA1; }}

/* Metric cards */
.nf-metric {{
    position: relative;
    padding: 16px 18px 14px 18px;
    border-radius: 16px;
    background: linear-gradient(160deg, #17171E 0%, #101015 100%);
    border: 1px solid var(--nf-border);
    overflow: hidden;
    height: 100%;
    transition: border-color 0.18s ease, transform 0.18s ease;
}}
.nf-metric:hover {{ border-color: rgba(229, 9, 20, 0.45); transform: translateY(-2px); }}
.nf-metric::after {{
    content: ""; position: absolute; left: 0; right: 0; top: 0; height: 2px;
    background: linear-gradient(90deg, var(--nf-red), transparent 85%);
    opacity: 0.85;
}}
.nf-metric-top {{ display: flex; align-items: center; justify-content: space-between; margin-bottom: 8px; }}
.nf-metric-icon {{ font-size: 15px; opacity: 0.9; }}
.nf-metric-label {{
    font-size: 10.5px; font-weight: 700; letter-spacing: 0.12em;
    text-transform: uppercase; color: var(--nf-muted);
}}
.nf-metric-value {{
    font-size: 1.65rem; font-weight: 800; color: #FFFFFF;
    line-height: 1.18; letter-spacing: -0.03em;
    overflow-wrap: anywhere;
}}
.nf-metric-sub {{ font-size: 11.5px; color: var(--nf-muted); margin-top: 4px; }}
.nf-metric-sub.up {{ color: #67E8A0; }}
.nf-metric-sub.down {{ color: #FF8E96; }}

/* Section headers */
.nf-section {{ margin: 26px 0 12px 0; }}
.nf-section-title {{
    display: flex; align-items: center; gap: 10px;
    font-size: 1.02rem; font-weight: 700; color: var(--nf-text); letter-spacing: -0.01em;
}}
.nf-section-title::before {{
    content: ""; width: 3px; height: 17px; border-radius: 2px;
    background: var(--nf-red);
}}
.nf-section-sub {{ color: var(--nf-muted); font-size: 0.83rem; margin: 4px 0 0 13px; }}

/* Panels */
.nf-panel {{
    background: linear-gradient(160deg, #14141A 0%, #0F0F14 100%);
    border: 1px solid var(--nf-border);
    border-radius: 16px;
    padding: 6px 10px 2px 10px;
}}
/* Streamlit bordered containers that host a chart panel. */
[data-testid="stVerticalBlockBorderWrapper"]:has(.nf-panel-title) {{
    background: linear-gradient(160deg, #14141A 0%, #0F0F14 100%);
    border: 1px solid var(--nf-border);
    border-radius: 16px;
    padding: 2px 6px 4px 6px;
}}
[data-testid="stVerticalBlockBorderWrapper"]:has(.nf-panel-title) > div {{
    border: none;
}}
.nf-panel-title {{
    font-size: 0.99rem; font-weight: 700; color: #E9E9EF;
    padding: 10px 6px 0 6px; letter-spacing: -0.01em;
}}
.nf-panel-desc {{ font-size: 0.85rem; color: var(--nf-muted); padding: 2px 6px 6px 6px; line-height: 1.55; }}

/* Plain-language callouts */
.nf-callout {{
    display: flex; gap: 14px; align-items: flex-start;
    background: linear-gradient(100deg, rgba(76,201,240,0.12), rgba(255,255,255,0.02) 55%);
    border: 1px solid rgba(76,201,240,0.30);
    border-radius: 16px; padding: 16px 20px; margin: 2px 0 20px 0;
}}
.nf-callout-icon {{ font-size: 22px; line-height: 1.25; }}
.nf-callout-title {{ font-weight: 700; color: #FFFFFF; font-size: 1rem; margin-bottom: 4px; }}
.nf-callout-body {{ color: #C9C9D4; font-size: 0.92rem; line-height: 1.65; }}
.nf-callout-body b {{ color: #FFFFFF; }}

/* Glossary table */
.nf-gloss {{ width: 100%; border-collapse: collapse; margin-top: 2px; }}
.nf-gloss td {{
    padding: 10px 12px; border-bottom: 1px solid var(--nf-border);
    vertical-align: top; font-size: 0.9rem; color: #C9C9D4; line-height: 1.6;
}}
.nf-gloss-term {{ font-weight: 700; color: #FFFFFF; width: 30%; }}

/* "In plain words" helper line */
.nf-plain {{
    font-size: 0.86rem; color: #B9B9C4; margin: 2px 0 10px 13px; line-height: 1.6;
}}

/* Insight cards */
.nf-insight {{
    border: 1px solid var(--nf-border);
    border-left: 3px solid var(--nf-red);
    background: linear-gradient(100deg, rgba(229, 9, 20, 0.07), rgba(255,255,255,0.015) 45%);
    border-radius: 12px;
    padding: 14px 16px;
    margin-bottom: 10px;
}}
.nf-insight-head {{ display: flex; align-items: center; gap: 8px; flex-wrap: wrap; margin-bottom: 5px; }}
.nf-insight-title {{ font-weight: 700; font-size: 0.92rem; color: #FFFFFF; }}
.nf-chip {{
    font-size: 9.5px; font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase;
    padding: 3px 8px; border-radius: 999px;
    background: rgba(255, 255, 255, 0.06); color: var(--nf-muted);
    border: 1px solid var(--nf-border);
}}
.nf-chip.red {{ background: var(--nf-red-soft); color: #FF9AA1; border-color: rgba(229,9,20,0.35); }}
.nf-insight-body {{ font-size: 0.84rem; color: #B9B9C4; line-height: 1.6; }}

/* Title cards (catalogue) */
.nf-card {{
    background: linear-gradient(165deg, #17171E, #101015);
    border: 1px solid var(--nf-border);
    border-radius: 14px;
    padding: 16px 18px;
    height: 100%;
    transition: border-color 0.18s ease, transform 0.18s ease;
}}
.nf-card:hover {{ border-color: rgba(229, 9, 20, 0.5); transform: translateY(-2px); }}
.nf-card-top {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px; }}
.nf-type {{ font-size: 9.5px; font-weight: 800; letter-spacing: 0.1em; text-transform: uppercase; }}
.nf-type.movie {{ color: #FF6B76; }}
.nf-type.show {{ color: #5AD1F0; }}
.nf-card-title {{ font-size: 0.98rem; font-weight: 700; color: #FFFFFF; line-height: 1.3; margin-bottom: 6px; }}
.nf-card-meta {{ font-size: 11.5px; color: var(--nf-muted); margin-bottom: 8px; }}
.nf-card-desc {{ font-size: 11.5px; color: #9C9CA8; line-height: 1.5; }}

/* Misc */
.nf-tagline {{ font-size: 10px; letter-spacing: 0.16em; text-transform: uppercase; color: #6E6E7A; }}
.nf-divider {{ height: 1px; background: var(--nf-border); margin: 14px 0; }}
[data-testid="stMetricValue"] {{ font-size: 1.6rem; }}
.stTabs [data-baseweb="tab-list"] {{ gap: 6px; border-bottom: 1px solid var(--nf-border); }}
.stTabs [data-baseweb="tab"] {{
    height: 38px; padding: 0 16px; border-radius: 10px 10px 0 0;
    font-size: 0.86rem; font-weight: 600; color: var(--nf-muted);
}}
.stTabs [aria-selected="true"] {{ background: rgba(229, 9, 20, 0.10); color: #FFFFFF; }}
div[data-testid="stExpander"] {{
    border: 1px solid var(--nf-border); border-radius: 12px; background: #121218;
}}
div[data-testid="stExpander"] summary {{ font-size: 0.86rem; font-weight: 600; }}
[data-testid="stDataFrame"] {{ border: 1px solid var(--nf-border); border-radius: 12px; }}
.stButton > button, .stDownloadButton > button {{
    border-radius: 10px; font-weight: 600; font-size: 0.82rem;
    border: 1px solid rgba(229, 9, 20, 0.45);
    background: rgba(229, 9, 20, 0.10); color: #FFD9DC;
}}
.stButton > button:hover, .stDownloadButton > button:hover {{
    background: rgba(229, 9, 20, 0.20); border-color: var(--nf-red); color: #FFFFFF;
}}
hr {{ border-color: var(--nf-border); }}
</style>
"""


def inject_css() -> None:
    """Install the global dark theme once per rerun."""
    st.markdown(GLOBAL_CSS, unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Layout blocks
# ---------------------------------------------------------------------------
def page_header(eyebrow: str, title: str, description: str, pills: Sequence[str] | None = None) -> None:
    """Render the hero banner used at the top of every page."""
    chips = ""
    if pills:
        for index, pill in enumerate(pills):
            css = "nf-pill accent" if index == 0 else "nf-pill"
            chips += f'<span class="{css}">{html.escape(str(pill))}</span>'
    st.markdown(
        f"""
        <div class="nf-hero">
            <div class="nf-hero-eyebrow">{html.escape(eyebrow)}</div>
            <h1>{html.escape(title)}</h1>
            <p>{html.escape(description)}</p>
            {f'<div class="nf-hero-meta">{chips}</div>' if chips else ''}
        </div>
        """,
        unsafe_allow_html=True,
    )


def section_header(title: str, subtitle: str | None = None) -> None:
    """Section title with the red accent bar."""
    sub = f'<div class="nf-section-sub">{html.escape(subtitle)}</div>' if subtitle else ""
    st.markdown(
        f'<div class="nf-section"><div class="nf-section-title">{html.escape(title)}</div>{sub}</div>',
        unsafe_allow_html=True,
    )


def callout(title: str, body: str, icon: str = "💡") -> None:
    """Plain-language explanation box. ``body`` may contain simple ``<b>`` tags."""
    st.markdown(
        f"""
        <div class="nf-callout">
            <div class="nf-callout-icon">{icon}</div>
            <div>
                <div class="nf-callout-title">{html.escape(title)}</div>
                <div class="nf-callout-body">{body}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def plain_words(text: str) -> None:
    """A short 'in plain words' helper line shown under a heading."""
    st.markdown(f'<div class="nf-plain">{text}</div>', unsafe_allow_html=True)


GLOSSARY: list[tuple[str, str]] = [
    ("Movie / TV Show", "Netflix labels every title as one or the other. Movies are measured in minutes, TV shows in seasons."),
    ("Genre", "A tag for the kind of content, such as Dramas or Comedies. A title can have several genres, so genre totals are larger than the number of titles."),
    ("Age rating", "The audience guideline, such as TV-MA (mature) or TV-Y (young children)."),
    ("Country", "Where a title was produced. A title can come from more than one country."),
    ("Runtime", "How long a movie lasts, in minutes. The median is the middle value: half of movies are shorter, half are longer."),
    ("Added vs released", "\u201cAdded\u201d is the date a title appeared on Netflix; \u201creleased\u201d is when it was first made. They are often different years."),
    ("Multi-value counts", "When counting by country or genre, a title with 3 countries counts once in each, so those totals exceed the number of titles."),
    ("Snapshot", "The dataset is a fixed copy taken on 25 September 2021, not a live feed."),
]


def render_glossary() -> None:
    """Collapsible plain-language glossary of the terms used across the dashboard."""
    with st.expander("\U0001F4D6 Glossary \u2014 what these words mean"):
        rows = "".join(
            f'<tr><td class="nf-gloss-term">{html.escape(term)}</td>'
            f"<td>{html.escape(description)}</td></tr>"
            for term, description in GLOSSARY
        )
        st.markdown(f'<table class="nf-gloss">{rows}</table>', unsafe_allow_html=True)


def metric_card(label: str, value: str, icon: str = "•", sub: str | None = None,
                trend: str | None = None, trend_up: bool | None = None) -> str:
    """Return the HTML for a single premium KPI card."""
    tone = ""
    if trend and trend_up is not None:
        tone = "up" if trend_up else "down"
    trend_html = f'<div class="nf-metric-sub {tone}">{html.escape(trend)}</div>' if trend else ""
    sub_html = f'<div class="nf-metric-sub">{html.escape(sub)}</div>' if sub else ""
    return f"""
    <div class="nf-metric">
        <div class="nf-metric-top">
            <span class="nf-metric-label">{html.escape(label)}</span>
            <span class="nf-metric-icon">{icon}</span>
        </div>
        <div class="nf-metric-value">{html.escape(value)}</div>
        {trend_html}{sub_html}
    </div>
    """


def metric_row(cards: Sequence[dict]) -> None:
    """Render a responsive row of KPI cards using Streamlit columns."""
    columns = st.columns(len(cards), gap="small")
    for column, card in zip(columns, cards):
        with column:
            st.markdown(
                metric_card(
                    card["label"],
                    card["value"],
                    card.get("icon", "•"),
                    card.get("sub"),
                    card.get("trend"),
                    card.get("trend_up"),
                ),
                unsafe_allow_html=True,
            )


def chart_panel(title: str, description: str | None = None):
    """Context manager that wraps a chart in a titled, bordered panel.

    A real ``st.container(border=True)`` is used so the chart is actually
    nested inside the card (raw opening/closing ``<div>`` calls cannot wrap
    sibling Streamlit elements).
    """
    from contextlib import contextmanager

    @contextmanager
    def _panel():
        with st.container(border=True):
            st.markdown(
                f'<div class="nf-panel-title">{html.escape(title)}</div>',
                unsafe_allow_html=True,
            )
            if description:
                st.markdown(
                    f'<div class="nf-panel-desc">{html.escape(description)}</div>',
                    unsafe_allow_html=True,
                )
            yield

    return _panel()


def insight_card(title: str, detail: str, metric: str, category: str) -> str:
    """Return HTML for an auto-generated insight card."""
    return f"""
    <div class="nf-insight">
        <div class="nf-insight-head">
            <span class="nf-chip red">{html.escape(category)}</span>
            <span class="nf-insight-title">{html.escape(title)}</span>
            <span class="nf-chip">{html.escape(metric)}</span>
        </div>
        <div class="nf-insight-body">{html.escape(detail)}</div>
    </div>
    """


def render_insights(insights: Iterable, max_items: int | None = None) -> None:
    """Render insight dataclasses (or dicts) as a stacked list of cards."""
    items = list(insights)
    if max_items:
        items = items[:max_items]
    if not items:
        st.info("No insights available for the current selection.")
        return
    blocks = []
    for item in items:
        if isinstance(item, dict):
            blocks.append(insight_card(item["title"], item["detail"], item["metric"], item["category"]))
        else:
            blocks.append(insight_card(item.title, item.detail, item.metric, item.category))
    st.markdown("".join(blocks), unsafe_allow_html=True)


def title_card(row: pd.Series) -> str:
    """Return HTML for one catalogue title card."""
    content_type = str(row.get("type", ""))
    type_class = "movie" if content_type == "Movie" else "show"
    rating = row.get("rating")
    rating = "" if pd.isna(rating) else str(rating)
    year = row.get("release_year")
    year_txt = "" if pd.isna(year) else str(int(year))
    duration = row.get("duration")
    duration_txt = "" if pd.isna(duration) else str(duration)
    country = row.get("primary_country")
    country_txt = "" if pd.isna(country) else str(country)
    genres = row.get("genre_list") or []
    genre_txt = " • ".join(genres[:2])
    meta_bits = " &nbsp;·&nbsp; ".join(
        html.escape(bit) for bit in [year_txt, duration_txt, rating, country_txt] if bit
    )
    description = str(row.get("description") or "")
    if len(description) > 155:
        description = description[:152].rstrip() + "…"
    return f"""
    <div class="nf-card">
        <div class="nf-card-top">
            <span class="nf-type {type_class}">{html.escape(content_type)}</span>
            <span class="nf-tagline">{html.escape(genre_txt)}</span>
        </div>
        <div class="nf-card-title">{html.escape(str(row.get('title', 'Untitled')))}</div>
        <div class="nf-card-meta">{meta_bits}</div>
        <div class="nf-card-desc">{html.escape(description)}</div>
    </div>
    """


def empty_state(message: str, hint: str | None = None) -> None:
    """Friendly empty-state block for filtered views."""
    extra = f'<div class="nf-section-sub" style="margin-left:0;margin-top:6px">{html.escape(hint)}</div>' if hint else ""
    st.markdown(
        f"""
        <div class="nf-panel" style="padding:34px;text-align:center;">
            <div style="font-size:26px;margin-bottom:6px;opacity:.75">🎬</div>
            <div style="font-weight:700;color:#E9E9EF;">{html.escape(message)}</div>
            {extra}
        </div>
        """,
        unsafe_allow_html=True,
    )


def sidebar_brand(total_titles: int, snapshot: str) -> None:
    """Render the sidebar identity block."""
    st.sidebar.markdown(
        f"""
        <div style="padding: 4px 6px 14px 6px;">
            <div style="display:flex;align-items:center;gap:10px;">
                <div style="width:36px;height:36px;border-radius:10px;display:flex;align-items:center;
                            justify-content:center;background:linear-gradient(135deg,#E50914,#7A0007);
                            font-weight:900;font-size:15px;color:#fff;box-shadow:0 6px 18px rgba(229,9,20,.35);">N</div>
                <div>
                    <div style="font-weight:800;font-size:0.95rem;letter-spacing:-0.02em;color:#fff;">Netflix Data</div>
                    <div style="font-weight:700;font-size:0.95rem;letter-spacing:-0.02em;color:#E50914;">Intelligence</div>
                </div>
            </div>
            <div style="margin-top:12px;font-size:10.5px;letter-spacing:0.1em;text-transform:uppercase;color:#6E6E7A;">
                {total_titles:,} titles · snapshot {html.escape(snapshot)}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def footer() -> None:
    """Small product footer."""
    st.markdown(
        """
        <div style="margin-top:38px;padding-top:16px;border-top:1px solid rgba(255,255,255,0.07);
                    display:flex;justify-content:space-between;flex-wrap:wrap;gap:8px;
                    font-size:11px;color:#5E5E6A;">
            <span>Netflix Data Intelligence · Built with Python, Pandas, NumPy, Plotly &amp; Streamlit</span>
            <span>Dataset: Kaggle “Netflix Movies and TV Shows”</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
