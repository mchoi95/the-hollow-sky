"""Conifer card atlas 1024x1024: boughs composed from real extracted Poly Haven fir / pine branches."""
from branches import *
from PIL import Image
import json
CELL=dict(fir_a=(0,0,512,256),fir_b=(512,0,512,256),fir_side=(0,256,512,256),fir_leader=(512,256,256,256),snag=(768,256,256,256),
          pine_a=(0,512,512,320),pine_b=(512,512,512,320),pine_side=(0,832,512,192),pine_tip=(512,832,192,192),fir_small=(704,832,320,192))
AT=1024
def ry(a): c,s=np.cos(a),np.sin(a); return np.array([[c,0,-s],[0,1,0],[s,0,c]])
def rz(a): c,s=np.cos(a),np.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def rx(a): c,s=np.cos(a),np.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def xf(parts,R,s=1,t=(0,0,0)): return [dict(P=p['P']@R.T*s+np.array(t,np.float32),N=p['N']@R.T,UV=p['UV'],F=p['F']) for p in parts]
def fixtex(TX,thr=128):
    """fill colour under transparent texels so edge texels never go black"""
    out=[]
    for d,n in TX:
        m=(d[...,3]<thr)|((d[...,:3].astype(int).sum(-1)<40)); 
        if m.any() and not m.all():
            i=ndi.distance_transform_edt(m,return_distances=False,return_indices=True); d=d.copy(); d[...,:3]=d[...,:3][tuple(i)]
        out.append((d,n))
    return out
