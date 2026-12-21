"""Print the README's 'Published vs generated' table from compare.csv."""
import csv
from pathlib import Path

rows = list(csv.DictReader(open(Path(__file__).resolve().parent / "compare.csv", encoding="utf-8")))
cols = ["X", "Y", "PM25", "RD", "RND", "DEM", "PWB", "PTL"]
pick = [rows[0], rows[-1]]
first_cap = next(r for r in rows if r["PM25_published"] == "32.0")
first_floor = next(r for r in rows if r["RND_published"] == "1e-06")
first_short = next(r for r in rows if len(r["X_published"].replace(".", "")) <= 10)
print('<table>\n<tr><th>ID</th><th>column</th><th>published</th><th>generated (exact double)</th><th>published &minus; generated</th></tr>')
for r in pick:
    for c in cols:
        print(f'<tr><td>{r["ID"]}</td><td>{c}</td><td>{r[c + "_published"]}</td><td>{r[c + "_generated"]}</td><td>{r[c + "_diff"]}</td></tr>')
for r, c, why in [(first_cap, "PM25", "capped at 32"), (first_floor, "RND", "floored at 1e-06"),
                  (first_short, "X", "stored to 10 digits")]:
    print(f'<tr><td>{r["ID"]}</td><td>{c} ({why})</td><td>{r[c + "_published"]}</td><td>{r[c + "_generated"]}</td><td>{r[c + "_diff"]}</td></tr>')
print("</table>")
