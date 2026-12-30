---
type: Site Feature
title: 'Bellevue: tsf'
description: Believed to be tailings (96%), 0.857 km2.
resource: https://github.com/drksci/romper/blob/2c67ae71b2aafcd20ce2a4812f07be7c6cc26fe6/data/plans/bellevue.geojson
tags:
- tailings
- gold
status: draft
generated:
  by: romper/etl-1
x-romper-feature: bellevue/tsf@2026-09-30
x-romper-odds:
  tailings: 0.962
  pit: 0.021
  dump: 0.006
  water: 0.002
  works: 0.006
  ground: 0.003
x-romper-inference:
  model: claude-opus-5-6
  how: by eye in Claude Code
  images:
  - 2023Q1
  - 2024Q2
  - 2025Q3
  - 2026Q3
---

Part of [Bellevue](../../bellevue.md). Outline `bellevue/tsf@2026-09-30` in the survey plan.

# Conclusion

**Tailings, 96%.** The percentage is not calibrated.

# Reasoning

Built around an old pit in 2024, then bright fill and ponds.

# Evidence

| Known from | Method | Found | Supports (log weight) |
|---|---|---|---|
| 2026-09-30 | activity | changed 0.38 | tailings +1.0, pit +1.0, dump +0.7 |
| 2026-09-30 | height | height_m 0.2, points 187 | ground +0.5, works +0.5 |
| 2026-09-30 | reading | state active, confidence 0.9 | tailings +3.8 |
| 2026-09-30 | surface | wet 0.122, swir 0.301, ndvi 0.072 | tailings +1.5, pit +0.5 |
| 2026-09-30 | texture | roughness 0.335 | pit +1.0, dump +0.5, works +0.7 |

# Assumptions

- Weights given to each kind of evidence are judgements, not calibrated.
- Lidar heights are measured from a 2011-2015 surface, so older features can read as flat.

# Inference

Read by claude-opus-5-6, by eye in Claude Code. Tokens and cost were not recorded.
