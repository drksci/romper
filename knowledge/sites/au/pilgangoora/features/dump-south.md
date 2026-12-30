---
type: Site Feature
title: 'Pilgangoora: dump-south'
description: Believed to be dump (90%), 0.707 km2.
resource: https://github.com/drksci/romper/blob/2c67ae71b2aafcd20ce2a4812f07be7c6cc26fe6/data/plans/pilgangoora.geojson
tags:
- dump
- lithium
status: draft
generated:
  by: romper/etl-1
x-romper-feature: pilgangoora/dump-south@2026-09-30
x-romper-odds:
  tailings: 0.06
  pit: 0.002
  dump: 0.9
  water: 0.013
  works: 0.022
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

Part of [Pilgangoora](../../pilgangoora.md). Outline `pilgangoora/dump-south@2026-09-30` in the survey plan.

# Conclusion

**Dump, 90%.** The percentage is not calibrated.

# Reasoning

Terraced block with haul roads on top.

# Evidence

| Known from | Method | Found | Supports (log weight) |
|---|---|---|---|
| 2026-09-30 | activity | changed 0.19 | nothing |
| 2026-09-30 | height | height_m 19.5, points 125 | tailings +1.5, dump +1.5, pit -2.0, ground -2.0 |
| 2026-09-30 | reading | state active, confidence 0.75 | dump +2.7 |
| 2026-09-30 | surface | wet 0.0, swir 0.347, ndvi 0.03 | ground +0.5, works +0.5 |
| 2026-09-30 | texture | roughness 0.187 | nothing |

# Assumptions

- Weights given to each kind of evidence are judgements, not calibrated.
- Lidar heights are measured from a 2011-2015 surface, so older features can read as flat.

# Inference

Read by claude-opus-5-6, by eye in Claude Code. Tokens and cost were not recorded.
