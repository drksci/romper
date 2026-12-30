"""Draw believed features for each site. Usage: OUT.png [as-of date]"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from romper_survey import activity, plan

COLOURS = dict(
    zip(plan.LABELS, ("cyan", "yellow", "magenta", "blue", "white", "lime"), strict=True)
)
SITES = ("bellevue", "gruyere", "karlawinda", "kathleen_valley", "pilgangoora")
as_of = sys.argv[2] if len(sys.argv) > 2 else "9999"
fig, grid = plt.subplots(2, 3, figsize=(21, 15))
grid.flat[-1].axis("off")
for ax, site in zip(grid.flat, SITES, strict=False):
    folder = Path("data/s2") / site
    _, cube = activity.composites(folder)
    bounds, crs = activity.chip_grid(folder)
    rgb = np.nan_to_num(cube[-1][[3, 2, 1]].transpose(1, 2, 0)) * 2
    ax.imshow(np.clip(rgb, 0, 1))
    drawn = np.zeros((500, 500), dtype=bool)
    for name, shape in plan.load(Path("data"), site).current(as_of).items():
        mask = activity.rasterise(shape.geometry, bounds, crs, 500)
        drawn |= mask
        odds = shape.odds(as_of)
        label = max(odds, key=lambda k: odds[k])
        ax.contour(mask, levels=[0.5], colors=COLOURS[label], linewidths=1.6)
        r, c = np.where(mask)
        text = f"{name.split('/')[1]} {label} {odds[label]:.0%}"
        ax.text(c.mean(), r.mean(), text, color="white", fontsize=8, ha="center")
    r, c = np.where(drawn)
    ax.set(xlim=(c.min() - 15, c.max() + 15), ylim=(r.max() + 15, r.min() - 15))
    ax.set(title=site, xticks=[], yticks=[])
fig.savefig(sys.argv[1], dpi=60, bbox_inches="tight")
