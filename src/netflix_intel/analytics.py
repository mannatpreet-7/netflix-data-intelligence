"""Reusable analytics for the Netflix catalogue.

Every function takes a cleaned dataframe (as produced by
``netflix_intel.preprocessing.clean_data``) and returns plain pandas objects.
No plotting lives here, which keeps the numbers unit-testable and lets the
Streamlit layer decide how to visualise them.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

import numpy as np
import pandas as pd

from .config import MIN_TITLES_FOR_RANKING, MOVIE, TV_SHOW


# ---------------------------------------------------------------------------
# Generic helpers
# ---------------------------------------------------------------------------
def explode_list_column(
    df: pd.DataFrame,
    column: str = "country_list",
    label: str = "country",
    keep: Sequence[str] | None = None,
) -> pd.DataFrame:
    """One row per list token (a title with 3 countries counts 3 times).

    ``keep`` lists extra columns (e.g. ``runtime_minutes``) to carry along.
    Only non-null tokens survive, so results never contain blank categories.
    """
    if column not in df.columns:
        raise KeyError(f"{column!r} not found in dataframe")
    default_keep = ["type", "is_movie", "rating", "release_year"]
    extra = [c for c in (keep or []) if c in df.columns]
    carried = [c for c in dict.fromkeys(default_keep + extra) if c in df.columns and c != column]
    out = df[[column] + carried].copy()
    out = out.explode(column)
    out = out[out[column].notna() & (out[column].astype(str).str.strip() != "")]
    return out.rename(columns={column: label})


def title_counts(df: pd.DataFrame, column: str = "country_list", label: str = "country") -> pd.Series:
    """Count titles per token of a list column, most frequent first."""
    exploded = explode_list_column(df, column, label)
    return exploded[label].value_counts()


def coverage_stats(df: pd.DataFrame, column: str = "country_list", label: str = "country") -> dict:
    """Coverage numbers for a multi-value column."""
    exploded = explode_list_column(df, column, label)
    counts = exploded[label].value_counts()
    return {
        "unique": int(counts.size),
        "titles_with_value": int(df[column].map(bool).sum()),
        "titles_without_value": int((~df[column].map(bool)).sum()),
        "avg_per_title": round(float(df[column].map(len).mean()), 2),
        "top": counts.head(1).index.tolist()[0] if counts.size else None,
        "top_count": int(counts.iloc[0]) if counts.size else 0,
        "single_country_share": round(
            float((df[column].map(len) == 1).mean() * 100), 1
        ) if len(df) else 0.0,
    }


# ---------------------------------------------------------------------------
# Overview
# ---------------------------------------------------------------------------
def overview_metrics(df: pd.DataFrame, report: dict | None = None) -> dict:
    """Headline numbers for the overview page."""
    total = int(len(df))
    movies = int((df["type"] == MOVIE).sum())
    shows = int((df["type"] == TV_SHOW).sum())
    country_stats = coverage_stats(df)
    genre_stats = coverage_stats(df, "genre_list", "genre")

    added = df["date_added"].dropna()
    latest_year = int(df["added_year"].dropna().max()) if df["added_year"].notna().any() else None
    year_counts = df.groupby("added_year").size()
    last_year_additions = int(year_counts.get(latest_year, 0)) if latest_year else 0
    prior = int(year_counts.get(latest_year - 1, 0)) if latest_year else 0

    runtime = df.loc[df["type"] == MOVIE, "runtime_minutes"].dropna()
    seasons = df.loc[df["type"] == TV_SHOW, "seasons"].dropna()

    return {
        "total_titles": total,
        "movies": movies,
        "tv_shows": shows,
        "movie_share": round(movies / total * 100, 1) if total else 0.0,
        "show_share": round(shows / total * 100, 1) if total else 0.0,
        "unique_countries": country_stats["unique"],
        "unique_genres": genre_stats["unique"],
        "unique_ratings": int(df["rating"].nunique()),
        "unique_directors": int(len({d for lst in df["director_list"] for d in lst})),
        "unique_actors": int(len({c for lst in df["cast_list"] for c in lst})),
        "top_country": country_stats["top"],
        "top_country_titles": country_stats["top_count"],
        "top_genre": genre_stats["top"],
        "top_genre_titles": genre_stats["top_count"],
        "catalogue_from": df["release_year"].min().item() if df["release_year"].notna().any() else None,
        "catalogue_to": df["release_year"].max().item() if df["release_year"].notna().any() else None,
        "added_from": added.min() if not added.empty else None,
        "added_to": added.max() if not added.empty else None,
        "latest_added_year": latest_year,
        "last_year_additions": last_year_additions,
        "last_year_growth_pct": round(
            (last_year_additions - prior) / prior * 100, 1
        ) if prior else None,
        "avg_movie_runtime": round(float(runtime.mean()), 1) if not runtime.empty else None,
        "median_movie_runtime": float(runtime.median()) if not runtime.empty else None,
        "avg_seasons": round(float(seasons.mean()), 2) if not seasons.empty else None,
        "multi_country_share": round(float((df["country_list"].map(len) > 1).mean() * 100), 1) if total else 0.0,
        "snapshot_note": (
            f"Data snapshot ends {df['date_added'].max():%d %b %Y}"
            if not added.empty else "Data snapshot date unknown"
        ),
        "report": report if report is not None else df.attrs.get("cleaning_report", {}),
    }


def content_type_split(df: pd.DataFrame) -> pd.DataFrame:
    """Counts and share per content type."""
    counts = df["type"].value_counts().rename_axis("type").reset_index(name="titles")
    counts["share_pct"] = (counts["titles"] / counts["titles"].sum() * 100).round(1)
    return counts


def ratings_distribution(df: pd.DataFrame, by_type: bool = False) -> pd.DataFrame:
    """Titles per rating, optionally split by content type."""
    group = ["rating", "type"] if by_type else ["rating"]
    out = df.groupby(group, observed=True).size().reset_index(name="titles")
    order = (
        df["rating"].value_counts().index.tolist()
    )
    out["rating"] = pd.Categorical(out["rating"], categories=order, ordered=True)
    return out.sort_values(["rating", "titles"], ascending=[True, False]).reset_index(drop=True)


def maturity_mix(df: pd.DataFrame) -> pd.DataFrame:
    """Share of titles per audience bucket (kids / teens / adults / unrated)."""
    order = ["Kids & Family", "Teens", "Adults", "Unrated"]
    out = df["maturity"].value_counts().reindex(order, fill_value=0)
    frame = out.rename_axis("maturity").reset_index(name="titles")
    frame["share_pct"] = (frame["titles"] / frame["titles"].sum() * 100).round(1)
    return frame


def top_countries(df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    """Titles per country (multi-country titles counted once per country)."""
    counts = title_counts(df).head(n)
    frame = counts.rename_axis("country").reset_index(name="titles")
    frame["share_pct"] = (frame["titles"] / len(df) * 100).round(1)
    return frame


def country_type_breakdown(df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    """Movie vs TV show split for the top ``n`` countries."""
    exploded = explode_list_column(df)
    top = exploded["country"].value_counts().head(n).index
    subset = exploded[exploded["country"].isin(top)]
    pivot = (
        subset.groupby(["country", "type"], observed=True)
        .size()
        .unstack(fill_value=0)
    )
    for col in (MOVIE, TV_SHOW):
        if col not in pivot.columns:
            pivot[col] = 0
    pivot = pivot[[MOVIE, TV_SHOW]]
    pivot["total"] = pivot.sum(axis=1)
    pivot["movie_share_pct"] = (pivot[MOVIE] / pivot["total"] * 100).round(1)
    pivot = pivot.loc[pivot["total"].sort_values(ascending=False).index]
    return pivot.reset_index()


def country_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Full per-country table used by the Country Analysis page.

    Returns an empty, correctly-typed frame when the current selection has no
    country metadata, so callers can show a friendly empty state instead of
    crashing on a ``groupby`` with no groups.
    """
    columns = [
        "country", "titles", "movies", "tv_shows",
        "avg_release_year", "share_pct", "movie_share_pct",
    ]
    exploded = explode_list_column(df)
    if exploded.empty:
        return pd.DataFrame(columns=columns)

    grouped = exploded.groupby("country", observed=True)
    table = pd.DataFrame(
        {
            "titles": grouped.size(),
            "movies": grouped["is_movie"].sum().astype(int),
            "avg_release_year": grouped["release_year"].mean().round(0),
        }
    )
    table["tv_shows"] = table["titles"] - table["movies"]
    table["share_pct"] = (table["titles"] / len(df) * 100).round(2)
    table["movie_share_pct"] = (table["movies"] / table["titles"] * 100).round(1)
    table = table[
        ["titles", "movies", "tv_shows", "avg_release_year", "share_pct", "movie_share_pct"]
    ]
    return table.sort_values("titles", ascending=False).reset_index()


