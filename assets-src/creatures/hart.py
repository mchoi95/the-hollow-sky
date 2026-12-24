"""The hart: a red-deer stag whose antlers close towards a broken ring. Numbers are metres on a 1.24 m shoulder."""
from lib.sdf import *
A = lambda *x: np.array(x, float)
NAME = 'hart'
SQ = .84
HEAD = Frame((0, 1.635, .915), .62, 1.0)          # skull frame: origin between the ears, +z along the nose
FL = [A(.135, .87, .56), A(.145, .755, .43), A(.128, .425, .470), A(.126, .130, .456), A(.128, .0, .545)]     # shoulder, elbow, knee, fetlock, toe
HL = [A(.105, .985, -.48), A(.150, .765, -.31), A(.125, .515, -.605), A(.120, .135, -.578), A(.122, .0, -.490)]  # hip, stifle, hock, fetlock, toe

def sculpt():
    S = Sculpt(); S.ground = 0.
    # torso: z, centre y, up, down, half width, n_up, n_down
    T = [(-.752, .985, .055, .045, .030), (-.715, .98, .100, .115, .080), (-.62, .97, .165, .165, .135), (-.48, .96, .235, .190, .165, 2.0, 2.2), (-.32, .955, .243, .195, .160, 1.9, 2.2), (-.12, .94, .245, .240, .185, 1.85, 2.2), (.08, .93, .252, .275, .200, 1.8, 2.15), (.26, .93, .285, .295, .185, 1.65, 2.1),
         (.42, .945, .300, .285, .150, 1.6, 2.0), (.55, .965, .255, .240, .125, 1.8, 2.0), (.65, .97, .170, .170, .095), (.71, .97, .07, .08, .05)]
    S.loft([(0, y, z, u, d, w, *n) for z, y, u, d, w, *n in T], .05, name='torso')
    S.loft([(0, .99, .36, .20, .24, .13), (0, 1.09, .56, .175, .235, .128, 1.8, 2.0), (0, 1.27, .70, .135, .195, .108, 1.9, 1.9), (0, 1.44, .80, .108, .150, .088), (0, 1.55, .865, .084, .100, .072), (0, 1.62, .910, .066, .066, .056), (0, 1.66, .955, .03, .03, .03)], .12, name='neck')
    # shoulder, haunch
    S.ell((.092, 1.00, .37), (.046, .19, .115), .10, (.32, 0, .16)); S.ell((.135, .86, .42), (.048, .13, .135), .07, (.2, .1, -.05)); S.ell((.125, .89, .565), (.055, .105, .075), .08, (.25, 0, 0))
    S.ell((.090, 1.04, -.45), (.062, .115, .185), .10, (-.15, 0, .38)); S.ell((.110, .94, -.585), (.055, .130, .085), .09, (.18, 0, 0)); S.ell((.128, .86, -.360), (.046, .120, .080), .07, (-.35, 0, 0))
    # fore leg
    S.limb([(.96, .620, .43, .118, .048), (.86, .598, .382, .130, .058), (.785, .556, .338, .138, .057), (.735, .521, .345, .139, .051), (.68, .501, .374, .137, .043), (.60, .492, .407, .133, .034), (.52, .493, .431, .130, .027), (.455, .501, .443, .128, .0265), (.425, .505, .443, .128, .030), (.39, .496, .440, .127, .0268), (.33, .4835, .4395, .126, .0198), (.24, .4775, .4375, .126, .0178), (.17, .4765, .4325, .126, .0196),
        (.132, .481, .427, .126, .0245), (.100, .491, .449, .127, .0218), (.070, .515, .467, .128, .0255), (.040, .533, .477, .128, .0295), (0., .558, .484, .128, .0330), (-.03, .575, .488, .128, .035)], .04, name='fore')
    S.ell((.150, .745, .385), (.028, .045, .038), .035); S.ell((.150, .665, .465), (.026, .085, .038), .03, (.1, 0, 0)); S.ell((.138, .430, .497), (.018, .022, .010), .015); S.ell((.128, .405, .444), (.013, .016, .012), .015)
    # hind leg
    S.limb([(1.04, -.36, -.66, .092, .060), (1.00, -.300, -.705, .105, .082), (.90, -.262, -.695, .122, .078), (.84, -.258, -.660, .134, .072), (.78, -.267, -.612, .141, .064), (.72, -.305, -.586, .142, .054), (.66, -.366, -.590, .139, .044), (.60, -.438, -.611, .133, .0345), (.555, -.512, -.640, .128, .0275), (.525, -.547, -.654, .126, .029), (.49, -.572, -.650, .125, .0285), (.455, -.583, -.6445, .124, .0255), (.37, -.5835, -.6285, .122, .0196), (.26, -.5745, -.6155, .121, .0180), (.175, -.5615, -.6075, .120, .0202),
        (.135, -.553, -.608, .120, .0250), (.103, -.545, -.588, .121, .0222), (.073, -.522, -.571, .122, .0260), (.042, -.504, -.561, .122, .0295), (0., -.479, -.554, .122, .0330), (-.03, -.462, -.550, .122, .035)], .04, name='hind')
    S.ell((.125, .555, -.640), (.0155, .040, .016), .03, (-.15, 0, 0)); S.ell((.152, .765, -.300), (.034, .050, .036), .04); S.ell((.144, .69, -.455), (.032, .075, .042), .04, (.7, 0, 0))
    for z0, x0 in ((.522, .128), (-.513, .122)):       # cloven hoof, dew claws
        S.ell((x0, .0, z0+.030), (.0042, .050, .050), .006, op=1); S.ell((x0, .0, z0-.052), (.004, .022, .022), .006, op=1)
        for dx in (-.013, .013): S.ell((x0+dx, .088, z0-.100), (.0085, .015, .0095), .008, (-.4, 0, 0))
    # belly tuck and sheath, brisket keel, tail stump
    S.ell((0, .70, -.20), (.022, .025, .06), .05); S.ell((0, .73, .60), (.045, .10, .09), .10, (.6, 0, 0)); S.cap((0, 1.075, -.70), (0, .965, -.770), .028, .015, .05)
    # ---- skull: drawn long, then squeezed in front of the eyes
    S.F = HEAD; Z = lambda z: z if z < .14 else .14+(z-.14)*SQ
    H = [(-.075, -.025, .020, .025, .022), (-.05, -.018, .046, .050, .044), (-.02, -.012, .062, .070, .058), (.04, -.012, .074, .088, .066, 2.1, 1.9), (.10, -.014, .073, .090, .0655, 2.3, 1.8), (.155, -.020, .063, .083, .0545, 2.3, 1.8), (.215, -.028, .053, .069, .0440, 2.2, 1.9), (.28, -.033, .046, .058, .0385, 2.2, 2.0), (.335, -.035, .043, .050, .0395, 2.3, 2.2), (.375, -.037, .039, .045, .0405, 2.4, 2.4), (.400, -.040, .028, .036, .0330, 2.4, 2.2), (.414, -.043, .013, .018, .0160)]
    S.loft([(0, y, Z(z), u, d, w, *n) for z, y, u, d, w, *n in H], .045, name='head')
    S.ell((.038, -.062, .070), (.026, .044, .062), .03, (.25, .12, 0)); S.ell((.040, -.070, .015), (.022, .042, .034), .03)                       # cheek, jaw angle
    S.ell((.050, .036, .112), (.018, .0100, .042), .026, (.20, -.20, -.30)); S.ell((.058, -.018, .124), (.012, .010, .034), .016, (.1, -.25, 0))    # brow, cheekbone
    S.ell((.043, .058, .035), (.019, .024, .021), .025)                                                                                              # pedicle
    S.ell((.0715, .0075, .122), (.0235, .0215, .0275), .010, (0, -.30, 0), op=1)                                                                     # orbit
    S.ell((.0505, -.006, Z(.163)), (.0055, .0060, .0150), .008, (.55, -.30, 0), op=1)                                                                  # tear pit
    S.ell((.0300, -.030, Z(.3850)), (.0100, .0062, .0135), .007, (.5, -.75, .35), op=1); S.ell((.026, -.018, Z(.379)), (.012, .006, .016), .010, (.2, -.5, .3))   # nostril and wing
    S.fn = True
    S.ell((0, -.030, Z(.413)), (.0026, .022, .010), .004, op=1)
    S.loft([(.034, -.0635, Z(.40), .0024, .0024, .014), (.038, -.0620, Z(.37), .0022, .0022, .014), (.039, -.0610, Z(.33), .0020, .0020, .012), (.040, -.0600, Z(.285), .0016, .0016, .010), (.040, -.0625, Z(.262), .0008, .0008, .005)], .007, op=1, name='mouth')
    S.loft([(.0, -.0635, Z(.425), .0024, .0024, .012), (.022, -.0635, Z(.408), .0024, .0024, .012), (.036, -.0632, Z(.392), .0024, .0024, .012)], .007, side=(0, 0, 1), op=1, name='mouth2')
    S.fn = False; S.F = W0
    # mane: hanging locks on throat, chest
    S.lump((0, 1.02, .66), (.24, .40, .30), .013, (24, 24, 24), (1, 4, 1), 3); S.lump((0, 1.33, .68), (.2, .24, .22), .006, (30, 30, 30), (1, 3, 1), 5)
    return S

