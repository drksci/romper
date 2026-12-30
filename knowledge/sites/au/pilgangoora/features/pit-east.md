---
type: Site Feature
title: 'Pilgangoora: pit-east'
description: Believed to be pit (100%), 0.488 km2.
resource: https://github.com/drksci/romper/blob/2c67ae71b2aafcd20ce2a4812f07be7c6cc26fe6/data/plans/pilgangoora.geojson
tags:
- pit
- lithium
status: draft
generated:
  by: romper/etl-1
x-romper-feature: pilgangoora/pit-east@2026-09-30
x-romper-odds:
  tailings: 0.0
  pit: 0.998
  dump: 0.0
  water: 0.0
  works: 0.001
  ground: 0.0
x-romper-inference:
  model: claude-opus-5-6
  how: by eye in Claude Code
  images:
  - 2023Q1
  - 2024Q2
  - 2025Q3
  - 2026Q3
---

Part of [Pilgangoora](../../pilgangoora.md). Outline `pilgangoora/pit-east@2026-09-30` in the survey plan.

# Conclusion

**Pit, 100%.** The percentage is not calibrated.

# Reasoning

Benched walls in deep shadow.

# Evidence

| Known from | Method | Found | Supports (log weight) |
|---|---|---|---|
| 2026-09-30 | activity | changed 0.511 | tailings +1.0, pit +1.0, dump +0.7 |
| 2026-09-30 | height | height_m -102.3, points 78 | pit +3.0, tailings -2.0, dump -2.0 |
| 2026-09-30 | reading | state active, confidence 0.85 | pit +3.3 |
| 2026-09-30 | surface | wet 0.002, swir 0.296, ndvi 0.021 | ground +0.5, works +0.5 |
| 2026-09-30 | texture | roughness 0.326 | pit +1.0, dump +0.5, works +0.7 |

# Assumptions

- Weights given to each kind of evidence are judgements, not calibrated.
- Lidar heights are measured from a 2011-2015 surface, so older features can read as flat.

# Inference

Read by claude-opus-5-6, by eye in Claude Code. Tokens and cost were not recorded.