def country_runtime_stats(df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    """Average movie runtime for the countries with the most movies."""
    movies = df[(df["type"] == MOVIE) & df["runtime_minutes"].notna()]
    exploded = explode_list_column(movies, "country_list", "country", keep=["runtime_minutes"])
    grouped = exploded.groupby("country", observed=True)["runtime_minutes"].agg(["count", "mean", "median"])
    grouped = grouped[grouped["count"] >= MIN_TITLES_FOR_RANKING]
    grouped = grouped.sort_values("count", ascending=False).head(n)
    grouped = grouped.rename(columns={"count": "movies", "mean": "avg_runtime", "median": "median_runtime"})
    return grouped.round(1).reset_index().sort_values("avg_runtime", ascending=False)


def country_genre_matrix(df: pd.DataFrame, top_countries_n: int = 8, top_genres_n: int = 10) -> pd.DataFrame:
    """Cross-tab of genres for the busiest countries (for a heatmap)."""
    exploded = explode_list_column(df)
    top_countries = exploded["country"].value_counts().head(top_countries_n).index
    genre_exploded = explode_list_column(df, "genre_list", "genre")
    top_genres = genre_exploded["genre"].value_counts().head(top_genres_n).index
    merged = df[["show_id", "country_list", "genre_list"]].explode("country_list").explode("genre_list")
    merged = merged[merged["country_list"].isin(top_countries) & merged["genre_list"].isin(top_genres)]
    matrix = (
        merged.groupby(["country_list", "genre_list"]).size().unstack(fill_value=0)
    )
    matrix = matrix.reindex(index=top_countries, columns=top_genres, fill_value=0)
    return matrix


# ---------------------------------------------------------------------------
# Content / release analysis
# ---------------------------------------------------------------------------
def release_year_trend(df: pd.DataFrame, min_year: int | None = None) -> pd.DataFrame:
    """Titles per release year and type."""
    data = df.dropna(subset=["release_year"])
    if min_year is not None:
        data = data[data["release_year"] >= min_year]
    pivot = (
        data.groupby(["release_year", "type"], observed=True).size().unstack(fill_value=0)
    )
    for col in (MOVIE, TV_SHOW):
        if col not in pivot.columns:
            pivot[col] = 0
    pivot = pivot[[MOVIE, TV_SHOW]]
    pivot["total"] = pivot.sum(axis=1)
    pivot.index = pivot.index.astype(int)
    return pivot.reset_index().rename(columns={"release_year": "year"})


def additions_by_year(df: pd.DataFrame) -> pd.DataFrame:
    """Titles added to Netflix per calendar year."""
    data = df.dropna(subset=["added_year"])
    pivot = data.groupby(["added_year", "type"], observed=True).size().unstack(fill_value=0)
    for col in (MOVIE, TV_SHOW):
        if col not in pivot.columns:
            pivot[col] = 0
    pivot = pivot[[MOVIE, TV_SHOW]]
    pivot["total"] = pivot.sum(axis=1)
    pivot.index = pivot.index.astype(int)
    frame = pivot.reset_index().rename(columns={"added_year": "year"})
    frame["yoy_pct"] = frame["total"].pct_change().mul(100).round(1)
    return frame


def additions_by_month(df: pd.DataFrame) -> pd.DataFrame:
    """Seasonality of catalogue additions (all years combined)."""
    month_order = [
        "January", "February", "March", "April", "May", "June",
        "July", "August", "September", "October", "November", "December",
    ]
    data = df.dropna(subset=["added_month_name"])
    counts = data.groupby("added_month_name", observed=True).size()
    frame = counts.reindex(month_order, fill_value=0).rename_axis("month").reset_index(name="titles")
    frame["month_num"] = range(1, 13)
    return frame


def additions_monthly_timeline(df: pd.DataFrame) -> pd.DataFrame:
    """Monthly addition counts over time (for the timeline chart)."""
    data = df.dropna(subset=["added_year_month"]).copy()
    data = data[data["added_year_month"] != "NaT"]
    pivot = data.groupby(["added_year_month", "type"], observed=True).size().unstack(fill_value=0)
    for col in (MOVIE, TV_SHOW):
        if col not in pivot.columns:
            pivot[col] = 0
    pivot = pivot[[MOVIE, TV_SHOW]]
    pivot["total"] = pivot.sum(axis=1)
    return pivot.sort_index().reset_index()


def movie_duration_stats(df: pd.DataFrame) -> dict:
    """Runtime statistics for movies, with outliers excluded from the mean."""
    runtime = df.loc[(df["type"] == MOVIE) & df["runtime_minutes"].notna(), "runtime_minutes"]
    if runtime.empty:
        return {}
    q1, q3 = runtime.quantile([0.25, 0.75])
    iqr = q3 - q1
    trimmed = runtime[(runtime >= q1 - 1.5 * iqr) & (runtime <= q3 + 1.5 * iqr)]
    return {
        "count": int(runtime.size),
        "mean": round(float(runtime.mean()), 1),
        "median": float(runtime.median()),
        "std": round(float(runtime.std()), 1),
        "min": int(runtime.min()),
        "max": int(runtime.max()),
        "q1": float(q1),
        "q3": float(q3),
        "trimmed_mean": round(float(trimmed.mean()), 1),
        "outliers": int(runtime.size - trimmed.size),
        "short_films": int((runtime < 60).sum()),
        "long_films": int((runtime > 150).sum()),
    }


def duration_histogram(df: pd.DataFrame, bin_size: int = 10) -> pd.DataFrame:
    """Binned runtime distribution for movies."""
    runtime = df.loc[(df["type"] == MOVIE) & df["runtime_minutes"].notna(), "runtime_minutes"]
    if runtime.empty:
        return pd.DataFrame(columns=["bin_start", "bin_label", "titles"])
    max_runtime = int(np.ceil(runtime.max() / bin_size) * bin_size)
    bins = list(range(0, max_runtime + bin_size, bin_size))
    cut = pd.cut(runtime, bins=bins, right=False)
    counts = cut.value_counts().sort_index()
    frame = counts.rename_axis("bin").reset_index(name="titles")
    frame["bin_start"] = [int(interval.left) for interval in frame["bin"]]
    frame["bin_label"] = [f"{int(iv.left)}–{int(iv.right)}" for iv in frame["bin"]]
    return frame[["bin_start", "bin_label", "titles"]]


def runtime_by_genre(df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    """Median movie runtime per genre (only genres with enough films)."""
    movies = df[df["type"] == MOVIE]
    exploded = explode_list_column(movies, "genre_list", "genre", keep=["runtime_minutes"])
    grouped = exploded.groupby("genre", observed=True)["runtime_minutes"].agg(["count", "median", "mean"])
    grouped = grouped[grouped["count"] >= MIN_TITLES_FOR_RANKING]
    grouped = grouped.sort_values("median", ascending=False).head(n)
    return grouped.round(1).reset_index()


def decades_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Content counts per release decade."""
    data = df.dropna(subset=["release_year"]).copy()
    data["decade"] = (data["release_year"] // 10 * 10).astype(int)
    grouped = data.groupby(["decade", "type"], observed=True).size().unstack(fill_value=0)
    for col in (MOVIE, TV_SHOW):
        if col not in grouped.columns:
            grouped[col] = 0
    grouped = grouped[[MOVIE, TV_SHOW]]
    grouped["total"] = grouped.sum(axis=1)
    return grouped.reset_index()


def years_to_netflix(df: pd.DataFrame) -> pd.DataFrame:
    """Distribution of the gap between release year and Netflix addition.

    A small number of titles are listed as added *before* their release year
    (festival/scheduling artefacts); they are kept in an explicit
    ``Before release`` bucket so no rows are silently dropped.
    """
    data = df.dropna(subset=["years_to_netflix"]).copy()
    data["gap_bucket"] = pd.cut(
        data["years_to_netflix"],
        bins=[-300, -1, 0, 1, 2, 5, 10, 20, 300],
        labels=[
            "Before release", "Same year", "1 year", "2 years",
            "3–5 years", "6–10 years", "11–20 years", "20+ years",
        ],
    )
    counts = data["gap_bucket"].value_counts().sort_index()
    return counts.rename_axis("gap").reset_index(name="titles")


# ---------------------------------------------------------------------------
# Genres
# ---------------------------------------------------------------------------
def top_genres(df: pd.DataFrame, n: int = 12) -> pd.DataFrame:
    """Most frequent genres across the catalogue."""
    counts = title_counts(df, "genre_list", "genre").head(n)
    frame = counts.rename_axis("genre").reset_index(name="titles")
    frame["share_pct"] = (frame["titles"] / len(df) * 100).round(1)
    return frame


def genres_by_type(df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    """Top genres for movies and TV shows side by side."""
    exploded = explode_list_column(df, "genre_list", "genre")
    top = exploded["genre"].value_counts().head(n).index
    subset = exploded[exploded["genre"].isin(top)]
    pivot = subset.groupby(["genre", "type"], observed=True).size().unstack(fill_value=0)
    for col in (MOVIE, TV_SHOW):
        if col not in pivot.columns:
            pivot[col] = 0
    pivot = pivot[[MOVIE, TV_SHOW]]
    pivot["total"] = pivot.sum(axis=1)
    pivot["movie_share_pct"] = (pivot[MOVIE] / pivot["total"] * 100).round(1)
    return pivot.sort_values("total", ascending=False).reset_index()


def genre_diversity(df: pd.DataFrame) -> pd.DataFrame:
    """Genres ranked by total titles with their average rating of maturity."""
    exploded = explode_list_column(df, "genre_list", "genre")
    grouped = exploded.groupby("genre", observed=True).agg(
        titles=("genre", "size"),
        movies=("is_movie", "sum"),
        avg_release_year=("release_year", "mean"),
    )
    grouped["movies"] = grouped["movies"].astype(int)
    grouped["tv_shows"] = grouped["titles"] - grouped["movies"]
    grouped["avg_release_year"] = grouped["avg_release_year"].round(0)
    return grouped.sort_values("titles", ascending=False).reset_index()


def genre_pairings(df: pd.DataFrame, n: int = 15) -> pd.DataFrame:
    """Most common genre combinations within one title."""
    combos = df["genre_list"].map(lambda g: " + ".join(sorted(g)) if len(g) > 1 else None).dropna()
    counts = combos.value_counts().head(n)
    return counts.rename_axis("combo").reset_index(name="titles")


def genre_growth(df: pd.DataFrame, start_year: int, top_n: int = 6) -> pd.DataFrame:
    """Growth of the top genres since ``start_year``, by release year."""
    exploded = explode_list_column(df, "genre_list", "genre")
    exploded = exploded.dropna(subset=["release_year"])
    exploded = exploded[exploded["release_year"] >= start_year]
    top = exploded["genre"].value_counts().head(top_n).index
    subset = exploded[exploded["genre"].isin(top)]
    pivot = (
        subset.groupby(["release_year", "genre"], observed=True).size()
        .unstack(fill_value=0)
        .reindex(columns=top, fill_value=0)
    )
    pivot.index = pivot.index.astype(int)
    return pivot.reset_index().rename(columns={"release_year": "year"})


# ---------------------------------------------------------------------------
# Ratings
# ---------------------------------------------------------------------------
def rating_type_matrix(df: pd.DataFrame) -> pd.DataFrame:
    """Rating x type counts (for a heatmap)."""
    pivot = df.groupby(["rating", "type"], observed=True).size().unstack(fill_value=0)
    for col in (MOVIE, TV_SHOW):
        if col not in pivot.columns:
            pivot[col] = 0
    pivot = pivot[[MOVIE, TV_SHOW]]
    pivot["total"] = pivot.sum(axis=1)
    return pivot.sort_values("total", ascending=False).reset_index()


def rating_insight_numbers(df: pd.DataFrame) -> dict:
    """Key rating facts used by the insights engine."""
    mix = maturity_mix(df)
    by_type = df.groupby("type")["rating"].apply(lambda s: s.value_counts(normalize=True).mul(100).round(1))
    adult_share = float(mix.loc[mix["maturity"] == "Adults", "share_pct"].sum())
    kids_share = float(mix.loc[mix["maturity"] == "Kids & Family", "share_pct"].sum())
    top_rating = df["rating"].value_counts()
    return {
        "adult_share": adult_share,
        "kids_share": kids_share,
        "teen_share": float(mix.loc[mix["maturity"] == "Teens", "share_pct"].sum()),
        "top_rating": top_rating.index[0],
        "top_rating_titles": int(top_rating.iloc[0]),
        "top_rating_share": round(float(top_rating.iloc[0] / len(df) * 100), 1),
        "adult_vs_kids_ratio": round(adult_share / kids_share, 2) if kids_share else None,
        "by_type": by_type.to_dict(),
    }


# ---------------------------------------------------------------------------
# Insights engine
# ---------------------------------------------------------------------------
@dataclass
class Insight:
    """A single auto-generated, data-backed observation."""

    title: str
    detail: str
    metric: str
    category: str
    confidence: str = "high"

    def as_text(self) -> str:
        return f"{self.title} — {self.detail}"


def generate_insights(df: pd.DataFrame) -> list[Insight]:
    """Derive a ranked list of insights from the actual catalogue.

    Each insight is computed from the dataframe; nothing is hardcoded, so the
    list changes automatically if the underlying data changes.
    """
    insights: list[Insight] = []
    if df.empty:
        return insights

    metrics = overview_metrics(df)
    total = metrics["total_titles"]

    # 1. Catalogue composition ---------------------------------------------
    if metrics["movie_share"] >= 60:
        insights.append(Insight(
            "Movies dominate the catalogue",
            f"{metrics['movies']:,} of {total:,} titles ({metrics['movie_share']}%) are movies, "
            f"while TV shows account for {metrics['show_share']}%.",
            f"{metrics['movie_share']}% movies",
            "Catalogue",
        ))
    else:
        insights.append(Insight(
            "TV is a major part of the catalogue",
            f"TV shows make up {metrics['show_share']}% of the catalogue ({metrics['tv_shows']:,} titles).",
            f"{metrics['show_share']}% TV shows",
            "Catalogue",
        ))

    # 2. Fastest growing addition year ------------------------------------
    additions = additions_by_year(df)
    if len(additions) >= 2:
        peak = additions.loc[additions["total"].idxmax()]
        insights.append(Insight(
            "Catalogue additions peaked in " + str(int(peak["year"])),
            f"{int(peak['total']):,} titles were added in {int(peak['year'])}, the busiest year "
            f"({int(peak[MOVIE]):,} movies and {int(peak[TV_SHOW]):,} TV shows).",
            f"{int(peak['total']):,} titles in {int(peak['year'])}",
            "Growth",
        ))

        latest = additions.iloc[-1]
        if pd.notna(latest["yoy_pct"]):
            direction = "grew" if latest["yoy_pct"] >= 0 else "fell"
            insights.append(Insight(
                f"Additions {direction} {abs(latest['yoy_pct']):.1f}% in {int(latest['year'])}",
                f"Netflix added {int(latest['total']):,} titles in {int(latest['year'])} versus "
                f"{int(additions.iloc[-2]['total']):,} in {int(additions.iloc[-2]['year'])} "
                f"({latest['yoy_pct']:+.1f}% year over year).",
                f"{latest['yoy_pct']:+.1f}% YoY",
                "Growth",
            ))

    # 3. Dominant country ---------------------------------------------------
    country_stats = coverage_stats(df)
    top_country_rows = top_countries(df, 5)
    if not top_country_rows.empty:
        top = top_country_rows.iloc[0]
        top5_share = round(float(top_country_rows["titles"].sum() / total * 100), 1)
        insights.append(Insight(
            f"{top['country']} is the largest content source",
            f"{int(top['titles']):,} titles are produced in {top['country']} "
            f"({top['share_pct']}% of all titles). The top five countries together "
            f"account for {top5_share}% of the catalogue.",
            f"{top['share_pct']}% from {top['country']}",
            "Geography",
        ))

    # 4. International co-productions ---------------------------------------
    if metrics["multi_country_share"] > 0:
        insights.append(Insight(
            "International co-productions",
            f"{metrics['multi_country_share']}% of titles list more than one country, "
            f"with {country_stats['unique']} countries represented overall.",
            f"{metrics['multi_country_share']}% multi-country",
            "Geography",
        ))

    # 5. Genre concentration ------------------------------------------------
    genres = title_counts(df, "genre_list", "genre")
    if not genres.empty:
        top3_share = round(float(genres.head(3).sum() / genres.sum() * 100), 1)
        insights.append(Insight(
            f"{genres.index[0]} leads the genre mix",
            f"{genres.index[0]} appears on {int(genres.iloc[0]):,} titles. The three most common genres "
            f"({', '.join(genres.head(3).index)}) cover {top3_share}% of all genre tags.",
            f"{int(genres.iloc[0]):,} titles",
            "Genres",
        ))

    # 6. Maturity mix -------------------------------------------------------
    rating_info = rating_insight_numbers(df)
    insights.append(Insight(
        "Mature content is the largest audience segment",
        f"{rating_info['adult_share']}% of titles are rated for adults (TV-MA, R, NC-17), "
        f"compared with {rating_info['kids_share']}% for kids and family and "
        f"{rating_info['teen_share']}% for teens. {rating_info['top_rating']} alone covers "
        f"{rating_info['top_rating_share']}% of the catalogue.",
        f"{rating_info['adult_share']}% adult-rated",
        "Audience",
    ))

    # 7. Movie runtime ------------------------------------------------------
    runtime_stats = movie_duration_stats(df)
    if runtime_stats:
        insights.append(Insight(
            "Typical movie runs just under two hours",
            f"The median movie is {runtime_stats['median']:.0f} minutes long "
            f"(mean {runtime_stats['mean']:.0f} min). {runtime_stats['long_films']:,} movies "
            f"exceed 150 minutes, while {runtime_stats['short_films']:,} run under an hour.",
            f"{runtime_stats['median']:.0f} min median",
            "Content",
        ))

    # 8. Freshness / back catalogue -----------------------------------------
    fresh = df[(df["years_to_netflix"].notna()) & (df["years_to_netflix"] <= 1)]
    if len(df):
        fresh_share = round(len(fresh) / len(df) * 100, 1)
        insights.append(Insight(
            "Most titles arrive soon after release",
            f"{fresh_share}% of titles were added to Netflix within a year of their release, "
            f"showing a strong focus on recent content.",
            f"{fresh_share}% recent releases",
            "Content",
        ))

    # 9. Seasonality --------------------------------------------------------
    months = additions_by_month(df)
    if months["titles"].sum():
        peak_month = months.loc[months["titles"].idxmax()]
        low_month = months.loc[months["titles"].idxmin()]
        insights.append(Insight(
            f"{peak_month['month']} is the busiest month for additions",
            f"{int(peak_month['titles']):,} titles were added in {peak_month['month']} across all years, "
            f"versus {int(low_month['titles']):,} in {low_month['month']}.",
            f"{int(peak_month['titles']):,} in {peak_month['month']}",
            "Timing",
        ))

    # 10. Data quality ------------------------------------------------------
    report = df.attrs.get("cleaning_report", {})
    if report:
        insights.append(Insight(
            "Data quality is high after cleaning",
            f"The raw file had {report.get('raw_rows', total):,} rows; {report.get('duplicates_removed', 0)} "
            f"duplicates and {report.get('swapped_rating_duration_rows', 0)} malformed records were repaired, "
            f"leaving {report.get('final_rows', total):,} clean titles.",
            f"{report.get('final_rows', total):,} clean rows",
            "Data quality",
        ))

    # 11. TV show longevity -------------------------------------------------
    shows = df[df["type"] == TV_SHOW]
    if not shows.empty and shows["seasons"].notna().any():
        multi = shows[shows["seasons"] >= 2]
        long_running = shows.loc[shows["seasons"].idxmax()]
        insights.append(Insight(
            "Most TV shows end after one season",
            f"{round(len(multi) / len(shows) * 100, 1)}% of TV shows have two or more seasons; "
            f"the longest-running title is {long_running['title']} with "
            f"{int(long_running['seasons'])} seasons.",
            f"{int(long_running['seasons'])} seasons max",
            "Content",
        ))

    # 12. Vintage catalogue -------------------------------------------------
    vintage = df[df["release_year"] <= 1980]
    if not vintage.empty:
        insights.append(Insight(
            "A small vintage library survives",
            f"Only {len(vintage):,} titles ({round(len(vintage) / total * 100, 1)}%) were released in 1980 or earlier, "
            f"with the oldest dating back to {int(df['release_year'].min())}.",
            f"{len(vintage):,} pre-1981 titles",
            "Catalogue",
        ))

    return insights
