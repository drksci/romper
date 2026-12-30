# romper

Can open satellite and lidar data show what a listed company's sites are doing, before the company reports it?

This is early research. It has reported tonnages for five Australian mines, a Sentinel-2 pipeline, an ICESat-2 lidar reader and a baseline to test against. Two backtests have found no usable signal so far. It does not forecast share prices, and nothing here is financial advice.

**[Findings and documentation](https://drksci.github.io/romper/)**

## Run it

Needs [uv](https://docs.astral.sh/uv/). A key is needed only for share prices that Yahoo Finance lacks.

```sh
uv sync
uv run romper baseline                      # error of "same as last quarter"
uv run romper sentinel2 pilgangoora         # download clear scenes, resumable
uv run romper sentinel2 karlawinda
uv run romper backtest                      # first test, whole-mine footprint
uv run romper dam-backtest                  # second test, needs images for all five mines
uv run romper icesat2 pilgangoora           # download lidar passes, about 10 minutes
uv run romper measure pilgangoora           # add measurements to the site plan
uv run romper show pilgangoora              # what each feature is believed to be
uv run romper why pilgangoora/tsf-west      # the evidence for one feature
uv run romper etl                           # build the knowledge bundle in out/
uv run romper-trader                        # score methods and test rules, EODHD_API_KEY is the backup for prices
uv run romper mines                         # refresh mine locations
```

## Layout

| Path | Contents |
|---|---|
| `packages/core` | Names, file layouts and checks that the others share |
| `packages/survey` | Imagery, lidar and reports in, knowledge bundle out. Command: `romper` |
| `packages/trader` | Scores methods and tests trading rules. Command: `romper-trader` |
| `tests` | Tests that cross packages. Each package has its own as well |
| `data/reference` | Mine locations from Geoscience Australia |
| `data/truth` | Reported quarterly tonnages, each with its source |
| `registry` | Listed companies, their sites and dated ownership |
| `knowledge` | Open Knowledge Format bundle. Only `rules` and `references` are edited by hand |
| `data/alerts` | Alerts raised by each method, and when it was watching. Empty so far |
| `data/plants` | Dated plant models: equipment, flows, capacity and sources |
| `data/plans` | One versioned GeoJSON survey plan per site |
| `data/results` | Backtest output |
| `scripts` | Figure generation |
| `docs` | Site content and decision records |

See [CONTRIBUTING.md](CONTRIBUTING.md) to make a change.

## Licence

Code is MIT. Mine locations are © Commonwealth of Australia (Geoscience Australia) 2026, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Tonnages are facts taken from the company reports linked in the data file.
