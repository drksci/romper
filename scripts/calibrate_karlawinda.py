"""Turn dam rise into tonnes at Karlawinda. Method and limits are in decision 5."""

from pathlib import Path

import numpy as np
import pandas as pd
from rasterio.warp import transform
from romper_survey import activity, truth

CENTRE = (279, 355)  # image pixels
RADIUS_M = 500
FIRST, SPLIT = "2022-08-22", "2024-08-18"
# July to December 2022, from the half-year report. Not split by quarter there.
# https://announcements.asx.com.au/asxpdf/20240227/pdf/060v72sr3rft24.pdf
HALF_2022_KT = 2175.0

data = Path("data")
bounds, crs = activity.chip_grid(data / "s2" / "karlawinda")
points = pd.read_csv(data / "is2" / "karlawinda.csv")
xs, ys = transform("EPSG:4326", crs, points.lon.tolist(), points.lat.tolist())
points["east"] = (np.array(xs) - bounds[0]) - CENTRE[0] * 20
points["north"] = (np.array(ys) - bounds[3]) + CENTRE[1] * 20
points["out"] = np.hypot(points.east, points.north)
dam = points[(points.out < RADIUS_M) & (points.date >= FIRST)]

dates = sorted(dam.date.unique())
shape = dam[["east", "north", "out"]].to_numpy() / 1000
design = np.column_stack([*(dam.date == d for d in dates), shape]).astype(float)
keep = np.ones(len(dam), dtype=bool)
for _ in range(5):  # drop walls, pipes and other outliers
    fit = np.linalg.lstsq(design[keep], dam.dh[keep], rcond=None)[0]
    miss = (dam.dh - design @ fit).to_numpy()
    keep = np.abs(miss) < 3 * 1.4826 * np.median(np.abs(miss[keep]))
height = dict(zip(dates, fit, strict=False))
print(f"scatter about the fitted shape {miss[keep].std():.2f} m, {keep.mean():.0%} of points kept")

q = truth.load(data / "truth" / "quarterly.csv")
q = q[q.site == "karlawinda"].sort_values("quarter")
ends = pd.PeriodIndex(q.quarter, freq="Q").end_time.normalize()
days = pd.DatetimeIndex(["2022-06-30", "2022-12-31", *ends]).to_julian_date()
total = np.cumsum([0, HALF_2022_KT, *q.ore_milled_kt])
milled = {d: float(np.interp(pd.Timestamp(d).to_julian_date(), days, total)) for d in dates}
year = {d: pd.Timestamp(d).to_julian_date() / 365.25 for d in dates}

area = np.pi * 0.55**2  # km2 inside the walls, read from the lidar profiles


def score(split: str) -> pd.DataFrame:
    """Fit tonnes per metre up to one pass and predict every later pass."""
    rise, ore = height[split] - height[FIRST], milled[split] - milled[FIRST]
    per_m, per_year = ore / rise, ore / (year[split] - year[FIRST])
    print(f"\nfitted to {split}: {rise:.2f} m for {ore:.0f} kt = {per_m:.0f} kt per metre")
    print(f"that is {per_m / 1000 / area:.2f} t/m3 over {area:.2f} km2")
    rows = []
    for d in (d for d in dates if d > split):
        gain, actual = height[d] - height[split], milled[d] - milled[split]
        steady = per_year * (year[d] - year[split])
        rows.append((split, d, gain, actual, per_m * gain, steady))
    columns = ["fitted_to", "to", "rise_m", "reported_kt", "lidar_kt", "steady_kt"]
    out = pd.DataFrame(rows, columns=columns)
    for name in ("lidar", "steady"):
        out[f"{name}_error"] = out[f"{name}_kt"] / out.reported_kt - 1
    print(out.drop(columns="fitted_to").round(2).to_string(index=False))
    print("mean error", out[["lidar_error", "steady_error"]].abs().mean().round(3).to_dict())
    return out


print("usable points", dam[keep].groupby("date").size().to_dict())
planned = score(SPLIT)
print("\nAfter the fact: fitted to the next pass, skipping the sparse August 2024 one")
later = score(dates[dates.index(SPLIT) + 1])
table = pd.concat([planned, later]).round(3)
table.to_csv(data / "results" / "karlawinda_calibration.csv", index=False)
