"""Procedural hair: strand textures drawn per person, and cards grown over the scalp / jaw / brow as strands with collision."""
import numpy as np, numba as nb
from scipy.spatial import cKDTree
from bake import *
from xf import *


# ------------------------------------------------------------ strand textures
@nb.njit(cache=True)
def _splat(tone, sid, gry, alpha, vv, X, Y, R, V, tn, si, g, op):
    H, W = tone.shape
    for i in range(len(X)):
        r = R[i]; x0, x1 = int(X[i] - r - 1.5), int(X[i] + r + 2.5); y0, y1 = int(Y[i] - r - 1.5), int(Y[i] + r + 2.5)
        for y in range(max(y0, 0), min(y1, H)):
            for x in range(max(x0, 0), min(x1, W)):
                d = np.sqrt((x + .5 - X[i]) ** 2 + (y + .5 - Y[i]) ** 2); c = min(max(r + .5 - d, 0.), 1.) * op
                if c > 0:
                    a = alpha[y, x]; k = d / max(r, .4); sh = tn * (1 - .35 * min(k, 1.) ** 2)
                    na = a + c * (1 - a); f = c if a > .02 else 1.; tone[y, x] = tone[y, x] * (1 - f) + sh * f; sid[y, x] = sid[y, x] * (1 - f) + si * f; gry[y, x] = gry[y, x] * (1 - f) + g * f; vv[y, x] = V[i]; alpha[y, x] = na


