#!/usr/bin/env python3
"""
Previews for the poker chip coaster (poker_chip.py), drawn from the same parameters and shapes.

  previews/chip_finished.png     top view, painted, wavelets ripples in pearl/blue mica under clear
  previews/chip_printed.png      top view, bare print in grey filament
  previews/chip_drawing.png      top view and half section with dimensions, beside the v4 coaster
  previews/chip_mould_section.png the four casting steps in half section (same as v4, smaller)
  _parts/chip_pool.png           the pool on its own, a texture for render_chip.js
Run after poker_chip.py:  python3 render_chip.py
"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter
_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
import poker_chip as p
import render as rd                       # colours and shading from the v4 previews

PX = 0.05
HALF = p.R_OUT + 3.0
N = int(round(2 * HALF / PX))
COL = dict(rd.COL, spot="#c4501f", spot_dk="#8a3212", stripe="#aeb4b6", lens="#ffb04a")
rgb = rd.rgb
BG, POOL, BODY, TRACK, GLYPH, SPOT, STRIPE, FRAME, LENS = range(9)

def grid():
    ax = (np.arange(N) + 0.5) * PX - HALF
    X, Y = np.meshgrid(ax, -ax)
    return X, Y, np.hypot(X, Y)

def raster(geom):
    img = Image.new("L", (N, N), 0); d = ImageDraw.Draw(img)
    tf = lambda pts: [((x + HALF) / PX, (HALF - y) / PX) for x, y in pts]
    for q in (geom.geoms if hasattr(geom, "geoms") else [geom]):
        d.polygon(tf(q.exterior.coords), fill=255)
        for h in q.interiors: d.polygon(tf(h.coords), fill=0)
    return np.asarray(img) > 127

def table(X, Y):
    rng = np.random.default_rng(3)
    n = gaussian_filter(rng.standard_normal(X.shape), (0.4 / PX, 6 / PX)); n /= np.abs(n).max()
    g = 0.5 + 0.5 * np.sin(Y * 1.9 + 9 * n + 0.15 * X)
    return rgb(COL["table"]) * (1 - 0.45 * g[..., None]) + rgb(COL["table_dk"]) * 0.45 * g[..., None]

def maps():
    X, Y, R = grid()
    Z = np.zeros_like(R); M = np.full(R.shape, BG, np.int8)
    k = R < p.R_OUT; Z[k] = p.Z_FACE; M[k] = BODY
    k = (R > p.R_OUT - p.EDGE_TOP) & (R < p.R_OUT); Z[k] = p.Z_FACE - (R[k] - (p.R_OUT - p.EDGE_TOP))
    k = (R >= p.R_LIP) & (R < p.R_TRACK); Z[k] = p.Z_TRACK; M[k] = TRACK
    k = (R >= p.R_POOL) & (R < p.R_POOL + p.LIP_CH); Z[k] = p.Z_FACE - p.LIP_CH + (R[k] - p.R_POOL)
    k = R < p.R_POOL; Z[k] = p.Z_CLEAR; M[k] = POOL
    inside = R < p.R_OUT
    for i, a in enumerate(p.glyph_angles()):
        k = raster(p.glyph_shape(i, a)); Z[k] = p.Z_FACE; M[k] = GLYPH
    for s in p.stripe_shapes():
        k = raster(s) & inside; Z[k] = np.minimum(Z[k], p.Z_FACE - p.STRIPE_D); M[k] = STRIPE
    for a in p.spot_angles():
        k = raster(p.spot_shape(a)) & inside
        Z[k] = np.minimum(Z[k], p.Z_FACE - p.SPOT_D); M[k] = SPOT
        f, l = p.chevron_parts(a)
        kf = raster(f) & inside; Z[kf] = np.minimum(p.Z_FACE, Z[kf] + p.SPOT_D); M[kf] = FRAME
        kl = raster(l) & inside & ~kf; Z[kl] = p.Z_LENS; M[kl] = LENS
    return X, Y, R, Z, M

def pool_rgb(X, Y, R):
    import ripple_variants as rv
    top, _ = p.wavelets_top()
    col = rv.pearl_pool(top(X, Y), X, Y, R, PX)
    return 0.93 * col + 0.07 * table(X, Y)            # a little of the table shows through

def render(finished=True):
    X, Y, R, Z, M = maps()
    lam, spec, _ = rd.shade(Z)
    cav = Z - gaussian_filter(Z, 0.6 / PX)
    if finished:
        base = np.zeros(Z.shape + (3,)); base[:] = rgb(COL["gate"])
        base[M == TRACK] = rgb(COL["gate_dk"])
        base[M == STRIPE] = rgb(COL["stripe"])
        base[M == FRAME] = rgb(COL["chev"])
        sp = M == SPOT
        base[sp] = rgb(COL["spot"])
        rng = np.random.default_rng(7)
        mott = gaussian_filter(rng.standard_normal(Z.shape), 1.2 / PX); mott /= np.abs(mott).max()
        base *= (1 + 0.10 * mott)[..., None]
        w = np.clip(-cav / 0.25, 0, 1)[..., None]
        dry = np.clip(cav / 0.18, 0, 1)[..., None] * 0.75
        dry[(M == SPOT) | (M == STRIPE) | (M == LENS)] = 0
        base = base * (1 - 0.6 * w) + rgb(COL["wash"]) * 0.6 * w
        base = base * (1 - dry) + rgb(COL["dry"]) * dry
        base[M == GLYPH] = rgb(COL["dry"]) * (1 + 0.08 * mott[M == GLYPH])[..., None]
        for a in p.spot_angles():                         # lens glow, hot towards the tip
            u = X * math.cos(a) + Y * math.sin(a); v = X * math.sin(a) - Y * math.cos(a)
            lo, lw, lt = p.LENS
            glow = np.exp(-((u - (lt + 0.5 * (lo - lt))) ** 2 + (v * 1.6) ** 2) / 0.9)
            colv = rgb(rd.COL["lens_dk"]) * (1 - glow[..., None]) + rgb(rd.COL["lens"]) * glow[..., None]
            colv = colv * (1 - 0.6 * glow[..., None] ** 3) + rgb(rd.COL["lens_hot"]) * 0.6 * glow[..., None] ** 3
            k = (M == LENS) & (np.abs(u - (lo + lt) / 2) < 3)
            base[k] = colv[k]
        img = base * (0.35 + 0.75 * lam[..., None]) + 0.18 * spec[..., None]
        k = M == LENS
        img[k] = base[k] * (0.8 + 0.3 * lam[k][..., None]) + 0.3 * spec[k][..., None]
        k = M == POOL
        img[k] = pool_rgb(X, Y, R)[k]
    else:
        img = rgb(COL["printed"]) * (0.3 + 0.8 * lam[..., None]) + 0.12 * spec[..., None]
        k = M == POOL; img[k] = table(X, Y)[k] * 0.9
    sh = gaussian_filter((R < p.R_OUT + 0.3).astype(float), 2.0 / PX)
    sh = np.roll(np.roll(sh, int(2.0 / PX), 0), int(1.5 / PX), 1)
    bg = table(X, Y) * (1 - 0.35 * sh[..., None])
    img[M == BG] = bg[M == BG]
    return Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))

def pool_texture(fn, n=1400):
    ax = (np.arange(n) + 0.5) / n * 2 * p.R_POOL - p.R_POOL
    X, Y = np.meshgrid(ax, -ax); R = np.hypot(X, Y)
    import ripple_variants as rv
    top, _ = p.wavelets_top()
    col = rv.pearl_pool(top(X, Y), X, Y, R, 2 * p.R_POOL / n)
    Image.fromarray((np.clip(col, 0, 1) * 255).astype(np.uint8)).save(fn)

def drawing(fn):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import sg1_coaster as v4
    fig = plt.figure(figsize=(11, 6.2), dpi=150)
    ax = fig.add_axes([0.02, 0.06, 0.45, 0.88]); ax.set_aspect("equal"); ax.axis("off")
    t = np.linspace(0, 2 * np.pi, 400)
    ax.plot(v4.R_OUT * np.cos(t), v4.R_OUT * np.sin(t), "--", color="#999", lw=0.7)
    ax.text(0, v4.R_OUT + 1.2, "v4 coaster, Ø116", ha="center", fontsize=7, color="#888")
    for r in (p.R_OUT, p.R_RING, p.R_TRACK, p.R_LIP, p.R_POOL):
        ax.plot(r * np.cos(t), r * np.sin(t), "-", color="#333", lw=0.7)
    for a in p.spot_angles():
        s = p.spot_shape(a).intersection(p.Polygon([(p.R_OUT * math.cos(u), p.R_OUT * math.sin(u)) for u in t]))
        x, y = s.exterior.xy; ax.fill(x, y, fc="#d9622b", ec="#333", lw=0.4, alpha=0.8)
        for q in p.chevron_parts(a):
            for qq in (q.geoms if hasattr(q, "geoms") else [q]):
                x, y = qq.exterior.xy; ax.fill(x, y, fc="#56595a", lw=0)
    for s in p.stripe_shapes():
        s = s.intersection(p.Polygon([(p.R_OUT * math.cos(u), p.R_OUT * math.sin(u)) for u in t]))
        x, y = s.exterior.xy; ax.fill(x, y, fc="#aeb4b6", ec="#333", lw=0.3)
    for i, a in enumerate(p.glyph_angles()):
        gs = p.glyph_shape(i, a)
        for q in (gs.geoms if hasattr(gs, "geoms") else [gs]):
            x, y = q.exterior.xy; ax.fill(x, y, fc="#33658a", lw=0)
            for h in q.interiors:
                x, y = h.xy; ax.fill(x, y, fc="white", lw=0)
    ax.annotate("", xy=(p.R_OUT, -p.R_OUT - 5), xytext=(-p.R_OUT, -p.R_OUT - 5), arrowprops=dict(arrowstyle="<->", lw=0.8))
    ax.text(0, -p.R_OUT - 9, f"Ø{2*p.R_OUT:.0f} outside, {p.Z_FACE} thick", ha="center", fontsize=8)
    ax.annotate("", xy=(p.R_POOL, 0), xytext=(-p.R_POOL, 0), arrowprops=dict(arrowstyle="<->", lw=0.8, color="#1b4332"))
    ax.text(0, 1.5, f"Ø{2*p.R_POOL:.0f} window", ha="center", fontsize=7.5, color="#1b4332")
    ax.text(0, -p.R_OUT - 14, "9 edge spots (chevrons) at 40°, 2 stripes between each, 39 glyphs", ha="center", fontsize=7)
    ax.set_xlim(-v4.R_OUT - 2, v4.R_OUT + 2); ax.set_ylim(-v4.R_OUT - 2, v4.R_OUT + 4)
    ax.set_title("Top view, poker chip coaster (dashed: v4 coaster)", fontsize=9)
    bx = fig.add_axes([0.52, 0.12, 0.46, 0.76])
    prof = np.array(p.outer_profile())
    bx.fill(prof[:, 0], prof[:, 1], fc="#c9c5bd", ec="#333", lw=0.6)
    top, _ = p.wavelets_top()
    rr = np.linspace(0, p.R_POOL, 400)
    zt = top(rr, np.zeros_like(rr))
    bx.fill_between(rr, p.Z_DISC_B, zt, color="#5f86c4", alpha=0.85, lw=0)
    bx.fill_between(rr, zt, p.Z_CLEAR, color="#cfe8ff", alpha=0.8, lw=0)
    kz = np.array([[p.R_POOL, p.KEY_Z0], [p.R_POOL + p.KEY_D, p.KEY_Z0], [p.R_POOL + p.KEY_D, p.KEY_Z1],
                   [p.R_POOL, p.KEY_Z1 + p.KEY_D]])
    bx.fill(kz[:, 0], kz[:, 1], color="#5f86c4", alpha=0.85, lw=0)
    # spot recess on the face and down the side, shown dashed
    sx = [p.SPOT_R0, p.SPOT_R0, p.R_OUT - p.EDGE_TOP - 0.3, p.R_OUT - p.SPOT_D, p.R_OUT - p.SPOT_D]
    sz = [p.Z_FACE, p.Z_FACE - p.SPOT_D, p.Z_FACE - p.SPOT_D, p.Z_FACE - p.EDGE_TOP, 0]
    bx.plot(sx, sz, "--", color="#d9622b", lw=1.2)
    bx.text(16, 1.3, "tinted, wavelets on top", fontsize=7, ha="center", color="white")
    bx.text(16, 3.9, "clear epoxy", fontsize=7, ha="center", color="#0b3b73")
    bx.text(p.SPOT_R0 - 0.5, p.Z_FACE + 0.35, "edge spot", fontsize=6.5, color="#d9622b")
    bx.set_aspect(3.0); bx.set_xlim(-1, p.R_OUT + 9); bx.set_ylim(-0.6, 7.2)
    bx.set_xlabel("radius (mm)", fontsize=8); bx.set_ylabel("height (mm), 3x vertical", fontsize=8)
    bx.tick_params(labelsize=7)
    for z, lab in ((p.Z_DISC_B, "tinted underside"), (p.Z_RIP, "ripples, 2.0 to 3.2"), (p.Z_CLEAR, "clear top"),
                   (p.Z_TRACK, "glyph track"), (p.Z_FACE, "chip face = glyph tops")):
        bx.axhline(z, color="#999", lw=0.3, ls="--")
        bx.text(p.R_OUT + 8.5, z + {p.Z_FACE: 0.15, p.Z_TRACK: 0.12, p.Z_CLEAR: -0.18}.get(z, 0), f"{z:.1f}  {lab}",
                fontsize=6.5, va="center", ha="right")
    for r in (p.R_POOL, p.R_LIP, p.R_TRACK, p.R_RING, p.R_OUT):
        bx.axvline(r, color="#bbb", lw=0.3)
        bx.text(r, -0.5, f"{r:g}", fontsize=5.5, ha="center", rotation=90, va="top")
    bx.set_title("Half section (mm). Resin heights are v4's", fontsize=9)
    fig.savefig(fn); plt.close(fig)

def mould_section(fn):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    top, rv = p.wavelets_top()
    mm, H = rv.build_master(top)
    rr = np.linspace(0, p.BOX_R, 1200)
    pad = p.SIL_MIN + p.RELIEF
    zt = top(np.minimum(rr, p.R_POOL), np.zeros_like(rr))
    face = np.where(rr < p.R_POOL + p.BOSS_FIT, pad + p.Z_LIP - zt, np.where(rr < p.R_LIP + 0.3, pad, p.SIL_MIN))
    sil, epo, clr, ring = "#e58fb0", "#5f86c4", "#cfe8ff", "#c9c5bd"
    fig, axs = plt.subplots(4, 1, figsize=(10, 9.6), dpi=150)
    for a in axs[:2]:
        a.fill_between(rr, 0, H - face, color=ring, ec="#333", lw=0.6)
        a.fill_between([p.BOX_R, p.BOX_R + p.BOX_WALL], 0, H, color=ring, ec="#333", lw=0.6)
    axs[0].set_title("1. Print the master (wavelets pit, a flat step for the lip, a 1 mm lower step for the face). Smooth and seal it", fontsize=8.5)
    axs[1].fill_between(rr, H - face, H, color=sil, alpha=0.85, lw=0)
    axs[1].set_title("2. Fill with silicone to the rim, cure, peel out and turn over: a rippled boss with a flat rim round it", fontsize=8.5)
    a = axs[2]
    a.fill_between(rr, 0, face, color=sil, alpha=0.85, lw=0)
    prof = np.array(p.outer_profile())
    a.fill(prof[:, 0], pad + p.Z_LIP - prof[:, 1], fc=ring, ec="#333", lw=0.6)
    r2 = rr[rr <= p.R_POOL]
    a.fill_between(r2, pad + p.Z_LIP - zt[:len(r2)], pad + p.Z_LIP - p.Z_DISC_B, color=epo, alpha=0.85, lw=0)
    a.text(16, pad + p.Z_LIP - 1.3, "tinted epoxy", fontsize=7.5, ha="center", color="white")
    a.text(p.R_POOL + 3, pad + p.Z_LIP + 0.8, "painted chip, upside down; the lip seals on the flat rim", fontsize=7)
    a.set_title("3. Lay the painted chip face down on the mould. Pour tinted epoxy into the open back, level with the underside", fontsize=8.5)
    a = axs[3]
    a.fill(prof[:, 0], prof[:, 1], fc=ring, ec="#333", lw=0.6)
    a.fill_between(r2, p.Z_DISC_B, zt[:len(r2)], color=epo, alpha=0.85, lw=0)
    a.fill_between(r2, zt[:len(r2)], p.Z_CLEAR, color=clr, alpha=0.9, lw=0)
    a.text(16, 3.9, "clear epoxy, flat, 1 mm below the face", fontsize=7.5, ha="center", color="#0b3b73")
    a.set_title("4. Demould, turn the right way up and pour clear over the ripples to 4.6 mm", fontsize=8.5)
    for a in axs:
        a.set_aspect(2.0); a.set_xlim(-1, p.BOX_R + 3); a.set_ylim(-0.5, max(H, pad + p.Z_LIP) + 1.5)
        a.tick_params(labelsize=6)
    fig.tight_layout(); fig.savefig(fn); plt.close(fig)

if __name__ == "__main__":
    out = os.path.join(_HERE, "previews")
    os.makedirs(os.path.join(_HERE, "_parts"), exist_ok=True)
    full = render(True); full.resize((full.width // 2, full.height // 2), Image.LANCZOS).save(os.path.join(out, "chip_finished.png"))
    pr = render(False); pr.resize((pr.width // 2, pr.height // 2), Image.LANCZOS).save(os.path.join(out, "chip_printed.png"))
    drawing(os.path.join(out, "chip_drawing.png"))
    mould_section(os.path.join(out, "chip_mould_section.png"))
    pool_texture(os.path.join(_HERE, "_parts", "chip_pool.png"))
    print("previews written")
