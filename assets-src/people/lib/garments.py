"""Garment builder: tunics, coats, skirts, hose, boots, cloaks, hoods, belts, straps, plate... each piece is draped over
the actual person wearing it, unwrapped in metres, then painted from CC0 fabric scans in a shared 1024 atlas."""
from face import *
from cloth import *
import skin as sk_
from PIL import Image
PH = SP + '/ph'
JS = lambda s, *n: [IDX[f'{k}_{s}'] for k in n]


class Piece:
    def __init__(s, name, P, T, W, mat, chart=None, hi=None, wind=None, thick=.0045, prio=1.0, unwrap_from=None, uv=None, down=None, edges=True, skinuv=None, mirror=False):
        s.name, s.P, s.T, s.W, s.mat, s.chart, s.hi, s.wind, s.thick, s.prio, s.uv, s.uf, s.down, s.edges, s.skinuv = name, P, T, W, mat, chart, hi, wind if wind is not None else np.zeros(len(P)), thick, prio, uv, unwrap_from, down, edges, skinuv


class Wardrobe:
    def __init__(s, f, seed=1):
        s.f = f; s.X = f.X; s.W = f.W; s.rng = np.random.default_rng(seed); s.sk = build(); s.J = {n: s.sk['pos'][i] for n, i in IDX.items()}; s.pieces = []; b = base(); s.TQ = b['F'][b['G'] == 'helper-tights']; s.BQ = b['F'][b['G'] == 'body']; s.BFT = b['FT'][b['G'] == 'body']
        s.armw = {sd: s.W[:, JS(sd, 'upperarm', 'lowerarm', 'lowerarm_twist', 'hand')].sum(1) + s.W[:, [i for n, i in IDX.items() if n[:-5] in FING and n.endswith('_' + sd)]].sum(1) for sd in 'lr'}; s.legw = {sd: s.W[:, JS(sd, 'thigh', 'calf', 'foot', 'ball')].sum(1) for sd in 'lr'}
        TB = f.TB; s.col = Collider(s.X, TB, s.armflag(s.X, s.W)); torso = np.isin(np.arange(NV), np.unique(TB)) & (s.armw['l'] + s.armw['r'] < .55); s.torsoT = TB[torso[TB].all(1)]; s.waist = s.J['spine_02'][1] + .015; s.seed = seed

    def armflag(s, P, W):
        r = np.zeros(len(P))
        for sd in 'lr': w = W[:, JS(sd, 'upperarm', 'lowerarm', 'lowerarm_twist', 'hand')].sum(1) + W[:, [i for n, i in IDX.items() if n[:-5] in FING and n.endswith('_' + sd)]].sum(1); t = s.limb(P, sd, 'arm')[0]; r = np.where(w > .5, np.maximum(t, .01), r)
        return r

    # ---- limb coordinates -------------------------------------------------------------------------------
    def limb(s, P, sd, kind):
        """t along limb: arm 0 shoulder,1 elbow,2 wrist,3 knuckles / leg 0 hip,1 knee,2 ankle; also axis point and direction"""
        ch = ['upperarm', 'lowerarm', 'hand', 'middle_01'] if kind == 'arm' else ['thigh', 'calf', 'foot']; A = np.array([s.J[f'{c}_{sd}'] for c in ch]); best = np.full(len(P), 1e9); t = np.zeros(len(P)); C = np.zeros_like(P); D = np.zeros_like(P); n = len(A) - 1
        for k in range(n):
            d = A[k + 1] - A[k]; q = ((P - A[k]) @ d) / (d @ d); q2 = np.clip(q, -9 if k == 0 else 0, 9 if k == n - 1 else 1); c = A[k] + q2[:, None] * d; r = np.linalg.norm(P - c, axis=1); m = r < best; best[m] = r[m]; t[m] = k + q2[m]; C[m] = c[m]; D[m] = norm(d)
        return t, C, D, best

    def weld(s, Q):
        T = quads_to_tris(Q); u, inv = np.unique(T, return_inverse=True); return u, inv.reshape(-1, 3)

    # ---- the general body garment ------------------------------------------------------------------------
    def fitted(s, name, keep, mat, off=.012, ease=(1.10, 1.05), sub=2, sim=dict(), pins=None, snap=None, charts=None, thick=.0045, prio=1.0, src='tights', lo_smooth=3, wind=None, post=None, add=True):
        """keep(P, info) -> quad mask from helper geometry. off(P, info) metres."""
        Qs = s.TQ if src == 'tights' else s.BQ; cen = s.X[Qs].mean(1); I = s.info(cen, Qs); Q = Qs[keep(cen, I)]; u, T = s.weld(Q); P0 = s.X[u]; IW = s.info_v(u); N0 = vn(P0, T); o = off(P0, IW) if callable(off) else np.full(len(u), off)
        P0 = P0 + N0 * o[:, None]
        if snap: P0 = snap(P0, IW, np.unique(boundary(T)))
        W = s.W[u]; ch = (charts or s.std_charts)(P0[T].mean(1), W[T].mean(1), vn(P0, T)[T].mean(1), u, T)
        eu, ev = ease; eu = eu(P0, IW) if callable(eu) else np.full(len(P0), eu); ev = ev(P0, IW) if callable(ev) else np.full(len(P0), ev); aw = W[:, JS('l', 'upperarm', 'lowerarm', 'lowerarm_twist', 'hand')].sum(1); ar = W[:, JS('r', 'upperarm', 'lowerarm', 'lowerarm_twist', 'hand')].sum(1); ax = np.tile([0, 1., 0], (len(P0), 1)); ax[aw > .5] = s.limb(P0, 'l', 'arm')[2][aw > .5]; ax[ar > .5] = s.limb(P0, 'r', 'arm')[2][ar > .5]
        def rs(R, E, at): d = norm(R[E[:, 1]] - R[E[:, 0]]); a = norm(at[2][E[:, 0]]); c = ((d * a).sum(1)) ** 2; return at[3][E, 0].mean(1) * (1 - c) + at[4][E, 0].mean(1) * c
        kw = dict(steps=(50, 25, 20), iters=10, bend=.06, offk=.45); kw.update(sim); offk = kw.pop('offk'); Ph, Th, Ph0, at = drape_ml(P0, T, rs, s.col, sub, None if pins is None else (lambda R, at: pins(R, dict(W=at[0]))), lambda R, at: np.maximum(at[1][:, 0] * offk, .003), attrs=[W, o[:, None], ax, eu[:, None], ev[:, None]], rng=s.rng, **kw)
        if post: Ph = post(Ph, Th)
        lo = lap(Ph, Th, lo_smooth, .5)[:len(P0)]; bd = np.unique(boundary(T)); lo[bd] = .4 * lo[bd] + .6 * Ph[bd]; lo = depenetrate(lo, T, s.col, .0025); s.col.add(Ph, Th, s.armflag(Ph, at[0]))
        p = Piece(name, lo, T, W, mat, ch, (Ph, Th, Ph0), None if wind is None else wind(lo), thick, prio, P0)
        if add: s.pieces.append(p)
        return p

    def info_v(s, u): P = s.X[u]; return dict(W=s.W[u], al=s.armw['l'][u], ar=s.armw['r'][u], ll=s.legw['l'][u], lr=s.legw['r'][u], tl=s.limb(P, 'l', 'arm')[0], tr=s.limb(P, 'r', 'arm')[0], gl=s.limb(P, 'l', 'leg')[0], gr=s.limb(P, 'r', 'leg')[0])
    def info(s, cen, Q):
        r = dict(al=s.armw['l'][Q].mean(1), ar=s.armw['r'][Q].mean(1), ll=s.legw['l'][Q].mean(1), lr=s.legw['r'][Q].mean(1)); r.update(tl=s.limb(cen, 'l', 'arm')[0], tr=s.limb(cen, 'r', 'arm')[0], gl=s.limb(cen, 'l', 'leg')[0], gr=s.limb(cen, 'r', 'leg')[0]); return r

    def std_charts(s, C, W, N, u, T):
        """front/back for torso, two halves for each limb"""
        aw = {sd: W[:, JS(sd, 'upperarm', 'lowerarm', 'lowerarm_twist', 'hand')].sum(1) for sd in 'lr'}; lw = {sd: W[:, JS(sd, 'thigh', 'calf', 'foot', 'ball')].sum(1) for sd in 'lr'}; c = np.where(N[:, 2] > .0, 0, 1)
        n2 = len(T) // 2; C, W, N = [np.tile(.5 * (a[:n2] + a[n2:]), (2, 1)) for a in (C, W, N)]; aw = {k_: np.tile(.5 * (a[:n2] + a[n2:]), 2) for k_, a in aw.items()}; lw = {k_: np.tile(.5 * (a[:n2] + a[n2:]), 2) for k_, a in lw.items()}; c = np.where(N[:, 2] > 0, 0, 1)
        for k, sd in enumerate('lr'):
            for w, kind, o in ((aw, 'arm', 2), (lw, 'leg', 6)):
                t, A, D, _ = s.limb(C, sd, kind); r = C - A; ref = np.array([0, 0, 1.]) if kind == 'leg' else norm(np.array([.0, .62, .78])); half = (r @ ref > 0) if kind == 'leg' else ((r * ref).sum(1) > 0); m = w[sd] > (.52 if kind == 'arm' else .5); c = np.where(m, o + 2 * k + (~half), c)
        n = len(T) // 2; c[n:] = c[:n]; return s.clean(c, T)

    def clean(s, c, T, it=6):
        """majority filter so charts have no stray triangles; then split disconnected bits."""
        E = {}; adj = [[] for _ in T]
        for t, tri in enumerate(T):
            for a, b in ((0, 1), (1, 2), (2, 0)):
                k = (min(tri[a], tri[b]), max(tri[a], tri[b]))
                if k in E: adj[t].append(E[k]); adj[E[k]].append(t)
                else: E[k] = t
        c = c.copy()
        for _ in range(it):
            n = c.copy()
            for t, a in enumerate(adj):
                if len(a) == 3 and sum(c[x] != c[t] for x in a) >= 2: v = [c[x] for x in a]; n[t] = max(set(v), key=v.count)
            if (n == c).all(): break
            c = n
        lab = -np.ones(len(T), int); k = 0
        for t in range(len(T)):
            if lab[t] >= 0: continue
            st = [t]; lab[t] = k
            while st:
                x = st.pop()
                for y in adj[x]:
                    if lab[y] < 0 and c[y] == c[x]: lab[y] = k; st.append(y)
            k += 1
        # merge crumbs into a neighbour
        cnt = np.bincount(lab)
        for t in np.argsort(cnt[lab]):
            if cnt[lab[t]] < 12:
                nb_ = [lab[x] for x in adj[t] if lab[x] != lab[t]]
                if nb_: lab[t] = nb_[0]
        return lab

    # ---- grids ---------------------------------------------------------------------------------------------
    def grid(s, name, G, mat, weights, closed=False, ease=1.04, sub=2, sim=dict(), pins=None, charts=None, thick=.0045, prio=1.0, wind=None, off=.007, lo_smooth=3, down=None, post=None, add=True, colmask=None):
        """G: (rows, cols, 3) quad grid; row 0 is the top. closed: last column joins the first."""
        R, C = G.shape[:2]; i = np.arange(R * C).reshape(R, C); j = np.concatenate([i, i[:, :1]], 1) if closed else i; a, b, c, d = j[:-1, :-1].ravel(), j[:-1, 1:].ravel(), j[1:, :-1].ravel(), j[1:, 1:].ravel(); T = np.concatenate([np.stack([a, c, d], 1), np.stack([a, d, b], 1)]); P0 = G.reshape(-1, 3); N = vn(P0, T)
        ctr = np.array([0, 0, .02]); fl = ((P0 - P0.mean(0)) * N * [1, .3, 1]).sum() < 0
        if fl: T = T[:, ::-1]
        ncol = j.shape[1] - 1; cc = np.tile(np.arange(ncol), R - 1); cc = np.r_[cc, cc]; ch = np.zeros(len(T), int) if charts is None else charts(cc, ncol, P0[T].mean(1))
        rc = np.stack([np.repeat(np.arange(R), C), np.tile(np.arange(C), R)], 1).astype(float); col = s.col if colmask is None else s.col.sub(colmask(s.col)); es = ease if callable(ease) else (lambda R_, E, at: np.full(len(E), ease))
        kw = dict(steps=(80, 40, 25), iters=10, bend=.05); kw.update(sim); Ph, Th, Ph0, at = drape_ml(P0, T, es, col, sub, None if pins is None else (lambda R_, at: pins(R_, at[0], R, C)), off, attrs=[rc], rng=s.rng, **kw)
        if post: Ph = post(Ph, Th)
        lo = lap(Ph, Th, lo_smooth, .5)[:len(P0)]; bd = np.unique(boundary(T)); lo[bd] = .3 * lo[bd] + .7 * Ph[bd]; lo = depenetrate(lo, T, col, .004); W = weights(lo); s.col.add(Ph, Th, s.armflag(Ph, np.zeros((len(Ph), NJ)))); p = Piece(name, lo, T, W, mat, ch, (Ph, Th, Ph0), None if wind is None else wind(lo, rc), thick, prio, P0, down=down)
        p.rc = rc[:len(P0)]
        if add: s.pieces.append(p)
        return p

    def hull(s, y, th, parts, off=0., cz=None):
        """Radius of the outermost surface at height y and angles th (0 = +x, pi/2 = +z), from the collider samples near that height."""
        m = (np.abs(s.col.P[:, 1] - y) < .02) & (s.col.F <= 0); Q = s.col.P[m]; aw = np.abs(Q[:, 0]) < parts; Q = Q[aw]; cz = .02 if cz is None else cz; r = np.hypot(Q[:, 0], Q[:, 2] - cz); a = np.arctan2(Q[:, 2] - cz, Q[:, 0]); out = np.zeros(len(th))
        for i, t in enumerate(th): d = np.abs((a - t + np.pi) % (2 * np.pi) - np.pi); k = d < .16; out[i] = np.percentile(r[k], 96) if k.any() else np.nan
        g = np.isfinite(out); out = np.interp(th, th[g], out[g], period=2 * np.pi); f = np.r_[out[-2:], out, out[:2]]; out = np.convolve(f, [.1, .2, .4, .2, .1], 'valid'); return out + off

    def skirt_weights(s, P, calf=.55, spread=.10, reach=1.0):
        W = np.zeros((len(P), NJ)); hy, ky = s.J['thigh_l'][1], s.J['calf_l'][1]; reach = reach(P) if callable(reach) else reach; a = smooth(hy + .05, hy - .26, P[:, 1]) * .92 * reach; l = smooth(-spread, spread, P[:, 0]); c = smooth(ky + .06, ky - .30, P[:, 1]) * calf
        # near the hip the cloth must lift at least as much as the leg under it, or the thigh comes through
        if not hasattr(s, '_legkd'): m = (s.X[:13380, 1] < s.waist + .06) & (s.X[:13380, 1] > ky - .1) & (np.abs(s.X[:13380, 0]) < .35) & (s.W[:13380, IDX['hand_l']] + s.W[:13380, IDX['hand_r']] + s.W[:13380, IDX['lowerarm_l']] + s.W[:13380, IDX['lowerarm_r']] < .1); i = np.where(m)[0]; s._legkd = cKDTree(s.X[i]), s.W[i][:, [IDX[f'{b}_{c}'] for b in ('thigh', 'calf') for c in 'lr']].sum(1)
        dk, ik_ = s._legkd[0].query(P, k=6); wk = 1 / (dk + .01); a = np.maximum(a, (s._legkd[1][ik_] * wk).sum(1) / wk.sum(1) * .96 * reach * smooth(.16, .06, dk[:, 0]))
        a = a * (1 - .45 * smooth(.10, .17, np.abs(P[:, 0])) * smooth(.12, .05, np.abs(P[:, 2])) * smooth(hy - .30, hy - .08, P[:, 1]))  # outer hip: don't ride up when the legs spread
        up = smooth(hy + .06, s.waist + .02, P[:, 1]); W[:, IDX['pelvis']] = (1 - a) * (1 - .55 * up); W[:, IDX['spine_01']] = (1 - a) * .55 * up
        for sd, w in (('l', l), ('r', 1 - l)): W[:, IDX[f'thigh_{sd}']] = a * w * (1 - c); W[:, IDX[f'calf_{sd}']] = a * w * c
        return W

    def skirt(s, name, mat, length, flare=.10, n=40, rows=11, top=None, split=None, ease=1.03, off=.012, calf=.55, fold=.012, folds=9, sim=dict(), prio=1.0, thick=.0045, off_top=.004, gather=1.0, zshift=0.):
        """length: hem height above ground. split: None, 'front', 'both' (riding slits) -> open grid(s)."""
        top = s.waist if top is None else top; ys = top + (length - top) * np.linspace(0, 1, rows) ** 1.05; hip = s.J['thigh_l'][1]; cl = split is None
        segs = [(np.linspace(0, 2 * np.pi, n, endpoint=False), True)] if cl else ([(np.pi / 2 + np.linspace(.03, 2 * np.pi - .03, n), False)] if split == 'front' else [(np.pi / 2 + np.linspace(.04, np.pi - .02, n // 2), False), (np.pi / 2 + np.linspace(np.pi + .02, 2 * np.pi - .04, n // 2), False)]); out = []
        full = np.linspace(0, 2 * np.pi, 48, endpoint=False); R = []; prev = None
        for i, y in enumerate(ys):
            r = s.hull(max(y, s.J['calf_l'][1] - .1), full, .36, 0); r = r if prev is None else np.maximum(r, prev * .985); prev = r; R.append(r)
        for si, (th, closed) in enumerate(segs):
            ph = s.rng.uniform(0, 6.28, 3); G = []
            for i, y in enumerate(ys):
                k = i / (rows - 1); r = np.interp(th % (2 * np.pi), full, R[i], period=2 * np.pi); r = r + off_top + (off - off_top) * min(1, k * 4) + flare * k ** 1.15 + fold * smooth(0, .7, k) * (np.sin(folds * th + ph[0]) + .5 * np.sin((folds * 1.7) * th + ph[1])); G.append(np.stack([r * np.cos(th), np.full(len(th), y), .02 + r * np.sin(th) + zshift * k], 1))
            nm = name if len(segs) == 1 else f'{name}{si}'; h = 2 if closed else (2 if split == 'front' else 1)
            out.append(s.grid(nm, np.array(G), mat, lambda P: s.skirt_weights(P, calf), closed, ease, 2, dict(dict(steps=(70, 35, 25), bend=.05), **sim), lambda P, rc, R_, C_: rc[:, 0] < .6, (lambda c, nc, cen, h=h: (c * h) // nc), thick, prio, lambda P, rc: np.clip(rc[:, 0] / (rows - 1), 0, 1) ** 1.5 * .8, off=.006))
        return out

    # ---- cloaks -----------------------------------------------------------------------------------------------
    def cloak_weights(s, P, side=None):
        W = np.zeros((len(P), NJ)); ch = {c: np.array([s.J[f'cloak_{c}_0{k}'] for k in (1, 2, 3, 4)]) for c in 'lmr'}; ys = ch['m'][:, 1]; x = P[:, 0]; xl = ch['l'][1][0]; f = np.clip(np.abs(x) / xl, 0, 1); f = f * f * (3 - 2 * f); y = P[:, 1]; top = smooth(ys[0] - .02, ys[0] - .20, y)
        kk = np.clip(np.interp(-y, -ys, [0, 1, 2, 3]) + .5, .5, 3.0) - .5; k0 = np.clip(np.floor(kk), 0, 3).astype(int); fr = kk - k0; k1 = np.minimum(k0 + 1, 3)
        for c, w in (('m', 1 - f), ('l', f * (x > 0)), ('r', f * (x <= 0))):
            for k in range(4): W[:, IDX[f'cloak_{c}_0{k+1}']] += top * w * ((k0 == k) * (1 - fr) + (k1 == k) * fr)
        # shoulders follow the clavicles, the rest the chest
        sh = smooth(.05, .17, np.abs(x)) * .45; W[:, IDX['spine_03']] += (1 - top) * (1 - sh); W[:, IDX['clavicle_l']] += (1 - top) * sh * (x > 0); W[:, IDX['clavicle_r']] += (1 - top) * sh * (x <= 0); return W / W.sum(1, keepdims=True)

    def cloak(s, name, mat, hem=.35, a0=-.75, a1=np.pi + .75, n=34, rows=15, neck=.075, flare=.30, sim=dict(), prio=.9, asym=0., folds=7, wind=None, drop=0., pinw=.5, thick=.005, armcut=.45):
        """Half-circle cloak from the neck, over the shoulders and down the back. Angles measured so pi/2 = back."""
        th = np.linspace(a0, a1, n); ny = s.J['neck_01'][1] + .005 - drop; G = []; sy = s.J['upperarm_l'][1] + .075
        for i in range(rows):
            k = i / (rows - 1); L = (ny - hem) * 1.02 + .13; sL = k * L  # arc length from neck
            rr = neck + np.minimum(sL, .20) * .98; y = ny - np.minimum(sL, .20) * .32 - np.maximum(sL - .20, 0); rad = rr + flare * k ** 1.3 * .8; el = 1.0 - .20 * smooth(0, .15, sL)
            fo = .016 * smooth(.15, .7, k) * np.sin(folds * th + 1.); G.append(np.stack([(rad + fo) * np.cos(th) * 1.08, np.full(n, y) + asym * k * np.cos(th), -.005 - (rad * el * .86 + fo) * np.sin(th)], 1))
        G = np.array(G); return s.grid(name, G, mat, s.cloak_weights, False, 1.03, 2, dict(dict(steps=(120, 50, 30), bend=.045), **sim), lambda P, rc, R_, C_: rc[:, 0] < pinw, lambda c, nc, cen: (c * 2) // nc, thick, prio, lambda P, rc: smooth(.15, 1., rc[:, 0] / (rows - 1)), off=.013, colmask=lambda c: c.F < armcut)

    # ---- straps, belts, tubes -----------------------------------------------------------------------------------
    def strap(s, name, pts, width, mat, closed=False, n=40, off=.004, thick=.004, W=None, prio=1.3, up=None, smooth_=2, sag=0, taper=None, arms=False):
        """Flat ribbon following the outer surface through 3D way-points (projected onto the collider)."""
        pts = np.array(pts, float); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.r_[pts, pts[:1]] if closed else pts, axis=0), axis=1))]; q = np.linspace(0, t[-1], n + 1 if closed else n); C = np.stack([np.interp(q, t, (np.r_[pts, pts[:1]] if closed else pts)[:, k]) for k in range(3)], 1); C = C[:-1] if closed else C
        col = s.col if arms else s.col.sub(s.col.F < .3)
        for _ in range(4):
            d, i = col.kd.query(C); nr = col.N[i]; dd = ((C - col.P[i]) * nr).sum(1); C = C + nr * (off - dd)[:, None] * np.where(np.abs(dd - off) < .15, 1, 0)[:, None]
            for _ in range(smooth_): C = .5 * C + .25 * (np.roll(C, 1, 0) + np.roll(C, -1, 0)) if closed else np.r_[C[:1], .5 * C[1:-1] + .25 * (C[2:] + C[:-2]), C[-1:]]
        for _ in range(5):  # smoothing pulls a strap into the shoulder it goes over: lift it back out
            C = C if closed or _ == 4 else np.r_[C[:1], .5 * C[1:-1] + .25 * (C[2:] + C[:-2]), C[-1:]]
            d, i = col.kd.query(C); nr = col.N[i]; dd = ((C - col.P[i]) * nr).sum(1); up_ = np.clip(off - dd, 0, .06) * (np.abs(dd) < .15); up_ = np.maximum(up_, .5 * (np.r_[up_[1:], 0] + np.r_[0, up_[:-1]])); C = C + nr * up_[:, None]
        d, i = col.kd.query(C); nr = col.N[i]
        for _ in range(3): nr = norm(.5 * nr + .25 * (np.roll(nr, 1, 0) + np.roll(nr, -1, 0))) if closed else norm(np.r_[nr[:1], .5 * nr[1:-1] + .25 * (nr[2:] + nr[:-2]), nr[-1:]])
        tg = norm(np.roll(C, -1, 0) - np.roll(C, 1, 0)) if closed else norm(np.gradient(C, axis=0)); bn = norm(np.cross(tg, nr)); nr = np.cross(bn, tg); w = np.full(len(C), width) if taper is None else width * np.interp(np.linspace(0, 1, len(C)), *taper); m = len(C)
        prof = [(-.5, -.6 * thick), (-.5, thick * .55), (-.30, thick), (.30, thick), (.5, thick * .55), (.5, -.6 * thick)]; P = np.concatenate([C + bn * (a * w)[:, None] + nr * h for a, h in prof]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; K = len(prof); g = np.arange(K * m).reshape(K, m); vv = np.r_[0, np.cumsum([np.hypot((b[0] - a[0]) * width, b[1] - a[1]) for a, b in zip(prof, prof[1:])])]; UV = np.stack([np.repeat(vv, m), np.tile(L, K)], 1)
        if closed: P = np.concatenate([P.reshape(K, m, 3), P.reshape(K, m, 3)[:, :1]], 1).reshape(-1, 3); L2 = np.r_[L, L[-1] + np.linalg.norm(C[0] - C[-1])]; m += 1; g = np.arange(K * m).reshape(K, m); UV = np.stack([np.repeat(vv, m), np.tile(L2, K)], 1)
        a, b, c, d_ = g[:-1, :-1].ravel(), g[:-1, 1:].ravel(), g[1:, :-1].ravel(), g[1:, 1:].ravel(); T = np.concatenate([np.stack([a, b, c], 1), np.stack([b, d_, c], 1)]); Nn = vn(P, T); ref = np.tile(np.r_[nr, nr[:1]] if closed else nr, (K, 1))
        if (Nn * ref).sum() < 0: T = T[:, ::-1]
        W = s.near_weights(P) if W is None else W if callable(W) else (np.repeat(W, len(P), 0) if len(W) == 1 else W)
        p = Piece(name, P, T, W(P) if callable(W) else W, mat, None, None, None, 0, prio, uv=UV, edges=False); p.C = C; p.Nr = nr; s.pieces.append(p); s.col.add(P, T, np.zeros(len(P))); return p

    def near_weights(s, P, k=6, src=None):
        """Weights from the nearest already-dressed surface (garments first, then body)."""
        A, B = [], []
        for q in ([x for x in s.pieces if x.name.split(':')[0] not in ('strap',)] if src is None else src): A.append(q.P); B.append(q.W)
        A.append(s.X[:13380]); B.append(s.W[:13380]); A = np.concatenate(A); B = np.concatenate(B); d, i = cKDTree(A).query(P, k=k); w = 1 / (d + .004); w /= w.sum(1, keepdims=True); return np.einsum('ij,ijk->ik', w, B[i])

    def solid(s, name, P, T, mat, joint, uv=None, prio=1.0, W=None, down=None):
        """Rigid piece bound to one joint (buckles, helmets, plates)."""
        if W is None: W = np.zeros((len(P), NJ)); W[:, IDX[joint]] = 1
        if uv is None: uv = unwrap(P, T, 6, down)
        p = Piece(name, P, T, W, mat, None, None, None, 0, prio, uv=uv, edges=False); s.pieces.append(p); return p

    # ---- skin that shows -----------------------------------------------------------------------------------------
    def skin_piece(s, name, sel, mat, target, prio=2.2, lock_seam=True):
        """Part of the bare body (hands, forearms, feet), thinned with meshoptimizer; keeps MakeHuman uv for the photo lookup."""
        isl = ht.islands(); m = sel(isl, s.X[s.BQ].mean(1), s.info(s.X[s.BQ].mean(1), s.BQ)); Q, FT = s.BQ[m], s.BFT[m]; T, TT = quads_to_tris(Q, FT); key = np.stack([T.ravel(), TT.ravel()], 1); uq, inv = np.unique(key, axis=0, return_inverse=True); T2 = inv.reshape(-1, 3); v = uq[:, 0]; P = s.X[v]; Nf = s.f.N[v]
        c = f'{WORK}/skT_{name}_{target}_{len(T2)}.npy'
        if not os.path.exists(c): R0 = to_shared(ref_shape())[0]; lk = np.zeros(len(v), bool); lk[np.unique(boundary(T2))] = True; np.save(c, simplify(R0[v] * 10, T2, target, vn(R0[v], T2), [.25] * 3, lk))
        R = np.load(c); u, inv = np.unique(R, return_inverse=True); return P[u], inv.reshape(-1, 3), s.W[v[u]], base()['VT'][uq[u, 1]], Nf[u], v[u]
