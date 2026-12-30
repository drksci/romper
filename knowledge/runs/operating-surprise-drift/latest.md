---
type: Rule Run
title: Latest run of operating-surprise-drift
description: 2 closed trades. Not financial advice.
resource: 2026-12-30.json
status: draft
generated:
  by: vectorbt/1.2.3
---

**Too few trades to judge.** 2 closed, 30 needed. Tests [the rule](/rules/operating-surprise-drift.md) on [these signals](/signals/operating-surprise.md).

| | Rule | Buy and hold |
|---|---|---|
| Return | -4.6% | -20.5% |
| Largest fall | -22.0% | -47.3% |

Prices run from 2025-12-30 to 2026-12-30, 255 sessions. Each trade uses only part of the cash, so the two returns are not on equal risk.

# Trades

| Company | Quarter | Signal | Known | Buy | Sell |
|---|---|---|---|---|---|
| [xasx/bgl](/entities/xasx/bgl.md) | 2026Q2 | +5.6% | 2026-07-28 | 2026-07-29 | 2026-10-21 |
| [xasx/ltr](/entities/xasx/ltr.md) | 2026Q2 | +5.4% | 2026-07-29 | 2026-07-30 | 2026-10-22 |
| [xasx/pls](/entities/xasx/pls.md) | 2026Q3 | +34.9% | 2026-10-28 | 2026-10-29 | still open |

Checked by [the attester](/references/attesters/rule_receipt.py).
