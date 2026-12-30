---
type: Site Feature
title: 'Bellevue: pond-east'
description: Believed to be water (94%), 0.299 km2.
resource: https://github.com/drksci/romper/blob/2c67ae71b2aafcd20ce2a4812f07be7c6cc26fe6/data/plans/bellevue.geojson
tags:
- water
- gold
status: draft
generated:
  by: romper/etl-1
x-romper-feature: bellevue/pond-east@2026-09-30
x-romper-odds:
  tailings: 0.013
  pit: 0.021
  dump: 0.009
  water: 0.943
  works: 0.009
  ground: 0.005
x-romper-inference:
  model: claude-opus-5-6
  how: by eye in Claude Code
  images:
  - 2023Q1
  - 2024Q2
  - 2025Q3
  - 2026Q3
---

Part of [Bellevue](../../bellevue.md). Outline `bellevue/pond-east@2026-09-30` in the survey plan.

# Conclusion

**Water, 94%.** The percentage is not calibrated.

# Reasoning

Dark lined pond that shrinks to pale salt.

# Evidence

| Known from | Method | Found | Supports (log weight) |
|---|---|---|---|
| 2026-09-30 | activity | changed 0.8 | tailings +1.0, pit +1.0, dump +0.7 |
| 2026-09-30 | height | height_m 1.3, points 293 | ground +0.5, works +0.5 |
| 2026-09-30 | reading | state active, confidence 0.9 | water +3.8 |
| 2026-09-30 | surface | wet 0.941, swir 0.053, ndvi -0.489 | water +2.0, tailings +0.5 |
| 2026-09-30 | texture | roughness 1.181 | pit +1.0, dump +0.5, works +0.7 |

# Assumptions

- Weights given to each kind of evidence are judgements, not calibrated.
- Lidar heights are measured from a 2011-2015 surface, so older features can read as flat.

# Inference

Read by claude-opus-5-6, by eye in Claude Code. Tokens and cost were not recorded.
