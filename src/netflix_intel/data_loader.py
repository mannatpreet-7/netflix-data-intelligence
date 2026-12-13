"""Raw dataset access.

The dashboard always derives its numbers from the raw Kaggle file so that the
cleaning pipeline is exercised on every run. ``load_clean_data`` is the single
entry point used by the Streamlit app and by the test-suite.
"""

from __future__ import annotations

import io
import zipfile
from pathlib import Path
from urllib.request import urlopen

import pandas as pd

from .config import DATASET_CSV_MIRRORS, DATASET_DOWNLOAD_URL, RAW_DATA_PATH
from .preprocessing import clean_data

REQUIRED_DATASET_COLUMNS = {
    "show_id", "type", "title", "director", "cast", "country",
    "date_added", "release_year", "rating", "duration", "listed_in", "description",
}


class DatasetNotFoundError(FileNotFoundError):
    """Raised when the raw CSV is missing and cannot be downloaded."""


def _is_valid_dataset(payload: bytes) -> bool:
    """Cheap validation: the payload must be the real 8k-row Netflix CSV."""
    try:
        frame = pd.read_csv(io.BytesIO(payload))
    except Exception:
        return False
    return REQUIRED_DATASET_COLUMNS.issubset(frame.columns) and len(frame) >= 5000


def _read_zip_csv(url: str) -> bytes | None:
    """Download a Kaggle archive and return the CSV it contains."""
    with urlopen(url, timeout=120) as response:  # noqa: S310
        payload = response.read()
    if not payload.startswith(b"PK"):
        return None
    with zipfile.ZipFile(io.BytesIO(payload)) as archive:
        csv_name = next(
            (name for name in archive.namelist() if name.lower().endswith(".csv")),
            None,
        )
        return archive.read(csv_name) if csv_name else None


def download_raw_dataset(destination: Path = RAW_DATA_PATH) -> Path:
    """Download the public dataset and extract ``netflix_titles.csv``.

    Tries the Kaggle archive first (which may require credentials), then two
    direct-CSV mirrors of the exact same public file. Every candidate is
    validated before it is written, so an HTML error page can never masquerade
    as data.
    """
    destination.parent.mkdir(parents=True, exist_ok=True)
    errors: list[str] = []

    try:
        payload = _read_zip_csv(DATASET_DOWNLOAD_URL)
        if payload and _is_valid_dataset(payload):
            destination.write_bytes(payload)
            return destination
        errors.append("Kaggle archive unavailable")
    except Exception as exc:  # pragma: no cover - network dependent
        errors.append(f"Kaggle archive: {exc}")

    for url in DATASET_CSV_MIRRORS:
        try:
            with urlopen(url, timeout=120) as response:  # noqa: S310
                payload = response.read()
            if _is_valid_dataset(payload):
                destination.write_bytes(payload)
                return destination
            errors.append(f"invalid payload from {url}")
        except Exception as exc:  # pragma: no cover - network dependent
            errors.append(f"{url}: {exc}")

    raise DatasetNotFoundError(
        f"Raw dataset not found at {destination} and download failed.\n"
        "Download 'netflix_titles.csv' from the Kaggle dataset "
        "'Netflix Movies and TV Shows' and place it in data/raw/.\n"
        + "\n".join(errors)
    )


def load_raw_data(path: Path = RAW_DATA_PATH) -> pd.DataFrame:
    """Read the untouched Kaggle CSV, downloading it once if necessary."""
    path = Path(path)
    if not path.exists():
        try:
            download_raw_dataset(path)
        except Exception as exc:  # pragma: no cover - network dependent
            raise DatasetNotFoundError(
                f"Raw dataset not found at {path} and download failed.\n"
                "Download 'netflix_titles.csv' from the Kaggle dataset "
                "'Netflix Movies and TV Shows' and place it in data/raw/."
            ) from exc
    return pd.read_csv(path, dtype=str, keep_default_na=False, na_values=[""])


def load_clean_data(path: Path = RAW_DATA_PATH) -> pd.DataFrame:
    """Load raw data and run the full cleaning + feature-engineering pipeline."""
    return clean_data(load_raw_data(path))
