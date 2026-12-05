#!/usr/bin/env python3
"""
Stargate coaster: a 3D-printed gate ring tray with a recessed event-horizon pool for epoxy.

Modelled on the layout of the QMx Stargate Coaster Set (2009): a mini gate 116 mm across,
raised gate ring with 9 chevrons and 39 glyphs, and a semi-transparent rippled blue centre that
the mug stands on. The geometry, glyphs and chevrons here are drawn for this project.

The tray prints flat with no supports. The pool floor carries printed concentric ripples; under
tinted epoxy they read as a rippling event horizon.

Outputs (all regenerated from this file, never edited by hand):
  sg1_coaster.stl            one tray
  sg1_coaster_plate_4.3mf    Bambu Studio project, 4 trays on one 256 mm plate
  sg1_coaster_single.3mf     Bambu Studio project, 1 tray (for the test print)
  volumes.txt                epoxy volumes and filament estimate
Run:  python3 sg1_coaster.py        (needs numpy, shapely, manifold3d)
      python3 render.py             previews, drawings and glyph sheet
"""
import math, os, struct, sys
import numpy as np
from shapely.geometry import LineString, Point, Polygon, MultiPolygon
from shapely.ops import unary_union
from shapely import affinity
from manifold3d import Manifold, CrossSection, FillRule, OpType

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json
from shapely.geometry import shape
_HERE = os.path.dirname(os.path.abspath(__file__))
# Show glyphs, outlines made by glyph_import.py from SGC.Alex's Commons drawings (CC BY-SA 3.0)
SHOW_GLYPHS = [shape(g) for g in json.load(open(os.path.join(_HERE, 'glyphs_show.json')))]
GLYPH_NAMES = [f'Glyph {i:02d}' + (' (point of origin)' if i == 1 else '') for i in range(1, 40)]

# ============================ PARAMETERS (mm) ============================
VERSION   = "v4"
SEG = 359          # segments around a full circle (odd count: 360 lined up with block ends and left zero-area slivers)

# Plan radii, from the centre outwards
R_OUT     = 58.0         # outside of the coaster at the bed (116 mm across, as the QMx set)
R_POOL    = 41.5         # event-horizon pool radius (83 mm opening for the mug)
R_LIP     = 43.0         # inner lip, R_POOL..R_LIP
R_TRACK   = 49.6         # glyph track, R_LIP..R_TRACK
R_GROOVE  = 50.2         # groove between the glyph track and the outer ring
R_BAND_A  = 51.4         # raised inner band of the outer ring
R_BAND_B  = 55.6         # channel R_BAND_A..R_BAND_B carries the segment blocks
R_TOP     = 56.6         # outer band R_BAND_B..R_TOP, then the outer bevel down to R_OUT
Z_BEVEL0  = 1.0          # the bevel meets the vertical outside edge at this height

# Heights (z = 0 is the bed / underside of the ring)
# v4: the tinted layer is cast inside the ring, so it fits exactly and bonds to it. The painted ring
# goes upside down onto a silicone mould: a boss with the ripples on its end pushes up into the opening
# and its rim seals against the inner lip. Tinted epoxy poured in from the (open) underside sets against
# the ripples, and its free surface levels flat to become the see-through underside. Turn the ring
# over: ripples on top. Clear epoxy poured over them sets flat for the mug.
Z_DISC_B  = 0.3          # flat underside of the tinted layer (its free surface while casting)
Z_RIP     = 2.6          # mean height of the rippled top of the tinted layer
RIPPLE_A  = 0.6          # ripple amplitude at the centre (shows as deeper/lighter blue rings)
RIPPLE_L  = 5.5          # ripple wavelength
RIPPLE_D  = 22.0         # ripple decay length (amplitude falls to 1/e here)
Z_CLEAR   = 4.6          # clear epoxy top (the surface the mug stands on)
Z_BLUE    = Z_RIP        # mean top of the tinted layer
KEY_Z0, KEY_Z1, KEY_D = 0.8, 1.4, 0.6    # groove in the inner wall that the tinted layer locks into
Z_LIP     = 6.0          # inner lip top
Z_TRACK   = 5.6          # glyph track surface
Z_GLYPH   = 6.2          # glyph and divider tops (0.6 mm relief)
Z_DIVIDER = 6.1
Z_GROOVE  = 5.0
Z_BAND    = 6.6          # bands of the outer ring
Z_CHANNEL = 6.2          # channel floor between the bands
Z_BLOCK   = 6.5          # segment blocks in the channel
Z_CHEV_H  = 7.2          # chevron housing top
Z_CHEV_V  = 7.8          # chevron V frame top
Z_LENS    = 7.4          # chevron lens top (sits 0.4 below the frame)

