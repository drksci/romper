---
type: Site Feature
title: 'Bellevue: ponds-north'
description: Believed to be water (46%), 0.181 km2.
resource: https://github.com/drksci/romper/blob/2c67ae71b2aafcd20ce2a4812f07be7c6cc26fe6/data/plans/bellevue.geojson
tags:
- water
- gold
status: draft
generated:
  by: romper/etl-1
x-romper-feature: bellevue/ponds-north@2026-09-30
x-romper-odds:
  tailings: 0.2
  pit: 0.2
  dump: 0.054
  water: 0.465
  works: 0.054
  ground: 0.027
x-romper-inference:
  model: claude-opus-5-6
  how: by eye in Claude Code
  images:
  - 2023Q1
  - 2024Q2
  - 2025Q3
  - 2026Q3
---

Part of [Bellevue](../../bellevue.md). Outline `bellevue/ponds-north@2026-09-30` in the survey plan.

# Conclusion

**Water, 46%.** The percentage is not calibrated.

# Reasoning

Row of ponds that dry in turn.

# Evidence

| Known from | Method | Found | Supports (log weight) |
|---|---|---|---|
| 2026-09-30 | activity | changed 0.474 | tailings +1.0, pit +1.0, dump +0.7 |
| 2026-09-30 | height | height_m -0.1, points 363 | ground +0.5, works +0.5 |
| 2026-09-30 | reading | state active, confidence 0.85 | water +3.3 |
| 2026-09-30 | surface | wet 0.209, swir 0.277, ndvi 0.029 | tailings +1.5, pit +0.5 |
| 2026-09-30 | texture | roughness 0.27 | pit +1.0, dump +0.5, works +0.7 |

# Assumptions

- Weights given to each kind of evidence are judgements, not calibrated.
- Lidar heights are measured from a 2011-2015 surface, so older features can read as flat.

# Inference

Read by claude-opus-5-6, by eye in Claude Code. Tokens and cost were not recorded.
