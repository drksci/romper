---
type: Site Feature
title: 'Pilgangoora: tsf-north'
description: Believed to be tailings (99%), 0.792 km2.
resource: https://github.com/drksci/romper/blob/2c67ae71b2aafcd20ce2a4812f07be7c6cc26fe6/data/plans/pilgangoora.geojson
tags:
- tailings
- lithium
status: draft
generated:
  by: romper/etl-1
x-romper-feature: pilgangoora/tsf-north@2026-09-30
x-romper-odds:
  tailings: 0.99
  pit: 0.0
  dump: 0.008
  water: 0.001
  works: 0.001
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

Part of [Pilgangoora](../../pilgangoora.md). Outline `pilgangoora/tsf-north@2026-09-30` in the survey plan.

# Conclusion

**Tailings, 99%.** The percentage is not calibrated.

# Reasoning

Two walled cells. The pond alternates between them, then is gone in 2026Q3.

# Evidence

| Known from | Method | Found | Supports (log weight) |
|---|---|---|---|
| 2026-09-30 | activity | changed 0.602 | tailings +1.0, pit +1.0, dump +0.7 |
| 2026-09-30 | height | height_m 17.4, points 137 | tailings +1.5, dump +1.5, pit -2.0, ground -2.0 |
| 2026-09-30 | reading | state drying, confidence 0.95 | tailings +4.6 |
| 2026-09-30 | surface | wet 0.0, swir 0.409, ndvi 0.03 | ground +0.5, works +0.5 |
| 2026-09-30 | texture | roughness 0.171 | nothing |

# Assumptions

- Weights given to each kind of evidence are judgements, not calibrated.
- Lidar heights are measured from a 2011-2015 surface, so older features can read as flat.

# Inference

Read by claude-opus-5-6, by eye in Claude Code. Tokens and cost were not recorded.
