"""GLB writer: one skeleton, one skinned mesh per LOD, clips inside. Then packed by pack.mjs (quantised + meshopt)."""
import numpy as np, json, struct, subprocess, os
def top4(W):
    i = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, i, 1); w[w < .012] = 0; w /= w.sum(1, keepdims=True); q = np.round(w*255).astype(int); q[:, 0] += 255-q.sum(1); i = np.where(q > 0, i, 0); return i.astype('u1'), q.astype('u1')
def write(path, J, meshes, clips, extra=None):
    """J [(name,parent,pos)], meshes [(name, dict)], clips baked; extra = list of static nodes dict(name,parent,pos,mesh)"""
    B = bytearray(); acc = []; bv = []; N = len(J); ix = {j[0]: i for i, j in enumerate(J)}; pos = np.array([j[2] for j in J], float)
    def push(a, ct, ty, tgt=None, norm=False, mm=False):
        a = np.ascontiguousarray(a)
        while len(B) % 4: B.append(0)
        b = dict(buffer=0, byteOffset=len(B), byteLength=a.nbytes)
        if tgt: b['target'] = tgt
        bv.append(b); B.extend(a.tobytes()); d = dict(bufferView=len(bv)-1, componentType=ct, count=a.size if ty == 'SCALAR' else len(a), type=ty)
        if norm: d['normalized'] = True
        if mm: q = a.reshape(d['count'], -1); d['min'] = q.min(0).tolist(); d['max'] = q.max(0).tolist()
        acc.append(d); return len(acc)-1
    nodes = [dict(name=n, translation=[round(float(x), 5) for x in (pos[i]-(pos[ix[p]] if p else 0))]) for i, (n, p, _) in enumerate(J)]; roots = [i for i, j in enumerate(J) if not j[1]]
    for i, (n, p, _) in enumerate(J):
        if p: nodes[ix[p]].setdefault('children', []).append(i)
    ibm = np.tile(np.eye(4, dtype='f4'), (N, 1, 1)); ibm[:, 3, :3] = -pos; ib = push(ibm.reshape(N, 16), 5126, 'MAT4'); ms = []; top = list(roots)
    for nm, m in meshes:
        ji, jw = top4(m['W']); at = dict(POSITION=push(m['v'].astype('f4'), 5126, 'VEC3', 34962, mm=True), NORMAL=push((m['n']/np.maximum(np.linalg.norm(m['n'], axis=1, keepdims=True), 1e-9)).astype('f4'), 5126, 'VEC3', 34962), TEXCOORD_0=push(m['uv'].astype('f4'), 5126, 'VEC2', 34962), JOINTS_0=push(ji, 5121, 'VEC4', 34962), WEIGHTS_0=push(jw, 5121, 'VEC4', 34962, True), COLOR_0=push((np.clip(m['col'], 0, 1)*255+.5).astype('u1'), 5121, 'VEC4', 34962, True)); ms.append(dict(name=nm, primitives=[dict(attributes=at, indices=push(m['f'].astype('u4').ravel(), 5125, 'SCALAR', 34963), material=0)])); nodes.append(dict(name=nm, mesh=len(ms)-1, skin=0)); top.append(len(nodes)-1)
    an = []
    for c in clips:
        ch = []; sm = []; ti = push(c.t.astype('f4'), 5126, 'SCALAR', mm=True)
        def track(i, path, a, ty): sm.append(dict(input=ti, output=push(a.astype('f4'), 5126, ty), interpolation='LINEAR')); ch.append(dict(sampler=len(sm)-1, target=dict(node=i, path=path)))
        for i in range(N):
            if np.abs(np.abs(c.Q[:, i, 3])-1).max() > 1e-7 or np.abs(c.Q[:, i, :3]).max() > 1e-4 or c.name == clips[0].name and i > 0: track(i, 'rotation', c.Q[:, i], 'VEC4')
            if np.abs(c.T[:, i]).max() > 1e-5 or J[i][0] == 'hips': track(i, 'translation', c.T[:, i]+(pos[i]-(pos[ix[J[i][1]]] if J[i][1] else 0)), 'VEC3')
            if np.abs(c.S[:, i]-1).max() > 1e-4: track(i, 'scale', c.S[:, i], 'VEC3')
        an.append(dict(name=c.name, channels=ch, samplers=sm))
    g = dict(asset=dict(version='2.0', generator='The Hollow Sky creatures'), scene=0, scenes=[dict(nodes=top)], nodes=nodes, meshes=ms, materials=[dict(name='creature', doubleSided=True, alphaMode='MASK', alphaCutoff=.5)], skins=[dict(inverseBindMatrices=ib, joints=list(range(N)), skeleton=roots[0])], accessors=acc, bufferViews=bv, animations=an)
    while len(B) % 4: B.append(0)
    g['buffers'] = [dict(byteLength=len(B))]; js = json.dumps(g).encode(); js += b' '*(-len(js) % 4); open(path, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28+len(js)+len(B))+struct.pack('<II', len(js), 0x4E4F534A)+js+struct.pack('<II', len(B), 0x004E4942)+bytes(B))
def pack(src, dst): r = subprocess.run(['node', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pack.mjs'), src, dst], capture_output=True, text=True, cwd='/home/user/the-hollow-sky'); print(r.stdout.strip(), r.stderr.strip()[:600])
