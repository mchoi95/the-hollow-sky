"""Reader for MakeHuman's simple, CC0 data formats (base mesh, targets, rigs, .mhclo proxies).
Own code; no MakeHuman/MPFB program logic is used, only their CC0 data files."""
import os, gzip, json, itertools, functools
import numpy as np

SP = os.environ.get('PEOPLE_SCRATCH', '/tmp/claude-0/s/517447042431/scratchpad')
SRC = SP + '/src'
WORK = SP + '/pw'
MPFB = SRC + '/mpfb2/src/mpfb/data'
MHD = SRC + '/mhdeb/x/usr/share/makehuman/data'
OUT = '/home/user/the-hollow-sky/public/assets/people'
ASRC = '/home/user/the-hollow-sky/assets-src/people'
os.makedirs(WORK, exist_ok=True)
S = 0.1  # decimetres -> metres


def load_obj(path):
    V, VT, F, FT, G = [], [], [], [], []
    g = ''
    for ln in open(path):
        p = ln.split()
        if not p: continue
        if p[0] == 'v': V.append([float(x) for x in p[1:4]])
        elif p[0] == 'vt': VT.append([float(x) for x in p[1:3]])
        elif p[0] == 'g': g = p[1]
        elif p[0] == 'f':
            a = [q.split('/') for q in p[1:]]
            F.append([int(q[0]) - 1 for q in a]); FT.append([int(q[1]) - 1 if len(q) > 1 and q[1] else -1 for q in a]); G.append(g)
    return np.array(V), np.array(VT), F, FT, G


@functools.lru_cache(None)
def base():
    c = WORK + '/base.npz'
    if not os.path.exists(c):
        V, VT, F, FT, G = load_obj(MPFB + '/3dobjs/base.obj')
        F4 = np.array([f if len(f) == 4 else f + [f[0]] for f in F]); FT4 = np.array([f if len(f) == 4 else f + [f[0]] for f in FT])
        np.savez(c, V=V, VT=VT, F=F4, FT=FT4, G=np.array(G))
    d = np.load(c)
    return {k: d[k] for k in d}


NV = 19158


@functools.lru_cache(None)
def target(rel):
    p = f'{MPFB}/targets/{rel}.target.gz'
    idx, d = [], []
    with gzip.open(p, 'rt') as f:
        for ln in f:
            if ln.startswith('#') or not ln.strip(): continue
            a = ln.split(); idx.append(int(a[0])); d.append([float(x) for x in a[1:4]])
    return np.array(idx, int), np.array(d).reshape(-1, 3)


def has_target(rel): return os.path.exists(f'{MPFB}/targets/{rel}.target.gz')


def add_target(V, rel, w):
    if abs(w) < 1e-5: return
    i, d = target(rel); V[i] += w * d


def _split(v, parts):
    for lo, hi, a, b in parts:
        if v <= hi:
            t = np.clip((v - lo) / (hi - lo), 0, 1); return {a: 1 - t, b: t}
    return {parts[-1][3]: 1.0}


def macro_weights(m):
    race = dict(caucasian=m.get('caucasian', 0), asian=m.get('asian', 0), african=m.get('african', 0))
    s = sum(race.values()); race = {k: v / s for k, v in race.items() if v > 0}
    g = {'female': 1 - m['gender'], 'male': m['gender']}
    age = _split(m['age'], [(0, .1875, 'baby', 'child'), (.1875, .5, 'child', 'young'), (.5, 1, 'young', 'old')])
    mus = _split(m.get('muscle', .5), [(0, .5, 'minmuscle', 'averagemuscle'), (.5, 1, 'averagemuscle', 'maxmuscle')])
    wt = _split(m.get('weight', .5), [(0, .5, 'minweight', 'averageweight'), (.5, 1, 'averageweight', 'maxweight')])
    pr = _split(m.get('proportions', .5), [(0, .5, 'uncommonproportions', ''), (.5, 1, '', 'idealproportions')])
    ht = _split(m.get('height', .5), [(0, .5, 'minheight', ''), (.5, 1, '', 'maxheight')])
    cup = _split(m.get('cupsize', .5), [(0, .5, 'mincup', 'averagecup'), (.5, 1, 'averagecup', 'maxcup')])
    fir = _split(m.get('firmness', .5), [(0, .5, 'minfirmness', 'averagefirmness'), (.5, 1, 'averagefirmness', 'maxfirmness')])
    return race, g, age, mus, wt, pr, ht, cup, fir