# Glyphs
N_GLYPH   = 39
GLYPH_BOX = 5.4          # glyph drawn in a GLYPH_BOX x GLYPH_BOX square (10 x 10 grid)
STROKE    = 0.64         # glyph stroke width (>= 1.5 x a 0.4 mm nozzle line works best)
DIVIDER_W = 0.6
ORIGIN_AT_TOP = True     # point-of-origin glyph centred under the top chevron

# Chevrons (local u = radius, v = across), 9 at 40 deg, the first at 12 o'clock
N_CHEV    = 9
CHEV_IN   = 50.0         # housing inner edge
CHEV_HW_IN, CHEV_HW_OUT = 3.6, 5.6       # housing half-widths, inner and outer
CHEV_TIP  = 49.4         # V frame tip (points at the centre)
CHEV_OUT  = 59.0         # V frame and housing outer end (clipped by the bevel envelope)
CHEV_NOTCH = (3.3, 51.9) # notch half-width at the outer end, notch tip radius
LENS      = (57.4, 2.2, 52.9)            # lens outer radius, half-width, tip radius
WRAP      = 0.6          # chevrons stand this proud of the outer bevel

BLOCKS_PER_BAY = 3       # segment blocks in the channel between neighbouring chevrons
BLOCK_GAP_DEG  = 1.4
BAY_CLEAR_DEG  = 7.8     # keep blocks this far (deg) from each chevron centre

# Silicone mould (cast from a printed master). Face of the mould, with the ring upside down on it:
#   boss   r < R_POOL + BOSS_FIT : reaches into the opening; its end is the ripple surface
#   pad    up to R_LIP + 0.3     : flat, the inner lip rests and seals on it
#   relief beyond                : RELIEF lower, so glyphs, bands and chevrons don't touch
BOSS_FIT  = 0.2          # boss radius over the opening: a slight squeeze, so it seals
RELIEF    = 2.5          # chevrons stand 1.8 mm above the lip, so 2.5 mm keeps them clear
SIL_MIN   = 4.0          # silicone thickness under the relief
BOX_R     = 61.0         # inside radius of the pouring box (ring incl. chevrons is 58.6)
BOX_WALL  = 2.0
BASE_T    = 2.0          # master base plate under the deepest point

# Bed layout
BED, PLATE_GAP = 256.0, 6.0
# ========================================================================


# ---------------------------------------------------------------- helpers
def ripple(r):
    r = np.asarray(r, float)
    return RIPPLE_A * np.exp(-r / RIPPLE_D) * np.cos(2 * np.pi * r / RIPPLE_L)

def disc_top_z(r):
    """Height of the tinted layer's rippled top surface, in the ring (z = 0 is the ring bottom)."""
    return Z_RIP + ripple(r)

def outer_profile():
    """(r, z) outline of the axisymmetric body, anticlockwise, r >= 0."""
    pts = [(0.0, 0.0), (R_OUT, 0.0), (R_OUT, Z_BEVEL0), (R_TOP, Z_BAND),
           (R_BAND_B, Z_BAND), (R_BAND_B, Z_CHANNEL), (R_BAND_A, Z_CHANNEL), (R_BAND_A, Z_BAND),
           (R_GROOVE, Z_BAND), (R_GROOVE, Z_GROOVE), (R_TRACK, Z_GROOVE), (R_TRACK, Z_TRACK),
           (R_LIP, Z_TRACK), (R_LIP, Z_LIP), (R_POOL + 0.4, Z_LIP), (R_POOL, Z_LIP - 0.4),
           (R_POOL, KEY_Z1 + KEY_D), (R_POOL + KEY_D, KEY_Z1), (R_POOL + KEY_D, KEY_Z0),
           (R_POOL, KEY_Z0)]
    return [(R_POOL, 0.0)] + pts[1:]

