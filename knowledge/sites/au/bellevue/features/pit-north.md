---
type: Site Feature
title: 'Bellevue: pit-north'
description: Believed to be pit (86%), 0.115 km2.
resource: https://github.com/drksci/romper/blob/2c67ae71b2aafcd20ce2a4812f07be7c6cc26fe6/data/plans/bellevue.geojson
tags:
- pit
- gold
status: draft
generated:
  by: romper/etl-1
x-romper-feature: bellevue/pit-north@2026-09-30
x-romper-odds:
  tailings: 0.016
  pit: 0.863
  dump: 0.026
  water: 0.016
  works: 0.053
  ground: 0.026
x-romper-inference:
  model: claude-opus-5-6
  how: by eye in Claude Code
  images:
  - 2023Q1
  - 2024Q2
  - 2025Q3
  - 2026Q3
---

Part of [Bellevue](../../bellevue.md). Outline `bellevue/pit-north@2026-09-30` in the survey plan.

# Conclusion

**Pit, 86%.** The percentage is not calibrated.

# Reasoning

Dark hollow inside a ring of pale rock.

# Evidence

| Known from | Method | Found | Supports (log weight) |
|---|---|---|---|
| 2026-09-30 | activity | changed 0.26 | nothing |
| 2026-09-30 | reading | state idle, confidence 0.8 | pit +3.0 |
| 2026-09-30 | surface | wet 0.0, swir 0.25, ndvi 0.062 | ground +0.5, works +0.5 |
| 2026-09-30 | texture | roughness 0.553 | pit +1.0, dump +0.5, works +0.7 |

# Assumptions

- Weights given to each kind of evidence are judgements, not calibrated.
- Lidar heights are measured from a 2011-2015 surface, so older features can read as flat.

# Inference

Read by claude-opus-5-6, by eye in Claude Code. Tokens and cost were not recorded.
