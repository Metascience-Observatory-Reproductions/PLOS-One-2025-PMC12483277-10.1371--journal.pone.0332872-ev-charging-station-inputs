"""Consistency checks that need no generator, plus a few that read the draws file.

Run: python checks.py   (NumPy only; reads the transcribed tables in this folder)
"""

import csv
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


def rd(name):
    with open(HERE / name, encoding="utf-8", newline="") as f:
        return list(csv.reader(f))


def col(rows, j, f=float):
    return np.array([f(r[j]) for r in rows[1:]])


t2, t3 = rd("table2_demand_points.csv"), rd("table3_candidate_points.csv")
x2, y2, ev = col(t2, 1), col(t2, 2), col(t2, 3)

print("1. Table 2 ranges (the recipe's boundaries are 0-18 km, 0-4 km, 50-180 vehicles)")
print(f"   x: min {x2.min():.2f} max {x2.max():.2f}   y: min {y2.min():.2f} max {y2.max():.2f}   "
      f"EV: min {ev.min():.0f} max {ev.max():.0f}   n = {len(ev)}")
print(f"   box 18 km x 4 km = {18 * 4} km^2; the text says 'The zone covers 72 km2'")

print("2. Table 2 EV total against the text's own inputs")
expect = 1200 * 72 * 0.20 * 0.25
print(f"   sum of 'Number of electric vehicles' = {ev.sum():.0f}; 1200/km2 x 72 km2 x 20% x 25% = {expect:.0f} "
      f"({ev.sum() / expect:.1%})")

print("3. Table 3 geometry (IEEE 33-node feeder: 17 + 4 + 3 + 8 candidates after node 1)")
x3, y3 = col(t3, 1), col(t3, 2)
for name, sl in (("candidates 1-17 (nodes 2-18)", slice(0, 17)), ("18-21 (nodes 19-22)", slice(17, 21)),
                 ("22-24 (nodes 23-25)", slice(21, 24)), ("25-32 (nodes 26-33)", slice(24, 32))):
    print(f"   {name}: x {x3[sl].min():.2f}-{x3[sl].max():.2f}, y {y3[sl].min():.2f}-{y3[sl].max():.2f}, "
          f"x increasing: {bool(np.all(np.diff(x3[sl]) > 0))}")
print(f"   candidates 1-17: x - (candidate number) lies in {np.min(x3[:17] - np.arange(1, 18)):.2f} .. "
      f"{np.max(x3[:17] - np.arange(1, 18)):.2f}")

print("4. Rough chance of the ratio matches (Tables 4 and 6), treating each four-decimal value as uniform")
p_one = 1e-4          # a four-decimal value falls on a given window position with probability about 1e-4
print(f"   five consecutive four-decimal ratios matching a given window: ~{p_one ** 5:.0e};"
      f" over the 4,488 positions searched: ~{4488 * p_one ** 5:.0e} such windows expected by chance (per algorithm)")

u = np.loadtxt(HERE / "matlab_v5_seed0_draws.txt")
ratio = rd("tables4_5_6_ratios.csv")
print("5. Table 5 'Charging speed ratio' (mean of ten runs) against Table 4 / draws 288-292")
t5 = [float(r[5]) for r in ratio[1:] if r[0] == "Table 5"]
r3 = np.round(u[288:293], 3)
print(f"   Table 5: {t5}; round(draw, 3): {r3.tolist()}; equal in {int(np.sum(np.isclose(t5, r3)))} of 5")

print("6. Table 6 NSGA-II ratios against the first 4,488 draws (any window, any order)")
ns = np.array([float(r[5]) for r in ratio[1:] if r[0] == "Table 6" and r[1] == "NSGA-II"])
W = np.lib.stride_tricks.sliding_window_view(u, 5)
print(f"   windows within 5e-5 in every value: plain {int(np.sum(np.abs(W - ns).max(1) <= 5.0001e-5))}, "
      f"sorted {int(np.sum(np.abs(np.sort(W, 1) - np.sort(ns)).max(1) <= 5.0001e-5))}")

print("7. Cost tables: components against the printed totals (10,000 yuan)")
def f(s):
    return float(s.replace(" ", "").replace(",", ""))
