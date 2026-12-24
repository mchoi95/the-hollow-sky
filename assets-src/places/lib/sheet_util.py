import numpy as np
from PIL import Image
lin=lambda s:np.where(s<=.04045,s/12.92,((s+.055)/1.055)**2.4); srgb=lambda l:np.where(l<=.0031308,l*12.92,1.055*np.clip(l,0,None)**(1/2.4)-.055)
def lit(t,size,sun=(-.55,.5,.67),expo=.95):
    """simple sun + sky lighting of a flat material tile"""
    s=np.array(sun);s/=np.linalg.norm(s); v=np.array([0,0,1.]); h=(s+v)/np.linalg.norm(s+v); n=t['n']
    nl=np.clip((n*s).sum(-1),0,1);nh=np.clip((n*h).sum(-1),0,1); r=np.clip(t['rough'],.08,1); a=r**4
    D=a/(np.pi*((nh**2)*(a-1)+1)**2); sp=.04*D/4
    sky=np.array([.55,.65,.85])*(.5+.5*n[...,1:2]*.4); c=lin(t['rgb'])*(nl[...,None]*np.array([2.6,2.35,2.0])+sky*t['ao'][...,None]*.8)+sp[...,None]*nl[...,None]*2.5
    c=c*expo; c=c*(2.51*c+.03)/(c*(2.43*c+.59)+.14)
    im=Image.fromarray((np.clip(srgb(np.clip(c,0,1)),0,1)*255).astype(np.uint8)); return np.asarray(im.resize((size,size),Image.LANCZOS))
