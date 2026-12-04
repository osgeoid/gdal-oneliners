# A record of how numbers or files of this tutorial were made; ledger.md names this script. The paths are those of the
# author's computer, so change them to yours. It can need Python packages that environment.yml does not have.
"""Numbers that Chapter 15 states and its cells do not print. Run after the chapter.
python tools/measure_ch15.py        needs E:/temp/gdal1line/c15/roads.gpkg (OSM, Geofabrik extract of Sumatra, layer road, EPSG:32747)"""
import csv
import sys
from pathlib import Path

import numpy as np
from osgeo import gdal, ogr
from scipy import ndimage as nd
from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components, dijkstra
from scipy.spatial import cKDTree

gdal.UseExceptions()
W = Path(sys.argv[1] if len(sys.argv) > 1 else "E:/temp/gdal1line/lines/ch15")
X = Path("E:/temp/gdal1line/c15")
read = lambda n: gdal.Open(str(W / n)).ReadAsArray()
g, r, p, sea = read("ground.tif"), read("roofs.tif"), read("who.tif"), read("sea.tif")
land = g > -9000
whole = gdal.Open(str(W / "people.tif")).ReadAsArray().sum()
print(f"people: {whole:,.0f} in the cut, {p.sum():,.0f} in the box, {p[~land].sum():,.0f} of them on water cells, densest cell {p.max():.1f}")
v = ogr.Open(str(W / "villages.gpkg")); m = gdal.GetDriverByName("MEM").Create("", 900, 900, 1, gdal.GDT_Byte)
m.SetGeoTransform((642000, 30, 0, 9912000, 0, -30)); m.SetProjection(gdal.Open(str(W / "who.tif")).GetProjection())
gdal.RasterizeLayer(m, [1], v.GetLayer(0), burn_values=[1]); city = m.ReadAsArray() > 0
print(f"   inside of Kota Padang: {p[city].sum():,.0f}")

# 1. roofs against ground
k = land & (p > 0) & (g < 30); d = (r - g)[k]
print(f"roofs minus ground where people live and the ground is below 30 m: mean {d.mean():.2f} m, 10 % {np.percentile(d, 10):.1f}, 90 % {np.percentile(d, 90):.1f}")
print(f"   below 5 m by the ground and not by the roofs: {p[land & (g < 5) & (r >= 5)].sum():,.0f}; the other way round: {p[land & (g >= 5) & (r < 5)].sum():,.0f}")

# 2. other sets of 200 points, 150 of them for the surface
yy, xx = np.nonzero((p > 0) & land); YY, XX = np.mgrid[:900, :900]; res = []
for seed in range(20):
    c = np.random.default_rng(seed).choice(len(yy), 200, replace=False)[50:]
    P = np.c_[xx[c], yy[c]]; z = g[yy[c], xx[c]]; near = NearestNDInterpolator(P, z)(XX, YY); lin = LinearNDInterpolator(P, z)(XX, YY); lin = np.where(np.isfinite(lin), lin, near)
    res.append([p[land & (near < 5)].sum(), p[land & (lin < 5)].sum(), p[land & ((near < 5) != (g < 5))].sum(), p[land & ((lin < 5) != (g < 5))].sum()])
res = np.array(res)
print("20 other sets of points, people below 5 m: nearest %d to %d, mean %d; triangles %d to %d, mean %d" % (*[f(res[:, 0]) for f in (np.min, np.max, np.mean)], *[f(res[:, 1]) for f in (np.min, np.max, np.mean)]))
print("   on the wrong side: nearest mean %d, triangles mean %d; the roofs %d" % (res[:, 2].mean(), res[:, 3].mean(), p[land & ((r < 5) != (g < 5))].sum()))

# 3. safe places without room
raw = (g >= 10) | (land & (sea >= 3300)); lab, n = nd.label(raw, nd.generate_binary_structure(2, 1)); size = np.r_[0, nd.sum(raw, lab, range(1, n + 1))]
small = raw & (size[lab] < 30); stay = raw & ~small; way = lambda s: nd.distance_transform_edt(~s) * 30
print(f"safe pieces below 30 cells ({30 * 900 / 1e4:.1f} ha): {(size[1:] < 30).sum()}, the largest of them {size[size < 30].max():.0f} cells")
a, b = way(raw), way(stay)
print(f"   people farther than 707 m: with the small pieces {p[land & (a > 707)].sum():,.0f}, without {p[land & (b > 707)].sum():,.0f}")
for q in np.argsort(-np.where(size < 30, size, 0))[:3]:
    cy, cx = nd.center_of_mass(lab == q); print(f"   piece of {size[q]:.0f} cells = {size[q] * 900:,.0f} m2 at {642000 + 30 * cx:.0f}, {9912000 - 30 * cy:.0f}: people within 707 m {p[np.hypot(YY - cy, XX - cx) * 30 < 707].sum():,.0f}")
W2 = read("way2.tif"); print(f"   the chapter's way2.tif: {p[land & (W2 > 707)].sum():,.0f}; largest difference to scipy {abs(W2 - b).max():.1f} m; with > 707.1 {p[land & (W2 > 707.14)].sum():,.0f}")
for H, S in ((10, 1e9), (10, 3300), (5, 2300), (15, 4300)):
    s = (g >= H) | (land & (sea >= S)); print(f"   not safe with {H} m or {S - 300:.0f} m: {p[land & ~s].sum():,.0f} people")

