#!/usr/bin/env python3
"""
Convert the show glyph images in glyphs_show/ (01.png ... 39.png) into outlines for the model.

Source: "Stargate SG·1 symbol 01..39.svg" by SGC.Alex on Wikimedia Commons, licence CC BY-SA 3.0
(https://creativecommons.org/licenses/by-sa/3.0/), drawn from close-ups of the gate, one file per
position on the inner ring. The PNGs are Commons' 960 px renders of those SVGs. This derived
outline file (glyphs_show.json) is shared under the same licence.

All images share one canvas (960 x 832 px), so relative glyph sizes are kept: the canvas centre
becomes the glyph centre and SCALE mm per px sets the size. Image up = towards the outside of the ring.
Run: python3 glyph_import.py   -> glyphs_show.json
"""
import json, os
import numpy as np
from PIL import Image
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from shapely.geometry import Polygon, mapping
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
SCALE = 0.0076          # mm per pixel: the widest glyph is about 6.4 mm, strokes about 0.6 mm
GROW = 0.04             # mm added all round so the finest strokes are at least about 0.45 mm
CX, CY = 480.0, 416.0   # canvas centre

def outline(fn):
    a = np.asarray(Image.open(fn).convert("LA"))[..., 1].astype(float) / 255.0
    a = np.pad(a, 2)
    cs = plt.contour(a, levels=[0.5]); plt.close("all")
    geom = Polygon()
    for path in cs.get_paths():
        for ring in path.to_polygons():
            if len(ring) < 4: continue
            p = Polygon([((x - 2 - CX) * SCALE, -(y - 2 - CY) * SCALE) for x, y in ring])
            if p.is_valid and p.area > 1e-4: geom = geom.symmetric_difference(p)
    return geom.buffer(0).buffer(GROW, quad_segs=4).simplify(0.008)

if __name__ == "__main__":
    out = []
    for i in range(1, 40):
        g = outline(os.path.join(HERE, "glyphs_show", f"{i:02d}.png"))
        out.append(mapping(g))
        b = g.bounds
        print(f"{i:02d}: {b[2]-b[0]:.2f} x {b[3]-b[1]:.2f} mm, area {g.area:.2f} mm2")
    json.dump(out, open(os.path.join(HERE, "glyphs_show.json"), "w"))
    print("glyphs_show.json written")
