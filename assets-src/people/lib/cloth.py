"""Cloth: position-based draping over the body, isometric unwrapping, and hi->lo normal/AO baking."""
import numpy as np, numba as nb
import scipy.sparse as sp, scipy.sparse.linalg as spl
from scipy.spatial import cKDTree
from mesh import *
from bake import *
from xf import *


@nb.njit(cache=True)
def _solve(p, inv, E, L, ks, B, BL, kb, qP, qN, qi, off, fr, x, iters):
    for it in range(iters):
        for e in range(E.shape[0]):
            a, b = E[e, 0], E[e, 1]; w = inv[a] + inv[b]
            if w == 0: continue
            dx, dy, dz = p[b, 0] - p[a, 0], p[b, 1] - p[a, 1], p[b, 2] - p[a, 2]; l = np.sqrt(dx * dx + dy * dy + dz * dz) + 1e-12; k = ks if l > L[e] else ks * .55; c = k * (l - L[e]) / l / w
            p[a, 0] += inv[a] * c * dx; p[a, 1] += inv[a] * c * dy; p[a, 2] += inv[a] * c * dz; p[b, 0] -= inv[b] * c * dx; p[b, 1] -= inv[b] * c * dy; p[b, 2] -= inv[b] * c * dz
        for e in range(B.shape[0]):
            a, b = B[e, 0], B[e, 1]; w = inv[a] + inv[b]
            if w == 0: continue
            dx, dy, dz = p[b, 0] - p[a, 0], p[b, 1] - p[a, 1], p[b, 2] - p[a, 2]; l = np.sqrt(dx * dx + dy * dy + dz * dz) + 1e-12
            c = kb[e] * (l - BL[e]) / l / w; p[a, 0] += inv[a] * c * dx; p[a, 1] += inv[a] * c * dy; p[a, 2] += inv[a] * c * dz; p[b, 0] -= inv[b] * c * dx; p[b, 1] -= inv[b] * c * dy; p[b, 2] -= inv[b] * c * dz
        for i in range(p.shape[0]):
            if inv[i] == 0: continue
            j = qi[i]
            if j < 0: continue
            d = (p[i, 0] - qP[j, 0]) * qN[j, 0] + (p[i, 1] - qP[j, 1]) * qN[j, 1] + (p[i, 2] - qP[j, 2]) * qN[j, 2]
            if d < off[i]:
                m = off[i] - d; p[i, 0] += m * qN[j, 0]; p[i, 1] += m * qN[j, 1]; p[i, 2] += m * qN[j, 2]
                tx, ty, tz = p[i, 0] - x[i, 0], p[i, 1] - x[i, 1], p[i, 2] - x[i, 2]; n = tx * qN[j, 0] + ty * qN[j, 1] + tz * qN[j, 2]; p[i, 0] -= fr * (tx - n * qN[j, 0]); p[i, 1] -= fr * (ty - n * qN[j, 1]); p[i, 2] -= fr * (tz - n * qN[j, 2])


def edges_of(T):
    E = np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1); return np.unique(E, axis=0)


def bend_pairs(T):
    """Opposite vertices across every shared edge."""
    m = len(T); H_ = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); o = np.concatenate([T[:, 2], T[:, 0], T[:, 1]]); k = np.sort(H_, 1); s = np.lexsort((k[:, 1], k[:, 0])); k, o = k[s], o[s]; q = np.where((k[1:] == k[:-1]).all(1))[0]; return np.stack([o[q], o[q + 1]], 1)


