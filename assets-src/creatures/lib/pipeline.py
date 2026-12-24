"""sculpt -> low-poly -> weights -> unwrap -> bake -> LODs. One run per creature module."""
import numpy as np, math, time, os, json, pickle, xatlas, meshoptimizer
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter, distance_transform_edt
from PIL import Image
from lib import sdf, geo, bake
from lib.geo import nz
from lib.bake import S_, rgb, fb
import ctypes as _c; from meshoptimizer.simplifier import lib as _ml
_ml.meshopt_simplifyWithAttributes.argtypes = [_c.POINTER(_c.c_uint), _c.POINTER(_c.c_uint), _c.c_size_t, _c.POINTER(_c.c_float), _c.c_size_t, _c.c_size_t, _c.POINTER(_c.c_float), _c.c_size_t, _c.POINTER(_c.c_float), _c.c_size_t, _c.POINTER(_c.c_ubyte), _c.c_size_t, _c.c_float, _c.c_uint, _c.POINTER(_c.c_float)]; _ml.meshopt_simplifyWithAttributes.restype = _c.c_size_t
ROOT = '/home/user/the-hollow-sky'; TMP = '/tmp/claude-0/s/517447042431/scratchpad/creatures'; OUT = ROOT+'/public/assets/creatures'
FUR, HORN, EYE, LID, EAR, TOOTH, MOUTH, PROP, CARD = 0, 1, 2, 3, 4, 5, 6, 7, 8
class Ctx: pass
def log(c, *a): print('%6.1fs'%(time.time()-c.t0), *a, flush=True)
def start(mod):
    c = Ctx(); c.t0 = time.time(); c.m = mod; c.S = mod.sculpt(); c.SC = c.S.coarse(); c.rng = np.random.default_rng(getattr(mod, 'SEED', 4)); c.parts = []; c.tiles = []; J, segs = mod.skeleton(c); c.J = []; c.JN = {}
    for n, p, q in J: c.JN[n] = len(c.J); c.J.append((n, p, np.array(q, float)))
    for n, p, q in list(c.J):
        if n.endswith('_l'): m = n[:-2]+'_r'; c.JN[m] = len(c.J); c.J.append((m, (p[:-2]+'_r') if p and p.endswith('_l') else p, q*[-1, 1, 1]))
    # parents before children
    order = []; done = set()
    while len(order) < len(c.J):
        for j in c.J:
            if j[0] not in done and (j[1] is None or j[1] in done): order.append(j); done.add(j[0])
    c.J = order; c.JN = {j[0]: i for i, j in enumerate(c.J)}; c.NJ = len(c.J); c.pos = np.array([j[2] for j in c.J]); c.par = [c.JN[j[1]] if j[1] else -1 for j in c.J]; c.segs = [(c.JN[n], np.array(a, float), np.array(b, float), r) for n, a, b, r in segs]; return c
def one(c, n, name): W = np.zeros((n, c.NJ)); W[:, c.JN[name]] = 1; return W
def add(c, kind, v, f, x, n, W, scale=1., mirror=True, lod=2, tag=''):
    v = np.asarray(v, float); W = one(c, len(v), W) if isinstance(W, str) else W; c.parts.append(dict(kind=kind, v=v, f=np.asarray(f, int), x=np.asarray(x, float) if x is not None else np.zeros((len(v), 4)), n=np.asarray(n, float), W=W, scale=scale, mirror=mirror, lod=lod, tag=tag))
