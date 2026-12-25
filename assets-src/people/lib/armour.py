"""Plate armour. Unlike the cloth, nothing here is draped: every plate is a smooth surface turned round a limb or the trunk,
standing off whatever is already worn there, with rolled edges, overlapping lames and proper joints. Left and right are cut
from the same pattern. Pieces whose name starts with `xhelm` go into their own mesh so the helm can come off."""
from dress import *


def solid_w(*js):
    def f(P):
        W = np.zeros((len(P), NJ))
        for b, w in js: W[:, IDX[b]] = w
        return W
    return f


def pro(*st):
    """stations (s, dr): a profile along the plate, sharp where two stations share an s"""
    a = np.array(st, float); return a[:, 0], a[:, 1]


def lames(n, a=0., b=1., h=.0055, lip=.0016, first=0.):
    """n overlapping bands between a and b; each stands proud at its lower edge and the next starts underneath it"""
    out = []; L = (b - a) / n
    for i in range(n): s0, s1 = a + i * L, a + (i + 1) * L; out += [(s0 + 1e-4, first if i == 0 else 0.), (s0 + L * .80, h * .7), (s1 - L * .06, h + lip), (s1, h)]
    return out


SEG = dict(ua=('upperarm', 'lowerarm'), la=('lowerarm', 'hand'), th=('thigh', 'calf'), ca=('calf', 'foot'))
g1 = lambda x, w: np.exp(-(x / w) ** 2)
wrap = lambda a: (a + PI) % (2 * PI) - PI


