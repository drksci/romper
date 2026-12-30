---
type: Attested Computation
title: Dam wetness lead
description: Buy when a dam starts taking wet tailings before the company has said so.
tags: [long-only, event, satellite]
status: draft
runtime: romper-rule/1
executor:
  resource: /references/skills/run-rule.md
  receipt: [rule_sha256, signals_sha256, prices_sha256, step, trades, result]
attester:
  resource: /references/attesters/rule_receipt.py
generated: { by: claude-opus-5-6 }
---

# Idea

A dam that turns wet shows the plant is running. If that is seen before the next report, the
price may not reflect it yet. Neither step has been shown to hold.

**This rule does not run until its method has passed gates 1 and 2.** It was written before the
method had been tried, and uses the step between images that the gates chose.

# Computation

```yaml
signal: site-alerts
method: dam-wetness
exchanges: [xasx]
entry:
  above: 0.25            # company owns more than a quarter of the site, and output is rising
  max_age_days: 0        # days from the end of the quarter the alert was raised in
  delay_sessions: 1      # trade at the close one session after the alert
exit:
  after_sessions: 60
position:
  weight: 0.25           # share of starting cash in each trade
costs:
  fees: 0.001            # each way
  slippage: 0.001        # each way
min_closed_trades: 30    # fewer than this and the result means nothing
```

# Known weaknesses

- It only buys, so alerts that a mine has stopped are not traded.
- A company's share of a site says nothing about how much that site matters to it.
- It does not check whether the news was already out. Gate 2 does.