def bevel_r(z, extra=0.0):
    """Radius of the outer bevel at height z (plus an outward offset)."""
    z = np.asarray(z, float)
    t = np.clip((z - Z_BEVEL0) / (Z_BAND - Z_BEVEL0), 0, 1)
    return np.where(z <= Z_BEVEL0, R_OUT, R_OUT + (R_TOP - R_OUT) * t) + extra

def polar_xy(u, v, ang):
    """Local (u radial, v across) at angle ang (rad) -> world xy. v is clockwise-positive."""
    c, s = math.cos(ang), math.sin(ang)
    return (u * c + v * s, u * s - v * c)

def local_poly(pts_uv, ang):
    return Polygon([polar_xy(u, v, ang) for u, v in pts_uv])

def sector(r0, r1, a0, a1, n=24):
    a = np.linspace(a0, a1, n)
    outer = [(r1 * math.cos(t), r1 * math.sin(t)) for t in a]
    inner = [(r0 * math.cos(t), r0 * math.sin(t)) for t in a[::-1]]
    return Polygon(outer + inner)

def chevron_angles():
    return [math.pi / 2 - k * 2 * math.pi / N_CHEV for k in range(N_CHEV)]

def glyph_angles():
    step = 2 * math.pi / N_GLYPH
    a0 = math.pi / 2 if ORIGIN_AT_TOP else math.pi / 2 + step / 2
    return [a0 - i * step for i in range(N_GLYPH)]   # clockwise from the top

# ---------------------------------------------------------------- 2D features
def glyph_local(i):
    """Glyph i (0-based) in its own frame, mm: x across (clockwise), y up = outwards."""
    return SHOW_GLYPHS[i]

def glyph_shape(i, ang, r_mid=None):
    """Shapely geometry of glyph i, placed with its top facing outwards at angle ang."""
    if r_mid is None: r_mid = (R_LIP + R_TRACK) / 2
    c, s = math.cos(ang), math.sin(ang)
    # world = r_mid*e_r + x*e_cw + y*e_r ; e_r=(c,s), e_cw=(s,-c)
    return affinity.affine_transform(glyph_local(i), [s, c, -c, s, r_mid * c, r_mid * s])

def dividers():
    step = 2 * math.pi / N_GLYPH
    out = []
    for a in glyph_angles():
        b = a + step / 2
        out.append(local_poly([(R_LIP - 0.01, -DIVIDER_W / 2), (R_TRACK + 0.01, -DIVIDER_W / 2),
                               (R_TRACK + 0.01, DIVIDER_W / 2), (R_LIP - 0.01, DIVIDER_W / 2)], b))
    return out

def segment_blocks():
    out = []
    step = 2 * math.pi / N_CHEV
    clear = math.radians(BAY_CLEAR_DEG); gap = math.radians(BLOCK_GAP_DEG)
    for a in chevron_angles():
        a0, a1 = a - step + clear, a - clear       # bay clockwise of... (between a-step and a)
        w = (a1 - a0 - gap * (BLOCKS_PER_BAY - 1)) / BLOCKS_PER_BAY
        for j in range(BLOCKS_PER_BAY):
            s0 = a0 + j * (w + gap)
            out.append(sector(R_BAND_A - 0.3, R_BAND_B + 0.3, s0, s0 + w))   # ends buried in the band walls
    return out

def chevron_parts(ang):
    housing = local_poly([(CHEV_IN, -CHEV_HW_IN), (CHEV_OUT, -CHEV_HW_OUT),
                          (CHEV_OUT, CHEV_HW_OUT), (CHEV_IN, CHEV_HW_IN)], ang)
    outer_tri = local_poly([(CHEV_OUT, -CHEV_HW_OUT), (CHEV_OUT, CHEV_HW_OUT), (CHEV_TIP, 0)], ang)
    nw, nt = CHEV_NOTCH
    notch = local_poly([(CHEV_OUT + 1, -nw), (CHEV_OUT + 1, nw), (nt, 0)], ang)
    frame = outer_tri.difference(notch)
    lo, lw, lt = LENS
    lens = local_poly([(lo, -lw), (lo, lw), (lt, 0)], ang)
    return housing, frame, lens

