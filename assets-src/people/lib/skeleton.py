"""The one shared skeleton. Rest pose = MakeHuman A-pose; joint axes follow the UE-style axes of the
Quaternius library so its LOCAL rotations can be reused directly (see docs/PEOPLE.md)."""
from mhlib import *
from glbio import *
from xf import *
UAL1 = SRC + "/ual/Universal Animation Library[Standard]/Universal Animation Library[Standard]/Unreal-Godot/UAL1_Standard.glb"
UAL2 = SRC + "/ual/Universal Animation Library 2[Standard]/Universal Animation Library 2[Standard]/Unreal-Godot/UAL2_Standard.glb"
FING = ['thumb', 'index', 'middle', 'ring', 'pinky']
REF_HEIGHT = 1.75


def ual_rest(path=UAL1):
    j, b = read_glb(path); N = j['nodes']; par = {c: i for i, n in enumerate(N) for c in n.get('children', [])}
    G = {}
    def g(i):
        if i in G: return G[i]
        n = N[i]; q = np.array(n.get('rotation', [0, 0, 0, 1.])); t = np.array(n.get('translation', [0, 0, 0.]))
        if i in par: Q, T = g(par[i]); q, t = qmul(Q, q), T + qrot(Q, t)
        G[i] = (qnorm(q), t); return G[i]
    return {n['name']: g(i) for i, n in enumerate(N)}


def names():
    L = ['root', 'pelvis', 'spine_01', 'spine_02', 'spine_03', 'neck_01', 'Head', 'eye_l', 'eye_r']
    P = [None, 'root', 'pelvis', 'spine_01', 'spine_02', 'spine_03', 'neck_01', 'Head', 'Head']
    for s in 'lr':
        ch = [('clavicle', 'spine_03'), ('upperarm', 'clavicle'), ('lowerarm', 'upperarm'), ('lowerarm_twist', 'lowerarm'), ('hand', 'lowerarm')]
        for a, p in ch: L.append(f'{a}_{s}'); P.append(p if p == 'spine_03' else f'{p}_{s}')
        for f in FING:
            for k in (1, 2, 3): L.append(f'{f}_0{k}_{s}'); P.append(f'hand_{s}' if k == 1 else f'{f}_0{k-1}_{s}')
    for s in 'lr':
        for a, p in [('thigh', 'pelvis'), ('calf', 'thigh'), ('foot', 'calf'), ('ball', 'foot')]: L.append(f'{a}_{s}'); P.append('pelvis' if p == 'pelvis' else f'{p}_{s}')
    for c in 'lmr':
        for k in (1, 2, 3, 4): L.append(f'cloak_{c}_0{k}'); P.append('spine_03' if k == 1 else f'cloak_{c}_0{k-1}')
    return L, [(-1 if p is None else L.index(p)) for p in P]


NAMES, PAR = names()
IDX = {n: i for i, n in enumerate(NAMES)}
NJ = len(NAMES)


def ref_shape():
    c = WORK + '/refshape.npy'
    if not os.path.exists(c): np.save(c, build_shape(dict(caucasian=1, gender=.5, age=.5, muscle=.5, weight=.5), {}))
    return np.load(c)


def raw_joints(V):
    """MakeHuman joint cubes -> our joint names (own proportions, own space)."""
    h, t = rig_joints(V); J = {}
    for k, p in h.items(): J[{'head': 'Head', 'Root': 'root'}.get(k, k)] = p
    for s in 'lr':
        J[f'eye_{s}'] = jpos(V, f'joint-{s}-eye')
        J[f'lowerarm_twist_{s}'] = .5 * (J[f'lowerarm_{s}'] + J[f'hand_{s}'])
        for i, f in enumerate(FING): J[f'{f}_tip_{s}'] = t[f'{f}_03_{s}']
        J[f'toe_{s}'] = t[f'ball_{s}']
    J['top'] = V[:13380][np.argmax(V[:13380, 1])]
    return J


