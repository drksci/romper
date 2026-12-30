---
type: Site Feature
title: 'Karlawinda: pit-small'
description: Believed to be pit (82%), 0.12 km2.
resource: https://github.com/drksci/romper/blob/2c67ae71b2aafcd20ce2a4812f07be7c6cc26fe6/data/plans/karlawinda.geojson
tags:
- pit
- gold
status: draft
generated:
  by: romper/etl-1
x-romper-feature: karlawinda/pit-small@2026-09-30
x-romper-odds:
  tailings: 0.04
  pit: 0.822
  dump: 0.049
  water: 0.015
  works: 0.049
  ground: 0.024
x-romper-inference:
  model: claude-opus-5-6
  how: by eye in Claude Code
  images:
  - 2023Q1
  - 2024Q2
  - 2025Q3
  - 2026Q3
---

Part of [Karlawinda](../../karlawinda.md). Outline `karlawinda/pit-small@2026-09-30` in the survey plan.

# Conclusion

**Pit, 82%.** The percentage is not calibrated.

# Reasoning

Pale pad in 2025, dark hollow in 2026.

# Evidence

| Known from | Method | Found | Supports (log weight) |
|---|---|---|---|
| 2026-09-30 | activity | changed 0.669 | tailings +1.0, pit +1.0, dump +0.7 |
| 2026-09-30 | reading | state active, confidence 0.6 | pit +2.0 |
| 2026-09-30 | surface | wet 0.0, swir 0.338, ndvi 0.07 | ground +0.5, works +0.5 |
| 2026-09-30 | texture | roughness 0.318 | pit +1.0, dump +0.5, works +0.7 |

# Assumptions

- Weights given to each kind of evidence are judgements, not calibrated.
- Lidar heights are measured from a 2011-2015 surface, so older features can read as flat.

# Inference

Read by claude-opus-5-6, by eye in Claude Code. Tokens and cost were not recorded.
