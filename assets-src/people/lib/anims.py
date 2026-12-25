"""anims.glb: CC0 Quaternius clips retargeted onto our skeleton, plus poses authored here with IK, plus a cloak simulated for every clip."""
from skeleton import *
import json, os, sys, time
FPS = 30; SK = build(); RP, RQ = SK['pos'], m2q(SK['rot']); LT, LQ = locals_(RP, SK['rot']); CL = [[IDX[f'cloak_{c}_0{k}'] for k in (1, 2, 3, 4)] for c in 'lmr']; A3 = lambda *a: np.array(a, float); PI = np.pi
HINGE = {}
for s_ in 'lr':
    for a, b, c, k in (('upperarm', 'lowerarm', 'hand', 'arm'), ('thigh', 'calf', 'foot', 'leg')):
        A, B, C = [RP[IDX[f'{n}_{s_}']] for n in (a, b, c)]; h = norm(np.cross(B - A, C - B)) if k == 'arm' else None
        if k == 'leg': fh = norm((RP[IDX[f'ball_{s_}']] - C) * [1, 0, 1]); h = -norm(np.cross(A3(0, 1, 0), fh))  # knee folds backwards: axis so that rotating about it bends the shin back
        HINGE[k + s_] = qrot(qinv(RQ[IDX[f'{a}_{s_}']]), h)


def fk(q, pel):
    """local rotations (...,NJ,4) + pelvis position -> global rot, pos"""
    G, P = np.zeros(q.shape), np.zeros(q.shape[:-1] + (3,)); G[..., 3] = 1
    for i, p in enumerate(PAR):
        if p < 0: G[..., i, :] = q[..., i, :]; continue
        G[..., i, :] = qmul(G[..., p, :], q[..., i, :]); lt = np.broadcast_to(LT[i], P[..., i, :].shape) if NAMES[i] != 'pelvis' else pel; P[..., i, :] = P[..., p, :] + qrot(G[..., p, :], lt)
    return G, P


def set_global(q, G, i, g):
    """Give joint i the global rotation g, and return refreshed fk inputs (caller re-runs fk)."""
    q[..., i, :] = qmul(qinv(G[..., PAR[i], :]), g)


def ik(q, pel, sd, kind, target, pole=None, soft=0.):
    """Two-bone IK; keeps the end joint's global rotation. target (...,3); pole = direction the middle joint points to (None: keep)."""
    a, b, c = [IDX[f'{n}_{sd}'] for n in (('upperarm', 'lowerarm', 'hand') if kind == 'arm' else ('thigh', 'calf', 'foot'))]; G, P = fk(q, pel); A, B, C = P[..., a, :], P[..., b, :], P[..., c, :]; gc = G[..., c, :]; l1, l2 = np.linalg.norm(RP[b] - RP[a]), np.linalg.norm(RP[c] - RP[b]); d = target - A; L = np.linalg.norm(d, axis=-1, keepdims=True)
    if soft: m_ = (l1 + l2) * .9985; s_ = (l1 + l2) * soft; L = np.where(L > m_ - s_, m_ - s_ * np.exp(-(L - (m_ - s_)) / s_), L)  # ease into a straight leg instead of snapping to it
    L = np.clip(L, .05, (l1 + l2) * .9985); u = norm(d); x = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = np.sqrt(np.maximum(l1 * l1 - x * x, 1e-10)); pd = (B - A) if pole is None else np.broadcast_to(pole, A.shape); pd = pd - u * (pd * u).sum(-1, keepdims=True)
    if soft: hg = qrot(G[..., a, :], np.broadcast_to(HINGE[kind + sd], A.shape)); fw = -norm(np.cross(u, hg)); k_ = (pd * fw).sum(-1, keepdims=True); pd = pd + fw * (np.maximum(k_, .035) - k_)  # a knee never bends backwards, however straight the leg
    pd = norm(pd); E = A + u * x + pd * h; T = A + u * L
    ga = qmul(qfromto(B - A, E - A), G[..., a, :]); hv = qrot(ga, np.broadcast_to(HINGE[kind + sd], A.shape)); ax = norm(E - A); n = np.cross(E - A, T - E); n = norm(n) if kind == 'arm' else -norm(n); n = np.where(np.linalg.norm(np.cross(E - A, T - E), axis=-1, keepdims=True) < 1e-5, hv, n); 
    n = n if kind == 'arm' else -n
    hv = norm(hv - ax * (hv * ax).sum(-1, keepdims=True)); n = norm(n - ax * (n * ax).sum(-1, keepdims=True)); ang = np.arctan2((np.cross(hv, n) * ax).sum(-1), (hv * n).sum(-1))
    if pole is None: ang = ang * 0
    ga = qmul(axang(ax, ang), ga); set_global(q, G, a, ga); G2, P2 = fk(q, pel); gb = qmul(qfromto(P2[..., c, :] - P2[..., b, :], T - P2[..., b, :]), G2[..., b, :]); set_global(q, G2, b, gb); G3, _ = fk(q, pel); set_global(q, G3, c, gc); return q


# ------------------------------------------------------------ Quaternius source
class Src:
    def __init__(s, path):
        s.j, s.b = read_glb(path); s.N = s.j['nodes']; s.par = {c: i for i, n in enumerate(s.N) for c in n.get('children', [])}; s.name = {n.get('name'): i for i, n in enumerate(s.N)}; s.an = {a['name']: a for a in s.j['animations']}; R = ual_rest(path); s.rest = R
    def sample(s, name):
        a = s.an[name]; ch = {(c['target']['node'], c['target']['path']): a['samplers'][c['sampler']] for c in a['channels']}; dur = max(acc(s.j, s.b, x['input'])[-1, 0] for x in a['samplers']); F = int(round(dur * FPS)) + 1; t = np.arange(F) / FPS; out = {}
        for i, n in enumerate(s.N):
            r = np.tile(np.array(n.get('rotation', [0, 0, 0, 1.])), (F, 1)); p = np.tile(np.array(n.get('translation', [0, 0, 0.])), (F, 1))
            if (i, 'rotation') in ch: x = ch[(i, 'rotation')]; ti, v = acc(s.j, s.b, x['input'])[:, 0], acc(s.j, s.b, x['output']).astype(float); k = np.clip(np.searchsorted(ti, t, 'right') - 1, 0, len(ti) - 2) if len(ti) > 1 else np.zeros(F, int); r = slerp(v[k], v[np.minimum(k + 1, len(v) - 1)], np.clip((t - ti[k]) / np.maximum(ti[np.minimum(k + 1, len(ti) - 1)] - ti[k], 1e-9), 0, 1)[:]) if len(ti) > 1 else np.tile(v[0], (F, 1))
            if (i, 'translation') in ch: x = ch[(i, 'translation')]; ti, v = acc(s.j, s.b, x['input'])[:, 0], acc(s.j, s.b, x['output']).astype(float); p = np.stack([np.interp(t, ti, v[:, c]) for c in range(3)], 1)
            out[i] = (qnorm(r), p)
        G = {}
        def g(i):
            if i in G: return G[i]
            r, p = out[i]
            if i in s.par: R, T = g(s.par[i]); r, p = qmul(R, r), T + qrot(R, p)
            G[i] = (r, p); return G[i]
        for i in range(len(s.N)): g(i)
        return {n: out[i][0] for n, i in s.name.items()}, {n: G[i] for n, i in s.name.items()}, F


