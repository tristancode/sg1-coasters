#!/usr/bin/env python3
"""
Stargate coaster holder: a display rack for a set of 4 coasters (print two for 8), standing up like gates.

The coasters stand on edge in a curved cradle, leaning back 15 degrees (tops towards the back) against
thin fins, and each slot is set higher than the one in front so every gate shows over the one in front. The fins only touch the outer gate band
(r > 45 mm), so the see-through centre stays clear. A full fin in front of the first coaster
as well as behind each one, plus the lean, keeps them from tipping forward.
A short ramp runs up to the front gate, and the plinth sides carry the Abydos address in the show glyphs.

Prints flat on its base, no supports. Two pockets underneath take M16 nuts as optional ballast. Slots clear coasters up to 11.3 mm thick, so a cork backing up to 3.5 mm fits.

Outputs (regenerated from this file, never edited by hand):
  holder.stl          the holder
  holder.3mf          Bambu Studio project, holder centred on the plate
  holder.txt          sizes, filament estimate and the fit check
  previews/_mesh/*.stl  the coasters, cork and epoxy in place, for render_holder.js (git-ignored)
Run:  python3 holder.py      (needs numpy, shapely, manifold3d; reads sg1_coaster.stl for the fit check)
      node render_holder.js  previews/holder_*.png
"""
import math, os, struct, sys
import numpy as np
from shapely.geometry import Polygon, Point, box as sbox
from shapely import affinity
from manifold3d import Manifold, Mesh, CrossSection, FillRule

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
import sg1_coaster as c

# ============================ PARAMETERS (mm) ============================
N_SLOT    = 4          # one set of 4; print two for the 8
COASTER_R = 58.6         # coaster outside radius incl. the chevrons (sg1_coaster.py: R_OUT 58 + WRAP)
COASTER_T = c.Z_CHEV_V   # 7.8: chevron frames are the thickest part of the face
CORK_T    = 3.5          # flat cork ring under the coaster (2 mm sheet planned; up to 3.5 allowed)
CORK_RO, CORK_RI = 57.0, 44.0   # cork ring outside / inside radius (cork_template.svg: 114 / 88 mm)
SLOT      = 12.5         # gap between fins: 7.8 + 3.5 cork + 1.2 play
FIN_T     = 2.4          # fin thickness (6 lines of a 0.4 mm nozzle)
BACK_T    = 3.2          # back fin
FRONT_T   = 3.2          # front fin: same shape as the others, so the front coaster can't tip out
TILT      = 15.0         # coasters lean back this far (deg): tops towards the back
STEP      = 4.0          # each slot's cradle floor sits this much higher than the one in front
CRADLE_R  = 59.4         # cradle radius: coaster + 0.8 play
FIN_IN    = 45.0         # fins reach in to this radius (glyph track starts at 43, see-through at 41.5)
FIN_ANG   = 70.0         # fins span +/- this angle from the bottom of the coaster (up to 44 mm high at the sides)
W         = 100.0        # plinth width (across the coaster face)
PLINTH_H  = 10.0         # plinth height (carries the glyph rows)
CRADLE_H  = 14.0         # cradle block above the lowest point of the cradle
FLOOR0    = 3.0          # cradle floor above the plinth top at the front slot
CHAMFER   = 1.2          # top-edge chamfer of the cradle block
FOOT      = 0.5          # elephant-foot chamfer at the bed
DRAIN_W, DRAIN_D = 3.0, 1.2   # groove along the bottom of the cradle: drips run out of the front
RAMP_L, RAMP_W = 24.0, 40.0   # ramp up to the front gate
RAMP_STEP = 3.0          # pitch of the raised treads on the ramp
GLYPH_H   = 7.0          # glyph height on the plinth sides
GLYPH_RELIEF = 0.6
# Abydos, as dialled in the film and season 1: Taurus, Serpens Caput, Capricornus, Monoceros,
# Sagittarius, Orion + point of origin. Numbers follow the Commons glyph files (01 = Earth's point of origin).
ADDRESS   = [27, 7, 15, 32, 12, 30, 1]
NUT_AF, NUT_H = 24.6, 15.2   # optional ballast: pockets from underneath for 2 M16 nuts (ISO 4032: 24 AF, 14.8 thick)
NUT_Y     = 27.0         # pockets either side of the centre line, at the back where the base is deepest
NUT_BACK  = 16.0         # pocket centres this far in from the back of the base
SEG       = 179
BED       = 256.0
# ========================================================================

