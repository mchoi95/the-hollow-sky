"""Broken masonry: curtain walls with a walk, snapped towers, rubble."""
from shell import *
def steps_h(k,f,amp=.45,step=.9,L=None,course=.36):
    """height function broken in whole stones: flat ledges, sheer breaks. g.cuts lists where the wall needs double columns"""
    s=int(k.r.integers(1e6)); step=step*(1.8 if k.lod else 1)
    def g(u): i=int(np.floor(u/step+1e-6)); q=np.random.default_rng(s+(i+50)*7919).uniform(-1,.5); return max(.05,round((f((i+.5)*step)+q*amp)/course)*course)
    g.cuts=lambda x0,x1:[c for i in range(int(np.floor(x0/step)),int(np.ceil(x1/step))+1) for c in (i*step-.004,i*step+.012)]
    return g
def loose(k,p,s=.5,g=.12):
    """one big dressed stone lying as it fell"""
    sv=k.single; k.single=True; k.block(p,(s*k.r.uniform(1.1,1.6),s*k.r.uniform(.6,.85),s*k.r.uniform(.8,1.1)),'block',yaw=k.r.uniform(0,6.3),pitch=k.r.uniform(-.5,.5),roll=k.r.uniform(-.5,.5),ch=.05,jit=.04,g=g,minlod=.45); k.single=sv
