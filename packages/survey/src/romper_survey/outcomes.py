"""What really happened, in the form the trader scores methods against."""

from itertools import pairwise
from typing import Any, Final

import pandas as pd
from romper_core.contracts import SITE_ALERTS, SURPRISES, Split
from romper_core.registry import Registry

from romper_survey.signals import published

SURPRISE: Final = 0.10  # change in ore milled that counts, from docs/test-plan.md
# Producers on the ASX must report within a month. A later document is not the first one, and
# using its date would credit alerts raised after the news.
MAX_REPORT_DAYS: Final = 31


def surprises(reported: pd.DataFrame, events: pd.DataFrame) -> pd.DataFrame:
    """Quarters with a known first report date, frozen on the last trading day before it."""
    halves = dict(zip(events.site, events.split, strict=True))
    rows: list[dict[str, Any]] = []
    for site, group in reported.groupby("site"):
        quarters: list[dict[str, Any]] = group.sort_values("quarter").to_dict("records")  # type: ignore[assignment]
        for prev, now in pairwise(quarters):
            period, day = pd.Period(now["quarter"], freq="Q"), published(now["source"])
            if day is None or str(period - 1) != prev["quarter"]:
                continue
            report = pd.Timestamp(day)
            if (report - period.end_time.normalize()).days > MAX_REPORT_DAYS:
                continue
            change = now["ore_milled_kt"] / prev["ore_milled_kt"] - 1
            rows.append(
                {
                    "site": site,
                    "quarter": now["quarter"],
                    # Mines with no listed event were used in earlier work, so never score them.
                    "split": halves.get(str(site), Split.SETUP.value),
                    "freeze": str((report - pd.offsets.BDay(1)).date()),
                    "change": round(change, 4),
                    "surprise": int(change >= SURPRISE) - int(change <= -SURPRISE),
                }
            )
    return pd.DataFrame(rows, columns=list(SURPRISES.columns))


def owned_alerts(alerts: pd.DataFrame, registry: Registry) -> pd.DataFrame:
    """One row for each owner, valued by its share. A site with no known owner keeps one row."""
    sites = {s.key: s for s in registry.sites.values()}
    rows: list[dict[str, Any]] = []
    for a in alerts.to_dict("records"):
        site = sites.get(a["site"])
        owners: dict[Any, float] = site.owners(a["known_at"]) if site else {}
        base = {str(k): v for k, v in a.items()}
        base |= {"signal": SITE_ALERTS.name, "period": str(pd.Period(a["known_at"], freq="Q"))}
        rows += [
            {**base, "entity": entity, "value": round(a["side"] * share, 4)}
            for entity, share in (owners or {None: 0.0}).items()
        ]
    return pd.DataFrame(rows, columns=list(SITE_ALERTS.columns))
