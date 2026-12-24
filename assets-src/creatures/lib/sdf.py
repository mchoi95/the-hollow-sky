"""Signed-distance sculpting. Everything is mirrored on |x|. Metres, +Y up, +Z forward.
A creature is a list of primitives folded together with a smooth union: lofts (spines, limbs, skulls with an
asymmetric egg-shaped section), ellipsoids (muscle, bone) and round cones; op 1 carves instead of adds."""
import numpy as np, math
from numba import njit, prange
from skimage.measure import marching_cubes

def cr(P, n):
    """Catmull-Rom through the rows of P, n steps a span"""
    P = np.asarray(P, float); Q = np.vstack([2*P[0]-P[1], P, 2*P[-1]-P[-2]]); o = []
    for i in range(1, len(Q)-2):
        a, b, c, d = Q[i-1:i+3]; t = np.linspace(0, 1, n, endpoint=False)[:, None]
        o.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t**2+(-a+3*b-3*c+d)*t**3))
    return np.vstack(o+[P[-1:]])

def eul(rx=0, ry=0, rz=0):
    cx, sx, cy, sy, cz, sz = math.cos(rx), math.sin(rx), math.cos(ry), math.sin(ry), math.cos(rz), math.sin(rz)
    X = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]); Y = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]); Z = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return Z@Y@X

class Frame:
    """a local frame, e.g. a skull: origin, pitch (nose down, radians), scale"""
    def __init__(s, o, pitch=0, scale=1., R=None): s.o = np.array(o, float); s.R = eul(pitch) if R is None else R; s.k = scale
    def p(s, a): return np.asarray(a, float)@s.R.T*s.k+s.o
    def v(s, a): return np.asarray(a, float)@s.R.T
    def inv(s, a): return (np.asarray(a, float)-s.o)@s.R/s.k

