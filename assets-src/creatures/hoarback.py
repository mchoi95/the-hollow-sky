"""The hoarback: 4.5 m at the hump, hair to the knees, horns like a yoke. The herders of Skerrow hang chimes on it so they can
hear where it is in fog. The mouth is sculpted 13 degrees open; every clip closes it except the rumble."""
from lib.sdf import *
from lib import geo, bake
from lib.geo import nz, segd
from lib.bake import S_, rgb, fb, mix
from lib.pipeline import *
from lib.anim import *
from lib.parts import *
A = lambda *x: np.array(x, float)
NAME = 'hoarback'
HEAD = Frame((0, 2.80, 2.50), .70); GAPE = math.radians(13); HINGE = (0, -.20, .15); JAWF = Frame(HEAD.p(HINGE), R=HEAD.R@eul(GAPE))
FL = [A(.70, 2.55, 1.50), A(.78, 1.95, 1.02), A(.74, 1.12, 1.23), A(.73, .36, 1.16), A(.74, 0, 1.52)]
HL = [A(.60, 2.75, -1.72), A(.82, 1.85, -1.22), A(.74, 1.15, -2.00), A(.72, .34, -1.92), A(.73, 0, -1.565)]
def sculpt():
    S = Sculpt(); S.ground = 0.
    T = [(-2.80, 2.50, .05, .05, .05), (-2.66, 2.50, .42, .55, .42), (-2.32, 2.52, .78, .88, .82, 2.1, 2.2), (-1.60, 2.55, .98, 1.02, 1.08, 2., 2.4), (-.70, 2.55, 1.10, 1.03, 1.18, 1.9, 2.5), (.15, 2.60, 1.38, 1.07, 1.20, 1.75, 2.5), (.85, 2.65, 1.70, 1.10, 1.12, 1.65, 2.3), (1.35, 2.65, 1.58, 1.06, .99, 1.7, 2.2), (1.80, 2.62, 1.12, .96, .84), (2.12, 2.58, .55, .62, .56), (2.25, 2.55, .05, .05, .05)]
    S.loft([(0, y, z, u, d, w, *n) for z, y, u, d, w, *n in T], .30, name='torso')
    S.loft([(0, 3.18, 1.15, .95, .95, .85), (0, 3.05, 1.72, .74, .88, .74), (0, 2.92, 2.16, .56, .74, .60), (0, 2.82, 2.46, .42, .50, .46), (0, 2.76, 2.62, .15, .15, .15)], .35, name='neck')
    S.ell((0, 2.55, 1.95), (.5, .62, .35), .3); S.ell((0, 2.45, -2.45), (.5, .6, .3), .3)
    S.limb([(2.75, 1.45, .95, .45, .20), (2.35, 1.62, .78, .62, .36), (1.95, 1.60, .74, .74, .37), (1.55, 1.50, .86, .76, .30), (1.30, 1.48, .94, .745, .26), (1.12, 1.49, .965, .74, .255), (.95, 1.44, .965, .735, .225), (.70, 1.390, .965, .73, .205), (.50, 1.385, .940, .73, .21), (.36, 1.42, .905, .73, .245), (.22, 1.48, .885, .735, .285), (.08, 1.53, .870, .74, .31), (0, 1.545, .865, .74, .315), (-.10, 1.55, .865, .74, .315)], .22, name='fore')
    S.limb([(2.95, -1.55, -2.05, .40, .20), (2.45, -1.15, -2.35, .62, .40), (2.02, -1.02, -2.30, .78, .39), (1.65, -1.20, -2.21, .80, .31), (1.40, -1.50, -2.25, .765, .25), (1.20, -1.69, -2.29, .745, .22), (1.05, -1.74, -2.27, .735, .205), (.80, -1.745, -2.19, .73, .19), (.55, -1.725, -2.145, .725, .195), (.36, -1.69, -2.155, .725, .23), (.22, -1.62, -2.165, .73, .27), (.08, -1.575, -2.175, .73, .295), (0, -1.56, -2.18, .73, .30), (-.10, -1.555, -2.18, .73, .30)], .22, name='hind')
    for x0, z0 in ((.74, 1.36), (.73, -1.745)):    # three blunt toes
        for dx in (-.105, .105): S.ell((x0+dx, .06, z0+.14), (.018, .21, .16), .035, (.12, dx*3.2, 0), op=1)
        S.ell((x0, .40, z0-.36), (.11, .10, .06), .08)
    S.cap((0, 2.72, -2.70), (0, 1.85, -2.92), .16, .11, .2)
    # hair masses: long heavy ropes on the flanks, broken clumps along the hump
    S.lump((0, 2.4, -.3), (1.6, 1.5, 2.6), .055, (2.6, 2.6, 2.6), (1, 4.5, 1), 3); S.lump((0, 2.4, -.3), (1.6, 1.5, 2.6), .030, (6, 6, 6), (1, 4.5, 1), 9); S.lump((0, 3.9, .7), (1.0, .8, 1.1), .040, (4, 4, 4), (1, 1.5, 2), 5); S.lump((0, 2.75, 2.0), (.9, .9, .7), .035, (4.5, 4.5, 4.5), (1, 4, 1), 11)
    S.F = HEAD
    Hd = [(-.38, -.02, .10, .10, .10), (-.22, -.02, .31, .32, .33), (.0, .0, .40, .42, .43), (.22, -.01, .395, .45, .445, 2.2, 2.), (.45, -.03, .375, .40, .415, 2.3, 2.), (.72, -.055, .325, .28, .370, 2.3, 2.3), (.98, -.080, .290, .240, .365, 2.4, 2.6), (1.18, -.100, .270, .228, .385, 2.5, 2.7), (1.32, -.118, .222, .198, .350, 2.5, 2.5), (1.42, -.140, .130, .135, .240), (1.475, -.155, .02, .025, .04)]
    S.loft([(0, y, z, u, d, w, *n) for z, y, u, d, w, *n in Hd], .20, name='head')
    S.loft([(.27, -.27, .34, .02, .02, .02), (.315, -.275, .48, .06, .055, .045), (.300, -.275, .72, .065, .075, .045), (.312, -.280, .98, .065, .080, .048), (.325, -.285, 1.18, .065, .078, .050), (.262, -.275, 1.335, .06, .070, .050), (.13, -.265, 1.405, .055, .062, .045), (0, -.265, 1.425, .05, .06, .045), (-.10, -.265, 1.41, .05, .06, .045)], .06, name='lip')
    S.ell((0, .30, .02), (.44, .14, .20), .16); S.ell((.335, .215, .37), (.12, .055, .19), .09, (.25, -.12, -.35)); S.ell((.36, -.02, .46), (.07, .06, .20), .08, (.05, -.25, 0)); S.ell((.30, -.30, .20), (.12, .22, .26), .14)
    S.ell((.408, .100, .395), (.082, .070, .096), .035, (0, -.18, 0), op=1)
    S.ell((.200, -.030, 1.390), (.060, .034, .070), .030, (.45, -.60, .35), op=1); S.ell((.185, .040, 1.345), (.075, .032, .090), .05, (.25, -.4, .25)); S.ell((.285, -.050, 1.35), (.030, .060, .060), .04, (0, -.3, 0))
    S.F = JAWF
    J = [(-.17, -.11, .08, .13, .16), (.10, -.15, .10, .25, .33), (.35, -.180, .078, .21, .335, 2.6, 2.), (.60, -.185, .080, .180, .300, 3.4, 2.), (.85, -.185, .080, .155, .292, 3.6, 2.), (1.05, -.180, .076, .140, .288, 3.6, 2.), (1.19, -.172, .060, .105, .235, 3., 2.), (1.262, -.165, .018, .025, .06)]
    S.loft([(0, y, z, u, d, w, *n) for z, y, u, d, w, *n in J], .07, name='jaw'); S.F = W0
    return S
