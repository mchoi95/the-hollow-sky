import numpy as np, math
from numba import njit
from PIL import Image
@njit(cache=True,fastmath=True)
def rast(P,F,N,C,W,H,img,zb):
    for f in range(len(F)):
        a,b,c=F[f]; x0,y0,z0=P[a];x1,y1,z1=P[b];x2,y2,z2=P[c]
        A=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0)
        if abs(A)<1e-9: continue
        for y in range(max(0,int(min(y0,y1,y2))),min(H-1,int(max(y0,y1,y2))+1)+1):
            for x in range(max(0,int(min(x0,x1,x2))),min(W-1,int(max(x0,x1,x2))+1)+1):
                px,py=x+.5,y+.5; w0=((x1-px)*(y2-py)-(x2-px)*(y1-py))/A; w1=((x2-px)*(y0-py)-(x0-px)*(y2-py))/A; w2=1-w0-w1
                if w0<0 or w1<0 or w2<0: continue
                z=w0*z0+w1*z1+w2*z2
                if z<zb[y,x]:
                    zb[y,x]=z
                    for k in range(3): img[y,x,k]=w0*N[a,k]+w1*N[b,k]+w2*N[c,k]; img[y,x,3+k]=w0*C[a,k]+w1*C[b,k]+w2*C[c,k]
def normals(v,f):
    n=np.zeros_like(v); fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); 
    for i in range(3): np.add.at(n,f[:,i],fn)
    return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
def view(v,f,yaw,pitch,cen,size,W=640,H=400,n=None,col=None,mirror=True):
    v=v.astype(float); 
    if n is None: n=normals(v,f)
    if col is None: col=np.full((len(v),3),.62)
    if mirror: m=np.array([-1,1,1.]); f=np.vstack([f,f[:,::-1]+len(v)]); v=np.vstack([v,v*m]); n=np.vstack([n,n*m]); col=np.vstack([col,col])
    cy,sy=math.cos(yaw),math.sin(yaw); cp,sp=math.cos(pitch),math.sin(pitch); fw=np.array([-sy*cp,-sp,-cy*cp]); rt=np.array([cy,0,-sy]); up=np.cross(rt,fw); up*=np.sign(up[1]+1e-9)
    d=v-np.array(cen); s=W/size; P=np.stack([W/2+d@rt*s,H/2-d@up*s,d@fw],1); img=np.zeros((H,W,6)); zb=np.full((H,W),1e9); rast(P,f.astype(np.int64),n,col,W,H,img,zb)
    N=img[...,:3]; N/=np.maximum(np.linalg.norm(N,axis=-1,keepdims=True),1e-6); L1=np.clip(N@(rt*.55+up*.65-fw*.55),0,1); L2=np.clip(N@(-rt*.8+up*.1-fw*.2),0,1); ri=(1-np.clip(N@-fw,0,1))**3; sh=.10+.85*L1+.22*L2+.25*ri; o=img[...,3:]*sh[...,None]; o[zb>1e8]=[.12,.13,.15]; return Image.fromarray((np.clip(o,0,1)**(1/2.0)*255).astype('u1'))
def sheet(items,out,cols=2):
    ims=[view(*a,**k) for a,k in items]; w,h=ims[0].size; S=Image.new('RGB',(w*cols,h*((len(ims)+cols-1)//cols)))
    for i,m in enumerate(ims): S.paste(m,((i%cols)*w,(i//cols)*h))
    S.save(out)
