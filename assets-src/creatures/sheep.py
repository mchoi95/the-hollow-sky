"""The hill sheep: dark-faced, heavy-horned, with a rough grey fleece that hangs almost to the knee. 0.70 m at the shoulder."""
from lib.sdf import *
from lib import geo, bake
from lib.geo import nz, segd
from lib.bake import S_, rgb, fb, mix
from lib.pipeline import *
from lib.anim import *
from lib.parts import *
A = lambda *x: np.array(x, float)
NAME = 'sheep'
HEAD = Frame((0, .815, .515), .56)
FL = [A(.100, .50, .270), A(.105, .36, .200), A(.095, .205, .225), A(.0925, .068, .214), A(.093, 0, .268)]
HL = [A(.090, .54, -.320), A(.118, .36, -.220), A(.096, .238, -.390), A(.092, .072, -.384), A(.092, 0, -.327)]
def sculpt():
    S = Sculpt(); S.ground = 0.
    T = [(-.535, .52, .010, .012, .010), (-.505, .52, .090, .105, .085), (-.43, .51, .165, .185, .155, 2.2, 2.2), (-.29, .50, .192, .220, .198, 2.2, 2.3), (-.10, .495, .194, .236, .220, 2.1, 2.4), (.08, .495, .202, .232, .212, 2., 2.3), (.22, .505, .208, .212, .184, 1.9, 2.1), (.32, .525, .182, .188, .150), (.39, .54, .115, .125, .100), (.425, .54, .012, .016, .014)]
    S.loft([(0, y, z, u, d, w, *n) for z, y, u, d, w, *n in T], .05, name='torso')
    S.loft([(0, .54, .22, .15, .17, .13), (0, .625, .36, .135, .160, .122), (0, .725, .445, .108, .125, .104), (0, .785, .495, .078, .085, .078), (0, .815, .520, .030, .035, .035)], .06, name='neck')
    S.ell((0, .53, .345), (.115, .150, .085), .06); S.ell((0, .52, -.445), (.120, .140, .085), .06)
    S.ell((.100, .50, .26), (.070, .150, .110), .07); S.ell((.095, .50, -.31), (.085, .150, .130), .07)
    S.limb([(.50, .310, .200, .100, .050), (.40, .286, .168, .105, .048), (.33, .262, .172, .103, .038), (.27, .251, .188, .099, .0265), (.235, .2495, .199, .096, .0205), (.205, .2505, .200, .095, .0215), (.180, .244, .200, .094, .0185), (.14, .2335, .1975, .093, .0140), (.095, .2320, .195, .0925, .0140), (.072, .2380, .189, .0925, .0190), (.050, .2470, .203, .093, .0178), (.034, .2560, .209, .093, .0205), (0, .270, .213, .093, .0238), (-.02, .276, .215, .093, .0248)], .025, name='fore')
    S.limb([(.54, -.22, -.42, .090, .050), (.44, -.185, -.42, .112, .056), (.36, -.180, -.385, .118, .050), (.31, -.215, -.385, .112, .038), (.275, -.275, -.402, .104, .027), (.250, -.325, -.418, .098, .0210), (.230, -.355, -.425, .095, .0200), (.21, -.368, -.421, .094, .0185), (.17, -.374, -.411, .093, .0142), (.11, -.368, -.404, .092, .0145), (.078, -.360, -.409, .092, .0195), (.055, -.350, -.394, .092, .0180), (.036, -.340, -.388, .092, .0210), (0, -.326, -.383, .092, .0240), (-.02, -.32, -.38, .092, .025)], .025, name='hind')
    for z0, x0 in ((.241, .093), (-.355, .092)):
        S.ell((x0, .0, z0+.026), (.0030, .038, .034), .004, op=1); S.ell((x0, .0, z0-.036), (.003, .016, .014), .004, op=1)
        for dx in (-.009, .009): S.ell((x0+dx, .062, z0-.050), (.0055, .010, .0065), .005, (-.4, 0, 0))
    S.cap((0, .59, -.500), (0, .435, -.560), .040, .034, .04)
    # fleece: heavy staples, matted into clumps; the short-haired face and shins stay smooth
    S.lump((0, .52, -.04), (.42, .40, .72), .017, (17, 17, 17), (1, 1.6, 1), 3); S.lump((0, .52, -.04), (.42, .40, .72), .009, (38, 38, 38), (1, 1.7, 1), 9); S.lump((0, .72, .42), (.20, .16, .16), .010, (30, 30, 30), (1, 1.6, 1), 5)
    S.F = HEAD
    H = [(-.060, -.010, .020, .020, .020), (-.035, -.008, .044, .045, .042), (.0, -.005, .054, .060, .052), (.040, -.006, .056, .067, .0535, 2.1, 1.9), (.085, -.010, .0545, .063, .0490, 2.1, 1.8), (.130, -.018, .0490, .0510, .0390, 2.1, 1.9), (.170, -.0265, .0410, .0400, .0325, 2.1, 2.), (.200, -.034, .0320, .0325, .0295, 2.2, 2.2), (.219, -.040, .0215, .0255, .0245, 2.2, 2.2), (.231, -.044, .0080, .0110, .0110)]
    S.loft([(0, y, z, u, d, w, *n) for z, y, u, d, w, *n in H], .03, name='head')
    S.ell((.030, -.044, .048), (.020, .032, .046), .02, (.25, .12, 0)); S.ell((.041, .028, .066), (.014, .0085, .028), .016, (.25, -.20, -.30)); S.ell((.044, -.010, .078), (.009, .008, .026), .012, (.1, -.35, 0))
    S.ell((.0520, .0085, .0735), (.0155, .0140, .0185), .007, (0, -.30, 0), op=1); S.ell((.027, .036, -.008), (.022, .018, .026), .02)
    S.ell((.0185, -.0300, .2130), (.0066, .0036, .0100), .004, (.65, -.75, .45), op=1); S.ell((.0160, -.0225, .2100), (.008, .0045, .011), .007, (.3, -.5, .3))
    S.fn = True; S.ell((0, -.036, .231), (.0018, .015, .007), .003, op=1)
    S.loft([(.0, -.0520, .238, .0014, .0014, .008), (.014, -.0520, .227, .0014, .0014, .008), (.024, -.0520, .213, .0014, .0014, .009), (.0285, -.0515, .195, .0013, .0013, .008), (.0305, -.0505, .172, .0011, .0011, .007), (.032, -.0520, .158, .0006, .0006, .004)], .004, op=1, name='mouth'); S.fn = False; S.F = W0
    return S