W0 = Frame((0, 0, 0))
class Sculpt:
    def __init__(s): s.P = []; s.L = []; s.LI = []; s.names = []; s.noise = []; s.lofts = {}; s.F = W0; s.ground = None; s.fine = []; s.fn = False
    def _add(s, row, name): s.P.append(row+[0.]*(24-len(row))); s.names.append(name); s.fine.append(s.fn)
    def ell(s, c, r, k=.05, rot=(0, 0, 0), op=0, name=''):
        R = s.F.R@eul(*rot); s._add([1, op, k*s.F.k, *s.F.p(c), *(np.array(r, float)*s.F.k), *R.ravel()], name)
    def cap(s, a, b, ra, rb, k=.05, op=0, name='', fx=1.):
        s._add([0, op, k*s.F.k, *s.F.p(a), *s.F.p(b), ra*s.F.k, rb*s.F.k, fx], name)
    def loft(s, rows, k=.05, side=(1, 0, 0), sub=8, op=0, name=''):
        """rows: x y z  r_up r_down r_side  [n_up n_down].  'up' = tangent x side"""
        A = np.array([list(r)+[2.1]*(8-len(r)) for r in rows], float); A[:, :3] = s.F.p(A[:, :3]); A[:, 3:6] *= s.F.k
        A = cr(A, sub); A[:, 3:6] = np.maximum(A[:, 3:6], .001); sd = s.F.v(np.array(side, float)); T = np.gradient(A[:, :3], axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
        S_ = sd-T*(T@sd)[:, None]; S_ /= np.linalg.norm(S_, axis=1, keepdims=True); U = np.cross(T, S_)
        i0 = sum(len(x) for x in s.L); s.L.append(np.hstack([A, S_, U, T])); s.LI.append((i0, i0+len(A))); s._add([2, op, k*s.F.k, i0, i0+len(A)], name); s.lofts[name] = np.hstack([A, S_, U, T])
    def limb(s, rows, k=.04, sub=6, op=0, name=''):
        """a leg by horizontal slices, drawn like a side view:  y  z_front z_back  x half_width  [n_front n_back]"""
        R = np.array([list(r)+[2.1]*(7-len(r)) for r in rows], float); R = cr(R, sub); R = R[np.argsort(-R[:, 0])]; n = len(R); A = np.zeros((n, 17)); A[:, 0] = R[:, 3]; A[:, 1] = R[:, 0]; c = (R[:, 1]+R[:, 2])/2; A[:, 2] = c; A[:, 3] = A[:, 4] = (R[:, 1]-R[:, 2])/2; A[:, 5] = R[:, 4]; A[:, 6] = R[:, 5]; A[:, 7] = R[:, 6]
        A[:, 3:6] = np.maximum(A[:, 3:6], .001); sl = np.gradient(A[:, 2], A[:, 1]); A[:, 8] = 1/np.sqrt(1+sl**2); A[:, 9] = 1; T = np.gradient(A[:, :3], axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
        i0 = sum(len(x) for x in s.L); s.L.append(A); s.LI.append((i0, i0+n)); s._add([3, op, k*s.F.k, i0, i0+n], name); s.lofts[name] = np.hstack([A[:, :14], T])
    def lump(s, c, r, amp, freq, stretch=(1, 1, 1), seed=0): s.noise.append([*c, *r, amp, *(np.array(freq)/np.array(stretch, float)), seed])
    def coarse(s):
        """the same sculpt without the hairline detail that only the normal map should carry"""
        c = Sculpt(); c.__dict__.update(s.__dict__); k = [i for i, f in enumerate(s.fine) if not f]; c.P = [s.P[i] for i in k]; c.names = [s.names[i] for i in k]; return c
    def pack(s):
        L = np.vstack(s.L) if s.L else np.zeros((1, 17)); N = np.array(s.noise, float) if s.noise else np.zeros((0, 11))
        P = np.array(s.P, float); B = np.zeros((len(P), 4))   # a bounding ball for every primitive, so far ones cost nothing
        for i, p in enumerate(P):
            if p[0] == 0: B[i, :3] = (p[3:6]+p[6:9])/2; B[i, 3] = np.linalg.norm(p[3:6]-p[6:9])/2+max(p[9], p[10])*max(1, p[11])
            elif p[0] == 1: B[i, :3] = p[3:6]; B[i, 3] = max(p[6:9])
            else: q = L[int(p[3]):int(p[4])]; B[i, :3] = (q[:, :3].max(0)+q[:, :3].min(0))/2; B[i, 3] = (np.linalg.norm(q[:, :3]-B[i, :3], axis=1)+np.hypot(q[:, 5], np.maximum(q[:, 3], q[:, 4]))).max()
        P[:, 20:24] = B; return P, L, N, -1e9 if s.ground is None else float(s.ground)

@njit(cache=True, fastmath=True)
def smin(a, b, k):
    h = max(k-abs(a-b), 0.)/k; return min(a, b)-h*h*k*.25
@njit(cache=True, fastmath=True)
def hsh(x, y, z):
    h = (x*374761393+y*668265263+z*2147483647) & 0xffffffff; h = ((h ^ (h >> 13))*1274126177) & 0xffffffff; return ((h ^ (h >> 16)) & 0xffffffff)/4294967295.
@njit(cache=True, fastmath=True)
def vn1(x, y, z, seed):
    x += 100.; y += 100.; z += 100.; ix, iy, iz = int(math.floor(x)), int(math.floor(y)), int(math.floor(z)); a, b, c = x-ix, y-iy, z-iz
    a = a*a*(3-2*a); b = b*b*(3-2*b); c = c*c*(3-2*c); s = 0.
    for q in range(8):
        dx, dy, dz = q & 1, (q >> 1) & 1, q >> 2; s += hsh(ix+dx, iy+dy, iz+dz+seed)*(a if dx else 1-a)*(b if dy else 1-b)*(c if dz else 1-c)
    return s
@njit(cache=True, fastmath=True)
def loftd(x, y, z, L, i0, i1):
    bd = 1e18; bi = i0; bt = 0.
    for i in range(i0, i1-1):
        ax, ay, az = L[i, 0], L[i, 1], L[i, 2]; ex, ey, ez = L[i+1, 0]-ax, L[i+1, 1]-ay, L[i+1, 2]-az; px, py, pz = x-ax, y-ay, z-az
        t = (px*ex+py*ey+pz*ez)/(ex*ex+ey*ey+ez*ez+1e-12); t = 0. if t < 0 else (1. if t > 1 else t); d = (px-ex*t)**2+(py-ey*t)**2+(pz-ez*t)**2
        if d < bd: bd = d; bi = i; bt = t
    a, b = L[bi], L[bi+1]; u = 1-bt; ox, oy, oz = x-(a[0]*u+b[0]*bt), y-(a[1]*u+b[1]*bt), z-(a[2]*u+b[2]*bt)
    s = ox*(a[8]*u+b[8]*bt)+oy*(a[9]*u+b[9]*bt)+oz*(a[10]*u+b[10]*bt); v = ox*(a[11]*u+b[11]*bt)+oy*(a[12]*u+b[12]*bt)+oz*(a[13]*u+b[13]*bt); w = ox*(a[14]*u+b[14]*bt)+oy*(a[15]*u+b[15]*bt)+oz*(a[16]*u+b[16]*bt)
    ru = a[3]*u+b[3]*bt; rd = a[4]*u+b[4]*bt; rs = a[5]*u+b[5]*bt; r = ru if v > 0 else rd; n = (a[6]*u+b[6]*bt) if v > 0 else (a[7]*u+b[7]*bt)
    e = ((abs(s)/rs)**n+(abs(v)/r)**n)**(1/n); l = math.sqrt(s*s+v*v); m = min(rs, r)
    d = l*(1-1/e) if e > .35 else (e-1)*m
    if e < 1 and d < (e-1)*m*2.2: d = (e-1)*m*2.2
    if (bi == i0 and bt == 0.) or (bi == i1-2 and bt == 1.):
        d = math.sqrt(d*d+w*w) if d > 0 else max(d, abs(w)-.35*min(rs, r))
    return d
@njit(cache=True, fastmath=True)
def limbd(x, y, z, L, i0, i1):
    a, b = i0, i1-1
    if y >= L[i0, 1]: b = i0+1
    elif y <= L[i1-1, 1]: a = i1-2
    else:
        while b-a > 1:
            m = (a+b)//2
            if L[m, 1] >= y: a = m
            else: b = m
    p, q = L[a], L[b]; t = (p[1]-y)/(p[1]-q[1]+1e-12); o = 0.
    if t < 0: o = y-p[1]; t = 0.
    if t > 1: o = q[1]-y; t = 1.
    u = 1-t; s = x-(p[0]*u+q[0]*t); v = z-(p[2]*u+q[2]*t); r = p[3]*u+q[3]*t; rs = p[5]*u+q[5]*t; n = (p[6]*u+q[6]*t) if v > 0 else (p[7]*u+q[7]*t)
    e = ((abs(s)/rs)**n+(abs(v)/r)**n)**(1/n); l = math.sqrt(s*s+v*v); m2 = min(rs, r); d = l*(1-1/e) if e > .35 else (e-1)*m2
    if e < 1 and d < (e-1)*m2*2.2: d = (e-1)*m2*2.2
    d *= p[8]*u+q[8]*t
    if o > 0: d = math.sqrt(d*d+o*o) if d > 0 else max(d, o-.35*m2)
    return d
@njit(cache=True, fastmath=True)
def pd(x, y, z, p, L):
    if p[0] == 2: return loftd(x, y, z, L, int(p[3]), int(p[4]))
    if p[0] == 3: return limbd(x, y, z, L, int(p[3]), int(p[4]))
    if p[0] == 0:
        ax, ay, az = p[3], p[4], p[5]; bx, by, bz = p[6]-ax, p[7]-ay, p[8]-az; px, py, pz = x-ax, y-ay, z-az; t = (px*bx+py*by+pz*bz)/(bx*bx+by*by+bz*bz); t = 0. if t < 0 else (1. if t > 1 else t)
        return math.sqrt(((px-bx*t)/p[11])**2+(py-by*t)**2+(pz-bz*t)**2)-(p[9]+(p[10]-p[9])*t)
    px, py, pz = x-p[3], y-p[4], z-p[5]; a = (px*p[9]+py*p[12]+pz*p[15])/p[6]; b = (px*p[10]+py*p[13]+pz*p[16])/p[7]; c = (px*p[11]+py*p[14]+pz*p[17])/p[8]
    k0 = math.sqrt(a*a+b*b+c*c); k1 = math.sqrt((a/p[6])**2+(b/p[7])**2+(c/p[8])**2); return k0*(k0-1.)/k1 if k1 > 1e-9 else -min(p[6], p[7], p[8])
@njit(cache=True, fastmath=True)
def full(x, y, z, P, L, N, gy):
    ax = math.sqrt(x*x+1e-7); d = 1e8
    for i in range(len(P)):
        p = P[i]; lb = math.sqrt((ax-p[20])**2+(y-p[21])**2+(z-p[22])**2)-p[23]
        if d < 1e7 and lb > (d if p[1] == 0 else -d)+p[2] and lb > 0: continue
        e = pd(ax, y, z, p, L)
        if p[1] == 1: d = -smin(-d, e, p[2])
        elif d < 1e7: d = smin(d, e, p[2])
        else: d = e
    for i in range(len(N)):
        q = N[i]; a = ((ax-q[0])/q[3])**2+((y-q[1])/q[4])**2+((z-q[2])/q[5])**2
        if a < 1.: f = (1-a); f = f*(2-f); n = vn1(ax*q[7], y*q[8], z*q[9], int(q[10])); n2 = vn1(ax*q[7]*2.1, y*q[8]*2.1, z*q[9]*2.1, int(q[10])+7); d -= q[6]*f*((n+.5*n2)/1.5-.45)*2
    if gy > -1e8: d = -smin(-d, y-gy, .006)
    return d
@njit(cache=True, parallel=True, fastmath=True)
def evalp(Q, P, L, N, gy):
    o = np.empty(len(Q))
    for i in prange(len(Q)): o[i] = full(Q[i, 0], Q[i, 1], Q[i, 2], P, L, N, gy)
    return o
@njit(cache=True, parallel=True, fastmath=True)
def gridfill(lo, h, dim, P, L, N, gy, B):
    G = np.empty((dim[0], dim[1], dim[2]), np.float32); nb = ((dim[0]+B-1)//B, (dim[1]+B-1)//B, (dim[2]+B-1)//B); lim = h*B*1.05
    for bi in prange(nb[0]):
        for bj in range(nb[1]):
            for bk in range(nb[2]):
                c = full(lo[0]+(bi*B+B*.5)*h, lo[1]+(bj*B+B*.5)*h, lo[2]+(bk*B+B*.5)*h, P, L, N, gy); near = abs(c) < lim
                for i in range(bi*B, min(dim[0], bi*B+B)):
                    for j in range(bj*B, min(dim[1], bj*B+B)):
                        for k in range(bk*B, min(dim[2], bk*B+B)): G[i, j, k] = full(lo[0]+i*h, lo[1]+j*h, lo[2]+k*h, P, L, N, gy) if near else c
    return G
def ev(S, Q): return evalp(np.asarray(Q, float), *S.pack())
def grad(S, Q, e=.003):
    K = S.pack(); Q = np.asarray(Q, float); g = np.stack([evalp(Q+d*e, *K)-evalp(Q-d*e, *K) for d in np.eye(3)], 1); return g/np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9)
def project(S, Q, it=4, lim=None):
    Q = np.asarray(Q, float).copy(); Q0 = Q.copy()
    for _ in range(it):
        n = grad(S, Q); d = ev(S, Q)[:, None]; Q -= n*d*.9
        if lim is not None: dd = Q-Q0; l = np.linalg.norm(dd, axis=1, keepdims=True); Q = Q0+dd*np.minimum(1, lim/np.maximum(l, 1e-9))
    return Q
def mesh(S, lo, hi, h):
    """half body (x>=0): returns v,f with x snapped to the mirror plane"""
    lo = np.array(lo, float); lo[0] = -2.5*h; dim = np.ceil((np.array(hi)-lo)/h).astype(int)+1; G = gridfill(lo, h, tuple(int(x) for x in dim), *S.pack(), 8)
    v, f, _, _ = marching_cubes(G, 0., allow_degenerate=False); v = v*h+lo; f = f[~((v[f, 0] <= 0).all(1))]; v = v.copy(); v[v[:, 0] < h*.45, 0] = 0
    u, inv = np.unique(f, return_inverse=True); v, f = v[u], inv.reshape(-1, 3); a = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2]); return biggest(v, f[a])
def biggest(v, f):
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    n = len(v); A = coo_matrix((np.ones(len(f)*2), (np.r_[f[:, 0], f[:, 1]], np.r_[f[:, 1], f[:, 2]])), (n, n)); k, l = connected_components(A, False); m = np.argmax(np.bincount(l)); f = f[l[f[:, 0]] == m]; u, inv = np.unique(f, return_inverse=True); return v[u], inv.reshape(-1, 3)