def macro_apply(V, m):
    race, g, age, mus, wt, pr, ht, cup, fir = macro_weights(m)
    miss = []
    def go(parts, fmt):
        for combo in itertools.product(*[p.items() for p in parts]):
            w = np.prod([c[1] for c in combo])
            if w < 1e-4 or any(c[0] == '' for c in combo): continue
            rel = fmt.format(*[c[0] for c in combo])
            if has_target(rel): add_target(V, rel, w)
            else: miss.append(rel)
    go([race, g, age], 'macrodetails/{}-{}-{}')
    go([g, age, mus, wt], 'macrodetails/universal-{}-{}-{}-{}')
    go([g, age, mus, wt, pr], 'macrodetails/proportions/{}-{}-{}-{}-{}')
    go([g, age, mus, wt, ht], 'macrodetails/height/{}-{}-{}-{}-{}')
    go([g, age, mus, wt, cup, fir], 'breast/{}-{}-{}-{}-{}-{}')
    return miss


def build_shape(macro, details, head_only=None):
    """macro dict + {target path: weight}; keys starting with 'lr:' apply to both l- and r- variants."""
    V = base()['V'].copy()
    macro_apply(V, macro)
    for k, w in details.items():
        if k.startswith('lr:'):
            d, n = k[3:].split('/'); add_target(V, f'{d}/l-{n}', w); add_target(V, f'{d}/r-{n}', w)
        else: add_target(V, k, w)
    return V * S


@functools.lru_cache(None)
def vgroups():
    g = json.load(open(MPFB + '/mesh_metadata/basemesh_vertex_groups.json'))
    return {k: np.concatenate([np.arange(a, b + 1) for a, b in v]) for k, v in g.items()}


def jpos(V, name): return V[vgroups()[name]].mean(0)


@functools.lru_cache(None)
def rig():
    r = json.load(open(MPFB + '/rigs/standard/rig.game_engine.json')); return r.get('bones', r)


@functools.lru_cache(None)
def weights():
    return json.load(open(MPFB + '/rigs/standard/weights.game_engine.json'))['weights']


def rig_joints(V):
    return {k: jpos(V, b['head']['cube_name']) for k, b in rig().items()}, {k: jpos(V, b['tail']['cube_name']) if 'cube_name' in b['tail'] else None for k, b in rig().items()}


class Proxy:
    """.mhclo: each proxy vertex = barycentric point on a base triangle + scaled offset."""
    def __init__(self, path):
        self.dir = os.path.dirname(path); self.scale = {}; self.mat = None; self.delete = []
        refs, w, off = [], [], []
        mode = None; self.obj = None
        for ln in open(path):
            p = ln.split()
            if not p or p[0].startswith('#'): continue
            if p[0] == 'verts': mode = 'v'; continue
            if p[0] == 'delete_verts': mode = 'd'; continue
            if p[0] in ('x_scale', 'y_scale', 'z_scale'): self.scale['xyz'.index(p[0][0])] = (int(p[1]), int(p[2]), float(p[3])); continue
            if p[0] == 'obj_file': self.obj = p[1]; continue
            if p[0] == 'material': self.mat = p[1]; continue
            if not (p[0].lstrip('-').isdigit()): mode = None if mode != 'v' else mode; continue
            if mode == 'v':
                if len(p) == 1: refs.append([int(p[0])] * 3); w.append([1, 0, 0]); off.append([0, 0, 0])
                elif len(p) >= 6:
                    refs.append([int(x) for x in p[:3]]); w.append([float(x) for x in p[3:6]]); off.append([float(x) for x in p[6:9]] if len(p) >= 9 else [0, 0, 0])
        self.refs = np.array(refs); self.w = np.array(w); self.off = np.array(off, float)
        n = path.replace('.mhclo', '.npz')
        if os.path.exists(n):
            d = np.load(n); self.V0 = d['coord']; self.VT = d['texco']; self.F = d['fvert'].astype(int); self.FT = d['fuvs'].astype(int)
        else:
            V, VT, F, FT, _ = load_obj(os.path.join(self.dir, self.obj)); self.V0 = V; self.VT = VT
            self.F = np.array([f if len(f) == 4 else f + [f[0]] for f in F]); self.FT = np.array([f if len(f) == 4 else f + [f[0]] for f in FT])

    def fit(self, V):
        """V in metres (full 19158-vertex base)."""
        sc = np.ones(3)
        for ax, (a, b, d) in self.scale.items(): sc[ax] = abs(V[a, ax] - V[b, ax]) / (d * S)
        return np.einsum('ij,ijk->ik', self.w, V[self.refs]) + self.off * S * sc


def quads_to_tris(F, FT=None):
    """Quads -> tris, dropping the degenerate half of triangles stored as quads."""
    a = F[:, [0, 1, 2]]; b = F[:, [0, 2, 3]]; keep = (F[:, 3] != F[:, 0]) & (F[:, 3] != F[:, 2])
    T = np.concatenate([a, b[keep]])
    if FT is None: return T
    return T, np.concatenate([FT[:, [0, 1, 2]], FT[:, [0, 2, 3]][keep]])


def vnormals(V, T):
    fn = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    N = np.zeros_like(V)
    for i in range(3): np.add.at(N, T[:, i], fn)
    return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
