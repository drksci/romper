---
type: Site Feature
title: 'Pilgangoora: pit-north'
description: Believed to be dump (37%), 0.757 km2.
resource: https://github.com/drksci/romper/blob/2c67ae71b2aafcd20ce2a4812f07be7c6cc26fe6/data/plans/pilgangoora.geojson
tags:
- dump
- lithium
status: draft
generated:
  by: romper/etl-1
x-romper-feature: pilgangoora/pit-north@2026-09-30
x-romper-odds:
  tailings: 0.226
  pit: 0.172
  dump: 0.373
  water: 0.05
  works: 0.167
  ground: 0.011
x-romper-inference:
  model: claude-opus-5-6
  how: by eye in Claude Code
  images:
  - 2023Q1
  - 2024Q2
  - 2025Q3
  - 2026Q3
---

Part of [Pilgangoora](../../pilgangoora.md). Outline `pilgangoora/pit-north@2026-09-30` in the survey plan.

# Conclusion

**Dump, 37%.** The percentage is not calibrated.

# Reasoning

Pale floor inside dark benches from 2025. Could be a dump in 2024.

# Evidence

| Known from | Method | Found | Supports (log weight) |
|---|---|---|---|
| 2026-09-30 | activity | changed 0.177 | nothing |
| 2026-09-30 | height | height_m 22.4, points 40 | tailings +1.5, dump +1.5, pit -2.0, ground -2.0 |
| 2026-09-30 | reading | state active, confidence 0.65 | pit +2.2 |
| 2026-09-30 | surface | wet 0.008, swir 0.301, ndvi 0.017 | ground +0.5, works +0.5 |
| 2026-09-30 | texture | roughness 0.272 | pit +1.0, dump +0.5, works +0.7 |

# Assumptions

- Weights given to each kind of evidence are judgements, not calibrated.
- Lidar heights are measured from a 2011-2015 surface, so older features can read as flat.

# Inference

Read by claude-opus-5-6, by eye in Claude Code. Tokens and cost were not recorded.