def body(c):
    m = c.m; v, f = sdf.mesh(c.SC, *m.BOX, m.H); log(c, 'marching cubes', len(v), len(f)); c.raw = (v, f)
    lv, lf = geo.decimate(v, f, m.BODY, m.WARP); lv[lv[:, 0] < m.H*1.2, 0] = 0; k = lv[:, 0] == 0; q = sdf.project(c.SC, lv, 3, m.H); q[k, 0] = 0; lv = q; n = sdf.grad(c.SC, lv, m.H*1.6); n[k, 0] = 0; n = nz(n)
    # drop flat triangles lying in the mirror plane
    bad = (lv[lf][:, :, 0] == 0).all(1); lf = lf[~bad]; u, lf = geo.sub(lv, lf); lv, n = lv[u], n[u]; W = geo.heat(lv, lf, c.segs, c.NJ, c.SC, getattr(m, 'HEAT', .6)); W = m.weights(c, lv, n, W) if hasattr(m, 'weights') else W; log(c, 'body', len(lv), 'verts', len(lf), 'tris (half)'); c.body = (lv, lf, n, W); add(c, FUR, lv, lf, None, n, W, m.scale(lv, n))
def nearW(c, P):
    """weights for something growing out of the coat (both sides)"""
    lv, lf, n, W = c.body; s = P[:, 0] < 0; Q = np.abs(P)*[1, 0, 0]+P*[0, 1, 1]; d, i = cKDTree(lv).query(Q, k=3); w = 1/np.maximum(d, 1e-5); w /= w.sum(1, keepdims=True); R = (W[i]*w[..., None]).sum(1); R[s] = R[s][:, swap(c)]; return R
def swap(c):
    s = np.arange(c.NJ)
    for n, i in c.JN.items():
        if n.endswith('_l'): j = c.JN[n[:-2]+'_r']; s[i] = j; s[j] = i
    return s
def tile(c, w, h, fn): c.tiles.append((w, h, fn)); return len(c.tiles)-1
def unwrap(c, SZ):
    m = c.m; P = [p for p in c.parts if p['kind'] not in (EYE, CARD)]; o = 0; V = []; F = []; N = []; 
    for p in P: s = p['scale']; s = np.full(len(p['v']), s) if np.ndim(s) == 0 else s; V.append(p['v']*s[:, None]); F.append(p['f']+o); N.append(p['n']); o += len(p['v'])
    x0 = 50.; big = max(1, np.abs(np.vstack(V)).max())*3
    for w, h, _ in c.tiles: V.append(np.array([(big, x0, 0), (big+w, x0, 0), (big, x0+h, 0), (big+w, x0+h, 0)], float)); F.append(np.array([(0, 1, 2), (1, 3, 2)])+o); N.append(np.tile([0, 0, 1.], (4, 1))); o += 4; x0 += h+1
    V, F, N = np.vstack(V), np.vstack(F), np.vstack(N); co = xatlas.ChartOptions(); co.max_cost = getattr(m, 'CHART', 7.); co.normal_deviation_weight = 1.3; co.max_iterations = 2
    def gen(tpu):
        at = xatlas.Atlas(); at.add_mesh(V.astype(np.float32), F.astype(np.uint32), N.astype(np.float32)); po = xatlas.PackOptions(); po.resolution = SZ; po.padding = 3; po.bilinear = True; po.bruteForce = False; po.texels_per_unit = tpu; at.generate(co, po); return at
    ar = (np.linalg.norm(np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]]), axis=1)/2).sum(); hi = SZ/math.sqrt(ar); lo = hi*.55; at = None
    for _ in range(6):   # largest texel density that still fits one square page
        md = (lo+hi)/2; q = gen(md)
        if q.atlas_count == 1 and q.width <= SZ and q.height <= SZ: at = q; lo = md
        else: hi = md
    if at is None: at = gen(lo*.8)
    vm, F2, UV = at[0]; UV = UV*[at.width/SZ, at.height/SZ]; log(c, 'uv charts', at.chart_count, at.width, at.height, 'use %.2f'%at.utilization, 'px/m %.0f'%lo); c.tpu = lo; F2 = F2.astype(int); o = 0; fo = 0; inv = {}
    # split back into parts
    for p in P:
        nf = len(p['f']); fs = F2[fo:fo+nf]; u, g = geo.sub(None, fs) if False else np.unique(fs, return_inverse=True); g = g.reshape(-1, 3); src = vm[u]-o; p['v'], p['n'], p['x'], p['W'] = p['v'][src], p['n'][src], p['x'][src], p['W'][src]; p['f'] = g; p['uv'] = UV[u]; p['src'] = src; o += p['src_n'] if 'src_n' in p else p['nv']; fo += nf
    c.tuv = []
    for w, h, fn in c.tiles:
        fs = F2[fo:fo+2]; q = {int(vm[i])-o: UV[i] for i in fs.ravel()}; c.tuv.append((q[0], q[1]-q[0], q[2]-q[0])); fo += 2; o += 4
    for p in c.parts:
        if p['kind'] == EYE: a, b, d = c.tuv[c.eyetile]; p['uv'] = a+(p['x'][:, :1]*.485+.5)*b+(-p['x'][:, 1:2]*.485+.5)*d
        if p['kind'] == CARD: T = np.array([np.array(t) for t in c.tuv])[p['x'][:, 0].astype(int)]; p['uv'] = T[:, 0]+p['x'][:, 1:2]*T[:, 1]*.96+.02*T[:, 1]+(p['x'][:, 2:3]*.97+.015)*T[:, 2]