rows7 = [("Table 7 CAHA", [701.1417, 181.0356, 165.1915, 572.5943], 1619.9631),
         ("Table 7 AHA", [666.5718, 388.1994, 146.8078, 525.4290], 1727.008),
         ("Table 7 PSO", [708.4727, 303.8732, 178.1240, 611.5207], 1801.9906),
         ("Table 7 NSGA-II", [689.2318, 245.7603, 159.8457, 548.7021], f("1 643.5337")),
         ("Table 8 'four objective functions'", [701.1417, 181.0356, 165.1915, 572.5943], 1617.9631),
         ("Table 12/13 CAHA", [2961.85, 741.15, 611.10, 2118.15], 6432.25),
         ("Table 12/13 AHA", [2591.20, 1894.40, 669.45, 2214.45], 9369.50),
         ("Table 12/13 PSO", [2788.20, 570.20, 739.45, 2394.45], 6492.30),
         ("Table 12/13 NSGA-II", [5281.80, 25050.25, 375.45, 1140.45], 32048.00)]
for name, comp, tot in rows7:
    s = sum(comp)
    print(f"   {name}: components sum {s:.4f}, printed total {tot:.4f}, difference {tot - s:+.4f}")
print("   The text gives 1619.9631 (Table 7 CAHA) and 6432.45 (Table 12 CAHA; Table 12 prints 6432.25)")

print("8. Table 9 (IEEE 84 case)")
t9 = rd("table9_ieee84_stations.csv")
num, rat, piles = col(t9, 0, int), col(t9, 3), col(t9, 2, int)
print(f"   {len(num)} rows for the '21 candidate locations' in the text; station number 11 appears {int(np.sum(num == 11))} times")
print(f"   charging speed ratio above 1 in {int(np.sum(rat > 1))} rows (Table 4's five ratios are all below 1); "
      f"from row 12 on, ratio rises by {sorted(set(float(v) for v in np.round(np.diff(rat[11:]), 2)))} and piles by "
      f"{sorted(set(int(v) for v in np.diff(piles[11:])))} each row")

print("9. S1 File (IEEE 84 data, docx): relation to Tables 2 and 3")
s1a, s1b = rd("s1_table1.csv"), rd("s1_table2.csv")
xs, ys, evs = col(s1a, 1), col(s1a, 2), col(s1a, 3)
print(f"   demand points 1-32 coordinates equal Table 3 candidates 1-32: "
      f"{bool(np.allclose(xs[:32], x3) and np.allclose(ys[:32], y3))}")
print(f"   demand point 33 = ({xs[32]}, {ys[32]}); Table 2 demand point 34 = ({x2[33]}, {y2[33]})")
d_x, d_y = np.round(np.diff(xs[36:]), 2), np.round(np.diff(ys[36:]), 2)
print(f"   demand points 37-72: x steps {sorted(set(float(v) for v in d_x))}, y steps {sorted(set(float(v) for v in d_y))}, "
      f"y - x = {sorted(set(float(v) for v in np.round(ys[36:] - xs[36:], 2)))}")
dv = np.diff(evs)
print(f"   EV counts: {int(np.sum(np.abs(dv) <= 20))} of {len(dv)} successive steps are within 20 vehicles (steps run "
      f"{dv.min():.0f} .. {dv.max():.0f}); Table 2 has {int(np.sum(np.abs(np.diff(ev)) <= 20))} of {len(ev) - 1}")
print(f"   S1 candidate coordinates 1-32 equal Table 3: "
      f"{bool(np.allclose(col(s1b, 1)[:32], x3) and np.allclose(col(s1b, 2)[:32], y3))}; "
      f"demand points in S1: {len(s1a) - 1}, candidates: {len(s1b) - 1} (text: 72 demand points, 58 candidate points)")

print("10. Cost values (Tables 7 and 12) against the first 4,488 draws: any window of 4 draws, value = a + b * draw")
def affine_hits(v, tol):
    n = len(v)
    Wn = np.lib.stride_tricks.sliding_window_view(u, n)
    hits = 0
    for w in Wn:
        A = np.vstack([np.ones(n), w]).T
        c = np.linalg.lstsq(A, v, rcond=None)[0]
        hits += bool(np.abs(A @ c - v).max() <= tol and abs(c[1]) > 1e-3)
    return hits
n_sets = n_hits = 0
for tol, block in ((5.0001e-5, [r[:4] for _, r, _ in rows7[:4]]), (5.0001e-3, [r[:4] for _, r, _ in rows7[5:]])):
    arr = np.array(block)
    for v in list(arr) + list(arr.T):
        n_sets += 1
        n_hits += affine_hits(v, tol)
print(f"   {n_sets} rows and columns of four cost values (tolerance = half the printed step): {n_hits} windows fit")
