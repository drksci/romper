# Architecture

romper is a small Python package run from the command line. It has no server, database or credentials.

The site plan is the centre of the design. Imagery and lidar feed into it, and it is the only saved state for a site. See [decision 4](decisions/0004-versioned-site-plan.md).

```text
Planetary Computer ──> sentinel2 ─┬─> reader (person or model) ─> readings ─┐
                                  └─> features ─────────────────────────────┼─> data/plans
OpenAltimetry ───────> icesat2 ─────> features ─────────────────────────────┘   (GeoJSON in Git)
Company reports ─────> data/truth ──> activity (backtests) ─> data/results
```

The two published backtests use their own fixed outlines and do not read the plans yet.

| Module | Job |
|---|---|
| `sites` | Study sites and their boxes |
| `mines` | Mine locations |
| `sentinel2` | Scene choice and resumable download |
| `icesat2` | Lidar heights above a 2011-2015 reference surface |
| `plan` | The site plan: outlines, evidence, label odds and dates |
| `readings` | Adds a reader's outlines and labels to a plan |
| `features` | Measures each outline from imagery and lidar |
| `activity` | Quarterly composites, signals and backtest |
| `truth` | Reported tonnages and the baseline |
| `error_budget` | Height error to tonnage error |
| `cli` | Commands |

Reference data, site plans, reported tonnages and results are in git, so published figures can be checked without downloading imagery. Image chips are not; each is written to a temporary file and renamed, so an interrupted download can resume.

## Known gaps

- Mine locations carry no owner or ticker.
- Tonnages are copied from PDF reports by hand.
- Outlines are read by hand. A vision model is not yet called from the pipeline.
- Weights given to evidence are judgements, not calibrated.
- Radar is not yet used.