def gsm(x, sig, loop):
    from scipy.ndimage import gaussian_filter1d; return gaussian_filter1d(x, sig, axis=0, mode='wrap' if loop else 'nearest')


def retarget(S, name, loop, plant=True):
    lq, G, F = S.sample(name); q = np.tile(LQ, (F, 1, 1)); src_names = set(lq); root_g = G['root'][0] if 'root' in G else None
    for i, n in enumerate(NAMES):
        if n in src_names and n not in ('root', 'pelvis'): q[:, i] = lq[n]
    q[:, IDX['pelvis']] = G['pelvis'][0]; rs, rt = S.rest['pelvis'][1], RP[IDX['pelvis']]; ratio = RP[IDX['thigh_l']][1] / S.rest['thigh_l'][1][1]; pel = rt + (G['pelvis'][1] - rs) * ratio
    # hemisphere continuity, finger smoothing
    for i in range(NJ):
        for f in range(1, F):
            if (q[f, i] * q[f - 1, i]).sum() < 0: q[f, i] *= -1
        if NAMES[i][:-5] in FING:
            v = q[:-1, i] if loop else q[:, i]; v = qnorm(gsm(v, 2.2, loop)); q[:len(v), i] = v
            if loop: q[-1, i] = q[0, i]
    if plant:
        for sd in 'lr':
            a = G[f'foot_{sd}'][1]; ar = S.rest[f'foot_{sd}'][1]; t = RP[IDX[f'foot_{sd}']] + (a - ar) * ratio; q = ik(q, pel, sd, 'leg', t, soft=.02)
    return q, pel


def twist_forearm(q, k=.55):
    for sd in 'lr':
        h = IDX[f'hand_{sd}']; r = qmul(q[:, h], qinv(LQ[h])[None]); r = r * np.sign(r[:, 3:4] + 1e-9); tw = qnorm(np.stack([0 * r[:, 0], r[:, 1], 0 * r[:, 0], r[:, 3]], 1)); q[:, IDX[f'lowerarm_twist_{sd}']] = slerp(np.tile([0, 0, 0, 1.], (len(q), 1)), tw, k)
    return q


# ------------------------------------------------------------ cloak
def cloak(q, pel, loop, wind=(0, 0, 0), turb=.0, seed=1, warm=1.2, floor=.015):
    """Verlet chains for the three cloak strands. wind = air velocity relative to the wearer (m/s)."""
    F = len(q); G, P = fk(q, pel); s3 = IDX['spine_03']; rest = np.array([[RP[i] for i in c] + [RP[c[-1]] + [0, -.22, -.01]] for c in CL]); off = qrot(qinv(RQ[s3]), rest - RP[s3]); caps = [('pelvis', 'spine_02', .15), ('spine_02', 'spine_03', .15), ('spine_03', 'neck_01', .10)] + [(f'{a}_{s}', f'{b}_{s}', r) for s in 'lr' for a, b, r in (('thigh', 'calf', .10), ('calf', 'foot', .075), ('upperarm', 'lowerarm', .065), ('lowerarm', 'hand', .05))]; ci = [(IDX[a], IDX[b], r) for a, b, r in caps]
    def dist(x, a, b): d = b - a; t = np.clip(((x - a) @ d) / (d @ d), 0, 1); v = x - a - t[..., None] * d; return np.linalg.norm(v, axis=-1), v
    mg = [np.minimum(r + .055, dist(rest.reshape(-1, 3), RP[a], RP[b])[0]).reshape(3, 5) for a, b, r in ci]; L = np.linalg.norm(np.diff(rest, axis=1), axis=2); Lx = np.linalg.norm(np.diff(rest, axis=0), axis=2); sub = 4; dt = 1 / FPS / sub; x = None; rng = np.random.default_rng(seed); w = np.array(wind, float); reps = max(int(np.ceil(warm * FPS / F)) + 1, 2) if loop else 1; out = np.zeros((F, 3, 5, 3)); fr = list(range(F - 1)) if loop else list(range(F)); T = 0.; ph = rng.uniform(0, 6.28, (3, 3)); n_loop = max((F - 1) / FPS, .1)
    seq = [(0, 0)] * (int(warm * FPS) if not loop else 0) + [(r, f) for r in range(reps + 1) for f in fr] if loop else [(-1, 0)] * int(warm * FPS) + [(0, f) for f in range(F)]
    for r, f in seq:
        B = P[f, s3] + qrot(G[f, s3], off); 
        if x is None: x = B.copy(); xp = x.copy(); Bp = B
        for k in range(sub):
            T += dt; tl = 2 * PI * (T % n_loop) / n_loop if loop else T * 5; Bk = Bp + (B - Bp) * (k + 1) / sub; v = (x - xp) * .985; gust = turb * np.stack([np.sin(3 * tl + ph[0] + 1.3 * k_) for k_ in range(5)], 1)[..., None] * A3(.9, .5, .3) + turb * np.stack([np.sin(5 * tl + ph[1] - 1.9 * k_) for k_ in range(5)], 1)[..., None] * A3(.4, .5, .2)
            rel = w + gust * np.linalg.norm(w) - v / dt; acc_ = A3(0, -9.8, 0) + rel * np.linalg.norm(rel, axis=-1, keepdims=True) * .055 + rel * .35; xp = x; x = x + v + acc_ * dt * dt
            for it in range(6):
                x[:, 0] = Bk[:, 0]; x[:, 1] += (Bk[:, 1] - x[:, 1]) * .05; x[:, 2] += (Bk[:, 2] - x[:, 2]) * .012
                for j in range(4): d = x[:, j + 1] - x[:, j]; l = np.linalg.norm(d, axis=1, keepdims=True); e = d * (1 - L[:, j:j + 1] / l); a = 0. if j == 0 else .5; x[:, j] += e * a; x[:, j + 1] -= e * (1 - a)
                for j in range(1, 5): d = x[1:, j] - x[:-1, j]; l = np.linalg.norm(d, axis=1, keepdims=True); lo = Lx[:, j:j + 1]; e = d * (1 - np.clip(l, lo * .75, lo * 1.12) / l) * .5; x[:-1, j] += e; x[1:, j] -= e
                for (a, b, r_), m in zip(ci, mg):
                    d, vv = dist(x, P[f, a], P[f, b]); h = np.maximum(m - d, 0); h[:, 0] = 0; x += vv / np.maximum(d, 1e-6)[..., None] * h[..., None]
                x[..., 1] = np.maximum(x[..., 1], floor)
        Bp = B; out[f] = x
    if loop: out[-1] = out[0]; e = 0
    dR = qmul(G[:, s3], qinv(RQ[s3])[None])
    for ci_, c in enumerate(CL):
        gp = G[:, s3]
        for k, i in enumerate(c): r0 = rest[ci_, k + 1] - rest[ci_, k]; d = out[:, ci_, k + 1] - out[:, ci_, k]; gr = qmul(qmul(qfromto(qrot(dR, np.tile(r0, (F, 1))), d), dR), np.tile(RQ[i], (F, 1))); q[:, i] = qmul(qinv(gp), gr); gp = gr
    return q


