"""Geometry helpers: decimation, tubes, ears, eyes, lids, fur cards, bone-heat weights."""
import numpy as np, math, fast_simplification
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix, diags
from scipy.sparse.linalg import splu
from lib.clay import normals
from lib import sdf
A = lambda *x: np.array(x, float)
def nz(v): return v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def sub(v, f): u, inv = np.unique(f, return_inverse=True); return u, inv.reshape(-1, 3)
def decimate(v, f, n, warp=()):
    """quadric decimation; warp = [(centre, radius, gain)] spends more triangles near those places"""
    w = v.copy()
    for c, r, g in warp:
        c = np.array(c, float); d = w-c; l = np.linalg.norm((v-c)/np.array(r, float), axis=1, keepdims=True); w = c+d*(1+g*np.exp(-l**2))
    o, g = fast_simplification.simplify(w.astype(np.float32), f.astype(np.int32), target_count=n, agg=5); _, i = cKDTree(w).query(o); v2 = v[i]; f2 = g
    k = (f2[:, 0] != f2[:, 1]) & (f2[:, 1] != f2[:, 2]) & (f2[:, 0] != f2[:, 2]); u, inv = sub(v2, f2[k]); return v2[u], inv
def frames(P, up=None):
    T = np.gradient(P, axis=0); T = nz(T)
    if up is not None: up = np.asarray(up, float); N = nz(up-T*(T@up)[:, None]); return T, N, np.cross(T, N)
    N = np.cross(T[0], [.3, 1, .2]); N /= np.linalg.norm(N); Ns = [N]
    for i in range(1, len(P)): N = Ns[-1]-T[i]*(Ns[-1]@T[i]); N /= np.linalg.norm(N); Ns.append(N)
    N = np.array(Ns); return T, N, np.cross(T, N)
def tube(P, R, sides=6, flat=1., up=None, tip=True, base=False):
    """returns v,f,aux ; aux = (metres along, fraction along, cos, sin)"""
    P = np.asarray(P, float); R = np.asarray(R, float); T, N, B = frames(P, up); a = np.arange(sides+1)/sides*2*np.pi; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; v = []; x = []
    for i in range(len(P)):
        v.append(P[i]+R[i]*(np.cos(a)[:, None]*N[i]+np.sin(a)[:, None]*B[i]*flat)); x.append(np.stack([0*a+L[i], 0*a+L[i]/L[-1], np.cos(a), np.sin(a)], 1))
    v = np.vstack(v); x = np.vstack(x); f = []; m = sides+1
    for i in range(len(P)-1):
        for j in range(sides): p = i*m+j; f += [(p, p+1, p+m), (p+1, p+m+1, p+m)]
    if tip: v = np.vstack([v, P[-1:]+T[-1:]*R[-1]]); x = np.vstack([x, [[L[-1], 1, 1, 0]]]); k = len(v)-1; f += [((len(P)-1)*m+j, (len(P)-1)*m+j+1, k) for j in range(sides)]
    f = np.array(f); fn = np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]]); cen = np.vstack([np.repeat(P, m, 0)]+([P[-1:]] if tip else []))
    if ((v[f].mean(1)-cen[f].mean(1))*fn).sum() < 0: f = f[:, ::-1]
    n = nz(v-cen); 
    if tip: n[-1] = T[-1]
    return v, f, x, n
def ear(base, tip, front, w, cup=.45, nt=7, nu=6, th=.0025, curl=.0, root=.45):
    """cupped leaf. front = direction the opening faces. aux: (t, u, side 0 back / 1 inside, 0)"""
    base, tip, front = map(lambda q: np.asarray(q, float), (base, tip, front)); ax = nz(tip-base); L = np.linalg.norm(tip-base); front = nz(front-ax*(front@ax)); sd = np.cross(ax, front); V = []; X = []; F = []; NN = []
    for side in (0, 1):
        o = sum(len(q) for q in V); g = []; x = []
        for i in range(nt+1):
            t = i/nt; W = w*(root+(1-root)*math.sin(min(1, t/.42)*math.pi/2))*max(1-max(0, t-.42)/.58, 0)**.62 if t > 0 else w*root; c = base+ax*L*t-front*curl*L*t*t; dep = cup*(1-.45*t)
            for j in range(nu+1): u = j/nu*2-1; a = u*(1.25+.9*(1-t)**2); g.append(c+sd*W*math.sin(a)/1.0*.95+front*(W*dep*(1-math.cos(a))*1.25+(th if side else 0))); x.append((t, u, side, 0))
        g = np.array(g); f = []
        for i in range(nt):
            for j in range(nu): p = i*(nu+1)+j; f += [(p, p+1, p+nu+1), (p+1, p+nu+2, p+nu+1)]
        f = np.array(f); fn = np.cross(g[f[:, 1]]-g[f[:, 0]], g[f[:, 2]]-g[f[:, 0]]); a = np.linalg.norm(fn, axis=1); f = f[a > 1e-9]; fn = fn[a > 1e-9]
        if (fn@front).sum()*(1 if side else -1) < 0: f = f[:, ::-1]
        NN.append(normals(g, f)); V.append(g); X.append(np.array(x)); F.append(f+o)
    return np.vstack(V), np.vstack(F), np.vstack(X), np.vstack(NN)
