"""Face parts on the shared skeleton: morph targets from CC0 FACS-like units, teeth, tongue, eyes, lashes, brows."""
from skeleton import *
import headtopo as ht
from mesh import *
from bake import *

U = 'expression/units/caucasian/'
MORPHS = ['blinkL', 'blinkR', 'browUpL', 'browUpR', 'browDownL', 'browDownR', 'browInnerUp', 'squintL', 'squintR', 'cheekUpL', 'cheekUpR', 'noseWrinkle', 'smileL', 'smileR', 'frownL', 'frownR', 'jawOpen', 'mouthPress', 'mouthPucker', 'mouthWide', 'lipUpperUp', 'lipLowerDown', 'jawFwd', 'jawSide', 'aa', 'ee', 'oo', 'mm', 'ff']


def tdelta(rel, w=1.0, V=None):
    D = np.zeros((NV, 3)); add_target(D, rel, w); return D * S


class Face:
    def __init__(s, macro, details, head_scale=1.0):
        s.V = build_shape(macro, details); s.X, s.eyes, s.sc = to_shared(s.V, head_scale=head_scale); s.k = s.sc * head_scale; s.hs = head_scale
        s.J = raw_joints(s.V); s.d = ht.build(); s.red = ht.reduced(); s.TB = quads_to_tris(base()['F'][base()['G'] == 'body']); s.W = base_weights(); s.N = vnormals(s.X, s.TB)

    # -- morph recipes, in raw MakeHuman space ---------------------------------------------------------
    def deltas(s):
        V = s.V; x = V[:, 0]; lw = smooth(-.009, .009, x)[:, None]; rw = 1 - lw; u = lambda n, w=1.: tdelta(U + n, w); D = {}
        for sd, m, w in (('L', 'left', lw), ('R', 'right', rw)):
            q = sd.lower()
            D['blink' + sd] = u(f'eye-{m}-closure'); D['browUp' + sd] = u(f'eyebrows-{m}-up', 1.35) + u(f'eyebrows-{m}-extern-up', .8); D['browDown' + sd] = u(f'eyebrows-{m}-down', 1.15)
            D['squint' + sd] = u(f'eye-{m}-slit', .62) + tdelta(f'cheek/{q}-cheek-trans-up', .25); D['cheekUp' + sd] = tdelta(f'cheek/{q}-cheek-trans-up', .7) + tdelta(f'cheek/{q}-cheek-inner-incr', .25) + u(f'eye-{m}-slit', .18)
            D['smile' + sd] = (u('mouth-corner-puller', .92) + u('mouth-retraction', .12)) * w; D['frown' + sd] = (u('mouth-depression', .9) + u('neck-platysma', .15)) * w
        D['browInnerUp'] = u('eyebrows-left-inner-up', 1.4) + u('eyebrows-right-inner-up', 1.4)
        D['noseWrinkle'] = u('nose-left-elevation', 1.2) + u('nose-right-elevation', 1.2) + u('nose-compression', .5) + u('eyebrows-left-down', .35) + u('eyebrows-right-down', .35)
        D['jawOpen'] = s.jaw(.27) + u('mouth-elevation', .16) * s.lipw(1); D['mouthPress'] = u('mouth-compression', .9) - u('mouth-corner-puller', .22); D['mouthPucker'] = u('mouth-pursing', 1.0); D['mouthWide'] = u('mouth-retraction', .9)
        D['lipUpperUp'] = u('mouth-elevation', .7) * s.lipw(1); D['lipLowerDown'] = u('mouth-parling', .8) * s.lipw(-1) + u('mouth-depression-retraction', .35) * s.lipw(-1)
        D['jawFwd'] = tdelta('chin/chin-prognathism-incr', .9); D['jawSide'] = s.jawside(.006)
        D['aa'] = s.jaw(.205) + u('mouth-elevation', .06) * s.lipw(1) + u('mouth-pursing', .10); D['ee'] = s.jaw(.055) + u('mouth-retraction', .75) + u('mouth-elevation', .16) * s.lipw(1) + u('mouth-parling', .35) * s.lipw(-1)
        D['oo'] = s.jaw(.045) + u('mouth-pursing', .80) + u('mouth-protusion', .30); D['mm'] = u('mouth-compression', .55) - u('mouth-corner-puller', .16) + u('mouth-pursing', .12)
        D['ff'] = s.jaw(.03) + u('mouth-elevation', .32) * s.lipw(1) + s.lowertuck(.0035)
        return D

    def mouth_c(s): return s.V[vgroups()['joint-mouth']].mean(0)

    def lipw(s, sign):
        yl = s.lip_line(); return smooth(-.002, .003, sign * (s.V[:, 1] - yl))[:, None]

    def lip_line(s):
        """height of the closed mouth line as function of x (from the topology: inner lip verts)."""
        if not hasattr(s, '_ll'):
            i = s.d['vid'][(s.d['tag'] == 0) & (abs(s.d['px'][:, 0] - 514) < 80) & (abs(s.d['px'][:, 1] - 557) < 14)]; s._ll = np.median(s.V[i, 1])
        return s._ll

    def jaw(s, ang):
        """Hinged jaw: rotation about the TMJ axis with a soft mask, plus the CC0 'mouth-open' lip shape for the corners."""
        V = s.V; J = jpos(V, 'joint-jaw'); ear = V[s.d['vid'][(s.d['tag'] == 0) & (abs(s.d['px'][:, 0] - 90) < 25) & (abs(s.d['px'][:, 1] - 330) < 40)]]; piv = np.array([0, ear[:, 1].mean() + .004, ear[:, 2].mean() + .010])
        O = tdelta(U + 'mouth-open', 1.0); g = vgroups(); lower = np.zeros(NV)
        # mask from how far 'mouth-open' lowers each vertex: it already encodes lower lip / chin / lower mouth lining
        dy = -O[:, 1]; chin = np.percentile(dy[:13380], 99.7); m = np.clip(dy / chin, 0, 1); m = smooth(.0, .86, m); lower[:] = m
        lower[g['helper-lower-teeth']] = 1; lower[g['helper-upper-teeth']] = 0; tg = V[g['helper-tongue']]; f = smooth(tg[:, 2].min(), tg[:, 2].max(), tg[:, 2]); lower[g['helper-tongue']] = .55 + .45 * f
        # relax the mask over the mesh so cheeks stretch instead of creasing
        lower[:13380] = s.relax(lower[:13380], 5, keep=.45)
        q = axang([1., 0, 0], ang * lower); Y = V - piv; D = qrot(q, Y) - Y; k = ang / .27
        D[:13380] += O[:13380] * .10 * k; D[:, 0] *= 1; mc = s.mouth_corner_w(); D[:, 0] -= np.sign(V[:, 0]) * .0035 * k * mc; return D

    def mouth_corner_w(s):
        i = s.d['vid'][np.argmin(np.hypot(s.d['px'][:, 0] - 447, s.d['px'][:, 1] - 558) + 1e3 * (s.d['tag'] != 0))]; c = np.abs(s.V[i]); d = np.linalg.norm(np.abs(s.V) * [1, 1, 1] - [c[0], c[1], s.V[i, 2]], axis=1); return np.exp(-(d / .014) ** 2)

    def relax(s, f, n, keep=.5):
        import scipy.sparse as sp
        if not hasattr(s, '_A'):
            E = np.concatenate([s.TB[:, [0, 1]], s.TB[:, [1, 2]], s.TB[:, [2, 0]]]); E = np.concatenate([E, E[:, ::-1]]); A = sp.coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), (13380, 13380)).tocsr(); A.data[:] = 1; s._A = sp.diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A
        for _ in range(n): f = keep * f + (1 - keep) * (s._A @ f)
        return f

    def jawside(s, dx):
        O = tdelta(U + 'mouth-open', 1.0); dy = -O[:, 1]; m = smooth(0, .86, np.clip(dy / np.percentile(dy[:13380], 99.7), 0, 1)); g = vgroups(); m[g['helper-lower-teeth']] = 1; m[g['helper-tongue']] = .8; m[g['helper-upper-teeth']] = 0; m[:13380] = s.relax(m[:13380], 6); D = np.zeros((NV, 3)); D[:, 0] = dx * m; D[:, 1] = -.001 * m; return D

    def lowertuck(s, a):
        w = s.lipw(-1)[:, 0] * np.exp(-((s.V[:, 1] - s.lip_line() + .005) / .006) ** 2) * smooth(.030, .016, np.abs(s.V[:, 0])) * (s.V[:, 2] > s.mouth_c()[2]); D = np.zeros((NV, 3)); D[:, 2] = -a * w; D[:, 1] = a * .9 * w; return D

    # -- conversions -------------------------------------------------------------------------------------
    def morph_all(s):
        """{name: base-vertex deltas in shared space}, with normals."""
        if hasattr(s, '_mo'): return s._mo
        s._mo = {}; hw = (s.W[:, IDX['Head']] + s.W[:, IDX['neck_01']] * .8)[:, None]
        for n in MORPHS:
            D = s.deltas_cached()[n] * s.k * np.clip(hw, 0, 1); 
            if n.startswith('blink'): D = s.fit_lid(D, n[-1])
            N2 = vnormals(s.X + D, s.TB); dN = N2 - s.N; dN[np.linalg.norm(D[:len(dN)], axis=1) < 1e-7] *= 1.0; s._mo[n] = (D, dN)
        return s._mo
    def deltas_cached(s):
        if not hasattr(s, '_dc'): s._dc = s.deltas()
        return s._dc

    def eye_r(s): V = s.V; return np.linalg.norm(V[vgroups()['helper-l-eye']] - s.J['eye_l'], axis=1).mean() * s.k

    def fit_lid(s, D, side):
        """Push closed lids out of the eyeball (with corneal bulge) and make upper/lower rims meet."""
        c = s.eyes[side.lower()]; R = s.eye_r() * 1.012; X = s.X + D; rel = X - c; r = np.linalg.norm(rel, axis=1); near = (r < R * 1.35) & (np.linalg.norm(D, axis=1) > 1e-6) & (np.arange(NV) < 13380) & (rel[:, 2] > 0)
        ax = rel / np.maximum(r, 1e-9)[:, None]; bul = np.exp(-(np.arccos(np.clip(ax[:, 2], -1, 1)) / .40) ** 4) * .060 * R; mn = R + bul * .95; push = np.where(near, np.maximum(mn - r, 0), 0); return D + ax * push[:, None]

    # -- head mesh ----------------------------------------------------------------------------------------
    def head_part(s, uvscale=1024.):
        d, T = s.d, s.red; T2, u = np.unique(T, return_inverse=True)[1].reshape(T.shape), np.unique(T); v = d['vid'][u]; mo = {n: (D[v], N[v]) for n, (D, N) in s.morph_all().items()}
        return dict(P=s.X[v], N=s.N[v], UV=d['px'][u] / uvscale, T=T2, W=s.W[v], mo=mo, vid=v, tag=d['tag'][u], px=d['px'][u])

    def helper_map(s, prox):
        """Fit an .mhclo proxy; returns shared-space positions and a function mapping base deltas to proxy deltas."""
        P = prox.fit(s.V); h = s.J['Head']; P = (P - h) * s.k + build()['pos'][IDX['Head']]
        return P, lambda D: np.einsum('ij,ijk->ik', prox.w, D[prox.refs])

    def teeth_part(s, p, box=(786, 762, 1022, 900)):
        """14 upper + 12 lower visible teeth simplified from the CC0 teeth, plus gum strips; one shared tooth/gum swatch."""
        import scipy.sparse as sp, scipy.sparse.csgraph as cg
        pr = Proxy(MHD + '/teeth/teeth_base/teeth_base.mhclo'); P, dm = s.helper_map(pr); T, FT = quads_to_tris(pr.F, pr.FT); n = len(P); c = WORK + '/teethcomp.npz'
        if not os.path.exists(c):
            _, l = cg.connected_components(sp.coo_matrix((np.ones(2 * len(T)), (np.r_[T[:, 0], T[:, 1]], np.r_[T[:, 1], T[:, 2]])), (n, n)), directed=False); V0 = pr.fit(ref_shape()); keep = []; gid = []; big = np.argmax(np.bincount(l))
            for k in np.unique(l):
                t = T[l[T[:, 0]] == k]; z = V0[l == k].mean(0)
                if k == big:  # gums: only the front band that lips can reveal
                    cz = V0[t].mean(1); t = t[(cz[:, 2] > .100)]; r = simplify(V0 * 10, t, 190)
                elif z[2] < .108: continue
                else: r = simplify(V0 * 10, t, 26 if z[2] > .124 else 16)
                keep.append(r); gid.append(np.full(len(r), -1 if k == big else k))
            np.savez(c, T=np.concatenate(keep), g=np.concatenate(gid), l=l)
        z = np.load(c); T, gid, l = z['T'], z['g'], z['l']; rng = np.random.default_rng(p.get('seed', 1)); Q = P.copy(); upv = np.isin(pr.refs[:, 0], vgroups()['helper-upper-teeth']); Q += s.seat_teeth(Q, upv); teeth = [k for k in np.unique(gid) if k >= 0]; miss = p.get('missing', []); V0 = Proxy.fit(pr, ref_shape())
        order = sorted(teeth, key=lambda k: (V0[l == k][:, 1].mean() < .6885, V0[l == k][:, 0].mean())); drop = {order[i] for i in miss} | {k for k in teeth if V0[l == k][:, 1].mean() < .6885 and abs(V0[l == k][:, 0].mean()) > .0100}
        cr = p.get('crooked', .3); up = {}
        for k in teeth:
            i = l == k; c_ = Q[i].mean(0); a = rng.normal(0, .09 * cr, 3); q = m2q(np.eye(3)); q = qmul(axang([0, 1., 0], a[0] * 2.2), qmul(axang([0, 0, 1.], a[1] * 1.3), axang([1., 0, 0], a[2]))); sc = 1 + rng.normal(0, .06 * cr, 3); wear = p.get('wear', 0) * rng.uniform(.3, 1); Y = (Q[i] - c_) * sc; Y[:, 1] *= 1 - .25 * wear; Q[i] = c_ + qrot(np.repeat(q[None], len(Y), 0), Y) + rng.normal(0, .00045 * cr, 3)
        sel = np.array([g not in drop for g in gid]); cg_ = V0[T].mean(1); sel &= ~((gid < 0) & (cg_[:, 1] < .6885) & (np.abs(cg_[:, 0]) > .0110)); T, gid = T[sel], gid[sel]; N = np.zeros_like(Q)
        full = quads_to_tris(pr.F); N = vnormals(Q, full); T2, u = np.unique(T, return_inverse=True)[1].reshape(T.shape), np.unique(T)
        # uv: teeth -> vertical swatch by height within the tooth, horizontal by tooth id; gums -> gum swatch
        x0, y0, x1, y1 = box; UV = np.zeros((len(u), 2)); tid = l[u]; big = l[T[gid < 0]][0, 0] if (gid < 0).any() else -1
        for j, k in enumerate(np.unique(tid)):
            i = tid == k; q = Q[u[i]]; isg = k == big; upper = V0[l == k][:, 1].mean() > .6885
            if isg: UV[i] = np.stack([x0 + 6 + (x1 - x0 - 12) * (q[:, 0] - q[:, 0].min()) / np.ptp(q[:, 0]), y0 + 100 + 30 * (q[:, 1] - q[:, 1].min()) / np.ptp(q[:, 1])], 1)
            else: t = (q[:, 1] - q[:, 1].min()) / np.ptp(q[:, 1]); t = t if upper else 1 - t; slot = order.index(k); w = (x1 - x0) / len(order); UV[i] = np.stack([x0 + (slot + .15 + .7 * (q[:, 0] - q[:, 0].min()) / np.ptp(q[:, 0])) * w, y0 + 88 - 80 * t], 1)
        W = np.zeros((len(u), NJ)); W[:, IDX['Head']] = 1; mo = {}
        for n, (D, _) in s.morph_all().items(): dd = dm(D)[u]; mo[n] = (dd, np.zeros_like(dd))
        dep = smooth(.116, .138, V0[u, 2]) * smooth(.024, .012, np.abs(V0[u, 0]) ); low = ~upv[u]; dark = np.where(low, .55, 1.) * dep
        shd = low | (dep < .5); isg_ = tid == big; UV[:, 0] = np.where(shd & ~isg_, x0 + (UV[:, 0] - x0) * .16 + (x1 - x0) * .84, x0 + (UV[:, 0] - x0) * (1 if False else .82)); UV[:, 0] = np.where(isg_, x0 + (UV[:, 0] - x0), UV[:, 0]); return dict(P=Q[u], N=N[u], UV=UV / 1024, T=T2, W=W, mo=mo, ao=.03 + .75 * dark)

    def seat_teeth(s, Q, upv):
        """Move the teeth to where this mouth needs them: upper edges 2 mm below the lip line just behind the lip, lower ones tucked under."""
        import skin as sk
        d = s.d; V = s.X[d['vid']]; px = d['px']; L = ndi.map_coordinates(sk.lip_loops(), [px[:, 1], px[:, 0]], order=1, mode='nearest'); mid = (d['tag'] == 0) & (abs(px[:, 0] - 514) < 14); seam = np.median(V[mid & (L < 1.) & (abs(px[:, 1] - 545) < 6), 1]); zin = V[mid & (abs(px[:, 1] - 549.5) < 2.5), 2].min(); k = s.hs
        out = np.zeros_like(Q); fr = np.abs(Q[:, 0]) < .009 * k
        for m, dy, dz in ((upv, -.0021, -.0030), (~upv, -.0058, -.0056)):
            q = Q[m & fr]; q = q[q[:, 2] > q[:, 2].max() - .004 * k]; e = q[:, 1].min() if dy > -.003 else None
            if e is None: hi = Q[m & fr]; hi = hi[hi[:, 2] > hi[:, 2].max() - .006 * k]; e = hi[:, 1].max()
            z = Q[m & fr][:, 2].max(); w = smooth(z - .042 * k, z - .006 * k, Q[m][:, 2]); out[m, 1] = seam + dy * k - e; out[m, 2] = (zin + dz * k - z) * w
        s.teeth_shift = out[upv].mean(0), out[~upv].mean(0); return out

    def tongue_part(s, box=(640, 900, 770, 1016)):
        pr = Proxy(MHD + '/tongue/tongue01/tongue01.mhclo'); P, dm = s.helper_map(pr); T, FT = quads_to_tris(pr.F, pr.FT); c = WORK + '/tongueT.npy'
        if not os.path.exists(c): np.save(c, simplify(pr.fit(ref_shape()) * 10, T, 130))
        T = np.load(c); P = P * [.90, 1, 1] + [0, -.0075 * s.hs, .0010 * s.hs]; N = vnormals(P, quads_to_tris(pr.F)); u = np.unique(T); T2 = np.unique(T, return_inverse=True)[1].reshape(T.shape); q = P[u]; a, b = q.min(0), q.max(0); x0, y0, x1, y1 = box
        UV = np.stack([x0 + (x1 - x0) * (q[:, 0] - a[0]) / (b[0] - a[0]), y0 + (y1 - y0) * (q[:, 2] - a[2]) / (b[2] - a[2])], 1); W = np.zeros((len(u), NJ)); W[:, IDX['Head']] = 1; mo = {}
        for n, (D, _) in s.morph_all().items(): dd = dm(D)[u]; mo[n] = (dd, np.zeros_like(dd))
        return dict(P=q, N=N[u], UV=UV / 1024, T=T2, W=W, mo=mo, ao=.04 + .60 * smooth(a[2] + .15 * (b[2] - a[2]), b[2], q[:, 2]) ** 1.6)

    # -- eyes ----------------------------------------------------------------------------------------------
    def eyes_parts(s, iris=.365, pupil=.125):
        R0 = s.eye_r(); out = {'eyes': [], 'cornea': []}; nseg = 24
        for si, sd in enumerate('lr'):
            c = s.eyes[sd]; R = R0 * 1.0
            # polar profile: (radius/R, z/R, uv radius)
            zi = np.sqrt(1 - (iris * 1.02) ** 2); prof = [(0, zi - .115), (pupil * .97, zi - .112), (pupil * 1.03, zi - .100), (iris * .62, zi - .075), (iris * .95, zi - .045), (iris * 1.02, zi - .004)]
            for a in np.deg2rad([29, 37, 48, 62, 80, 100]): prof.append((np.sin(a), np.cos(a)))
            prof = np.array(prof); th = np.arange(nseg + 1) / nseg * 2 * np.pi; P, N, UV, T = [], [], [], []
            for k, (r, z) in enumerate(prof):
                # uv radius: 0..iris maps to inner half for resolution
                ur = r / iris * .30 if r <= iris * 1.02 else .306 + (np.arctan2(r, z) - np.arcsin(iris * 1.02)) / (np.deg2rad(100) - np.arcsin(iris * 1.02)) * .19
                for t in th:
                    p = np.array([r * np.cos(t), r * np.sin(t), z]); P.append(p); nn = norm(np.array([p[0], p[1], z])) if k >= 5 else norm(np.array([-.55 * p[0], -.55 * p[1], 1.0])); N.append(nn); UV.append([(.25 + .5 * si) + ur * np.cos(t) * .98 * .5, .5 - ur * np.sin(t) * .98])
            m = nseg + 1
            for k in range(len(prof) - 1):
                for j in range(nseg):
                    a, b, c_, d_ = k * m + j, k * m + j + 1, (k + 1) * m + j, (k + 1) * m + j + 1
                    if k > 0: T.append([a, d_, b])
                    T.append([a, c_, d_])
            T = np.array(T); P, N, UV = np.array(P) * R + c, np.array(N), np.array(UV); fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); fl = (fn * (P[T[:, 0]] - c)).sum(1) < 0; T[fl] = T[fl][:, ::-1]
            W = np.zeros((len(P), NJ)); W[:, IDX[f'eye_{sd}']] = 1; out['eyes'].append((P, N, UV, T, W))
            # cornea: smooth dome from just outside the limbus
            P, N, T = [], [], []; al = np.arcsin(iris * 1.12); K = 5
            for k in range(K + 1):
                f = k / K; a = al * f; bul = .062 * (1 - f * f) ** 1.2
                for t in th[:-1]: q = np.array([np.sin(a) * np.cos(t), np.sin(a) * np.sin(t), np.cos(a)]) * (1.0015 + bul); P.append(q)
            m = nseg
            for k in range(K):
                for j in range(nseg):
                    a, b, c_, d_ = k * m + j, k * m + (j + 1) % m, (k + 1) * m + j, (k + 1) * m + (j + 1) % m
                    if k > 0: T.append([a, d_, b])
                    T.append([a, c_, d_])
            P = np.array(P) * R + c; T = np.array(T); fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); fl = (fn * (P[T[:, 0]] - c)).sum(1) < 0; T[fl] = T[fl][:, ::-1]; N = vnormals(P, T); N[:nseg] = [0, 0, 1]
            W = np.zeros((len(P), NJ)); W[:, IDX[f'eye_{sd}']] = 1; out['cornea'].append((P, N, np.zeros((len(P), 2)), T, W))
        r = {}
        for k, L in out.items():
            off = np.cumsum([0] + [len(q[0]) for q in L]); r[k] = dict(P=np.concatenate([q[0] for q in L]), N=np.concatenate([q[1] for q in L]), UV=np.concatenate([q[2] for q in L]), T=np.concatenate([q[3] + o for q, o in zip(L, off)]), W=np.concatenate([q[4] for q in L]))
        return r


