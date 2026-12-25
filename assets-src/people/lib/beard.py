"""Beards that read as hair: short hairs that thin out up the cheek, a dark underlayer, then many narrow tapering locks
that lean together in clumps, a moustache combed over the lip, and loose single hairs along the outline.
Everything is rooted in the skin and moves with the face."""
from locks import *

EY = lambda P: P[..., 1]


def region(s, seed=5, cheek=0.):
    """growth over the face samples: W 0..1 body of the beard, F soft fringe above it, M moustache, all from positions in the face atlas"""
    px, P = s.px, s.sf.P; x, y = px[:, 0] - 514, px[:, 1]; dx = np.abs(x); face = s.tag == 0; xi = np.clip(px.astype(int), 0, 1023); lip = s.r['lip'][xi[:, 1], xi[:, 0]]; nz = noise(P * [1, 1, 1], 95., seed, 3)
    line = 556 - .50 * np.clip(dx - 95, 0, 400) + 9 * np.sin(dx / 38.) + 20 * nz - cheek * 30; up = y - line; rear = smooth(424, 380, dx + 14 * nz); neck = smooth(735, 700, y + 10 * nz) + (dx < 100) * smooth(790, 750, y) * (y > 690); neck = np.clip(neck, 0, 1); bare = 1 - .8 * np.exp(-((dx - 38) / 17) ** 2 - ((y - 608) / 13) ** 2); inner = np.where(dx < 88, smooth(604, 612, y), 1.)
    W = face * smooth(-4, 46, up) * rear * neck * (1 - lip) * bare * inner; F = face * smooth(-46, -6, up) * smooth(52, 10, up) * rear * (1 - lip) * (dx > 80)
    top = np.interp(dx, [0, 12, 40, 70, 92, 112], [464, 463, 462, 474, 508, 542]); bot = np.interp(dx, [0, 60, 92, 112], [518, 526, 560, 590]); M = face * smooth(-3, 7, y - top) * smooth(8, -2, y - bot) * smooth(112, 98, dx) * (1 - .9 * smooth(.3, .7, lip)) * (1 - .35 * np.exp(-(dx / 5.) ** 2))
    return W, F, M, up


def spread(s, w, n):
    """about n well spaced roots with density w"""
    k = np.where(w > .04)[0]
    if not len(k): return k
    r = np.sqrt(len(k) * w[k].mean() * .0028 ** 2 / n) * .82
    for _ in range(4): i = k[hr.poisson(s.sf.P[k], w[k], r, s.rng)]; r *= np.clip(np.sqrt(len(i) / n), .7, 1.4)
    return i[:int(n * 1.06)]


def tie(s, part, i):
    t = s.sf.T[s.sf.t[i]]; vid = s.f.d['vid'][t]; b = s.sf.b[i]; part['ref'] = (vid[part['k']], b[part['k']]); part['fix'] = np.zeros(len(part['P'])); s.extra.append(part)


def round_n(P, z0=.022, up=.34):
    """the beard is lit as one soft rounded mass"""
    return norm(np.stack([P[..., 0] * 1.05, 0 * P[..., 0] + up * .06, np.maximum(P[..., 2] - z0, .012)], -1))


def grizzle(px, P, rng, amt):
    """which of the six shades: brown on the cheeks, going grey down the chin and along the edge of the jaw"""
    dx, y = np.abs(px[:, 0] - 514), px[:, 1]; g = .12 + .66 * smooth(74, 26, dx) * smooth(596, 640, y) + .42 * smooth(255, 350, dx) + .16 * smooth(640, 700, y); return np.clip(np.floor(6 * np.clip(g * amt + .16 * noise(P, 60., 9, 2) + rng.normal(0, .055, len(px)), 0, .999)), 0, 5).astype(int)


