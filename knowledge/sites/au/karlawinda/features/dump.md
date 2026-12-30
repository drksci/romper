---
type: Site Feature
title: 'Karlawinda: dump'
description: Believed to be dump (96%), 0.91 km2.
resource: https://github.com/drksci/romper/blob/2c67ae71b2aafcd20ce2a4812f07be7c6cc26fe6/data/plans/karlawinda.geojson
tags:
- dump
- gold
status: draft
generated:
  by: romper/etl-1
x-romper-feature: karlawinda/dump@2026-09-30
x-romper-odds:
  tailings: 0.02
  pit: 0.002
  dump: 0.957
  water: 0.005
  works: 0.015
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

Part of [Karlawinda](../../karlawinda.md). Outline `karlawinda/dump@2026-09-30` in the survey plan.

# Conclusion

**Dump, 96%.** The percentage is not calibrated.

# Reasoning

Dark rock built up from 2024 against the dam.

# Evidence

| Known from | Method | Found | Supports (log weight) |
|---|---|---|---|
| 2026-09-30 | activity | changed 0.25 | nothing |
| 2026-09-30 | height | height_m 20.9, points 227 | tailings +1.5, dump +1.5, pit -2.0, ground -2.0 |
| 2026-09-30 | reading | state active, confidence 0.85 | dump +3.3 |
| 2026-09-30 | surface | wet 0.0, swir 0.265, ndvi 0.034 | ground +0.5, works +0.5 |
| 2026-09-30 | texture | roughness 0.404 | pit +1.0, dump +0.5, works +0.7 |

# Assumptions

- Weights given to each kind of evidence are judgements, not calibrated.
- Lidar heights are measured from a 2011-2015 surface, so older features can read as flat.

# Inference

Read by claude-opus-5-6, by eye in Claude Code. Tokens and cost were not recorded.
