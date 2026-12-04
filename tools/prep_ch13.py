# A record of how numbers or files of this tutorial were made; ledger.md names this script. The paths are those of the
# author's computer, so change them to yours. It can need Python packages that environment.yml does not have.
"""Make sample-data/ch13/dekads.tif: the mean rain of each of the 36 dekads of the year, 1991 to 2020, for Indonesia.
Source: CHIRPS v3.0 global dekads (here a local copy of all dekads in one netCDF, compared below with files of the public server)."""
from pathlib import Path
import numpy as np, netCDF4
from osgeo import gdal
gdal.UseExceptions()
SRC = "E:/temp/chirps/dekad/wld_cli_chirps3_dekad_1981_2025.nc"; OUT = Path(__file__).resolve().parents[1] / "sample-data/ch13"
URL = "/vsicurl/https://data.chc.ucsb.edu/products/CHIRPS/v3.0/dekads/global/tifs/chirps-v3.0.{}.{:02d}.{}.tif"
f = netCDF4.Dataset(SRC); v = f["precip"]; lat, lon = f["lat"][:], f["lon"][:]
r, c = int(np.argmin(abs(lat - 6.475))), int(np.argmin(abs(lon - 94.525))); print(v.shape, lat[r], lon[c], lat[1] < lat[0])
def window(i): return np.ma.filled(np.ma.masked_invalid(v[i, r - 359:r + 1, c:c + 940]).astype("f8"), np.nan)[::-1]     # this copy runs from south to north
for y, m, d in ((1994, 2, 1), (2007, 8, 3), (2020, 12, 2)):                     # is the local copy the public one?
    a = window((y - 1981) * 36 + (m - 1) * 3 + d - 1); ds = gdal.Open(URL.format(y, m, d))
    g = ds.GetGeoTransform(); b = ds.ReadAsArray(round((94.5 - g[0]) / g[1]), round((6.5 - g[3]) / g[5]), 940, 360).astype("f8"); b[b < 0] = np.nan
    print(y, m, d, "largest difference", np.nanmax(abs(a - b)), "land cells", np.isfinite(b).sum(), "same land", np.array_equal(np.isfinite(a), np.isfinite(b)))
mean = np.zeros((36, 360, 940)); n = np.zeros((36, 360, 940))
for y in range(1991, 2021):
    for k in range(36):
        a = window((y - 1981) * 36 + k); ok = np.isfinite(a); mean[k][ok] += a[ok]; n[k] += ok
mean = np.where(n == 30, mean / np.maximum(n, 1), np.nan); OUT.mkdir(exist_ok=True)
q = np.where(np.isfinite(mean), np.round(mean * 10), -9999).astype("i2")        # tenths of a millimetre
mem = gdal.GetDriverByName("MEM").Create("", 940, 360, 36, gdal.GDT_Int16); mem.SetGeoTransform((94.5, 0.05, 0, 6.5, 0, -0.05)); mem.SetProjection("EPSG:4326")
M = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
for k in range(36):
    b = mem.GetRasterBand(k + 1); b.WriteArray(q[k]); b.SetNoDataValue(-9999); b.SetScale(0.1); b.SetUnitType("mm"); b.SetDescription(f"{M[k // 3]} {k % 3 + 1}")
gdal.GetDriverByName("GTiff").CreateCopy(str(OUT / "dekads.tif"), mem, options=["COMPRESS=DEFLATE", "PREDICTOR=2", "ZLEVEL=9", "INTERLEAVE=BAND"])
print("years used", int(n[:, np.isfinite(mean[0])].min()), "land", int(np.isfinite(mean[0]).sum()), "max mm", np.nanmax(mean)); print((OUT / "dekads.tif").stat().st_size / 1e6, "MB")
