# Method

## Reported tonnages

Quarterly figures come from company reports for five mines, 58 quarters in all. Each row in `data/truth/quarterly.csv` links to its report. Two values are derived: Bellevue's March 2025 quarter is the annual total less the other three quarters, and Kathleen Valley's September 2024 quarter is the year to date less two quarters. Units for total material moved differ between mines and are given in the file.

## Baseline

The baseline predicts that a mine will mill the same tonnage as last quarter. A satellite model is only useful if its error is lower.

## First test

1. Take the three clearest Sentinel-2 dates per quarter, October 2022 to September 2025, over a 10 km box at 20 m.
2. Remove cloud and shadow, then take the median.
3. Compare each quarter with the one before, after removing any brightness shift common to the whole scene.
4. Draw the footprint as the largest patch of ground that changed in at least three quarters. Reported tonnages are not used.
5. Inside it, measure the area that changed and the area that looks wet.

Both signals are compared with ore milled and total material moved using Spearman rank correlation, with a p value from 5,000 random shuffles. The signals, thresholds and targets were set before any correlation was calculated, and all eight results are published.

The footprint uses the whole period, so this is a test of association and not a live forecast.

## Dam outline test

The rules are in [decision 3](decisions/0003-dam-outline-test.md). Outlines are in `data/reference/dam_outlines.geojson`. Karlawinda's two new cells are left out because they held no tailings. Checks made after the test are in `scripts/trend_check.py`.

## Height error

`rise = tonnes / (density × dam area)`. A height bias shared by the whole dam becomes a tonnage error of `bias / rise`. The published example assumes 1.1 Mt a quarter, 1.5 t/m³ and a 1 km² dam.