EYP = HEAD.p((.0500, .0075, .1205)); EYER = .0245; EAX = HEAD.v((.86, .10, .47))
BOX = ((0, -.02, -.84), (.27, 1.78, 1.34)); H = .0050
# ------------------------------------------------------------------ build settings
from lib import geo, bake
from lib.geo import nz, segd
from lib.bake import S_, rgb, fb, mix
from lib.pipeline import *
from lib.anim import *
from lib.parts import *
SIZE = 1024; BODY = 1880; TRIS = (7000, 2150, 462); CARDLOD = (.38, .07); LODTILE = .22; SEED = 4
HC = HEAD.p((0, 0, .17)); WARP = [(HC, (.22, .22, .24), 1.5), ((.127, .06, .50), (.10, .12, .10), .8), ((.121, .06, -.53), (.10, .12, .10), .8)]
def hl(P): L = HEAD.inv(P); L[:, 2] = np.where(L[:, 2] < .14, L[:, 2], .14+(L[:, 2]-.14)/SQ); return L
def hp(x, y, z): return HEAD.p((x, y, z if z < .14 else .14+(z-.14)*SQ))
def scale(v, n): L = hl(v); return 1+1.25*S_(-.04, .08, L[:, 2])*(np.abs(L[:, 1]) < .3)*(v[:, 1] > 1.2)+.25*S_(.55, .35, v[:, 1])
def skeleton(c):
    E = tuple(EYP); J = [('root', None, (0, 0, 0)), ('hips', 'root', (0, 1.03, -.45)), ('spine1', 'hips', (0, 1.06, -.22)), ('spine2', 'spine1', (0, 1.05, .02)), ('ribs', 'spine2', (0, .94, .12)), ('chest', 'spine2', (0, 1.05, .25)), ('neck1', 'chest', (0, 1.08, .46)), ('neck2', 'neck1', (0, 1.26, .66)), ('neck3', 'neck2', (0, 1.44, .79)), ('head', 'neck3', (0, 1.60, .885)), ('jaw', 'head', hp(0, -.05, .045)), ('ear_l', 'head', hp(.056, .014, -.012)), ('eye_l', 'head', E), ('lid_l', 'head', E), ('tail1', 'hips', (0, 1.07, -.69)), ('tail2', 'tail1', (0, 1.0, -.75)),
        ('fl_scap_l', 'chest', (.075, 1.15, .36)), ('fl_upper_l', 'fl_scap_l', FL[0]), ('fl_lower_l', 'fl_upper_l', FL[1]), ('fl_cannon_l', 'fl_lower_l', FL[2]), ('fl_foot_l', 'fl_cannon_l', FL[3]), ('hl_thigh_l', 'hips', HL[0]), ('hl_shank_l', 'hl_thigh_l', HL[1]), ('hl_cannon_l', 'hl_shank_l', HL[2]), ('hl_foot_l', 'hl_cannon_l', HL[3])]
    P = {j[0]: j[2] for j in J}; g = [('hips', (0, 1.04, -.64), (0, 1.06, -.22), 1.), ('spine1', (0, 1.06, -.22), (0, 1.05, .02), 1.), ('spine2', (0, 1.05, .02), (0, 1.05, .25), 1.), ('chest', (0, 1.05, .25), (0, 1.06, .50), 1.), ('chest', (0, .82, .30), (0, .85, .52), 1.), ('hips', (0, .86, -.52), (0, .84, -.34), 1.), ('spine1', (0, .80, -.30), (0, .77, -.08), 1.), ('spine2', (0, .77, -.08), (0, .75, .20), 1.), ('spine1', (.10, .92, -.22), (.11, .92, -.04), 1.), ('spine2', (.11, .92, -.04), (.11, .92, .18), 1.), ('neck1', P['neck1'], P['neck2'], 1.), ('neck2', P['neck2'], P['neck3'], 1.), ('neck3', P['neck3'], P['head'], 1.), ('head', P['head'], hp(0, -.03, .38), 1.), ('tail1', P['tail1'], P['tail2'], .8), ('tail2', P['tail2'], (0, .95, -.775), .8),
        ('fl_scap_l', (.075, 1.13, .36), FL[0], .9), ('fl_upper_l', FL[0], FL[1], 1.), ('fl_lower_l', FL[1], FL[2], 1.), ('fl_cannon_l', FL[2], FL[3], 1.), ('fl_foot_l', FL[3], (.128, .02, .52), 1.), ('hl_thigh_l', HL[0], HL[1], 1.05), ('hl_shank_l', HL[1], HL[2], 1.), ('hl_cannon_l', HL[2], HL[3], 1.), ('hl_foot_l', HL[3], (.122, .02, -.515), 1.)]
    return J, g
