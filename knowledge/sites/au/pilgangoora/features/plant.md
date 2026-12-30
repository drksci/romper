---
type: Site Feature
title: 'Pilgangoora: plant'
description: Believed to be works (92%), 0.6 km2.
resource: https://github.com/drksci/romper/blob/2c67ae71b2aafcd20ce2a4812f07be7c6cc26fe6/data/plans/pilgangoora.geojson
tags:
- works
- lithium
status: draft
generated:
  by: romper/etl-1
x-romper-feature: pilgangoora/plant@2026-09-30
x-romper-odds:
  tailings: 0.028
  pit: 0.028
  dump: 0.01
  water: 0.006
  works: 0.919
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

Part of [Pilgangoora](../../pilgangoora.md). Outline `pilgangoora/plant@2026-09-30` in the survey plan.

# Conclusion

**Works, 92%.** The percentage is not calibrated.

# Reasoning

Small regular buildings and lined ponds.

# Evidence

| Known from | Method | Found | Supports (log weight) |
|---|---|---|---|
| 2026-09-30 | activity | changed 0.256 | nothing |
| 2026-09-30 | height | height_m 0.6, points 88 | ground +0.5, works +0.5 |
| 2026-09-30 | reading | state active, confidence 0.9 | works +3.8 |
| 2026-09-30 | surface | wet 0.034, swir 0.387, ndvi 0.047 | tailings +1.5, pit +0.5 |
| 2026-09-30 | texture | roughness 0.243 | pit +1.0, dump +0.5, works +0.7 |

# Assumptions

- Weights given to each kind of evidence are judgements, not calibrated.
- Lidar heights are measured from a 2011-2015 surface, so older features can read as flat.

# Inference

Read by claude-opus-5-6, by eye in Claude Code. Tokens and cost were not recorded.
