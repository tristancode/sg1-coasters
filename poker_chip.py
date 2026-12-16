#!/usr/bin/env python3
"""
Stargate coaster, poker chip style: a smaller, flat-faced gate chip with the same see-through resin centre.

Looks like a clay poker chip: one flat face, a recessed inlay window in the middle, edge spots that
wrap over the rim and down the side. The gate is in the details: the 9 edge spots are the chevrons
(each with a chevron V and lens standing flush in it), the 39 show glyphs stand flush in a recessed
track round the window, and two short stripe inserts sit between each pair of spots.

The resin is the same as v4, with the same heights, so the same pours work:
  tinted layer 0.3 to 2.6 mm with the wavelets ripples on top, locked into a groove 0.8 to 2.0 mm up the wall;
  clear poured flat to 4.6 mm. The chip face is at 5.6 mm, so the clear sits 1.0 mm down, like a chip's inlay.
The method is v4's: the painted chip goes upside down on a silicone mould whose boss carries the ripples
and whose flat rim seals on the inner lip; tinted is poured into the open back; turn over and pour clear.

Size: 100 mm across (the standard 4 inch coaster), window 70 mm. The face is flat, so a mug wider than
the window just stands on the rim; a smaller one stands on the clear.

Outputs (all regenerated from this file):
  poker_chip.stl, poker_chip_plate_4.3mf, poker_chip_single.3mf   the printed chip
  mould_master_chip.stl, mould_master_chip.3mf                    mould master + pouring box (wavelets ripples)
  volumes_chip.txt                                                 resin, silicone and filament
  _parts/chip_*.stl                                                paint areas, for render_chip.js (not printed)
Run:  python3 poker_chip.py      (needs numpy, shapely, scipy, manifold3d==3.2.1)
      python3 render_chip.py     top view, drawing and mould section
      node render_chip.js        3/4 views (needs three and playwright)
"""
import math, os, sys
import numpy as np
from shapely.geometry import Polygon
from shapely.ops import unary_union
from shapely import affinity
from manifold3d import Manifold, OpType

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
import sg1_coaster as g                       # shared helpers, glyph outlines
from sg1_coaster import (SEG, to_cs, prism, revolve, polar_xy, local_poly, sector, mesh_arrays,
                         SHOW_GLYPHS, BED, PLATE_GAP)

VERSION = "poker chip v1"

# ============================ PARAMETERS (mm) ============================
R_OUT     = 50.0     # 100 mm across
R_POOL    = 35.0     # window: 70 mm
R_LIP     = 36.4     # inner lip (the inlay frame), flat at Z_FACE; the mould seals on it
R_TRACK   = 43.6     # glyph track R_LIP..R_TRACK, recessed; glyphs stand flush in it
R_RING    = 44.6     # flat ring R_TRACK..R_RING between the glyphs and the edge band
Z_FACE    = 5.6      # the chip face (lip, ring, edge band, glyph and chevron tops)
Z_TRACK   = 5.0      # glyph track floor (0.6 mm recess)
EDGE_TOP  = 0.8      # rounded-over top edge, as a chamfer this size
EDGE_BOT  = 0.4      # small chamfer at the bed (no elephant's foot)

# Resin: identical to v4 (sg1_coaster.py), so the same pours and cure times apply
Z_DISC_B, Z_RIP, Z_CLEAR = g.Z_DISC_B, g.Z_RIP, g.Z_CLEAR
KEY_Z0, KEY_Z1, KEY_D = g.KEY_Z0, g.KEY_Z1, g.KEY_D
Z_LIP     = Z_FACE   # the lip is the face here
LIP_CH    = 0.5      # chamfer from the lip down into the window

# Glyphs: v4's show glyphs scaled to the smaller track, strokes thickened back to v4's 0.64 mm
GLYPH_SCALE = 0.85
GLYPH_GROW  = 0.045  # outward offset after scaling: 0.85 x 0.64 + 2 x 0.045 = 0.63 mm strokes
N_GLYPH   = 39

