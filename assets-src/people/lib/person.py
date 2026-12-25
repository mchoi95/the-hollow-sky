"""Assembles one person: head, eyes, brows/lashes/beard, hair, garments -> GLB."""
import json, os, sys, time
from face import *
import skin as sk_, hair as hr
from export import *


class PxMap:
    """atlas pixel -> position / normal / refs on this person's head surface (uses the full topology)."""
    _c = None
    def __init__(s, f):
        d = f.d; s.f = f
        if PxMap._c is None:
            T = d['T']; o, m, tid = raster(d['px'][T], np.zeros((len(T), 3, 1)), 1024, 1024); PxMap._c = (m, tid)
        s.m, s.tid = PxMap._c; s.vid = d['vid']; s.T = d['T']; s.px = d['px']
    def at(s, q):
        q = np.asarray(q, float); xi = np.clip(q.astype(int), 0, 1023); t = s.tid[xi[:, 1], xi[:, 0]]; ok = t >= 0; T = s.T[np.maximum(t, 0)]; a, b, c = [s.px[T[:, k]] for k in range(3)]; v0, v1, v2 = b - a, c - a, q - a; d = v0[:, 0] * v1[:, 1] - v1[:, 0] * v0[:, 1]; d = np.where(abs(d) < 1e-9, 1e-9, d); w1 = (v2[:, 0] * v1[:, 1] - v1[:, 0] * v2[:, 1]) / d; w2 = (v0[:, 0] * v2[:, 1] - v2[:, 0] * v0[:, 1]) / d
        B = np.stack([1 - w1 - w2, w1, w2], 1); R = s.vid[T]; X = s.f.X[R]; P = np.einsum('ij,ijk->ik', B, X); N = norm(np.einsum('ij,ijk->ik', B, s.f.N[R])); E1, E2 = X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]
        Pu = (E1 * v1[:, 1:2] - E2 * v0[:, 1:2]) / d[:, None]; Pv = (E2 * v0[:, 0:1] - E1 * v1[:, 0:1]) / d[:, None]; return P, N, norm(Pu), norm(Pv), R, B, ok


BROW = np.array([(459, 226), (440, 218), (412, 211), (382, 208), (350, 214), (322, 230)], float)


def brow_cards(f, pm, surf, boxes, p, rng):
    """Individual little hair tufts per brow, following how brows really grow."""
    c = curve_px(BROW); out = []; n = p.get('n', 62); th = p.get('thick', 1.0); L = p.get('len', .0085); arch = p.get('arch', 0); low = p.get('low', 0)
    for sd in (0, 1):
        t = np.sort(rng.beta(1.0, 1.15, n)); i = (t * (len(c) - 1)).astype(int); w = np.interp(t, [0, .12, .5, 1], [8, 9.5, 7.5, 2.5]) * th; off = rng.uniform(-1, 1, n); q = c[i].copy(); q[:, 1] += off * w + low * 6 - arch * 9 * np.sin(np.pi * np.clip(t * 1.1, 0, 1)) ** 2 + (p.get('asym', 0) * 5 if sd else 0)
        ang = np.interp(t, [0, .15, .45, 1], [80, 48, 18, -14]) + off * -16 + rng.normal(0, 9, n); dx, dy = -np.cos(np.deg2rad(ang)), -np.sin(np.deg2rad(ang))
        if sd: q[:, 0] = 2 * 514 - q[:, 0]; dx = -dx
        P, N, U_, V_, R, B, ok = pm.at(q); d = U_ * dx[:, None] + V_ * dy[:, None] + N * p.get('lift', .22); ln = L * np.interp(t, [0, .3, 1], [.85, 1.05, .75]) * rng.uniform(.7, 1.25, n)
        C, Nn = hr.grow(P - N * .0003, d, ln, 2, surf, .0007, 0., None, 0, rng, sub=1); m = hr.cards(C, Nn, rng.uniform(.0030, .0048, n) * p.get('w', 1), np.array([boxes[rng.integers(len(boxes))] for _ in range(n)]), (.8, .7), 2, tilt=rng.normal(0, .25, n), flip=rng.random(n) < .5); m['ref'] = (R[m['k']], B[m['k']]); m['ao'] = np.full(len(m['P']), .95); out.append(m)
    return out