EYP = HEAD.p((.0385, .0090, .0725)); EYER = .0168; EAX = HEAD.v((.90, .10, .42))
BOX = ((0, -.02, -.64), (.27, 1.0, .80)); H = .0040; SIZE = 1024; BODY = 1960; TRIS = (7000, 2150, 470); CARDLOD = (.36, .06); LODTILE = .17; SEED = 5; AOSCALE = .60
HC = HEAD.p((0, 0, .10)); WARP = [(HC, (.13, .13, .15), 1.5), ((.093, .03, .24), (.05, .09, .06), .7), ((.092, .03, -.36), (.05, .09, .06), .7)]
INFO = dict(view=dict(centre=[0, .48, .03], dist=3.4, head=[0, .78, .60], hdist=1.15, eye=[.03, .775, .56], grid=.25), eye_bones=['eye_l', 'eye_r'], lid_bones=['lid_l', 'lid_r'], jaw_bone='jaw', head_bone='head', mouth_bone='jaw')
hp = lambda *a: tuple(HEAD.p(a))
def scale(v, n): L = HEAD.inv(v); return .92+1.15*S_(-.04, .05, L[:, 2])*(np.abs(L[:, 1]) < .3)*(v[:, 1] > .55)+.55*S_(.30, .24, v[:, 1])
def skeleton(c):
    E = tuple(EYP); J = [('root', None, (0, 0, 0)), ('hips', 'root', (0, .575, -.30)), ('spine1', 'hips', (0, .585, -.13)), ('spine2', 'spine1', (0, .585, .02)), ('ribs', 'spine2', (0, .50, .04)), ('chest', 'spine2', (0, .580, .16)), ('neck1', 'chest', (0, .555, .325)), ('neck2', 'neck1', (0, .680, .415)), ('neck3', 'neck2', (0, .750, .465)), ('head', 'neck3', (0, .795, .500)), ('jaw', 'head', hp(0, -.035, .022)), ('ear_l', 'head', hp(.046, .014, -.006)), ('eye_l', 'head', E), ('lid_l', 'head', E), ('tail1', 'hips', (0, .600, -.49)),
        ('fl_scap_l', 'chest', (.060, .640, .215)), ('fl_upper_l', 'fl_scap_l', FL[0]), ('fl_lower_l', 'fl_upper_l', FL[1]), ('fl_cannon_l', 'fl_lower_l', FL[2]), ('fl_foot_l', 'fl_cannon_l', FL[3]), ('hl_thigh_l', 'hips', HL[0]), ('hl_shank_l', 'hl_thigh_l', HL[1]), ('hl_cannon_l', 'hl_shank_l', HL[2]), ('hl_foot_l', 'hl_cannon_l', HL[3])]
    P = {j[0]: j[2] for j in J}; g = [('hips', (0, .57, -.45), (0, .58, -.13), 1.), ('hips', (0, .40, -.42), (0, .37, -.24), 1.), ('spine1', (0, .58, -.13), (0, .58, .02), 1.), ('spine1', (0, .36, -.24), (0, .34, -.06), 1.), ('spine2', (0, .58, .02), (0, .58, .16), 1.), ('spine2', (0, .34, -.06), (0, .34, .12), 1.), ('spine1', (.13, .48, -.18), (.14, .48, -.06), 1.), ('spine2', (.14, .48, -.03), (.13, .48, .12), 1.), ('chest', (0, .58, .16), (0, .56, .32), 1.), ('chest', (0, .37, .16), (0, .42, .30), 1.), ('neck1', P['neck1'], P['neck2'], 1.), ('neck2', P['neck2'], P['neck3'], 1.), ('neck3', P['neck3'], P['head'], 1.), ('head', P['head'], hp(0, -.02, .21), 1.), ('tail1', P['tail1'], (0, .45, -.555), .9),
        ('fl_scap_l', (.06, .63, .215), FL[0], .9), ('fl_upper_l', FL[0], FL[1], 1.), ('fl_lower_l', FL[1], FL[2], 1.), ('fl_cannon_l', FL[2], FL[3], 1.), ('fl_foot_l', FL[3], (.093, .012, .245), 1.), ('hl_thigh_l', HL[0], HL[1], 1.05), ('hl_shank_l', HL[1], HL[2], 1.), ('hl_cannon_l', HL[2], HL[3], 1.), ('hl_foot_l', HL[3], (.092, .012, -.35), 1.)]
    return J, g
