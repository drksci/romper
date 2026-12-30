"""Daily prices from EODHD. The key is read from EODHD_API_KEY and never written out.

Free accounts get one year of history and 20 calls a day. One company costs one call.
"""

import os

import pandas as pd
import requests

URL = "https://eodhd.com/api"


def closes(symbol: str, start: str) -> pd.Series:
    """Closing prices adjusted for splits and dividends."""
    key = os.environ.get("EODHD_API_KEY")
    if not key:
        raise RuntimeError("EODHD_API_KEY is not set")
    query = {"from": start, "fmt": "json", "api_token": key}
    try:
        r = requests.get(f"{URL}/eod/{symbol}", params=query, timeout=30)
    except requests.RequestException as e:  # its message holds the address, and so the key
        raise RuntimeError(f"EODHD request for {symbol} failed: {type(e).__name__}") from None
    if not r.ok:
        raise RuntimeError(f"EODHD returned {r.status_code} for {symbol}")
    rows = r.json()
    dates = pd.DatetimeIndex([x["date"] for x in rows])
    return pd.Series([float(x["adjusted_close"]) for x in rows], index=dates, name=symbol)
