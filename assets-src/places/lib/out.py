"""Run builders -> raw GLB + per-object manifest records."""
from kit import *; import subprocess,sys,time
MAN=TMP+'/man'; os.makedirs(MAN,exist_ok=True)
NOWARP=dict(warp=0.)
def emit(file,objs,only=None):
    """objs: list of (name, builder(k), dict(build kwargs, burnt=bool, seed=int, note=str))"""
    groups=[];rec={}
    for name,fn,o in objs:
        t0=time.time(); o=dict(o); burnt=o.pop('burnt',False); seed=o.pop('seed',1); note=o.pop('note',''); extra=o.pop('extra',{}); lods=o.pop('lods',2); soot=o.pop('soot',0); weed=o.pop('weed',None)
        for nm,b in ((name,False),)+(((name+'_burnt',True),) if burnt else ()):
            r=dict(file=file+'.glb',lods=[],note=note,**extra); 
            for lod in range(lods):
                k=Kit(nm,seed,lod); k.burnt=b; fn(k); kw=dict(o); 
                if b: kw['moss']=kw.get('moss',1)*.25
                ms=k.build(**kw)
                if b: 
                    for m in ms: s=np.clip(.62+noise3(m['P'],.4,2)*.45,.25,1); m['C'][:,0]*=s if m['mat'] not in('mat_burnt',) else 1
                if weed is not None:   # algae and wet dark stone below the water line: ragged upper edge, streaks
                    for m in ms: y=m['P'][:,1]; e=weed+noise3(m['P']*[1,.25,1],.55,1)*.55+noise3(m['P']*[1,.12,1],1.6,2)*.35; w=np.clip((e-y)/.9,0,1); m['C'][:,1]=np.maximum(m['C'][:,1],w*.95); m['C'][:,0]*=1-.30*w
                if soot:   # smoke stains in patches, worst high up
                    for m in ms: q=np.clip(1-soot*(.45+noise3(m['P'],.13,2)*.55+noise3(m['P'],.5,0)*.25)*np.clip(.35+m['P'][:,1]/9,0,1.1),.22,1); m['C'][:,0]*=q
                groups.append((f'{nm}_lod{lod}',ms)); P=np.concatenate([m['P'] for m in ms]); r['lods'].append(dict(node=f'{nm}_lod{lod}',tris=tris(ms)))
                if lod==0: r['bounds']=dict(min=[round(float(x),2) for x in P.min(0)],max=[round(float(x),2) for x in P.max(0)]); r['collision']=k.col;r['anchors']=k.anchors;r['walkable']=k.floors; r['materials']=sorted({m['mat'] for m in ms})
            rec[nm]=r; print(nm,[l['tris'] for l in r['lods']],r['bounds']['min'],r['bounds']['max'],f'{time.time()-t0:.1f}s',flush=True)
    raw=f'{TMP}/{file}.glb'; write(raw,groups); json.dump(rec,open(f'{MAN}/{file}.json','w'))
    subprocess.run(['node',os.path.dirname(os.path.abspath(__file__))+'/pack_places.mjs',raw,f'{PLA}/{file}.glb'],check=True); print(file,os.path.getsize(f'{PLA}/{file}.glb')//1024,'KB',flush=True)
