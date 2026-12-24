"""lod.py raw.glb out.glb : ~3k triangle version for a crowd or a distance. Same skeleton and clips, no morphs, one atlas, one material (two when a garment is tintable)."""
from glbio import *
import sys, io, os, subprocess
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))


def simp(P, T, A, w, target, err=1.0, flags=()):
    if len(T) <= target: return T
    d = dict(P=P.ravel().tolist(), T=T.ravel().tolist(), A=A.ravel().tolist(), na=A.shape[1], w=list(w), target=int(target), err=err, flags=list(flags)); r = subprocess.run(['node', HERE + '/simplify.mjs'], input=json.dumps(d).encode(), stdout=subprocess.PIPE, check=True); return np.array(json.loads(r.stdout)['T'], int).reshape(-1, 3)


def comps(T, n):
    import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components as cc
    return cc(sp.coo_matrix((np.ones(2 * len(T)), (np.r_[T[:, 0], T[:, 1]], np.r_[T[:, 1], T[:, 2]])), (n, n)), directed=False)[1]


def make(src, dst, cloth=1750, head=560, hair=760, skin=150):
    j, b = read_glb(src); ims = {}
    for i, im in enumerate(j['images']): v = j['bufferViews'][im['bufferView']]; ims[im['name']] = Image.open(io.BytesIO(b[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']]))
    AW, AH = 768, 512; at = Image.new('RGBA', (AW, AH), (60, 50, 40, 255)); cl = ims.get('body_base') or ims.get('cloth_base'); at.paste(cl.convert('RGB').resize((512, 512), Image.LANCZOS), (0, 0)); at.paste(ims['head_base'].convert('RGB').resize((256, 256), Image.LANCZOS), (512, 0)); hi = ims['hair_base'].convert('RGBA'); hh = round(hi.size[1] / 2); at.paste(hi.resize((256, hh), Image.LANCZOS), (512, 256)); at.paste(ims['eyes_base'].convert('RGB').resize((44, 22), Image.LANCZOS), (512, 489)); boxes = dict(cloth=(0, 0, 512, 512), body=(0, 0, 512, 512), cloth_tint=(0, 0, 512, 512), head=(512, 0, 256, 256), hair=(512, 256, 256, hh), facehair=(512, 256, 256, hh), eyes=(512, 489, 44, 22)); rng = np.random.default_rng(1); out = {}; info = {}
    for m in j['meshes']:
        nm = m['name']
        if nm == 'cornea': continue
        a = m['primitives'][0]['attributes']; g = {k: acc(j, b, i).astype(np.float64) for k, i in a.items()}; T = acc(j, b, m['primitives'][0]['indices']).reshape(-1, 3).astype(int); P, UV = g['POSITION'], g['TEXCOORD_0']; n = len(P)
        if nm == 'head': u = UV[T].mean(1); T = T[~((u[:, 0] > .60) & (u[:, 1] > .735))]  # teeth, gums and tongue live in that corner
        if nm in ('hair', 'facehair'):
            l = comps(T, n); c = np.bincount(l[T[:, 0]], minlength=l.max() + 1); big = c > (60 if nm == 'hair' else 1e9); lt = l[T[:, 0]]
            if nm == 'facehair': ext = np.array([np.ptp(P[l == q], axis=0).max() if c[q] else 0 for q in range(len(c))]); big = np.zeros(len(c), bool); ok = (ext > .012) & (P[:, 1][np.unique(l, return_index=True)[1]] < 1.635)
            else: ok = np.ones(len(c), bool)
            nc = (c[(~big) & ok]).sum(); room = hair * (.55 if nm == 'hair' else .35); keep = big | (ok & (rng.random(len(c)) < min(1, 2. * room / max(nc, 1)))); wide = np.clip(np.sqrt(max(nc, 1) / (2. * room)), 1, 1.8)
            for q in np.where(keep & ~big & (c > 0))[0]:  # fewer, wider cards
                i = np.where(l == q)[0]
                if len(i) % 2 == 0: k = P[i].reshape(-1, 2, 3); mid = k.mean(1, keepdims=True); P[i] = (mid + (k - mid) * wide).reshape(-1, 3)
            Tb, Tc = T[big[lt] & keep[lt]], T[~big[lt] & keep[lt]]; A = np.hstack([g['NORMAL'], UV]); o = []
            if len(Tb): o.append(simp(P, Tb, A, [.2, .2, .2, .4, .4], hair * .45))
            if len(Tc): o.append(simp(P, Tc, A, [.05] * 5, len(Tc) // 2, .02))
            if not o: continue
            T = np.concatenate(o)
        else:
            tg = dict(cloth=cloth, cloth_tint=cloth, head=head, body=skin, eyes=44)[nm]
            if nm in ('cloth', 'cloth_tint'): tot = sum(len(acc(j, b, q['primitives'][0]['indices'])) // 3 for q in j['meshes'] if q['name'].startswith('cloth')); tg = cloth * len(T) / tot
            A = np.hstack([g['NORMAL'], UV]); T = simp(P, T, A, [.3, .3, .3, .5, .5] if nm != 'eyes' else [.02] * 5, tg)
        u, inv = np.unique(T, return_inverse=True); T = inv.reshape(-1, 3); x, y, w, h = boxes[nm]; q = UV[u]; uv = np.stack([(x + np.clip(q[:, 0], .002, .998) * w) / AW, (y + np.clip(q[:, 1], .002, .998) * h) / AH], 1); info[nm] = len(T)
        out.setdefault('tint' if nm == 'cloth_tint' else 'body', []).append((P[u], g['NORMAL'][u], uv, T, g['JOINTS_0'][u], g['WEIGHTS_0'][u], g['COLOR_0'][u] if 'COLOR_0' in g else np.ones((len(u), 4))))
    g = GLB(); nodes = [dict(n) for n in j['nodes']]; ms = [i for i, n in enumerate(nodes) if 'mesh' in n]; assert ms == list(range(len(nodes) - len(ms), len(nodes))); nodes = nodes[:ms[0]]; nodes[0]['children'] = [c for c in nodes[0]['children'] if c < ms[0]]; g.j['nodes'] = nodes; g.j['scenes'][0]['nodes'] = [0]; sk = dict(j['skins'][0]); sk['inverseBindMatrices'] = g.acc(acc(j, b, sk['inverseBindMatrices']).astype(np.float32), 'MAT4'); g.j['skins'] = [sk]; f = io.BytesIO(); at.save(f, 'WEBP', quality=72, method=6, alpha_quality=50, exact=True); tx = g.image(f.getvalue(), name='lod_base')
    for nm, L in out.items():
        o_ = np.cumsum([0] + [len(x[0]) for x in L]); c = [np.concatenate([x[k] for x in L]) for k in (0, 1, 2, 4, 5, 6)]; T = np.concatenate([x[3] + k for x, k in zip(L, o_)]); g.j['materials'].append(dict(name='lod' if nm == 'body' else 'cloth_tint', pbrMetallicRoughness=dict(baseColorFactor=[1, 1, 1, 1], metallicFactor=0, roughnessFactor=.86, baseColorTexture=dict(index=tx)), doubleSided=True, **(dict(alphaMode='MASK', alphaCutoff=.4) if nm == 'body' else {})))
        W = np.round(c[4] * 255); W[:, 0] += 255 - W.sum(1); at_ = dict(POSITION=g.acc(c[0].astype(np.float32), 'VEC3', 34962, minmax=True), NORMAL=g.acc(c[1].astype(np.float32), 'VEC3', 34962), TEXCOORD_0=g.acc(c[2].astype(np.float32), 'VEC2', 34962), JOINTS_0=g.acc(c[3].astype(np.uint8), 'VEC4', 34962), WEIGHTS_0=g.acc(W.astype(np.uint8), 'VEC4', 34962, normalized=True), COLOR_0=g.acc((c[5] * 255 + .5).astype(np.uint8), 'VEC4', 34962, normalized=True)); g.j['meshes'].append(dict(name='lod' if nm == 'body' else 'cloth_tint', primitives=[dict(attributes=at_, indices=g.acc(T.astype(np.uint16).ravel(), 'SCALAR', 34963), material=len(g.j['materials']) - 1)])); g.j['nodes'][0]['children'].append(g.node(name=g.j['meshes'][-1]['name'], mesh=len(g.j['meshes']) - 1, skin=0))
    g.save(dst); print(os.path.basename(dst), sum(info.values()), info, os.path.getsize(dst), len(f.getvalue()))


def embed(src, lod, dst):
    """Put the small version inside the main file as extra meshes called *_lod1 (same skeleton)."""
    j, b = read_glb(src); k, c = read_glb(lod); b = bytearray(b[:j['buffers'][0]['byteLength']])
    while len(b) % 4: b.append(0)
    o = len(b); nv, na, ni, nt, nm, me = [len(j[x]) for x in ('bufferViews', 'accessors', 'images', 'textures', 'materials', 'meshes')]; b += c[:k['buffers'][0]['byteLength']]
    for v in k['bufferViews']: j['bufferViews'].append(dict(v, byteOffset=v.get('byteOffset', 0) + o))
    for v in k['accessors']: j['accessors'].append(dict(v, bufferView=v['bufferView'] + nv))
    for v in k['images']: j['images'].append(dict(v, bufferView=v['bufferView'] + nv))
    for v in k['textures']: v = json.loads(json.dumps(v)); v['extensions']['EXT_texture_webp']['source'] += ni; j['textures'].append(v)
    for v in k['materials']: v = json.loads(json.dumps(v)); v['pbrMetallicRoughness']['baseColorTexture']['index'] += nt; v['name'] = 'hair_lod1' if v['name'] == 'lod' else 'cloth_tint_lod1'; j['materials'].append(v)
    for v in k['meshes']:
        p = v['primitives'][0]; nn = ('body_lod1' if v['name'] == 'lod' else 'cloth_tint_lod1'); j['meshes'].append(dict(name=nn, primitives=[dict(attributes={x: y + na for x, y in p['attributes'].items()}, indices=p['indices'] + na, material=p['material'] + nm)])); j['nodes'].append(dict(name=nn, mesh=len(j['meshes']) - 1, skin=0)); j['nodes'][0]['children'].append(len(j['nodes']) - 1)
    g = GLB(); g.j = j; g.b = b; g.save(dst)


if __name__ == '__main__':
    make(sys.argv[1], sys.argv[2])
    if len(sys.argv) > 3: embed(sys.argv[1], sys.argv[2], sys.argv[3])
