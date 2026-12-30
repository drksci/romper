---
type: Site Feature
title: 'Kathleen Valley: plant'
description: Believed to be works (89%), 0.48 km2.
resource: https://github.com/drksci/romper/blob/7027461ece439b4bfb4cf7f7707e739739a434ee/data/plans/kathleen_valley.geojson
tags:
- works
- lithium
status: draft
generated:
  by: romper/etl-1
x-romper-feature: kathleen_valley/plant@2026-09-30
x-romper-odds:
  tailings: 0.019
  pit: 0.019
  dump: 0.019
  water: 0.019
  works: 0.892
  ground: 0.031
x-romper-inference:
  model: claude-opus-5-6
  how: by eye in Claude Code
  images:
  - 2023Q1
  - 2024Q2
  - 2025Q3
  - 2026Q3
---

Part of [Kathleen Valley](../../kathleen_valley.md). Outline `kathleen_valley/plant@2026-09-30` in the survey plan.

# Conclusion

**Works, 89%.** The percentage is not calibrated.

# Reasoning

Buildings and laydown areas.

# Evidence

| Known from | Method | Found | Supports (log weight) |
|---|---|---|---|
| 2026-09-30 | activity | changed 0.243 | nothing |
| 2026-09-30 | reading | state active, confidence 0.85 | works +3.3 |
| 2026-09-30 | surface | wet 0.008, swir 0.395, ndvi 0.073 | ground +0.5, works +0.5 |
| 2026-09-30 | texture | roughness 0.166 | nothing |

# Assumptions

- Weights given to each kind of evidence are judgements, not calibrated.
- Lidar heights are measured from a 2011-2015 surface, so older features can read as flat.

# Inference

Read by claude-opus-5-6, by eye in Claude Code. Tokens and cost were not recorded.
