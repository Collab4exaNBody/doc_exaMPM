# python3 compose_planar_impact.py <prefix> <out.png> <title> <step> [<step> ...]
# Stacks the pictures <prefix>_<step>.png of render_planar_impact.py, with the times (dt = 0.2 ns) and a colour bar.
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.image as mpimg
import matplotlib.pyplot as plt
from matplotlib import cm, colors

prefix, out, title, steps = sys.argv[1], sys.argv[2], sys.argv[3], [int(s) for s in sys.argv[4:]]
DT, PMAX = 2.0e-10, 7.0  # time step (s), colour scale (GPa), as in render_planar_impact.py
fig = plt.figure(figsize=(12, 1.65 * len(steps)))
gs = fig.add_gridspec(len(steps) + 1, 1, height_ratios=[1] * len(steps) + [0.22], hspace=0.05)
for i, s in enumerate(steps):
    ax = fig.add_subplot(gs[i])
    ax.imshow(mpimg.imread(f"{prefix}_{s}.png"))
    ax.axis("off")
    ax.text(0.995, 0.88, f"t = {s * DT * 1e6:.1f} µs", transform=ax.transAxes, ha="right", va="top", fontsize=12)
cax = fig.add_subplot(gs[-1])
pos = cax.get_position()
cax.set_position([0.3, pos.y0 + 0.02, 0.4, 0.022])
cb = fig.colorbar(cm.ScalarMappable(norm=colors.Normalize(0, PMAX), cmap="plasma"), cax=cax, orientation="horizontal")
cb.set_label("mean stress (GPa)", fontsize=11)
fig.text(0.5, 0.965, title, ha="center", fontsize=12, weight="bold")
fig.text(0.5, 0.935, "one box per material point; cross-section enlarged 6 times; the rigid wall is on the left, "
         "the right face is free", ha="center", fontsize=9.5, color="#52514e")
fig.savefig(out, dpi=150, bbox_inches="tight", facecolor="white")
print("wrote", out)
