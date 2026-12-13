"""Formatting helpers that never raise on missing values.

Pages frequently render metrics that may be ``None``/``NaN`` when the active
filters leave no movies (or no TV shows) in scope. These helpers keep the UI
alive and show a dash instead of crashing.
"""

from __future__ import annotations

import math
from typing import Any

import numpy as np
import pandas as pd


def _is_missing(value: Any) -> bool:
    if value is None:
        return True
    if isinstance(value, float) and math.isnan(value):
        return True
    try:
        return bool(pd.isna(value))
    except (TypeError, ValueError):
        return False


def fmt_int(value: Any, dash: str = "—") -> str:
    """Format an integer with thousands separators, or a dash if missing."""
    if _is_missing(value):
        return dash
    try:
        return f"{int(round(float(value))):,}"
    except (TypeError, ValueError):
        return dash


def fmt_float(value: Any, digits: int = 1, suffix: str = "", dash: str = "—") -> str:
    """Format a float to fixed digits, or a dash if missing."""
    if _is_missing(value):
        return dash
    try:
        return f"{float(value):,.{digits}f}{suffix}"
    except (TypeError, ValueError):
        return dash


def fmt_pct(value: Any, digits: int = 1, dash: str = "—") -> str:
    """Format a number as a percentage."""
    return fmt_float(value, digits, "%", dash)


def fmt_signed_pct(value: Any, digits: int = 1, dash: str = "—") -> str:
    """Format a signed percentage with an explicit sign."""
    if _is_missing(value):
        return dash
    try:
        return f"{float(value):+,.{digits}f}%"
    except (TypeError, ValueError):
        return dash


def fmt_minutes(value: Any, dash: str = "—") -> str:
    """Format a runtime in minutes."""
    if _is_missing(value):
        return dash
    try:
        return f"{float(value):.0f} min"
    except (TypeError, ValueError):
        return dash


def safe_number(value: Any, default: float = 0.0) -> float:
    """Coerce a possibly missing value to a float for formatting chains."""
    if _is_missing(value):
        return default
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def is_missing(value: Any) -> bool:
    """Public wrapper around the missing-value check."""
    return _is_missing(value)