def drape(P, T, rest_scale, collider, pins=None, off=.006, steps=60, iters=12, g=9.8, bend=.05, stretch=.9, fr=.35, damp=.92, rng=None, jitter=.0008, targets=None, tw=.0, wind=None, reseek=3, rest_P=None, up_cap=.3):
    """rest_scale: per-edge multiplier fn(P[a],P[b],a,b) or scalar. collider: hair.Surf-like (P,N,kd). pins: bool mask (fixed)."""
    E = edges_of(T); B = bend_pairs(T); R = P if rest_P is None else rest_P; L = np.linalg.norm(R[E[:, 0]] - R[E[:, 1]], axis=1); L = L * (rest_scale(E) if callable(rest_scale) else rest_scale); BL = np.linalg.norm(R[B[:, 0]] - R[B[:, 1]], axis=1) * 1.0; kb = np.full(len(B), bend)
    if rng is None: rng = np.random.default_rng(0)
    # randomise the solve order to avoid directional bias
    o = rng.permutation(len(E)); E, L = E[o], L[o]; o = rng.permutation(len(B)); B, BL = B[o], BL[o]; x = P + rng.normal(0, jitter, P.shape); inv = np.ones(len(P))
    if pins is not None: inv[pins] = 0; x[pins] = P[pins]
    v = np.zeros_like(x); dt = 1 / 60.; offs = np.broadcast_to(off, len(P)).astype(float).copy(); G = np.array([0, -g, 0]); qi = None
    for s in range(steps):
        v += G * dt
        if wind is not None: v += wind(x, s) * dt
        p = x + v * dt * inv[:, None]
        if s % reseek == 0:
            d, qi = collider.kd.query(p, distance_upper_bound=.12, workers=2); qi = np.where(np.isfinite(d), qi, -1)
        _solve(p, inv, E, L, stretch, B, BL, kb, collider.P, collider.N, qi.astype(np.int64), offs, fr, x, iters)
        if targets is not None: p += (targets - p) * tw * inv[:, None]
        v = (p - x) / dt * damp; sp_ = np.linalg.norm(v, axis=1, keepdims=True); v *= np.minimum(1, 2.5 / np.maximum(sp_, 1e-9)); x = p
    return x


class Collider:
    """Outermost sampled surface of body + garments so far. flag = how far down an arm a sample sits (0 torso .. 2 wrist)."""
    def __init__(s, P, T, flag, N=None, dens=.007): s.P, s.N, s.F = s.samp(P, T, N, dens, flag); s.kd = cKDTree(s.P)
    @staticmethod
    def samp(P, T, N, dens, flag):
        if N is None: N = vn(P, T)
        A = np.linalg.norm(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]), axis=1) / 2; rng = np.random.default_rng(1); n = np.maximum((A / dens ** 2 * 1.3 + rng.random(len(T))).astype(int), 0); n = np.maximum(n, (A > 0) * 1); t = np.repeat(np.arange(len(T)), n); r = rng.random((len(t), 2)); f = r.sum(1) > 1; r[f] = 1 - r[f]; b = np.column_stack([1 - r.sum(1), r]); return np.einsum('ij,ijk->ik', b, P[T[t]]), norm(np.einsum('ij,ijk->ik', b, N[T[t]])), np.einsum('ij,ij->i', b, flag[T[t]])
    def add(s, P, T, flag, reach=.06, dens=.007):
        """Add a layer; samples it covers are dropped so later layers only see the outside."""
        import embreex.rtcore_scene as rs; from embreex.mesh_construction import TriangleMesh
        sc = rs.EmbreeScene(); TriangleMesh(sc, P[T].astype(np.float32)); h = sc.run((s.P - s.N * .004).astype(np.float32), s.N.astype(np.float32), query='DISTANCE', dists=np.full(len(s.P), reach, np.float32)); k = h >= reach * .999; p, n, f = s.samp(P, T, None, dens, flag); s.P = np.concatenate([s.P[k], p]); s.N = np.concatenate([s.N[k], n]); s.F = np.concatenate([s.F[k], f]); s.kd = cKDTree(s.P)
    def sub(s, m): c = object.__new__(Collider); c.P, c.N, c.F = s.P[m], s.N[m], s.F[m]; c.kd = cKDTree(c.P); return c


def drape_ml(P0, T, rest_scale, collider, sub, pins=None, off=.006, steps=(60, 30, 25), attrs=(), rng=None, **kw):
    """Coarse-to-fine draping: big shapes settle on the coarse mesh, folds and wrinkles on the finer ones.
    rest_scale(P, E, attrs) -> multiplier; pins(P, attrs) -> mask. Returns hi P, T, rest P, attrs."""
    P, R, Tc, at = P0.copy(), P0.copy(), T, [a.copy() for a in attrs]; jit = kw.pop('jitter', .0012); bend = kw.pop('bend', .05)
    for l in range(sub + 1):
        if l: D = P - R; _, _, _ = 0, 0, 0; R2, T2, a2 = loop_subdiv(R, Tc, at + [P], 1); P = a2.pop(); R, Tc, at = R2, T2, a2
        o = off(R, at) if callable(off) else off; pm = None if pins is None else pins(R, at); P = drape(P, Tc, lambda E: rest_scale(R, E, at), collider, pm, o, steps=steps[min(l, len(steps) - 1)], rest_P=R, rng=rng, jitter=jit / (l + 1), bend=bend * (.35 if l == 0 else 1.), **kw)
    return P, Tc, R, at