def weights(c, v, n, W):
    J = c.JN; L = hl(v); hd = W[:, J['head']]; w = S_(-.046, -.074, L[:, 1])*S_(.03, .13, L[:, 2])*hd; W[:, J['jaw']] += w; W[:, J['head']] -= w
    k = .6*np.exp(-((v[:, 2]-.10)/.24)**2)*S_(1.16, .98, v[:, 1])
    for b in ('spine1', 'spine2', 'chest'): m = W[:, J[b]]*k; W[:, J['ribs']] += m; W[:, J[b]] -= m
    return W/W.sum(1, keepdims=True)
def region(P):
    """soft masks over the coat"""
    L = hl(P); y, z = P[:, 1], P[:, 2]; dn, q = segd(P, (0, 1.02, .42), (0, 1.60, .90)); t = np.clip((q[:, 1]-1.02)/.58, 0, 1); head = S_(-.105, -.035, L[:, 2]+.55*np.minimum(L[:, 1]+.06, 0))*S_(-.19, -.13, L[:, 1])*(y > 1.3); neck = S_(.0, .12, t)*(1-head)*S_(.20, .34, z); mane = neck*S_(.0, .06, .055*0+(1.03+(z-.42)*1.18)-y+.10); brisk = S_(.44, .60, z)*S_(1.12, .98, y)*S_(.60, .70, y); leg = S_(.80, .64, y)*(1-S_(.60, .72, y)*(np.abs(z) < .28)); belly = S_(.80, .70, y)*(np.abs(z-.0) < .42)*(P[:, 0] < .17)*(1-leg*.0); return L, dict(head=head, neck=neck, mane=np.clip(mane+brisk, 0, 1), leg=leg, belly=np.clip(belly, 0, 1), t=t)
