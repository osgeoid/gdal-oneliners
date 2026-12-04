"""Measure the colour files of the chapters (sample-data/ch*/*.txt) as people see them, not as numbers.

  python tools/check_colours.py                 report on every file; exit code 1 if a file breaks its own promise
  python tools/check_colours.py ramp V1,V2,... L1,C1,H1 L2,C2,H2 ...
                                                print a ramp for the values V, even in CIE lightness, chroma and hue

A colour file may say in its first line what it is for, and that is what gets checked:

  # ramp: from 0                a quantity: lightness must rise with every step, and evenly along the file
  # order: 2 3 4 5 6            classes with an order: lightness must rise from each to the next
  # apart: 3 4 5 6              classes without an order: clearly different, also with red-green colour blindness

Several promises are separated by a semicolon.

Lightness (L*), chroma and hue are those of CIE L*a*b* and L*C*h for sRGB and daylight D65. Difference is the plain distance
in L*a*b* (CIE76). Colour blindness uses the matrices of Machado, Oliveira and Fernandes (2009) at full strength.
"""
import math
import sys
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WHITE = (0.95047, 1.0, 1.08883)
TO_XYZ = ((0.4124564, 0.3575761, 0.1804375), (0.2126729, 0.7151522, 0.0721750), (0.0193339, 0.1191920, 0.9503041))
TO_RGB = ((3.2404542, -1.5371385, -0.4985314), (-0.9692660, 1.8760108, 0.0415560), (0.0556434, -0.2040259, 1.0572252))
BLIND = {"protan": ((0.152286, 1.052583, -0.204868), (0.114503, 0.786281, 0.099216), (-0.003882, -0.048116, 1.051998)),
         "deutan": ((0.367322, 0.860646, -0.227968), (0.280085, 0.672501, 0.047413), (-0.011820, 0.042940, 0.968881))}
APART = 20      # smallest difference between two unordered classes, also after the simulation
UNEVEN = 1.6    # largest step in lightness of a ramp, compared with the mean step


def times(m, v):
    return [sum(a * b for a, b in zip(row, v)) for row in m]


def linear(rgb):
    return [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in (x / 255 for x in rgb)]


def lab_of_linear(lin):
    f = [t ** (1 / 3) if t > 216 / 24389 else (24389 / 27 * t + 16) / 116
         for t in (a / b for a, b in zip(times(TO_XYZ, lin), WHITE))]
    return 116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2])


def lab(rgb, kind=None):
    lin = linear(rgb)
    return lab_of_linear([min(1, max(0, c)) for c in times(BLIND[kind], lin)] if kind else lin)


def rgb_of_lch(L, C, h):
    fy = (L + 16) / 116
    fx, fz = fy + C * math.cos(math.radians(h)) / 500, fy - C * math.sin(math.radians(h)) / 200
    xyz = [w * (t ** 3 if t ** 3 > 216 / 24389 else (116 * t - 16) * 27 / 24389) for w, t in zip(WHITE, (fx, fy, fz))]
    lin = times(TO_RGB, xyz)
    out = [12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055 for c in (min(1, max(0, c)) for c in lin)]
    return [round(255 * c) for c in out], all(-0.002 <= c <= 1.002 for c in lin)


def read(path):
    promises, colours = [], {}
    for t in path.read_text(encoding="utf-8").splitlines():
        if t.startswith("#"):
            for part in t[1:].split(";"):
                kind, _, rest = part.partition(":")
                promises.append((kind.strip(), [float(x) for x in rest.replace("from", "").split()]))
        elif t.strip():
            v, *rgb = t.split()
            if v != "nv":                                  # the colour of cells without data
                colours[float(v)] = [int(x) for x in rgb[:3]]
    return promises, colours


def check(path):
    promises, colours = read(path)
    L = {v: lab(c)[0] for v, c in colours.items()}
    print(f"{path.relative_to(ROOT).as_posix()}: lightness " + ", ".join(f"{v:g}={x:.0f}" for v, x in L.items()))
    bad = []
    for kind, values in promises:
        if kind == "ramp":
            ls = [x for v, x in L.items() if v >= values[0]]
            steps = [b - a for a, b in zip(ls, ls[1:])]
            if min(steps) <= 0:
                bad.append("lightness does not rise everywhere")
            elif max(steps) > UNEVEN * sum(steps) / len(steps):
                bad.append(f"steps in lightness are uneven: {', '.join(f'{s:.0f}' for s in steps)}")
        elif kind == "order":
            ls = [L[v] for v in values]
            if any(b - a < 5 for a, b in zip(ls, ls[1:])):
                bad.append("lightness does not follow the order: " + ", ".join(f"{x:.0f}" for x in ls))
        elif kind == "apart":
            for eye in (None, *BLIND):
                d, a, b = min((math.dist(lab(colours[a], eye), lab(colours[b], eye)), a, b)
                              for a, b in combinations(values, 2))
                print(f"   smallest difference, {eye or 'full colour vision'}: {d:.0f} (classes {a:g} and {b:g})")
                if d < APART:
                    bad.append(f"classes {a:g} and {b:g} are too close for {eye or 'full colour vision'}")
        else:
            bad.append(f"unknown promise: {kind}")
    if not promises:
        print("   no promise in the first line: not checked")
    for b in bad:
        print("   PROBLEM:", b)
    return not bad


def ramp(values, stops):
    """Colours for the values, spaced evenly along the path through the given L,C,h points."""
    n = len(values)
    for i, v in enumerate(values):
        t = i / (n - 1) * (len(stops) - 1)
        k = min(int(t), len(stops) - 2)
        p = [a + (t - k) * (b - a) for a, b in zip(stops[k], stops[k + 1])]
        rgb, inside = rgb_of_lch(*p)
        print(f"{v:g} {rgb[0]} {rgb[1]} {rgb[2]}" + ("" if inside else "     (outside sRGB, clipped)"))


if __name__ == "__main__":
    if sys.argv[1:2] == ["ramp"] and len(sys.argv) >= 5:
        ramp([float(x) for x in sys.argv[2].split(",")], [[float(x) for x in a.split(",")] for a in sys.argv[3:]])
    elif len(sys.argv) == 1:
        files = sorted(f for f in (ROOT / "sample-data").glob("ch*/*.txt") if not f.name.startswith("OFL"))
        sys.exit(0 if all([check(f) for f in files]) else 1)
    else:
        sys.exit(__doc__)
