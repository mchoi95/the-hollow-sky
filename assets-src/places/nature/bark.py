"""Bark strip atlas 2560x512: spruce, pine, birch, dead (silvered), burnt. Each 512 px column wraps round the trunk once; v tiles."""
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(__file__),'../lib'))
from paths import *; import numpy as np, json
from PIL import Image
from scipy import ndimage as ndi
PAD=14; CW=512; H=512; COLS=['spruce','pine','birch','dead','burnt']
def rd(a,m,box=None):
    im=Image.open(f'{DLT}/{a}/{m}_1k.jpg').convert('RGB')
    if box: im=im.crop(box)
    return im
def col(a,fn,box=None,rep=1,nstr=1.):
    out=[]
    for m in ('Diffuse','nor_gl','Rough','AO'):
        im=rd(a,m,box); w=CW-2*PAD
        im=im.resize((w//rep,H//rep),Image.LANCZOS) ; x=np.asarray(im).astype(np.float32)/255; x=np.tile(x,(rep+1,rep+1,1))[:H,:w]
        out.append(np.concatenate([x[:,-PAD:],x,x[:,:PAD]],1))
    d,n,r,ao=out; big=ndi.gaussian_filter(d,(60,60,0),mode='wrap'); d=np.clip(d*(big.mean((0,1))/big)**.7,0,1); d=np.clip(fn(d),0,1)*(.45+.55*ao)
    n=n*2-1; n[...,:2]*=nstr; n/=np.linalg.norm(n,axis=-1,keepdims=True); return d,n,r[...,0],ao[...,0]
def L(d): return (d*[.3,.6,.1]).sum(-1,keepdims=True)
def birch(d):
    l=L(d); l=(l-l.mean())/l.std(); v=np.clip(.62+.085*l,.05,.82); yy,xx=np.mgrid[0:H,0:CW]; rng=np.random.default_rng(2); NZ=ndi.gaussian_filter(rng.normal(size=(H,CW)),(2.5,6),mode='wrap'); NZ/=NZ.std()
    out=v*np.array([1.,.965,.90])
    for _ in range(150):   # dark lenticels
        y,x=rng.uniform(0,H),rng.uniform(PAD,CW-PAD); w,h=rng.uniform(5,34),rng.uniform(.8,2.6); s=rng.uniform(.35,.9)
        dx=np.abs((xx-x+(CW-2*PAD)/2)%(CW-2*PAD)-(CW-2*PAD)/2); dy=(yy-y+H/2)%H-H/2; m=np.exp(-((dx/w)**4+(dy/h)**2))*s; out=out*(1-m[...,None])+np.array([.12,.10,.09])*m[...,None]
    for _ in range(9):     # black diamond scars
        y,x=rng.uniform(0,H),rng.uniform(PAD,CW-PAD); w,h=rng.uniform(16,42),rng.uniform(10,26); dx=np.abs((xx-x+(CW-2*PAD)/2)%(CW-2*PAD)-(CW-2*PAD)/2); dy=(yy-y+H/2)%H-H/2
        m=np.clip(1.25-np.hypot(dx/w,(dy+.35*np.abs(dx)*h/w)/h)*1.15+NZ*.55,0,1); out=out*(1-m[...,None])+np.array([.06,.055,.05])*m[...,None]
    return out
if __name__=='__main__':
    cs=[col('bark_platanus',lambda d:(L(d)+(d-L(d))*.55)*np.array([1.15,1.12,1.10])),
        col('pine_bark',lambda d:(L(d)+(d-L(d))*.72)*np.array([1.22,1.12,1.05])),
        col('palm_tree_bark',birch,nstr=.8),
        col('chinese_cedar_bark',lambda d:np.clip((L(d)-L(d).mean())*1.5+.36,.05,.8)*np.array([1.,.965,.91]),nstr=1.2),
        col('pine_bark',lambda d:np.clip((L(d)-L(d).mean())*.55+.055,.012,.22)*np.array([1.,.97,.95]),nstr=1.4)]
    D,N,Rg,A=[np.concatenate([c[i] for c in cs],1) for i in range(4)]
    Rg=np.clip(Rg,.55,1); Rg[:,4*CW:]=.62+.3*A[:,4*CW:]
    os.makedirs(TMP,exist_ok=True)
    Image.fromarray((np.clip(D,0,1)*255+.5).astype(np.uint8)).save(f'{TMP}/bark_a.webp',quality=74,method=6); Image.fromarray((np.clip(N*.5+.5,0,1)*255+.5).astype(np.uint8)).save(f'{TMP}/bark_n.webp',quality=70,method=6)
    Image.fromarray((D*255).astype(np.uint8)).save(f'{TMP}/bark_a.png'); Image.fromarray(((N*.5+.5)*255).astype(np.uint8)).save(f'{TMP}/bark_n.png')
    print(D.shape,os.path.getsize(f'{TMP}/bark_a.webp')//1024,os.path.getsize(f'{TMP}/bark_n.webp')//1024)
