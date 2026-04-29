from __future__ import annotations

from pathlib import Path

import pandas as pd

REQUIRED_COLUMNS = {"date", "open", "high", "low", "close", "volume"}


class DataValidationError(ValueError):
    """Raised when input market data is incomplete or invalid."""


def load_ohlcv_csv(path: str | Path) -> pd.DataFrame:
    """Load daily OHLCV data from a CSV file.

    Expected columns: date, open, high, low, close, volume.
    The function keeps the agent deterministic and audit-friendly: all source
    rows can be checked by reviewers without relying on a live data vendor.
    """

    csv_path = Path(path)
    if not csv_path.exists():
        raise FileNotFoundError(f"CSV not found: {csv_path}")

    df = pd.read_csv(csv_path)
    df.columns = [str(c).strip().lower() for c in df.columns]
    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise DataValidationError(f"Missing required columns: {sorted(missing)}")

    df = df.copy()
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    numeric_columns = ["open", "high", "low", "close", "volume"]
    for column in numeric_columns:
        df[column] = pd.to_numeric(df[column], errors="coerce")

    if df["date"].isna().any() or df[numeric_columns].isna().any().any():
        raise DataValidationError("CSV contains invalid date or numeric values.")

    if (df[["open", "high", "low", "close"]] <= 0).any().any():
        raise DataValidationError("Price columns must be positive.")

    if (df["volume"] < 0).any():
        raise DataValidationError("Volume cannot be negative.")

    df = df.sort_values("date").drop_duplicates(subset=["date"], keep="last").reset_index(drop=True)
    if len(df) < 15:
        raise DataValidationError("At least 15 rows are recommended for replay indicators.")
    return df
