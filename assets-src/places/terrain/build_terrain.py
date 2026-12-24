"""Assemble the 8 terrain layers: albedo.rgb + height in alpha, and normal.xy + roughness + AO. 1024 WebP each, plus terrain.json"""
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(__file__),'../lib'))
from paths import *; from raster import ndi
import numpy as np, json
from PIL import Image
SZ=1024; OUT=NAT+'/terrain'; os.makedirs(OUT,exist_ok=True)
lin=lambda s:np.where(s<=.04045,s/12.92,((s+.055)/1.055)**2.4); srgb=lambda l:np.where(l<=.0031308,l*12.92,1.055*np.clip(l,0,None)**(1/2.4)-.055)
LW=np.array([.2126,.7152,.0722])
def im(a,m,res='2k',gray=False):
    import glob
    x=np.asarray(Image.open(glob.glob(f'{DLT}/{a}/{m}_{res}.*')[0])).astype(np.float32)
    x=x/(65535. if x.max()>255 else 255.)
    if gray and x.ndim==3: x=x[...,0]
    if not gray and x.ndim==3: x=x[...,:3]
    k=x.shape[0]//SZ
    return x.reshape(SZ,k,SZ,k,*x.shape[2:]).mean((1,3)) if k>1 else x
def norm01(h,lo=1,hi=99.5): a,b=np.percentile(h,lo),np.percentile(h,hi); return np.clip((h-a)/(b-a),0,1)
def photo(a):
    n=im(a,'nor_gl')*2-1; return dict(rgb=lin(im(a,'Diffuse')),n=n,rough=im(a,'Rough',gray=True),ao=im(a,'AO',gray=True),h=norm01(im(a,'Displacement',gray=True)))
def baked(k):
    z=np.load(f'{TMP}/grass_{k}.npz'); return dict(rgb=lin(np.clip(z['rgb'],0,1)),n=z['n'].copy(),rough=np.full((SZ,SZ),.9,np.float32),ao=z['ao'],h=z['h'])
def wblur(x,s): return ndi.gaussian_filter(x,(s,s)+(0,)*(x.ndim-2),mode='wrap')
def finish(L,lum,con,sat=1.0,tint=None,flat=.6,flatr=90,occl=.55,nstr=1.0,rough=None):
    """flatten large blotches, set mean linear luminance and log-contrast, tint, fold some AO into colour"""
    c=np.maximum(L['rgb'],1e-4); big=wblur(c,flatr); c=c*(big.mean((0,1))/np.maximum(big,1e-4))**flat
    Y=(c*LW).sum(-1,keepdims=True); c=np.maximum(Y+(c-Y)*sat,1e-4)
    if tint is not None:
        t=np.array(tint,float); t/= (t*LW).sum(); m=c.mean((0,1)); m/= (m*LW).sum(); c=c*(t/m)
    c=c*(1-occl+occl*L['ao'][...,None])
    Y=(c*LW).sum(-1,keepdims=True); lg=np.log(np.maximum(Y,1e-4)); mu,sd=lg.mean(),lg.std(); tgt=(lg-mu)/sd*con
    tgt=np.where(tgt>0,np.tanh(tgt/1.6)*1.6,np.tanh(tgt/2.2)*2.2)
    c=c/Y*np.exp(tgt); c*=lum/(c*LW).sum(-1).mean()
    L['rgb']=np.clip(srgb(np.clip(c,0,1)),0,1)
    n=L['n'].astype(np.float32); n[...,:2]*=nstr; n/=np.linalg.norm(n,axis=-1,keepdims=True); L['n']=n
    if rough is not None: r=L['rough']; L['rough']=np.clip((r-r.mean())*rough[1]+rough[0],.05,1)
    return L
def snow():
    rng=np.random.default_rng(3); fx=np.fft.fftfreq(SZ)*SZ; X,Y=np.meshgrid(fx,fx)
    def aniso(f0,bw,ax,ay,seed):
        g=np.random.default_rng(seed).normal(size=(SZ,SZ)); k=np.hypot(X*ax,Y*ay); H=np.exp(-((k-f0)/bw)**2); o=np.fft.ifft2(np.fft.fft2(g)*H).real; return o/o.std()
    # wind-carved ripples: long across the wind, short along it; ridged and warped (all periodic)
    wx,wy=aniso(3,2,1,1,1)*16,aniso(3,2,1,1,2)*16; yy,xx=np.mgrid[0:SZ,0:SZ].astype(float)
    warp=lambda a:ndi.map_coordinates(a,[(yy+wy)%SZ,(xx+wx)%SZ],order=1,mode='wrap')
    r1=warp(aniso(8,3,1,3.0,4)); r2=warp(aniso(19,6,1,2.4,5)); r3=warp(aniso(42,14,1,2.0,7)); big=aniso(2.5,1.5,1,1.4,6)
    sharp=lambda r:np.where(r>0,np.tanh(r*1.1),np.tanh(r*.7)*.55)
    h=big*.8+sharp(r1)*1.0+sharp(r2)*.42*np.clip(.75-big*.35,.1,1.3)+sharp(r3)*.13*np.clip(.6+big*.4,0,1.3)
    fine=aniso(170,80,1,1,8)*.0035+aniso(330,120,1,1,9)*.003
    H=h*.075+fine
    amp=60.0; gx=(np.roll(H,-1,1)-np.roll(H,1,1))*amp/2; gy=(np.roll(H,-1,0)-np.roll(H,1,0))*amp/2
    n=np.stack([-gx,gy,np.ones_like(gx)],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True)
    cav=np.clip((wblur(h,14)-h)*.55,0,1)
    base=np.stack([.80-.10*cav,.835-.075*cav,.89-.035*cav],-1)*(1+np.clip(fine*3,-.03,.03))[...,None]
    sp=(np.random.default_rng(9).random((SZ,SZ))>.9985); 
    return dict(rgb=np.clip(base,0,.96),n=n,rough=np.clip(.62+.18*cav-sp*.4,.12,1),ao=np.clip(1-cav*.5,0,1),h=norm01(h))
