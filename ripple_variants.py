#!/usr/bin/env python3
"""
Ripple variants for the mould master, beside the even concentric rings in sg1_coaster.py.

show      uneven ripples like the event horizon in the show:
            - spacing widens outwards and wanders (each ring a little closer or further than the last)
            - one main centre a little off the middle, plus three weaker off-centre sources that interfere with it
            - the rings wobble (no ring is a true circle) and their height varies around each ring
            - the effect fades a little towards the wall, so the edge still covers the locking groove

wavelets  an even field of small waves over the whole surface, no centre: many short wavelets
          moving roughly one way, like a pool ruffled by a light breeze. Same height everywhere
          except the fade at the wall.

The ring (sg1_coaster.stl), the mould's lip seat, relief, pouring box and the build steps are
unchanged; only the rippled end of the boss differs. Same limits as v4: tinted layer from 0.3 mm,
averaging 2.6 mm, peaks no higher than 3.2 mm so at least 1.4 mm of clear covers them, clear top flat at 4.6 mm.

Outputs, for each variant NAME:
  mould_master_NAME.stl, mould_master_NAME.3mf   the master for this variant
  volumes_NAME.txt                               its epoxy and silicone volumes
  previews/preview_finished_NAME.png             finished coaster, pearl/blue mica ripple layer
and previews/ripples_compare.png: the even v4 ripples beside both variants.
Run:  python3 ripple_variants.py [NAME ...]   (needs numpy, shapely, manifold3d, scipy, pillow, matplotlib)
"""
import math, os, sys
import numpy as np
from manifold3d import Manifold, Mesh

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
import sg1_coaster as c

# ============================ PARAMETERS (mm) ============================
SEED      = 39           # change for a different (equally valid) ripple pattern
PEAK      = 0.6          # highest crest above the 2.6 mm mean (so clear over the peaks is >= 1.4 mm)
TROUGH    = 0.9          # deepest trough below the mean (tinted layer stays >= 1.4 mm thick)
EDGE_KEEP = 0.4          # ripple height kept right at the wall (fades over the outer EDGE_W)
EDGE_W    = 6.0
WARP      = 1.3          # how far (mm) the rings wobble off true circles
# --- show
# Sources: centre x, y; relative height; fade length; spacing at the source and 40 mm away
SOURCES = [
    ( 2.5, -1.8, 1.00, 34.0, 3.6, 6.8),   # main, a little off centre
    (-17., 12.0, 0.42, 13.0, 3.0, 4.6),
    ( 18., 15.0, 0.32, 11.0, 3.2, 4.8),
    ( 9.0, -24., 0.28, 12.0, 2.8, 4.4),
]
# --- wavelets
WL_SEED   = 7
WL_N      = 28           # wavelets summed
WL_LAMBDA = (3.4, 4.6)   # their wavelengths, mm
WL_DIR    = 20.0         # crests run across this direction (deg from +x), like a light breeze
WL_SPREAD = 25.0         # +/- spread of the wavelets' directions, deg (180 = no direction at all)
WL_WARP   = 0.8          # mm of wander, so the pattern never repeats exactly
N_ANG, DR = 600, 0.2     # mesh of the rippled boss end: points around, radial step
# ========================================================================

_rng = np.random.default_rng(SEED)

def _noise_terms(n, lmin, lmax):
    """n random plane waves: (kx, ky, phase). Sum of a few gives smooth, repeatable noise."""
    th = _rng.uniform(0, 2 * np.pi, n); lam = _rng.uniform(lmin, lmax, n)
    k = 2 * np.pi / lam
    return np.stack([k * np.cos(th), k * np.sin(th), _rng.uniform(0, 2 * np.pi, n)], 1)

_WX, _WY = _noise_terms(4, 16, 34), _noise_terms(4, 16, 34)     # ring wobble
_PH = [_noise_terms(3, 12, 28) for _ in SOURCES]                 # uneven spacing per source
_AM = _noise_terms(4, 14, 30)                                   # height varies around a ring
_SW = _noise_terms(3, 30, 60)                                   # slow swell

