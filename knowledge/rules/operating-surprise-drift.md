---
type: Attested Computation
title: Operating surprise drift
description: Buy after a company reports a jump in ore milled, and hold for about a quarter.
tags: [long-only, event, quarterly]
status: draft
runtime: romper-rule/1
executor:
  resource: /references/skills/run-rule.md
  receipt: [rule_sha256, signals_sha256, prices_sha256, trades, result]
attester:
  resource: /references/attesters/rule_receipt.py
generated: { by: claude-opus-5-6 }
sources:
  - id: pead
    resource: https://quantpedia.com/50-years-in-pead-research/
    title: 50 Years in PEAD (Post Earnings Announcement Drift) Research
  - id: fading
    resource: https://anderson-review.ucla.edu/is-post-earnings-announcement-drift-a-thing-again
    title: Is post-earnings-announcement drift a thing again?
---

# Idea

Prices have been found to keep drifting after an earnings surprise.[^pead] This rule applies
the idea to operations: a jump in ore milled stands in for the surprise. That step is an
assumption and has not been shown to hold.

# Computation

```yaml
signal: operating-surprise
exchanges: [xasx]
entry:
  above: 0.05            # ore milled up more than 5% on the quarter before
  max_age_days: 75       # days from quarter end to publication, or the figure is old news
  delay_sessions: 1      # trade at the close one session after publication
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

- Research suggests the drift has faded for larger companies.[^fading]
- The surprise is measured against last quarter, not against what the market expected.
- It uses no satellite data yet, so it tests the machinery and not the idea behind this project.
- The 5% threshold was picked with the signal table in view, though not the prices.

[^pead]: 50 Years in PEAD (Post Earnings Announcement Drift) Research
[^fading]: Is post-earnings-announcement drift a thing again?