def build():
    c = WORK + '/skeleton.npz'
    if os.path.exists(c):
        d = np.load(c); return dict(pos=d['pos'], rot=d['rot'], scale=float(d['scale']), ground=float(d['ground']))
    V = ref_shape(); ground = V[:13380, 1].min(); sc = REF_HEIGHT / (V[:13380, 1].max() - ground)
    J = {k: (p - [0, ground, 0]) * sc for k, p in raw_joints(V).items()}
    J['root'] = np.zeros(3)
    U = ual_rest(); Ur = {k: q2m(v[0]) for k, v in U.items()}; Up = {k: v[1] for k, v in U.items()}
    R = {}
    I3 = np.eye(3)
    for k in ('pelvis', 'spine_01', 'spine_02', 'spine_03', 'neck_01', 'Head'): R[k] = Ur[k]
    R['root'] = I3; R['eye_l'] = R['eye_r'] = I3
    up = np.array([0, 1., 0])
    for s in 'lr':
        R[f'clavicle_{s}'] = Ur[f'clavicle_{s}']
        d_u, d_l = J[f'lowerarm_{s}'] - J[f'upperarm_{s}'], J[f'hand_{s}'] - J[f'lowerarm_{s}']
        hinge = norm(np.cross(d_u, d_l)); sh = Ur[f'lowerarm_{s}'][:, 0]
        # in the source the forearm flexes towards +Z from +/-X: hinge = cross(arm, +Z)
        shs = norm(np.cross(Up[f'hand_{s}'] - Up[f'lowerarm_{s}'], [0, 0, 1.]))
        for nm, d in (('upperarm', d_u), ('lowerarm', d_l)):
            sd = Ur[f'{nm}_{s}'][:, 1]; D = frame(norm(d), hinge) @ frame(sd, shs).T; R[f'{nm}_{s}'] = D @ Ur[f'{nm}_{s}']
        R[f'lowerarm_twist_{s}'] = R[f'lowerarm_{s}']
        sa = Up[f'index_01_{s}'] - Up[f'pinky_01_{s}']; ta = J[f'index_01_{s}'] - J[f'pinky_01_{s}']
        sd = Up[f'middle_01_{s}'] - Up[f'hand_{s}']; td = J[f'middle_01_{s}'] - J[f'hand_{s}']
        Dh = frame(norm(td), ta) @ frame(norm(sd), sa).T; R[f'hand_{s}'] = Dh @ Ur[f'hand_{s}']
        spn, tpn = np.cross(sd, sa), np.cross(td, ta)
        for f in FING:
            for k in (1, 2, 3):
                n = f'{f}_0{k}_{s}'; nx = f'{f}_0{k+1}_{s}' if k < 3 else f'{f}_tip_{s}'
                td = norm(J[nx] - J[n]); sd = Ur[n][:, 1]
                a, b_ = (sa, ta) if f != 'thumb' else (spn, tpn)
                R[n] = frame(td, b_) @ frame(sd, a).T @ Ur[n]
        # legs
        fh = J[f'ball_{s}'] - J[f'foot_{s}']; fh = norm(fh * [1, 0, 1]); sfh = Up[f'ball_{s}'] - Up[f'foot_{s}']; sfh = norm(sfh * [1, 0, 1])
        lat, slat = np.cross(up, fh), np.cross(up, sfh)
        for nm, nx in (('thigh', 'calf'), ('calf', 'foot')):
            td = norm(J[f'{nx}_{s}'] - J[f'{nm}_{s}']); sd = norm(Up[f'{nx}_{s}'] - Up[f'{nm}_{s}'])
            R[f'{nm}_{s}'] = frame(td, lat) @ frame(sd, slat).T @ Ur[f'{nm}_{s}']
        Dy = np.stack([lat, up, fh], 1) @ np.stack([slat, up, sfh], 1).T
        for nm in ('foot', 'ball'): R[f'{nm}_{s}'] = Dy @ Ur[f'{nm}_{s}']
    # cloak chains: hang down the back from the shoulder line
    sh_y = J['upperarm_l'][1] + .055; bz = -.10
    ys = [sh_y, sh_y - .27, sh_y - .56, sh_y - .86]; zs = [bz + .01, bz - .05, bz - .07, bz - .09]
    for c_, x in (('l', .15), ('m', 0.), ('r', -.15)):
        for k in range(4):
            J[f'cloak_{c_}_0{k+1}'] = np.array([x * (1 + .15 * k), ys[k], zs[k]]); R[f'cloak_{c_}_0{k+1}'] = np.diag([1., -1, -1])
    pos = np.array([J[n] for n in NAMES]); rot = np.array([R[n] for n in NAMES])
    # mirror clean-up
    for i, n in enumerate(NAMES):
        if n.endswith('_l') or n.startswith('cloak_l'):
            k = IDX[n[:-2] + '_r' if n.endswith('_l') else n.replace('cloak_l', 'cloak_r')]; M = np.diag([-1., 1, 1])
            p = .5 * (pos[i] + pos[k] * [-1, 1, 1]); pos[i] = p; pos[k] = p * [-1, 1, 1]
        elif not n.endswith('_r') and not n.startswith('cloak_r'): pos[i][0] = 0
    np.savez(c, pos=pos, rot=rot, scale=sc, ground=ground, tips=np.array([J[f'{f}_tip_{s}'] for s in 'lr' for f in FING]), toe=np.array([J['toe_l'], J['toe_r']]))
    return build()