def weights(c, v, n, W):
    J = c.JN; L = HEAD.inv(v); hd = W[:, J['head']]; w = S_(-.042, -.056, L[:, 1])*S_(.020, .080, L[:, 2])*hd; W[:, J['jaw']] += w; W[:, J['head']] -= w
    # the fleece is a coat over the legs: it follows them only a little
    k = .62*S_(.27, .36, v[:, 1])
    for b, to in (('fl_upper_l', 'chest'), ('fl_lower_l', 'chest'), ('fl_scap_l', 'chest'), ('hl_thigh_l', 'hips'), ('hl_shank_l', 'hips')): m = W[:, J[b]]*k; W[:, J[to]] += m; W[:, J[b]] -= m
    k = .75*np.exp(-((v[:, 2]-.02)/.24)**2)*S_(.66, .54, v[:, 1])*S_(.22, .27, v[:, 1])
    for b in ('spine1', 'spine2', 'chest', 'hips'): m = W[:, J[b]]*k; W[:, J['ribs']] += m; W[:, J[b]] -= m
    return W/W.sum(1, keepdims=True)
def region(P):
    L = HEAD.inv(P); y, z = P[:, 1], P[:, 2]; m = fb(P, 34., 21, 2)-.5; head = S_(-.022, .006, L[:, 2]+.35*np.minimum(L[:, 1]+.02, 0)+m*.02-.030*S_(.02, .05, L[:, 1]))*(y > .56)*(np.abs(L[:, 1]) < .11); leg = S_(.300, .262, y+m*.035)*(1-head); wool = (1-head)*(1-leg); return L, dict(head=head, leg=leg, wool=wool)
