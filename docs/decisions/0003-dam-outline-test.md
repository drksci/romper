# 3. Dam outline test

**Status:** accepted, 30 December 2026. Written before any correlation in this test was calculated.

**Decision:** Repeat the backtest inside tailings dam outlines drawn by hand, on more mines, with one main test.

**Already known:** The first test, on Karlawinda and Pilgangoora to September 2025, found no reliable signal. Those results informed this design, so the two mines are not fresh evidence for that period.

## Rules

1. **Outlines** are drawn from the latest quarter's image, without looking at tonnages, and cover the tailings dam only. They stay fixed for all quarters.
2. **Changed share** is the share of the dam whose reflectance changed by more than 0.05 since the previous quarter, using the first test's scene choice and settings.
3. **Control:** the same share is measured over ground outside the mine and subtracted. Rain and plant growth affect both. Control ground is everything in the 10 km box more than 500 m from the dam and from any ground that changed in at least three quarters.
4. **Target:** ore milled in the same quarter.
5. **Main test:** both series are ranked within each mine and scaled, then correlated across all mines together. The p value comes from 10,000 shuffles of quarters within each mine. The signal must be positive with p below 0.05.
6. **Usefulness test:** for each quarter after a mine's sixth, a straight line fitted to its earlier quarters predicts ore milled. Its average error must be lower than assuming last quarter's tonnage.
7. **Secondary:** the same main test for wet share, and results per mine. These are descriptive only.
8. **Mines:** every study mine with at least six matched quarters is included. Exclusions are listed with the reason.

All results are published. A change to these rules needs a new record.

## Outcome

Run once on 30 December 2026. Neither the main test nor the usefulness test passed. See [findings](../index.md#dam-outline-test).