# ------------------------------------------------------------ hand-made poses
class Pose:
    def __init__(s, q, pel): s.q, s.pel = q.copy(), pel.copy()
    def turn(s, n, axis, deg):
        """Rotate a joint about a world axis."""
        G, _ = fk(s.q, s.pel); i = IDX[n]; set_global(s.q, G, i, qmul(axang(A3(*axis), np.deg2rad(deg)), G[i])); return s
    def spread(s, axis, deg, joints=('spine_01', 'spine_02', 'spine_03'), w=(.3, .35, .35)):
        for n, k in zip(joints, w): s.turn(n, axis, deg * k)
        return s
    def reach(s, sd, kind, tgt, pole): s.q = ik(s.q[None], s.pel[None], sd, kind, A3(*tgt)[None], A3(*pole)[None])[0]; return s
    def hand(s, sd, fwd, palm):
        """Point the hand: fwd = towards the knuckles, palm = the way the palm faces."""
        G, _ = fk(s.q, s.pel); h = IDX[f'hand_{sd}']; rf = norm(RP[IDX[f'middle_01_{sd}']] - RP[h]); ra = norm(RP[IDX[f'index_01_{sd}']] - RP[IDX[f'pinky_01_{sd}']]); rn = np.cross(rf, ra) * (1 if sd == 'l' else -1); tip = RP[IDX[f'middle_03_{sd}']] - RP[IDX[f'middle_01_{sd}']]; rn = rn if rn @ tip > 0 else -rn; f, p = norm(A3(*fwd)), A3(*palm); p = norm(p - f * (p @ f)); R = np.stack([f, p, np.cross(f, p)], 1) @ np.stack([rf, norm(rn - rf * (rn @ rf)), np.cross(rf, norm(rn - rf * (rn @ rf)))], 1).T; set_global(s.q, G, h, qmul(m2q(R), RQ[h])); return s
    def foot(s, sd, yaw=0, pitch=0, roll=0):
        G, _ = fk(s.q, s.pel); i = IDX[f'foot_{sd}']; g = qmul(axang(A3(0, 1, 0), np.deg2rad(yaw)), qmul(axang(A3(1, 0, 0), np.deg2rad(pitch)), qmul(axang(A3(0, 0, 1), np.deg2rad(roll)), RQ[i]))); set_global(s.q, G, i, g); return s
    def fingers(s, src, sides='lr'):
        for i, n in enumerate(NAMES):
            if n[:-5] in FING and n[-1] in sides: s.q[i] = src[i]
        return s


def series(f, dur, loop):
    F = int(round(dur * FPS)) + 1; Q, P = [], []
    for k in range(F): p = f((k % (F - 1)) / FPS if loop else k / FPS); Q.append(p.q); P.append(p.pel)
    Q, P = np.array(Q), np.array(P)
    for f_ in range(1, F): s = (Q[f_] * Q[f_ - 1]).sum(-1) < 0; Q[f_][s] *= -1
    return Q, P


def key(t, ks):
    """Smooth interpolation through [(time, value vector)...]."""
    T = np.array([k[0] for k in ks], float); V = np.array([np.atleast_1d(k[1]) for k in ks], float); i = np.clip(np.searchsorted(T, t, 'right') - 1, 0, len(T) - 2); return V[i] + (V[i + 1] - V[i]) * smooth(T[i], T[i + 1], t)


