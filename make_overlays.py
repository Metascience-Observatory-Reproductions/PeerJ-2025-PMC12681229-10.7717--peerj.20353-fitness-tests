"""Figure 1 (margins plot of BMI-adjusted means with 95% CI) compared with the values in
Supplemental Information 1.

Reads the published figure image sources/fig-1-full.png (PeerJ's full-size figure,
3213 x 1918 px), fitness_tests.csv and compare.csv; recomputes each panel's adjusted
means and 95% CIs from the file (linear model y ~ group + BMI, margins at the mean BMI),
reads the plotted means and CI caps off the image, writes figure_comparison.csv and
overlays/figure_1_overlay.png.

Axis calibration uses only the figure's own labelled ticks (pixel rows measured on the
image, constants below). Run replay.py first.
"""

import csv
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402
from scipy import stats  # noqa: E402

HERE = Path(__file__).resolve().parent
FIG = HERE / "sources" / "fig-1-full.png"
SHOW_TICK_CHECK = "--ticks" in sys.argv   # draw marks at the labelled ticks (calibration check)

# Panel calibration. y: pixel rows of the top and bottom labelled y ticks (centre of
# the tick mark left of the axis), with their labels. x: pixel columns of the
# "Non-Athletes" and "Athletes" tick marks under the x axis.
PANELS = [
    # column, title, (top label, top row), (bottom label, bottom row), (x non, x ath), all labels
    ("Body.Image", "Stunkard Scale", (6.0, 142.0), (4.0, 756.0), (271.0, 1360.0), [4, 4.5, 5, 5.5, 6]),
    ("Shuttle.Run.Test", "Shuttle Run Test", (10.0, 154.0), (8.0, 716.0), (2020.0, 3093.0), [8, 8.5, 9, 9.5, 10]),
    ("V.Sit.and.Reach.Test", "V Sit-and-Reach Test", (16.0, 1132.0), (12.0, 1764.5), (271.0, 1343.5), [12, 13, 14, 15, 16]),
    ("Wall.Sit.Test", "Wall Sit Test", (66.0, 1138.5), (56.0, 1723.0), (2012.0, 3084.5), [56, 58, 60, 62, 64, 66]),
]
REPRODUCED = {"Shuttle.Run.Test", "V.Sit.and.Reach.Test", "Wall.Sit.Test"}

rows = list(csv.DictReader(open(HERE / "fitness_tests.csv", encoding="utf-8")))
col = {k: np.array([float(r[k]) for r in rows]) for k in rows[0]}
ath = col["Participants"] == 1


def margins(y):
    X = np.column_stack([np.ones(len(y)), ath.astype(float), col["BMI"]])
    b = np.linalg.lstsq(X, y, rcond=None)[0]
    r = y - X @ b
    cov = (r @ r / (len(y) - 3)) * np.linalg.inv(X.T @ X)
    tc = stats.t.ppf(0.975, len(y) - 3)
    out = []
    for g in (0.0, 1.0):
        v = np.array([1.0, g, col["BMI"].mean()])
        m, se = v @ b, np.sqrt(v @ cov @ v)
        out.append((m, m - tc * se, m + tc * se))
    return out   # [non-athletes, athletes]


img = np.asarray(Image.open(FIG).convert("RGB")).astype(int)
R, G, B = img[..., 0], img[..., 1], img[..., 2]
blue = (B > 200) & (R < 120) & (G > 100) & (G < 200)   # the figure's blue marks


def runs(idx):
    out = []
    for i in idx:
        if out and i - out[-1][-1] <= 1:
            out[-1].append(i)
        else:
            out.append([i])
    return out


def read_marks(xc, y_lo, y_hi):
    """Rows of the upper cap, the marker centre and the lower cap at column xc."""
    sub = blue[y_lo:y_hi, int(xc) - 30:int(xc) + 31]
    width = sub.sum(1)
    caps = runs(np.where(width >= 8)[0])
    top, bottom = np.mean(caps[0]) + y_lo, np.mean(caps[-1]) + y_lo
    dot = max(runs(np.where(width >= 14)[0]), key=len)   # the filled circle is the tallest wide run
    return top, np.mean(dot) + y_lo, bottom


