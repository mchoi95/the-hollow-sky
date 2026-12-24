"""Texture baking: every hair is part of a lock; locks are scattered over the sculpt, laid along the lie of the coat and
stacked like shingles, then the finer strands inside each lock. Sculpt normals are baked down as well."""
import numpy as np, math
from numba import njit, prange
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter, distance_transform_edt
from lib import sdf
from lib.sdf import vn1
from lib.geo import nz
S_ = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((np.asarray(x, float)-a)/(b-a), 0, 1))
rgb = lambda h: np.array([int(h[i:i+2], 16)/255 for i in (0, 2, 4)])
def mix(a, b, k): k = np.asarray(k, float); k = k[..., None] if np.ndim(k) and np.ndim(k) < max(np.ndim(a), np.ndim(b)) or (np.ndim(k) == 1) else k; return a*(1-k)+b*k
@njit(cache=True, parallel=True, fastmath=True)
def vn(P, f, seed):
    o = np.empty(len(P), np.float32)
    for i in prange(len(P)): o[i] = vn1(P[i, 0]*f, P[i, 1]*f, P[i, 2]*f, seed)
    return o
def fb(P, f, seed, o=4):
    P = np.ascontiguousarray(P, float); s = np.zeros(len(P), np.float32); a = .5; t = 0
    for i in range(o): s += a*vn(P, f*2.07**i, seed+i*13); t += a; a *= .5
    return s/t
@njit(cache=True)
def raster(UV, F, A, S, out, fid):
    n = A.shape[1]
    for f in range(len(F)):
        a, b, c = F[f]; x0, y0 = UV[a, 0]*S-.5, UV[a, 1]*S-.5; x1, y1 = UV[b, 0]*S-.5, UV[b, 1]*S-.5; x2, y2 = UV[c, 0]*S-.5, UV[c, 1]*S-.5; D = (x1-x0)*(y2-y0)-(x2-x0)*(y1-y0)
        if abs(D) < 1e-12: continue
        for y in range(max(0, int(min(y0, y1, y2))-1), min(S-1, int(max(y0, y1, y2))+2)+1):
            for x in range(max(0, int(min(x0, x1, x2))-1), min(S-1, int(max(x0, x1, x2))+2)+1):
                w0 = ((x1-x)*(y2-y)-(x2-x)*(y1-y))/D; w1 = ((x2-x)*(y0-y)-(x0-x)*(y2-y))/D; w2 = 1-w0-w1; m = min(w0, w1, w2)
                if m < -.02 and (m < -.9 or fid[y, x] >= 0 or m < -(1.0/(abs(D)**.5+1e-6))*1.2): continue
                if m < -.001 and fid[y, x] >= 0: continue
                fid[y, x] = f
                for k in range(n): out[y, x, k] = w0*A[a, k]+w1*A[b, k]+w2*A[c, k]
@njit(cache=True, parallel=True, fastmath=True)
def lockeval(P, N, nn, C, CN, CF, CL, CW, CR, CV, ns, outf, outi):
    """outf: along(-1..1), across, height 0..1, strand noise, edge ; outi: lock index or -1"""
    for i in prange(len(P)):
        best = -1e9; bj = -1; ba = 0.; bb = 0.; bh = 0.; second = -1e9
        for q in range(nn.shape[1]):
            j = nn[i, q]; dx, dy, dz = P[i, 0]-C[j, 0], P[i, 1]-C[j, 1], P[i, 2]-C[j, 2]; fx, fy, fz = CF[j]; nx, ny, nz_ = CN[j]
            if N[i, 0]*nx+N[i, 1]*ny+N[i, 2]*nz_ < .15: continue
            bx, by, bz = ny*fz-nz_*fy, nz_*fx-nx*fz, nx*fy-ny*fx; a = (dx*fx+dy*fy+dz*fz)/(CL[j]*.5)
            if a < -1. or a > 1.: continue
            u = (a+1)*.5; b = (dx*bx+dy*by+dz*bz)/(CW[j]*.5)+CV[j]*math.sin(u*(4.+6.*CR[j])+CR[j]*40.)*u+(CR[j]-.5)*1.2*u*u
            pr = min(1., u*5+.35)*(1-u**2.6)**.75
            if pr < .04: continue
            e = abs(b)/pr
            if e >= 1.: continue
            key = a+CR[j]*.9
            if key > best: second = best; best = key; bj = j; ba = a; bb = b/pr; bh = (1-e*e)**.5*(.35+.65*pr)
            elif key > second: second = key
        outi[i] = bj; outf[i, 0] = ba; outf[i, 1] = bb; outf[i, 2] = bh
        if bj >= 0:
            r = CR[bj]*977.; q2 = ns[bj]; outf[i, 3] = .6*vn1(bb*q2+r, ba*1.1+r, 0., 5)+.4*vn1(bb*q2*1.9+r, ba*2.2, 3., 9); outf[i, 4] = min(1., (best-second)*2.5) if second > -1e8 else 1.
def scatter_locks(rng, v, f, S, coat, cover=4.5, cap=260000):
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]; ar = np.linalg.norm(np.cross(b-a, c-a), axis=1)/2; cc = (a+b+c)/3; K = coat(cc, sdf.grad(S, cc, .006)); d = ar/(K['len']*K['wid'])*(K.get('dens', 1.)); n = int(min(cap, d.sum()*cover)); pf = rng.choice(len(f), n, p=d/d.sum()); u = rng.random((n, 2)); q = u.sum(1) > 1; u[q] = 1-u[q]
    C = a[pf]+(b-a)[pf]*u[:, :1]+(c-a)[pf]*u[:, 1:]; N = sdf.grad(S, C, .006); K = coat(C, N); Fl = K['flow']+rng.normal(0, 1, (n, 3))*np.asarray(K['mess'])[..., None]; Fl = nz(Fl-N*(Fl*N).sum(1, keepdims=True)); r = rng.random(n)
    return dict(C=C, N=N, F=Fl, L=K['len']*(.7+.6*rng.random(n)), W=K['wid']*(.7+.6*rng.random(n)), R=r, V=np.broadcast_to(K['wave'], n).astype(float), K=K)