def authored(U1, U2):
    idle, ip = retarget(U1, 'Idle_Loop', True); drv, _ = retarget(U1, 'Driving_Loop', True, plant=False); kn, kp = retarget(U1, 'Fixing_Kneeling', False); lan, lp = retarget(U2, 'Idle_Lantern_Loop', True); grip = drv[0]; relax = idle[0].copy();
    for i_, n_ in enumerate(NAMES):
        if n_[:-5] in FING: relax[i_] = slerp(relax[i_], LQ[i_], .62)
    C = {}; w = lambda t, T, k=1, p=0.: np.sin(2 * PI * (k * t / T + p))
    base_ = LQ.copy(); base_[IDX['pelvis']] = RQ[IDX['pelvis']]
    # ---- riding. Root = the seat of the saddle. +Z = towards the dragon's head.
    from export import SOCKETS
    GL = {nm: (lp, lr) for nm, par, lp, lr in SOCKETS(RP, SK['rot'])}; HANDLE = A3(.165, .468, .672); FW, PL = A3(-.06, -.30, .95), A3(-.05, -.95, -.30)  # the dragon saddle's two horns, relative to the seat
    def wrist(p, sd, grip_at, fwd, palm):
        """where the wrist must be for the palm to close on a point"""
        q = p.q.copy(); p.hand(sd, fwd, palm); G, _ = fk(p.q, p.pel); w_ = grip_at - qrot(G[IDX[f'hand_{sd}']], GL[f'grip_{sd}'][0]); p.q = q; return w_
    def ride(t, T, lean, seat, knee, foot, look, sway=1., twist=0., rh=None, headyaw=0., arch=0., pole=(.85, -.55, -.35)):
        b = w(t, T, 1); b2 = w(t, T, 2, .1); p = Pose(base_, A3(0, seat[0] + .008 * b * sway, seat[1] + .006 * w(t, T, 1, .25) * sway)); p.turn('pelvis', (1, 0, 0), lean * .42 + 1.4 * b * sway); p.turn('pelvis', (0, 0, 1), 1.0 * w(t, T, 1, .4) * sway); p.spread((1, 0, 0), lean * .58 - 2.0 * w(t, T, 1, -.08) * sway - arch)
        if twist: p.spread((0, 1, 0), twist)
        for sd, sg in (('l', 1), ('r', -1)): p.reach(sd, 'leg', (foot[0] * sg, foot[1] + .005 * b * sway, foot[2]), (knee[0] * sg, knee[1], knee[2])); p.foot(sd, foot[4] * sg, foot[3] + 3 * b * sway, -foot[5] * sg); p.turn(f'clavicle_{sd}', (1, 0, 0), 4)
        for sd, sg in (('l', 1), ('r', -1)):
            fw, pl = FW * [sg, 1, 1], PL * [sg, 1, 1]; tg = wrist(p, sd, HANDLE * [sg, 1, 1], fw, pl); po = A3(pole[0] * sg, pole[1], pole[2])
            if sd == 'r' and rh: d_, po2, f2, p2, k = rh; tg = tg * (1 - k) + d_ * k; po = po * (1 - k) + po2 * k; fw = norm(fw * (1 - k) + f2 * k); pl = norm(pl * (1 - k) + p2 * k)
            p.reach(sd, 'arm', tg, po); p.hand(sd, fw, pl)
        p.fingers(grip, 'l'); p.fingers(grip if not rh or rh[4] < .35 else relax, 'r'); G, _ = fk(p.q, p.pel); fc = qrot(qmul(G[IDX['neck_01']], qinv(RQ[IDX['neck_01']])), A3(0, 0, 1)); pit = np.degrees(np.arcsin(np.clip(fc[1], -1, 1))); p.turn('neck_01', (1, 0, 0), (pit + look) * .5); p.turn('Head', (1, 0, 0), (pit + look) * .5 + 1.2 * b * sway)
        if headyaw: p.turn('neck_01', (0, 1, 0), headyaw * .4); p.turn('Head', (0, 1, 0), headyaw * .6)
        return p
    SIT = dict(lean=25, seat=(.172, -.055), knee=(.75, .75, .9), foot=(.655, -.285, .06, 6, 24, 16))
    C['ride_idle'] = (*series(lambda t: ride(t, 3.2, **SIT, look=3, headyaw=5 * w(t, 3.2, 1, .3)), 3.2, True), True, dict(wind=(0, -.3, -9.), turb=.18), 'Astride the dragon saddle, both hands on its horns. Root = the SEAT point.')
    LOW = dict(lean=66, seat=(.235, -.17), knee=(.75, .85, .9), foot=(.625, -.235, -.06, 26, 20, 14))
    C['ride_low'] = (*series(lambda t: ride(t, .8, **LOW, look=-4, arch=8, sway=.45, pole=(.95, -.10, -.35)), .8, True), True, dict(wind=(0, .5, -34.), turb=.10), 'Chest down along the neck for dives.')
    def rlb(t): k = smooth(.0, .7, t) * smooth(3.0, 2.2, t); return ride(t, 1.6, **dict(SIT, lean=25 - 9 * k), look=3 - 4 * k, twist=-46 * k, rh=(A3(-.27, .27 + .12 * np.sin(PI * k), -.36), A3(-1.05, -.4, -.8), A3(-.35, -.6, -.7), A3(.3, -.8, .5), k), headyaw=-68 * k)
    C['ride_look_back'] = (*series(rlb, 3.0, False), False, dict(wind=(0, -.3, -9.), turb=.15), 'One-shot: twists round over the right shoulder and back.')
    def rcast(t):
        k = smooth(.0, .28, t) * smooth(1.15, .70, t); th = smooth(.24, .36, t) * smooth(.75, .5, t); d_ = A3(-.28, .74, .08) * (1 - th) + A3(-.15, .72, .60) * th; return ride(t, 1.2, **dict(SIT, lean=25 + 4 * th), look=2, sway=.6, twist=14 * k * (1 - 1.6 * th), rh=(d_, A3(-.9, -.45, -.3), norm(A3(-.1, .8, .5) * (1 - th) + A3(.05, .75, .65) * th), norm(A3(.1, -.25, .95)), k))
    C['ride_cast'] = (*series(rcast, 1.2, False), False, dict(wind=(0, -.3, -9.), turb=.15, hit=.34), 'Throw a spell from the saddle with the right hand.')
    def rsw(t):
        """a sword blow down and back along the dragon's right side"""
        k = smooth(.0, .30, t) * smooth(1.30, .85, t); th = smooth(.32, .50, t) * smooth(1.05, .75, t); d_ = A3(-.34, .96, -.12) * (1 - th) + A3(-.62, .34, .12) * th + A3(-.22, .10, .30) * np.sin(PI * th); return ride(t, 1.3, **dict(SIT, lean=23 + 8 * th), look=8 * th, sway=.5, twist=k * (-18 + 30 * th), rh=(d_, A3(-.9, -.3, -.5), norm(A3(-.1, .75, .45) * (1 - th) + A3(-.55, -.55, .60) * th), norm(A3(.75, .1, .5) * (1 - th) + A3(.55, -.75, -.1) * th), k), headyaw=-26 * th)
    C['ride_sword'] = (*series(rsw, 1.3, False), False, dict(wind=(0, -.3, -9.), turb=.15, hit=.45), 'Sword blow from the saddle, down the right side.')
    # leaning, for blending with the dragon's own roll and pitch
    def tilt(sx, back=0.):
        def f(t):
            T = 1.6; k = dict(SIT, lean=24 - 11 * back, seat=(.172, -.055 - .03 * back)); p0 = ride(t, T, **k, look=2 - 6 * back, sway=.7, headyaw=14 * sx, pole=(.85, -.6, -.35 + .2 * back))
            if not sx: return p0
            q = p0; q.turn('pelvis', (0, 0, 1), -5 * sx); q.spread((0, 0, 1), -19 * sx); G, P = fk(q.q, q.pel)
            for sd, sg in (('l', 1), ('r', -1)): q.reach(sd, 'leg', (SIT['foot'][0] * sg, SIT['foot'][1], SIT['foot'][2]), (.75 * sg, .75, .9)); q.foot(sd, 24 * sg, 6, -16 * sg); fw, pl = FW * [sg, 1, 1], PL * [sg, 1, 1]; tg = wrist(q, sd, HANDLE * [sg, 1, 1], fw, pl); q.reach(sd, 'arm', tg, (.85 * sg, -.55, -.35)); q.hand(sd, fw, pl)
            q.turn('neck_01', (0, 0, 1), 9 * sx); q.turn('Head', (0, 0, 1), 9 * sx); return q
        return f
    W9 = dict(wind=(0, -.3, -9.), turb=.18)
    C['ride_left'] = (*series(tilt(1.), 1.6, True), True, dict(W9, wind=(-2., -.3, -10.)), 'Weight thrown to the left; blend with roll.')
    C['ride_right'] = (*series(tilt(-1.), 1.6, True), True, dict(W9, wind=(2., -.3, -10.)), 'Weight thrown to the right; blend with roll.')
    C['ride_back'] = (*series(tilt(0., 1.), 1.6, True), True, dict(W9, wind=(0, -5., -5.)), 'Sat back on straight arms; climbing, flaring, landing.')
    def rpat(t):
        k = smooth(.0, .55, t) * smooth(2.8, 2.2, t); st_ = np.sin(2 * PI * 1.15 * (t - .5)) * smooth(.45, .7, t) * smooth(2.3, 2.0, t); d_ = A3(-.27, .245 + .02 * np.abs(st_), .80 + .085 * st_); return ride(t, 1.4, **dict(SIT, lean=25 + 25 * k, seat=(.172, -.055 + .05 * k)), look=22 * k, sway=.7, twist=14 * k, rh=(d_, A3(-.95, .1, -.3), norm(A3(.10, -.42, .85)), norm(A3(.45, -.85, -.15)), k), headyaw=-12 * k)
    C['ride_pat'] = (*series(rpat, 2.8, False), False, W9, 'Leans down and strokes the side of the dragon\'s neck, right hand.')
    # getting on and off. Root = the seat throughout.
    def lerp(a, b, k): return A3(*a) * (1 - k) + A3(*b) * k
    def mount(t):
        """starts hanging off the horns on the dragon's left side, one foot braced; swings the right leg over and settles"""
        up = smooth(.0, .55, t); ov = smooth(.40, 1.05, t); st_ = smooth(.95, 1.5, t); pel = A3(*key(t, [(0, (.80, -.42, -.02)), (.45, (.50, .20, .10)), (.85, (.20, .48, .06)), (1.15, (.03, .36, -.05)), (1.5, (0, SIT['seat'][0], SIT['seat'][1])), (1.7, (0, SIT['seat'][0], SIT['seat'][1]))])); p = Pose(base_, pel); p.turn('pelvis', (0, 0, 1), 26 * (1 - ov) - 10 * np.sin(PI * ov)); p.turn('pelvis', (1, 0, 0), 8 + 26 * np.sin(PI * ov) + SIT['lean'] * .42 * st_); p.spread((1, 0, 0), 26 * (1 - st_) + SIT['lean'] * .58 * st_); p.spread((0, 0, 1), 10 * (1 - ov))
        fl = lerp((.70, -.62, .06), (SIT['foot'][0], SIT['foot'][1], SIT['foot'][2]), smooth(.55, 1.4, t)); fr = A3(*key(t, [(0, (.66, -1.02, -.16)), (.35, (.74, -.72, -.32)), (.68, (.50, .18, -.58)), (.95, (-.22, .52, -.52)), (1.25, (-.62, .02, -.12)), (1.5, (-SIT['foot'][0], SIT['foot'][1], SIT['foot'][2])), (1.7, (-SIT['foot'][0], SIT['foot'][1], SIT['foot'][2]))])); p.reach('l', 'leg', fl, lerp((.6, .5, 1.), SIT['knee'], ov)); p.reach('r', 'leg', fr, lerp((.5, .2, 1.), (-SIT['knee'][0], SIT['knee'][1], SIT['knee'][2]), ov)); p.foot('l', 24, 6, -16 * ov); p.foot('r', -24 * ov, 30 * np.sin(PI * smooth(.2, 1.3, t)), 16 * ov)
        for sd, sg in (('l', 1), ('r', -1)): fw, pl = FW * [sg, 1, 1], PL * [sg, 1, 1]; tg = wrist(p, sd, HANDLE * [sg, 1, 1], fw, pl); p.reach(sd, 'arm', tg, (.85 * sg, -.6, -.35)); p.hand(sd, fw, pl)
        p.fingers(grip); G, _ = fk(p.q, p.pel); fc = qrot(qmul(G[IDX['neck_01']], qinv(RQ[IDX['neck_01']])), A3(0, 0, 1)); pit = np.degrees(np.arcsin(np.clip(fc[1], -1, 1))); p.turn('neck_01', (1, 0, 0), (pit + 6) * .5); p.turn('Head', (1, 0, 0), (pit + 6) * .5); return p
    C['mount'] = (*series(mount, 1.7, False), False, dict(wind=(0, 0, -1.), turb=.2), 'Root = seat. Starts hanging from the saddle horns on the dragon\'s left (pelvis 0.80 m left, 0.42 m below the seat), ends in ride_idle.')
    def leap(t):
        """hands leave the horns, feet find the saddle, and out into the air"""
        cr = smooth(.0, .32, t); go = smooth(.36, .62, t); sp = smooth(.50, .95, t); y = SIT['seat'][0] + .24 * cr - .05 * np.sin(PI * smooth(.2, .42, t)) + 1.05 * go * (1 - .1 * go) ; pel = A3(-.10 * cr - .55 * go, y, SIT['seat'][1] - .02 * cr + .10 * go); p = Pose(base_, pel); p.turn('pelvis', (1, 0, 0), SIT['lean'] * .42 + 22 * cr * (1 - go) + 48 * sp); p.spread((1, 0, 0), SIT['lean'] * .58 + 24 * cr * (1 - go) - 40 * sp); p.turn('pelvis', (0, 0, 1), 9 * go)
        for sd, sg in (('l', 1), ('r', -1)): sit_ = A3(SIT['foot'][0] * sg, *SIT['foot'][1:3]); on = A3(.20 * sg, .115, -.10 + .10 * (sd == 'l')); G, P = fk(p.q, p.pel); hp = P[IDX['thigh_' + sd]]; air = hp + A3(.16 * sg, -.62 + .30 * sp, -.24 - .30 * sp + (.16 if sd == 'l' else 0)); f_ = lerp(sit_, on, cr); f_ = lerp(f_, air, smooth(.46, .66, t)); f_[1] += .16 * np.sin(PI * cr) * (t < .33); p.reach(sd, 'leg', f_, (.8 * sg, .6 * (1 - go), .9)); p.foot(sd, 24 * sg * (1 - cr), 6 + 60 * sp, -16 * sg * (1 - cr))
        for sd, sg in (('l', 1), ('r', -1)): fw, pl = norm(lerp(FW * [sg, 1, 1], (.70 * sg, .40, .45), go)), norm(lerp(PL * [sg, 1, 1], (0, -1, .1), go)); tg = wrist(p, sd, HANDLE * [sg, 1, 1], fw, pl); G, P = fk(p.q, p.pel); S_ = P[IDX['upperarm_' + sd]]; tg = lerp(tg, S_ + A3(.42 * sg, .24, .12), smooth(.33, .72, t)); p.reach(sd, 'arm', tg, (.85 * sg, -.5, -.5)); p.hand(sd, fw, pl)
        p.fingers(grip if t < .36 else relax); G, _ = fk(p.q, p.pel); fc = qrot(qmul(G[IDX['neck_01']], qinv(RQ[IDX['neck_01']])), A3(0, 0, 1)); pit = np.degrees(np.arcsin(np.clip(fc[1], -1, 1))); p.turn('neck_01', (1, 0, 0), np.clip(pit + 14, -40, 40) * .5); p.turn('Head', (1, 0, 0), np.clip(pit + 14, -40, 40) * .5); return p
    C['ride_leap'] = (*series(leap, .95, False), False, dict(wind=(0, 0, -10.), turb=.2, hit=.40), 'Stands up on the saddle and leaps off to the right. Root = seat. Feet leave at the hit time; ends in the shape of freefall with the pelvis 0.65 m right, 1.3 m above the seat.')
    def dive(t):
        T = .8; a = w(t, T, 1); p = Pose(base_, A3(0, .95, 0)); p.turn('pelvis', (1, 0, 0), 152 + 1.5 * a); p.spread((1, 0, 0), -6); G, P = fk(p.q, p.pel)
        for sd, sg in (('l', 1), ('r', -1)): S_ = P[IDX[f'upperarm_{sd}']]; H = P[IDX[f'thigh_{sd}']]; p.reach(sd, 'arm', S_ + A3(.20 * sg, .47 + .01 * a, -.16), (.8 * sg, -.1, -.5)); p.hand(sd, (.15 * sg, .95, -.25), (-.9 * sg, .1, -.2)); p.reach(sd, 'leg', H + A3(.05 * sg, .80, -.20 + (.07 if sd == 'l' else 0)), (.2 * sg, .2, 1)); G2, _ = fk(p.q, p.pel); g = qmul(axang(A3(1, 0, 0), np.deg2rad(205)), RQ[IDX[f'foot_{sd}']]); set_global(p.q, G2, IDX[f'foot_{sd}'], g)
        p.fingers(relax); p.turn('neck_01', (1, 0, 0), -22); p.turn('Head', (1, 0, 0), -26 + a); return p
    C['freefall_dive'] = (*series(dive, .8, True), True, dict(wind=(0, 42., -8.), turb=.12), 'Head-down dive, arms swept back. Pelvis 0.95 m above root.')
    # ---- talking with the hands
    li0 = len(idle) - 1
    def gest(T, fr, fl=None, head=None, nod=0.):
        def f(t):
            k = int(t * FPS) % li0; p = Pose(idle[k], ip[k]); G, P = fk(p.q, p.pel); u = smooth(0, .45, t) * smooth(T, T - .55, t)
            for sd, fn in (('r', fr), ('l', fl)):
                if fn is None: continue
                sg = 1 if sd == 'l' else -1; h0 = P[IDX['hand_' + sd]]; h1, fw, pl, sh = fn(t); p.turn('clavicle_' + sd, (0, 0, 1), sg * sh * u); p.reach(sd, 'arm', h0 * (1 - u) + A3(*h1) * u + A3(.05 * sg, 0, .08) * np.sin(PI * u), (.55 * sg, -.9, -.30)); q0 = p.q[IDX['hand_' + sd]].copy(); p.hand(sd, fw, pl); p.q[IDX['hand_' + sd]] = slerp(q0, p.q[IDX['hand_' + sd]], u)
            if head: y_, x_, z_ = head(t); p.turn('Head', (0, 1, 0), y_ * u * .6); p.turn('neck_01', (0, 1, 0), y_ * u * .4); p.turn('Head', (1, 0, 0), x_ * u); p.turn('Head', (0, 0, 1), z_ * u)
            p.turn('spine_03', (0, 1, 0), (head(t)[0] if head else 0) * .25 * u); return p
        return (*series(f, T, False), False, dict())
    point = grip.copy()
    for n_ in ('index_01_r', 'index_02_r', 'index_03_r'): point[IDX[n_]] = LQ[IDX[n_]]
    C['talk_point'] = (*gest(3.0, lambda t: ((-.44, 1.50 + .008 * np.sin(5 * t), .46), (-.55, .16, .80), (.55, -.75, .35), 6), None, lambda t: (-26 + 34 * smooth(1.5, 2.0, t), -3, 0)), 'Points at the horizon to the right, then looks back at you.')
    for f_ in range(len(C['talk_point'][0])): 
        u = smooth(.2, .5, f_ / FPS) * smooth(2.9, 2.5, f_ / FPS)
        for i_, n_ in enumerate(NAMES):
            if n_[:-5] in FING and n_.endswith('_r'): C['talk_point'][0][f_, i_] = slerp(C['talk_point'][0][f_, i_], point[i_], u)
    C['talk_shrug'] = (*gest(2.2, lambda t: ((-.36, 1.16 + .03 * np.sin(PI * smooth(.3, 1.2, t)), .26), (-.62, .10, .75), (-.10, .95, .10), 17), lambda t: ((.35, 1.14 + .03 * np.sin(PI * smooth(.3, 1.2, t)), .27), (.62, .10, .75), (.10, .95, .10), 17), lambda t: (0, 2, 9)), 'Both palms up, head on one side.')
    C['talk_heart'] = (*gest(3.0, lambda t: ((-.055, 1.315, .245), (.90, .30, -.10), (.15, .05, -1), 2), None, lambda t: (0, 12 * np.sin(PI * smooth(.5, 2.4, t)), 0)), 'Hand to the breast and a small bow of the head; thanks, grief or an oath.')
    C['talk_open'] = (*gest(2.6, lambda t: ((-.30 - .05 * np.sin(3.1 * t), 1.20 + .05 * np.sin(4.3 * t), .34), (-.30, .25, .90), (.35, .80, .25), 3), lambda t: ((.27, 1.10 + .04 * np.sin(3.7 * t + 1), .32), (.30, .15, .92), (-.35, .85, .20), 2), lambda t: (7 * np.sin(2.2 * t), 3 * np.sin(4.1 * t), 2 * np.sin(1.7 * t))), 'Explaining something with both hands.')
    def pet(t):
        T = 3.6; k = int(t * FPS) % li0; p = Pose(idle[k], ip[k]); s_ = np.sin(2 * PI * t / 1.8); p.spread((1, 0, 0), 7); p.reach('r', 'arm', (-.10, 1.42 + .05 * s_, .50 + .015 * np.cos(2 * PI * t / 1.8)), (-.7, -.8, -.1)); p.hand('r', norm(A3(.10, .75, .55)), norm(A3(0, -.45, .9))); p.fingers(relax); p.turn('Head', (1, 0, 0), -5); p.turn('Head', (0, 0, 1), 5 * np.sin(2 * PI * t / T)); return p
    C['pet_dragon'] = (*series(pet, 3.6, True), True, dict(), 'Stands stroking a muzzle about 1.4 m up and 0.6 m in front, right hand.')
    # ---- hauling the great bell's rope on one knee
    kq, kpel = kn[78], kp[78]
    def bell(t):
        T = 2.6; u = t / T; d = smooth(.0, .40, u) if u < .40 else (1. if u < .54 else 1 - smooth(.54, 1., u)); p = Pose(kq, kpel + A3(0, -.035 * d + .015 * (1 - d), .01 - .05 * d)); G, P = fk(kq, kpel); fl, fr = P[IDX['foot_l']], P[IDX['foot_r']]; gl, gr = G[IDX['foot_l']], G[IDX['foot_r']]
        cur = qmul(G[IDX['spine_03']], qinv(RQ[IDX['spine_03']])); f = qrot(cur, A3(0, 1., 0)); pit0 = np.degrees(np.arctan2(f[2], f[1])); p.spread((1, 0, 0), -pit0 * .85 + (-14 + 44 * d)); p.reach('l', 'leg', fl, qrot(qmul(G[IDX['thigh_l']], qinv(RQ[IDX['thigh_l']])), A3(0, 0, 1))); p.reach('r', 'leg', fr, qrot(qmul(G[IDX['thigh_r']], qinv(RQ[IDX['thigh_r']])), A3(0, 0, 1)))
        y = 1.62 - .92 * d; z = kpel[2] + .30 - .05 * np.sin(PI * d); x = kpel[0]
        for sd, sg, dy in (('l', 1, -.10), ('r', -1, .10)): p.turn(f'clavicle_{sd}', (0, 0, 1), sg * 14 * (1 - d)); p.reach(sd, 'arm', (x + .012 * sg, y + dy, z), (.8 * sg, -.55, -.15)); p.hand(sd, (-.75 * sg, .15 + .4 * (1 - d), .55), (-.45 * sg, -.05, -.85))
        p.fingers(grip); G, _ = fk(p.q, p.pel); fc = qrot(qmul(G[IDX['neck_01']], qinv(RQ[IDX['neck_01']])), A3(0, 0, 1)); pit = np.degrees(np.arcsin(np.clip(fc[1], -1, 1))); p.turn('neck_01', (1, 0, 0), pit * .5 - 14 * (1 - d) + 6 * d); p.turn('Head', (1, 0, 0), pit * .5 - 14 * (1 - d) + 6 * d); return p
    C['kneel_bell_pull'] = (*series(bell, 2.6, True), True, dict(hit=1.04), 'On one knee, hauling a rope that hangs 0.30 m in front of the pelvis (x = pelvis x). Bell stroke at hit time.')
    # ---- Lowlantern's lantern signs
    li = len(idle) - 1
    def sign(t):
        T = 6.4; k = int(t * FPS) % li; p = Pose(idle[k], ip[k]); h = key(t, [(0, (-.27, 1.02, .22)), (1.0, (-.20, 1.86, .30)), (1.7, (-.20, 1.88, .30)), (2.3, (-.62, 1.62, .22)), (2.9, (.16, 1.66, .44)), (3.5, (-.62, 1.62, .22)), (4.1, (-.18, 1.80, .34)), (4.6, (-.18, 1.52, .42)), (5.0, (-.18, 1.80, .34)), (6.4, (-.27, 1.02, .22))]); up = smooth(1.1, 1.7, h[1]); p.turn('spine_03', (0, 1, 0), (h[0] + .25) * 22); p.turn('clavicle_r', (0, 0, 1), -16 * up); p.reach('r', 'arm', h, (-.8, -.7 + .3 * up, -.25)); p.hand('r', norm(A3(-.10, .55 * up - .25, .85)), (.9, .1, .1)); p.fingers(lan[0], 'r'); p.turn('neck_01', (1, 0, 0), -7 * up); p.turn('Head', (1, 0, 0), -7 * up); p.turn('Head', (0, 1, 0), (h[0] + .25) * 30); return p
    C['lantern_sign'] = (*series(sign, 6.4, True), True, dict(), 'Slow lantern signals with the right hand (grip_r holds the lantern).')
    # ---- falling and being caught
    def fall(t):
        T = 1.6; a, b, c = w(t, T, 1), w(t, T, 2, .2), w(t, T, 3, .5); p = Pose(base_, A3(0, .95 + .015 * a, 0)); p.turn('pelvis', (1, 0, 0), 74 + 2.5 * a); p.turn('pelvis', (0, 0, 1), 3 * b); p.spread((1, 0, 0), -26 + 3 * b); G, P = fk(p.q, p.pel)
        for sd, sg, ph in (('l', 1, 0.), ('r', -1, .37)):
            S_ = P[IDX[f'upperarm_{sd}']]; o = w(t, T, 2, ph) * .035; p.reach(sd, 'arm', S_ + A3(.44 * sg, .17 + o, .18 + o * .5), (.55 * sg, -.2, -.75)); p.hand(sd, (.75 * sg, .35, .45), (0, -1, .1)); H = P[IDX[f'thigh_{sd}']]; p.reach(sd, 'leg', H + A3(.20 * sg, .30 + o * .8 + (.04 if sd == 'l' else 0), -.60 + (.10 if sd == 'l' else 0)), (.45 * sg, -.9, .1)); G2, _ = fk(p.q, p.pel); i = IDX[f'foot_{sd}']; g = qmul(axang(A3(1, 0, 0), np.deg2rad(118)), RQ[i]); set_global(p.q, G2, i, g)
        p.fingers(relax); G, _ = fk(p.q, p.pel); p.turn('neck_01', (1, 0, 0), -24); p.turn('Head', (1, 0, 0), -22 + 3 * a); return p
    C['freefall'] = (*series(fall, 1.6, True), True, dict(wind=(0, 15., -20.), turb=.20), 'Belly-down skydive, 1.6 s loop. Pelvis 0.95 m above root.')
    def caught(t):
        T = 2.0; a, b = w(t, T, 1), w(t, T, 1, .22); p = Pose(base_, A3(.012 * b, .92 + .008 * a, .03 * a)); p.turn('pelvis', (1, 0, 0), -4 + 6 * a); p.spread((1, 0, 0), -10 - 3 * a)
        for sd, sg in (('l', 1), ('r', -1)): p.turn(f'clavicle_{sd}', (0, 0, 1), sg * 30); p.reach(sd, 'arm', (.17 * sg, 1.985 - (.02 if sd == 'l' else 0), .10), (.8 * sg, -.2, .5)); p.hand(sd, (-.15 * sg, .95, .15), (0, .1, 1)); d = w(t, T, 1, .1 if sd == 'l' else -.06); p.reach(sd, 'leg', (.10 * sg, .14 + (.10 if sd == 'l' else 0) + .02 * d, -.10 + .11 * d + (-.10 if sd == 'l' else 0)), (.15 * sg, .1, 1)); p.foot(sd, 8 * sg, 38 + 6 * d)
        p.fingers(grip); p.turn('neck_01', (1, 0, 0), -14); p.turn('Head', (1, 0, 0), -16); return p
    C['reach_up'] = (*series(caught, 2.0, True), True, dict(wind=(0, 6., -6.), turb=.25), 'Hanging by both hands from something 2.0 m above root (a claw).')
    def wave(t):
        T = 2.6; k = int(t * FPS) % li; p = Pose(idle[k], ip[k]); u = smooth(0, .45, t) * smooth(2.6, 2.1, t); G, P = fk(p.q, p.pel); h0 = P[IDX['hand_r']]; h1 = A3(-.40 + .085 * np.sin(2 * PI * 1.9 * t), 1.66, .22); p.turn('clavicle_r', (0, 0, 1), -8 * u); p.reach('r', 'arm', h0 * (1 - u) + h1 * u + A3(-.06, 0, .10) * np.sin(PI * u), (-.75, -.6, -.35)); g0, _ = fk(p.q, p.pel); q0 = p.q[IDX['hand_r']].copy(); p.hand('r', (.22 * np.sin(2 * PI * 1.9 * t + .5), 1, .1), (.1, 0, 1)); p.q[IDX['hand_r']] = slerp(q0, p.q[IDX['hand_r']], u); p.turn('Head', (0, 0, 1), 3 * u); return p
    C['wave'] = (*series(wave, 2.6, False), False, dict(), 'Friendly wave, right hand.')
    return C


