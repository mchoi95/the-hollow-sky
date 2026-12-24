"""Head skin: photographic CC0 albedo re-projected to the face-first layout, relit flat, then aged, weathered and
given real relief (normal), oil/wetness (roughness) and cavity (AO)."""
import json
from PIL import Image
from scipy.spatial import cKDTree
from scipy.interpolate import splprep, splev
import headtopo as ht
from mhlib import *
from bake import *
from xf import smooth, norm
import skeleton as sk
W = H = 1024
MX = 514.0  # face centre line in the atlas


def fields():
    """Per-texel lookups that are the same for everybody: old uv, position on the average head, texel size, tag."""
    c = WORK + '/headfields.npz'
    if os.path.exists(c): d = np.load(c); return {k: d[k] for k in d}
    d = ht.build(); V = sk.to_shared(sk.ref_shape())[0]; N = vnormals(V, quads_to_tris(base()['F'][base()['G'] == 'body']))
    old = d['old'] * [2048, -2048] + [0, 2048]; P = V[d['vid']]; T = d['T']; A = np.concatenate([old, P, N[d['vid']], d['tag'][:, None]], 1)
    out, m, tid = raster(d['px'][T], A[T], W, H); px = d['px'][T]; E1, E2 = P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]; u1, u2 = px[:, 1] - px[:, 0], px[:, 2] - px[:, 0]
    det = u1[:, 0] * u2[:, 1] - u2[:, 0] * u1[:, 1]; det = np.where(abs(det) < 1e-6, 1e-6, det)
    Pu = (E1 * u2[:, 1:2] - E2 * u1[:, 1:2]) / det[:, None]; Pv = (E2 * u1[:, 0:1] - E1 * u2[:, 0:1]) / det[:, None]
    pu, pv = np.linalg.norm(Pu, axis=1)[tid], np.linalg.norm(Pv, axis=1)[tid]; out = fill(out, m); pu, pv = fill(pu, m), fill(pv, m)
    pu, pv = ndi.gaussian_filter(pu, 5), ndi.gaussian_filter(pv, 5)
    r = dict(old=out[..., :2].astype(np.float32), P=out[..., 2:5].astype(np.float32), N=out[..., 5:8].astype(np.float32), tag=np.round(out[..., 8]).astype(np.int8), mask=m, pu=pu.astype(np.float32), pv=pv.astype(np.float32))
    np.savez(c, **r); return r


YY, XX = np.mgrid[0:H, 0:W]; XX = XX + .5; YY = YY + .5
def blob(x, y, rx, ry, p=2.0): return np.exp(-(((XX - x) / rx) ** 2 + ((YY - y) / ry) ** 2) ** (p / 2))
def both(x, y, rx, ry, p=2.0): return np.maximum(blob(x, y, rx, ry, p), blob(2 * MX - x, y, rx, ry, p))


def curve(pts, n=400):
    pts = np.array(pts, float)
    if len(pts) == 2: t = np.linspace(0, 1, n)[:, None]; return pts[0] * (1 - t) + pts[1] * t
    tck, _ = splprep(pts.T, s=0, k=min(3, len(pts) - 1)); return np.stack(splev(np.linspace(0, 1, n), tck), 1)


def stroke(acc, pts, width, depth, taper=(.25, .35), rng=None, wob=1.5, bulge=.35, seed=0):
    """Add a crease (negative) with soft raised banks to height image acc (metres)."""
    c = curve(pts)
    if rng is not None: k = len(c); f = np.interp(np.arange(k), np.linspace(0, k, 9), rng.normal(0, wob, 9)); g = np.gradient(c, axis=0); nrm = np.stack([-g[:, 1], g[:, 0]], 1); nrm /= np.linalg.norm(nrm, axis=1, keepdims=True); c = c + nrm * f[:, None]
    r = width * 4; x0, y0 = np.floor(c.min(0) - r).astype(int); x1, y1 = np.ceil(c.max(0) + r).astype(int); x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, W), min(y1, H)
    g = np.stack([XX[y0:y1, x0:x1], YY[y0:y1, x0:x1]], -1); d, i = cKDTree(c).query(g.reshape(-1, 2), distance_upper_bound=r); ok = np.isfinite(d); i = np.where(ok, i, 0); t = i / (len(c) - 1)
    a = smooth(0, taper[0] + 1e-6, t) * smooth(0, taper[1] + 1e-6, 1 - t); d = np.where(ok, d, 1e3)
    v = -np.exp(-(d / width) ** 2 * 1.1) + bulge * np.exp(-((d - width * 1.9) / (width * 1.1)) ** 2)
    acc[y0:y1, x0:x1] += (v * a * depth).reshape(g.shape[:2]); return acc


