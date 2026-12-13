"""Clean the raw Kaggle CSV and persist the processed artefacts.

Usage (from the project root)::

    python scripts/build_dataset.py

Outputs
-------
* ``data/processed/netflix_clean.csv`` — the model-ready catalogue
* ``data/processed/cleaning_report.json`` — measured cleaning statistics
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT / "src") not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT / "src"))

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from netflix_intel.config import CLEANING_REPORT_PATH, PROCESSED_CSV_PATH  # noqa: E402
from netflix_intel.data_loader import load_raw_data  # noqa: E402
from netflix_intel.preprocessing import clean_data, save_processed  # noqa: E402


def main() -> None:
    print("Loading raw dataset...")
    raw = load_raw_data()
    print(f"  raw rows: {len(raw):,} | columns: {raw.shape[1]}")

    print("Cleaning and engineering features...")
    clean = clean_data(raw)
    report = clean.attrs.get("cleaning_report", {})

    save_processed(clean, PROCESSED_CSV_PATH)
    CLEANING_REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    CLEANING_REPORT_PATH.write_text(json.dumps(report, indent=2), encoding="utf-8")

    print(f"  clean rows: {report.get('final_rows', len(clean)):,}")
    print(f"  duplicates removed: {report.get('duplicates_removed', 0):,}")
    print(f"  malformed rating/duration rows repaired: {report.get('swapped_rating_duration_rows', 0):,}")
    print(f"  unique countries: {report.get('unique_countries', 0):,}")
    print(f"  unique genres: {report.get('unique_genres', 0):,}")
    print(f"\nWrote {PROCESSED_CSV_PATH}")
    print(f"Wrote {CLEANING_REPORT_PATH}")


if __name__ == "__main__":
    main()