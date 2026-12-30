---
type: Site Feature
title: 'Gruyere: pit-main'
description: Believed to be pit (99%), 1.153 km2.
resource: https://github.com/drksci/romper/blob/2c67ae71b2aafcd20ce2a4812f07be7c6cc26fe6/data/plans/gruyere.geojson
tags:
- pit
- gold
status: draft
generated:
  by: romper/etl-1
x-romper-feature: gruyere/pit-main@2026-09-30
x-romper-odds:
  tailings: 0.002
  pit: 0.99
  dump: 0.003
  water: 0.001
  works: 0.003
  ground: 0.001
x-romper-inference:
  model: claude-opus-5-6
  how: by eye in Claude Code
  images:
  - 2023Q1
  - 2024Q2
  - 2025Q3
  - 2026Q3
---

Part of [Gruyere](../../gruyere.md). Outline `gruyere/pit-main@2026-09-30` in the survey plan.

# Conclusion

**Pit, 99%.** The percentage is not calibrated.

# Reasoning

Large benched hole that widens each year.

# Evidence

| Known from | Method | Found | Supports (log weight) |
|---|---|---|---|
| 2026-09-30 | activity | changed 0.583 | tailings +1.0, pit +1.0, dump +0.7 |
| 2026-09-30 | reading | state active, confidence 0.97 | pit +5.1 |
| 2026-09-30 | surface | wet 0.0, swir 0.249, ndvi 0.047 | ground +0.5, works +0.5 |
| 2026-09-30 | texture | roughness 0.428 | pit +1.0, dump +0.5, works +0.7 |

# Assumptions

- Weights given to each kind of evidence are judgements, not calibrated.
- Lidar heights are measured from a 2011-2015 surface, so older features can read as flat.

# Inference

Read by claude-opus-5-6, by eye in Claude Code. Tokens and cost were not recorded.
