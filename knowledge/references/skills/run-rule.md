---
type: Playbook
title: Run a trading rule
description: How a rule file is turned into a tested result.
generated: { by: claude-opus-5-6 }
---

1. Run `romper-trader`. It scores each satellite method against [what really happened](/outcomes/test-data.md), then tests every rule. A rule that names a method waits until that method passes gates 1 and 2.
2. It writes a receipt with hashes of the rule, signals and prices, and every trade and the result.
3. Check the receipt with [rule_receipt.py](../attesters/rule_receipt.py).

The check covers the rule, the signals and which trades were taken. It cannot check prices.

Prices come from EODHD and are not stored, because they are licensed. Only results are kept.