def mane(s, L=.055, chin=1.25, mous=1., n=(64, 215, 185, 160), needles=400, wave=1., grey=1., back=.0, width=1., narrow=.72, clump=.84, cheek=0., lay=1., ao=1.):
    """L: length on the jaw in metres; chin: how much longer at the chin; n: cards in underlayer, body, surface, moustache; narrow: how far the ends draw in"""
    rng = s.rng; W, F, M, up = region(s, 5, cheek); px, P, N = s.px, s.sf.P, s.sf.N; box = np.array([s.at.box[f'k{i}'] for i in range(6)]); hs = s.at.box['hs']
    # drawn on the skin: a dark bed under the thick of it, then hairs that get fewer and shorter towards the cheekbone
    yy, xx = np.mgrid[0:1024, 0:1024]; q = np.stack([xx, yy], -1).reshape(-1, 2); kd = cKDTree(px); d, i = kd.query(q, distance_upper_bound=14.); ok = np.isfinite(d); i = np.where(ok, i, 0); g = lambda v: ndi.gaussian_filter((v[i] * ok).reshape(1024, 1024), 3.); Wa, Fa, Ma = g(W), g(F), g(M); A = s.r['albedo']; c0 = srgb2lin(np.array(s.hb['base'], float) / 255); tg = sk_.fields()['tag'] == 0
    bed = (np.clip(.80 * smooth(.25, .95, Wa) + .55 * smooth(.3, .9, Ma), 0, .85) * tg)[..., None]; A[:] = A * (1 - bed) + c0 * .40 * bed
    s.beard_strokes(None, .0075, 1., 9000, m=np.clip(.75 * Fa ** 1.3 + .5 * Wa + .8 * Ma, 0, 1)); s.beard_strokes(None, .0045, 1., 3500, m=np.clip(ndi.gaussian_filter(Fa, 16) * .9 - .3 * Wa, 0, 1))
    grow_ = lambda i, d, LL, S, off, gr, wv=0.: hr.grow(P[i] + N[i] * .0004, d, LL, S, s.col, off, gr, None, wv, rng, .85)
    centre = hr.poisson(P, np.clip(W * 1.3, 0, 1) * (W > .2), .0125, rng); ckd = cKDTree(P[centre]); cl = rng.uniform(.80, 1.20, len(centre)); cph = rng.uniform(0, 6.28, (len(centre), 2)); cx = rng.normal(0, .16, len(centre))
    def body(n_, wd, len_, off, S, a0, a1, tiles, taper, cl_, lift, near=1., dark=False):
        w = np.clip(W * near, 0, 1); i = spread(s, w, n_); K = len(i); p, nn, q = P[i], N[i], px[i]; dx, y = np.abs(q[:, 0] - 514), q[:, 1]; c = ckd.query(p)[1]; sd = np.sign(p[:, 0]); ch = smooth(575, 650, y) * smooth(165, 55, dx); full = smooth(0, 120, up[i]); LL = (.013 + (L - .013) * full * (1 - .25 * smooth(300, 390, dx))) * (1 + (chin - 1) * ch) * cl[c] * rng.uniform(.80, 1.12, K) * len_
        d = np.stack([-.10 * sd * smooth(.02, .06, np.abs(p[:, 0])) + .30 * cx[c], -1 + 0 * y, .16 + .30 * ch - back * smooth(200, 380, dx)], 1); d = d - nn * (d * nn).sum(1, keepdims=True) * .92; d = norm(norm(d) + nn * lift + rng.normal(0, .07, (K, 3))); C, _ = grow_(i, d, LL, S, off * rng.uniform(.7, 1.3, K) * (.35 + .65 * full), .62); t = np.linspace(0, 1, S + 1)
        # gather: every lock leans towards the middle of its clump, and the whole beard draws in towards its point
        tgt = np.zeros_like(C); cnt = np.zeros(len(centre)); acc = np.zeros((len(centre), S + 1, 3)); np.add.at(acc, c, C - C[:, :1]); np.add.at(cnt, c, 1); mean = acc / np.maximum(cnt, 1)[:, None, None]; tgt = P[centre][c][:, None] + mean[c] + (p - P[centre][c])[:, None] * (1 - .80 * t)[None, :, None]; k = (cl_ * smooth(.12, .95, t) * rng.uniform(.6, 1.1, K)[:, None])[..., None]; C = C * (1 - np.clip(k, 0, 1)) + tgt * np.clip(k, 0, 1)
        dn = smooth(0, .075, p[:, 1:2] - C[..., 1]); C[..., 0] *= 1 - (1 - narrow) * dn; bx = norm(np.stack([C[:, 0, 2] - .02, 0 * y, -C[:, 0, 0]], 1)); s_ = t[None] * (LL / .034)[:, None]; C = C + bx[:, None] * (np.sin(s_ * 6.28 + cph[c, :1] + .5 * rng.normal(0, 1, (K, 1))) * .0028 * wave * smooth(.1, .5, t))[..., None]
        for _ in range(2): C[:, 1:-1] = .5 * C[:, 1:-1] + .25 * (C[:, 2:] + C[:, :-2])
        R_ = round_n(C); Nc = norm(R_ + .10 * rng.normal(0, 1, (K, 1, 3))); gk = grizzle(q, p, rng, grey); b_ = np.repeat(np.array(s.at.box['kc'])[None], K, 0) if dark else box[gk]; w_ = wd * width * rng.uniform(.75, 1.25, K) * (.36 + .64 * full); m = hr.cards(C, Nc, w_, b_, taper, 2, 0., rng.normal(0, .16, K), flip=rng.random(K) < .5, vr=(0, 1)); m['N'] = norm(.12 * m['N'] + .88 * np.repeat(R_.reshape(-1, 3), 2, 0)); m['ao'] = np.interp(m['t'], [0, .45, 1], [a0, (a0 + a1) / 2, a1]) * ao; tie(s, m, i); return C, i, gk
    body(n[0], .0150, .66, .0022 * lay, 3, .24, .42, None, (.9, .55), .3, .10, dark=True)
    body(n[1], .0074, .97, .0052 * lay, 4, .36, .74, None, (.55, .16), clump, .20)
    C, i, gk = body(n[2], .0050, 1.06, .0086 * lay, 4, .50, .92, None, (.50, .12), clump * .95, .30)
    # single hairs: along the cheek line, and loose ones leaving the surface
    e = spread(s, np.clip(F * .9 + .25 * W * (up < 40), 0, 1), int(needles * .85)); q = px[e]; sd = np.sign(P[e, 0]); d = np.stack([.12 * sd, -1 + 0 * sd, .10 + 0 * sd], 1); d = d - N[e] * (d * N[e]).sum(1, keepdims=True); d = norm(norm(d) + N[e] * rng.uniform(.05, .38, len(e))[:, None] + rng.normal(0, .17, (len(e), 3))); f_ = smooth(-46, 20, up[e]); m = hr.needles(P[e] + N[e] * .0004, d, (.0045 + .0085 * f_) * rng.uniform(.7, 1.3, len(e)), (.0009 + .0005 * f_), norm(N[e] + .3 * round_n(P[e])), hs, rng); m['ao'] = np.full(len(m['P']), .5) * ao; tie(s, m, e)
    K = int(needles * .15); a = rng.integers(len(C), size=K); t = rng.integers(2, C.shape[1] - 1, K); p = C[a, t]; d = norm(norm(C[a, t + 1] - C[a, t]) + round_n(p) * rng.uniform(.05, .35, K)[:, None] + rng.normal(0, .20, (K, 3))); m = hr.needles(p, d, rng.uniform(.010, .020, K), .0013, round_n(p), hs, rng); m['ao'] = np.full(len(m['P']), .5) * ao; tie(s, m, i[a])
    # moustache: from under the nose outwards and over the lip
    if mous:
        for lay_, (n_, wd, o, a0) in enumerate(((n[3] // 2, .0044, .0014, .36), (n[3] - n[3] // 2, .0032, .0028, .52))):
            j = spread(s, M, n_); K = len(j); q = px[j]; x, y = q[:, 0] - 514, q[:, 1]; dx = np.abs(x); sd = np.where(x > 0, 1., -1.); f_ = smooth(6, 90, dx); d = np.stack([sd * (.25 + 1.0 * f_), -1. + .35 * f_, .22 + 0 * x], 1); d = d - N[j] * (d * N[j]).sum(1, keepdims=True) * .9; d = norm(norm(d) + N[j] * .24 + rng.normal(0, .10, (K, 3))); LL = (.0185 + .014 * f_) * mous * rng.uniform(.82, 1.15, K); C, _ = grow_(j, d, LL, 3, o * rng.uniform(.8, 1.4, K), .34)
            for _ in range(2): C[:, 1:-1] = .5 * C[:, 1:-1] + .25 * (C[:, 2:] + C[:, :-2])
            R_ = round_n(C, .05); gk = np.clip(grizzle(q, P[j], rng, grey) - (rng.random(K) < .5), 0, 5); m = hr.cards(C, norm(R_ + .10 * rng.normal(0, 1, (K, 1, 3))), wd * rng.uniform(.8, 1.2, K), box[gk], (.34, .16), 2, 0., rng.normal(0, .2, K), flip=rng.random(K) < .5); m['N'] = norm(.15 * m['N'] + .85 * np.repeat(R_.reshape(-1, 3), 2, 0)); m['ao'] = np.interp(m['t'], [0, 1], [a0, a0 + .22]) * ao; tie(s, m, j)
        j = spread(s, M * smooth(26, 4, np.abs(px[:, 1] - np.interp(np.abs(px[:, 0] - 514), [0, 40, 70, 92, 112], [466, 464, 476, 510, 545]))), int(needles * .35)); x = px[j, 0] - 514; sd = np.where(x > 0, 1., -1.); f_ = smooth(6, 90, np.abs(x)); d = np.stack([sd * (.2 + .9 * f_), -1 + 0 * x, .2 + 0 * x], 1); d = d - N[j] * (d * N[j]).sum(1, keepdims=True); d = norm(norm(d) + N[j] * .22 + rng.normal(0, .16, (len(j), 3))); m = hr.needles(P[j] + N[j] * .0003, d, rng.uniform(.006, .012, len(j)), .0011, norm(N[j] + .3 * round_n(P[j], .05)), hs, rng); m['ao'] = np.full(len(m['P']), .5) * ao; tie(s, m, j)


def whiskers(s, sel, n=420, L=.0080, w=.0012, up=.12):
    """A close-cut moustache and chin beard from single hairs, over the ones drawn on the skin. sel(px) -> density"""
    rng = s.rng; d_ = np.clip(sel(s.px), 0, 1) * (s.tag == 0); j = spread(s, d_, n); q, p, nn = s.px[j], s.sf.P[j], s.sf.N[j]; x, y = q[:, 0] - 514, q[:, 1]; mo = y < 560; sd = np.where(x > 0, 1., -1.); f_ = smooth(4, 70, np.abs(x)); d = np.stack([np.where(mo, sd * (.35 + 1.1 * f_), -.12 * x / 40.), -1 + np.where(mo, .30 * f_, 0), .15 + 0 * x], 1); d = d - nn * (d * nn).sum(1, keepdims=True); K = len(j); d = norm(norm(d) + nn * (up * rng.uniform(.2, 1.4, K))[:, None] + rng.normal(0, .13, (K, 3))); LL = L * rng.uniform(.6, 1.25, K) * np.where(mo, 1., 1.15); m = hr.needles(p + nn * .0005, d, LL, w * rng.uniform(.8, 1.2, K), norm(nn + .2 * round_n(p)), s.at.box['hs'], rng, bend=np.array([0, -1., 0]) * (LL * .06)[:, None]); m['ao'] = np.full(len(m['P']), .85); tie(s, m, j)
