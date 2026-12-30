# 6. Publish knowledge as an open bundle, written only by scheduled jobs

Status: accepted, 30 December 2026. Commands and workflows changed by [decision 7](0007-packages-and-trigger.md).

## Context

The project covers listed companies anywhere and the sites they operate. People, models and a trader all need the same facts, with where they came from and when they were known.

## Decision

- **Everything hangs off two things:** listed entities and operating sites, joined by dated ownership shares in `registry/`. Joint ventures and sales need no special case.
- **Knowledge is an [Open Knowledge Format](https://github.com/open-knowledge-format/open-knowledge-format) v0.3 bundle** in `knowledge/`. Each mapped feature has a page with its conclusion, reasoning, evidence and assumptions, linked to the survey plan it came from.
- **Only the data workflow writes generated folders.** It runs `romper etl` and `romper trade`, then commits. The same commands run locally into `out/`. `rules/` and `references/` are written by hand and reviewed.
- **Builds are stateless.** The ETL replaces its folders whole. Rule runs are kept, one receipt for each last price date.
- **Signals share one table shape.** `known_at` says when a figure could first be used.
- **Trading rules are declared in the bundle** and read by the trader. vectorbt runs them. A receipt records hashes of the rule, signals and prices.

## The trader is plumbing for now

[Decision 2](0002-throughput-before-price.md) puts share prices out of scope until a satellite signal beats a simple forecast. That still holds for any claim about returns. The first rule uses reported figures only and exists to prove the machinery. It sets its own minimum of 30 closed trades.

## Options considered

- **CocoIndex for the whole build.** Tried and removed from page building. Pages take seconds to make, and its saved state let stale pages survive on a fresh runner. It is planned for downloads, model calls and report parsing, where skipping unchanged work saves money.
- **Another trading engine.** vectorbt suits testing many simple rules quickly. NautilusTrader looks the stronger choice if orders are ever placed. vectorbt's Commons Clause stops anyone selling a product built mainly on it.

## Limits

- Prices come from Yahoo Finance, which is free and goes back years. A free EODHD account, with one year of history and 20 calls a day, covers symbols Yahoo lacks. Prices, news and report text are licensed and are not stored.
- Many figures were copied from later reports, so their dates are late.
- Fundamentals need a paid account.