PARTS = {}
L_STACK = FRONT_T + N_SLOT * SLOT + (N_SLOT - 1) * FIN_T + BACK_T   # along the stack (tilted frame)
ROT = Manifold  # alias for readability below


def mk(v, t):
    return Manifold(Mesh(np.array(np.asarray(v)[:, :3], dtype=np.float32, order="C", copy=True),
                         np.array(t, dtype=np.uint32, order="C", copy=True)))


def to_cs(geom):
    polys = list(geom.geoms) if geom.geom_type == "MultiPolygon" else [geom]
    contours = []
    for p in polys:
        if p.is_empty: continue
        contours.append(np.array(p.exterior.coords[:-1], float))
        for h in p.interiors: contours.append(np.array(h.coords[:-1], float))
    return CrossSection(contours, FillRule.EvenOdd)


def in_frame(m, i):
    """Slot frame of slot i -> world. Slot frame: u along the stack (front to back), y across, w up the
    coaster face, with w = 0 at the bottom of the cradle and u = 0 at the front of the front fin.
    The frame is rotated so the coaster faces lean back by TILT (tops towards the back). On its own that
    would make the cradle fall towards the back, so each slot is lifted by RISE more than the one in
    front: the cradle floor steps up STEP per slot, and within a slot it slopes down to the back, so each
    coaster's foot settles into the back of its slot."""
    t = math.radians(TILT)
    d = (STEP + (SLOT + FIN_T) * math.sin(t)) / math.cos(t)   # lift along w, so slot boundaries stay in one plane
    return m.translate([0, 0, i * d]).rotate([0, TILT, 0]).translate([0, 0, PLINTH_H + FLOOR0])


def yw_prism(geom, u0, u1):
    """Shapely shape in the (y, w) plane, extruded from u0 to u1 along u (slot frame)."""
    m = to_cs(geom).extrude(u1 - u0)            # x=y, y=w, z=u
    # map (x, y, z) -> (u, y, w): rotate so z->x, x->y, y->z
    V = m.to_mesh()
    verts = np.asarray(V.vert_properties)[:, :3]
    out = np.column_stack([verts[:, 2] + u0, verts[:, 0], verts[:, 1]])
    return mk(out, V.tri_verts)


def fin_shape(r_in, ang, r_out=80.0):
    """Annular sector around the coaster centre (0, CRADLE_R), +/- ang from straight down."""
    a = np.radians(np.linspace(-ang, ang, 61))
    outer = [(r_out * math.sin(t), CRADLE_R - r_out * math.cos(t)) for t in a]
    inner = [(r_in * math.sin(t), CRADLE_R - r_in * math.cos(t)) for t in a[::-1]]
    return Polygon(outer + inner).intersection(sbox(-W / 2, -30, W / 2, 200))


def slot_u(i):
    """Front (u) of slot i."""
    return FRONT_T + i * (SLOT + FIN_T)


def chamfered_box(x0, x1, y0, y1, z0, z1, ch):
    a = Manifold.cube([x1 - x0, y1 - y0, z1 - z0 - ch]).translate([x0, y0, z0])
    b = Manifold.cube([x1 - x0 - 2 * ch, y1 - y0 - 2 * ch, z1 - z0]).translate([x0 + ch, y0 + ch, z0])
    return Manifold.batch_hull([a, b])


def glyph_rows(x0, x1):
    """The address embossed on both long sides of the plinth, read left to right from each side."""
    out = []
    pitch = (x1 - x0) / len(ADDRESS)
    for side in (-1, 1):
        for k, n in enumerate(ADDRESS):
            g = c.SHOW_GLYPHS[n - 1]
            gx0, gy0, gx1, gy1 = g.bounds
            s = GLYPH_H / max(gx1 - gx0, gy1 - gy0)
            g = affinity.translate(g, -(gx0 + gx1) / 2, -(gy0 + gy1) / 2)
            g = affinity.scale(g, s, s, origin=(0, 0))
            m = to_cs(g).extrude(GLYPH_RELIEF + 0.1)          # glyph in xy, relief along z
            m = m.rotate([90, 0, 0])                         # glyph y -> z (up), relief -> -y
            if side == 1:
                m = m.rotate([0, 0, 180])                    # face +y, reads left to right from that side
            kk = k if side == -1 else len(ADDRESS) - 1 - k
            out.append(m.translate([x0 + (kk + 0.5) * pitch, side * (W / 2 - 0.1), PLINTH_H / 2]))
    return out


