"""Where each column of the generating program sits in the seed-42 uniform stream.

NumPy's legacy normal() uses the polar method on pairs of uniform draws: each attempt takes two
uniforms, is rejected when the point falls outside the unit circle, and an accepted pair gives two
normals (the second is kept for the next call). This script replays that on the plain uniform
stream, checks it gives the same normals as np.random.normal, and prints the draw ranges.
"""

import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent

n = 25997
U = np.random.RandomState(42).random_sample(8 * n)   # the uniform stream, draw 0 onwards

pos = 2 * n                       # X uses draws 0..n-1, Y uses n..2n-1
z, cached = [], None
start_normal = pos
while len(z) < n:
    if cached is not None:
        z.append(cached)
        cached = None
        continue
    while True:
        x1, x2 = 2.0 * U[pos] - 1.0, 2.0 * U[pos + 1] - 1.0
        pos += 2
        r2 = x1 * x1 + x2 * x2
        if 0.0 < r2 < 1.0:
            break
    f = math.sqrt(-2.0 * math.log(r2) / r2)
    cached = f * x1
    z.append(f * x2)

rs = np.random.RandomState(42)
rs.random_sample(2 * n)
assert np.array_equal(np.array(z), rs.standard_normal(n)), "polar replay differs from NumPy"

blocks = [("X", 0, n), ("Y", n, 2 * n), ("PM25 noise (normal)", start_normal, pos)]
for name in ["RD", "RND", "DEM", "PWB", "PTL"]:
    blocks.append((name, pos, pos + n))
    pos += n
for name, a, b in blocks:
    print(f"{name:20s} uniform draws {a:>7,}-{b - 1:>7,} ({b - a:,} draws)")
print(f"One normal value is left cached unused (n = {n} is odd). Total uniform draws: {pos:,}.")

# DEM: how tightly the data fix the band (19, 34] whose values are raised by 5
base = 5 + 115 * U[136872:136872 + n]                  # DEM before the shift
pub = np.array([float(r.split(",")[6]) for r in open(HERE / "gw_xgboost_rawdata.csv").read().split("\n")[1:] if r])
shifted = pub - base > 1
print(f"DEM rows raised by 5: {int(shifted.sum())}; their unshifted values run {base[shifted].min():.4f}-"
      f"{base[shifted].max():.4f}. Nearest unshifted values outside: {base[~shifted & (base < 19.5)].max():.4f} "
      f"and {base[~shifted & (base > 33.5)].min():.4f}.")
