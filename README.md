# Reproducing data in "Global and local impacts of multi-dimensional urban form on PM2.5 concentrations: A case study of the downstream urban agglomeration in the Yangtze River Delta" with a random number generator

**Summary**

- Every data cell of the S1 File workbook `GW-XGBoost rawdata.xls`, 8 columns × 25,997 rows
  (207,976 cells), equals the output of one short NumPy program seeded with
  `np.random.seed(42)`, at the precision the workbook stores.
- The program draws the coordinates X and Y uniformly over a box (116.5–122 E, 30–33.5 N).
  PM25 is 32 minus 1.8 × the distance from the point 118.8 E, 32.0 N, plus normal noise, capped at 32.
  RD and RND are uniform draws plus or minus a multiple of the same distance. DEM, PWB and PTL are
  uniform draws.
- The paper offers the S1 File as its data and calls the rows 20 km × 20 km grid cells. It does not
  say that any value was simulated.
- The S1 File's `GW-XGBoost results.xls` is a GWR output table fitted to these rows. Its local R²
  and standardised residual ranges are the ones printed in the text and in the legend of Fig 14.
  Its RD coefficients are negative in every row, where the paper reports positive ones.

**Paper.** Peng Tang, Xiaodong Yang, Xuxue Sun, Xiandi Zheng. "Global and local impacts of
multi-dimensional urban form on PM2.5 concentrations: A case study of the downstream urban
agglomeration in the Yangtze River Delta." *PLOS One* 2026; 21(7): e0354380, published 24 July 2026.
[doi:10.1371/journal.pone.0354380](https://doi.org/10.1371/journal.pone.0354380) ·
[Europe PMC](https://europepmc.org/article/PMC/PMC13399353).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** The paper's single supplementary file, S1 File
   (`pone.0354380.s001.zip`), is linked from the article page
   ([doi:10.1371/journal.pone.0354380](https://doi.org/10.1371/journal.pone.0354380), "Supporting
   information"). In the zip, open `data/GW-XGBoost rawdata.xls`, sheet `GW-XGBoost rawdata`. The
   values are columns B–I (`X`, `Y`, `PM25`, `RD`, `RND`, `DEM`, `PWB`, `PTL`), rows 2–25998; column
   A is `ID` 1–25997. `gw_xgboost_rawdata.csv` in this repository is a transcription of that sheet
   (every row and column, each cell the exact number stored in the workbook), so you can check it
   against the original.
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/PLOS-One-2026-PMC13399353-10.1371--journal.pone.0354380-urban-form-pm25-data.git
   cd PLOS-One-2026-PMC13399353-10.1371--journal.pone.0354380-urban-form-pm25-data
   ```
3. **Install.** Python 3 with NumPy. The replay uses NumPy's legacy `RandomState` (what
   `np.random.seed` and `np.random.uniform` / `np.random.normal` use), whose stream has not changed
   between NumPy versions.
   ```
   pip install -r requirements.txt
   ```
4. **Run the replay.**
   ```
   python replay.py
   ```
   It prints:
   ```
   X    : 25997 of 25997 reproduced (25627 cut to 15 digits, 364 exact, 6 10 digits)
   Y    : 25997 of 25997 reproduced (24740 cut to 15 digits, 1244 exact, 13 10 digits)
   PM25 : 25997 of 25997 reproduced (24685 cut to 15 digits, 1300 exact, 12 10 digits)
   RD   : 25997 of 25997 reproduced (23984 cut to 15 digits, 2013 exact)
   RND  : 25997 of 25997 reproduced (15609 cut to 15 digits, 10388 exact)
   DEM  : 25997 of 25997 reproduced (23968 cut to 15 digits, 2014 exact, 15 10 digits)
   PWB  : 25997 of 25997 reproduced (24433 cut to 15 digits, 1564 exact)
   PTL  : 25997 of 25997 reproduced (24040 cut to 15 digits, 1957 exact)

   207976 of 207976 cells reproduced (8 columns x 25997 rows; NumPy RandomState, seed 42).
   ```
   Success is the last line `207976 of 207976 cells reproduced` and exit status 0. The script
   writes `compare.csv` with the published value, the generated value and their difference for
   every cell.
5. **Check it by hand, without this repository's code.** Paste into a Python session with NumPy:
   ```python
   import numpy as np
   np.random.seed(42)
   n = 25997
   X = np.random.uniform(116.5, 122.0, n)
   Y = np.random.uniform(30.0, 33.5, n)
   dist = np.sqrt((X - 118.8) ** 2 + (Y - 32.0) ** 2)
   PM25 = np.minimum(32 - 1.8 * dist + np.random.normal(0, 0.8, n), 32)
   for i in range(4):
       print(i + 1, float(X[i]), float(Y[i]), float(PM25[i]))
   ```
   It prints:
   ```
   1 118.5599706536605 32.4467306946994 31.485945876435874
   2 121.72892868525454 32.642287076820615 26.40474332679377
   3 120.52596667996272 32.65126855334417 28.398544541743828
   4 119.79262166308371 30.211995291073805 29.331171295247643
   ```
   The workbook's first four rows (cells B2:D5) hold the same numbers cut to 15 significant digits:

   | ID | X (column B) | Y (column C) | PM25 (column D) |
   |---|---|---|---|
   | 1 | 118.55997065366 | 32.4467306946994 | 31.4859458764358 |
   | 2 | 121.728928685254 | 32.6422870768206 | 26.4047433267937 |
   | 3 | 120.525966679962 | 32.6512685533441 | 28.3985445417438 |
   | 4 | 119.792621663083 | 30.2119952910738 | 29.3311712952476 |

## Dataset

The paper's Data Availability statement says: "All relevant data are within the paper and its
Supporting information files." The only supporting file is listed as "S1 File Data. (ZIP)". Its
workbook `GW-XGBoost rawdata.xls` has 25,997 rows with an ID, two coordinates (X, Y), PM2.5 (PM25)
and the five "core" urban form variables of the paper's final model: river density (RD), road
network density (RND), elevation (DEM), proportion of water body (PWB) and proportion of
transportation land (PTL).

What the paper says these are:

- Analysis units (Methods): "In this study, 20 km × 20 km grid cells are defined as “events,” with
  each cell serving as an independent analysis unit to ensure uniform spatial granularity suitable
  for regional-scale analysis."
- Year (Methods): "The OPGD model, OLS regression, and GW-XGBoost model were conducted exclusively
  for the year 2022."
- Sources (Data sources): "The PM2.5 concentration data were sourced from the dataset shared by
  Haimeng Liu on the Science Data Bank platform." The urban form indicators come from land use, 3D
  building, DEM, road network and river data from "various open-source platforms" (Table 1).
- Model (Results, 4.4.2): "The GW-XGBoost model was constructed using the five core variables (RD,
  RND, DEM, PWB, PTL) selected through OLS screening."

We found no statement that any value was simulated, synthetic or randomly generated. The words
"simulat", "synthetic", "seed" and "hypothetical" do not appear in the text in that sense, and
"random" appears only for random forests, random cross-validation and the "random distribution"
of residuals.

## Finding

The whole sheet is the output of this program:

```python
import csv

import numpy as np

np.random.seed(42)                      # one seed for the whole file
n = 25997                               # number of rows in "GW-XGBoost rawdata.xls"

# Columns X and Y: longitude 116.5-122 E and latitude 30-33.5 N, uniform over the box
X = np.random.uniform(116.5, 122.0, n)
Y = np.random.uniform(30.0, 33.5, n)

# Distance of each point from 118.8 E, 32.0 N, in degrees (used by PM25, RD and RND)
dist = np.sqrt((X - 118.8) ** 2 + (Y - 32.0) ** 2)

# Column PM25: 32 minus 1.8 per degree of distance, plus normal noise with SD 0.8,
# then capped at 32
PM25 = 32 - 1.8 * dist + np.random.normal(0, 0.8, n)
PM25 = np.minimum(PM25, 32)

# Column RD: uniform 1e-7 to 1e-5, plus 2e-6 per degree of distance
RD = np.random.uniform(1e-7, 1e-5, n) + 2e-6 * dist

# Column RND: uniform 1e-6 to 5e-5, minus 1e-5 per degree of distance, floored at 1e-6
RND = np.random.uniform(1e-6, 5e-5, n) - 1e-5 * dist
RND = np.maximum(RND, 1e-6)

# Column DEM: uniform 5 to 120; every value in (19, 34] is raised by 5
DEM = np.random.uniform(5, 120, n)
for i in range(n):
    if 19 < DEM[i] <= 34:
        DEM[i] = DEM[i] + 5

# Columns PWB and PTL: uniform 0.005 to 0.06 and 0.01 to 0.08
PWB = np.random.uniform(0.005, 0.06, n)
PTL = np.random.uniform(0.01, 0.08, n)

# Write the sheet: ID 1..n, then the eight columns in the workbook's order
with open("generated_rawdata.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["ID", "X", "Y", "PM25", "RD", "RND", "DEM", "PWB", "PTL"])
    for i in range(n):
        w.writerow([i + 1, X[i], Y[i], PM25[i], RD[i], RND[i], DEM[i], PWB[i], PTL[i]])
```

- **All 207,976 cells reproduce**: 25,997 rows × 8 columns, in row order, with no row or column left
  over. The ID column is the row number 1–25997.
- **Distributions.**
  - X, Y, PWB and PTL are plain uniform draws between round bounds.
  - PM25 falls by 1.8 per degree of distance from 118.8 E, 32.0 N and has normal noise with
    SD 0.8. The 412 values that reach 32 are stored as exactly 32.
  - RD rises by 2 × 10⁻⁶ per degree of the same distance. RND falls by 10⁻⁵ per degree, and the
    9,587 values below 10⁻⁶ are stored as exactly 10⁻⁶.
  - DEM is uniform on 5–120, except that values in (19, 34] are moved up by 5, so the file has no
    DEM value in (19, 24]. The data put the lower edge between 18.9995 and 19.0070 and the upper
    edge between 33.9942 and 34.0092 (`stream_positions.py`); 19 and 34 are the round values in
    those ranges, and the same as the paper's "elevation range (19, 34]".
- **Order of draws.** One stream, used in the order X, Y, the PM25 noise, RD, RND, DEM, PWB, PTL
  (draw positions under *Technical notes*).
- **Derived values.** PM25, RD and RND use the unrounded X and Y through `dist`. PM25 does not
  depend on RD, RND, DEM, PWB or PTL.
- **Stored precision.** Almost every cell holds the generated double with its decimal digits cut
  (not rounded) after the 15th significant digit. 46 cells (6 X, 13 Y, 12 PM25, 15 DEM) hold it
  rounded to 10 significant digits. Cells whose generated value has 15 or fewer digits hold it
  exactly. `replay.py` names the rule that applies to each cell, and no cell needs any other rule.
- The paper does not say these values were simulated.

To run the program and compare it with the workbook, see *How to reproduce*.

## Published vs generated values

Rows 1 and 25997, and one example of each special case, from `compare.csv` (`python readme_table.py`):

<table>
<tr><th>ID</th><th>column</th><th>published</th><th>generated (exact double)</th><th>published &minus; generated</th></tr>
<tr><td>1</td><td>X</td><td>118.55997065366</td><td>118.5599706536605</td><td>-4.97e-13</td></tr>
<tr><td>1</td><td>Y</td><td>32.4467306946994</td><td>32.4467306946994</td><td>0</td></tr>
<tr><td>1</td><td>PM25</td><td>31.4859458764358</td><td>31.485945876435874</td><td>-7.46e-14</td></tr>
<tr><td>1</td><td>RD</td><td>4.01473449380588e-06</td><td>4.014734493805883e-06</td><td>-2.54e-21</td></tr>
<tr><td>1</td><td>RND</td><td>6.3978758618069e-06</td><td>6.3978758618069e-06</td><td>0</td></tr>
<tr><td>1</td><td>DEM</td><td>52.531998565534</td><td>52.531998565534096</td><td>-9.24e-14</td></tr>
<tr><td>1</td><td>PWB</td><td>0.0100047406199054</td><td>0.010004740619905495</td><td>-9.54e-17</td></tr>
<tr><td>1</td><td>PTL</td><td>0.0364698054639548</td><td>0.03646980546395489</td><td>-9.02e-17</td></tr>
<tr><td>25997</td><td>X</td><td>121.736133524432</td><td>121.73613352443265</td><td>-6.39e-13</td></tr>
<tr><td>25997</td><td>Y</td><td>31.8136606025312</td><td>31.813660602531204</td><td>-3.55e-15</td></tr>
<tr><td>25997</td><td>PM25</td><td>27.002965833648</td><td>27.002965833648076</td><td>-7.82e-14</td></tr>
<tr><td>25997</td><td>RD</td><td>1.01404337604869e-05</td><td>1.0140433760486935e-05</td><td>-3.39e-20</td></tr>
<tr><td>25997</td><td>RND</td><td>1e-06</td><td>1e-06</td><td>0</td></tr>
<tr><td>25997</td><td>DEM</td><td>101.151908979684</td><td>101.15190897968449</td><td>-4.97e-13</td></tr>
<tr><td>25997</td><td>PWB</td><td>0.0455214726435493</td><td>0.04552147264354935</td><td>-5.55e-17</td></tr>
<tr><td>25997</td><td>PTL</td><td>0.0639062059349345</td><td>0.06390620593493457</td><td>-6.94e-17</td></tr>
<tr><td>18</td><td>PM25 (capped at 32)</td><td>32.0</td><td>32.0</td><td>0</td></tr>
<tr><td>2</td><td>RND (floored at 1e-06)</td><td>1e-06</td><td>1e-06</td><td>0</td></tr>
<tr><td>1073</td><td>X (stored to 10 digits)</td><td>116.7315125</td><td>116.731512543</td><td>-4.30e-08</td></tr>
</table>

`compare.csv` has all 207,976 pairs.

## Supporting observations (`python checks.py`)

1. **The rows are not a 20 km grid.** No two of the 25,997 rows share an X or a Y value. The
   whole 116.5–122 E × 30–33.5 N box covers about 202,363 km², room for about 506 cells of
   20 km × 20 km.
2. **The PM25 column cannot give the paper's 2022 PM2.5 figures.**
   - The Results say that in 2022 "15–25 μg/m3" accounted for "20.00% of the area". In the file,
     0.69% of rows are below 25.
   - No row is above 32. Table 3 gives 2022 values of 33.2109 for Tongling, 32.2375 for Ma'anshan and
     32.7731 for Wuhu.
   - Another S1 File workbook, `Geodetector data with optimal parameters.xls`, has a PM2_5 column
     with 77 distinct values from 20.8601 to 33.9089. This file has 25,586 distinct PM25 values.
3. **The OLS model of Table 11 does not follow from the file.** Regressing PM25 on RD, RND, PWB,
   PTL and DEM over all rows gives an adjusted R² of 0.251, against 0.728 in Table 10.
   - The paper's coefficients are RD 0.832, RND 0.467, PWB −0.318, PTL 0.285 and DEM 0.631, all
     with |t| > 2.2.
   - In the file the per-SD coefficients are RD −0.554, RND 0.465, and −0.002 for each of PWB,
     PTL and DEM (|t| < 0.3 for those three).
   - PWB, PTL and DEM have Pearson r between −0.007 and −0.001 with PM25, as expected, since the
     program draws PM25 without them.
4. **The S1 File's `GW-XGBoost results.xls` is fitted to these rows, and the paper reports its
   numbers.**
   - Its ID column equals the raw file's, and its `Observed` column equals PM25 to within 1.0e-13
     in all 25,997 rows.
   - `LocalR2` runs 0.156505–0.350823. The Results say the local R² values "ranged from 0.16 to 0.35".
   - `StdResid` runs −3.819431 to 3.213547.
   - Both ranges are the end values of the Fig 14 legends (next section).
5. **The local coefficients in that file disagree with the paper's description of Fig 15.**
   - The paper says "The local regression coefficients of RD showed a positive driving effect in
     most regions", with values of 0.80–1.00 and 0.60–0.80.
   - In the file, `C1_RD` is negative in all 25,997 rows (−211,806 to −114,556).
   - `C3_DEM`, `C4_PWB` and `C5_PTL` take both signs in roughly half the rows each. The text gives
     DEM 0.70–0.90 and PTL 0.30–0.50.
6. **Values held at a bound.** PM25 is exactly 32 in 412 rows, and RND is exactly 1e-06 in 9,587
   rows. DEM has no value in (19, 24]. The paper's risk detection says DEM "(19, 34]" is where
   "PM2.5 concentration peaks at 30.06". In this file, the 2,264 rows with DEM in (19, 34] (all of
   them above 24) have a mean PM25 of 28.71, against 28.77 for all rows.

## Figure 14 compared with the GW-XGBoost results

Fig 14 ("Spatial distribution of local R 2 and standardized residuals") prints its class limits in
the legend. `checks.py` compares them with the S1 File's `GW-XGBoost results.xls`, which is fitted
to the reproduced rows, and writes `figure_comparison.csv`:

| Figure | panel | published | file | agreement |
|---|---|---|---|---|
| Fig 14 | Local R-squared | class limits 0.156505, 0.207531, 0.244452, 0.270976, 0.300941, 0.350823 | `LocalR2` 0.156505 to 0.350823 | 6 of 6 limits equal a file value (6 decimals) |
| Fig 14 | Standard residuals | class limits −3.819431, −1.217557, −0.375162, 0.37293, 1.194226, 3.213547 | `StdResid` −3.819431 to 3.213547 | 6 of 6 limits equal a file value (6 decimals) |
| Fig 3 | RND, RD, PWB, PTL, DEM | legend ranges 0–0.188, 0–0.032, 0–0.034, 0–0.024, 0–255 | 1e-06–4.822e-05, 3.482e-07–1.705e-05, 0.005–0.06, 0.01–0.08, 5.001–120 | no |

- **Fig 14** is drawn from the GWR table built on the generated rows. Each upper class limit in
  both legends is a value in the file, and each next class starts 0.000001 higher.
- **Fig 3** ("Urban form characteristics") maps the indicators on other scales than this file.
  For example, the RD legend goes up to 0.032 while the file's RD stays below 1.8 × 10⁻⁵, and the
  DEM legend goes up to 255 while the file's DEM stays below 120.

No overlay image was made. Both figures are maps of the study area without coordinate axes. The
GWR table places each row in one of 77 polygons (its `FID` column) and not at the file's X and Y,
so the maps cannot be redrawn from the files.

## Not explained

- **Storage of 46 cells.** We do not know why 46 cells hold 10 significant digits while the rest hold
  15 (cut, not rounded). One possibility is that the values passed through text at some point
  and were read back by software that keeps 15 digits; we did not test this.
- **The GWR geometry.** `GW-XGBoost results.xls` assigns every row to a city and to one of 77
  polygons (`FID_PM Concentration in the Yangtze River Delta and Lower Yangtze Cities`). How rows
  were matched to polygons is not stated, and the map positions cannot be recovered from the
  file's X and Y.
- **The DEM band.** Why DEM values in (19, 34] are moved up by 5 is not explained by the data. The
  band equals the elevation range that the paper's risk detection singles out.

## Open checks

- Recompute the risk-detection means (Fig 12) and q-values (Tables 5–7) from
  `Geodetector data with optimal parameters.xls`. That workbook is not reproduced here. A CPU screen
  of three of its columns (PM2_5, TS, MBH; `screen/geodetector_screen/`) found no generator match
  among 34,246 streams of 1,105 seeds.
- Compare Fig 14 and Fig 15 map patterns with the GWR table once the polygon geometry is known.

## Technical notes

- `stream_positions.py` replays NumPy's polar normal method on the plain uniform stream and prints
  where each column sits. X uses uniform draws 0–25,996 and Y 25,997–51,993. The 25,997 normals
  use draws 51,994–84,877, and one normal is left cached because n is odd. RD then uses
  84,878–110,874, RND 110,875–136,871, DEM 136,872–162,868, PWB 162,869–188,865 and PTL
  188,866–214,862.
- `np.random.uniform(a, b)` is `a + (b - a) * u` with `u` the 53-bit `random_sample` draw.
  `normal(0, 0.8)` is 0.8 times the polar-method normal.
- The program's order of operations is the one that reproduces every stored digit; algebraically
  equal forms (for example scaling RD by 1e-6 after the draw) can differ in the last bits.

## Status

- Found with `rngdetect` version 0.6.1 (PMC Open Access supplementary-spreadsheet screen, 2026-12-21).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the
  values entered the paper.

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
| F1B1 | GW-XGBoost rawdata.xls, column X, rows 2-16001 | `np.random.seed(42)`, then `116.5 + 5.5 * np.random.random_sample(16000)` | `rng(42)`, then `116.5 + 5.5 * rand(16000, 1)` | 0–15999 | 16000 of 16000 |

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
| `gw_xgboost_rawdata.csv` | S1 File `GW-XGBoost rawdata.xls`, transcribed: ID and the 8 data columns, 25,997 rows, exact stored values |
| `gw_xgboost_results_extract.csv` | S1 File `GW-XGBoost results.xls`: ID, city, Observed, LocalR2, Predicted, the five local coefficients and StdResid |
| `replay.py` | regenerates the 8 columns with NumPy (seed 42) and checks every cell; writes `compare.csv` |
| `compare.csv` | ID, then published, generated and diff for each column |
| `checks.py` | supporting observations; writes `figure_comparison.csv` |
| `figure_comparison.csv` | Fig 14 and Fig 3 legend values against the files |
| `stream_positions.py` | draw ranges of each column in the seed-42 stream |
| `readme_table.py` | prints the README's published-vs-generated table from `compare.csv` |
| `transcribe.py` | rebuilds the two transcription CSVs from the S1 zip in `sources/` (needs pandas and xlrd) |
| `screen/` | the Geodetector columns screened (`geodetector_PM2_5_TS_MBH.csv`) and the screen's result |
| `requirements.txt` | NumPy |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
python stream_positions.py
cd rngdetect_replay_kit && python replay.py && octave --no-gui --quiet replay.m
```

**Funding stated** (Funding). "This study was financially supported by the Natural Science Foundation of Jiangsu Universities in the form of grants (21KJB220004 & 25KJD180002) received by XZ. This study was also financially supported by the Science and Technology Think Tank Young Talent Program of China Association for Science and Technology in the form of a grant (2022-162) received by XZ. The funders had no role in study design, data collection and analysis, decision to publish, or preparation of the manuscript."
