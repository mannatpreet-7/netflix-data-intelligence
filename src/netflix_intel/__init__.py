"""Netflix Data Intelligence — analytics toolkit for the Netflix catalogue."""

from .analytics import (
    Insight,
    country_summary,
    generate_insights,
    overview_metrics,
    top_countries,
    top_genres,
)
from .config import NETFLIX_RED, PROJECT_ROOT
from .data_loader import load_clean_data, load_raw_data

__version__ = "1.0.0"

__all__ = [
    "Insight",
    "NETFLIX_RED",
    "PROJECT_ROOT",
    "country_summary",
    "generate_insights",
    "load_clean_data",
    "load_raw_data",
    "overview_metrics",
    "top_countries",
    "top_genres",
    "__version__",
]