def paint(c, SZ):
    m = c.m; B = [p for p in c.parts if p['kind'] not in (EYE, CARD)]; o = 0; UV = []; F = []; AT = []; KD = []; TG = []
    for i, p in enumerate(B): UV.append(p['uv']); F.append(p['f']+o); AT.append(np.hstack([p['v'], p['n'], p['x']])); KD.append(np.full(len(p['f']), p['kind'])); TG += [p['tag']]*len(p['f']); o += len(p['v'])
    UV, F, AT, KD, TG = np.vstack(UV), np.vstack(F), np.vstack(AT), np.concatenate(KD), np.array(TG); nb = len(F)
    # tangent frame of every triangle: unit gradients of u and v
    a, b, d = (AT[F[:, i], :3] for i in range(3)); ua, ub, ud = (UV[F[:, i]] for i in range(3)); fn = np.cross(b-a, d-a); A2 = np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-14); fn = fn/A2
    g = lambda k: (np.cross(fn, d-b)*ua[:, k:k+1]+np.cross(fn, a-d)*ub[:, k:k+1]+np.cross(fn, b-a)*ud[:, k:k+1])/A2
    GU, GV = nz(g(0)), nz(g(1))
    buf = np.zeros((SZ, SZ, AT.shape[1])); fid = np.full((SZ, SZ), -1); bake.raster(UV, F, AT, SZ, buf, fid); ok = fid >= 0; fi = fid[ok]; TP, TN, TX = buf[ok][:, :3], nz(buf[ok][:, 3:6]), buf[ok][:, 6:]; K = KD[fi]; T = TG[fi]; n = len(TP); log(c, 'texels', n)
    col = np.zeros((n, 3)); ro = np.full(n, .8); H = np.zeros(n); NH = TN.copy(); bodyk = K == FUR; ib = np.where(bodyk)[0]; Q = sdf.project(c.S, TP[ib], 3, m.H*5); NH[ib] = sdf.grad(c.S, Q, m.H*.45); 
    LK = bake.scatter_locks(c.rng, *c.raw, c.SC, m.coat, getattr(m, 'COVER', 4.5)); log(c, 'locks', len(LK['C'])); lcol = m.coatcol(LK['C'], LK['N'], LK['R'])
    # ears and lids borrow the coat of the head next to them, with their own lie of hair
    fk = np.isin(K, (FUR, LID)); fi_ = np.where(fk)[0]; Pq = TP[fi_].copy(); Pq[bodyk[fi_]] = Q; of, oi = bake.fur(Pq, nz(NH[fi_]), LK, np.clip(LK['W']*.5*c.tpu*m.scale(LK['C'], LK['N'])/2.3, 1.2, 9.)); has = oi >= 0; j = np.maximum(oi, 0); al, ac, hh, st, ed = of.T; base = lcol[j]; base[~has] = m.coatcol(Pq[~has], NH[fi_][~has], np.full((~has).sum(), .5)); dep = LK['K']['depth'][j] if np.ndim(LK['K']['depth']) else np.full(len(j), LK['K']['depth'])
    u = (al+1)*.5; shade = (.60+.44*hh)*(.78+.40*st)*(.80+.30*u)*(.86+.28*LK['R'][j]); shade = np.where(has, shade, .62); con = LK['K'].get('contrast', 1.); con = con[j] if np.ndim(con) else con; shade = 1+(shade-.93)*con; tipc = (.16*u*(st-.3))[:, None]; col[fi_] = base*shade[:, None]+tipc*base; ro[fi_] = .80-.10*st; H[fi_] = np.where(has, (hh*.62+st*.26+u*.45)*dep, 0)
    log(c, 'coat'); R = m.bare(c, TP, NH, TX, K, T, col, ro, H, NH)
    if R is not None: col, ro, H, NH = R
    def img(a, d=0.): q = np.full((SZ, SZ)+a.shape[1:], d, np.float32); q[ok] = a; return q
    HG = np.zeros((SZ, SZ, 3), np.float32); bake.heightgrad(img(H), img(TP.astype(np.float32)), ok, SZ, m.H*8, HG); hg = HG[ok]; NW = nz(NH); hg -= NW*(hg*NW).sum(1, keepdims=True); l = np.linalg.norm(hg, axis=1, keepdims=True); hg *= np.minimum(1, 1.3/np.maximum(l, 1e-9)); NW = nz(NW-hg); tn = np.stack([(NW*GU[fi]).sum(1), (NW*GV[fi]).sum(1), np.clip((NW*TN).sum(1), .12, 1)], 1); tn = nz(tn)
    NMx = img(tn[:, 0]); NMy = img(tn[:, 1]); ALB = img(col); RO = img(ro, .8); ALPHA = np.ones((SZ, SZ), np.float32); c.texel = (TP, col, ro, K)
    # ---- tiles: eye, hair cards, far-LOD patch
    gx, gy = np.meshgrid((np.arange(SZ)+.5)/SZ, (np.arange(SZ)+.5)/SZ); c.tilemask = []
    for i, ((w, h, fn), (o_, du, dv)) in enumerate(zip(c.tiles, c.tuv)):
        D = du[0]*dv[1]-du[1]*dv[0]; x, y = gx-o_[0], gy-o_[1]; s = (x*dv[1]-y*dv[0])/D; t = (du[0]*y-du[1]*x)/D; e = 1.5/SZ/max(np.linalg.norm(du), 1e-6), 1.5/SZ/max(np.linalg.norm(dv), 1e-6); k = (s > -e[0]) & (s < 1+e[0]) & (t > -e[1]) & (t < 1+e[1]) & ~ok; c.tilemask.append((k, s[k], t[k]))
        if fn is None: ok = ok | k; continue
        r = fn(np.clip(s[k], 0, 1), np.clip(t[k], 0, 1)); ALB[k] = r['col']; RO[k] = r['ro']; ALPHA[k] = r.get('a', 1.)
        if 'h' in r:
            hi = np.zeros((SZ, SZ), np.float32); hi[k] = r['h']; hx = np.zeros_like(hi); hy = np.zeros_like(hi); hx[:, 1:-1] = (hi[:, 2:]-hi[:, :-2])*.5; hy[1:-1] = (hi[2:]-hi[:-2])*.5; px = 1/SZ; q = 1/np.sqrt(1+(hx**2+hy**2)*r['hk']**2); NMx[k] = (-hx*q*r['hk'])[k]; NMy[k] = (-hy*q*r['hk'])[k]
        ok = ok | k
    c.maps = dict(ALB=ALB, NMx=NMx, NMy=NMy, RO=RO, ALPHA=ALPHA, ok=ok, SZ=SZ); log(c, 'painted')
