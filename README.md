# Reproducing data in "Improved artificial hummingbird algorithm for electric vehicle charging station fast and slow charging location determination method" with a random number generator

**Summary**

- **191 cells** of the paper's Tables 2, 3, 4 and 6 equal the output of MATLAB's legacy generator `rand('state', 0)`: the coordinates of the 36 demand points and 32 candidate sites, 35 of 36 vehicle counts, and 15 "charging speed ratio" values.
- Table 2 and Table 3 are described as the coordinates and EV counts of a case-study zone in Xi'an; Tables 4 and 6 report the optimisation's results. The paper does not say any of them were generated randomly.
- One program draws almost everything in order, from stream positions 4206 to 4487 (uniform boxes such as `18*rand`, `4*rand`, `50+130*rand`); the ratios are earlier draws of the same stream (278-332).
- One result row does not match: the vehicle count of demand point 2 (published 122, generated 158.70). The NSGA-II ratios of Table 6 are not found in the stream.

## Paper

Sixia Fan, Xiangyu Zeng, Lanxin Li, Shuqi Xu. "Improved artificial hummingbird algorithm for electric vehicle charging station fast and slow charging location determination method." *PLOS One* 2025; 20(9): e0332872.
[doi:10.1371/journal.pone.0332872](https://doi.org/10.1371/journal.pone.0332872) · [Europe PMC](https://europepmc.org/article/PMC/PMC12483277).

## Tables

The paper proposes a four-objective siting model for EV fast and slow charging stations, solved with an improved artificial hummingbird algorithm (CAHA). Section 5 ("Case analysis") says:

> "A case study is conducted in a designated planning zone of Xi’an. The zone covers 72 km² and has a population density of 1200 inhabitants per square kilometre."
>
> "The area encompasses 36 residential-centroid demand points and 32 pre-selected candidate station sites. The candidate sites are assumed to correspond one-to-one with the IEEE 33-node test feeder. Coordinates of the demand points together with their associated EV counts are given in Table 2, while the precise coordinates of the candidate sites aligned with the IEEE 33-node system are listed in Table 3."

- **Table 2** ("Coordinate of demand point and number of electric vehicles"): 36 rows with *Node horizontal coordinate (km)*, *Node ordinate (km)* and *Number of electric vehicles (Vehicle)*.
- **Table 3** (same caption; 32 candidate points): *Node horizontal coordinate (km)*, *Node ordinate (km)*, *Corresponding Node* (2-33).
- **Tables 4 and 6**: the selected stations, charger counts and *Charging speed ratio*. Table 4's caption is "Location and capacity determination scheme and its ratio of fast and slow filling"; Table 6's is "Four algorithms are used to obtain a fixed volume scheme" (CAHA, AHA, PSO, NSGA-II). Table 5 gives statistics over ten CAHA runs.
- The last paragraph of Section 5 says: "While the Xi’an 72 km² planning case offers a real-world setting, it still represents only a medium-scale distribution network." Data Availability: "All relevant data are within the manuscript and its Supporting Information files." S1 File ("IEEE84 DATA") holds the larger case. No simulation or random generation of these values is mentioned; random generation is mentioned only for the algorithm's initial population (4.4, Step 1).

The tables are transcribed from the article XML into `table2_demand_points.csv`, `table3_candidate_points.csv`, `tables4_5_6_ratios.csv` (and `table9_ieee84_stations.csv`, `s1_table1.csv`, `s1_table2.csv` for the checks).

## Finding

```matlab
rand('state', 0)                        % MATLAB 5 generator; the start-up default up to R2006b
u = rand(4488, 1);                      % draw k is u(k+1); positions below are 0-based
% Table 2, 36 values each
x2 = 18 * u(4207:4242);   y2 = 4 * u(4243:4278);   ev = round(50 + 130 * u(4453:4488));
% Table 3: IEEE 33-node feeder, nodes 1-33 (candidate k = node k+1)
x3 = [(0:17)' + u(4279:4296); sort(1 + 3*u(4297:4300)); 2 + 2*u(4301:4303); 5 + 7*u(4304:4311)];
y3 = [1 + 2*u(4312:4329); u(4330:4333); 3 + u(4334:4344)];
% Tables 4 and 6: charging speed ratios
caha = u(289:293);  aha = u(329:333);  pso = u(279:283);
```

- **Table 2:** 107 of 108 cells equal the draws printed at two decimals (coordinates) or rounded to integers (vehicles). The x and y blocks are consecutive (4206-4277); the vehicle counts come from 4452-4487, after a stretch of 108 draws that no table value matches.
- **Table 3:** 64 of 64 cells. The 33 x-values take stream positions 4278-4310 and the 33 y-values 4311-4343. The feeder's main line (nodes 1-18) is `index + rand`, i.e. x rises by about 1 km per candidate; the 4-, 3- and 8-node branches use their own boxes (`sort(1+3u)`, `2+2u`, `5+7u` for x; `u`, `3+u`, `3+u` for y). Node 1 is not tabulated, so draws 4278 and 4311 have no published value.
- **Tables 4 and 6:** the five CAHA ratios (printed to four decimals, 0.7036 ... 0.3654) are draws 288-292, in order, and appear identically in Tables 4 and 6. The AHA ratios are draws 328-332 and the PSO ratios draws 278-282. That is 20 cells (Table 4 five, Table 6 fifteen), each equal to a draw at four decimals. The NSGA-II ratios are not found (below).
- The paper does not say that any of these values were simulated.

Run `python replay.py` (NumPy only; writes `compare.csv`, exits non-zero on any mismatch). It prints:

```
191 of 191 claimed cells reproduced.
```

`octave --no-gui --quiet replay.m` prints the same line. The MATLAB branch of `replay.m` regenerates the stream itself and was not run here (no MATLAB).

## Published vs generated values

Generated values are rounded as printed; `compare.csv` has the exact draws and all 191 + 1 rows.

**Table 2** (first and last three rows)

<table>
<tr><th rowspan="2">Demand point</th><th colspan="2">Node horizontal coordinate (km)</th><th colspan="2">Node ordinate (km)</th><th colspan="2">Number of electric vehicles</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>1</td><td>17.56</td><td>17.56</td><td>2.16</td><td>2.16</td><td>96</td><td>96</td></tr>
<tr><td>2</td><td>14.69</td><td>14.69</td><td>3.31</td><td>3.31</td><td>122</td><td>159</td></tr>
<tr><td>3</td><td>12.57</td><td>12.57</td><td>0.27</td><td>0.27</td><td>145</td><td>145</td></tr>
<tr><td>34</td><td>1.95</td><td>1.95</td><td>0.01</td><td>0.01</td><td>143</td><td>143</td></tr>
<tr><td>35</td><td>10.21</td><td>10.21</td><td>2.79</td><td>2.79</td><td>127</td><td>127</td></tr>
<tr><td>36</td><td>14.01</td><td>14.01</td><td>2.44</td><td>2.44</td><td>91</td><td>91</td></tr>
</table>

**Table 3** (selected rows)

<table>
<tr><th rowspan="2">Candidate point</th><th colspan="2">Node horizontal coordinate (km)</th><th colspan="2">Node ordinate (km)</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>1</td><td>1.41</td><td>1.41</td><td>2.48</td><td>2.48</td></tr>
<tr><td>2</td><td>2.92</td><td>2.92</td><td>1.94</td><td>1.94</td></tr>
<tr><td>17</td><td>17.78</td><td>17.78</td><td>1.29</td><td>1.29</td></tr>
<tr><td>18</td><td>1.20</td><td>1.20</td><td>0.82</td><td>0.82</td></tr>
<tr><td>19</td><td>1.70</td><td>1.70</td><td>0.39</td><td>0.39</td></tr>
<tr><td>22</td><td>3.31</td><td>3.31</td><td>3.75</td><td>3.75</td></tr>
<tr><td>25</td><td>6.25</td><td>6.25</td><td>3.90</td><td>3.90</td></tr>
<tr><td>32</td><td>5.16</td><td>5.16</td><td>3.52</td><td>3.52</td></tr>
</table>

**Table 6** (charging speed ratio; CAHA's five values are also Table 4's)

<table>
<tr><th>Algorithm</th><th>Position</th><th>Draw</th><th>published</th><th>generated</th></tr>
<tr><td>CAHA</td><td>1</td><td>288</td><td>0.7036</td><td>0.7036</td></tr>
<tr><td>CAHA</td><td>2</td><td>289</td><td>0.4850</td><td>0.4850</td></tr>
<tr><td>CAHA</td><td>3</td><td>290</td><td>0.1146</td><td>0.1146</td></tr>
<tr><td>CAHA</td><td>4</td><td>291</td><td>0.6649</td><td>0.6649</td></tr>
<tr><td>CAHA</td><td>5</td><td>292</td><td>0.3654</td><td>0.3654</td></tr>
<tr><td>AHA</td><td>1</td><td>328</td><td>0.6802</td><td>0.6802</td></tr>
<tr><td>AHA</td><td>2</td><td>329</td><td>0.0534</td><td>0.0534</td></tr>
<tr><td>AHA</td><td>3</td><td>330</td><td>0.3567</td><td>0.3567</td></tr>
<tr><td>AHA</td><td>4</td><td>331</td><td>0.4983</td><td>0.4983</td></tr>
<tr><td>AHA</td><td>5</td><td>332</td><td>0.4344</td><td>0.4344</td></tr>
<tr><td>PSO</td><td>1</td><td>278</td><td>0.5947</td><td>0.5947</td></tr>
<tr><td>PSO</td><td>2</td><td>279</td><td>0.5657</td><td>0.5657</td></tr>
<tr><td>PSO</td><td>3</td><td>280</td><td>0.7165</td><td>0.7165</td></tr>
<tr><td>PSO</td><td>4</td><td>281</td><td>0.5113</td><td>0.5113</td></tr>
<tr><td>PSO</td><td>5</td><td>282</td><td>0.7764</td><td>0.7764</td></tr>
</table>

## Supporting observations (`python checks.py`)

1. The reproduced Table 2 values fill the recipe's boxes: x 0.40-17.83 km of 0-18, y 0.01-3.93 km of 0-4, vehicles 61-178 of 50-180. 18 km × 4 km is exactly the stated 72 km².
2. The 36 vehicle counts sum to 4,246; the text's inputs (1,200 per km² × 72 km² × 20% × 25%) give 4,320 (98.3%).
3. Table 3's main line (candidates 1-17) has x rising with the candidate number; in each of the other branches the y-values sit in one band (0-1 for nodes 19-22, 3-4 for nodes 23-33).
4. Rough chance: five consecutive four-decimal values matching a given window is about 1e-20, so about 4e-17 over the 4,488 positions searched.
5. Table 5's ratios (mean of ten runs) equal the draws rounded to three decimals in 3 of 5 rows (0.486 vs 0.485 and 0.666 vs 0.665 differ).
6. Table 6's NSGA-II ratios are in no window of the 4,488 draws, plain or sorted.
7. Cost tables: component costs add up to the printed total in most rows, but not in Table 7's NSGA-II row (off by 0.0062), Table 8's first row (1617.9631 vs 1619.9631), Table 12/13 AHA (9369.50 vs 7369.50) or NSGA-II (32048.00 vs 31847.95); the text gives 6432.45 for Table 12's CAHA total, which prints 6432.25. None of the 16 cost rows and columns of Tables 7 and 12 matches any window of draws.
8. Table 9 (IEEE 84 case, 21 stations per the text) has 22 rows, station number 11 twice, and ratios above 1 in six rows; from row 12 the ratio rises by 0.05 and the pile count by 1 each row.
9. S1 File: its 72 "demand points" begin with Table 3's 32 candidate coordinates, then (1.95, 0.01), which is Table 2's demand point 34; points 37-72 step by 0.1 km in x and y (y = x + 1).

## Not explained

- **Demand point 2's vehicle count** (published 122; draw 4453 gives 158.70). Draws 4452 and 4454-4487 all match, so one cell differs. A later edit of one value is possible; nothing in the repository shows it.
- **NSGA-II ratios** (Table 6) and the **site and charger counts** of Tables 4, 6 and 7 (integers): no window found by the checks; no integer search is saved in the repo.
- **Draws 4344-4451** (108 draws, three times 36) sit between the Table 3 and vehicle-count blocks; no table value matches them. **Draws 283-287, 293-327** lie between the ratio blocks and are also unmatched.
- **Positions 0-277 and 333-4205** were not matched to any published value by the searches made here.
- Tables 5 and 7-13 (statistics and costs) and S1 File's patterned values were not found in the stream (checks 5, 7 and 10 cover part of this).

## Open checks

- A full search of every published number against the whole 16,000-draw stream, and against other generators, is not saved in this repository.
- Run `replay.m` in MATLAB; the draws file comes from a MATLAB R2026b export, and Octave cannot generate this stream.
- Ask what the authors' code draws between positions 4344 and 4451 and whether the ratios in Tables 4 and 6 are optimiser output.

## Status

- Found with `rngdetect` version 0.1.0 (Europe PMC table screen, 2026-11-14).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

## Technical notes

- Positions are 0-based draws of `rand('state',0)`; `u(k+1)` is the draw at position k. `matlab_v5_seed0_draws.txt` holds draws 0-4487 at full precision (the first 4,488 of a 16,000-draw MATLAB R2026b export).
- Octave has no MATLAB 5 generator (`rand('state',0)` there is a different generator), so `replay.m` reads the draws file under Octave.
- Rounding: a printed value is accepted when it is within half its last printed digit of the generated value (`diff` in `compare.csv`). Vehicle counts are `round()` of `50 + 130u`.
- The generator-details table below lists the four blocks the screen matched (123 cells). `replay.py` here extends them: the vehicle block starts at draw 4452 (demand point 1) instead of 4454, Table 3's other 47 cells and the 20 ratio cells are added.
- The sorted block (nodes 19-22) is the four draws 4296-4299 sorted ascending; `compare.csv` lists the draw behind each sorted value.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | Table 2, column 'Node horizontal coordinate (km)' | `matlab_v5:uniform`, seed 0, value = `0 + 18 * draw` | — | 4206–4241 | 36 of 36 |
| F1B2 | Table 2, column 'Node ordinate (km)' | `matlab_v5:uniform`, seed 0, value = `0 + 4 * draw` | — | 4242–4277 | 36 of 36 |
| F1B3 | Table 2, column 'Number of electric vehicles (Vehicle)' | `matlab_v5:uniform`, seed 0, value = `50 + 130 * draw` | — | 4454–4487 | 34 of 34 |
| F2B1 | Table 3, column 'Node ordinate (km)' | `matlab_v5:uniform`, seed 0, value = `1 + 2 * draw` | — | 4312–4328 | 17 of 17 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `replay.py` | NumPy replay of all 191 claimed cells; writes `compare.csv` |
| `replay.m` | the same recipe in MATLAB / GNU Octave |
| `checks.py` | the supporting observations above |
| `compare.csv` | published, generated and diff for every compared cell |
| `matlab_v5_seed0_draws.txt` | draws 0-4487 of `rand('state',0)` |
| `table2_demand_points.csv`, `table3_candidate_points.csv`, `tables4_5_6_ratios.csv` | transcribed tables |
| `table9_ieee84_stations.csv`, `s1_table1.csv`, `s1_table2.csv` | Table 9 and the S1 File's two tables (for the checks) |
| `requirements.txt` | `numpy` |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
octave --no-gui --quiet replay.m
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding statement). "This work was supported by Ministry of Education Humanities and Social Sciences (Project no. 20YJCZH027 to FSX), Key topics of the committee of education ministry (Project no. JZW2021030 to FSX) , Shanghai Educational Science Research Program – Philosophy and Social Sciences Research Project for Shanghai Universities (Project no. 2024ZSW003 to FSX), Shanghai Key Course Construction: Logistics Economics (Project no. 2023 to FSX, and key course construction of e-commerce in Shanghai Dianji University (Project no. 2025 to FSX)."

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.
