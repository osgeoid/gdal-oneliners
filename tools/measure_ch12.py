# A record of how numbers or files of this tutorial were made; ledger.md names this script. The paths are those of the
# author's computer, so change them to yours. It can need Python packages that environment.yml does not have.
"""Numbers in the text of Chapter 12 that the notebook itself does not print. Arguments: the working folder of the chapter,
a mosaic of Copernicus GLO-90 (105 to 120 E, 5 to 10 S), and ID.txt of GeoNames."""
import csv
import sys
import numpy as np
from osgeo import gdal
from pyproj import Geod, Transformer
gdal.UseExceptions()
W, F90, GN = sys.argv[1:4]
G = Geod(ellps="WGS84")
T = Transformer.from_crs(32750, 4326, always_xy=True)
B = Transformer.from_crs(4326, 32750, always_xy=True)
names = [r for r in csv.reader(open(GN, encoding="utf8"), delimiter="\t", quoting=csv.QUOTE_NONE)]
def near(x, y, kinds, n=4):
    c = [(round(G.inv(x, y, float(r[5]), float(r[4]))[2] / 1000, 1), r[1]) for r in names if r[6] in kinds and abs(float(r[5]) - x) < .08 and abs(float(r[4]) - y) < .08]
    return sorted(c)[:n]
def rd(f):
    d = gdal.Open(f"{W}/{f}"); return d.ReadAsArray().astype("f8"), d.GetGeoTransform()
X0, Y0 = 334600, 9077720
# 1. the farthest land that Agung sees
a, g = rd("wide.tif"); s, _ = rd("seen.tif")
r, c = np.where((a > .5) & (s > 0)); x = g[0] + (c + .5) * g[1]; y = g[3] + (r + .5) * g[5]; d = np.hypot(x - X0, y - Y0) / 1000
k = np.argsort(-d)[:1]; print("farthest land seen:", d[k], T.transform(x[k], y[k]), near(*[v[0] for v in T.transform(x[k], y[k])], "T"))
w = x < 200000; print("land seen in Java beyond 211 km:", (d[w] > 211).sum() * .16, "km2")
r2, c2 = np.where((a <= .5) & (s > 0)); print("farthest sea seen: %.0f km" % (np.hypot(g[0] + (c2 + .5) * g[1] - X0, g[3] + (r2 + .5) * g[5] - Y0).max() / 1000))
# 2. the panorama against viewshed, on the same cells
pole = gdal.Open(f"{W}/both.tif"); b = pole.ReadAsArray()[0].astype("f8"); n, m = b.shape
km = (np.arange(n) + .5)[:, None] * .3002
A = np.degrees(np.arctan((b - 2999 - .0673 * km * km) / (km * 1000)))
hide = np.vstack([np.full((1, m), -90.), np.maximum.accumulate(A, 0)[:-1]]); V = A > hide

P = gdal.Warp("", f"{W}/seen.tif", options=gdal.WarpOptions(format="MEM", dstSRS=pole.GetProjection(), outputBounds=(-180, 87.3, 180, 90), width=m, height=n, resampleAlg="near", errorThreshold=0)).ReadAsArray() > 0
for nm, M in (("land", b > 0), ("sea", b <= 0)):
    q = M & (km < 200) & (km > 2); area = np.broadcast_to(km, b.shape)
    print("panorama and viewshed agree on", nm, "within 200 km: %.1f %%" % (100 * (area * (V == P))[q].sum() / area[q].sum()))
# 3. which summits stand in the pictures
for q in csv.DictReader(open(f"{W}/summits.csv")):
    az, _, dd = G.inv(115.498, -8.3407, float(q["lon"]), float(q["lat"])); az %= 360; dd /= 1000
    if 2 < dd < 299:

        lon = (180 - az + 180) % 360 - 180  # longitude in the turned globe: south is 0
        cc = int((lon + 180) / .15); rr = int(dd / .3002); ok = V[max(0, rr - 8):rr + 9, max(0, cc - 6):cc + 7]; aa = A[max(0, rr - 8):rr + 9, max(0, cc - 6):cc + 7]
        px = 2400 - cc
        print(f"{q['name']:18s} direction {az:5.0f}  {dd:5.0f} km  angle {aa.max():5.2f}  cells seen {ok.sum():3d}  x in turn.png {px*1600/2400:5.0f}  x in west.png {(px-1640)*1600/560:5.0f}  y in west.png {(1-aa.max())*700/10.5:4.0f}")
