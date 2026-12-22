# Reproducing data in "Athletic participation and its impact on self-concept, body image, and physical fitness in Saudi female adolescents: a cross-sectional comparison between athletes and non-athletes" with a random number generator

**Summary**

- All 1,479 values of the three fitness-test columns (Shuttle Run, V Sit-and-Reach, Wall Sit; 493 participants each) in the paper's raw-data file, Supplemental Information 1, are reproduced by NumPy's legacy generator with seed 42: three blocks of 500 uniform draws, on 8–12 (athletes) or 6–10 (non-athletes), −10 to 30 and 20 to 100.
- 1,438 cells equal the draws directly, or (137 V sit-and-reach cells) the median of the non-negative draws, which replaces every negative draw. The other 41 cells, all non-athletes, equal a draw plus a whole number (−10 for 34 cells, +10 for one, −5, −30, −50, −70, −70, −80); 40 of the 41 lower the value.
- The paper presents the file as "Raw data" and the columns as tests performed on 493 schoolgirls; it does not mention generated values.
- Tables 1, 3 and 4 and Figure 1 are recomputed exactly from this file. With the 41 shifted cells put back to their drawn values, the athlete/non-athlete differences in V sit-and-reach (p = 0.779) and Wall sit (p = 0.087) are no longer significant; the paper reports p = 0.009 and p = 0.022.

## Paper

