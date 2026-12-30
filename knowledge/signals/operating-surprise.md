---
type: Signal
title: Operating surprise
description: Change in attributable ore milled from the quarter before.
resource: operating-surprise.csv
generated:
  by: romper/etl-1
---

38 rows in [operating-surprise.csv](operating-surprise.csv).

# Schema

| Column | Meaning |
|---|---|
| `known_at` | Day the figure could first have been used. It can be late but never early |
| `entity` | Listed company, as in [entities](/entities/index.md) |
| `period` | Quarter the figure describes |
| `value` | Change from the quarter before, 0.05 is 5% |
| `method` | How the value was made |
| `source` | Report the figure came from |

Every signal uses these columns, whether it comes from reports, imagery or lidar. Quarters
whose publication date is not confirmed are left out.