def _noise(T, x, y):
    return sum(np.cos(kx * x + ky * y + p) for kx, ky, p in T) / math.sqrt(len(T) / 2)

def _edge(x, y, h):
    """Fade towards the wall, keeping EDGE_KEEP of the height right at it."""
    t = np.clip((c.R_POOL - np.hypot(x, y)) / EDGE_W, 0, 1)
    return h * (EDGE_KEEP + (1 - EDGE_KEEP) * (3 * t ** 2 - 2 * t ** 3))

def raw_show(x, y):
    x = np.asarray(x, float); y = np.asarray(y, float)
    xs = x + WARP * _noise(_WX, x, y); ys = y + WARP * _noise(_WY, x, y)
    h = np.zeros(np.broadcast(xs, ys).shape)
    for (x0, y0, a, dec, l0, l1), ph in zip(SOURCES, _PH):
        d = np.hypot(xs - x0, ys - y0)
        g = (l1 - l0) / 40.0                                    # spacing grows linearly with distance
        phase = 2 * np.pi * np.log1p(g * d / l0) / g + 0.9 * _noise(ph, x, y)
        env = np.exp(-d / dec) * (1 - np.exp(-(d / 2.5) ** 2) * 0.5)   # soften the very centre
        h += a * env * np.cos(phase)
    h *= 1 + 0.35 * _noise(_AM, x, y)
    h += 0.08 * _noise(_SW, x, y)
    return _edge(x, y, h)

_wrng = np.random.default_rng(WL_SEED)
_th = np.radians(WL_DIR) + np.radians(WL_SPREAD) * _wrng.uniform(-1, 1, WL_N) + np.pi * _wrng.integers(0, 2, WL_N)
_lam = _wrng.uniform(*WL_LAMBDA, WL_N)
_WL = np.stack([2 * np.pi / _lam * np.cos(_th), 2 * np.pi / _lam * np.sin(_th),
                _wrng.uniform(0, 2 * np.pi, WL_N), _wrng.uniform(0.6, 1.0, WL_N)], 1)
_WLX = np.stack([_wrng.uniform(-.35, .35, 3), _wrng.uniform(-.35, .35, 3), _wrng.uniform(0, 6.3, 3)], 1)
_WLY = np.stack([_wrng.uniform(-.35, .35, 3), _wrng.uniform(-.35, .35, 3), _wrng.uniform(0, 6.3, 3)], 1)

def raw_wavelets(x, y):
    x = np.asarray(x, float); y = np.asarray(y, float)
    xs = x + WL_WARP * _noise(_WLX, x, y); ys = y + WL_WARP * _noise(_WLY, x, y)
    h = np.zeros(np.broadcast(xs, ys).shape)
    for kx, ky, p, a in _WL:
        h += a * np.cos(kx * xs + ky * ys + p)
    return _edge(x, y, h)

def _calibrate(raw):
    """Scale crests and troughs separately so the area mean sits on Z_RIP and the limits hold."""
    ax = np.arange(-c.R_POOL, c.R_POOL + 1e-9, 0.1)
    X, Y = np.meshgrid(ax, ax); k = np.hypot(X, Y) <= c.R_POOL
    h = raw(X[k], Y[k])
    sp, sn = PEAK / h.max(), TROUGH / -h.min()
    for _ in range(50):                       # zero area mean: shrink the larger side
        hh = np.where(h > 0, h * sp, h * sn); m = hh.mean()
        if abs(m) < 1e-5: break
        if m > 0: sp *= 1 - m / (hh[hh > 0].sum() / hh.size)
        else:     sn *= 1 + m / (-hh[hh < 0].sum() / hh.size)
    return sp, sn

def _top(raw):
    sp, sn = _calibrate(raw)
    def top_z(x, y):
        """Height of the tinted layer's rippled top in the ring (z = 0 is the ring bottom)."""
        h = raw(x, y)
        return c.Z_RIP + np.where(h > 0, h * sp, h * sn)
    return top_z