def brow_hairs(f, pm, surf, box, p, rng):
    """Brows as single hairs, one triangle each, over the ones painted in the skin."""
    c = curve_px(BROW); out = []; n = int(p.get('n', 62) * 1.5); th = p.get('thick', 1.0); L = p.get('len', .0085); arch = p.get('arch', 0); low = p.get('low', 0)
    for sd in (0, 1):
        t = np.sort(rng.beta(1.0, 1.15, n)); i = (t * (len(c) - 1)).astype(int); w = np.interp(t, [0, .12, .5, 1], [8, 9.5, 7.5, 2.5]) * th; off = np.clip(rng.normal(-.12, .42, n), -.95, .60); q = c[i].copy(); q[:, 1] += off * w + low * 6 - arch * 9 * np.sin(np.pi * np.clip(t * 1.1, 0, 1)) ** 2 + (p.get('asym', 0) * 5 if sd else 0)
        ang = np.interp(t, [0, .15, .45, 1], [80, 48, 18, -14]) + off * -16 + rng.normal(0, 11, n); dx, dy = -np.cos(np.deg2rad(ang)), -np.sin(np.deg2rad(ang))
        if sd: q[:, 0] = 2 * 514 - q[:, 0]; dx = -dx
        P, N, U_, V_, R, B, ok = pm.at(q); d = norm(U_ * dx[:, None] + V_ * dy[:, None] + N * (rng.uniform(.02, .30, n) + max(p.get('lift', .1) - .1, 0))[:, None]); ln = L * np.interp(t, [0, .3, 1], [.80, 1.05, .8]) * rng.uniform(.65, 1.3, n)
        m = hr.needles(P + N * .0006, d, ln, rng.uniform(.0009, .0013, n), norm(N + d * .0), box, rng, bend=np.array([0, -1., 0]) * (ln * rng.uniform(.0, .12, n))[:, None]); m['ref'] = (R[m['k']], B[m['k']]); m['ao'] = np.full(len(m['P']), .72); out.append(m)
    return out


def curve_px(pts): return sk_.curve(pts, 300)


def lid_loops():
    """Edge loops round each eye opening, counted outwards from the seam between face and lid lining. Loop 3 = front lid edge."""
    c = WORK + '/lidloops.npy'
    if os.path.exists(c): return np.load(c)
    d = ht.build(); v0 = set(d['vid'][d['tag'] == 0]); v5 = set(d['vid'][d['tag'] == 5]); L = -np.ones(NV, int); cur = np.array(sorted(v0 & v5)); L[cur] = 0; Q = d['vid'][d['Q'][d['tag'][d['Q'][:, 0]] == 0]]; E = np.concatenate([Q[:, [0, 1]], Q[:, [1, 2]], Q[:, [2, 3]], Q[:, [3, 0]]]); E = np.concatenate([E, E[:, ::-1]])
    for k in range(1, 9): n = np.unique(E[np.isin(E[:, 0], cur)][:, 1]); n = n[L[n] < 0]; L[n] = k; cur = n
    np.save(c, L); return L


def lid_ring(f, side, loop=3):
    """Base vertex ids along the lid margin, upper and lower rows, each ordered from the inner to the outer corner."""
    r = np.where(lid_loops() == loop)[0]; X = f.X[r]; sg = 1 if side == 'l' else -1; r = r[sg * X[:, 0] > 0]; X = f.X[r]; q = sg * X[:, 0]; i, o = np.argmin(q), np.argmax(q); lt = (q - q[i]) / (q[o] - q[i]); line = X[i, 1] + (X[o, 1] - X[i, 1]) * lt; up = X[:, 1] >= line - 1e-6; up[[i, o]] = True; U_ = r[up][np.argsort(q[up])]; lo = ~up; lo[[i, o]] = True; return U_, r[lo][np.argsort(q[lo])]


def lash_parts(f, box_u, box_l, L=(.0088, .0052), droop=0.):
    """Lash strips grown from the lid margin, curved up and fanned out; they follow blink and squint exactly."""
    out = []
    for sd in 'lr':
        sg = 1 if sd == 'l' else -1; c = f.eyes[sd]
        for up, v in zip((True, False), lid_ring(f, sd)):
            v = v[1:] if up else v[2:-1]; R = f.X[v]; m = len(v); s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(R, axis=0), axis=1))]; t = s_ / s_[-1]; nrm = norm(R - c); fan = np.stack([sg * (t - .40) * 1.2, 0 * t, 0 * t], 1); u = np.array([0, 1., 0]) * (1 if up else -.7); ln = (L[0] if up else L[1]) * np.interp(t, [0, .12, .3, .7, 1], [.10, .40, .85, 1.08, .72])[:, None]
            d1 = norm(nrm + u * (-.10 - droop) + fan * .5); d2 = norm(nrm * .50 + u * (1.0 - droop * 1.4) + fan * .9); rows = [R - nrm * .0003, R + d1 * ln * .38, R + d1 * ln * .38 + norm(d1 + d2) * ln * .34, R + d1 * ln * .38 + norm(d1 + d2) * ln * .34 + d2 * ln * .34]; bx = box_u if up else box_l; vs = [0, .34, .68, 1.]
            UV = np.concatenate([np.stack([bx[0] + (bx[2] - bx[0]) * (.01 + .98 * t), np.full(m, bx[1] + (bx[3] - bx[1]) * k)], 1) for k in vs]); g = np.arange(4 * m).reshape(4, m); a_, b_, c_, d_ = g[:-1, :-1].ravel(), g[:-1, 1:].ravel(), g[1:, :-1].ravel(), g[1:, 1:].ravel()
            out.append(dict(P=np.concatenate(rows), N=np.tile(nrm, (4, 1)), UV=UV, T=np.concatenate([np.stack([a_, c_, b_], 1), np.stack([b_, c_, d_], 1)]), t=np.zeros(4 * m), k=np.zeros(4 * m, int), ref=(np.tile(np.repeat(v[:, None], 3, 1), (4, 1)), np.tile([[1., 0, 0]], (4 * m, 1))), ao=np.full(4 * m, .9)))
    return out


