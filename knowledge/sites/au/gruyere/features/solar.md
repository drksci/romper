---
type: Site Feature
title: 'Gruyere: solar'
description: Believed to be works (71%), 0.307 km2.
resource: https://github.com/drksci/romper/blob/2c67ae71b2aafcd20ce2a4812f07be7c6cc26fe6/data/plans/gruyere.geojson
tags:
- works
- gold
status: draft
generated:
  by: romper/etl-1
x-romper-feature: gruyere/solar@2026-09-30
x-romper-odds:
  tailings: 0.019
  pit: 0.01
  dump: 0.01
  water: 0.019
  works: 0.708
  ground: 0.234
x-romper-inference:
  model: claude-opus-5-6
  how: by eye in Claude Code
  images:
  - 2023Q1
  - 2024Q2
  - 2025Q3
  - 2026Q3
---

Part of [Gruyere](../../gruyere.md). Outline `gruyere/solar@2026-09-30` in the survey plan.

# Conclusion

**Works, 71%.** The percentage is not calibrated.

# Reasoning

Exact rectangle of even colour.

# Evidence

| Known from | Method | Found | Supports (log weight) |
|---|---|---|---|
| 2026-09-30 | activity | changed 0.004 | ground +2.0 |
| 2026-09-30 | reading | state active, confidence 0.9 | works +3.8 |
| 2026-09-30 | surface | wet 0.0, swir 0.381, ndvi 0.098 | ground +0.5, works +0.5 |
| 2026-09-30 | texture | roughness 0.038 | tailings +0.7, ground +0.7, water +0.7 |

# Assumptions

- Weights given to each kind of evidence are judgements, not calibrated.
- Lidar heights are measured from a 2011-2015 surface, so older features can read as flat.

# Inference

Read by claude-opus-5-6, by eye in Claude Code. Tokens and cost were not recorded.