def coat(P, N):
    L, r = region(P); n = len(P); o = np.ones(n); y, z = P[:, 1], P[:, 2]; f = np.stack([0*o, -.30-.55*S_(1.05, .80, y), -o], 1); hau = S_(-.28, -.5, z)*S_(1.12, .9, y); f = mix(f, np.array([0, -1., -.45]), hau); sh = np.exp(-((z-.45)/.14)**2)*S_(1.15, .9, y); f = mix(f, np.array([0, -1., -.35]), sh)
    f = mix(f, np.stack([0*o, -.95*o, -.62+.75*S_(.0, .12, z-.42-(y-1.02)*.83)], 1), r['neck']); f = mix(f, np.array([0, -1., .12]), r['mane']*(1-r['neck'])); f = mix(f, np.array([0, -1., -.10]), r['leg']); hz = HEAD.v(np.array([0, 0, -1.])); hy = HEAD.v(np.array([0, 1., 0])); ed = np.linalg.norm((L-[.055, .008, .12]), axis=1); f = mix(f, hz-.25*hy*S_(0, -.05, L[:, 1])[:, None]+.0, r['head']); f = f-N*(f*N).sum(1, keepdims=True)
    f = np.where(np.linalg.norm(f, axis=1, keepdims=True) < .08, f+[0, -.3, 0], f); m, h, l, b = r['mane'], r['head'], r['leg'], r['belly']; nk = r['neck']*S_(1.02, .70, r['t']); nose = h*S_(.20, .34, L[:, 2])
    return dict(flow=nz(f), len=lerp(o, .036, (r['neck'], .026), (nk, .055), (m, .085), (b*.8, .050), (l, .017), (h, .0155), (nose, .009)), wid=lerp(o, .0062, (r['neck'], .0052), (nk, .0085), (m, .0115), (l, .0042), (h, .0036), (nose, .0028)), depth=lerp(o, .0024, (nk, .0042), (m, .0075), (l, .0010), (h, .0009), (nose, .0005)), mess=lerp(o, .13, (m, .22), (l, .07), (h, .08)), wave=.10+.16*m, contrast=lerp(o, 1., (m, 1.25), (h, .75), (l, .75)))
C = {k: rgb(v) for k, v in dict(back='584536', flank='77604a', belly='a8927a', rump='cdb891', mane='43342a', manet='76604a', leg='5f4938', legf='3d2f26', head='6b5240', brow='4a382c', pale='b9a68a', cres='d9ccb0', dark='1c1613').items()}
def coatcol(P, N, R):
    L, r = region(P); x, y, z = P.T; m1 = fb(P, 5., 3, 3)-.5; m2 = fb(P, 17., 7, 3)-.5; c = mix(C['flank'], C['back'], S_(.98, 1.18, y+m1*.10)); c = mix(c, C['belly'], S_(.80, .69, y+m1*.05)*(np.abs(z+.02) < .42)*(1-r['leg']*.6)); 
    rp = S_(.20, .135, np.sqrt((z+.74)**2*1.0+(y-.99)**2*.75+(x*.55)**2)+m2*.03); edge = np.exp(-((np.sqrt((z+.74)**2+(y-.99)**2*.75+(x*.55)**2)-.215)/.028)**2); c = mix(c, C['legf'], edge*.55*(z < -.4)); c = mix(c, C['rump'], rp)
    c = mix(c, mix(C['mane'], C['manet'], S_(.35, .8, R)), np.clip(r['neck']*.85+r['mane'], 0, 1)*(1-.45*S_(.02, -.10, z-.42-(y-1.02)*.83-.02))); lg = mix(C['leg'], C['legf'], S_(.0, .9, N[:, 2]*.6+.35+m2)); c = mix(c, lg, r['leg']); c = mix(c, C['legf'], r['leg']*S_(.16, .07, y)*.7); ds = np.exp(-(x/.030)**2)*S_(1.0, 1.12, y)*(z < .5)*(1-rp); c = mix(c, C['legf'], ds*.6)
    lx, ly, lz = L.T; h = mix(C['head'], C['brow'], S_(.02, .055, ly)*S_(.22, .12, lz)); h = mix(h, C['brow']*.9, np.exp(-(lx/.020)**2)*S_(.0, .02, ly)*S_(.14, .24, lz)*.8); h = mix(h, C['pale'], S_(-.035, -.085, ly+m2*.03)*.85*S_(-.05, .06, lz+m2*.05)); h = mix(h, C['pale'], S_(.30, .36, lz)*S_(.0, -.02, ly)*.8); e = np.linalg.norm((L-[.055, .0075, .1205])*[.8, 1.15, .82], axis=1); h = mix(h, C['pale'], np.exp(-((e-.034)/.010)**2)*.75); h = mix(h, C['dark'], S_(.030, .024, e)*.85); h = mix(h, C['dark'], np.exp(-np.linalg.norm((L-[.0505, -.006, .163])/[.02, .008, .016], axis=1)**2)*.7)
    q = np.hypot(lx, (lz-.128)); cr = np.exp(-((q-.032)/.0062)**2)*S_(.004, -.012, lz-.128-.010)*S_(.015, .035, ly); h = mix(h, C['cres'], cr*.62); c = mix(c, h, r['head']); return c*(1+.35*m1+.20*m2)[:, None]*(.90+.2*R)[:, None]