def mir(pts): return [(2 * MX - x, y) for x, y in pts]

FOREHEAD = [[(345, 128), (420, 108), (514, 118), (610, 106), (690, 126)], [(330, 152), (415, 132), (514, 143), (612, 131), (700, 150)], [(352, 174), (420, 157), (514, 167), (606, 156), (676, 175)], [(395, 88), (514, 92), (630, 86)]]
GLAB = [(499, 236), (497, 214), (502, 188)]
CROW = [[(350, 262), (325, 247), (302, 228)], [(346, 268), (318, 262), (290, 254)], [(348, 276), (320, 282), (294, 284)], [(354, 284), (330, 302), (310, 318)]]
UNDER = [[(446, 284), (420, 306), (385, 314), (350, 300)], [(440, 296), (412, 326), (372, 334), (335, 316)]]
NASO = [(466, 408), (444, 440), (426, 486), (415, 534), (418, 575)]
MARI = [(441, 563), (434, 590), (430, 628)]
MENTO = [(462, 606), (490, 600), (514, 602), (540, 600), (566, 606)]
CHEEKF = [(395, 400), (380, 450), (376, 510), (386, 560)]


def lip_loops():
    """How many edge loops a pixel lies away from the mouth opening (0 = where the lips part, ~6.5 = edge of the red of the lip)."""
    c = WORK + '/liploop_f.npy'
    if os.path.exists(c): return np.load(c)
    d = ht.build(); v0 = set(d['vid'][d['tag'] == 0]); v4 = set(d['vid'][d['tag'] == 4]); L = -np.ones(NV, int); cur = np.array(sorted(v0 & v4)); L[cur] = 0; Q = d['vid'][d['Q'][d['tag'][d['Q'][:, 0]] == 0]]; E = np.concatenate([Q[:, [0, 1]], Q[:, [1, 2]], Q[:, [2, 3]], Q[:, [3, 0]]]); E = np.concatenate([E, E[:, ::-1]])
    for k in range(1, 12): n = np.unique(E[np.isin(E[:, 0], cur)][:, 1]); n = n[L[n] < 0]; L[n] = k; cur = n
    L = np.where(L < 0, 12, L).astype(float); t0 = (d['tag'][d['T']] == 0).all(1); T = d['T'][t0]; o, m, _ = raster(d['px'][T], L[d['vid'][T]][..., None], W, H); f = np.where(m, o[..., 0], 12); f = ndi.gaussian_filter(np.minimum(f, 12), 1.0); np.save(c, f); return f


def lips_mask():
    """The red of the lips, tapering towards the corners."""
    f = lip_loops(); x = np.abs(XX - MX); edge = 6.75 - 2.6 * smooth(40, 78, x) - .5 * blob(MX, 520, 7, 9); return ndi.gaussian_filter(smooth(edge + .55, edge - .45, f), .8)


HL = np.array([(0, 92), (55, 86), (110, 90), (165, 112), (205, 142), (238, 172), (268, 206), (296, 262), (318, 330), (345, 392), (400, 396), (470, 300)], float)
def hairline(p=None, soft=1.):
    """Where scalp hair grows, 0..1 in atlas space. p: recede (whole line moves up), temples (corners cut in), bald (crown goes), widow (peak)."""
    p = p or {}; d = fields(); dx = np.abs(XX - MX); y0 = np.interp(dx, HL[:, 0], HL[:, 1]); y0 = y0 - 60 * p.get('recede', 0) * smooth(260, 160, dx) - 95 * p.get('temples', 0) * np.exp(-((dx - 175) / 62) ** 2) + 26 * p.get('widow', 0) * np.exp(-(dx / 38) ** 2) - 85 * p.get('side', 0) * smooth(255, 305, dx); y0 = y0 - 95 * p.get('bald', 0) * np.exp(-((dx - 322) / 24) ** 2); w = 13 * soft * (1 + (1.2 + 1.6 * p.get('side', 0)) * smooth(250, 300, dx)); n = noise(d['P'].astype(float), 230., 17, 2) * 9
    m = smooth(y0 + w, y0 - w, YY + n) * smooth(18, 34, YY + 0 * dx + 40 * (dx > 0)); P = d['P']; sc = smooth(1.545, 1.572, P[..., 1] + .004 * n / 9 + .10 * smooth(.02, .06, P[..., 2]) ); m = np.where(d['tag'] == 1, sc, np.where(d['tag'] == 0, m, 0))
    if p.get('bald'):  # hair left only round the sides and back
        top = smooth(1.690, 1.715, P[..., 1] + .010 * n / 9 + .30 * np.clip(P[..., 2] - .0, 0, 1)); m = m * (1 - top * p['bald'])
    return m