class Smith:
    # ------------------------------------------------------------------ measuring
    def axes(s, sd, seg):
        A, B = (s.J[f'{n}_{sd}'] for n in SEG[seg]); L = np.linalg.norm(B - A); d = (B - A) / L; e2 = norm(A3(0, 0, 1) - d * d[2]); e1 = np.cross(e2, d); e1 = e1 * np.sign(e1[0] * (1 if sd == 'l' else -1)); return A, d, L, e1, e2

    def girth(s, seg, t0=-.25, t1=1.25, nt=36, na=48, rmax=None, any_=False):
        """outline of what is worn round a limb, both sides measured together: r(t, a), a = 0 outward, 90 deg = front"""
        key = (seg, any_, len(s.col.P)); c = s.__dict__.setdefault('_girth', {})
        if key in c: return c[key]
        rmax = rmax or (.105 if seg in ('ua', 'la') else .150); ts = np.linspace(t0, t1, nt); R = np.full((nt, na), np.nan); T_, A_, R_ = [], [], []
        for sd, sg in (('l', 1), ('r', -1)):
            A, d, L, e1, e2 = s.axes(sd, seg); arm = seg in ('ua', 'la'); k = (s.col.P[:, 0] * sg > 0) & ((s.col.F > .02) if arm and not any_ else np.ones(len(s.col.P), bool) if any_ else s.col.F <= 0); Q = s.col.P[k] - A; t = Q @ d / L; v = Q - np.outer(Q @ d, d); r = np.linalg.norm(v, axis=1); m = (r < rmax) & (t > t0 - .05) & (t < t1 + .05); T_.append(t[m]); R_.append(r[m]); A_.append(np.arctan2(v[m] @ e2, v[m] @ e1))
        T_, A_, R_ = map(np.concatenate, (T_, A_, R_)); o = np.argsort(T_); T_, A_, R_ = T_[o], A_[o], R_[o]; aa = np.arange(na) / na * 2 * PI; dt = (t1 - t0) / nt
        for i, t in enumerate(ts):
            i0, i1 = np.searchsorted(T_, [t - dt, t + dt]); a, r = A_[i0:i1], R_[i0:i1]
            for j, b in enumerate(aa):
                m = np.abs(wrap(a - b)) < .16
                if m.sum() > 1: R[i, j] = np.percentile(r[m], 92)
        ix = ndi.distance_transform_edt(~np.isfinite(R), return_distances=False, return_indices=True); R = R[tuple(ix)]; R = np.maximum(ndi.gaussian_filter(R, (1.4, 2.), mode=('nearest', 'wrap')), ndi.gaussian_filter(R, (.6, .9), mode=('nearest', 'wrap')) - .003); c[key] = (R, t0, t1); return c[key]

    def rad(s, G, t, a): R, t0, t1 = G; return s.look(R, (np.clip(t, t0, t1) - t0) / (t1 - t0) * (len(R) - 1), a % (2 * PI))

    def turned(s, name, f, prof, cols, mat, W, closed=False, prio=1.1, thick=.004, chart=None):
        """f(st, u, dr) -> P with st, dr read off the profile"""
        S_, D = prof; n = len(S_); i_ = np.arange(n); g = lambda k, u: f(np.interp(k * (n - 1), i_, S_), u, np.interp(k * (n - 1), i_, D))
        return s.surf(name, g, n, cols, mat, W, closed, chart or ((lambda c, m: (c * 2) // m) if closed else None), thick, prio, None, clear=None, wr=0, trimk=-1)

    # ------------------------------------------------------------------ limbs
    def tube(s, name, seg, t0, t1, mat, off=.008, prof=None, arc=None, cols=16, shape=None, W=None, sides='lr', prio=1.1, G=None):
        """plate round a limb. arc = (centre, half width) in radians for an open plate, None for one that closes"""
        prof = prof or pro((0, .005), (.02, .006), (.06, .001), (.5, .001), (.94, .001), (.98, .006), (1, .005)); G = G or s.girth(seg)
        for sd in sides:
            A, d, L, e1, e2 = s.axes(sd, seg)
            def f(st, u, dr):
                a = u * 2 * PI if arc is None else arc[0] + (u * 2 - 1) * (arc[1](st) if callable(arc[1]) else arc[1]); t = t0 + (t1 - t0) * st; r = s.rad(G, t, a) + off + dr + (shape(st, a) if shape else 0); return A + d * (t * L)[..., None] + (r * np.cos(a))[..., None] * e1 + (r * np.sin(a))[..., None] * e2
            s.turned(f'{name}:{sd}', f, prof, cols, mat, (W(sd) if W else solid_w((f'{SEG[seg][0]}_{sd}', 1.))), arc is None, prio)

    def cop(s, name, up, lo, mat, half=.058, off=.007, dome=.015, wing=.050, cols=15, sides='lr', prio=1.2, front=None, w=.86, fan=1.25):
        """elbow or knee: a cup over the point of the joint, drawn in above and below, with a fan that wraps the outer side"""
        g0, g1_ = s.girth(up), s.girth(lo); ring = np.arange(48) / 48 * 2 * PI
        for sd in sides:
            A, d0, L0, _, _ = s.axes(sd, up); E, d1, L1, o1, f1 = s.axes(sd, lo); ax = norm(d0 + d1); tip = norm(d0 - d1) if front is None else norm(front - ax * (ax @ front)); sg = 1 if sd == 'l' else -1; out = np.cross(ax, tip); out = out * np.sign(out[0] * sg); rb = max(np.percentile(s.rad(g0, np.full(48, .97), ring), 62), np.percentile(s.rad(g1_, np.full(48, .05), ring), 62)); W = solid_w((f'{SEG[up][0]}_{sd}', 1 - w), (f'{SEG[lo][0]}_{sd}', w))
            P_ = pro((-1, .0035), (-.95, .0055), (-.84, .0), (-.55, .005), (-.25, .0115), (0, .0145), (.25, .0115), (.55, .005), (.84, .0), (.95, .0055), (1, .0035))
            def f(st, u, dr): a = (u * 2 - 1) * (1.95 - .62 * np.abs(st) ** 1.6); q = 1 - np.sqrt(np.clip(1 - (st * .70) ** 2, 0, 1)); fr = .35 + .65 * g1(a, .95); r = rb + off + (dr if dome is None else np.where(np.abs(st) > .8, dr, dr * dome / .0145 * fr)) + dome * .55 * g1(a, .34) * (1 - st ** 2) - .020 * q; return E + ax * (st * half)[..., None] + (r * np.cos(a))[..., None] * tip + (r * np.sin(a))[..., None] * out
            s.turned(f'{name}:{sd}', f, P_, cols, mat, W, False, prio)
            if wing:
                R0 = rb + off + .0045; Pw = pro((.02, .0075), (.35, .0068), (.60, .0025), (.78, .0030), (.90, .0060), (1, .0045))
                def h(st, u, dr): t = u * 2 * PI; R = wing * (1 + .10 * np.cos(2 * t) - .22 * g1(wrap(t - PI), .42)); x = st * R * np.cos(t); y = st * R * np.sin(t) * .92; rib = .0015 * np.cos(t * 9) * smooth(.3, .9, st); a = fan + .92 * x / R0 * .82; r = R0 + dr + rib + .004 * smooth(.5, 1, st) * np.cos(t); return E + ax * y[..., None] + (r * np.cos(a))[..., None] * tip + (r * np.sin(a))[..., None] * out
                s.turned(f'{name}fan:{sd}', h, Pw, 14, mat, W, True, prio, chart=lambda c, m: c * 0)

    def shoulders(s, mat, reach=.62, n=3, sides='lr', big=1., haute=0., prio=1.25, off=.013):
        """pauldrons: a dome that runs from beside the neck over the point of the shoulder, then lames down the arm"""
        G = s.girth('ua', -.42, .8, 40, 48, .135, True); a_, b_ = -.33, reach
        dk = (.30 - a_) / (b_ - a_); P_ = pro(*([(0, .002), (.02, .006), (.07, .001), (dk * .35, .006), (dk * .62, .010), (dk * .86, .010), (dk * .97, .0085), (dk, .007)] + lames(n, dk, 1., .006)))
        for sd in sides:
            A, d, L, e1, e2 = s.axes(sd, 'ua')
            def f(st, u, dr):
                t = a_ + (b_ - a_) * st; hw = np.interp(st, [0, dk * .5, dk, 1], [1.62, 1.92, 1.80, 1.62]) * big; a = (u * 2 - 1) * np.minimum(hw, 2.25) + .10 * smooth(dk, 0, st); r = s.rad(G, t, a) + off * np.interp(st, [0, dk * .4, dk, 1], [.35, 1.05, 1.25, .8]) + dr + haute * g1((st - dk * .30) / dk, .085) * g1(a - .15, .75); r = r + .006 * g1(wrap(a) / .10, 1.) * smooth(0, .2, st) * smooth(1, .7, st); return A + d * (t * L)[..., None] + (r * np.cos(a))[..., None] * e1 + (r * np.sin(a))[..., None] * e2
            def W(P, sd=sd, A=A, d=d, L=L): t = (P - A) @ d / L; w = .30 + .62 * smooth(-.30, .42, t); R = np.zeros((len(P), NJ)); R[:, IDX[f'upperarm_{sd}']] = w; R[:, IDX[f'clavicle_{sd}']] = 1 - w; return R
            s.turned(f'pauldron:{sd}', f, P_, 17, mat, W, False, prio)

    # ------------------------------------------------------------------ trunk
    def trunk(s, ys, grow=0.):
        k = ('trunk', round(ys[0], 3), round(ys[-1], 3), len(s.col.P)); c = s.__dict__.setdefault('_girth', {})
        if k not in c:
            col, s.col = s.col, Collider(s.X, s.f.TB, s.armflag(s.X, s.W)); R = s.polar(ys, 64, F=0., xmax=.215, cz=0.); s.col = col; R = np.maximum(ndi.gaussian_filter(R, (4.5, 5.), mode=('nearest', 'wrap')) + .002, ndi.gaussian_filter(R, (1.2, 1.5), mode=('nearest', 'wrap')) - .010); c[k] = .5 * R + .5 * R[:, (32 - np.arange(64)) % 64]  # left and right cut alike
        return c[k]

    def mailshirt(s, mat, sleeve, **k):
        """mail with only its sleeves and neck to show: the part under the plates is pressed flat by `press` and does not push them out"""
        n = len(s.col.P); s.top(mat, sleeve=sleeve, name='mail', **dict(dict(off=.010, loose=.0, cuff=1.03, ease=1.0), **k)); m = np.ones(len(s.col.P), bool); m[n:] = ~((s.col.F[n:] <= 0) & (s.col.P[n:, 1] < 1.43)); s.col = s.col.sub(m)

    def press(s, gap=.007, names=('mail', 'sleeves')):
        R0 = [q for q in s.pieces if q.name in ('breastplate', 'backplate')]; Q = np.concatenate([q.hi[0] for q in R0]); a, y = np.arctan2(Q[:, 2], Q[:, 0]), Q[:, 1]; kd = cKDTree(np.stack([a * .15, y], 1)); r = np.hypot(Q[:, 0], Q[:, 2])
        def mv(P, W): d, i = kd.query(np.stack([np.arctan2(P[:, 2], P[:, 0]) * .15, P[:, 1]], 1), k=4); lim = r[i].min(1) - gap; q = np.hypot(P[:, 0], P[:, 2]); k = np.where((d[:, 0] < .02) & (q < .24), np.minimum(1, lim / np.maximum(q, 1e-3)), 1.); k = np.where(W > .45, 1 - (1 - k) * .4 * smooth(.62, .45, W), k); return P * np.stack([k, 1 + 0 * k, k], 1)
        for q in s.pieces:
            if q.name in names: al = np.clip(sum(q.W[:, i] for n, i in IDX.items() if n[:-2] in ('upperarm', 'lowerarm', 'hand')), 0, 1); hw = al[cKDTree(q.P).query(q.hi[0])[1]]; q.P = mv(q.P, al); q.hi = (mv(q.hi[0], hw), *q.hi[1:])

    def breast(s, mat, y0=1.418, y1=None, off=.015, front=True, flutes=0, prio=1.5, globe=.015, waistlip=.012):
        y1 = s.waist - .030 if y1 is None else y1; ys = np.linspace(1.47, y1 - .04, 40); R = s.trunk(ys); c = PI / 2 if front else 3 * PI / 2
        P_ = pro((0, .004), (.018, .007), (.05, .0), (.14, .0), (.24, .0), (.36, .0), (.48, .0), (.60, .0), (.72, .0), (.83, .0), (.91, .0), (.945, .001), (.975, waistlip * .55), (1, waistlip))
        def f(st, u, dr):
            v = u * 2 - 1; hw = np.interp(st, [0, .10, .22, .34, .44, 1], [.86, .90, 1.02, 1.28, 1.56, 1.60] if front else [.90, .94, 1.04, 1.26, 1.54, 1.60]); a = c + v * hw; yt = y0 + (.030 if front else .042) * v * v; y = yt + (y1 - yt) * st + (-.022 * (1 - v * v) if front else 0) * smooth(.75, 1., st); r = s.look(R, (ys[0] - y) / (ys[0] - ys[-1]) * 39, a) + off + dr
            r = r + globe * np.sin(PI * np.clip(st * .93 + .07, 0, 1)) ** 1.2 * np.cos(np.clip(v * hw, -PI / 2, PI / 2)) ** .7 + (.0085 * g1(v * hw, .13) * smooth(.02, .30, st) * smooth(1.02, .85, st) if front else -.004 * g1(v * hw, .12))
            r = r + .0065 * (smooth(.90, 1., np.abs(v)) * smooth(.46, .36, st))  # turned edge at the armhole
            if flutes: r = r + .0021 * np.abs(np.sin(v * hw * flutes)) ** .6 * smooth(.30, .62, st) * smooth(.94, .86, st) * smooth(.16, .30, np.abs(v * hw))
            return np.stack([r * np.cos(a), y, r * np.sin(a)], -1)
        def W(P): k = smooth(1.12, 1.30, P[:, 1]); W = np.zeros((len(P), NJ)); W[:, IDX['spine_03']] = .25 + .75 * k; W[:, IDX['spine_02']] = (1 - k) * .75; return W
        return s.turned('breastplate' if front else 'backplate', f, P_, 21, mat, W, False, prio)

    def fauld(s, mat, n=3, y0=None, drop=.115, off=.009, prio=1.2):
        """hooped skirt of plates below the waist, cut higher in front and behind for the saddle"""
        y0 = s.waist - .012 if y0 is None else y0; ys = np.linspace(y0 + .03, y0 - drop - .04, 24); R = s.polar(ys, 64, F=0., xmax=.26); R = .5 * R + .5 * R[:, (32 - np.arange(64)) % 64]
        for i in range(1, 24): R[i] = np.maximum(R[i], R[i - 1] * .995)
        def f(st, u, dr): a = u * 2 * PI; y = y0 - (drop - .030 * g1(wrap(a - PI / 2), .75) - .045 * g1(wrap(a - 1.5 * PI), .8)) * st; r = s.look(R, (ys[0] - y) / (ys[0] - ys[-1]) * 23, a) + off + .010 * st + dr; return np.stack([r * np.cos(a), y, r * np.sin(a)], -1)
        def W(P): W = s.skirt_weights(P, 0., .06, .42); return W
        return s.turned('fauld', f, pro(*lames(n, 0, 1, .006)), 30, mat, W, True, prio)

    def tassets(s, mat, n=4, length=.215, half=.47, centre=.90, off=.012, prio=1.2, point=.035):
        """plates hung from the fauld over each thigh"""
        y0 = s.waist - .105; ys = np.linspace(y0 + .04, y0 - length - .06, 24); R = s.polar(ys, 64, F=0., xmax=.33); R = .5 * R + .5 * R[:, (32 - np.arange(64)) % 64]
        for i in range(1, 24): R[i] = np.maximum(R[i], R[i - 1] * .992)
        R = ndi.gaussian_filter(R, (1.5, 1.5), mode=('nearest', 'wrap'))
        for sd, c in (('l', centre), ('r', PI - centre)):
            def f(st, u, dr): v = u * 2 - 1; a = c + v * half * (1 - .10 * st); y = y0 - (length + point * (1 - v * v)) * st; r = s.look(R, (ys[0] - y) / (ys[0] - ys[-1]) * 23, a) + off + .002 * st + dr + .005 * g1(v, .10) - .010 * v * v; return np.stack([r * np.cos(a), y, r * np.sin(a)], -1)
            s.turned(f'tasset:{sd}', f, pro(*lames(n, 0, 1, .0055, first=.003)), 11, mat, lambda P: s.skirt_weights(P, 0., .02, 1.), False, prio)

    def gorget(s, mat, top=1.516, low=1.428, off=.009, prio=1.2):
        ys = np.linspace(top + .02, low - .03, 30); R = s.polar(ys, 64, F=.45, xmax=.150, cz=.012); R = np.maximum(ndi.gaussian_filter(R, (1.6, 2.4), mode=('nearest', 'wrap')), ndi.gaussian_filter(R, (.8, 1.), mode=('nearest', 'wrap')) - .003); R = .5 * R + .5 * R[:, (32 - np.arange(64)) % 64]
        def f(st, u, dr): a = u * 2 * PI; fr = np.sin(a); y = top - .010 * np.clip(fr, 0, 1) - (top - low) * st - (.040 * np.clip(fr, 0, 1) ** 3 + .010 * np.clip(-fr, 0, 1)) * smooth(.35, 1, st); r = s.look(R, (ys[0] - y) / (ys[0] - ys[-1]) * 29, a); r = np.maximum(r, .066) + off + dr; return np.stack([r * np.cos(a), y, .012 + r * np.sin(a)], -1)
        def W(P): k = smooth(1.452, 1.515, P[:, 1]) * .55; W = np.zeros((len(P), NJ)); W[:, IDX['neck_01']] = k; W[:, IDX['spine_03']] = 1 - k; return W
        return s.turned('gorget', f, pro((0, .007), (.05, .009), (.12, .002), (.30, .002), (.36, .007), (.38, .006), (.381, .000), (.58, .003), (.80, .004), (.92, .004), (.97, .009), (1, .007)), 28, mat, W, True, prio)

    # ------------------------------------------------------------------ hands and feet
    def gauntlets(s, mat, prio=1.3, cuff=(.60, 1.06), flare=.030):
        """bell cuff, plate over the back of the hand, knuckle roll and two rows of finger plates over a glove"""
        G = s.girth('la'); X, wt = s.X[:13380], s.W[:13380]
        for sd in 'lr':
            A, d, L, e1, e2 = s.axes(sd, 'la')
            def f(st, u, dr): a = u * 2 * PI; t = cuff[1] + (cuff[0] - cuff[1]) * st; r = s.rad(G, np.minimum(t, .98), a) + .008 + dr + flare * st ** 1.7; return A + d * (t * L)[..., None] + (r * np.cos(a))[..., None] * e1 + (r * np.sin(a))[..., None] * e2
            s.turned(f'cuff:{sd}', f, pro((0, .003), (.05, .005), (.12, .001), (.45, .0), (.80, .0), (.93, .002), (.97, .005), (1, .003)), 16, mat, solid_w((f'lowerarm_{sd}', 1.)), True, prio)
            o = s.J[f'hand_{sd}']; K = [s.J[f'{n}_01_{sd}'] for n in ('index', 'middle', 'ring', 'pinky')]; ac = norm(K[0] - K[3]); fw = norm(np.mean(K, 0) - o); pn = norm(np.cross(fw, ac)); curl = s.J[f'middle_03_{sd}'] - K[1]; bk = -pn if pn @ curl > 0 else pn; ac = norm(np.cross(bk, fw)) * np.sign(np.cross(bk, fw) @ ac); hw = wt[:, IDX[f'hand_{sd}']] + sum(wt[:, IDX[f'{n}_01_{sd}']] for n in ('index', 'middle', 'ring', 'pinky')); Q = X[(hw > .3)] - o; q2 = np.stack([Q @ fw, Q @ ac], 1); qh = Q @ bk; LL = np.linalg.norm(np.mean(K, 0) - o); kd = cKDTree(q2); mid = np.mean([(k - o) @ ac for k in K])
            gx, gy = np.linspace(-.01, LL + .03, 16), np.linspace(-.055, .055, 17); H = np.array([[max([qh[i] for i in kd.query_ball_point([x, y + mid], .010)] or [np.nan]) for y in gy] for x in gx]); ix = ndi.distance_transform_edt(~np.isfinite(H), return_distances=False, return_indices=True); H = ndi.gaussian_filter(H[tuple(ix)], 1.2)
            def g(st, u, dr): x = (.004 + (LL + .014) * st); v = u * 2 - 1; y = v * (.036 + .008 * st); h = ndi.map_coordinates(H, [(x + .01) / (LL + .04) * 15, (y + .055) / .110 * 16], order=1, mode='nearest') + .0065 + dr - .004 * v ** 4; return o + fw * x[..., None] + ac * (y + mid)[..., None] + bk * h[..., None]
            s.turned(f'handplate:{sd}', g, pro((0, .003), (.06, .004), (.30, .0045), (.301, .0005), (.62, .0045), (.621, .0005), (.80, .001), (.88, .006), (.95, .007), (1, .003)), 9, mat, solid_w((f'hand_{sd}', 1.)), False, prio * 1.15)
            for n in ('index', 'middle', 'ring', 'pinky'):
                for q in (1, 2):
                    a, b = s.J[f'{n}_0{q}_{sd}'], s.J[f'{n}_0{q + 1}_{sd}']; dd = norm(b - a); l = np.linalg.norm(b - a); n1 = norm(bk - dd * (bk @ dd)); n2 = np.cross(dd, n1); r0 = (.0118 if n != 'pinky' else .0102) - .0008 * (q - 1)
                    s.turned(f'fing:{n}{q}{sd}', lambda st, u, dr, a=a, dd=dd, l=l, n1=n1, n2=n2, r0=r0: a + dd * ((.10 + .84 * st) * l)[..., None] + ((r0 + dr) * np.cos((u * 2 - 1) * 1.45))[..., None] * n1 + ((r0 + dr) * np.sin((u * 2 - 1) * 1.45))[..., None] * n2, pro((0, .0022), (.4, .0008), (1, .0014)), 5, mat, solid_w((f'{n}_0{q}_{sd}', 1.)), False, prio, .002)

    # ------------------------------------------------------------------ helms (own mesh)
    def headw(s): return solid_w(('Head', 1.))

    def barbute(s, mat, brass=None, prio=1.5):
        """Open-faced steel helm: a T-shaped opening for eyes and breath, a ridge from brow to nape, a band and a nasal."""
        ey = s.f.eyes['l'][1]; C = s.J['Head'] * [0, 1, 1] + [0, .083, .006]; yb, yt = ey - .152, C[1] + .126; cy = C[1] - .002
        # y, radius factor, half-angle of the opening
        S = np.array([(yb - .004, 1.055, .66), (yb + .004, 1.065, .62), (yb + .016, 1.030, .54), (ey - .100, .985, .42), (ey - .070, .972, .35), (ey - .046, .972, .33), (ey - .034, .974, .40), (ey - .025, .976, .66), (ey - .014, .978, .90), (ey + .004, .980, .95), (ey + .016, .984, .78), (ey + .022, .988, .34), (ey + .0245, .989, .02), (ey + .030, 1.012, .012), (ey + .050, 1.010, .010), (ey + .053, .982, .010)] + [(cy + (yt - cy) * np.sin(q), .978 * np.cos(q) ** .92 + 1e-3, .010) for q in np.linspace(.12, PI / 2 - .02, 8)])
        n = len(S); i_ = np.arange(n)
        def f(k, u):
            y, q, op = (np.interp(k * (n - 1), i_, S[:, j]) for j in range(3)); az = op + (2 * PI - 2 * op) * u; D0, D2 = np.sin(az), np.cos(az); bk = np.clip(-D2, 0, 1); r = q / np.sqrt((D0 / .1035) ** 2 + (D2 / np.where(D2 > 0, .122, .128)) ** 2); hi = smooth(ey + .02, ey + .06, y); r = r + hi * .010 * (g1(wrap(az), .055) + g1(wrap(az - PI), .07)) * np.clip(q * 1.6, 0, 1); r = r + .016 * bk ** 2 * smooth(ey - .06, yb, y); y = y - .020 * bk * smooth(ey - .06, yb, y); return np.stack([r * D0, y, C[2] + r * D2], -1)
        p = s.surf('xhelm:skull', f, n, 41, mat, s.headw(), False, lambda c, m: (c * 2) // m, .0045, prio, None, clear=None, wr=0, trimk=-1)
        front = lambda y, a: f(np.interp(y, S[:n - 8, 0], i_[:n - 8]) / (n - 1), np.full_like(y, 0) + .5 * 0)  # not used beyond the brow
        z0 = C[2] + .122 * .989
        def nas(k, u): v = u * 2 - 1; y = ey + .049 - .092 * k; w = np.interp(k, [0, .18, .36, .66, .88, 1], [.0260, .0200, .0100, .0098, .0145, .0070]); return np.stack([v * w, y + .003 * (1 - v * v) * smooth(.8, 1, k) * -1, z0 + .0072 + .0035 * smooth(.3, 1, k) - .0050 * v * v - 3.6 * (v * w) ** 2 + .0025 * g1(v, .25)], -1)
        s.surf('xhelm:nasal', nas, 9, 5, mat, s.headw(), False, None, .0045, prio, None, clear=None, wr=0, trimk=-1)
        return p

    def armet(s, mat, horn, prio=1.4):
        """Closed helm of the fine harness: pointed visor, narrow sight, and swept horns after the dragon it rides with."""
        ey = s.f.eyes['l'][1]; C = s.J['Head'] * [0, 1, 1] + [0, .083, .004]; yb, yt = ey - .150, C[1] + .128; cy = C[1] - .002; ea = 1.20
        S = np.array([(yb + .000, 1.050, ea - .16), (yb + .006, 1.060, ea - .15), (yb + .016, 1.020, ea - .12), (yb + .034, .995, ea - .06), (ey - .085, .99, ea), (ey - .040, .985, ea), (ey, .985, ea), (ey + .030, .985, ea), (ey + .046, .987, ea - .10), (ey + .054, .988, ea - .45), (ey + .058, .988, .30), (ey + .0595, .988, .02), (ey + .064, .986, .008)] + [(cy + (yt - cy) * np.sin(q), .982 * np.cos(q) ** .92 + 1e-3, .006) for q in np.linspace(.30, PI / 2 - .02, 8)]); n = len(S); i_ = np.arange(n)
        def shell(y, q, az, comb=1.): D0, D2 = np.sin(az), np.cos(az); bk = np.clip(-D2, 0, 1); r = q / np.sqrt((D0 / .1045) ** 2 + (D2 / np.where(D2 > 0, .124, .130)) ** 2); return r, D0, D2, bk
        def f(k, u):
            y, q, op = (np.interp(k * (n - 1), i_, S[:, j]) for j in range(3)); az = op + (2 * PI - 2 * op) * u; r, D0, D2, bk = shell(y, q, az); hi = smooth(ey + .03, ey + .08, y); r = r + hi * (.026 * g1(wrap(az - PI), .050) + .020 * g1(wrap(az), .050)) * np.clip(q * 1.8, 0, 1) + .003 * np.abs(np.sin(wrap(az - PI) * 5)) ** .5 * hi * bk * smooth(.1, .5, q); r = r + .012 * bk ** 2 * smooth(ey - .06, yb, y); y = y + .016 * bk * smooth(ey - .06, yb, y); return np.stack([r * D0, y, C[2] + r * D2], -1)
        s.surf('xhelm:skull', f, n, 37, mat, s.headw(), False, lambda c, m: (c * 2) // m, .0045, prio, None, clear=None, wr=0, trimk=-1)
        sl = ey + .001  # the sight
        for nm, V in (('lo', [(yb + .004, 1.03, .004, .0), (yb + .012, 1.045, .006, .1), (yb + .030, 1.03, .003, .42), (ey - .092, 1.03, .003, .72), (ey - .066, 1.03, .003, .95), (ey - .042, 1.03, .003, 1.), (ey - .024, 1.03, .003, .86), (ey - .013, 1.032, .005, .66), (sl - .0075, 1.04, .006, .56), (sl - .0055, 1.045, .006, .55)]), ('up', [(sl + .0055, 1.05, .006, .52), (sl + .0075, 1.045, .006, .50), (sl + .016, 1.03, .003, .38), (ey + .034, 1.025, .003, .24), (ey + .050, 1.025, .003, .12), (ey + .064, 1.02, .004, .05), (ey + .070, 1.02, .002, .0)])):
            V = np.array(V); m = len(V); j_ = np.arange(m)
            def g(k, u, V=V, m=m, j_=j_, nm=nm):
                y, q, e, sn = (np.interp(k * (m - 1), j_, V[:, j]) for j in range(4)); v = u * 2 - 1; hw = 1.34 - (.42 * smooth(ey + .046, ey + .072, y) if nm == 'up' else .16 * smooth(ey - .06, yb, y)); az = v * hw; r, D0, D2, _ = shell(y, q, az); r = r + e + .078 * sn * (.62 * g1(az, .26) + .38 * g1(az, .66)) + .0045 * g1(np.abs(az) - .55, .07) * sn; sw = .013 * smooth(.10, 1.15, np.abs(az)); y = y - (.016 * g1(az, .45) * sn if nm == 'lo' else 0) + (sw * smooth(ey - .040, ey - .008, y) if nm == 'lo' else sw * smooth(ey + .062, ey + .020, y) - .006 * g1(az, .20) * smooth(ey + .05, ey + .01, y)); return np.stack([r * D0, y, C[2] + r * D2], -1)
            s.surf('xhelm:visor' + nm, g, m, 25, mat, s.headw(), False, None, .0045, prio * 1.15, None, clear=None, wr=0, trimk=-1)
        for sg in (1, -1):
            c = np.array([sg * .1115, ey + .008, C[2] + .012]); s.surf(f'xhelm:pivot{sg}', lambda k, u: c + np.stack([sg * (.0085 - .006 * k ** 3), .0165 * k * np.sin(u * 2 * PI) * (1 + .07 * np.cos(u * 12 * PI)), .0165 * k * np.cos(u * 2 * PI) * (1 + .07 * np.cos(u * 12 * PI))], -1), 4, 12, horn, s.headw(), True, lambda c_, m_: c_ * 0, 0, 1., None, clear=None, wr=0, trimk=2)
            for j, (st, L, w0, ri, bkx) in enumerate(((A3(.082, .062, .012), .235, .0190, .070, .022), (A3(.098, .014, -.030), .135, .0130, .024, .026))):  # two horns a side
                p0 = np.array([sg * st[0], ey + st[1], C[2] + st[2]])
                def hf(k, u, p0=p0, L=L, w0=w0, ri=ri, bkx=bkx, sg=sg): c_ = p0 + np.stack([sg * (bkx * np.sin(PI * .75 * k) - .010), ri * (k ** 1.15) - .030 * np.sin(PI * k) * (ri > .03), -L * k + 0 * k], -1); a = u * 2 * PI; w = w0 * (1 - k) ** .72 + .0012; rg = 1 + .06 * np.sin(k * 70) * smooth(.9, .3, k); return c_ + np.stack([w * rg * .80 * np.cos(a), w * rg * np.sin(a), 0 * a], -1)
                s.surf(f'xhelm:horn{sg}{j}', hf, 9, 8, horn, s.headw(), True, lambda c_, m_: (c_ * 2) // m_, 0, 1., None, clear=None, wr=0, trimk=2)


for k_, v_ in list(vars(Smith).items()):
    if callable(v_) and not k_.startswith('__'): setattr(Dress, k_, v_)


# ---------------------------------------------------------------------- the rider's device, painted from where a texel sits on the body
def device(P2, r=.105, wob=None):
    """The Hollow: a cracked shell of a moon, open on one side, with splinters coming away. P2 in metres from the middle, +y up."""
    x, y = P2[..., 0], P2[..., 1]; Q3 = np.stack([x, y, 0 * x], -1) * .105 / r; n1, n2 = noise(Q3, 26., 3, 2), noise(Q3, 95., 4, 2); q = np.hypot(x, y) + r * (.030 * n1 + .016 * n2); a = np.arctan2(y, x); e = .0022; A0 = .95; da = wrap(a - A0); th = r * (.175 - .105 * smooth(1.9, .25, np.abs(da))); ring = smooth(th + e, th, np.abs(q - r * .80)) * smooth(.20, .30, np.abs(da) + .10 * n2)
    out = ring
    for b, w0, L0, L1, sd in ((A0 + 2.05, .0050, .56, 1.02, 1), (A0 - 2.5, .0042, .60, 1.02, -1), (A0 + 3.0, .0036, .58, .96, 1), (A0 - 1.25, .0034, .62, .98, -1)):  # cracks, thin and crooked
        z = x * np.cos(b) + y * np.sin(b); w = -x * np.sin(b) + y * np.cos(b) - sd * .055 * r * (np.abs(((z / r * 4.2) % 1) - .5) * 4 - 1); out = out * (1 - smooth(w0 * r / .105, w0 * .4 * r / .105, np.abs(w)) * smooth(L0 * r - e, L0 * r + e, z))
    for z0, w0, lz, lw, sk in ((1.00, .02, .19, .085, .5), (1.27, -.17, .14, .060, -.7), (1.33, .15, .11, .040, .9), (1.58, -.02, .10, .036, .3), (.74, -.10, .12, .050, -.4)):  # splinters
        z = (x * np.cos(A0) + y * np.sin(A0)) / r - z0; w = (-x * np.sin(A0) + y * np.cos(A0)) / r - w0; w = w - sk * z * .45; k = np.clip((z / lz + 1) / 2, 0, 1); hw = lw * np.where(k < .3, k / .3, (1 - k) / .7); out = np.maximum(out, smooth(.02, -.005, np.abs(w) - hw) * (np.abs(z) < lz))
    return np.clip(out, 0, 1)


def badge(c, r, col, back=False, relief=.0004, metal=0., rough=None, tear=.35):
    """a `post` painter: puts the device on cloth or steel at c = (x, y)"""
    cl = srgb2lin(np.array(col, float) / 255)
    def f(A, h, ro, me, R):
        P = R['P']; side = (P[..., 2] < 0) if back else (P[..., 2] > 0); q = np.stack([(P[..., 0] - c[0]) * (-1 if back else 1), P[..., 1] - c[1]], -1); m = device(q, r) * side; worn = 1 - tear * smooth(.0, .5, noise(P, 34., 5, 3)); k = m * worn; A = A * (1 - k[..., None]) + cl * (.8 + .4 * np.clip(noise(P, 90., 8, 2), -1, 1))[..., None] ** 1. * k[..., None]; h = h + relief * m; me = me * (1 - k) + metal * k
        if rough is not None: ro = ro * (1 - k) + rough * k
        return A, h, ro, me
    return f


def breaths(yc, C, side=1., n=6):
    """slots cut in a visor: painted almost black, sunk"""
    def f(A, h, ro, me, R):
        P = R['P']; az = np.arctan2(P[..., 0], P[..., 2] - C) ; y = P[..., 1]; k = 0 * y
        for sg in (1, -1):
            for i in range(n): a0 = sg * (.26 + .105 * i); d = np.hypot((az - a0) * .125, np.maximum(np.abs(y - (yc + .004 * i)) - (.0165 - .0018 * i), 0)); k = np.maximum(k, smooth(.0034, .0022, d))
        return A * (1 - .97 * k[..., None]), h - k * .0016, ro * (1 - k) + .9 * k, me * (1 - k)
    return f


def both(*fs):
    def f(A, h, ro, me, R):
        for g in fs: A, h, ro, me = g(A, h, ro, me, R)
        return A, h, ro, me
    return f
