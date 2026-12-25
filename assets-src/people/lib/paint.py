"""Atlas packing, hi->lo baking and fabric painting for a dressed person. Output: one mesh + one 1024 texture set."""
from garments import *
_ph = {}
def ph(name, m):
    k = (name, m)
    if k not in _ph:
        im = np.asarray(Image.open(f'{PH}/{name}_{m}_1k.jpg').convert('RGB'), float) / 255
        if m == 'diff': L = srgb2lin(im) @ [.2126, .7152, .0722]; im = L / L.mean()
        elif m == 'rough': im = im[..., 0]
        else: im = im * 2 - 1
        _ph[k] = im
    return _ph[k]
def tile_s(im, u, v, size):
    """bilinear wrap sample with box prefilter chosen by the caller"""
    H_, W_ = im.shape[:2]; x, y = (u / size * W_) % W_, (v / size * H_) % H_; x0, y0 = np.floor(x).astype(int) % W_, np.floor(y).astype(int) % H_; fx, fy = x - np.floor(x), y - np.floor(y); x1, y1 = (x0 + 1) % W_, (y0 + 1) % H_
    if im.ndim == 3: fx, fy = fx[..., None], fy[..., None]
    return im[y0, x0] * (1 - fx) * (1 - fy) + im[y0, x1] * fx * (1 - fy) + im[y1, x0] * (1 - fx) * fy + im[y1, x1] * fx * fy
_mip = {}
def ph_s(name, m, u, v, size, mpp):
    """Sample a scan at `mpp` metres per texel (pre-blurred so weave does not alias)."""
    im = ph(name, m); s = max(mpp / (size / im.shape[1]) * .5 - .3, 0); k = (name, m, round(s, 1))
    if k not in _mip: _mip[k] = ndi.gaussian_filter(im, (s, s) + (0,) * (im.ndim - 2), mode='wrap') if s > .2 else im
    return tile_s(_mip[k], u, v, size)
FAB = dict(wool=('poly_wool_herringbone', .27, .94, 'wool'), felt=('caban', .27, .96, 'wool'), linen=('rough_linen', .27, .86, 'linen'), hessian=('hessian_230', .27, .85, 'linen'), leather=('fabric_leather_02', .50, .50, 'leather'), hide=('brown_leather', .40, .56, 'leather'), suede=('scuba_suede', .28, .80, 'leather'), quilt=('rough_linen', .27, .80, 'linen'), mail=(None, .3, .42, 'mail'), plate=('rusty_metal_02', .5, .40, 'metal'), fleece=('curly_teddy_natural', .33, .92, 'fur'), metal=('rusty_metal_02', .5, .35, 'metal'), wood=(None, .3, .6, 'none'), skin=(None, 1, .55, 'skin'))
DETAIL = dict(none=0, wool=1, linen=2, leather=3, mail=4, metal=5, fur=6, skin=7)


def motif(kind, s, t):
    """Trim bands. s: metres along the edge, t: 0..1 across the band. Returns coverage 0..1. Original little designs."""
    if kind == 'rings':  # Tolven: open rings, like the Hollow's rind
        p = .030; x = ((s / p) % 1 - .5) * p; y = (t - .5) * .024; r = np.hypot(x, y); gap = (np.arctan2(y, x) > 1.1) & (np.arctan2(y, x) < 2.0); return smooth(.0022, .0012, np.abs(r - .0075)) * ~gap + smooth(.06, .03, np.abs(t - .06)) + smooth(.06, .03, np.abs(t - .94))
    if kind == 'waves':  # Lowlantern: ripples and lantern dots
        y = t + .16 * np.sin(s / .034 * 2 * np.pi); d = np.hypot(((s / .034 + .25) % 1 - .5) * .034, (t - .5) * .024); return np.clip(smooth(.07, .035, np.abs(y - .28)) + smooth(.07, .035, np.abs(y - .74)) + 0 * d, 0, 1)
    if kind == 'stones':  # Skerrow: stacked cairn marks
        x = (s / .024) % 1 - .5; return np.clip(smooth(.30, .24, np.hypot(x * 1.0, (t - .78) * 1.6)) + smooth(.22, .16, np.hypot(x, (t - .47) * 1.6)) + smooth(.15, .09, np.hypot(x, (t - .24) * 1.6)), 0, 1)
    if kind == 'teeth': x = np.abs((s / .018) % 1 - .5) * 2; return smooth(-.04, .04, x - t)
    if kind == 'bar': return smooth(.0, .05, t - .18) * smooth(.0, .05, .82 - t)
    if kind == 'cross': a, b = (s / .02) % 1, t; return np.clip(smooth(.12, .05, np.abs(a - b)) + smooth(.12, .05, np.abs(a - (1 - b))), 0, 1)
    return np.zeros_like(s)