QA={0:46,1:46,2:52,6:70}; QN={0:34,1:34,2:42,4:62,6:62}
def main():
    names=['meadow_grass','moor_grass','forest_floor','path_mud','cliff_rock','scree','snow','wet_pebbles']
    tile=[3.0,3.2,3.0,3.0,9.0,4.0,7.0,3.5]
    L=[]
    L.append(finish(baked('meadow'),.080,.50,flat=.85,flatr=70,sat=.9,tint=[.086,.092,.036],nstr=.8,rough=(.92,0)))
    L.append(finish(baked('moor'),.125,.50,flat=.8,flatr=70,sat=.95,tint=[.172,.130,.062],nstr=.8,rough=(.93,0)))
    L.append(finish(baked('forest'),.058,.50,flat=.8,flatr=80,sat=.72,tint=[.077,.057,.035],nstr=.9,rough=(.90,0)))
    L.append(finish(photo('brown_mud_03'),.085,.42,sat=.8,tint=[.105,.082,.058],nstr=1.,rough=(.74,.8)))
    c=photo('cliff_side'); L.append(finish(c,.150,.46,sat=.30,tint=[.150,.150,.147],flat=.5,nstr=1.25,occl=.8,rough=(.86,.6)))
    L.append(finish(photo('rocks_ground_01'),.155,.50,sat=.55,tint=[.158,.155,.146],nstr=1.,occl=.7,rough=(.88,.5)))
    L.append(snow())
    L[-1]['rgb']=np.clip(srgb(L[-1]['rgb']),0,1)
    L.append(finish(photo('ganges_river_pebbles'),.105,.52,sat=.75,tint=[.103,.106,.104],nstr=1.,occl=.7,rough=(.34,.9)))
    meta=[]
    for i,(nm,l) in enumerate(zip(names,L)):
        A=np.concatenate([l['rgb'],l['h'][...,None]],-1); B=np.stack([l['n'][...,0]*.5+.5,l['n'][...,1]*.5+.5,l['rough'],l['ao']],-1)
        # alpha 0 texels lose their colour in lossy WebP; keep height in 8..255 and use exact=True
        A[...,3]=.03+.97*A[...,3]; B[...,3]=np.clip(B[...,3],.03,1)
        a8=(np.clip(A,0,1)*255+.5).astype(np.uint8); b8=(np.clip(B,0,1)*255+.5).astype(np.uint8)
        fa,fb=f'{i}_{nm}_ah.webp',f'{i}_{nm}_nra.webp'
        Image.fromarray(a8,'RGBA').save(f'{OUT}/{fa}',quality=QA.get(i,60),method=6,alpha_quality=35,exact=True); Image.fromarray(b8,'RGBA').save(f'{OUT}/{fb}',quality=QN.get(i,52),method=6,alpha_quality=30,exact=True)
        ml=lin(l['rgb']).mean((0,1)); ms=srgb(ml)
        meta.append(dict(index=i,name=nm,albedo_height=fa,normal_rough_ao=fb,tile_m=tile[i],mean_linear=[round(float(x),4) for x in ml],mean_srgb_hex='#%02x%02x%02x'%tuple(int(x*255+.5) for x in ms),
             mean_rough=round(float(l['rough'].mean()),3),mean_height=round(float(A[...,3].mean()),3),kb=(os.path.getsize(f'{OUT}/{fa}')+os.path.getsize(f'{OUT}/{fb}'))//1024))
        np.savez(f'{TMP}/terr_{i}.npz',**{k:l[k].astype(np.float32) for k in ('rgb','n','rough','ao','h')})
    json.dump(dict(size=SZ,encoding=dict(albedo_height='rgb = sRGB albedo, a = height 0..1 (linear). Load with premultiplyAlpha none.',normal_rough_ao='rg = tangent normal xy (OpenGL, +Y up, x*2-1; z = sqrt(1-x2-y2)), b = roughness, a = ambient occlusion; all linear'),layers=meta),open(f'{OUT}/terrain.json','w'),indent=1)
    for m in meta: print(m['index'],m['name'],m['mean_srgb_hex'],m['mean_linear'],m['mean_rough'],m['kb'],'KB')
def sheet():
    from sheet_util import lit
    ims=[]
    for i in range(8):
        z=np.load(f'{TMP}/terr_{i}.npz'); t={k:np.tile(z[k],(2,2)+(1,)*(z[k].ndim-2)) for k in z}
        ims.append(lit(t,480)); 
    top=np.concatenate(ims[:4],1);bot=np.concatenate(ims[4:],1)
    Image.fromarray(np.concatenate([top,bot],0)).save(f'{SHEETS}/terrain_layers.jpg',quality=88)
if __name__=='__main__':
    main(); sheet()