def eyeball(c, r, axis, up=(0, 1, 0), rings=(0, .30, .56, .78, .93, 1.0), seg=10):
    """front half of a sphere, mapped flat onto the eye tile. aux x,y in -1..1"""
    axis = nz(np.asarray(axis, float)); rx = nz(np.cross(up, axis)); ry = np.cross(axis, rx); v = [c+axis*r]; x = [(0, 0, 0, 0)]; f = []
    for i, q in enumerate(rings[1:]):
        for j in range(seg): a = 2*np.pi*(j+.5*(i % 2))/seg; X_, Y_ = q*math.cos(a), q*math.sin(a); v.append(c+r*(rx*X_+ry*Y_+axis*math.sqrt(max(0, 1-q*q)))); x.append((X_, Y_, 0, 0))
    f += [(0, 1+j, 1+(j+1) % seg) for j in range(seg)]
    for i in range(len(rings)-2):
        for j in range(seg):
            a, b = 1+i*seg+j, 1+i*seg+(j+1) % seg; o = 1+(i+1)*seg; j2 = j if i % 2 else j+1; c0, c1 = o+(j2-1) % seg, o+j2 % seg
            f += [(a, c0, c1), (a, c1, b)] if True else []
    v = np.array(v); f = np.array(f); fn = np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]]); f[(fn*(v[f].mean(1)-c)).sum(1) < 0] = f[(fn*(v[f].mean(1)-c)).sum(1) < 0][:, ::-1]; return v, f, np.array(x), nz(v-c)
def lid(c, r, axis, th0, th1, up=(0, 1, 0), nu=8, nv=3, span=.96, bulge=.0):
    """a strip of sphere hinged on the eye corners, from angle th0 (free edge) to th1. aux: (0 at free edge..1, along, 0,0)"""
    axis = nz(np.asarray(axis, float)); rx = nz(np.cross(up, axis)); ry = np.cross(axis, rx); v = []; x = []; f = []
    for i in range(nv+1):
        th = th0+(th1-th0)*(i/nv)
        for j in range(nu+1): p = math.pi*(.5+span*(j/nu-.5)); rr = r*(1+(.05 if i == 0 else 0)); v.append(c+rr*(math.cos(p)*rx+math.sin(p)*(math.cos(th)*axis+math.sin(th)*ry))); x.append((i/nv, j/nu, 0, 0))
    for i in range(nv):
        for j in range(nu): a = i*(nu+1)+j; f += [(a, a+1, a+nu+1), (a+1, a+nu+2, a+nu+1)]
    v = np.array(v); f = np.array(f); fn = np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]])
    if ((v[f].mean(1)-c)*fn).sum() < 0: f = f[:, ::-1]
    return v, f, np.array(x), nz(v-c), rx
# ------------------------------------------------------------------ weights
def segd(P, a, b): a = np.asarray(a, float); b = np.asarray(b, float); ab = b-a; t = np.clip(((P-a)@ab)/max(ab@ab, 1e-12), 0, 1); q = a+t[:, None]*ab; return np.linalg.norm(P-q, axis=1), q
def laplacian(v, f):
    n = len(v); I = []; Jx = []; Wt = []
    for a, b, c in ((0, 1, 2), (1, 2, 0), (2, 0, 1)):
        e1 = v[f[:, a]]-v[f[:, c]]; e2 = v[f[:, b]]-v[f[:, c]]; cot = (e1*e2).sum(1)/np.maximum(np.linalg.norm(np.cross(e1, e2), axis=1), 1e-9); cot = np.clip(cot, .02, 10)/2; I += [f[:, a], f[:, b]]; Jx += [f[:, b], f[:, a]]; Wt += [cot, cot]
    M = coo_matrix((np.concatenate(Wt), (np.concatenate(I), np.concatenate(Jx))), (n, n)).tocsr(); ar = np.zeros(n); fa = np.linalg.norm(np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]]), axis=1)/6
    for i in range(3): np.add.at(ar, f[:, i], fa)
    return diags(np.asarray(M.sum(1)).ravel())-M, ar
