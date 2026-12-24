"""Write public/assets/nature/manifest.json from the raw GLBs."""
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(__file__),'../lib'))
from paths import *; from gltfio import Gltf; import json,numpy as np,glob
def scan(raw):
    g=Gltf(f'{TMP}/{raw}_raw.glb'); d={}
    for i,n in enumerate(g.j['nodes']):
        P=[];t=0;ms=[]
        for p in g.j['meshes'][n['mesh']]['primitives']: P.append(g.acc(p['attributes']['POSITION'])); t+=g.j['accessors'][p['indices']]['count']//3; ms.append(g.j['materials'][p['material']]['name'])
        P=np.concatenate(P); d[n['name']]=dict(P=P,tris=t,mats=ms)
    return d
rnd=lambda a:[round(float(x),3) for x in a]
M=dict(units='metres, +Y up, origin at ground contact',vertex_colour='R = ambient occlusion, G = branch/blade flutter weight, B = whole-plant sway weight (0 at ground), A = 1',
 foliage='alpha test ~0.42-0.45, double sided. Normals are bent outwards from the crown and are the SAME for both faces: do not flip them with gl_FrontFacing. Atlas alpha was sharpened so alpha-to-coverage (MSAA) looks best.',
 terrain='terrain/terrain.json',impostors='impostors.json',files={},objects={})
for f,desc in (('trees','spruces, pines, birch, dead, burnt, saplings; LOD0 and LOD1 as separate nodes'),('rocks','6 boulders, 1 crag, 1 scree cluster'),('deadwood','fallen log, 2 stumps (scans)'),('cover','grass, heather, fern, flowers, reeds, litter, mushrooms (no LOD: fade out by distance)')):
    d=scan(f); M['files'][f+'.glb']=dict(kb=os.path.getsize(f'{NAT}/{f}.glb')//1024,contents=desc)
    for n,o in d.items():
        b,l=(n[:-5],n[-4:]) if n.endswith(('_lod0','_lod1')) else (n,'lod0'); e=M['objects'].setdefault(b,dict(file=f+'.glb',nodes={},tris={})); e['nodes'][l]=n; e['tris'][l]=o['tris']
        if l=='lod0':
            P=o['P']; lo,hi=P.min(0),P.max(0); e['bounds']=dict(min=rnd(lo),max=rnd(hi)); e['materials']=sorted(set(o['mats']))
            if f=='trees':
                q=P[(P[:,1]>1.0*min(1,hi[1]/6))&(P[:,1]<1.6*min(1,hi[1]/6))]; 
                e['collision']=[dict(type='cylinder',base=[0,-.5,0],radius=round(max(.05,.013*hi[1]+.03),2),height=round(float(hi[1]*.8),2))]
            elif f=='rocks' and b=='crag_a': e['collision']=[dict(type='cylinder',base=[0,-1.5,0],radius=3.9,height=12.5),dict(type='cylinder',base=[.2,8,-.2],radius=2.9,height=6.5)]
            elif f in('rocks','deadwood') and b!='scree_a': c=(lo+hi)/2;h=(hi-lo)/2*np.array([.86,.92,.86]); e['collision']=[dict(type='box',center=rnd([c[0],c[1]-.04*h[1],c[2]]),half=rnd(h))]
            else: e['collision']=[]
for f in ('impostors_a.webp','impostors_n.webp'): M['files'][f]=dict(kb=os.path.getsize(f'{NAT}/{f}')//1024)
tot=sum(os.path.getsize(p) for p in glob.glob(NAT+'/**/*',recursive=True) if os.path.isfile(p)); M['total_mb']=round(tot/1e6,2)
json.dump(M,open(f'{NAT}/manifest.json','w'),indent=1,default=float); print('nature',M['total_mb'],'MB',len(M['objects']),'objects')
