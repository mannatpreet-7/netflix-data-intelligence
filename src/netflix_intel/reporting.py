"""Publication-quality static charts built with Matplotlib and Seaborn.

The Streamlit dashboard uses Plotly for interactivity. This module is the
print-ready companion: it renders the same core metrics to PNG files so the
project can produce portfolio screenshots, a README gallery or a slide deck
without a browser.

Every chart is derived from the cleaned dataframe passed in — nothing is
hardcoded. Importing this module selects the headless ``Agg`` backend, so it is
safe to run from a script, a test or a CI worker.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # noqa: E402  - must be set before pyplot is imported

import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
import seaborn as sns  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402

from .analytics import title_counts  # noqa: E402
from .config import ASSETS_DIR, NETFLIX_RED, TEXT_PRIMARY  # noqa: E402

BACKGROUND = "#0A0A0E"
PANEL = "#14141A"
BORDER = "#2A2A33"
MUTED = "#9A9AA6"
BLUE = "#4CC9F0"
GOLD = "#F5B700"
PALETTE = [NETFLIX_RED, BLUE, GOLD, "#B388EB", "#7AE582", "#FFA45B"]

#: Dark-to-red sequential ramp shared by the static heatmaps.
RED_CMAP = LinearSegmentedColormap.from_list(
    "netflix_red", ["#101016", "#5A0A12", NETFLIX_RED]
)


def _apply_style() -> None:
    """Apply the shared dark Matplotlib/Seaborn styling."""
    sns.set_theme(style="dark")
    plt.rcParams.update(
        {
            "figure.facecolor": BACKGROUND,
            "savefig.facecolor": BACKGROUND,
            "axes.facecolor": PANEL,
            "axes.edgecolor": BORDER,
            "axes.labelcolor": MUTED,
            "axes.titlecolor": TEXT_PRIMARY,
            "axes.titlesize": 14,
            "axes.titleweight": "bold",
            "axes.titlepad": 14,
            "xtick.color": MUTED,
            "ytick.color": MUTED,
            "text.color": TEXT_PRIMARY,
            "font.family": "DejaVu Sans",
            "axes.grid": True,
            "grid.color": BORDER,
            "grid.alpha": 0.55,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "legend.frameon": False,
            "legend.labelcolor": MUTED,
        }
    )


def _save(fig: plt.Figure, path: Path) -> Path:
    """Write a figure to disk and release its memory."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=160, bbox_inches="tight", facecolor=BACKGROUND)
    plt.close(fig)
    return path


def save_runtime_distribution(df: pd.DataFrame, path: Path) -> Path | None:
    """Histogram of movie runtimes with the median marked."""
    runtime = df.loc[(df["type"] == "Movie") & df["runtime_minutes"].notna(), "runtime_minutes"]
    if runtime.empty:
        return None
    _apply_style()
    fig, ax = plt.subplots(figsize=(9.5, 4.8))
    sns.histplot(runtime, bins=32, color=NETFLIX_RED, edgecolor=BACKGROUND, alpha=0.92, ax=ax)
    median = float(runtime.median())
    ax.axvline(median, color=BLUE, linestyle="--", linewidth=1.8,
               label=f"Median {median:.0f} min")
    ax.set_title("Movie runtime distribution")
    ax.set_xlabel("Runtime (minutes)")
    ax.set_ylabel("Movies")
    ax.legend(loc="upper right")
    return _save(fig, path)


def save_ratings_heatmap(df: pd.DataFrame, path: Path) -> Path | None:
    """Rating × content-type heatmap."""
    if df.empty:
        return None
    matrix = df.groupby(["rating", "type"], observed=True).size().unstack(fill_value=0)
    for column in ("Movie", "TV Show"):
        if column not in matrix.columns:
            matrix[column] = 0
    matrix = matrix[["Movie", "TV Show"]]
    matrix = matrix.loc[matrix.sum(axis=1).sort_values(ascending=False).index]
    if matrix.empty:
        return None
    _apply_style()
    fig, ax = plt.subplots(figsize=(7.6, 6.0))
    sns.heatmap(
        matrix,
        annot=True,
        fmt=",d",
        cmap=RED_CMAP,
        linewidths=2,
        linecolor=BACKGROUND,
        cbar_kws={"label": "Titles", "shrink": 0.8},
        ax=ax,
    )
    ax.set_title("Titles by rating and format")
    ax.set_xlabel("")
    ax.set_ylabel("")
    return _save(fig, path)