# name -> (library, source clip, loop, options)
MAP = dict(idle=(1, 'Idle_Loop', 1), idle_talk=(1, 'Idle_Talking_Loop', 1), idle_arms_folded=(2, 'Idle_FoldArms_Loop', 1), idle_torch=(1, 'Idle_Torch_Loop', 1), idle_lantern=(2, 'Idle_Lantern_Loop', 1), idle_call=(2, 'Idle_Rail_Call', 0), walk=(1, 'Walk_Loop', 1), walk_formal=(1, 'Walk_Formal_Loop', 1), jog=(1, 'Jog_Fwd_Loop', 1), sprint=(1, 'Sprint_Loop', 1), crouch_idle=(1, 'Crouch_Idle_Loop', 1), crouch_walk=(1, 'Crouch_Fwd_Loop', 1), sit_enter=(1, 'Sitting_Enter', 0), sit_idle=(1, 'Sitting_Idle_Loop', 1), sit_talk=(1, 'Sitting_Talking_Loop', 1), sit_exit=(1, 'Sitting_Exit', 0), sword_idle=(1, 'Sword_Idle', 1), sword_a=(2, 'Sword_Regular_A', 0), sword_a_rec=(2, 'Sword_Regular_A_Rec', 0), sword_b=(2, 'Sword_Regular_B', 0), sword_b_rec=(2, 'Sword_Regular_B_Rec', 0), sword_c=(2, 'Sword_Regular_C', 0), sword_heavy=(2, 'Sword_Heavy_Combo', 0), sword_dash=(2, 'Sword_Dash', 0), block=(2, 'Sword_Block', 0), block_idle=(2, 'Idle_Shield_Loop', 1), block_hit=(2, 'Idle_Shield_Break', 0), shield_bash=(2, 'Shield_OneShot', 0), dodge=(1, 'Roll', 0), spell_enter=(1, 'Spell_Simple_Enter', 0), spell_idle=(1, 'Spell_Simple_Idle_Loop', 1), spell_shoot=(1, 'Spell_Simple_Shoot', 0), spell_exit=(1, 'Spell_Simple_Exit', 0), hit_chest=(1, 'Hit_Chest', 0), hit_head=(1, 'Hit_Head', 0), hit_knockback=(2, 'Hit_Knockback', 0), death=(1, 'Death01', 0), get_up=(2, 'LayToIdle', 0), jump_start=(1, 'Jump_Start', 0), jump_loop=(1, 'Jump_Loop', 1), jump_land=(1, 'Jump_Land', 0), climb_up=(2, 'ClimbUp_1m', 0), kneel_fix=(1, 'Fixing_Kneeling', 0), interact=(1, 'Interact', 0), pickup=(1, 'PickUp_Table', 0), farm_harvest=(2, 'Farm_Harvest', 0), farm_plant=(2, 'Farm_PlantSeed', 0), farm_water=(2, 'Farm_Watering', 0), chop=(2, 'TreeChopping_Loop', 1), carry_walk=(2, 'Walk_Carry_Loop', 1), push=(1, 'Push_Loop', 1), throw=(2, 'OverhandThrow', 0), dance=(1, 'Dance_Loop', 1), consume=(2, 'Consume', 0), yes=(2, 'Yes', 0), no=(2, 'Idle_No_Loop', 1), swim_idle=(1, 'Swim_Idle_Loop', 1), swim=(1, 'Swim_Fwd_Loop', 1), unsaid_idle=(2, 'Zombie_Idle_Loop', 1), unsaid_walk=(2, 'Zombie_Walk_Fwd_Loop', 1), unsaid_scratch=(2, 'Zombie_Scratch', 0))


