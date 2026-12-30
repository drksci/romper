---
type: Site Feature
title: 'Kathleen Valley: pit-slot'
description: Believed to be pit (83%), 0.043 km2.
resource: https://github.com/drksci/romper/blob/7027461ece439b4bfb4cf7f7707e739739a434ee/data/plans/kathleen_valley.geojson
tags:
- pit
- lithium
status: draft
generated:
  by: romper/etl-1
x-romper-feature: kathleen_valley/pit-slot@2026-09-30
x-romper-odds:
  tailings: 0.02
  pit: 0.826
  dump: 0.033
  water: 0.02
  works: 0.067
  ground: 0.033
x-romper-inference:
  model: claude-opus-5-6
  how: by eye in Claude Code
  images:
  - 2023Q1
  - 2024Q2
  - 2025Q3
  - 2026Q3
---

Part of [Kathleen Valley](../../kathleen_valley.md). Outline `kathleen_valley/pit-slot@2026-09-30` in the survey plan.

# Conclusion

**Pit, 83%.** The percentage is not calibrated.

# Reasoning

Narrow dark cut.

# Evidence

| Known from | Method | Found | Supports (log weight) |
|---|---|---|---|
| 2026-09-30 | activity | changed 0.192 | nothing |
| 2026-09-30 | reading | state idle, confidence 0.75 | pit +2.7 |
| 2026-09-30 | surface | wet 0.0, swir 0.267, ndvi 0.075 | ground +0.5, works +0.5 |
| 2026-09-30 | texture | roughness 0.349 | pit +1.0, dump +0.5, works +0.7 |

# Assumptions

- Weights given to each kind of evidence are judgements, not calibrated.
- Lidar heights are measured from a 2011-2015 surface, so older features can read as flat.

# Inference

Read by claude-opus-5-6, by eye in Claude Code. Tokens and cost were not recorded.
