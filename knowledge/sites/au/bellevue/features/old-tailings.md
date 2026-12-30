---
type: Site Feature
title: 'Bellevue: old-tailings'
description: Believed to be tailings (76%), 0.202 km2.
resource: https://github.com/drksci/romper/blob/2c67ae71b2aafcd20ce2a4812f07be7c6cc26fe6/data/plans/bellevue.geojson
tags:
- tailings
- gold
status: draft
generated:
  by: romper/etl-1
x-romper-feature: bellevue/old-tailings@2026-09-30
x-romper-odds:
  tailings: 0.757
  pit: 0.152
  dump: 0.041
  water: 0.012
  works: 0.025
  ground: 0.012
x-romper-inference:
  model: claude-opus-5-6
  how: by eye in Claude Code
  images:
  - 2023Q1
  - 2024Q2
  - 2025Q3
  - 2026Q3
---

Part of [Bellevue](../../bellevue.md). Outline `bellevue/old-tailings@2026-09-30` in the survey plan.

# Conclusion

**Tailings, 76%.** The percentage is not calibrated.

# Reasoning

Turquoise lake bed below old workings. Could be natural.

# Evidence

| Known from | Method | Found | Supports (log weight) |
|---|---|---|---|
| 2026-09-30 | activity | changed 0.608 | tailings +1.0, pit +1.0, dump +0.7 |
| 2026-09-30 | reading | state idle, confidence 0.5 | tailings +1.6 |
| 2026-09-30 | surface | wet 0.401, swir 0.196, ndvi 0.066 | tailings +1.5, pit +0.5 |
| 2026-09-30 | texture | roughness 0.456 | pit +1.0, dump +0.5, works +0.7 |

# Assumptions

- Weights given to each kind of evidence are judgements, not calibrated.
- Lidar heights are measured from a 2011-2015 surface, so older features can read as flat.

# Inference

Read by claude-opus-5-6, by eye in Claude Code. Tokens and cost were not recorded.