def save_maps(c, qa=84, qn=82, preview=True):
    M = c.maps; ok = M['ok']; i = distance_transform_edt(~ok, return_distances=False, return_indices=True); D = lambda a: a[i[0], i[1]]; os.makedirs(OUT, exist_ok=True); AL = M['ALPHA']; ALB = np.clip(M['ALB'], 0, 1)
    # colour bleeds out under the transparent part of the cards
    solid = ok & (AL > .5); i2 = distance_transform_edt(~solid, return_distances=False, return_indices=True); ALB = np.where(solid[..., None], ALB, ALB[i2[0], i2[1]]); a8 = (np.dstack([ALB, np.where(ok, AL, 1)])*255+.5).astype('u1'); Image.fromarray(a8).save(f'{OUT}/{c.m.NAME}_a.webp', quality=qa, method=6, exact=True, alpha_quality=80)
    nr = np.dstack([D(M['NMx'])*.5+.5, -D(M['NMy'])*.5+.5, np.clip(D(M['RO']), .04, 1)]); Image.fromarray((np.clip(nr, 0, 1)*255+.5).astype('u1')).save(f'{OUT}/{c.m.NAME}_n.webp', quality=qn, method=6)
    if preview: Image.fromarray(a8[..., :3]).save(TMP+f'/{c.m.NAME}_tex.png')
    log(c, 'maps', *(f'{x} {os.path.getsize(f"{OUT}/{c.m.NAME}_{x}.webp")//1024} KB' for x in 'an'))