class Atlas:
    def __init__(s,W=AT,H=AT): s.rgb=np.zeros((H,W,3),np.float32); s.a=np.zeros((H,W),np.float32); s.n=np.zeros((H,W,3),np.float32); s.n[...,2]=1; s.ao=np.ones((H,W),np.float32)
    def put(s,cell,r,grade=None,cutmin=0):
        rgb,a,n,ao=r; x,y,w,h=cell
        # calm the needle-level normal noise: mostly the bough's broad form, some needle detail
        wt=ndi.gaussian_filter(a,2.5)+1e-3; sm=ndi.gaussian_filter(n*a[...,None],(2.5,2.5,0))/wt[...,None]; n=n*.35+sm*.65; n[...,2]=np.maximum(n[...,2],.25); n/=np.linalg.norm(n,axis=-1,keepdims=True)
        # feather anything that still touches the cell border so no card shows a straight cut edge
        yy,xx=np.mgrid[0:h,0:w]; e=np.minimum(np.minimum(yy,h-1-yy),w-1-xx); a=a*np.clip(e/5.,0,1)
        far=ndi.distance_transform_edt(a<.05)>6;  rgb=dilate(rgb,a,.05); 
        if grade: rgb=grade(rgb)
        s.rgb[y:y+h,x:x+w]=rgb*(.35+.65*dilate(ao[...,None],a,.05)); s.a[y:y+h,x:x+w]=a; nn=dilate(n,a,.05); nn[far]=(0,0,1); s.n[y:y+h,x:x+w]=nn; s.ao[y:y+h,x:x+w]=ao
    def save(s,name,q=82,ql=82,gain=1.0,rough=.75):
        a=np.clip((s.a-.5)*gain+.5,0,1)
        A=np.concatenate([np.clip(s.rgb,0,1),a[...,None]],-1); n=s.n
        N=np.stack([n[...,0]*.5+.5,n[...,1]*.5+.5,np.clip(n[...,2],0,1)*.5+.5],-1)
        Image.fromarray((A*255+.5).astype(np.uint8),'RGBA').save(f'{TMP}/{name}_a.webp',quality=q,method=6,alpha_quality=90,exact=True)
        Image.fromarray((np.clip(N,0,1)*255+.5).astype(np.uint8)).save(f'{TMP}/{name}_n.webp',quality=ql,method=6)
        Image.fromarray((A*255+.5).astype(np.uint8),'RGBA').save(f'{TMP}/{name}_a.png'); Image.fromarray((N*255+.5).astype(np.uint8)).save(f'{TMP}/{name}_n.png')
        print(name,os.path.getsize(f'{TMP}/{name}_a.webp')//1024,os.path.getsize(f'{TMP}/{name}_n.webp')//1024,'KB'); return A,N
def hue(rgb,mul,sat=1.0,gamma=1.0):
    l=(rgb*[.3,.6,.1]).sum(-1,keepdims=True); return np.clip((l+(rgb-l)*sat)*np.array(mul),0,1)**gamma
def main():
    at=Atlas(); rng=np.random.default_rng(4)
    a='fir_sapling_medium'; T=Tree(a,a+'_a_LOD0',a+'_branches',a+'_twigs'); TX=fixtex(texset(a,a+'_branches',a+'_twigs','twigs_alpha.png'))
    B={}
    for k in (36,47,7,33,2,11,0,20,49,5):
        p,b,t=T.branch(k); q=frame(p,b,t); L=max(np.percentile(x['P'][:,0],99.5) for x in q); B[k]=(q,L)
    def bough(spec):
        """spec: (k, start 0..1 along the bough, yaw, length 0..1, roll, lift)"""
        P,TT=[],[]
        for k,x0,yaw,ln,roll,lift in spec:
            q,L=B[k]; q=xf(q,ry(yaw)@rx(roll),ln/L,(x0,lift,0)); P+=q; TT+=TX
        return P,TT
    g=lambda r:hue(r,(.64,.80,.72),.62)
    A=[(36,0,0,1.0,0,.0),(7,.22,.42,.62,.2,-.02),(33,.20,-.44,.60,-.2,-.02),(47,.38,.55,.46,.1,-.01),(2,.38,-.55,.46,0,-.01),(11,.55,.5,.36,0,0),(0,.56,-.5,.36,0,0),(20,.08,.75,.40,0,-.03),(49,.06,-.78,.38,0,-.03),(47,.05,.25,.8,0,-.04),(11,.05,-.22,.8,0,-.04)]
    C=[(33,0,0,1.0,0,.0),(11,.18,.5,.60,.2,-.02),(36,.24,-.40,.62,-.2,-.02),(0,.42,.6,.42,.1,-.01),(47,.36,-.62,.44,0,-.01),(7,.60,.45,.34,0,0),(36,.58,-.5,.36,0,0),(5,.05,.82,.36,0,-.03),(2,.10,-.80,.36,0,-.03),(7,.06,.2,.82,0,-.04),(20,.02,-.26,.76,0,-.04)]
    for nm,sp in (('fir_a',A),('fir_b',C)):
        P,TT=bough(sp); x,y,w,h=CELL[nm]; at.put(CELL[nm],bake(P,TT,'top',-.01,1.05,-.32,.32,w,h,ss=4,cut=.3),g)
    # side: a bough with hanging twigs (spruce curtain)
    P,TT=[],[]
    for i,(k,x0,pitch,ln) in enumerate([(5,0,.06,1.),(33,0,.0,.96),(7,.02,-.05,.9)]+[([36,47,11,2,0,7][i%6],.10+.8*i/15+rng.uniform(-.02,.02),-rng.uniform(.75,1.35),rng.uniform(.24,.42)*(1-.35*i/15)) for i in range(16)]):
        q,L=B[k]; q=xf(q,ry(rng.uniform(-.5,.5) if i>2 else 0)@rz(pitch)@rx(rng.uniform(0,6.3)),ln/L,(x0,0,0)); P+=q; TT+=TX
    x,y,w,h=CELL['fir_side']; at.put(CELL['fir_side'],bake(P,TT,'side',-.01,1.05,-.40,.24,w,h,ss=4,cut=.3),g)
    # leader: vertical shoot with whorls of short up-swept boughs
    P,TT=[],[]
    for i in range(34):
        f=i/33; k=[36,47,7,33,2,11,0][i%7]; q,L=B[k]; ln=(.42*(1-f)**.8+.07); yaw=i*2.4
        P+=xf(q,ry(yaw)@rz(.25+.75*f),ln/L,(0,f*.86,0)); TT+=TX
    q,L=B[41] if 41 in B else B[2]; P+=xf(q,rz(1.57),.34/L,(0,.66,0)); TT+=TX
    at.put(CELL['fir_leader'],bake(P,TT,'side',-.5,.5,-.02,1.0,256,256,ss=4,cut=.3),g)
    # small dense spray for saplings and crown tops
    sp=[(47,0,0,1.0,0,0),(11,.05,.45,.75,0,0),(36,.05,-.45,.75,0,0),(2,.3,.5,.55,0,0),(7,.3,-.5,.55,0,0),(0,0,.2,.9,0,0),(33,0,-.2,.9,0,0)]
    P,TT=bough(sp); at.put(CELL['fir_small'],bake(P,TT,'top',-.01,1.06,-.40,.40,320,192,ss=4,cut=.3),g)
    # dead snags
    a='fir_tree_01'; gl=Gltf(f'{DLM}/{a}/{a}.gltf'); d=[p for p in gl.prims(a+'_a_LOD0') if 'dead' in p['mat']][0]; n,L=comps(d['P'],d['F'])
    im=d['m']['pbrMetallicRoughness']['baseColorTexture']; tex=load_tex(gl.image(im),gl.image(d['m']['normalTexture'])); print('snag tex',gl.image(im))
    P,TT=[],[]; r=np.hypot(d['P'][:,0],d['P'][:,2]); ks=sorted(range(n),key=lambda k:-(r[L==k].max()-r[L==k].min()))[:10]
    for i,k in enumerate(ks[:7]):
        m=L==k; f=d['F'][m[d['F']].all(1)]; u,ii=np.unique(f,return_inverse=True); q=dict(P=d['P'][u],N=d['N'][u],UV=d['UV'][u],F=ii.reshape(-1,3)); rr=r[u]; b,t=q['P'][rr.argmin()],q['P'][rr.argmax()]
        q=frame([q],b,t,fit=False); mx=q[0]['P'][:,0].max(); P+=xf(q,rz(rng.uniform(-.25,.25))@rx(rng.uniform(0,6)),(.95-.05*i)/mx,(0,(i-3)*.11,0)); TT.append(tex)
    at.put(CELL['snag'],bake(P,TT,'side',-.01,1.0,-.5,.5,256,256,ss=4),lambda r:hue(r,(.8,.8,.82),.5))
    # pine
    a='pine_tree_01'; T=Tree(a,a+'_a_LOD0',a+'_bark',a+'_twig'); TX=fixtex(texset(a,a+'_bark',a+'_twig','twig_alpha.png')); B.clear()
    for k in (243,193,233,235,92,230,207):
        p,b,t=T.branch(k,tol=.12,maxd=.8); q=frame(p,b,t); L=max(np.percentile(x['P'][:,0],99.5) for x in q); B[k]=(q,L)
    g=lambda r:hue(r,(.80,1.0,.84),.72)
    A=[(243,0,0,1.,0,0),(230,.12,.35,.72,0,-.02),(193,.15,-.30,.72,0,-.02),(207,.3,.7,.5,0,0),(207,.28,-.7,.5,0,0)]
    C=[(92,0,.05,1.,0,0),(233,.05,-.35,.8,0,-.02),(235,.1,.5,.62,0,-.02),(230,.3,-.6,.52,0,0),(207,.35,.05,.62,0,.02)]
    for nm,sp in (('pine_a',A),('pine_b',C)):
        P,TT=bough(sp); x,y,w,h=CELL[nm]; at.put(CELL[nm],bake(P,TT,'top',-.01,1.08,-.46,.46,w,h,ss=4,cut=.3),g)
    P,TT=bough([(193,0,0,1.,0,0),(243,0,.1,.95,0,.02),(233,.15,-.2,.8,0,.03)]); at.put(CELL['pine_side'],bake(P,TT,'side',-.01,1.06,-.24,.30,512,192,ss=4,cut=.3),g)
    P,TT=[],[]
    for i in range(12):
        f=i/11; k=(243,193,230,207)[i%4]; q,L=B[k]; P+=xf(q,ry(i*2.4)@rz(.35+.8*f),(.55*(1-f)+.2)/L,(0,f*.6,0)); TT+=TX
    at.put(CELL['pine_tip'],bake(P,TT,'side',-.5,.5,-.02,.98,192,192,ss=4,cut=.3),g)
    A,N=at.save('foliage_conifer',q=80,ql=80,gain=1.25)
    bg=np.array([.62,.68,.76]); v=A[...,:3]*A[...,3:]+bg*(1-A[...,3:]); Image.fromarray((np.concatenate([v,N],1)*255).astype(np.uint8)).save(f'{TMP}/v.png')
    json.dump({k:[c/AT for c in v] for k,v in CELL.items()},open(f'{TMP}/foliage_conifer.json','w'))
if __name__=='__main__': main()
