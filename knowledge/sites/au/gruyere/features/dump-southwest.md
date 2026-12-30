---
type: Site Feature
title: 'Gruyere: dump-southwest'
description: Believed to be dump (92%), 0.405 km2.
resource: https://github.com/drksci/romper/blob/2c67ae71b2aafcd20ce2a4812f07be7c6cc26fe6/data/plans/gruyere.geojson
tags:
- dump
- gold
status: draft
generated:
  by: romper/etl-1
x-romper-feature: gruyere/dump-southwest@2026-09-30
x-romper-odds:
  tailings: 0.037
  pit: 0.003
  dump: 0.922
  water: 0.008
  works: 0.028
  ground: 0.002
x-romper-inference:
  model: claude-opus-5-6
  how: by eye in Claude Code
  images:
  - 2023Q1
  - 2024Q2
  - 2025Q3
  - 2026Q3
---

Part of [Gruyere](../../gruyere.md). Outline `gruyere/dump-southwest@2026-09-30` in the survey plan.

# Conclusion

**Dump, 92%.** The percentage is not calibrated.

# Reasoning

Terraced rock, little change.

# Evidence

| Known from | Method | Found | Supports (log weight) |
|---|---|---|---|
| 2026-09-30 | activity | changed 0.12 | nothing |
| 2026-09-30 | height | height_m 33.3, points 46 | tailings +1.5, dump +1.5, pit -2.0, ground -2.0 |
| 2026-09-30 | reading | state idle, confidence 0.75 | dump +2.7 |
| 2026-09-30 | surface | wet 0.0, swir 0.283, ndvi 0.095 | ground +0.5, works +0.5 |
| 2026-09-30 | texture | roughness 0.287 | pit +1.0, dump +0.5, works +0.7 |

# Assumptions

- Weights given to each kind of evidence are judgements, not calibrated.
- Lidar heights are measured from a 2011-2015 surface, so older features can read as flat.

# Inference

Read by claude-opus-5-6, by eye in Claude Code. Tokens and cost were not recorded.
