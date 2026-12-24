"""The fell wolf: narrow, long in the leg, all shoulder. A stiff ridge of mane stands from the skull to the middle of the back.
The mouth is sculpted 16 degrees open (every clip closes it) so the jaws are really two jaws."""
from lib.sdf import *
from lib import geo, bake
from lib.geo import nz, segd
from lib.bake import S_, rgb, fb, mix
from lib.pipeline import *
from lib.anim import *
from lib.parts import *
A = lambda *x: np.array(x, float)
NAME = 'wolf'
HEAD = Frame((0, .905, .665), .22); GAPE = math.radians(16); HINGE = (0, -.030, .035); JAWF = Frame(HEAD.p(HINGE), R=HEAD.R@eul(GAPE))
FL = [A(.082, .705, .405), A(.090, .545, .290), A(.082, .178, .332), A(.083, .048, .350), A(.084, 0, .430)]
HL = [A(.072, .705, -.375), A(.100, .520, -.225), A(.082, .272, -.478), A(.080, .046, -.418), A(.082, 0, -.338)]
def sculpt():
    S = Sculpt(); S.ground = 0.
    T = [(-.575, .70, .025, .03, .02), (-.545, .70, .060, .070, .050), (-.46, .695, .098, .110, .082, 2., 2.2), (-.34, .69, .112, .105, .092, 1.9, 2.1), (-.18, .685, .110, .098, .088, 1.8, 2.), (-.04, .68, .118, .118, .096, 1.75, 2.), (.10, .68, .145, .160, .110, 1.65, 1.95), (.22, .69, .178, .182, .112, 1.5, 1.85), (.32, .705, .192, .176, .102, 1.45, 1.8), (.42, .72, .160, .155, .088, 1.6, 1.8), (.50, .725, .100, .110, .068), (.55, .725, .045, .05, .035), (.585, .725, .008, .010, .008)]
    S.loft([(0, y, z, u, d, w, *n) for z, y, u, d, w, *n in T], .05, name='torso')
    S.loft([(0, .745, .28, .135, .150, .100), (0, .800, .42, .120, .140, .098, 1.8, 2.0), (0, .855, .53, .102, .122, .088, 1.9, 2.), (0, .890, .62, .078, .094, .072), (0, .905, .685, .045, .05, .045)], .09, name='neck')
    S.ell((.066, .800, .300), (.034, .135, .080), .07, (.30, 0, .16)); S.ell((.090, .660, .325), (.034, .090, .105), .06, (.2, 0, 0)); S.ell((.074, .690, .420), (.036, .070, .050), .06, (.25, 0, 0)); S.ell((.062, .745, -.35), (.044, .075, .125), .08, (-.15, 0, .35)); S.ell((.082, .640, -.455), (.036, .095, .062), .06, (.15, 0, 0))
    S.limb([(.80, .400, .265, .062, .030), (.72, .458, .215, .078, .046), (.64, .448, .200, .088, .048), (.565, .402, .212, .091, .044), (.50, .370, .244, .089, .0365), (.42, .356, .271, .086, .0290), (.33, .3520, .2880, .083, .0245), (.24, .3540, .2965, .082, .0225), (.185, .3610, .2975, .082, .0250), (.150, .3620, .3010, .082, .0230), (.100, .3660, .3040, .0825, .0230), (.066, .3840, .3010, .083, .0285), (.036, .4120, .3020, .084, .0350), (.012, .4220, .3050, .084, .0370), (-.02, .425, .306, .084, .037)], .03, name='fore')
    S.limb([(.76, -.31, -.46, .062, .034), (.70, -.258, -.505, .078, .052), (.62, -.212, -.505, .091, .054), (.54, -.198, -.468, .098, .049), (.47, -.196, -.428, .097, .040), (.41, -.258, -.434, .093, .0325), (.35, -.342, -.4645, .088, .0250), (.30, -.409, -.4985, .084, .0205), (.270, -.4400, -.5080, .082, .0215), (.235, -.4480, -.5005, .081, .0210), (.160, -.4370, -.4810, .080, .0185), (.100, -.4210, -.4700, .080, .0195), (.064, -.3960, -.4670, .080, .0260), (.036, -.3580, -.4620, .081, .0330), (.012, -.3460, -.4600, .082, .0350), (-.02, -.343, -.459, .082, .035)], .03, name='hind')
    S.ell((.092, .505, .245), (.016, .026, .016), .030); S.ell((.082, .295, -.503), (.0125, .028, .012), .02, (-.2, 0, 0))
    for x0, z0 in ((.084, .398), (.082, -.368)):      # four toes
        for dx, dz, r in ((-.0128, .012, 1.), (.0128, .012, 1.), (-.0305, -.014, .9), (.0305, -.014, .9)): S.ell((x0+dx, .0195, z0+dz), (.0135*r, .0195*r, .0300*r), .007, (.12, dx*4, 0))
    S.ell((.066, .118, .296), (.007, .013, .008), .008)
    S.loft([(0, .770, -.500, .030, .030, .030), (0, .735, -.590, .036, .036, .034), (0, .640, -.655, .046, .046, .042), (0, .520, -.685, .054, .054, .048), (0, .410, -.690, .046, .046, .042), (0, .325, -.680, .022, .022, .022), (0, .29, -.672, .006, .006, .006)], .05, name='tail')
    S.lump((0, .52, -.68), (.12, .26, .12), .012, (30, 30, 30), (1, 4, 1), 9); S.lump((0, .72, .45), (.2, .24, .22), .010, (30, 30, 30), (1, 3, 1), 3); S.lump((0, .86, .50), (.17, .16, .22), .008, (34, 34, 34), (1, 2, 2), 5)
    S.F = HEAD
    H = [(-.075, -.010, .022, .025, .022), (-.045, -.006, .048, .052, .046), (.0, -.004, .064, .066, .062), (.040, -.006, .062, .062, .063, 2.1, 2.), (.075, -.011, .053, .046, .057, 2.2, 2.2), (.105, -.016, .042, .040, .047, 2.2, 2.4), (.140, -.019, .0355, .0370, .0385, 2.2, 2.6), (.176, -.0205, .0330, .0350, .0355, 2.2, 2.7), (.207, -.0225, .0290, .0320, .0310, 2.2, 2.7), (.231, -.0235, .0240, .0285, .0255, 2.2, 2.4), (.247, -.0225, .0150, .0190, .0165), (.254, -.022, .005, .006, .006)]
    S.loft([(0, y, z, u, d, w, *n) for z, y, u, d, w, *n in H], .035, name='head')
    S.ell((.047, -.020, .020), (.022, .040, .046), .03, (0, .15, 0)); S.ell((.036, .026, .070), (.015, .0085, .030), .014, (.30, -.25, -.35)); S.ell((.045, -.018, .078), (.010, .009, .034), .014, (.05, -.45, 0)); S.ell((0, .047, .010), (.010, .012, .045), .03)
    S.ell((.0465, .0085, .0905), (.0140, .0123, .0150), .006, (0, .75, 0), op=1)
    S.ell((.0140, -.0135, .2415), (.0055, .0048, .0085), .004, (.3, -.5, .3), op=1); S.ell((.0235, -.0140, .234), (.0020, .0024, .010), .003, (.2, -.2, 0), op=1)
    # lower jaw in its own, opened frame: origin at the hinge
    S.F = JAWF
    J = [(-.020, -.008, .018, .022, .030), (.015, -.014, .016, .028, .038), (.050, -.013, .012, .027, .034, 2.6, 2.), (.090, -.011, .0105, .0235, .0285, 2.8, 2.), (.125, -.010, .0100, .0210, .0260, 2.8, 2.), (.160, -.009, .0100, .0195, .0235, 2.8, 2.), (.184, -.009, .0085, .0150, .0175), (.197, -.009, .003, .005, .006)]
    S.loft([(0, y, z, u, d, w, *n) for z, y, u, d, w, *n in J], .012, name='jaw'); S.fn = True; S.ell((0, .004, .105), (.0075, .006, .075), .006, op=1); S.fn = False; S.F = W0
    return S