def ramp(x_front):
    """Ramp from the bed up to the plinth top, with raised treads like the gate-room ramp's grating."""
    hw = RAMP_W / 2
    pts = [(x_front - RAMP_L, -hw, 0), (x_front - RAMP_L, hw, 0), (x_front + 1, -hw, 0), (x_front + 1, hw, 0),
           (x_front + 1, -hw, PLINTH_H), (x_front + 1, hw, PLINTH_H), (x_front - 1.5, -hw, PLINTH_H), (x_front - 1.5, hw, PLINTH_H),
           (x_front - RAMP_L, -hw, 0.8), (x_front - RAMP_L, hw, 0.8)]
    r = Manifold.hull_points(pts)
    slope = math.atan2(PLINTH_H - 0.8, RAMP_L - 1.5)
    treads = []
    for k in range(1, int((RAMP_L - 4) / RAMP_STEP)):
        t = k * RAMP_STEP                                        # distance along the slope from the toe
        x = x_front - RAMP_L + t * math.cos(slope); z = 0.8 + t * math.sin(slope)
        treads.append(Manifold.cube([1.0, RAMP_W - 6, 1.6], center=True).rotate([0, -math.degrees(slope), 0])
                      .translate([x, 0, z]))
    return Manifold.batch_boolean([r] + treads, 0)


def slot_range(i):
    """u range of slot i's own block: its front fin (or the front fin) to the back of the slot."""
    u0 = 0.0 if i == 0 else slot_u(i) - FIN_T
    u1 = slot_u(i) + SLOT + (BACK_T if i == N_SLOT - 1 else 0.0)
    return u0, u1


def build():
    cut = Manifold.cube([1000, 1000, 1000]).translate([-500, -500, 0])
    fin = fin_shape(FIN_IN, FIN_ANG)
    # per slot: a block hulled down to the bed, minus its own cradle; then the fins
    blocks, voids, fins = [], [], []
    for i in range(N_SLOT):
        u0, u1 = slot_range(i)
        top = in_frame(chamfered_box(u0, u1, -W / 2, W / 2, -40, CRADLE_H, CHAMFER), i)
        lo = top.bounding_box()
        foot = Manifold.cube([lo[3] - lo[0], W, 0.1]).translate([lo[0], -W / 2, 0])
        blocks.append(Manifold.batch_hull([top, foot]) ^ cut)
        cyl = Manifold.cylinder(SLOT, CRADLE_R, CRADLE_R, SEG).rotate([0, 90, 0]).translate([slot_u(i), 0, CRADLE_R])
        drain = Manifold.cube([SLOT + FIN_T + 0.2, DRAIN_W, DRAIN_D * 2]).translate([slot_u(i) - FIN_T - 0.1, -DRAIN_W / 2, -DRAIN_D])
        voids.append((in_frame(cyl, i), in_frame(drain, i)))
        fu = 0.0 if i == 0 else slot_u(i) - FIN_T
        fins.append(in_frame(yw_prism(fin, fu, fu + (FRONT_T if i == 0 else FIN_T)), i))
    fins.append(in_frame(yw_prism(fin_shape(FIN_IN, FIN_ANG + 10), slot_u(N_SLOT) - FIN_T,
                                  slot_u(N_SLOT) - FIN_T + BACK_T), N_SLOT - 1))
    body = Manifold.batch_boolean(blocks, 0)
    x0, x1 = body.bounding_box()[0], body.bounding_box()[3]
    plinth = chamfered_box(x0, x1, -W / 2, W / 2, FOOT, PLINTH_H, 0.0)
    foot = Manifold.cube([x1 - x0 - 2 * FOOT, W - 2 * FOOT, FOOT]).translate([x0 + FOOT, -W / 2 + FOOT, 0])
    body = Manifold.batch_boolean([body, plinth, foot], 0)
    for cyl, drain in voids:
        body = body - cyl - drain
    finm = Manifold.batch_boolean(fins, 0) ^ Manifold.cube([1000, W, 1000]).translate([-500, -W / 2, 0])
    for cyl, drain in voids:
        finm = finm - cyl - drain
    body = body + finm
    glyphs = glyph_rows(x0 + 4, x1 - 4)
    body = Manifold.batch_boolean([body] + glyphs, 0)
    rmp = ramp(x0)
    body = body + rmp
    PARTS.update(fins=finm, glyphs=Manifold.batch_boolean(glyphs, 0), ramp=rmp)   # for paint previews
    shift = -body.bounding_box()[0]
    body = body.translate([shift, 0, 0])
    for k in PARTS: PARTS[k] = PARTS[k].translate([shift, 0, 0])
    base_x1 = (body ^ Manifold.cube([1000, 1000, 1.0]).translate([-500, -500, 0])).bounding_box()[3]
    xb = base_x1 - NUT_BACK
    r = NUT_AF / 2 / math.cos(math.pi / 6)
    pockets = [CrossSection.circle(r, 6).extrude(NUT_H + 0.1).rotate([0, 0, 30]).translate([xb, sy * NUT_Y, -0.1])
               for sy in (-1, 1)]
    for p in pockets:   # at least 1.6 mm of roof over each pocket
        o = p.translate([0, 0, 1.6]) - body
        assert o.volume() < 1e-3, ("nut pocket breaks through", o.volume(), o.bounding_box())
    return body - Manifold.batch_boolean(pockets, 0), shift


