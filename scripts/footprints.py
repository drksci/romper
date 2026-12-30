"""Draw the backtest footprints. Needs the docs group and downloaded chips."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from romper_survey import activity

fig, axes = plt.subplots(1, 2, figsize=(12, 6))
for ax, site in zip(axes, ("karlawinda", "pilgangoora"), strict=True):
    quarters, cube = activity.composites(Path("data/s2") / site)
    mask = activity.footprint(activity.changed(cube))
    rgb = np.nan_to_num(cube[-1][[3, 2, 1]].transpose(1, 2, 0)) * 2
    ax.imshow(np.clip(rgb, 0, 1), extent=(0, 10, 0, 10))
    ax.contour(mask[::-1], levels=[0.5], colors="cyan", extent=(0, 10, 0, 10))
    ax.set(title=f"{site.title()}, {quarters[-1]}", xlabel="km")
fig.savefig("docs/assets/footprints.png", dpi=80, bbox_inches="tight")