def tile(kind, w, h, rng, grey=0., ss=3):
    """Returns tone, strand id, alpha, v (root 0 -> tip 1) at ss x resolution, then box filtered."""
    W, H = w * ss, h * ss; tone, sid, al, vv, gr = [np.zeros((H, W)) for _ in range(5)]
    def strand(x0, x1, y0, y1, rad, wave=0, freq=1., tn=1., bend=0, op=1., curl=0, cf=3):
        n = max(int(abs(y1 - y0) * 1.6), 8); t = np.linspace(0, 1, n); ph, p2 = rng.uniform(0, 6.28, 2); x = x0 + (x1 - x0) * t ** 1.4 + wave * np.sin(ph + freq * 6.28 * t) * t + bend * t * t; y = y0 + (y1 - y0) * t
        if curl: x = x + curl * np.cos(p2 + cf * 6.28 * t) * smooth(0, .25, t); y = y + curl * np.sin(p2 + cf * 6.28 * t) * smooth(0, .25, t)
        r = rad * (1 - .75 * smooth(.45, 1, t)) * smooth(-.04, .12, t); _splat(tone, sid, gr, al, vv, x, y, r, t, tn, rng.uniform(), float(rng.uniform() < grey), op)
    if kind in ('dense', 'mid', 'wisp', 'short'):
        n, mg, rr = dict(dense=(150, .06, .95), mid=(48, .10, .85), wisp=(13, .22, .75), short=(105, .08, .9))[kind]; nc = dict(dense=9, mid=6, wisp=3, short=9)[kind]; cl = rng.uniform(mg, 1 - mg, nc)
        if kind == 'dense':  # opaque underlay so the card reads as a mass, ragged at the sides and tip
            for i in range(90): x = rng.uniform(.08, .92) * W; strand(x, x + rng.normal(0, .03) * W, H * rng.uniform(.03, .16), H * rng.uniform(.60, .86), rr * ss * 1.7, .015 * W, 1.2, rng.uniform(.30, .5))
        for i in range(n):
            x = rng.uniform(mg, 1 - mg); c = cl[np.argmin(abs(cl - x) + rng.uniform(0, .12, nc))]; pull = rng.uniform(.25, .8) * (1. if kind != 'short' else .5); L = 1 - rng.beta(1.2, 3.2) * (.42 if kind != 'short' else .6)
            strand(x * W, (x + (c - x) * pull + rng.normal(0, .02)) * W, H * rng.uniform(0, .13), H * L * .995, rr * ss * rng.uniform(.6, 1.1), rng.uniform(0, .03) * W, rng.uniform(.6, 1.8), rng.uniform(.45, 1.05))
    elif kind in ('beard', 'fur', 'tuft'):
        n, cu, L0 = dict(beard=(75, .040, .35), fur=(120, .014, .4), tuft=(34, .035, .3))[kind]; cl = rng.uniform(.15, .85, 6)
        for i in range(n):
            x = rng.uniform(.06, .94); c = cl[np.argmin(abs(cl - x))]; L = 1 - rng.beta(1.3, 2.) * .7; k = i / n
            strand(x * W, (x + (c - x) * rng.uniform(.3, .9)) * W, 0, H * L * .98, .95 * ss * rng.uniform(.6, 1.15), rng.uniform(0, .06) * W, rng.uniform(.8, 2.2), (.35 + .65 * k) * rng.uniform(.7, 1.1), rng.normal(0, .06) * W, 1., cu * W * rng.uniform(.2, 1.2), rng.uniform(1.5, 4))
    elif kind == 'pelt':  # a wide lock of fleece: dense at the root, breaking into fine points
        cl = np.sort(rng.uniform(.04, .96, 11)); cl_L = rng.uniform(.66, 1., 11)
        for i in range(330):
            x = rng.uniform(.02, .98); j = np.argmin(abs(cl - x) + rng.uniform(0, .06, 11)); c = cl[j]; k = i / 330; L = cl_L[j] * (1 - rng.beta(1.2, 3.5) * .55) * (.80 + .20 * np.sin(np.pi * x)); strand(x * W, (x + (c - x) * rng.uniform(.45, 1.)) * W, 0, H * L * .98, .95 * ss * rng.uniform(.6, 1.1), rng.uniform(0, .012) * W, rng.uniform(.8, 2.), (.50 + .50 * k) * rng.uniform(.75, 1.05), rng.normal(0, .02) * W, 1., .012 * W * rng.uniform(.2, 1.2), rng.uniform(1.5, 4))
    elif kind == 'brow':
        for i in range(9): x = rng.uniform(.12, .88); strand(x * W, (x + rng.normal(0, .12)) * W, H * rng.uniform(0, .15), H * rng.uniform(.6, 1), 1.15 * ss, .03 * W, .8, rng.uniform(.5, 1), rng.normal(0, .08) * W)
    elif kind in ('lashU', 'lashL'):
        m = 64 if kind == 'lashU' else 44
        for i in range(m): x = (i + rng.uniform(.2, .8)) / m; f = np.sin(np.pi * np.clip(x * .9 + .05, 0, 1)) ** .5; c = np.round(x * 16) / 16; strand(x * W, (x + (c - x) * .7 + (x - .45) * .10) * W, 0, H * f * rng.uniform(.55, .98), .95 * ss, 0, 1, .5, (x - .4) * .05 * W)
    elif kind == 'cap':  # a whole head of combed hair: opaque, wraps sideways, only the roots feather out
        def wrap(x0, x1, *a, **k): st_ = rng.bit_generator.state; [(setattr(rng.bit_generator, 'state', st_), strand(x0 + o, x1 + o, *a, **k)) for o in (-W, 0, W)]
        for i in range(260): x = rng.uniform(0, 1) * W; wrap(x, x + rng.normal(0, .008) * W, H * (.05 + rng.uniform(0, .16)), H * 1.35, 1.7 * ss, .004 * W, 1.2, rng.uniform(.26, .46))
        cl = np.sort(rng.uniform(0, 1, 26)); ct = rng.uniform(.62, 1.1, 26)
        for i in range(620):
            x = rng.uniform(0, 1); j = np.argmin(np.minimum(abs(cl - x), 1 - abs(cl - x))); c = x + ((cl[j] - x + .5) % 1 - .5); wrap(x * W, (x + (c - x) * rng.uniform(.1, .7)) * W, H * rng.beta(1., 5.) * .42, H * rng.uniform(.75, 1.6), .85 * ss * rng.uniform(.6, 1.1), rng.uniform(0, .006) * W, rng.uniform(.5, 1.5), ct[j] * rng.uniform(.6, 1.05))
    elif kind == 'beardcap':  # the same for a beard: coarser, wavier, wrapping
        def wrap(x0, x1, *a, **k): st_ = rng.bit_generator.state; [(setattr(rng.bit_generator, 'state', st_), strand(x0 + o, x1 + o, *a, **k)) for o in (-W, 0, W)]
        for i in range(200): x = rng.uniform(0, 1) * W; wrap(x, x + rng.normal(0, .02) * W, H * (.05 + rng.uniform(0, .16)), H * 1.35, 1.7 * ss, .02 * W, 2.2, rng.uniform(.34, .48))
        cl = np.sort(rng.uniform(0, 1, 17)); ct = rng.uniform(.78, 1.05, 17)
        for i in range(520):
            x = rng.uniform(0, 1); j = np.argmin(np.minimum(abs(cl - x), 1 - abs(cl - x))); c = x + ((cl[j] - x + .5) % 1 - .5); y0 = rng.beta(1., 1.6) * .85; ln = rng.uniform(.25, .55); wrap(x * W, (x + (c - x) * rng.uniform(.1, .6) + rng.normal(0, .02)) * W, H * y0, H * (y0 + ln), .80 * ss * rng.uniform(.6, 1.1), rng.uniform(.01, .035) * W, rng.uniform(1.2, 3.), ct[j] * rng.uniform(.62, 1.05), 0, 1., .012 * W * rng.uniform(.2, 1.), rng.uniform(2, 5))
    elif kind == 'lock':  # one lock of a beard: separate hairs, closed at the root, drawn together to a point
        cl = rng.uniform(.34, .66, 2)
        for i in range(12): x = rng.uniform(.16, .84); strand(x * W, (x + (cl[i % 2] - x) * .8) * W, H * rng.uniform(.0, .16), H * rng.uniform(.55, .85), 2.4 * ss, .015 * W, 1.2, rng.uniform(.24, .38))
        for i in range(17):
            x = rng.uniform(.07, .93); c = cl[np.argmin(abs(cl - x) + rng.uniform(0, .2, 2))]; strand(x * W, (x + (c - x) * rng.uniform(.45, .95) + rng.normal(0, .03)) * W, H * rng.uniform(0, .20), H * (1 - rng.beta(1.2, 3.) * .5) * .995, 1.9 * ss * rng.uniform(.6, 1.15), rng.uniform(0, .035) * W, rng.uniform(.6, 1.8), rng.choice([.46, .66, .88, 1.16]) * rng.uniform(.9, 1.1))
    elif kind == 'solid':  # plain hair colour for single hairs that are modelled, not drawn: every column a slightly different one
        n = max(w // 4, 1)
        for i in range(n): x = (i + .5) / n * W; strand(x, x, -.2 * H, 1.3 * H, 3.2 * ss, 0, 1., .55 + .5 * ((i * 7) % n) / n)
    f = lambda a, wt=None: a.reshape(h, ss, w, ss).mean((1, 3)); A = f(al); d = np.maximum(A, 1e-3)
    return f(tone * al) / d, f(sid * al) / d, A, f(vv * al) / d, f(gr * al) / d


class Used(dict):
    """remembers which tiles were really used"""
    def __init__(s, *a): dict.__init__(s, *a); s.used = set()
    def __getitem__(s, k): s.used.add(k); return dict.__getitem__(s, k)


class Atlas:
    """tiles: list of (name, kind, w, h). Packed left to right in shelves on a (W,H) sheet."""
    def __init__(s, tiles, W, H, col, seed=1):
        rng = np.random.default_rng(seed); s.W = W; s.box = {}; sky = np.zeros(W, int); pos = {}
        for nm, kind, w, h in sorted(tiles, key=lambda t: -t[3]):
            xs = np.arange(0, W - w + 1, 2); mx = np.array([sky[x:x + w].max() for x in xs]); k = np.lexsort((xs, mx))[0]; pos[nm] = (xs[k], mx[k]); sky[xs[k]:xs[k] + w] = mx[k] + h
        H = s.H = int(np.ceil(sky.max() / 16) * 16) if H is None else H; img = np.zeros((H, W, 3)); al = np.zeros((H, W))
        for nm, kind, w, h in tiles:
            x, y = pos[nm]; cc = {**col['*'], **col.get(nm, {})}; t, i, a, v, g = tile(kind, w, h, rng, cc.get('grey', 0)); C = s.colour(t, i, v, g, cc); m = a > .02; C = fill(C, m) if m.any() else C; img[y:y + h, x:x + w] = C; al[y:y + h, x:x + w] = a; s.box[nm] = ((x + 1) / W, (y + .5) / H, (x + w - 1) / W, (y + h - .5) / H)
        s.img, s.al = img, al; s.pos = {nm: (*pos[nm], w, h) for nm, k, w, h in tiles}; s.box = Used(s.box)
    def prune(s):
        """Blank every tile nobody asked for: it costs nothing to store then."""
        for nm, (x, y, w, h) in s.pos.items():
            if nm not in s.box.used: s.img[y:y + h, x:x + w] = 0; s.al[y:y + h, x:x + w] = 0
    @staticmethod
    def colour(t, i, v, gr, c):
        """c: base, tip (sRGB), grey fraction, greycol, rootdark"""
        a, b = srgb2lin(np.array(c['base'], float) / 255), srgb2lin(np.array(c.get('tip', c['base']), float) / 255); g = srgb2lin(np.array(c.get('greycol', [196, 192, 186]), float) / 255); k = smooth(.25, 1., v)[..., None]; C = a * (1 - k) + b * k
        C = C * np.exp((i - .5) * c.get('var', .7))[..., None]; m = gr[..., None]; C = C * (1 - m) + g * m
        return np.clip(C * (.30 + .95 * t)[..., None] * (1 - c.get('rootdark', .3) * smooth(.3, 0, v))[..., None], 0, 1)
    def webp(s, q=74): return webp(lin2srgb(s.img), q, s.al)


# ------------------------------------------------------------ surfaces
class Surf:
    """Closest-point surface with interpolated normals; approximates signed distance for collisions."""
    def __init__(s, P, T, N, dens=.0035, extra=None):
        A = np.linalg.norm(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]), axis=1) / 2; rng = np.random.default_rng(0); n = np.maximum((A / dens ** 2 * 1.2).astype(int), 1); t = np.repeat(np.arange(len(T)), n); r = rng.random((len(t), 2)); f = r.sum(1) > 1; r[f] = 1 - r[f]; b = np.column_stack([1 - r.sum(1), r])
        s.P = np.einsum('ij,ijk->ik', b, P[T[t]]); s.N = norm(np.einsum('ij,ijk->ik', b, N[T[t]])); s.t, s.b, s.T = t, b, T; s.kd = cKDTree(s.P)
    def query(s, X): d, i = s.kd.query(X); return s.P[i], s.N[i], i
    def push(s, X, off):
        q, n, _ = s.query(X); d = ((X - q) * n).sum(-1); far = np.linalg.norm(X - q, axis=-1) > .08; m = np.where(far & (d > 0), 0, np.maximum(off - d, 0)); return X + n * m[..., None], n, d