def coat(P, N):
    L, r = region(P); o = np.ones(len(P)); y, z = P[:, 1], P[:, 2]; a = fb(P, 13., 61, 2)-.5; b = fb(P, 13., 67, 2)-.5; f = np.stack([1.4*a, -.85-.0*y, -.35+1.4*b], 1); f = mix(f, np.stack([1.6*a, -.35*o, -.9+1.6*b], 1), S_(.62, .70, y)); f = mix(f, np.array([0, -1., -.08]), r['leg']); hz = HEAD.v(np.array([0, 0, -1.])); hy = HEAD.v(np.array([0, 1., 0])); f = mix(f, hz-.30*hy, r['head']); f = f-N*(f*N).sum(1, keepdims=True); f = np.where(np.linalg.norm(f, axis=1, keepdims=True) < .08, f+[0, -.3, -.1], f); h, l = r['head'], r['leg']; nose = h*S_(.11, .18, L[:, 2])
    return dict(flow=nz(f), len=lerp(o, .046, (l, .011), (h, .0105), (nose, .006)), wid=lerp(o, .0105, (l, .0028), (h, .0025), (nose, .0018)), depth=lerp(o, .0062, (l, .0006), (h, .0006), (nose, .0003)), mess=lerp(o, .34, (l, .07), (h, .08)), wave=.34*r['wool']+.05, contrast=lerp(o, 1.05, (l, .8), (h, .75)))
C = {k: rgb(v) for k, v in dict(wool='988d7b', tip='b3a997', deep='665d4e', dirt='6a5c48', face='2b2725', face2='463f3a', pale='a89d8c', dark='12100f', smit='7d4630').items()}
def coatcol(P, N, R):
    L, r = region(P); x, y, z = P.T; m1 = fb(P, 6., 3, 3)-.5; m2 = fb(P, 22., 7, 3)-.5; c = mix(C['wool'], C['tip'], S_(.3, .9, R)*.7); c = mix(c, C['deep'], S_(.55, .30, y+m1*.10)*.55+.35*S_(.0, .3, m2)); c = mix(c, C['dirt'], S_(.40, .27, y+m2*.05)*.60); c = mix(c, C['dirt'], S_(-.40, -.52, z+m2*.05)*.45); sm = S_(.115, .070, np.sqrt(((z+.27)*.8)**2+x**2*1.1)+m2*.05)*S_(.60, .66, y); c = mix(c, C['smit'], sm*(.40+.45*R)); nk = S_(.60, .72, y)*S_(.30, .40, z); c = mix(c, C['deep'], nk*.35)
    sp = S_(.56, .64, fb(P, 60., 29, 2)); lg = mix(C['face'], C['pale'], sp*.75); lg = mix(lg, C['face'], S_(.12, .06, y)*.6); c = mix(c, lg, r['leg'])
    lx, ly, lz = L.T; h = mix(C['face'], C['face2'], S_(.3, .7, fb(P, 40., 31, 2))); h = mix(h, C['pale'], S_(.150, .200, lz+m2*.03)*.85); h = mix(h, C['pale'], sp*.45*S_(.02, .12, lz)); e = np.linalg.norm((L-[.0440, .009, .0725])*[.8, 1.15, .82], axis=1); h = mix(h, C['pale'], np.exp(-((e-.026)/.007)**2)*.55); h = mix(h, C['dark'], S_(.0215, .017, e)*.9); c = mix(c, h, r['head']); return c*(1+.30*m1+.22*m2)[:, None]*(.82+.36*R)[:, None]
