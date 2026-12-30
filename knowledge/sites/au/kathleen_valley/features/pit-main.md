---
type: Site Feature
title: 'Kathleen Valley: pit-main'
description: Believed to be pit (97%), 0.154 km2.
resource: https://github.com/drksci/romper/blob/7027461ece439b4bfb4cf7f7707e739739a434ee/data/plans/kathleen_valley.geojson
tags:
- pit
- lithium
status: draft
generated:
  by: romper/etl-1
x-romper-feature: kathleen_valley/pit-main@2026-09-30
x-romper-odds:
  tailings: 0.008
  pit: 0.965
  dump: 0.01
  water: 0.003
  works: 0.01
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

Part of [Kathleen Valley](../../kathleen_valley.md). Outline `kathleen_valley/pit-main@2026-09-30` in the survey plan.

# Conclusion

**Pit, 97%.** The percentage is not calibrated.

# Reasoning

Oval that deepens into shadow.

# Evidence

| Known from | Method | Found | Supports (log weight) |
|---|---|---|---|
| 2026-09-30 | activity | changed 0.55 | tailings +1.0, pit +1.0, dump +0.7 |
| 2026-09-30 | reading | state active, confidence 0.9 | pit +3.8 |
| 2026-09-30 | surface | wet 0.0, swir 0.22, ndvi 0.045 | ground +0.5, works +0.5 |
| 2026-09-30 | texture | roughness 0.611 | pit +1.0, dump +0.5, works +0.7 |

# Assumptions

- Weights given to each kind of evidence are judgements, not calibrated.
- Lidar heights are measured from a 2011-2015 surface, so older features can read as flat.

# Inference

Read by claude-opus-5-6, by eye in Claude Code. Tokens and cost were not recorded.
