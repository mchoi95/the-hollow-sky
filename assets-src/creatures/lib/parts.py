"""Painters and helpers shared by the animals: eyes, horn, hair cards, breathing, ears, lying down."""
import numpy as np, math
from lib import geo, bake
from lib.bake import S_, rgb, fb, mix
from lib.pipeline import tile, add, nearW, CARD, one
def horncol(X, P, tip0=.8):
    """grooved, pearled near the burr, pale polished tips; bronze in the grain and a breath of verdigris in the gutters"""
    s, u, ca, sa = X.T[:4]; an = np.arctan2(sa, ca); g = fb(np.stack([ca*2.2, sa*2.2, s*2.2], 1), 2.1, 31, 3); gr = np.abs(np.sin(an*2.5+g*7)); q = fb(P, 70., 33, 3); pe = S_(.30, .02, u); pearl = S_(.52, .75, fb(P, 95., 35, 2))*pe; pol = S_(.55, .98, u+(q-.5)*.1); c = mix(rgb('8d7a58'), rgb('c9b994'), S_(.2, .9, gr)); c = mix(c, rgb('a98a4e'), .45*S_(.45, .7, g)); c = mix(c, rgb('7f9284'), .60*S_(.28, .02, gr)*(1-pol)*S_(.35, .6, q+.05)); c = mix(c, rgb('5c4a34'), .55*pe*(1-pearl)); c = mix(c, rgb('efe6cd'), pol*.85); return c*(.80+.4*q)[:, None], .50-.20*pol-.10*gr+.12*q, (gr*.0022*(1-pol)+pearl*.0024+q*.0006)
def eye_tile(iris='21140c', iris2='4d3119', pr=(.54, .30), lim=.88, white='4a3a30'):
    def fn(s, t):
        x, y = (s-.5)/.485, -(t-.5)/.485; r = np.hypot(x, y); a = np.arctan2(y, x); fi = fb(np.stack([np.cos(a)*9, np.sin(a)*9, r*1.6], 1), 1., 51, 3); c = mix(rgb(iris), rgb(iris2), S_(.35, .75, fi)*S_(.95, .45, r)+.25*S_(.2, -.6, y)); c = c*(1-.75*S_(lim-.22, lim, r))[:, None]; p = S_(1.12, .92, np.hypot(x/pr[0], y/pr[1])); c = mix(c, np.array([.010, .012, .016]), p); c = mix(c, rgb(white), S_(lim, lim+.06, r)*.8); sky = S_(.05, .75, y-.25*x*x)*S_(1., .7, r); c = c+np.array([.045, .06, .08])*sky[:, None]; gl = S_(1.25, .75, np.hypot((x+.20)/.115, (y-.40)/.095)); c = mix(c, np.array([.62, .66, .70]), gl*.55); return dict(col=np.clip(c, 0, 1), ro=np.full(len(s), .06))
    return fn
def tuft(c0, c1, seed, dark=.55, **k):
    """hair card: c0 root colour, c1 tip colour"""
    def fn(s, t): a, h, r = bake.hair_tile(s, t, seed, **k); c = mix(rgb(c0), rgb(c1), S_(.25, .95, t+r*.25-.1)); return dict(col=c*((dark+(1-dark)*S_(0, .45, t))*(.70+.55*r))[:, None], ro=np.full(len(s), .82), a=a, h=h, hk=.9)
    return fn
def lerp(o, a, *kv):
    """a, then blended towards each (mask, value) in turn"""
    x = o*a
    for k, v in kv: x = x*(1-k)+v*k
    return x
def growhair(c, coat):
    """returns hair(density, count, length, width, tiles, ...) that plants cards on both sides of the body"""
    lv, lf, _, _ = c.body; fl = lambda P, N: coat(P, N)['flow']
    def hair(dens, n, L, W, tiles, sway=None, **k):
        """sway = (bone stem, amount): the tips of the cards follow bone_l / bone_r (or a middle bone of that exact name)"""
        q = geo.cards(c.rng, lv, lf, dens, c.SC, fl, n, L, W, tiles, **k)
        if q is None: print('   no room for a hair group'); return
        v, f, nn, x, ri = q; Wt = nearW(c, ri)
        if sway:
            b, am = sway; w = (am*x[:, 2]**.8)[:, None]; one_ = b in c.JN; j = np.array([c.JN[b] if one_ else c.JN[b+('_l' if s >= 0 else '_r')] for s in ri[:, 0]]); Wt = Wt*(1-w); Wt[np.arange(len(j)), j] += w[:, 0]
        add(c, CARD, v, f, np.hstack([x, np.zeros((len(x), 1))]), nn, Wt, mirror=False, lod=2); c.parts[-1]['seg'] = k.get('seg', 2); c.parts[-1]['root'] = ri
    return hair
def cardat(c, P, D, S, L, W, tiles, bone, seg=2, droop=.4, N=(0, 1, 0)):
    """single cards placed by hand: roots P, directions D, width directions S"""
    V = []; F = []; NN = []; X = []; RI = []; o = 0; r = c.rng; n = geo.nz(np.array(N, float))
    for i in range(len(P)):
        q = np.array(P[i], float); d = geo.nz(np.array(D[i], float)); s = geo.nz(np.array(S[i], float)); l = L*r.uniform(.7, 1.25); w = W*r.uniform(.8, 1.2); tl = int(r.choice(tiles))
        for k in range(seg+1):
            t = k/seg; V += [q-s*w*.5, q+s*w*.5]; X += [(tl, 0, t, 0), (tl, 1, t, 0)]; NN += [n, n]; RI += [P[i]]*2; d = geo.nz(d+np.array([0, -1., 0])*droop/seg); q = q+d*l/seg
        sw = np.cross(V[o+1]-V[o], V[o+2]-V[o])@n < 0
        for k in range(seg): g = o+k*2; tr = [(g, g+1, g+2), (g+1, g+3, g+2)]; F += [a[::-1] for a in tr] if sw else tr
        o += (seg+1)*2
    add(c, CARD, np.array(V), np.array(F), np.array(X, float), np.array(NN), one(c, len(V), bone) if isinstance(bone, str) else bone, mirror=False, lod=2); c.parts[-1]['seg'] = seg; c.parts[-1]['root'] = np.array(RI)
def breath(p, w, a=.022):
    sn = math.sin; s = 1+a*(.5+.5*sn(w)); p.S[p.r.i['ribs']] = [s+a*.4*sn(w), s, 1+a*.2*sn(w)]; return p
def ears(p, l, r, t, fl=()):
    """l, r = (swivel, pitch) degrees; fl = [(time, side)] flicks"""
    for s, e in (('l', l), ('r', r)): k = 1 if s == 'l' else -1; f = sum(22*math.sin((t-b)*38)*math.exp(-((t-b-.12)/.10)**2) for b, sd in fl if sd == s); p.rot('ear_'+s, x=e[1]+f*.4, y=k*(e[0]+f), z=0)
    return p
def lids(p, ax, deg):
    for s in 'lr': a = np.array(ax)*([1, 1, 1] if s == 'l' else [-1, 1, 1]); p.axis('lid_'+s, a if s == 'l' else -a, -deg)
    return p