def bare(c, P, N, X, K, T, col, ro, h, NH):
    L = HEAD.inv(P); lx, ly, lz = L.T; b = K == FUR; q = fb(P, 230., 41, 3); y = P[:, 1]
    nm = b*np.clip(np.exp(-np.linalg.norm((L-[.012, -.036, .222])/[.013, .012, .013], axis=1)**4), 0, 1); col[:] = mix(col, rgb('2a2321')*(.75+.5*q)[:, None], nm*.85); ro[:] = ro*(1-nm)+.42*nm; nl = b*np.exp(-np.linalg.norm((L-[.0180, -.0300, .2140])/[.0075, .0048, .0095], axis=1)**4); col[:] = mix(col, rgb('0a0807'), nl*.95); mo = b*np.exp(-((ly+.0515)/.0019)**2)*S_(.155, .166, lz); col[:] = mix(col, rgb('120d0c'), mo*.9); ro[:] = ro*(1-mo)+.45*mo
    hf = b*S_(.044, .038, y+(q-.5)*.008); rg = np.sin(y*1300+q*9)*.5+.5; col[:] = mix(col, mix(rgb('1a1512'), rgb('453a2e'), .35*rg+.5*q), hf); ro[:] = ro*(1-hf)+(.42+.2*q)*hf; h[:] = h*(1-hf)+(rg*.0003+q*.0006)*hf
    k = K == HORN
    if k.any():
        s, u, ca, sa = X[k].T[:4]; Pk = P[k]; g = fb(np.stack([ca*2, sa*2, s*9], 1), 1.6, 71, 3); ph = s*175+g*2.2+1.3*ca*.6; rib = np.abs(np.sin(ph))**.7; big = np.sin(s*46+g*3)*.5+.5; w = (1-S_(.80, 1., u)); fib = fb(np.stack([ca*16, sa*16, s*8], 1), 1., 73, 2); cc = mix(rgb('5e5140'), rgb('978867'), S_(.15, .95, rib)*(.55+.45*big)); cc = mix(cc, rgb('6d6a4e'), .35*S_(.5, .7, g)); cc = mix(cc, rgb('b9ab8c'), S_(.75, 1., u)*.6); cc = mix(cc, rgb('2f271f'), S_(.05, .0, u)*.6); col[k] = cc*(.72+.55*fib)[:, None]; ro[k] = .62-.14*rib; h[k] = (rib*.0026+big*.0016+fib*.0006)*w
    k = K == EAR
    if k.any(): t, u, sd = X[k].T[:3]; st = fb(np.stack([u*9, t*2.6, sd*9], 1), 1., 47, 2); e = np.abs(u); o = mix(C['face2'], C['face'], S_(.5, .95, np.maximum(e, t))); i = mix(rgb('5d4a43'), C['pale'], S_(.35, .9, e+st*.4-.1)*.6); i = mix(i, rgb('2a201d'), S_(.45, .0, t)*S_(.6, .1, e)); col[k] = mix(o, i, (sd > .5)*1.)*(.62+.75*st)[:, None]; ro[k] = .84; h[k] = st*.0016
    k = K == LID
    if k.any(): rim = S_(.35, .12, X[k][:, 0]); st = fb(np.stack([X[k][:, 1]*36, X[k][:, 0]*4, 0*rim], 1), 1., 49, 2); col[k] = mix(C['face2']*(.6+.7*st)[:, None], rgb('0e0b0a'), rim); ro[k] = .8*(1-rim)+.42*rim; h[k] = st*.0004
    return None
def wool(c0, c1, seed, **k): return tuft(c0, c1, seed, dark=.62, **{**dict(n=30, wid=.055, clumps=4, wave=.045, crimp=(9, 16), tip=(.55, 1.), spread=.25, root=.12), **k})
def parts(c):
    c.eyetile = tile(c, .085, .085, eye_tile('6a5226', 'b4934a', (.60, .20), .86, '241c17')); v, f, x, n = geo.eyeball(EYP, EYER, EAX, seg=9); add(c, EYE, v, f, x, n, 'eye_l')
    v, f, x, n, rx = geo.lid(EYP, EYER*1.06, EAX, math.radians(38), math.radians(140), nu=7); add(c, LID, v, f, x, n, 'lid_l', 1.9, lod=1); v, f, x, n, _ = geo.lid(EYP, EYER*1.05, EAX, math.radians(-38), math.radians(-120), nu=7, nv=2); add(c, LID, v, f, x, n, 'head', 1.9, lod=1); c.info = dict(lid_axis=rx.tolist())
    v, f, x, n = geo.ear(HEAD.p((.042, .012, -.006)), HEAD.p((.165, -.022, -.018)), HEAD.v((.10, -.35, .95)), .027, cup=.45, nt=5, nu=4, th=.003, curl=.08, root=.45); W = one(c, len(v), 'ear_l'); k = S_(.18, 0, x[:, 0]); W *= (1-k)[:, None]; W[:, c.JN['head']] += k; add(c, EAR, v, f, x, n, W, 1.3)
    # horns: one and a quarter turns, back, down past the jaw, forward and out
    t = np.linspace(0, 1, 19); a = np.radians(-13+448*t**.94); r = .088-.034*t; cy, cz = -.047, -.034; P = np.stack([.0265+.0785*t+.080*t**2.2, cy+r*np.cos(a)*1.06, cz-r*np.sin(a)*1.0], 1); rad = .0275*(1-t**1.45)**.85+.0025; v, f, x, n = geo.tube(HEAD.p(P), rad, 7, 1.); add(c, HORN, v, f, x, n, 'head', .95)
    T = [tile(c, .10, .11, wool('827867', 'aaa08e', 21)), tile(c, .10, .11, wool('7a705f', 'a69b87', 22, n=26)), tile(c, .10, .11, wool('6a5e4c', '8f8471', 23, clumps=5)), tile(c, .08, .10, wool('8c8270', 'b5ab99', 24, n=28, clumps=5))]
    rg = lambda P: region(P)[1]; hair = growhair(c, coat); W_ = lambda P: rg(P)['wool']
    hair(lambda P, N: W_(P)*S_(.40, .30, P[:, 1])*(P[:, 1] > .255), 120, .100, .072, [T[1], T[2], T[2]], lift=.18, fin=.35, droop=.55)                 # skirt of the fleece
    hair(lambda P, N: W_(P)*S_(.34, .42, P[:, 1])*S_(.60, .52, P[:, 1])*(np.abs(P[:, 2]) < .45), 84, .075, .075, [T[0], T[1]], lift=.20, fin=.30, droop=.5)
    hair(lambda P, N: W_(P)*S_(.60, .66, P[:, 1])*(P[:, 2] < .30), 74, .060, .070, [T[0], T[3]], lift=.42, fin=.45, droop=.35)
    hair(lambda P, N: W_(P)*S_(.24, .32, P[:, 2])*(P[:, 1] > .42), 72, .085, .070, [T[0], T[1], T[3]], lift=.25, fin=.35, droop=.6)
    hair(lambda P, N: W_(P)*S_(-.42, -.49, P[:, 2])*(P[:, 1] > .36), 34, .085, .070, [T[1], T[2]], lift=.22, fin=.35, droop=.6)
    hair(lambda P, N: 1.*(np.abs(HEAD.inv(P)[:, 2]+.005) < .022)*(HEAD.inv(P)[:, 1] > .030)*(P[:, 0] < .03), 9, .038, .045, [T[3], T[0]], lift=.5, fin=.25, droop=.5)