EYP = HEAD.p((.352, .098, .385)); EYER = .082; EAX = HEAD.v((.84, .10, .52)); EUP = (-.10, 1, .10)
BOX = ((0, -.10, -3.15), (1.45, 4.75, 4.05)); H = .0290; SIZE = 2048; BODY = 2780; TRIS = (16000, 4950, 950); CARDLOD = (.34, .055); LODTILE = .95; SEED = 9; AOSCALE = 3.6; COVER = 4.2; QUAL = (80, 72)
HC = HEAD.p((0, -.1, .70)); WARP = [(HC, (.8, .8, 1.0), 1.3), ((.74, .1, 1.25), (.4, .5, .5), .5), ((.73, .1, -1.85), (.4, .5, .5), .5)]
INFO = dict(view=dict(centre=[0, 2.25, .35], dist=17.5, head=[0, 2.45, 2.95], hdist=9.0, eye=[.35, 2.62, 2.85], grid=1., size=6., edist=4.2, eaz=.75, eel=-.10), eye_bones=['eye_l', 'eye_r'], lid_bones=['lid_l', 'lid_r'], jaw_bone='jaw', head_bone='head', mouth_bone='jaw', jaw_closed_degrees=-13, chime_bones=['chime1_l', 'chime1_r', 'chime2_l', 'chime2_r'])
# horns: out and down from a heavy boss, then forward and up. World space, left side
HB = HEAD.p((.16, .30, .0)); HP = cr(HB+np.array([(-.13, .0, -.02), (.24, .11, -.06), (.72, .03, -.17), (1.22, -.24, -.13), (1.67, -.43, .13), (1.99, -.36, .52), (2.13, -.06, .83), (2.11, .27, 1.00)]), 6); HL_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(HP, axis=0), axis=1))]; HL_ /= HL_[-1]
def horn(t): t = np.atleast_1d(t); return np.stack([np.interp(t, HL_, HP[:, i]) for i in range(3)], 1), .262*(1-t**1.10*.88)*(1+.08*np.exp(-(t/.10)**2))
C1, C2 = horn(.40)[0][0], horn(.66)[0][0]
hp = lambda *a: tuple(HEAD.p(a))
def scale(v, n): L = HEAD.inv(v); return (1+.95*S_(-.05, .35, L[:, 2])*(np.abs(L[:, 1]) < .9))*(1-.45*S_(1.95, 1.65, v[:, 1])*S_(-.4, -.8, n[:, 1])*S_(.6, .4, np.abs(v[:, 0])))
def skeleton(c):
    E = tuple(EYP); J = [('root', None, (0, 0, 0)), ('hips', 'root', (0, 2.95, -1.75)), ('spine1', 'hips', (0, 3.05, -.85)), ('spine2', 'spine1', (0, 3.15, .0)), ('ribs', 'spine2', (0, 2.45, .05)), ('chest', 'spine2', (0, 3.25, .80)), ('neck1', 'chest', (0, 3.00, 1.48)), ('neck2', 'neck1', (0, 2.92, 1.92)), ('neck3', 'neck2', (0, 2.86, 2.24)), ('head', 'neck3', (0, 2.80, 2.48)), ('jaw', 'head', hp(*HINGE)), ('ear_l', 'head', hp(.40, .10, -.04)), ('eye_l', 'head', E), ('lid_l', 'head', E), ('beard', 'jaw', tuple(JAWF.p((0, -.33, .70)))), ('chime1_l', 'head', tuple(C1)), ('chime2_l', 'head', tuple(C2)), ('skirt_l', 'spine2', (1.02, 2.35, -.35)), ('tail1', 'hips', (0, 2.85, -2.62)), ('tail2', 'tail1', (0, 2.30, -2.82)),
        ('fl_scap_l', 'chest', (.45, 3.55, 1.10)), ('fl_upper_l', 'fl_scap_l', FL[0]), ('fl_lower_l', 'fl_upper_l', FL[1]), ('fl_cannon_l', 'fl_lower_l', FL[2]), ('fl_foot_l', 'fl_cannon_l', FL[3]), ('hl_thigh_l', 'hips', HL[0]), ('hl_shank_l', 'hl_thigh_l', HL[1]), ('hl_cannon_l', 'hl_shank_l', HL[2]), ('hl_foot_l', 'hl_cannon_l', HL[3])]
    P = {j[0]: j[2] for j in J}; g = [('hips', (0, 2.9, -2.45), (0, 3.0, -.85), 1.), ('hips', (0, 2.0, -2.2), (0, 1.85, -1.4), 1.), ('spine1', (0, 3.05, -.85), (0, 3.2, .0), 1.), ('spine1', (0, 1.8, -1.3), (0, 1.8, -.4), 1.), ('spine2', (0, 3.2, .0), (0, 3.5, .80), 1.), ('spine2', (0, 1.8, -.4), (0, 1.8, .6), 1.), ('spine1', (.7, 2.4, -1.), (.75, 2.4, -.4), 1.), ('spine2', (.75, 2.4, -.35), (.7, 2.45, .5), 1.), ('chest', (0, 3.6, .80), (0, 3.3, 1.45), 1.), ('chest', (0, 1.9, .8), (0, 2.1, 1.6), 1.), ('neck1', P['neck1'], P['neck2'], 1.), ('neck2', P['neck2'], P['neck3'], 1.), ('neck3', P['neck3'], P['head'], 1.), ('head', P['head'], hp(0, -.08, 1.36), 1.), ('tail1', P['tail1'], P['tail2'], .9), ('tail2', P['tail2'], (0, 1.92, -2.91), .9),
        ('fl_scap_l', (.45, 3.5, 1.1), FL[0], .9), ('fl_upper_l', FL[0], FL[1], 1.), ('fl_lower_l', FL[1], FL[2], 1.), ('fl_cannon_l', FL[2], FL[3], 1.), ('fl_foot_l', FL[3], (.74, .10, 1.36), 1.), ('hl_thigh_l', HL[0], HL[1], 1.05), ('hl_shank_l', HL[1], HL[2], 1.), ('hl_cannon_l', HL[2], HL[3], 1.), ('hl_foot_l', HL[3], (.73, .10, -1.72), 1.)]
    return J, g
