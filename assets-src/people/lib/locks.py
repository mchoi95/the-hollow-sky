"""Hair styles and beards: strands are combed over the real skull in layers and turned into textured cards."""
from person import *
from scipy.spatial import cKDTree
PI = np.pi
TILES = [('d1', 'dense', 60, 300), ('d2', 'dense', 60, 300), ('m1', 'mid', 48, 300), ('m2', 'mid', 48, 300), ('w1', 'wisp', 28, 300), ('w2', 'wisp', 28, 300), ('cp', 'cap', 150, 300), ('cb', 'beardcap', 128, 190), ('sh', 'short', 64, 150), ('sh2', 'short', 64, 150), ('sx', 'short', 64, 72), ('sx2', 'short', 64, 72), ('bd', 'beard', 60, 130), ('bd2', 'beard', 60, 130), ('bl', 'mid', 48, 170), ('bl2', 'mid', 48, 170), ('tf', 'tuft', 44, 90), ('tf2', 'tuft', 44, 90), ('fu', 'pelt', 96, 100), ('b1', 'brow', 44, 44), ('b2', 'brow', 44, 44), ('b3', 'brow', 44, 44), ('lu', 'lashU', 256, 52), ('ll', 'lashL', 256, 36)]
LOCKS = [(f'k{i}', 'lock', 40, 250) for i in range(6)] + [('kc', 'dense', 64, 190), ('hs', 'solid', 64, 14), ('hb', 'solid', 64, 14)]  # beards, single hairs of beard and brow
A3 = lambda *a: np.array(a, float)


def paint_brows(r, p, seed=1):
    """Real brow hairs drawn into the skin itself; the cards on top only add depth."""
    rng = np.random.default_rng(seed); A = r['albedo']; H_, W_ = A.shape[:2]; tone, sid, gry, al, vv = [np.zeros((H_, W_)) for _ in range(5)]; c = sk_.curve(BROW, 300); n = int(p.get('n', 62) * 4.2); th = p.get('thick', 1.); L = p.get('len', .0085) * 3260; arch, low = p.get('arch', 0), p.get('low', 0); col = srgb2lin(np.array(p['col'], float) / 255); gc = srgb2lin(np.array(p.get('greycol', [170, 166, 160]), float) / 255)
    for sd in (0, 1):
        t = rng.beta(1.0, 1.15, n); i = (t * (len(c) - 1)).astype(int); w = np.interp(t, [0, .12, .5, 1], [8, 9.5, 7.5, 2.5]) * th; off = np.clip(rng.normal(0, .5, n), -1.1, 1.1); q = c[i].copy(); q[:, 1] += off * w + low * 6 - arch * 9 * np.sin(np.pi * np.clip(t * 1.1, 0, 1)) ** 2 + (p.get('asym', 0) * 5 if sd else 0); ang = np.deg2rad(np.interp(t, [0, .15, .45, 1], [80, 48, 18, -14]) + off * -16 + rng.normal(0, 9, n)); dx, dy = -np.cos(ang), -np.sin(ang)
        if sd: q[:, 0] = 2 * 514 - q[:, 0]; dx = -dx
        ln = L * .9 * np.interp(t, [0, .3, 1], [.7, 1., .75]) * rng.uniform(.6, 1.2, n)
        if p.get('gap') and sd == p['gap'][0]: k = np.abs(t - p['gap'][1]) > p['gap'][2]; q, dx, dy, ln = q[k], dx[k], dy[k], ln[k]
        for (x, y), a, b, l in zip(q, dx, dy, ln):
            s = np.linspace(0, 1, max(int(l * 1.4), 6)); hr._splat(tone, sid, gry, al, vv, x + a * l * s, y + b * l * s + .10 * l * s * s, .85 * (1 - .7 * s), s, rng.uniform(.6, 1.1), rng.uniform(), float(rng.uniform() < p.get('grey', 0)), .62 * p.get('dens', 1))
    bed = np.clip(ndi.gaussian_filter(al, 3.2) * .55, 0, .5)[..., None] * p.get('bed', 1.); A[:] = A * (1 - bed) + A * (.35 + .65 * col / np.maximum(col.max(), .2)) * .8 * bed; k = (al * .95)[..., None]; C = (col * (1 - gry[..., None]) + gc * gry[..., None]) * (.55 + .6 * tone)[..., None]; A[:] = A * (1 - k) + C * k; r['rough'] = r['rough'] * (1 - al * .1); return r