def poisson(P, w, r, rng):
    """Greedy dart throwing among candidates P with acceptance weight w and radius r (array or scalar)."""
    o = rng.permutation(len(P)); r = np.broadcast_to(r, len(P)); kept = []; cell = {}; g = float(np.max(r))
    for i in o:
        if rng.random() > w[i]: continue
        c = tuple(np.floor(P[i] / g).astype(int)); ok = True
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                for d in (-1, 0, 1):
                    for j in cell.get((c[0] + a, c[1] + b, c[2] + d), ()):
                        if np.sum((P[i] - P[j]) ** 2) < (min(r[i], r[j])) ** 2: ok = False; break
                    if not ok: break
                if not ok: break
            if not ok: break
        if ok: kept.append(i); cell.setdefault(c, []).append(i)
    return np.array(kept, int)


def grow(root, d0, length, nseg, surf, off, grav=.25, steer=None, wave=0., rng=None, stiff=.6, sub=3, fix=None):
    """Grow strands: (K,3) roots and directions. Returns (K, nseg+1, 3) centre lines and surface normals."""
    K = len(root); L = np.broadcast_to(length, K).astype(float); st = (L / (nseg * sub))[:, None]; p = root.copy(); d = norm(d0); out = [p.copy()]; ns = [surf.query(p)[1]]; off = np.broadcast_to(off, K).astype(float); wd = rng.normal(0, 1, (K, 3)) if rng is not None else np.zeros((K, 3)); ph = rng.uniform(0, 6.28, K) if rng is not None else np.zeros(K)
    for i in range(nseg * sub):
        t = (i + 1) / (nseg * sub); tgt = np.array([0, -1., 0])
        d = norm(d + grav * tgt * st / .02); 
        if steer is not None: d = norm(d + steer(p, t, d) * st / .02)
        if wave: d = norm(d + wd * (wave * np.cos(ph + t * 9))[:, None])
        q = p + d * st; q2, n, dist = surf.push(q, off * min(1, .35 + 3 * t)); q2 = q2 if fix is None else fix(q2, t); d2 = norm(q2 - p); d = norm(d * stiff * .3 + d2); p = p + d2 * st
        if (i + 1) % sub == 0: out.append(p.copy()); ns.append(n)
    return np.stack(out, 1), np.stack(ns, 1)