MUZ = HEAD.p((0, -.062, .215))
def clips(rig, L):
    q = Quad(rig, FL[4], HL[4], (.050, .050)); ax = rig.lidax; TAU = 2*math.pi; hoff = MUZ-rig.p[rig.i['head']]; out = []; sn, cs = math.sin, math.cos; add_ = lambda *a, **k: out.append(Clip(*a, **k))
    def stand(p, dz=(0, 0, 0, 0), dx=(0, 0, 0, 0)):
        for i, l in enumerate(('fl', 'fr', 'hl', 'hr')): q.leg(p, l, q.toe[l]+[dx[i], 0, dz[i]])
        return p
    def chew(p, t, k=1.):
        """sideways grinding, three strokes in two seconds"""
        w = TAU*t*1.5; p.rot('jaw', x=(3.2+3.2*cs(w))*k, y=5.*sn(w)*k); return p
    def idle(t):
        w = TAU*t/8; p = Pose(rig); p.move('hips', .008*sn(w), -.006+.002*sn(2*w), 0); p.rot('hips', y=.8*sn(w), z=.9*sn(w)); p.rot('spine2', y=-.6*sn(w), z=-.7*sn(w)); p.rot('neck1', x=3+1.5*sn(w+.6), y=5*sn(w+1)); p.rot('neck2', x=2, y=6*sn(w+.8)); p.rot('neck3', y=5*sn(w+.6)); p.rot('head', x=1.5*sn(2*w), y=7*sn(w+.3), z=2*sn(w)); chew(p, t, .5+.5*S_(-.5, 0, sn(w-.6))); breath(p, 3*w, .020); ears(p, (6*sn(w+2), 0), (-6*sn(w+.6), 0), t, ((1.6, 'l'), (4.9, 'r'), (5.2, 'r'))); p.rot('tail1', y=14*sn((t-2.4)*26)*math.exp(-((t-2.6)/.3)**2)); gazeblink(p, t, (.9, 3.7, 5.6), ax, 76); return stand(p, (.02, -.02, -.02, .02))
    add_('idle', 8., idle)
    def graze(t):
        w = TAU*t/6; p = Pose(rig); p.move('hips', .005*sn(w), -.012, .015); p.rot('hips', x=3, y=.6*sn(w)); p.rot('spine2', x=4); p.rot('chest', x=12+.6*sn(w), y=.8*sn(w)); tug = max(0, sn(4*w))**6; yw = 9*sn(w)+3*sn(3*w); p.solve([('neck1', 'y', yw*.5, .4, -20, 20), ('neck1', 'x', 62, 1., 0, 110), ('neck2', 'x', 22, 1.2, -10, 60), ('neck3', 'x', 6, 1.6, -30, 40), ('head', 'x', -20, 1.4, -60, 50)], ('head', hoff), (.0, .024+.020*tug, .500+.03*sn(w+1)-.015*tug), mask=(0, 1, 1)); p.rot('neck2', y=yw*.3); p.rot('head', y=yw*.3, z=3*sn(3*w)+4*tug); chew(p, t, .8); breath(p, 3*w, .02); ears(p, (8+6*sn(w), 6), (4*sn(w+2), 6), t, ((1.4, 'r'), (4.2, 'l'))); p.rot('tail1', y=18*sn((t-2.4)*26)*math.exp(-((t-2.6)/.3)**2)); gazeblink(p, t, (.9, 3.6), ax, 76); return stand(p, (.07, -.05, .02, -.02), (.014, -.014, 0, 0))
    add_('graze', 6., graze)
    def walk(t, T=.86, v=.80):
        u = t/T; w = TAU*u; p = Pose(rig); p.move('hips', .007*sn(w+.6), -.016+.007*cs(2*w-.6), 0); p.rot('hips', x=1.*sn(2*w), y=4*cs(w+.3), z=3*sn(w+.3)); p.rot('spine1', y=-2*cs(w+.3), z=-1.5*sn(w+.3)); p.rot('spine2', y=-2.2*cs(w+.3), z=-1.5*sn(w+.3)); p.rot('chest', x=.8*sn(2*w+1), y=-2*cs(w+1.8), z=2*sn(w+1.8)); p.rot('neck1', x=9+3*sn(2*w+2.2), y=1.2*cs(w+1.6)); p.rot('neck2', x=2+1.6*sn(2*w+1.7)); p.rot('head', x=-6-3.2*sn(2*w+1.6), y=-1.*cs(w)); breath(p, w, .012); p.move('ribs', 0, .006*sn(2*w-1.4), 0); ears(p, (6+4*sn(2*w), 4+4*sn(2*w)), (6+4*sn(2*w), 4+4*sn(2*w)), 9); p.rot('tail1', x=-3+4*sn(2*w), y=6*sn(w))
        return q.gait(p, t, T, v, (.63, .63), dict(hl=0., fl=.24, hr=.5, fr=.74), (.070, .055), ((26, 56, -6), (28, 44, -4)), (60, 32), bias=(-.05, -.02), side=.012)
    add_('walk', .86, walk, speed=.80, fps=40)
    def run(t, T=.40, v=5.6):
        u = t/T; w = TAU*u; fx = cs(w-.35); y = keys(u, (0, .020), (.20, -.030), (.40, .028), (.47, .024), (.68, -.036), (.92, .032), (1., .020)); p = Pose(rig); p.move('hips', 0, float(y)-.030-.016*fx, .025*fx); p.rot('hips', x=-3-10*fx); p.rot('spine1', x=1+6*fx); p.rot('spine2', x=1+6*fx); p.world('chest', Rx((-2+6.5*sn(w-2.9))*D)); p.rot('neck1', x=8-7*sn(w-2.5)); p.rot('neck2', x=4-3*sn(w-2.9)); p.world('head', Rx((-9-5*sn(w-2.2))*D)); breath(p, w, .02); p.move('ribs', 0, -.020*float(keys((u+.90) % 1., (0, .020), (.20, -.030), (.40, .028), (.47, .024), (.68, -.036), (.92, .032), (1., .020)))/.03, 0); ears(p, (30, 10+16*sn(w)), (30, 10+16*sn(w)), 9); p.rot('tail1', x=16+16*sn(w+.6))
        return q.gait(p, t, T, v, (.215, .215), dict(hl=.0, hr=.085, fr=.47, fl=.58), (.16, .14), ((42, 92, -10), (46, 80, -8)), (112, 74), bias=(-.10, .05), side=.028)
    add_('run', .40, run, speed=5.6, fps=60)
    def lying():
        p = Pose(rig); p.move('hips', .05, -.575+.20, -.02); p.set('hips', z=82, y=5); p.rot('spine1', y=3, x=2); p.rot('spine2', y=3, x=2); p.rot('chest', y=2, x=2); p.rot('neck1', x=10, y=-23); p.rot('neck2', x=8, y=-20); p.rot('neck3', x=5, y=-9); p.rot('head', x=4, z=6, y=6); p.rot('jaw', x=7)
        for s in 'lr':
            up = s == 'l'; p.rot('fl_upper_'+s, x=14 if up else -6, z=-10 if up else 3); p.rot('fl_lower_'+s, x=-22 if up else -8); p.rot('fl_cannon_'+s, x=38 if up else 20); p.rot('fl_foot_'+s, x=24 if up else 14); p.rot('hl_thigh_'+s, x=4 if up else -8, z=-12 if up else 3); p.rot('hl_shank_'+s, x=14 if up else 4); p.rot('hl_cannon_'+s, x=-8 if up else 4); p.rot('hl_foot_'+s, x=26 if up else 16)
        lids(p, ax, 62); ears(p, (10, 14), (10, 14), 9); return p
    LY = lying()
    def die(t):
        a = keys(t, (0, 0), (.30, 1)); f = keys(t, (.05, 0), (.45, 1)); h = keys(t, (.20, 0), (.65, 1)); p = Pose(rig); p.move('hips', .02*h, -.02*a-.17*h, -.02*f); p.rot('hips', x=8*f-5*h, z=9*h); p.rot('spine2', x=3*f); p.rot('chest', x=7*f-3*h, z=4*h); p.rot('neck1', x=-10*a+26*h, z=5*h); p.rot('neck2', x=-6*a+12*h); p.rot('head', x=12*a-6*h); p.rot('jaw', x=6*a); ears(p, (18*a, 10*a), (18*a, 10*a), 9); lids(p, ax, 20*a)
        for l in ('fl', 'fr', 'hl', 'hr'): fo = l[0] == 'f'; k = f if fo else h; q.leg(p, l, q.toe[l]+[.015*k*(1 if l[1] == 'l' else -1), 0, (-.09 if fo else .05)*k], (56 if fo else 20)*k, k, carp=88*k, hock=36*k)
        k = keys(t, (.40, 0), (1.00, 1)); k = float(np.clip(k*k*(1.6-.6*k), 0, 1)); r = blend(p, LY, k); b = math.exp(-(t-1.0)*8)*sn((t-1.0)*20)*(t > 1.0); r.rot('hips', z=-3*b); r.rot('neck1', z=-6*b, x=-8*(1-ss(.9, 1.4, t))*k); r.rot('head', x=5*b); r.move('ribs', 0, .010*b, 0); br = keys(t, (1.2, 0), (1.6, 1), (2.2, 0)); r.S[rig.i['ribs']] = [1+.03*br]*3; return rig.ground(r, S_(.25, .75, t))
    add_('die', 2.4, die, loop=False)
    return out, q
