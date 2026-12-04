# A record of how numbers or files of this tutorial were made; ledger.md names this script. The paths are those of the
# author's computer, so change them to yours. It can need Python packages that environment.yml does not have.
"""Numbers of Chapter 16. Needs the working folder of the executed chapter.
   python tools/measure_ch16.py loops | morning | rest      (loops downloads about 200 MB two times)"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
from osgeo import gdal, ogr

gdal.UseExceptions()
R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R / "src"))
import oneline  # noqa: E402

W = Path("E:/temp/gdal1line/lines/ch16")
T = Path("E:/temp/gdal1line/c16/measure")
ENV = oneline.environment() | {"MSYS_NO_PATHCONV": "1"}
os.environ["PATH"] = ENV["PATH"]
BASH = next(p / "bin/bash.exe" for p in Path(shutil.which("git")).parents if (p / "bin/bash.exe").exists())


def loops():
    """The same 101 lines, one after the other and eight at a time, in two new folders"""
    sums = {}
    for name, line in (("eight at a time", 'xargs -P 8 -I{} sh -c "{}" < jobs.csv'), ("one after the other", "sh jobs.csv")):
        d = T / name.replace(" ", "_"); shutil.rmtree(d, ignore_errors=True); d.mkdir(parents=True)
        for f in ("jobs.csv", "cloud.gpkg"):
            shutil.copy(W / f, d)
        t = time.time(); subprocess.run([str(BASH), "-c", line], cwd=d, env=ENV, check=True); t = time.time() - t
        files = sorted(d.glob("crater-*.tif"))
        sums[name] = {f.name: hashlib.sha1(f.read_bytes()).hexdigest() for f in files}
        print(f"{name}: {len(files)} files, {sum(f.stat().st_size for f in files) / 1e6:.0f} MB, {t:.0f} s")
    a, b = sums.values(); print("the same files:", a == b)


def morning():
    """morning.bat and morning.sh on a good morning and on a bad one (an address that does not exist)"""
    for name, cmd in (("morning.bat", ["cmd", "/d", "/c", str(T / "morning.bat_test" / "morning.bat")]), ("morning.sh", [str(BASH), "morning.sh"])):
        d = T / f"{name}_test"; shutil.rmtree(d, ignore_errors=True); d.mkdir(parents=True)
        for f in [*W.glob("*.gdalg.json"), *W.glob("*.txt"), W / "relief.tif", W / name]:
            shutil.copy(f, d)
        there = lambda: hashlib.sha1((d / "today.jpg").read_bytes()).hexdigest()[:8] if (d / "today.jpg").exists() else None
        for what in ("good", "bad", "good again"):
            q = d / "quakes.gdalg.json"
            if what == "bad":
                good = q.read_text(); q.write_text(good.replace("earthquake.usgs.gov", "nobody.invalid"))
            elif what == "good again":
                q.write_text(good)
            before = there(); t = time.time()
            p = subprocess.run(cmd, cwd=d, env=ENV, capture_output=True, text=True)
            print(f"{name:12} {what:10} exit {p.returncode}, {time.time() - t:4.1f} s, picture {before} -> {there()}, new.jpg left over: {(d / 'new.jpg').exists()}")
        print((d / "morning.log").read_text().strip())


def rest():
    a = gdal.Open(str(W / "shade.tif")).ReadAsArray(); b = gdal.Open(str(W / "shade.gdalg.json")).ReadAsArray()
    print("shade.tif and its recipe: cells that differ:", int((a != b).sum()), "| sizes:", (W / "shade.tif").stat().st_size, (W / "shade.gdalg.json").stat().st_size,
          f"{(W / 'shade.tif').stat().st_size / (W / 'shade.gdalg.json').stat().st_size:,.0f} times")
    c = list(csv_rows("volcanoes.csv")); n = [x["name"] for x in c]
    print("volcanoes:", len(c), "names that occur twice:", {x["name"]: [(y["number"], y["x"], y["y"]) for y in c if y["name"] == x["name"]] for x in c if n.count(x["name"]) > 1})
    print("same height:", sorted({x["height"] for x in c if [y["height"] for y in c].count(x["height"]) > 1}))
    q = list(csv_rows("quakes.csv")); per = {}
    for x in q:
        per[x["day"]] = per.get(x["day"], 0) + 1
    top = sorted(per, key=per.get)[-6:][::-1]
    print("earthquakes:", len(q), "days:", len(per), "of", (np.datetime64("2026-12-01") - np.datetime64("2023-12-01")).astype(int), "| most in one day:", [(d, per[d]) for d in top])
    # the lossy picture in the package
    m = gdal.Open(str(W / "minutes.tif")).ReadAsArray().astype(int)
    for f in ("padang.gpkg", "exact.gpkg"):
        g = gdal.Open(str(W / f)).ReadAsArray()[:3].astype(int); d = np.abs(m - g)
        print(f, "largest difference", d.max(), "| mean", round(float(d.mean()), 2), "| cells that differ", f"{(d.max(0) > 0).mean():.0%}")
    # the shapes on their trips: how many decimals did they have before?
    ds = ogr.Open(str(W / "home.gpkg")); lay = ds.GetLayer(0); w = ogr.osr.SpatialReference(); w.ImportFromEPSG(4326); w.SetAxisMappingStrategy(0); worst = 0
    for f in lay:
        g = f.GetGeometryRef().Clone(); g.TransformTo(w)
        for i in range(g.GetGeometryCount()):
            for r in range(g.GetGeometryRef(i).GetGeometryCount()):
                p = np.array(g.GetGeometryRef(i).GetGeometryRef(r).GetPoints())[:, :2] * 1e7; worst = max(worst, np.abs(p - p.round()).max())
    print(f"distance of the original corners from 7 decimals: at most {worst:.2f} units of the last decimal; half a unit is {0.5e-7 * 111320 * 1000:.1f} mm, in both directions {0.5e-7 * 111320 * 1000 * 2 ** .5:.1f} mm")
    for f in ("home.gpkg", "shp.shp", "geojson.geojson", "kml.kml", "fgb.fgb", "csv.csv"):
        o = ogr.Open(str(W / f)); d = o.GetLayer(0); print(f, "columns:", d.GetLayerDefn().GetFieldCount(), "| geometry columns:", d.GetLayerDefn().GetGeomFieldCount())
    r = [p for p in W.glob("*.gdalg.json") if p.stem not in ("shade.gdalg", "marks.gdalg")]
    print("recipes of section 1:", len(r), sum(p.stat().st_size for p in r), "bytes")
    d = json.loads(oneline.run('ogr2ogr -f GeoJSON /vsistdout/ "https://earthquake.usgs.gov/fdsnws/event/1/query?format=geojson&eventtype=earthquake&minlatitude=-13&maxlatitude=9&minlongitude=93&maxlongitude=142&minmagnitude=4&starttime=2004-12-21&endtime=2005-01-20"'))
    f = [x["properties"] for x in d["features"]]; big = max(f, key=lambda x: x["mag"])
    print("2004-12-21 to 2005-01-20:", len(f), "earthquakes; strongest", big["mag"], big["place"], np.datetime64(big["time"], "ms"), "| after it and west of 97 E:",
          sum(x["properties"]["time"] > big["time"] and x["geometry"]["coordinates"][0] < 97 for x in d["features"]))


def csv_rows(name):
    import csv
    return csv.DictReader(open(W / name, encoding="utf-8"))


if __name__ == "__main__":
    for a in sys.argv[1:]:
        globals()[a]()