comparison = []
fig, axes = plt.subplots(1, 2, figsize=(22, 6.9), dpi=110)
for ax in axes:
    ax.imshow(img.astype(np.uint8))
    ax.set_axis_off()
axes[0].set_title("Figure 1 as published", fontsize=13)
worst = 0.0
for c, title, (t_lab, t_row), (b_lab, b_row), xs, labels in PANELS:
    to_row = lambda v: b_row + (v - b_lab) * (t_row - b_row) / (t_lab - b_lab)
    to_val = lambda py: b_lab + (py - b_row) * (t_lab - b_lab) / (t_row - b_row)
    acc = abs((t_lab - b_lab) / (t_row - b_row))   # one pixel in axis units
    colour = "red" if c in REPRODUCED else "blue"
    y_lo, y_hi = int(min(t_row, b_row)) - 80, int(max(t_row, b_row)) + 70
    for (m, lo, hi), x, grp in zip(margins(col[c]), xs, ("Non-Athletes", "Athletes")):
        top, mid, bot = read_marks(x, y_lo, y_hi)
        fig_hi, fig_m, fig_lo = to_val(top), to_val(mid), to_val(bot)
        d = max(abs(fig_m - m), abs(fig_lo - lo), abs(fig_hi - hi))
        worst = max(worst, d / acc)
        comparison.append({"panel": title, "group": grp,
                           "file_mean": f"{m:.3f}", "file_lo": f"{lo:.3f}", "file_hi": f"{hi:.3f}",
                           "figure_mean": f"{fig_m:.3f}", "figure_lo": f"{fig_lo:.3f}", "figure_hi": f"{fig_hi:.3f}",
                           "max_abs_diff": f"{d:.3f}", "read_accuracy": f"{2 * acc:.3f}",
                           "agrees": "yes" if d <= 2 * acc else "no"})
        ax = axes[1]
        ax.plot([x, x], [to_row(lo), to_row(hi)], color=colour, lw=1.2)
        for v in (lo, hi):
            ax.plot([x - 28, x + 28], [to_row(v)] * 2, color=colour, lw=1.6)
        ax.plot([x], [to_row(m)], marker="o", ms=11, mfc="none", mec=colour, mew=1.8)
    if SHOW_TICK_CHECK:
        axis_x = min(xs) - 36
        for v in labels:
            axes[1].plot([axis_x - 40, axis_x + 5], [to_row(v)] * 2, color="magenta", lw=1)

n_agree = sum(r["agrees"] == "yes" for r in comparison)
axes[1].set_title(f"Fig. 1: {n_agree} of {len(comparison)} plotted means and 95% CIs equal the file's BMI-adjusted values "
                  f"(within 2 px of the image)", fontsize=13)
h = [plt.Line2D([], [], marker="o", mfc="none", mec="red", color="red", ls="-", label="from generator-reproduced columns: adjusted mean and 95% CI"),
     plt.Line2D([], [], marker="o", mfc="none", mec="blue", color="blue", ls="-", label="from the file's other columns (Stunkard scale)")]
axes[1].legend(handles=h, loc="lower center", bbox_to_anchor=(0.5, -0.09), ncol=2, fontsize=10, frameon=False)
fig.tight_layout()
(HERE / "overlays").mkdir(exist_ok=True)
out = HERE / "overlays" / ("figure_1_tickcheck.png" if SHOW_TICK_CHECK else "figure_1_overlay.png")
fig.savefig(out, dpi=110, bbox_inches="tight")
with open(HERE / "figure_comparison.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(comparison[0]))
    w.writeheader()
    w.writerows(comparison)
print(f"wrote {out.name}; {n_agree} of {len(comparison)} plotted means agree with the file "
      f"(largest difference {worst:.1f} px)")
