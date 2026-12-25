"""props.py : things to hold. Each part is a grid with its own patch of one small picture, painted here. No scans, nothing borrowed.
Held things: origin in the fist, +Y up the blade, +Z the cutting edge. The shield's face looks along +X (the back of the left hand)."""
from armour import *
OUTP = WORK + '/raw/'


class Prop:
    def __init__(s, W=512, H=1024): s.W, s.H = W, H; s.A = np.full((H, W, 3), .2); s.N = np.zeros((H, W, 3)); s.N[..., 2] = 1; s.O = np.zeros((H, W, 3)); s.O[..., 0] = 1; s.O[..., 1] = .5; s.P, s.Nn, s.UV, s.T = [], [], [], []; s.n = 0

    def part(s, f, rows, cols, box, paint, closed=False, flip=False, size=None):
        """f(k, u) -> P; box = x, y, w, h in the picture; paint(k, u, P) -> colour (linear), height (m), rough, metal"""
        k, u = np.meshgrid(np.linspace(0, 1, rows), np.linspace(0, 1, cols + 1 if closed else cols), indexing='ij'); P = f(k, u); m = k.shape[1]; i = np.arange(rows * m).reshape(rows, m); a, b, c, d = i[:-1, :-1].ravel(), i[:-1, 1:].ravel(), i[1:, :-1].ravel(), i[1:, 1:].ravel(); T = np.concatenate([np.stack([a, c, d], 1), np.stack([a, d, b], 1)]); T = T[:, ::-1] if flip else T; Q = P.reshape(-1, 3); ar = np.linalg.norm(np.cross(Q[T[:, 1]] - Q[T[:, 0]], Q[T[:, 2]] - Q[T[:, 0]]), axis=1); T = T[ar > 1e-10]; N = vn(Q, T)
        if closed: N = N.reshape(rows, m, 3); e = norm(N[:, 0] + N[:, -1]); N[:, 0] = N[:, -1] = e; N = N.reshape(-1, 3)
        x, y, w, h = box; K, U = np.meshgrid((np.arange(h) + .5) / h, (np.arange(w) + .5) / w, indexing='ij'); Pt = f(K, U); A, H, ro, me = paint(K, U, Pt); H = ndi.gaussian_filter(np.broadcast_to(H, K.shape) + 0., .5); gu, gv = np.linalg.norm(np.gradient(Pt, axis=1), axis=-1), np.linalg.norm(np.gradient(Pt, axis=0), axis=-1); nx, ny = -np.gradient(H, axis=1) / np.maximum(gu, 1e-5), np.gradient(H, axis=0) / np.maximum(gv, 1e-5); nn = norm(np.stack([nx, ny, 1 + 0 * nx], -1)); 
        if flip: nn = nn * [1, 1, 1]
        s.A[y:y + h, x:x + w] = A; s.N[y:y + h, x:x + w] = nn; cav = np.clip((ndi.gaussian_filter(H, 5) - H) * 900, 0, .7); s.O[y:y + h, x:x + w] = np.stack([1 - cav, np.broadcast_to(ro, K.shape), np.broadcast_to(me, K.shape)], -1); s.UV.append(np.stack([(x + 1.5 + u * (w - 3)) / s.W, (y + 1.5 + k * (h - 3)) / s.H], -1).reshape(-1, 2)); s.P.append(Q); s.Nn.append(N); s.T.append(T + s.n); s.n += len(Q)

    def save(s, id, q=(86, 88, 82)):
        P, N, UV, T = map(np.concatenate, (s.P, s.Nn, s.UV, s.T)); g = GLB(); t = [g.image(webp(im, qq), name=f'{id}_{nm}') for nm, im, qq in (('base', lin2srgb(s.A), q[0]), ('normal', s.N * .5 + .5, q[1]), ('orm', s.O, q[2]))]; g.j['materials'].append(dict(name=id, pbrMetallicRoughness=dict(baseColorFactor=[1, 1, 1, 1], metallicFactor=1, roughnessFactor=1, baseColorTexture=dict(index=t[0]), metallicRoughnessTexture=dict(index=t[2])), normalTexture=dict(index=t[1]), occlusionTexture=dict(index=t[2]), doubleSided=True)); at = dict(POSITION=g.acc(P.astype(np.float32), 'VEC3', 34962, minmax=True), NORMAL=g.acc(N.astype(np.float32), 'VEC3', 34962), TEXCOORD_0=g.acc(UV.astype(np.float32), 'VEC2', 34962)); g.j['meshes'].append(dict(name=id, primitives=[dict(attributes=at, indices=g.acc(T.astype(np.uint16).ravel(), 'SCALAR', 34963), material=0)])); g.j['scenes'][0]['nodes'] = [g.node(name=id, mesh=0)]; g.save(f'{OUTP}{id}.glb'); print(id, len(T), 'triangles', os.path.getsize(f'{OUTP}{id}.glb'), 'bytes')