VARIANTS = {
    "show":     ("Show-style: uneven, off-centre, wobbly", raw_show),
    "wavelets": ("Even field of small waves", raw_wavelets),
}
_TOPS = {}
def top_of(name):
    if name not in _TOPS: _TOPS[name] = _top(VARIANTS[name][1])
    return _TOPS[name]

# ---------------------------------------------------------------- master
def _grid_stats(top):
    ax = np.arange(-c.R_POOL, c.R_POOL + 1e-9, 0.1)
    X, Y = np.meshgrid(ax, ax); k = np.hypot(X, Y) <= c.R_POOL
    z = top(X[k], Y[k])
    return z, 0.01           # heights, cell area mm2

def _wall_min(top):
    a = np.linspace(0, 2 * np.pi, 2000, endpoint=False)
    return float(top(c.R_POOL * np.cos(a), c.R_POOL * np.sin(a)).min())

def build_master(top):
    """v4 master with the boss pit floored by the surface top(x, y) instead of the even ripples."""
    z, _ = _grid_stats(top)
    zmin = min(float(z.min()), _wall_min(top))
    pad = c.SIL_MIN + c.RELIEF
    sil_top = pad + c.Z_LIP - zmin + 0.1
    H = c.BASE_T + sil_top
    rb = c.R_POOL + c.BOSS_FIT
    floor = c.BASE_T - 0.3
    prof = [(0.0, 0.0), (c.BOX_R + c.BOX_WALL, 0.0), (c.BOX_R + c.BOX_WALL, H), (c.BOX_R, H),
            (c.BOX_R, H - c.SIL_MIN), (c.R_LIP + 0.3, H - c.SIL_MIN), (c.R_LIP + 0.3, H - pad),
            (rb, H - pad), (rb, floor), (0.0, floor)]
    body = c.revolve(prof)
    # Plug: polar height field, a little wider than the pit so its side is buried in the pad step
    # (no coincident walls). Master height under the boss = H - pad - (Z_LIP - top).
    rp = rb + 0.4
    rr = np.append(np.arange(DR, rp, DR), rp)
    th = np.linspace(0, 2 * np.pi, N_ANG, endpoint=False)
    Rg, Tg = np.meshgrid(rr, th, indexing="ij")
    Xg, Yg = Rg * np.cos(Tg), Rg * np.sin(Tg)
    Zg = H - pad - c.Z_LIP + top(np.clip(Rg, 0, c.R_POOL) * np.cos(Tg), np.clip(Rg, 0, c.R_POOL) * np.sin(Tg))
    zc = H - pad - c.Z_LIP + float(top(0.0, 0.0))
    zb = floor - 0.3
    nr = len(rr)
    top = np.column_stack([Xg.ravel(), Yg.ravel(), Zg.ravel()])          # index i*N_ANG + j
    V = np.vstack([[[0, 0, zc]], top, np.column_stack([Xg[-1], Yg[-1], np.full(N_ANG, zb)]), [[0, 0, zb]]])
    T0 = 1; B0 = 1 + nr * N_ANG; BC = B0 + N_ANG
    idx = lambda i, j: T0 + i * N_ANG + (j % N_ANG)
    tris = []
    j = np.arange(N_ANG)
    tris.append(np.column_stack([np.zeros(N_ANG, int), idx(0, j), idx(0, j + 1)]))      # centre fan
    for i in range(nr - 1):
        a, b, cc, d = idx(i, j), idx(i, j + 1), idx(i + 1, j), idx(i + 1, j + 1)
        tris.append(np.column_stack([a, cc, d])); tris.append(np.column_stack([a, d, b]))
    o, on = idx(nr - 1, j), idx(nr - 1, j + 1)
    bo, bon = B0 + j, B0 + (j + 1) % N_ANG
    tris.append(np.column_stack([o, bo, bon])); tris.append(np.column_stack([o, bon, on]))   # side
    tris.append(np.column_stack([np.full(N_ANG, BC), bon, bo]))                             # bottom
    F = np.vstack(tris).astype(np.uint32)
    plug = Manifold(Mesh(vert_properties=V.astype(np.float32), tri_verts=F))
    assert plug.status().name == "NoError", plug.status()
    assert plug.volume() > 0, "plug inside out"
    return body + plug, H

