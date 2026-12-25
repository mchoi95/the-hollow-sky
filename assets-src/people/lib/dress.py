"""The wardrobe itself: named garments built from two ingredients -
  * `fitted` pieces (garments.py) that are draped on the wearer with a small cloth simulation (tunics, sleeves, hose, boots, mail),
  * `surf` pieces: hanging cloth described by a function (gathered skirts, coats, aprons, cloaks, hoods, scarves). They follow the
    outline of whatever is already worn underneath, so nothing pokes through, and their pleats line up with the low-poly edges."""
from paint import *
import hair as hr
A3 = lambda *a: np.array(a, float)
PI = np.pi


class Dress(Wardrobe):
    # ------------------------------------------------------------------ measuring what is already worn
    def polar(s, ys, n=64, F=0., xmax=.42, cz=0., band=.016, aw=.13, q=97):
        """Outline radius per height and angle (0 = +x, 90deg = front). Rows with no data are filled from their neighbours."""
        th = np.arange(n) / n * 2 * PI; k = (s.col.F <= F) & (np.abs(s.col.P[:, 0]) < xmax); Q = s.col.P[k]; r = np.hypot(Q[:, 0], Q[:, 2] - cz); a = np.arctan2(Q[:, 2] - cz, Q[:, 0]) % (2 * PI); R = np.full((len(ys), n), np.nan); o = np.argsort(Q[:, 1]); yy = Q[o, 1]; r, a = r[o], a[o]
        for i, y in enumerate(ys):
            i0, i1 = np.searchsorted(yy, [y - band, y + band]); rr, aa = r[i0:i1], a[i0:i1]
            if len(rr) < 12: continue
            for j, t in enumerate(th):
                m = np.abs((aa - t + PI) % (2 * PI) - PI) < aw
                if m.sum() > 2: R[i, j] = np.percentile(rr[m], q)
            g = np.isfinite(R[i])
            if g.sum() > 4: R[i] = np.interp(th, th[g], R[i][g], period=2 * PI)
            else: R[i] = np.nan
        ok = np.isfinite(R).all(1)
        for j in range(n): R[:, j] = np.interp(np.arange(len(ys)), np.where(ok)[0], R[ok, j])
        return ndi.gaussian_filter1d(R, 1.1, axis=1, mode='wrap')

    @staticmethod
    def look(tab, i, th):
        """bilinear lookup: fractional row i, angle th"""
        n = tab.shape[1]; x = (th / (2 * PI) * n) % n; x0 = np.floor(x).astype(int) % n; x1 = (x0 + 1) % n; fx = x - np.floor(x); i = np.clip(i, 0, len(tab) - 1); i0 = np.floor(i).astype(int); i1 = np.minimum(i0 + 1, len(tab) - 1); fi = i - i0
        return (tab[i0, x0] * (1 - fx) + tab[i0, x1] * fx) * (1 - fi) + (tab[i1, x0] * (1 - fx) + tab[i1, x1] * fx) * fi

    def depth(s, xs, ys, front=True, F=.0, rad=.016, sm=1.2, span=2):
        """Height field of what is worn, seen from the front (or back): z(y, x)."""
        k = (s.col.F <= F) & ((s.col.N[:, 2] > -.1) if front else (s.col.N[:, 2] < .1)); Q = s.col.P[k]; sg = 1 if front else -1; kd = cKDTree(Q[:, :2]); G = np.stack(np.meshgrid(xs, ys), -1); Z = np.full(G.shape[:2], np.nan)
        for i in range(G.shape[0]):
            for j, l in enumerate(kd.query_ball_point(G[i], rad)):
                if len(l) > 1: Z[i, j] = np.percentile(sg * Q[l, 2], 96)
        for i in range(len(Z)):
            g = np.isfinite(Z[i])
            if g.sum() > 1: Z[i] = np.interp(np.arange(Z.shape[1]), np.where(g)[0], Z[i][g])
        ok = np.isfinite(Z).all(1)
        for j in range(Z.shape[1]): Z[:, j] = np.interp(np.arange(len(Z)), np.where(ok)[0], Z[ok, j])
        return ndi.gaussian_filter(ndi.maximum_filter(Z, (1, 2 * span + 1)), (sm * .6, sm)) * sg

    # ------------------------------------------------------------------ hanging cloth from a function
    def surf(s, name, f, rows, cols, mat, weights, closed=False, charts=None, thick=.005, prio=1.0, wind=None, clear=.004, down=None, wr=.0012, wrf=16., holes=None, F=0., fixrows=0, trimk=.3, ragged=None):
        """f(k, u) -> P with k = 0..1 down the cloth and u = 0..1 across it. Baked from a 4x finer version of itself."""
        R, C = rows, cols; i = np.arange(R * C).reshape(R, C); j = np.concatenate([i, i[:, :1]], 1) if closed else i; a, b, c, d = j[:-1, :-1].ravel(), j[:-1, 1:].ravel(), j[1:, :-1].ravel(), j[1:, 1:].ravel(); T = np.concatenate([np.stack([a, c, d], 1), np.stack([a, d, b], 1)]); nc = j.shape[1] - 1; cc = np.tile(np.arange(nc), R - 1); cc = np.r_[cc, cc]
        k = np.repeat(np.arange(R) / (R - 1), C); u = np.tile(np.arange(C) / (C if closed else C - 1), R); P0 = f(k, u)
        ed = ((P0[T[:, 1]] - P0[T[:, 0]]) * 0).sum(1); N = vn(P0, T); ctr = P0.mean(0); 
        if (((P0 - ctr) * [1, .2, 1]) * N).sum() < 0: T = T[:, ::-1]
        at = [k[:, None], np.stack([np.cos(u * 2 * PI), np.sin(u * 2 * PI)], 1) if closed else u[:, None]]; Ph0, Th, (kh, uh) = loop_subdiv(P0, T, at, 2); kh = kh[:, 0]; uh = (np.arctan2(uh[:, 1], uh[:, 0]) / (2 * PI)) % 1 if closed else uh[:, 0]; Ph = f(kh, uh)
        if wr: Nh = vn(Ph, Th); Ph = Ph + Nh * ((noise(Ph * [1, .55, 1], wrf, s.seed + len(name), 3) * 1.0) * wr * smooth(0, .06, kh))[:, None]
        lo = lap(Ph, Th, 1, .4)[:len(P0)]; bd = np.unique(boundary(T)); lo[bd] = Ph[bd]
        if clear is not None:
            col = s.col if F is None else s.col.sub(s.col.F <= F); fx = np.arange(fixrows * C) if fixrows else None; lo = settle(lo, T, col, clear(k) if callable(clear) else clear, 5, fx)
        ch = np.zeros(len(T), int) if charts is None else charts(cc, nc)
        if holes is not None: h = holes(P0[T].mean(1), k[T].mean(1), u[T].mean(1)); T = T[~h]; ch = ch[~h]; kph = loop_subdiv(P0, T, [], 2); Th = None or loop_subdiv(P0, T, [], 2)[1]; idx = cKDTree(Ph0).query(kph[0])[1]; Ph, Ph0 = Ph[idx], kph[0]
        if holes is not None and ragged is not None:  # torn edges follow a ragged line instead of the grid
            be = boundary(T); E = np.concatenate([be, be[:, ::-1]]); Q = lo.copy()
            for _ in range(3): a_ = np.zeros_like(Q); c_ = np.zeros(len(Q)); np.add.at(a_, E[:, 0], Q[E[:, 1]]); np.add.at(c_, E[:, 0], 1); q_ = c_ > 0; w_ = (ragged(lo) * q_ * (k > .001) * (k < .999))[:, None] * .5; Q = Q * (1 - w_) + w_ * a_ / np.maximum(c_, 1)[:, None]
            j_ = noise(lo * 1., 85., 77, 1); dl = Q - lo + (ragged(lo) * (np.bincount(be.ravel(), minlength=len(lo)) > 0) * (k > .001) * (k < .999) * j_ * .006)[:, None] * norm(Q - lo + 1e-9); dh = loop_subdiv(P0, T, [dl], 2)[2][0]; lo = lo + dl; Ph = Ph + dh
        ch = s.clean(ch, T) if len(T) else ch; W = weights(lo); s.col.add(Ph, Th, np.zeros(len(Ph))); p = Piece(name, lo, T, W, mat, ch, (Ph, Th, Ph0), None if wind is None else wind(k), thick, prio, P0, down=down); p.k, p.u = k, u; p.trimw = (k > trimk).astype(float); s.pieces.append(p); return p

    # ------------------------------------------------------------------ everyday clothes
    def hose(s, mat, low=.10, top=None, ease=1.05, off=.007, name='hose', sub=1, steps=(20, 10), g=6., pins=None):
        top = s.waist if top is None else top; k = lambda P, I: (P[:, 1] < top) & (P[:, 1] > low) & (I['al'] < .4) & (I['ar'] < .4); return s.fitted(name, k, mat, off=off, ease=(ease, 1.06), sub=sub, sim=dict(steps=steps, g=g), prio=.8, pins=pins)

    def trousers(s, mat, low=.17, loose=.016, tuck=True, **k): return s.hose(mat, low, ease=1.08, off=lambda P, I: .007 + loose * smooth(.45, .75, np.maximum(I['gl'] * (I['ll'] > .5), I['gr'] * (I['lr'] > .5))) * (smooth(low + .04, low + .20, P[:, 1]) if tuck else 1), sub=2, steps=(30, 15, 10), name='trousers', pins=(lambda P, d: (P[:, 1] > s.waist - .05) | (P[:, 1] < low + .05)) if tuck else None, **k)

    def wraps(s, mat, lo=.12, hi=None):
        """Winingas: long wool strips wound from ankle to knee."""
        hi = s.J['calf_l'][1] - .01 if hi is None else hi; k = lambda P, I: (P[:, 1] < hi) & (P[:, 1] > lo) & (I['al'] < .4) & (I['ar'] < .4); return s.fitted('wraps', k, dict(mat, ribs=mat.get('ribs', .045)), off=.012, ease=(1.0, 1.0), sub=1, sim=dict(steps=(4, 3), g=1.), prio=.9)

    def boots(s, mat, h=.30, off=.012, cuff=.0, sag=.004, straps=None):
        """Stiff-ish leather boots with a turned shaft; cuff > 0 flares the top edge."""
        k = lambda P, I: (P[:, 1] < h) & (I['al'] < .4) & (I['ar'] < .4); ph = s.rng.uniform(0, 6.28, 2)
        def of(P): y = P[:, 1]; return off + .007 * smooth(h - .10, h, y) + cuff * smooth(h - .05, h, y) + .006 * smooth(.16, .11, y) * smooth(.05, .1, y)
        def post(Ph, Th):
            y = Ph[:, 1]; N = vn(Ph, Th); w = smooth(.10, .16, y) * smooth(h + .01, h - .06, y); a = np.arctan2(Ph[:, 2], np.abs(Ph[:, 0]) - .12); Ph = Ph + N * (w * sag * (1.5 * noise(Ph * [1, 3.6, 1] + ph[0], 17., 5, 2) + .5 * np.sin(y * 88 + 2.2 * noise(Ph, 14., 9, 2) + ph[1])))[:, None]; y = Ph[:, 1]; Ph[:, 1] = np.where(y < .014, .001 + np.clip(y + .012, 0, .026) * .5, y); return Ph
        p = s.shell('boots', k, dict(mat, sole=1), of, 2, 2, .95, post=post, relax=2)
        for sd, sg in ((('l', 1), ('r', -1)) if straps else ()):  # ankle strap, instep strap and buckle
            f, b = s.J['foot_' + sd], s.J['ball_' + sd]; th = np.linspace(0, 2 * PI, 20, endpoint=False); fw = norm((b - f) * [1, 0, 1]); sw = np.cross([0, 1., 0], fw)
            for nm, c, ax, r in (('a', f + [0, .020, -.004], norm(A3(0, 1, 0) - fw * .15), .055), ('i', f * .55 + b * .45 + [0, .018, 0], norm(fw * .9 + A3(0, .55, 0)), .050)): u_ = np.cross(sw, ax); s.strap(f'strap:boot{nm}{sd}', c + r * (np.cos(th)[:, None] * sw + np.sin(th)[:, None] * u_), .020 if nm == 'a' else .016, straps, closed=True, n=12, off=.0075, thick=.004)
        return p

    def top(s, mat, sleeve=1.93, ease=1.05, off=.010, loose=.012, low=None, name='tunic', cuff=.92, neck=1.49, g=4.5, sub=2, steps=(40, 22, 16), prio=1.1, pin_neck=1.452, bend=.06, armhole=.5, shoulder=0., pin_arm=9.):
        """Bodice with sleeves, tucked under the belt; the part below the belt is a separate gathered skirt."""
        low = s.waist - .028 if low is None else low; am = lambda I: np.maximum(I['al'] * I['tl'], I['ar'] * I['tr'])
        def keep(P, I): return (((I['al'] > armhole) & (I['tl'] < sleeve)) | ((I['ar'] > armhole) & (I['tr'] < sleeve)) | ((I['al'] <= armhole) & (I['ar'] <= armhole) & (I['ll'] < .5) & (I['lr'] < .5))) & (P[:, 1] > low) & (P[:, 1] < neck + .06 * smooth(.070, .092, np.abs(P[:, 0])))  # high shoulders stay covered: only the neck itself comes out of the opening
        def of(P, I): t = am(I); return off + loose * smooth(.15, .8, t) * smooth(sleeve + .02, sleeve - .45, t) + shoulder * smooth(.3, .05, np.abs(t - .05)) * smooth(1.25, 1.40, P[:, 1])
        return s.fitted(name, keep, mat, off=of, ease=(lambda P, I: ease - (ease - cuff) * smooth(sleeve - .35, sleeve - .05, am(I)), lambda P, I: np.where(I['al'] + I['ar'] > .5, 1.10, 1.02)), sub=sub, sim=dict(g=g, steps=steps, bend=bend), snap=lambda P, I, b: s.neckline(P, b, off), pins=lambda P, d: (P[:, 1] < s.waist + .012) | (P[:, 1] > pin_neck) | (s.armflag(P, d['W']) > pin_arm), prio=prio)

    def neckline(s, P, b, off, y0=1.40):
        """Turn the stair-stepped edge round the neck into a clean curve lying on the body."""
        c = b[(P[b, 1] > y0) & (np.hypot(P[b, 0], P[b, 2]) < .16)]
        if len(c) < 12: return P
        P = P.copy(); q = P[c]; t = np.arctan2(q[:, 2] + .01, q[:, 0]); A = np.stack([np.ones(len(t)), np.cos(t), np.sin(t), np.cos(2 * t), np.sin(2 * t)], 1); r = np.hypot(q[:, 0], q[:, 2] + .01); wy = np.linalg.lstsq(A, q[:, 1], rcond=None)[0]; wr = np.linalg.lstsq(A, r, rcond=None)[0]; y, rr = A @ wy, A @ wr; g = np.stack([rr * np.cos(t), y, -.01 + rr * np.sin(t)], 1)
        if not hasattr(s, '_body'): X = s.X[s.f.d['vid']]; T = s.f.d['T']; Bt = np.concatenate([s.X, X]); s._body = Collider(s.X, s.f.TB, np.zeros(len(s.X)), None, .005)
        i = s._body.kd.query(g)[1]; P[c] = s._body.P[i] * .5 + g * .5 + s._body.N[i] * off * .8; P[c, 1] = y; return P

    def gather(s, name, mat, hem, top=None, flare=.07, folds=11, amp=.013, rows=9, cols=44, rng=(0, 2 * PI), closed=True, calf=.55, off=.008, wind=.8, gathers=.0035, tatter=0., holes=None, prio=1.0, asym=0., spread=.10, reach=1., thick=.005, xmax=.34, lift=None, charts=None, trimok=None, wr=.0016):
        """Skirt / coat-tail / tabard panel. rng: angle range for open pieces."""
        top = s.waist + .004 if top is None else top; ys = np.linspace(top, hem, 24); tab = s.polar(ys, xmax=xmax, cz=.0); 
        for i in range(1, len(tab)): tab[i] = np.maximum(tab[i], tab[i - 1] * .992)
        tab = ndi.gaussian_filter1d(tab, 1.4, axis=1, mode='wrap'); p1, p2, p3, p4 = s.rng.uniform(0, 6.28, 4); sd = int(s.rng.integers(1000)); a0, a1 = rng; hw = s.rng.uniform(.6, 1.35, 64)
        def f(k, u):
            th = a0 + (a1 - a0) * u; q = np.stack([np.cos(th) * 1.4, k * .9, np.sin(th) * 1.4], -1); w = noise(q, 1., sd, 2); ps = folds * th + p1 + 1.5 * w + .5 * np.sin(2.2 * k + p2); s1 = .5 + .5 * np.sin(ps); s1 = s1 ** .85; lob = np.interp((th / (2 * PI) * folds + .25) % 64, np.arange(64), hw); s2 = np.sin(ps * 1.93 + p3 + 2 * w)
            a = amp * (.12 + .88 * smooth(.02, .75, k)) * lob; g = gathers * np.sin(ps * 3. + 2 * w + p4) * smooth(.30, .02, k); r = s.look(tab, k * 23, th) + off * smooth(-.02, .12, k) + .002 + flare * k ** 1.25 + a * (1.7 * s1 - .35 + .22 * s2) + g
            y = top + (hem - top) * k; y = y + k * (asym * np.cos(th) - .010 * s1 * smooth(.6, 1, k)) 
            if tatter: y = y + smooth(.55, 1., k) * tatter * (np.abs(noise(np.stack([np.cos(th) * 9, 0 * th, np.sin(th) * 9], -1), 1., sd + 3, 2)) * 1.6 - .1)
            if lift is not None: y = y + lift(th) * k
            return np.stack([r * np.cos(th), y, r * np.sin(th)], -1)
        ch = charts or ((lambda c, n: (c * 2) // n) if closed else None); s.skirts = getattr(s, 'skirts', []) + [name]; return s.surf(name, f, rows, cols, mat, lambda P: s.skirt_weights(P, calf, spread, reach), closed, ch, thick, prio, lambda k: np.clip(k, 0, 1) ** 1.5 * wind, clear=.003, wr=wr, holes=holes)

    def tuck(s, amt=.016):
        """Pull the trousers in a little where a skirt covers them, so a lifted thigh doesn't come through the cloth."""
        cov = [q for q in s.pieces if q.name in getattr(s, 'skirts', [])]; ky = s.J['calf_l'][1]
        if not cov: return
        kd = cKDTree(np.concatenate([q.hi[0] if q.hi is not None else q.P for q in cov]))
        hy = s.J['thigh_l'][1]
        def mv(P):
            d = kd.query(P)[0]; amt = .015 + .020 * smooth(.20, .06, np.abs(P[:, 1] - hy + .08)) * smooth(-.03, .03, P[:, 2]); w = smooth(.10, .05, d) * smooth(ky + .02, ky + .16, P[:, 1]) * smooth(s.waist + .02, s.waist - .06, P[:, 1]); Q = P.copy()
            for sd, sg in (('l', 1), ('r', -1)): k = P[:, 0] * sg > 0; am = amt[k]; a, b = s.J['thigh_' + sd], s.J['calf_' + sd]; t = np.clip((a[1] - P[k, 1]) / (a[1] - b[1]), -.2, 1)[:, None]; c = a + (b - a) * t; v = (P[k] - c) * [1, 0, 1]; r = np.linalg.norm(v, axis=1); Q[k] = P[k] - v / r.clip(1e-4)[:, None] * (np.minimum(am, np.maximum(r - .045, 0)) * w[k])[:, None]
            return Q
        for q in s.pieces:
            if q.name.split(':')[0] in ('trousers', 'hose'): q.P = mv(q.P); q.hi = q.hi if q.hi is None else (mv(q.hi[0]), *q.hi[1:])

    def slit_skirt(s, name, mat, hem, gap=.05, **k):
        """Riding skirt: split front and back so it falls either side of a saddle."""
        k = dict(dict(cols=24, folds=9), **k); return [s.gather(name + ':0', mat, hem, rng=(-PI / 2 + gap, PI / 2 - gap), closed=False, spread=.03, **k), s.gather(name + ':1', mat, hem, rng=(PI / 2 + gap, 3 * PI / 2 - gap), closed=False, spread=.03, **k)]

    def panel(s, name, mat, hem, front=True, half=1.0, **k):
        c = PI / 2 if front else 3 * PI / 2; return s.gather(name, mat, hem, rng=(c - half, c + half), closed=False, **dict(dict(cols=18, folds=6, amp=.008), **k))

    def apron(s, mat, hem=.45, bib=1.30, w0=.115, w1=.23, name='apron', folds=3., amp=.007, rows=13, cols=15, prio=1.1):
        ys = np.linspace(bib, hem, 40); xs = np.linspace(-.30, .30, 61); Z = s.depth(xs, ys, True, F=0., sm=2.); wy = s.waist
        for i in range(1, 40):
            if ys[i] < wy: Z[i] = np.maximum(Z[i], Z[i - 1] - .003)
        p = s.rng.uniform(0, 6.28, 2)
        def f(k, u):
            y = bib + (hem - bib) * k; w = w0 + (w1 - w0) * smooth(wy + .05, wy - .06, y) + .03 * smooth(wy, hem, y); x = (u * 2 - 1) * w; b = smooth(wy - .02, hem, y); fo = amp * b * np.sin(folds * 2 * PI * u + p[0] + .8 * b) + .4 * amp * b * np.sin(folds * 4.7 * u + p[1]); z = ndi.map_coordinates(Z, [k * 39, (x + .30) / .60 * 60], order=1, mode='nearest'); sag = .006 * np.sin(PI * u) * smooth(wy + .02, wy + .1, y); return np.stack([x, y + .012 * smooth(.92, 1, k) * np.cos((u - .5) * PI), z + .007 + fo + sag + .012 * b], -1)
        def wt(P): W = s.near_weights(P, 8); S = s.skirt_weights(P, .5); k = smooth(wy + .03, wy - .10, P[:, 1])[:, None]; return W * (1 - k) + S * k
        return s.surf(name, f, rows, cols, mat, wt, prio=prio, clear=.004, wind=lambda k: smooth(.5, 1, k) * .4, wr=.0016)

    def belt(s, mat, y=None, w=.045, tilt=0., off=.006, name='belt', n=44, sag=.01, thick=.006, buckle=None, tail=.0):
        y = s.waist if y is None else y; th = np.linspace(0, 2 * PI, 32, endpoint=False); yy = y - sag * np.sin(th) + tilt * np.cos(th); R = s.polar([y - .01, y, y + .01], 64, xmax=.3)[1]; r = np.interp(th, np.arange(64) / 64 * 2 * PI, R, period=2 * PI); p = s.strap(name, np.stack([r * np.cos(th), yy, r * np.sin(th)], 1), w, mat, closed=True, n=n, off=off, thick=thick)
        if buckle: s.buckle(p, buckle, w)
        if tail:
            i = np.argmax(p.C[:, 2]); a = p.C[i] + p.Nr[i] * .006 + [.03, 0, 0]; b = a + [.012, -tail * .5, .012]; c = a + [.02, -tail, .006]; s.strap('strap:tail' + name, [a + [-.02, .004, 0], a, b, c], w * .8, mat, n=9, off=.010, thick=.003)
        return p

    def buckle(s, belt, mat, w, kind='ring', at=None, sc=1.):
        """Buckles are open rings - everybody in this valley wears the Hollow somewhere."""
        i = np.argmax(belt.C[:, 2]) if at is None else at; c, n = belt.C[i] + belt.Nr[i] * .007, belt.Nr[i]; up = norm(np.array([0, 1., 0]) - n * n[1]); sd = np.cross(up, n); r = w * .60 * sc; a = np.linspace(.35, 2 * PI - .35, 15); P, T = [], []
        for t in a:
            d = up * np.cos(t) + sd * np.sin(t)
            for q in (0, 1, 2, 3): e = q * PI / 2; P.append(c + d * (r + .0042 * sc * np.cos(e)) + n * (.0042 * sc * np.sin(e)))
        P = np.array(P); m = len(a)
        for i_ in range(m - 1):
            for q in range(4): A, B, C_, D = i_ * 4 + q, i_ * 4 + (q + 1) % 4, i_ * 4 + 4 + q, i_ * 4 + 4 + (q + 1) % 4; T += [[A, C_, B], [B, C_, D]]
        k = len(P); L = r * 1.15; pin = np.array([[-L, -.0026], [L, -.0026], [L, .0026], [-L, .0026]]); P = np.concatenate([P, c + n * .005 + up * pin[:, 1:] * sc + sd * pin[:, :1]]); T += [[k, k + 1, k + 2], [k, k + 2, k + 3]]; T = np.array(T); N = vn(P, T); W = s.near_weights(np.repeat(c[None], len(P), 0)); uv = np.stack([(P - c) @ sd, -(P - c) @ up], 1); uv[:4 * m, 0] += .001 * np.tile([0, 1, 2, 3], m)
        return s.solid('buckle', P, T if (N[:4 * m].reshape(m, 4, 3)[:, 1] @ n).mean() > 0 else T[:, ::-1], mat, None, uv, 1.6, W)

    def box(s, name, c, ax, size, mat, W=None, taper=.85, bulge=.25, prio=1.2):
        """Pouches, satchels, books: a soft-cornered box. ax = (right, up, out)."""
        ax = np.array([norm(np.array(a, float)) for a in ax]); n = 7; g = np.linspace(-1, 1, n); u, v = np.meshgrid(g, g); fr = np.stack([u, v], -1); h = np.sqrt(np.clip(1 - np.abs(u) ** 4, 0, 1)) * np.sqrt(np.clip(1 - np.abs(v) ** 4, 0, 1)); w = 1 - (1 - taper) * (v + 1) / 2; x = u * size[0] / 2 * w; y = v * size[1] / 2; z = size[2] * ((1 - bulge) * h ** .5 + bulge * h)
        P = c + (x[..., None] * ax[0] + y[..., None] * ax[1] + z[..., None] * ax[2]); i = np.arange(n * n).reshape(n, n); a, b, cc, d = i[:-1, :-1].ravel(), i[:-1, 1:].ravel(), i[1:, :-1].ravel(), i[1:, 1:].ravel(); T = np.concatenate([np.stack([a, b, d], 1), np.stack([a, d, cc], 1)]); P = P.reshape(-1, 3); N = vn(P, T)
        if (N @ ax[2]).mean() < 0: T = T[:, ::-1]
        uv = np.stack([x.ravel() * 1.15, -y.ravel() * 1.15], 1); return s.solid(name, P, T, mat, None, uv, prio, s.near_weights(P * .15 + np.array(c) * .85) if W is None else W)

    def pouch(s, belt, ang, mat, size=(.10, .11, .05), drop=.055):
        th = np.arctan2(belt.C[:, 2], belt.C[:, 0]); i = np.argmin(np.abs((th - ang + PI) % (2 * PI) - PI)); n = norm(belt.Nr[i] * [1, 0, 1]); c = belt.C[i] - [0, drop, 0] + n * .004; d, j = s.col.sub((s.col.F <= 0) & (np.abs(s.col.P[:, 1] - c[1]) < .05)).kd.query(c); return s.box('pouch', c, (np.cross([0, 1., 0], n), [0, 1, 0], n), size, mat)

    # ------------------------------------------------------------------ arms and legs
    def forearm(s, mat, t0=1.18, t1=1.88, off=.011, sides='lr', name='bracer', sub=1):
        k = lambda P, I: (('l' in sides) & (I['al'] > .5) & (I['tl'] > t0) & (I['tl'] < t1)) | (('r' in sides) & (I['ar'] > .5) & (I['tr'] > t0) & (I['tr'] < t1)); return s.shell(name, k, mat, off, sub)

    def shell(s, name, keep, mat, off, sub=1, sm=6, prio=1.0, src='tights', post=None, thick=.005, relax=3):
        """Stiff piece that simply stands off the body (or off what is worn): bracers, cuirass, greaves, gloves."""
        Qs = s.TQ if src == 'tights' else s.BQ; cen = s.X[Qs].mean(1); I = s.info(cen, Qs); Q = Qs[keep(cen, I)]; u, T = s.weld(Q); P0 = s.X[u]; N0 = vn(P0, T); P1 = lap(P0 + N0 * np.broadcast_to(off(P0) if callable(off) else off, len(P0))[:, None], T, relax, .5); Ph, Th, _ = loop_subdiv(P1, T, [], sub); Ph = lap(Ph, Th, sm, .5); col = s.col
        for _ in range(3): d, i = col.kd.query(Ph); dd = ((Ph - col.P[i]) * col.N[i]).sum(1); Ph = Ph + col.N[i] * np.where((d < .05), np.maximum(.005 - dd, 0), 0)[:, None]; Ph = lap(Ph, Th, 1, .4)
        if post: Ph = post(Ph, Th)
        lo = Ph[:len(P0)]; W = s.W[u]; ch = s.std_charts(P1[T].mean(1), W[T].mean(1), vn(P1, T)[T].mean(1), u, T); Ph0 = loop_subdiv(P1, T, [], sub)[0]; s.col.add(Ph, Th, s.armflag(Ph, loop_subdiv(P1, T, [W], sub)[2][0])); p = Piece(name, lo, T, W, mat, ch, (Ph, Th, Ph0), None, thick, prio, P1); s.pieces.append(p); return p

    def pauldron(s, sd, mat, r=(.088, .075, .085), layers=3, spike=False, droop=.32):
        """Overlapping plates over the shoulder."""
        J, E = s.J[f'upperarm_{sd}'], s.J[f'lowerarm_{sd}']; ax = norm(E - J); up = norm(np.array([0, 1., 0]) - ax * ax[1]); fw = np.cross(ax, up) * (1 if sd == 'l' else -1); out = []
        for l in range(layers):
            g = np.linspace(-1.65, 1.65, 13); h = np.linspace(0, 1, 5); G, H_ = np.meshgrid(g, h); k = l * droop; rr = 1.0 - .05 * l + .02; bell = np.sin(np.clip(.35 + .75 * H_, 0, PI / 2)) if l == 0 else .96 + .04 * H_; rad = np.stack([np.cos(G) * r[0] * rr * bell, np.sin(G) * r[2] * rr * bell], -1); along = (-.055 + .095 * H_) if l == 0 else (.028 + .036 * (l - 1) + .052 * H_); P = J + ax * along[..., None] + up * rad[..., :1] + fw * rad[..., 1:] + up * .008; n0 = 13; i = np.arange(65).reshape(5, 13); a, b, c, d = i[:-1, :-1].ravel(), i[:-1, 1:].ravel(), i[1:, :-1].ravel(), i[1:, 1:].ravel(); T = np.concatenate([np.stack([a, b, d], 1), np.stack([a, d, c], 1)]); P = P.reshape(-1, 3); N = vn(P, T)
            if ((P - J) * N).sum() < 0: T = T[:, ::-1]
            W = np.zeros((65, NJ)); w = [.45, .75, .95][min(l, 2)]; W[:, IDX[f'upperarm_{sd}']] = w; W[:, IDX[f'clavicle_{sd}']] = 1 - w; Ph, Th, _ = loop_subdiv(P, T, [], 2); q = Piece(f'pauldron:{sd}{l}', P, T, W, mat, None, (lap(Ph, Th, 3, .5), Th, Ph), None, .004, 1.0); s.pieces.append(q); out.append(q)
        return out

    # ------------------------------------------------------------------ over the shoulders
    def cape(s, name, mat, hem=.40, H0=2.25, H1=1.12, rows=14, cols=27, flare=.10, folds=7, amp=.020, off=.012, neck=.078, ny=None, ysh=None, weights=None, asym=0., tatter=0., prio=.95, wind=1., side=0., thick=.006, holes=None, top_out=0.):
        """Cloak thrown back over the shoulders. H0/H1: half-angle covered at the neck and at the hem (0 = straight behind)."""
        ny = s.J['neck_01'][1] + .012 if ny is None else ny; ys = np.linspace(ny + .01, hem, 60); tab = s.polar(ys, 64, F=.55, xmax=.27, cz=-.005, aw=.11); tab2 = s.polar(ys, 64, F=0., xmax=.27, cz=-.005, aw=.11); mix = smooth(s.J['upperarm_l'][1] - .02, s.J['upperarm_l'][1] - .09, ys)[:, None]; tab = tab * (1 - mix) + np.minimum(tab, tab2) * mix
        tab[0] = np.minimum(tab[0], neck); tab[1] = np.minimum(tab[1], neck + .02)
        for i in range(1, 60): tab[i] = np.maximum(tab[i], tab[i - 1] * .995 - .0005)
        tab = ndi.gaussian_filter(tab, (.9, 1.2), mode=('nearest', 'wrap')) + off; th = np.arange(64) / 64 * 2 * PI
        # profile arc length per angle, so rows are evenly spaced along the cloth
        S = np.concatenate([np.zeros((1, 64)), np.cumsum(np.hypot(np.diff(tab, axis=0), np.diff(ys)[:, None]), 0)]); p1, p2 = s.rng.uniform(0, 6.28, 2); sd = int(s.rng.integers(999)); hw = s.rng.uniform(.6, 1.35, 64)
        def f(k, u):
            v = u * 2 - 1; hh = H0 + (H1 - H0) * smooth(.02, .34, k); t = -PI / 2 + side + v * hh; x = (t / (2 * PI) * 64) % 64; x0 = np.floor(x).astype(int) % 64; x1 = (x0 + 1) % 64; fx = x - np.floor(x); idx = np.empty(len(k)); LL = S[-1][x0] * (1 - fx) + S[-1][x1] * fx; s_ = k * LL
            Sx = S[:, x0] * (1 - fx) + S[:, x1] * fx; i1 = np.clip((Sx < s_).sum(0), 1, 59); a, b = Sx[i1 - 1, np.arange(len(k))], Sx[i1, np.arange(len(k))]; idx = i1 - 1 + (s_ - a) / np.maximum(b - a, 1e-6); r = s.look(tab, idx, t); y = np.interp(idx, np.arange(60), ys); w = noise(np.stack([u * 3, k * .9, 0 * k + sd], -1), 1., sd, 2); ps = folds * PI * v + p1 + 1.2 * w; lob = np.interp((u * folds + .3) % 64, np.arange(64), hw); b_ = smooth(.10, .75, k); s1 = (.5 + .5 * np.sin(ps)) ** .85
            r = r + flare * k ** 1.4 + amp * lob * (.10 + .9 * b_) * (1.7 * s1 - .3) + .004 * np.sin(ps * 2.1 + p2) * b_ + .006 * np.sin(folds * 1.6 * PI * v + p2) * smooth(.30, .05, k) * smooth(0, .05, k) + top_out * smooth(.12, 0, k)
            y = y + k * k * asym * v
            if tatter: y = y + smooth(.5, 1., k) * tatter * (np.abs(noise(np.stack([v * 7, 0 * v, 0 * v + 3], -1), 1., sd + 3, 2)) * 1.7 - .1)
            return np.stack([r * np.cos(t), y, -.005 + r * np.sin(t)], -1)
        return s.surf(name, f, rows, cols, mat, weights or s.cape_weights, False, lambda c, n: (c * 2) // n, thick, prio, lambda k: smooth(.12, 1., k) * wind, clear=.006, wr=.002, F=.55, holes=holes)

    def cape_weights(s, P): return s.cloak_weights(P)

    def mantle(s, name, mat, reach=.42, low=1.20, off=.018, dip=.0, ease=1.03, neck=1.475, sub=2, prio=1.05, bend=.12, dag=0.):
        """Short shoulder cape / shawl / fur collar: hugs the shoulders and upper arms and moves with them. dip: how much the edge rises to the sides."""
        line = lambda P: low + dip * smooth(.0, .16, np.abs(P[:, 0]))
        def keep(P, I): t = np.where(I['al'] > .3, I['tl'], np.where(I['ar'] > .3, I['tr'], 0)); return (t < reach) & (P[:, 1] > line(P)) & (P[:, 1] < neck + .06 * smooth(.074, .096, np.abs(P[:, 0]))) & (I['ll'] < .5) & (I['lr'] < .5)
        def snap(P, I, b):
            P = P.copy(); bb = b[(P[b, 1] < neck - .10) & (np.maximum(I['al'], I['ar'])[b] < .35)]; P[bb, 1] = line(P[bb]) + .004
            tb = b[(P[b, 1] >= neck - .10) & (np.maximum(I['al'], I['ar'])[b] < .35)]
            if len(tb) > 8: c0 = P[tb].mean(0); th = np.arctan2(P[tb, 2] - c0[2], P[tb, 0] - c0[0]); o_ = np.argsort(th); q = tb[o_]; r_ = np.hypot(P[q, 2] - c0[2], P[q, 0] - c0[0]); r2 = ndi.gaussian_filter1d(r_, 1.6, mode='wrap'); y2 = ndi.gaussian_filter1d(P[q, 1], 2., mode='wrap'); P[q, 0] = c0[0] + (P[q, 0] - c0[0]) * r2 / r_; P[q, 2] = c0[2] + (P[q, 2] - c0[2]) * r2 / r_; P[q, 1] = y2
            if dag: P[bb, 1] -= dag * (np.sin(np.arctan2(P[bb, 2], P[bb, 0]) * 16) > 0)
            return P
        return s.fitted(name, keep, mat, off=off, ease=(ease, 1.03), sub=sub, sim=dict(g=3., steps=(24, 12, 8), bend=bend), pins=lambda P, d: P[:, 1] > neck - .03, prio=prio, snap=snap)

    def cowl(s, mat, r0=.062, r1=.135, y1=None, bag=.05, rows=13, cols=34, name='cowl', folds=3.2, fat=.030, prio=1.1):
        """Hood pushed back / thick scarf: a slumped roll of cloth round the neck."""
        c = s.J['neck_01'] * [0, 1, 1] + [0, .015, .004]; y1 = c[1] - .055 if y1 is None else y1; ph = s.rng.uniform(0, 6.28, 3); sd = int(s.rng.integers(999))
        # where the neck and the slope of the shoulders really are, all the way round
        Q = s.col.P - c; m = (np.abs(Q[:, 1]) < .16) & (s.col.F <= .5); Q, Nq = Q[m], s.col.N[m]; qr, qa = np.hypot(Q[:, 0] / 1.02, Q[:, 2] / .98), np.arctan2(Q[:, 2], Q[:, 0]); A_ = np.arange(48) / 48 * 2 * PI; R_ = np.linspace(.05, .23, 19); rn = np.full(48, np.nan); H_ = np.full((48, 19), np.nan)
        for i, a_ in enumerate(A_):
            d_ = np.abs((qa - a_ + PI) % (2 * PI) - PI) < .10; g_ = d_ & (Q[:, 1] > .0) & (Q[:, 1] < .045) & (qr < .095) & (np.abs(Nq[:, 1]) < .5)
            if g_.any(): rn[i] = np.percentile(qr[g_], 90)
            for j, b_ in enumerate(R_):
                g_ = d_ & (np.abs(qr - b_) < .013) & (Nq[:, 1] > .25) & (Q[:, 1] < .040)
                if g_.any(): H_[i, j] = np.percentile(Q[g_, 1], 92)
        def fill(Z): ix = ndi.distance_transform_edt(np.isnan(Z), return_distances=False, return_indices=True); return Z[tuple(ix)]
        rn = ndi.gaussian_filter1d(fill(rn), 2., mode='wrap'); H_ = ndi.gaussian_filter(fill(H_), (1.5, 1.), mode=('wrap', 'nearest')); sh = np.maximum(rn + .004 - r0, 0)
        def f(k, u):
            P = f0(k, u); th = 2 * PI * u; a_ = (th / (2 * PI) * 48) % 48; d_ = np.stack([np.cos(th), 0 * th, np.sin(th)], -1); P = P + d_ * np.interp(a_, np.arange(49), np.r_[sh, sh[:1]])[..., None]; q = P - c; r = np.hypot(q[..., 0] / 1.02, q[..., 2] / .98); h = ndi.map_coordinates(np.concatenate([H_, H_[:1]], 0), [a_, np.clip((r - .05) / .01, 0, 18)], order=1, mode='nearest'); up = smooth(.10, .26, k); lo_ = c[1] + h + .004 + .010 * up * smooth(1.0, .75, k); P[..., 1] = np.where(k > .10, np.maximum(P[..., 1], lo_ * up + P[..., 1] * (1 - up)), P[..., 1]); return P
        def f0(k, u):
            th = 2 * PI * u; bk = smooth(-.2, -1., np.sin(th)); a = PI * (1.02 - 1.0 * k); rm = (r0 + r1) / 2 + .010 * bk; rr = (r1 - r0) / 2 + bag * .35 * bk; w = noise(np.stack([np.cos(th) * 1.3, k * 2.2, np.sin(th) * 1.3], -1), 1., sd, 2); fo = .010 * np.sin(folds * k * PI + 2.2 * w + ph[0] + th * .5) + .005 * np.sin(3 * th + ph[1] + 3 * k)
            r = rm + (rr + fo) * np.cos(a); r = r - .012 * smooth(.16, 0, k); y = -.045 * smooth(.16, 0, k) + c[1] + (fat + .35 * fo + .012 * bk) * np.sin(a) - (c[1] - y1) * k ** 1.3 - .018 * smooth(.2, 1, np.sin(th)) - bag * .9 * bk * k ** 1.5; return np.stack([r * 1.02 * np.cos(th), y, c[2] + r * .98 * np.sin(th) - .010 * bk * k], -1)
        def wt(P): W = np.zeros((len(P), NJ)); k = smooth(c[1] - .02, c[1] + .035, P[:, 1]); W[:, IDX['neck_01']] = .55 * k; W[:, IDX['spine_03']] = 1 - .55 * k; return W
        return s.surf(name, f, rows, cols, mat, wt, True, lambda c_, n: (c_ * 2) // n, .004, prio, None, clear=lambda k: .003 + .005 * smooth(.16, .34, k) * smooth(1.02, .80, k), wr=.0025, wrf=22., F=.4)

    # ------------------------------------------------------------------ on the head
    def headfield(s, C, extra=None, n=(48, 96)):
        """Outer radius of head (+hair) from centre C for every direction: rows = polar angle from +Y, columns = azimuth."""
        X = s.X[s.f.d['vid']]; T = s.f.d['T']; k = (s.f.d['tag'] < 2); P = Collider(X, T[k[T].all(1)], np.zeros(len(X)), None, .004).P
        if extra is not None: P = np.concatenate([P, extra])
        v = P - C; r = np.linalg.norm(v, axis=1); po = np.arccos(v[:, 1] / r) / PI * n[0]; az = (np.arctan2(v[:, 0], v[:, 2]) / (2 * PI) % 1) * n[1]; i, j = np.clip(po.astype(int), 0, n[0] - 1), az.astype(int) % n[1]; G = np.zeros(n); np.maximum.at(G, (i, j), r); G = ndi.maximum_filter(G, (3, 3), mode=('nearest', 'wrap')); m = G > 0; ix = ndi.distance_transform_edt(~m, return_distances=False, return_indices=True); return ndi.gaussian_filter(ndi.gaussian_filter(G[tuple(ix)], 1.2, mode=('nearest', 'wrap')), 0 if extra is None else 1.8, mode=('nearest', 'wrap')) + (0 if extra is None else .002)

    def headlook(s, G, D): n = G.shape; po = np.arccos(np.clip(D[..., 1], -1, 1)) / PI * n[0] - .5; az = (np.arctan2(D[..., 0], D[..., 2]) / (2 * PI) % 1) * n[1] - .5; return ndi.map_coordinates(np.concatenate([G[:, -2:], G, G[:, :2]], 1), [np.clip(po, 0, n[0] - 1), az + 2], order=1, mode='nearest')

    def head_w(s, P, y0=None):
        c = s.J['Head']; y0 = c[1] - .055 if y0 is None else y0; W = np.zeros((len(P), NJ)); a = smooth(y0 - .03, y0 + .035, P[:, 1]); b = smooth(y0 - .11, y0 - .04, P[:, 1]); W[:, IDX['Head']] = a; W[:, IDX['neck_01']] = (1 - a) * b; W[:, IDX['spine_03']] = (1 - a) * (1 - b); return W

    def kerchief(s, mat, extra=None, front=52., nape=-38., off=.007, rows=12, cols=19, name='kerchief', knot=True, dip=.0, puff=.012, ear=.86, prio=1.1):
        """Cloth tied over the hair: from the hairline over the crown to the nape, knotted behind. Angles in degrees, front measured up from straight ahead."""
        C = s.J['Head'] * [0, 1, 1] + [0, .085, .012]; G = s.headfield(C, extra); a0, a1 = np.deg2rad(front), np.deg2rad(180 - nape); sd = int(s.rng.integers(999)); ph = s.rng.uniform(0, 6.28, 2)
        def f(k, u):
            v = u * 2 - 1; al = a0 + (a1 - a0) * k + dip * v * v * (1 - k); el = v * PI / 2 * ear * (1 - .10 * k); D = np.stack([np.sin(el), np.cos(el) * np.sin(al), np.cos(el) * np.cos(al)], -1); r = s.headlook(G, D); w = noise(D, 3.2, sd, 2); fo = .0032 * np.sin(k * 15 * (.6 + .4 * np.abs(v)) + 3 * w + ph[0]) * smooth(.3, .8, np.abs(v)) * smooth(1., .85, np.abs(v)) + .0022 * np.sin(k * 8 + v * 5 + ph[1]); edge = smooth(.05, .0, k); return C + D * (r + off + fo + puff * np.sin(PI * np.clip(k, 0, 1)) * (1 - v * v) - .0015 * edge)[..., None]
        p = s.surf(name, f, rows, cols, mat, lambda P: s.head_w(P), prio=prio, clear=None, wr=.0010, wrf=30., thick=.003); 
        if knot:
            b = f(np.array([1., .93, .93]), np.array([.5, .22, .78])); q = b[0] + [0, .012, -.012]; s.blob('knot', q, (.026, .020, .018), mat, 'Head')
            for j, (dx, L) in enumerate(((.018, .13), (-.022, .105))):
                P = [q + [dx * .3, 0, -.008], q + [dx, -.35 * L, -.022], q + [dx * 1.5, -L, -.016]]; s.ribbon(f'tail:{j}', np.array(P), .036, mat, lambda X: s.head_w(X, s.J['Head'][1] - .03))
        return p

    def blob(s, name, c, r, mat, joint, n=(7, 10)):
        a, b = np.meshgrid(np.linspace(0, PI, n[0]), np.linspace(0, 2 * PI, n[1]), indexing='ij'); D = np.stack([np.sin(a) * np.cos(b), np.cos(a), np.sin(a) * np.sin(b)], -1); P = (np.array(c) + D * r * (1 + .10 * np.sin(3 * b + 2 * a))[..., None]).reshape(-1, 3); i = np.arange(n[0] * n[1]).reshape(n); A, B, C_, E = i[:-1, :-1].ravel(), i[:-1, 1:].ravel(), i[1:, :-1].ravel(), i[1:, 1:].ravel(); T = np.concatenate([np.stack([A, B, E], 1), np.stack([A, E, C_], 1)]); T = T[(np.linalg.norm(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]), axis=1) > 1e-10)]; N = vn(P, T)
        if ((P - c) * N).sum() < 0: T = T[:, ::-1]
        uv = np.stack([b.ravel() * max(r), a.ravel() * max(r)], 1); W = None
        if callable(joint): W = joint(P)
        return s.solid(name, P, T, mat, joint, uv, 1.0, W)

    def ribbon(s, name, C, w, mat, W, n=7, two=True, nr=None, prio=1.):
        """Loose flat strip through the points C (tails of scarves, ties, pennants)."""
        t = np.linspace(0, 1, len(C)); q = np.linspace(0, 1, n); C = np.stack([np.interp(q, t, C[:, k]) for k in range(3)], 1); C[1:-1] = .5 * C[1:-1] + .25 * (C[2:] + C[:-2]); tg = norm(np.gradient(C, axis=0)); nr = norm(C * [1, 0, 1] - s.J['neck_01'] * [0, 0, 1]) if nr is None else np.broadcast_to(nr, C.shape); b = norm(np.cross(tg, nr)); ww = w * np.interp(q, [0, .25, 1], [.45, 1, 1.15]); P = np.concatenate([C - b * ww[:, None] / 2, C + nr * .003, C + b * ww[:, None] / 2]); i = np.arange(3 * n).reshape(3, n); a, b_, c, d = i[:-1, :-1].ravel(), i[:-1, 1:].ravel(), i[1:, :-1].ravel(), i[1:, 1:].ravel(); T = np.concatenate([np.stack([a, b_, d], 1), np.stack([a, d, c], 1)]); N = vn(P, T)
        if (N * np.tile(nr, (3, 1))).sum() < 0: T = T[:, ::-1]
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; uv = np.stack([np.repeat([0, w / 2, w], n), np.tile(L, 3)], 1); p = Piece(name, P, T, W(P), mat, None, None, None, .0, prio, uv=uv, edges=False); s.pieces.append(p); return p

    def hood(s, mat, extra=None, off=.016, face=58., rows=11, cols=25, peak=.03, name='hood', prio=1.15, drop=.20, tatter=0., wide=1.):
        """Hood worn up. face = half-angle of the opening. Bottom edge disappears into the mantle or cowl."""
        C = s.J['Head'] * [0, 1, 1] + [0, .075, .0]; G = s.headfield(C, extra); sd = int(s.rng.integers(999)); a0 = np.deg2rad(face); ph = s.rng.uniform(0, 6.28, 2); ybase = s.J['neck_01'][1] - .045
        def f(k, u):
            v = u * 2 - 1; ph_ = PI / 2 + v * (2.55 + .59 * smooth(.0, .30, k)); al = a0 + (PI * .985 - a0) * k; D = np.stack([np.sin(al) * np.cos(ph_), np.sin(al) * np.sin(ph_), np.cos(al)], -1); r = s.headlook(G, D); dn = smooth(-.15, -.85, D[..., 1]); base_ = np.maximum(np.where(D[..., 1] < -.2, (C[1] - ybase) / np.maximum(-D[..., 1], .2), 0), 0); lim = np.where(D[..., 1] < -.2, base_, 9); r0 = np.minimum(np.maximum(r + off, .118 * wide), 9); r0 = r0 * (1 - dn) + np.maximum(np.minimum(lim, .184 + .050 * smooth(-.62, -.92, D[..., 1])), .11) * dn; w = noise(D, 2.6, sd, 2)
            pk = peak * np.exp(-((al - 2.15) / .5) ** 2) * smooth(.0, .8, D[..., 1]); fo = .006 * np.sin(k * 11 + 3.5 * w + ph[0]) * smooth(.5, -.4, D[..., 1]) + .005 * np.sin(k * 6 - 5 * np.abs(v) + ph[1]) + .012 * smooth(.10, .0, k) * smooth(-.4, .5, D[..., 1]); P = C + D * (r0 + pk + fo)[..., None]
            if tatter: P[..., 2] += smooth(.15, 0, k) * tatter * noise(np.stack([v * 6, 0 * v, 0 * v], -1), 1., sd + 2, 2)
            return P
        return s.surf(name, f, rows, cols, mat, lambda P: s.head_w(P, s.J['Head'][1] - .055), prio=prio, clear=None, wr=.0014, wrf=20., thick=.005, charts=lambda c, n: (c * 2) // n, down=np.array([0, 0, -1.]))

    def cap(s, mat, extra=None, front=64., back=100., off=.007, tilt=14., roll=.010, rows=9, cols=28, name='cap', peak=0., ear=88., wob=.003, prio=1.05, lean=0., clearr=None, thick=.004, wr=.001):
        """Knitted cap, felt cap or steel skull-cap. Angles measured from straight up."""
        C = s.J['Head'] * [0, 1, 1] + [0, .085, .005]; G = s.headfield(C, extra); sd = int(s.rng.integers(999)); t_ = np.deg2rad(tilt); ph = s.rng.uniform(0, 6.28, 2)
        def f(k, u):
            az = 2 * PI * u; f_ = np.cos(az); lim = np.deg2rad(np.where(f_ > 0, ear + (front - ear) * f_ ** 1.6 if False else ear + (front - ear) * np.clip(f_, 0, 1) ** 1.4, ear + (back - ear) * np.clip(-f_, 0, 1) ** 1.4)); a = .03 + (lim - .03) * k; D = np.stack([np.sin(a) * np.sin(az), np.cos(a), np.sin(a) * np.cos(az)], -1); r = s.headlook(G, D); w = noise(D, 3., sd, 2); r = r + off + wob * np.sin(5 * az + 6 * k + 3 * w + ph[0]) * smooth(1, .6, k) * smooth(0, .3, k) + roll * smooth(.80, .90, k) * (1 if roll else 0) + peak * np.exp(-(a / .42) ** 2) - .003 * smooth(.95, 1., k); P = C + D * r[..., None]
            P[..., 2] -= lean * np.exp(-(a / .6) ** 2); P[..., 1] -= abs(lean) * .4 * np.exp(-(a / .5) ** 2); return P
        return s.surf(name, f, rows, cols, mat, lambda P: s.head_w(P, s.J['Head'][1] - .02), True, lambda c, n: (c * 2) // n, thick, prio, None, clear=None, wr=wr, wrf=26., trimk=.5)

    def greathelm(s, mat, broken=True, name='helm', prio=1.5):
        """Bucket helm of the lord of Ashgrave; one side of it has been struck away so half a face shows."""
        C = s.J['Head'] * [0, 1, 1] + [0, .085, .008]; G = s.headfield(C); ey = s.f.eyes['l'][1]; yb, ye, yt = ey - .150, ey + .003, C[1] + .125; ys = np.r_[np.linspace(yb, ye - .007, 6), ye + .007, np.linspace(ye + .035, yt, 4), yt + .012, yt + .020, yt + .022]; rr = np.r_[np.linspace(1.10, 1.0, 6), 1., np.linspace(1.0, .93, 4), .72, .38, .01]; sd = int(s.rng.integers(999)); R_ = len(ys)
        def f(k, u):
            i = k * (R_ - 1); y = np.interp(i, np.arange(R_), ys); q = np.interp(i, np.arange(R_), rr); th = 2 * PI * u; D = np.stack([np.cos(th), np.sin(th)], -1); keel = .010 * np.exp(-((th - PI / 2) / .22) ** 2); r = 1 / np.sqrt((D[..., 0] / .112) ** 2 + (D[..., 1] / .134) ** 2); r = r * q + keel * q + .0025 * (np.abs(i - 6.5) < .8); P = np.stack([r * D[..., 0], y, C[2] + r * D[..., 1]], -1); dent = noise(P, 17., sd, 2); P = P + np.stack([D[..., 0], 0 * y, D[..., 1]], -1) * (-.007 * smooth(.25, .7, dent))[..., None]
            if broken: e = np.exp(-((th - 2.15) / .75) ** 2) * smooth(yb - .02, yb + .04, y) * smooth(yt, yt - .03, y); j = noise(np.stack([th * 3, y * 26, 0 * y], -1), 1., sd + 4, 1); P[..., 1] += e * j * .012; P[..., :3:2] += (D * (e * .012 * (j + .5))[..., None])
            return P
        def holes(P, k, u):
            th = np.arctan2(P[:, 2] - C[2], P[:, 0]) % (2 * PI); slit = (np.abs(P[:, 1] - ye) < .0072) & (np.abs(th - PI / 2) < .82) & (np.abs(th - PI / 2) > .10)
            if not broken: return slit
            j = noise(np.stack([th * 2.2, P[:, 1] * 22, 0 * th], -1), 1., sd + 9, 2); b = ((th - 2.22) / .74) ** 2 + ((P[:, 1] - (ye - .022)) / .098) ** 2 + .45 * j < 1.; return slit | (b & (th > PI / 2 + .02))
        p = s.surf(name, f, R_, 40, mat, lambda P: s.head_w(P, s.J['Head'][1] - .10), True, lambda c, n: (c * 2) // n, .005, prio, None, clear=None, wr=.0006, holes=holes, trimk=-1, ragged=(lambda P: smooth(PI / 2 + .02, PI / 2 + .20, np.arctan2(P[:, 2] - C[2], P[:, 0]) % (2 * PI))) if broken else None); th = np.arctan2(p.P[:, 2] - C[2], p.P[:, 0]) % (2 * PI)
        if broken: p.trimw = p.trimw * (((th - 2.20) / 1.02) ** 2 + ((p.P[:, 1] - (ye - .022)) / .128) ** 2 > 1)
        return p

    def sleeves(s, mat, t0=1.15, t1=1.93, off=.009, ease=1.03, name='sleeves', pin=9.):
        """Lower sleeves only (for layers whose body is hidden under something else)."""
        k = lambda P, I: ((I['al'] > .5) & (I['tl'] > t0) & (I['tl'] < t1)) | ((I['ar'] > .5) & (I['tr'] > t0) & (I['tr'] < t1)); return s.fitted(name, k, mat, off=off, ease=(ease, 1.08), sub=2, sim=dict(g=3., steps=(20, 10, 8)), pins=lambda P, d: (s.armflag(P, d['W']) < t0 + .12) | (s.armflag(P, d['W']) > pin), prio=1.)

    def mail(s, mat, sleeve=1.30, hem=.66, name='mail'):
        p = s.top(mat, sleeve=sleeve, cuff=1.06, ease=1.02, off=.013, loose=.006, name=name, g=8., bend=.02); s.gather('mailskirt', dict(mat), hem, folds=8, amp=.007, flare=.035, rows=6, cols=32, calf=.2); return p

    def cuirass(s, mat, off=.026, y1=1.40, back=True):
        k = lambda P, I: (P[:, 1] > s.waist - .035) & (P[:, 1] < y1) & (I['al'] < .28) & (I['ar'] < .28) & (I['ll'] < .5) & (I['lr'] < .5)
        def of(P): return off + .012 * np.exp(-(P[:, 0] / .05) ** 2) * (P[:, 2] > 0) * smooth(s.waist - .03, s.waist + .15, P[:, 1])
        return s.shell('cuirass', k, mat, of, 1, 8, 1.25, relax=9, thick=.007)

    def greaves(s, mat, lo=.12, hi=.50, off=.018):
        k = lambda P, I: (P[:, 1] < hi) & (P[:, 1] > lo) & (I['al'] < .4) & (I['ar'] < .4); return s.shell('greaves', k, mat, off, 1, 5, .9, relax=5)

    def vest(s, mat, off=.012, low=None, name='tabard', neck=1.47, reach=.30, g=5.): return s.top(mat, sleeve=reach, cuff=1.05, ease=1.03, off=off, loose=.0, low=low, name=name, neck=neck, pin_neck=neck - .03, g=g, steps=(26, 14, 10))

    def harness(s, mat, ring=None, w=.030):
        """Rider's harness: two shoulder straps crossing behind, a chest band and a ring to clip to the saddle."""
        a = s.belt(mat, y=1.215, w=.034, sag=.012, name='belt:chest', n=36)
        for sg, nm in ((1, 'l'), (-1, 'r')): s.strap('strap:h' + nm, [[.085 * sg, s.waist + .01, .13], [.085 * sg, 1.20, .15], [.095 * sg, 1.33, .12], [.105 * sg, 1.445, .02], [.075 * sg, 1.38, -.10], [0, 1.22, -.13], [-.07 * sg, s.waist + .01, -.10]], w, mat, n=30, off=.007, thick=.004)
        if ring: s.buckle(a, ring, .052, sc=1.0)
        return a

    def shield(s, mat, sd='l'):
        """Kite shield strapped to the forearm."""
        a, b = s.J[f'lowerarm_{sd}'], s.J[f'hand_{sd}']; ax = norm(b - a); c = a + ax * .14; up = norm(np.array([0, 1., 0]) - ax * ax[1] * 0); out = norm(np.cross(up, ax) if sd == 'l' else np.cross(ax, up)); out = out if out[2] > 0 else -out; out = norm(out + np.array([.35 if sd == 'l' else -.35, 0, 0])); sdv = norm(np.cross(up, out)); R, C_ = 13, 9; P = []
        for i in range(R):
            k = i / (R - 1); y = .34 - k * .98; hw = .245 * (np.sqrt(np.clip(1 - ((y - .10) / .245) ** 2, 0, 1)) if y > .10 else (1 - ((.10 - y) / .74) ** 1.7)) ; hw = max(hw, .006)
            for j in range(C_): v = j / (C_ - 1) * 2 - 1; P.append(c + up * (y - .05) + sdv * v * hw + out * (.085 - .055 * v * v * (hw / .245) ** 1.2 + .006 * (abs(v) < .1)))
        P = np.array(P); i = np.arange(R * C_).reshape(R, C_); A, B, D, E = i[:-1, :-1].ravel(), i[:-1, 1:].ravel(), i[1:, :-1].ravel(), i[1:, 1:].ravel(); T = np.concatenate([np.stack([A, B, E], 1), np.stack([A, E, D], 1)]); N = vn(P, T)
        if (N @ out).sum() < 0: T = T[:, ::-1]
        W = np.zeros((len(P), NJ)); W[:, IDX[f'lowerarm_{sd}']] = 1; Ph, Th, _ = loop_subdiv(P, T, [], 2); q = Piece('shield', P, T, W, mat, None, (Ph + norm(np.repeat(out[None], len(Ph), 0)) * (noise(Ph, 22., 3, 2) * .002)[:, None], Th, Ph), None, .012, .8); s.pieces.append(q); return q

    def furline(s, H, piece, n=230, L=.045, w=.030, sel=None, down=1.0, out=.16, tiles=('fu',)):
        """Real tufts over a fleece shell."""
        Q = Collider(piece.P, piece.T, np.zeros(len(piece.P)), None, .010); k = np.arange(len(Q.P)) if sel is None else np.where(sel(Q.P))[0]; r = np.sqrt(len(k) * .010 ** 2 / 1.3 / n) * .9; i = k[hr.poisson(Q.P[k], np.clip(.72 + .9 * smooth(np.quantile(Q.P[k, 1], .72), np.quantile(Q.P[k, 1], .95), Q.P[k, 1]), 0, 1.4), r, s.rng)]; P, N = Q.P[i], Q.N[i]; d = np.stack([0 * P[:, 0], -down + 0 * P[:, 0], 0 * P[:, 0]], 1); d = d - N * (d * N).sum(1, keepdims=True); d = norm(norm(d) + N * out + s.rng.normal(0, .10, d.shape)); LL = L * s.rng.uniform(.7, 1.25, len(i)); C = np.stack([P - N * .004, P + d * LL[:, None] * .55, P + (d * .92 + np.array([0, -.22, 0])) * LL[:, None]], 1); b = len(H.parts); H.add(C, np.repeat(N[:, None], 3, 1), w * s.rng.uniform(.8, 1.2, len(i)), tiles, taper=(.9, 1.), nmix=0, tilt=.07, ao0=.72); m = H.parts[-1]; j = cKDTree(piece.P).query(m['P'])[1]; m['W'] = piece.W[j]; m['N'] = norm(.25 * m['N'] + .75 * np.repeat(N, 6, 0)) if len(m['P']) == 6 * len(N) else norm(.25 * m['N'] + .75 * vn(piece.P, piece.T)[j]); return m

    # ------------------------------------------------------------------ bare skin
    def hands(s, skin, t=None, burn=0., tris=560, extra=(), gain=.92):
        for sd, i in (('l', 7), ('r', 4)):
            P, T, W, old, N, v = s.skin_piece('hand_' + sd, lambda isl, c, I, i=i: isl == i, None, tris); q = Piece('hand_' + sd, P, T, W, dict(fab='skin', skin=skin, burn=burn, gain=gain), uv=(old * [1, -1]) * 1.05, skinuv=dict(old=old, N=N), prio=1.8, edges=False); s.pieces.append(q)

    def forearms(s, skin, t0=1.1, tris=260, legs=None):
        """Bare forearms between a rolled sleeve and the hand (hand islands start at the wrist)."""
        def sel(isl, c, I): return (isl == 2) & (((I['al'] > .5) & (I['tl'] > t0)) | ((I['ar'] > .5) & (I['tr'] > t0)))
        P, T, W, old, N, v = s.skin_piece('fore', sel, None, tris * 2)
        for sd, sg in (('l', 1), ('r', -1)):
            k = (P[T].mean(1)[:, 0] * sg > 0); u, inv = np.unique(T[k], return_inverse=True); s.pieces.append(Piece('fore:' + sd, P[u], inv.reshape(-1, 3), W[u], dict(fab='skin', skin=skin), uv=(old[u] * [1, -1]) * 1.75, skinuv=dict(old=old[u], N=N[u]), prio=1.0, edges=False))

    def gloves(s, mat, tris=420):
        for sd, i in (('l', 7), ('r', 4)):
            P, T, W, old, N, v = s.skin_piece('glove_' + sd, lambda isl, c, I, i=i: isl == i, None, tris); q = Piece('glove_' + sd, P + N * .0022, T, W, mat, uv=(old * [1, -1]) * 1.05, skinuv=dict(old=old, N=N), prio=1.1, edges=False); s.pieces.append(q)
