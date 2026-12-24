"""Orthographic software rasteriser (numba) used to bake cards, tiles and impostors from real geometry.
Screen space: x right (px), y DOWN (px), z towards the viewer. Normals are in view space (x right, y up, z to viewer)."""
import numpy as np, numba as nb
from scipy import ndimage as ndi

@nb.njit(cache=True,fastmath=True)
def _ras(W,H,P,UV,N,C,F,FM,tex,ntex,cut,wrap,rgb,nrm,zb,al,aux,A,flip):
    nf=F.shape[0]; K,th,tw,_=tex.shape
    for f in range(nf):
        a,b,c=F[f,0],F[f,1],F[f,2]; m=FM[f]
        ax,ay,bx,by,cx,cy=P[a,0],P[a,1],P[b,0],P[b,1],P[c,0],P[c,1]
        ar=(bx-ax)*(cy-ay)-(by-ay)*(cx-ax)
        if abs(ar)<1e-12: continue
        x0=int(np.floor(min(ax,bx,cx)-0.5)); x1=int(np.ceil(max(ax,bx,cx)+0.5)); y0=int(np.floor(min(ay,by,cy)-0.5)); y1=int(np.ceil(max(ay,by,cy)+0.5))
        if not wrap:
            x0=max(x0,0);y0=max(y0,0);x1=min(x1,W-1);y1=min(y1,H-1)
        # tangent frame in view space (y up)
        e1x,e1y,e1z=bx-ax,-(by-ay),P[b,2]-P[a,2]; e2x,e2y,e2z=cx-ax,-(cy-ay),P[c,2]-P[a,2]
        du1,dv1=UV[b,0]-UV[a,0],UV[b,1]-UV[a,1]; du2,dv2=UV[c,0]-UV[a,0],UV[c,1]-UV[a,1]
        r=du1*dv2-du2*dv1; r=1.0/r if abs(r)>1e-14 else 0.0
        tx,ty,tz=(dv2*e1x-dv1*e2x)*r,(dv2*e1y-dv1*e2y)*r,(dv2*e1z-dv1*e2z)*r
        bix,biy,biz=(du1*e2x-du2*e1x)*r,(du1*e2y-du2*e1y)*r,(du1*e2z-du2*e1z)*r
        tl=np.sqrt(tx*tx+ty*ty+tz*tz)+1e-12; bl=np.sqrt(bix*bix+biy*biy+biz*biz)+1e-12
        tx/=tl;ty/=tl;tz/=tl;bix/=-bl;biy/=-bl;biz/=-bl   # glTF v is down, green is up
        for y in range(y0,y1+1):
            for x in range(x0,x1+1):
                px=x+0.5;py=y+0.5
                w0=((bx-px)*(cy-py)-(by-py)*(cx-px))/ar; w1=((cx-px)*(ay-py)-(cy-py)*(ax-px))/ar; w2=1-w0-w1
                if w0<0 or w1<0 or w2<0: continue
                z=w0*P[a,2]+w1*P[b,2]+w2*P[c,2]
                X=x%W;Y=y%H
                if z<=zb[Y,X]: continue
                u=w0*UV[a,0]+w1*UV[b,0]+w2*UV[c,0]; v=w0*UV[a,1]+w1*UV[b,1]+w2*UV[c,1]
                fx=(u-np.floor(u))*tw-0.5; fy=(v-np.floor(v))*th-0.5
                ix=int(np.floor(fx));iy=int(np.floor(fy));gx=fx-ix;gy=fy-iy
                i0=ix%tw;i1=(ix+1)%tw;j0=iy%th;j1=(iy+1)%th
                aa=((tex[m,j0,i0,3]*(1-gx)+tex[m,j0,i1,3]*gx)*(1-gy)+(tex[m,j1,i0,3]*(1-gx)+tex[m,j1,i1,3]*gx)*gy)/255.0
                if aa<cut: continue
                nx=w0*N[a,0]+w1*N[b,0]+w2*N[c,0];ny=w0*N[a,1]+w1*N[b,1]+w2*N[c,1];nz=w0*N[a,2]+w1*N[b,2]+w2*N[c,2]
                q=(ntex[m,j0,i0,0]/127.5-1); w=(ntex[m,j0,i0,1]/127.5-1); s=max(0.05,ntex[m,j0,i0,2]/127.5-1)
                nx,ny,nz=nx*s+tx*q+bix*w,ny*s+ty*q+biy*w,nz*s+tz*q+biz*w
                l=np.sqrt(nx*nx+ny*ny+nz*nz)+1e-9;nx/=l;ny/=l;nz/=l
                if flip and nz<0: nx=-nx;ny=-ny;nz=-nz
                zb[Y,X]=z;al[Y,X]=1.0
                for k in range(3):
                    t=(tex[m,j0,i0,k]*(1-gx)+tex[m,j0,i1,k]*gx)*(1-gy)+(tex[m,j1,i0,k]*(1-gx)+tex[m,j1,i1,k]*gx)*gy
                    rgb[Y,X,k]=t/255.0*(w0*C[a,k]+w1*C[b,k]+w2*C[c,k])
                nrm[Y,X,0]=nx;nrm[Y,X,1]=ny;nrm[Y,X,2]=nz
                aux[Y,X]=w0*A[a]+w1*A[b]+w2*A[c]

