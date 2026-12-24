"""Mesh helpers: simplify (meshoptimizer through node, output uses existing vertices), AO by ray casting, subdivision."""
import json, subprocess, os, numpy as np
from xf import *
HERE = os.path.dirname(os.path.abspath(__file__))
def simplify(P, T, target, attrs=None, w=None, lock=None, err=1.0, flags=()):
    d = dict(P=np.asarray(P, float).ravel().round(7).tolist(), T=np.asarray(T).ravel().tolist(), target=int(target), err=err, flags=list(flags))
    if attrs is not None: d.update(A=np.asarray(attrs, float).ravel().round(5).tolist(), na=attrs.shape[1], w=list(w)); 
    elif lock is not None: d.update(A=[0.] * len(P), na=1, w=[0.])
    if lock is not None: d['lock'] = np.asarray(lock).astype(int).tolist()
    r = subprocess.run(['node', HERE + '/simplify.mjs'], input=json.dumps(d).encode(), capture_output=True, check=True); r = json.loads(r.stdout); return np.array(r['T'], int).reshape(-1, 3)

def hemi(n):
    i = np.arange(n) + .5; ph = np.arccos(np.sqrt(1 - i / n)); th = np.pi * (1 + 5 ** .5) * i; return np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], 1)
def ao(P, N, VO, TO, rays=48, dist=.25, eps=.0015, falloff=True, both=False):
    """Cosine-weighted ambient occlusion of points against occluder mesh (embree)."""
    import embreex.rtcore_scene as rs; from embreex.mesh_construction import TriangleMesh
    sc = rs.EmbreeScene(); TriangleMesh(sc, VO[TO].astype(np.float32)); D = hemi(rays); N = norm(N)
    a = np.where(np.abs(N[:, 1:2]) < .9, [[0, 1., 0]], [[1., 0, 0]]); X = norm(np.cross(a, N)); Y = np.cross(N, X); occ = np.zeros(len(P))
    for d in D:
        dr = X * d[0] + Y * d[1] + N * d[2]; o = P + N * eps + dr * eps; r = sc.run(o.astype(np.float32), dr.astype(np.float32), query='DISTANCE', dists=np.full(len(P), dist, np.float32))
        h = r < dist * .999; occ += np.where(h, (1 - r / dist) if falloff else 1., 0)
    return 1 - occ / rays

def loop_subdiv(P, T, attrs=(), n=1, smooth_boundary=True):
    """Simple midpoint subdivision (positions + attrs); original vertices keep their index."""
    for _ in range(n):
        E = np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1); u, inv = np.unique(E, axis=0, return_inverse=True); inv = inv.ravel(); N = len(P); m = len(T)
        P = np.concatenate([P, P[u].mean(1)]); attrs = [np.concatenate([a, a[u].mean(1)]) for a in attrs]; a, b, c = inv[:m] + N, inv[m:2 * m] + N, inv[2 * m:] + N
        T = np.concatenate([np.stack([T[:, 0], a, c], 1), np.stack([T[:, 1], b, a], 1), np.stack([T[:, 2], c, b], 1), np.stack([a, b, c], 1)])
    return P, T, attrs
