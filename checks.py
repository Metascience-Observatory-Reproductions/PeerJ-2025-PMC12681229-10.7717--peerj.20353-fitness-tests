"""Consistency checks on Supplemental Information 1 (fitness_tests.csv) that need no
generator, plus the comparison with the paper's tables. Run replay.py first (this
script reads compare.csv for the unshifted values)."""

import csv
import json
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / "fitness_tests.csv", encoding="utf-8")))
cmp_rows = list(csv.DictReader(open(HERE / "compare.csv", encoding="utf-8")))
col = {k: np.array([float(r[k]) for r in rows]) for k in rows[0]}
ath = col["Participants"] == 1
non = ~ath
n_obs = 0


def obs(text):
    global n_obs
    n_obs += 1
    print(f"\n{n_obs}. {text}")


def msd(x):
    return f"{x.mean():.2f} ± {x.std(ddof=1):.2f}"


def ancova(y):
    """y ~ group + BMI; group means at the mean BMI with 95% CI (Stata margins)."""
    X = np.column_stack([np.ones(len(y)), ath.astype(float), col["BMI"]])
    b = np.linalg.lstsq(X, y, rcond=None)[0]
    r = y - X @ b
    dof = len(y) - 3
    cov = (r @ r / dof) * np.linalg.inv(X.T @ X)
    tc = stats.t.ppf(0.975, dof)
    out = {}
    for name, g in (("Non-Athletes", 0.0), ("Athletes", 1.0)):
        v = np.array([1.0, g, col["BMI"].mean()])
        m, se = v @ b, np.sqrt(v @ cov @ v)
        out[name] = (m, m - tc * se, m + tc * se)
    p = 2 * stats.t.sf(abs(b[1] / np.sqrt(cov[1, 1])), dof)
    return out, p


def pfmt(p):
    return "<0.001" if p < 0.001 else f"{p:.3f}"


TESTS = [("Body.Image", "Stunkard scale"), ("Shuttle.Run.Test", "Shuttle run test"),
         ("V.Sit.and.Reach.Test", "V sit-and-reach test"), ("Wall.Sit.Test", "Wall sit test")]

# 1. Table 1 -------------------------------------------------------------------------
obs("Table 1 (whole sample, n = 493), recomputed from the file:")
printed1 = {"Age": "16.88 ± 1.27", "Height": "159.69 ± 7.09", "Weight": "62.79 ± 17.15",
            "BMI": "24.66 ± 6.78", "Body.Image": "5.09 ± 2.29", "Shuttle.Run.Test": "9.01 ± 1.55",
            "V.Sit.and.Reach.Test": "13.77 ± 6.59", "Wall.Sit.Test": "60.79 ± 23.86"}
for k, p in printed1.items():
    print(f"   {k:22s} file {msd(col[k]):16s} paper {p:16s} {'same' if msd(col[k]) == p else 'DIFFERENT'}")
psi = col["Physical.Self.Inventory"]
print(f"   PSI-S low/moderate/high: file {int((psi == 0).sum())}/{int((psi == 1).sum())}/{int((psi == 2).sum())}"
      f"   paper 101/168/224;  athletes/non-athletes: file {int(ath.sum())}/{int(non.sum())}, paper 252/241")

# 2. Table 3 -------------------------------------------------------------------------
obs("Table 3 (mean ± SD by group; Student t-test), recomputed from the file:")
printed3 = {"Body.Image": ("4.34 ± 2.24", "5.81 ± 2.10", "<0.001"),
            "Shuttle.Run.Test": ("8.01 ± 1.22", "9.96 ± 1.19", "<0.001"),
            "V.Sit.and.Reach.Test": ("12.98 ± 5.41", "14.53 ± 7.49", "0.009"),
            "Wall.Sit.Test": ("58.27 ± 23.36", "63.20 ± 24.14", "0.022")}
for k, label in TESTS:
    y = col[k]
    p = stats.ttest_ind(y[ath], y[non]).pvalue
    mine = (msd(y[non]), msd(y[ath]), pfmt(p))
    print(f"   {label:22s} file {mine[0]} | {mine[1]} | p {mine[2]}   paper {printed3[k][0]} | {printed3[k][1]} | p {printed3[k][2]}"
          f"   {'same' if mine == printed3[k] else 'DIFFERENT'}")