def grips(q, pel):
    from export import SOCKETS
    G, P = fk(q, pel); r = {}
    for nm, par, lp, lr in SOCKETS(RP, SK['rot']): i = IDX[par]; g = qmul(G[:, i], np.tile(lr, (len(q), 1))); r[nm] = (P[:, i] + qrot(G[:, i], np.tile(lp, (len(q), 1))), g)
    return r


def measure(name, q, pel, loop, opt):
    G, P = fk(q, pel); m = {}; F = len(q)
    if name in ('walk', 'walk_formal', 'jog', 'sprint', 'crouch_walk', 'carry_walk', 'push', 'unsaid_walk'):
        v = []
        for sd in 'lr':
            for j in ('ball', 'foot'):
                p = P[:, IDX[f'{j}_{sd}']]; vz = -np.gradient(p[:, 2]) * FPS; lo = p[:, 1].min(); k = p[:, 1] < lo + .022; v.append(vz[k & (vz > 0)])
        v = np.concatenate(v); m['speed'] = round(float(np.median(v[v > .75 * np.percentile(v, 95)])), 2)
    if name.startswith('sword_') and name != 'sword_idle' and 'rec' not in name or name in ('chop', 'shield_bash', 'unsaid_scratch', 'spell_shoot', 'throw'):
        side = 'l' if name == 'shield_bash' else 'r'; gp, gq = grips(q, pel)['grip_' + side]; tip = gp + qrot(gq, np.tile([0, .85 if 'sword' in name or name == 'chop' else .05, 0], (F, 1))); sp = np.linalg.norm(np.gradient(tip, axis=0), axis=1) * FPS; from_ = np.array([sp[max(i - 1, 0):i + 2].mean() for i in range(F)]); pk = [i for i in range(1, F - 1) if from_[i] >= from_[i - 1] and from_[i] > from_[i + 1] and from_[i] > .62 * from_.max()]; o = []
        for i in pk:
            if not o or i - o[-1] > 8: o.append(i)
            elif from_[i] > from_[o[-1]]: o[-1] = i
        m['hits'] = [round(i / FPS, 2) for i in o]
    return m


