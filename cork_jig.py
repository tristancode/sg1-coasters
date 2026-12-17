#!/usr/bin/env python3
"""
Printed cutting jig for the cork rings: a ring the same size as the cork ring (114 mm outside, 88 mm inside).

Lay it on the cork, hold it down, and run a craft knife round the outside wall and then the inside wall.
The walls are 7 mm tall so the blade stays upright, and the edges that touch the cork are sharp.
The jig is made 0.2 mm smaller outside and 0.2 mm bigger inside, because a craft-knife blade cuts
about 0.2 mm out from the wall it runs along (half its thickness), so the cork comes out at 114 / 88 mm.

Outputs (regenerated from this file, never edited by hand):
  cork_jig.stl        the jig
  cork_jig.3mf        Bambu Studio project, jig centred on the plate
  previews/_mesh/cork_*.stl  cork sheet and cut ring for render_cork_jig.js (git-ignored)
Run:  python3 cork_jig.py         (needs numpy, manifold3d)
      node render_cork_jig.js     previews/cork_jig*.png
"""
import os, struct, sys
import numpy as np
from manifold3d import Manifold, CrossSection

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
R_OUT, R_POOL = 58.0, 41.5               # sg1_coaster.py: coaster outside radius, pool radius

# ============================ PARAMETERS (mm) ============================
CORK_D    = 2 * R_OUT - 2.0          # 114: 1 mm in from the coaster edge so the cork doesn't show
CORK_DI   = 2 * (R_POOL + 2.5)       # 88: 2.5 mm clear of the pool wall (same as cork_template.py)
KNIFE     = 0.2                        # blade cuts this far out from the wall it runs along
H         = 7.0                        # wall height: enough to keep the blade upright, lower saves filament
TOP_CH    = 1.0                        # chamfer on the top edges (comfort only)
FOOT_CH   = 0.3                        # chamfer at the bed edges, cancels elephant's foot so the cutting edge stays true
SEG       = 360
BED       = 256.0
SHEET     = (210.0, 297.0, 2.0)        # A4 cork sheet, for the preview only

R_O = CORK_D / 2 - KNIFE               # 56.8
R_I = CORK_DI / 2 + KNIFE              # 44.2


def build():
    """Revolve the ring section: flat bottom on the bed, small foot chamfers, 1 mm top chamfers."""
    sec = [(R_I + FOOT_CH, 0.0), (R_O - FOOT_CH, 0.0), (R_O, FOOT_CH), (R_O, H - TOP_CH), (R_O - TOP_CH, H),
           (R_I + TOP_CH, H), (R_I, H - TOP_CH), (R_I, FOOT_CH)]
    m = Manifold.revolve(CrossSection([sec]), SEG)
    # two finger dips on top, opposite each other, so it is easy to press down and turn the sheet
    for ang in (0, 180):
        dip = Manifold.sphere(9.0, 64).scale([1.0, 1.0, 0.25]).translate([(R_O + R_I) / 2, 0, H + 0.8]).rotate([0, 0, ang])
        m = m - dip
    return m


def mesh_arrays(m):
    me = m.to_mesh()
    return np.asarray(me.vert_properties)[:, :3].astype(float), np.asarray(me.tri_verts).astype(int)


def write_stl(fn, V, F, name):
    t = V[F]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
    with open(fn, "wb") as f:
        f.write(name.encode()[:80].ljust(80, b"\0")); f.write(struct.pack("<I", len(F)))
        for nn, tt in zip(n, t):
            f.write(struct.pack("<12fH", *nn, *tt.ravel(), 0))


def preview_meshes():
    """An A4 cork sheet: the top ring already cut and lifted out (lying beside the sheet), the jig on the bottom one."""
    sx, sy, st = SHEET
    sheet = Manifold.cube([sx, sy, st]).translate([0, 0, 0])
    ring = lambda ro, ri: (Manifold.cylinder(st, ro, ro, SEG) - Manifold.cylinder(st * 3, ri, ri, SEG).translate([0, 0, -st]))
    cut = ring(CORK_D / 2, CORK_DI / 2)
    kerf = ring(CORK_D / 2 + 0.25, CORK_D / 2) + ring(CORK_DI / 2, CORK_DI / 2 - 0.25)
    sheet = sheet - cut.translate([sx / 2, sy - 75, 0]) - kerf.translate([sx / 2, 75, 0]).translate([0, 0, 0.6])
    loose = cut.translate([sx + 75, sy - 75, 0])
    return sheet, loose, (sx / 2, 75)


def main():
    m = build()
    assert m.status().name == "NoError", m.status()
    V, F = mesh_arrays(m)
    write_stl(os.path.join(_HERE, "cork_jig.stl"), V, F, "sg1_coaster cork jig")
    from bambu3mf import write_bambu_project
    V0 = V - V.min(0); size = V0.max(0)
    write_bambu_project(os.path.join(_HERE, "cork_jig.3mf"),
                        [("Cork jig", [("Cork ring jig", V0, F, ((BED - size[0]) / 2, (BED - size[1]) / 2))])],
                        title="Stargate coaster cork jig")
    sheet, loose, (jx, jy) = preview_meshes()
    md = os.path.join(_HERE, "previews", "_mesh"); os.makedirs(md, exist_ok=True)
    write_stl(os.path.join(md, "cork_sheet.stl"), *mesh_arrays(sheet), "cork sheet")
    write_stl(os.path.join(md, "cork_ring.stl"), *mesh_arrays(loose), "cork ring")
    write_stl(os.path.join(md, "cork_jig_placed.stl"), *mesh_arrays(m.translate([jx, jy, SHEET[2]])), "jig")
    vol = m.volume() / 1000
    print(f"cork_jig.stl: {2 * R_O:.1f} mm outside, {2 * R_I:.1f} mm inside, {H:.0f} mm tall; "
          f"cuts cork at {CORK_D:.0f} / {CORK_DI:.0f} mm; solid volume {vol:.1f} cm3 "
          f"(about {vol * 1.24 * 0.65:.0f} g PLA at 4 walls, 15% infill)")


if __name__ == "__main__":
    main()