EYP = HEAD.p((.0385, .0075, .0835)); EYER = .0142; EAX = HEAD.v((.60, .14, .78)); EUP = (-.20, 1, .15)
BOX = ((0, -.02, -.80), (.20, 1.08, .97)); H = .0040; SIZE = 1024; BODY = 1930; TRIS = (7000, 2150, 480); CARDLOD = (.36, .06); LODTILE = .17; SEED = 7; AOSCALE = .75; HEAT = .6
HC = HEAD.p((0, -.01, .12)); WARP = [(HC, (.14, .14, .18), 1.7), ((.083, .03, .38), (.07, .09, .08), .9), ((.081, .03, -.40), (.07, .09, .08), .9)]
INFO = dict(view=dict(centre=[0, .56, .05], dist=4.3, head=[0, .90, .78], hdist=1.35, eye=[.03, .90, .75], grid=.5), eye_bones=['eye_l', 'eye_r'], lid_bones=['lid_l', 'lid_r'], jaw_bone='jaw', head_bone='head', mouth_bone='jaw', jaw_closed_degrees=-16)
def scale(v, n): L = HEAD.inv(v); return 1+1.35*S_(-.05, .05, L[:, 2])*(np.abs(L[:, 1]) < .3)+.30*S_(.12, .06, v[:, 1])
def skeleton(c):
    E = tuple(EYP); hp = lambda *a: tuple(HEAD.p(a)); J = [('root', None, (0, 0, 0)), ('hips', 'root', (0, .745, -.36)), ('spine1', 'hips', (0, .750, -.17)), ('spine2', 'spine1', (0, .750, .02)), ('ribs', 'spine2', (0, .68, .10)), ('chest', 'spine2', (0, .765, .20)), ('neck1', 'chest', (0, .775, .36)), ('neck2', 'neck1', (0, .835, .475)), ('neck3', 'neck2', (0, .872, .56)), ('head', 'neck3', (0, .900, .640)), ('jaw', 'head', hp(*HINGE)), ('ear_l', 'head', hp(.040, .042, -.014)), ('eye_l', 'head', E), ('lid_l', 'head', E), ('tail1', 'hips', (0, .770, -.52)), ('tail2', 'tail1', (0, .690, -.63)), ('tail3', 'tail2', (0, .540, -.683)),
        ('fl_scap_l', 'chest', (.045, .860, .265)), ('fl_upper_l', 'fl_scap_l', FL[0]), ('fl_lower_l', 'fl_upper_l', FL[1]), ('fl_cannon_l', 'fl_lower_l', FL[2]), ('fl_foot_l', 'fl_cannon_l', FL[3]), ('hl_thigh_l', 'hips', HL[0]), ('hl_shank_l', 'hl_thigh_l', HL[1]), ('hl_cannon_l', 'hl_shank_l', HL[2]), ('hl_foot_l', 'hl_cannon_l', HL[3])]
    P = {j[0]: j[2] for j in J}; g = [('hips', (0, .75, -.50), (0, .75, -.17), 1.), ('hips', (0, .63, -.44), (0, .625, -.28), 1.), ('spine1', (0, .75, -.17), (0, .75, .02), 1.), ('spine1', (0, .62, -.26), (0, .60, -.06), 1.), ('spine2', (0, .75, .02), (0, .765, .20), 1.), ('spine2', (0, .59, -.06), (0, .56, .16), 1.), ('spine2', (.055, .67, -.04), (.06, .67, .15), 1.), ('chest', (0, .765, .20), (0, .77, .38), 1.), ('chest', (0, .58, .22), (0, .62, .42), 1.), ('neck1', P['neck1'], P['neck2'], 1.), ('neck2', P['neck2'], P['neck3'], 1.), ('neck3', P['neck3'], P['head'], 1.), ('head', P['head'], hp(0, -.015, .24), 1.), ('tail1', P['tail1'], P['tail2'], .9), ('tail2', P['tail2'], P['tail3'], .9), ('tail3', P['tail3'], (0, .32, -.68), .9),
        ('fl_scap_l', (.045, .85, .265), FL[0], .9), ('fl_upper_l', FL[0], FL[1], 1.), ('fl_lower_l', FL[1], FL[2], 1.), ('fl_cannon_l', FL[2], FL[3], 1.), ('fl_foot_l', FL[3], (.084, .015, .41), 1.), ('hl_thigh_l', HL[0], HL[1], 1.05), ('hl_shank_l', HL[1], HL[2], 1.), ('hl_cannon_l', HL[2], HL[3], 1.), ('hl_foot_l', HL[3], (.082, .015, -.36), 1.)]
    return J, g