def injaw(P): q = JAWF.inv(P); a = np.arctan2(q[:, 1]+.105, np.maximum(q[:, 2], 1e-3)); return S_(.03, -.03, a-GAPE*.42)*S_(-.05, .24, q[:, 2])*(q[:, 1] > -.48), q
def weights(c, v, n, W):
    J = c.JN; L = HEAD.inv(v); hd = W[:, J['head']]+W[:, J['neck3']]*S_(0, .2, L[:, 2]); j, q = injaw(v); f = S_(.35, .60, L[:, 2]); j = np.where(f > .5, (j > .5)*1., j); w = j*hd; W[:, J['jaw']] += w; W[:, J['head']] -= np.minimum(w, W[:, J['head']]); W = np.clip(W, 0, None); W /= W.sum(1, keepdims=True); y = v[:, 1]
    k = .70*S_(1.55, 2.1, y)
    for b, to in (('fl_upper_l', 'chest'), ('fl_lower_l', 'chest'), ('fl_scap_l', 'chest'), ('hl_thigh_l', 'hips'), ('hl_shank_l', 'hips')): m = W[:, J[b]]*k; W[:, J[to]] += m; W[:, J[b]] -= m
    k = .6*np.exp(-((v[:, 2]-.0)/1.1)**2)*S_(3.6, 2.9, y)*S_(1.3, 1.6, y); sk = .55*S_(2.75, 1.9, y)*S_(.75, 1.0, v[:, 0])*S_(1.35, 1.6, y)*np.exp(-((v[:, 2]+.3)/1.3)**2)
    for b in ('spine1', 'spine2', 'chest', 'hips'): m = W[:, J[b]]*k; W[:, J['ribs']] += m; W[:, J[b]] -= m
    for b in ('spine1', 'spine2', 'chest', 'hips', 'ribs'): m = W[:, J[b]]*sk; W[:, J['skirt_l']] += m; W[:, J[b]] -= m
    return W/W.sum(1, keepdims=True)
def region(P):
    L = HEAD.inv(P); y, z = P[:, 1], P[:, 2]; m = fb(P, 5., 21, 2)-.5; hd = S_(-.25, .05, L[:, 2])*(z > 1.9)*(np.abs(L[:, 1]) < .85)*(y > 1.4); face = S_(.20, .52, L[:, 2]+m*.15+.12*S_(.05, .25, L[:, 1])*0)*hd; muz = S_(.75, 1.05, L[:, 2])*hd; leg = S_(1.50, 1.15, y+m*.2)*(1-hd); top = S_(3.0, 3.9, y); return L, dict(head=hd, face=face, muz=muz, leg=leg, top=top)
def coat(P, N):
    L, r = region(P); o = np.ones(len(P)); y, z = P[:, 1], P[:, 2]; a = fb(P, 1.8, 61, 2)-.5; f = np.stack([.30*o, -o, -.22+.8*a], 1); f = mix(f, np.stack([.55*o, -.25*o, -.55*o], 1), r['top']*S_(.35, .75, N[:, 1])); f = mix(f, np.array([0, -1., -.06]), r['leg']); hz = HEAD.v(np.array([0, 0, 1.])); f = mix(f, np.array([.15, -1., .10])+hz*.9*S_(.0, .5, N[:, 1])[:, None], r['head']*(1-r['face'])); f = mix(f, np.array([0, -1., -.55]), r['face']); f = f-N*(f*N).sum(1, keepdims=True); f = np.where(np.linalg.norm(f, axis=1, keepdims=True) < .08, f+[.1, -.3, -.2], f); F_, M_, l = r['face'], r['muz'], r['leg']
    return dict(flow=nz(f), len=lerp(o, .72, (r['top'], .52), (l, .24), (r['head'], .26), (F_, .075), (M_, .035)), wid=lerp(o, .027, (r['top'], .026), (l, .018), (r['head'], .030), (F_, .0125), (M_, .0085)), depth=lerp(o, .017, (l, .008), (r['head'], .013), (F_, .003), (M_, .0012)), mess=lerp(o, .13, (r['top'], .20), (l, .12), (F_, .12)), wave=.20*(1-F_)+.05, contrast=lerp(o, .95, (l, .95), (F_, .75)))
C = {k: rgb(v) for k, v in dict(flank='5d4e3f', deep='33291f', hoar='a59d8e', tawny='7d6a52', leg='40342a', face='54473a', muz='8a7d6c', dark='14100e', moss='41482a', moss2='6a6b40').items()}
def coatcol(P, N, R):
    L, r = region(P); x, y, z = P.T; m1 = fb(P, .9, 3, 3)-.5; m2 = fb(P, 3.6, 7, 3)-.5; c = mix(C['flank'], C['deep'], S_(2.5, 1.5, y+m1*.5)*.75); c = mix(c, C['tawny'], S_(.45, .9, R)*.45); ho = S_(2.6, 3.9, y+m1*.9+m2*.5)*(1-r['head']); c = mix(c, C['hoar'], ho*(.35+.55*R)); c = mix(c, C['leg'], r['leg']*.85)
    ms = S_(.52, .68, fb(P, 1.7, 77, 3)+.10*S_(3.4, 4.3, y))*S_(.25, .7, N[:, 1])*S_(3.1, 3.7, y); c = mix(c, mix(C['moss'], C['moss2'], R), ms*.85)
    h = mix(C['face'], C['tawny'], S_(.4, .8, R)*.4); h = mix(h, C['deep'], S_(.10, .30, L[:, 1])*.35); h = mix(h, C['muz'], r['muz']*.8); e = np.linalg.norm((L-[.375, .098, .390])*[.8, 1.2, .85], axis=1); h = mix(h, C['muz'], np.exp(-((e-.135)/.035)**2)*.45); h = mix(h, C['dark'], S_(.108, .082, e)*.9); c = mix(c, h, r['head']); return c*(1+.35*m1+.25*m2)[:, None]*(.78+.44*R)[:, None]