def cards(C, Nn, width, box, taper=(1., .55), across=2, curve=.0, tilt=None, lift=0., flip=None, vr=(0, 1)):
    """Ribbon mesh along centre lines C (K,S,3) facing Nn. box = (u0,v0,u1,v1). Returns P,N,UV,T,card index,t."""
    K, S = C.shape[:2]; T_ = np.gradient(C, axis=1); T_ = norm(T_); B = norm(np.cross(T_, Nn)); N_ = np.cross(B, T_)
    if tilt is not None: a = tilt[:, None, None]; B, N_ = B * np.cos(a) + N_ * np.sin(a), N_ * np.cos(a) - B * np.sin(a)
    w = np.broadcast_to(width, K)[:, None] * np.interp(np.linspace(0, 1, S), [0, .3, 1], [taper[0], 1, taper[1]])[None]; s = np.linspace(-1, 1, across); boxes = np.asarray(box, float); boxes = np.broadcast_to(boxes, (K, 4)) if boxes.ndim == 1 else boxes
    P = C[:, :, None] + B[:, :, None] * (w[..., None] * s)[..., None] * .5 - N_[:, :, None] * ((s ** 2) * curve)[None, None, :, None] * w[..., None, None]
    N = norm(N_[:, :, None] + B[:, :, None] * (s * .55)[None, None, :, None]); u = (s + 1) / 2; u = np.broadcast_to(u, (K, across)).copy()
    if flip is not None: u[flip] = 1 - u[flip]
    v = vr[0] + (vr[1] - vr[0]) * np.linspace(0, 1, S); U = boxes[:, None, None, 0] + (boxes[:, 2] - boxes[:, 0])[:, None, None] * u[:, None, :]; Vv = boxes[:, None, None, 1] + (boxes[:, 3] - boxes[:, 1])[:, None, None] * v[None, :, None]; UV = np.stack(np.broadcast_arrays(U, Vv), -1)
    i = np.arange(K * S * across).reshape(K, S, across); a, b, c, d = i[:, :-1, :-1].ravel(), i[:, :-1, 1:].ravel(), i[:, 1:, :-1].ravel(), i[:, 1:, 1:].ravel(); T = np.concatenate([np.stack([a, c, b], 1), np.stack([b, c, d], 1)])
    # face outwards
    fn = np.cross(P.reshape(-1, 3)[T[:, 1]] - P.reshape(-1, 3)[T[:, 0]], P.reshape(-1, 3)[T[:, 2]] - P.reshape(-1, 3)[T[:, 0]]); fl = (fn * N.reshape(-1, 3)[T[:, 0]]).sum(1) < 0; T[fl] = T[fl][:, ::-1]
    return dict(P=P.reshape(-1, 3), N=N.reshape(-1, 3), UV=UV.reshape(-1, 2), T=T, k=np.repeat(np.arange(K), S * across), t=np.tile(np.repeat(np.linspace(0, 1, S), across), K))


