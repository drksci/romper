"""Score night lights on the start-ups of decision 9, by the rule written there.

Details the decision left open follow the panel's own code (`gates.py`), and were fixed here
before any score was seen:

- An event is dated by the earliest day of its range. "Early" means known before that day.
- A start's window runs from 275 days before that day to 90 days after the latest day.
  A stop's runs from 14 days before to 90 days after.
- A false alarm is any alert, brighter or darker, in quiet time. Time is not quiet from 90 days
  before an event (or from the opening of its window) to 180 days after a start or 90 after a
  stop. Every listed event counts here, including those not in the sample.
- Ranges resample whole mines 5,000 times. Luck is 2,000 circular shifts of each mine's alerts.

    python scripts/score_startups.py
"""

from pathlib import Path

import numpy as np
import pandas as pd
from romper_survey.alerts import night_lights

TRUTH = Path("data/truth")
LIGHTS = Path("data/measurements/startup-lights.csv")
OUT = Path("data/results/startups.csv")
KNOWN, BEFORE, AFTER, HISTORY, YEAR = 30, 275, 90, 9, 365.25
SHIFTS, RESAMPLES = 2000, 5000


def days(n: int) -> pd.Timedelta:
    return pd.Timedelta(days=n)


def events() -> pd.DataFrame:
    e = pd.read_csv(TRUTH / "startup_events.csv", parse_dates=["earliest", "latest"])
    e = e.sort_values(["site", "latest"]).reset_index(drop=True)
    e["earliest"] = e.earliest.fillna(e.latest)
    start = e.event == "start"
    e["opens"] = e.earliest - np.where(start, days(BEFORE), days(14))
    e["closes"] = e.latest + days(AFTER)
    e["busy_from"] = np.minimum(e.opens, e.earliest - days(90))
    e["busy_to"] = e.latest + np.where(start, days(180), days(90))
    e["counts"], e["fresh"] = False, False
    for r in e[start].itertuples():
        past = e[(e.site == r.site) & (e.latest < r.earliest)]
        gap = past.empty or (
            past.iloc[-1].event == "stop" and (r.earliest - past.iloc[-1].latest).days >= 180
        )
        dated = (r.latest - r.earliest).days <= 92
        ours = pd.Timestamp("2013-08-01") <= r.latest <= pd.Timestamp("2026-08-31")
        e.loc[r.Index, "counts"] = bool(gap and dated and ours)
        e.loc[r.Index, "fresh"] = past.empty
    stop = ~start & ((e.latest - e.earliest).dt.days <= 92)
    e.loc[stop, "counts"] = True
    return e