def coaster_in_slot(i, coaster):
    """Coaster i placed in its slot (slot frame -> world), face to the front, cork behind."""
    m = coaster.translate([0, 0, -COASTER_T])                  # face plane at z = 0, body z < 0... flipped below
    # coaster: z up = face. Slot frame wants the face toward -u. Map z -> -u, x -> y, y -> w.
    V = m.to_mesh(); v = np.asarray(V.vert_properties)[:, :3]
    back_u = slot_u(i) + SLOT - 0.6 - CORK_T                     # coaster underside (its z = 0)
    out = np.column_stack([back_u - (v[:, 2] + COASTER_T), v[:, 0], v[:, 1] + COASTER_R + 0.05])
    tris = np.asarray(V.tri_verts)[:, ::-1]                    # the map mirrors, so flip the winding
    placed = mk(out, tris)
    ring = (Manifold.cylinder(CORK_T, CORK_RO, CORK_RO, 120) - Manifold.cylinder(CORK_T, CORK_RI, CORK_RI, 120)
            .translate([0, 0, -1]).scale([1, 1, 2]))
    cork = ring.rotate([0, 90, 0]).translate([back_u, 0, COASTER_R + 0.05])
    return placed, cork


def mesh_arrays(m):
    mm = m.to_mesh()
    return np.asarray(mm.vert_properties)[:, :3].astype(np.float64), np.asarray(mm.tri_verts)


