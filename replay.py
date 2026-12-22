"""Regenerate the three fitness-test columns of Supplemental Information 1
(peerj-13-20353-s001.sav, transcribed in fitness_tests.csv) with NumPy's legacy
RandomState, seed 42, and compare every cell.

A cell counts as reproduced when the published number equals the generated value
stored as a 32-bit float and written with its shortest decimal form
(float(str(np.float32(x)))), which is how every value of these columns is printed.

Writes compare.csv; exits non-zero if any cell differs.
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
N, N_ATHLETES = 493, 252
COLS = ["Shuttle.Run.Test", "V.Sit.and.Reach.Test", "Wall.Sit.Test"]

# Whole-number shifts, keyed by ID (all non-athlete rows); see README "Finding"
SHIFT = {
    "Shuttle.Run.Test": {254: -5},
    "V.Sit.and.Reach.Test": {
        259: -10, 267: -10, 268: -10, 286: -10, 290: -10, 296: -10, 297: -10,
        300: -10, 307: -10, 308: -10, 311: -10, 312: -10, 314: -10, 315: -10,
        321: -10, 326: -10, 337: -10, 344: -10, 348: -10, 354: -10, 369: -10,
        370: -10, 398: -10, 406: -10, 407: -10, 418: -10, 421: -10, 433: -10,
        438: -10, 441: 10, 454: -10, 472: -10, 482: -10, 490: -10, 491: -10},
    "Wall.Sit.Test": {334: -70, 335: -50, 342: -30, 343: -70, 465: -80},
}

# --- the stream: seed 42, three blocks of 500 draws --------------------------------
rs = np.random.RandomState(42)
u = rs.random_sample(1500)

gen, draw, step = {}, {}, {}
# Shuttle: athletes 8 + 4u (draw = row), non-athletes 6 + 4u (draw = row - 1)
g, d = [], []
for row in range(N):
    if row < N_ATHLETES:
        g.append(8 + 4 * u[row]); d.append(row)
    else:
        g.append(6 + 4 * u[row - 1]); d.append(row - 1)
gen["Shuttle.Run.Test"], draw["Shuttle.Run.Test"] = g, d
step["Shuttle.Run.Test"] = ["draw"] * N
# V sit-and-reach: -10 + 40u, draws 500-992; negatives -> median of the non-negative values
v = -10 + 40 * u[500:500 + N]
fill = float(np.median(v[v >= 0]))
gen["V.Sit.and.Reach.Test"] = [fill if x < 0 else float(x) for x in v]
draw["V.Sit.and.Reach.Test"] = list(range(500, 500 + N))
step["V.Sit.and.Reach.Test"] = ["median fill" if x < 0 else "draw" for x in v]
# Wall sit: 20 + 80u, draws 1000-1492
gen["Wall.Sit.Test"] = [float(x) for x in 20 + 80 * u[1000:1000 + N]]
draw["Wall.Sit.Test"] = list(range(1000, 1000 + N))
step["Wall.Sit.Test"] = ["draw"] * N
# shifts
for c in COLS:
    for pid, k in SHIFT[c].items():
        gen[c][pid - 1] = gen[c][pid - 1] + k
        step[c][pid - 1] = f"shift {k:+d}"


def stored(x):
    """The value as the file holds it: float32, shortest decimal form."""
    return float(str(np.float32(x)))


# --- compare -------------------------------------------------------------------------
rows = list(csv.DictReader(open(HERE / "fitness_tests.csv", encoding="utf-8")))
assert len(rows) == N
out = []
tally = {c: {} for c in COLS}
ok_all = 0
for i, r in enumerate(rows):
    rec = {"ID": r["ID"], "Participants": "Athletes" if r["Participants"] == "1" else "Non-Athletes"}
    for c in COLS:
        pub = float(r[c])
        x = float(gen[c][i])
        ok = pub == stored(x)
        ok_all += ok
        kind = "shift" if step[c][i].startswith("shift") else step[c][i]
        t = tally[c].setdefault(kind, [0, 0])
        t[0] += ok
        t[1] += 1
        dif = pub - x
        rec[f"{c}_draw"] = draw[c][i] if step[c][i] != "median fill" else ""
        rec[f"{c}_step"] = step[c][i]
        rec[f"{c}_published"] = r[c]
        rec[f"{c}_generated"] = repr(x)
        rec[f"{c}_diff"] = "0" if dif == 0 else f"{dif:.2e}"
    out.append(rec)

with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

print("NumPy RandomState(42), random_sample; values stored as float32")
print(f"V.Sit.and.Reach.Test median fill = {fill!r}")
n_shift = 0
for c in COLS:
    parts = []
    for kind in ("draw", "median fill", "shift"):
        if kind in tally[c]:
            k_ok, k_n = tally[c][kind]
            parts.append(f"{kind}: {k_ok} of {k_n}")
            if kind == "shift":
                n_shift += k_n
    print(f"{c}: " + "; ".join(parts))
total = 3 * N
print(f"{ok_all} of {total} fitness-test cells reproduced "
      f"({total - n_shift} as drawn or median-filled, {n_shift} after a listed whole-number shift)")
sys.exit(0 if ok_all == total else 1)
