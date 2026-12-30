"""Check group U of Chapter 0 with numpy: rasters with different extents, cell sizes and "no data" (ledger L165, L167).

  python tools/measure_grids.py <folder of Chapter 0 after a run>     e.g. E:/temp/gdal1line/lines/ch00

Reads ndvi.tif, ndvi_2018.tif, no_cloud.tif, heights.tif and samosir.tif, runs the GDAL commands in a temporary folder,
and compares every cell with the same calculation in numpy. Needs GDAL 3.12 or later. Nothing in the folder is changed.
"""
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from osgeo import gdal

gdal.UseExceptions()
SRC = Path(sys.argv[1]).resolve()
N = -9999
WHOLE = (440000, 255000, 515000, 322000)
SMALL = (455000, 265000, 500000, 310000)
FOREST = ["--pixel-function", "expression", "--pixel-function-arg", "expression=(B1>0.8 && B2>1500) ? 1 : 0"]
STRICT = ["--pixel-function-arg", "propagateNoData=true"]


def box(b):
    return ["--bbox", ",".join(map(str, b))]


def read(p):
    d = gdal.Open(str(p))
    return d.ReadAsArray()


def on(p, res, bounds=WHOLE):
    """The raster on a grid that covers `bounds`: each cell has the value of the nearest cell, and N outside the raster."""
    w = gdal.Warp("", str(p), format="MEM", outputBounds=bounds, xRes=res, yRes=res, resampleAlg="near", dstNodata=N)
    return w.ReadAsArray()


with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
    def mosaic(*args):
        """The cells that `gdal raster mosaic` writes, or its error message."""
        out = Path(tmp) / f"r{len(list(Path(tmp).iterdir()))}.tif"
        files = [str(SRC / a) if str(a).endswith(".tif") else a for a in args]
        k = sum(str(a).endswith(".tif") for a in args)
        r = subprocess.run(["gdal", "raster", "mosaic", "--quiet", *files[:k], str(out), *files[k:]], capture_output=True, text=True)
        # GDAL 3.12.3 also ends with code 0 when it could not write the file
        return read(out) if out.exists() else r.stderr.strip().splitlines()[0]

    def bad(got, want):
        return int((np.abs(got - want) > 1e-9).sum())

    print("GDAL", gdal.__version__)
    n, h = read(SRC / "ndvi.tif"), on(SRC / "heights.tif", 100)
    want = np.where((n == N) | (h == N), N, ((n > .8) & (h > 1500)) * 1.0)
    got = mosaic("ndvi.tif", "heights.tif", "--resolution", "highest", *box(WHOLE), *FOREST, *STRICT)
    print("formula, with the box: cells", got.size, "wrong", bad(got, want))
    print("formula, without a box:", mosaic("ndvi.tif", "heights.tif", "--resolution", "highest", *FOREST, *STRICT))
    print("no --resolution:", mosaic("ndvi.tif", "heights.tif", "--pixel-function", "mean"))
    print("another data type:", mosaic("ndvi.tif", "fit.tif", "--pixel-function", "mean"))

    for name in ("no_cloud.tif", "samosir.tif"):
        a, b = read(SRC / "ndvi_2018.tif"), on(SRC / name, 100)
        va, vb = a != N, b != N
        m = np.ma.array([a, b], mask=[~va, ~vb])
        print(f"2018 and {name}: both {(va & vb).sum()}, only 2018 {(va & ~vb).sum()}, only the other {(~va & vb).sum()}, none {(~va & ~vb).sum()}")
        for f, w in (("mean", m.mean(0)), ("median", m.mean(0)), ("min", m.min(0)), ("max", m.max(0)), ("sum", m.sum(0))):
            got = mosaic("ndvi_2018.tif", name, "--resolution", "highest", "--pixel-function", f)
            print(f"  {f}: wrong {bad(got, w.filled(N))}, empty {(got == N).sum()}, 0 where no raster has a value {(got[~va & ~vb] == 0).sum()}")
        w = np.where(va & vb, (a + b) / 2, N)
        got = mosaic("ndvi_2018.tif", name, "--resolution", "highest", "--pixel-function", "mean", *STRICT)
        print(f"  mean, propagateNoData: wrong {bad(got, w)}, empty {(got == N).sum()}")
    got = mosaic("ndvi_2018.tif", "samosir.tif", "--resolution", "highest", *box(SMALL), "--pixel-function", "mean", *STRICT)
    print("  the same with the box of samosir.tif: cells", got.size, "wrong", bad(got, w[120:570, 150:600]), "empty", (got == N).sum())

    low = mosaic("ndvi_2018.tif", "--resolution", "300,300", *box(SMALL), "--pixel-function", "mean")
    block = read(SRC / "ndvi_2018.tif")[120:570, 150:600].reshape(150, 3, 150, 3).swapaxes(1, 2)
    same = (np.abs(block - low[:, :, None, None]) < 1e-9).any((2, 3)).mean()
    print(f"larger cells in mosaic: {same:.1%} hold the value of one of their nine cells; equal to the mean of the nine: {(np.abs(block.mean((2, 3)) - low) < 1e-9).mean():.1%}")
