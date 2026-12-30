---
type: Site Feature
title: 'Kathleen Valley: tsf'
description: Believed to be tailings (98%), 0.86 km2.
resource: https://github.com/drksci/romper/blob/7027461ece439b4bfb4cf7f7707e739739a434ee/data/plans/kathleen_valley.geojson
tags:
- tailings
- lithium
status: draft
generated:
  by: romper/etl-1
x-romper-feature: kathleen_valley/tsf@2026-09-30
x-romper-odds:
  tailings: 0.983
  pit: 0.01
  dump: 0.003
  water: 0.001
  works: 0.002
  ground: 0.001
x-romper-inference:
  model: claude-opus-5-6
  how: by eye in Claude Code
  images:
  - 2023Q1
  - 2024Q2
  - 2025Q3
  - 2026Q3
---

Part of [Kathleen Valley](../../kathleen_valley.md). Outline `kathleen_valley/tsf@2026-09-30` in the survey plan.

# Conclusion

**Tailings, 98%.** The percentage is not calibrated.

# Reasoning

Two walled cells. North filled first, pond moved south by 2026Q3.

# Evidence

| Known from | Method | Found | Supports (log weight) |
|---|---|---|---|
| 2026-09-30 | activity | changed 0.503 | tailings +1.0, pit +1.0, dump +0.7 |
| 2026-09-30 | reading | state active, confidence 0.95 | tailings +4.6 |
| 2026-09-30 | surface | wet 0.306, swir 0.256, ndvi -0.085 | tailings +1.5, pit +0.5 |
| 2026-09-30 | texture | roughness 0.625 | pit +1.0, dump +0.5, works +0.7 |

# Assumptions

- Weights given to each kind of evidence are judgements, not calibrated.
- Lidar heights are measured from a 2011-2015 surface, so older features can read as flat.

# Inference

Read by claude-opus-5-6, by eye in Claude Code. Tokens and cost were not recorded.