def heat(v, f, segs, NJ, S, c=.6, smooth=0):
    """segs: [(joint index, a, b, reach)] ; weld-free half mesh. Pinocchio-style bone heat with visibility from the sculpt itself."""
    K = S.pack(); D = []; Q = []
    for j, a, b, r in segs: d, q = segd(v, a, b); D.append(d/r); Q.append(q)
    D = np.array(D).T; vis = np.zeros_like(D, bool)
    for i in range(len(segs)):
        ok = np.ones(len(v), bool)
        for t in (.12, .3, .5, .7, .88): ok &= sdf.evalp(v+(Q[i]-v)*t, *K) < .004+.02*0
        vis[:, i] = ok
    Dv = np.where(vis, D, D*2.5+.02); near = Dv.min(1); p = (Dv <= near[:, None]*1.001+1e-6).astype(float); p /= p.sum(1, keepdims=True); L, ar = laplacian(v, f); H = c/np.maximum(near, .004)**2*ar; lu = splu((L+diags(H)).tocsc()); W = np.zeros((len(v), NJ))
    for i, (j, a, b, r) in enumerate(segs): W[:, j] += lu.solve(H*p[:, i])
    W = np.clip(W, 0, None); return W/W.sum(1, keepdims=True)
def diffuse(v, f, W, t):
    L, ar = laplacian(v, f); lu = splu((diags(ar)+t*L).tocsc()); W = np.stack([lu.solve(ar*W[:, i]) if W[:, i].any() else W[:, i] for i in range(W.shape[1])], 1); W = np.clip(W, 0, None); return W/W.sum(1, keepdims=True)
# ------------------------------------------------------------------ fur cards
def cards(rng, v, f, dens, S, flow, n, length, width, tiles, lift=.35, droop=.0, seg=2, fin=.8, sink=.012, curl=.0, jitter=.25, both=True, dirf=None):
    """scatter hair cards over the (half) body where dens(P,N)>0; returns lists v,f,n,(tile,s,t),root index of nearest body vertex"""
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]; ar = np.linalg.norm(np.cross(b-a, c-a), axis=1)/2; cc = (a+b+c)/3; N0 = sdf.grad(S, cc, .008); d = np.clip(dens(cc, N0), 0, None)*ar
    if d.sum() <= 0: return None
    # stratified so tufts do not clump
    cs = np.cumsum(d)/d.sum(); m = n*6; pf = np.searchsorted(cs, (np.arange(m)+rng.random(m))/m); pf = np.minimum(pf, len(f)-1); u = rng.random((m, 2)); q = u.sum(1) > 1; u[q] = 1-u[q]; P = a[pf]+(b-a)[pf]*u[:, :1]+(c-a)[pf]*u[:, 1:]
    if both: P[:, 0] *= rng.choice([-1, 1], m)
    w0 = d[pf]/np.maximum(ar[pf], 1e-12); w0 = w0/w0.max(); w0 = np.where(w0 < .15, 0, w0)   # no strays far from where the hair belongs
    keep = [int(np.argmax(w0*rng.random(m)))]; dist = np.linalg.norm(P-P[keep[0]], axis=1)
    while len(keep) < n: i = int(np.argmax(dist*w0**.5)); keep.append(i); dist = np.minimum(dist, np.linalg.norm(P-P[i], axis=1))
    P = P[keep]; sg = np.sign(P[:, 0]+1e-9)[:, None]*A(1, 0, 0)+A(0, 1, 1); Pm = P*sg; Nn = sdf.grad(S, Pm, .008); Fl = nz(flow(Pm, Nn)); Nn = Nn*sg; Fl = Fl*sg; V = []; F = []; NN = []; X = []; o = 0; L = length(Pm) if callable(length) else np.full(n, length); Wd = width(Pm) if callable(width) else np.full(n, width); RI = []
    for i in range(n):
        p, nn, fl = P[i]-Nn[i]*sink, Nn[i], nz(Fl[i]+rng.normal(0, jitter, 3)*.5); fl = nz(fl-nn*(fl@nn)); l = L[i]*(.75+.5*rng.random()); lf = lift*(.6+.8*rng.random()); d0 = nz(fl*math.cos(lf)+nn*math.sin(lf)); bi = np.cross(nn, d0); ph = rng.uniform(-fin, fin)*math.pi/2; w = nz(bi*math.cos(ph)+nn*math.sin(ph)); w = nz(w-d0*(w@d0)); q = p.copy(); dd = d0; tl = int(rng.choice(tiles)); fl_ = rng.random() < .5; wd = Wd[i]*(.8+.4*rng.random())
        for k in range(seg+1):
            t = k/seg; V += [q-w*wd*.5, q+w*wd*.5]; s0, s1 = (0, 1) if fl_ else (1, 0); X += [(tl, s0, t), (tl, s1, t)]; ln = nz(nn*.75+dd*.25*0+nn*0+A(0, .15, 0)); NN += [ln, ln]; dd = nz(dd+A(0, -1, 0)*droop/seg*1.0-nn*curl/seg); q = q+dd*l/seg; RI += [P[i]]*2
        for k in range(seg):
            g = o+k*2; tr = [(g, g+1, g+2), (g+1, g+3, g+2)]; 
            if np.cross(V[g+1]-V[g], V[g+2]-V[g])@nn < 0: tr = [t_[::-1] for t_ in tr]
            F += tr
        o += (seg+1)*2
    return np.array(V), np.array(F), np.array(NN), np.array(X, float), np.array(RI)
