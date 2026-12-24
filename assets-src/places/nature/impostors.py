"""8 yaw views x 8 trees, 256 px cells, one 2048 WebP pair. Rendered from the same LOD0 meshes so the swap does not pop."""
from trees import *
from raster import Canvas,dilate,ndi
from PIL import Image
KS=['spruce_a','spruce_b','spruce_c','pine_a','pine_b','birch_a','dead_a','burnt_a']; CE=256
def lt(n):
    a=np.asarray(Image.open(f'{TMP}/{n}_a.png').convert('RGBA')); b=np.asarray(Image.open(f'{TMP}/{n}_n.png').convert('RGB')); return a,b
def main():
    TX={'foliage':lt('foliage_conifer'),'bark':lt('bark'),'broad':lt('foliage_ground')}
    A=np.zeros((2048,2048,4),np.float32);N=np.zeros((2048,2048,3),np.float32);N[...]=(.5,.5,1); meta=[]
    for r_,k in enumerate(KS):
        m=SPEC[k](0); P=np.concatenate([p['P'] for p in m]); H=P[:,1].max(); R=np.percentile(np.hypot(P[:,0],P[:,2]),99.9); size=max(H*1.03,2*R*1.04); y0=-.012*size
        for v in range(8):
            a=v*np.pi/4; right=np.array([np.cos(a),0,-np.sin(a)]); fw=np.array([np.sin(a),0,np.cos(a)]); cv=Canvas(CE,CE,6); s=CE/size
            for p in m:
                S=np.stack([p['P']@right*s+CE/2,CE-(p['P'][:,1]-y0)*s,p['P']@fw*s],1); V=np.stack([p['N']@right,p['N'][:,1],p['N']@fw],1); ao=p['C'][:,0]; C=np.repeat((.34+.66*ao)[:,None],3,1)
                keep=p['P'][p['F']][:,:,1].max(1)>0; cv.draw(S,p['UV'],V,p['F'][keep],*TX[p['k']],C=C,A=ao,cut=.45,flip=p['k']=='bark')
            rgb,al,n,(ao,)=cv.resolve((cv.aux,)); a2=np.clip(al*1.25,0,1); e=np.minimum(np.minimum(np.mgrid[0:CE,0:CE][0],CE-1-np.mgrid[0:CE,0:CE][0]*0),255)
            rgb=dilate(rgb,al,.05); far=ndi.distance_transform_edt(al<.05)>8; n=dilate(n,al,.05); wt=ndi.gaussian_filter(al,1.2)+1e-3; n=n*.6+ndi.gaussian_filter(n*al[...,None],(1.2,1.2,0))/wt[...,None]*.4; n/=np.linalg.norm(n,axis=-1,keepdims=True)+1e-6; n[far]=(0,0,1)
            y,x=r_*CE,v*CE; A[y:y+CE,x:x+CE,:3]=rgb;A[y:y+CE,x:x+CE,3]=a2;N[y:y+CE,x:x+CE]=n*.5+.5
        meta.append(dict(tree=k,row=r_,size_m=round(float(size),3),ground_offset_m=round(float(y0),3),height_m=round(float(H),2),radius_m=round(float(R),2)))
    os.makedirs(NAT,exist_ok=True)
    Image.fromarray((np.clip(A,0,1)*255+.5).astype(np.uint8),'RGBA').save(f'{NAT}/impostors_a.webp',quality=80,method=6,alpha_quality=85,exact=True); Image.fromarray((np.clip(N,0,1)*255+.5).astype(np.uint8)).save(f'{NAT}/impostors_n.webp',quality=68,method=6)
    json.dump(dict(atlas_px=2048,cell_px=CE,views=8,albedo='impostors_a.webp',normal='impostors_n.webp',
      layout='row = tree, column = view v. The view is drawn from a camera standing at yaw v*45 deg, i.e. at direction (sin a, 0, cos a) from the trunk in the tree\'s own space. Quad is size_m x size_m, trunk centred, quad bottom at ground_offset_m.',
      normal_space='billboard view space: x right, y up, z towards the viewer. Ambient occlusion is already folded into the albedo.',trees=meta),open(f'{NAT}/impostors.json','w'),indent=1)
    bg=np.array([.6,.66,.74]); v=A[...,:3]*A[...,3:]+bg*(1-A[...,3:]); Image.fromarray((v**.85*255).astype(np.uint8)).resize((1400,1400),Image.LANCZOS).save(f'{SHEETS}/impostors.jpg',quality=85)
    print([os.path.getsize(f'{NAT}/impostors_{q}.webp')//1024 for q in 'an'])
main()