def alerts(light: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    found, cover = [], []
    for site, g in light.dropna().groupby("site"):
        s = g.sort_values("date").set_index("date").value
        cover.append((site, s.index[0] + days(KNOWN), s.index[-1] + days(KNOWN), len(s)))
        found += [(site, when + days(KNOWN), side) for when, side in night_lights(s)]
    return (
        pd.DataFrame(found, columns=["site", "known", "side"]),
        pd.DataFrame(cover, columns=["site", "first", "last", "months"]).set_index("site"),
    )


def hits(a: pd.DataFrame, e: pd.DataFrame) -> pd.DataFrame:
    by_site = {k: (g.known.to_numpy(), g.side.to_numpy()) for k, g in a.groupby("site")}
    known = []
    for r in e.itertuples():
        when, side = by_site.get(r.site, (np.array([], "M8[ns]"), np.array([])))
        ok = (side == (1 if r.event == "start" else -1)) & (when >= r.opens) & (when <= r.closes)
        known.append(when[ok].min() if ok.any() else np.datetime64("NaT"))
    out = e.assign(known=pd.to_datetime(known))
    return out.assign(found=out.known.notna(), early=out.known < out.earliest)


def by_mine(h: pd.DataFrame, column: str, rng: np.random.Generator) -> tuple[float, float]:
    g = h.groupby("site")[column].agg(["sum", "size"]).to_numpy()
    pick = rng.integers(len(g), size=(RESAMPLES, len(g)))
    low, high = np.percentile(g[pick, 0].sum(1) / g[pick, 1].sum(1), (2.5, 97.5))
    return float(low), float(high)


def quiet(a: pd.DataFrame, e: pd.DataFrame, cover: pd.DataFrame) -> tuple[int, int, float]:
    false = bright = total = 0
    for site, c in cover.iterrows():
        when = pd.date_range(c["first"] + days(365), c["last"])
        calm = np.ones(len(when), bool)
        for r in e[e.site == site].itertuples():
            calm &= ~((when >= r.busy_from) & (when <= r.busy_to))
        mine = a[(a.site == site) & a.known.isin(when[calm])]
        false, bright, total = (
            false + len(mine),
            bright + int((mine.side == 1).sum()),
            total + int(calm.sum()),
        )
    return false, bright, total / YEAR


def score(name: str, a: pd.DataFrame, e: pd.DataFrame, every: pd.DataFrame, cover: pd.DataFrame):
    rng = np.random.default_rng(9)
    sites = cover[cover.index.isin(e.site)]
    mine = a[a.site.isin(sites.index)]
    h = hits(mine, e)
    span = mine.site.map((sites["last"] - sites["first"]).dt.days + 1).to_numpy()
    first = mine.site.map(sites["first"])
    offset, code = (mine.known - first).dt.days.to_numpy(), pd.factorize(mine.site)
    chance = []
    for _ in range(SHIFTS):
        move = rng.integers(10**6, size=len(code[1]))[code[0]]
        moved = first + pd.to_timedelta((offset + move) % span, unit="D")
        k = hits(mine.assign(known=moved), e)
        chance.append((k.found.sum(), k.early.sum()))
    luck = np.array(chance)
    false, bright, years = quiet(mine, every, sites)
    print(f"\n{name}: {len(h)} events at {h.site.nunique()} mines")
    for i, c in enumerate(("found", "early")):
        low, high = by_mine(h, c, rng)
        n = int(h[c].sum())
        p = (np.sum(luck[:, i] >= n) + 1) / (SHIFTS + 1)
        usual = luck[:, i].mean() / len(h)
        print(
            f"  {c:6} {n}/{len(h)} {n / len(h):.0%} (95% {low:.0%} to {high:.0%})  "
            f"by chance {usual:.0%}  luck {p:.4f}"
        )
    print(
        f"  false alarms {false} ({bright} brighter) in {years:.0f} quiet years, "
        f"{false / years:.2f} a year"
    )
    lead = (h.earliest - h.known).dt.days.dropna()
    print(
        f"  days before the start, median {lead.median():.0f}, "
        f"middle half {lead.quantile(0.25):.0f} to {lead.quantile(0.75):.0f}"
    )
    return h


def main() -> None:
    light = pd.read_csv(LIGHTS, parse_dates=["date"])
    sites = pd.read_csv(TRUTH / "startup_sites.csv").set_index("site")
    e = events()
    a, cover = alerts(light)
    main_sites = sites[
        sites.coord_checked.isin(["yes", "image"]) & sites.shared_light.isna() & sites.lon.notna()
    ].index
    dates = light.dropna().groupby("site").date
    months = {s: np.sort(v.to_numpy()) for s, v in dates}
    enough = [
        r.site in months and np.sum(months[r.site] < np.datetime64(r.opens)) >= HISTORY
        for r in e.itertuples()
    ]
    print(
        "left out for too little light before the window:",
        e[e.counts & e.site.isin(main_sites) & ~np.array(enough)][["site", "event", "earliest"]]
        .to_string(index=False, header=False)
        .replace("\n", "; "),
    )
    e["counts"] &= np.array(enough)
    ours = e[e.counts & e.site.isin(main_sites)]
    starts = ours[ours.event == "start"]
    h = score("STARTS, main sample", a, starts, e, cover)
    stops = ours[(ours.event == "stop") & (ours.closes <= pd.Timestamp("2026-12-30"))]
    k = score("STOPS", a, stops, e, cover)
    home = h.site.map(sites.country) == "Australia"
    for label, pick in (
        ("new mines", h.fresh),
        ("restarts", ~h.fresh),
        ("Australia", home),
        ("elsewhere", ~home),
    ):
        g = h[pick]
        print(f"  {label:10} found {g.found.sum()}/{len(g)}  early {g.early.sum()}/{len(g)}")
    shared = sites[sites.shared_light.notna()].index
    score(
        "STARTS, shared light",
        a,
        e[e.counts & (e.event == "start") & e.site.isin(shared)],
        e,
        cover,
    )
    control = cover[cover.index.str.startswith("control_")]
    b = a[a.site.isin(control.index)]
    false, bright, years = quiet(b, e, control)
    print(
        f"\ncontrol sites {len(control)}: {false / years:.2f} alerts a year, "
        f"{bright / years:.2f} brighter, {years:.0f} years"
    )
    OUT.parent.mkdir(parents=True, exist_ok=True)
    pd.concat([h, k])[
        ["site", "event", "earliest", "latest", "known", "found", "early", "fresh"]
    ].to_csv(OUT, index=False)


if __name__ == "__main__":
    main()
