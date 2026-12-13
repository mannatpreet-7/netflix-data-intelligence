"""Generate the Matplotlib/Seaborn static report used in the README gallery.

Usage (from the project root)::

    python scripts/generate_static_report.py

PNG files are written to ``assets/report/``.
"""

from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT / "src") not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT / "src"))

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from netflix_intel.config import ASSETS_DIR  # noqa: E402
from netflix_intel.data_loader import load_clean_data  # noqa: E402
from netflix_intel.reporting import build_static_report  # noqa: E402


def main() -> None:
    print("Loading and cleaning the catalogue...")
    df = load_clean_data()
    print(f"  {len(df):,} clean titles")

    out_dir = ASSETS_DIR / "report"
    print(f"Rendering static charts into {out_dir} ...")
    produced = build_static_report(df, out_dir)

    if not produced:
        raise SystemExit("No charts were produced - is the dataset empty?")

    for name, path in produced.items():
        print(f"  [ok] {name:22s} {path}")
    print(f"\nDone: {len(produced)} chart(s) written.")


if __name__ == "__main__":
    main()