# Can satellites track what a mine processes?

Nearly every tonne of ore that goes through a mill leaves tailings behind. If the growth of a tailings dam can be measured from space, it should show how much ore a mine processed before the company reports it. This project tests that on Australian mines.

**No usable signal has been found yet, and precision is the main obstacle.** Free lidar often misses the dam, and paid satellite height models are too coarse for quarterly tonnage at a steady mine.

## A simple forecast is hard to improve on

Assuming a mine mills the same tonnage as last quarter gives these average errors:

| Mine | Quarters | Average error |
|---|---|---|
| Karlawinda (ASX:CMM) | 11, March 2023 to September 2025 | 5.2% |
| Pilgangoora (ASX:PLS) | 10, June 2023 to September 2025 | 14.3% |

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

## Free lidar is hit and miss

ICESat-2 measures heights along narrow lines. On 24 April 2024 its nearest returned beam passed just west of the 10 km box around Pilgangoora. Whether any pass crosses a tailings dam at the study sites is still to be checked.

## Surface change backtest

**The first satellite test found no reliable signal.** It compared quarterly changed area and wet area from Sentinel-2 with reported tonnages.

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

The [method](method.md) was fixed first. Next, the same comparison should be run inside dam outlines drawn by hand, with rainfall and vegetation accounted for, on more mines and quarters.

## Not financial advice

This is research into measurement. It does not forecast share prices or recommend any security.