def earless():
    """0 on the outer ear, 1 elsewhere (atlas space)."""
    dx = np.abs(XX - MX); return smooth(.8, 1.15, np.hypot((dx - 452) / 46, (YY - 312) / 120)) if True else 1


def lid_line():
    """(lash line on the front lid edge, wet inner margin) as atlas masks."""
    c = WORK + '/lidline.npy'
    if not os.path.exists(c):
        import person; L = person.lid_loops(); d = ht.build(); o = []
        for lp, w in (((3, 4), 2.6), ((1, 2), 2.2)):
            m = np.zeros((H, W)); t0 = d['tag'] == 0
            for lo in lp:
                for sg in (-1, 1):
                    q = d['px'][t0 & (L[d['vid']] == lo)]; q = q[(q[:, 0] - MX) * sg > 0]; cc = q.mean(0); a = np.argsort(np.arctan2(*(q - cc).T[::-1])); q = q[np.r_[a, a[0]]] if len(a) else q
                    k = np.linspace(0, len(q) - 1, 900); cq = np.stack([np.interp(k, np.arange(len(q)), q[:, j]) for j in (0, 1)], 1); dd = cKDTree(cq).query(np.stack([XX, YY], -1).reshape(-1, 2), distance_upper_bound=14)[0].reshape(H, W); m = np.maximum(m, np.exp(-(np.minimum(dd, 99) / w) ** 2) * (1 if lo == lp[0] else .7))
            o.append(m)
        np.save(c, np.array(o))
    return np.load(c)


def load_skin(nm):
    n = nm[-1] if nm[-1].isdigit() else ''; im = Image.open(f'{MHD}/skins/textures/{nm[:-1] if n else nm}_diffuse{n}.png').convert('RGB')
    if im.size != (2048, 2048): im = im.resize((2048, 2048), 3)
    return srgb2lin(np.asarray(im, float) / 255)


def project(names, wts):
    d = fields(); r = 0
    for n, w in zip(names, wts): r = r + w * np.log(np.clip(sample(load_skin(n), d['old'][..., 0], d['old'][..., 1]), .002, 1))
    return np.exp(r)


def beard_mask():
    """0..1 where a beard grows, in atlas space."""
    m = np.zeros((H, W)); jaw = smooth(470, 520, YY + .0009 * (XX - MX) ** 2 * 0 - 0.30 * np.abs(XX - MX) * 0 )
    cheek = smooth(-22, 26, YY - (560 - .52 * np.clip(np.abs(XX - MX) - 95, 0, 400)))  # cheek line rising to the ears
    mous = smooth(482, 494, YY) * smooth(100, 80, np.abs(XX - MX)); side = smooth(420, 370, np.abs(XX - MX)); neck = smooth(735, 690, YY)
    m = np.maximum(cheek * side * neck, mous) * (1 - lips_mask()); under = both(478, 604, 16, 13) * .7
    return np.clip(m - under, 0, 1) * (fields()['tag'] == 0)


