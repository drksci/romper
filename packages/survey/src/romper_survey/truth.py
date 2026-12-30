"""Reported quarterly tonnages and the forecast any satellite model has to improve on."""

from pathlib import Path
from typing import Final

import pandas as pd

SECOND_LINE: Final = "stated start"  # basis of a start at a mine that was already running


def load(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    if df.duplicated(["site", "quarter"]).any():
        raise ValueError("duplicate site and quarter")
    return df.sort_values(["site", "quarter"]).reset_index(drop=True)


def persistence_mape(milled: "pd.Series[float]") -> float:
    """Mean absolute error of 'same as last quarter', as a fraction of the actual."""
    return float((milled.diff().abs() / milled).mean())


def events(path: Path) -> pd.DataFrame:
    """Dated starts and stops. A blank `earliest` means only first product is dated."""
    df = pd.read_csv(path, keep_default_na=False)
    for column in ("earliest", "latest", "published"):
        df[column] = pd.to_datetime(df[column].replace("", None))
    if (df.earliest > df.latest).any() or df.latest.isna().any():
        raise ValueError("an event ends before it begins, or has no date")
    if (df.groupby("site").split.nunique() > 1).any():
        raise ValueError("a mine is in both halves of the test")
    # A start cannot follow a start unless a second line was added, which its basis says.
    repeat = (df.event == df.groupby("site").event.shift()) & (df.basis != SECOND_LINE)
    if repeat.any():
        raise ValueError("two starts or two stops in a row")
    df["days_unsure"] = (df.latest - df.earliest).dt.days
    return df
