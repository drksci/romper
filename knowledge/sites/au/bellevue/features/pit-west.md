---
type: Site Feature
title: 'Bellevue: pit-west'
description: Believed to be pit (93%), 0.048 km2.
resource: https://github.com/drksci/romper/blob/2c67ae71b2aafcd20ce2a4812f07be7c6cc26fe6/data/plans/bellevue.geojson
tags:
- pit
- gold
status: draft
generated:
  by: romper/etl-1
x-romper-feature: bellevue/pit-west@2026-09-30
x-romper-odds:
  tailings: 0.033
  pit: 0.926
  dump: 0.012
  water: 0.007
  works: 0.015
  ground: 0.007
x-romper-inference:
  model: claude-opus-5-6
  how: by eye in Claude Code
  images:
  - 2023Q1
  - 2024Q2
  - 2025Q3
  - 2026Q3
---

Part of [Bellevue](../../bellevue.md). Outline `bellevue/pit-west@2026-09-30` in the survey plan.

# Conclusion

**Pit, 93%.** The percentage is not calibrated.

# Reasoning

Small, dark and unchanged. Probably flooded.

# Evidence

| Known from | Method | Found | Supports (log weight) |
|---|---|---|---|
| 2026-09-30 | activity | changed 0.083 | nothing |
| 2026-09-30 | reading | state idle, confidence 0.85 | pit +3.3 |
| 2026-09-30 | surface | wet 0.3, swir 0.198, ndvi -0.069 | tailings +1.5, pit +0.5 |
| 2026-09-30 | texture | roughness 0.597 | pit +1.0, dump +0.5, works +0.7 |

# Assumptions

- Weights given to each kind of evidence are judgements, not calibrated.
- Lidar heights are measured from a 2011-2015 surface, so older features can read as flat.

# Inference

Read by claude-opus-5-6, by eye in Claude Code. Tokens and cost were not recorded.