L = lambda *c: srgb2lin(np.array(c, float) / 255)
mix = lambda a, b, k: a * (1 - k[..., None]) + b * k[..., None]


def steel(c=(168, 171, 177), ro=.24, wear=.5):
    def f(K, U, P): n1, n2 = noise(P, 30., 3, 3), noise(P * [1, .12, 1], 260., 5, 2); A = L(*c) * (1 + .10 * n1 + .16 * n2)[..., None]; return A, n2 * .00004, np.clip(ro + .10 * n1 * wear + .10 * n2, .12, .6), 1. + 0 * K
    return f


def bronze(c=(188, 146, 90), ro=.32):
    def f(K, U, P): n1, n2 = noise(P, 60., 13, 3), noise(P, 210., 15, 2); pat = smooth(.1, .7, n1 + .3 * n2); A = mix(L(*c) * (1 + .15 * n2)[..., None], L(66, 58, 44) * np.ones(3), pat * .6); return A, n2 * .00012 - pat * .0001, ro + .25 * pat, 1 - .35 * pat
    return f


def hide(c=(58, 38, 28), wrap_=0.):
    def f(K, U, P):
        n1, n2 = noise(P, 70., 23, 3), noise(P, 300., 25, 2); A = L(*c) * (1 + .3 * n1 + .15 * n2)[..., None]; h = n2 * .00012
        if wrap_: z = (K * wrap_ + U) % 1; h = h + .0011 * np.sqrt(np.clip(1 - (2 * z - 1) ** 2, 0, 1)); A = A * (1 - .5 * smooth(.12, .0, np.minimum(z, 1 - z)))[..., None]
        return A, h, .58 + .1 * n1, 0 * K
    return f


def tube(c0, c1, r, sq=1.):  # round thing between two points; r(k) or (rx, rz)
    c0, c1 = A3(*c0), A3(*c1); d = norm(c1 - c0); e = norm(np.cross(d, A3(0, 0, 1) if abs(d[2]) < .9 else A3(0, 1, 0))); g = np.cross(d, e)
    return lambda k, u: c0 + (c1 - c0) * k[..., None] + (r(k) * np.cos(u * 2 * PI))[..., None] * e + (r(k) * sq * np.sin(u * 2 * PI))[..., None] * g


def sword(id='sword', fine=False):
    p = Prop(512, 1024); y0, y1 = .092, .985; ln = y1 - y0
    half = lambda k: (.0255 - .0085 * k) * np.where(k < .90, 1, np.sqrt(np.clip(1 - ((k - .90) / .102) ** 2, 0, 1)) ** 1.15); th = lambda k: .0044 - .0020 * k
    def blade(sg):
        def f(k, u): v = u * 2 - 1; w = half(k); a = np.abs(v); prof = np.interp(a, [0, .16, .30, .40, .93, 1], [.42, .50, .92, 1., .30, .0]); prof = np.where(k > .70, prof + (np.interp(a, [0, 1], [1., 0]) - prof) * smooth(.70, .78, k), prof); return np.stack([sg * th(k) * prof, y0 + ln * k, w * v], -1)
        return f
    def steel_b(K, U, P):
        A, h, ro, me = steel((176, 179, 186), .20)(K, U, P); v = np.abs(U * 2 - 1); edge = smooth(.86, .97, v); ro = ro - .06 * edge; nick = smooth(.52, .75, noise(P * [0, 1, 0], 90., 41, 2)) * edge; A = A * (1 + .25 * edge - .5 * nick)[..., None]; full = smooth(.30, .22, v) * smooth(.72, .68, K); A = A * (1 - .22 * full)[..., None]; ro = ro + .10 * full
        # words let into the fuller: seven strokes for seven bells, in sky-metal
        z = (K - .10) / .042; i = np.floor(z); z = (z % 1) - .5; r_ = np.random.default_rng(7).uniform(-1, 1, (32, 4)); g = r_[np.clip(i, 0, 31).astype(int)]; w = (U * 2 - 1) / .22; s1 = np.minimum(np.abs(w - g[..., 0] * .5 - z * g[..., 1]), np.where(g[..., 2] > 0, np.abs(z - .1 - w * .22), np.abs(np.hypot(w * .8, z * 1.6) - .5) * 1.4)); run = smooth(.17, .09, s1) * (np.abs(z) < .40) * (np.abs(w) < .92) * (i >= 0) * (i < (14 if fine else 7)); A = mix(A, L(205, 156, 92) * np.ones(3), run * .95); return A, h - .00018 * (1 - run) * (run > 0) + .00012 * run, ro + .06 * run, me
    for sg, bx in ((1, 0), (-1, 128)): p.part(blade(sg), 22, 11, (bx, 0, 128, 1024), steel_b, flip=sg < 0)
    br = bronze() if fine else steel((120, 121, 124), .36, 1.)
    def guard(k, u): x = (k * 2 - 1); c = np.stack([0 * k, .086 + .020 * x * x + .010 * np.abs(x) ** 4 - .004 * g1(x, .2), .098 * x], -1); w = .0078 + .0045 * g1(x, .16) + .0035 * smooth(.80, .97, np.abs(x)) - .0085 * smooth(.985, 1., np.abs(x)); return c + np.stack([w * .95 * np.cos(u * 2 * PI), w * np.sin(u * 2 * PI), 0 * k], -1)
    p.part(guard, 19, 8, (256, 0, 128, 256), br, True, True); p.part(tube((0, -.082, 0), (0, .083, 0), lambda k: .0128 + .0022 * np.sin(PI * k) - .0012 * k, 1.25), 9, 10, (384, 0, 128, 384), hide((52, 32, 24), 11.), True); 
    def ring(k, u): a = .62 + k * (2 * PI - .74); c = np.stack([0 * k, -.107 - .0205 * np.cos(a + PI), .0205 * np.sin(a + PI)], -1); o = np.stack([0 * k, -np.cos(a + PI), np.sin(a + PI)], -1); w = .0072 * (1 - .75 * smooth(.88, 1., k) - .75 * smooth(.12, 0., k)); return c + (w * np.cos(u * 2 * PI))[..., None] * o + (w * 1.1 * np.sin(u * 2 * PI))[..., None] * A3(1, 0, 0)
    p.part(ring, 20, 8, (256, 256, 128, 256), br, True); p.part(tube((0, -.092, 0), (0, -.080, 0), lambda k: .0150 - .0 * k, 1.1), 3, 10, (256, 512, 128, 64), br, True); p.save(id)


