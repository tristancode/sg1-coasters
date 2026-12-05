#!/usr/bin/env python3
"""
Previews for the Stargate coaster, drawn from the same parameters and 2D shapes as the model.

  preview_finished.png   painted, with epoxy, as the paint spec describes
  preview_printed.png    bare print in grey filament
  preview_detail.png     close-up of the top chevron and glyphs (finished)
  drawing_dimensions.png top view and half section with dimensions
  glyph_sheet.png        the 39 show glyphs, numbered
  mould_section.png      how the mould master, silicone mould, ring and epoxy disc fit together
Run: python3 render.py
"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sg1_coaster as c

PX = 0.05                     # mm per pixel
HALF = c.R_OUT + 3.0
N = int(round(2 * HALF / PX))

# Paint colours (sRGB hex) - kept in step with the paint spec in the doc
COL = {
    "bg":       "#ecebe6",
    "gate":     "#4b5153",    # base coat: dark slate grey
    "gate_dk":  "#3c4244",    # glyph track (inner ring) a shade darker
    "wash":     "#1b2022",    # recess wash
    "dry":      "#8e9699",    # drybrush highlight
    "edge":     "#b9bfc0",    # edge highlight
    "chev":     "#56595a",    # chevron housing and frame
    "lens_hot": "#ffb04a",    # lens centre
    "lens":     "#ff5a14",    # lens body
    "lens_dk":  "#b8280a",    # lens edge
    "table":    "#d8cbb4",    # light timber table seen through the disc
    "table_dk": "#b49a74",    # timber grain
    "printed":  "#9a9c9c",    # grey filament
}
def rgb(h): h = h.lstrip("#"); return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])

# material ids
BG, FLOOR, LIP, TRACK, GROOVE, BAND, CHANNEL, BEVEL, BLOCK, DIVIDER, GLYPH, HOUSING, FRAME, LENS = range(14)

def grid():
    ax = (np.arange(N) + 0.5) * PX - HALF
    X, Y = np.meshgrid(ax, -ax)            # image row 0 = +y
    return X, Y, np.hypot(X, Y)

def top_z(R):
    z = np.zeros_like(R); m = np.full(R.shape, BG, np.int8)
    def band(r0, r1, zz, mat):
        k = (R >= r0) & (R < r1); z[k] = zz; m[k] = mat
    k = R < c.R_POOL; z[k] = c.Z_CLEAR; m[k] = FLOOR     # flat disc top; ripples are underneath
    band(c.R_POOL, c.R_LIP, c.Z_LIP, LIP)
    k = (R >= c.R_POOL) & (R < c.R_POOL + 0.4); z[k] = c.Z_LIP - 0.4 + (R[k] - c.R_POOL)
    band(c.R_LIP, c.R_TRACK, c.Z_TRACK, TRACK)
    band(c.R_TRACK, c.R_GROOVE, c.Z_GROOVE, GROOVE)
    band(c.R_GROOVE, c.R_BAND_A, c.Z_BAND, BAND)
    band(c.R_BAND_A, c.R_BAND_B, c.Z_CHANNEL, CHANNEL)
    band(c.R_BAND_B, c.R_TOP, c.Z_BAND, BAND)
    k = (R >= c.R_TOP) & (R <= c.R_OUT)
    z[k] = c.Z_BEVEL0 + (c.R_OUT - R[k]) / (c.R_OUT - c.R_TOP) * (c.Z_BAND - c.Z_BEVEL0); m[k] = BEVEL
    return z, m

def env_z(R):
    e = c.R_OUT + c.WRAP
    z = c.Z_BEVEL0 + (e - R) / (c.R_OUT - c.R_TOP) * (c.Z_BAND - c.Z_BEVEL0)
    z = np.where(R <= c.R_TOP + c.WRAP, 99.0, z)
    return np.where(R > e, -1.0, np.maximum(z, np.where(R <= e, c.Z_BEVEL0, -1)))

def raster(geom):
    img = Image.new("L", (N, N), 0); d = ImageDraw.Draw(img)
    polys = list(geom.geoms) if hasattr(geom, "geoms") else [geom]
    tf = lambda pts: [((x + HALF) / PX, (HALF - y) / PX) for x, y in pts]
    for p in polys:
        d.polygon(tf(p.exterior.coords), fill=255)
        for h in p.interiors: d.polygon(tf(h.coords), fill=0)
    return np.asarray(img) > 127

def table(X, Y):
    """Light timber grain, so the see-through centre shows something behind it."""
    rng = np.random.default_rng(3)
    n = gaussian_filter(rng.standard_normal((N, N)), (0.4 / PX, 6 / PX))
    n /= np.abs(n).max()
    g = 0.5 + 0.5 * np.sin(Y * 1.9 + 9 * n + 0.15 * X)
    return rgb(COL["table"]) * (1 - 0.45 * g[..., None]) + rgb(COL["table_dk"]) * 0.45 * g[..., None]

def build_maps():
    X, Y, R = grid()
    Z, M = top_z(R)
    def put(mask, zz, mat):
        k = mask & (zz >= Z - 1e-6) if np.ndim(zz) else mask & (zz >= Z - 1e-6)
        Z[k] = zz[k] if np.ndim(zz) else zz; M[k] = mat
    for b in c.segment_blocks(): put(raster(b), c.Z_BLOCK, BLOCK)
    for d in c.dividers(): put(raster(d), c.Z_DIVIDER, DIVIDER)
    for i, a in enumerate(c.glyph_angles()): put(raster(c.glyph_shape(i, a)), c.Z_GLYPH, GLYPH)
    E = env_z(R)
    for a in c.chevron_angles():
        h, f, l = c.chevron_parts(a)
        for geom, zz, mat in ((h, c.Z_CHEV_H, HOUSING), (f, c.Z_CHEV_V, FRAME), (l, c.Z_LENS, LENS)):
            put(raster(geom), np.minimum(zz, E), mat)
    return X, Y, R, Z, M

def shade(Z, light=(-0.55, 0.6, 0.58)):
    gy, gx = np.gradient(Z, PX)
    n = np.dstack([-gx, gy, np.ones_like(Z)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    L = np.array(light); L = L / np.linalg.norm(L)
    lam = np.clip((n * L).sum(2), 0, 1)
    Hh = (L + np.array([0, 0, 1])); Hh /= np.linalg.norm(Hh)
    spec = np.clip((n * Hh).sum(2), 0, 1) ** 40
    return lam, spec, n

def render(finished=True, crop=None, scale_out=1.0):
    X, Y, R, Z, M = build_maps()
    lam, spec, n = shade(Z)
    cav = Z - gaussian_filter(Z, 0.6 / PX)          # <0 recesses, >0 raised edges
    img = np.zeros(Z.shape + (3,))
    gate_mats = (LIP, TRACK, GROOVE, BAND, CHANNEL, BEVEL, BLOCK, DIVIDER, GLYPH)
    if finished:
        base = np.zeros_like(img)
        for mat in gate_mats: base[M == mat] = rgb(COL["gate"])
        base[(M == TRACK) | (M == GROOVE)] = rgb(COL["gate_dk"])
        base[(M == HOUSING) | (M == FRAME)] = rgb(COL["chev"])
        # weathering: subtle mottling
        rng = np.random.default_rng(7)
        mott = gaussian_filter(rng.standard_normal(Z.shape), 1.2 / PX); mott /= np.abs(mott).max()
        base *= (1 + 0.10 * mott)[..., None]
        # wash in recesses, drybrush + edge highlight on raised edges
        w = np.clip(-cav / 0.25, 0, 1)[..., None]
        dryk = np.clip(cav / 0.18, 0, 1)[..., None] * 0.75
        base = base * (1 - 0.6 * w) + rgb(COL["wash"]) * 0.6 * w
        base = base * (1 - dryk) + rgb(COL["dry"]) * dryk
        e = np.clip((cav - 0.2) / 0.2, 0, 1)[..., None] * 0.6
        base = base * (1 - e) + rgb(COL["edge"]) * e
        # lens glow: hot centre towards the tip
        for a in c.chevron_angles():
            u = X * math.cos(a) + Y * math.sin(a); v = X * math.sin(a) - Y * math.cos(a)
            lo, lw, lt = c.LENS
            t = np.clip((u - lt) / (lo - lt), 0, 1)
            k = (M == LENS) & (np.abs(u - (lo + lt) / 2) < 6)
            glow = np.exp(-((u - (lt + 0.55 * (lo - lt))) ** 2 + (v * 1.6) ** 2) / 2.2)
            colv = rgb(COL["lens_dk"]) * (1 - glow[..., None]) + rgb(COL["lens"]) * glow[..., None]
            colv = colv * (1 - 0.6 * glow[..., None] ** 3) + rgb(COL["lens_hot"]) * 0.6 * glow[..., None] ** 3
            base[k] = colv[k]
        img = base * (0.35 + 0.75 * lam[..., None]) + 0.18 * spec[..., None]
        lensk = M == LENS
        img[lensk] = base[lensk] * (0.75 + 0.35 * lam[lensk][..., None]) + 0.35 * spec[lensk][..., None]
        # pool: clear epoxy over a tinted disc whose top is rippled; flat underside, open to the table.
        # The two epoxies have nearly the same refractive index, so the ripples show mainly as
        # deeper and lighter blue where the tinted layer is thicker or thinner (a little refraction left in).
        k = M == FLOOR
        Tb = table(X, Y)
        slope = np.gradient(c.ripple(R), PX)            # slope along image rows, columns
        off = 4.0                                       # px of shift per unit slope (weak: index-matched)
        iy = np.clip((np.arange(N)[:, None] + off * slope[0]).round().astype(int), 0, N - 1)
        ix = np.clip((np.arange(N)[None, :] + off * slope[1]).round().astype(int), 0, N - 1)
        seen = Tb[iy, ix]
        depth = c.disc_top_z(R) - c.Z_DISC_B             # tinted thickness
        absorb = np.array([0.85, 0.27, 0.055])          # per mm: tint for a 2.3 mm layer
        trans = np.exp(-absorb[None, None, :] * depth[..., None])
        pool = seen * trans * 0.97
        # crests catch a little light at the buried interface
        crest = np.clip(np.cos(2 * np.pi * R / c.RIPPLE_L) * np.exp(-R / c.RIPPLE_D), 0, 1) ** 4
        pool += np.array([0.35, 0.6, 0.9]) * 0.10 * crest[..., None]
        # glossy top: soft window reflection + rim darkening
        refl = np.exp(-(((X + 14) * 0.7 + (Y - 16)) ** 2) / 260) * np.exp(-((X + 14) - (Y - 16)) ** 2 / 2600)
        pool += 0.28 * refl[..., None]
        pool *= (0.82 + 0.18 * np.clip((c.R_POOL - R) / 3, 0, 1))[..., None]
        img[k] = pool[k]
    else:
        base = rgb(COL["printed"])
        img = base * (0.3 + 0.8 * lam[..., None]) + 0.12 * spec[..., None]
        k = M == FLOOR                                  # the bare ring is open in the middle
        img[k] = table(X, Y)[k] * 0.9
    # background with soft drop shadow
    bg = rgb(COL["bg"])
    sh = gaussian_filter((R < c.R_OUT + 0.3).astype(float), 2.0 / PX)
    sh = np.roll(np.roll(sh, int(2.0 / PX), 0), int(1.5 / PX), 1)
    bgimg = table(X, Y) * (1 - 0.35 * sh[..., None])
    img[M == BG] = bgimg[M == BG]
    img = np.clip(img, 0, 1)
    out = Image.fromarray((img * 255).astype(np.uint8))
    if crop: out = out.crop(crop)
    if scale_out != 1.0: out = out.resize((int(out.width * scale_out), int(out.height * scale_out)), Image.LANCZOS)
    return out

GW = max(g.bounds[2] - g.bounds[0] for g in c.SHOW_GLYPHS)

def drawing(fn):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig = plt.figure(figsize=(11, 6.2), dpi=150)
    ax = fig.add_axes([0.02, 0.06, 0.45, 0.88]); ax.set_aspect("equal"); ax.axis("off")
    t = np.linspace(0, 2 * np.pi, 400)
    for r, ls in ((c.R_OUT, "-"), (c.R_TOP, "-"), (c.R_BAND_B, ":"), (c.R_BAND_A, ":"), (c.R_GROOVE, "-"),
                  (c.R_TRACK, "-"), (c.R_LIP, "-"), (c.R_POOL, "-")):
        ax.plot(r * np.cos(t), r * np.sin(t), ls, color="#333", lw=0.7)
    for a in c.chevron_angles():
        for g in c.chevron_parts(a)[:2]:
            x, y = g.exterior.xy; ax.fill(x, y, fc="#d9622b", ec="#333", lw=0.4, alpha=0.8)
    for i, a in enumerate(c.glyph_angles()):
        g = c.glyph_shape(i, a)
        for p in (g.geoms if hasattr(g, "geoms") else [g]):
            x, y = p.exterior.xy; ax.fill(x, y, fc="#33658a", lw=0)
            for hole in p.interiors:
                x, y = hole.xy; ax.fill(x, y, fc="white", lw=0)
    def dim(r, ang, label, off=0):
        a = math.radians(ang)
        ax.annotate("", xy=(r * math.cos(a), r * math.sin(a)), xytext=(-r * math.cos(a), -r * math.sin(a)),
                    arrowprops=dict(arrowstyle="<->", lw=0.7, color="#1b4332"))
        ax.text(off, -r * 0.0 + (2 if off == 0 else 0), label, ha="center", fontsize=7.5, color="#1b4332",
                rotation=ang, rotation_mode="anchor")
    ax.annotate("", xy=(c.R_OUT, -c.R_OUT - 5), xytext=(-c.R_OUT, -c.R_OUT - 5), arrowprops=dict(arrowstyle="<->", lw=0.8))
    ax.text(0, -c.R_OUT - 9, f"Ø{2*c.R_OUT:.0f} outside", ha="center", fontsize=8)
    ax.annotate("", xy=(c.R_POOL, 0), xytext=(-c.R_POOL, 0), arrowprops=dict(arrowstyle="<->", lw=0.8, color="#1b4332"))
    ax.text(0, 1.5, f"Ø{2*c.R_POOL:.0f} pool (mug base max ~{2*c.R_POOL-3:.0f})", ha="center", fontsize=7.5, color="#1b4332")
    ax.annotate("", xy=(0, c.R_TRACK), xytext=(0, c.R_LIP), arrowprops=dict(arrowstyle="<->", lw=0.6))
    ax.text(0, -c.R_OUT - 15, f"glyph track {c.R_TRACK-c.R_LIP:.1f} wide, show glyphs up to {GW:.1f} mm wide", ha="center", fontsize=7)
    ax.set_xlim(-c.R_OUT - 4, c.R_OUT + 4); ax.set_ylim(-c.R_OUT - 18, c.R_OUT + 4)
    ax.set_title(f"Top view - 9 chevrons at 40°, 39 glyphs at {360/39:.2f}°", fontsize=9)
    # half section
    bx = fig.add_axes([0.52, 0.12, 0.46, 0.76])
    prof = np.array(c.outer_profile())
    bx.fill(prof[:, 0], prof[:, 1], fc="#c9c5bd", ec="#333", lw=0.6)
    rr = np.linspace(0, c.R_POOL, 300)
    bx.fill_between(rr, c.Z_DISC_B, c.disc_top_z(rr), color="#2a6fc9", alpha=0.75, lw=0)
    bx.fill_between(rr, c.disc_top_z(rr), c.Z_CLEAR, color="#cfe8ff", alpha=0.8, lw=0)
    kz = np.array([[c.R_POOL, c.KEY_Z0], [c.R_POOL + c.KEY_D, c.KEY_Z0], [c.R_POOL + c.KEY_D, c.KEY_Z1],
                   [c.R_POOL, c.KEY_Z1 + c.KEY_D]])
    bx.fill(kz[:, 0], kz[:, 1], color="#2a6fc9", alpha=0.75, lw=0)
    bx.text(18, 1.2, "tinted layer, ripples up", fontsize=7, ha="center", color="white")
    bx.text(18, 4.0, "clear epoxy", fontsize=7, ha="center", color="#0b3b73")
    # chevron height marker
    bx.plot([c.CHEV_TIP, c.R_TOP + c.WRAP], [c.Z_CHEV_V, c.Z_CHEV_V], color="#d9622b", lw=2)
    bx.set_aspect(3.0); bx.set_xlim(-1, c.R_OUT + 8); bx.set_ylim(-0.6, 9.2)
    bx.set_xlabel("radius (mm)", fontsize=8); bx.set_ylabel("height (mm), 3x vertical", fontsize=8)
    bx.tick_params(labelsize=7)
    for z, lab in ((c.Z_DISC_B, "tinted underside"), (c.Z_BLUE, "ripples (±%.1f)" % c.RIPPLE_A), (c.Z_CLEAR, "clear top = mug surface"),
                   (c.Z_LIP, "inner lip"), (c.Z_GLYPH, "glyph tops"), (c.Z_BAND, "outer ring"), (c.Z_CHEV_V, "chevron tops")):
        bx.axhline(z, color="#999", lw=0.3, ls="--")
        dz = {c.Z_GLYPH: 0.18, c.Z_LIP: -0.18}.get(z, 0)
        bx.text(c.R_OUT + 7.5, z + dz, f"{z:.1f}  {lab}", fontsize=6.5, va="center", ha="right")
    for r in (c.R_POOL, c.R_LIP, c.R_TRACK, c.R_GROOVE, c.R_BAND_A, c.R_BAND_B, c.R_TOP, c.R_OUT):
        bx.axvline(r, color="#bbb", lw=0.3)
        bx.text(r, -0.5, f"{r:g}", fontsize=5.5, ha="center", rotation=90, va="top")
    bx.set_title("Half section (radii and heights in mm)", fontsize=9)
    fig.savefig(fn); plt.close(fig)

def glyph_sheet(fn):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    cols, rows = 8, 5
    fig, axs = plt.subplots(rows, cols, figsize=(12, 8.2), dpi=130)
    h = 3.5                                        # half box, mm (glyph slot is about 6.3 x 6.6)
    for k, ax in enumerate(axs.flat):
        ax.set_aspect("equal"); ax.axis("off")
        if k >= 39: continue
        g = c.glyph_local(k)
        for p in (g.geoms if hasattr(g, "geoms") else [g]):
            x, y = p.exterior.xy; ax.fill(x, y, fc="#2b3133", lw=0)
            for hole in p.interiors:
                x, y = hole.xy; ax.fill(x, y, fc="white", lw=0)
        ax.add_patch(plt.Rectangle((-h - 0.6, -h - 0.6), 2 * h + 1.2, 2 * h + 1.2, fill=False, lw=0.4, ec="#bbb"))
        ax.set_xlim(-h - 0.8, h + 0.8); ax.set_ylim(-h - 0.8, h + 0.8)
        ax.set_title(c.GLYPH_NAMES[k], fontsize=8)
    fig.suptitle("Show glyphs (after SGC.Alex, Wikimedia Commons, CC BY-SA 3.0), clockwise from the top chevron. Boxes 7 mm; top faces outwards", fontsize=10)
    fig.tight_layout(rect=[0, 0, 1, 0.96]); fig.savefig(fn); plt.close(fig)

def mould_section(fn):
    """Four steps in half section: master, silicone, ring upside down on the mould with tinted poured,
    ring the right way up with clear poured."""
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axs = plt.subplots(4, 1, figsize=(10, 9.6), dpi=150)
    mp = np.array(c.master_profile())
    H = c.BASE_T + c._sil_top()
    rr = np.linspace(0, c.BOX_R, 900)
    face = c.mould_face(rr)
    sil, epo, clr, ring = "#e58fb0", "#2a6fc9", "#cfe8ff", "#c9c5bd"
    a = axs[0]; a.fill(mp[:, 0], mp[:, 1], fc=ring, ec="#333", lw=0.6)
    a.set_title("1. Print the master: ripple-floored pit, a flat step for the lip, a deeper step for the gate. Smooth and seal it", fontsize=8.5)
    a = axs[1]; a.fill(mp[:, 0], mp[:, 1], fc=ring, ec="#333", lw=0.6)
    a.fill_between(rr, H - face, H, color=sil, alpha=0.85, lw=0)
    a.text(c.BOX_R / 2, H - 1.5, "platinum silicone, about %.0f ml, to the rim" % c.silicone_ml(), fontsize=7.5, ha="center")
    a.set_title("2. Fill with silicone, cure, peel out and turn over: a rippled boss with a flat rim around it", fontsize=8.5)
    # 3: mould face up; ring upside down on it. Ring z maps to height = pad + (Z_LIP - z)
    a = axs[2]
    pad = c.SIL_MIN + c.RELIEF
    a.fill_between(rr, 0, face, color=sil, alpha=0.85, lw=0)
    rp = np.array(c.outer_profile())
    a.fill(rp[:, 0], pad + c.Z_LIP - rp[:, 1], fc=ring, ec="#333", lw=0.6)
    r2 = np.linspace(0, c.R_POOL, 300)
    a.fill_between(r2, pad + c.Z_LIP - c.disc_top_z(r2), pad + c.Z_LIP - c.Z_DISC_B, color=epo, alpha=0.75, lw=0)
    kz = np.array([[c.R_POOL, c.KEY_Z0], [c.R_POOL + c.KEY_D, c.KEY_Z0], [c.R_POOL + c.KEY_D, c.KEY_Z1],
                   [c.R_POOL, c.KEY_Z1 + c.KEY_D]])
    a.fill(kz[:, 0], pad + c.Z_LIP - kz[:, 1], color=epo, alpha=0.75, lw=0)
    a.text(18, pad + c.Z_LIP - 1.45, "tinted epoxy, %.0f ml" % c.disc_volume_ml(), fontsize=7.5, ha="center", color="white")
    a.text(c.R_POOL + 9, 5.0, "painted ring,\nupside down", fontsize=7, ha="left")
    a.set_title("3. Lay the painted ring upside down on the mould, lip on the rim. Pour tinted epoxy in from the open back", fontsize=8.5)
    a = axs[3]
    a.fill(rp[:, 0], rp[:, 1], fc=ring, ec="#333", lw=0.6)
    a.fill_between(r2, c.Z_DISC_B, c.disc_top_z(r2), color=epo, alpha=0.75, lw=0)
    a.fill(kz[:, 0], kz[:, 1], color=epo, alpha=0.75, lw=0)
    a.fill_between(r2, c.disc_top_z(r2), c.Z_CLEAR, color=clr, alpha=0.9, lw=0)
    a.text(18, 4.95, "clear epoxy, %.0f ml, flat for the mug" % c.clear_volume_ml(), fontsize=7.5, ha="center")
    a.set_title("4. Lift it off and turn it over: ripples on top, locked into the ring. Pour clear over them", fontsize=8.5)
    for a in axs:
        a.set_aspect(2.5); a.set_xlim(-1, c.BOX_R + c.BOX_WALL + 1); a.tick_params(labelsize=6)
        a.set_ylabel("mm (2.5x vert.)", fontsize=6.5)
    axs[0].set_ylim(-0.5, H + 1); axs[1].set_ylim(-0.5, H + 1); axs[2].set_ylim(-0.5, pad + c.Z_LIP + 2.5)
    axs[3].set_ylim(-0.5, 8.5)
    axs[3].set_xlabel("radius from centre (mm)", fontsize=7)
    fig.tight_layout(); fig.savefig(fn); plt.close(fig)

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(here, "previews"); os.makedirs(out, exist_ok=True)
    render(True, scale_out=0.5).save(os.path.join(out, "preview_finished.png"))
    render(False, scale_out=0.5).save(os.path.join(out, "preview_printed.png"))
    # detail: top chevron region
    cx0, cy0 = int((HALF - 22) / PX), int((HALF - c.R_OUT - 2) / PX)
    render(True, crop=(cx0, cy0, cx0 + int(44 / PX), cy0 + int(24 / PX))).save(os.path.join(out, "preview_detail.png"))
    drawing(os.path.join(out, "drawing_dimensions.png"))
    glyph_sheet(os.path.join(out, "glyph_sheet.png"))
    mould_section(os.path.join(out, "mould_section.png"))
    print("previews written to", out)
