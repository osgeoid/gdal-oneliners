"""Chapter 3: compare star altitudes and azimuths with the US Naval Observatory, with and without precession.

  python tools/check_sky.py fetch                    write sample-data/ch03/usno.csv from the USNO service
  python tools/check_sky.py compare path/to/sky.gpkg  differences for the stars in that file

The chapter's lines use star positions for the year 2000, as the HYG catalogue gives them. USNO gives positions for the
date. `compare` computes the angle between the two, first as the chapter does, then after turning the catalogue's
positions to the date of the observation (precession, with rates of 2306.2181 and 2004.3109 arc seconds per century).
"""
import csv
import io
import json
import math
import subprocess
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from oneline import environment  # noqa: E402

REF = ROOT / "sample-data" / "ch03" / "usno.csv"
DATE, TIME, LAT, LON = "2026-12-31", "17:00", -6.2, 106.8
URL = f"https://aa.usno.navy.mil/api/celnav?date={DATE}&time={TIME}&coords={LAT},{LON}"
PLANETS = {"Venus", "Mars", "Jupiter", "Saturn", "Moon", "Sun", "ARIES"}
rad = math.radians


def fetch() -> None:
    with urllib.request.urlopen(URL, timeout=60) as r:
        data = json.load(r)["properties"]["data"]
    rows = [(x["object"].title(), round(x["almanac_data"]["hc"], 3), round(x["almanac_data"]["zn"], 3)) for x in data
            if x["object"] not in PLANETS and x["almanac_data"].get("hc", -1) > 0]
    REF.parent.mkdir(parents=True, exist_ok=True)
    with open(REF, "w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["star", "altitude", "azimuth"])
        w.writerows(sorted(rows))
    print(f"{len(rows)} stars above the horizon -> {REF.relative_to(ROOT).as_posix()}")


def vector(ra: float, dec: float) -> list[float]:
    return [math.cos(dec) * math.cos(ra), math.cos(dec) * math.sin(ra), math.sin(dec)]


def turn(v: list[float], a: float, axis: str) -> list[float]:
    c, s = math.cos(a), math.sin(a)
    x, y, z = v
    return [c * x + s * y, -s * x + c * y, z] if axis == "z" else [c * x - s * z, y, s * x + c * z]


def precess(v: list[float], t: float) -> list[float]:
    """From the year 2000 to t centuries later."""
    arc = rad(1 / 3600)
    zeta = (2306.2181 * t + 0.30188 * t * t) * arc
    z = (2306.2181 * t + 1.09468 * t * t) * arc
    theta = (2004.3109 * t - 0.42665 * t * t) * arc
    return turn(turn(turn(v, -zeta, "z"), theta, "y"), -z, "z")


def horizon(v: list[float], sidereal: float) -> tuple[float, float]:
    ra, dec, lat = math.atan2(v[1], v[0]), math.asin(v[2]), rad(LAT)
    h = rad(sidereal) - ra
    return (math.asin(math.sin(lat) * math.sin(dec) + math.cos(lat) * math.cos(dec) * math.cos(h)),
            math.atan2(-math.cos(dec) * math.sin(h), math.sin(dec) * math.cos(lat) - math.cos(dec) * math.cos(h) * math.sin(lat)))


def apart(a: tuple[float, float], b: tuple[float, float]) -> float:
    c = math.sin(a[0]) * math.sin(b[0]) + math.cos(a[0]) * math.cos(b[0]) * math.cos(a[1] - b[1])
    return math.degrees(math.acos(max(-1.0, min(1.0, c))))


def query(dataset: str, sql: str) -> list[dict]:
    out = subprocess.run(["ogr2ogr", "-f", "CSV", "/vsistdout/", dataset, "-sql", sql], env=environment(),
                         capture_output=True, check=True).stdout.decode("utf-8")
    return list(csv.DictReader(io.StringIO(out)))


def compare(dataset: str) -> None:
    env_path = environment()["PATH"]
    import os
    os.environ["PATH"] = env_path
    stars = {r["n"]: vector(rad(float(r["ra"])), rad(float(r["dec"])))
             for r in query(dataset, "select upper(proper) n, ra*15 ra, dec from stars where proper<>'' and mag<3.5")}
    day = float(query(dataset, f"select julianday('{DATE} {TIME}')-2451545.0 d")[0]["d"])
    whole = math.floor(day + 0.5) - 0.5                              # days from 2000 January 1.5 to the last midnight
    hours = (6.697375 + 0.065709824279 * whole + 1.0027379 * 24 * (day - whole) + LON / 15) % 24
    print(f"local sidereal time {hours:.4f} h")
    plain, turned = [], []
    with open(REF, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            v, ref = stars[r["star"].upper()], (rad(float(r["altitude"])), rad(float(r["azimuth"])))
            plain.append(apart(horizon(v, hours * 15), ref))
            turned.append(apart(horizon(precess(v, day / 36525), hours * 15), ref))
    for name, d in (("positions of 2000", plain), ("turned to the date", turned)):
        print(f"{name:20s} {len(d)} stars | mean {sum(d) / len(d):.3f} | largest {max(d):.3f} degrees")


if __name__ == "__main__":
    if sys.argv[1:2] == ["fetch"]:
        fetch()
    elif sys.argv[1:2] == ["compare"] and len(sys.argv) == 3:
        compare(sys.argv[2])
    else:
        sys.exit(__doc__)
