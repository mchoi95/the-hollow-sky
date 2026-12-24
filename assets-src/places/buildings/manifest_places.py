"""Collect the per-file records written by out.emit into one manifest.json, plus a human table for docs/PLACES.md"""
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../lib'))
from paths import *; import json,glob
def main():
    O={};files={}
    for f in sorted(glob.glob(TMP+'/man/*.json')):
        nm=os.path.basename(f)[:-5]; g=f'{PLA}/{nm}.glb'
        if not os.path.exists(g): continue
        files[nm+'.glb']=os.path.getsize(g)
        for k,v in json.load(open(f)).items():
            b=v['bounds']; v['footprint']=[round(b['max'][0]-b['min'][0],1),round(b['max'][2]-b['min'][2],1)]; v['height']=round(b['max'][1],1); L=v.pop('lods'); v['nodes']={f'lod{i}':l['node'] for i,l in enumerate(L)}; v['tris']={f'lod{i}':l['tris'] for i,l in enumerate(L)}; O[k]=v
    extra={os.path.basename(p):os.path.getsize(p) for p in glob.glob(PLA+'/*.json') if not p.endswith('manifest.json')}
    M=dict(version=1,units='metres, +Y up, fronts face +Z, origin at ground contact unless note says otherwise',
      conventions=dict(nodes='<name>_lod0, <name>_lod1; every node transform is identity; materials are bare names mat_* -> materials.json',
        lod='switch to lod1 at about 45 m on phones, 80 m on laptops (suggestion, not measured)',
        collision='box: center, half extents, yaw (radians about +Y). cylinder: base centre, radius, height. Local space.',
        walkable='rect: center at floor height, half [x,z], yaw. ramp: straight line a->b with width.',
        anchors='type, p, dir in local space. door/window/light/smoke/fire/forge_fire/ember/torch/banner/mooring/... door has width and height; window has size [w,h]'),
      files=files,objects=O)
    json.dump(M,open(PLA+'/manifest.json','w'),separators=(',',':'))
    tot=sum(os.path.getsize(os.path.join(r,x)) for r,_,fs in os.walk(PLA) for x in fs); print(len(O),'objects; places total %.2f MB'%(tot/1e6),{k:v//1024 for k,v in files.items()},'manifest',os.path.getsize(PLA+'/manifest.json')//1024,'KB')
    # table for the docs
    T=['| Object | File | Footprint x*z, height (m) | LOD0 / LOD1 tris | Doors at (x,y,z) | Other points | Note |','|---|---|---|---|---|---|---|']
    from collections import Counter
    for k,v in O.items():
        d=' '.join('(%g, %g, %g)'%tuple(round(x,1) for x in a['p']) for a in v['anchors'] if a['type'] in('door','gate','door_upper')) or '-'; c=Counter(a['type'] for a in v['anchors'] if a['type'] not in('door','gate','door_upper')); T.append(f"| `{k}` | {v['file']} | {v['footprint'][0]} x {v['footprint'][1]}, {v['height']} | {' / '.join(str(t) for t in v['tris'].values())} | {d} | {', '.join(f'{a} {n}' for a,n in c.items()) or '-'} | {v['note']} |")
    D=ROOT+'/docs/PLACES.md'
    if os.path.exists(D):
        t=open(D).read(); a,b='<!-- table:start -->','<!-- table:end -->'; i,j=t.index(a)+len(a),t.index(b); open(D,'w').write(t[:i]+'\n'+'\n'.join(T)+'\n'+t[j:])
if __name__=='__main__': main()
