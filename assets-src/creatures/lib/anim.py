"""Animation: every bone rests with the world's axes, clips are functions of time. Feet are placed on the ground first and
the legs are solved to reach them (constrained least squares around a preferred pose), so stance feet track the ground exactly.
+x rotation = nose down / foot swings back. Units: metres, seconds, degrees in the authoring calls."""
import numpy as np, math
from lib.geo import nz
D = math.pi/180
def Rx(a): c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def Ry(a): c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def Rz(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def axang(ax, a): ax = nz(np.asarray(ax, float)); K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); return np.eye(3)+math.sin(a)*K+(1-math.cos(a))*K@K
def m2q(M):
    M = np.asarray(M); q = np.empty(M.shape[:-2]+(4,)); K = np.empty(M.shape[:-2]+(4, 4)); m = lambda i, j: M[..., i, j]
    K[..., 0, 0] = m(0, 0)-m(1, 1)-m(2, 2); K[..., 1, 1] = m(1, 1)-m(0, 0)-m(2, 2); K[..., 2, 2] = m(2, 2)-m(0, 0)-m(1, 1); K[..., 3, 3] = m(0, 0)+m(1, 1)+m(2, 2)
    K[..., 0, 1] = K[..., 1, 0] = m(1, 0)+m(0, 1); K[..., 0, 2] = K[..., 2, 0] = m(2, 0)+m(0, 2); K[..., 1, 2] = K[..., 2, 1] = m(2, 1)+m(1, 2); K[..., 0, 3] = K[..., 3, 0] = m(2, 1)-m(1, 2); K[..., 1, 3] = K[..., 3, 1] = m(0, 2)-m(2, 0); K[..., 2, 3] = K[..., 3, 2] = m(1, 0)-m(0, 1)
    w, v = np.linalg.eigh(K/3); return v[..., :, 3]
def q2m(q): x, y, z, w = np.moveaxis(np.asarray(q, float), -1, 0); return np.stack([np.stack([1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], -1), np.stack([2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], -1), np.stack([2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)], -1)], -2)
def slerp(a, b, t):
    d = (a*b).sum(-1, keepdims=True); b = np.where(d < 0, -b, b); d = np.clip(np.abs(d), 0, 1); th = np.arccos(d); s = np.sin(th); k = s > 1e-5; t = np.asarray(t); wa = np.where(k, np.sin((1-t)*th)/np.where(k, s, 1), 1-t); wb = np.where(k, np.sin(t*th)/np.where(k, s, 1), t); q = a*wa+b*wb; return q/np.linalg.norm(q, axis=-1, keepdims=True)
ss = lambda a, b, x: (lambda t: t*t*(3-2*t))(min(1., max(0., (x-a)/(b-a))))
def keys(t, *kv):
    """smooth curve through (time, value) pairs"""
    if t <= kv[0][0]: return np.asarray(kv[0][1], float)
    for (a, x), (b, y) in zip(kv, kv[1:]):
        if t <= b: k = ss(a, b, t); return np.asarray(x, float)*(1-k)+np.asarray(y, float)*k
    return np.asarray(kv[-1][1], float)
class Rig:
    def __init__(s, J): s.n = [j[0] for j in J]; s.i = {n: k for k, n in enumerate(s.n)}; s.par = [s.i[j[1]] if j[1] else -1 for j in J]; s.p = np.array([j[2] for j in J], float); s.N = len(J)