def shade(mt, R):
    """R: region dict (u,v metric, P, ao, cav, hem, hemS, seam, mpp, seed). Returns albedo(lin), micro height (m), rough, metal."""
    fab = mt.get('fab', 'wool'); scan, size, ro0, _ = FAB[fab]; u, v, P, mpp = R['u'], R['v'], R['P'], R['mpp']; sd = R['seed']; col = srgb2lin(np.array(mt.get('col', [120, 110, 100]), float) / 255); A = np.ones(u.shape + (3,)) * col; h = np.zeros(u.shape); ro = np.full(u.shape, float(mt.get('rough', ro0))); me = np.zeros(u.shape); n1 = noise(P, 7., sd, 3); n2 = noise(P, 38., sd + 5, 3); n3 = noise(P, 160., sd + 9, 2); hem, seam = R['hem'], R['seam']
    if 'col2' in mt:  # weave pattern
        c2 = srgb2lin(np.array(mt['col2'], float) / 255); pt = mt.get('pattern', 'mottle'); q = mt.get('pitch', .09); th = mt.get('band', .3)
        if pt == 'stripe': k = smooth(th + .03, th - .03, np.abs((u / q) % 1 - .5) * 2)
        elif pt == 'hstripe': k = smooth(th + .03, th - .03, np.abs((v / q) % 1 - .5) * 2)
        elif pt == 'check': a, b = smooth(th + .03, th - .03, np.abs((u / q) % 1 - .5) * 2), smooth(th + .03, th - .03, np.abs((v / q) % 1 - .5) * 2); k = .5 * a + .5 * b
        elif pt == 'mottle': k = smooth(-.3, .5, n1 + .4 * n2)
        elif pt == 'dip': k = smooth(mt.get('dip', [.5, .8])[1], mt.get('dip', [.5, .8])[0], P[..., 1] + .03 * n1)
        else: k = 0 * u
        A = A * (1 - k[..., None]) + c2 * k[..., None]
    if scan and fab not in ('plate', 'metal'):
        L = ph_s(scan, 'diff', u, v, size, mpp); A = A * (.35 + .65 * np.clip(L, .3, 1.9) ** (1.3 if fab in ('leather', 'hide') else 1.1))[..., None]; ro += (ph_s(scan, 'rough', u, v, size, mpp) - ph(scan, 'rough').mean()) * .5; nm = ph_s(scan, 'nor_gl', u, v, size, mpp); R['nm'] = nm * np.array([1, 1, 1]) * np.array([mt.get('weave', 1.), mt.get('weave', 1.), 1])
    fade = mt.get('fade', .25); A = A * (1 + fade * (.32 * n1 + .30 * n2))[..., None] * (.70 + .30 * np.clip(R['ao'], 0, 1) ** 1.5)[..., None]; A = A * (1 + .10 * n3)[..., None]
    if fab in ('wool', 'felt', 'linen', 'hessian', 'quilt'):
        cc = np.exp(.10 * n2)[..., None]; A = A * cc; sun = smooth(.5, 1., R['up']) * fade * .5; g = (A @ [.2126, .7152, .0722])[..., None]; A = A * (1 - sun[..., None] * .4) + g * sun[..., None] * .55  # sun bleach on shoulders
    if fab == 'quilt':
        p = mt.get('quilt', .05); x = (u / p) % 1 - .5; puff = np.sqrt(np.clip(1 - (2 * x) ** 2, 0, 1)); h += (puff - .8) * p * .16; st = smooth(.5 - .035, .5, np.abs(x)); dash = ((v / .009) % 1) < .62; A = A * (1 - .40 * st)[..., None]; h += st * dash * .0008; ro += .05 * st
        if mt.get('diamond'): x2 = ((u * .7 + v) / p / 1.3) % 1 - .5; h += (np.sqrt(np.clip(1 - (2 * x2) ** 2, 0, 1)) - .8) * p * .10
    if fab in ('leather', 'hide', 'suede'):
        cr = np.abs(noise(P + .006 * n2[..., None], 46., sd + 21, 2)); cr = smooth(.10, .0, cr) * smooth(-.2, .4, n1); h -= cr * .0005; A = A * (1 - .38 * cr)[..., None]; ro += .10 * n2 + .10 * cr; w = smooth(.35, .9, R['edge'] + .3 * n2) * mt.get('wear', .5); A = A * (1 + .9 * w)[..., None] + w[..., None] * .015; ro -= .06 * w
    if fab == 'mail':
        px, py = mt.get('ring', (.0088, .0070)); r = np.floor(v / py); x = ((u / px + .5 * (r % 2)) % 1 - .5) * 2; y = ((v / py) % 1 - .5) * 2; d = np.hypot(x * .98, (y) * .80); ring = smooth(.34, .12, np.abs(d - .72)); lean = .5 + .5 * np.sin(np.arctan2(y, x) + 1.2 * (r % 2 * 2 - 1)); H_ = ring * (.55 + .45 * lean); aa = smooth(.0045, .0018, mpp); h += H_ * .0011 * aa + .0004 * n2; steel = np.array([.36, .355, .35]); rust = np.array([.20, .085, .04]); rk = smooth(.25, .75, n1 * .8 + n2 * .6 + mt.get('rust', .2)); C = steel * (1 - rk[..., None]) + rust * rk[..., None]; fill_ = (.46 + .54 * ring * (.75 + .25 * lean)) if mpp < .004 else .72; A = C * fill_[..., None]; me = (1 - rk * .85) * (.35 + .65 * ring); ro = .40 + .30 * rk + .06 * n3; ro = np.clip(ro + .25 * (1 - ring), 0, 1)
    if fab in ('plate', 'metal'):
        rk = smooth(.35, .85, noise(P, 14., sd + 31, 4) * .9 + n2 * .35 + mt.get('rust', .3) - .25 * R['edge']); L = ph_s('rust_coarse_01', 'diff', u, v, .5, mpp); st = col; rc = srgb2lin(np.array(mt.get('rustcol', [104, 62, 40]), float) / 255) * np.clip(L, .4, 2)[..., None]; dent = noise(P, 26., sd + 33, 2); h += dent * .0011 * mt.get('dent', 1) + rk * noise(P, 220., sd + 35, 2) * .0004; scr = smooth(.03, .0, np.abs(noise(P * [3, .25, 3], 120., sd + 37))) * (1 - rk); A = st * (1 + .12 * n2 + .25 * scr)[..., None] * (1 - rk[..., None]) + rc * rk[..., None]; me = 1 - rk * .9; ro = mt.get('rough', .36) + .12 * n2 * (1 - rk) + .42 * rk - .06 * scr
    if mt.get('lam'): z_ = ((P[..., 2] + .55 * P[..., 1]) / mt['lam']) % 1; h += z_ * .0030; A = A * (1 - .55 * smooth(.10, .0, z_))[..., None]  # sabaton lames
    if fab == 'fleece': f = ph_s(scan, 'diff', u, v, size, mpp); A = A * np.clip(f, .4, 1.4)[..., None]; h += noise(P, 70., sd + 41, 3) * .004
    if mt.get('ribs'):  # wraps / winingas: overlapping spiral bands
        q = mt['ribs']; s_ = (v + .18 * u) / q; x = s_ % 1; h += (x - .5) * .0042 + .0005 * n2; A = A * (1 - .55 * smooth(.10, .0, x))[..., None] * (1 + .10 * np.sin(np.floor(s_) * 2.7))[..., None]
    if mt.get('sole'):
        so = smooth(.026, .020, P[..., 1]); A = A * (1 - .62 * so)[..., None]; h += so * .0016 - smooth(.004, .001, np.abs(P[..., 1] - .024)) * .0012; ro = ro + .2 * so; to = smooth(.0024, .0008, np.abs(P[..., 2] - .10 - .3 * (P[..., 1] - .06))) * smooth(.09, .08, P[..., 1]) * (1 - so); h -= to * .0010; A = A * (1 - .4 * to)[..., None]
    # seams and hems
    if mt.get('stitch', True) and fab not in ('mail', 'plate', 'metal', 'fleece'):
        sc = smooth(.0024, .0006, seam) * mt.get('seam', .7); h -= sc * .0010; A = A * (1 - .40 * sc)[..., None]; h += smooth(.010, .004, seam) * (1 - sc) * .0006
        ln = smooth(.0016, .0006, np.abs(hem - .011)); ds = ((R['hemS'] / .0075) % 1) < .58; tc = srgb2lin(np.array(mt.get('thread', [150, 130, 100]), float) / 255); k = (ln * ds * .65 * smooth(.004, .002, mpp))[..., None]; A = A * (1 - k) + tc * k; h += smooth(.013, .009, hem) * .0011 - ln * .0006
        fr = smooth(.006, .0, hem + .002 * n3); A = A * (1 + .22 * fr)[..., None] if fab not in ('leather', 'hide') else A * (1 + .5 * fr)[..., None]
    tr = mt.get('trim')
    if tr:
        w = tr.get('w', .03); o = tr.get('o', .016); t = (hem - o) / w; inb = smooth(-.02, .02, t) * smooth(-.02, .02, 1 - t) * (R['trimok'] if 'trimok' in R else 1); b = srgb2lin(np.array(tr.get('bg', mt.get('col')), float) / 255); fgc = srgb2lin(np.array(tr['col'], float) / 255); m = motif(tr['kind'], R['hemS'], np.clip(t, 0, 1)); C = b * (1 - m[..., None]) + fgc * m[..., None]; C = C * (.86 + .14 * np.sin(u / .0016) * np.sin(v / .0016))[..., None] * (1 + .12 * n2)[..., None]; A = A * (1 - inb[..., None]) + C * inb[..., None]; h += inb * (.0004 + .0005 * m)
    # life
    d = mt.get('dirt', .35); mud = smooth(.42, .02, P[..., 1] + .10 * n1 + .05 * n2) * d * 1.25; dust = smooth(.1, .8, n1 * .6 + n2 * .5 + .15) * d * .5; mc = np.array([.085, .066, .046]); mu = np.clip(mud + dust * .5, 0, .85)[..., None]; A = A * (1 - mu) + mc * (1 + .3 * n2[..., None]) * mu; ro += .10 * mu[..., 0]; me *= 1 - np.clip(mud, 0, 1) * .8
    A = A * (1 - .50 * np.clip(R['cav'], 0, 1) * (1 if fab != 'mail' else .5))[..., None]
    if mt.get('ash'): g = (A @ [.3, .6, .1])[..., None]; a = mt['ash']; A = A * (1 - a) + (g * np.array([.96, .98, 1.02]) * .9 + .035) * a
    if mt.get('post'): A, h, ro, me = mt['post'](A, h, ro, me, R)
    return np.clip(A, .002, .95), h, np.clip(ro, .16, .97), np.clip(me, 0, 1)