# ---------------------------------------------------------------- 3D
def to_cs(geom):
    """Shapely (Multi)Polygon -> CrossSection (EvenOdd keeps holes)."""
    polys = list(geom.geoms) if isinstance(geom, MultiPolygon) else [geom]
    contours = []
    for p in polys:
        if p.is_empty: continue
        contours.append(np.array(p.exterior.coords[:-1], float))
        for h in p.interiors: contours.append(np.array(h.coords[:-1], float))
    return CrossSection(contours, FillRule.EvenOdd)

def prism(geom, z0, z1):
    return to_cs(geom).extrude(z1 - z0).translate([0, 0, z0])

def revolve(profile_rz):
    return CrossSection([np.array(profile_rz, float)], FillRule.EvenOdd).revolve(SEG)

def envelope(extra, ztop):
    """Solid of revolution bounded by the outer bevel pushed out by `extra`, up to ztop."""
    zz = np.linspace(Z_BEVEL0, ztop, 12)
    pts = [(0, 0), (R_OUT + extra, 0)] + [(float(bevel_r(z, extra)), float(z)) for z in zz] + [(0, ztop)]
    return revolve(pts)

def build():
    body = revolve(outer_profile())
    adds = []
    for i, a in enumerate(glyph_angles()):
        adds.append(prism(glyph_shape(i, a), Z_TRACK - 0.05, Z_GLYPH))
    for d in dividers():
        adds.append(prism(d, Z_TRACK - 0.05, Z_DIVIDER))
    for b in segment_blocks():
        adds.append(prism(b, Z_CHANNEL - 0.05, Z_BLOCK))
    env_h = envelope(WRAP, Z_CHEV_V + 1)
    for a in chevron_angles():
        housing, frame, lens = chevron_parts(a)
        adds.append(prism(housing, 0, Z_CHEV_H) ^ env_h)
        adds.append(prism(frame, 0, Z_CHEV_V) ^ env_h)
        adds.append(prism(lens, 0, Z_LENS) ^ env_h)
    return Manifold.batch_boolean([body] + adds, OpType.Add)

def mould_face(r):
    """Height of the silicone mould's face above its back, with the face up (ring upside down on it)."""
    r = np.asarray(r, float)
    pad = SIL_MIN + RELIEF
    boss = pad + (Z_LIP - disc_top_z(np.minimum(r, R_POOL)))
    return np.where(r < R_POOL + BOSS_FIT, boss, np.where(r < R_LIP + 0.3, pad, SIL_MIN))

def _sil_top():
    return SIL_MIN + RELIEF + Z_LIP - (Z_RIP - RIPPLE_A) + 0.1     # just above the highest boss point

def master_profile():
    """(r, z) outline of the master + pouring box, revolved. Silicone poured into it to the box rim,
    cured and turned over, has the face mould_face(): master height = H - face."""
    H = BASE_T + _sil_top()
    rr = np.arange(R_POOL + BOSS_FIT - 0.05, -1e-9, -0.1)
    pts = [(0.0, 0.0), (BOX_R + BOX_WALL, 0.0), (BOX_R + BOX_WALL, H), (BOX_R, H),
           (BOX_R, H - SIL_MIN), (R_LIP + 0.3, H - SIL_MIN), (R_LIP + 0.3, H - SIL_MIN - RELIEF),
           (R_POOL + BOSS_FIT, H - SIL_MIN - RELIEF)]
    pts += [(r, float(H - mould_face(r))) for r in rr]
    pts[-1] = (0.0, pts[-1][1])
    return pts

def build_master():
    return revolve(master_profile())

# ---------------------------------------------------------------- volumes
def disc_volume_ml():
    """Tinted epoxy: from the flat underside up to the ripples, plus the locking groove."""
    r = np.linspace(0, R_POOL, 4000)
    key = math.pi * ((R_POOL + KEY_D) ** 2 - R_POOL ** 2) * (KEY_Z1 - KEY_Z0 + KEY_D / 2)
    return (float(np.trapezoid((disc_top_z(r) - Z_DISC_B) * 2 * np.pi * r, r)) + key) / 1000.0

def clear_volume_ml():
    r = np.linspace(0, R_POOL, 4000)
    return float(np.trapezoid((Z_CLEAR - disc_top_z(r)) * 2 * np.pi * r, r)) / 1000.0

