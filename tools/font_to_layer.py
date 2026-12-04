"""Turn fonts into a map layer: one polygon for each letter, so that GDAL can write text on a map.

  python tools/font_to_layer.py out.gpkg name=path/to/font.woff [name=path ...]

Layer `letter`, with the columns
  font     the name given on the command line
  code     the Unicode number of the character: unicode('A') is 65
  advance  how far the next letter starts to the right
  geom     the outline. The base line is y = 0, and the letter size is 1, so that a size of 2 degrees is a factor of 2

Needs fontTools. Use fonts whose licence allows it, and ship their licence text along.
"""
import sys

from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib import TTFont
from osgeo import ogr

CHARS = [*range(32, 127), *map(ord, "°±²³·×àáâäçèéêëìíîïñòóôöùúûüÀÁÂÄÇÈÉÊËÌÍÎÏÑÒÓÔÖÙÚÛÜ")]
STEPS = 6       # straight pieces for each curve


def rings(commands):
    """Closed rings of points from the drawing commands of a glyph; curves become short straight pieces."""
    out, ring = [], []
    for op, args in commands:
        if op == "moveTo":
            ring = [args[0]]
        elif op == "lineTo":
            ring.append(args[0])
        elif op == "curveTo":
            a, (b, c, d) = ring[-1], args
            for i in range(1, STEPS + 1):
                t, u = i / STEPS, 1 - i / STEPS
                ring.append(tuple(u**3 * p + 3 * u * u * t * q + 3 * u * t * t * r + t**3 * s for p, q, r, s in zip(a, b, c, d)))
        elif op == "qCurveTo":
            points = list(args)
            if points[-1] is None:          # a ring made of curves only
                points = points[:-1]
                start = tuple((p + q) / 2 for p, q in zip(points[-1], points[0]))
                ring, points = [start], points + [start]
            a = ring[-1]
            for i, b in enumerate(points[:-1]):
                c = points[-1] if i == len(points) - 2 else tuple((p + q) / 2 for p, q in zip(b, points[i + 1]))
                for k in range(1, STEPS + 1):
                    t, u = k / STEPS, 1 - k / STEPS
                    ring.append(tuple(u * u * p + 2 * u * t * q + t * t * r for p, q, r in zip(a, b, c)))
                a = c
        elif op in ("closePath", "endPath") and len(ring) > 2:
            out.append(ring)
            ring = []
    return out


def polygon(ring_list, size):
    """Rings inside rings are holes."""
    g = None
    for r in ring_list:
        lr = ogr.Geometry(ogr.wkbLinearRing)
        for x, y in [*r, r[0]]:
            lr.AddPoint_2D(round(x / size, 5), round(y / size, 5))
        p = ogr.Geometry(ogr.wkbPolygon)
        p.AddGeometry(lr)
        p = p.MakeValid()
        g = p if g is None else g.SymDifference(p)
    return ogr.ForceToMultiPolygon(g) if g is not None else None


def main(dest, fonts):
    ogr.UseExceptions()
    ds = ogr.GetDriverByName("GPKG").CreateDataSource(dest)
    layer = ds.CreateLayer("letter", None, ogr.wkbMultiPolygon, ["SPATIAL_INDEX=NO"])
    for name, kind in (("font", ogr.OFTString), ("code", ogr.OFTInteger), ("advance", ogr.OFTReal)):
        layer.CreateField(ogr.FieldDefn(name, kind))
    layer.StartTransaction()
    for arg in fonts:
        name, _, path = arg.partition("=")
        font = TTFont(path)
        glyphs, cmap, size, n = font.getGlyphSet(), font.getBestCmap(), font["head"].unitsPerEm, 0
        for code in CHARS:
            if code not in cmap:
                continue
            pen = DecomposingRecordingPen(glyphs)
            glyphs[cmap[code]].draw(pen)
            f = ogr.Feature(layer.GetLayerDefn())
            f["font"], f["code"], f["advance"] = name, code, round(glyphs[cmap[code]].width / size, 5)
            g = polygon(rings(pen.value), size)
            if g is not None:
                f.SetGeometry(g)
            layer.CreateFeature(f)
            n += 1
        print(f"{name}: {n} letters from {path}")
    layer.CommitTransaction()


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2:])