def depenetrate(P, T, col, m=.004, it=8, fix=None):
    """Push the low-poly shell clear of the layers beneath it (checks vertices, edge middles and face centres)."""
    E = edges_of(T); P = P.copy()
    for _ in range(it):
        mv = np.zeros_like(P); c = np.zeros(len(P))
        for idx in (np.arange(len(P))[:, None], E, T):
            q = P[idx].mean(1); d, i = col.kd.query(q, distance_upper_bound=.05); ok = np.isfinite(d); i = np.where(ok, i, 0); n = col.N[i]; dd = ((q - col.P[i]) * n).sum(1); g = m[idx].mean(1) if np.ndim(m) else m; p = np.where(ok & (dd < g) & (dd > -.045), g - dd, 0)[:, None] * n; h = p.any(1)
            for k in range(idx.shape[1]): np.add.at(mv, idx[h, k], p[h]); np.add.at(c, idx[h, k], 1)
        if fix is not None: mv[fix] = 0
        if not c.any(): break
        P += mv / np.maximum(c, 1)[:, None]
    return P


def settle(P, T, col, m=.004, it=5, fix=None, rounds=3):
    """depenetrate, but the whole neighbourhood gives way instead of single vertices popping out as spikes"""
    Q = depenetrate(P, T, col, m, it, fix)
    for _ in range(rounds): D = lap(Q - P, T, 2, .6, fix); Q = depenetrate(P + D, T, col, m, 2, fix)
    return Q


def vn(P, T):
    f = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); N = np.zeros_like(P)
    for i in range(3): np.add.at(N, T[:, i], f)
    return norm(N)


def lap(P, T, n=1, k=.5, fix=None):
    E = edges_of(T); E = np.concatenate([E, E[:, ::-1]]); A = sp.coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), (len(P), len(P))).tocsr(); D = sp.diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A; Q = P.copy()
    for _ in range(n):
        R = (1 - k) * Q + k * (D @ Q)
        if fix is not None: R[fix] = Q[fix]
        Q = R
    return Q


def boundary(T):
    H_ = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); k = np.sort(H_, 1); u, i, c = np.unique(k, axis=0, return_index=True, return_counts=True); return H_[i[c == 1]]


def cross2(a, b): return a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0]


