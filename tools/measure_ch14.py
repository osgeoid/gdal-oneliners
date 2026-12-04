# A record of how numbers or files of this tutorial were made; ledger.md names this script. The paths are those of the
# author's computer, so change them to yours. It can need Python packages that environment.yml does not have.
"""Numbers that Chapter 14 states and its cells do not print. Run after the chapter.
python tools/measure_ch14.py"""
import csv
import os
import pickle
from collections import Counter
from pathlib import Path

import numpy as np
from osgeo import gdal
from scipy import ndimage as nd

gdal.UseExceptions()
gdal.SetConfigOption("GDAL_DISABLE_READDIR_ON_OPEN", "EMPTY_DIR")
W = Path("E:/temp/gdal1line/lines/ch14")
X = Path("E:/temp/gdal1line/c14")
R = Path(__file__).resolve().parents[1]
read = lambda n: gdal.Open(str(W / n)).ReadAsArray()

# 1. the flat fit without GDAL, all crossings and every second one
P = np.array([[float(r[k]) for k in ("id", "column", "line", "x", "y")] for r in csv.DictReader(open(R / "sample-data/ch14/crossings.csv"))])
A = np.c_[np.ones(len(P)), P[:, 1:3]]
for name, use in (("all", np.ones(len(P), bool)), ("every second", P[:, 0] % 2 == 0)):
    c = np.linalg.lstsq(A[use], P[use, 3:], rcond=None)[0]
    d = np.hypot(*(P[:, 3:] - A @ c).T)
    print(f"flat fit, {name}: used {np.sqrt((d[use] ** 2).mean()):.1f} m" + (f", kept back {np.sqrt((d[~use] ** 2).mean()):.1f} m, worst {d.max():.1f} m" if not use.all() else "")
          + f"; one dot = {np.hypot(*c[1]):.1f} m; turned by {np.degrees(np.arctan2(c[1, 1], c[1, 0])):.2f} degrees")
# do neighbouring errors agree? mean cosine between the errors of neighbours, for the flat fit of all points
c = np.linalg.lstsq(A, P[:, 3:], rcond=None)[0]; e = P[:, 3:] - A @ c; e /= np.hypot(*e.T)[:, None]
at = {(int(p[3]), int(p[4])): v for p, v in zip(P, e)}
cos = [float(v @ at[q]) for (x, y), v in at.items() for q in ((x + 10000, y), (x, y + 10000)) if q in at]
print(f"neighbouring darts: mean cosine {np.mean(cos):.2f}, {100 * np.mean(np.array(cos) > 0):.0f} % of the pairs point into the same half circle (by chance 50 %)")

# 2. shores: distance of the old outer shore to the new one, and the best shift of the whole lake
b = read("both.tif"); old, new = (b & 1) > 0, (b & 2) > 0
edge = lambda a: a & ~nd.binary_erosion(a)
main = lambda a: nd.binary_fill_holes(a)
dist = nd.distance_transform_edt(~edge(main(new))) * 40
d = dist[edge(main(old))]
print(f"old outer shore to the new one: median {np.median(d):.0f} m, mean {d.mean():.0f} m, 90 % within {np.percentile(d, 90):.0f} m")
best = min(((np.logical_xor(np.roll(old, (-n, e), (0, 1)), new).sum(), e * 40, n * 40) for e in range(-6, 7) for n in range(-6, 7)))
print(f"best shift of the old lake: {best[1]} m east, {best[2]} m north ({best[0] * .0016:.1f} km2 differ; without a shift {np.logical_xor(old, new).sum() * .0016:.1f})")
G = gdal.Open(str(W / "both.tif")).GetGeoTransform(); lab, n = nd.label(b == 1); size = nd.sum(b == 1, lab, range(1, n + 1))
for k in np.argsort(-size)[:6]:
    y, x = nd.center_of_mass(lab == k + 1); print(f"   red patch of {size[k] * .0016:.2f} km2 at {G[0] + x * 40:.0f}, {G[3] - y * 40:.0f}")