def injaw(P):
    """1 on the lower jaw: below the bisector of the open mouth, ahead of the hinge"""
    q = JAWF.inv(P); a = np.arctan2(q[:, 1], np.maximum(q[:, 2], 1e-4)); return S_(.03, -.03, a-GAPE*.5+0)*S_(-.012, .045, q[:, 2])*(q[:, 1] > -.06), q
def weights(c, v, n, W):
    J = c.JN; hd = W[:, J['head']]+W[:, J['neck3']]*S_(0, .04, HEAD.inv(v)[:, 2]); j, q = injaw(v); f = S_(.05, .09, HEAD.inv(v)[:, 2]); j = np.where(f > .5, (j > .5)*1., j); w = j*hd; W[:, J['jaw']] += w; W[:, J['head']] -= np.minimum(w, W[:, J['head']]); W = np.clip(W, 0, None)
    k = .6*np.exp(-((v[:, 2]-.08)/.18)**2)*S_(.84, .72, v[:, 1])
    for b in ('spine1', 'spine2', 'chest'): m = W[:, J[b]]*k; W[:, J['ribs']] += m; W[:, J[b]] -= m
    return W/W.sum(1, keepdims=True)
def region(P):
    L = HEAD.inv(P); y, z = P[:, 1], P[:, 2]; dn, q = segd(P, (0, .76, .30), (0, .90, .66)); t = np.clip((q[:, 2]-.30)/.36, 0, 1); head = S_(-.045, .015, L[:, 2])*(y > .7); tail = S_(-.555, -.60, z)*(P[:, 0] < .07)*(y > .27)*(1-S_(.60, .56, y)*S_(.055, .075, P[:, 0])); neck = S_(.0, .25, t)*(1-head); ridge = np.exp(-(P[:, 0]/.045)**2)*S_(.78, .84, y)*S_(-.12, .06, z)*(1-head); leg = S_(.56, .42, y)*(1-tail)*(np.abs(z) > .15); chest = S_(.36, .46, z)*S_(.80, .72, y)*S_(.42, .52, y); belly = S_(.63, .57, y)*(np.abs(z+.02) < .30)*(1-leg)
    return L, dict(head=head, neck=neck, ridge=ridge, leg=leg, tail=tail, chest=chest, belly=belly, t=t)
def coat(P, N):
    L, r = region(P); o = np.ones(len(P)); y, z = P[:, 1], P[:, 2]; f = np.stack([0*o, -.22-.5*S_(.76, .60, y), -o], 1); f = mix(f, np.array([0, -1., -.45]), S_(-.24, -.42, z)*S_(.80, .62, y)); f = mix(f, np.array([0, -1., -.40]), np.exp(-((z-.33)/.11)**2)*S_(.82, .66, y)); f = mix(f, np.array([0, -.45, -1.]), r['neck']); f = mix(f, np.array([0, -.9, -.45]), r['neck']*S_(.86, .76, y)); f = mix(f, np.array([0, -1., -.10]), r['chest']); f = mix(f, np.array([0, .25, -1.]), r['ridge']); f = mix(f, np.array([0, -1., -.08]), r['leg']); f = mix(f, np.stack([0*o, -o, -.55*S_(.42, .74, y)], 1), r['tail'])
    hz = HEAD.v(np.array([0, 0, -1.])); hy = HEAD.v(np.array([0, 1., 0])); f = mix(f, hz-.55*hy*S_(0, -.04, L[:, 1])[:, None]*S_(.10, .02, L[:, 2])[:, None]+np.array([.35, 0, 0])*S_(.06, .0, L[:, 2])[:, None], r['head']); f = f-N*(f*N).sum(1, keepdims=True); f = np.where(np.linalg.norm(f, axis=1, keepdims=True) < .08, f+[0, -.3, -.1], f); h, l = r['head'], r['leg']; mz = h*S_(.085, .14, L[:, 2]); pw = l*S_(.10, .05, y)
    return dict(flow=nz(f), len=lerp(o, .046, (r['neck'], .060), (r['ridge'], .070), (r['chest'], .066), (r['tail'], .070), (l, .022), (h, .021), (mz, .0085), (pw, .012)), wid=lerp(o, .0078, (r['neck'], .0092), (r['tail'], .0095), (l, .0046), (h, .0042), (mz, .0024), (pw, .0036)), depth=lerp(o, .0034, (r['neck'], .0046), (r['ridge'], .0052), (r['chest'], .0050), (r['tail'], .0055), (l, .0013), (h, .0013), (mz, .0004), (pw, .0009)), mess=lerp(o, .16, (r['ridge'], .24), (r['tail'], .22), (l, .08), (h, .09)), wave=.10+.10*r['neck'], contrast=lerp(o, 1.1, (l, .8), (h, .75), (mz, .6)))
