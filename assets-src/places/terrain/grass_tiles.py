"""Bake two top-down tiling ground textures (green meadow, dry moor) from real Poly Haven grass geometry."""
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(__file__),'../lib'))
from paths import *; from gltfio import Gltf; from raster import *
import numpy as np
from PIL import Image
SZ=1024
def tex(a,al='Alpha'): 
    t=f'{DLM}/{a}/textures/'; return load_tex(t+f'{a}_diff_1k.jpg',t+f'{a}_nor_gl_1k.jpg',t+al+'.png')
def lib(a,pat):
    g=Gltf(f'{DLM}/{a}/{a}.gltf'); out=[]
    for i,n in enumerate(g.j['nodes']):
        if any(p in n['name'] for p in pat): out.append(list(g.prims(i))[0])
    return out
def scatter(cv,ps,T,NT,n,scale,tile,rng,tint,lay=0.0,dens=None,z0=0.0):
    for k in range(n):
        p=ps[rng.integers(len(ps))]; s=scale*rng.uniform(.75,1.3)*SZ/tile
        x,y=rng.uniform(0,SZ,2)
        if dens is not None and rng.random()>dens[int(y)%SZ,int(x)%SZ]: continue
        a=rng.uniform(0,6.283); ca,sa=np.cos(a),np.sin(a); t=lay*rng.uniform(.4,1.1); ct,st=np.cos(t),np.sin(t); b=rng.uniform(0,6.283)
        def rot(V):
            V=V@np.array([[ca,0,-sa],[0,1,0],[sa,0,ca]]).T           # spin round up
            V=V@np.array([[ct,-st,0],[st,ct,0],[0,0,1]]).T            # lay over
            c2,s2=np.cos(b),np.sin(b); return V@np.array([[c2,0,-s2],[0,1,0],[s2,0,c2]]).T
        P=rot(p['P'])*s; N=rot(p['N'])
        S=np.stack([P[:,0]+x,P[:,2]+y,P[:,1]+z0*s],1); NN=np.stack([N[:,0],-N[:,2],N[:,1]],1)
        c=tint(rng,x,y); h=np.clip(p['P'][:,1]/0.12,0,1)[:,None]
        C=c*(0.55+0.55*h)
        cv.draw(S,p['UV'],NN,p['F'],T,NT,C=C.astype(np.float32),wrap=True,cut=0.4)
def noise(rng,octs=((3,1),(6,.6),(12,.35))):
    o=np.zeros((SZ,SZ))
    for f,a in octs:
        g=rng.normal(size=(f,f)); g=np.tile(g,(3,3)); z=ndi.zoom(g,SZ/f,order=3)[SZ:2*SZ,SZ:2*SZ]; o+=a*z
    o-=o.min(); return o/o.max()
