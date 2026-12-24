"""Extract whole branches from the Poly Haven fir / pine and bake them to cards (top view and side view)."""
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(__file__),'../lib'))
from paths import *; from gltfio import Gltf; from raster import *
import numpy as np
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
def comps(P,F,d=1e-4):
    k=np.round(P/d).astype(np.int64);_,inv=np.unique(k,axis=0,return_inverse=True);inv=inv.reshape(-1);f=inv[F]
    r=np.concatenate([f[:,0],f[:,1]]);c=np.concatenate([f[:,1],f[:,2]]);n=inv.max()+1
    m,l=connected_components(coo_matrix((np.ones(len(r),np.int8),(r,c)),shape=(n,n)),directed=False); return m,l[inv]
def densify(P,F,step=.04):
    e=np.concatenate([F[:,[0,1]],F[:,[1,2]]]); a,b=P[e[:,0]],P[e[:,1]]; n=np.maximum(1,np.ceil(np.linalg.norm(b-a,axis=1)/step).astype(int)).max()
    t=np.linspace(0,1,min(n,14)+1); Q=(a[:,None]*(1-t[None,:,None])+b[:,None]*t[None,:,None]).reshape(-1,3); I=np.repeat(e[:,0],len(t)); return Q,I
class Tree:
    def __init__(s,a,node,bark,twig):
        g=Gltf(f'{DLM}/{a}/{a}.gltf'); pr={p['mat']:p for p in g.prims(node)}; s.b=pr[bark]; s.t=pr[twig]; s.a=a
        s.n,s.L=comps(s.b['P'],s.b['F'])
        Q,I=densify(s.b['P'],s.b['F']); s.kd=cKDTree(Q); s.qL=s.L[I]; s.Q=Q
        d,i=s.kd.query(s.t['P'],workers=2); s.tL=s.qL[i]; s.td=d
        s.info=[]
        for k in range(s.n):
            q=s.b['P'][s.L==k]; rr=np.hypot(q[:,0],q[:,2]); s.info.append((q[:,1].min(),q[:,1].max(),rr.min(),rr.max(),len(q)))
        s.info=np.array(s.info)
    def branch(s,k,tol=.09,maxd=.6):
        """all bark comps hanging off k, and their twigs"""
        S={k}; fr=[k]
        while fr:
            j=fr.pop(); kd=cKDTree(s.Q[s.qL==j])
            for m in range(s.n):
                if m in S or s.info[m,2]<.3: continue
                q=s.b['P'][s.L==m]; d,_=kd.query(q); 
                e=np.hypot(q[:,0],q[:,2]); near=q[np.argsort(e)[:8]]; dd,_=kd.query(near)
                if dd.min()<tol: S.add(m); fr.append(m)
        S=np.array(sorted(S)); bm=np.isin(s.L,S); tm=np.isin(s.tL,S)&(s.td<maxd)
        out=[]
        for p,m in ((s.b,bm),(s.t,tm)):
            f=p['F'][m[p['F']].all(1)]; u,i=np.unique(f,return_inverse=True); out.append(dict(P=p['P'][u],N=p['N'][u],UV=p['UV'][u],F=i.reshape(-1,3)))
        q=s.b['P'][s.L==k]; r=np.hypot(q[:,0],q[:,2]); base=q[r<r.min()+.05].mean(0); tip=q[r.argmax()]
        return out,base,tip
def frame(parts,base,tip,fit=True):
    """rotate so branch runs +x from origin, up = +y; returns transformed parts"""
    d=tip-base; yaw=np.arctan2(d[2],d[0]); c,s_=np.cos(-yaw),np.sin(-yaw); R=np.array([[c,0,-s_],[0,1,0],[s_,0,c]])
    if fit:
        Q=np.concatenate([p['P'] for p in parts]); Q=(Q-base)@R.T; pitch=np.arctan2(np.median(Q[:,1]*Q[:,0])*1.0,np.median(Q[:,0]**2)); c,s_=np.cos(-pitch),np.sin(-pitch); R=np.array([[c,-s_,0],[s_,c,0],[0,0,1]])@R
    return [dict(P=(p['P']-base)@R.T,N=p['N']@R.T,UV=p['UV'],F=p['F']) for p in parts]
def texset(a,barkd,twigd,alpha):
    t=f'{DLM}/{a}/textures/'; b=load_tex(t+barkd+'_diff_1k.jpg',t+barkd+'_nor_gl_1k.jpg'); w=load_tex(t+twigd+'_diff_1k.jpg',t+twigd+'_nor_gl_1k.jpg',t+alpha); return b,w
def bake(parts,TX,view,x0,x1,y0,y1,W,H,ss=4,cut=.35,tint=(1,1,1)):
    """view 'top': x→right, z→down (card lies flat). 'side': x→right, y→up."""
    cv=Canvas(W,H,ss); sx,sy=W/(x1-x0),H/(y1-y0)
    for p,(T,NT) in zip(parts,TX):
        P,N=p['P'],p['N']
        if view=='top': S=np.stack([(P[:,0]-x0)*sx,(P[:,2]-y0)*sy,P[:,1]*sx],1); V=np.stack([N[:,0],-N[:,2],N[:,1]],1)
        else: S=np.stack([(P[:,0]-x0)*sx,(y1-P[:,1])*sy,P[:,2]*sx],1); V=np.stack([N[:,0],N[:,1],N[:,2]],1)
        cv.draw(S,p['UV'],V,p['F'],T,NT,cut=cut,C=np.tile(np.array(tint,np.float32),(len(P),1)))
    ao=cv.ao((3,9,24),.95); rgb,a,n,(aoo,)=cv.resolve((ao,)); return rgb,a,n,aoo
if __name__=='__main__':
    from PIL import Image
    T=Tree('fir_sapling_medium','fir_sapling_medium_a_LOD0','fir_sapling_medium_branches','fir_sapling_medium_twigs')
    TX=texset('fir_sapling_medium','fir_sapling_medium_branches','fir_sapling_medium_twigs','twigs_alpha.png')
    c=[k for k in range(T.n) if T.info[k,2]<.25 and T.info[k,3]>.6]; c.sort(key=lambda k:-T.info[k,3]); print(len(c))
    ims=[]
    for k in c[:24:2]:
        parts,b,t=T.branch(k); q=frame(parts,b,t); P=np.concatenate([p['P'] for p in q]); lo,hi=np.percentile(P,.2,axis=0),np.percentile(P,99.8,axis=0)
        print(k,np.round(lo,2),np.round(hi,2),len(q[1]['F'])); s=max(hi[0]-lo[0],2*max(abs(lo[2]),hi[2]))
        for v in ('top','side'):
            rgb,a,n,ao=bake(q,TX,v,-.05,2.6,-.66,.66,320,160,ss=3)
            ims.append(np.where(a[...,None]>.4,rgb*ao[...,None],.75))
    rows=[np.concatenate(ims[i:i+6],1) for i in range(0,len(ims)//6*6,6)]
    Image.fromarray((np.clip(np.concatenate(rows,0),0,1)*255).astype(np.uint8)).save(f'{TMP}/v.png')