def bare(c, P, N, X, K, T, col, ro, h, NH):
    L = hl(P); lx, ly, lz = L.T; b = K == FUR; q = fb(P, 160., 41, 3); y = P[:, 1]
    nm = b*S_(.366, .384, lz-.35*np.abs(ly+.034)+.004*np.sin(lx*400))*S_(-.064, -.056, ly)*(lz > .3); cob = S_(.35, .62, fb(P, 420., 43, 2)); col[:] = mix(col, rgb('1d1816')*(.7+.7*cob)[:, None], nm); ro[:] = ro*(1-nm)+(.42+.14*(1-cob))*nm; h[:] = h*(1-nm)+cob*.0007*nm
    nl = b*np.exp(-np.linalg.norm((L-[.0285, -.030, .386])/[.012, .0085, .013], axis=1)**4); col[:] = mix(col, rgb('0c0908'), nl*.95); mo = b*np.exp(-((ly+.0625)/.0030)**2)*S_(.262, .28, lz)*(np.abs(lx) > .0); col[:] = mix(col, rgb('140e0c'), mo*.9); ro[:] = ro*(1-mo)+.45*mo
    hf = b*S_(.062, .054, y+(q-.5)*.012); rg = np.sin(y*900+q*9)*.5+.5; col[:] = mix(col, mix(rgb('17120f'), rgb('41362b'), .35*rg+.5*q), hf); ro[:] = ro*(1-hf)+(.40+.2*q)*hf; h[:] = h*(1-hf)+(rg*.0004+q*.0008)*hf
    k = K == HORN
    if k.any(): a, r_, hh = horncol(X[k], P[k]); col[k] = a; ro[k] = r_; h[k] = hh
    k = K == EAR
    if k.any(): t, u, sd = X[k].T[:3]; st = fb(np.stack([u*11, t*2.6, sd*9], 1), 1., 47, 2); st2 = fb(np.stack([u*22, t*4, sd*9], 1), 1., 48, 2); e = np.abs(u); o = mix(rgb('6a5240'), rgb('43332a'), S_(.6, .95, np.maximum(e, t))); i = mix(rgb('8d6f62'), rgb('c4b295'), S_(.25, .8, e+st*.4-.1)); i = mix(i, rgb('54403a'), S_(.35, .0, t)*S_(.6, .1, e)); col[k] = mix(o, i, (sd > .5)*1.)*(.62+.75*st)[:, None]; ro[k] = .82; h[k] = st*.0022+st2*.0009
    k = K == LID
    if k.any(): rim = S_(.30, .10, X[k][:, 0]); st = fb(np.stack([X[k][:, 1]*46, X[k][:, 0]*4, 0*rim], 1), 1., 49, 2); col[k] = mix(mix(C['head'], C['pale'], S_(.3, .9, X[k][:, 0])*.5)*(.55+.75*st)[:, None], rgb('15100e'), rim); ro[k] = .80*(1-rim)+.42*rim; h[k] = st*.0006*(1-rim)
    return None
def parts(c):
    c.eyetile = tile(c, .115, .115, eye_tile()); v, f, x, n = geo.eyeball(EYP, EYER, EAX); add(c, EYE, v, f, x, n, 'eye_l')
    v, f, x, n, rx = geo.lid(EYP, EYER*1.05, EAX, math.radians(56), math.radians(150), nv=4); add(c, LID, v, f, x, n, 'lid_l', 1.9, lod=1); v, f, x, n, _ = geo.lid(EYP, EYER*1.045, EAX, math.radians(-46), math.radians(-122)); add(c, LID, v, f, x, n, 'head', 1.9, lod=1); c.info = dict(lid_axis=rx.tolist())
    v, f, x, n = geo.ear(HEAD.p((.050, .012, -.012)), HEAD.p((.236, .052, -.050)), HEAD.v((.25, -.10, .95)), .047, cup=.50, nt=6, nu=5, th=.004, curl=.06, root=.42); W = one(c, len(v), 'ear_l'); k = S_(.16, 0, x[:, 0]); W *= (1-k)[:, None]; W[:, c.JN['head']] += k; add(c, EAR, v, f, x, n, W, 1.5)
    # ---- antlers: two beams that almost close into a ring, tines standing off it like rays
    B = HEAD.p((.042, .060, .030)); K_ = np.array([(.034, -.035, .012), (.052, .045, -.012), (.105, .115, -.045), (.225, .195, -.100), (.335, .335, -.170), (.368, .495, -.215), (.325, .665, -.215), (.215, .800, -.155), (.062, .868, -.065)])*[1, 1, 1]+[0, B[1], B[2]]; q = cr(K_, 8); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; t = np.linspace(0, 1, 19); P = np.stack([np.interp(t, l/l[-1], q[:, i]) for i in range(3)], 1); cy = B[1]+.45; rad = .0205*(1-t**1.7*.80)*(1+.42*np.exp(-((t-.045)/.03)**2)); rad[0] = .022
    def horn(P, r, sides, sc=.8): v, f, x, n = geo.tube(P, r, sides); add(c, HORN, v, f, x, n, 'head', sc)
    horn(P, rad, 7); 
    def beam(q): return np.array([np.interp(q, t, P[:, i]) for i in range(3)]), np.interp(q, t, rad)
    cen = A(0, cy, 0)
    for q, d, ln, up in ((.085, (.35, .10, 1.0), .27, .55), (.20, (.75, .05, .75), .20, .45), (.42, (1.0, .15, .55), .25, .45), (.64, (.75, .75, .10), .22, .30), (.79, (.30, 1.0, -.10), .20, .12), (.90, (-.10, 1.0, .20), .125, .0)):
        p, r = beam(q); d = nz(A(*d)); m = np.linspace(0, 1, 5)[:, None]; e = p+d*ln*m+A(0, 1, 0)*up*ln*m**2.2; e[0] = p-d*r*.2; horn(e, r*np.array([.72, .74, .60, .44, .10])*(.92 if ln > .15 else .8), 5, .75)
    # ---- hair
    T = [tile(c, .13, .24, tuft('3c2f27', '66533f', 11)), tile(c, .13, .24, tuft('352a23', '75614a', 12, n=38, wid=.026)), tile(c, .13, .24, tuft('44362b', '6f5c47', 13, tip=(.40, 1.), clumps=6)), tile(c, .12, .18, tuft('5a4838', '836a50', 14, n=34)), tile(c, .12, .18, tuft('a08c70', 'd3c19f', 15, n=34)), tile(c, .11, .16, tuft('3b2f27', '58483a', 16, n=36, tip=(.4, 1.), clumps=7))]
    rg = lambda P: region(P)[1]; hair = growhair(c, coat)
    front = lambda P: np.clip(P[:, 2]-.42-(P[:, 1]-1.02)*.83+.06, 0, .12)/.12
    hair(lambda P, N: rg(P)['mane']*(.25+front(P))*(P[:, 1] < 1.52), 130, .165, .075, T[:3], lift=.26, droop=.55, fin=.60)
    hair(lambda P, N: rg(P)['neck']*(1-front(P))*(P[:, 1] < 1.56)*(.3+np.exp(-(P[:, 0]/.05)**2)), 74, .115, .065, T[:3], lift=.24, fin=.65, droop=.2)
    hair(lambda P, N: 1.*(np.exp(-(P[:, 0]/.035)**2)*S_(.80, .72, P[:, 1])*(np.abs(P[:, 2]+.0) < .42)), 36, .070, .075, [T[4], T[3]], lift=.30, fin=.5, droop=.35)
    hair(lambda P, N: 1.*(P[:, 2] < -.68)*(P[:, 1] > .93)*(P[:, 0] < .05), 30, .115, .060, [T[4]], lift=.18, fin=.8, droop=.35)
    hair(lambda P, N: S_(-.60, -.66, P[:, 2])*(P[:, 1] > .66)*(P[:, 1] < .95)*S_(.2, -.3, N[:, 2]), 26, .075, .055, [T[3], T[4]], lift=.30, fin=.85, droop=.2)
    hair(lambda P, N: 1.*(np.abs(HEAD.inv(P)[:, 2]-.0) < .055)*(HEAD.inv(P)[:, 1] > .035), 22, .060, .042, [T[5], T[2]], lift=.75, fin=.9, droop=.1)
    hair(lambda P, N: ((P[:, 2] < .36)*(P[:, 2] > .30)*(P[:, 1] > .72)*(P[:, 1] < .82)+(N[:, 2] < -.5)*(np.abs(P[:, 1]-.135) < .03)*.6)*1., 28, .050, .034, [T[3], T[5]], lift=.35, fin=.8, droop=.3)
