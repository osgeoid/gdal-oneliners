"""Run the command lines of the chapters from a notebook, unchanged.

    import oneline
    WORK = oneline.start("01")      # makes and enters a working folder, registers %%line
    
    %%line
    ogrinfo -so world.gpkg

Every line of a `%%line` cell is handed as it is to the shell of the operating system: cmd on Windows, sh on
macOS and Linux. Nothing is added, replaced or escaped, so the same line can be pasted into a terminal. If a line
fails, the cell stops with an error. Progress bars are left out of the printed output.

The website shows `%%line` cells without their first line (assets/line-cells.lua). `%%line live` marks lines that ask
for the news of today: they run in the same way, but tools/test_lines.py does not compare what comes out.
"""
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROGRESS = re.compile(r"^0\.\.\.10\.\.\.20.*$")


def environment() -> dict:
    """The environment for the lines: the GDAL next to this Python comes first, if there is one."""
    env = dict(os.environ)
    prefix = Path(sys.prefix)
    if os.name == "nt":
        bins, share = [prefix / "Library" / "bin", prefix / "Scripts", prefix], prefix / "Library" / "share"
        plugins = prefix / "Library" / "lib" / "gdalplugins"
    else:
        bins, share, plugins = [prefix / "bin"], prefix / "share", prefix / "lib" / "gdalplugins"
    if (share / "gdal").is_dir():                # a conda environment: use its programs and its data files
        env["PATH"] = os.pathsep.join([*map(str, bins), env.get("PATH", "")])
        env["GDAL_DATA"] = str(share / "gdal")
        env["PROJ_DATA"] = env["PROJ_LIB"] = str(share / "proj")
        if plugins.is_dir():
            env["GDAL_DRIVER_PATH"] = str(plugins)
    return env


def run(line: str, env: dict | None = None) -> str:
    """Run one line in the system shell in the current folder; return what it printed, or raise."""
    p = subprocess.run(line, shell=True, env=env or environment(), stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                       stdin=subprocess.DEVNULL)
    text = p.stdout.decode("utf-8", "replace").replace("\r\n", "\n")
    text = "\n".join(t for t in text.split("\n") if not PROGRESS.match(t)).strip("\n")
    if p.returncode:
        raise RuntimeError(f"the line ended with exit code {p.returncode}:\n{text}")
    return text


def lines_of(cell: str) -> list[str]:
    return [t.strip() for t in cell.splitlines() if t.strip()]


def start(chapter: str) -> Path:
    """Make the chapter's working folder, copy its small input files there, enter it and register %%line.

    The folder is $GDAL_ONELINERS/chNN if that variable is set, otherwise gdal-oneliners/chNN in your home folder.
    """
    work = Path(os.environ.get("GDAL_ONELINERS") or Path.home() / "gdal-oneliners") / f"ch{chapter}"
    work.mkdir(parents=True, exist_ok=True)
    for f in (ROOT / "sample-data" / f"ch{chapter}").glob("*"):
        shutil.copy(f, work / f.name)
    os.chdir(work)

    from IPython import get_ipython

    def line(_, cell):
        for one in lines_of(cell):
            text = run(one)
            if text:
                print(text)
    get_ipython().register_magic_function(line, magic_kind="cell", magic_name="line")
    return work


def jobs(name: str, at_once: int = 8) -> None:
    """Run every line of a text file, several at the same time, and stop if one fails. The loops in the text do the same."""
    import time
    from concurrent.futures import ThreadPoolExecutor
    todo, start_time = lines_of(Path(name).read_text(encoding="utf-8")), time.perf_counter()
    with ThreadPoolExecutor(at_once) as pool:
        list(pool.map(run, todo))
    print(f"{len(todo)} lines, {at_once} at a time: {time.perf_counter() - start_time:.0f} seconds")


def show(picture: str):
    """Show a picture from the working folder in the notebook."""
    from IPython.display import Image
    return Image(filename=picture)


def preview(name: str, width: int = 400, layer: str | None = None, gamma: float = 1):
    """Show a raster or a vector file as a small picture, made by GDAL in a temporary folder.

    A raster with one band is stretched from black to white. A gamma below 1 makes its dark parts brighter. Vector shapes get a thin dark outline on paper.
    For looking only: the file itself is not changed.
    """
    import json
    import tempfile
    from IPython.display import Image
    with tempfile.TemporaryDirectory() as t:
        t = Path(t).as_posix()
        env = environment() | {"GDAL_PAM_ENABLED": "NO"}
        try:
            info = json.loads(run(f'gdalinfo -json "{name}"', env))
        except RuntimeError:
            info = None
        if info and info.get("bands"):
            band = info["bands"][0]
            how = "-a_nodata none " if band["type"] == "Byte" or band.get("noDataValue") == 0 else ""   # show 0 as black, also if it means "no data"
            if band["colorInterpretation"] == "Palette":
                how += "-expand rgb"
            elif len(info["bands"]) < 3:
                how += "-b 1 -ot Byte -scale -r average" + (f" -exponent {gamma}" if gamma != 1 else "")
            else:
                how += "-r average"
            run(f'gdal_translate -q -of PNG {how} -outsize {width} 0 "{name}" "{t}/p.png"', env)
        else:
            info = json.loads(run(f'ogrinfo -json -al -so "{name}"', env))
            lay = next(x for x in info["layers"] if x.get("geometryFields") and layer in (None, x["name"]))
            g = lay["geometryFields"][0]["name"] or "geometry"
            x0, y0, x1, y1 = lay["geometryFields"][0]["extent"]
            pad = 0.03 * max(x1 - x0, y1 - y0)
            x0, y0, x1, y1 = x0 - pad, y0 - pad, x1 + pad, y1 + pad
            cell = (x1 - x0) / (3 * width)
            rows = round((y1 - y0) / cell)
            (Path(t) / "c.txt").write_text("0 250 248 242\n1 222 226 214\n2 40 62 82\n")
            for k, (what, how) in enumerate((("g", "where st_dimension(g)=2"), (f"st_buffer(case when st_dimension(g)=2 then st_boundary(g) else g end, case when st_dimension(g)=0 then {9 * cell} else {1.7 * cell} end)", ""))):
                run(f'ogr2ogr {"-update" if k else "-overwrite"} -f GPKG "{t}/s.gpkg" "{name}" -dialect SQLite -sql "select {k + 1} v, {what} geom from (select \\"{g}\\" g from \\"{lay["name"]}\\") {how}" -nln s{k} -nlt GEOMETRY -a_srs EPSG:3857', env)
            run(f'gdal_rasterize -q -a v -init 0 -ot Byte -te {x0} {y0} {x1} {y1} -ts {3 * width} {rows} -l s0 "{t}/s.gpkg" "{t}/r.tif"', env)
            run(f'gdal_rasterize -q -a v -l s1 "{t}/s.gpkg" "{t}/r.tif"', env)
            run(f'gdaldem color-relief -q "{t}/r.tif" "{t}/c.txt" "{t}/c.tif"', env)
            run(f'gdal_translate -q -of PNG -outsize {width} 0 -r average "{t}/c.tif" "{t}/p.png"', env)
        return Image(data=Path(t, "p.png").read_bytes())
