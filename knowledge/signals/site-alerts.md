---
type: Signal
title: Site alerts
description: Changes at a site seen from satellites, before they were reported.
resource: site-alerts.csv
generated:
  by: romper/etl-1
---

**No method has been run yet.** The rows will be in [site-alerts.csv](site-alerts.csv).

It has the same columns as [operating surprise](operating-surprise.md), and three more.
There is one row for each owner of the site.

# Schema

| Column | Meaning |
|---|---|
| `value` | `side` times the owner's share |
| `method` | Method that raised the alert |
| `site` | Site it was raised on |
| `step` | Days between looks. 0 means every usable image |
| `side` | 1 for more output, -1 for less |
