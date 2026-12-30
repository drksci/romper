"""Reported quarterly tonnages and the forecast any satellite model has to improve on."""

from pathlib import Path

import pandas as pd


def load(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    if df.duplicated(["site", "quarter"]).any():
        raise ValueError("duplicate site and quarter")
    return df.sort_values(["site", "quarter"]).reset_index(drop=True)


def persistence_mape(milled: "pd.Series[float]") -> float:
    """Mean absolute error of 'same as last quarter', as a fraction of the actual."""
    return float((milled.diff().abs() / milled).mean())