def skin_shade(mt, R, old):
    """Hands / forearms / feet from the same photographic skins as the head."""
    p = mt['skin']; P = R['P']; sd = R['seed']; A = 0; x, y = old[..., 0] * 2048, (1 - old[..., 1]) * 2048
    for n, w in zip(p['skins'], p.get('mix', [1 / len(p['skins'])] * len(p['skins']))): A = A + w / sum(p.get('mix', [1 / len(p['skins'])] * len(p['skins']))) * np.log(np.clip(sample(sk_.load_skin(n), x, y), .002, 1))
    A = np.exp(A); L = A @ [.2126, .7152, .0722]; ref = np.array(p.get('_ref', np.median(A[R['m']], 0))); tgt = p.get('target'); A = A * (srgb2lin(np.array(tgt, float) / 255) / ref if tgt is not None else np.array(p.get('tone', [1, 1, 1]))) * mt.get('gain', .92); g = (A @ [.2126, .7152, .0722])[..., None]; A = g + (A - g) * p.get('sat', 1.)
    ll = np.log(L.clip(1e-3)); s = .0011 / R['mpp']; bp = np.clip(ndi.gaussian_filter(ll, .5) - ndi.gaussian_filter(ll, max(s * 2.5, 1.5)), -.4, .3); age = p.get('age', .4); h = bp * .0012 * (.7 + age); f1, _, fi = worley(P, 420., sd); h += -smooth(.0, .5, f1) * .00005; n2 = noise(P, 60., sd, 3)
    if age > .6: v = smooth(.05, .0, np.abs(noise(P, 42., sd + 3))) * smooth(-.1, .4, n2 + .2); h += v * .0006; A = A * (1 - .25 * v[..., None] * np.array([.8, .4, .2])); fa, _, fi = worley(P, 80., sd + 7); sp_ = smooth(.36, .2, fa / (.4 + .8 * fi)) * (fi > .55); A = A * (1 - .45 * sp_[..., None] * np.array([.5, .8, .9]))
    A = A * (1 - .30 * p.get('ruddy', .4) * smooth(-.2, .6, n2)[..., None] * np.array([.0, .7, .7])); gr = mt.get('grime', p.get('grime', .2)); k = smooth(-.2, .7, n2 + .6 * np.clip(-bp * 5, 0, 1)) * gr; A = A * (1 - k[..., None] * np.array([.42, .5, .58]))
    if mt.get('burn'):  # old bell-metal burns: slick, puckered, two-toned
        b = noise(P, 24., sd + 50, 3); k = smooth(.0, .30, b + mt.get('burn') - .45) * .8; web = smooth(.10, .0, np.abs(noise(P + .003 * n2[..., None], 150., sd + 53, 2))); A = A * (1 - k[..., None]) + (A.mean((0, 1)) * 0 + np.array(np.median(A[R['m']], 0)) * np.array([1.10, .74, .70]) * (1 - .30 * web[..., None]) + .06 * web[..., None]) * k[..., None]; h += k * (web * .0009 - .0003); ro = .50 - .20 * k
    else: ro = .55 + .05 * n2
    if p.get('ash'): a = p['ash']; g = (A @ [.3, .55, .15])[..., None]; g = np.exp(np.log(g.clip(1e-3)) * .55 + np.log(.36) * .45); cr = smooth(.055, .0, np.abs(noise(P, 62., 91 + sd, 2))); A = A * (1 - a) + np.array([.93, .97, 1.]) * g * a * (1 - .5 * cr[..., None]); h -= cr * .0004; tip = 0
    return np.clip(A, .002, .95), h, np.clip(ro, .2, .9), 0 * ro


