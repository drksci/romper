# 7. Three packages, and a trader that runs when data changes

Status: accepted, 30 December 2026. Changes the workflow and commands in [decision 6](0006-knowledge-bundle.md).

## Context

Everything was in one flat package. The trader could import the code that makes signals, so nothing but care stopped a backtest from using data that was not yet public. Names of tables, columns and events were typed out wherever they were used.

## Decision

- **One repository, three packages:** `core`, `survey` and `trader`, in a uv workspace with one lock file. Each installs alone.
- **The knowledge bundle is the only link** between survey and trader. `romper_core.contracts` names its folders and tables, and a table is checked when read.
- **The trader holds all backtesting.** It runs gates 1 and 2 from the [test plan](../test-plan.md), then tests the rules. A rule that names a satellite method waits until the method passes both.
- **The Data workflow triggers the Trader workflow** when it succeeds. Both call one command and share a lock, so they never write at once.

## Options considered

- **Webhooks.** They need a server, secrets and retries, to do what GitHub already does between workflows. Worth adding only if something outside GitHub has to start a run.
- **One workflow with two steps.** Simpler still, but a price outage would mark the data run as failed, and the trader could not be rerun alone.
- **Separate repositories.** A change to a shared table would need three pull requests.

## Conventions

- A name used in more than one module is an enum member or constant. Limits that decide a result are together in one frozen class.
- Keys that belong to an outside format, such as GeoJSON, and the headings of a table made in one place stay as plain text. Naming those would add lines and no safety.