# ------------------------------------------------------------------ clips
MUZ = hp(0, -.078, .40)
INFO = dict(view=dict(centre=[0, 1.22, .15], dist=6.6, head=[0, 1.72, 1.08], hdist=2.2, eye=[.05, 1.57, 1.03]), eye_bones=['eye_l', 'eye_r'], lid_bones=['lid_l', 'lid_r'], jaw_bone='jaw', head_bone='head', mouth_bone='jaw')
def clips(rig, L):
    q = Quad(rig, FL[4], HL[4], (.075, .075)); q.toe['fl'][1] = q.toe['fr'][1] = q.toe['hl'][1] = q.toe['hr'][1] = 0; ax = rig.lidax; TAU = 2*math.pi; hoff = MUZ-rig.p[rig.i['head']]; out = []; sn, cs = math.sin, math.cos; add_ = lambda *a, **k: out.append(Clip(*a, **k))
    def stand(p, dz=(0, 0, 0, 0), dx=(0, 0, 0, 0)):
        for i, l in enumerate(('fl', 'fr', 'hl', 'hr')): q.leg(p, l, q.toe[l]+[dx[i], 0, dz[i]])
        return p
    def idle(t):
        w = TAU*t/8; p = Pose(rig); p.move('hips', .014*sn(w), -.006+.004*sn(2*w), .004*sn(w)); p.rot('hips', x=.4*sn(2*w), y=.8*sn(w), z=.9*sn(w)); p.rot('spine2', y=-.6*sn(w), z=-.6*sn(w)); p.rot('neck1', x=1.2+1.5*sn(w+.6), y=3*sn(w+1)); p.rot('neck2', x=1.0*sn(w+.2), y=4*sn(w+.8)); p.rot('neck3', y=5*sn(w+.6)); p.rot('head', x=2.0*sn(2*w+.5), y=5*sn(w+.3), z=1.5*sn(w))
        breath(p, 2*w); ears(p, (6*sn(w+2), 0), (-5*sn(w+1), 0), t, ((1.9, 'l'), (5.3, 'r'), (5.6, 'l'))); f = 18*sn((t-3.2)*24)*math.exp(-((t-3.3)/.22)**2); p.rot('tail1', x=-6, y=f); p.rot('tail2', y=f*.8); gazeblink(p, t, (1.2, 4.1, 4.45, 6.9), ax); return stand(p)
    add_('idle', 8., idle)
    def graze(t):
        w = TAU*t/6; p = Pose(rig); p.move('hips', .008*sn(w), -.018, .02); p.rot('hips', x=3, y=.6*sn(w)); p.rot('spine2', x=3); p.rot('chest', x=9+.6*sn(w), y=.8*sn(w)); tug = max(0, sn(4*w))**6; yw = 7*sn(w)+2.5*sn(3*w); p.solve([('neck1', 'y', yw*.5, .4, -20, 20), ('neck1', 'x', 54, 1., 0, 95), ('neck2', 'x', 26, 1.6, -10, 60), ('neck3', 'x', 4, 2.4, -30, 40), ('head', 'x', -6, 1.4, -50, 50)], ('head', hoff), (.0, .030+.030*tug, .86+.05*sn(w+1)-.030*tug), mask=(0, 1, 1)); p.rot('neck2', y=yw*.3); p.rot('head', y=yw*.3, z=2.5*sn(3*w)+3*tug)
        ch = sn(TAU*t*1.5); p.rot('jaw', x=4.5+3.5*ch, y=2.5*cs(TAU*t*1.5)); breath(p, 2*w); ears(p, (8+6*sn(w), 8), (4*sn(w+2), 8), t, ((1.4, 'r'), (4.2, 'l'))); f = 26*sn((t-2.4)*26)*math.exp(-((t-2.6)/.28)**2); p.rot('tail1', y=f, x=-8*abs(f)/26); p.rot('tail2', y=f*.8); gazeblink(p, t, (.9, 3.6), ax); return stand(p, (.13, -.10, .03, -.05), (.022, -.022, 0, 0))
    add_('graze', 6., graze)
    def look(t):
        a = keys(t, (0, 0), (.32, 1), (3.7, 1), (4.5, 0)); yw = keys(t, (.35, 0), (.75, 34), (1.9, 34), (2.35, -26), (3.4, -26), (4.3, 0)); fr = .35*sn(t*9)*a*0; p = Pose(rig); p.move('hips', 0, .004*a, .010*a); p.rot('chest', x=-2.5*a); p.rot('neck1', x=-6*a, y=yw*.22); p.rot('neck2', x=-3*a, y=yw*.24); p.rot('neck3', x=3*a, y=yw*.24); p.rot('head', x=6*a, y=yw*.30, z=-yw*.05)
        breath(p, t*TAU/1.5, .014+.012*a); ears(p, (-34*a, -8*a), (-34*a+keys(t, (2.2, 0), (2.5, 40), (3.3, 40), (3.7, 0)), -8*a), t, ((1.2, 'r'), (2.9, 'l'))); p.rot('tail1', x=16*a); gazeblink(p, t, (.18, 2.1), ax); return stand(p)
    add_('look', 4.5, look, loop=False)
    def walk(t, T=1.14, v=1.16):
        u = t/T; w = TAU*u; p = Pose(rig); p.move('hips', .010*sn(w+.6), -.022+.010*cs(2*w-.6), 0); p.rot('hips', x=.8*sn(2*w), y=3.2*cs(w+.3), z=2.0*sn(w+.3)); p.rot('spine1', y=-1.6*cs(w+.3), z=-1.*sn(w+.3)); p.rot('spine2', y=-1.8*cs(w+.3), z=-1.*sn(w+.3)); p.rot('chest', x=.8*sn(2*w+1), y=-1.6*cs(w+1.8), z=1.4*sn(w+1.8)); p.rot('neck1', x=7+2.6*sn(2*w+2.2), y=1.2*cs(w+1.6)); p.rot('neck2', x=2+1.6*sn(2*w+1.7)); p.rot('neck3', x=-2-1.4*sn(2*w+1.4)); p.rot('head', x=-3-2.6*sn(2*w+1.6), y=-1.*cs(w)); breath(p, w, .012); ears(p, (4+3*sn(w), 4), (4-3*sn(w), 4), 9, ()); p.rot('tail1', x=-4+2*sn(2*w), y=5*sn(w)); p.rot('tail2', y=5*sn(w-.7))
        return q.gait(p, t, T, v, (.63, .63), dict(hl=0., fl=.24, hr=.5, fr=.74), (.13, .10), ((26, 58, -6), (28, 44, -4)), (58, 30), bias=(-.06, -.02), side=.022)
    add_('walk', 1.14, walk, speed=1.16, fps=40)
    def trot(t, T=.65, v=3.1):
        u = t/T; w = TAU*u; b = cs(2*(w-TAU*.205)); p = Pose(rig); p.move('hips', 0, -.030-.026*b, .010*sn(2*w)); p.rot('hips', x=1.4*sn(2*w+.4), y=2.2*cs(w), z=1.2*sn(w)); p.rot('spine1', y=-1.2*cs(w)); p.rot('spine2', x=.8*sn(2*w), y=-1.5*cs(w)); p.rot('chest', x=-1.5, y=-1.2*cs(w)); p.rot('neck1', x=-2-2.*b, y=.6*cs(w)); p.rot('neck2', x=-1-1.4*b); p.rot('neck3', x=1.5*b); p.rot('head', x=2+2.4*b); breath(p, 2*w, .014); ears(p, (12, 8), (12, 8), 9, ()); p.rot('tail1', x=10-4*b); p.rot('tail2', x=6-6*cs(2*w-2.4))
        return q.gait(p, t, T, v, (.42, .42), dict(fl=0., hr=.0, fr=.5, hl=.5), (.21, .17), ((34, 72, -8), (36, 58, -6)), (92, 56), bias=(-.07, .03), side=.040)
    add_('trot', .65, trot, speed=3.1, fps=60)
    def run(t, T=.46, v=10.0):
        u = t/T; w = TAU*u; fx = cs(w-.35); y = keys(u, (0, .030), (.20, -.045), (.40, .035), (.47, .03), (.68, -.055), (.92, .045), (1., .030)); p = Pose(rig); p.move('hips', 0, float(y)-.045-.030*fx, .05*fx); p.rot('hips', x=-3-10*fx); p.rot('spine1', x=1+7*fx); p.rot('spine2', x=1+6*fx); pt = -2+5.0*sn(w-2.9); p.world('chest', Rx(pt*D)); p.rot('neck1', x=12-5*sn(w-2.5)); p.rot('neck2', x=6-3*sn(w-2.9)); p.rot('neck3', x=-3); hp = -7-3.*sn(w-2.2); p.world('head', Rx(hp*D)); breath(p, w, .03); ears(p, (38, 16), (38, 16), 9, ()); p.rot('tail1', x=30+8*sn(w+1)); p.rot('tail2', x=12+12*sn(w))
        return q.gait(p, t, T, v, (.205, .21), dict(hl=.0, hr=.095, fr=.47, fl=.60), (.34, .30), ((42, 95, -10), (46, 82, -8)), (118, 78), bias=(-.12, .06), side=.060)
    add_('run', .46, run, speed=10.0, fps=60)
    def lying(k=1.):
        p = Pose(rig); p.move('hips', .10, -1.03+.185, -.05); p.set('hips', z=86, y=6); p.rot('spine1', y=3, x=2); p.rot('spine2', y=3, x=2); p.rot('chest', y=2, x=2); p.rot('neck1', x=12, z=-3, y=-9); p.rot('neck2', x=10, z=-4, y=-8); p.rot('neck3', x=8, z=-6, y=-6); p.rot('head', x=14, z=-15, y=0)
        for s, d in (('l', 1), ('r', -1)):
            up = s == 'l'; p.rot('fl_upper_'+s, x=16 if up else -6, z=-20 if up else 3); p.rot('fl_lower_'+s, x=-26 if up else -8); p.rot('fl_cannon_'+s, x=42 if up else 22); p.rot('fl_foot_'+s, x=26 if up else 16); p.rot('hl_thigh_'+s, x=6 if up else -8, z=-22 if up else 3); p.rot('hl_shank_'+s, x=16 if up else 4); p.rot('hl_cannon_'+s, x=-8 if up else 4); p.rot('hl_foot_'+s, x=28 if up else 18)
        p.rot('tail1', x=-10, y=-6)
        lids(p, ax, 80)
        return p
    LY = lying()
    def die(t):
        a = keys(t, (0, 0), (.45, 1)); f = keys(t, (.10, 0), (.62, 1)); h = keys(t, (.35, 0), (.95, 1)); p = Pose(rig); p.move('hips', .03*h, -.04*a-.36*h, -.04*f); p.rot('hips', x=9*f-5*h, z=9*h); p.rot('spine2', x=4*f); p.rot('chest', x=8*f-3*h, z=4*h); p.rot('neck1', x=-14*a+30*h, z=6*h); p.rot('neck2', x=-8*a+16*h); p.rot('head', x=14*a-6*h); ears(p, (20*a, 10*a), (24*a, 10*a), t)
        for i, l in enumerate(('fl', 'fr', 'hl', 'hr')):
            k = f if l[0] == 'f' else h; to = q.toe[l]+[.03*k*(1 if l[1] == 'l' else -1), 0, (-.20 if l[0] == 'f' else .10)*k]; q.leg(p, l, to, (62 if l[0] == 'f' else 20)*k*(1 if l[1] == 'l' else .85), k, carp=95*k, hock=38*k)
        k = keys(t, (.62, 0), (1.42, 1)); k = k*k*(1.6-.6*k); r = blend(p, LY, float(np.clip(k, 0, 1))); b = math.exp(-(t-1.42)*7)*sn((t-1.42)*17)*(t > 1.42); r.rot('hips', z=-3.5*b); r.rot('neck1', z=-7*b, x=-10*(1-ss(1.30, 1.95, t))*k); r.rot('head', x=4*b, z=5*(1-ss(1.5, 2.1, t))*k); br = keys(t, (1.7, 0), (2.2, 1), (2.9, 0)); r.S[rig.i['ribs']] = [1+.022*br]*3; return rig.ground(r, S_(.4, 1.0, t)*1.)
    add_('die', 3.2, die, loop=False)
    return out, q
