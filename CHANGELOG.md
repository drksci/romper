# Changelog

## 0.1.0 (unreleased)

- Mine locations from Geoscience Australia.
- Reported quarterly tonnages for Karlawinda and Pilgangoora.
- Resumable Sentinel-2 downloads, ICESat-2 height reader and height error calculator.
- First backtest of surface change and wet area against reported tonnages, which found no reliable signal.
- rasterio held at 1.4.3, the last release with macOS 13 builds; Python 3.12 and 3.13 supported.
- Reported tonnages extended to five mines and 58 quarters.
- Dam outline test with a control area, rules set in advance. It did not pass.
- One versioned GeoJSON survey plan per site, with the evidence and label odds for each feature.
- Every ICESat-2 pass over a site, as height above the Copernicus surface.
- Labels read from imagery checked against lidar: 11 of 15 agreed.
- First look at tailings dam rise from lidar.
- Karlawinda lidar calibration, method set in advance. It did not pass.
- Registry of listed companies and sites with dated ownership.
- Knowledge bundle in Open Knowledge Format, built by a scheduled workflow.
- Declared trading rules, tested with vectorbt. The first proves the machinery only.
- Dated plant models, starting with Karlawinda, and a skill for researching new ones.
- Test plan that separates each method, its data and its pass rule.
- 31 dated starts and stops at 21 mines, to test methods against.
- Test plan now has three gates: detect, lead the report, then trade.
- Split into `core`, `survey` and `trader` packages. The trader can read only the published bundle.
- The trader now scores satellite methods against gates 1 and 2, and holds back rules whose method has not passed.
- The Trader workflow runs whenever Data succeeds. `romper trade` is now `romper-trader`.
- Mines that had already been studied are no longer in the scoring half of the test.
- First look at water on tailings dams around nine known events. It showed three of five starts and one of four stops, all after the news.
- First look at night lights around the same nine events. Three of four stopped mines went dark. The fourth has a lit neighbour.
- One scorecard, sample and scoring code for every experiment.
- The plan now starts from whether knowing something would pay. Quarterly tonnes from height is dropped.
- Share prices from Yahoo Finance first, with EODHD as the backup: about 12 years of history instead of one.
- Test of what caused the biggest share moves, rules set in advance. Early site events explained 1 of 60.
