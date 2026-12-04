# A record of how numbers or files of this tutorial were made; ledger.md names this script. The paths are those of the
# author's computer, so change them to yours. It can need Python packages that environment.yml does not have.
"""Make the files of the groups S to W of Chapter 0: scan.jpg, samples.csv, sea360.tif, messy.csv, minutes.csv, bow.geojson, old.shp and old.dbf.
before.tif: Sentinel-2 Level-2A of 2018-06-06 (tiles 47NMC, 47NMD, 47NNC of https://registry.opendata.aws/sentinel-2-l2a-cogs), bands B04 and B08,
gdalwarp -t_srs EPSG:32647 -te 440000 255000 515000 322000 -tr 100 100 -r average -srcnodata 0, then gdal raster stack."""
import json, os, shutil
from pathlib import Path
import numpy as np, netCDF4
from PIL import Image
from osgeo import gdal, ogr, osr
gdal.UseExceptions()
OUT = Path(__file__).resolve().parents[1] / "sample-data/ch00"; L = Path("E:/temp/gdal1line/lines/ch00"); T = Path("E:/temp/gdal1line/c0b")
shutil.copy(T / "before.tif", OUT / "before.tif")

# ---- a piece of the old map (PD, U.S. Army Map Service), https://upload.wikimedia.org/wikipedia/commons/c/cc/Map_of_Lake_Toba.jpg
Image.open("E:/temp/gdal1line/c0b/toba/new.jpg").convert("RGB").crop((880, 40, 3450, 2640)).save(OUT / "scan.jpg", quality=80, optimize=True)

# ---- 80 places with their height, read from the relief of section 2
r = gdal.Open(str(L / "toba.tif")); g = r.GetGeoTransform(); h = r.ReadAsArray(); rng = np.random.default_rng(80)
rows = ["place,lon,lat,height"]
for k in range(80):
    c, w = int(rng.integers(5, r.RasterXSize - 5)), int(rng.integers(5, r.RasterYSize - 5))
    rows.append(f"{k+1},{g[0]+(c+.5)*g[1]:.4f},{g[3]+(w+.5)*g[5]:.4f},{int(h[w,c])}")
(OUT / "samples.csv").write_text("\n".join(rows) + "\n", newline="\n")

# ---- the temperature of all seas, from 0 to 360 degrees east, cells of 1 degree
with netCDF4.Dataset("E:/temp/gdal1line/ch10/coraltemp_v3.1_20190901.nc") as f:
    v = f["analysed_sst"]; lat = f["lat"][:]; a = np.ma.filled(v[0].astype(float), np.nan)
    if lat[0] < lat[-1]: a = a[::-1]
import warnings; warnings.filterwarnings("ignore")
n = a.shape[0] // 180; a = np.nanmean(a.reshape(180, n, 360, n), axis=(1, 3)); a = np.roll(a, 180, axis=1); print("sea", a.shape, np.nanmin(a), np.nanmax(a))
t = gdal.GetDriverByName("GTiff").Create(str(OUT / "sea360.tif"), 360, 180, 1, gdal.GDT_Float32, ["COMPRESS=DEFLATE", "PREDICTOR=3"])
t.SetGeoTransform((0, 1, 0, 90, 0, -1)); s = osr.SpatialReference(); s.ImportFromEPSG(4326); t.SetProjection(s.ExportToWkt()); b = t.GetRasterBand(1); b.SetNoDataValue(-99); b.WriteArray(np.where(np.isnan(a), -99, np.round(a, 1)).astype("f4")); b = t = None

# ---- files that are broken on purpose
(OUT / "messy.csv").write_text("name;east;north;height\nParapat;98,9349;2,6630;1.029,5\nPangururan;98,6961;2,6081;912,0\nBalige;99,0657;2,3328;933,5\n", newline="\n")
(OUT / "minutes.csv").write_text("name,lat,lon\nParapat,02 39 47 N,098 56 06 E\nPangururan,02 36 29 N,098 41 46 E\nJakarta,06 10 31 S,106 49 38 E\n", newline="\n")
(OUT / "bow.geojson").write_text(json.dumps({"type": "FeatureCollection", "name": "bow", "features": [{"type": "Feature", "properties": {"name": "field"}, "geometry": {"type": "Polygon", "coordinates": [[[98.7, 2.5], [98.8, 2.6], [98.8, 2.5], [98.7, 2.6], [98.7, 2.5]]]}}]}) + "\n", newline="\n")
for e in ("shp", "dbf", "shx", "prj", "cpg"):
    if (T / f"old.{e}").exists(): os.remove(T / f"old.{e}")
ds = ogr.GetDriverByName("ESRI Shapefile").CreateDataSource(str(T / "old.shp")); ly = ds.CreateLayer("old", None, ogr.wkbPoint, ["ENCODING=CP874"]); ly.CreateField(ogr.FieldDefn("name", ogr.OFTString))
for n, x, y in (("กรุงเทพ", 100.50, 13.75), ("ภูเก็ต", 98.39, 7.89), ("หาดใหญ่", 100.47, 7.01)):   # Bangkok, Phuket, Hat Yai in Thai, in the old Windows code page 874
    q = ogr.Feature(ly.GetLayerDefn()); q["name"] = n; q.SetGeometry(ogr.CreateGeometryFromWkt(f"POINT({x} {y})")); ly.CreateFeature(q)
ds = None
for e in ("shp", "dbf"): shutil.copy(T / f"old.{e}", OUT / f"old.{e}")
print(sorted((p.name, p.stat().st_size) for p in OUT.iterdir()))