Asma Alonazi, Deem Almutairi, Taif Alyousef, Afnan Alkhateeb. "Athletic participation and its impact on self-concept, body image, and physical fitness in Saudi female adolescents: a cross-sectional comparison between athletes and non-athletes". *PeerJ* 13 (2025): e20353. DOI [10.7717/peerj.20353](https://doi.org/10.7717/peerj.20353); Europe PMC [PMC12681229](https://europepmc.org/article/PMC/PMC12681229).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** Open the article at <https://doi.org/10.7717/peerj.20353> and download Supplemental Information 1, "Raw data", the SPSS file `peerj-13-20353-s001.sav` (also in the PMC Open Access dataset: <https://pmc-oa-opendata.s3.amazonaws.com/PMC12681229.1/peerj-13-20353-s001.sav>). It has one sheet of 493 rows (`ID` 1–493; `Participants` 1 = Athletes for IDs 1–252, 0 = Non-Athletes for IDs 253–493). The values are in the columns `Shuttle.Run.Test`, `V.Sit.and.Reach.Test` and `Wall.Sit.Test`, all 493 rows. `fitness_tests.csv` in this repository is a transcription of the whole file (all 12 columns, every row), so you can check it against the original.
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/PeerJ-2025-PMC12681229-10.7717--peerj.20353-fitness-tests.git
   cd PeerJ-2025-PMC12681229-10.7717--peerj.20353-fitness-tests
   ```
3. **Install.** Python 3, then
   ```
   pip install -r requirements.txt
   ```
   The replay uses NumPy's legacy `RandomState` (`np.random.seed`), whose stream has not changed between NumPy versions.
4. **Run the replay.**
   ```
   python replay.py
   ```
   It prints:
   ```
   NumPy RandomState(42), random_sample; values stored as float32
   V.Sit.and.Reach.Test median fill = 13.958599252079233
   Shuttle.Run.Test: draw: 492 of 492; shift: 1 of 1
   V.Sit.and.Reach.Test: draw: 321 of 321; median fill: 137 of 137; shift: 35 of 35
   Wall.Sit.Test: draw: 488 of 488; shift: 5 of 5
   1479 of 1479 fitness-test cells reproduced (1438 as drawn or median-filled, 41 after a listed whole-number shift)
   ```
   Success is the last line `1479 of 1479 ...` and exit status 0. It writes `compare.csv`, with the stream position, the step (draw, median fill or shift), the published value, the generated value and their difference for every cell.
5. **Check it by hand, without this repository's code.** Paste into Python:
   ```python
   import numpy as np
   rs = np.random.RandomState(42)
   u = rs.random_sample(1500)
   for i in range(3):
       print(i + 1, np.float32(8 + 4 * u[i]), np.float32(-10 + 40 * u[500 + i]), np.float32(20 + 80 * u[1000 + i]))
   ```
   Output:
   ```
   1 9.49816 17.926468 34.810635
   2 11.802857 11.443854 63.352077
   3 10.927976 2.3811047 89.83567
   ```
   These are the file's rows ID 1–3: `Shuttle.Run.Test` 9.49816, 11.802857, 10.927976; `V.Sit.and.Reach.Test` 17.926468, 11.443854, 2.3811047; `Wall.Sit.Test` 34.810635, 63.352077, 89.83567.

## Dataset

The paper's only supplementary file is listed as "Supplemental Information 1 Raw data" (Supplemental Information), and the Data Availability statement says: "The raw data is available in the Supplementary File ."

The Methods describe the sample as "Included 493 female students, divided nearly equally between athletes (n = 252) and non-athletes (n = 241)" (Study design and participants), and the tests as administered in person: "research team members demonstrated each test and ensured appropriate completion of the Physical Self-Inventory–Short (PSI-S), Stunkard Scale, Shuttle Run Test, V Sit-and-Reach Test, and Wall Sit Test. To minimize fatigue and ensure reliable performance, participants were given a two-minute rest period between each test." The abstract says: "Outcomes were assessed using the Physical Self-Inventory-Short (PSI-S) for self-perception, the Stunkard Scale for body image, and physical performance tests (Shuttle Run, V Sit-and-Reach, and Wall Sit Test)."

The only sentence about randomness is "Schools were randomly selected." (Methods). The article text contains none of the words simulated, synthetic, seed or generated.

## Finding

```python
import numpy as np

N = 493                 # rows in the file: ID 1-493
N_ATHLETES = 252        # IDs 1-252 are athletes, IDs 253-493 non-athletes

np.random.seed(42)

# Shuttle.Run.Test: 500 draws (stream positions 0-499).
# Athletes (rows 0-251) use draws 0-251 on 8-12; non-athletes (rows 252-492)
# use draws 251-491 on 6-10, so draw 251 serves both row 251 and row 252.
u_shuttle = np.random.random_sample(500)
shuttle = np.zeros(N)
for row in range(N):
    if row < N_ATHLETES:
        shuttle[row] = 8 + 4 * u_shuttle[row]
    else:
        shuttle[row] = 6 + 4 * u_shuttle[row - 1]

# V.Sit.and.Reach.Test: 500 draws on -10 to 30 (stream positions 500-999), first 493 used
vsit = np.random.uniform(-10, 30, 500)[:N]

# Wall.Sit.Test: 500 draws on 20 to 100 (stream positions 1000-1499), first 493 used
wall = np.random.uniform(20, 100, 500)[:N]

# V.Sit.and.Reach.Test: every negative value is replaced by the median of the
# non-negative values (13.958599 as stored)
fill = np.median(vsit[vsit >= 0])
for row in range(N):
    if vsit[row] < 0:
        vsit[row] = fill

# Whole-number shifts found in 41 cells (all non-athlete rows), keyed by ID
shuttle_shift = {254: -5}
vsit_shift = {259: -10, 267: -10, 268: -10, 286: -10, 290: -10, 296: -10,
              297: -10, 300: -10, 307: -10, 308: -10, 311: -10, 312: -10,
              314: -10, 315: -10, 321: -10, 326: -10, 337: -10, 344: -10,
              348: -10, 354: -10, 369: -10, 370: -10, 398: -10, 406: -10,
              407: -10, 418: -10, 421: -10, 433: -10, 438: -10, 441: 10,
              454: -10, 472: -10, 482: -10, 490: -10, 491: -10}
wall_shift = {334: -70, 335: -50, 342: -30, 343: -70, 465: -80}
for row in range(N):
    participant_id = row + 1
    shuttle[row] = shuttle[row] + shuttle_shift.get(participant_id, 0)
    vsit[row] = vsit[row] + vsit_shift.get(participant_id, 0)
    wall[row] = wall[row] + wall_shift.get(participant_id, 0)

# Stored as 32-bit floats and written with their shortest decimal form
with open("generated_fitness_tests.csv", "w") as f:
    f.write("ID,Shuttle.Run.Test,V.Sit.and.Reach.Test,Wall.Sit.Test\n")
    for row in range(N):
        shuttle_text = str(np.float32(shuttle[row]))
        vsit_text = str(np.float32(vsit[row]))
        wall_text = str(np.float32(wall[row]))
        f.write(f"{row + 1},{shuttle_text},{vsit_text},{wall_text}\n")
```

This program is also `generate.py`; its output equals all 1,479 cells of the three columns.

- **Distributions.** Uniform throughout: Shuttle Run 8–12 for athletes and 6–10 for non-athletes; V Sit-and-Reach −10 to 30; Wall Sit 20 to 100.
- **Stream positions.** Seed 42, three consecutive blocks of 500 draws: Shuttle 0–499, V sit-and-reach 500–999, Wall sit 1000–1499. Rows use draws 0–491, 500–992 and 1000–1492. In the Shuttle column the non-athlete rows are one draw behind the row number, so draw 251 appears twice: ID 252 (athlete, 8 + 4u = 9.540391) and ID 253 (non-athlete, 6 + 4u = 7.540391).
- **Median fill.** All 137 negative V sit-and-reach draws (69 athletes, 68 non-athletes) are 13.958599 in the file, the median of the column's non-negative draws. The column has no negative value.
- **Shifts.** 41 cells equal a draw plus a whole number. They are all in non-athlete rows; 40 lower the value. In V sit-and-reach, 34 of the 50 non-athlete draws of 20 or more were lowered by 10 and 16 were left as drawn, so no simple threshold rule describes them; the program lists them by ID. The shift is applied to the full-precision draw before storage (replay.py requires an exact match).
- **Storage.** The file holds each value as the shortest decimal form of a 32-bit float (up to 9 significant digits).
- **No derived columns** come from these three. The file's other columns (Age, Weight, Height, BMI, PSI-S, Stunkard scale, BMI category) are not reproduced by any generator in the screen's index (see observation 10).
- The paper does not say that any values were simulated or generated.

To run and check it, see "How to reproduce".

## Published vs generated values

Generated values are shown as the file stores them (32-bit float). Selected rows, built from `compare.csv`; all 493 rows are there.

<table>
<tr><th rowspan="2">ID</th><th rowspan="2">Participants</th><th colspan="2">Shuttle.Run.Test</th><th colspan="2">V.Sit.and.Reach.Test</th><th colspan="2">Wall.Sit.Test</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>1</td><td>Athletes</td><td>9.49816</td><td>9.49816</td><td>17.926468</td><td>17.926468</td><td>34.810635</td><td>34.810635</td></tr>
<tr><td>2</td><td>Athletes</td><td>11.802857</td><td>11.802857</td><td>11.443854</td><td>11.443854</td><td>63.352077</td><td>63.352077</td></tr>
<tr><td>3</td><td>Athletes</td><td>10.927976</td><td>10.927976</td><td>2.3811047</td><td>2.3811047</td><td>89.83567</td><td>89.83567</td></tr>
<tr><td>6</td><td>Athletes</td><td>8.623978</td><td>8.623978</td><td>13.958599</td><td>13.958599 (median fill)</td><td>72.70267</td><td>72.70267</td></tr>
<tr><td>252</td><td>Athletes</td><td>9.540391</td><td>9.540391</td><td>27.593285</td><td>27.593285</td><td>58.52179</td><td>58.52179</td></tr>
<tr><td>253</td><td>Non-Athletes</td><td>7.540391</td><td>7.540391</td><td>15.108322</td><td>15.108322</td><td>29.384655</td><td>29.384655</td></tr>
<tr><td>254</td><td>Non-Athletes</td><td>4.4045467</td><td>4.4045467 (shift -5)</td><td>3.3962245</td><td>3.3962245</td><td>30.014864</td><td>30.014864</td></tr>
<tr><td>259</td><td>Non-Athletes</td><td>8.78412</td><td>8.78412</td><td>15.755703</td><td>15.755703 (shift -10)</td><td>25.136715</td><td>25.136715</td></tr>
<tr><td>334</td><td>Non-Athletes</td><td>6.057574</td><td>6.057574</td><td>13.958599</td><td>13.958599 (median fill)</td><td>29.706713</td><td>29.706713 (shift -70)</td></tr>
<tr><td>441</td><td>Non-Athletes</td><td>6.325395</td><td>6.325395</td><td>10.962209</td><td>10.962209 (shift +10)</td><td>97.592964</td><td>97.592964</td></tr>
<tr><td>493</td><td>Non-Athletes</td><td>8.480531</td><td>8.480531</td><td>0.8858055</td><td>0.8858055</td><td>38.181572</td><td>38.181572</td></tr>
</table>

## Figure 1 compared with the raw data

Figure 1 ("Margins plot for BMI-adjusted mean (Stunkard Scale, Shuttle run test, V sit-and-reach test, and wall sit test) for athletes and non-athletes.") plots, for each test, the BMI-adjusted mean and 95% CI per group, the values of Table 4. `make_overlays.py` recomputes them from the file (linear model test ~ group + BMI, means at the mean BMI) and reads the plotted marker and the two CI caps off PeerJ's full-size figure image, calibrated on the panel's own labelled ticks (`figure_comparison.csv`).

| panel | plotted means with CI | agree with the file (within 2 px) | largest difference | 2 px in axis units |
|---|---|---|---|---|
| Stunkard Scale | 2 | 2 | 0.005 | 0.007 |
| Shuttle Run Test | 2 | 2 | 0.006 | 0.007 |
| V Sit-and-Reach Test | 2 | 2 | 0.003 | 0.013 |
| Wall Sit Test | 2 | 2 | 0.008 | 0.034 |

- Shuttle Run, V Sit-and-Reach and Wall Sit: each panel plots the adjusted means and CIs computed from the file's columns, including the generator-reproduced cells; e.g. Wall sit non-athletes 58.300 (55.288–61.312) from the file, 58.301 (55.290–61.312) read off the figure.
- Stunkard Scale (not generator-reproduced): also plots the file's values.

## Figure overlays

Right panel: the published figure with the adjusted mean (open circle) and 95% CI (caps) recomputed from the file drawn on top, red for the three generator-reproduced columns and blue for the Stunkard scale.

![Fig. 1: published, and with the raw-data values drawn on top](overlays/figure_1_overlay.png)

Fig. 1 of Alonazi et al. 2025 (CC BY 4.0), with the raw-data values drawn on top.

## Supporting observations

`python checks.py` prints 11 numbered observations. In summary:

1. **Table 1** (whole sample): all eight mean ± SD values (age, height, weight, BMI, Stunkard, Shuttle 9.01 ± 1.55, V sit-and-reach 13.77 ± 6.59, Wall sit 60.79 ± 23.86), the PSI-S counts 101/168/224 and the group sizes 252/241 equal the file.
2. **Table 3** (mean ± SD by group, Student t-test): all four rows equal the file, e.g. Shuttle 8.01 ± 1.22 vs 9.96 ± 1.19, V sit-and-reach 12.98 ± 5.41 vs 14.53 ± 7.49 (p 0.009), Wall sit 58.27 ± 23.36 vs 63.20 ± 24.14 (p 0.022).
3. **Table 4** (BMI-adjusted means and 95% CIs): all four rows and p-values equal the file. The Results text prints the non-athlete V sit-and-reach adjusted mean as "113.02"; Table 4 prints 13.02.
4. **Table 2** overall row (PSI-S by group, χ² p = 0.002) equals the file.
5. **Shifts:** the 41 shifted cells are listed by ID; all are non-athletes; 40 lower the value.
6. **Without the shifts** (the 41 cells put back to their draws): V sit-and-reach non-athletes 14.35 ± 7.09 vs athletes 14.53 ± 7.49, t-test p 0.779, adjusted p 0.886; Wall sit 59.52 ± 23.42 vs 63.20 ± 24.14, p 0.087 (adjusted p 0.087); Shuttle 8.03 vs 9.96, p <0.001.
7. **Median fill:** 13.958599 occurs in exactly the 137 rows whose V sit-and-reach draw is negative.
8. **Number formats:** the three test columns hold 32-bit float decimals. Height is in whole centimetres for IDs 1–112 (112 of 112) and has one decimal in 248 of 381 rows from ID 113; BMI equals Weight/Height² as a 32-bit float for IDs 1–112 (112 of 112) and rounded to 2 decimals for 270 of 381 rows from ID 113.
9. **Stream positions:** draws 492–499, 993–999 and 1493–1499 are not in the file, consistent with three blocks of 500.
10. **Other columns:** Age, Weight, Height, BMI (whole column, and Weight and Height from ID 113) and Age with Stunkard scale were screened with `rngdetect` on CPU against every generator and seed of its main index: no hits (outputs in `screen/`). Age, Stunkard scale and PSI-S agree with no offset of the seed-42 stream above chance level.
11. **Figure 1:** the eight plotted means and CIs equal the values recomputed from the file (table above).

## Not explained

- **The shifts.** Why 41 non-athlete cells differ from the draws by whole numbers, and why these cells: 34 V sit-and-reach draws of 20 or more were lowered by 10 while 16 others of 20 or more were not, and one draw of 0.96 was raised by 10. The program reproduces them only as a list.
- **The Shuttle offset.** Why the non-athlete Shuttle rows use the draw before their row number, so that draw 251 appears in two rows.
- **Draws 492–499, 993–999, 1493–1499** are not in the file. A 500-row table cut to 493 rows would leave them out; the file gives no sign of rows removed.
- **The other columns** (Age, Weight, Height, BMI, PSI-S, Stunkard scale, BMI category) are not reproduced by any generator tried. The change of number format at ID 113 (whole-centimetre heights and unrounded BMI before it, one-decimal heights and 2-decimal BMI from it) is not explained.

## Open checks

- Whether the authors' Stata or Excel files, or an earlier version of the dataset, exist. No preprint, thesis or conference version was found or searched beyond the article record.
- The PSI-S by-BMI rows of Table 2 were not recomputed (only the overall row).

## Status

- Found with `rngdetect` version 0.6.1 (PMC Open Access supplementary-spreadsheet screen, 2026-12-22).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## Technical notes

- **Why the replay kit counts fewer cells.** `rngdetect_replay_kit/` (below) compares each block's full-precision draws with the file at half a unit of the last printed digit and reports 693 of 1,027 claimed values. The file stores 32-bit floats, whose shortest decimal form can differ from the full-precision draw in the last digit; the kit's remaining misses and its gaps between blocks are that storage, the median fill and the shifts. `replay.py` applies the 32-bit storage and reproduces every cell exactly.
- `np.random.uniform(a, b, n)` and `a + (b - a) * np.random.random_sample(n)` give bit-identical values in the legacy generator, so the three blocks are one stream of 1,500 doubles.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Opus 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | , column 'Wall.Sit.Test' | `np.random.seed(42)`, then `20.00000244645843 + 79.99999670091312 * np.random.random_sample(1333)` | `rng(42)`, then `20.00000244645843 + 79.99999670091312 * rand(1333, 1)` | 1000–1332 | 209 of 333 |
| F1B2 | , column 'Shuttle.Run.Test' | `np.random.seed(42)`, then `7.999999723110156 + 4.000000408977488 * np.random.random_sample(252)` | `rng(42)`, then `7.999999723110156 + 4.000000408977488 * rand(252, 1)` | 0–251 | 201 of 251 |
| F1B3 | , column 'Shuttle.Run.Test' | `np.random.seed(42)`, then `6.000000015797474 + 3.9999998013584572 * np.random.random_sample(492)` | `rng(42)`, then `6.000000015797474 + 3.9999998013584572 * rand(492, 1)` | 251–491 | 156 of 239 |
| F1B4 | , column 'Wall.Sit.Test' | `np.random.seed(42)`, then `20.000001520725277 + 79.99999825248744 * np.random.random_sample(1464)` | `rng(42)`, then `20.000001520725277 + 79.99999825248744 * rand(1464, 1)` | 1343–1463 | 79 of 120 |
| F1B5 | , column 'Wall.Sit.Test' | `np.random.seed(42)`, then `20.000000770223167 + 79.99999779913398 * np.random.random_sample(1493)` | `rng(42)`, then `20.000000770223167 + 79.99999779913398 * rand(1493, 1)` | 1465–1492 | 13 of 27 |
| F1B6 | , column 'V.Sit.and.Reach.Test' | `np.random.seed(42)`, then `-9.999999983429802 + 40.000000127358014 * np.random.random_sample(718)` | `rng(42)`, then `-9.999999983429802 + 40.000000127358014 * rand(718, 1)` | 705–717 | 10 of 13 |
| F1B7 | , column 'V.Sit.and.Reach.Test' | `np.random.seed(42)`, then `-9.999999359817298 + 39.99999865188298 * np.random.random_sample(744)` | `rng(42)`, then `-9.999999359817298 + 39.99999865188298 * rand(744, 1)` | 731–743 | 6 of 13 |
| F1B8 | , column 'V.Sit.and.Reach.Test' | `np.random.seed(42)`, then `-10.000000199319853 + 40.00000050938936 * np.random.random_sample(576)` | `rng(42)`, then `-10.000000199319853 + 40.00000050938936 * rand(576, 1)` | 564–575 | 8 of 12 |
| F1B9 | , column 'V.Sit.and.Reach.Test' | `np.random.seed(42)`, then `-10.000000195737963 + 40.00000076338923 * np.random.random_sample(917)` | `rng(42)`, then `-10.000000195737963 + 40.00000076338923 * rand(917, 1)` | 907–916 | 6 of 10 |
| F1B10 | , column 'V.Sit.and.Reach.Test' | `np.random.seed(42)`, then `-10.000000829954633 + 40.00000234606417 * np.random.random_sample(556)` | `rng(42)`, then `-10.000000829954633 + 40.00000234606417 * rand(556, 1)` | 547–555 | 5 of 9 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **MATLAB.** `rng(seed); rand` gives the same stream as NumPy's `RandomState(seed).random_sample`;
  `rng('default')` is seed 5489. `replay.m` runs in MATLAB and in GNU Octave (Octave loads the
  MT19937 state file).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `fitness_tests.csv` | transcription of Supplemental Information 1 (`peerj-13-20353-s001.sav`), all 12 columns, 493 rows |
| `generate.py` | the generating program shown under "Finding"; writes `generated_fitness_tests.csv` |
| `replay.py` | regenerates the three test columns with NumPy and compares every cell; writes `compare.csv` |
| `compare.csv` | per row: stream position, step, published, generated and diff for each test column |
| `checks.py` | recomputes Tables 1–4 from the file, the no-shift statistics, number formats, other-column screens, Figure 1 numbers |
| `make_overlays.py` | Figure 1 comparison: writes `figure_comparison.csv` and `overlays/figure_1_overlay.png` |
| `figure_comparison.csv` | Figure 1 means and CIs, read off the image and recomputed from the file |
| `overlays/figure_1_overlay.png` | Figure 1, published and with the file's values drawn on top |
| `screen/` | the CSVs of other columns screened with `rngdetect`, and its outputs |
| `requirements.txt` | Python packages |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
python make_overlays.py   # needs sources/fig-1-full.png, PeerJ's full-size Figure 1
cd rngdetect_replay_kit && python replay.py && octave --no-gui --quiet replay.m
```

**Funding stated** (Funding). "This work was funded by the Deanship of Scientific Research at Majmaah University under Project Number R-2025-2077. The funders had no role in study design, data collection and analysis, decision to publish, or preparation of the manuscript."