C = {k: rgb(v) for k, v in dict(back='3f3e3f', flank='77716a', buff='8f8271', pale='bdb5a5', ruff='9b9488', leg='8d7f6c', legf='4b453f', ridge='242426', crown='4e4b49', dark='151312', mask='32302f').items()}
def coatcol(P, N, R):
    L, r = region(P); x, y, z = P.T; m1 = fb(P, 7., 3, 3)-.5; m2 = fb(P, 24., 7, 3)-.5; c = mix(C['flank'], C['back'], S_(.70, .82, y+m1*.12)); c = mix(c, C['buff'], .55*np.exp(-((y-.66+m1*.05)/.05)**2)); c = mix(c, C['pale'], S_(.63, .55, y+m1*.05)*S_(-.25, -.12, z)*S_(.36, .28, z)*(1-r['leg']*.6)); c = mix(c, C['ruff'], r['neck']*S_(.90, .78, y+m2*.05)*.8); c = mix(c, C['pale'], r['chest']*.75); sad = np.exp(-((z-.10+m1*.15)/.13)**2)*S_(.60, .74, y); c = mix(c, C['ridge'], sad*.45); c = mix(c, C['ridge'], r['ridge']*.9)
    lg = mix(C['leg'], C['pale'], S_(.02, .05, .085-x+m2*.02)*.6); lg = mix(lg, C['legf'], np.exp(-((x-.10)/.018)**2)*S_(.3, .7, N[:, 2]*.5+.5)*.6*(z > 0)); c = mix(c, lg, r['leg']); c = mix(c, mix(C['flank'], C['ridge'], S_(.50, .34, y+m2*.05)+.35*S_(0, -.6, N[:, 2])), r['tail']); c = c*(1-.20*S_(.70, .95, R))[:, None]+.0
    lx, ly, lz = L.T; h = mix(C['pale'], C['crown'], S_(-.004, .026, ly+m2*.02)); h = mix(h, C['mask'], np.exp(-(lx/.016)**2)*S_(.0, .02, ly)*S_(.16, .02, lz)*.55); h = mix(h, C['buff'], S_(.10, .15, lz)*S_(-.02, .0, ly)*.7); e = np.linalg.norm((L-[.0385, .0075, .0835])*[.9, 1.15, .8], axis=1); h = mix(h, C['pale'], np.exp(-((np.linalg.norm(L-[.030, .030, .078], axis=1))/.012)**2)*.8); h = mix(h, C['dark'], S_(.0195, .0145, e)*.9); tr = segd(L, (.030, .003, .098), (.022, -.018, .150))[0]; h = mix(h, C['mask'], np.exp(-(tr/.0052)**2)*.8); h = mix(h, C['dark'], S_(-.040, -.046, ly)*S_(.09, .12, lz)*.0); c = mix(c, h, r['head'])
    return c*(1+.30*m1+.22*m2)[:, None]*(.86+.28*R)[:, None]
def bare(c, P, N, X, K, T, col, ro, h, NH):
    L = HEAD.inv(P); lx, ly, lz = L.T; b = K == FUR; q = fb(P, 190., 41, 3); y = P[:, 1]; j, jq = injaw(P); up = HEAD.v(np.array([0, 1., 0])); ny = N@up; dn = JAWF.v(np.array([0, 1., 0]))
    nm = b*S_(.2315, .2365, lz+.25*(ly+.02))*S_(-.039, -.034, ly)*(j < .5); cob = S_(.35, .62, fb(P, 620., 43, 2)); col[:] = mix(col, rgb('171413')*(.7+.7*cob)[:, None], nm); ro[:] = ro*(1-nm)+(.40+.14*(1-cob))*nm; h[:] = h*(1-nm)+cob*.0004*nm
    # inside of the mouth: palate looks down, tongue bed looks up
    pal = b*(j < .5)*S_(-.35, -.75, ny)*S_(.055, .075, lz)*S_(.036, .031, np.abs(lx)+.10*(lz-.1)*0)*(ly < -.032); bed = b*(j > .5)*S_(.35, .70, N@dn)*S_(.030, .050, jq[:, 2]); gum = np.clip(pal+bed, 0, 1); rg = np.sin(lz*640)*.5+.5; col[:] = mix(col, rgb('5a2a2a')*(.55+.35*rg*pal+.5*q)[:, None]*S_(.045, .12, lz)[:, None], gum); ro[:] = ro*(1-gum)+.38*gum; h[:] = h*(1-gum)+(rg*.0006*pal+q*.0006)*gum
    lip = b*np.clip(np.exp(-((ly+.0535)/.0050)**2)*(j < .5)*S_(.05, .08, lz)*(1-pal)+np.exp(-((jq[:, 1]+.002)/.0045)**2)*(j > .5)*S_(.03, .05, jq[:, 2])*(1-bed), 0, 1); col[:] = mix(col, C['dark'], lip*.85); ro[:] = ro*(1-lip)+.5*lip
    pad = b*S_(.010, .004, y); col[:] = mix(col, C['dark'], pad*.8)
    k = K == EAR
    if k.any(): t, u, sd = X[k].T[:3]; st = fb(np.stack([u*9, t*2.6, sd*9], 1), 1., 47, 2); e = np.abs(u); o = mix(C['crown'], C['dark'], S_(.55, .95, np.maximum(e, t))*.8); i = mix(rgb('5d534b'), C['pale'], S_(.35, .85, e+st*.4-.1)*.9); i = mix(i, rgb('2c2422'), S_(.45, .0, t)*S_(.6, .1, e)); col[k] = mix(o, i, (sd > .5)*1.)*(.62+.75*st)[:, None]; ro[k] = .84; h[k] = st*.0018
    k = K == LID
    if k.any(): rim = S_(.45, .15, X[k][:, 0]); st = fb(np.stack([X[k][:, 1]*30, X[k][:, 0]*4, 0*rim], 1), 1., 49, 2); col[k] = mix(C['crown']*(.6+.7*st)[:, None], rgb('0f0c0b'), rim); ro[k] = .8*(1-rim)+.42*rim
    k = K == TOOTH
    if k.any(): u = X[k][:, 1]; col[k] = mix(rgb('8a744e'), rgb('d9cdb0'), S_(0, .4, u))*(.85+.3*q[k])[:, None]; ro[k] = .34
    k = (K == HORN)
    if k.any(): col[k] = rgb('1d1916')*(.8+.6*q[k])[:, None]; ro[k] = .45
    k = K == MOUTH
    if k.any(): u = X[k][:, 1]; col[k] = rgb('8a4442')*(.5+.5*S_(0, .5, u)+.35*q[k])[:, None]; ro[k] = .34; h[k] = q[k]*.0012
    return None