class Canvas:
    def __init__(s,W,H,ss=2):
        s.w,s.h,s.ss=W,H,ss; w,h=W*ss,H*ss
        s.rgb=np.zeros((h,w,3),np.float32);s.nrm=np.zeros((h,w,3),np.float32);s.nrm[...,2]=1
        s.z=np.full((h,w),-1e9,np.float32);s.a=np.zeros((h,w),np.float32);s.aux=np.ones((h,w),np.float32)
    def draw(s,P,UV,N,F,tex,ntex,C=None,FM=None,A=None,cut=0.5,wrap=False,flip=True):
        """P in output px units; tex (K,h,w,4) u8"""
        Q=np.asarray(P,np.float32).copy();Q[:,:2]*=s.ss;Q[:,2]*=s.ss
        n=len(Q)
        if C is None: C=np.ones((n,3),np.float32)
        if A is None: A=np.ones(n,np.float32)
        if FM is None: FM=np.zeros(len(F),np.int64)
        if tex.ndim==3: tex=tex[None]
        if ntex.ndim==3: ntex=ntex[None]
        _ras(s.w*s.ss,s.h*s.ss,Q,np.asarray(UV,np.float32),np.asarray(N,np.float32),np.asarray(C,np.float32),np.asarray(F,np.int64),np.asarray(FM,np.int64),tex,ntex,cut,wrap,s.rgb,s.nrm,s.z,s.a,s.aux,np.asarray(A,np.float32),flip)
    def ao(s,radii=(4,12,32),strength=0.9,wrap=False,empty=None):
        """screen-space cavity AO from the depth buffer at several radii (px, output units)"""
        z=s.z.copy(); m=s.a>0
        base=np.percentile(z[m],2) if m.any() else 0
        z[~m]=base if empty is None else empty
        o=np.zeros_like(z); mode='wrap' if wrap else 'nearest'
        for r in radii:
            g=ndi.gaussian_filter(z,r*s.ss,mode=mode); o+=np.clip((g-z)/(r*s.ss),0,1.5)
        return np.clip(1-strength*o/len(radii)*1.4,0.12,1)
    def resolve(s,extra=()):
        k=s.ss
        def dn(x): 
            h,w=x.shape[:2]; return x.reshape(h//k,k,w//k,k,*x.shape[2:]).mean((1,3))
        a=dn(s.a); w=np.maximum(a,1e-6)
        rgb=dn(s.rgb*s.a[...,None])/w[...,None]; n=dn(s.nrm*s.a[...,None])/w[...,None]; n/=np.linalg.norm(n,axis=-1,keepdims=True)+1e-9
        n[a<=0]=(0,0,1)
        ex=[dn(e*s.a)/w for e in extra]
        return rgb,a,n,ex

def dilate(img,a,thr=0.02,it=64):
    """push colour out into transparent texels (nearest) so mips do not go dark"""
    m=a<=thr
    if not m.any() or m.all(): return img
    idx=ndi.distance_transform_edt(m,return_distances=False,return_indices=True)
    return img[tuple(idx)]

def coverage_mips_scale(a,cut=0.5,levels=6):
    """alpha scale per mip preserving coverage at the cut-off"""
    c0=(a>cut).mean(); out=[1.0]; x=a.copy()
    for _ in range(levels):
        h,w=x.shape; x=x[:h//2*2,:w//2*2].reshape(h//2,2,w//2,2).mean((1,3))
        lo,hi=0.2,6.0
        for _ in range(20):
            mi=(lo+hi)/2
            if (np.clip(x*mi,0,1)>cut).mean()<c0: lo=mi
            else: hi=mi
        out.append(round(hi,3))
    return out

def load_tex(diff,nor=None,alpha=None,size=None):
    from PIL import Image
    d=Image.open(diff).convert('RGB')
    if size: d=d.resize((size,size),Image.LANCZOS)
    d=np.asarray(d); h,w=d.shape[:2]
    a=np.full((h,w,1),255,np.uint8)
    if alpha: a=np.asarray(Image.open(alpha).convert('L').resize((w,h),Image.LANCZOS))[...,None]
    n=np.full((h,w,3),(128,128,255),np.uint8)
    if nor: n=np.asarray(Image.open(nor).convert('RGB').resize((w,h),Image.LANCZOS))
    return np.concatenate([d,a],2),n