if __name__ == '__main__':
    import time; from lib.clayview import quick; t = time.time(); S = sculpt(); v, f = mesh(S.coarse(), *BOX, H); print(len(v), len(f), time.time()-t); e = geo.eyeball(EYP, EYER, EAX); er = geo.ear(HEAD.p((.042, .012, -.006)), HEAD.p((.165, -.022, -.018)), HEAD.v((.10, -.35, .95)), .027, cup=.45, nt=5, nu=4, th=.003, curl=.08, root=.45)
    tt = np.linspace(0, 1, 25); a = np.radians(-13+448*tt**.94); r = .088-.034*tt; hn = geo.tube(HEAD.p(np.stack([.0265+.0785*tt+.080*tt**2.2, -.047+r*np.cos(a)*1.06, -.034-r*np.sin(a)], 1)), .0275*(1-tt**1.45)**.85+.0025, 9)
    quick(v, f, TMP+'/clay_sheep.png', [(math.pi/2, 0, (0, .45, .05), 1.5), (.75, .12, (0, .45, .03), 1.5), (math.pi/2, 0, HC, .5), (.6, .12, HC, .5), (0, 0, (0, .5, 0), 1.2), (math.pi, .1, (0, .4, 0), 1.2)], extra=[(e[0], e[1], (.2, .16, .08)), (er[0], er[1], (.3, .27, .25)), (hn[0], hn[1], (.5, .45, .35))])