# 4. the worlds
ways = read("ways.tif"); n = sum(((w * 1.4 > s * 60 * t).astype(int)) for w in ways for s in (0.9, 1.1, 1.5) for t in (5, 15, 25))
L = gdal.Open(str(W / "lost.tif")).ReadAsArray().sum(0); print(f"worlds: cells in which my shorter calc differs from the rule: {(n != L)[land & (p > 0)].sum()}, with {p[land & (n != L)].sum():,.0f} people")
print(f"   people: in none of 27 lost {p[land & (n == 0)].sum():,.0f}, in all {p[land & (n == 27)].sum():,.0f}, between {p[land & (n > 0) & (n < 27)].sum():,.0f}")
G = list(csv.DictReader(open(W / "guess.csv")))
for key in ("safe", "speed", "minutes"):
    print("   mean of the nine worlds by", key, {u: round(np.mean([int(x["people"]) for x in G if x[key] == u])) for u in sorted({x[key] for x in G}, key=float)})

# 5. the detour: roads of OpenStreetMap against the straight line, for the middle world

ds = ogr.Open(str(X / "roads.gpkg")); L = ds.GetLayer(0); ids, E, P = {}, [], []
def node(q):
    q = (round(q[0], 1), round(q[1], 1))
    if q not in ids:
        ids[q] = len(P); P.append(q)
    return ids[q]
for f in L:
    if f["highway"] in {"motorway", "motorway_link", "construction", "proposed"}:
        continue
    h = f.GetGeometryRef()
    for u in ([h] if h.GetGeometryName() == "LINESTRING" else [h.GetGeometryRef(i) for i in range(h.GetGeometryCount())]):
        pts = [t[:2] for t in u.GetPoints()]
        for a, b in zip(pts, pts[1:]):
            c = max(1, int(np.hypot(b[0] - a[0], b[1] - a[1]) // 40) + 1); s = [(a[0] + (b[0] - a[0]) * t / c, a[1] + (b[1] - a[1]) * t / c) for t in range(c + 1)]
            E += [(node(i), node(j), np.hypot(i[0] - j[0], i[1] - j[1])) for i, j in zip(s, s[1:])]
P, E = np.array(P), np.array(E); N = len(P)
net = coo_matrix((np.r_[E[:, 2], E[:, 2]], (np.r_[E[:, 0], E[:, 1]].astype(int), np.r_[E[:, 1], E[:, 0]].astype(int))), shape=(N, N)).tocsr()
part = connected_components(net)[1]; big = part == np.bincount(part).argmax()
inside = (P[:, 0] > 642000) & (P[:, 0] < 669000) & (P[:, 1] > 9885000) & (P[:, 1] < 9912000)
cell = lambda q: (((9912000 - q[:, 1]) // 30).astype(int).clip(0, 899), ((q[:, 0] - 642000) // 30).astype(int).clip(0, 899))
walk = dijkstra(net, indices=np.flatnonzero(big & inside & stay[cell(P)]), min_only=True)
y, x = np.nonzero((p > 0) & land & ~stay); w = p[y, x]; Q = np.c_[642015 + 30 * x, 9911985 - 30 * y]
dd, j = cKDTree(P[big]).query(Q); road = walk[np.flatnonzero(big)[j]] + dd; line = W2[y, x]; ok = np.isfinite(road); far = ok & (line > 300); line = np.maximum(line, 1)
print(f"roads: {E[:, 2].sum() / 1000:,.0f} km; people {w[ok].sum():,.0f}; way by road / straight line: {(road * w)[ok].sum() / (line * w)[ok].sum():.2f} for all together, median {np.median((road / line)[far]):.2f}, quartiles {np.percentile((road / line)[far], [25, 75]).round(2)}")
print(f"   people with more than 15 minutes at 1.1 m/s: by road {w[ok & (road > 990)].sum():,.0f}, by the straight line x 1.4 {w[ok & (line * 1.4 > 990)].sum():,.0f}")
wrong = ok & ((road > 990) != (line * 1.4 > 990)); print(f"   on the other side of the 15 minutes: {w[wrong].sum():,.0f}")
S = ok & (Q[:, 1] < 9894500) & (Q[:, 0] > 650300) & (Q[:, 0] < 653000) & (Q[:, 1] > 9893000) & (g[y, x] < 10); print(f"   north bank of the Arau (650300 to 653000, 9893000 to 9894500): {w[S].sum():,.0f} people, straight line x 1.4 {np.average(line[S] * 1.4, weights=w[S]) / 66:.0f} min, by road {np.average(road[S], weights=w[S]) / 66:.0f} min")

# 6. shelters and villages
P23 = list(csv.DictReader(open(W / "shelters.csv"))); print("buildings:", len(P23), "places:", sum(int(q["places"]) for q in P23), "largest:", max(int(q["places"]) for q in P23))
T = list(csv.DictReader(open(W / "mayor.csv"))); print("villages:", len(T), "ever in a top 10:", sum(int(t["in_top_10"]) > 0 for t in T), "in 20 or more:", [t["name"] for t in T if int(t["in_top_10"]) >= 20])