def silicone_ml():
    r = np.linspace(0, BOX_R, 8000)
    return float(np.trapezoid(mould_face(r) * 2 * np.pi * r, r)) / 1000.0

# ---------------------------------------------------------------- output
def mesh_arrays(m):
    mg = m.to_mesh()
    V = np.asarray(mg.vert_properties, float)[:, :3]
    F = np.asarray(mg.tri_verts, np.int64)
    return V, F

def write_stl(fn, V, F):
    tri = V[F].astype(np.float32)
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    with open(fn, "wb") as f:
        f.write(f"sg1_coaster {VERSION}".encode().ljust(80, b" "))
        f.write(struct.pack("<I", len(F)))
        rec = np.zeros(len(F), dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
        rec["n"] = n; rec["v"] = tri; f.write(rec.tobytes())

def main(outdir=None):
    outdir = outdir or os.path.dirname(os.path.abspath(__file__))
    m = build()
    assert m.status().name == "NoError", m.status()
    V, F = mesh_arrays(m)
    write_stl(os.path.join(outdir, "sg1_coaster.stl"), V, F)
    vol = m.volume() / 1000.0
    lo, hi = m.bounding_box()[:3], m.bounding_box()[3:]
    from bambu3mf import write_bambu_project
    V0 = V - V.min(0)
    size = V0.max(0)[0]
    # 2 x 2 on the bed, centred
    pitch = size + PLATE_GAP
    x0 = (BED - (2 * size + PLATE_GAP)) / 2
    # P1S front-left exclusion area (18 x 28 mm, from 3d-print-settings): keep the first tray clear of it
    cx = x0 + size / 2
    assert math.hypot(cx - 18.0, cx - 28.0) > size / 2 + 1, "tray overlaps the bed exclusion area"
    objs = [(f"Coaster {k + 1}", V0, F, (x0 + (k % 2) * pitch, x0 + (k // 2) * pitch)) for k in range(4)]
    write_bambu_project(os.path.join(outdir, "sg1_coaster_plate_4.3mf"),
                        [("4 coasters", objs)], title="Stargate coaster tray x4")
    c = (BED - size) / 2
    write_bambu_project(os.path.join(outdir, "sg1_coaster_single.3mf"),
                        [("1 coaster", [("Coaster", V0, F, (c, c))])], title="Stargate coaster tray")
    disc, clear = disc_volume_ml(), clear_volume_ml()
    grams_pla, grams_petg = vol * 1.24, vol * 1.27
    # mould master + pouring box
    mm = build_master()
    assert mm.status().name == "NoError", mm.status()
    MV, MF = mesh_arrays(mm)
    write_stl(os.path.join(outdir, "mould_master.stl"), MV, MF)
    MV0 = MV - MV.min(0); ms = MV0.max(0)[0]; mc = (BED - ms) / 2
    write_bambu_project(os.path.join(outdir, "mould_master.3mf"),
                        [("Mould master", [("Mould master", MV0, MF, (mc, mc))])], title="Stargate coaster mould master")
    mvol = mm.volume() / 1000.0
    sil = silicone_ml()
    lines = [
        f"Stargate coaster {VERSION}",
        f"Size: {hi[0]-lo[0]:.1f} x {hi[1]-lo[1]:.1f} x {hi[2]-lo[2]:.1f} mm, {len(F)} triangles",
        f"Solid volume: {vol:.1f} cm3 (100% infill: {grams_petg:.0f} g PETG, {grams_pla:.0f} g PLA)",
        f"Opening: {2*R_POOL:.0f} mm, see-through",
        f"Tinted layer, cast in the ring upside down: {Z_DISC_B} to {Z_RIP} mm, ripples +/-{RIPPLE_A} on top; {disc:.1f} ml each, {8*disc:.0f} ml for 8",
        f"Clear over the ripples to {Z_CLEAR} mm: {clear:.1f} ml each, {8*clear:.0f} ml for 8",
        f"Mould master + box: {ms:.0f} mm across, {mvol:.0f} cm3 solid ({mvol*1.27:.0f} g PETG at 100%)",
        f"Silicone per mould: {sil:.0f} ml (fill the box to its rim)",
    ]
    open(os.path.join(outdir, "volumes.txt"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))

if __name__ == "__main__":
    main()