def build_all(only=None, log=print):
    U1, U2 = Src(UAL1), Src(UAL2); out = {}; WIND = dict(walk=1.3, walk_formal=1.2, jog=3.4, sprint=6.2, dodge=4., sword_dash=5., unsaid_walk=.6, crouch_walk=.8, carry_walk=.8, jump_loop=0, swim=1.)
    for n, (lib, src, loop) in MAP.items():
        if only and n not in only: continue
        q, pel = retarget(U1 if lib == 1 else U2, src, bool(loop)); q = twist_forearm(q); up = 7. if n == 'jump_loop' else .0; q = cloak(q, pel, bool(loop), (0, up, -WIND.get(n, .15)), .12 if n in WIND else .25, floor=-99 if n.startswith(('swim', 'jump')) else .015); m = measure(n, q, pel, loop, {}); out[n] = dict(q=q, pel=pel, loop=bool(loop), src=f'UAL{lib} {src}', **m); log(n, len(q), m)
    for n, (q, pel, loop, opt, note) in authored(U1, U2).items():
        if only and n not in only: continue
        q = twist_forearm(q); q = cloak(q, pel, loop, opt.get('wind', (0, 0, -.15)), opt.get('turb', .25), floor=-99 if n.startswith(('ride', 'free', 'mount', 'reach')) else .015); out[n] = dict(q=q, pel=pel, loop=loop, src='authored', note=note); log(n, len(q))
        if 'hit' in opt: out[n]['hits'] = [opt['hit']]
    return out


