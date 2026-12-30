# Architecture

romper is a small Python package run from the command line. It has no server, database or credentials.

```text
Geoscience Australia ──> mines ─────> data/reference
Company reports ───────> (by hand) ─> data/truth ──┐
Planetary Computer ────> sentinel2 ─> data/s2 ─────┼─> activity ─> data/results
OpenAltimetry ─────────> icesat2 (reader only)     │
                         truth (baseline) <────────┘
```

| Module | Job |
|---|---|
| `sites` | Study sites and their boxes |
| `mines` | Mine locations |
| `sentinel2` | Scene choice and resumable download |
| `icesat2` | Lidar heights, clipped to a site |
| `activity` | Quarterly composites, signals and backtest |
| `truth` | Reported tonnages and the baseline |
| `error_budget` | Height error to tonnage error |
| `cli` | Commands |

Reference data, reported tonnages and results are in git, so published figures can be checked without downloading imagery. Image chips are not; each is written to a temporary file and renamed, so an interrupted download can resume.

## Known gaps

- Mine locations carry no owner or ticker.
- Tonnages are copied from PDF reports by hand.
- Lidar heights are not yet differenced against earlier terrain.
- Radar is not yet used.