def eye_occlusion(f, hp, iris=.365, S=512, n=96):
    """Shadow of the resting lids on each eyeball, as a disc image in the eye-texture layout."""
    step = 8; m = S // step; y, x = np.mgrid[0:m, 0:m]; x = (x + .5) / m * 2 - 1; y = 1 - (y + .5) / m * 2; r = np.hypot(x, y) / .98; ur = r * .5; th = np.arctan2(y, x); out = {}
    a = np.where(ur <= .306, np.arcsin(np.clip(ur / .30 * iris, 0, 1)), np.arcsin(iris * 1.02) + (ur - .306) / .19 * (np.deg2rad(100) - np.arcsin(iris * 1.02)))
    for sd in 'lr':
        N = np.stack([np.sin(a) * np.cos(th), np.sin(a) * np.sin(th), np.cos(a)], -1).reshape(-1, 3); P = f.eyes[sd] + N * f.eye_r() * 1.004; o = ao(P, N, f.X[hp['vid']], hp['T'], n, .035, .0002).reshape(m, m); o = np.where(r > 1.0, .3, o); o = ndi.zoom(o, step, order=1); o = ndi.gaussian_filter(o, 7)
        # soft shadow the lids and lashes drop on the ball, by distance to the lid margin
        import person; up, lo = person.lid_ring(f, sd, 2); Pf = P.reshape(m, m, 3)
        def dist(v): q = f.X[v]; q = np.concatenate([q[:-1] + (q[1:] - q[:-1]) * k for k in np.linspace(0, 1, 6)[:-1]]); from scipy.spatial import cKDTree; dd = cKDTree(q).query(Pf.reshape(-1, 3))[0].reshape(m, m); return ndi.zoom(dd, step, order=1)
        du, dl = dist(up), dist(lo); sh = 1 - .62 * np.exp(-(du / .0036) ** 1.4) - .30 * np.exp(-(dl / .0018) ** 1.3); out[sd] = np.clip(o * np.clip(sh, .1, 1), 0, 1)
    return out


