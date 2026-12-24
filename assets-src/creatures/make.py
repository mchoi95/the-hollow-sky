"""python make.py <creature> [mesh] [anim] [pack]   default: everything"""
import sys, importlib, pickle, os, numpy as np, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib.pipeline import TMP, OUT, run; from lib import glb; from lib.anim import Rig
import time
def skin(rig, m, p):
    G, P = p.fk(); W = m['W']; v = m['v']; o = np.zeros_like(v)
    for i in range(rig.N):
        w = W[:, i]; k = w > 0
        if k.any(): o[k] += w[k, None]*(((v[k]-rig.p[i])*p.S[i])@G[i].T+P[i])
    return o
def main():
    name = sys.argv[1]; what = sys.argv[2:] or ['mesh', 'anim']; mod = importlib.import_module(name)
    if 'mesh' in what: run(mod)
    d = pickle.load(open(TMP+f'/{name}.pkl', 'rb')); rig = Rig(d['J']); rig.lidax = d['info'].get('lid_axis'); low = d['L'][1] if len(d['L']) > 1 else d['L'][0]; kind = np.round(low['col'][:, 1]*16); keep = np.isin(kind, (0, 4)); lb = dict(v=low['v'][keep], W=low['W'][keep]); rig.low = lb; t0 = time.time()
    def ground(p, k=1., pad=-.012):
        """nothing solid sinks into the ground: lift (or drop) the whole body so the lowest point just rests"""
        y = np.partition(skin(rig, lb, p)[:, 1], 12)[12]; p.T[rig.i['hips'], 1] += (pad-y)*float(k); p.G = None; return p
    rig.ground = ground; rig.skin = lambda p, m=lb: skin(rig, m, p); cl, q = mod.clips(rig, d['L'])
    for c in cl:
        n0 = len(q.errs) if q else 0; c.bake(rig); e, e2 = (max([x[1] for x in q.errs[n0:] if x[2] == k] or [0]) if q else 0 for k in (True, False)); print(f'{c.name:9s} {c.dur:.2f}s  {c.speed:.2f} m/s  worst reach error: planted {e*1000:.1f} mm, in the air {e2*1000:.1f} mm')
    print('anim %.1fs'%(time.time()-t0)); raw = TMP+f'/{name}_raw.glb'; glb.write(raw, d['J'], [(f'{name}_lod{i}', m) for i, m in enumerate(d['L'])], cl); glb.pack(raw, OUT+f'/{name}.glb')
    pos = np.vstack([d['L'][0]['v']]); info = dict(name=name, files=dict(model=name+'.glb', albedo=name+'_a.webp', normal=name+'_n.webp'), triangles={f'lod{i}': len(m['f']) for i, m in enumerate(d['L'])}, vertices={f'lod{i}': len(m['v']) for i, m in enumerate(d['L'])}, bones=[j[0] for j in d['J']], clips={c.name: dict(length=round(c.dur, 3), loop=c.loop, speed=c.speed) for c in cl}, height=round(float(pos[:, 1].max()-min(0, pos[:, 1].min())), 3), radius=round(float(np.linalg.norm(pos-(pos.max(0)+pos.min(0))/2, axis=1).max()), 3), centre=[round(float(x), 3) for x in (pos.max(0)+pos.min(0))/2], **getattr(mod, 'INFO', {}))
    # the ball that holds the creature through every clip, for culling
    cen = (pos.max(0)+pos.min(0))/2; far = 0
    for c in cl:
        for k in np.linspace(0, .999, 10): far = max(far, np.linalg.norm(skin(rig, low, c.fn(k*c.dur))-cen, axis=1).max())
    info['rest_radius'] = info['radius']; info['radius'] = round(float(max(far*1.03, info['radius'])), 3); info['lid_axis'] = d['info'].get('lid_axis'); json.dump(info, open(TMP+f'/{name}_info.json', 'w'))
if __name__ == '__main__': main()
