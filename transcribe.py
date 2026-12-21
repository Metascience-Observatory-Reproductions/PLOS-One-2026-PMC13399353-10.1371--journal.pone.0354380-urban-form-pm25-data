"""Transcribe the two S1 File workbooks used here into CSV (needs pandas and xlrd; run once).

Reads sources/pone.0354380.s001.zip (the paper's S1 File, PMC Open Access copy) and writes
  gw_xgboost_rawdata.csv          every row and column of data/GW-XGBoost rawdata.xls
  gw_xgboost_results_extract.csv  ID, city and the GWR output columns of data/GW-XGBoost results.xls
Values are written with repr(), so each CSV cell is the exact double stored in the workbook.
"""
import io
import zipfile
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
z = zipfile.ZipFile(HERE / "sources" / "pone.0354380.s001.zip")
names = {n.split("/")[-1]: n for n in z.namelist()}

raw = pd.read_excel(io.BytesIO(z.read(names["GW-XGBoost rawdata.xls"])), sheet_name="GW-XGBoost rawdata")
raw.to_csv(HERE / "gw_xgboost_rawdata.csv", index=False, float_format=None)

res_name = [n for n in names if "results" in n and "GW" in n][0]   # "GW\u2011XGBoost results.xls" (non-breaking hyphen)
res = pd.read_excel(io.BytesIO(z.read(names[res_name])), sheet_name="GW-XGBoost")
keep = ["OBJECTID_1", "CITY", "Observed", "LocalR2", "Predicted", "C1_RD", "C2_RND", "C3_DEM", "C4_PWB",
        "C5_PTL", "StdResid"]
res[keep].rename(columns={"OBJECTID_1": "ID"}).to_csv(HERE / "gw_xgboost_results_extract.csv", index=False)
print(len(raw), "rows of GW-XGBoost rawdata.xls;", len(res), "rows of", res_name)