def moss(P, up, f=1.): q = fb(P, 3.*f, 81, 3); g = fb(P, 34.*f, 83, 2); m = S_(.42, .58, q+.22*S_(.0, .8, up)-.05)*S_(-.05, .45, up); return m, mix(mix(C['moss']*.7, C['moss2'], S_(.25, .8, g)), rgb('85846a'), S_(.7, .9, q)*.5), g
def bare(c, P, N, X, K, T, col, ro, h, NH):
    L = HEAD.inv(P); lx, ly, lz = L.T; b = K == FUR; q = fb(P, 28., 41, 3); y = P[:, 1]; j, jq = injaw(P); ny = N@HEAD.v(np.array([0, 1., 0])); dn = JAWF.v(np.array([0, 1., 0])); cr_ = np.abs(fb(P, 30., 45, 2)-.5)
    nm = b*S_(1.18, 1.34, lz+.25*(ly+.10))*(j < .5)*S_(-.33, -.29, ly); cob = S_(.02, .09, cr_); col[:] = mix(col, rgb('2b2320')*(.80+.3*cob+.25*q)[:, None], nm*.92); ro[:] = ro*(1-nm)+(.40+.16*(1-cob))*nm; h[:] = h*(1-nm)+cob*.004*nm; nl = b*np.exp(-np.linalg.norm((L-[.196, -.030, 1.390])/[.070, .044, .070], axis=1)**4); col[:] = mix(col, rgb('0b0807'), nl*.93)
    pal = b*(j < .5)*S_(-.35, -.75, ny)*S_(.42, .52, lz)*S_(.31, .27, np.abs(lx))*(ly < -.24); bed = b*(j > .5)*S_(.35, .75, N@dn)*S_(.22, .34, jq[:, 2])*S_(.27, .23, np.abs(lx)); gum = np.clip(pal+bed, 0, 1); rg = np.sin(lz*95)*.5+.5; col[:] = mix(col, rgb('5b3130')*(.5+.35*rg*pal+.5*q)[:, None]*S_(.35, .9, lz)[:, None], gum); ro[:] = ro*(1-gum)+.36*gum; h[:] = h*(1-gum)+(rg*.006*pal+q*.004)*gum
    lip = b*np.clip(np.exp(-((ly+.335)/.040)**2)*(j < .5)*S_(.40, .55, lz)*(1-pal)+np.exp(-((jq[:, 1]+.118)/.036)**2)*(j > .5)*S_(.25, .4, jq[:, 2])*(1-bed), 0, 1); col[:] = mix(col, rgb('2a211d')*(.7+.6*q)[:, None], lip*.8); ro[:] = ro*(1-lip)+.5*lip
    hf = b*S_(.27, .20, y+(q-.5)*.06); rg = np.sin(y*150+q*8)*.5+.5; mud = S_(.10, .0, y+(q-.5)*.08); col[:] = mix(col, mix(mix(rgb('241c16'), rgb('5a4b3b'), .30*rg+.6*q), rgb('4c4030'), mud*.7), hf); ro[:] = ro*(1-hf)+(.55+.25*q)*hf; h[:] = h*(1-hf)+(rg*.003+q*.006)*hf
    k = K == HORN
    if k.any():
        s, u, ca, sa = X[k].T[:4]; Pk = P[k]; g = fb(np.stack([ca*1.6, sa*1.6, s*1.1], 1), 1.6, 71, 3); fib = fb(np.stack([ca*9, sa*9, s*1.2], 1), 1., 73, 3); rib = np.abs(np.sin(s*17+g*6))**.6; crk = S_(.06, .0, np.abs(fb(np.stack([ca*4, sa*4, s*.8], 1), 1., 75, 3)-.5)); w = 1-S_(.78, 1., u); cc = mix(rgb('4c4133'), rgb('9d8c6c'), S_(.25, .8, fib)*(.5+.5*rib)); cc = mix(cc, rgb('c2b491'), S_(.70, 1., u)*.7); cc = mix(cc, rgb('241d17'), crk*.75*w); cc = mix(cc, rgb('3a3026'), S_(.18, .0, u)*.6); rr = .66-.16*S_(.7, 1., u); hh = (rib*.012+fib*.012-crk*.012)*w
        up = N[k][:, 1]; mk, mc, mg = moss(Pk, up); mk = mk*(1-S_(.80, .95, u)); li = S_(.63, .70, fb(Pk, 9., 85, 3))*(1-mk)*w; cc = mix(cc, rgb('a9ab93'), li*.7); cc = cc*(.72+.5*fib)[:, None]; col[k] = mix(cc, mc, mk); ro[k] = rr*(1-mk)+.95*mk; h[k] = hh*(1-mk)+(mg*.022+.018)*mk
    k = K == EAR
    if k.any(): t, u, sd = X[k].T[:3]; st = fb(np.stack([u*11, t*3, sd*9], 1), 1., 47, 2); e = np.abs(u); o = mix(C['flank'], C['deep'], S_(.5, .95, np.maximum(e, t))*.7); i = mix(rgb('5f4a42'), C['tawny'], S_(.35, .9, e+st*.4-.1)*.8); i = mix(i, rgb('2a201d'), S_(.45, .0, t)*S_(.6, .1, e)); col[k] = mix(o, i, (sd > .5)*1.)*(.55+.9*st)[:, None]; ro[k] = .85; h[k] = st*.012
    k = K == LID
    if k.any(): rim = S_(.30, .08, X[k][:, 0]); fo = np.sin(X[k][:, 0]*26+q[k]*4)*.5+.5; col[k] = mix(rgb('4a3d33')*(.55+.35*fo+.4*q[k])[:, None], rgb('100c0a'), rim); ro[k] = .62*(1-rim)+.35*rim; h[k] = (fo*.004+q[k]*.003)*(1-rim)
    k = K == MOUTH
    if k.any(): u = X[k][:, 1]; col[k] = rgb('86484a')*(.45+.55*S_(0, .5, u)+.4*q[k])[:, None]; ro[k] = .36; h[k] = q[k]*.008
    k = K == TOOTH
    if k.any(): col[k] = mix(rgb('75623f'), rgb('b9aa86'), S_(0, .7, X[k][:, 1]))*(.75+.5*q[k])[:, None]; ro[k] = .42
    # things people have tied on
    tw = lambda s_, ca, sa: np.sin(s_*170+np.arctan2(sa, ca)*2)*.5+.5
    k = T == 'cord'
    if k.any(): s, u, ca, sa = X[k].T[:4]; t_ = tw(s, ca, sa); col[k] = mix(rgb('4d4030'), rgb('9c8a68'), t_)*(.75+.5*q[k])[:, None]; ro[k] = .9; h[k] = t_*.004
    k = T == 'bronze'
    if k.any(): v_ = S_(.45, .68, fb(P[k], 13., 91, 3)); g = fb(P[k], 60., 93, 2); col[k] = mix(rgb('6b5434')*(.65+.6*g)[:, None], rgb('50695a')*(.7+.5*g)[:, None], v_*.75); ro[k] = .34+.45*v_; h[k] = g*.0012
    k = T == 'wood'
    if k.any(): g = fb(P[k]*[1, 6, 1], 10., 95, 3); col[k] = mix(rgb('4a3a2b'), rgb('8f7c62'), S_(.3, .7, g)); ro[k] = .82; h[k] = g*.004
    k = T == 'bone'
    if k.any(): g = fb(P[k], 22., 97, 3); col[k] = mix(rgb('a3916f'), rgb('d6cab0'), S_(.3, .7, g)); ro[k] = .55; h[k] = g*.002
    k = T == 'slate'
    if k.any(): g = fb(P[k]*[1, 1, 3], 12., 99, 3); col[k] = mix(rgb('42423e'), rgb('6d6c64'), S_(.3, .7, g)); ro[k] = .6; h[k] = g*.003
    for tg, a, b_ in (('cloth1', '553029', '7d5a4c'), ('cloth2', '3b464b', '69736f'), ('cloth3', '71613f', '978868')):
        k = T == tg
        if k.any(): u = X[k][:, 0]; we = np.sin(X[k][:, 1]*190)*np.sin(X[k][:, 0]*520)*.5+.5; col[k] = mix(rgb(a), rgb(b_), S_(.2, 1., u+(q[k]-.5)*.7))*(.7+.3*we+.2*q[k])[:, None]; ro[k] = .92; h[k] = we*.0015
    return None
