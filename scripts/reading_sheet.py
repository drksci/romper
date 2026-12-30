"""Close-ups of one site at several quarters, with pixel axes, for reading by eye or model.

Usage: SITE OUT.png COL0 COL1 ROW0 ROW1 QUARTER...
"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from romper_survey import activity

site, out = sys.argv[1:3]
c0, c1, r0, r1 = map(int, sys.argv[3:7])
wanted = sys.argv[7:]
quarters, cube = activity.composites(Path("data/s2") / site)
fig, axes = plt.subplots(2, 2, figsize=(20, 20 * (r1 - r0) / (c1 - c0)))
for ax, q in zip(axes.flat, wanted, strict=True):
    rgb = np.nan_to_num(cube[quarters.index(q)][[3, 2, 1]].transpose(1, 2, 0)) * 2
    ax.imshow(np.clip(rgb, 0, 1), interpolation="bicubic")
    ax.set(xlim=(c0, c1), ylim=(r1, r0), title=f"{site} {q}")
    ax.set(xticks=range(c0, c1 + 1, 20), yticks=range(r0, r1 + 1, 20))
    ax.tick_params(labelsize=8)
    ax.grid(alpha=0.25, linewidth=0.5)
fig.tight_layout()
fig.savefig(out, dpi=72)