# Edge spots (the chevrons): 9 at 40 deg, the first at 12 o'clock
N_SPOT    = 9
SPOT_R0   = 45.2     # inner end of the spot on the face
SPOT_W    = 10.0     # spot width (mm, across)
SPOT_D    = 0.5      # recess depth on the face and down the side
CHEV_TIP, CHEV_OUT = 45.5, 49.6            # chevron V: tip radius, outer end
CHEV_HW   = 3.9                             # V half-width at the outer end
CHEV_NOTCH = (2.5, 47.0)                    # notch half-width at the outer end, notch tip radius
LENS      = (49.3, 1.9, 47.3)               # lens outer radius, half-width, tip radius
Z_LENS    = Z_FACE - 0.25                   # lens stands just below the frame, so it masks off
# Stripe inserts between the spots (poker chip edge stripes): narrow, recessed, wrapping over the edge too
N_STRIPE, STRIPE_W, STRIPE_R0 = 2, 1.8, 46.2
STRIPE_D  = SPOT_D

# Mould (same scheme as v4): boss with the ripples, flat pad to R_LIP + 0.3 for the lip, relief beyond
BOSS_FIT  = g.BOSS_FIT
RELIEF    = 1.0      # the face is flat, so 1 mm is enough to keep it off the glyphs and spots
SIL_MIN   = g.SIL_MIN
BOX_R     = R_OUT + 3.0
BOX_WALL  = g.BOX_WALL
BASE_T    = g.BASE_T
# Multi-cavity mould: 2 x 2 cavities on one master (the most that fit the 256 mm bed). Cast two moulds
# from it (or print it twice) and 8 chips cast at once.
GANG_N    = 2        # cavities per side
GANG_GAP  = 2.0      # silicone between neighbouring chips (edge to edge)
GANG_EDGE = 3.0      # silicone round the outside of the outer chips
# ========================================================================


def outer_profile():
    """(r, z) outline of the chip body (before glyphs, spots and stripes), open in the middle."""
    return [(R_POOL, 0.0), (R_OUT - EDGE_BOT, 0.0), (R_OUT, EDGE_BOT), (R_OUT, Z_FACE - EDGE_TOP),
            (R_OUT - EDGE_TOP, Z_FACE), (R_RING, Z_FACE), (R_TRACK, Z_FACE), (R_TRACK, Z_TRACK),
            (R_LIP, Z_TRACK), (R_LIP, Z_FACE), (R_POOL + LIP_CH, Z_FACE), (R_POOL, Z_FACE - LIP_CH),
            (R_POOL, KEY_Z1 + KEY_D), (R_POOL + KEY_D, KEY_Z1), (R_POOL + KEY_D, KEY_Z0), (R_POOL, KEY_Z0)]

def spot_angles():
    return [math.pi / 2 - k * 2 * math.pi / N_SPOT for k in range(N_SPOT)]

def glyph_angles():
    step = 2 * math.pi / N_GLYPH
    return [math.pi / 2 - i * step for i in range(N_GLYPH)]

def glyph_shape(i, ang):
    r_mid = (R_LIP + R_TRACK) / 2
    gl = affinity.scale(SHOW_GLYPHS[i], GLYPH_SCALE, GLYPH_SCALE, origin=(0, 0)).buffer(GLYPH_GROW, join_style=2)
    c, s = math.cos(ang), math.sin(ang)
    return affinity.affine_transform(gl, [s, c, -c, s, r_mid * c, r_mid * s])

def spot_shape(ang):
    """Spot outline on the face: SPOT_W wide, from SPOT_R0 (rounded end) out past the edge."""
    hw = SPOT_W / 2; rc = SPOT_R0 + hw * 0.4          # the rounded end is a half ellipse, hw*0.4 deep
    t = np.linspace(math.pi / 2, 3 * math.pi / 2, 24)
    end = [(rc + hw * 0.4 * math.cos(u), hw * math.sin(u)) for u in t]
    return local_poly([(R_OUT + 2, -hw)] + end[::-1] + [(R_OUT + 2, hw)], ang).buffer(0)

def chevron_parts(ang):
    frame = local_poly([(CHEV_OUT, -CHEV_HW), (CHEV_OUT, CHEV_HW), (CHEV_TIP, 0)], ang)
    nw, nt = CHEV_NOTCH
    frame = frame.difference(local_poly([(CHEV_OUT + 1, -nw), (CHEV_OUT + 1, nw), (nt, 0)], ang))
    lo, lw, lt = LENS
    lens = local_poly([(lo, -lw), (lo, lw), (lt, 0)], ang)
    return frame, lens