class Hair:
    ear_up = 0.  # raise for ears that stand clear of the hair: it then lies behind them instead of over their tops
    ear_in = 0.  # how much deeper it sinks at the front of a close-set ear, so that none of it shows in the hollow
    def __init__(s, f, pm, r, at, seed=1, cloth=None):
        s.f, s.pm, s.r, s.at, s.rng = f, pm, r, at, np.random.default_rng(seed); d = f.d; T = d['T'][(d['tag'][d['T']] < 2).all(1)]; s.X, s.N = f.X[d['vid']], f.N[d['vid']]; s.sf = hr.Surf(s.X, T, s.N, .0028); s.px = np.einsum('ij,ijk->ik', s.sf.b, d['px'][T[s.sf.t]]); m = r['hairy']; xi = np.clip(s.px.astype(int), 0, 1023); s.m = m[xi[:, 1], xi[:, 0]]; s.tag = d['tag'][T[s.sf.t][:, 0]]; s.C = s.f.sk_c if hasattr(f, 'sk_c') else build()['pos'][IDX['Head']] * [0, 1, 1] + [0, .085, .012]
        # everything hair can rest on: skull, neck, shoulders or the clothes over them
        T2 = d['T'][(d['tag'][d['T']] < 4).all(1)]; a = hr.Surf(s.X, T2, s.N, .0032); P, N = [a.P], [a.N]
        if cloth is not None: k = cloth.P[:, 1] > 1.0; P.append(cloth.P[k]); N.append(cloth.N[k])
        s.col = object.__new__(hr.Surf); s.col.P, s.col.N = np.concatenate(P), np.concatenate(N); s.col.kd = cKDTree(s.col.P); s.parts = []; s.extra = []; q = s.sf.P; s.hw = max(np.abs(q[(q[:, 1] > 1.717) & (np.abs(q[:, 2]) < .07), 0]).max(), .0735)

    def roots(s, rad, sel=None, dens=1., crowd=None):
        w = s.m * dens
        if sel is not None: w = w * sel(s.sf.P)
        k = np.where(w > .12)[0]; i = k[hr.poisson(s.sf.P[k], np.clip(w[k] * 1.4, 0, 1), rad if crowd is None else rad / np.sqrt(crowd(s.sf.P[k])), s.rng)]; return s.sf.P[i], s.sf.N[i]

    def add(s, C, Nn, width, tiles, tag=0., taper=(.85, .6), nmix=.55, tilt=.22, ao0=.45, across=2, curve=.0, vr=(0, 1)):
        K = len(C); 
        if K == 0: return
        bx = np.array([s.at.box[t] for t in tiles])[s.rng.integers(len(tiles), size=K)]; m = hr.cards(C, Nn, width, bx, taper, across, curve, s.rng.normal(0, tilt, K), flip=s.rng.random(K) < .5, vr=vr); rad = m['P'] - s.C; rad[:, 1] = np.maximum(rad[:, 1], -.012); rad = norm(rad); mx = (nmix * smooth(-.15, .45, (m['N'] * rad).sum(1)))[:, None]; m['N'] = norm(m['N'] * (1 - mx) + rad * mx); m['ao'] = np.interp(m['t'], [0, .35, 1], [ao0, .85, .80]); m['fix'] = np.zeros(len(m['P'])); s.parts.append(m)

    def comb(s, rad, L, field, off=.006, width=.016, tiles=('d1', 'd2'), nseg=4, grav=.2, sel=None, lift=.25, steer=None, wave=.05, stiff=.6, jitter=.18, dens=1., crowd=None, lim=.2, far=None, **kw):
        P, N = s.roots(rad, sel, dens, crowd); K = len(P)
        if K == 0: return
        d = field(P, N); d = d - N * (d * N).sum(1, keepdims=True); d = norm(norm(d) + s.rng.normal(0, jitter, (K, 3))); d = norm(d + N * lift); LL = L(P) if callable(L) else np.full(K, L); LL = LL * s.rng.uniform(.82, 1.12, K); of = off * s.rng.uniform(.6, 1.35, K); C, Nn = hr.grow(P - N * .001, d, LL, nseg, s.col, of, grav, steer, wave, s.rng, stiff); k = np.where(C[..., 1] > 1.585, np.abs(C[..., 0]), 0).max(1) < lim * max(1., s.hw / .0745); C, Nn = C[k], Nn[k]
        if far: h = s.sf.P; d_, i_ = cKDTree(h).query(C); up_ = ((C - h[i_]) * s.sf.N[i_]).sum(2).max(1); e_ = s.f.d['px']; e_ = s.f.X[s.f.d['vid']][(s.f.d['tag'] == 0) & (np.hypot((np.abs(e_[:, 0] - 514) - 452) / 46, (e_[:, 1] - 312) / 120) < .8)]; lo_, hi_ = e_.min(0), e_.max(0); k = (up_ < far) & ~((np.abs(C[..., 0]) > .058) & (C[..., 1] > lo_[1]) & (C[..., 1] < hi_[1] + .002) & (C[..., 2] > lo_[2] - .002) & (C[..., 2] < hi_[2] + .002)).any(1); C, Nn = C[k], Nn[k]  # nothing across the ear
        K = len(C); s.add(C, Nn, width * s.rng.uniform(.75, 1.2, K), tiles, **kw)

    def strokes(s, field, L=.018, n=5200, col=None, fade=.75, sel=None):
        """Individual hairs drawn on the skin itself, following the combing, so the hairline grows out of the forehead instead of starting at a card."""
        r, rng = s.r, s.rng; A = r['albedo']; m = r['hairy'] * sk_.earless(); tag = sk_.fields()['tag']; s.heal(tag); m = m * s.nape(m, tag); w = np.where(tag <= 1, m, 0); yy, xx = np.where(w > .06); k = rng.choice(len(yy), n, p=w[yy, xx] / w[yy, xx].sum()); q = np.stack([xx[k], yy[k]], 1) + rng.random((n, 2)); P, N, U_, V_, R, B, ok = s.pm.at(q); d = field(P, N); d = d - N * (d * N).sum(1, keepdims=True); d = norm(norm(d) + rng.normal(0, .14, (n, 3))); a, b = (d * U_).sum(1), (d * V_).sum(1); l = np.hypot(a, b).clip(1e-3); a, b = a / l, b / l; hc = s.hc; tone, sid, gry, al, vv = [np.zeros(m.shape) for _ in range(5)]; scale = np.where(tag[yy[k], xx[k]] == 1, 1700, 3000); ln = L * scale * rng.uniform(.5, 1.2, n); c0 = srgb2lin(np.array(hc['base'], float) / 255); g0 = srgb2lin(np.array(hc.get('greycol', [196, 192, 186]), float) / 255)
        for i in np.where(ok)[0]:
            t = np.linspace(0, 1, max(int(ln[i] * 1.2), 6)); hr._splat(tone, sid, gry, al, vv, q[i, 0] + a[i] * ln[i] * t, q[i, 1] + b[i] * ln[i] * t, .8 * (1 - .6 * t), t, rng.uniform(.45, 1.1), rng.uniform(), float(rng.uniform() < hc.get('grey', 0)), .55)
        al = al * (tag <= 1); k = (al * fade)[..., None]; C = (c0 * (1 - gry[..., None]) + g0 * gry[..., None]) * np.exp((sid - .5) * .6)[..., None] * (.26 + .42 * tone)[..., None]; bed = (np.clip(ndi.gaussian_filter(al, 5.) * 1.1, 0, .82) * smooth(.30, .95, m) * fade)[..., None]; A[:] = A * (1 - bed) + c0 * .42 * bed; A[:] = A * (1 - k) + C * k; r['rough'] += al * .05

    def heal(s, tag):
        """The skin of the scalp and that of the face meet in one tone: the back piece is shaded towards the front one along the join."""
        if s.r.get('healed'): return
        s.r['healed'] = 1; A = s.r['albedo']; i = np.clip(s.px.astype(int), 0, 1023); lo = {}
        for t in (0, 1): w = (tag == t) * 1.; b = ndi.gaussian_filter(w, 5.) + 1e-4; lo[t] = np.log(np.maximum(np.stack([ndi.gaussian_filter(A[..., c] * w, 5.) / b for c in range(3)], -1), 1e-3))
        a, b = np.where(s.tag == 0)[0], np.where(s.tag == 1)[0]; d, k = cKDTree(s.sf.P[a]).query(s.sf.P[b]); j = np.where(d < .0035)[0]
        if len(j) < 20: return
        rat = np.clip(lo[0][i[a[k[j]], 1], i[a[k[j]], 0]] - lo[1][i[b[j], 1], i[b[j], 0]], -.7, .7); D, q = cKDTree(s.sf.P[b[j]]).query(s.sf.P[b], k=24); w = 1 / (D + .002); w /= w.sum(1, keepdims=True); g = np.einsum('ij,ijk->ik', w, rat[q]) * smooth(.040, .0, D[:, 0])[:, None]
        yy, xx = np.where(tag == 1); q, k = cKDTree(s.px[b]).query(np.stack([xx, yy], 1), distance_upper_bound=20.); ok = np.isfinite(q); o = np.zeros(A.shape); o[yy[ok], xx[ok]] = g[k[ok]]; w = np.zeros(tag.shape); w[yy[ok], xx[ok]] = 1; wb = ndi.gaussian_filter(w, 3.) + 1e-4
        for c in range(3): A[..., c] *= np.where(w > 0, np.exp(ndi.gaussian_filter(o[..., c], 3.) / wb), 1.)

    def nape(s, m, tag):
        """The drawn hair of the scalp must thin out towards the bare skin beside and below it: 0..1 over the atlas, by distance across the join."""
        i = np.clip(s.px.astype(int), 0, 1023); v = m[i[:, 1], i[:, 0]]; a = np.where((s.tag == 0) & (v < .25))[0]; b = np.where((s.tag == 1) & (v > .02))[0]
        if not len(a) or not len(b): return 1.
        d = cKDTree(s.sf.P[a]).query(s.sf.P[b])[0]; g = smooth(.002, .020, d + .004 * noise(s.sf.P[b], 180., 3, 2)); yy, xx = np.where(tag == 1); q, k = cKDTree(s.px[b]).query(np.stack([xx, yy], 1), distance_upper_bound=20.); ok = np.isfinite(q); o = np.ones(m.shape); o[yy[ok], xx[ok]] = g[k[ok]]; return np.where(tag == 1, ndi.gaussian_filter(o, 1.5), 1.)

    def ear_y(s): e = s.f.X[s.f.d['vid']][(s.f.d['tag'] == 0) & (np.abs(s.f.d['px'][:, 0] - 90) < 40) & (np.abs(s.f.d['px'][:, 1] - 330) < 60)]; return e[:, 1].mean() + .012 + s.ear_up

    def cap(s, B, side=0, x0=0., off=.0052, K=14, cols=3, rows=9, puff=0., groove=.0014, cut=.34, end=.10, v1=None, soft=1.2, bridge=True, tile='cp', gf=1.):
        """The mass of the hair as one fitted skin over the skull: strands run from the hairline to B. side = +-1 stops at a parting x = x0."""
        B = A3(*B); C = s.C; hd = s.sf.P - C; hr_ = np.linalg.norm(hd, axis=1); kd = cKDTree(hd / hr_[:, None]); b = norm(B - C); e1 = norm(A3(0, 1, 0) - b * b[1]); e2 = np.cross(b, e1); n = K * cols; ph = np.arange(n) / n * 2 * PI; th = np.linspace(.0, 2.9, 180)
        def ray(ph_, th_): return np.cos(th_)[..., None] * b + np.sin(th_)[..., None] * (np.cos(ph_)[..., None] * e1 + np.sin(ph_)[..., None] * e2)
        def rad(D): d, i = kd.query(D, k=6); w = 1 / (d + .004); w /= w.sum(-1, keepdims=True); return (hr_[i] * w).sum(-1), (s.m[i] * w).sum(-1)
        D = ray(ph[:, None] + 0 * th[None], th[None] + 0 * ph[:, None]); r, m = rad(D); ok = m > cut
        X_ = C + D * r[..., None]; ear = (np.abs(X_[..., 0]) > .055) & (X_[..., 1] > s.ear_y()) & (X_[..., 1] < 1.71) & (np.abs(X_[..., 2]) < .06); ok |= ear & (np.cumsum((m > cut)[:, ::-1], 1)[:, ::-1] > 2)
        if side: ok &= (X_[..., 0] - x0) * side > .0008
        ok[:, :6] = True; tm = th[np.where(ok.all(1), len(th) - 1, np.argmin(ok, 1) - 1)]; tm = ndi.gaussian_filter1d(np.minimum(tm, ndi.maximum_filter1d(tm, 3, mode='wrap')), soft * .5, mode='wrap') + s.rng.uniform(-.012, .006, n); t = np.linspace(0, 1, rows) ** 1.25; Ps, Us, Ts, ts, ks = [], [], [], [], []; bx = s.at.box[tile]; sd = int(s.rng.integers(999)); o_ = 0
        for k in range(K):
            j = np.arange(k * cols, (k + 1) * cols + 1); tk = tm[j % n]
            if tk.max() < end + .16: continue
            pk = np.r_[ph, ph[:1] + 2 * PI][j - 0 * j] if j[-1] == n else ph[j]; TH = np.maximum(tk[:, None], end + .02) + (end - np.maximum(tk[:, None], end + .02)) * t[None]; PH = pk[:, None] + 0 * TH; Dk = ray(PH, TH); rk, _ = rad(Dk); q = np.stack([np.cos(PH) * 5.5, np.sin(PH) * 5.5, TH * .9 * gf], -1); g = noise(q * [gf, gf, 1], 1., sd, 3); rk = rk + off * smooth(0, .22, t)[None] + puff * np.sin(PI * t)[None] + groove * g * smooth(.03, .25, t)[None]; X = C + Dk * rk[..., None]; hl_ = s.hw + .0065 + .014 * smooth(s.ear_y() + .000, s.ear_y() + .020, X[..., 1]); hl_ = hl_ - (s.ear_in * smooth(.030, .042, X[..., 2]) * smooth(.090, .076, X[..., 2]) * smooth(s.ear_y() - .004, s.ear_y() - .014, X[..., 1]) + .011 * smooth(.012, .026, X[..., 2]) * smooth(.090, .076, X[..., 2]) * smooth(s.ear_y() + .012, s.ear_y() + .002, X[..., 1]) if s.ear_up else 0); X[..., 0] = np.where(X[..., 1] < 1.715, np.clip(X[..., 0], -hl_, hl_), X[..., 0]); wb = (smooth(.86, 1., t) * bridge)[None, :, None]; X = X * (1 - wb) + (B + (X - (C + b * np.linalg.norm(B - C))) * .22) * wb; ln = np.linalg.norm(np.diff(X, axis=1), axis=2).sum(1).mean(); u = np.arange(cols + 1) / cols; u = u if s.rng.random() < .5 else 1 - u; ve = min(ln / .27, .96) if v1 is None else v1; Ps.append(X.reshape(-1, 3)); Us.append(np.stack([bx[0] + (bx[2] - bx[0]) * np.repeat(u, rows), bx[1] + (bx[3] - bx[1]) * ve * np.tile(t, cols + 1)], 1)); i = np.arange((cols + 1) * rows).reshape(cols + 1, rows) + o_; a, b_, c, d = i[:-1, :-1].ravel(), i[1:, :-1].ravel(), i[:-1, 1:].ravel(), i[1:, 1:].ravel(); Ts.append(np.concatenate([np.stack([a, b_, c], 1), np.stack([b_, d, c], 1)])); ts.append(np.tile(t, cols + 1)); ks.append(np.full(len(Ps[-1]), k)); o_ += len(Ps[-1])
        P, T, t = np.concatenate(Ps), np.concatenate(Ts), np.concatenate(ts); w_ = np.unique(P.round(5), axis=0, return_inverse=True)[1].ravel(); nw = np.zeros((w_.max() + 1, 3)); fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); flip = (fn * (P[T].mean(1) - C)).sum() < 0; T = T[:, ::-1] if flip else T; fn = -fn if flip else fn
        for c in range(3): np.add.at(nw, w_[T[:, c]], fn)
        s.parts.append(dict(P=P, N=norm(norm(nw)[w_] * .8 + norm(P - C) * .2), UV=np.concatenate(Us), T=T, t=t, k=np.concatenate(ks), ao=np.interp(t, [0, .3, .8, 1], [.95, 1, .9, .6]), fix=np.zeros(len(P))))

    # ---- ways of combing -----------------------------------------------------------------------
    @staticmethod
    def whorl(P, N, q=A3(.012, 1.762, -.045)): return P - q
    def back(s, side=.0): return lambda P, N: np.stack([P[:, 0] * 1.5 + side, .55 * smooth(.02, .10, P[:, 2]) - .7 * smooth(.03, -.08, P[:, 2]), -1 + 0 * P[:, 0]], 1)
    def part(s, x0=.03, back=.35):
        """Parted on top; from the crown backwards it simply falls."""
        def f(P, N): k = smooth(-.075, -.015, P[:, 2]); dx = P[:, 0] - x0; return np.stack([np.where(dx > 0, 1., -1.) * k + P[:, 0] * 1.8 * (1 - k), -.9 * smooth(.0, .07, np.abs(dx)) * k - 1.5 * (1 - k), -back * k - .25 * (1 - k)], 1)
        return f
    def tied(s, B): B = A3(*B); return (lambda P, N: B - P), B

    def short(s, L=.045, rad=.0135, field=None, off=.008, width=.019, grav=.35, lift=.40, wave=.10, top=None, tiles=('bl', 'bl2', 'm1'), sides=.6, back=.8, nseg=3, sel=None, mess=1., under=None):
        field = field or s.whorl; s.strokes(field, min(L * .5, .02), 7000, fade=.85); q = min(L / .05, 1.)
        if L >= .035: s.cap(s.on_skull(under or (.012, 1.765, -.05), off * .7), off=off * .7, K=12, cols=2, rows=7, v1=.8); off = off * q
        LL = lambda P: L * (1 + (0 if top is None else top - 1) * smooth(1.70, 1.74, P[:, 1])) * (sides + (1 - sides) * smooth(1.66, 1.72, P[:, 1]))
        kw = dict(nmix=.86, tilt=.07, taper=(.9, .28), lim=.108)
        if L < .035: tiles = ('sx', 'sx2'); width = min(width, .013); rad = min(rad, .0095); lift *= .25; mess *= .5; kw = dict(nmix=.9, tilt=.05, taper=(1, .8), lim=.094)
        if L < .035: s.comb(rad, lambda P: LL(P) * .9, field, off * .5, width, tiles, 2, grav, sel, lift * .4, wave=wave * .5, jitter=.16 * mess, stiff=.8, ao0=.7, **kw)
        s.comb(rad * 1.05, LL, field, off, width, tiles, nseg if L >= .035 else 2, grav, sel, lift, wave=wave, jitter=.28 * mess, stiff=.8, ao0=.82 if L >= .035 else .85, **kw)
        if L >= .035: s.comb(rad * 1.7, lambda P: LL(P) * 1.12, field, off * 1.7, width * .8, tiles, nseg, grav, sel, lift * 1.2, wave=wave * 1.3, jitter=.42 * mess, stiff=.8, ao0=.88, **kw)

    def crop(s, puff=.006, B=(0, 1.700, -.095), fuzz=.018):
        """Close, tightly curled hair: a soft cap with a broken surface and a little fuzz along its edge."""
        fd = s.whorl; s.strokes(fd, .010, 9000, fade=.95); s.cap(B, off=.0045, puff=puff, K=16, cols=3, rows=12, groove=.0042, bridge=False, tile='cb', end=.02, gf=2.4, v1=.95)

    def trim(s, sel, L=.007, n=5200):
        """A thin, close-cut beard: every hair drawn on the skin."""
        s.beard_strokes(sel, L, 0., n)

    def fringe(s, L=.03, B=(0, 1.655, -.105), puff=.004, dens=1.):
        """What is left round a bald head: one soft mass combed back over the ears, with a little loose hair at its edges."""
        fd = s.back(); s.strokes(fd, .018, 7000, fade=.9); s.cap(B, off=.0040, puff=puff, K=14, cols=3, rows=9, groove=.0030, bridge=False, cut=.40, end=.02); f2 = lambda P, N: fd(P, N) * [1, 1, .55] * (1 - .7 * smooth(-.055, -.085, P[:, 2]))[:, None] + np.stack([0 * P[:, 0], -.6 * smooth(1.70, 1.62, P[:, 1]) - 1.3 * smooth(-.045, -.08, P[:, 2]), 0 * P[:, 0]], 1); kw = dict(nmix=.92, tilt=.06, taper=(.85, .30), ao0=.95, lim=.0875)
        s.comb(.0125, L * 1.25, f2, .0050 + puff, .011, ('m1', 'm2', 'bl'), 4, .12, lambda P: dens * (1 - s.edge()) * s.offear() * smooth(1.728, 1.715, P[:, 1]) * smooth(.035, .015, P[:, 2]) * smooth(-.13, -.10, P[:, 2]), .03, s.hug(.001 + puff), .05, jitter=.08, stiff=.5, far=.0170, **dict(kw, taper=(.8, .16)))
        s.comb(.0085, L * 1.0, f2, .0035, .009, ('bl', 'bl2'), 4, .20, lambda P: smooth(1.625, 1.60, P[:, 1]) * smooth(1.565, 1.580, P[:, 1]) * (P[:, 2] < 0) * dens, .03, s.hug(.0008), .05, jitter=.10, stiff=.5, far=.0135, **dict(kw, taper=(.8, .14)))

    def tieback(s, B, rad=.0145, off=(.0035, .0075), width=.017, wisps=0, puff=0., wl=.09, nseg=4, loose=True):
        B = s.on_skull(B, .0085 + puff); fd, B = s.tied(B); hg = s.hug(.0002 + puff); ln = lambda P: np.linalg.norm(P - B, axis=1) * 1.16 + .012
        def st(p, t, d): v = B - p; q, n, _ = s.sf.query(p); v = v - n * (v * n).sum(1, keepdims=True) * .8; return norm(v) * .55 + hg(p, t, d) * smooth(.02, .05, np.linalg.norm(B - p, axis=1))[:, None]
        sel = lambda P: 1. * (np.linalg.norm(P - B, axis=1) > .018)
        s.cap(B, puff=puff)  # loose strips lie at nearly the height of the cap and can show as slabs from behind; the knights go without
        if loose: s.comb(rad * 2.2, lambda P: ln(P) * .97, fd, .0048 + puff, width * .62, ('m1', 'm2'), nseg + 1, 0., lambda P: sel(P) * (1 - s.edge()) * s.offear(), .0, st, .010, jitter=.05, tilt=.01, taper=(.6, .35), ao0=.95, nmix=.94, lim=.0835)
        s.strokes(fd, .020, 8500, fade=.92)
        if wisps:
            fr = lambda P: smooth(.045, .058, np.abs(P[:, 0])) * smooth(.02, .045, P[:, 2]) * smooth(1.655, 1.675, P[:, 1]) * smooth(1.735, 1.72, P[:, 1]) + .5 * smooth(1.60, 1.575, P[:, 1]); s.comb(.022, wl, lambda P, N: np.stack([P[:, 0] * 1.2, -1.2 + 0 * P[:, 0], -.15 + 0 * P[:, 0]], 1), .007, .009, ('w1', 'w2'), 6, .5, fr, .22, None, .10, jitter=.20, dens=min(wisps / 20, 1), nmix=.5, stiff=1.2)
        return B

    def on_skull(s, B, h): b = norm(A3(*B) - s.C); q, n, _ = s.sf.query(s.C + b * .11); q2 = s.sf.P[np.argmax((norm(s.sf.P - s.C) * b).sum(1))]; return s.C + b * (np.linalg.norm(q2 - s.C) + h)

    def tail(s, B, L=.13, n=16, d0=(0, -.55, -.75), r=.012, width=.020):
        """A short horse-tail from the tie."""
        ax = norm(A3(*d0)); a = norm(np.cross(ax, A3(1, 0, 0))); b = np.cross(ax, a); Cs, Ns = [], []
        for lay, m in ((.35, n // 3), (1., n - n // 3)):
            th = (np.arange(m) + s.rng.uniform(-.2, .2, m)) / m * 2 * PI; o = np.cos(th)[:, None] * a + np.sin(th)[:, None] * b; R = B - ax * .006 + o * r * lay * .55; C, Nn = hr.grow(R, norm(ax + o * .30 * lay), L * s.rng.uniform(.85, 1.1, m), 6, s.col, r * (.4 + .5 * lay), .75, None, .03, s.rng, .9); t = np.linspace(0, 1, 7); mid = C.mean(0); C = C + (mid[None] - C) * (.55 * smooth(.35, 1, t))[None, :, None]; Cs.append(C); Ns.append(norm(np.repeat(o[:, None], 7, 1) * .8 + Nn * .4))
        s.add(np.concatenate(Cs), np.concatenate(Ns), width, ('d1', 'd2', 'm1'), taper=(.8, .45), nmix=.15, tilt=.1, ao0=.75, vr=(.05, 1)); s.ties = getattr(s, 'ties', []) + [(B + ax * .006, ax, r * .62)]; return B

    def tieback2(s, B, rad=.0140, off=(.0035, .0075), width=.016, nseg=4):
        """Middle parting, both halves drawn to a point behind each ear."""
        B = s.on_skull(B, .0070); hg = s.hug(.0002); bs = lambda P: np.stack([np.where(P[:, 0] > 0, 1, -1) * B[0], 0 * P[:, 0] + B[1], 0 * P[:, 0] + B[2]], 1); fd = lambda P, N: norm(bs(P) - P) + np.stack([np.sign(P[:, 0]) * .8 * smooth(.05, .0, np.abs(P[:, 0])), 0 * P[:, 0], 0 * P[:, 0]], 1); ln = lambda P: np.linalg.norm(P - bs(P), axis=1) * 1.18 + .012
        def st(p, t, d): v = bs(p) - p; q, n, _ = s.sf.query(p); v = v - n * (v * n).sum(1, keepdims=True) * .8; return norm(v) * .5 + hg(p, t, d) * smooth(.02, .05, np.linalg.norm(bs(p) - p, axis=1))[:, None]
        sel = lambda P: 1. * (np.linalg.norm(P - bs(P), axis=1) > .016); s.strokes(fd)
        for sg in (1, -1): s.cap(B * [sg, 1, 1], sg, 0., K=12)
        s.comb(rad * 2.2, lambda P: ln(P) * .97, fd, .0048, width * .62, ('m1', 'm2'), nseg + 1, 0., lambda P: sel(P) * (1 - s.edge()) * s.offear(), .0, st, .010, jitter=.05, tilt=.01, taper=(.6, .35), ao0=.95, nmix=.94, lim=.0835)
        s.strokes(fd, .020, 5000, fade=.92); return B

    def hug(s, room):
        """steering that keeps a strand within `room` of the head"""
        def st(p, t, d): q, n, _ = s.sf.query(p); h = ((p - q) * n).sum(1); return -n * (np.clip((h - .006 - room * (.4 + t)) / .005, 0, 2.) * 1.5 * smooth(1.56, 1.61, q[:, 1]))[:, None]
        return st

    def offear(s): P = s.sf.P; return 1. - (np.abs(P[:, 0]) > .05) * smooth(1.715, 1.695, P[:, 1]) * (np.abs(P[:, 2]) < .07)

    def edge(s, w=.6):
        """1 close to the hairline, 0 well inside the hair."""
        if not hasattr(s, '_edge'): k = (s.m > .5) ; b = cKDTree(s.sf.P[~k & (s.sf.P[:, 1] > 1.62)]); s._edge = smooth(.016, .006, b.query(s.sf.P)[0])
        return s._edge

    def cull(s, m, P, T, reach=.075):
        """Drop hair that lies completely under a scarf, hood or helmet."""
        import embreex.rtcore_scene as rs; from embreex.mesh_construction import TriangleMesh
        sc = rs.EmbreeScene(); TriangleMesh(sc, P[T].astype(np.float32)); d = norm(m['P'] - s.C); h = np.zeros(len(d), bool)
        for a in ([0, 0, 0], [.15, 0, 0], [-.15, 0, 0], [0, .15, 0], [0, -.15, 0], [0, 0, .15], [0, 0, -.15]): dd = norm(d + a); r = sc.run((m['P'] - dd * .01).astype(np.float32), dd.astype(np.float32), query='DISTANCE', dists=np.full(len(d), reach, np.float32)); hh = r < reach * .99; h = hh if a == [0, 0, 0] else h & hh
        cov = np.ones(m['k'].max() + 1, bool); np.logical_and.at(cov, m['k'], h); T2 = m['T'][~h[m['T']].all(1) & ~cov[m['k'][m['T'][:, 0]]]]; u, inv = np.unique(T2, return_inverse=True); return {k: (inv.reshape(-1, 3) if k == 'T' else v[u]) for k, v in m.items()}

    def swept(s, L=.10, rad=.0120, off=.0070, B=(0., 1.640, -.100), width=.0125, side=.15, lift=.16, wave=.06, mess=1., front=0, puff=.004):
        """Grown-out hair pushed back off the brow by wind and hands, falling over ears and nape."""
        f0 = s.back(side)
        def fd(P, N): d = f0(P, N); lo = smooth(1.70, 1.64, P[:, 1])[:, None]; return d * (1 - lo) + np.stack([P[:, 0] * 2., -1.3 + 0 * P[:, 0], -.55 + 0 * P[:, 0]], 1) * lo
        s.strokes(fd, .022, 7500, fade=.88); s.cap(B, off=.0060, puff=puff, K=16, cols=3, rows=10, groove=.0040, bridge=False); ln = lambda P: L * (.75 + .45 * smooth(1.68, 1.75, P[:, 1])); ed = s.edge(); X = s.sf.P; low = np.maximum(smooth(1.70, 1.665, X[:, 1]), smooth(-.02, -.06, X[:, 2]) * smooth(1.745, 1.72, X[:, 1]))
        s.comb(rad * 1.35, ln, fd, off + puff, width * 1.75, ('d1', 'd2'), 4, .22, lambda P: (1 - ed) * low, .02, s.hug(.003 + puff), wave * .5, .75, .06 * mess, nmix=.92, tilt=.04, taper=(1., .75), ao0=.85, lim=.0965); s.comb(rad * 1.9, lambda P: ln(P) * 1.08, fd, off * 1.25 + puff, width * 1.3, ('m1', 'm2', 'd1'), 5, .22, lambda P: (1 - ed) * low, .02, s.hug(.006 + puff), wave, .75, .10 * mess, nmix=.90, tilt=.06, taper=(.9, .6), ao0=.95, lim=.0965)
        hl = lambda P: smooth(.030, .055, P[:, 2]) * smooth(1.68, 1.70, P[:, 1]); s.comb(.0125, L * .85, fd, .0045, .010, ('m1', 'm2'), 5, .0, lambda P: hl(P) * ed, .0, s.hug(.002 + puff), .02, .8, .07, nmix=.9, tilt=.03, taper=(.9, .5), ao0=.95)
        if front:  # a few strands that never stay back
            P = np.array([[.012 + .022 * i * (1 if i % 2 else -1), 1.735, .10] for i in range(front)]); q, n, _ = s.sf.query(P); d = norm(np.stack([np.sign(P[:, 0]) * .9, -.25 + 0 * P[:, 0], .40 + 0 * P[:, 0]], 1)); C_, Nn = hr.grow(q, d, L * s.rng.uniform(.5, .8, front), 6, s.col, .005, .80, None, .05, s.rng, .9); s.add(C_, Nn, .009, ('m1', 'w1', 'w2'), taper=(.7, .4), nmix=.5, tilt=.1, ao0=.9)

    def bun(s, B, r=.030, squash=.8, n=26, up=.35):
        """Coiled knot: a dark core with strand cards wound round it."""
        ax = norm(B - s.C); ax = norm(ax + A3(0, up, 0)); c = B + ax * r * .55; a = norm(np.cross(ax, A3(1, 0, 0))); b = np.cross(ax, a); rng = s.rng; Cs, Ns = [], []
        for i in range(n):
            lay = i / n; t = np.linspace(0, rng.uniform(2.0, 3.2), 7) + rng.uniform(0, 6.28); el = -.35 + 1.75 * lay + .12 * np.sin(t * 1.5) + np.linspace(0, .22, 7); rr = r * (1 + .10 * rng.normal()); D = np.cos(el)[:, None] * (np.cos(t)[:, None] * a + np.sin(t)[:, None] * b) + np.sin(el)[:, None] * ax * squash; Cs.append(c + D * rr); Ns.append(norm(D))
        s.add(np.array(Cs), np.array(Ns), r * .85, ('d1', 'd2', 'm1'), taper=(1, .7), tilt=.1, nmix=.1, ao0=.75, vr=(.05, .75)); g = hr.tube(np.stack([c - ax * r * .7, c - ax * r * .3, c + ax * r * .1, c + ax * r * squash * .75]), np.array([.5, .85, .86, .05]) * r, 8, s.at.box['d1'], a, vr=(.05, .3)); g['ao'] = np.full(len(g['P']), .35); g['fix'] = np.zeros(len(g['P'])); s.parts.append(g); return c

    def braid(s, B, L=.32, r=.015, d0=A3(0, -.5, -.6), off=.012, seg=18, tail=True, tie=True, side=0., drop=1.):
        """One hanging plait, resting on neck and clothes; follows neck and spine."""
        C, N = hr.grow(B[None], norm(A3(*d0))[None], L, seg, s.col, r * .8 + off * .3, 1.1 * drop, (lambda p, t, d: A3(side, 0, 0)[None]) if side else None, 0, None, .8); C, N = C[0], N[0]; m = max(int(L / r * 1.55), 16); q = np.linspace(0, 1, m); t0 = np.linspace(0, 1, seg + 1); C2 = np.stack([np.interp(q, t0, C[:, k]) for k in range(3)], 1); N2 = norm(np.stack([np.interp(q, t0, N[:, k]) for k in range(3)], 1))
        for _ in range(3): C2[1:-1] = .5 * C2[1:-1] + .25 * (C2[2:] + C2[:-2]); N2[1:-1] = norm(.5 * N2[1:-1] + .25 * (N2[2:] + N2[:-2]))
        C2 = C2 + (B + norm(s.C - B) * r * .9 - C2[0] - N2[0] * r * .5) * smooth(.16, 0, q)[:, None]
        T_ = norm(np.gradient(C2, axis=0)); Bn = norm(np.cross(T_, N2)); N2 = np.cross(Bn, T_); rad = r * np.interp(q, [0, .08, .8, 1], [.80, 1.06, .84, .58]); C2 = C2 + N2 * r * .5; ang = 2 * PI * q * L / (r * 5.2)
        for k in range(3):  # three real strands, over and under
            ph = 2 * PI * k / 3; S_ = C2 + Bn * (np.sin(ang + ph) * rad * .70)[:, None] + N2 * (np.sin(2 * (ang + ph)) * rad * .36)[:, None]; g = hr.tube(S_, rad * .56, 5, s.at.box['d1' if k % 2 else 'd2'], N2[m // 2] + [1e-3, 0, 1e-3], vr=(.06, .60)); d = ((g['P'] - np.repeat(C2, 6, 0)) * np.repeat(N2, 6, 0)).sum(1) / np.repeat(rad, 6); g['ao'] = np.clip(.62 + .38 * d, .25, 1); g['fix'] = np.repeat(q, 6); s.parts.append(g)
        C, r_e = C2, rad[-1]
        if tail: e = C[-2]; K = 7; dd = norm(C[-1] - C[-2]); R = np.repeat(e[None], K, 0); P2, N2 = hr.grow(R, dd + s.rng.normal(0, .22, (K, 3)), .075, 3, s.col, r * .7, .6, None, 0, s.rng); s.add(P2, N2, .016, ('sh', 'sh2'), nmix=.1, ao0=.8); s.parts[-1]['fix'][:] = 1
        s.ties = getattr(s, 'ties', []) + [(C[-2], norm(C[-1] - C[-3]), rad[-2])]; return C

    @staticmethod
    def keepout(p, t=0):
        """Keeps long hair off the face: anything in front of the ears is moved aside past the cheekbones."""
        x, y, z = p[:, 0], p[:, 1], p[:, 2]; lim = .066 * smooth(1.752, 1.700, y) + .004 * smooth(1.60, 1.50, y); fr = smooth(.030, .055, z) * smooth(1.42, 1.48, y); sg = np.where(x >= 0, 1., -1.); q = p.copy(); ax = np.abs(x); q[:, 0] = sg * (ax + np.maximum(lim - ax, 0) * fr); q[:, 2] = z - np.maximum(z - .070, 0) * .6 * smooth(1.70, 1.66, y); return q

    def long(s, L=.30, x0=.03, rad=.0128, layers=((.004, 1.), (.010, .97)), width=.020, back=.30, tuck=1., front=1., grav=.55, wave=.0, sel=None, curl=0., lift=.06, clump=.65, nseg=8, wl=.15, volume=1.):
        """Loose hair from a parting: combed as a whole, gathered into locks, then waved together so neighbours agree."""
        fd = s.part(x0, back); s.strokes(fd, .024, 7500, fade=.88)
        if sel is None:
            for sg in (1, -1): s.cap((.070 * sg, 1.625, -.045), sg, x0, off=.0045 * volume, K=12, cols=2, rows=8)
        def st(p, t, d): nearear = smooth(.050, .066, np.abs(p[:, 0])) * smooth(1.71, 1.67, p[:, 1]) * smooth(1.56, 1.60, p[:, 1]) * smooth(-.04, .02, p[:, 2]); return np.stack([0 * nearear, 0 * nearear, -.45 * tuck * nearear], 1)
        ln = lambda P: L * (1 + .18 * (P[:, 1] - 1.66) / .10) * (1 - (1 - front) * smooth(.03, .08, P[:, 2])) + .02; phs = s.rng.uniform(0, 6.28, 3)
        for k, (o, q_) in enumerate(layers):
            pr_ = lambda P: 1 + 3. * smooth(.022, .010, np.abs(P[:, 0] - x0)) * (P[:, 1] > 1.70); P, N = s.roots(rad * (1 + .12 * k), sel, 1., pr_); keep = ~((P[:, 2] > .070) & (np.abs(P[:, 0] - x0) < .030)) | (P[:, 1] < 1.70); P, N = P[keep], N[keep]; K = len(P); d = fd(P, N); d = d - N * (d * N).sum(1, keepdims=True); d = norm(norm(d) + s.rng.normal(0, .05, (K, 3))); d = norm(d + N * (lift + .05 * k)); LL = ln(P) * q_ * s.rng.uniform(.88, 1.08, K); C, Nn = hr.grow(P - N * .001, d, LL, nseg, s.col, o * volume * s.rng.uniform(.7, 1.3, K), grav, st, 0, s.rng, .8, fix=s.keepout); t = np.linspace(0, 1, nseg + 1)
            g = hr.poisson(P, np.ones(K), .022, s.rng); gi = g[cKDTree(P[g]).query(P)[1]]; k_ = clump * smooth(.10, .85, t)[None, :, None]; tgt = C[gi] + (P - P[gi])[:, None] * (1 - .72 * t)[None, :, None]; C = C * (1 - k_) + tgt * k_
            for _ in range(3): C[:, 1:-1] = .5 * C[:, 1:-1] + .25 * (C[:, 2:] + C[:, :-2])
            if wave or curl:  # never fewer than six points to a wave, or curls turn into zigzags
                T_ = norm(np.gradient(C, axis=1)); B = norm(np.cross(T_, Nn)); ph = 9 * noise(P[gi] * 1., 9., 3, 2) + phs[0]; wl_ = np.maximum(wl, 6. * LL / nseg); s_ = t[None] * (LL / wl_)[:, None]; am = smooth(.12, .5, t)[None]; C = C + B * (np.sin(2 * PI * s_ + ph[:, None]) * am * .050 * wave)[..., None] + Nn * (np.cos(2 * PI * s_ + ph[:, None]) * am * .030 * (wave + curl))[..., None]
            q, n, _ = s.col.push(C.reshape(-1, 3), np.tile(np.maximum(o * .8, .003), (K * (nseg + 1), 1)).ravel() * np.tile(smooth(0, .15, t), K)); C = q.reshape(C.shape)
            for _ in range(2): C[:, 1:-1] = .5 * C[:, 1:-1] + .25 * (C[:, 2:] + C[:, :-2])
            s.add(C, Nn, width * s.rng.uniform(.8, 1.2, K) * (1 - .12 * k), ('d1', 'd2') if k < 1 else ('d1', 'd2', 'm1', 'm2'), taper=(.95, .55), nmix=.82, tilt=.07, ao0=.55 + .12 * k)

    def mane(s, **k): import beard; beard.mane(s, **k)
    def whiskers(s, sel, **k): import beard; beard.whiskers(s, sel, **k)

    # ---- facial hair (rides on the face morphs) ---------------------------------------------------
    def beard(s, L=.03, chin=1.6, mous=1., rad=.0075, width=.014, tiles=('bd', 'bd2'), grav=.35, lift=.45, sel=None, dens=1., cheek=1., curl=.06, layers=1, fork=0., vol=1., shell=True, nm=.88):
        bm = s.r['beard']; xi = np.clip(s.px.astype(int), 0, 1023); m = bm[xi[:, 1], xi[:, 0]] * (s.tag == 0); px = s.px; dx = np.abs(px[:, 0] - 514); mo = smooth(545, 530, px[:, 1]) * smooth(104, 90, dx) * smooth(480, 490, px[:, 1]); ck = smooth(560, 520, px[:, 1]) * smooth(90, 120, dx); w = m * dens * (1 - ck * (1 - cheek)) * (1 - mo * (1 - min(mous, 1)))
        if sel is not None: w = w * sel(px)
        s.beard_strokes(sel, min(L, .016), cheek)
        big = L > .045  # a long beard is mostly strands; its body stays close to the jaw
        if shell: s.beard_shell(min(L, .034), min(chin, 1.3) if big else chin, mous, sel, cheek, dark=big)
        if big: tiles, lift, grav = ('d1', 'm1', 'd2'), lift * .45, max(grav, .8)
        for l in range(layers):
            k = np.where(w > .25)[0]; i = k[hr.poisson(s.sf.P[k], np.clip(w[k] * 1.3, 0, 1), rad * (1 + .35 * l) * np.where(mo[k] > .5, .62, np.where(big & (dx[k] < 120) & (px[k, 1] > 575), .62, 1.)), s.rng)]; P, N, q = s.sf.P[i], s.sf.N[i], px[i]; K = len(i); d_ = np.abs(q[:, 0] - 514); m_ = mo[i] > .5; y = q[:, 1]; ch = smooth(560, 640, y) * smooth(150, 60, d_); LL = L * (.45 + .55 * smooth(400, 560, y)) * (1 + (chin - 1) * ch); LL = np.where(m_, np.minimum(L * .8, .022) * max(mous, .3) * (1 + .5 * smooth(20, 80, d_)), LL) * s.rng.uniform(.7, 1.15, K) * (1 - .12 * l)
            sx = np.sign(q[:, 0] - 514) ; down = np.stack([-.25 * np.sign(P[:, 0]) * smooth(.03, .07, np.abs(P[:, 0])) + fork * sx * ch, -1 + 0 * y, .10 + .25 * ch], 1); mdir = np.stack([np.sign(P[:, 0]) * (.35 + 1.0 * smooth(4, 60, d_)), -.75 + 0 * y, .1 + 0 * y], 1); d = np.where(m_[:, None], mdir, down); d = d - N * (d * N).sum(1, keepdims=True) * .9; d = norm(norm(d) + N * (lift * vol) + s.rng.normal(0, .16, (K, 3))); C, Nn = hr.grow(P + N * .001, d, LL, 3 if L < .045 else 6, s.sf, .003 + (.30 * min(L, .034) if shell else 0) + .004 * l * vol, grav, None, curl, s.rng, .85); n0 = len(s.parts); s.add(C, Nn, width * s.rng.uniform(.7, 1.2, K) * np.where(m_, .75, 1), tiles, taper=(.9, .6), nmix=nm if shell else .45, tilt=.07, ao0=.8 + .1 * l); p = s.parts.pop(); t = s.sf.T[s.sf.t[i]]; vid = s.f.d['vid'][t]; b = s.sf.b[i]; p['ref'] = (vid[p['k']], b[p['k']]); s.extra.append(p)

    def beard_w(s, sel, cheek=1., mous=1.):
        m = s.r['beard'] * (sk_.fields()['tag'] == 0); yy, xx = np.mgrid[0:1024, 0:1024]; q0 = np.stack([xx, yy], -1).reshape(-1, 2).astype(float); w = m * (sel(q0).reshape(m.shape) if sel is not None else 1); dx = np.abs(xx - 514); mo = smooth(545, 530, yy) * smooth(104, 90, dx) * smooth(480, 490, yy); return w * (1 - smooth(560, 520, yy) * smooth(90, 120, dx) * (1 - cheek)) * (1 - mo * (1 - min(mous, 1))), mo

    def beard_shell(s, L, chin, mous, sel, cheek, th=.30, drop=.55, dark=False):
        """The body of the beard: the skin itself lifted off the jaw, draped, and covered in combed strands. It moves with the face."""
        w, mo = s.beard_w(sel, cheek, mous); w = ndi.gaussian_filter(w, 5) * (1 - .9 * s.r['lip']); hp = s.f.head_part(); px, P, N, v = hp['px'], hp['P'], hp['N'], hp['vid']; xi = np.clip(px.astype(int), 0, 1023); W = w[xi[:, 1], xi[:, 0]] * (hp['tag'] == 0); M_ = mo[xi[:, 1], xi[:, 0]]; T = hp['T'][(W[hp['T']].max(1) > .16) & (hp['tag'][hp['T']] == 0).all(1)]
        if len(T) < 8: return
        # split long triangles once so the edge of the beard is not the edge of the face mesh
        q = [np.zeros((len(P), 3), int) + np.arange(len(P))[:, None], np.tile([1., 0, 0], (len(P), 1))]; e = np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1); eu, ei = np.unique(e, axis=0, return_inverse=True); ei = ei.ravel().reshape(3, -1) + len(P); R = np.concatenate([q[0], np.stack([eu[:, 0], eu[:, 1], eu[:, 0]], 1)]); B = np.concatenate([q[1], np.tile([.5, .5, 0], (len(eu), 1))]); T = np.concatenate([np.stack([T[:, 0], ei[0], ei[2]], 1), np.stack([ei[0], T[:, 1], ei[1]], 1), np.stack([ei[2], ei[1], T[:, 2]], 1), np.stack([ei[0], ei[1], ei[2]], 1)]); mixv = lambda A: np.einsum('ij,ijk->ik', B, A[R]); P, N, px = mixv(P), norm(mixv(N)), mixv(px); xi = np.clip(px.astype(int), 0, 1023); W = w[xi[:, 1], xi[:, 0]]; M_ = mo[xi[:, 1], xi[:, 0]]; T = T[W[T].max(1) > .14]; vid = v[R]
        d_ = np.abs(px[:, 0] - 514); y = px[:, 1]; ch = smooth(545, 640, y) * smooth(170, 60, d_); g = smooth(.12, .62, W); jaw = smooth(420, 600, y); H_ = L * th * (.45 + .75 * jaw) * (1 + .6 * (chin - 1) * ch); H_ = np.where(M_ > .5, np.minimum(L * .30, .0065) * max(mous, .3) ** .5, H_); drp = L * drop * (.25 * jaw + (chin - .7) * ch) * (1 - M_); fold = noise(np.stack([px[:, 0] / 17., y / 90., 0 * y], -1), 1., 5, 2); P2 = P + N * (H_ * g * (1 + .22 * fold))[:, None] + np.stack([-.15 * np.sign(P[:, 0]) * smooth(.03, .06, np.abs(P[:, 0])), -1 + 0 * y, .30 * ch], 1) * (drp * g * (1 + .15 * fold))[:, None]
        top = np.array([np.argmax(c > .2) if (c > .2).any() else 540 for c in w.T]); t2 = np.array([530 + np.argmax(c[530:] > .2) if (c[530:] > .2).any() else 540 for c in w.T]); y0 = np.where(M_ > .5, top[xi[:, 0]], np.where(d_ < 95, t2[xi[:, 0]], top[xi[:, 0]])); run = np.maximum(y - y0, 0) / 3260.; mm = M_ > .5; uu = np.where(mm, d_ / 3260. * .55 + (y - 500) / 3260. * -.8, np.arctan2(P[:, 0], P[:, 2] + .03) * .085) / .034 + 7.3; uu = np.abs((uu % 2) - 1); vv = .05 + .17 * smooth(.14, .60, W) + np.where(mm, d_ / 3260. * .9 + run * .4, run) / .27; bx = s.at.box['cb']; u_, inv = np.unique(T, return_inverse=True); T = inv.reshape(-1, 3); nn = np.zeros((len(P), 3)); P3 = P2[u_]; fn = np.cross(P3[T[:, 1]] - P3[T[:, 0]], P3[T[:, 2]] - P3[T[:, 0]]); n2 = np.zeros((len(u_), 3)); [np.add.at(n2, T[:, c], fn) for c in range(3)]; n2 = norm(norm(n2) + .35 * N[u_])
        s.extra.append(dict(P=P3, N=n2, UV=np.stack([bx[0] + (bx[2] - bx[0]) * (.02 + .96 * uu[u_]), bx[1] + (bx[3] - bx[1]) * np.minimum(vv[u_], .97)], 1), T=T, t=np.zeros(len(u_)), k=np.zeros(len(u_), int), ref=(vid[u_], B[u_]), ao=(.62 + .38 * g[u_] * smooth(.0, .02, run[u_] + .012)) * (1 if not dark else .42), fix=np.zeros(len(u_))))

    def beard_strokes(s, sel, L, cheek=1., n=6500, m=None):
        r, rng = s.r, s.rng; A = r['albedo']; m = (r['beard'] if m is None else m) * (sk_.fields()['tag'] == 0); yy, xx = np.mgrid[0:1024, 0:1024]; q0 = np.stack([xx, yy], -1).reshape(-1, 2).astype(float); w = m * (sel(q0).reshape(m.shape) if sel is not None else 1); dx = np.abs(xx - 514); w = w * (1 - smooth(560, 520, yy) * smooth(90, 120, dx) * (1 - cheek)) * (1 - r['lip']); y, x = np.where(w > .05)
        if not len(y): return
        n = int(n * min(1., len(y) / 60000 + .15)); k = rng.choice(len(y), n, p=w[y, x] / w[y, x].sum()); hc = s.hb; tone, sid, gry, al, vv = [np.zeros(m.shape) for _ in range(5)]; c0 = srgb2lin(np.array(hc['base'], float) / 255); g0 = srgb2lin(np.array(hc.get('greycol', [170, 166, 160]), float) / 255)
        for X, Y in zip(x[k] + rng.random(n), y[k] + rng.random(n)): ln = L * 3000 * rng.uniform(.5, 1.1); sx = np.sign(X - 514); mo = Y < 540 and abs(X - 514) < 95; a = (.8 * sx if mo else .25 * sx) + rng.normal(0, .25); b = 1.; l = np.hypot(a, b); t = np.linspace(0, 1, max(int(ln * 1.2), 6)); hr._splat(tone, sid, gry, al, vv, X + a / l * ln * t, Y + b / l * ln * t, .75 * (1 - .6 * t), t, rng.uniform(.45, 1.1), rng.uniform(), float(rng.uniform() < hc.get('grey', 0)), .55)
        al = al * (sk_.fields()['tag'] == 0) * (1 - .8 * r['lip']); k = (al * .85)[..., None]; C = (c0 * (1 - gry[..., None]) + g0 * gry[..., None]) * np.exp((sid - .5) * .6)[..., None] * (.40 + .70 * tone)[..., None]; A[:] = A * (1 - k) + C * k

    def finish(s, y0=1.560, cover=None):
        """Merge head hair, weights and baked occlusion."""
        for c, ax, r in getattr(s, 'ties', []):  # a dark cord wound round every tail and plait
            h = max(r * .8, .006); C_ = c + ax * np.linspace(-h, h, 5)[:, None]; g = hr.tube(C_, r * np.array([.95, 1.18, 1.10, 1.18, .95]), 8, s.at.box['cp'], A3(.3, .1, 1), vr=(.30, .34)); g['ao'] = np.tile(np.array([.10, .30, .18, .30, .10])[:, None], (1, 9)).ravel(); g['fix'] = np.zeros(len(g['P'])); s.parts.append(g)
        if not s.parts: return None
        m = hr.merge([{k: v for k, v in p.items() if k in ('P', 'N', 'UV', 'T', 't', 'k', 'ao')} for p in s.parts]); P = m['P']; W = np.zeros((len(P), NJ)); a = smooth(y0 - .05, y0 + .04, P[:, 1]); b = smooth(1.40, 1.52, P[:, 1]); W[:, IDX['Head']] = a; W[:, IDX['neck_01']] = (1 - a) * b; W[:, IDX['spine_03']] = (1 - a) * (1 - b); m['W'] = W; o_ = 0
        for p in s.parts:
            if 'W' in p: m['W'][o_:o_ + len(p['P'])] = p['W']
            o_ += len(p['P'])
        if cover is not None: m = s.cull(m, *cover); P = m['P']
        o = ao(P, m['N'], np.concatenate([s.X, P]), np.concatenate([s.f.d['T'], m['T'] + len(s.X)]), 28, .045, .0025); m['ao'] = np.clip(m['ao'] * (.35 + .75 * o), .12, 1); return m
