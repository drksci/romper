---
type: Playbook
title: Run a trading rule
description: How a rule file is turned into a tested result.
generated: { by: claude-opus-5-6 }
---

1. Run `romper trade <rule>`. It reads the rule, the signal table the rule names, and daily prices.
2. It writes a receipt with the hash of the rule and of the signal table, every trade and the result.
3. Check the receipt with [rule_receipt.py](../attesters/rule_receipt.py).

Prices come from EODHD and are not stored, because they are licensed. Only results are kept.