class Pose:
    def __init__(s, r): s.r = r; s.R = np.tile(np.eye(3), (r.N, 1, 1)); s.T = np.zeros((r.N, 3)); s.S = np.ones((r.N, 3)); s.G = None
    def copy(s): q = Pose(s.r); q.R, q.T, q.S = s.R.copy(), s.T.copy(), s.S.copy(); return q
    def rot(s, n, x=0, y=0, z=0): i = s.r.i[n]; s.R[i] = s.R[i]@(Ry(y*D)@Rz(z*D)@Rx(x*D)); s.G = None; return s
    def set(s, n, x=0, y=0, z=0): i = s.r.i[n]; s.R[i] = Ry(y*D)@Rz(z*D)@Rx(x*D); s.G = None; return s
    def axis(s, n, ax, a): i = s.r.i[n]; s.R[i] = s.R[i]@axang(ax, a*D); s.G = None; return s
    def move(s, n, *v): s.T[s.r.i[n]] += v; s.G = None; return s
    def fk(s):
        r = s.r; G = np.empty((r.N, 3, 3)); P = np.empty((r.N, 3))
        for i in range(r.N):
            p = r.par[i]
            if p < 0: G[i] = s.R[i]; P[i] = r.p[i]+s.T[i]
            else: G[i] = G[p]@s.R[i]; P[i] = P[p]+G[p]@(r.p[i]-r.p[p]+s.T[i])
        s.G, s.P = G, P; return G, P
    def world(s, n, R):
        """give a bone a world orientation"""
        i = s.r.i[n]; G, P = s.fk(); s.R[i] = G[s.r.par[i]].T@R; s.G = None; return s
    def at(s, n, off=(0, 0, 0)): G, P = s.fk(); i = s.r.i[n]; return P[i]+G[i]@np.asarray(off, float)
    def solve(s, vars_, end, target, it=14, lam=1e-7, mask=(1, 1, 1)):
        """vars_: [(bone, axis, preferred deg, stiffness, lo, hi)] top to bottom, 'z' of a bone listed before its 'x'. end = (bone, rest-space offset)"""
        r = s.r; G, P = s.fk(); names = []; [names.append(v[0]) for v in vars_ if v[0] not in names]; eb = r.i[end[0]]; path = []; k = eb; top = r.i[names[0]]
        while True:
            path.append(k)
            if k == top: break
            k = r.par[k]
        path = path[::-1]; tp = r.par[top]; G0, P0 = G[tp], P[tp]; pr = np.array([v[2] for v in vars_])*D; w = 1/np.array([v[3] for v in vars_], float); lo = np.array([v[4] for v in vars_])*D; hi = np.array([v[5] for v in vars_])*D; a = pr.copy(); m = np.array(mask, bool); E = np.eye(3); fixed = {i: s.R[i] for i in path}
        def go(a):
            g, p = G0, P0; q = tp; ax = np.zeros((len(vars_), 3)); og = np.zeros((len(vars_), 3)); Rs = {}
            for i in path:
                p = p+g@(r.p[i]-r.p[q]+s.T[i]); R = E; any_ = False
                for vi, v in enumerate(vars_):
                    if r.i[v[0]] != i: continue
                    any_ = True; e = E['xyz'.index(v[1])]; ax[vi] = g@R@e; og[vi] = p; R = R@{'x': Rx, 'y': Ry, 'z': Rz}[v[1]](a[vi])
                if not any_: R = fixed[i]
                Rs[i] = R; g = g@R; q = i
            e = p+g@np.asarray(end[1], float); return e, np.cross(ax, e-og).T, Rs
        for _ in range(it):
            e, Jc, Rs = go(a); Jc = Jc[m]; rhs = (np.asarray(target, float)-e)[m]+Jc@(a-pr); an = pr+w*(Jc.T@np.linalg.solve((Jc*w)@Jc.T+lam*np.eye(m.sum()), rhs)); a = np.clip(a+np.clip(an-a, -.6, .6), lo, hi)
        e, _, Rs = go(a)
        for i in path: s.R[i] = Rs[i]
        s.G = None; s.err = float(np.linalg.norm((np.asarray(target, float)-e)[m])); return a/D
class Clip:
    def __init__(s, name, dur, fn, loop=True, speed=0., fps=30): s.name, s.dur, s.fn, s.loop, s.speed = name, dur, fn, loop, speed; s.n = max(2, int(round(dur*fps)))+1; s.t = np.linspace(0, dur, s.n)
    def bake(s, rig):
        s.err = 0; Q = []; T = []; S = []
        for i, t in enumerate(s.t):
            p = s.fn(0. if (s.loop and i == s.n-1) else t); Q.append(m2q(p.R)); T.append(p.T.copy()); S.append(p.S.copy())
        Q = np.array(Q); 
        for i in range(1, len(Q)): Q[i] *= np.where((Q[i]*Q[i-1]).sum(-1, keepdims=True) < 0, -1, 1)
        s.Q, s.T, s.S = Q, np.array(T), np.array(S); return s
def blend(a, b, k):
    p = Pose(a.r); p.R = q2m(slerp(m2q(a.R), m2q(b.R), k)); p.T = a.T*(1-k)+b.T*k; p.S = a.S*(1-k)+b.S*k; return p
