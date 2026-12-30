# Method

## Reported tonnages

Quarterly figures come from company activity reports: 11 quarters for Karlawinda (Capricorn Metals, ASX:CMM) and 10 for Pilgangoora (Pilbara Minerals, ASX:PLS). Each row in `data/truth/quarterly.csv` links to its report. Karlawinda's total moved is in thousands of bank cubic metres; Pilgangoora's is in thousands of wet tonnes.

## Baseline

The baseline predicts that a mine will mill the same tonnage as last quarter. A satellite model is only useful if its error is lower.

## Satellite signals

1. Take the three clearest Sentinel-2 dates per quarter, October 2022 to September 2025, over a 10 km box at 20 m.
2. Remove cloud and shadow, then take the median.
3. Compare each quarter with the one before, after removing any brightness shift common to the whole scene.
4. Draw the footprint as the largest patch of ground that changed in at least three quarters. Reported tonnages are not used.
5. Inside it, measure the area that changed and the area that looks wet.

Both signals are compared with ore milled and total material moved using Spearman rank correlation, with a p value from 5,000 random shuffles. The signals, thresholds and targets were set before any correlation was calculated, and all eight results are published.

The footprint uses the whole period, so this is a test of association and not a live forecast.

## Height error

`rise = tonnes / (density × dam area)`. A height bias shared by the whole dam becomes a tonnage error of `bias / rise`. The published example assumes 1.1 Mt a quarter, 1.5 t/m³ and a 1 km² dam.