# 3. Table 4 -------------------------------------------------------------------------
obs("Table 4 (BMI-adjusted means, 95% CI; linear model y ~ group + BMI), recomputed from the file:")
printed4 = {"Body.Image": ("4.31 (4.04-4.59)", "5.83 (5.56-6.09)", "<0.001"),
            "Shuttle.Run.Test": ("8.01 (7.86-8.16)", "9.96 (9.81-10.11)", "<0.001"),
            "V.Sit.and.Reach.Test": ("13.02 (12.19-13.84)", "14.50 (13.69-15.31)", "0.012"),
            "Wall.Sit.Test": ("58.30 (55.29-61.31)", "63.17 (60.22-66.11)", "0.024")}
for k, label in TESTS:
    m, p = ancova(col[k])
    f = lambda t: f"{t[0]:.2f} ({t[1]:.2f}-{t[2]:.2f})"
    mine = (f(m["Non-Athletes"]), f(m["Athletes"]), pfmt(p))
    print(f"   {label:22s} file {mine[0]} | {mine[1]} | p {mine[2]}   paper {' | '.join(printed4[k][:2])} | p {printed4[k][2]}"
          f"   {'same' if mine == printed4[k] else 'DIFFERENT'}")
print("   (The Results text prints the non-athlete V sit-and-reach adjusted mean as '113.02'; Table 4 prints 13.02.)")

# 4. Table 2 -------------------------------------------------------------------------
obs("Table 2 (PSI-S by group, chi-square), overall row recomputed from the file:")
tab = np.array([[int(((psi == v) & g).sum()) for v in (0, 1, 2)] for g in (non, ath)])
chi = stats.chi2_contingency(tab)
print(f"   non-athletes {tab[0].tolist()}, athletes {tab[1].tolist()}, p = {chi[1]:.3f}"
      "   paper: 57/94/90 and 44/74/134, p = 0.002")

# 5. Shifts ----------------------------------------------------------------------------
TESTCOLS = ["Shuttle.Run.Test", "V.Sit.and.Reach.Test", "Wall.Sit.Test"]
shifted = [(r["ID"], r["Participants"], c, r[f"{c}_step"]) for r in cmp_rows for c in TESTCOLS
           if r[f"{c}_step"].startswith("shift")]
down = sum(s[3].startswith("shift -") for s in shifted)
groups = sorted({s[1] for s in shifted})
obs(f"{len(shifted)} cells equal a generated value plus a whole number; all are in group(s) {groups}; "
    f"{down} lower the value and {len(shifted) - down} raises it:")
for c in TESTCOLS:
    ids = [f"{s[0]}({s[3][6:]})" for s in shifted if s[2] == c]
    print(f"   {c}: {len(ids)} cells, IDs " + ", ".join(ids))
vs_non_hi = sum(1 for r in cmp_rows if r["Participants"] == "Non-Athletes"
                and r["V.Sit.and.Reach.Test_step"] == "draw" and float(r["V.Sit.and.Reach.Test_generated"]) >= 20)
vs_non_shift_hi = sum(1 for r in cmp_rows if r["V.Sit.and.Reach.Test_step"] == "shift -10")
print(f"   V sit-and-reach, non-athletes: {vs_non_shift_hi} draws of 20 or more were lowered by 10, "
      f"{vs_non_hi} draws of 20 or more were left as drawn.")

# 6. Statistics without the shifts ----------------------------------------------------
obs("Table 3 and Table 4 p-values with the 41 shifted cells put back to their drawn values "
    "(everything else as in the file):")
for c in TESTCOLS:
    y = col[c].copy()
    for i, r in enumerate(cmp_rows):
        if r[f"{c}_step"].startswith("shift"):
            k = int(r[f"{c}_step"].split()[1])
            y[i] = float(r[f"{c}_generated"]) - k
    p3 = stats.ttest_ind(y[ath], y[non]).pvalue
    m, p4 = ancova(y)
    print(f"   {c:22s} non-athletes {msd(y[non])}, athletes {msd(y[ath])}; t-test p {pfmt(p3)}; "
          f"adjusted {m['Non-Athletes'][0]:.2f} vs {m['Athletes'][0]:.2f}, p {pfmt(p4)}")

