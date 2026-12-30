---
type: Site Feature
title: 'Pilgangoora: tsf-west'
description: Believed to be tailings (97%), 1.885 km2.
resource: https://github.com/drksci/romper/blob/2c67ae71b2aafcd20ce2a4812f07be7c6cc26fe6/data/plans/pilgangoora.geojson
tags:
- tailings
- lithium
status: draft
generated:
  by: romper/etl-1
x-romper-feature: pilgangoora/tsf-west@2026-09-30
x-romper-odds:
  tailings: 0.972
  pit: 0.01
  dump: 0.004
  water: 0.002
  works: 0.008
  ground: 0.004
x-romper-inference:
  model: claude-opus-5-6
  how: by eye in Claude Code
  images:
  - 2023Q1
  - 2024Q2
  - 2025Q3
  - 2026Q3
---

Part of [Pilgangoora](../../pilgangoora.md). Outline `pilgangoora/tsf-west@2026-09-30` in the survey plan.

# Conclusion

**Tailings, 97%.** The percentage is not calibrated.

# Reasoning

Walled rectangle. Bare ground in 2025Q3, pale fill and a pond by 2026Q3.

# Evidence

| Known from | Method | Found | Supports (log weight) |
|---|---|---|---|
| 2026-09-30 | activity | changed 0.287 | nothing |
| 2026-09-30 | height | height_m 1.0, points 315 | ground +0.5, works +0.5 |
| 2026-09-30 | reading | state filling, confidence 0.95 | tailings +4.6 |
| 2026-09-30 | surface | wet 0.228, swir 0.368, ndvi 0.036 | tailings +1.5, pit +0.5 |
| 2026-09-30 | texture | roughness 0.209 | pit +1.0, dump +0.5, works +0.7 |

# Assumptions

- Weights given to each kind of evidence are judgements, not calibrated.
- Lidar heights are measured from a 2011-2015 surface, so older features can read as flat.

# Inference

Read by claude-opus-5-6, by eye in Claude Code. Tokens and cost were not recorded.