def rubble(k,c,rx,rz,h,n=26,smin=.3,smax=.8,mound_=True,mat='stone'):
    if mound_:
        m=13 if not k.lod else 5; u=np.linspace(-1,1,m); X,Z=np.meshgrid(u,u); P=np.stack([c[0]+X*rx*1.1,0*X,c[2]+Z*rz*1.1],-1); e=np.clip(1-np.sqrt(X**2+Z**2)/1.05,0,1)**1.05; P[...,1]=c[1]-.3+h*e*(.8+.45*noise3(P.reshape(-1,3),.4,1).reshape(X.shape)); k.grid(mat,P,np.stack([P[...,0],P[...,2]],-1)/TILE[mat],flip=True,g=.1,aoff=.15)
    for i in range(n if not k.lod else n//4):
        a=k.r.uniform(0,6.3); d=np.sqrt(k.r.uniform(0,1)); e=max(0,1-d/1.05); s=k.r.uniform(smin,smax)*(1.2 if k.lod else 1); loose(k,(c[0]+np.cos(a)*d*rx,c[1]-.15+h*e*.92+s*.12,c[2]+np.sin(a)*d*rz),s)
def drum(k,R,H,jag=1.5,cut=None,th=1.0,seg=20,slits=3,foot=-2.5,seed=0,ys=(.45,),floor=True,g=.12):
    """round tower broken off at the top. cut(angle) lowers one side."""
    from tolven_town import slit
    rr=np.random.default_rng(seed+5); ph=rr.uniform(0,6.3,4); cut=cut or (lambda a:0.)
    f=lambda a:-(jag*(.5+.5*np.sin(a*2+ph[0]))+jag*.5*(.5+.5*np.sin(a*5+ph[1]))+.35*np.sign(np.sin(a*9+ph[2])))-cut(a)
    rows=[(R*1.08,foot),(R*1.07,0),(R*1.03,H*.3),(R*1.005,H*.62),(R,H)] if not k.lod else [(R*1.08,foot),(R*1.03,H*.3),(R,H)]; W=(0,0,.12,.5,1) if not k.lod else (0,.12,1)
    k.lathe(rows,seg,'stone',jag=lambda a,i:f(a)*W[i],g=g); ri=R-th; W2=(0,.35,1)
    k.lathe([(ri,-.1),(ri,H*.5),(ri,H)],seg,'stone',jag=lambda a,i:f(a)*W2[i],flipn=True,g=.05); k.lathe([(R,H),(ri,H)],seg,'stone',jag=lambda a,i:f(a),g=.3)
    if floor: k.lathe([(ri,.05),(0,.05)],seg,'cobble',smooth=False)
    if not k.lod:
        for y in ys: k.lathe([(R*1.055,y-.3),(R*1.055+.17,y-.14),(R*1.055+.15,y+.06),(R*1.035,y+.22)],seg,'block',g=.2)
        for i in range(slits): a=ph[3]+i*2*np.pi/slits; y=H*rr.uniform(.25,.5); (slit(k,a,R*1.035,y,1.3,.10) if H+f(a)>y+1.6 else None)
    n=seg if not k.lod else seg//2   # the break itself: whole pieces of wall, sheer-sided
    for i in range(n):
        a=(i+.5)*2*np.pi/n; hh=round(rr.uniform(-.2,1.9)/.36)*.36*(1 if rr.uniform()<.8 else 1.6); y=H+min(f(a-.12),f(a+.12))-.5
        if hh<=.1: continue
        k.push(((R-th/2)*np.cos(a),y,(R-th/2)*np.sin(a)),-a+np.pi/2); w=2*R*np.sin(np.pi/n)*1.0; k.beam((0,0,0),(0,hh+.5,0),w,th*.98,'stone',up=(0,0,1),ch=.05,jit=.03,skip='s',g=.12,minlod=0); k.pop()
    return f
def curtain(k,L,f,walk=5.6,th=2.0,parapet=True,foot=-2.5,amp=.45,broken=False,coll=True):
    """curtain module along x, centred, outside +z, walk on top. f(u): height of the masonry, u from -L/2"""
    h=steps_h(k,f,amp) if broken else f; r=k.r; cell=2.0
    mx=max(f(u) for u in np.linspace(-L/2,L/2,25)); k.wall((-L/2,th/2),(L/2,th/2),foot,mx,'stone',th=th,gable=lambda u:h(u-L/2)-foot,cell=cell,uadd=[c+L/2 for c in h.cuts(-L/2,L/2)] if broken else (),bump=.055,top=broken,back=True,ends=True,g=.08)
    if not broken: k.quad('cobble',[(-L/2,walk,th/2),(L/2,walk,th/2),(L/2,walk,-th/2),(-L/2,walk,-th/2)],n=(0,1,0),g=.25); k.floor((0,walk,-.2),(L,th-.4))
    m=int(round(L/1.05)) if not k.lod else 1; k.single=not k.lod
    for i in range(m):   # battered foot course
        x=-L/2+L*(i+.5)/m
        if f(x)>1.4: k.block((x,.02,th/2+.12),(L/m-.02,.62*r.uniform(.9,1.1) if m>1 else .62,.42),'block',ch=.07,jit=.03,g=.2,skip='s')
    if not k.lod:
        for i in range(int(L*.9)): 
            x=r.uniform(-L/2+.5,L/2-.5); y=r.uniform(.9,max(1.,f(x)-.8)); s=r.choice([1,-1]); w=r.uniform(.5,.95)
            if f(x)>2: k.block((x,y,s*(th/2-.05)),(w,r.uniform(.28,.42),.28),'block',ch=.04,jit=.03,g=.12,skip='s' if s>0 else 'e')
        if broken:   # snapped courses along the break
            for x in np.arange(-L/2+.3,L/2-.2,.55):
                if r.uniform()<.8: z=r.uniform(-.55,.55); k.block((x,h(x)+.05,z),(r.uniform(.45,.85),r.uniform(.28,.5),r.uniform(.6,.95)),'block',ch=.05,jit=.05,g=.25,roll=r.uniform(-.08,.08),yaw=r.uniform(-.12,.12))
    k.single=False
    if parapet and not broken:
        k.wall((-L/2,th/2+.06),(L/2,th/2+.06),walk-.35,walk+.95,'stone',th=.62,cell=2.4,bump=.03,back=True,top=True,ends=True,g=.15); n=int(round(L/1.92)); k.single=not k.lod
        for i in range(n):
            if r.uniform()<.22: continue
            hh=r.uniform(.45,1.0); k.block((-L/2+L*(i+.5)/n,walk+.95+hh/2-.05,th/2-.25),(1.10,hh+.1,.64),'block',ch=.06,jit=.03,g=.2,skip='b')
        k.single=False; k.cbox((0,walk+.7,th/2-.25),(L,1.4,.62))
        if not k.lod:   # drip course of corbels outside
            for i in range(int(L/1.2)): x=-L/2+L*(i+.5)/int(L/1.2); k.block((x,walk-.48,th/2+.10),(.32,.34,.34),'block',ch=.05,g=.25,skip='s')
    if coll:
        q=max(1,int(round(L/2.4))) if broken else 1
        for i in range(q):
            x=-L/2+L*(i+.5)/q; y=f(x)
            if y>.8: k.cbox((x,(min(y,walk-.05)+foot)/2,0),(L/q,min(y,walk-.05)-foot,th))
