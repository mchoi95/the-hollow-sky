import numpy as np,sys;from PIL import Image
h=np.load(sys.argv[1]);dx=6144./h.shape[0];gy,gx=np.gradient(h,dx);n=np.stack([-gx,-gy,np.ones_like(h)],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True);s=np.clip(n@np.array([-.6,-.5,.62]),0,1)
c=np.stack([np.interp(h,[-60,10,110,121,200,420,650,900],[a[i] for a in ([20,22,30],[60,60,70],[40,70,90],[120,115,85],[95,105,65],[110,105,95],[190,190,195],[250,250,255])]) for i in range(3)],-1)
if len(sys.argv)>3: c[h<120.]=[60,90,120]
im=Image.fromarray((c*(.25+.95*s[...,None])).clip(0,255).astype('u1'));
if h.shape[0]>1024: im=im.resize((1024,1024),1)
im.save(sys.argv[2]);print('pct',np.percentile(h,[1,10,30,50,70,90,99]),h.max())
