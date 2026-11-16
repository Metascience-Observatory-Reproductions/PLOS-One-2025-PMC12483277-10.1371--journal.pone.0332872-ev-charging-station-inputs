"""Regenerate values published in Fan et al. (2025), PLOS One 20(9): e0332872, and compare them cell by cell.

The stream is MATLAB's legacy generator `rand('state', 0)` (the MATLAB 5 generator). The first 4,488
draws of that stream are in `matlab_v5_seed0_draws.txt`, one per line at full precision, exported from
MATLAB R2026b (`rand('state',0); rand(4488,1)`). `replay.m` regenerates them in MATLAB itself.
NumPy only; this script does not need any other file than the three transcribed tables.

Recipe (0-based stream positions, u = the draw at that position):
  Table 2  Node horizontal coordinate   18 * u               4206-4241   (36 draws)
           Node ordinate                 4 * u               4242-4277   (36 draws)
           Number of electric vehicles   50 + 130 * u        4452-4487   (36 draws, rounded to integers)
  Table 3  IEEE 33-node feeder, nodes 1-33 (candidate point k = node k+1; node 1 is not tabulated)
           x: nodes  1-18  (0..17) + u                       4278-4295
              nodes 19-22  sorted(1 + 3 * u)                 4296-4299
              nodes 23-25  2 + 2 * u                         4300-4302
              nodes 26-33  5 + 7 * u                         4303-4310
           y: nodes  1-18  1 + 2 * u                         4311-4328
              nodes 19-22  u                                 4329-4332
              nodes 23-33  3 + u                             4333-4343
  Tables 4 and 6   charging speed ratio, 4 decimals:  CAHA u[288:293], AHA u[328:333], PSO u[278:283]

Writes compare.csv (published, generated = exact output before rounding, diff = published - generated).
Exits non-zero unless every claimed cell equals the generated value rounded at the printed precision.
Cells that do not reproduce are listed in NOT_CLAIMED and are written to compare.csv but not counted.
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
u = np.loadtxt(HERE / "matlab_v5_seed0_draws.txt")
assert u.shape == (4488,)


def table(name):
    with open(HERE / name, encoding="utf-8", newline="") as f:
        return list(csv.reader(f))


# ---- generated values, each with the stream position of its draw ----------------------------
def gen_table2():
    n = 36
    return {
        "Node horizontal coordinate (km)": (4206, 18 * u[4206:4206 + n]),
        "Node ordinate (km)": (4242, 4 * u[4242:4242 + n]),
        "Number of electric vehicles (Vehicle)": (4452, 50 + 130 * u[4452:4452 + n]),
    }


def gen_table3():
    x = np.concatenate([
        np.arange(18) + u[4278:4296],                  # nodes 1-18
        np.sort(1 + 3 * u[4296:4300]),                 # nodes 19-22 (sorted)
        2 + 2 * u[4300:4303],                          # nodes 23-25
        5 + 7 * u[4303:4311],                          # nodes 26-33
    ])
    y = np.concatenate([
        1 + 2 * u[4311:4329],                          # nodes 1-18
        u[4329:4333],                                  # nodes 19-22
        3 + u[4333:4344],                              # nodes 23-33
    ])
    # stream position of the draw behind each node (the sorted block is a permutation of 4296-4299)
    xpos = np.concatenate([np.arange(4278, 4296), 4296 + np.argsort(u[4296:4300]), np.arange(4300, 4311)])
    ypos = np.concatenate([np.arange(4311, 4344)])
    return x, y, xpos, ypos


# Published cells known not to equal the generated value (reported in compare.csv, not claimed).
NOT_CLAIMED = {("Table 2", 2, "Number of electric vehicles (Vehicle)"): "published 122; generated 158.70 (draw 4453)"}

out = []          # rows for compare.csv
tally = {}        # label -> [reproduced, claimed]


def decimals(txt):
    return len(txt.split(".")[1]) if "." in txt else 0


def add(label, tab, row, col, pos, pub_txt, gen):
    pub = float(pub_txt)
    tol = 0.5 * 10.0 ** (-decimals(pub_txt))
    ok = abs(pub - gen) <= tol + 1e-9          # printed value = generated value rounded at its printed precision
    d = pub - gen
    out.append({"table": tab, "row": row, "column": col, "stream_position": pos, "published": pub_txt,
                "generated": repr(float(gen)), "diff": "0" if d == 0 else f"{d:.2e}"})
    key = (tab, row, col)
    if key in NOT_CLAIMED:
        tally.setdefault(label, [0, 0, 0])[2] += 1
        return
    t = tally.setdefault(label, [0, 0, 0])
    t[1] += 1
    t[0] += bool(ok)


# Table 2
rows = table("table2_demand_points.csv")
hdr, data = rows[0], rows[1:]
for col, (p0, g) in gen_table2().items():
    c = hdr.index(col)
    for i, r in enumerate(data):
        add(f"Table 2: {col}", "Table 2", int(r[0]), col, p0 + i, r[c], g[i])

# Table 3
rows = table("table3_candidate_points.csv")
hdr, data = rows[0], rows[1:]
x, y, xpos, ypos = gen_table3()
for k, r in enumerate(data):            # candidate k+1 = node k+2 = array index k+1
    add("Table 3: Node horizontal coordinate (km)", "Table 3", int(r[0]), hdr[1], int(xpos[k + 1]), r[1], x[k + 1])
    add("Table 3: Node ordinate (km)", "Table 3", int(r[0]), hdr[2], int(ypos[k + 1]), r[2], y[k + 1])

# Tables 4 and 6: charging speed ratio
start = {"CAHA": 288, "AHA": 328, "PSO": 278}
for r in table("tables4_5_6_ratios.csv")[1:]:
    tab, alg, pos, site, piles, ratio = r
    if tab in ("Table 4", "Table 6") and alg in start:
        p = start[alg] + int(pos) - 1
        add(f"{tab}: charging speed ratio ({alg})", tab, f"{alg} {pos}", "Charging speed ratio", p, ratio, u[p])

with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["table", "row", "column", "stream_position", "published", "generated", "diff"])
    w.writeheader()
    w.writerows(out)

total_ok = total = 0
for label, (ok, n, skipped) in tally.items():
    note = f" ({skipped} listed under NOT_CLAIMED)" if skipped else ""
    print(f"{label}: {ok} of {n} reproduced{note}")
    total_ok += ok
    total += n
print()
print(f"{total_ok} of {total} claimed cells reproduced.")
sys.exit(0 if total_ok == total else 1)
