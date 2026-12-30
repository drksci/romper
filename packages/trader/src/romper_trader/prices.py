"""Daily prices: Yahoo Finance first, which is free, then EODHD for symbols Yahoo lacks.

Symbols are written the EODHD way, such as CMM.AU. Yahoo needs no key. The EODHD key is read
from the environment and never written out. Its free accounts get one year of history and 20
calls a day, and one company costs one call.
"""

import logging
import os
from typing import Final

import pandas as pd
import requests
import yfinance as yf

API: Final = "https://eodhd.com/api"
KEY_VARIABLE: Final = "EODHD_API_KEY"
EARLIEST: Final = "2015-01-01"
TIMEOUT_SECONDS: Final = 30
YAHOO: Final = "Yahoo Finance"
EODHD: Final = "EODHD"
SOURCES: Final = "sources"
YAHOO_SUFFIX: Final = {"AU": ".AX", "JSE": ".JO", "US": "", "TO": ".TO", "V": ".V", "LSE": ".L"}

log = logging.getLogger(__name__)


def from_yahoo(symbol: str, start: str = EARLIEST) -> pd.Series:
    """Closing prices adjusted for splits and dividends. Empty if Yahoo has none."""
    ticker, _, exchange = symbol.rpartition(".")
    if exchange not in YAHOO_SUFFIX:
        return pd.Series(dtype=float, name=symbol)
    try:
        history = yf.Ticker(ticker + YAHOO_SUFFIX[exchange]).history(start=start, auto_adjust=True)
    except (
        Exception
    ) as error:  # yfinance raises many kinds, and EODHD is the way out of all of them
        log.warning("Yahoo request for %s failed: %s", symbol, type(error).__name__)
        return pd.Series(dtype=float, name=symbol)
    if history.empty:
        return pd.Series(dtype=float, name=symbol)
    dates = pd.DatetimeIndex(history.index).tz_localize(None).normalize()
    return pd.Series(history["Close"].to_numpy(dtype=float), index=dates, name=symbol).dropna()


def from_eodhd(symbol: str, start: str = EARLIEST) -> pd.Series:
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


def closes(symbol: str, start: str = EARLIEST) -> pd.Series:
    """Prices from the first source that has them. The source is kept in attrs."""
    found, source = from_yahoo(symbol, start), YAHOO
    if found.empty:
        found, source = from_eodhd(symbol, start), EODHD
    found.attrs[SOURCES] = source
    return found


def table(symbols: dict[str, str]) -> pd.DataFrame:
    """One column for each company, over the sessions they all have."""
    each = {entity: closes(s) for entity, s in symbols.items()}
    out = pd.DataFrame(each).ffill().dropna()
    out.attrs[SOURCES] = " and ".join(sorted({s.attrs.get(SOURCES, "") for s in each.values()}))
    return out
