"""Character GLB writer: shared skeleton + several skinned primitives, optional morphs, vertex colours (R=AO)."""
from skeleton import *


class Part:
    """name, P (N,3), N (N,3), UV (N,2; 0..1, y down), T (M,3), W (N,NJ dense) , morphs {name:(dP,dN)}, C (N,k) colour"""
    def __init__(s, name, P, N, UV, T, W, mat, morphs=None, C=None):
        s.name, s.P, s.N, s.UV, s.T, s.W, s.mat, s.morphs, s.C = name, P, N, UV, T, W, mat, morphs, C


def top4(W):
    i = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, i, 1); w[w < .004] = 0; w /= w.sum(1, keepdims=True)
    q = np.floor(w * 255 + .5).astype(int); q[:, 0] += 255 - q.sum(1); i = np.where(q > 0, i, 0); return i.astype(np.uint8), q.astype(np.uint8)


def add_skeleton(g, eyes=None, sockets=True):
    sk = build(); pos = sk['pos'].copy()
    if eyes: pos[IDX['eye_l']] = eyes['l']; pos[IDX['eye_r']] = eyes['r']
    lt, lq = locals_(pos, sk['rot']); base_i = len(g.j['nodes'])
    for i, n in enumerate(NAMES):
        d = dict(name=n, translation=[round(float(x), 6) for x in lt[i]], rotation=[round(float(x), 7) for x in lq[i]])
        ch = [base_i + k for k in range(NJ) if PAR[k] == i]
        if ch: d['children'] = ch
        g.node(**d)
    if sockets:
        for nm, par, lp, lr in SOCKETS(pos, sk['rot']):
            k = g.node(name=nm, translation=[float(x) for x in lp], rotation=[float(x) for x in lr]); g.j['nodes'][base_i + IDX[par]].setdefault('children', []).append(k)
    ibm = np.zeros((NJ, 4, 4), np.float32)
    for i in range(NJ): R = sk['rot'][i]; ibm[i, :3, :3] = R.T; ibm[i, :3, 3] = -R.T @ pos[i]; ibm[i, 3, 3] = 1
    a = g.acc(ibm.transpose(0, 2, 1).reshape(NJ, 16), 'MAT4')
    g.j['skins'].append(dict(name='people', joints=[base_i + i for i in range(NJ)], skeleton=base_i, inverseBindMatrices=a)); return base_i


def SOCKETS(pos, rot):
    """Handy attachment points. Local +Y = up the blade / shaft, +Z = edge forward."""
    out = []
    for s in 'lr':
        h = IDX[f'hand_{s}']; R, o = rot[h], pos[h]; k = IDX[f'middle_01_{s}']; pal = R[:, 0] if True else 0
        # palm centre: 80% towards the knuckles, 3 cm to the palm side; shaft lies across the palm (pinky -> index)
        across = norm(pos[IDX[f'index_01_{s}']] - pos[IDX[f'pinky_01_{s}']]); fwd = norm(pos[k] - o); pn = norm(np.cross(fwd, across)) * (1 if s == 'l' else -1)
        # palm normal points towards the curled fingers
        tip = pos[IDX[f'middle_03_{s}']] - pos[k]; pn = pn if pn @ tip > 0 else -pn
        c = o + .82 * (pos[k] - o) + pn * .032; y = norm(across); z = norm(fwd - y * (fwd @ y)); x = np.cross(y, z)
        out.append((f'grip_{s}', f'hand_{s}', R.T @ (c - o), m2q(R.T @ np.stack([x, y, z], 1))))
    for nm, par, p, e in (('sheath_hip', 'pelvis', [.232, .125, .050], (np.pi * 1.13, 0, .05)), ('sheath_back', 'spine_03', [0, .1, -.17], (np.pi, 0, .7)), ('sling', 'spine_03', [.02, .10, -.180], (.10, np.pi * .5, .0))):
        from scipy.spatial.transform import Rotation as Ro
        i = IDX[par]; out.append((nm, par, rot[i].T @ (np.array(p) + [0, 0, 0]), m2q(rot[i].T @ Ro.from_euler('xyz', e).as_matrix())))
    return out