# ---------------------------------------------------------------- volumes
def volumes(top):
    z, da = _grid_stats(top)
    key = math.pi * ((c.R_POOL + c.KEY_D) ** 2 - c.R_POOL ** 2) * (c.KEY_Z1 - c.KEY_Z0 + c.KEY_D / 2)
    tinted = (float(((z - c.Z_DISC_B) * da).sum()) + key) / 1000.0
    clear = float(((c.Z_CLEAR - z) * da).sum()) / 1000.0
    return z, tinted, clear

# ---------------------------------------------------------------- previews
PEARL = ("#5f86c4", "#b9d2f2", "#c8b8ec")   # mica body, sheen, violet flop (pearl/blue mica)

def pearl_pool(Zt, X, Y, R, PX):
    """Pool seen from above: clear epoxy over a pearl/blue mica layer whose top is Zt. Mica flakes
    lie along the surface, so the ripples show as sheen that changes with the slope, not as depth of colour."""
    import render as rd
    gy, gx = np.gradient(Zt, PX)
    n = np.dstack([-gx, gy, np.ones_like(Zt)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    L = np.array([-0.55, 0.6, 0.58]); L /= np.linalg.norm(L)
    Hh = L + np.array([0, 0, 1.0]); Hh /= np.linalg.norm(Hh)
    lam = np.clip((n * L).sum(2), 0, 1)
    nh = np.clip((n * Hh).sum(2), 0, 1)
    tilt = 1 - n[..., 2]                                  # 0 flat, grows on steep flanks
    body, sheen, flop = (rd.rgb(h) for h in PEARL)
    col = body * (0.40 + 0.55 * lam[..., None])
    col += sheen * (0.55 * nh[..., None] ** 14)           # broad pearly highlight
    f = np.clip(tilt / 0.06, 0, 1)[..., None]             # colour flop on the flanks
    col = col * (1 - 0.35 * f) + flop * 0.35 * f * (0.5 + 0.5 * lam[..., None])
    col = 0.95 * col + 0.05 * rd.table(X, Y) if X.shape == (rd.N, rd.N) else col
    refl = np.exp(-(((X + 14) * 0.7 + (Y - 16)) ** 2) / 260) * np.exp(-((X + 14) - (Y - 16)) ** 2 / 2600)
    col += 0.22 * refl[..., None]                         # glossy flat clear top
    col *= (0.82 + 0.18 * np.clip((c.R_POOL - R) / 3, 0, 1))[..., None]
    return np.clip(col, 0, 1)

def previews(names):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from PIL import Image
    import render as rd
    out = os.path.join(_HERE, "previews")
    X, Y, R = rd.grid()
    k = R < c.R_POOL
    base = np.asarray(rd.render(True)).astype(float) / 255
    for name in names:        # full coaster, finished, with this variant in pearl/blue mica
        img = base.copy()
        img[k] = pearl_pool(top_of(name)(X, Y), X, Y, R, rd.PX)[k]
        full = Image.fromarray((img * 255).astype(np.uint8))
        full.resize((full.width // 2, full.height // 2), Image.LANCZOS).save(os.path.join(out, f"preview_finished_{name}.png"))
    # comparison: even v4 ripples beside every variant
    s = slice(int((rd.HALF - c.R_POOL - 1) / rd.PX), int((rd.HALF + c.R_POOL + 1) / rd.PX))
    bg = rd.rgb(rd.COL["bg"])
    def crop(Z):
        p = pearl_pool(Z, X, Y, R, rd.PX); p[R >= c.R_POOL] = bg; return p[s, s]
    cols = [("v4: even concentric ripples", lambda x, y: c.disc_top_z(np.hypot(x, y)))]
    cols += [(VARIANTS[n][0], top_of(n)) for n in VARIANTS]
    nc = len(cols)
    fig = plt.figure(figsize=(5.4 * nc, 7.6), dpi=150)
    gsp = fig.add_gridspec(2, nc, height_ratios=[3.2, 1])
    ext = [-c.R_POOL - 1, c.R_POOL + 1, -c.R_POOL - 1, c.R_POOL + 1]
    xx = np.linspace(-c.R_POOL, c.R_POOL, 1600)
    for col, (name, top) in enumerate(cols):
        a = fig.add_subplot(gsp[0, col]); a.imshow(crop(top(X, Y)), extent=ext); a.set_axis_off()
        a.set_title(name, fontsize=9)
        a.axhline(0, color="w", lw=0.5, ls=":", alpha=0.7)
        b = fig.add_subplot(gsp[1, col])
        zz = top(xx, np.zeros_like(xx))
        b.fill_between(xx, c.Z_DISC_B, zz, color="#6f93cf", lw=0)
        b.fill_between(xx, zz, c.Z_CLEAR, color="#dcecff", lw=0)
        for zl, lab in ((c.Z_CLEAR, "clear top 4.6"), (c.Z_RIP + c.RIPPLE_A, "peak limit 3.2"), (c.Z_RIP, "mean 2.6")):
            b.axhline(zl, color="#333", lw=0.5, ls="--"); b.text(c.R_POOL + 0.5, zl, lab, fontsize=5.5, va="center")
        b.set_xlim(-c.R_POOL, c.R_POOL + 13); b.set_ylim(0, 5.2); b.tick_params(labelsize=6)
        b.set_title("Section along the dotted line (mm, 4x vertical)", fontsize=7.5)
        b.set_aspect(4)
    fig.suptitle("Ripple layer in pearl/blue mica under clear epoxy, seen from above", fontsize=10)
    fig.tight_layout(); fig.savefig(os.path.join(out, "ripples_compare.png")); plt.close(fig)
    print("previews written to", out)

def make(name):
    from bambu3mf import write_bambu_project
    label, _ = VARIANTS[name]
    top = top_of(name)
    m, H = build_master(top)
    assert m.status().name == "NoError", m.status()
    V, F = c.mesh_arrays(m)
    c.write_stl(os.path.join(_HERE, f"mould_master_{name}.stl"), V, F)
    V0 = V - V.min(0); ms = V0.max(0)[0]; mc = (c.BED - ms) / 2
    write_bambu_project(os.path.join(_HERE, f"mould_master_{name}.3mf"),
                        [(f"Mould master ({name})", [(f"Mould master {name}", V0, F, (mc, mc))])],
                        title=f"Stargate coaster mould master, {label}")
    z, tinted, clear = volumes(top)
    # silicone: v4 figure plus the extra depth this master's taller box holds
    sil = c.silicone_ml() + math.pi * c.BOX_R ** 2 * ((H - c.BASE_T) - c._sil_top()) / 1000.0
    lines = [
        f"Stargate coaster {c.VERSION}, ripple variant '{name}': {label}",
        f"Mould master + box: {ms:.0f} mm across, {H:.1f} mm tall, {m.volume()/1000:.0f} cm3 solid "
        f"({m.volume()/1000*1.27:.0f} g PETG at 100%), {len(F)} triangles",
        f"Ripple top: mean {z.mean():.2f} mm, {z.min():.2f} to {z.max():.2f} mm (v4: {c.Z_RIP - c.RIPPLE_A:.1f} to {c.Z_RIP + c.RIPPLE_A:.1f})",
        f"Wall height of the ripple top: {_wall_min(top):.2f} mm or more (groove top is {c.KEY_Z1 + c.KEY_D:.1f} mm)",
        f"Clear over the highest crest: {c.Z_CLEAR - z.max():.2f} mm; thinnest tinted: {z.min() - c.Z_DISC_B:.2f} mm",
        f"Tinted layer: {tinted:.1f} ml each, {8*tinted:.0f} ml for 8",
        f"Clear to {c.Z_CLEAR} mm: {clear:.1f} ml each, {8*clear:.0f} ml for 8",
        f"Silicone per mould: {sil:.0f} ml (fill the box to its rim)",
    ]
    open(os.path.join(_HERE, f"volumes_{name}.txt"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))

if __name__ == "__main__":
    names = sys.argv[1:] or list(VARIANTS)
    for n in names: make(n)
    previews(names)