def parts(c):
    c.eyetile = tile(c, .085, .085, eye_tile('6b5426', 'b99a4e', (.34, .34), .78, '1c1613')); v, f, x, n = geo.eyeball(EYP, EYER, EAX, EUP, seg=9); add(c, EYE, v, f, x, n, 'eye_l')
    v, f, x, n, rx = geo.lid(EYP, EYER*1.06, EAX, math.radians(17), math.radians(130), EUP, nu=7); add(c, LID, v, f, x, n, 'lid_l', 1.9, lod=1); v, f, x, n, _ = geo.lid(EYP, EYER*1.05, EAX, math.radians(-23), math.radians(-120), EUP, nu=7, nv=2); add(c, LID, v, f, x, n, 'head', 1.9, lod=1); c.info = dict(lid_axis=rx.tolist())
    v, f, x, n = geo.ear(HEAD.p((.038, .030, -.014)), HEAD.p((.068, .128, -.030)), HEAD.v((.45, 0, .95)), .040, cup=.48, nt=5, nu=5, th=.004, curl=.04, root=.62); W = one(c, len(v), 'ear_l'); k = S_(.16, 0, x[:, 0]); W *= (1-k)[:, None]; W[:, c.JN['head']] += k; add(c, EAR, v, f, x, n, W, 1.5)
    def spike(F, a, b, r, bone, bend=(0, 0, 0), n=2, sides=4, kind=TOOTH, sc=1.4): a, b = A(*a), A(*b); t = np.linspace(0, 1, n+1)[:, None]; P = F.p(a+(b-a)*t+np.array(bend)*4*t*(1-t)); v, f, x, nn = geo.tube(P[:-1] if n > 1 else P[:1].repeat(2, 0)+[[0, 0, 0], [0, 1e-5, 0]], r*(1-t[:-1, 0]**1.4*.55), sides, tip=True); v[-1] = P[-1]; add(c, kind, v, f, x, nn, bone, sc, lod=0 if kind == TOOTH else 1)
    # teeth
    yU, yL = -.0505, .001
    spike(HEAD, (.0165, yU+.004, .213), (.0175, yU-.0190, .216), .0046, 'head', (0, 0, .002), 3, 5); spike(JAWF, (.0125, yL-.004, .180), (.0145, yL+.0180, .187), .0042, 'jaw', (0, 0, .002), 3, 5)
    for i, z in enumerate(np.linspace(.105, .197, 6)): xx = np.interp(z, [.10, .20], [.0265, .0180]); l = (.0075, .0125, .0095, .0060, .0060, .0050)[i]; spike(HEAD, (xx, yU+.003, z), (xx-.001, yU-l, z), .0052 if i in (1, 2) else .0036, 'head')
    for i, z in enumerate(np.linspace(.065, .147, 6)): xx = np.interp(z, [.07, .15], [.0275, .0175]); l = (.0080, .0115, .0085, .0060, .0050, .0045)[i]; spike(JAWF, (xx, yL-.003, z), (xx+.001, yL+l, z), .0050 if i in (1, 2) else .0034, 'jaw')
    for xx in (.0035, .0095): spike(HEAD, (xx, yU+.004, .232), (xx, yU-.0065, .234), .0030, 'head'); spike(JAWF, (xx*.85, yL-.003, .190), (xx*.85, yL+.0060, .193), .0026, 'jaw')
    P = JAWF.p(np.stack([0*np.linspace(0, 1, 7), [.000, .004, .007, .008, .008, .006, .003], np.linspace(.020, .172, 7)], 1)); v, f, x, n = geo.tube(P, np.array([.012, .0135, .0135, .0130, .0125, .0115, .0070]), 6, .42, up=(1, 0, 0)); add(c, MOUTH, v, f, x, n, 'jaw', 1.1, mirror=False, lod=0)
    for x0, z0, b in ((.084, .398, 'fl_foot_l'), (.082, -.368, 'hl_foot_l')):
        for dx, dz in ((-.0128, .038), (.0128, .038), (-.0305, .008), (.0305, .008)): spike(W0, (x0+dx, .019, z0+dz-.004), (x0+dx*1.05, .002, z0+dz+.017), .0042, b, (0, .006, 0), 2, 4, HORN, 1.)
    T = [tile(c, .10, .18, tuft('2b2b2d', '565350', 11, n=34, wid=.028)), tile(c, .10, .18, tuft('6a655f', '9c958a', 12, n=36, wid=.026, dark=.74)), tile(c, .10, .18, tuft('8d867a', 'bdb5a5', 13, clumps=6, dark=.72)), tile(c, .10, .18, tuft('4a4744', '7f7970', 14, n=34)), tile(c, .09, .13, tuft('6c665f', 'a59d90', 15, n=32, tip=(.4, 1.)))]
    rg = lambda P: region(P)[1]; hair = growhair(c, coat); HI = HEAD.inv
    hair(lambda P, N: rg(P)['ridge']*(P[:, 2] < .60), 96, .115, .055, [T[0], T[0], T[3]], lift=.62, fin=.75, droop=.10)
    hair(lambda P, N: rg(P)['chest']*(1-rg(P)['head'])*(P[:, 2] < .62)*S_(.0, .5, N[:, 2]+.2), 44, .095, .058, [T[2], T[1]], lift=.28, fin=.65, droop=.45)
    hair(lambda P, N: rg(P)['neck']*(1-rg(P)['ridge'])*(P[:, 1] < .77), 34, .095, .055, [T[1], T[2]], lift=.28, fin=.6, droop=.40); hair(lambda P, N: rg(P)['neck']*(1-rg(P)['ridge'])*(P[:, 1] >= .77)*(P[:, 1] < .87), 28, .090, .055, [T[1]], lift=.24, fin=.55, droop=.35)
    hair(lambda P, N: rg(P)['tail']*(P[:, 1] < .74), 62, .125, .055, [T[3], T[0], T[1]], lift=.26, fin=.8, droop=.25)
    hair(lambda P, N: S_(.60, .56, P[:, 1])*(np.abs(P[:, 2]) < .26)*np.exp(-(P[:, 0]/.04)**2), 24, .065, .055, [T[2], T[1]], lift=.30, fin=.6, droop=.3)
    hair(lambda P, N: (HI(P)[:, 2] < .045)*(HI(P)[:, 2] > -.03)*(HI(P)[:, 1] < .015)*(P[:, 0] > .035)*1., 34, .050, .048, [T[1], T[2]], lift=.14, fin=.35, droop=.45)
    hair(lambda P, N: ((P[:, 2] < -.44)*(P[:, 1] > .42)*(P[:, 1] < .64)+(P[:, 2] < .23)*(P[:, 2] > .15)*(P[:, 1] > .44)*(P[:, 1] < .58))*1.*(P[:, 0] > .06), 30, .060, .042, [T[1], T[4]], lift=.32, fin=.8, droop=.3)