def FLOOR(pc): return dict(trousers=.52, hose=.52, wraps=.3, boots=.25, cowl=.42, mantle=.25).get(pc.name.split(':')[0], .12)  # legs come out from under a coat when they ride or run, so they must not be baked black


def finish(wd, size=1024, pad=4, seed=1, extra_occ=None, q=(82, 84, 72)):
    """Bake every piece of a Wardrobe. Returns dict(P,N,UV,T,W,ao,uvm,det,wind) and webp textures."""
    S = size; charts = []
    for pc in wd.pieces:
        ch = np.zeros(len(pc.T), int) if pc.chart is None else pc.chart; Nl = vn(pc.P, pc.T) if pc.skinuv is None else pc.skinuv['N']; bd = boundary(pc.T)
        for c in np.unique(ch):
            t = pc.T[ch == c]; u, inv = np.unique(t, return_inverse=True); t2 = inv.reshape(-1, 3); src = pc.P if pc.uf is None else pc.uf; uv = pc.uv[u] if pc.uv is not None else unwrap(src[u], t2, 10, pc.down); uv = uv - uv.min(0); 
            # turn very wide charts upright so they pack
            charts.append(dict(pc=pc, u=u, T=t2, uv=uv, N=Nl[u], size=uv.max(0)))
    sz = np.array([c['size'] for c in charts]); pr = np.array([c['pc'].prio for c in charts]); pos, k = pack(sz, S, S, pad, pr); occP = [wd.X[wd.f.d['vid']]]; occT = [wd.f.d['T']]
    for pc in wd.pieces:
        if not pc.name.startswith('xhelm'): occP.append(pc.P); occT.append(pc.T)  # the helm comes off, so it must not leave its shade on the face
    if extra_occ: occP.append(extra_occ[0]); occT.append(extra_occ[1])
    off = np.cumsum([0] + [len(p) for p in occP]); OP, OT = np.concatenate(occP), np.concatenate([t + o for t, o in zip(occT, off)])
    alb = np.zeros((S, S, 3)); nrm = np.zeros((S, S, 3)); nrm[..., 2] = 1; orm = np.zeros((S, S, 3)); orm[..., 0] = 1; orm[..., 1] = .9; M = np.zeros((S, S), bool); out = {k_: [] for k_ in ('P', 'N', 'UV', 'T', 'W', 'ao', 'uvm', 'det', 'wind', 'tintv', 'helm')}; base_i = 0; pieceT = {}
    for ci, c in enumerate(charts):
        pc = c['pc']; kk = k[ci]; px = c['uv'] * kk + pos[ci]; x0, y0 = pos[ci] - pad; w, h_ = np.ceil(c['size'] * kk).astype(int) + 2 * pad; x1, y1 = min(x0 + w, S), min(y0 + h_, S); w, h_ = x1 - x0, y1 - y0; lp = px - [x0, y0]; P, N, T = pc.P[c['u']], c['N'], c['T']; tg, bt = tangents(P, np.stack([px[:, 0], -px[:, 1]], 1), T, N)  # glTF: +green = up in the image
        A0 = np.concatenate([P, N, tg, bt, c['uv']], 1); o, m, _ = raster(lp[T], A0[T], w, h_, ); Pt, Nt, Tt, Bt, uvm = fill(o[..., :3], m), norm(fill(o[..., 3:6], m)), norm(fill(o[..., 6:9], m)), norm(fill(o[..., 9:12], m)), fill(o[..., 12:14], m)
        if pc.hi is not None:
            Ph, Th, Ph0 = pc.hi; Nh = vn(Ph, Th); lev = int(round(np.log(len(Th) / len(pc.T)) / np.log(4))); q0, tq, (uh,) = loop_subdiv((pc.P if pc.uf is None else pc.uf)[c['u']], T, [lp], lev); idx = cKDTree(Ph0).query(q0)[1]; Lc = lap(Ph, Th, 8, .5); cv = ((Lc - Ph) * Nh).sum(1); e = np.sqrt(((Ph[Th[:, 1]] - Ph[Th[:, 0]]) ** 2).sum(1).mean()); cv = cv / e
            aoh = pc.__dict__.setdefault('_ao', None)
            if aoh is None: aoh = ao(Ph, Nh, OP, OT, 40, .16, .009); pc._ao = aoh
            oh, mh, _ = raster(uh[tq], np.concatenate([Nh, aoh[:, None], cv[:, None]], 1)[idx][tq], w, h_); mh2 = mh; Nhi = norm(fill(oh[..., :3], mh2)); aot = fill(oh[..., 3], mh2); cav = fill(oh[..., 4], mh2)
        else:
            Nhi = Nt; a = ao(P, N, OP, OT, 40, .12, .004); oa, ma, _ = raster(lp[T], a[T][..., None], w, h_); aot = fill(oa[..., 0], ma); cav = 0 * aot
        aot = FLOOR(pc) + (1 - FLOOR(pc)) * aot
        nt = np.stack([(Nhi * Tt).sum(-1), (Nhi * Bt).sum(-1), np.maximum((Nhi * Nt).sum(-1), .15)], -1); nt = norm(nt)
        yy, xx = np.mgrid[0:h_, 0:w]; pxy = np.stack([xx + .5, yy + .5], -1)
        # distances to hem (real cloth edge) and seams (chart border inside the garment)
        be = boundary(T); g2l = c['u']; pb = set(map(tuple, np.sort(boundary(pc.T), 1))); ish = np.array([tuple(sorted((g2l[a], g2l[b]))) in pb for a, b in be]) if len(be) else np.zeros(0, bool)
        def dist(E):
            if len(E) == 0: return np.full((h_, w), 9.), np.zeros((h_, w))
            # order edges into runs for an arc-length coordinate
            nxt = {a: b for a, b in E}; st = set(nxt) - set(nxt.values()); seen = set(); pts, ss = [], []; acc = 0.
            for s0 in list(st) + list(nxt):
                a = s0
                while a in nxt and a not in seen: b = nxt[a]; seen.add(a); L = np.linalg.norm(c['uv'][b] - c['uv'][a]); q = np.linspace(0, 1, max(int(L * kk * 1.5), 2))[:, None]; pts.append(lp[a] * (1 - q) + lp[b] * q); ss.append(acc + L * q[:, 0]); acc += L; a = b
            pts, ss = np.concatenate(pts), np.concatenate(ss); d, i = cKDTree(pts).query(pxy.reshape(-1, 2)); return (d / kk).reshape(h_, w), ss[i].reshape(h_, w)
        hem, hemS = dist(be[ish]); seam, _ = dist(be[~ish]); mt = pc.mat; tw_ = getattr(pc, 'trimw', None); R = dict(u=uvm[..., 0], v=uvm[..., 1], P=Pt, ao=aot, cav=np.clip(cav * 1.6, -1, 1), edge=np.clip(-cav * 1.8, 0, 1) + smooth(.012, .0, hem) * .8, hem=hem, hemS=hemS, seam=seam, mpp=1 / kk, seed=seed * 31 + sum(map(ord, pc.name.split(':')[0])) % 97, m=m, up=Nt[..., 1])
        if tw_ is not None: ot, mt_, _ = raster(lp[T], tw_[c['u']][T][..., None], w, h_); R['trimok'] = smooth(.4, .6, fill(ot[..., 0], mt_))
        if mt.get('fab') == 'skin':
            oo, mo_, _ = raster(lp[T], pc.skinuv['old'][c['u']][T], w, h_); A, hh, ro, me = skin_shade(mt, R, fill(oo, mo_)); R['nm'] = None
        else: R['nm'] = None; A, hh, ro, me = shade(mt, R)
        nh = height_to_normal(ndi.gaussian_filter(hh, .4), np.full_like(hh, 1 / kk), np.full_like(hh, 1 / kk), 1.0)
        if R.get('nm') is not None: nm = R['nm']; nh = norm(np.stack([nh[..., 0] + nm[..., 0] * .8, nh[..., 1] + nm[..., 1] * .8, nh[..., 2]], -1))
        nf = norm(np.stack([nt[..., 0] + nh[..., 0], nt[..., 1] + nh[..., 1], nt[..., 2] * nh[..., 2]], -1)); s = np.s_[y0:y1, x0:x1]; m2 = ndi.binary_dilation(m, iterations=pad - 1) & ~M[s]
        alb[s][m2] = A[m2]; nrm[s][m2] = nf[m2]; orm[s][m2] = np.stack([np.clip(.25 + .75 * aot, 0, 1) * (1 - .4 * np.clip(R['cav'], 0, 1)), ro, me], -1)[m2]; M[s] |= m2
        # lo mesh, with a folded-in rim where cloth ends
        det = np.tile([DETAIL[FAB[mt.get('fab', 'wool')][3]], 0], (len(P), 1)); al = np.clip(ao(P, N, OP, OT, 40, .30, .008), 0, 1); al = FLOOR(pc) + (1 - FLOOR(pc)) * al; V = dict(P=P, N=N, UV=px / S, W=pc.W[c['u']], ao=al, uvm=c['uv'], det=det[:, 0], wind=pc.wind[c['u']], tintv=np.full(len(P), float(pc.name.split(':')[0] in getattr(wd, 'tint', ()))), helm=np.full(len(P), float(pc.name.startswith('xhelm')))); T3 = T
        if pc.edges and pc.thick > 0 and ish.any():
            e = be[ish]; ue, ie = np.unique(e, return_inverse=True); ie = ie.reshape(-1, 2); n0 = len(P); ctr = np.zeros((len(P), 2)); cn = np.zeros(len(P)); 
            for j in range(3): np.add.at(ctr, T[:, j], px[T].mean(1)); np.add.at(cn, T[:, j], 1)
            inw = norm(ctr[ue] / cn[ue][:, None] - px[ue]) * 3.; Pi = P[ue] - N[ue] * pc.thick; Vi = dict(P=Pi, N=norm(N[ue] * -.2 + norm(P[ue] - np.array([[0, 1, 0]]) * 0 - P.mean(0)) * .2 - N[ue] * .4), UV=(px[ue] + inw) / S, W=V['W'][ue], ao=al[ue] * .6, uvm=c['uv'][ue], det=V['det'][ue], wind=V['wind'][ue], tintv=V['tintv'][ue], helm=V['helm'][ue]); V = {k_: np.concatenate([V[k_], Vi[k_]]) for k_ in V}; T3 = np.concatenate([T, np.stack([e[:, 1], e[:, 0], ie[:, 0] + n0], 1), np.stack([e[:, 1], ie[:, 0] + n0, ie[:, 1] + n0], 1)])
        for k_ in V: out[k_].append(V[k_])
        out['T'].append(T3 + base_i); base_i += len(V['P'])
    r = {k_: np.concatenate(v) for k_, v in out.items()}; al = fill(lin2srgb(alb), M); nr = fill(nrm, M) * .5 + .5; om = fill(orm, M); r['tex'] = (webp(al, q[0]), webp(nr, q[1]), webp(om, q[2])); r['img'] = (al, nr, om); r['scale'] = k; return r
