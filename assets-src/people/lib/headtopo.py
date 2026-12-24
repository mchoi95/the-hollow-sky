"""Fixed head topology shared by every character: which base-mesh faces form the head, and a new UV layout
that gives the face most of a 1024 texture."""
from mhlib import *
from bake import *
TW = 1024
MID = 720.


def islands():
    c = WORK + '/isl.npy'
    if os.path.exists(c): return np.load(c)
    import scipy.sparse as sp, scipy.sparse.csgraph as cg
    b = base(); FT = b['FT'][b['G'] == 'body']; n = len(b['VT']); e = np.concatenate([FT[:, [0, 1]], FT[:, [1, 2]], FT[:, [2, 3]]])
    _, lab = cg.connected_components(sp.coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)), directed=False)
    r = lab[FT[:, 0]]; np.save(c, r); return r


def _warp_tables():
    t = np.linspace(0, 1, 2001); d = .5 + .8 * np.exp(-((t - .52) / .24) ** 2); c = np.cumsum(d); c = (c - c[0]) / (c[-1] - c[0]); return t, c
_T, _C = _warp_tables()


def face_px(XY):
    """upright MH head px -> atlas px for the face island"""
    s = (XY[:, 0] - MID) / 352.; t = (XY[:, 1] - 212) / (758 - 212.)
    x = 512 + 506 * s * (1.25 - .25 * s * s); y = 5 + 750 * np.interp(t, _T, _C)
    return np.stack([x, y], 1)


def upright(uv):
    return np.stack([1780 - (1 - uv[:, 1]) * 2048, uv[:, 0] * 2048 - 1280], 1)


def fit_box(P, box):
    a, b = P.min(0), P.max(0); s = min((box[2] - box[0]) / (b[0] - a[0]), (box[3] - box[1]) / (b[1] - a[1]))
    return (P - .5 * (a + b)) * s + [.5 * (box[0] + box[2]), .5 * (box[1] + box[3])]


def build():
    c = WORK + '/headtopo.npz'
    if os.path.exists(c): d = np.load(c); return {k: d[k] for k in d}
    b = base(); m = b['G'] == 'body'; F, FT, V, VT = b['F'][m], b['FT'][m], b['V'], b['VT']; isl = islands()
    cen = V[F].mean(1); up = upright(VT); uc = up[FT].mean(1)
    head = isl == 0; mouth = isl == 1; sock = (isl == 3) | (isl == 6)
    face = head & (abs(uc[:, 0] - MID) < 345) & (uc[:, 1] > 214)
    scalp = head & ~face
    chest = (isl == 2) & (cen[:, 1] > 5.05) & (abs(cen[:, 0]) < 1.42)
    # drop the hidden inside of the eye sockets, keep the lid rim: rings next to the head island
    hv = np.zeros(NV, bool); hv[F[head]] = True; ring = np.zeros(len(F), bool)
    for _ in range(2):
        r = sock & hv[F].any(1); ring |= r; hv[F[r]] = True
    sock = ring
    parts = []  # (faces, uv px per corner, tag)
    parts.append((face, face_px(up[FT[face]].reshape(-1, 2)).reshape(-1, 4, 2), 0))
    P = up[FT[scalp]].reshape(-1, 2).copy(); right = np.repeat(uc[scalp][:, 0] > MID, 4); P[right, 0] = 2 * MID - P[right, 0]
    a0, a1 = P.min(0), P.max(0); P = (P - a0) / (a1 - a0) * [324, 258] + [5, 762]; parts.append((scalp, P.reshape(-1, 4, 2), 1))
    N = vnormals(V, quads_to_tris(F)); fn = N[F].mean(1)
    for sel, box, tag, sg in ((chest & (fn[:, 2] > -.05), (338, 762, 622, 922), 2, 1), (chest & (fn[:, 2] <= -.05), (338, 928, 622, 1019), 3, -1)):
        P = V[F[sel]].reshape(-1, 3); Q = np.stack([P[:, 0] * sg, -P[:, 1] - .8 * sg * P[:, 2] * 0], 1); q0, q1 = Q.min(0), Q.max(0)
        # stretch y by arc length so steep shoulder tops are not squashed
        Q = (Q - q0) / (q1 - q0) * [box[2] - box[0], box[3] - box[1]] + [box[0], box[1]]; parts.append((sel, Q.reshape(-1, 4, 2), tag))
    parts.append((mouth, fit_box(VT[FT[mouth]].reshape(-1, 2) * [2048, -2048], (628, 762, 780, 890)).reshape(-1, 4, 2), 4))
    P = VT[FT[sock]].reshape(-1, 2) * [2048, -2048]; r = np.repeat(isl[sock] == 6, 4); P[r, 0] -= .074 * 2048; parts.append((sock, fit_box(P, (788, 906, 900, 1018)).reshape(-1, 4, 2), 5))
    Fo = np.concatenate([F[s] for s, _, _ in parts]); FTo = np.concatenate([FT[s] for s, _, _ in parts]); UV = np.concatenate([p for _, p, _ in parts]); tag = np.concatenate([np.full(s.sum(), t) for s, _, t in parts])
    # weld corners: unique (vertex, atlas uv, tag)
    key = np.concatenate([Fo.reshape(-1, 1).astype(float), UV.reshape(-1, 2).round(3), np.repeat(tag, 4)[:, None]], 1)
    uq, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.ravel(); first = np.zeros(len(uq), int); first[inv[::-1]] = np.arange(len(inv))[::-1]
    d = dict(vid=uq[:, 0].astype(int), px=uq[:, 1:3], tag=uq[:, 3].astype(int), Q=inv.reshape(-1, 4), old=VT[FTo.reshape(-1)[first]])
    T = np.concatenate([d['Q'][:, [0, 1, 2]], d['Q'][:, [0, 2, 3]]]); d['T'] = T
    np.savez(c, **d); return d


