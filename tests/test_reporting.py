"""Tests for the Matplotlib/Seaborn static report."""

from __future__ import annotations

from netflix_intel.reporting import build_static_report


def test_static_report_generates_pngs(clean_df, tmp_path):
    produced = build_static_report(clean_df, tmp_path)
    expected = {
        "runtime_distribution",
        "ratings_heatmap",
        "release_trend",
        "top_genres",
        "maturity_mix",
    }
    assert expected.issubset(set(produced))
    for path in produced.values():
        assert path.exists()
        assert path.suffix == ".png"
        assert path.stat().st_size > 1_000  # a real chart, not an empty canvas


def test_static_report_skips_empty_data(clean_df, tmp_path):
    empty = clean_df.iloc[0:0]
    produced = build_static_report(empty, tmp_path)
    assert produced == {}