def save_release_trend(df: pd.DataFrame, path: Path, start_year: int = 2000) -> Path | None:
    """Stacked area chart of releases per year since ``start_year``."""
    data = df.dropna(subset=["release_year"])
    data = data[data["release_year"] >= start_year]
    if data.empty:
        return None
    pivot = (
        data.groupby(["release_year", "type"], observed=True)
        .size()
        .unstack(fill_value=0)
        .sort_index()
    )
    for column in ("Movie", "TV Show"):
        if column not in pivot.columns:
            pivot[column] = 0
    _apply_style()
    fig, ax = plt.subplots(figsize=(10.5, 4.8))
    ax.stackplot(
        pivot.index.astype(int),
        pivot["Movie"],
        pivot["TV Show"],
        labels=["Movies", "TV shows"],
        colors=[NETFLIX_RED, BLUE],
        alpha=0.9,
    )
    ax.set_title(f"Titles released per year ({start_year} onward)")
    ax.set_xlabel("Release year")
    ax.set_ylabel("Titles")
    ax.legend(loc="upper left")
    ax.text(
        0.99, 0.04,
        "2021 is a partial year (Kaggle snapshot: Sep 2021)",
        transform=ax.transAxes, ha="right", va="bottom",
        fontsize=9, color=MUTED, style="italic",
    )
    return _save(fig, path)


def save_top_genres(df: pd.DataFrame, path: Path, n: int = 12) -> Path | None:
    """Horizontal bar chart of the most common genres."""
    counts = title_counts(df, "genre_list", "genre").head(n)
    if counts.empty:
        return None
    counts = counts.sort_values()
    _apply_style()
    fig, ax = plt.subplots(figsize=(9.5, 6.0))
    values = counts.values.astype(float)
    norm = (values - values.min()) / (values.max() - values.min() + 1e-9)
    colours = [RED_CMAP(0.35 + 0.65 * value) for value in norm]
    sns.barplot(
        x=counts.values,
        y=counts.index,
        hue=counts.index,
        palette=colours,
        legend=False,
        ax=ax,
    )
    for patch in ax.patches:
        patch.set_alpha(0.92)
    ax.set_title("Most common genres")
    ax.set_xlabel("Titles")
    ax.set_ylabel("")
    for index, value in enumerate(counts.values):
        ax.text(value + max(counts.values) * 0.01, index, f"{value:,}",
                va="center", fontsize=9, color=MUTED)
    ax.set_xlim(0, max(counts.values) * 1.12)
    return _save(fig, path)


def save_maturity_mix(df: pd.DataFrame, path: Path) -> Path | None:
    """Donut chart of the audience mix (kids / teens / adults / unrated)."""
    order = ["Kids & Family", "Teens", "Adults", "Unrated"]
    counts = df["maturity"].value_counts().reindex(order, fill_value=0)
    if counts.sum() == 0:
        return None
    _apply_style()
    fig, ax = plt.subplots(figsize=(7.2, 5.4))
    colours = ["#7AE582", GOLD, NETFLIX_RED, "#6C757D"]
    wedges, _, autotexts = ax.pie(
        counts.values,
        colors=colours,
        startangle=90,
        counterclock=False,
        autopct=lambda pct: f"{pct:.1f}%" if pct > 3 else "",
        pctdistance=0.8,
        wedgeprops=dict(width=0.42, edgecolor=BACKGROUND, linewidth=3),
        textprops=dict(color="#FFFFFF", fontsize=10, fontweight="bold"),
    )
    ax.text(0, 0, f"{int(counts.sum()):,}\nTITLES", ha="center", va="center",
            fontsize=20, fontweight="bold", color=TEXT_PRIMARY)
    ax.legend(wedges, counts.index, loc="center left", bbox_to_anchor=(1.0, 0.5))
    ax.set_title("Audience mix")
    return _save(fig, path)


def build_static_report(
    df: pd.DataFrame,
    out_dir: Path | None = None,
) -> dict[str, Path]:
    """Render the full static report and return ``{name: path}`` for successes.

    Charts whose data is empty for the current selection are skipped rather
    than failing the whole report.
    """
    out_dir = Path(out_dir) if out_dir is not None else ASSETS_DIR / "report"
    out_dir.mkdir(parents=True, exist_ok=True)
    builders = {
        "runtime_distribution": save_runtime_distribution,
        "ratings_heatmap": save_ratings_heatmap,
        "release_trend": save_release_trend,
        "top_genres": save_top_genres,
        "maturity_mix": save_maturity_mix,
    }
    produced: dict[str, Path] = {}
    for name, builder in builders.items():
        result = builder(df, out_dir / f"{name}.png")
        if result is not None:
            produced[name] = result
    return produced