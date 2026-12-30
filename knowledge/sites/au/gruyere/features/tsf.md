---
type: Site Feature
title: 'Gruyere: tsf'
description: Believed to be tailings (100%), 2.405 km2.
resource: https://github.com/drksci/romper/blob/2c67ae71b2aafcd20ce2a4812f07be7c6cc26fe6/data/plans/gruyere.geojson
tags:
- tailings
- gold
status: draft
generated:
  by: romper/etl-1
x-romper-feature: gruyere/tsf@2026-09-30
x-romper-odds:
  tailings: 0.998
  pit: 0.0
  dump: 0.002
  water: 0.0
  works: 0.0
  ground: 0.0
x-romper-inference:
  model: claude-opus-5-6
  how: by eye in Claude Code
  images:
  - 2023Q1
  - 2024Q2
  - 2025Q3
  - 2026Q3
---

Part of [Gruyere](../../gruyere.md). Outline `gruyere/tsf@2026-09-30` in the survey plan.

# Conclusion

**Tailings, 100%.** The percentage is not calibrated.

# Reasoning

Round cell, central decant and pond.

# Evidence

| Known from | Method | Found | Supports (log weight) |
|---|---|---|---|
| 2026-09-30 | activity | changed 0.562 | tailings +1.0, pit +1.0, dump +0.7 |
| 2026-09-30 | height | height_m 14.6, points 165 | tailings +1.5, dump +1.5, pit -2.0, ground -2.0 |
| 2026-09-30 | reading | state active, confidence 0.97 | tailings +5.1 |
| 2026-09-30 | surface | wet 0.043, swir 0.232, ndvi 0.014 | tailings +1.5, pit +0.5 |
| 2026-09-30 | texture | roughness 0.29 | pit +1.0, dump +0.5, works +0.7 |

# Assumptions

- Weights given to each kind of evidence are judgements, not calibrated.
- Lidar heights are measured from a 2011-2015 surface, so older features can read as flat.

# Inference

Read by claude-opus-5-6, by eye in Claude Code. Tokens and cost were not recorded.