def locals_(pos, rot):
    lt, lr = np.zeros((NJ, 3)), np.zeros((NJ, 3, 3))
    for i, p in enumerate(PAR):
        if p < 0: lt[i] = pos[i]; lr[i] = rot[i]
        else: lt[i] = rot[p].T @ (pos[i] - pos[p]); lr[i] = rot[p].T @ rot[i]
    return lt, m2q(lr)


def base_weights():
    """(NV, NJ) dense skin weights for the base mesh, from the CC0 game_engine weights, plus twist joints."""
    c = WORK + '/bw.npy'
    if os.path.exists(c): return np.load(c)
    W = np.zeros((NV, NJ), np.float32)
    for k, L in weights().items():
        n = {'head': 'Head', 'Root': 'root'}.get(k, k)
        if L: a = np.array(L); W[a[:, 0].astype(int), IDX[n]] += a[:, 1]
    V = ref_shape(); J = raw_joints(V)
    for s in 'lr':
        a, b = J[f'lowerarm_{s}'], J[f'hand_{s}']; t = ((V - a) @ (b - a)) / ((b - a) @ (b - a)); k = smooth(.25, .85, t)
        w = W[:, IDX[f'lowerarm_{s}']].copy(); W[:, IDX[f'lowerarm_twist_{s}']] = w * k; W[:, IDX[f'lowerarm_{s}']] = w * (1 - k)
    s = W.sum(1); z = s < 1e-6
    # helper vertices without weights: copy from nearest body vertex
    if z.any():
        from scipy.spatial import cKDTree
        ok = np.where(~z & (np.arange(NV) < 13380))[0]; _, i = cKDTree(V[ok]).query(V[z]); W[z] = W[ok[i]]; s = W.sum(1)
    W /= s[:, None]; np.save(c, W); return W


def to_shared(V, Wb=None, head_scale=1.0):
    """Warp an individual's morphed base mesh onto the shared skeleton (per-bone stretch, blended by weights).
    Returns warped vertices, and eye positions."""
    sk = build(); W = base_weights() if Wb is None else Wb
    J = raw_joints(V); g = V[:13380, 1].min(); H = V[:13380, 1].max() - g
    # uniform pre-scale so hip height matches
    hip = .5 * (J['thigh_l'][1] + J['thigh_r'][1]) - g; sc = (sk['pos'][IDX['thigh_l']][1]) / hip
    P = {k: (p - [0, g, 0]) * sc for k, p in J.items()}; X = (V - [0, g, 0]) * sc
    child = {'spine_01': 'spine_02', 'spine_02': 'spine_03', 'spine_03': 'neck_01', 'neck_01': 'Head', 'pelvis': 'spine_01'}
    for s in 'lr':
        child |= {f'clavicle_{s}': f'upperarm_{s}', f'upperarm_{s}': f'lowerarm_{s}', f'lowerarm_{s}': f'hand_{s}', f'lowerarm_twist_{s}': f'hand_{s}', f'hand_{s}': f'middle_01_{s}', f'thigh_{s}': f'calf_{s}', f'calf_{s}': f'foot_{s}', f'foot_{s}': f'ball_{s}'}
        for f in FING:
            for k in (1, 2): child[f'{f}_0{k}_{s}'] = f'{f}_0{k+1}_{s}'
    out = np.zeros_like(X)
    for n, i in IDX.items():
        w = W[:, i]
        if w.max() <= 0: continue
        o = P[n]; O = sk['pos'][i]; Y = X - o
        if n in child and n not in ('pelvis',):
            a = P[child[n]] - o; b = sk['pos'][IDX[child[n]]] - O; la, lb = np.linalg.norm(a), np.linalg.norm(b); ah = a / la
            t = Y @ ah; Y = Y + np.outer(t * (lb / la - 1), ah); Y = Y @ q2m(qfromto(a, b)).T
        if n == 'Head': Y = Y * head_scale
        out += w[:, None] * (Y + O)
    eyes = {s: (P[f'eye_{s}'] - P['Head']) * head_scale + sk['pos'][IDX['Head']] for s in 'lr'}
    return out, eyes, sc
if __name__ == '__main__':
    s = build(); print(NJ, s['scale'], s['ground'])
    for n, p, r in zip(NAMES, s['pos'], s['rot']):
        if not n.endswith('_r'): print(n, p.round(3), 'Y', r[:, 1].round(2), 'X', r[:, 0].round(2))
    W = base_weights(); print(W.shape, (W > 0.01).sum(1).max())