def stripe_shapes():
    out = []
    step = 2 * math.pi / N_SPOT
    for a in spot_angles():
        for j in range(N_STRIPE):
            b = a - step * (j + 1) / (N_STRIPE + 1)
            hw = STRIPE_W / 2
            out.append(local_poly([(STRIPE_R0, -hw), (R_OUT + 2, -hw), (R_OUT + 2, hw), (STRIPE_R0, hw)], b))
    return out

def edge_envelope():
    """Everything inside the chip's outside surface (bevels included), as a full solid."""
    return revolve([(0, -1), (R_OUT - EDGE_BOT - 1, -1), (R_OUT, EDGE_BOT), (R_OUT, Z_FACE - EDGE_TOP),
                    (R_OUT - EDGE_TOP, Z_FACE), (R_OUT - EDGE_TOP, Z_FACE + 1), (0, Z_FACE + 1)])

def _inset(d, top=Z_FACE + 0.5, bottom=-2):
    """Solid inside the chip's outside surface pushed in by d (the floor of the side recesses)."""
    return revolve([(0, bottom), (R_OUT - EDGE_BOT - d - 1, bottom), (R_OUT - d, EDGE_BOT), (R_OUT - d, Z_FACE - EDGE_TOP),
                    (R_OUT - EDGE_TOP - d * 0.6, top), (0, top)])

def spot_cut(shp):
    """Recess of one spot or stripe: SPOT_D down on the face, SPOT_D in on the side, following the chamfers."""
    face = prism(shp, Z_FACE - SPOT_D, Z_FACE + 1)
    side = prism(shp, -2, Z_FACE + 1) - _inset(SPOT_D)
    return face + side

def parts():
    """Body and the paint areas, as separate solids (all printed as one piece)."""
    body = revolve(outer_profile())
    glyphs = [prism(glyph_shape(i, a), Z_TRACK - 0.05, Z_FACE) for i, a in enumerate(glyph_angles())]
    cuts = [spot_cut(spot_shape(a)) for a in spot_angles()] + [spot_cut(s) for s in stripe_shapes()]
    body = Manifold.batch_boolean([body] + glyphs, OpType.Add)
    body = Manifold.batch_boolean([body] + cuts, OpType.Subtract)
    env = edge_envelope()
    frames, lenses = [], []
    for a in spot_angles():
        f, l = chevron_parts(a)
        frames.append(prism(f, Z_FACE - SPOT_D - 0.05, Z_FACE) ^ env)
        lenses.append(prism(l, Z_FACE - SPOT_D - 0.05, Z_LENS) ^ env)
    frames = Manifold.batch_boolean(frames, OpType.Add)
    lenses = Manifold.batch_boolean(lenses, OpType.Add) - frames
    return body, frames, lenses

def build():
    body, frames, lenses = parts()
    return Manifold.batch_boolean([body, frames, lenses], OpType.Add)

def paint_parts():
    """Thin skins over each paint area (for the 3/4 render only)."""
    env = edge_envelope()
    near = _inset(SPOT_D - 0.03, top=Z_FACE - SPOT_D + 0.03, bottom=0)   # within 0.03 of the recess floors
    skin = lambda shapes: Manifold.batch_boolean([spot_cut(s) for s in shapes], OpType.Add) ^ near
    spot_skin = skin([spot_shape(a) for a in spot_angles()])
    stripes = skin(stripe_shapes())
    track = revolve([(R_LIP, Z_TRACK), (R_TRACK, Z_TRACK), (R_TRACK, Z_TRACK + 0.03), (R_LIP, Z_TRACK + 0.03)])
    glyph_tops = Manifold.batch_boolean([prism(glyph_shape(i, a), Z_FACE - 0.01, Z_FACE + 0.02)
                                         for i, a in enumerate(glyph_angles())], OpType.Add)
    frames = Manifold.batch_boolean([prism(chevron_parts(a)[0], Z_FACE - SPOT_D - 0.05, Z_FACE + 0.03) ^ env
                                     for a in spot_angles()], OpType.Add)
    lenses = Manifold.batch_boolean([prism(chevron_parts(a)[1], Z_LENS - 0.01, Z_LENS + 0.03) ^ env
                                     for a in spot_angles()], OpType.Add) - frames
    # cork ring under the chip (render only): clear of the window, inside the edge chamfer
    cork = revolve([(R_POOL + 1, -2.0), (R_OUT - 1, -2.0), (R_OUT - 1, 0), (R_POOL + 1, 0)])
    return {"spots": spot_skin, "stripes": stripes, "track": track, "glyphs": glyph_tops,
            "frames": frames, "lenses": lenses, "cork": cork}