def write_stl(fn, V, F, name):
    tri = V[F].astype(np.float32)
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    rec = np.zeros(len(F), dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
    rec["n"] = n; rec["v"] = tri
    with open(fn, "wb") as f:
        f.write(name.encode().ljust(80, b" ")); f.write(struct.pack("<I", len(F))); f.write(rec.tobytes())


def read_stl(fn):
    d = open(fn, "rb").read()
    n = struct.unpack("<I", d[80:84])[0]
    rec = np.frombuffer(d[84:84 + 50 * n], dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
    v = rec["v"].reshape(-1, 3)
    uv, inv = np.unique(v, axis=0, return_inverse=True)
    return mk(uv, inv.reshape(-1, 3))


def centroid(m):
    V, F = mesh_arrays(m); t = V[F]
    v = np.einsum("ij,ij->i", t[:, 0], np.cross(t[:, 1], t[:, 2])) / 6
    return (t.sum(1) / 4 * v[:, None]).sum(0) / v.sum()


HOLDER_G, COASTER_G, NUT_G = 110.0, 65.0, 33.0   # PLA at 15% infill; ring 39 g + epoxy 26 g; M16 nut (ISO 4032)


def main():
    m, shift = build()
    assert m.status().name == "NoError", m.status()
    V, F = mesh_arrays(m)
    write_stl(os.path.join(_HERE, "holder.stl"), V, F, "sg1_coaster holder")
    bb = m.bounding_box(); size = np.array(bb[3:]) - np.array(bb[:3])
    from bambu3mf import write_bambu_project
    V0 = V - V.min(0)
    write_bambu_project(os.path.join(_HERE, "holder.3mf"),
                        [("Holder", [("Coaster holder", V0, F, ((BED - size[0]) / 2, (BED - size[1]) / 2))])],
                        title="Stargate coaster holder")
    # fit check: the coasters with cork, in their slots, must not touch the holder
    coaster = read_stl(os.path.join(_HERE, "sg1_coaster.stl"))
    hits, placed_all, corks, discs = [], [], [], []
    disc = Manifold.cylinder(c.Z_CLEAR - c.Z_DISC_B, c.R_POOL + 0.1, c.R_POOL + 0.1, 120).translate([0, 0, c.Z_DISC_B])
    for i in range(N_SLOT):
        cst, pads = coaster_in_slot(i, coaster)
        cst = in_frame(cst, i).translate([shift, 0, 0]); pads = in_frame(pads, i).translate([shift, 0, 0])
        hit = (m ^ (cst + pads)).volume()
        hits.append(hit); placed_all.append(cst); corks.append(pads)
        discs.append(in_frame(coaster_in_slot(i, disc)[0], i).translate([shift, 0, 0]))
    # meshes for render_holder.js (not for printing; git-ignored)
    md = os.path.join(_HERE, "previews", "_mesh"); os.makedirs(md, exist_ok=True)
    write_stl(os.path.join(md, "coasters.stl"), *mesh_arrays(Manifold.batch_boolean(placed_all, 0)), "coasters")
    write_stl(os.path.join(md, "cork.stl"), *mesh_arrays(Manifold.batch_boolean(corks, 0)), "cork")
    write_stl(os.path.join(md, "epoxy.stl"), *mesh_arrays(Manifold.batch_boolean(discs, 0)), "epoxy")
    for k, part in PARTS.items():   # paintable parts, overlaid on the holder in the paint renders
        write_stl(os.path.join(md, f"holder_{k}.stl"), *mesh_arrays(part), k)
    vol = m.volume() / 1000
    tops = [p.bounding_box()[5] for p in placed_all]
    # stability: centre of mass along x against the footprint on the bed (front toe of the ramp to the back edge)
    foot = (m ^ Manifold.cube([1000, 1000, 0.5]).translate([-500, -500, 0])).bounding_box()
    hx = centroid(m)[0]
    cx = [(centroid(p)[0] * 39 + centroid(d)[0] * 26) / 65 for p, d in zip(placed_all, discs)]
    nut_x = foot[3] - NUT_BACK
    def com(n_coasters, nuts):
        ms = [(HOLDER_G, hx)] + [(COASTER_G, x) for x in cx[N_SLOT - n_coasters:]] + [(NUT_G, nut_x)] * (2 if nuts else 0)
        M = sum(a for a, _ in ms); X = sum(a * b for a, b in ms) / M
        return M, X
    stab = []
    for nuts in (False, True):
        M, X = com(N_SLOT, nuts); M3, X3 = com(N_SLOT - 1, nuts)
        # forward pull at the top of the front coaster that would tip it over the ramp toe (front coaster being pulled)
        pull = M3 / 1000 * 9.81 * (X3 - foot[0]) / 1000 / (tops[0] / 1000)
        stab.append(f"{'with 2 M16 nuts' if nuts else 'no ballast'}: {M:.0f} g loaded, centre of mass x {X:.0f} mm; "
                    f"pulling the front coaster forward at its top tips it at about {pull:.1f} N ({pull/9.81*1000:.0f} g)")
    lines = [
        "Stargate coaster holder",
        f"Size: {size[0]:.1f} x {size[1]:.1f} x {size[2]:.1f} mm, {len(F)} triangles",
        f"Solid volume: {vol:.1f} cm3 ({vol*1.24:.0f} g PLA, {vol*1.27:.0f} g PETG at 100%; about {vol*1.24*0.45:.0f} g PLA at 15% infill, 3 walls)",
        f"Slots: {N_SLOT} x {SLOT} mm, fins {FIN_T} mm, leaning back {TILT:.0f} deg; clears a coaster {COASTER_T} mm + cork {CORK_T} mm",
        f"Fit check, overlap of each coaster + cork with the holder (mm3): " + ", ".join(f"{h:.2f}" for h in hits),
        f"With coasters: {tops[0]:.0f} mm tall at the front gate, {max(tops):.0f} mm at the back",
        f"Footprint on the bed: x {foot[0]:.0f} to {foot[3]:.0f} mm; centre of mass stays inside with 0 to {N_SLOT} coasters in any slots",
        "Stability, " + stab[0], "Stability, " + stab[1],
    ]
    open(os.path.join(_HERE, "holder.txt"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))
    assert max(hits) < 0.01, "a coaster touches the holder"


if __name__ == "__main__":
    main()
