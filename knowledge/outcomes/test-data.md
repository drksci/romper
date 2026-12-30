---
type: Test Outcomes
title: Test data
description: What really happened, used to score methods.
generated:
  by: romper/etl-1
---

The trader scores [site alerts](/signals/site-alerts.md) against these.

| Table | Holds |
|---|---|
| [events.csv](events.csv) | 31 dated starts and stops, for gate 1 |
| [surprises.csv](surprises.csv) | 11 quarters, 3 surprises, for gate 2 |
| [coverage.csv](coverage.csv) | When each method was watching each site |

A quarter is listed only if its first report date is known. `freeze` is the last trading day
before that report, and later alerts are not counted. A surprise is a change of 10% or more
from the quarter before.