def reduced():
    """Triangle list with the face kept intact and ears / scalp / chest / mouth lining thinned (indices into build())."""
    c = WORK + '/headred.npy'
    if os.path.exists(c): return np.load(c)
    from mesh import simplify
    import skeleton as sk
    d = build(); V = sk.ref_shape(); P = V[d['vid']]; N = vnormals(V, quads_to_tris(base()['F'][base()['G'] == 'body']))[d['vid']]
    x, y = d['px'].T; core = (d['tag'] == 0) & (x > 150) & (x < 874) & (y > 95) & (y < 700)
    # seams: every vertex id that appears more than once stays locked so islands never crack
    cnt = np.bincount(d['vid'], minlength=NV)[d['vid']] > 1
    rim = d['tag'] == 5
    T = d['T']; keep = core[T].any(1) | rim[T].any(1); out = [T[keep]]; kv = np.zeros(len(P), bool); kv[np.unique(T[keep])] = True
    for tags, ratio in (((0,), .42), ((1,), .30), ((2, 3), .45), ((4,), .36)):
        s = ~keep & np.isin(d['tag'][T[:, 0]], tags); t = T[s]
        # weld inside simplifier is by index, so lock seam + neighbours of the kept region
        lock = kv | (cnt & ~core); r = simplify(P * 10, t, len(t) * ratio, N, [.35] * 3, lock); out.append(r); print(tags, len(t), len(r))
    R = np.concatenate(out); np.save(c, R); return R
if __name__ == '__main__':
    d = build(); print({k: v.shape for k, v in d.items()}, np.bincount(d['tag'][d['T'][:, 0]]))
    from PIL import Image, ImageDraw
    im = Image.new('RGB', (1024, 1024), (30, 30, 30)); dr = ImageDraw.Draw(im)
    for q in d['Q']: dr.polygon([tuple(d['px'][i]) for i in q], outline=(120, 200, 255))
    for g in range(0, 1024, 100): dr.line([(g, 0), (g, 1024)], fill=(90, 60, 30)); dr.line([(0, g), (1024, g)], fill=(90, 60, 30))
    im.save(WORK + '/headuv.png')
    r = reduced(); print('reduced', len(r), len(np.unique(r)), np.bincount(d['tag'][r[:, 0]]))
