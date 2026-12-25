"""One person from a description (see cast.py): face, eyes, hair, clothes -> GLB in the work folder, then packed by pack.mjs."""
from locks import *
from dress import *
import hashlib


def person(p, seed=1, quick=False, log=print):
    t0 = time.time(); f = Face(p['macro'], p['shape'], p.get('head_scale', 1.0)); pm = PxMap(f); sp = dict(p['skin']); hc = p['haircol']; base_h = srgb2lin(np.array(hc['base'], float) / 255); g_ = hc.get('grey', 0); hmean = base_h * (1 - g_ * .7) + srgb2lin(np.array(hc.get('greycol', [196, 192, 186]), float) / 255) * g_ * .7
    sp.setdefault('hairline', dict(dict(side=1. if p['macro'].get('gender', .5) < .5 or p['macro'].get('age', .5) < .4 else 0.), **(p.get('hairline') or {}))); sp.setdefault('scalp', p.get('scalp', .66)); r = sk_.make(sp, tuple(hmean), seed); br = dict(p.get('brow', {})); br.setdefault('col', [int(x * .72) for x in hc['base']]); br.setdefault('grey', g_ * .6); paint_brows(r, br, seed); swatches(r, dict(stain=p.get('teeth', {}).get('stain', .4), ash=sp.get('ash')))
    log('skin', round(time.time() - t0, 1))
    hp = f.head_part(); tp = f.teeth_part(dict(dict(crooked=.3, wear=.3, seed=seed), **p.get('teeth', {}))); tg = f.tongue_part()
    # clothes
    w = Dress(f, seed); w.skin = sp; w.tint = set(p.get('tint', [])); w.head_extra = None
    # hair first pass needs the clothes under it, clothes over it need the hair: order set by the outfit itself
    cols = {'*': dict(dict(tip=[min(255, int(x * 1.25)) for x in hc['base']]), **hc), 'lu': dict(base=p.get('lash', [30, 23, 19]), grey=0), 'll': dict(base=[int(x + (y - x) * (.62 if p.get('macro', {}).get('gender', 0) > .5 else .3)) for x, y in zip(p.get('lash', [36, 28, 23]), [150, 100, 80])], grey=0)}
    cols['w1'] = cols['w2'] = dict(base=[int(x * .85) for x in hc['base']], tip=hc['base'], grey=g_ * .5)
    for k in ('b1', 'b2', 'b3'): cols[k] = dict(base=br['col'], tip=[min(255, int(x * 1.3)) for x in br['col']], grey=br['grey'], greycol=[178, 174, 168], rootdark=.1)
    bc = p.get('beardcol')
    if bc:
        for k in ('bd', 'bd2', 'bl', 'bl2', 'tf', 'tf2', 'cb'): cols[k] = dict(dict(hc), **bc)
        b_ = dict(dict(hc), **bc); g = b_.get('grey', 0); gc = b_.get('greycol', [170, 166, 160]); mixc = lambda c: [int(x * (1 - .55 * g) + y * .55 * g) for x, y in zip(c, gc)]; soft = dict(b_, base=mixc(b_['base']), tip=mixc(b_.get('tip', b_['base'])), grey=g * .35, var=.45)
        for k in ('cb', 'bd', 'bd2', 'bl', 'bl2'): cols[k] = soft
    if p.get('furcol'): cols['fu'] = p['furcol']
    sk = [int(x * .84) for x in p['skin'].get('target', [205, 152, 126])]; ak = .40 if sp.get('ash') else 0.; cols['hb'] = dict(base=[int(x * 1.05 * (1 - ak) + y * ak) for x, y in zip(br['col'], sk)], tip=[int(x * .45 + y * .55) for x, y in zip(br['col'], sk)], grey=br['grey'] * .6, greycol=[150, 144, 136], rootdark=0, var=.25)
    b2 = dict(dict(hc), **(bc or {})); warm = b2.get('greycol', [170, 160, 148]); ml = lambda c, k: [int(x * (1 - k) + y * k) for x, y in zip(c, warm)]
    for i in range(6): k = [.0, .0, .10, .34, .62, .80][i] * min(1., b2.get('grey', 0) * 2.2); cols[f'k{i}'] = dict(base=ml(b2['base'], k), tip=ml(b2.get('tip', b2['base']), min(1, k * 1.15)), grey=min(.8, .10 * b2.get('grey', 0) + k * .55), greycol=warm, var=.35, rootdark=.35)
    cols['kc'] = dict(cols['k2'], base=[int(x * .72) for x in cols['k2']['base']], tip=cols['k2']['base'], var=.25); cols['hs'] = dict(cols['k2'], rootdark=0, var=.25, grey=cols['k2']['grey'] * .5, tip=cols['k3']['tip']) if p.get('mane') else dict(cols['k2'], rootdark=0, var=.2, grey=0, base=[min(255, int(x * 1.75)) for x in cols['k2']['base']], tip=ml(cols['k2']['tip'], .35))
    at = hr.Atlas((TILES if not p.get('mane') else [t for t in TILES if t[0] not in ('cb', 'bd', 'bd2', 'tf', 'tf2')]) + (LOCKS if p.get('mane') else LOCKS[-2:]), 512, None, cols, seed + 7); H = Hair(f, pm, r, at, seed + 11, None); H.ear_up = p.get('ear_up', 0.); H.ear_in = p.get('ear_in', H.ear_in); H.hc = hc; H.hb = dict(dict(hc), **(bc or {})); w.hair = H
    if 'under' in p: p['under'](w, H)
    pre = H.parts; H.__init__(f, pm, r, at, seed + 11, w.col); H.parts = []; w.hair = H
    if 'hair' in p: p['hair'](H)
    w.head_extra = np.concatenate([q['P'] for q in H.parts]) if H.parts else None; H.parts = pre + H.parts
    b, n, o = sk_.finish(r, p.get('q', (82, 80, 66)))
    if 'over' in p: p['over'](w, H)
    w.tuck()
    log('dressed', round(time.time() - t0, 1))
    cv = [x for x in w.pieces if x.name.split(':')[0] in ('kerchief', 'hood', 'helm', 'coif', 'cap')]; cover = None
    if cv: o_ = np.cumsum([0] + [len(x.P) for x in cv]); cover = (np.concatenate([x.P for x in cv]), np.concatenate([x.T + k for x, k in zip(cv, o_)]))
    hm = H.finish(cover=cover); surf = H.sf; rng = np.random.default_rng(seed + 3); fp = brow_hairs(f, pm, surf, at.box['hb'], dict(br, lift=br.get('lift', .1)), rng) if br.get('cards', 1) else []; fp += lash_parts(f, at.box['lu'], at.box['ll'], p.get('lashes', (.0085, .0045)), p.get('droop', .1)) + H.extra
    refs = (np.concatenate([q['ref'][0] for q in fp]), np.concatenate([q['ref'][1] for q in fp])); fh = hr.merge([{k: v for k, v in q.items() if k != 'ref' and k != 'fix'} for q in fp]); fh['ref'] = refs; bind(f, fh)
    if H.extra: bo = ao(fh['P'], fh['N'], np.concatenate([f.X, fh['P']]), np.concatenate([f.TB, fh['T'] + len(f.X)]), 24, .035, .002); fh['ao'] = np.clip(fh['ao'] * (.4 + .7 * bo), .15, 1)
    # occluders for the face: hair and clothes both shade it
    OV, OT = [f.X], [f.TB]; k_ = len(f.X)
    for q in ([hm] if hm else []) + [dict(P=x.P, T=x.T) for x in w.pieces if not x.name.startswith('xhelm')]: OV.append(q['P']); OT.append(q['T'] + k_); k_ += len(q['P'])
    OV, OT = np.concatenate(OV), np.concatenate(OT); hp['ao'] = ao(hp['P'], hp['N'], OV, OT, 64, .12)
    HD = join([hp, tp, tg]); E_ = f.eyes_parts(p['eyes'].get('iris', .365), p['eyes'].get('pupil', .125)); e = E_['eyes']; e['ao'] = ao(e['P'], norm(e['P'] - np.where(e['P'][:, :1] > 0, f.eyes['l'], f.eyes['r'])), f.X[hp['vid']], hp['T'], 64, .03); OC = eye_occlusion(f, hp); et = eye_texture(p['eyes'], seed, OC)
    c = finish(w, p.get('atlas', 1024), seed=seed, extra_occ=(hm['P'], hm['T']) if hm else None, q=p.get('cq', (80, 78, 64))); log('baked', round(time.time() - t0, 1), [len(x) for x in c['tex']])
    mats = dict(head=dict(base=b, normal=n, orm=o, metal=0), eyes=dict(base=webp(et, 84), rough=.28), cornea=dict(color=[0, 0, 0, .02], rough=.02, alpha='BLEND'), hair=dict(base=(at.prune(), at.webp())[1], rough=.62, alpha='MASK', cutoff=.4, double=True), body=dict(base=c['tex'][0], normal=c['tex'][1], orm=c['tex'][2]), cloth=dict(base=c['tex'][0], normal=c['tex'][1], orm=c['tex'][2], double=True))
    P = [Part('head', HD['P'], HD['N'], HD['UV'], HD['T'], HD['W'], 'head', HD['mo'], HD['ao']), Part('eyes', e['P'], e['N'], e['UV'], e['T'], e['W'], 'eyes', None, e['ao']), Part('cornea', E_['cornea']['P'], E_['cornea']['N'], E_['cornea']['UV'], E_['cornea']['T'], E_['cornea']['W'], 'cornea'), Part('facehair', fh['P'], fh['N'], fh['UV'], fh['T'], fh['W'], 'hair', fh['mo'], fh['ao'])]
    if hm: P.append(Part('hair', hm['P'], hm['N'], hm['UV'], hm['T'], hm['W'], 'hair', None, hm['ao']))
    # split the shared atlas mesh into skin / cloth / tintable cloth
    tint = set(p.get('tint', [])); vi = 0; ti = 0; grp = []
    skinv = c['det'] == DETAIL['skin']; tv = c.get('tintv', np.zeros(len(c['P']))) > .5; hv = c['helm'] > .5
    for nm, k in (('body', skinv), ('cloth', ~skinv & ~tv & ~hv), ('cloth_tint', tv), ('helm', hv)):
        t = c['T'][k[c['T'][:, 0]]]
        if not len(t): continue
        u, inv = np.unique(t, return_inverse=True); mt = 'body' if nm == 'body' else 'cloth' if nm == 'helm' else nm
        if nm == 'cloth_tint': mats['cloth_tint'] = dict(mats['cloth'])
        P.append(Part(nm, c['P'][u], c['N'][u], c['UV'][u], inv.reshape(-1, 3), c['W'][u], mt, None, c['ao'][u]))
    info = dict(tris={q.name: len(q.T) for q in P}, verts={q.name: len(q.P) for q in P}, pieces={q.name: len(q.T) for q in w.pieces}, tex=dict(head=[len(b), len(n), len(o)], hair=len(mats['hair']['base']), eyes=len(mats['eyes']['base']), cloth=[len(x) for x in c['tex']]), hair=(at.W, at.H)); os.makedirs(WORK + '/raw', exist_ok=True); pth = f"{WORK}/raw/{p['id']}.glb"; write(pth, P, mats, f.eyes, p.get('scale', 1.0), p['id']); info['bytes'] = os.path.getsize(pth); info['tri_total'] = sum(info['tris'].values()); log('done', round(time.time() - t0, 1), info['tri_total'], info['bytes']); return P, mats, f, info
