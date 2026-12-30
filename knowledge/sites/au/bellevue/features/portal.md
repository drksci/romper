---
type: Site Feature
title: 'Bellevue: portal'
description: Believed to be pit (84%), 0.065 km2.
resource: https://github.com/drksci/romper/blob/2c67ae71b2aafcd20ce2a4812f07be7c6cc26fe6/data/plans/bellevue.geojson
tags:
- pit
- gold
status: draft
generated:
  by: romper/etl-1
x-romper-feature: bellevue/portal@2026-09-30
x-romper-odds:
  tailings: 0.072
  pit: 0.838
  dump: 0.026
  water: 0.016
  works: 0.032
  ground: 0.016
x-romper-inference:
  model: claude-opus-5-6
  how: by eye in Claude Code
  images:
  - 2023Q1
  - 2024Q2
  - 2025Q3
  - 2026Q3
---

Part of [Bellevue](../../bellevue.md). Outline `bellevue/portal@2026-09-30` in the survey plan.

# Conclusion

**Pit, 84%.** The percentage is not calibrated.

# Reasoning

Dark hollow next to the plant.

# Evidence

| Known from | Method | Found | Supports (log weight) |
|---|---|---|---|
| 2026-09-30 | activity | changed 0.119 | nothing |
| 2026-09-30 | reading | state active, confidence 0.7 | pit +2.5 |
| 2026-09-30 | surface | wet 0.274, swir 0.153, ndvi -0.084 | tailings +1.5, pit +0.5 |
| 2026-09-30 | texture | roughness 0.588 | pit +1.0, dump +0.5, works +0.7 |

# Assumptions

- Weights given to each kind of evidence are judgements, not calibrated.
- Lidar heights are measured from a 2011-2015 surface, so older features can read as flat.

# Inference

Read by claude-opus-5-6, by eye in Claude Code. Tokens and cost were not recorded.