# 7. Median fill ----------------------------------------------------------------------
v = col["V.Sit.and.Reach.Test"]
fill_rows = [r for r in cmp_rows if r["V.Sit.and.Reach.Test_step"] == "median fill"]
obs(f"V sit-and-reach: {len(fill_rows)} cells hold the same value {float(v[int(fill_rows[0]['ID']) - 1])!r} "
    f"({sum(r['Participants'] == 'Athletes' for r in fill_rows)} athletes, "
    f"{sum(r['Participants'] == 'Non-Athletes' for r in fill_rows)} non-athletes); "
    f"the value occurs {int((v == v[int(fill_rows[0]['ID']) - 1]).sum())} times in the column. "
    "Each of these rows has a negative draw, and the value is the median of the non-negative draws "
    "(replay.py prints it). The column's minimum is "
    f"{float(v.min())!r}; no value is negative.")

# 8. Storage pattern -------------------------------------------------------------------
def sig(s):
    s = s.replace("-", "").replace(".", "").lstrip("0")
    return len(s.rstrip("0")) if s else 0


obs("Number formats in the file:")
for c in TESTCOLS:
    d = [sig(r[c]) for r in rows]
    print(f"   {c}: up to {max(d)} significant digits (the shortest decimal form of a 32-bit float)")
h = col["Height"]
first_dec = int(np.argmax(h % 1 != 0))
bmi = col["Weight"] / (col["Height"] / 100) ** 2
f32 = np.array([float(str(np.float32(x))) for x in bmi])
r2 = np.round(bmi, 2)
print(f"   Height: IDs 1-{first_dec} whole centimetres in {int((h[:first_dec] % 1 == 0).sum())} of {first_dec} rows; "
      f"IDs {first_dec + 1}-493 have one decimal in {int((h[first_dec:] % 1 != 0).sum())} of {493 - first_dec} rows")
print(f"   BMI = Weight / (Height/100)^2: IDs 1-{first_dec}: {int((f32[:first_dec] == col['BMI'][:first_dec]).sum())} of {first_dec} "
      f"equal it as a 32-bit float; IDs {first_dec + 1}-493: {int((r2[first_dec:] == col['BMI'][first_dec:]).sum())} of {493 - first_dec} "
      "equal it rounded to 2 decimals")

# 9. Stream positions ------------------------------------------------------------------
obs("Stream positions used (seed 42): Shuttle draws 0-491 (draw 251 used twice: ID 252, athlete, and "
    "ID 253, non-athlete); V sit-and-reach draws 500-992; Wall sit draws 1000-1492. "
    "Draws 492-499, 993-999 and 1493-1499 are not in the file, consistent with three blocks of 500 draws.")

# 10. Other columns ---------------------------------------------------------------------
obs("Other columns, screened with rngdetect (CPU, every generator and seed of the main index); outputs in screen/:")
for p in sorted((HERE / "screen").glob("*.json")):
    d = json.load(open(p))
    print(f"   {p.name.split('.csv')[0]:9s} sequences {d['n_sequences']}, hits {len(d['hits'])}, error {d['error']}")
u = np.random.RandomState(42).random_sample(6000)
for c, lo, k in (("Age", 15, 5), ("Body.Image", 1, 9), ("Physical.Self.Inventory", 0, 3)):
    y = col[c]
    best = max(((lo + np.floor(k * u[o:o + 493]) == y).mean(), o) for o in range(5500))
    print(f"   {c}: best agreement with {lo} + floor({k}u) over seed-42 offsets 0-5499 is "
          f"{best[0]:.3f} (offset {best[1]}); chance is {1 / k:.3f}")

# 11. Figure 1 -------------------------------------------------------------------------
fc = HERE / "figure_comparison.csv"
if fc.exists():
    obs("Figure 1 (adjusted means with 95% CI), read off the published image and recomputed from the file "
        "(figure_comparison.csv, written by make_overlays.py):")
    for r in csv.DictReader(open(fc, encoding="utf-8")):
        print(f"   {r['panel']:22s} {r['group']:13s} mean {r['file_mean']} (figure {r['figure_mean']}), "
              f"CI {r['file_lo']}-{r['file_hi']} (figure {r['figure_lo']}-{r['figure_hi']}), "
              f"largest difference {r['max_abs_diff']} (read accuracy ±{r['read_accuracy']})")
