# 5. Calibrate lidar rise against tonnes at Karlawinda

Status: accepted, 30 December 2026

## Context

Lidar shows the Karlawinda dam rising, but a rough conversion gave 5.9 Mt a year against 4.3 Mt reported. That conversion used the whole outline and guessed the density.

## Method

- Use lidar points within 500 m of the dam centre, which leaves out the walls.
- The tailings surface slopes, and passes cross different parts of it. Fit one height per pass plus a fixed shape: a slope east, a slope north and a slope away from the centre.
- Fit one number, tonnes per metre of rise, on passes from August 2022 to August 2024. It stands for density times area.
- Use it to predict ore milled between August 2024 and each later pass.
- Compare with assuming the same milling rate as in the fitting period.

The method is useful if its average error on later passes is lower than that comparison.

## Limits, stated in advance

- The heights had been seen before this was written, so this is a rough check and not a blind test.
- The shape is fitted with all passes, including later ones.
- There are only four later passes, and they overlap in time.
- Tailings tonnes are taken as equal to ore milled.

## Outcome

Run on 30 December 2026. The method did not pass: 28.9% average error against 7.2% for a steady rate. Ore for July to December 2022 came from the half-year report as one figure and was spread evenly. An extra fit that skips the sparse August 2024 pass was added after seeing this result. See [findings](../index.md#turning-rise-into-tonnes).