# ------------------------------------------------ parameterisation
def unwrap(P, T, iters=12, down=None):
    """LSCM start, then ARAP local/global iterations -> metric (isometric as possible) 2D chart, y pointing 'down' the cloth."""
    n = len(P); a, b, c = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]; e1 = norm(b - a); nn = norm(np.cross(b - a, c - a)); e2 = np.cross(nn, e1); m = len(T)
    Q = np.stack([np.zeros((m, 2)), np.stack([((b - a) * e1).sum(1), np.zeros(m)], 1), np.stack([((c - a) * e1).sum(1), ((c - a) * e2).sum(1)], 1)], 1)  # local 2d triangles
    A2 = np.maximum((Q[:, 1, 0] * Q[:, 2, 1]), 1e-12); r = np.sqrt(A2)
    # LSCM
    M = [(Q[:, (k + 2) % 3] - Q[:, (k + 1) % 3]) / r[:, None] for k in range(3)]; I, J, Vv = [], [], []; rr = np.arange(m)
    for k in range(3):
        re, im = M[k][:, 0], M[k][:, 1]; v = T[:, k]; I += [rr, rr, rr + m, rr + m]; J += [v, v + n, v, v + n]; Vv += [re, -im, im, re]
    A = sp.coo_matrix((np.concatenate(Vv), (np.concatenate(I), np.concatenate(J))), (2 * m, 2 * n)).tocsc(); d = np.ptp(P, 0); ax = np.argmax(d); i0, i1 = np.argmin(P[:, ax]), np.argmax(P[:, ax]); pin = [i0, i1, i0 + n, i1 + n]; pv = np.array([0, np.linalg.norm(P[i1] - P[i0]), 0, 0]); free = np.setdiff1d(np.arange(2 * n), pin); rhs = -A[:, pin] @ pv; AtA = (A[:, free].T @ A[:, free]).tocsc(); x = np.zeros(2 * n); x[pin] = pv; x[free] = spl.spsolve(AtA + 1e-12 * sp.eye(len(free)), A[:, free].T @ rhs); U = np.stack([x[:n], x[n:]], 1)
    # orient: make triangles positive
    s = cross2(U[T[:, 1]] - U[T[:, 0]], U[T[:, 2]] - U[T[:, 0]]).sum(); U[:, 1] *= np.sign(s) or 1
    # ARAP
    cot = []
    for k in range(3): u, v = Q[:, (k + 1) % 3] - Q[:, k], Q[:, (k + 2) % 3] - Q[:, k]; cot.append(np.clip((u * v).sum(1) / np.maximum(np.abs(cross2(u, v)), 1e-10), .02, 20))
    I, J, W_ = [], [], []
    for k in range(3): i, j, w = T[:, (k + 1) % 3], T[:, (k + 2) % 3], cot[k] * .5; I += [i, j, i, j]; J += [j, i, i, j]; W_ += [-w, -w, w, w]
    Lp = sp.coo_matrix((np.concatenate(W_), (np.concatenate(I), np.concatenate(J))), (n, n)).tocsc() + 1e-9 * sp.eye(n); sol = spl.factorized(Lp.tocsc())
    for _ in range(iters):
        S = np.zeros((m, 2, 2))
        for k in range(3): i, j, w = (k + 1) % 3, (k + 2) % 3, cot[k]; S += w[:, None, None] * np.einsum('ti,tj->tij', U[T[:, i]] - U[T[:, j]], Q[:, i] - Q[:, j])
        u, _, vt = np.linalg.svd(S); R = u @ vt; f = np.linalg.det(R) < 0; u[f, :, 1] *= -1; R = u @ vt; b = np.zeros((n, 2))
        for k in range(3): i, j, w = (k + 1) % 3, (k + 2) % 3, cot[k]; v = .5 * w[:, None] * np.einsum('tij,tj->ti', R, Q[:, i] - Q[:, j]); np.add.at(b, T[:, i], v); np.add.at(b, T[:, j], -v)
        U = np.stack([sol(b[:, 0]), sol(b[:, 1])], 1)
    # rotate so that `down` (3D dir, default -Y) maps to +y in image space
    dn = np.array([0, -1., 0]) if down is None else down; f = P @ dn if dn.ndim == 1 else dn; G, *_ = np.linalg.lstsq(np.column_stack([U, np.ones(n)]), f, rcond=None); g = G[:2] / np.linalg.norm(G[:2]); Rm = np.array([[g[1], -g[0]], [g[0], g[1]]]); U = U @ Rm.T; return U - U.min(0)


def pack(sizes, W, H, pad=5, weights=None):
    """Skyline packing with a binary search over px per metre. sizes (K,2) metres. Returns positions px, scale per piece."""
    w = np.ones(len(sizes)) if weights is None else np.asarray(weights, float); best = None; lo, hi = 50., 4000.
    for _ in range(26):
        k = (lo + hi) / 2; s = np.ceil(sizes * (k * w)[:, None]).astype(int) + 2 * pad; o = np.argsort(-s[:, 1]); sky = np.zeros(W, int); pos = np.zeros((len(s), 2), int); ok = True
        for i in o:
            sw, sh = s[i]
            if sw > W: ok = False; break
            st = max(1, 4); xs = np.arange(0, W - sw + 1, st); mx = np.array([sky[x:x + sw].max() for x in xs]); j = np.lexsort((xs, mx))[0]
            if mx[j] + sh > H: ok = False; break
            pos[i] = xs[j], mx[j]; sky[xs[j]:xs[j] + sw] = mx[j] + sh
        if ok: best = (pos + pad, k * w); lo = k
        else: hi = k
    return best


def tangents(P, UV, T, N):
    e1, e2 = P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]; d1, d2 = UV[T[:, 1]] - UV[T[:, 0]], UV[T[:, 2]] - UV[T[:, 0]]; r = d1[:, 0] * d2[:, 1] - d2[:, 0] * d1[:, 1]; r = np.where(np.abs(r) < 1e-12, 1e-12, r); t = (e1 * d2[:, 1:2] - e2 * d1[:, 1:2]) / r[:, None]; b = (e2 * d1[:, 0:1] - e1 * d2[:, 0:1]) / r[:, None]; A = np.zeros_like(P); C = np.zeros_like(P)
    for i in range(3): np.add.at(A, T[:, i], t); np.add.at(C, T[:, i], b)
    A = norm(A - N * (A * N).sum(1, keepdims=True)); w = np.sign((np.cross(N, A) * C).sum(1)); return A, np.cross(N, A) * np.where(w == 0, 1, w)[:, None]
