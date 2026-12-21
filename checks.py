"""Consistency checks that need no random-number generator.

Reads gw_xgboost_rawdata.csv (S1 File "GW-XGBoost rawdata.xls"), gw_xgboost_results_extract.csv
(S1 File "GW-XGBoost results.xls", the GWR output columns) and
screen/geodetector_PM2_5_TS_MBH.csv (three columns of S1 File "Geodetector data with optimal
parameters.xls"), and compares them with numbers printed in the paper. Writes figure_comparison.csv.
"""

import csv
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


def load(name):
    rows = list(csv.DictReader(open(HERE / name, encoding="utf-8")))
    return {k: [r[k] for r in rows] for k in rows[0]}


raw = load("gw_xgboost_rawdata.csv")
res = load("gw_xgboost_results_extract.csv")
geo = load("screen/geodetector_PM2_5_TS_MBH.csv")
V = {c: np.array(raw[c], float) for c in ["X", "Y", "PM25", "RD", "RND", "DEM", "PWB", "PTL"]}
n = len(V["X"])
CORE = ["RD", "RND", "PWB", "PTL", "DEM"]

print(f"1. Rows and locations. The file has {n} rows. X takes {len(set(raw['X']))} distinct values and "
      f"Y {len(set(raw['Y']))}, so no two rows share a coordinate (no grid).")
lo_x, hi_x, lo_y, hi_y = V["X"].min(), V["X"].max(), V["Y"].min(), V["Y"].max()
area = 6371.0 ** 2 * math.radians(122 - 116.5) * (math.sin(math.radians(33.5)) - math.sin(math.radians(30)))
print(f"   X runs {lo_x:.6f}-{hi_x:.6f}, Y {lo_y:.6f}-{hi_y:.6f}. The box 116.5-122 E x 30-33.5 N covers "
      f"{area:,.0f} km2 on a 6371 km sphere, room for {area / 400:.0f} cells of 20 km x 20 km.")

print("\n2. Values held at a bound.")
print(f"   PM25 = 32 exactly in {int((V['PM25'] == 32).sum())} rows (max {V['PM25'].max()}); "
      f"min {V['PM25'].min():.4f}.")
print(f"   RND = 1e-06 exactly in {int((V['RND'] == 1e-6).sum())} rows.")
in_gap = int(((V["DEM"] > 19) & (V["DEM"] <= 24)).sum())
print(f"   DEM has {in_gap} values in (19, 24] and {int(((V['DEM'] > 24) & (V['DEM'] <= 39)).sum())} in (24, 39]; "
      f"{int((V['DEM'] <= 19).sum())} at or below 19, {int((V['DEM'] > 39).sum())} above 39.")

print("\n3. PM25 against the paper's 2022 figures.")
p = V["PM25"]
print(f"   Share of rows with PM25 < 25: {100 * (p < 25).mean():.2f}% (paper, Results: '15-25 ug/m3 "
      f"(accounting for 20.00% of the area)' in 2022).")
print(f"   Rows with PM25 > 32: {int((p > 32).sum())}. Table 3, 2022 column: Tongling 33.2109, Ma'anshan 32.2375, "
      f"Wuhu 32.7731.")
gp = np.array([float(x) for x in geo["PM2_5"] if x != ""])
print(f"   For comparison, in the S1 File 'Geodetector data with optimal parameters.xls' (the {len(gp)} rows "
      f"where PM2_5, TS and MBH are all filled) PM2_5 takes {len(set(gp.tolist()))} distinct values, {gp.min():.4f}-{gp.max():.4f}; this file has "
      f"{len(set(raw['PM25']))} distinct PM25 values.")

print("\n4. Correlations in the file (Pearson r with PM25):")
for c in CORE:
    print(f"   {c:4s} r = {np.corrcoef(p, V[c])[0, 1]:+.3f}")

print("\n5. OLS of PM25 on the five core variables (Table 11 reports this model) on all rows:")
A = np.column_stack([np.ones(n)] + [V[c] for c in CORE])
beta, *_ = np.linalg.lstsq(A, p, rcond=None)
resid = p - A @ beta
k = len(CORE)
rss, tss = float(resid @ resid), float(((p - p.mean()) ** 2).sum())
r2 = 1 - rss / tss
adj = 1 - (1 - r2) * (n - 1) / (n - k - 1)
s2 = rss / (n - k - 1)
se = np.sqrt(np.diag(s2 * np.linalg.inv(A.T @ A)))
Z = np.column_stack([np.ones(n)] + [(V[c] - V[c].mean()) / V[c].std(ddof=1) for c in CORE])
bz, *_ = np.linalg.lstsq(Z, p, rcond=None)
paper = {"RD": (0.832, 5.168), "RND": (0.467, 2.731), "PWB": (-0.318, -2.340), "PTL": (0.285, 2.227),
         "DEM": (0.631, 3.321)}