def scabbard(id='scabbard', fine=False):
    p = Prop(512, 1024); f = lambda k, u: np.stack([(.0125 * (1 - .15 * k) * np.where(k > .97, np.sqrt(np.clip(1 - ((k - .97) / .0305) ** 2, 0, 1)), 1)) * np.sign(np.cos(u * 2 * PI)) * np.abs(np.cos(u * 2 * PI)) ** .8, .108 + .905 * k, (.0325 - .008 * k) * np.where(k > .97, np.sqrt(np.clip(1 - ((k - .97) / .0305) ** 2, 0, 1)), 1) * np.sin(u * 2 * PI)], -1)
    def pt(K, U, P):
        A, h, ro, me = hide((62, 30, 26) if fine else (54, 38, 29))(K, U, P); br = (bronze() if fine else steel((118, 118, 120), .38, 1.))(K, U, P); m = np.maximum.reduce([smooth(.055, .050, K), smooth(.845, .850, K), smooth(.012, .008, np.abs(K - .28)), smooth(.010, .006, np.abs(K - .20))]); seam = smooth(.02, .008, np.abs(U - .5)); h = h - seam * .0006 * (1 - m) + m * .0011; cr = smooth(.045, .02, np.abs(((U * 4 + K * 26) % 1) - .5)) * (np.abs(K - .55) < .24) * .4; h = h - cr * .0006; return mix(A * (1 - .4 * cr[..., None]), br[0], m), h, ro * (1 - m) + br[2] * m, m * br[3]
    p.part(f, 24, 14, (0, 0, 512, 1024), pt, True); p.save(id)