def bake(kind,seed):
    rng=np.random.default_rng(seed); cv=Canvas(SZ,SZ,2)
    g1,n1=tex('grass_medium_01'); g2,n2=tex('grass_medium_02'); gb,nb_=tex('grass_bermuda_01'); ms,mn=tex('moss_01')
    def gray(t,k): 
        t=t.copy().astype(np.float32); l=(t[...,:3]*[.3,.6,.1]).sum(-1,keepdims=True); t[...,:3]=np.clip(l*(1-k)*1.35+t[...,:3]*k,0,255); return t.astype(np.uint8)
    if kind=='moor': g1=gray(g1,.12); gb=gray(gb,.3)
    A=lib('grass_medium_01',['large','mid']); B=lib('grass_medium_02',['']); D=lib('grass_bermuda_01',['medium','flat']); DD=lib('grass_bermuda_01',['dead']); M=lib('moss_01',[''])
    nz=noise(rng); tile=2.6
    # soil base from a photo, darkened
    so=np.asarray(Image.open(f'{DLT}/forrest_ground_03/Diffuse_1k.jpg' if kind=='moor' else f'{DLT}/brown_mud_03/Diffuse_1k.jpg').convert('RGB').resize((SZ*2,SZ*2)))/255.
    cv.rgb[:]=so*(.55 if kind=='meadow' else .6); cv.a[:]=1; cv.z[:]=-6
    if kind=='meadow': cv.rgb[:]=cv.rgb.mean(-1,keepdims=True)*np.array([1.0,1.05,.5])
    if kind=='meadow':
        def ta(r,x,y): v=nz[int(y),int(x)]; k=r.uniform(.85,1.15); return np.array([.88+.5*v,1.02+.12*v,.62+.2*v])*k
        def tb(r,x,y): return np.array([1.0,1.05,.7])*r.uniform(.8,1.1)
        scatter(cv,M,ms,mn,4200,1.2,tile,rng,lambda r,x,y:np.array([.9,1.05,.6])*r.uniform(.7,1.),lay=.9)
        scatter(cv,D,gb,nb_,1900,1.35,tile,rng,tb,lay=.8)
        scatter(cv,A,g1,n1,1500,1.15,tile,rng,ta,lay=.75)
        scatter(cv,DD,gb,nb_,300,1.0,tile,rng,lambda r,x,y:np.array([1.2,1.1,.8]),lay=.9)
    else:
        def dry(r,x,y):
            v=nz[int(y),int(x)]; k=r.uniform(.8,1.2); return np.array([1.55+.25*v,1.22+.06*v,.74-.02*v])*k
        scatter(cv,M,ms,mn,1500,1.2,tile,rng,lambda r,x,y:np.array([1.1,.85,.6])*r.uniform(.6,1.),lay=.9)
        scatter(cv,A,g1,n1,1500,1.35,tile,rng,dry,lay=1.05)
        scatter(cv,B,g2,n2,900,.32,tile,rng,lambda r,x,y:np.array([1.05,.86,.62])*r.uniform(.65,1.05),lay=1.25,z0=.12)
        # heather flecks: tiny dusky sprigs
        scatter(cv,M,ms,mn,1100,1.25,tile,rng,lambda r,x,y:np.array([1.5,.78,1.35])*r.uniform(.5,1.),lay=.7,dens=np.clip((nz-.45)*4,0,1),z0=.05)
    if kind=='forest':
        cv.__init__(SZ,SZ,2); so=np.asarray(Image.open(f'{DLT}/forrest_ground_03/Diffuse_2k.jpg').convert('RGB'))/255.
        nn=np.asarray(Image.open(f'{DLT}/forrest_ground_03/nor_gl_2k.jpg').convert('RGB'))/127.5-1
        dd=np.asarray(Image.open(f'{DLT}/forrest_ground_03/Displacement_2k.png')).astype(np.float32); dd=dd[...,0] if dd.ndim==3 else dd; dd=(dd-dd.min())/(dd.max()-dd.min())
        cv.rgb[:]=so*np.array([.62,.54,.46]); cv.a[:]=1; cv.nrm[:]=nn; cv.z[:]=dd*14-14
        tw,tn=load_tex(f'{DLM}/fir_tree_01/textures/fir_tree_01_twig_diff_1k.jpg',f'{DLM}/fir_tree_01/textures/fir_tree_01_twig_nor_gl_1k.jpg',f'{DLM}/fir_tree_01/textures/twig_alpha.png')
        mk=np.clip((nz-.42)*5,0,1)
        scatter(cv,M,ms,mn,5200,1.15,tile,rng,lambda r,x,y:np.array([.95,1.05,.55])*r.uniform(.6,1.05),lay=.8,dens=mk)
        scatter(cv,A,g1,n1,130,.8,tile,rng,lambda r,x,y:np.array([.9,1.,.6]),lay=.8,dens=mk)
        # fallen fir sprays, browned
        def quad(u0,v0,u1,v1,s):
            w,h=(u1-u0)*s,(v1-v0)*s; g=np.linspace(0,1,4)
            P=np.array([[(a-.5)*w,.004+.012*np.sin(b*3),(b-.5)*h] for b in g for a in g],np.float32); UV=np.array([[u0+a*(u1-u0),v0+b*(v1-v0)] for b in g for a in g],np.float32)
            F=np.array([[i*4+k,i*4+k+1,i*4+k+4] for i in range(3) for k in range(3)]+[[i*4+k+1,i*4+k+5,i*4+k+4] for i in range(3) for k in range(3)])
            return dict(P=P,N=np.tile([0,1,0],(16,1)).astype(np.float32),UV=UV,F=F)
        tq=[quad(.38,.40,.60,.80,.7),quad(.62,.45,.84,.85,.7),quad(.62,.0,.84,.35,.7)]
        tb=tw.copy().astype(np.float32); l=tb[...,:3].mean(-1,keepdims=True); tb[...,:3]=np.clip(l*np.array([1.5,1.02,.62]),0,255); tb=tb.astype(np.uint8)
        scatter(cv,tq,tb,tn,520,.62,tile,rng,lambda r,x,y:np.array([1.25,1.05,.9])*r.uniform(.8,1.5),lay=.25)
        scatter(cv,tq,tw,tn,26,.7,tile,rng,lambda r,x,y:np.array([1.,1.,.8])*r.uniform(.6,1.),lay=.12)
    ao=cv.ao((3,10,26),1.0,wrap=True,empty=0)
    rgb,a,n,(aoo,z)=cv.resolve((ao,cv.z))
    lo,hi=np.percentile(z,1),np.percentile(z,99.5); h=np.clip((z-lo)/(hi-lo),0,1)
    np.savez_compressed(f'{TMP}/grass_{kind}.npz',rgb=rgb.astype(np.float32),n=n.astype(np.float32),ao=aoo.astype(np.float32),h=h.astype(np.float32))
    Image.fromarray((np.clip(rgb*aoo[...,None],0,1)*255).astype(np.uint8)).save(f'{TMP}/grass_{kind}.jpg',quality=92)
if __name__=='__main__':
    for k in sys.argv[1:]: bake(k,dict(meadow=7,moor=11,forest=5)[k])