if __name__ == '__main__':
    import sys, time; from lib.clayview import quick; TMP = '/tmp/claude-0/s/517447042431/scratchpad/creatures'
    t = time.time(); S = sculpt(); v, f = mesh(S.coarse(), *BOX, H if len(sys.argv) < 2 else float(sys.argv[1])); print(len(v), len(f), time.time()-t)
    def ball(c, r, n=14):
        a = np.linspace(0, np.pi, n); b = np.linspace(0, 2*np.pi, 2*n); g = np.stack([np.cos(a)[:, None]*np.ones(2*n), np.sin(a)[:, None]*np.cos(b), np.sin(a)[:, None]*np.sin(b)], -1).reshape(-1, 3)*r+c; q = np.array([(i*2*n+j, i*2*n+j+1, i*2*n+j+2*n, i*2*n+j+1, i*2*n+j+1+2*n, i*2*n+j+2*n) for i in range(n-1) for j in range(2*n-1)]).reshape(-1, 3); return g, q
    ex = [(*ball(EYP, EYER), (.12, .08, .06))]; hc = HEAD.p((0, 0, .15))
    quick(v, f, TMP+'/clay_hart.png', [(math.pi/2, 0, (0, .85, .2), 2.5), (.75, .12, (0, .85, .1), 2.4), (math.pi/2, 0, hc, .62), (.7, .12, hc, .62), (0, 0, (0, .9, 0), 2.2), (math.pi, .1, (0, .8, 0), 2.2)], extra=ex)
    print(time.time()-t)