def shield(id='kite_shield', fine=False):
    """heater shield. Built looking along -X, turned to +X at the end; up +Y, width along Z; the fist is a hand's breadth behind the boards."""
    p = Prop(1024, 768); top, bot, hw = .235, -.42, .245
    out = lambda y: np.sqrt(np.clip(1 - (np.maximum(.02 - y, 0) / (.02 - bot)) ** 1.9, 0, 1)) * hw
    def face(d):
        def f(k, u): v = u * 2 - 1; y = top + (bot - top) * k; w = np.maximum(out(y), .003); z = v * w; y = y + .016 * (1 - v * v) * smooth(.12, 0, k) - .010 * np.abs(v) ** 3 * smooth(.1, 0, k); return np.stack([-(.108 + d) + .72 * z * z + .10 * y * y, y, z], -1)
        return f
    def paint(K, U, P):
        x, y = P[..., 2], P[..., 1]; q = noise(P, 9., 51, 3); n2 = noise(P, 60., 53, 3); n3 = noise(P * [1, .1, 1], 240., 55, 2); red = L(104, 26, 24) if fine else L(92, 28, 25); A = red * (1 + .22 * q + .16 * n2)[..., None]; h = n3 * .00012 + n2 * .0001; ro = .50 + .08 * n2; me = 0 * K; er = np.minimum(np.maximum(out(y), .004) - np.abs(x), top - y); n4 = noise(P * [0, .55, 1], 38., 61, 4) + .5 * noise(P * [0, .4, 1], 130., 62, 3); wd = smooth(.52, .60, n4 * .75 + (.30 if fine else .52) * smooth(.085, .015, er) + .16 * smooth(.1, .5, q) * (0 if fine else 1)); wood = L(112, 84, 58) * (1 + .25 * n3 + .1 * n2)[..., None]
        d = device(np.stack([x, y - .010], -1), .150); A = mix(A, (L(210, 172, 108) if fine else L(190, 178, 148)) * (1 + .12 * n2)[..., None], d * (1 - .25 * smooth(.1, .6, n2))); h = h + .0002 * d; A = mix(A, wood, wd * (.35 if fine else .9)); h = h - wd * .0004; ro = ro + .2 * wd
        for a, b, c_, w0 in ((.9, .05, .10, .0022), (-.6, -.04, .13, .0016), (.35, .10, .16, .0026), (1.3, -.09, .09, .0014), (-1.0, .02, .12, .0018)):  # what it has stopped
            z = (x - b) * np.cos(a) + (y - b * .5) * np.sin(a); w = -(x - b) * np.sin(a) + (y - b * .5) * np.cos(a); c = smooth(w0, w0 * .3, np.abs(w + .003 * np.sin(z * 40))) * smooth(c_, c_ * .6, np.abs(z)) * (.3 if fine else 1.); A = mix(A, wood * 1.25, c); h = h - c * .0012
        w = np.maximum(out(y), .004); rim = np.maximum(smooth(w - .021, w - .018, np.abs(x)), smooth(top - .012, top - .009, y - .016 * (1 - (x / hw) ** 2) + .010 * np.abs(x / hw) ** 3)); s_ = (bronze() if fine else steel((116, 117, 120), .40, 1.))(K, U, P); A = mix(A, s_[0], rim); ro = ro * (1 - rim) + s_[2] * rim; me = me * (1 - rim) + s_[3] * rim; h = h * (1 - rim) + rim * .0016
        per = y * (np.abs(x) > w - .03) + x * (np.abs(x) <= w - .03); rv = np.hypot((per / .052) % 1 - .5, (np.abs(x) - w + .0105) / .052) * rim; st = smooth(.105, .07, rv) * rim * (y < top - .03); h = h + st * .0016; ro = ro - .1 * st
        return A, h, np.clip(ro, .15, .95), me
    p.part(face(0), 17, 15, (0, 0, 512, 768), paint, flip=False)
    def back(K, U, P): A, h, ro, me = hide((74, 56, 42))(K, U, P); n3 = noise(P * [1, .08, 1], 200., 57, 2); pl = np.abs(((P[..., 2] / .082) % 1) - .5); return L(98, 74, 52) * (.8 + .25 * n3)[..., None] * (1 - .6 * smooth(.47, .5, pl))[..., None], n3 * .0002 - .0012 * smooth(.47, .5, pl), .8, 0 * K
    p.part(face(-.009), 17, 9, (512, 0, 256, 384), back, flip=True)
    def rim(k, u): a = k; t = a * 2 * PI; kk = np.where(a < .5, a * 2, 2 - a * 2); uu = np.where(a < .5, 0., 1.); q0, q1 = face(.0015)(kk, uu), face(-.0105)(kk, uu); return q0 * (1 - u[..., None]) + q1 * u[..., None]
    p.part(rim, 33, 2, (768, 0, 64, 384), bronze() if fine else steel((116, 117, 120), .4, 1.))
    for y, w in ((.0, .020), (.0, .0)):
        if w: p.part(lambda k, u, y=y, w=w: np.stack([-.094 + .082 * np.sin(PI * k) ** .6 + .0025 * 0 * u, y + (u - .5) * .030 - 0 * k, (k - .5) * .125], -1) , 9, 3, (512, 384, 256, 96), hide((60, 40, 30)))
    p.part(tube((0, -.055, 0), (0, .055, 0), lambda k: .0125 + 0 * k), 4, 8, (768, 384, 128, 128), hide((52, 34, 26), 6.), True)
    for y in (-.055, .055): p.part(lambda k, u, y=y: np.stack([-.100 + .100 * k, y + (u - .5) * .016, 0 * k], -1), 3, 2, (896, 384, 64, 64), hide((60, 40, 30)))
    p.P = [q * [-1, 1, -1] for q in p.P]; p.Nn = [q * [-1, 1, -1] for q in p.Nn]; p.save(id)


if __name__ == '__main__': sword(); scabbard(); shield(); sword('sword_fine', True); scabbard('scabbard_fine', True); shield('kite_shield_fine', True)