def join(parts, morphs=True):
    off = np.cumsum([0] + [len(p['P']) for p in parts]); r = {k: np.concatenate([p[k] for p in parts]) for k in ('P', 'N', 'UV', 'W')}; r['T'] = np.concatenate([p['T'] + o for p, o in zip(parts, off)]); r['ao'] = np.concatenate([p.get('ao', np.ones(len(p['P']))) for p in parts])
    if morphs: r['mo'] = {n: (np.concatenate([p['mo'][n][0] for p in parts]), np.concatenate([p['mo'][n][1] for p in parts])) for n in MORPHS}
    return r


# ---------------- eye texture (512 x 256: left eye | right eye) --------------------------------------------
def eye_texture(p, seed=1, occ=None):
    S2 = 512; out = []
    scl = {}
    for si, sd in enumerate('lr'):
        e = dict(p); e.update(p.get(sd, {})); rng = np.random.default_rng(seed + si); y, x = np.mgrid[0:S2, 0:S2]; x = (x + .5) / S2 * 2 - 1; y = 1 - (y + .5) / S2 * 2; r = np.hypot(x, y) / .98; th = np.arctan2(y, x); ur = r * .5
        q = ur / .30; Pn = np.stack([np.cos(th) * 3, np.sin(th) * 3, q * .7], -1); fib = noise(Pn, 5.5, seed + 3, 3); fib2 = noise(np.stack([np.cos(th) * 3, np.sin(th) * 3, q * .35], -1), 14., seed + 4, 2); c1, c2, c3 = [srgb2lin(np.array(e[k], float) / 255) for k in ('inner', 'outer', 'ring')]
        co = .43 + .05 * noise(Pn * [1, 1, 0], 2.2, seed + 9); k = smooth(co - .07, co + .09, q + .05 * fib); C = c1 * (1 - k)[..., None] + c2 * k[..., None]; lum = np.exp(.95 * fib + .75 * fib2 - .1); C = C * lum[..., None]
        cr = smooth(.10, .0, np.abs(q - co - .02)) * .5; C = C * (1 + cr)[..., None]; lim = smooth(.80, 1.0, q); C = C * (1 - .92 * lim)[..., None] + c3 * (.85 * lim)[..., None]; pu = smooth(.345, .315, q + .012 * noise(Pn * [1, 1, 0], 4., seed + 5)); C = C * (1 - pu)[..., None] + .0025 * pu[..., None]
        # sclera
        ang = np.clip((ur - .306) / .19, 0, 1); base_ = srgb2lin(np.array(e.get('sclera', [234, 226, 216]), float) / 255); Sx = np.ones((S2, S2, 3)) * base_; Ps = np.stack([x, y, 0 * x], -1); red = np.array([.86, .42, .36]); side = smooth(.15, .75, np.abs(x)); vein = np.zeros((S2, S2))
        w1 = Ps + .07 * noise(Ps, 7., seed + 21, 2)[..., None]; v1 = smooth(.050, .0, np.abs(noise(w1 * [1., 2.2, 1], 5.5, seed + 22, 1))); v2 = smooth(.06, .0, np.abs(noise(w1 * [1.2, 2.0, 1], 13., seed + 23, 1))); vein = (v1 * .75 + v2 * .45) * side * smooth(.0, .35, ang) * e.get('veins', .6); Sx = Sx * (1 - vein[..., None] * (1 - red)); Sx = Sx * (1 - (.55 * smooth(.35, 1.0, ang))[..., None] * (1 - np.array([.92, .66, .58]))); Sx = Sx * (.93 + .07 * noise(Ps, 9., seed + 6, 3))[..., None]
        m = smooth(.955, 1.055, q); C = C * (1 - m)[..., None] + Sx * m[..., None]; halo = smooth(1.35, 1.0, q) * (q > .97); C = C * (1 - .30 * halo)[..., None]
        if e.get('cloud'): cl = e['cloud']; g = np.array([.52, .60, .66]); mk = smooth(1.08, .55, q) * cl * (.82 + .18 * noise(Ps, 9., seed + 8, 3)); C = C * (1 - mk)[..., None] + g * (.9 + .12 * fib)[..., None] * mk[..., None]
        if occ is not None: o = occ[sd]; C = C * (np.array([1, .93, .90]) ** (4 * (1 - o))[..., None]) * (o ** .85)[..., None]
        out.append(C)
    im = np.concatenate(out, 1); im = im.reshape(256, 2, 512, 2, 3).mean((1, 3)); return lin2srgb(im)
IRIS = {k_: {a: [int(x * (1. if k_ == 'pale' else .84)) for x in v] for a, v in d_.items()} for k_, d_ in dict(blue=dict(inner=[142, 146, 142], outer=[96, 110, 118], ring=[30, 38, 46]), grey=dict(inner=[158, 160, 150], outer=[112, 124, 128], ring=[34, 40, 44]), green=dict(inner=[158, 134, 78], outer=[96, 116, 84], ring=[30, 38, 30]), hazel=dict(inner=[156, 108, 52], outer=[104, 98, 58], ring=[34, 30, 20]), brown=dict(inner=[132, 80, 40], outer=[84, 50, 28], ring=[22, 13, 9]), dark=dict(inner=[84, 48, 26], outer=[48, 28, 18], ring=[12, 8, 6]), pale=dict(inner=[205, 208, 206], outer=[188, 194, 196], ring=[120, 126, 130])).items()}