# ---------------------------------------------------------------- mould and resin (v4 scheme, wavelets)
def wavelets_top():
    import ripple_variants as rv
    rv.c = sys.modules[__name__]           # the variants read the window size and heights from here
    rv._TOPS.clear()
    return rv.top_of("wavelets"), rv

def gang_layout():
    pitch = 2 * R_OUT + GANG_GAP
    off = (GANG_N - 1) * pitch / 2
    centres = [(i * pitch - off, j * pitch - off) for j in range(GANG_N) for i in range(GANG_N)]
    return pitch, centres

def build_gang_master(single, H):
    """GANG_N x GANG_N cavities from the single master: each cavity is the single master inside the
    chip's footprint; between and round them the face is at the relief level; the box follows the
    rounded outline of the chips (hull of circles R_OUT + GANG_EDGE), wall BOX_WALL thick."""
    from manifold3d import CrossSection
    pitch, centres = gang_layout()
    rc = pitch / 2                                          # cavities meet half-way between chips
    floor_z = H - SIL_MIN                                   # relief level of the master
    cyl = lambda r, z0, z1: CrossSection.circle(r, SEG).extrude(z1 - z0).translate([0, 0, z0])
    hull = lambda r: CrossSection.batch_hull([CrossSection.circle(r, SEG).translate([x, y]) for x, y in centres])
    r_in = R_OUT + GANG_EDGE
    slab = hull(r_in).extrude(floor_z)
    slab = Manifold.batch_boolean([slab] + [cyl(rc - 0.05, -1, floor_z + 1).translate([x, y, 0]) for x, y in centres],
                                  OpType.Subtract)
    cell = single ^ cyl(rc, -1, H + 1)                      # one cavity, no box wall
    cells = [cell.translate([x, y, 0]) for x, y in centres]
    wall = (hull(r_in + BOX_WALL) - hull(r_in)).extrude(H)
    m = Manifold.batch_boolean([slab, wall] + cells, OpType.Add)
    inner = hull(r_in).extrude(H)
    sil_ml = (inner - m).volume() / 1000.0
    return m, sil_ml