def write_anims(path, clips):
    from export import add_skeleton
    g = GLB(); g.node(name='people', children=[]); b = add_skeleton(g, None, False); g.j['nodes'][0]['children'] = [b]; g.j['scenes'][0]['nodes'] = [0]; g.j['skins'] = []; g.b = bytearray(); g.j['accessors'] = []; g.j['bufferViews'] = []; ts = {}
    def tacc(F):
        if F not in ts: ts[F] = g.acc((np.arange(F) / FPS).astype(np.float32), 'SCALAR', minmax=True)
        return ts[F]
    for n, c in clips.items():
        sm, ch = [], []; F = len(c['q'])
        for i, nm in enumerate(NAMES):
            if nm in ('root', 'eye_l', 'eye_r'): continue
            q = c['q'][:, i].copy(); 
            for f in range(1, F):
                if (q[f] * q[f - 1]).sum() < 0: q[f] *= -1
            const = np.abs(q - q[0]).max() < 6e-4; q = q[:1] if const else q; sm.append(dict(input=tacc(len(q)), output=g.acc(np.round(np.clip(q, -1, 1) * 32767).astype(np.int16), 'VEC4', normalized=True), interpolation='LINEAR')); ch.append(dict(sampler=len(sm) - 1, target=dict(node=b + i, path='rotation')))
        p = c['pel'].astype(np.float32); p = p[:1] if np.abs(p - p[0]).max() < 2e-4 else p; sm.append(dict(input=tacc(len(p)), output=g.acc(p, 'VEC3'), interpolation='LINEAR')); ch.append(dict(sampler=len(sm) - 1, target=dict(node=b + IDX['pelvis'], path='translation'))); g.j['animations'].append(dict(name=n, samplers=sm, channels=ch))
    g.save(path)


OPEN = dict(idle=.62, idle_talk=.35, idle_call=.4, walk=.55, walk_formal=.55, jog=.2, sit_enter=.4, sit_idle=.5, sit_talk=.35, sit_exit=.4, yes=.5, no=.5, crouch_idle=.3, unsaid_idle=.5, unsaid_walk=.5, talk_heart=.45, talk_shrug=.3, talk_open=.3, pet_dragon=.3)


def open_hands(C):
    """The library's default hands are fists; people at peace leave theirs half open."""
    for n, k in OPEN.items():
        if n in C and not C[n].get('opened'):
            for i, nm in enumerate(NAMES):
                if nm[:-5] in FING: C[n]['q'][:, i] = np.array([slerp(x, LQ[i], k) for x in C[n]['q'][:, i]])
            C[n]['opened'] = True


if __name__ == '__main__':  # python anims.py [clip,...] : named clips only are rebuilt and merged into the saved set
    import pickle; t0 = time.time(); only = sys.argv[1].split(',') if len(sys.argv) > 1 else None; C = build_all(only); open_hands(C); os.makedirs(WORK + '/raw', exist_ok=True); pk = WORK + '/raw/clips.pkl'; full = C
    if only:
        write_anims(WORK + '/raw/anims_t.glb', C)
        if os.path.exists(pk): full = pickle.load(open(pk, 'rb')); full.update(C)
    if not only or os.path.exists(pk): pickle.dump(full, open(pk, 'wb')); p = WORK + '/raw/anims.glb'; write_anims(p, full); tr = lambda c: (lambda d: dict(travel=[round(float(d[-1][0]), 2), round(float(d[-1][2]), 2)]) if np.hypot(d[:, 0], d[:, 2]).max() > .35 else {})(c['pel'] - c['pel'][0]); json.dump({n: dict(duration=round((len(c['q']) - 1) / FPS, 3), loop=c['loop'], source=c['src'], **tr(c), **{k: c[k] for k in ('speed', 'hits', 'note') if k in c}) for n, c in full.items()}, open(p.replace('.glb', '.json'), 'w'), indent=1); print(os.path.getsize(p), round(time.time() - t0, 1))
