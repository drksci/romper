---
type: Site Feature
title: 'Gruyere: dump-west'
description: Believed to be dump (99%), 1.713 km2.
resource: https://github.com/drksci/romper/blob/2c67ae71b2aafcd20ce2a4812f07be7c6cc26fe6/data/plans/gruyere.geojson
tags:
- dump
- gold
status: draft
generated:
  by: romper/etl-1
x-romper-feature: gruyere/dump-west@2026-09-30
x-romper-odds:
  tailings: 0.009
  pit: 0.001
  dump: 0.988
  water: 0.001
  works: 0.002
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

Part of [Gruyere](../../gruyere.md). Outline `gruyere/dump-west@2026-09-30` in the survey plan.

# Conclusion

**Dump, 99%.** The percentage is not calibrated.

# Reasoning

Dark rock spreading west and south since 2024.

# Evidence

| Known from | Method | Found | Supports (log weight) |
|---|---|---|---|
| 2026-09-30 | activity | changed 0.348 | tailings +1.0, pit +1.0, dump +0.7 |
| 2026-09-30 | height | height_m 27.4, points 274 | tailings +1.5, dump +1.5, pit -2.0, ground -2.0 |
| 2026-09-30 | reading | state active, confidence 0.95 | dump +4.6 |
| 2026-09-30 | surface | wet 0.0, swir 0.205, ndvi 0.027 | ground +0.5, works +0.5 |
| 2026-09-30 | texture | roughness 0.393 | pit +1.0, dump +0.5, works +0.7 |

# Assumptions

- Weights given to each kind of evidence are judgements, not calibrated.
- Lidar heights are measured from a 2011-2015 surface, so older features can read as flat.

# Inference

Read by claude-opus-5-6, by eye in Claude Code. Tokens and cost were not recorded.