# 4. the tip of the shadow
sh, gs = rd("sun.tif"); h, _ = rd("bali.tif"); u = np.array([-np.sin(np.radians(66)), -np.cos(np.radians(66))])
for off in range(-3, 4):
    t = np.arange(500, 60000, 40); px = X0 + u[0] * t - u[1] * off * 100; py = Y0 + u[1] * t + u[0] * off * 100
    c = ((px - gs[0]) / gs[1]).astype(int); r = ((py - gs[3]) / gs[5]).astype(int); ok = (r >= 0) & (r < sh.shape[0]) & (c >= 0) & (c < sh.shape[1]); v = sh[r[ok], c[ok]] == 0; t = t[ok]
    run = np.where(~np.array([v[i:i + 15].any() for i in range(len(v))]))[0]; e = t[run[0]] if len(run) else t[-1]
    q = T.transform(X0 + u[0] * e, Y0 + u[1] * e); print("shadow ends at %.1f km" % (e / 1000), [round(z, 3) for z in q], near(*q, "P", 3))
print("shadow of the land in the picture: %.0f %%" % (100 * ((sh == 0) & (h > 0)).sum() / (h > 0).sum()))
# 5. the crowd
for x, y in ((334500, 9077700), (289500, 9078100), (327100, 9084300), (259500, 9086100)):
    print("crowd", x, y, near(*T.transform(x, y), "T"))
cr, gc = rd("crowd_land.tif"); co, _ = rd("coarse.tif")
# 6. the finer relief
d = gdal.Open(F90); f = d.ReadAsArray(); gt = d.GetGeoTransform()
P6 = [("Karang", 106.052, -6.269), ("Ciremai", 108.406, -6.894), ("Muria", 110.89, -6.619), ("Semeru", 112.923, -8.11), ("Agung", 115.498, -8.34), ("Tambora", 117.96, -8.248)]
Q = []
for nm, x, y in P6:
    c = int((x - gt[0]) / gt[1]); r = int((y - gt[3]) / gt[5]); w = f[r - 20:r + 21, c - 20:c + 21]; k = np.unravel_index(w.argmax(), w.shape)
    Q.append((nm, gt[0] + (c - 20 + k[1] + .5) * gt[1], gt[3] + (r - 20 + k[0] + .5) * gt[5], float(w.max())))
for p, q in zip(Q, Q[1:]):
    D = G.inv(p[1], p[2], q[1], q[2])[2]; k = int(D / 60); pt = np.array(G.npts(p[1], p[2], q[1], q[2], k)); t = np.arange(1, k + 1) / (k + 1); e = t * D
    z = np.maximum(0, f[((pt[:, 1] - gt[3]) / gt[5]).astype(int), ((pt[:, 0] - gt[0]) / gt[1]).astype(int)])
    gap = p[3] + 2 + (q[3] - p[3]) * t - .85714 * e * (D - e) / 12742017.6 - z; o = (e > 1500) & (e < D - 1500)
    print(f"GLO-90: {p[0]} {p[3]:.0f} m to {q[0]} {q[3]:.0f} m, {D/1000:.1f} km, {gap[o].min():.0f} m above the land")

# 7. the view from Agung over the finer relief, in cells of 200 m, and the share of the shadow land that faces the sun
O = gdal.WarpOptions(format="MEM", dstSRS="EPSG:32750", outputBounds=(40000, 8860000, 580000, 9300000), xRes=200, yRes=200, resampleAlg="average", outputType=gdal.GDT_Float32)
m2 = gdal.Warp("", F90, options=O); a2 = m2.ReadAsArray(); g2 = m2.GetGeoTransform()
r0 = int((9082000 - g2[3]) / g2[5]); c0 = int((330000 - g2[0]) / g2[1]); w = a2[r0:r0 + 50, c0:c0 + 50]; k = np.unravel_index(w.argmax(), w.shape)
v2 = gdal.ViewshedGenerate(m2.GetRasterBand(1), "MEM", "", [], g2[0] + (c0 + k[1] + .5) * 200, g2[3] - (r0 + k[0] + .5) * 200, 2999 - float(w.max()), 0, 255, 0, 0, -1, .85714, gdal.GVM_Edge, 0).ReadAsArray() > 0
print("GLO-90, cells of 200 m: land on the map %d km2, land seen %d km2, sea seen %d km2" % ((a2 > .5).sum() * .04, (v2 & (a2 > .5)).sum() * .04, (v2 & (a2 <= .5)).sum() * .04))
gy, gx = np.gradient(h, 80.0); az = np.radians(66); facing = np.sin(np.radians(4)) - np.cos(np.radians(4)) * (gx * np.sin(az) - gy * np.cos(az)) > 0
yy, xx = np.mgrid[0:h.shape[0], 0:h.shape[1]]; X = gs[0] + (xx + .5) * 80 - X0; Y = gs[3] - (yy + .5) * 80 - Y0
along = X * u[0] + Y * u[1]; across = np.abs(X * u[1] - Y * u[0]); tri = (sh == 0) & (h > 0) & (along > 3000) & (along < 36500) & (across < 6000 * (1 - along / 37000) + 300)
print("shadow triangle of Agung beyond 3 km: %.0f %% of its cells face the sun" % (100 * facing[tri].mean()))
