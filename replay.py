"""Regenerate every data cell of "GW-XGBoost rawdata.xls" (S1 File of PLOS One e0354380) with
NumPy's legacy generator, seed 42, and compare it with the published workbook.

Reads gw_xgboost_rawdata.csv (the workbook transcribed, exact stored doubles), writes compare.csv
(ID, then published / generated / diff for each of the 8 data columns) and exits non-zero unless
every cell is reproduced.

A cell counts as reproduced when the published number equals the generated double written with
fewer significant digits, the way the workbook stores it:
  - "cut to 15 digits": the generated value's decimal digits (Python repr) cut after the 15th
    significant digit, with no rounding; this is how almost every cell is stored;
  - "10 digits": the generated value rounded to 10 significant digits (46 cells);
  - "exact": the published number is the generated double itself (the capped cells 32 and 1e-06).
"""

import csv
import sys
from decimal import ROUND_DOWN, Decimal
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
COLUMNS = ["X", "Y", "PM25", "RD", "RND", "DEM", "PWB", "PTL"]

# ---- the generating program (same as the README's Finding) -----------------------------------
np.random.seed(42)
n = 25997
X = np.random.uniform(116.5, 122.0, n)
Y = np.random.uniform(30.0, 33.5, n)
dist = np.sqrt((X - 118.8) ** 2 + (Y - 32.0) ** 2)
PM25 = 32 - 1.8 * dist + np.random.normal(0, 0.8, n)
PM25 = np.minimum(PM25, 32)
RD = np.random.uniform(1e-7, 1e-5, n) + 2e-6 * dist
RND = np.random.uniform(1e-6, 5e-5, n) - 1e-5 * dist
RND = np.maximum(RND, 1e-6)
DEM = np.random.uniform(5, 120, n)
DEM = np.where((DEM > 19) & (DEM <= 34), DEM + 5, DEM)
PWB = np.random.uniform(0.005, 0.06, n)
PTL = np.random.uniform(0.01, 0.08, n)
GEN = {"X": X, "Y": Y, "PM25": PM25, "RD": RD, "RND": RND, "DEM": DEM, "PWB": PWB, "PTL": PTL}


# ---- stored-precision rules --------------------------------------------------------------------
def cut15(g):
    """repr(g) cut (not rounded) after 15 significant digits."""
    d = Decimal(repr(float(g)))
    return float(d.quantize(Decimal(1).scaleb(d.adjusted() - 14), rounding=ROUND_DOWN))


def rule(pub, g):
    if pub == g:
        return "exact"
    if pub == cut15(g):
        return "cut to 15 digits"
    if pub == float(f"{g:.10g}"):
        return "10 digits"
    return None


rows = list(csv.DictReader(open(HERE / "gw_xgboost_rawdata.csv", encoding="utf-8")))
assert len(rows) == n, len(rows)
out, tally, misses = [], {c: {} for c in COLUMNS}, []
for i, r in enumerate(rows):
    assert int(r["ID"]) == i + 1
    rec = {"ID": r["ID"]}
    for c in COLUMNS:
        pub, g = float(r[c]), float(GEN[c][i])
        how = rule(pub, g)
        tally[c][how] = tally[c].get(how, 0) + 1
        if how is None:
            misses.append((r["ID"], c, r[c], repr(g)))
        d = pub - g
        rec[f"{c}_published"] = r[c]
        rec[f"{c}_generated"] = repr(g)
        rec[f"{c}_diff"] = "0" if d == 0 else f"{d:.2e}"
    out.append(rec)

with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

ok = 0
for c in COLUMNS:
    k = tally[c]
    good = sum(v for how, v in k.items() if how)
    ok += good
    parts = ", ".join(f"{v} {how}" for how, v in sorted(k.items(), key=lambda kv: -kv[1]) if how)
    print(f"{c:5s}: {good} of {n} reproduced ({parts})")
for m in misses[:20]:
    print("NOT reproduced: ID", m[0], m[1], "published", m[2], "generated", m[3])
total = n * len(COLUMNS)
print(f"\n{ok} of {total} cells reproduced (8 columns x {n} rows; NumPy RandomState, seed 42).")
sys.exit(0 if ok == total else 1)
