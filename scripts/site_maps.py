"""Draw believed features for each site. Usage: OUT.png [as-of date]"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from romper import activity, ledger

COLOURS = dict(
    zip(ledger.LABELS, ("cyan", "yellow", "magenta", "blue", "white", "lime"), strict=True)
)
SITES = ("bellevue", "gruyere", "karlawinda", "kathleen_valley", "pilgangoora")
as_of = sys.argv[2] if len(sys.argv) > 2 else "9999"
fig, axes = plt.subplots(1, len(SITES), figsize=(35, 7.6))
for ax, site in zip(axes, SITES, strict=True):
    folder = Path("data/s2") / site
    _, cube = activity.composites(folder)
    bounds, crs = activity.chip_grid(folder)
    rgb = np.nan_to_num(cube[-1][[3, 2, 1]].transpose(1, 2, 0)) * 2
    ax.imshow(np.clip(rgb, 0, 1))
    live = ledger.load(Path("data/ledger") / f"{site}.jsonl").live(as_of)
    belief = ledger.beliefs(live)
    for name, e in ledger.outlines(live).items():
        if name not in belief:
            continue
        mask = activity.rasterise(e.value["geometry"], bounds, crs, 500)
        label = max(belief[name], key=lambda k: belief[name][k])
        ax.contour(mask, levels=[0.5], colors=COLOURS[label], linewidths=1.6)
        r, c = np.where(mask)
        text = f"{name.split('/')[1]} {label} {belief[name][label]:.0%}"
        ax.text(c.mean(), r.mean(), text, color="white", fontsize=8, ha="center")
    ax.set(title=site, xticks=[], yticks=[])
fig.savefig(sys.argv[1], dpi=60, bbox_inches="tight")