print(f"   {'var':4s} {'paper coef':>10s} {'paper t':>8s} | {'file coef':>13s} {'file t':>8s} {'coef per SD of x':>17s}")
for j, c in enumerate(CORE, start=1):
    print(f"   {c:4s} {paper[c][0]:>10.3f} {paper[c][1]:>8.3f} | {beta[j]:>13.4g} {beta[j] / se[j]:>8.2f} {bz[j]:>17.3f}")
print(f"   Constant: paper 24.219, file {beta[0]:.3f}. Adjusted R2: paper 0.728 (Table 10), file {adj:.3f}.")

print("\n6. 'GW-XGBoost results.xls' (S1 File) is a GWR output table on the same rows:")
obs = np.array(res["Observed"], float)
same_id = res["ID"] == raw["ID"]
print(f"   Its ID column equals the raw file's in every row: {same_id}. "
      f"Its 'Observed' column equals PM25 to within {np.abs(obs - p).max():.1e} (all {n} rows).")
lr2 = np.array(res["LocalR2"], float)
sr = np.array(res["StdResid"], float)
print(f"   LocalR2 runs {lr2.min():.6f}-{lr2.max():.6f} (paper, Results: 'The local R 2 values of the GW-XGBoost "
      f"model ranged from 0.16 to 0.35'; Fig 14 legend 0.156505-0.350823).")
print(f"   StdResid runs {sr.min():.6f} to {sr.max():.6f} (Fig 14 legend -3.819431 to 3.213547).")
coef = {c: np.array(res[f"C{j}_{c}"], float) for j, c in enumerate(["RD", "RND", "DEM", "PWB", "PTL"], start=1)}
said = {"RD": "0.80-1.00 / 0.60-0.80, 'positive driving effect in most regions'", "RND": "0.50-0.70, near 0",
        "DEM": "0.70-0.90", "PWB": "-0.40 to -0.30, -0.10 to -0.20", "PTL": "0.30-0.50, 0.10-0.20"}
for c, v in coef.items():
    print(f"   local coefficient {c:4s}: {v.min():.6g} to {v.max():.6g}, negative in {int((v < 0).sum())} of {n} rows "
          f"(paper: {said[c]})")

# ---- figure comparison: legend numbers in Fig 14 and Fig 3 against the files ------------------
fig_rows = []
fig14 = {"LocalR2": [0.156505, 0.207531, 0.207532, 0.244452, 0.244453, 0.270976, 0.270977, 0.300941,
                     0.300942, 0.350823],
         "StdResid": [-3.819431, -1.217557, -1.217556, -0.375162, -0.375161, 0.372930, 0.372931, 1.194226,
                      1.194227, 3.213547]}
print("\n7. Fig 14 legend class limits against the GWR results file (rounded to 6 decimals):")
for col, vals in fig14.items():
    arr = lr2 if col == "LocalR2" else sr
    r6 = set(np.round(arr, 6).tolist())
    # upper limits of the classes are data values; lower limits are the previous upper limit + 0.000001
    uppers = [vals[0]] + vals[1::2]
    found = [v for v in uppers if v in r6]
    gaps = [round(vals[i + 1] - vals[i], 6) for i in range(1, len(vals) - 1, 2)]
    print(f"   {col}: {len(found)} of {len(uppers)} class limits {uppers} are values in the file; "
          f"the next class starts 0.000001 higher each time: {all(abs(g - 1e-6) < 1e-9 for g in gaps)}")
    fig_rows.append({"figure": "Fig 14", "panel": "Local R-squared" if col == "LocalR2" else "Standard residuals",
                     "compared": f"legend class limits vs '{col}' in GW-XGBoost results.xls",
                     "published": " ".join(str(v) for v in uppers), "file": f"{arr.min():.6f} to {arr.max():.6f}",
                     "agree": f"{len(found)} of {len(uppers)} limits equal a file value (6 decimals)"})

fig3 = {"RND": (0.0, 0.188), "RD": (0.0, 0.032), "PWB": (0.0, 0.034), "PTL": (0.0, 0.024), "DEM": (0.0, 255.0)}
print("\n8. Fig 3 legend ranges against the raw file's columns:")
for c, (a, b) in fig3.items():
    v = V[c]
    print(f"   {c:4s}: Fig 3 legend {a:g}-{b:g}; file {v.min():.4g}-{v.max():.4g}")
    fig_rows.append({"figure": "Fig 3", "panel": c, "compared": f"legend range vs column {c} of GW-XGBoost rawdata.xls",
                     "published": f"{a:g} to {b:g}", "file": f"{v.min():.4g} to {v.max():.4g}",
                     "agree": "no" if (v.max() < 0.5 * b or v.max() > b) else "range overlaps"})

with open(HERE / "figure_comparison.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(fig_rows[0]))
    w.writeheader()
    w.writerows(fig_rows)

dem = V["DEM"]
m = (dem > 19) & (dem <= 34)
print(f"\n9. Risk detection (paper: DEM '(19, 34], where PM2.5 concentration peaks at 30.06'): in this file "
      f"{int(m.sum())} rows have DEM in (19, 34] (all of them above 24), mean PM25 {p[m].mean():.2f}; "
      f"all rows {p.mean():.2f}.")
