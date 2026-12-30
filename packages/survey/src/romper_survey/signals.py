"""The one table the trader reads. Every signal, from any source, has the same columns.

known_at is the day the figure could first have been used, and is what stops a backtest
from seeing the future. A signal with no confirmed date is left out.
"""

import re
from itertools import pairwise
from typing import Any, Final

import pandas as pd
from romper_core.contracts import OPERATING_SURPRISE, SIGNAL_COLUMNS
from romper_core.registry import Registry

METHOD: Final = "reported/quarter-on-quarter"
COLUMNS: Final = list(SIGNAL_COLUMNS)


def published(url: str) -> str | None:
    """Publication date held in an ASX announcement link."""
    found = re.search(r"/asxpdf/(\d{4})(\d{2})(\d{2})/", url)
    return "-".join(found.groups()) if found else None


def operating_surprise(reported: pd.DataFrame, registry: Registry) -> pd.DataFrame:
    """Change in ore milled from the quarter before, on each owner's share.

    The later share is used for both quarters, so buying a stake is not read as output.
    The date is the later of the two documents, which can be late but never early.
    """
    rows = []
    for site in registry.sites.values():
        q = reported[reported.site == site.key].sort_values("quarter")
        quarters: list[dict[str, Any]] = q.to_dict("records")  # type: ignore[assignment]
        for prev, now in pairwise(quarters):
            period = pd.Period(now["quarter"], freq="Q")
            dates = [published(x["source"]) for x in (prev, now)]
            if str(period - 1) != prev["quarter"] or None in dates:
                continue
            for entity, share in site.owners(str(period.end_time.date())).items():
                if registry.entities[entity].covered:
                    rows.append(
                        {
                            "known_at": max(d for d in dates if d),
                            "entity": entity,
                            "period": now["quarter"],
                            "prev": share * prev["ore_milled_kt"],
                            "now": share * now["ore_milled_kt"],
                            "source": now["source"],
                        }
                    )
    if not rows:
        return pd.DataFrame(columns=COLUMNS)
    out = pd.DataFrame(rows).groupby(["entity", "period"], as_index=False)
    table = out.agg(
        known_at=("known_at", "max"),
        prev=("prev", "sum"),
        now=("now", "sum"),
        source=("source", " ".join),
    )
    table["value"] = (table.now / table.prev - 1).round(4)
    table["signal"], table["method"] = OPERATING_SURPRISE.name, METHOD
    return table[COLUMNS].sort_values(["known_at", "entity", "period"], ignore_index=True)
