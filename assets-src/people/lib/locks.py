"""Hair styles and beards: strands are combed over the real skull in layers and turned into textured cards."""
from person import *
from scipy.spatial import cKDTree
PI = np.pi
TILES = [('d1', 'dense', 60, 300), ('d2', 'dense', 60, 300), ('m1', 'mid', 48, 300), ('m2', 'mid', 48, 300), ('w1', 'wisp', 28, 300), ('w2', 'wisp', 28, 300), ('braid', 'braid', 56, 300), ('sh', 'short', 64, 150), ('sh2', 'short', 64, 150), ('sx', 'short', 64, 72), ('sx2', 'short', 64, 72), ('bd', 'beard', 60, 130), ('bd2', 'beard', 60, 130), ('bl', 'mid', 48, 170), ('bl2', 'mid', 48, 170), ('tf', 'tuft', 44, 90), ('tf2', 'tuft', 44, 90), ('fu', 'fur', 64, 80), ('b1', 'brow', 44, 44), ('b2', 'brow', 44, 44), ('b3', 'brow', 44, 44), ('lu', 'lashU', 256, 52), ('ll', 'lashL', 256, 36)]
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
    def __init__(s, f, pm, r, at, seed=1, cloth=None):
        s.f, s.pm, s.r, s.at, s.rng = f, pm, r, at, np.random.default_rng(seed); d = f.d; T = d['T'][(d['tag'][d['T']] < 2).all(1)]; s.X, s.N = f.X[d['vid']], f.N[d['vid']]; s.sf = hr.Surf(s.X, T, s.N, .0028); s.px = np.einsum('ij,ijk->ik', s.sf.b, d['px'][T[s.sf.t]]); m = r['hairy']; xi = np.clip(s.px.astype(int), 0, 1023); s.m = m[xi[:, 1], xi[:, 0]]; s.tag = d['tag'][T[s.sf.t][:, 0]]; s.C = s.f.sk_c if hasattr(f, 'sk_c') else build()['pos'][IDX['Head']] * [0, 1, 1] + [0, .085, .012]
        # everything hair can rest on: skull, neck, shoulders or the clothes over them
        T2 = d['T'][(d['tag'][d['T']] < 4).all(1)]; a = hr.Surf(s.X, T2, s.N, .0032); P, N = [a.P], [a.N]
        if cloth is not None: k = cloth.P[:, 1] > 1.0; P.append(cloth.P[k]); N.append(cloth.N[k])
        s.col = object.__new__(hr.Surf); s.col.P, s.col.N = np.concatenate(P), np.concatenate(N); s.col.kd = cKDTree(s.col.P); s.parts = []; s.extra = []

    def roots(s, rad, sel=None, dens=1.):
        w = s.m * dens
        if sel is not None: w = w * sel(s.sf.P)
        k = np.where(w > .12)[0]; i = k[hr.poisson(s.sf.P[k], np.clip(w[k] * 1.4, 0, 1), rad, s.rng)]; return s.sf.P[i], s.sf.N[i]

    def add(s, C, Nn, width, tiles, tag=0., taper=(.85, .6), nmix=.55, tilt=.22, ao0=.45, across=2, curve=.0, vr=(0, 1)):
        K = len(C); 
        if K == 0: return
        bx = np.array([s.at.box[t] for t in tiles])[s.rng.integers(len(tiles), size=K)]; m = hr.cards(C, Nn, width, bx, taper, across, curve, s.rng.normal(0, tilt, K), flip=s.rng.random(K) < .5, vr=vr); rad = norm(m['P'] - s.C * [1, 1, 1]); m['N'] = norm(m['N'] * (1 - nmix) + rad * nmix); m['ao'] = np.interp(m['t'], [0, .35, 1], [ao0, .85, 1.]); m['fix'] = np.zeros(len(m['P'])); s.parts.append(m)

    def comb(s, rad, L, field, off=.006, width=.016, tiles=('d1', 'd2'), nseg=4, grav=.2, sel=None, lift=.25, steer=None, wave=.05, stiff=.6, jitter=.18, dens=1., **kw):
        P, N = s.roots(rad, sel, dens); K = len(P)
        if K == 0: return
        d = field(P, N); d = d - N * (d * N).sum(1, keepdims=True); d = norm(norm(d) + s.rng.normal(0, jitter, (K, 3))); d = norm(d + N * lift); LL = L(P) if callable(L) else np.full(K, L); LL = LL * s.rng.uniform(.82, 1.12, K); of = off * s.rng.uniform(.6, 1.35, K); C, Nn = hr.grow(P - N * .001, d, LL, nseg, s.col, of, grav, steer, wave, s.rng, stiff); s.add(C, Nn, width * s.rng.uniform(.75, 1.2, K), tiles, **kw)

    def strokes(s, field, L=.018, n=5200, col=None, fade=.75, sel=None):
        """Individual hairs drawn on the skin itself, following the combing, so the hairline grows out of the forehead instead of starting at a card."""
        r, rng = s.r, s.rng; A = r['albedo']; m = r['hairy']; tag = sk_.fields()['tag']; w = np.where(tag <= 1, m, 0); yy, xx = np.where(w > .06); k = rng.choice(len(yy), n, p=w[yy, xx] / w[yy, xx].sum()); q = np.stack([xx[k], yy[k]], 1) + rng.random((n, 2)); P, N, U_, V_, R, B, ok = s.pm.at(q); d = field(P, N); d = d - N * (d * N).sum(1, keepdims=True); d = norm(norm(d) + rng.normal(0, .14, (n, 3))); a, b = (d * U_).sum(1), (d * V_).sum(1); l = np.hypot(a, b).clip(1e-3); a, b = a / l, b / l; hc = s.hc; tone, sid, gry, al, vv = [np.zeros(m.shape) for _ in range(5)]; scale = np.where(tag[yy[k], xx[k]] == 1, 1700, 3000); ln = L * scale * rng.uniform(.5, 1.2, n); c0 = srgb2lin(np.array(hc['base'], float) / 255); g0 = srgb2lin(np.array(hc.get('greycol', [196, 192, 186]), float) / 255)
        for i in np.where(ok)[0]:
            t = np.linspace(0, 1, max(int(ln[i] * 1.2), 6)); hr._splat(tone, sid, gry, al, vv, q[i, 0] + a[i] * ln[i] * t, q[i, 1] + b[i] * ln[i] * t, .8 * (1 - .6 * t), t, rng.uniform(.45, 1.1), rng.uniform(), float(rng.uniform() < hc.get('grey', 0)), .55)
        al = al * (tag <= 1); k = (al * fade)[..., None]; C = (c0 * (1 - gry[..., None]) + g0 * gry[..., None]) * np.exp((sid - .5) * .6)[..., None] * (.40 + .70 * tone)[..., None]; A[:] = A * (1 - k) + C * k; r['rough'] += al * .05

    # ---- ways of combing -----------------------------------------------------------------------
    @staticmethod
    def whorl(P, N, q=A3(.012, 1.762, -.045)): return P - q
    def back(s, side=.0): return lambda P, N: np.stack([P[:, 0] * 1.5 + side, .55 * smooth(.02, .10, P[:, 2]) - .7 * smooth(.03, -.08, P[:, 2]), -1 + 0 * P[:, 0]], 1)
    def part(s, x0=.03, back=.35): return lambda P, N: np.stack([np.where(P[:, 0] > x0, 1., -1.) * (1 + 0 * P[:, 0]), -.9 * smooth(.0, .07, np.abs(P[:, 0] - x0)), -back + 0 * P[:, 0]], 1)
    def tied(s, B): B = A3(*B); return (lambda P, N: B - P), B

    def short(s, L=.045, rad=.0135, field=None, off=.008, width=.019, grav=.35, lift=.40, wave=.10, top=None, tiles=('sh', 'sh2', 'tf'), sides=.6, back=.8, nseg=3, sel=None, mess=1.):
        field = field or s.whorl; s.strokes(field, min(L * .5, .02)); q = min(L / .05, 1.); off = off * q
        LL = lambda P: L * (1 + (0 if top is None else top - 1) * smooth(1.70, 1.74, P[:, 1])) * (sides + (1 - sides) * smooth(1.66, 1.72, P[:, 1]))
        if L < .035: tiles = ('sx', 'sx2'); width = min(width, .016); lift *= .45
        s.comb(rad, lambda P: LL(P) * .9, field, off * .5, width, ('sh', 'sh2') if L >= .035 else tiles, 2, grav, sel, lift * .4, wave=wave * .5, jitter=.16 * mess, stiff=.8, ao0=.5); s.comb(rad * 1.05, LL, field, off, width, tiles, nseg if L >= .035 else 2, grav, sel, lift, wave=wave, jitter=.28 * mess, stiff=.8, ao0=.6)
        if L >= .035: s.comb(rad * 1.7, lambda P: LL(P) * 1.12, field, off * 1.7, width * .8, tiles, nseg, grav, sel, lift * 1.2, wave=wave * 1.3, jitter=.42 * mess, stiff=.8, ao0=.7)

    def tieback(s, B, rad=.0145, off=(.0035, .0075), width=.017, wisps=0, puff=0., wl=.09, nseg=4):
        fd, B = s.tied(B); ln = lambda P: np.linalg.norm(P - B, axis=1) * 1.16 + .012
        def st(p, t, d): v = B - p; q, n, _ = s.sf.query(p); v = v - n * (v * n).sum(1, keepdims=True) * .8; return norm(v) * .55
        sel = lambda P: 1. * (np.linalg.norm(P - B, axis=1) > .018)
        for k, o in enumerate(off): s.comb(rad * (1 + .15 * k), ln, fd, o + puff * k, width * (1 - .1 * k), ('d1', 'd2') if k == 0 else ('d1', 'm1', 'm2'), nseg, 0., sel, .06 + .08 * k, st, .015, jitter=.05, tilt=.12, taper=(.75, .40), ao0=.6 + .1 * k)
        # short new growth along the front hairline hides the roots
        hl = lambda P: smooth(.035, .06, P[:, 2]) * smooth(1.67, 1.69, P[:, 1]) ; s.strokes(fd); s.comb(.0105, .055, fd, .0025, .016, ('sh', 'sh2', 'm1'), 3, 0., lambda P: hl(P) * s.edge(), .05, st, .03, jitter=.08, dens=1., nmix=.6, taper=(.9, .5), ao0=.8)
        if wisps:
            fr = lambda P: smooth(.045, .058, np.abs(P[:, 0])) * smooth(.02, .045, P[:, 2]) * smooth(1.655, 1.675, P[:, 1]) * smooth(1.735, 1.72, P[:, 1]) + .5 * smooth(1.60, 1.575, P[:, 1]); s.comb(.022, wl, lambda P, N: np.stack([P[:, 0] * 1.2, -1.2 + 0 * P[:, 0], -.15 + 0 * P[:, 0]], 1), .007, .009, ('w1', 'w2'), 6, .5, fr, .22, None, .10, jitter=.20, dens=min(wisps / 20, 1), nmix=.5, stiff=1.2)
        return B

    def tieback2(s, B, rad=.0140, off=(.0035, .0075), width=.016, nseg=4):
        """Middle parting, both halves drawn to a point behind each ear."""
        B = A3(*B); bs = lambda P: np.stack([np.where(P[:, 0] > 0, 1, -1) * B[0], 0 * P[:, 0] + B[1], 0 * P[:, 0] + B[2]], 1); fd = lambda P, N: norm(bs(P) - P) + np.stack([np.sign(P[:, 0]) * .8 * smooth(.05, .0, np.abs(P[:, 0])), 0 * P[:, 0], 0 * P[:, 0]], 1); ln = lambda P: np.linalg.norm(P - bs(P), axis=1) * 1.18 + .012
        def st(p, t, d): v = bs(p) - p; q, n, _ = s.sf.query(p); v = v - n * (v * n).sum(1, keepdims=True) * .8; return norm(v) * .5
        sel = lambda P: 1. * (np.linalg.norm(P - bs(P), axis=1) > .016); s.strokes(fd)
        for k, o in enumerate(off): s.comb(rad * (1 + .15 * k), ln, fd, o, width * (1 - .1 * k), ('d1', 'd2') if k == 0 else ('d1', 'm1', 'm2'), nseg, 0., sel, .06 + .08 * k, st, .015, jitter=.05, tilt=.12, taper=(.75, .40), ao0=.6 + .1 * k)
        hl = lambda P: smooth(.035, .06, P[:, 2]) * smooth(1.67, 1.69, P[:, 1]); s.comb(.0105, .055, fd, .0025, .016, ('sh', 'sh2', 'm1'), 3, 0., lambda P: hl(P) * s.edge(), .05, st, .03, jitter=.08, nmix=.6, taper=(.9, .5), ao0=.8)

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

    def bun(s, B, r=.030, squash=.8, n=26, up=.35):
        """Coiled knot: a dark core with strand cards wound round it."""
        ax = norm(B - s.C); ax = norm(ax + A3(0, up, 0)); c = B + ax * r * .55; a = norm(np.cross(ax, A3(1, 0, 0))); b = np.cross(ax, a); rng = s.rng; Cs, Ns = [], []
        for i in range(n):
            lay = i / n; t = np.linspace(0, rng.uniform(2.0, 3.2), 7) + rng.uniform(0, 6.28); el = -.35 + 1.75 * lay + .12 * np.sin(t * 1.5) + np.linspace(0, .22, 7); rr = r * (1 + .10 * rng.normal()); D = np.cos(el)[:, None] * (np.cos(t)[:, None] * a + np.sin(t)[:, None] * b) + np.sin(el)[:, None] * ax * squash; Cs.append(c + D * rr); Ns.append(norm(D))
        s.add(np.array(Cs), np.array(Ns), r * .85, ('d1', 'd2', 'm1'), taper=(1, .7), tilt=.1, nmix=.1, ao0=.75, vr=(.05, .75)); g = hr.tube(np.stack([c - ax * r * .7, c - ax * r * .3, c + ax * r * .1, c + ax * r * squash * .75]), np.array([.5, .85, .86, .05]) * r, 8, s.at.box['d1'], a, vr=(.05, .3)); g['ao'] = np.full(len(g['P']), .35); g['fix'] = np.zeros(len(g['P'])); s.parts.append(g); return c

    def braid(s, B, L=.32, r=.015, d0=A3(0, -.5, -.6), off=.012, seg=18, tail=True, tie=True, side=0., drop=1.):
        """One hanging plait, resting on neck and clothes; follows neck and spine."""
        C, N = hr.grow(B[None], norm(A3(*d0))[None], L, seg, s.col, r * .8 + off * .3, 1.1 * drop, (lambda p, t, d: A3(side, 0, 0)[None]) if side else None, 0, None, .8); C, N = C[0], N[0]; rad = r * np.interp(np.linspace(0, 1, seg + 1), [0, .12, .8, 1], [.80, 1.08, .86, .62]) * (1 + .13 * np.cos(np.linspace(0, 1, seg + 1) * L / .34 * 4 * 3 * 2 * PI * .5)); g = hr.tube(C, rad, 7, s.at.box['braid'], N[len(N) // 2] * [1, 0, 1] + [0, 0, 1e-3], vr=(0, min(1, L / .34))); g['ao'] = np.full(len(g['P']), .95); g['fix'] = np.linspace(0, 1, seg + 1).repeat(8); s.parts.append(g)
        if tail: e = C[-2]; K = 7; dd = norm(C[-1] - C[-2]); R = np.repeat(e[None], K, 0); P2, N2 = hr.grow(R, dd + s.rng.normal(0, .22, (K, 3)), .075, 3, s.col, r * .7, .6, None, 0, s.rng); s.add(P2, N2, .016, ('sh', 'sh2'), nmix=.1, ao0=.8); s.parts[-1]['fix'][:] = 1
        s.ties = getattr(s, 'ties', []) + [(C[-1], norm(C[-1] - C[-2]), r)]; return C

    @staticmethod
    def keepout(p, t=0):
        """Keeps long hair off the face: anything in front of the ears is moved aside past the cheekbones."""
        x, y, z = p[:, 0], p[:, 1], p[:, 2]; lim = .066 * smooth(1.752, 1.700, y) + .004 * smooth(1.60, 1.50, y); fr = smooth(.030, .055, z) * smooth(1.42, 1.48, y); sg = np.where(x >= 0, 1., -1.); q = p.copy(); ax = np.abs(x); q[:, 0] = sg * (ax + np.maximum(lim - ax, 0) * fr); q[:, 2] = z - np.maximum(z - .070, 0) * .6 * smooth(1.70, 1.66, y); return q

    def long(s, L=.30, x0=.03, rad=.0128, layers=((.004, 1.), (.010, .97)), width=.020, back=.30, tuck=1., front=1., grav=.55, wave=.0, sel=None, curl=0., lift=.06, clump=.65, nseg=7, wl=.075, volume=1.):
        """Loose hair from a parting: combed as a whole, gathered into locks, then waved together so neighbours agree."""
        fd = s.part(x0, back); s.strokes(fd, .024, 6500)
        def st(p, t, d): nearear = smooth(.050, .066, np.abs(p[:, 0])) * smooth(1.71, 1.67, p[:, 1]) * smooth(1.56, 1.60, p[:, 1]) * smooth(-.04, .02, p[:, 2]); return np.stack([0 * nearear, 0 * nearear, -.45 * tuck * nearear], 1)
        ln = lambda P: L * (1 + .18 * (P[:, 1] - 1.66) / .10) * (1 - (1 - front) * smooth(.03, .08, P[:, 2])) + .02; phs = s.rng.uniform(0, 6.28, 3)
        for k, (o, q_) in enumerate(layers):
            P, N = s.roots(rad * (1 + .12 * k), sel); K = len(P); d = fd(P, N); d = d - N * (d * N).sum(1, keepdims=True); d = norm(norm(d) + s.rng.normal(0, .05, (K, 3))); d = norm(d + N * (lift + .05 * k)); LL = ln(P) * q_ * s.rng.uniform(.88, 1.08, K); C, Nn = hr.grow(P - N * .001, d, LL, nseg, s.col, o * volume * s.rng.uniform(.7, 1.3, K), grav, st, 0, s.rng, .8, fix=s.keepout); t = np.linspace(0, 1, nseg + 1)
            g = hr.poisson(P, np.ones(K), .022, s.rng); gi = g[cKDTree(P[g]).query(P)[1]]; k_ = clump * smooth(.10, .85, t)[None, :, None]; tgt = C[gi] + (P - P[gi])[:, None] * (1 - .72 * t)[None, :, None]; C = C * (1 - k_) + tgt * k_
            if wave or curl:
                T_ = norm(np.gradient(C, axis=1)); B = norm(np.cross(T_, Nn)); ph = 9 * noise(P[gi] * 1., 9., 3, 2) + phs[0]; s_ = t[None] * LL[:, None] / wl; am = smooth(.12, .5, t)[None]; C = C + B * (np.sin(2 * PI * s_ + ph[:, None]) * am * .045 * wave)[..., None] + Nn * (np.cos(2 * PI * s_ + ph[:, None]) * am * .030 * (wave + curl))[..., None]
            q, n, _ = s.col.push(C.reshape(-1, 3), np.tile(np.maximum(o * .8, .003), (K * (nseg + 1), 1)).ravel() * np.tile(smooth(0, .15, t), K)); C = q.reshape(C.shape); s.add(C, Nn, width * s.rng.uniform(.8, 1.2, K) * (1 - .12 * k), ('d1', 'd2') if k < 1 else ('d1', 'd2', 'm1', 'm2'), taper=(.85, .5), nmix=.5, tilt=.14, ao0=.55 + .12 * k)

    # ---- facial hair (rides on the face morphs) ---------------------------------------------------
    def beard(s, L=.03, chin=1.6, mous=1., rad=.0075, width=.014, tiles=('bd', 'bd2'), grav=.35, lift=.45, sel=None, dens=1., cheek=1., curl=.06, layers=2, fork=0., vol=1.):
        bm = s.r['beard']; xi = np.clip(s.px.astype(int), 0, 1023); m = bm[xi[:, 1], xi[:, 0]] * (s.tag == 0); px = s.px; dx = np.abs(px[:, 0] - 514); mo = smooth(545, 530, px[:, 1]) * smooth(104, 90, dx) * smooth(480, 490, px[:, 1]); ck = smooth(560, 520, px[:, 1]) * smooth(90, 120, dx); w = m * dens * (1 - ck * (1 - cheek)) * (1 - mo * (1 - min(mous, 1)))
        if sel is not None: w = w * sel(px)
        for l in range(layers):
            k = np.where(w > .25)[0]; i = k[hr.poisson(s.sf.P[k], np.clip(w[k] * 1.3, 0, 1), rad * (1 + .35 * l) * np.where(mo[k] > .5, .62, 1.), s.rng)]; P, N, q = s.sf.P[i], s.sf.N[i], px[i]; K = len(i); d_ = np.abs(q[:, 0] - 514); m_ = mo[i] > .5; y = q[:, 1]; ch = smooth(560, 640, y) * smooth(150, 60, d_); LL = L * (.45 + .55 * smooth(400, 560, y)) * (1 + (chin - 1) * ch); LL = np.where(m_, np.minimum(L * .8, .022) * max(mous, .3) * (1 + .5 * smooth(20, 80, d_)), LL) * s.rng.uniform(.7, 1.15, K) * (1 - .12 * l)
            sx = np.sign(q[:, 0] - 514) ; down = np.stack([-.25 * np.sign(P[:, 0]) * smooth(.03, .07, np.abs(P[:, 0])) + fork * sx * ch, -1 + 0 * y, .10 + .25 * ch], 1); mdir = np.stack([np.sign(P[:, 0]) * (.35 + 1.0 * smooth(4, 60, d_)), -.75 + 0 * y, .1 + 0 * y], 1); d = np.where(m_[:, None], mdir, down); d = d - N * (d * N).sum(1, keepdims=True) * .9; d = norm(norm(d) + N * (lift * vol) + s.rng.normal(0, .16, (K, 3))); C, Nn = hr.grow(P - N * .001, d, LL, 3 if L < .06 else 5, s.sf, .003 + .004 * l * vol, grav, None, curl, s.rng, .85); n0 = len(s.parts); s.add(C, Nn, width * s.rng.uniform(.7, 1.2, K) * np.where(m_, .75, 1), tiles, taper=(.9, .7), nmix=.25, tilt=.25, ao0=.5 + .15 * l); p = s.parts.pop(); t = s.sf.T[s.sf.t[i]]; vid = s.f.d['vid'][t]; b = s.sf.b[i]; p['ref'] = (vid[p['k']], b[p['k']]); s.extra.append(p)

    def fringe_line(s): pass

    def finish(s, y0=1.560, cover=None):
        """Merge head hair, weights and baked occlusion."""
        if not s.parts: return None
        m = hr.merge([{k: v for k, v in p.items() if k in ('P', 'N', 'UV', 'T', 't', 'k', 'ao')} for p in s.parts]); P = m['P']; W = np.zeros((len(P), NJ)); a = smooth(y0 - .05, y0 + .04, P[:, 1]); b = smooth(1.40, 1.52, P[:, 1]); W[:, IDX['Head']] = a; W[:, IDX['neck_01']] = (1 - a) * b; W[:, IDX['spine_03']] = (1 - a) * (1 - b); m['W'] = W; o_ = 0
        for p in s.parts:
            if 'W' in p: m['W'][o_:o_ + len(p['P'])] = p['W']
            o_ += len(p['P'])
        if cover is not None: m = s.cull(m, *cover); P = m['P']
        o = ao(P, m['N'], np.concatenate([s.X, P]), np.concatenate([s.f.d['T'], m['T'] + len(s.X)]), 28, .045, .0025); m['ao'] = np.clip(m['ao'] * (.35 + .75 * o), .12, 1); return m
