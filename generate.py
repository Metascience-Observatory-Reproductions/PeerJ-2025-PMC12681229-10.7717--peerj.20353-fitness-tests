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