def write(path, parts, mats, eyes=None, scale=1.0, name='person', extras=None):
    """mats: name -> dict(gltf material json with texture bytes under base/normal/orm)."""
    g = GLB(); g.node(name=name, children=[], **({'scale': [scale] * 3} if scale != 1 else {})); b = add_skeleton(g, eyes)
    g.j['nodes'][0]['children'] = [b]; g.j['scenes'][0]['nodes'] = [0]; mi = {}; tx = {}
    def tex(data, nm):
        k = id(data)
        if k not in tx: tx[k] = g.image(data, name=nm)
        return tx[k]
    for p in parts:
        if p.mat not in mi:
            m = mats[p.mat]; pbr = dict(baseColorFactor=m.get('color', [1, 1, 1, 1]), metallicFactor=m.get('metal', 0 if m.get('orm') is None else 1), roughnessFactor=m.get('rough', 1)); d = dict(name=p.mat, pbrMetallicRoughness=pbr)
            if m.get('base') is not None: pbr['baseColorTexture'] = dict(index=tex(m['base'], p.mat + '_base'))
            if m.get('orm') is not None: i = tex(m['orm'], p.mat + '_orm'); pbr['metallicRoughnessTexture'] = dict(index=i); d['occlusionTexture'] = dict(index=i)
            if m.get('normal') is not None: d['normalTexture'] = dict(index=tex(m['normal'], p.mat + '_normal'))
            if m.get('alpha'): d['alphaMode'] = m['alpha'];
            if m.get('alpha') == 'MASK': d['alphaCutoff'] = m.get('cutoff', .35)
            if m.get('double'): d['doubleSided'] = True
            if m.get('extras'): d['extras'] = m['extras']
            g.j['materials'].append(d); mi[p.mat] = len(g.j['materials']) - 1
        J, Wt = top4(p.W)
        at = dict(POSITION=g.acc(p.P.astype(np.float32), 'VEC3', 34962, minmax=True), NORMAL=g.acc(p.N.astype(np.float32), 'VEC3', 34962), TEXCOORD_0=g.acc(p.UV.astype(np.float32), 'VEC2', 34962), JOINTS_0=g.acc(J, 'VEC4', 34962), WEIGHTS_0=g.acc(Wt, 'VEC4', 34962, normalized=True))
        if p.C is not None:
            C = p.C if p.C.ndim == 2 else np.stack([p.C] * 3, 1); C = C if C.shape[1] == 4 else np.hstack([C, np.ones((len(C), 4 - C.shape[1]))]); at['COLOR_0'] = g.acc((np.clip(C, 0, 1) * 255 + .5).astype(np.uint8), 'VEC4', 34962, normalized=True)
        pr = dict(attributes=at, indices=g.acc(p.T.astype(np.uint16 if len(p.P) < 65535 else np.uint32).reshape(-1), 'SCALAR', 34963), material=mi[p.mat]); me = dict(name=p.name, primitives=[pr])
        if p.morphs:
            pr['targets'] = [dict(POSITION=g.acc(a.astype(np.float32), 'VEC3', 34962, minmax=True), NORMAL=g.acc(n.astype(np.float32), 'VEC3', 34962)) for a, n in p.morphs.values()]
            me['extras'] = dict(targetNames=list(p.morphs)); me['weights'] = [0.] * len(p.morphs)
        g.j['meshes'].append(me); k = g.node(name=p.name, mesh=len(g.j['meshes']) - 1, skin=0); g.j['nodes'][0]['children'].append(k)
    if extras: g.j['nodes'][0]['extras'] = extras
    g.save(path)


def subset(P, *arrs, T=None):
    """Drop unused vertices. Returns new T and index."""
    u, inv = np.unique(T, return_inverse=True); return inv.reshape(T.shape), u