def mirror(p, sw):
    k = p['kind'] == CARD or not p['mirror']; v, f = p['v'], p['f']
    if k: return p
    x0 = p['v'][:, 0] == 0; n = len(v); q = dict(p); keep = np.where(~x0)[0] if p['kind'] == FUR else np.arange(n); mp = np.arange(n); mp[keep] = n+np.arange(len(keep))
    if p['kind'] != FUR: mp = n+np.arange(n)
    W = p['W'].copy()
    if p['kind'] == FUR: W[x0] = .5*(W[x0]+W[x0][:, sw])
    q['v'] = np.vstack([v, v[keep]*[-1, 1, 1]]); q['n'] = np.vstack([p['n'], p['n'][keep]*[-1, 1, 1]]); q['f'] = np.vstack([f, mp[f][:, ::-1]]); q['uv'] = np.vstack([p['uv'], p['uv'][keep]]); q['W'] = np.vstack([W, W[keep][:, sw]]); q['ao'] = np.r_[p['ao'], p['ao'][keep]]; q['x'] = np.vstack([p['x'], p['x'][keep]]); return q
def simp(v, f, attr, w, n, err=.5):
    """meshopt attribute-aware simplification; returns new index list over the same vertices"""
    dst = np.zeros(f.size, np.uint32); a = np.ascontiguousarray(attr, np.float32); e = np.zeros(1, np.float32); k = meshoptimizer.simplify_with_attributes(dst, f.astype(np.uint32).ravel(), np.ascontiguousarray(v, np.float32), a, np.array(w, np.float32), target_index_count=n*3, target_error=err, options=0, result_error=e); return dst[:k].reshape(-1, 3).astype(int)
