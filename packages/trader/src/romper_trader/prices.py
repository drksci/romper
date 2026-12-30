"""Daily prices from EODHD. The key is read from the environment and never written out.

Free accounts get one year of history and 20 calls a day. One company costs one call.
"""

import os
from typing import Final

import pandas as pd
import requests

API: Final = "https://eodhd.com/api"
KEY_VARIABLE: Final = "EODHD_API_KEY"
EARLIEST: Final = "2015-01-01"
TIMEOUT_SECONDS: Final = 30


def closes(symbol: str, start: str = EARLIEST) -> pd.Series:
    """Closing prices adjusted for splits and dividends."""
    key = os.environ.get(KEY_VARIABLE)
    if not key:
        raise RuntimeError(f"{KEY_VARIABLE} is not set")
    query = {"from": start, "fmt": "json", "api_token": key}
    try:
        r = requests.get(f"{API}/eod/{symbol}", params=query, timeout=TIMEOUT_SECONDS)
    except requests.RequestException as e:  # its message holds the address, and so the key
        raise RuntimeError(f"EODHD request for {symbol} failed: {type(e).__name__}") from None
    if not r.ok:
        raise RuntimeError(f"EODHD returned {r.status_code} for {symbol}")
    rows = r.json()
    dates = pd.DatetimeIndex([x["date"] for x in rows])
    return pd.Series([float(x["adjusted_close"]) for x in rows], index=dates, name=symbol)


def table(symbols: dict[str, str]) -> pd.DataFrame:
    """One column for each company, over the sessions they all have."""
    return pd.DataFrame({entity: closes(s) for entity, s in symbols.items()}).ffill().dropna()