def herm(a, b, va, vb, u): u2, u3 = u*u, u*u*u; return a*(2*u3-3*u2+1)+va*(u3-2*u2+u)+b*(-2*u3+3*u2)+vb*(u3-u2)
# ------------------------------------------------------------------ four-legged kit
S01 = lambda x: ss(0, 2.5, x)
class Quad:
    """shared by hart, wolf, sheep, hoarback. Bones: hips spine1 spine2 chest neck1..3 head ; fl_scap fl_upper fl_lower fl_cannon fl_foot ; hl_thigh hl_shank hl_cannon hl_foot"""
    def __init__(q, rig, toeF, toeH, heel=(0, 0)):
        """heel = length of the sole behind the toe tip (fore, hind): a foot that lands toe-up rocks on its heel, not on its toe"""
        q.r = rig; q.toe = {}; q.heel = heel
        for s in 'lr': k = 1 if s == 'l' else -1; q.toe['f'+s] = np.array(toeF)*[k, 1, 1]; q.toe['h'+s] = np.array(toeH)*[k, 1, 1]
        q.errs = []; q.reach = float(np.linalg.norm(q.r.p[rig.i['hl_thigh_l']]-q.toe['hl']))
    def leg(q, p, leg, toe, pitch=0., swing=0., carp=0., hock=0., yaw=0., stif=None, roll=0.):
        """leg 'fl','fr','hl','hr'. toe = where the toe tip is, pitch = foot pitch in degrees (toe down +), carp / hock = wanted extra fold"""
        fore = leg[0] == 'f'; sd = leg[1]; n = (['fl_scap_', 'fl_upper_', 'fl_lower_', 'fl_cannon_'] if fore else ['hl_thigh_', 'hl_shank_', 'hl_cannon_']); n = [a+sd for a in n]; ft = ('fl_foot_' if fore else 'hl_foot_')+sd; Rf = Ry(yaw*D)@Rx(pitch*D); d0 = q.r.p[q.r.i[ft]]-q.toe[leg]; pv = np.array([0, 0, -q.heel[0 if fore else 1]])*S01(-pitch); tgt = np.asarray(toe, float)+Ry(yaw*D)@pv+Rf@(d0-pv); k = 1 if sd == 'l' else -1
        off = q.r.p[q.r.i[ft]]-q.r.p[q.r.i[n[-1]]]
        if fore: v = [(n[0], 'x', 0, 5, -22, 22), (n[1], 'z', roll*k, 1.2, -30, 30), (n[1], 'x', -carp*.10, 1.6, -60, 60), (n[2], 'x', -carp*.62, 1.2, -110, 45), (n[3], 'x', carp, 14 if swing < .02 else 4, -4, 130)]
        else: v = [(n[0], 'z', roll*k, 1.2, -30, 30), (n[0], 'x', -hock*.45, 1.3, -70, 60), (n[1], 'x', hock*.95, 1.2, -45, 95), (n[2], 'x', -hock, 1.6, -110, 48)]
        p.solve(v, (n[-1], off), tgt); q.errs.append((leg, p.err, swing <= 0)); p.world(ft, Rf); return p
    def gait(q, p, t, T, v, duty, phase, lift, pit, fold, bias=(0, 0), side=0., sink=0., yaw=0.):
        """v ground speed, T stride time. phase / duty / lift / pit(toe-off, fold-back, reach) / fold(carpus, hock) per end"""
        for leg in ('fl', 'fr', 'hl', 'hr'):
            e = 0 if leg[0] == 'f' else 1; ph = (t/T-phase[leg]) % 1.; dy = duty[e]; E = v*T*dy; z0 = q.toe[leg]+np.array([(-side if leg[1] == 'l' else side), 0, 0]); zt = E*(.5+bias[e]); off, back, reach = pit[e]
            if ph < dy:
                u = ph/dy; toe = z0+[0, 0, zt-E*u]; pc = off*ss(.62, 1., u)+reach*(1-ss(0, .10, u)); toe[1] = 0
                q.leg(p, leg, toe, pc, 0., yaw=yaw)
            else:
                u = (ph-dy)/(1-dy); vs = -v*T*(1-dy); z = herm(zt-E, zt, max(vs, -.85*q.reach), max(vs*.55, -.32*q.reach), u); h = lift[e]*(u**1.15*(1-u)**1.55)/(.425**1.15*.575**1.55); toe = z0+[0, h, z]; pc = keys(u, (0, off), (.30, back), (.80, reach*.6), (1., reach)); f = math.sin(math.pi*min(1, u**.82))**1.25; q.leg(p, leg, toe, pc, f, carp=fold[e]*f if e == 0 else 0, hock=fold[e]*f if e == 1 else 0, yaw=yaw)
        return p
def gazeblink(p, t, blinks, lidax, close=90):
    for b in blinks:
        k = max(0., 1-abs(t-b)/.10); k = k*k*(3-2*k)
        if k > 0:
            for s in 'lr': ax = np.array(lidax)*([1, 1, 1] if s == 'l' else [-1, 1, 1]); p.axis('lid_'+s, ax if s == 'l' else -ax, -close*k if s == 'l' else -close*k)
    return p
