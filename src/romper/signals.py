"""The one table the trader reads. Every signal, from any source, has the same columns.

known_at is the day the figure could first have been used, and is what stops a backtest
from seeing the future. A signal with no confirmed date is left out.
"""

import re
from itertools import pairwise
from typing import Any

import pandas as pd

from romper.registry import Registry

COLUMNS = ["known_at", "entity", "signal", "period", "value", "method", "source"]


def published(url: str) -> str | None:
    """Publication date held in an ASX announcement link."""
    found = re.search(r"/asxpdf/(\d{4})(\d{2})(\d{2})/", url)
    return "-".join(found.groups()) if found else None


def operating_surprise(reported: pd.DataFrame, registry: Registry) -> pd.DataFrame:
    """Change in ore milled from the quarter before, on each owner's share.

    The date is that of the document the figure was copied from. Some were copied from a
    later report, so the date can be late but never early.
    """
    rows = []
    for site in registry.sites.values():
        q = reported[reported.site == site.key].sort_values("quarter")
        quarters: list[dict[str, Any]] = q.to_dict("records")  # type: ignore[assignment]
        for prev, now in pairwise(quarters):
            step = pd.Period(now["quarter"], freq="Q") - pd.Period(prev["quarter"], freq="Q")
            if step.n != 1:
                continue
            ends = [str(pd.Period(x["quarter"], freq="Q").end_time.date()) for x in (prev, now)]
            before, after = site.owners(ends[0]), site.owners(ends[1])
            for entity in before.keys() & after.keys():
                rows.append(
                    {
                        "known_at": published(now["source"]),
                        "entity": entity,
                        "period": now["quarter"],
                        "prev": before[entity] * prev["ore_milled_kt"],
                        "now": after[entity] * now["ore_milled_kt"],
                        "source": now["source"],
                    }
                )
    table = pd.DataFrame(rows).dropna(subset=["known_at"])
    out = table.groupby(["entity", "period"], as_index=False).agg(
        known_at=("known_at", "max"),
        prev=("prev", "sum"),
        now=("now", "sum"),
        source=("source", "first"),
    )
    out["value"] = (out.now / out.prev - 1).round(4)
    out["signal"], out["method"] = "operating-surprise", "reported/quarter-on-quarter"
    return out[COLUMNS].sort_values(["known_at", "entity", "period"], ignore_index=True)