def make(p, res_hair=(.12, .09, .07), seed=1):
    """p: dict of skin params. Returns albedo(srgb), normal, orm, height."""
    d = fields(); rng = np.random.default_rng(seed); P, tag, pu, pv = d['P'].astype(float), d['tag'], d['pu'].astype(float), d['pv'].astype(float); age = p.get('age', .4); face = tag == 0
    A = project(p['skins'], p.get('mix', [1] * len(p['skins']))); L = A @ [.2126, .7152, .0722]
    lip = lips_mask(); scal_w = np.clip(p.get('_scalp', 1), 0, 1)
    # skin reference tone (cheeks)
    ck = face & (np.abs(np.abs(XX - MX) - 150) < 60) & (np.abs(YY - 400) < 50); ref = np.median(A[ck], 0); Lr = np.median(L[ck])
    # scalp / shaved hair coverage: darker + less saturated than skin, above hairline
    hairy = hairline(p.get('hairline'))
    # relight flat
    skinok = face | (tag >= 2); lp = ndi.gaussian_filter(np.log(L.clip(1e-3)), 34); k = p.get('delight', .5) * (1 - lip) * (1 - hairy)
    A = A * np.exp(-(lp - np.log(Lr)) * k)[..., None]
    ez = both(393, 248, 74, 40, 4) * p.get('lidlight', .75); lp2 = ndi.gaussian_filter(np.log((A @ [.2126, .7152, .0722]).clip(1e-3)), 11); A = A * np.exp(-(lp2 - np.log(Lr) + .12) * ez)[..., None]
    # detail boost of what the upsampled photo still holds
    lz = np.clip(both(393, 250, 46, 9, 4), 0, 1)[..., None] * p.get('lidcalm', .85); A = A * (1 - lz) + np.stack([ndi.gaussian_filter(A[..., c], (4, 9)) for c in range(3)], -1) * lz
    lg = np.log(A.clip(1e-3)); hp = lg - ndi.gaussian_filter(lg, (3.0, 3.0, 0)); A = np.exp(lg + hp * p.get('photo_sharp', .7))
    # the photographs have teeth and shadow between the lips: rebuild the lips from the skin tone plus only the fine grain of the photo
    Lp = (A @ [.2126, .7152, .0722]); cheek = np.median(A[ck], 0); grain = np.exp(np.clip(np.log(Lp.clip(1e-3)) - ndi.gaussian_filter(np.log(Lp.clip(1e-3)), 4), -.12, .12)); lt = np.array(p.get('liptint', [.92, .60, .60])); lc = cheek * lt; ll_ = lip_loops(); lipA = lc * (grain * (1 - .16 * (YY < 548)) * (1 + .10 * smooth(5.8, 4.2, ll_) * (YY > 560)))[..., None]; A = A * (1 - lip[..., None]) + lipA * lip[..., None]
    inn = smooth(2.6, 1.4, ll_) * (tag == 0); A = A * (1 - inn[..., None]) + cheek * np.array([.58, .28, .28]) * inn[..., None]
    ns = both(487, 438, 11, 9, 4); A = A * (1 - ns[..., None] * np.array([.72, .80, .82]))
    # tone
    tone = np.array(p.get('tone', [1, 1, 1]), float); 
    if p.get('target') is not None: tone = srgb2lin(np.array(p['target'], float) / 255) / ref
    sat = p.get('sat', 1.0); A = A * tone; g = (A @ [.2126, .7152, .0722])[..., None]; A = g + (A - g) * sat
    # ---- relief ----
    h = np.zeros((H, W)); q = lambda f, s, o=1: noise(P, f, s + seed * 13, o)
    ll = np.log((L * 1.0).clip(1e-3)); bp = ndi.gaussian_filter(ll, .8) - ndi.gaussian_filter(ll, 5.5); bp = np.clip(bp, -.35, .2) * (1 - hairy) * (1 - lip * .5) * (1 - both(393, 268, 62, 30, 6)); h += bp * p.get('photo_relief', .0009)
    f1, f2, idv = worley(P, 900., seed); pore = -smooth(.5, .1, f1); poreM = (.45 + .55 * both(420, 370, 70, 70) + .7 * blob(MX, 400, 48, 60) + .35 * blob(MX, 640, 70, 50) + .3 * blob(MX, 150, 150, 50)) * (1 - lip) * (1 - .85 * both(393, 268, 50, 24, 4)); h += pore * poreM * p.get('pores', 1) * .000085
    a1, a2, _ = worley(P * [1, 1.6, 1], 420., seed + 5); mesh = smooth(.0, .22, a2 - a1); h += (mesh - 1) * .000045 * (.6 + age) * (1 - lip)  # skin lattice
    h += q(160, 3, 3) * .00016 + q(60, 4, 2) * .00025 * (.4 + age)
    w = p.get('wrinkle', age)
    if w > .05:
        for i, c in enumerate(FOREHEAD): stroke(h, c, 3.4 - .3 * i, .00055 * w * p.get('forehead', 1) * rng.uniform(.7, 1.15), (.3, .3), rng, 2.0)
        for s in (0, 1):
            m = (lambda z: z) if s == 0 else mir; sidew = rng.uniform(.8, 1.2)
            stroke(h, m(GLAB), 3.0, .0006 * w * p.get('frown', 1) * sidew, (.3, .4), rng, 1.2)
            for c in CROW: stroke(h, m(c), 2.0, .00042 * w * p.get('crow', 1) * rng.uniform(.6, 1.2), (.15, .6), rng, 1.3, .3)
            for i, c in enumerate(UNDER): stroke(h, m(c), 3.2 + i, .00040 * w * p.get('bags', 1) * (1 - .35 * i), (.25, .5), rng, 1.2, .5)
            stroke(h, m(NASO), 4.6, .00095 * w * p.get('naso', 1) * sidew, (.12, .4), rng, 1.6, .45); stroke(h, m(MARI), 3.4, .0006 * w * p.get('mari', 1), (.2, .5), rng, 1.5, .4)
            if w > .55: stroke(h, m(CHEEKF), 3.2, .0004 * w * p.get('cheekfold', 1), (.4, .5), rng, 3.0, .4); stroke(h, m([(340, 420), (322, 480), (330, 545)]), 2.6, .00028 * w, (.4, .5), rng, 3.0, .3)
        stroke(h, MENTO, 5.0, .0004 * w, (.3, .3), rng, 1.0, .3)
        # crepe: fine crossed creases, stretched along the relaxed-skin lines
        cr = (np.abs(noise(P * [.6, 1.7, 1], 210., 31 + seed)) + np.abs(noise((P @ np.array([[.8, .6, 0], [-.6, .8, 0], [0, 0, 1.]])) * [.5, 1.6, 1], 190., 37 + seed))); cr = smooth(.0, .32, cr) - 1
        cm = np.clip(both(330, 330, 90, 90) + both(372, 300, 60, 24) + .5 * both(300, 470, 90, 90) + .6 * (tag >= 2), 0, 1) * (1 - lip); h += cr * cm * .00015 * w
        up = blob(MX, 500, 62, 16) * (1 - lip); h += (smooth(.0, .35, np.abs(noise(P * [1, .12, .3], 420., 41 + seed))) - 1) * up * .0004 * max(w - .4, 0) * 1.6
    # lips: vertical furrows + chapping
    lf = smooth(.0, .4, np.abs(noise(P * [1, .16, .16], 620., 51 + seed))) - 1; h += lf * lip * .00014 * (1 + p.get('chapped', .4)); fl = smooth(.35, .6, noise(P, 330., 57 + seed, 2)) * lip * p.get('chapped', .4); h += fl * .00012
    # neck rings
    nk = (tag == 2) | (tag == 0) & (YY > 690); yy3 = P[..., 1] + .006 * q(25, 61); h += -np.exp(-((((yy3 - 1.475) / .022) % 1 - .5) / .09) ** 2) * nk * .0004 * w * smooth(1.44, 1.47, P[..., 1])
    scarA = np.zeros((H, W))
    for sc in p.get('scars', []):
        t = np.zeros((H, W)); stroke(t, sc['pts'], sc.get('w', 3.0), 1.0, (.12, .2), rng, 1.8, 0.0); a = np.clip(-t, 0, 1); scarA = np.maximum(scarA, a * sc.get('a', 1)); h += (-a * .00045 + ndi.gaussian_filter(a, 3) * .0003) * sc.get('d', 1) + a * noise(P, 500., 71) * .0001
    # ---- colour ----
    def tint(m, c): nonlocal A; A = A * (1 + np.clip(m, 0, 1)[..., None] * (np.array(c) - 1))
    mott = .5 + .5 * q(48, 8, 3); rd = p.get('ruddy', .4)
    cheeks = both(352, 392, 88, 62) * .9 + blob(MX, 402, 46, 40) * 1.0 + both(62, 300, 46, 90) * .8 + blob(MX, 645, 60, 36) * .35 + blob(MX, 150, 190, 40) * .15; tint(cheeks * (.45 + .75 * mott) * rd, [1.06, .66, .62])
    cap = smooth(.10, .02, np.abs(noise(P + .002 * q(120, 77)[..., None], 170., 78 + seed))) * smooth(.45, .75, mott + .15); tint(cap * cheeks * p.get('capillary', rd * .6), [1.0, .55, .55])
    tint(q(26, 9, 3) * .5 + .15, [1.04, .95, .90]); tint(-q(22, 10, 2) * .6, [.93, .95, .92])
    ey = both(405, 296, 58, 24) * .85 + both(393, 252, 60, 22) * .25; tint(ey * p.get('undereye', .5), [.80, .64, .68])
    if p.get('freckles'):
        fa, _, fi = worley(P + .0006 * np.stack([q(300, 14), q(300, 15), q(300, 16)], -1), 250., seed + 9); fm = np.clip(both(400, 370, 120, 70) + blob(MX, 360, 60, 80) + .45 * blob(MX, 150, 230, 70) + .3 * (tag >= 2) + .25, 0, 1); fr = smooth(.34, .16, fa / (.4 + .9 * fi)) * (fi > .30) * smooth(-.35, .4, q(30, 17, 2)); tint(fr * fm * p['freckles'] * (1 - lip) * face, [.66, .48, .36])
    if p.get('agespots', max(age - .55, 0)):
        fa, _, fi = worley(P + .002 * np.stack([q(130, 24), q(130, 25), q(130, 26)], -1), 75., seed + 19); tint(smooth(.38, .22, fa / (.35 + .8 * fi)) * (fi > .62) * p.get('agespots', max(age - .55, 0)) * 1.3 * (1 - lip), [.72, .58, .48])
    for x, y, r in p.get('moles', []): m = blob(x, y, r, r, 3.5); tint(m, [.42, .28, .22]); h += blob(x, y, r * .9, r * .9, 3) * .0004
    if p.get('lipcol') is not None: tint(lip, p['lipcol'])
    tint(lip * smooth(.2, .8, -lf) * .32, [.78, .66, .66]); tint(fl, [1.18, 1.22, 1.2]); tint(lip * p.get('lipfade', age * .6), [.98, 1.22, 1.20])
    # rind of the lids and inner corners stay pink and wet
    tint((tag == 5) * 1.0 + both(443, 274, 9, 6), [1.05, .74, .72])
    rimm, wetl = lid_line(); tint(rimm * p.get('lashline', .75), [.50, .34, .32]); tint(wetl, [1.05, .80, .78])
    slit = smooth(3.0, 1.8, ll_) * (tag == 0); tint(slit * smooth(3., 2., np.abs(ll_ - 2.4)) * .5, [.62, .50, .50])
    if scarA.any(): tint(scarA, [1.16, 1.02, 1.0]); tint(np.clip(ndi.gaussian_filter(scarA, 4) - scarA * .7, 0, 1), [.98, .74, .72])
    # brow bed & scalp
    hc = np.array(res_hair, float); A = A * (1 - (hairy * earless() * p.get('scalp', .66))[..., None]) + (hc * .62 + .10 * A) * (.8 + .4 * np.clip(L / Lr, 0, 1.2))[..., None] * (hairy * earless() * p.get('scalp', .66))[..., None]
    A = A * (1 - .0) 
    bald = p.get('bald')
    beard = beard_mask(); st = p.get('stubble', 0)
    if st > 0:
        sa, _, si = worley(P * [1, .72, 1], 1150., seed + 40); sb, _, sj = worley(P * [1, .72, 1] + 3.1, 1500., seed + 41); dots = np.maximum(smooth(.40, .10, sa) * (.35 + .65 * si), smooth(.42, .10, sb) * (.3 + .6 * sj)); dens = beard * smooth(-.5, .35, q(40, 44, 2) + .25); sc = np.array(p.get('stubblecol', hc), float); sd = (dens * st)
        tint(sd * .75, [.76, .80, .86]); k = np.clip(dots * sd * .62, 0, .70)[..., None]; A = A * (1 - k) + sc * k; h += dots * sd * .00010
    if p.get('grime'):
        gr = smooth(-.1, .6, q(34, 81, 4) + .25 * (1 - smooth(-.0004, .0002, h - ndi.gaussian_filter(h, 6)))) * p['grime']; tint(gr * (.5 + .5 * smooth(120, 330, np.abs(XX - MX)) + .5 * (YY > 640)), [.62, .53, .44])
    cav = np.clip((ndi.gaussian_filter(h, 4) - h) / .0005, -1, 1); tint(np.clip(cav, 0, 1) * .42 * (1 - lip * .5), [.62, .48, .45]); tint(np.clip(-cav, 0, 1) * .35, [1.08, 1.06, 1.05])
    if p.get('ash'):  # The Unsaid: drained, papery, faint cracks
        a = p['ash']; g = (A @ [.3, .55, .15])[..., None]; g = np.exp(np.log(g.clip(1e-3)) * .55 + np.log(.36) * .45); pal = np.array([.93, .97, 1.0]) * g; A = A * (1 - a) + pal * a
        cra = smooth(.055, .0, np.abs(noise(P + .004 * q(60, 90)[..., None], 62., 91 + seed, 2))) * smooth(-.1, .5, q(20, 92, 2)); h -= cra * .0004 * a; tint(cra * .8 * a, [.42, .42, .46]); fk = smooth(.1, .5, q(90, 95, 3)); h += fk * .00018 * a; tint(fk * a * .7, [1.14, 1.14, 1.12]); tint(both(393, 275, 66, 46) * a, [.52, .50, .56]); tint(both(330, 470, 60, 90) * a * .5, [.75, .76, .80])
    A = np.where((tag == 4)[..., None], A * np.array([.42, .34, .34]), A)
    # ---- maps ----
    nrm = height_to_normal(ndi.gaussian_filter(h, .55), pu, pv, p.get('relief', 1.25))
    ro = None; nrm[~d['mask']] = [0, 0, 1]; nrm = nrm * (1 - slit * .8)[..., None] + np.array([0, 0, 1.]) * (slit * .8)[..., None]
    ro = .54 + .05 * age - .13 * blob(MX, 150, 140, 60) - .15 * blob(MX, 395, 44, 60) - .06 * blob(MX, 640, 60, 34) + .03 * both(330, 420, 90, 90) + .05 * q(70, 101, 3) - .10 * np.clip(-pore, 0, 1) * 0 + .06 * np.clip(cav, 0, 1)
    ro = ro - lip * (.12 - .14 * fl) * (1 - .4 * age) ; ro = ro * (1 - (tag == 5)) + .22 * (tag == 5); ro -= .10 * both(395, 262, 50, 12); ro += .1 * hairy; ro = np.where(tag == 4, .75, ro); ro = np.where(tag == 0, ro + (.88 - ro) * smooth(3.6, 2.6, ll_), ro) - .05 * scarA + p.get('dry', 0) - .22 * wetl + .15 * p.get('ash', 0)
    ro -= p.get('oily', .0) * (blob(MX, 150, 160, 70) + blob(MX, 395, 50, 70) + .5 * both(352, 380, 80, 50))
    cavity = np.clip(1 - np.clip(cav, 0, 1) * .55, 0, 1); cavity = np.where(tag == 4, .22, cavity) * (1 - .62 * smooth(3.0, 1.2, ll_) * (tag == 0))
    return dict(albedo=A, normal=nrm, rough=np.clip(ro, .12, .95), ao=cavity, h=h, lip=lip, beard=beard, hairy=hairy)


def finish(r, q=(84, 86, 70)):
    d = fields(); m = d['mask'] | (r.get('extra', np.zeros((H, W), bool))); alb = fill(lin2srgb(r['albedo']), m); n = r['normal'] * .5 + .5; orm = np.stack([r['ao'], r['rough'], np.zeros((H, W))], -1)
    return webp(alb, q[0]), webp(n, q[1]), webp(fill(orm, m), q[2])
if __name__ == '__main__':
    r = make(dict(skins=['old_lightskinned_female'], age=.9, ruddy=.5), seed=3); a = (lin2srgb(r['albedo']) * 255).astype(np.uint8); Image.fromarray(a).save(WORK + '/sk_a.png'); Image.fromarray(((r['normal'] * .5 + .5) * 255).astype(np.uint8)).save(WORK + '/sk_n.png'); Image.fromarray((r['beard'] * 255).astype(np.uint8)).save(WORK + '/sk_b.png'); print([len(x) for x in finish(r)])