def strip(c, P0, L, W, bone, tag, side=(0, 0, 1), curl=.06, seg=4, sg=1):
    """a rag of cloth hanging from a point"""
    t = np.linspace(0, 1, seg+1); s = nz(A(*side)); r = c.rng; ph = r.uniform(0, 6); P = np.array([P0+A(curl*math.sin(3.5*a+ph)*a, -L*a, curl*.6*math.cos(3*a+ph)*a) for a in t]); w = W*(1-.25*t)*(1+.12*np.sin(t*9+ph)); v = np.vstack([np.stack([P[i]-s*w[i]/2, P[i]+s*w[i]/2]) for i in range(seg+1)]); f = []; [f.extend([(i*2, i*2+1, i*2+2), (i*2+1, i*2+3, i*2+2)]) for i in range(seg)]; x = np.array([(t[i//2], i % 2, 0, 0) for i in range(len(v))]); n = np.tile(nz(np.cross(s, A(0, -1, 0))+A(0, .2, 0)), (len(v), 1)); add(c, PROP, v, np.array(f), x, n, bone, 1.0, mirror=False, lod=1, tag=tag)
def parts(c):
    r = c.rng; c.eyetile = tile(c, .32, .32, eye_tile('3a2411', '86592a', (.58, .24), .86, '2a1f19')); v, f, x, n = geo.eyeball(EYP, EYER, EAX, EUP, seg=12); add(c, EYE, v, f, x, n, 'eye_l')
    v, f, x, n, rx = geo.lid(EYP, EYER*1.06, EAX, math.radians(33), math.radians(145), EUP, nu=9, nv=4); add(c, LID, v, f, x, n, 'lid_l', 1.8, lod=1); v, f, x, n, _ = geo.lid(EYP, EYER*1.05, EAX, math.radians(-38), math.radians(-125), EUP, nu=9, nv=3); add(c, LID, v, f, x, n, 'head', 1.8, lod=1); c.info = dict(lid_axis=rx.tolist())
    v, f, x, n = geo.ear(HEAD.p((.38, .10, -.04)), HEAD.p((.98, -.30, -.10)), HEAD.v((.30, -.15, .95)), .155, cup=.45, nt=7, nu=5, th=.02, curl=.10, root=.42); W = one(c, len(v), 'ear_l'); k = S_(.16, 0, x[:, 0]); W *= (1-k)[:, None]; W[:, c.JN['head']] += k; add(c, EAR, v, f, x, n, W, 1.)
    t = np.linspace(0, 1, 21); P, R = horn(t); R = R*(1+.05*np.sin(t*60)); v, f, x, n = geo.tube(P, R, 9, .66, up=(0, 0, 1)); add(c, HORN, v, f, x, n, 'head', 1.05)
    # mouth: tongue, lower cropping teeth, upper pad
    P = JAWF.p(np.stack([0*np.linspace(0, 1, 7), [-.12, -.095, -.075, -.070, -.075, -.090, -.115], np.linspace(.15, 1.10, 7)], 1)); v, f, x, n = geo.tube(P, np.array([.12, .15, .16, .155, .15, .13, .075]), 8, .40, up=(1, 0, 0)); add(c, MOUTH, v, f, x, n, 'jaw', .8, mirror=False, lod=0)
    for i, xx in enumerate((.032, .095, .155)): p0 = A(xx, -.125, 1.205-.45*xx**1.5*2); p1 = p0+[xx*.05, .072-.012*i, .045]; v, f, x, n = geo.tube(JAWF.p(np.stack([p0, (p0+p1)/2, p1])), np.array([.032, .031, .024]), 5, .55, up=(1, 0, 0)); add(c, TOOTH, v, f, x, n, 'jaw', .9, lod=0)
    # ---- ropes round the horns, chimes, rags. Not mirrored: people did this by hand
    def ring(sg, t0, turns, bone='head', rr=.020):
        P, R = horn(np.array([t0-.01, t0, t0+.01])); T_ = nz(P[2]-P[0]); N_ = nz(A(0, 0, 1)-T_*T_[2]); B_ = np.cross(T_, N_); m = 9*turns; a = np.linspace(0, 2*np.pi*turns, m+1); q = P[1]+T_*np.linspace(-.022*turns, .022*turns, m+1)[:, None]+(R[1]*1.03+rr*.7)*(np.cos(a)[:, None]*N_+np.sin(a)[:, None]*B_*.66); v, f, x, n = geo.tube(q*[sg, 1, 1], np.full(len(q), rr), 4, tip=False); add(c, PROP, v, f, x, n, bone, .9, mirror=False, lod=0, tag='cord'); return P[1]*[sg, 1, 1], R[1]
    def rod(a, b, r0, r1, bone, tag, sides=5, sc=1.1, lod=0, tip=True, n=2): v, f, x, nn = geo.tube(np.linspace(a, b, n+1), np.linspace(r0, r1, n+1), sides, tip=tip); add(c, PROP, v, f, x, nn, bone, sc, mirror=False, lod=lod, tag=tag)
    def disc(p, R, h_, bone, tag, sides=8): v, f, x, nn = geo.tube(np.array([p+[0, h_, 0], p+[0, h_*.99, 0], p, p-[0, .002, 0]]), np.array([.01, R, R, .01]), sides, up=(1, 0, 0), tip=False); add(c, PROP, v, f, x, nn, bone, 1.1, mirror=False, lod=1, tag=tag)
    def plate(p, w, h_, th, yaw, bone, tag, taper=.7):
        s = A(math.cos(yaw), 0, math.sin(yaw)); d = A(-math.sin(yaw), 0, math.cos(yaw)); Q = []
        for y_, k in ((0, .55), (-.18*h_, 1), (-.7*h_, 1*taper+.2), (-h_, .25)): Q += [p+s*w*k/2+[0, y_, 0], p-s*w*k/2+[0, y_, 0]]
        v = np.vstack([np.array(Q)+d*th/2, np.array(Q)-d*th/2]); f = []
        for i in range(3): a = i*2; f += [(a, a+1, a+2), (a+1, a+3, a+2), (8+a, 8+a+2, 8+a+1), (8+a+1, 8+a+2, 8+a+3), (a, a+2, 8+a), (a+2, 8+a+2, 8+a), (a+1, 8+a+1, a+3), (a+3, 8+a+1, 8+a+3)]
        n = np.vstack([np.tile(d, (8, 1)), np.tile(-d, (8, 1))]); x = np.zeros((16, 4)); x[:, 0] = np.tile(np.repeat(np.linspace(0, 1, 4), 2), 2); add(c, PROP, v, np.array(f), x, n, bone, 1.1, mirror=False, lod=0, tag=tag)
    def chime(sg, t0, bone, kind, L=.50, m=5, R=.115):
        p, hr = ring(sg, t0, 2); top = p-[0, hr*.66+.02, 0]; y0 = top[1]-.16; hub = A(p[0], y0, p[2]); rod(top+[0, .04, 0], hub+[0, .02, 0], .011, .011, bone, 'cord', 4, n=1, lod=1); disc(hub, R*1.35, .028, bone, 'wood')
        for i in range(m):
            a = 2*np.pi*i/m+.3; q = hub+R*A(math.cos(a), 0, math.sin(a)); l = L*(.62+.38*((i*2) % m)/(m-1)); rod(q, q-[0, .09, 0], .005, .005, bone, 'cord', 3, n=1); q = q-[0, .08, 0]
            if kind == 'bronze': rod(q, q-[0, l, 0], .021, .021, bone, 'bronze', 6, lod=1, n=1, tip=False)
            elif kind == 'bone': rod(q, q-[0, l*.8, 0], .024, .013, bone, 'bone', 5, lod=1, n=2)
            else: plate(q, .10, l*.75, .014, a+1.57, bone, 'slate')
        q = hub-[0, L*.62, 0]; rod(hub, q, .005, .005, bone, 'cord', 3, n=1); disc(q, .045, .05, bone, 'wood', 6); rod(q, q-[0, L*.48, 0], .005, .005, bone, 'cord', 3, n=1); plate(q-[0, L*.46, 0], .13, .24, .010, .6, bone, 'bronze' if kind != 'bronze' else 'bone')
    chime(1, .40, 'chime1_l', 'bronze', .56, 6); chime(-1, .40, 'chime1_r', 'bone', .52, 5); chime(1, .66, 'chime2_l', 'slate', .42, 4, .095); chime(-1, .66, 'chime2_r', 'bronze', .44, 5, .095)
    for sg, t0, cl in ((1, .25, 'cloth1'), (-1, .28, 'cloth2'), (1, .53, 'cloth3'), (-1, .52, 'cloth1'), (-1, .80, 'cloth3'), (1, .83, 'cloth2')):
        p, hr = ring(sg, t0, 1, rr=.015)
        for k in range(2): strip(c, p+A(r.uniform(-.05, .05), -hr*.55, r.uniform(-.06, .06)), r.uniform(.30, .55), r.uniform(.07, .11), 'chime1_l' if sg > 0 and t0 < .5 and False else 'head', cl, (r.uniform(-.4, .4), 0, 1), sg=sg)
    # ---- hair
    sh = dict(n=92, wid=.0125, clumps=9, wave=.022, crimp=(2, 6), tip=(.66, 1.), spread=.56, root=.22, lean=.05, base=.92, dark=.78)
    T = [tile(c, .52, 1.05, tuft('43372b', '67573f', 31, **sh)), tile(c, .52, 1.05, tuft('3d3227', '78684f', 32, **sh)), tile(c, .52, 1.05, tuft('3a2f25', '544737', 33, **sh)), tile(c, .45, .62, tuft('6a5e4f', '968d7e', 34, **{**sh, 'clumps': 6})), tile(c, .45, .62, tuft('7a7062', 'aaa294', 35, **{**sh, 'clumps': 6})), tile(c, .40, .50, tuft('4a3e32', '6f604c', 36, **{**sh, 'clumps': 7})), tile(c, .26, .26, tuft('343b20', '6d7044', 37, n=40, wid=.035, clumps=8, spread=.9, tip=(.4, 1.), root=.05)), tile(c, .26, .50, tuft('565a40', '84865f', 38, n=60, wid=.010, clumps=7, spread=.2, wave=.05, crimp=(4, 11), root=.1))]
    rg = lambda P: region(P)[1]; hair = growhair(c, coat); nh = lambda P: 1-rg(P)['head']; ax_ = lambda P: np.abs(P[:, 0])
    kw = dict(sink=.07, jitter=.14); Lg = lambda P: P[:, 1]
    hair(lambda P, N: nh(P)*S_(1.48, 1.58, Lg(P))*S_(2.05, 1.95, Lg(P))*S_(.55, .8, ax_(P))*(P[:, 2] < 1.9), 215, lambda P: np.clip(Lg(P)-.98, .45, 1.1), .46, T[:3], seg=3, lift=.10, fin=.30, droop=1.1, sway=('skirt', .75), **kw)
    hair(lambda P, N: nh(P)*S_(1.95, 2.05, Lg(P))*S_(2.75, 2.6, Lg(P))*(P[:, 2] < 1.9), 135, lambda P: np.clip(Lg(P)-1.05, .7, 1.25), .46, T[:3], seg=3, lift=.10, fin=.30, droop=1.0, sway=('skirt', .55), **kw)
    hair(lambda P, N: nh(P)*(Lg(P) < 1.75)*(Lg(P) > 1.42)*S_(.6, .5, ax_(P))*(np.abs(P[:, 2]) < 2.2), 60, .50, .46, T[:3], lift=.9, fin=.9, droop=1.6, **kw)
    hair(lambda P, N: nh(P)*S_(2.6, 2.75, Lg(P))*S_(3.55, 3.4, Lg(P))*(P[:, 2] < 1.7), 140, .84, .44, [T[0], T[2], T[5], T[0]], lift=.14, fin=.32, droop=.75, **kw)
    hair(lambda P, N: nh(P)*S_(3.3, 3.5, Lg(P)), 170, .55, .42, [T[3], T[4], T[4], T[5]], lift=.34, fin=.45, droop=.65, **kw)
    hair(lambda P, N: nh(P)*S_(1.55, 1.75, P[:, 2])*(Lg(P) > 1.9), 118, .80, .42, [T[0], T[1], T[5], T[2]], seg=3, lift=.16, fin=.35, droop=1.1, **kw)
    HI = HEAD.inv; JI = JAWF.inv
    hair(lambda P, N: S_(-.2, -.6, N@JAWF.v(A(0, 1., 0)))*(JI(P)[:, 2] > .20)*(JI(P)[:, 2] < 1.08)*(JI(P)[:, 1] < -.22)*(JI(P)[:, 1] > -.55)*(P[:, 1] > 1.35)*(ax_(P) < .42)*(P[:, 2] > 2.4), 46, .66, .34, [T[0], T[1], T[5]], seg=3, lift=.7, fin=.7, droop=1.5, sway=('beard', .8), **kw)
    hair(lambda P, N: (HI(P)[:, 2] < .22)*(HI(P)[:, 2] > -.25)*(HI(P)[:, 1] > .22)*S_(.42, .30, ax_(P)), 44, .46, .34, [T[5], T[0], T[1]], lift=.30, fin=.45, droop=.75, **kw)
    hair(lambda P, N: (HI(P)[:, 2] < .32)*(HI(P)[:, 2] > -.25)*(HI(P)[:, 1] < .06)*(HI(P)[:, 1] > -.55)*(ax_(P) > .25), 52, .52, .34, [T[0], T[5], T[1]], lift=.16, fin=.4, droop=1., **kw)
    hair(lambda P, N: nh(P)*S_(-2.35, -2.55, P[:, 2])*(Lg(P) > 1.8), 64, .95, .42, [T[0], T[2], T[1]], seg=3, lift=.12, fin=.4, droop=1., sway=('tail2', .5), **kw)
    hair(lambda P, N: rg(P)['leg']*(Lg(P) > .62)*(Lg(P) < 1.35), 70, .42, .28, [T[5], T[2]], lift=.14, fin=.4, droop=.8, sink=.05, jitter=.14)
    hair(lambda P, N: rg(P)['leg']*(Lg(P) > .30)*(Lg(P) < .56), 82, .34, .24, [T[5], T[1]], lift=.30, fin=.45, droop=.9, sink=.04, jitter=.14)
    hair(lambda P, N: nh(P)*S_(3.6, 3.9, Lg(P))*S_(.5, .8, N[:, 1]), 46, .17, .26, [T[6]], lift=.95, fin=.6, droop=.1, sink=.0, jitter=.5, seg=1)
    n_ = 26; xs = np.linspace(-.42, .42, n_)+r.normal(0, .02, n_); P, R = horn(.10+0*xs); q = np.stack([xs, HB[1]+.10+.262*.62*np.ones(n_)-.02*np.abs(xs), HB[2]+r.uniform(-.17, .06, n_)], 1); cardat(c, q, np.stack([xs*.5, .30+0*xs, 1.+0*xs], 1)+r.normal(0, .12, (n_, 3)), np.stack([1+0*xs, 0*xs, -.3*xs], 1)+r.normal(0, .2, (n_, 3)), .66, .30, [T[5], T[1], T[0]], 'head', seg=3, droop=2.6, N=(0, .8, .6))
    # moss and beard-lichen on the horns, both sides, a different scatter on each
    for sg in (1, -1):
        for n_, tl, up in ((34, 6, True), (26, 7, False)):
            t = r.uniform(.05, .82, n_); P, R = horn(t); T_ = nz(horn(np.minimum(t+.02, 1))[0]-P); a = r.uniform(-.7, .7, n_); fr = nz(A(0, 0, 1)-T_*T_[:, 2:3]); upv = np.cross(T_, fr); upv *= np.sign(upv[:, 1:2]); o_ = fr*np.sin(a)[:, None]*R[:, None]*.9+upv*np.cos(a)[:, None]*R[:, None]*.62*(1 if up else -1); Q = (P+o_*.92)*[sg, 1, 1]; D = (upv*(1 if up else -1)+r.normal(0, .35, (n_, 3)))*[sg, 1, 1]; S = r.normal(0, 1, (n_, 3))*[1, .2, 1]; S = S-nz(D)*(S*nz(D)).sum(1, keepdims=True); cardat(c, Q, D, S, .13 if up else .42, .24 if up else .20, [T[tl]], 'head', seg=1 if up else 2, droop=.0 if up else 2.)
MUZ = HEAD.p((0, -.33, 1.40))
def clips(rig, L):
    q = Quad(rig, FL[4], HL[4], (.655, .615)); ax = rig.lidax; TAU = 2*math.pi; hoff = MUZ-rig.p[rig.i['head']]; out = []; sn, cs = math.sin, math.cos; add_ = lambda *a, **k: out.append(Clip(*a, **k)); SHUT = -13.6; I3 = np.eye(3)
    def jaw(p, o=0., side=0.): p.rot('jaw', x=SHUT+o, y=side); return p
    def stand(p, dz=(0, 0, 0, 0), dx=(0, 0, 0, 0), dy=None):
        for i, l in enumerate(('fl', 'fr', 'hl', 'hr')): q.leg(p, l, q.toe[l]+[dx[i], 0 if dy is None else dy[i], dz[i]])
        return p
    def hang(p, t, T, am=5., wind=1., beard=(0, 0)):
        """chimes, beard and skirts hang true to gravity and swing with a lag. T = loop length"""
        w = TAU*t/T; p.world('beard', Rx(beard[0]*D)@Rz(beard[1]*D))
        for i, (b, k, ph) in enumerate((('chime1_l', 3, 0), ('chime1_r', 3, 1.7), ('chime2_l', 4, .6), ('chime2_r', 4, 2.9))): p.world(b, Rx(am*sn(k*w+ph)*D)@Rz(am*.8*sn(k*w+ph*1.7+1)*D)@Ry(8*wind*sn(w+ph)*D))
        return p
    def chew(p, t, f=.75, k=1.): w = TAU*t*f; jaw(p, (2.6+2.6*cs(w))*k, 4.2*sn(w)*k); return p
    def skirt(p, x=0, z=0, zr=None): p.rot('skirt_l', x=x, z=z); p.rot('skirt_r', x=x, z=z if zr is None else zr); return p
    ST = (.06, -.08, -.06, .10)
    def idle(t, T=12.):
        w = TAU*t/T; p = Pose(rig); p.move('hips', .06*sn(w), -.05+.012*sn(2*w), .02*sn(w)); p.rot('hips', y=.6*sn(w), z=1.1*sn(w)); p.rot('spine2', y=-.5*sn(w), z=-.7*sn(w)); p.rot('neck1', x=3+1.5*sn(w+.6), y=4*sn(w+1)); p.rot('neck2', x=2+sn(2*w), y=4*sn(w+.7)); p.rot('neck3', y=4*sn(w+.5)); p.rot('head', x=1+1.8*sn(2*w+.4), y=5*sn(w+.3), z=2.*sn(w)); chew(p, t, .75, .45+.55*S_(-.6, 0, sn(w-.6))); breath(p, 3*w, .026); ears(p, (6*sn(w+2), 5*sn(2*w)), (-6*sn(w+.6), 5*sn(2*w+1)), 99)
        for b, s in ((2.8, 'l'), (8.1, 'r'), (8.6, 'r')): f = 16*sn((t-b)*13)*math.exp(-((t-b-.25)/.28)**2); p.rot('ear_'+s, y=f*(1 if s == 'l' else -1), x=f*.5)
        p.rot('tail1', y=7*sn(2*w), z=0); p.rot('tail2', y=10*sn(2*w-.8), x=2*sn(w)); skirt(p, 1.2*sn(2*w), 1.5*sn(2*w+.6), 1.5*sn(2*w+1.6)); hang(p, t, T, 3.2, beard=(3*sn(2*w-1), 2*sn(w-.7)))
        for b in (1.6, 5.2, 5.7, 10.1): k = max(0., 1-abs(t-b)/.22); lids(p, ax, 62*k*k*(3-2*k))
        return stand(p, ST)
    add_('idle', 12., idle, fps=20)
    def graze(t, T=10.):
        w = TAU*t/T; p = Pose(rig); p.move('hips', .03*sn(w), -.12, .10); p.rot('hips', x=4.5+.3*sn(w), y=.5*sn(w)); p.rot('spine1', x=2.5); p.rot('spine2', x=3); p.rot('chest', x=8+.5*sn(w), y=.8*sn(w)); tug = max(0, sn(4*w-.5))**5; yw = 9*sn(w)+3*sn(2*w+1); p.solve([('neck1', 'y', yw*.5, .4, -20, 20), ('neck1', 'x', 44, 1., 0, 80), ('neck2', 'x', 24, 1.2, -10, 55), ('neck3', 'x', 8, 1.4, -20, 40), ('head', 'x', -30, 1.3, -65, 40)], ('head', hoff), (0, .16+.13*tug, 3.05+.12*sn(w+1)-.08*tug), mask=(0, 1, 1)); p.rot('neck2', y=yw*.3); p.rot('head', y=yw*.4, z=2.5*sn(2*w)+4*tug); chew(p, t, .8, .9); breath(p, 3*w, .026); ears(p, (8+5*sn(w), 6), (4*sn(w+2), 6), 99); p.rot('tail1', y=8*sn(2*w)); p.rot('tail2', y=11*sn(2*w-.8)); skirt(p, 1.5*sn(2*w), 1.4*sn(2*w+.6), 1.4*sn(2*w+1.5)); hang(p, t, T, 4.5, beard=(4*sn(2*w), 0))
        for b in (2.2, 6.9): k = max(0., 1-abs(t-b)/.22); lids(p, ax, 62*k*k*(3-2*k))
        lids(p, ax, 10); return stand(p, (.42, -.12, .10, -.10), (.10, -.06, 0, 0))
    add_('graze', 10., graze, fps=20)
    def walk(t, T=2.6, v=.98):
        u = t/T; w = TAU*u; p = Pose(rig); p.move('hips', .085*sn(w+.5), -.10+.035*cs(2*w-.5), .02*sn(2*w)); p.rot('hips', x=.8*sn(2*w), y=2.6*cs(w+.3), z=2.4*sn(w+.3)); p.rot('spine1', y=-1.3*cs(w+.3), z=-1.*sn(w+.3)); p.rot('spine2', y=-1.4*cs(w+.3), z=-1.1*sn(w+.3)); p.rot('chest', x=.8*sn(2*w+1), y=-1.5*cs(w+1.8), z=2.*sn(w+1.8)); p.rot('neck1', x=5+2.4*sn(2*w+2.0), y=1.6*cs(w+1.6)); p.rot('neck2', x=2+1.6*sn(2*w+1.5), y=1.2*cs(w+1.3)); p.rot('neck3', x=1.*sn(2*w+1)); p.rot('head', x=-3-2.6*sn(2*w+1.2), y=-1.2*cs(w), z=2.*sn(w+1)); jaw(p, 1.2+.8*sn(2*w)); breath(p, w, .016); p.move('ribs', .02*sn(w-.8), .022*sn(2*w-1.8), 0); ears(p, (6*sn(2*w), 8*sn(2*w+.5)), (6*sn(2*w+.4), 8*sn(2*w+.9)), 99); p.rot('tail1', y=8*sn(w), x=2*sn(2*w)); p.rot('tail2', y=12*sn(w-.8), x=4*sn(2*w-.6)); skirt(p, 4.5*sn(2*w-1.), 2.5+3.8*sn(w-.9), -2.5+3.8*sn(w-.9)); hang(p, t, T*1., 0., beard=(6*sn(2*w-.6), 5*sn(w-.9)))
        for i, b in enumerate(('chime1_l', 'chime1_r', 'chime2_l', 'chime2_r')): p.rot(b, x=10*sn(2*w+i*.8), z=8*sn(w+i*1.1))
        return q.gait(p, t, T, v, (.70, .70), dict(hl=0., fl=.23, hr=.5, fr=.73), (.34, .27), ((17, 46, -4), (19, 34, -3)), (52, 30), bias=(-.04, -.02), side=.10)
    add_('walk', 2.6, walk, speed=.98, fps=30)
    def rumble(t):
        a = keys(t, (0, 0), (1.5, 1), (5.2, 1), (7.0, 0)); br = keys(t, (.3, 0), (1.6, 1), (4.9, -.45), (6.2, 0)); o = keys(t, (1.45, 0), (2.0, 1), (4.4, .85), (5.1, 0)); tr = o*sn(t*TAU*5.5); sh = keys(t, (5.3, 0), (5.6, 1), (6.5, 0)); s_ = sh*sn((t-5.3)*TAU*2.2); p = Pose(rig); p.move('hips', 0, -.06*a-.03, -.05*a); p.rot('hips', x=-1.6*a); p.rot('spine2', x=-1.4*a); p.rot('chest', x=-5*a, z=.15*tr); p.rot('neck1', x=-20*a+.25*tr, y=5*s_); p.rot('neck2', x=-13*a, y=5*s_); p.rot('neck3', x=-8*a); p.rot('head', x=-9*a+2.*sn(t*1.3)*a+.4*tr, z=7*s_); jaw(p, 1+17*o+.5*tr); k = 1+.055*br+.004*tr; p.S[rig.i['ribs']] = [k, 1+.02*br, k]; ears(p, (24*a+12*s_, -10*a), (24*a-12*s_, -10*a), 99); p.rot('tail1', x=-12*a); p.rot('tail2', x=-8*a, y=4*s_); skirt(p, 2*a+.8*tr, .8*tr+4*s_, -.8*tr+4*s_); hang(p, t, 7., 2.5+9*sh+3*o, beard=(-6*o+3*tr, 10*s_)); lids(p, ax, 34*o+6); return stand(p, ST)
    add_('rumble', 7., rumble, loop=False, fps=30)
    def lying(t, T=10.):
        """down on the brisket with the legs folded under the skirts"""
        w = TAU*t/T; p = Pose(rig); p.move('hips', .10, -1.42, -.05); p.rot('hips', x=1.5, z=5); p.rot('spine2', z=-1.5); p.rot('chest', x=-1.5+.4*sn(w), z=-2); p.rot('neck1', x=7+1.2*sn(w)); p.rot('neck2', x=3, y=6); p.rot('neck3', x=0, y=6); p.rot('head', x=-16+1.5*sn(w+.6), y=6, z=1.5*sn(w)); chew(p, t, .6, .35+.4*S_(-.2, .5, sn(w))); breath(p, 2*w, .034)
        for s in 'lr': k = 1 if s == 'l' else -1; p.rot('fl_upper_'+s, x=34, z=k*6); p.rot('fl_lower_'+s, x=-112); p.rot('fl_cannon_'+s, x=156); p.rot('fl_foot_'+s, x=10); p.rot('hl_thigh_'+s, x=-42, z=k*10); p.rot('hl_shank_'+s, x=100); p.rot('hl_cannon_'+s, x=-124); p.rot('hl_foot_'+s, x=28)
        ears(p, (4*sn(w), 10), (-4*sn(w+1), 10), 99); p.rot('tail1', x=-6, y=10); p.rot('tail2', x=-40, y=14); skirt(p, 0, 9+1.2*sn(2*w), -9-1.2*sn(2*w)); hang(p, t, T, 3., beard=(-25+2*sn(w), 0)); lids(p, ax, 30+8*sn(w)+34*max(0, sn(w*2+1))**14); return p
    add_('lie', 10., lying, fps=20)
    def lie_down(t):
        """knees first, then the haunches; play it backwards to stand up"""
        a = keys(t, (.3, 0), (2.2, 1)); b = keys(t, (1.7, 0), (4.2, 1)); g = Pose(rig); g.move('hips', .04*a, -.05-.95*b*.6, .06*a); g.rot('hips', x=13*a*(1-b)); g.rot('chest', x=4*a*(1-b)); g.rot('neck1', x=3+12*a); g.rot('neck2', x=2+8*a); g.rot('head', x=1-14*a, y=5*b); jaw(g, 1); lids(g, ax, 14*a); hang(g, t, 5., 3+4*a)
        for i, l in enumerate(('fl', 'fr', 'hl', 'hr')): fo = l[0] == 'f'; k = a if fo else b; k2 = k*(1 if l[1] == 'l' else .92); q.leg(g, l, q.toe[l]+[0, .10*k2, ST[i]+(-.62 if fo else .45)*k2], (74 if fo else 30)*k2, k2, carp=105*k2 if fo else 0, hock=50*k2 if not fo else 0)
        k = keys(t, (1.4, 0), (4.6, 1)); r = blend(g, lying(0.), float(k)); yl = r.T[rig.i['hips'], 1]; bo = math.exp(-max(0, t-4.6)*5)*sn(max(0, t-4.6)*12)*(t > 4.6); r.rot('neck1', x=2.5*bo); r.rot('skirt_l', z=5*bo); r.rot('skirt_r', z=-5*bo); return r
    add_('lie_down', 5.6, lie_down, loop=False, fps=24)
    return out, q
if __name__ == '__main__':
    import time; from lib.clayview import quick; t = time.time(); S = sculpt(); v, f = mesh(S.coarse(), *BOX, H); print(len(v), len(f), time.time()-t); e = geo.eyeball(EYP, EYER, EAX, EUP); er = geo.ear(HEAD.p((.38, .10, -.04)), HEAD.p((.98, -.30, -.10)), HEAD.v((.30, -.15, .95)), .155, cup=.45, nt=7, nu=5, th=.02, curl=.10, root=.42); P, R = horn(np.linspace(0, 1, 30)); hn = geo.tube(P, R, 10, .66, up=(0, 0, 1))
    quick(v, f, TMP+'/clay_hoarback.png', [(math.pi/2, 0, (0, 2.3, .5), 8.), (.75, .12, (0, 2.3, .4), 8.), (math.pi/2, 0, HC, 2.8), (.6, .12, HC, 3.), (0, 0, (0, 2.3, 0), 7.), (math.pi, .1, (0, 2.2, 0), 7.)], extra=[(e[0], e[1], (.2, .16, .08)), (er[0], er[1], (.3, .27, .25)), (hn[0], hn[1], (.5, .45, .35))])