MUZ = HEAD.p((0, -.03, .25)); FL0, HL0 = FL, HL
def clips(rig, L):
    q = Quad(rig, FL[4], HL[4], (.125, .125)); ax = rig.lidax; TAU = 2*math.pi; hoff = MUZ-rig.p[rig.i['head']]; out = []; sn, cs = math.sin, math.cos; add_ = lambda *a, **k: out.append(Clip(*a, **k)); SHUT = -16.2
    def jaw(p, o=0.): p.rot('jaw', x=SHUT+o); return p
    def tail(p, a, b=0, c=0, y=0, y2=0): p.rot('tail1', x=a, y=y); p.rot('tail2', x=b, y=y2); p.rot('tail3', x=c, y=y2*1.2); return p
    def stand(p, dz=(0, 0, 0, 0), dx=(0, 0, 0, 0)):
        for i, l in enumerate(('fl', 'fr', 'hl', 'hr')): q.leg(p, l, q.toe[l]+[dx[i], 0, dz[i]])
        return p
    ST = (.05, -.03, -.04, .06)
    def idle(t):
        w = TAU*t/7; p = Pose(rig); p.move('hips', .010*sn(w), -.012+.003*sn(2*w), .006*sn(w)); p.rot('hips', y=1.*sn(w), z=1.*sn(w)); p.rot('spine2', y=-.8*sn(w), z=-.8*sn(w)); p.rot('neck1', x=2+2*sn(w+.6), y=5*sn(w+1)); p.rot('neck2', x=2, y=6*sn(w+.7)); p.rot('neck3', y=6*sn(w+.4)); p.rot('head', x=2+2*sn(2*w), y=7*sn(w+.2), z=2*sn(w)); jaw(p, 3.2+2.6*sn(TAU*t*2/1)*S_(-.3, .4, sn(w+2.2))); breath(p, 3*w, .035); ears(p, (6*sn(w+2), 0), (-6*sn(w+.6), 0), t, ((1.6, 'l'), (4.9, 'r'))); tail(p, 0, 2*sn(w), 3*sn(w), 5*sn(2*w), 6*sn(2*w-.8)); gazeblink(p, t, (.9, 3.7, 5.6), ax, 58); return stand(p, ST)
    add_('idle', 7., idle)
    def stalk(t, T=1.5, v=.62):
        u = t/T; w = TAU*u; p = Pose(rig); p.move('hips', .008*sn(w), -.115+.008*cs(2*w), 0); p.rot('hips', x=2+1*sn(2*w), y=4*cs(w+.3), z=2.4*sn(w+.3)); p.rot('spine1', y=-2*cs(w+.3), z=-1.2*sn(w+.3)); p.rot('spine2', x=1, y=-2.4*cs(w+.3), z=-1.2*sn(w+.3)); p.rot('chest', x=3, y=-2*cs(w+1.8), z=2.2*sn(w+1.8)); p.rot('neck1', x=22+1.5*sn(2*w+2)); p.rot('neck2', x=6); p.rot('neck3', x=-8); p.world('head', Rx((9+1.2*sn(2*w+1))*D)@Ry(1.5*sn(w)*D)); jaw(p, 2.); breath(p, w, .02); ears(p, (8, 10), (8, 10), 9); tail(p, -14, 6, 8, 3*sn(w), 4*sn(w-.8))
        return q.gait(p, t, T, v, (.70, .70), dict(hl=0., fl=.22, hr=.5, fr=.72), (.085, .070), ((24, 40, -8), (26, 30, -6)), (46, 24), bias=(.05, -.05), side=.030)
    add_('stalk', 1.5, stalk, speed=.62, fps=36)
    def trot(t, T=.48, v=3.2):
        """the travelling gait: level back, head carried low, feet falling almost in one line"""
        u = t/T; w = TAU*u; b = cs(2*(w-TAU*.205)); p = Pose(rig); p.move('hips', 0, -.040-.016*b, .006*sn(2*w)); p.rot('hips', x=1.2*sn(2*w+.4), y=3.4*cs(w), z=1.6*sn(w)); p.rot('spine1', y=-1.9*cs(w)); p.rot('spine2', x=.8*sn(2*w), y=-2.2*cs(w)); p.rot('chest', x=1, y=-1.6*cs(w)); p.rot('neck1', x=13-1.8*b, y=.8*cs(w)); p.rot('neck2', x=3-1.2*b); p.rot('neck3', x=-5+1.2*b); p.world('head', Rx((5+1.6*b)*D)); jaw(p, 5+1.5*sn(2*w)); breath(p, w, .02); ears(p, (6+3*sn(2*w), 6), (6+3*sn(2*w), 6), 9); tail(p, -20+3*b, -4+4*sn(2*w-.8), 2+6*sn(2*w-1.6), 3*sn(w), 5*sn(w-.8))
        return q.gait(p, t, T, v, (.41, .41), dict(fl=0., hr=.02, fr=.5, hl=.52), (.12, .10), ((36, 66, -8), (40, 58, -7)), (78, 50), bias=(-.03, .0), side=.045)
    add_('trot', .48, trot, speed=3.2, fps=60)
    def run(t, T=.42, v=9.2):
        u = t/T; w = TAU*u; fx = cs(w-.30); y = keys(u, (0, .028), (.20, -.035), (.42, .030), (.68, -.045), (.92, .040), (1., .028)); p = Pose(rig); p.move('hips', 0, float(y)-.055-.035*fx, .06*fx); p.rot('hips', x=-3-17*fx); p.rot('spine1', x=2+12*fx); p.rot('spine2', x=2+11*fx); p.world('chest', Rx((-1+6.5*sn(w-2.9))*D)); p.rot('neck1', x=14-5*sn(w-2.5)); p.rot('neck2', x=4-3*sn(w-2.9)); p.rot('neck3', x=-5); p.world('head', Rx((3-3.5*sn(w-2.2))*D)); jaw(p, 13+3*sn(w)); breath(p, w, .04); ears(p, (30, 26), (30, 26), 9); tail(p, -42+10*sn(w+.5), -6+12*sn(w-.4), 6+14*sn(w-1.2))
        return q.gait(p, t, T, v, (.20, .20), dict(hl=.0, hr=.10, fr=.47, fl=.61), (.24, .20), ((44, 80, -12), (46, 66, -10)), (105, 74), bias=(-.12, .05), side=.035)
    add_('run', .42, run, speed=9.2, fps=60)
    def bite(t):
        c0 = keys(t, (0, 0), (.24, 1), (.40, 0)); g = keys(t, (.24, 0), (.42, 1), (.52, 1), (.95, 0)); op = keys(t, (.18, 0), (.36, 1), (.43, 1), (.47, 0)); sh = math.exp(-((t-.60)/.12)**2)*sn((t-.48)*34); p = Pose(rig); p.move('hips', 0, -.075*c0-.030*g, -.09*c0+.20*g); p.rot('hips', x=4*c0-5*g); p.rot('spine2', x=2*c0-3*g); p.rot('chest', x=2*c0-6*g); p.rot('neck1', x=8*c0+16*g, y=7*sh); p.rot('neck2', x=-10*c0+8*g, y=6*sh); p.rot('neck3', x=-8*c0-2*g); p.rot('head', x=2*c0-22*g*op-4*g, y=8*sh, z=10*sh+8*g); jaw(p, 2+40*op); ears(p, (30*max(c0, g), 26*max(c0, g)), (30*max(c0, g), 26*max(c0, g)), 9); tail(p, -30*g-10*c0, -8*g, 0, 0, 6*sh); breath(p, 0, .02); a = np.array(ST)
        fz = keys(t, (.24, 0), (.40, .30), (.60, .30), (.86, 0)); fy = .09*math.sin(math.pi*S_(.24, .40, t))+.05*math.sin(math.pi*S_(.62, .86, t))
        for i, l in enumerate(('fl', 'fr', 'hl', 'hr')): f = l[0] == 'f'; k = float(fz) if f else 0.; q.leg(p, l, q.toe[l]+[0, fy*(1 if l == 'fl' else .7) if f else 0, a[i]+k*(1 if l == 'fl' else .8)], (22*g if not f else 30*fy/.09*.6), float(fy > 0)*f, carp=40*fy/.09 if f else 0)
        return p
    add_('bite', 1.0, bite, loop=False, fps=45)
    def hit(t):
        k = keys(t, (0, 0), (.09, 1), (.22, .8), (.60, 0)); r = math.exp(-t*6)*sn(t*22); p = Pose(rig); p.move('hips', -.05*k, -.05*k, -.07*k); p.rot('hips', y=-7*k, z=5*k+2*r); p.rot('spine2', y=-8*k, z=3*k); p.rot('chest', y=-6*k, x=3*k); p.rot('neck1', x=10*k, y=16*k); p.rot('neck2', x=-12*k, y=14*k); p.rot('head', x=10*k, y=12*k, z=-16*k); jaw(p, 2+22*k); ears(p, (34*k, 30*k), (34*k, 30*k), 9); tail(p, 24*k, 14*k, 8*k); lids(p, ax, 52*k); s = keys(t, (.05, 0), (.22, 1), (.60, 0)); return stand(p, tuple(np.array(ST)-[0, .06*s, 0, .04*s]), (0, -.05*s, 0, -.05*s))
    add_('hit', .60, hit, loop=False, fps=45)
    def howl(t):
        a = keys(t, (0, 0), (1.1, 1), (4.0, 1), (5.0, 0)); o = keys(t, (.95, 0), (1.35, 1), (3.6, .85), (4.05, 0)); w = TAU*t; tr = .8*sn(w*5.2)*o; p = Pose(rig); p.move('hips', 0, -.03*a, -.015*a); p.rot('hips', x=-3*a); p.rot('spine2', x=-2*a); p.rot('chest', x=-7*a); p.rot('neck1', x=-26*a+.6*tr); p.rot('neck2', x=-16*a); p.rot('neck3', x=-8*a); p.rot('head', x=8*a+3*sn(w*.35)*a+tr, y=3*sn(w*.22)*a); jaw(p, 1.5+15*o+.6*tr); p.S[rig.i['ribs']] = [1+.06*keys(t, (.4, 0), (1.2, 1), (3.9, -.4), (4.6, 0))]*3; ears(p, (26*a, 34*a), (26*a, 34*a), 9); tail(p, -4*a, 2*a, 3*a, 2*sn(w*.3)*a); lids(p, ax, 48*o); return stand(p, ST)
    add_('howl', 5., howl, loop=False)
    def lying():
        p = Pose(rig); p.move('hips', .06, -.745+.115, -.03); p.set('hips', z=84, y=5); p.rot('spine1', y=5, x=3); p.rot('spine2', y=5, x=4); p.rot('chest', y=3, x=3); p.rot('neck1', x=14, z=-2, y=-15); p.rot('neck2', x=8, y=-15); p.rot('neck3', x=4, y=-10); p.rot('head', x=8, z=4, y=2); jaw(p, 7)
        for s in 'lr':
            up = s == 'l'; p.rot('fl_upper_'+s, x=14 if up else -8, z=-18 if up else 4); p.rot('fl_lower_'+s, x=-22 if up else -4); p.rot('fl_cannon_'+s, x=30 if up else 18); p.rot('fl_foot_'+s, x=24 if up else 14); p.rot('hl_thigh_'+s, x=4 if up else -12, z=-19 if up else 3); p.rot('hl_shank_'+s, x=18 if up else 6); p.rot('hl_cannon_'+s, x=-8); p.rot('hl_foot_'+s, x=30 if up else 20)
        tail(p, 10, -8, -10, -8, -6); ears(p, (20, 14), (20, 14), 9); lids(p, ax, 52); return p
    LY = lying()
    def die(t):
        a = keys(t, (0, 0), (.30, 1)); f = keys(t, (.05, 0), (.50, 1)); h = keys(t, (.22, 0), (.75, 1)); p = Pose(rig); p.move('hips', .02*h, -.03*a-.25*h, -.03*f); p.rot('hips', x=8*f-6*h, z=9*h); p.rot('spine2', x=4*f); p.rot('chest', x=8*f-3*h, z=4*h); p.rot('neck1', x=-6*a+24*h, z=6*h); p.rot('neck2', x=-4*a+10*h); p.rot('head', x=10*a-6*h); jaw(p, 10*a); ears(p, (26*a, 20*a), (26*a, 20*a), 9); tail(p, 10*h, 4*h, 0); lids(p, ax, 20*a)
        for l in ('fl', 'fr', 'hl', 'hr'): fo = l[0] == 'f'; k = f if fo else h; q.leg(p, l, q.toe[l]+[.02*k*(1 if l[1] == 'l' else -1), 0, (-.10 if fo else .08)*k+ST[('fl', 'fr', 'hl', 'hr').index(l)]], (55 if fo else 20)*k, k, carp=90*k, hock=40*k)
        k = keys(t, (.45, 0), (1.10, 1)); k = float(np.clip(k*k*(1.6-.6*k), 0, 1)); r = blend(p, LY, k); b = math.exp(-(t-1.10)*8)*sn((t-1.10)*19)*(t > 1.10); r.rot('hips', z=-3*b); r.rot('neck1', z=-6*b, x=-9*(1-ss(1.0, 1.55, t))*k); r.rot('head', x=5*b); br = keys(t, (1.3, 0), (1.8, 1), (2.5, 0)); r.S[rig.i['ribs']] = [1+.035*br]*3; return rig.ground(r, S_(.3, .85, t))
    add_('die', 2.7, die, loop=False)
    return out, q
if __name__ == '__main__':
    import sys, time; from lib.clayview import quick; t = time.time(); S = sculpt(); v, f = mesh(S.coarse(), *BOX, H); print(len(v), len(f), time.time()-t); e = geo.eyeball(EYP, EYER, EAX); er = geo.ear(HEAD.p((.038, .030, -.014)), HEAD.p((.068, .128, -.030)), HEAD.v((.45, 0, .95)), .040, cup=.48, nt=5, nu=5, th=.004, curl=.04, root=.62)
    quick(v, f, TMP+'/clay_wolf.png', [(math.pi/2, 0, (0, .55, .1), 2.0), (.75, .12, (0, .55, .05), 1.9), (math.pi/2, 0, HC, .5), (.6, .12, HC, .5), (0, 0, (0, .55, 0), 1.5), (math.pi, .1, (0, .5, 0), 1.5)], extra=[(e[0], e[1], (.2, .16, .08)), (er[0], er[1], (.5, .45, .4))])
