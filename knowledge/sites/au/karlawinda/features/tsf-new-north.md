---
type: Site Feature
title: 'Karlawinda: tsf-new-north'
description: Believed to be tailings (77%), 0.864 km2.
resource: https://github.com/drksci/romper/blob/2c67ae71b2aafcd20ce2a4812f07be7c6cc26fe6/data/plans/karlawinda.geojson
tags:
- tailings
- gold
status: draft
generated:
  by: romper/etl-1
x-romper-feature: karlawinda/tsf-new-north@2026-09-30
x-romper-odds:
  tailings: 0.767
  pit: 0.019
  dump: 0.019
  water: 0.038
  works: 0.052
  ground: 0.104
x-romper-inference:
  model: claude-opus-5-6
  how: by eye in Claude Code
  images:
  - 2023Q1
  - 2024Q2
  - 2025Q3
  - 2026Q3
---

Part of [Karlawinda](../../karlawinda.md). Outline `karlawinda/tsf-new-north@2026-09-30` in the survey plan.

# Conclusion

**Tailings, 77%.** The percentage is not calibrated.

# Reasoning

New walled cell with a decant ring, no fill yet.

# Evidence

| Known from | Method | Found | Supports (log weight) |
|---|---|---|---|
| 2026-09-30 | activity | changed 0.29 | nothing |
| 2026-09-30 | height | height_m 0.1, points 115 | ground +0.5, works +0.5 |
| 2026-09-30 | reading | state empty, confidence 0.8 | tailings +3.0 |
| 2026-09-30 | surface | wet 0.0, swir 0.46, ndvi 0.084 | ground +0.5, works +0.5 |
| 2026-09-30 | texture | roughness 0.118 | tailings +0.7, ground +0.7, water +0.7 |

# Assumptions

- Weights given to each kind of evidence are judgements, not calibrated.
- Lidar heights are measured from a 2011-2015 surface, so older features can read as flat.

# Inference

Read by claude-opus-5-6, by eye in Claude Code. Tokens and cost were not recorded.