def lods(c):
    """returns list of merged meshes (dict v n uv W col f)"""
    m = c.m; sw = swap(c); cen = c.pos.mean(0); sc = getattr(m, 'AOSCALE', 1.)
    for p in c.parts:
        q = np.abs(p['v'])*[1, 0, 0]+p['v']*[0, 1, 1]
        if p['kind'] in (FUR, LID): p['ao'] = bake.ao_points(c.SC, q, p['n']*np.where(p['v'][:, :1] < 0, [-1, 1, 1], [1, 1, 1]), sc)
        elif p['kind'] == EYE: p['ao'] = np.clip(1.0-.55*np.clip(p['x'][:, 1]*1.0-.15, 0, 1)-.25*(np.hypot(p['x'][:, 0], p['x'][:, 1]) > .85), .3, 1)
        elif p['kind'] == CARD: sg = np.where(p['v'][:, :1] < 0, [-1, 1, 1], [1, 1, 1]); a_ = lambda o_: bake.ao_points(c.SC, np.abs(p['root'])*[1, 0, 0]+p['root']*[0, 1, 1]+o_*sg*p['n'], sg*p['n'], sc); p['ao'] = np.clip(np.maximum(a_(.02), bake.ao_points(c.SC, q, sg*p['n'], sc))*(.66+.34*p['x'][:, 2]), .40, 1)
        elif 'ao' not in p: p['ao'] = np.clip(np.r_[bake.ao_points(c.SC, q+p['n']*.004, p['n'], sc*.6)], .35, 1)
    out = []; T = m.TRIS; full = [mirror(p, sw) for p in c.parts]; ncard0 = sum(len(p['f']) for p in c.parts if p['kind'] == CARD)
    def merge(ps):
        o = 0; r = {k: [] for k in ('v', 'n', 'uv', 'W', 'col', 'f')}
        for p in ps:
            if not len(p['f']): continue
            u, g = np.unique(p['f'], return_inverse=True); g = g.reshape(-1, 3); r['v'].append(p['v'][u]); r['n'].append(p['n'][u]); r['uv'].append(p['uv'][u]); r['W'].append(p['W'][u]); tipw = p['x'][u, 2] if p['kind'] == CARD else np.zeros(len(u)); r['col'].append(np.stack([p['ao'][u], np.full(len(u), p['kind']/16), tipw, np.ones(len(u))], 1)); r['f'].append(g+o); o += len(u)
        return {k: np.vstack(x) for k, x in r.items()}
    out.append(merge(full))
    def thin_cards(p, frac, grow):
        """cards are stored in farthest-first order, so the first ones cover best; the survivors get wider"""
        s = p['seg']; nc = len(p['f'])//(2*s); k = int(nc*frac); vs = (s+1)*2; q = dict(p); v = p['v'][:k*vs].copy().reshape(k, s+1, 2, 3); mid = v.mean(2, keepdims=True); v = mid+(v-mid)*grow; 
        for a in ('n', 'uv', 'W', 'ao', 'x'): q[a] = p[a][:k*vs]
        q['v'] = v.reshape(-1, 3); q['f'] = p['f'][:k*2*s]
        if s > 1: f = []; [f.extend([(i*vs, i*vs+1, i*vs+vs-2), (i*vs+1, i*vs+vs-1, i*vs+vs-2)]) for i in range(k)]; q['f'] = np.array(f)
        return q
    for li, frac, grow in ((1, m.CARDLOD[0], 1.45), (2, m.CARDLOD[1], 2.2)):
        if li >= len(T): break
        cs = [thin_cards(p, frac, grow) for p in c.parts if p['kind'] == CARD]; nc = sum(len(p['f']) for p in cs); ps = [p for p in c.parts if p['kind'] != CARD and p['lod'] >= li]; tot = sum(len(p['f']) for p in ps); want = (T[li]-nc)//2 if True else 0; q = []
        if li == 1:
            fixed = sum(len(p['f']) for p in ps if p['kind'] in (EYE, LID))
            for p in ps:
                k = len(p['f']); tgt = k if p['kind'] in (LID,) else max(12, int((want-fixed*.6)*k/max(1, tot-fixed)*.98)) if p['kind'] != EYE else k//2; r = dict(p); e = 1/max(np.ptp(p['v'], 0).max(), 1e-6); r['f'] = simp(p['v']*e, p['f'], np.hstack([p['n']*.15, p['uv']*1.0]), [1]*3+[1.]*2, tgt) if tgt < k else p['f']; q.append(mirror(r, sw))
        else:
            for p in ps:   # decimate freely, then give it its own little patch of the map
                k = len(p['f']); s0 = p['v']; w = want*k/tot; 
                if p['kind'] in (LID,): continue
                u, inv = np.unique(np.round(s0, 5), axis=0, return_inverse=True); inv = inv.ravel(); g = inv[p['f']]; g = g[(g[:, 0] != g[:, 1]) & (g[:, 1] != g[:, 2]) & (g[:, 0] != g[:, 2])]; tg = max(6, int(w*1.06)); 
                if p['kind'] == EYE: tg = 6
                dv, df = geo.decimate(u, g, tg, getattr(m, 'WARP2', ())); _, ii = cKDTree(s0).query(dv); r = dict(p); r['v'] = dv; 
                if p['kind'] == FUR: dv[dv[:, 0] < m.H*1.5, 0] = 0
                for a in ('n', 'W', 'ao', 'x'): r[a] = p[a][ii]
                r['f'] = df; r['uv'] = np.zeros((len(dv), 2)); q.append(r)
            o = 0; V = np.vstack([r['v'] for r in q]); N = np.vstack([r['n'] for r in q]); F = []
            for r in q: F.append(r['f']+o); o += len(r['v'])
            F = np.vstack(F); at = xatlas.Atlas(); at.add_mesh(V.astype(np.float32), F.astype(np.uint32), N.astype(np.float32)); co = xatlas.ChartOptions(); co.max_cost = 16.; po = xatlas.PackOptions(); po.resolution = 256; po.padding = 2; at.generate(co, po); vm, F2, UV = at[0]; F2 = F2.astype(int); mx = max(at.width, at.height); UV = UV*[at.width/mx, at.height/mx]; a, b, d = c.tuv[c.lodtile]; kd = np.concatenate([np.full(len(r['f']), r['kind']) for r in q]); W = np.vstack([r['W'] for r in q])[vm]; ao = np.concatenate([r['ao'] for r in q])[vm]; V, N = V[vm], N[vm]
            M = c.maps; k_, s, t = c.tilemask[c.lodtile]; SZ = M['SZ']; ms = 384; bf = np.zeros((ms, ms, 3)); fid = np.full((ms, ms), -1); bake.raster(UV, F2, V, ms, bf, fid); dd = distance_transform_edt(fid < 0, return_distances=False, return_indices=True); bf = bf[dd[0], dd[1]]; fid = fid[dd[0], dd[1]]; xi = np.clip(((s-.02)/.96*ms).astype(int), 0, ms-1); yi = np.clip(((t-.02)/.96*ms).astype(int), 0, ms-1); TP, col, ro, K = c.texel; PP = bf[yi, xi]; kk = kd[fid[yi, xi]]; cc = np.zeros((len(PP), 3)); rr = np.full(len(PP), .8)
            for kind in np.unique(kk):
                z = kk == kind; src = K == kind
                if not src.any(): cc[z] = (.03, .025, .02); rr[z] = .1; continue
                _, ii = cKDTree(TP[src]).query(PP[z], k=24, workers=2); cc[z] = col[src][ii].mean(1); rr[z] = ro[src][ii].mean(1)
            M['ALB'][k_] = cc; M['RO'][k_] = rr; M['NMx'][k_] = 0; M['NMy'][k_] = 0; UV2 = a+UV[:, :1]*.96*b+.02*b+UV[:, 1:]*.96*d+.02*d; q2 = []
            for kind in np.unique(kd): g = F2[kd == kind]; q2.append(mirror(dict(kind=int(kind), mirror=True, v=V, n=N, uv=UV2, W=W, ao=ao, x=np.zeros((len(V), 4)), f=g), sw))
            q = q2
        out.append(merge(q+cs))
    log(c, 'LODs', [len(o['f']) for o in out], 'verts', [len(o['v']) for o in out], 'cards', ncard0); return out
def run(mod, clay=False):
    c = start(mod); body(c); mod.parts(c)
    for p in c.parts: p['nv'] = len(p['v'])
    c.lodtile = tile(c, mod.LODTILE, mod.LODTILE, None); unwrap(c, mod.SIZE); paint(c, mod.SIZE); L = lods(c); save_maps(c, *getattr(mod, 'QUAL', (84, 82))); pickle.dump(dict(L=L, J=[(a, b, q.tolist()) for a, b, q in c.J], NAME=mod.NAME, info=getattr(c, 'info', {})), open(TMP+f'/{mod.NAME}.pkl', 'wb')); return c, L
