---
type: Site Feature
title: 'Gruyere: plant'
description: Believed to be works (88%), 0.56 km2.
resource: https://github.com/drksci/romper/blob/2c67ae71b2aafcd20ce2a4812f07be7c6cc26fe6/data/plans/gruyere.geojson
tags:
- works
- gold
status: draft
generated:
  by: romper/etl-1
x-romper-feature: gruyere/plant@2026-09-30
x-romper-odds:
  tailings: 0.043
  pit: 0.043
  dump: 0.016
  water: 0.01
  works: 0.878
  ground: 0.01
x-romper-inference:
  model: claude-opus-5-6
  how: by eye in Claude Code
  images:
  - 2023Q1
  - 2024Q2
  - 2025Q3
  - 2026Q3
---

Part of [Gruyere](../../gruyere.md). Outline `gruyere/plant@2026-09-30` in the survey plan.

# Conclusion

**Works, 88%.** The percentage is not calibrated.

# Reasoning

Buildings and lined ponds.

# Evidence

| Known from | Method | Found | Supports (log weight) |
|---|---|---|---|
| 2026-09-30 | activity | changed 0.158 | nothing |
| 2026-09-30 | reading | state active, confidence 0.9 | works +3.8 |
| 2026-09-30 | surface | wet 0.039, swir 0.329, ndvi 0.044 | tailings +1.5, pit +0.5 |
| 2026-09-30 | texture | roughness 0.236 | pit +1.0, dump +0.5, works +0.7 |

# Assumptions

- Weights given to each kind of evidence are judgements, not calibrated.
- Lidar heights are measured from a 2011-2015 surface, so older features can read as flat.

# Inference

Read by claude-opus-5-6, by eye in Claude Code. Tokens and cost were not recorded.
