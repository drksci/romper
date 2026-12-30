# Architecture

romper is one repository with three Python packages, run from the command line. It has no server or database. Only the trader may need a key, for share prices that Yahoo Finance lacks.

| Package | Job | May import |
|---|---|---|
| `romper-core` | Names, table layouts and page checks shared by the other two | Nothing here |
| `romper-survey` | Turns imagery, lidar and reports into the knowledge bundle | `core` |
| `romper-trader` | Scores methods and tests trading rules on the bundle | `core` |

The trader cannot import the survey, and a test enforces it. It sees only what was published, with the date each figure was known. See [decision 7](decisions/0007-packages-and-trigger.md).

The site plan is the centre of the design. Imagery and lidar feed into it, and it is the only saved state for a site. See [decision 4](decisions/0004-versioned-site-plan.md).

```text
Planetary Computer ──> sentinel2 ─┬─> reader (person or model) ─> readings ─┐
                                  └─> features ─────────────────────────────┼─> data/plans
OpenAltimetry ───────> icesat2 ─────> features ─────────────────────────────┘   (GeoJSON in Git)
Company reports ─────> data/truth ──> activity (backtests) ─> data/results
```

Pages for people, models and the trader are built from the plans. See [decision 6](decisions/0006-knowledge-bundle.md).

```text
            Data workflow, weekly                     Trader workflow, when Data succeeds
registry ───────┐
data/plans ─────┤
data/truth ─────┼─> romper etl ─> knowledge/ ─────┬─> gates 1 and 2 ─> knowledge/gates
data/alerts ────┘                 sites, entities,│         │ passed
                                  signals,        └─> romper-trader ─> knowledge/runs
                                  outcomes        ┌─────────┘
knowledge/rules (by hand) ────────────────────────┤
Share prices (not stored) ────────────────────────┘
```

These two workflows are the only writers of generated folders.

The two published backtests use their own fixed outlines and do not read the plans yet.

| Module | Job |
|---|---|
| **core** `contracts` | Folder, table, event and method names |
| `okf` | Reads, writes and checks knowledge pages |
| `registry` | Listed companies, sites and dated ownership |
| **survey** `layout` | Where files are kept |
| `sites`, `mines` | Study sites and mine locations |
| `sentinel2`, `icesat2` | Resumable downloads |
| `plan`, `readings`, `features` | The site plan, and what adds evidence to it |
| `plant` | Dated plant models and the most ore a site can mill |
| `activity`, `backtests` | The two published backtests |
| `truth`, `outcomes` | Reported tonnages, events and surprises |
| `signals`, `etl` | Builds the knowledge bundle |
| **trader** `gates` | Gates 1 and 2, with every limit in one place |
| `trade` | Gate 3: tests a declared rule and writes a receipt |
| `prices` | Daily prices |
| `pipeline` | Runs the gates, then the rules they allow |

Reference data, site plans, reported tonnages and results are in git, so published figures can be checked without downloading imagery. Image chips are not; each is written to a temporary file and renamed, so an interrupted download can resume.

## Known gaps

- Mine locations carry no owner or ticker.
- Tonnages are copied from PDF reports by hand.
- Outlines are read by hand. A vision model is not yet called from the pipeline.
- Weights given to evidence are judgements, not calibrated.
- Radar is not yet used.
