"""Latest false-colour image with a pixel grid, for drawing dam outlines. Usage: SITE OUT.png"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from romper_survey import activity

quarters, cube = activity.composites(Path("data/s2") / sys.argv[1])
rgb = np.nan_to_num(cube[-1][[3, 2, 1]].transpose(1, 2, 0)) * 2
fig, ax = plt.subplots(figsize=(13, 13))
ax.imshow(np.clip(rgb, 0, 1))
ax.set(title=f"{sys.argv[1]} {quarters[-1]}", xticks=range(0, 501, 25), yticks=range(0, 501, 25))
ax.tick_params(labelsize=7, labelrotation=45)
ax.grid(alpha=0.25, linewidth=0.5)
fig.savefig(sys.argv[2], dpi=90, bbox_inches="tight")
