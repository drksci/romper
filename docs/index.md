# Can satellites track what a mine processes?

Nearly every tonne of ore that goes through a mill leaves tailings behind. If the growth of a tailings dam can be measured from space, it should show how much ore a mine processed before the company reports it. This project tests that on Australian mines.

!!! note "Finished, 31 December 2026"
    The trading project has stopped. No free data gave a usable early view of a quarter, and trading on tonnes known in advance lost money. See the [scorecard](scorecard.md) and the write-up, [Watching mines from orbit](https://drksci.com/mine-watch). The rest of this page is the early work, kept as it was.

**Two tests on free satellite images have not found a usable signal.** **Free lidar looks more promising.** It shows the Karlawinda dam rising steadily, but turning that rise into tonnes failed its first test, and passes are months apart. Paid satellite height models are too coarse for quarterly tonnage at a steady mine.

## A simple forecast is hard to improve on

Assuming a mine mills the same tonnage as last quarter gives these average errors:

| Mine | Quarters | Average error |
|---|---|---|
| Karlawinda (ASX:CMM) | 19, March 2022 to September 2026 | 4.8% |
| Gruyere (formerly ASX:GOR) | 13, September 2021 to June 2025, with a gap from September 2022 to March 2023 | 6.5% |
| Bellevue (ASX:BGL) | 11, December 2023 to June 2026 | 8.5% |
| Pilgangoora (ASX:PLS) | 14, June 2023 to September 2026 | 13.6% |
| Kathleen Valley (ASX:LTR) | 9, September 2024 to September 2026 | 15.3% |

A satellite method has to do better than this to be useful. Mines that are ramping up, shutting down or changing plans leave more room to improve.

## How precise heights must be

Take a mine milling 1.1 Mt a quarter into a 1 km² dam at 1.5 t/m³. The dam rises about 0.73 m a quarter.

| Target error in tonnes | Height error allowed, one quarter | Height error allowed, one year |
|---|---|---|
| 5% | 4 cm | 15 cm |
| 10% | 7 cm | 29 cm |

With an assumed 0.3 m height bias, the tonnage error is about 41% over a quarter and 10% over a year. Drone lidar can reach the quarterly figure but generally needs site access. See [data options and prices](options.md).

## Tonnes are not metal

Tailings show how much ore was milled, not how rich it was. At Karlawinda:

| Quarter | Ore milled (kt) | Gold (oz) | Recovered grade (g/t) |
|---|---|---|---|
| September 2024 | 1,088 | 25,559 | 0.73 |
| December 2024 | 1,108 | 28,702 | 0.81 |
| March 2025 | 1,013 | 30,599 | 0.94 |
| June 2025 | 1,111 | 32,216 | 0.90 |

March 2025 had the lowest throughput and the second-highest gold output. A metal forecast needs a grade from guidance, reserves or the mine plan.

## Free lidar shows a dam filling

ICESat-2 measures heights along narrow lines. Across the five sites, 23 to 39 passes since 2018 returned heights. Over mostly undisturbed ground they typically sit within 0.2 to 0.5 m of an older radar surface from 2011-2015.

![Line chart of Karlawinda dam height, flat until 2021 and then rising to 14.9 m by August 2026](assets/karlawinda_rise.png)

Since October 2022 the Karlawinda dam has risen about 3.3 m a year. This is a first look, not a test with rules set in advance.

- **Passes are too rare for quarterly figures.** Karlawinda had five usable passes in the four years to September 2026, and Kathleen Valley's dam had none.
- **Each pass crosses a different part of the dam.** At Gruyere this makes the heights jump by several metres between dates.

Heights for every dam are in `data/results/dam_heights.csv`.

## Turning rise into tonnes

**The planned calibration did not pass.** One number, tonnes per metre of rise, was fitted to passes from August 2022 to August 2024 and used to predict later ones. The [method and limits](decisions/0005-karlawinda-calibration.md) were written down first.

| Fitted up to | Average error, lidar | Average error, steady rate |
|---|---|---|
| August 2024, as planned | 28.9% | 7.2% |
| August 2025, chosen after seeing the data | 8.1% | 8.9% |

The August 2024 pass has only 19 usable points, all on one side of the dam. The others have 61 to 83. Skipping it gives these predictions, counted from August 2025:

| To | Rise | Ore reported | Lidar estimate | Error |
|---|---|---|---|---|
| November 2025 | 0.89 m | 1,180 kt | 1,434 kt | +21% |
| July 2026 | 2.57 m | 4,059 kt | 4,114 kt | +1% |
| August 2026 | 2.80 m | 4,552 kt | 4,483 kt | -2% |

This suggests lidar may track about a year of milling and not a single quarter. It is one dam and overlapping periods, so it needs testing on mines not used here.

## Site plans

Each mine has a [versioned survey plan](decisions/0004-versioned-site-plan.md): outlines, labels, and the evidence and odds behind each label.

![Satellite images of five mines with outlined dams, pits, dumps, ponds and plant](assets/site_plans.png)

*Tailings in cyan, pits yellow, dumps magenta, water blue, plant white. Percentages are uncalibrated. Contains modified Copernicus Sentinel data 2026.*

The labels were read from images by an AI model, then checked against lidar heights it had not seen. **11 of 15 agreed.** The four that did not:

| Feature | Read as | Lidar height | Likely reason |
|---|---|---|---|
| Pilgangoora north pit | Pit | +22.4 m | Misread. It is probably a dump, and the plan now favours that at 37% |
| Karlawinda plant | Works | +13.0 m | The outline includes stockpiles |
| Pilgangoora west dam | Tailings | +1.0 m | Most passes came before it filled. The July 2026 pass shows +4.3 m |
| Bellevue dam | Tailings | +0.2 m | Not explained yet |

## Dam outline test

**The main test did not pass.** Quarterly surface change inside hand-drawn dam outlines had a weak link to ore milled across five mines, and it forecast worse than repeating last quarter. The [rules](decisions/0003-dam-outline-test.md) were published before the test was run.

| Test | Needed | Result |
|---|---|---|
| Link between changed share and ore milled, 58 quarters | Positive, p below 0.05 | Correlation 0.24, p = 0.08 |
| Average forecast error, 28 quarters | Below 9.3%, the error of repeating last quarter | 10.4% |

![False-colour satellite images of five tailings dams with their outlines](assets/dam_outlines.png)

*Dam outlines in cyan over July to September 2026 imagery. Contains modified Copernicus Sentinel data 2026.*

Results for each mine are descriptive only:

| Mine | Quarters | Changed share | Wet share |
|---|---|---|---|
| Bellevue | 11 | 0.66 | 0.78 |
| Kathleen Valley | 9 | 0.35 | 0.62 |
| Pilgangoora | 14 | 0.30 | 0.41 |
| Gruyere | 9 | 0.15 | 0.08 |
| Karlawinda | 15 | -0.14 | -0.18 |
| All five | 58 | 0.24 | 0.31 |

Two checks were made after seeing these results:

- **Wet share is a shared trend, not a signal.** Its overall link has p = 0.02, but with each mine's trend over time removed it falls from 0.31 to 0.02.
- **Changed share leans on one mine.** It holds at 0.25 with the trend removed, but drops to 0.14 without Bellevue.

**Dam use is visible even though tonnage is not.** Pilgangoora's western dam was dry in the September 2025 quarter and in use a year later. New dams, start-ups and stoppages may be better targets for free imagery than quarterly tonnes.

Finniss was left out because no quarterly ore tonnage was found in its reports. Bellevue's September 2026 quarter was left out because only a second-hand figure was found.

## First test

**The first test, on whole-mine footprints, found no reliable signal.** It compared quarterly changed area and wet area from Sentinel-2 with reported tonnages.

| Mine | Satellite signal | Reported figure | Quarters | Rank correlation | p |
|---|---|---|---|---|---|
| Karlawinda | Changed area | Ore milled | 11 | -0.29 | 0.39 |
| Karlawinda | Changed area | Total moved | 11 | 0.62 | 0.05 |
| Karlawinda | Wet area | Ore milled | 11 | -0.17 | 0.60 |
| Karlawinda | Wet area | Total moved | 11 | -0.02 | 0.97 |
| Pilgangoora | Changed area | Ore milled | 10 | 0.15 | 0.68 |
| Pilgangoora | Changed area | Total moved | 10 | -0.13 | 0.73 |
| Pilgangoora | Wet area | Ore milled | 10 | 0.54 | 0.11 |
| Pilgangoora | Wet area | Total moved | 10 | -0.39 | 0.25 |

One result reaches p = 0.05, but with eight comparisons a result like that is likely enough by chance. It also did not repeat at Pilgangoora.

![False-colour satellite images of both mines with the mapped footprint outlined](assets/footprints.png)

*Mapped footprints in cyan over July to September 2025 imagery. Each box is 10 km wide. Contains modified Copernicus Sentinel data 2025.*

Karlawinda's footprint runs into a creek line west of the mine, so plant growth is probably being counted as mining there. That weakens its strongest result further. The settings were not changed after seeing the results.

The [method](method.md) was fixed first.

## Not financial advice

This is research into measurement. It does not forecast share prices or recommend any security.