def main():
    from bambu3mf import write_bambu_project
    out = _HERE
    m = build()
    assert m.status().name == "NoError", m.status()
    assert m.genus() == 1, m.genus()      # one hole: the window
    V, F = mesh_arrays(m)
    g.write_stl(os.path.join(out, "poker_chip.stl"), V, F)
    vol = m.volume() / 1000.0
    lo, hi = np.array(m.bounding_box()[:3]), np.array(m.bounding_box()[3:])
    V0 = V - V.min(0); size = V0.max(0)[0]
    x0 = (BED - (2 * size + PLATE_GAP)) / 2; pitch = size + PLATE_GAP
    objs = [(f"Chip {k + 1}", V0, F, (x0 + (k % 2) * pitch, x0 + (k // 2) * pitch)) for k in range(4)]
    write_bambu_project(os.path.join(out, "poker_chip_plate_4.3mf"), [("4 chips", objs)], title="Stargate poker chip coaster x4")
    cc = (BED - size) / 2
    write_bambu_project(os.path.join(out, "poker_chip_single.3mf"), [("1 chip", [("Chip", V0, F, (cc, cc))])],
                        title="Stargate poker chip coaster")
    os.makedirs(os.path.join(out, "_parts"), exist_ok=True)
    for name, p in paint_parts().items():
        assert p.status().name == "NoError", (name, p.status())
        g.write_stl(os.path.join(out, "_parts", f"chip_{name}.stl"), *mesh_arrays(p))
    # mould master with the wavelets ripples, sized for the 70 mm window
    top, rv = wavelets_top()
    mm, H = rv.build_master(top)
    assert mm.status().name == "NoError", mm.status()
    MV, MF = mesh_arrays(mm)
    g.write_stl(os.path.join(out, "mould_master_chip.stl"), MV, MF)
    MV0 = MV - MV.min(0); ms = MV0.max(0)[0]; mc = (BED - ms) / 2
    write_bambu_project(os.path.join(out, "mould_master_chip.3mf"),
                        [("Mould master (chip)", [("Mould master chip", MV0, MF, (mc, mc))])],
                        title="Stargate poker chip mould master, wavelets")
    # 4-cavity master
    gm, gang_sil = build_gang_master(mm, H)
    assert gm.status().name == "NoError", gm.status()
    GV, GF = mesh_arrays(gm)
    g.write_stl(os.path.join(out, "mould_master_chip_4up.stl"), GV, GF)
    GV0 = GV - GV.min(0); gs = GV0.max(0)[:2]
    assert gs.max() <= BED - 10, f"4-up master {gs} mm does not fit the {BED} mm bed"
    gx = (BED - gs[0]) / 2
    write_bambu_project(os.path.join(out, "mould_master_chip_4up.3mf"),
                        [("Mould master 4-up", [("Mould master chip 4-up", GV0, GF, (gx, gx))])],
                        title="Stargate poker chip mould master, 4 cavities")
    z, tinted, clear = rv.volumes(top)
    # silicone = box volume up to the rim minus the master inside it
    box_in = math.pi * BOX_R ** 2 * H
    master_in = (mm ^ revolve([(0, -1), (BOX_R, -1), (BOX_R, H + 1), (0, H + 1)])).volume()
    sil = (box_in - master_in) / 1000.0
    lines = [
        f"Stargate coaster, {VERSION}",
        f"Size: {hi[0]-lo[0]:.1f} x {hi[1]-lo[1]:.1f} x {hi[2]-lo[2]:.1f} mm, {len(F)} triangles",
        f"Solid volume: {vol:.1f} cm3 (100% infill: {vol*1.27:.0f} g PETG, {vol*1.24:.0f} g PLA)",
        f"Window: {2*R_POOL:.0f} mm, see-through; face {Z_FACE} mm, clear top {Z_CLEAR} mm ({Z_FACE - Z_CLEAR:.1f} mm down)",
        f"Ripples: wavelets, {z.min():.2f} to {z.max():.2f} mm (mean {z.mean():.2f}); clear over the highest crest {Z_CLEAR - z.max():.2f} mm",
        f"Ripple top at the wall: {rv._wall_min(top):.2f} mm or more (groove top is {KEY_Z1 + KEY_D:.1f} mm)",
        f"Tinted layer, cast in the chip upside down: {tinted:.1f} ml each, {8*tinted:.0f} ml for 8",
        f"Clear to {Z_CLEAR} mm: {clear:.1f} ml each, {8*clear:.0f} ml for 8",
        f"Resin per coaster: {tinted + clear:.1f} ml (mix about 10% extra)",
        f"Mould master + box: {ms:.0f} mm across, {H:.1f} mm tall, {mm.volume()/1000:.0f} cm3 solid ({mm.volume()/1000*1.24:.0f} g PLA at 100%)",
        f"Silicone per mould: {sil:.0f} ml (fill the box to its rim)",
        f"4-cavity master: {gs[0]:.0f} x {gs[1]:.0f} x {H:.1f} mm (bed {BED:.0f}), {gm.volume()/1000:.0f} cm3 solid "
        f"({gm.volume()/1000*1.24:.0f} g PLA at 100%), {len(GF)} triangles",
        f"Silicone per 4-cavity mould: {gang_sil:.0f} ml; two moulds (8 chips at once): {2*gang_sil:.0f} ml",
        f"Resin for 8 at once: tinted {8*tinted:.0f} ml, then clear {8*clear:.0f} ml",
    ]
    open(os.path.join(out, "volumes_chip.txt"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))

if __name__ == "__main__":
    main()