def fur(P, N, LK, ns, k=28):
    ns = np.asarray(ns, float)
    tr = cKDTree(LK['C']); of = np.zeros((len(P), 5)); oi = np.zeros(len(P), np.int64)
    for s in range(0, len(P), 200000):
        _, nn = tr.query(P[s:s+200000], k=k, workers=2); a = np.zeros((len(nn), 5)); b = np.zeros(len(nn), np.int64); lockeval(P[s:s+200000], N[s:s+200000], nn, LK['C'], LK['N'], LK['F'], LK['L'], LK['W'], LK['R'], LK['V'], ns, a, b); of[s:s+200000] = a; oi[s:s+200000] = b
    return of, oi
@njit(cache=True, parallel=True)
def heightgrad(H, P, ok, S, lim, out):
    """world-space surface gradient of the height map (3-vector per texel)"""
    for yy in prange(S):
        y = np.int64(yy)
        for x in range(S):
            if not ok[y, x]: continue
            xa = x-1 if x > 0 and ok[y, x-1] and np.abs(P[y, x-1]-P[y, x]).sum() < lim else x; xb = x+1 if x < S-1 and ok[y, x+1] and np.abs(P[y, x+1]-P[y, x]).sum() < lim else x
            ya = y-1 if y > 0 and ok[y-1, x] and np.abs(P[y-1, x]-P[y, x]).sum() < lim else y; yb = y+1 if y < S-1 and ok[y+1, x] and np.abs(P[y+1, x]-P[y, x]).sum() < lim else y
            if xa != xb:
                du = P[y, xb]-P[y, xa]; l = (du*du).sum()
                if l > 1e-14: out[y, x] += du*(H[y, xb]-H[y, xa])/l
            if ya != yb:
                dv = P[yb, x]-P[ya, x]; l = (dv*dv).sum()
                if l > 1e-14: out[y, x] += dv*(H[yb, x]-H[ya, x])/l
def ao_points(S, P, N, scale=1., dirs=14):
    """open-sky fraction by marching the sculpt over a small hemisphere"""
    K = S.pack(); r = np.random.default_rng(1); D = nz(r.normal(size=(dirs, 3))); acc = np.zeros(len(P)); wt = np.zeros(len(P))
    for d in D:
        dd = nz(N*1.02+d); w = np.clip((dd*N).sum(1), 0, 1); vis = np.ones(len(P)); 
        for h in (.03, .08, .18, .38, .7): q = P+dd*h*scale; e = sdf.evalp(q, *K); vis = np.minimum(vis, np.clip(e/(h*scale*.42), 0, 1)); 
        # the ground takes light too
        gy = np.clip((-dd[:, 1])*1.0, 0, 1); near = np.exp(-np.clip(P[:, 1], 0, None)/(.5*scale)); vis = vis*(1-.45*gy*near-.15*gy); acc += vis*w; wt += w
    return np.clip(acc/np.maximum(wt, 1e-6), 0, 1)
def hair_tile(s, t, seed, n=30, tip=(.45, 1.0), spread=.42, wid=.030, lean=.10, base=.80, clumps=5, root=.30, wave=.022, crimp=(3, 7)):
    """one tuft of hair on a card: a few clumps of fine strands. s across 0..1, t root..tip 0..1 -> alpha, height, strand random"""
    r = np.random.default_rng(seed); al = np.zeros(len(s)); hh = np.zeros(len(s)); rr = np.zeros(len(s)); key = np.full(len(s), -1.); x = s-.5; bl = r.normal(0, lean); cx = np.linspace(-1, 1, clumps)*base*.5; cl = r.uniform(*tip, clumps); cl[r.integers(clumps)] = tip[1]; cd = cx*spread*1.5+r.normal(0, .06, clumps)+bl
    for i in range(n):
        k0 = i % clumps; x0 = cx[k0]+r.normal(0, base*.5/clumps*.95); x0 = float(np.clip(x0, -.46, .46)); x1 = cd[k0]+r.normal(0, .028); ln = cl[k0]*r.uniform(.74, 1.0); w0 = wid*r.uniform(.6, 1.35); u = t/ln; wv = wave*np.sin(u*r.uniform(*crimp)+r.uniform(0, 6)); c = x0+(x1-x0)*np.clip(u, 0, 1.2)**1.35+wv*u; t0 = r.uniform(0, root)*(.35+.65*abs(x0)*2); w = w0*np.clip(1-u, 0, 1)**.45*(1+.7*np.clip(1-u*2.2, 0, 1))*np.clip((t-t0)/.10+.25, 0, 1); e = np.abs(x-c)/np.maximum(w, 1e-4); a = np.clip((1-e)/.30, 0, 1)*(u < 1)*np.clip((t-t0)/.03+1, 0, 1); k = r.random()
        m = (a > .5) & (k > key); key[m] = k; al = np.maximum(al, a); hh[m] = np.sqrt(np.clip(1-e*e, 0, 1))[m]*(.45+.55*k); rr[m] = k
    return al, hh, rr