def needles(P, d, L, w, face, box, rng, bend=None):
    """Single hairs, one triangle each: P roots, d directions, face = the way they should look."""
    K = len(P); b = norm(np.cross(d, face)); L = np.broadcast_to(L, K)[:, None]; w = np.broadcast_to(w, K)[:, None]; tip = P + d * L + (0 if bend is None else bend); X = np.stack([P - b * w * .5, P + b * w * .5, tip], 1).reshape(-1, 3); N = np.repeat(face, 3, 0); u = rng.uniform(.04, .96, K); bx = np.asarray(box); bx = np.broadcast_to(bx, (K, 4)); u = bx[:, 0] + (bx[:, 2] - bx[:, 0]) * u; v = bx[:, 1] + (bx[:, 3] - bx[:, 1]) * np.array([.2, .2, .8])[:, None]; UV = np.stack([np.repeat(u, 3), v.T.ravel()], 1); T = np.arange(3 * K).reshape(K, 3); fn = np.cross(X[T[:, 1]] - X[T[:, 0]], X[T[:, 2]] - X[T[:, 0]]); fl = (fn * face).sum(1) < 0; T[fl] = T[fl][:, ::-1]
    return dict(P=X, N=N, UV=UV, T=T, k=np.repeat(np.arange(K), 3), t=np.tile([0., 0, 1], K))


