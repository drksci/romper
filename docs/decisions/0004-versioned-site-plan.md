# 4. Keep one versioned survey plan per site

Status: accepted, 30 December 2026

## Context

Both backtests used fixed outlines with no record of why ground was labelled as it was. Mines change shape, and early labels can be wrong.

## Decision

Each site has one survey plan, a GeoJSON file in `data/plans/`. It is the only saved state. Imagery and lidar feed into it, and measurements and forecasts read from it.

Each feature in the plan is one outline. It holds odds for every label and the evidence behind them.

- **Versions, branches and undo** come from Git. A rival interpretation is a branch. Reverting a commit undoes a step, and the commit message says why.
- **Dates in the file** say when data became available. Git cannot know this, and backtests need it so that they do not use later data.
- **Backtracking:** removing an outline removes its evidence and brings back the outlines it replaced.
- **Confidence:** repeats of one method are averaged. Confidence grows only when different methods agree.

Outlines come from a reader, which can be a person or a vision model. Both fill in the same JSON, which `romper read` adds to the plan.

## Options considered

- **An append-only evidence log, with the map calculated from it.** Built first, then dropped. It repeated what Git already does, and the map itself could not be opened in mapping software.
- **An automatic outline finder.** Tried and dropped. It rarely passed 40% confidence in any label except bare ground.
- **[Kart](https://kartproject.org), Git-style versioning for survey data.** Worth another look when there are large surfaces or several editors.

Height surfaces and lidar points are too large for Git. They stay outside it for now, and the plan holds the heights measured from them.

## Height check, set before any heights were seen

The [readings](https://github.com/drksci/romper/tree/ce7ca61/data/readings) were committed before the lidar was looked at. They are compared with ICESat-2 heights above the 2011-2015 Copernicus surface, from passes in the last eight quarters.

| Label | Expected median height |
|---|---|
| Pit | -5 m or lower |
| Dump | +5 m or higher |
| Tailings | +2 m or higher |
| Works, water | Within 5 m of zero |

Features need at least five lidar points. Features read as idle or empty are left out, because they may be older than the reference surface or not yet filled. All results are published.

### Outcome

11 of 15 tested features agreed. Three more had lidar points but were left out as idle or empty. See [findings](../index.md#site-plans). The table can be rebuilt with `scripts/height_check.py`.

## Consequences

The weights given to each measurement are judgements, not calibrated values. Stated confidence should not be read as a tested probability until enough features have been checked against an independent source.