# 3. the year of the loss against Hansen et al., GFC-2024-v1.12
ds = gdal.Open(str(W / "year.tif")); gt = ds.GetGeoTransform(); y = ds.ReadAsArray().astype(int)
box = (gt[0], gt[3] + gt[5] * ds.RasterYSize, gt[0] + gt[1] * ds.RasterXSize, gt[3])
H = gdal.Warp("", str(X / "loss.tif"), format="MEM", dstSRS=ds.GetProjection(), outputBounds=box, xRes=40, yRes=40, resampleAlg="mode").ReadAsArray().astype(int)
h = np.where(H > 0, H + 2000, 0); both = (y >= 2019) & (y <= 2024) & (h >= 2019)
print(f"Hansen: {both.sum()} cells with a loss 2019 to 2024 in both; same year {100 * (y == h)[both].mean():.1f} %, within one year {100 * (abs(y - h) <= 1)[both].mean():.1f} %; "
      f"of my cells of 2019 to 2024, {100 * both.sum() / ((y >= 2019) & (y <= 2024)).sum():.0f} % have a loss there in these years")
mine = (y >= 2019) & (y <= 2024)
print(f"   of my cells of 2019 to 2024, {100 * (h > 0)[mine].mean():.0f} % have a loss there in any year since 2001, {100 * ((h > 0) & (h < 2019))[mine].mean():.0f} % before 2019")
Y = read("years.tif"); one = lambda b: (int(np.median(Y[b][y == 2019 + b])), int(np.median(Y[b + 1][y == 2019 + b])))
print("normal value before and after the fall, by year:", {2019 + b: one(b) for b in range(8)})
lab, n = nd.label(y == 2024, np.ones((3, 3))); size = nd.sum(y == 2024, lab, range(1, n + 1)); k = size.argmax(); cy, cx = nd.center_of_mass(lab == k + 1)
print(f"largest piece of 2024: {size[k] * .16:.0f} ha at {gt[0] + 40 * cx:.0f}, {gt[3] - 40 * cy:.0f}")
big = lab == k + 1
print(f"   of this piece, {100 * (h > 0)[big].mean():.0f} % have a loss in any year since 2001, {100 * ((h > 0) & (h < 2019))[big].mean():.0f} % before 2019; years:", Counter(h[big].tolist()).most_common(4))
lab, n = nd.label(y == 2025, np.ones((3, 3))); size = nd.sum(y == 2025, lab, range(1, n + 1)) * .16
print(f"2025: {n} pieces, median {np.median(size):.2f} ha, {(size > 40).sum()} above 40 ha")
for t in range(2018, 2027):
    days = [r["day"] for r in csv.DictReader(open(X / f"years/visits_{t}.csv"))][:15]
    print(f"clear days of {t} by month:", dict(sorted(Counter(d[4:6] for d in days).items())), "from June to October:", sum("06" <= d[4:6] <= "10" for d in days))

# 4. nine days of 2026: clear looks per cell, and typical values
q = read("days.tif"); k = (q != -128).sum(0); m = read("clear.tif")
print(f"clear looks per cell: {k.min()} to {k.max()}, mean {k.mean():.1f}; cells without any: {(k == 0).sum()}; median of the land: quarter {np.percentile(m, 25):.0f}, half {np.percentile(m, 50):.0f}, three quarters {np.percentile(m, 75):.0f}")

# 5. the canal on all days without clouds
film = pickle.load(open(X / "canal.pkl", "rb"))     # day, id, near infrared and natural colours of 465000,289600 to 466200,288100
w = [(d, int((n[62:112, 30:80] < 1000).sum())) for d, _, n, _ in film]
print(f"canal: {len(w)} days without clouds, {w[0][0]} to {w[-1][0]}; first day with more than 240 cells of water: {next(d for d, c in w if c > 240)}; smallest number after February 2020: {min(c for d, c in w if d > '20200301')}")

# 6. the offset: water in the short-wave infrared, in images before and after the change of processing
at = lambda i: gdal.Translate("", f"/vsicurl/https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/47/N/MC/{i[10:14]}/{int(i[14:16])}/{i}/B12.tif", format="MEM", projWin=(490000, 268000, 492000, 266000)).ReadAsArray()
for i in ("S2A_47NMC_20220220_0_L2A",):
    print(f"open water in B12 of {i}: median {np.median(at(i)):.0f}")
i = [r["folder"].rstrip("/").split("/")[-1] for r in csv.DictReader(open(W / "visits.csv"))][1]
print(f"open water in B12 of {i}: median {np.median(at(i)):.0f}")
