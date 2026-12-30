# 4. Keep an evidence log, and calculate the site map from it

Status: accepted, 30 December 2026

## Context

Both backtests used fixed outlines with no record of why ground was labelled as it was. Mines change shape, and early labels can be wrong.

## Decision

Each site has one append-only log. An entry is an outline, a piece of evidence or a withdrawal, and names the entries it rests on. The site map is calculated from the log and never stored.

- **Versions:** the log can be replayed to any date or any entry. Data not yet available on that date is hidden.
- **Rival labels:** every feature carries odds for each label. Evidence shifts the odds.
- **Backtracking:** withdrawing an entry drops everything based on it. A withdrawal can itself be withdrawn.
- **Confidence:** repeats of one method are averaged. Confidence grows only when different methods agree.

Outlines come from a reader, which can be a person or a vision model. Both fill in the same JSON in `data/readings/`. An automatic outline finder was tried first and dropped, because it rarely passed 40% confidence in any label except bare ground.

## Height check, set before any heights were seen

The readings were committed before the lidar was looked at. They are compared with ICESat-2 heights above the 2011-2015 Copernicus surface, from passes in the last eight quarters.

| Label | Expected median height |
|---|---|
| Pit | -5 m or lower |
| Dump | +5 m or higher |
| Tailings | +2 m or higher |
| Works, water | Within 5 m of zero |

Features need at least five lidar points. Features read as idle or empty are left out, because they may be older than the reference surface or not yet filled. All results are published.

## Consequences

The weights given to each measurement are judgements, not calibrated values. Stated confidence should not be read as a tested probability until enough features have been checked against an independent source.
