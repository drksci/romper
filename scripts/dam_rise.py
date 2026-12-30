"""Exploratory: does the rise of each tailings dam match reported tonnes?

Heights come from ICESat-2 passes at least 60 m inside the outline, so walls are left out.
Passes cross different parts of a dam, so single dates are not directly comparable.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from rasterio.transform import from_bounds, rowcol
from rasterio.warp import transform
from romper_survey import activity, plan, truth
from scipy import ndimage

DENSITY = 1.5  # dry t/m3, assumed
START = "2022-10-01"
DAMS = {
    "karlawinda": ["tsf"],
    "gruyere": ["tsf"],
    "bellevue": ["tsf"],
    "kathleen_valley": ["tsf"],
    "pilgangoora": ["tsf-north", "tsf-south", "tsf-west"],
}
data = Path("data")
saved = []
reported = truth.load(data / "truth" / "quarterly.csv")
for site, names in DAMS.items():
    bounds, crs = activity.chip_grid(data / "s2" / site)
    points = pd.read_csv(data / "is2" / f"{site}.csv")
    xs, ys = transform("EPSG:4326", crs, points.lon.tolist(), points.lat.tolist())
    rows, cols = (np.asarray(v, dtype=int) for v in rowcol(from_bounds(*bounds, 500, 500), xs, ys))
    ok = (rows >= 0) & (rows < 500) & (cols >= 0) & (cols < 500)
    points, rows, cols = points[ok], rows[ok], cols[ok]
    ore = reported[reported.site == site].ore_milled_kt.mean() * 4 / 1000
    print(f"\n{site}: reported ore {ore:.1f} Mt a year")
    for name in names:
        shape = plan.load(data, site).current()[f"{site}/{name}"]
        inner = ndimage.binary_erosion(
            activity.rasterise(shape.geometry, bounds, crs, 500), iterations=3
        )
        area = inner.sum() * activity.PIXEL_KM2
        inside = points[inner[rows, cols]]
        by_date = inside.groupby("date").dh.agg(["median", "std", "size"])
        by_date = by_date[by_date["size"] >= 5]
        saved.append(by_date.round(2).reset_index().assign(site=site, dam=name))
        text = ", ".join(f"{d} {m:.1f}" for d, m in by_date["median"].items())
        print(f"  {name} ({area:.2f} km2 inside walls): {text}")
        recent = by_date[by_date.index >= START]
        if len(recent) < 4:
            continue
        years = pd.to_datetime(recent.index).to_julian_date().to_numpy() / 365.25
        fit, cov = np.polyfit(years, recent["median"], 1, cov=True)
        mt, err = (v * area * DENSITY for v in (fit[0], cov[0, 0] ** 0.5))
        print(f"    rise {fit[0]:.2f} +/- {cov[0, 0] ** 0.5:.2f} m a year")
        print(f"    that is {mt:.1f} +/- {err:.1f} Mt a year")

table = pd.concat(saved).rename(columns={"median": "height_m", "std": "spread_m", "size": "points"})
table = table[["site", "dam", "date", "height_m", "spread_m", "points"]]
table.to_csv(data / "results" / "dam_heights.csv", index=False)

k = table[table.site == "karlawinda"]
fig, ax = plt.subplots(figsize=(8, 4))
ax.plot(pd.to_datetime(k.date), k.height_m, color="#2a78d6", lw=2, marker="o", ms=7, mec="white")
ax.set_ylabel("Metres above the 2011-2015 surface")
ax.set_title("Karlawinda tailings dam: median lidar height on each pass", loc="left", fontsize=11)
ax.grid(axis="y", color="#e5e5e5", lw=0.8)
ax.set_axisbelow(True)
ax.spines[["top", "right"]].set_visible(False)
last = k.iloc[-1]
label = f"{last.height_m:.1f} m"
ax.annotate(label, (pd.to_datetime(last.date), last.height_m), (0, 9), textcoords="offset points")
fig.savefig("docs/assets/karlawinda_rise.png", dpi=130, bbox_inches="tight")