def bind(f, m):
    """Attach refs -> skin weights + morphs."""
    R, B = m['ref']; m['W'] = np.einsum('ij,ijk->ik', B, f.W[R]); m['mo'] = {}
    for n, (D, dN) in f.morph_all().items(): d = np.einsum('ij,ijk->ik', B, D[R]); m['mo'][n] = (d, np.zeros_like(d))
    return m


def swatches(r, p, seed=1):
    """Teeth, gums and tongue painted into the free corner of the head atlas."""
    rng = np.random.default_rng(seed); A, ro, ao_, n = r['albedo'], r['rough'], r['ao'], r['normal']; ex = np.zeros(A.shape[:2], bool); yy, xx = np.mgrid[0:1024, 0:1024]
    def reg(x0, y0, x1, y1): s = np.s_[y0:y1, x0:x1]; ex[s] = True; return s
    s = reg(784, 760, 1024, 858); t = np.clip(1 - (yy[s] - 768) / 80., 0, 1); st = p.get('stain', .4); X = np.stack([xx[s] / 9., yy[s] / 60., 0 * xx[s]], -1); nz = noise(X, 1., seed, 3); base_ = np.array([.78, .69, .55]) * (1 - st) + np.array([.52, .38, .20]) * st
    C = base_ * (1 + .25 * nz)[..., None]; edge = smooth(.22, .0, np.abs(((xx[s] - 786) / 236. * 22) % 1 - .5) * -1 + .5); C = C * (1 - .55 * smooth(.45, 1., t))[..., None] * np.array([1, .96, .9]); C = C * (1 - .5 * edge)[..., None]; C = C * (.9 + .15 * smooth(.35, 0, t))[..., None]; gm = smooth(.60, .72, t + .06 * nz)[..., None]; C = C * (1 - gm) + np.array([.34, .085, .075]) * gm; shd = smooth(.83, .85, (xx[s] - 786) / 236.); A[s] = C * 1.05 * (1 - .80 * shd[..., None]); ro[s] = .36 + .5 * shd; ao_[s] = (.95 - .4 * smooth(.4, 1, t)) * (1 - .7 * shd)
    s = reg(784, 858, 1024, 900); A[s] = np.array([.36, .085, .075]) * (1 + .25 * noise(np.stack([xx[s] / 12., yy[s] / 9., 0 * xx[s]], -1), 1., 5, 3))[..., None]; ro[s] = .25; ao_[s] = .8
    s = reg(628, 896, 782, 1024); v = np.clip((yy[s] - 900) / 116., 0, 1); u = np.abs(xx[s] - 705) / 65.; nz = noise(np.stack([xx[s] / 3., yy[s] / 3., 0 * xx[s]], -1), 1., 6, 3); C = np.array([.44, .165, .135]) * (1 + .30 * nz)[..., None]; C = C * (1 - .35 * np.exp(-(u / .07) ** 2))[..., None]; C = C * (.08 + .95 * smooth(.15, .85, v) ** 1.4)[..., None]; A[s] = C; ro[s] = .82 + .1 * nz; n[s] = [0, 0, 1]; ao_[s] = .1 + .5 * v
    if p.get('ash'): g = (A[ex] @ [.3, .55, .15])[:, None]; A[ex] = A[ex] * .25 + g * np.array([.80, .78, .80]) * .75
    r['extra'] = ex; return r


HAIR_TILES = [('d1', 'dense', 56, 320), ('d2', 'dense', 56, 320), ('m1', 'mid', 44, 320), ('w1', 'wisp', 28, 320), ('sh', 'short', 64, 160), ('sh2', 'short', 64, 160), ('bd', 'beard', 56, 120), ('bd2', 'beard', 56, 120), ('tf', 'tuft', 48, 120)]
BROW_TILES = [('b1', 'brow', 30, 30), ('b2', 'brow', 30, 30), ('b3', 'brow', 30, 30), ('lu', 'lashU', 224, 52), ('ll', 'lashL', 224, 36)]


def head_shape_sheet(): pass