def tube(C, rad, sides, box, up=np.array([0, 0, 1.]), vrep=1., vr=(0, 1), bump=None):
    S = len(C); T_ = norm(np.gradient(C, axis=0)); B = norm(np.cross(T_, up)); N_ = np.cross(B, T_); r = np.broadcast_to(rad, S); th = np.arange(sides + 1) / sides * 2 * np.pi; P = C[:, None] + (B[:, None] * np.cos(th)[None, :, None] * 1.12 + N_[:, None] * np.sin(th)[None, :, None] * .85) * r[:, None, None]; N = norm(B[:, None] * np.cos(th)[None, :, None] + N_[:, None] * np.sin(th)[None, :, None])
    u = np.abs(((th / (2 * np.pi)) * 2 + .5) % 2 - 1); v = vr[0] + (vr[1] - vr[0]) * np.linspace(0, 1, S); UV = np.stack(np.broadcast_arrays(box[0] + (box[2] - box[0]) * u[None, :], box[1] + (box[3] - box[1]) * v[:, None]), -1); i = np.arange(S * (sides + 1)).reshape(S, sides + 1); a, b, c, d = i[:-1, :-1].ravel(), i[:-1, 1:].ravel(), i[1:, :-1].ravel(), i[1:, 1:].ravel(); T = np.concatenate([np.stack([a, c, b], 1), np.stack([b, c, d], 1)]); P, N = P.reshape(-1, 3), N.reshape(-1, 3); fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); fl = (fn * N[T[:, 0]]).sum(1) < 0; T[fl] = T[fl][:, ::-1]
    return dict(P=P, N=N, UV=UV.reshape(-1, 2), T=T, k=np.zeros(len(P), int), t=np.repeat(np.linspace(0, 1, S), sides + 1))


def merge(L):
    off = np.cumsum([0] + [len(p['P']) for p in L]); ko = np.cumsum([0] + [p['k'].max() + 1 for p in L]); r = {k: np.concatenate([p[k] for p in L]) for k in ('P', 'N', 'UV', 't')}; r['T'] = np.concatenate([p['T'] + o for p, o in zip(L, off)]); r['k'] = np.concatenate([p['k'] + o for p, o in zip(L, ko)]); 
    for x in ('W', 'ref', 'ao'):
        if all(x in p for p in L): r[x] = np.concatenate([p[x] for p in L])
    T, P, N = r['T'], r['P'], r['N']; fl = (np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]) * N[T].sum(1)).sum(1) < 0; T[fl] = T[fl][:, ::-1]  # front side = the side it is lit from: a card seen from behind turns its light round and shows up as a blue flake
    return r
