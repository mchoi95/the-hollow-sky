"""Where the other bells hang: the Drowned Spire, Highwarden's frame on Hallowtooth, the Blue Bell's cradle and its ice."""
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../lib'))
from out import *; from ruin import *
RC=[[(.258+.25*i,.262),(.492+.25*i,.262),(.492+.25*i,.022),(.258+.25*i,.022)] for i in (0,1)]
STORY=lambda i:[[.015+.25*i,.487],[.236+.25*i,.487],[.236+.25*i,.014],[.015+.25*i,.014]]   # the four picture panels, upright, 1 : 2.1
def shaft(k,x,z,y0,y1,w,g=.15,ys=(-1.6,-.7,0,.6,1.2,1.9)):
    """squared pier cut into courses near the water so the weed line has somewhere to sit"""
    c=[y0]+[y for y in ys if y0+.3<y<y1-.3]*(k.lod==0)+[y1]
    for a,b in zip(c[:-1],c[1:]): k.beam((x,a,z),(x,b,z),w*k.r.uniform(.99,1.015),w*k.r.uniform(.99,1.015),'block',up=(0,0,1),ch=.05,g=g,minlod=.05,skip='s' if b==y1 else 'se')
    if len(c)>2: k.beam((x,c[1]-.2,z),(x,y1-.1,z),w-.08,w-.08,'block',up=(0,0,1),ch=0,g=.6,skip='se')
def weedhang(k,p,n=3,L=.8):
    """rags of weed left by the lake"""
    if k.lod: return
    for i in range(n):
        a=k.r.uniform(0,6.3); q=np.asarray(p,float)+V(k.r.uniform(-.3,.3),0,k.r.uniform(-.3,.3)); w=V(np.cos(a),0,np.sin(a))*k.r.uniform(.04,.10); l=L*k.r.uniform(.5,1.2); d=V(k.r.uniform(-.12,.12),-l,k.r.uniform(-.12,.12)); k.quad('thatch',[q+d-w*.2,q+d+w*.2,q+w,q-w],two=True,uv=[[0,l],[.1,l],[.12,0],[0,0]],g=.95)
def flute(k,x,z,y0,y1,r,seg=8,wob=.18,tip=.62):
    """one frozen fall of water: hangs from y1, swells where it freezes, spreads on what it lands on"""
    n=7; t=np.array([0,.07,.25,.45,.65,.85,1.]); w=lambda:k.r.uniform(-wob,wob)*r; k.tube([(x+w()*(0<q<n-1),y1+(y0-y1)*t[q],z+w()*(0<q<n-1)) for q in range(n)],[r*f*k.r.uniform(.9,1.12) for f in (tip,.80,.95,.80,.86,1.05,1.55)],'ice',seg,cap=False,minlod=0,g=0)
def shard(k,p,r,h,pitch=0,roll=0,yaw=0):
    """flat-faced splinter of old ice"""
    k.push(p,yaw,pitch,roll); q=6 if not k.lod else 4; e=k.r.uniform(.7,.86); k.lathe([(r,-.5),(r*1.04,h*.15),(r*.82,h*e),(0,h)],q,'ice',smooth=False,g=0,uvw=None); k.pop()
def spire_tower(k):
    """y=0 is the lake. The belfry windows are half drowned, the bell hangs just under the surface between them"""
    W=7.0; F=-14.; H=6.2; o=(-3.6,2.7); hw=.62; hx=1.05
    for i in range(4):
        with face(k,rot(i*np.pi/2)@V(0,0,W/2),i*np.pi/2):
            Y=-4.4; hs=[(s*hx-hw+W/2,o[0]-Y,s*hx+hw+W/2,o[1]-Y) for s in (-1,1)]; k.wall((-W/2,0),(W/2,0),F,Y,'stone',th=1.0,cell=3.5,cellv=5,g=.6); k.wall((-W/2,0),(W/2,0),Y,H,'stone',th=1.0,holes=hs,cell=1.5,cellv=1.0,bump=.07,back=True,g=.06)
            for s in (-1,1):
                k.push((s*hx,0,0)); R=hw+.02; [k.beam((q*(R+.12),o[0],-.22),(q*(R+.12),1.75,-.22),.26,.62,'block',up=(0,0,1),ch=.03,skip='bse',minlod=.05) for q in (-1,1)]
                n=6 if not k.lod else 3; f=lambda a,oo:V(-np.cos(a)*(R+oo),1.75+np.sin(a)*(R*1.55+oo),-.22)
                for q in range(n): p0,p1=f(np.pi*q/n,.12),f(np.pi*(q+1)/n,.12); k.beam(p0,p1,.62,.28,'block',up=nz((p0+p1)/2-V(0,1.5,-.22)),ch=.03,skip='se',minlod=.05)
                for q in (-1,1):   # solid spandrels close the square hole above the pointed head
                    pts=[V(q*np.cos(x)*R,1.75+np.sin(x)*R*1.55,-.12) for x in np.linspace(0,np.pi/2,5)]; c=V(q*hw,o[1]+.1,-.12)
                    for p0,p1 in zip(pts[:-1],pts[1:]): k.tri('stone',[c,p1,p0] if q>0 else [c,p0,p1])
                k.pop()
            for y,d in ((3.45,.30),(5.75,.42)): k.beam((-W/2-.12,y,.06),(W/2+.12,y,.06),d,d*.9,'block',ch=.06,g=.25,minlod=.05)
            k.quad('carving',[(-.85,3.70,.07),(.85,3.70,.07),(.85,5.4,.07),(-.85,5.4,.07)],uv=RC[i%2],g=.15,ao=.8)
            if not k.lod: [k.beam((-W/2+W*(q+.5)/9,5.38,.10),(-W/2+W*(q+.5)/9,5.62,.16),.26,.3,'block',ch=.03) for q in range(9) if q!=(i*3)%9]
    for sx in (-1,1):   # stepped corner buttresses, pinnacles (one gone)
        for sz in (-1,1):
            c=lambda q:(sx*(W/2+q),sz*(W/2+q))
            for y0,y1,w,q in ((F,-5.,1.9,.15),(-5.,1.4,1.55,.05),(1.4,H,1.15,-.08)): x,z=c(q); shaft(k,x,z,y0,y1,w); k.block((x,y1+.05,z),(w+.12,.22,w+.12),'block',ch=.08,g=.3,minlod=.05)
            if (sx,sz)!=(1,1): x,z=c(-.1); k.lathe([(.62,H+.1),(.62,H+1.0),(.74,H+1.1),(.45,H+1.5),(.05,H+2.9),(0,H+2.95)],4 if k.lod else 8,'block',c=(x,0,z),smooth=False,g=.2)
            else: loose(k,(sx*(W/2-.1),H+.45,sz*(W/2-.1)),.7)
    # eight slated faces, three of them torn open on their ribs
    Rb=3.38; y0=H+.15; y1=H+13.2; yt=y1-.55; A=[(i+.5)*np.pi/4 for i in range(8)]; p=lambda a,y:V(np.cos(a)*Rb*(1-(y-y0)/(y1-y0)),y,np.sin(a)*Rb*(1-(y-y0)/(y1-y0)))
    k.quad('cobble',[(-W/2,H,W/2),(W/2,H,W/2),(W/2,H,-W/2),(-W/2,H,-W/2)],n=(0,1,0),g=.5)
    for i in range(8):
        a,b=A[i],A[(i+1)%8]; torn=i in (0,1,4,5); hole=(lambda u,v,i=i:(.30+.12*np.sin(u*5+i)<v<.62+.14*np.cos(u*6+i)) if i<2 else (.40+.1*np.sin(u*7+i)<v<.72+.08*np.cos(u*9))) if torn else None
        k.slates(p(b,y0),p(a,y0),p(b,yt),p(a,yt),exp=.72,cell=.9,g=.2,under=False,holes=hole if not k.lod else None,butt=.04)
        q=[V(x[0]*.93,x[1],x[2]*.93) for x in (p(b,y0),p(a,y0),p(a,yt),p(b,yt))]; 
        if torn:   # leave the hole open to the sky on the other side
            for v0,v1 in (((0,.27),(.68,1)) if i<2 else ((0,.36),(.76,1))): k.quad('planks',[q[0]*(1-v0)+q[3]*v0,q[1]*(1-v0)+q[2]*v0,q[1]*(1-v1)+q[2]*v1,q[0]*(1-v1)+q[3]*v1],two=True,ao=.2)
        else: k.quad('planks',q,two=True,ao=.2)
        if torn and not k.lod: [k.beam(p(a,y0)*(1-f)+p(b,y0)*f+V(0,.1,0),p(a,yt)*(1-f)+p(b,yt)*f,.10,.13,'timber',ch=.01) for f in (.3,.7)]
        k.beam(p(a,y0-.05),p(a,yt+.1),.17,.17,'slate',up=(np.cos(a),0,np.sin(a)),ch=.03,g=.3,minlod=.05,taper=.5)
    k.lathe([(.36,yt-.1),(.30,yt+.2),(.12,y1+.3),(.15,y1+.45),(0,y1+.6)],8,'bronze'); k.tube([(0,y1+.3,0),(.05,y1+2.9,0)],[.055,.03],'iron',5,minlod=.02); t=np.linspace(.6,2*np.pi-.3,15); k.tube(np.stack([.05+.62*np.sin(t),y1+2.2+.62*np.cos(t),0*t],1),.05,'bronze',6,minlod=.02)
    for x,z in ((-W/2-.6,1.),(W/2+.6,-1.6),(1.6,W/2+.6),(-2.,-W/2-.6),(W/2+.3,W/2+.3),(-W/2-.3,W/2+.3)): weedhang(k,(x,k.r.uniform(.7,1.3),z),5,1.1)
    # headstock and what is left of the bell floor
    k.beam((-W/2+.9,-.75,0),(W/2-.9,-.75,0),.5,.6,'timber',g=.8,minlod=.05); [k.beam((s*(W/2-.95),-6,0),(s*(W/2-.95),-.7,0),.4,.4,'timber',g=.8,minlod=.05) for s in (-1,1)]; [k.beam((x,-6.,-2.4),(x,-6.,2.4),.3,.3,'timber',g=.8) for x in (-1.6,0,1.6)]
    k.anchor('bell_pivot',(0,-1.05,0),(0,0,1)); k.anchor('light',(0,-2.4,0),(0,0,1)); k.anchor('wake',(0,1.0,W/2+3),(1,0,0)); k.anchor('perch',(0,y1+.4,0),(0,1,0)); k.anchor('relief',(0,4.5,W/2+.1),(0,0,1)); k.cbox((0,-4,0),(W+.6,20.6,W+.6)); k.ccyl((0,H,0),2.6,4); k.ccyl((0,H+4,0),1.5,4.5)
def spire_nave(k):
    """the drowned church: transverse arches of the nave like the ribs of something that swam here. Same origin as the tower, runs to -z"""
    S=5.6; ys=-4.4; Rr=2*S; cx=S; ZA=[-8,-14,-20,-26,-32]; full=[(1.0,1.0),(1.0,.80),(.86,.48),(.52,.97),(.40,.30)]; amax=np.arccos(-.5)
    # two-centred pointed arch: each half is a sixth of a circle struck from the far springing
    pt=lambda s,t,z:V(s*(Rr*np.cos(np.pi/3*t)-S),ys+Rr*np.sin(np.pi/3*t),z)
    for z,(l,r) in zip(ZA,full):
        for s,fr in ((-1,l),(1,r)):
            n=14 if not k.lod else 5; m=int(round(n*fr))
            for i in range(m):
                p0,p1=pt(s,i/n,z),pt(s,(i+1)/n,z); c=(p0+p1)/2; up=nz(c-V(-s*S,ys,z)); k.beam(p0,p1,1.05*k.r.uniform(.96,1.04),.82*k.r.uniform(.94,1.05),'block',up=up,ch=.05 if c[1]>-1.2 else 0,jit=.02,g=.12,minlod=0,skip='' if i==m-1 else 'se')
                if not k.lod and c[1]>-1.2: k.beam(p0,p1,.94,.70,'block',up=up,ch=0,g=.4,skip='se')
                if -.6<c[1]<1.6: weedhang(k,c-up*.3,4,.9)
            if fr<.99 and not k.lod: k.single=True; k.block(tuple(pt(s,m/n,z)+V(0,.1,0)),(.8,.6,.9),'block',yaw=.3,roll=.3*s,ch=.07,jit=.06,g=.3); k.single=False
            k.beam((s*S,-14,z),(s*S,ys+.2,z),1.5,1.5,'block',up=(0,0,1),minlod=0,g=.6,skip='s'); q=pt(s,min(fr,.5),z); k.cbox((q[0],(q[1]-12)/2,z),(2.2,q[1]+12,1.2))
            if fr>.95: k.cbox((s*1.9,ys+Rr*.80,z),(3.8,2.0,1.2))
    for z0,z1 in ((-8,-14),): k.beam((0,ys+Rr*.866+.1,z0),(0,ys+Rr*.866-.15,z1),.5,.55,'block',ch=.05,g=.2,minlod=.05,bow=-.1)   # one length of ridge rib still holds
    for s,am in ((-1,(4.2,3.1,1.6,2.9,3.6)),(1,(1.5,4.0,2.2,.9,2.4))):   # side walls: stumps where the arches spring, the rest awash
        x=s*(S+.35); L=30.; h=steps_h(k,lambda u,s=s,am=am:14-1.3+sum(a_*np.exp(-((-20-s*u-z)/1.35)**4) for a_,z in zip(am,ZA))+.5*np.sin(u*1.9+s),.35,.75); k.push((x,0,-20),s*np.pi/2); k.wall((-L/2,0),(L/2,0),-14,3,'block',th=.95,gable=lambda u:h(u-L/2),cell=2.6,cellv=3.4,uadd=[c+L/2 for c in h.cuts(-L/2,L/2)],bump=.06,top=True,back=True,ends=True,g=.15)
        for u in np.arange(-L/2+.4,L/2-.3,.62):
            if h(u)-14>-.6 and not k.lod: k.single=True; k.block((u,h(u)-14+.04,-.47),(k.r.uniform(.5,.85),k.r.uniform(.25,.42),k.r.uniform(.7,1.0)),'block',ch=.05,jit=.05,g=.25,yaw=k.r.uniform(-.12,.12),roll=k.r.uniform(-.07,.07)); k.single=False
        for q in range(-14,15,2):
            y=h(q)-14; k.cbox((q,(y-14)/2,-.45),(2.0,y+14,1.0)) if y>-.2 else None
        k.pop()
    rubble(k,(1.6,-1.2,-23.5),3.4,4.6,2.2,20,.35,.95,mat='stone'); rubble(k,(-2.6,-1.1,-30),2.4,2.8,1.6,10,.35,.8,mat='stone'); k.ccyl((1.6,-2,-23.5),2.2,2.7)
    # east wall: one tooth with half a round window
    zE=-35.4; h=steps_h(k,lambda u:7.4*np.exp(-((u+3.4)/1.7)**2)+3.2*np.exp(-((u-4.2)/1.2)**2)-1.4+14,.5,1.0); k.push((0,0,zE),np.pi); k.wall((-6.2,0),(6.2,0),-14,7,'block',th=1.0,gable=lambda u:h(u-6.2),cell=2.6,cellv=4.5,uadd=[c+6.2 for c in h.cuts(-6.2,6.2)],bump=.06,top=True,back=True,ends=True,g=.15); n=14 if not k.lod else 7
    for i in range(n):
        a0,a1=[np.pi*(.62+.95*q/n) for q in (i,i+1)]; g=lambda a:V(.4+3.0*np.cos(a),4.2+3.0*np.sin(a),-.5); p0,p1=g(a0),g(a1)
        if (p0[1]+p1[1])/2>-1: k.beam(p0,p1,1.15,.6,'block',up=nz((p0+p1)/2-V(.4,4.2,-.5)),ch=.05,jit=.02,g=.15,minlod=0)
    k.pop(); k.cbox((3.4,0,zE),(3.4,9,1.0)); k.beam((-S+.3,.7,-10.5),(S*.35,1.9,-17),.4,.45,'timber',g=.5,minlod=.05,taper=.8); k.anchor('ribs',(0,3,-20),(0,1,0)); k.anchor('perch',(0,ys+Rr*.866+.5,-8),(0,1,0))
def icicles(k,a,b,n,l0=.4,l1=1.5,r=.07,mat='ice'):
    a,b=np.asarray(a,float),np.asarray(b,float)
    for i in range(n if not k.lod else max(1,n//4)): p=a+(b-a)*k.r.uniform(); L=k.r.uniform(l0,l1)*(1.3 if k.lod else 1); q=r*k.r.uniform(.7,1.6)*(L/l1)**.5*(1.8 if k.lod else 1); k.tube([p+V(0,.12,0),p-V(k.r.uniform(-.03,.03),L*.45,0),p-V(0,L,0)],[q,q*.62,.004],mat,5 if L>.7 else 4,cap=False,minlod=0,g=0)
def snow(k,c,sx,sz,h=.35):
    n=6 if not k.lod else 3; u=np.linspace(-1,1,n); X,Z=np.meshgrid(u,u); P=np.stack([c[0]+X*sx/2,c[1]-.05+h*np.clip(1-np.maximum(abs(X),abs(Z))**4,0,1)*(.75+.3*noise3(np.stack([X*sx,0*X+c[0],Z*sz],-1).reshape(-1,3),.7,1).reshape(X.shape)),c[2]+Z*sz/2],-1); k.grid('ice',P,np.stack([P[...,0],P[...,2]],-1)/3.,flip=True,g=0,aoff=.1)
def highwarden(k):
    """two leaning piers and a pointed arch on a levelled peak; rime feathers stand out into the wind (+x)"""
    R=7.4; k.lathe([(R*1.5,-10.5),(R*1.22,-5),(R*1.06,-1.2),(R,0)],20,'stone',jag=lambda a,i:.25*np.sin(a*5+i*2)*(i<3),g=.05); k.lathe([(R,0),(R*.62,.03),(0,.04)],20,'cobble',g=0); k.floor((0,.04,0),(R*1.4,R*1.4))
    if not k.lod:
        k.single=True
        for i in range(24): a=i*2*np.pi/24+k.r.uniform(-.05,.05); k.push(((R-.35)*np.cos(a),.12,(R-.35)*np.sin(a)),-a+np.pi/2); k.block((0,0,0),(k.r.uniform(1.4,1.9),k.r.uniform(.35,.6),.9),'block',ch=.09,jit=.05,g=.05); k.pop()
        k.single=False
    X=4.3; Ht=8.2
    for s in (-1,1):
        y=-.1; n=9 if not k.lod else 3; h=Ht/n
        for i in range(n): f=(i+.5)/n; x=s*(X-.35*f**2+.25); k.block((x,y+h/2,0),((2.5-1.0*f)*k.r.uniform(.97,1.04),h-.02,(3.3-1.3*f)*k.r.uniform(.97,1.04)),'block',ch=.10,jit=.04,g=.05,yaw=k.r.uniform(-.02,.02),minlod=0,skip='b'); y+=h
        k.beam((s*(X+.22),-.1,0),(s*(X-.08),Ht,0),2.9,2.25,'block',up=(1,0,0),taper=.60,ch=0,g=.3,skip='se',minlod=9)
        x=s*(X+.1); k.block((x,Ht+.15,0),(2.0,.42,2.5),'block',ch=.1,g=.05,minlod=0); u0,u1=(.258,.492) if s<0 else (.508,.742)
        for q,(zz,yaw) in enumerate(((1.60,0),(-1.60,np.pi))): k.push((x+s*.10,0,zz),yaw,-.10); k.block((0,2.75,-.10),(1.62,3.30,.36),'block',ch=.06,g=.05); k.quad('carving',[(-.72,1.22,.092),(.72,1.22,.092),(.72,4.28,.092),(-.72,4.28,.092)],uv=STORY((0 if s<0 else 1)+2*q),g=0,ao=.85); k.pop()
        k.cbox((x,Ht/2,0),(2.6,Ht,3.3)); snow(k,(x+s*.25,Ht+.34,0),1.5,2.2,.35)
    n=15 if not k.lod else 7; f=lambda a,o:V(-np.cos(a)*(X-.1+o),Ht+.3+np.sin(a)*(X*1.12+o),0)
    for i in range(n):
        p,q=f(np.pi*i/n,.55),f(np.pi*(i+1)/n,.55); m=(p+q)/2; up=nz(m-V(0,Ht,0)); key=i==n//2; k.beam(p,q,2.5 if key else 2.1,1.75 if key else 1.25,'block',up=up,ch=.10,jit=.04,skip='',g=.03,minlod=0)
        if up[1]>.45 and not k.lod: snow(k,tuple(m+up*.66),1.25,1.9,.32)
    # horns of the arch: two long stones like the head of something looking north
    for s in (-1,1): b=f(np.pi/2+s*.42,1.0); k.tube([b,b+V(-s*.7,1.6,-.4),b+V(-s*1.0,3.2,-1.3)],[.42,.30,.07],'block',6,minlod=.02)
    top=f(np.pi/2,0)[1]; k.beam((-X+.4,top-1.6,0),(X-.4,top-1.6,0),.55,.6,'timber',ch=.06,minlod=.05); [k.block((s*1.1,top-1.6,0),(.16,.74,.70),'iron',ch=.02) for s in (-1,1)]; k.anchor('bell_pivot',(0,top-1.95,0),(0,0,1))
    icicles(k,(-X+.6,top-1.9,.2),(X-.6,top-1.9,-.2),16,.4,1.4); [icicles(k,f(np.pi*q,.0)+V(0,0,-1.0),f(np.pi*q,.0)+V(0,0,1.0),7,.5,2.0,.09) for q in (.18,.3,.42,.58,.7,.82)]
    # rime: a crust on every face that looks into the wind (+x), and blades growing out of it
    def crust(fn,nu,nv,U0):
        nu,nv=(nu,nv) if not k.lod else (max(3,nu//2),3); u=np.linspace(0,1,nu); v=np.linspace(-1,1,nv); P=np.array([[fn(a,b) for b in v] for a in u]); P0=P; e=np.clip(1.15-abs(v)**3,0,1)[None]*np.clip(np.minimum(u,1-u)*9,0,1)[:,None]; d=(.05+.22*np.clip(.5+noise3(P.reshape(-1,3),.9,1).reshape(P.shape[:2]),0,1.4))*e-.06; P=P+U0(u)[:,None]*d[...,None]; k.grid('ice',P,np.stack([P[...,2]/3,(P[...,1]+P[...,0]*.3)/3],-1),flip=np.cross(P[1,0]-P[0,0],P[0,1]-P[0,0])@U0(u)[0]>0,g=0,aoff=.12); return P
    Ps=[crust(lambda a,b,s=s:V(s*(X-.35*a*a+.25)+(1.25-.5*a),.2+a*(Ht-.2),b*(1.62-.62*a)),12,6,lambda u:np.tile([1.,0,0],(len(u),1))) for s in (-1,1)]
    fa=lambda a:np.pi*(.56+.42*a); Ps.append(crust(lambda a,b:f(fa(a),1.17)+V(0,0,b*1.0),12,6,lambda u:np.array([nz(V(-np.cos(fa(a)),np.sin(fa(a))*.8,0)) for a in u]))); pts=np.concatenate([P.reshape(-1,3) for P in Ps]); pts=pts[pts[:,1]>.8]
    for i in range(44 if not k.lod else 12):
        c=pts[k.r.integers(len(pts))]; L0=k.r.uniform(.35,1.25)*(1.3 if k.lod else 1); az=k.r.uniform(-.35,.35)
        for q in range(5 if not k.lod else 1): L=L0*k.r.uniform(.45,1.); d=nz(V(1,k.r.uniform(-.35,.55),az+k.r.uniform(-.35,.35))); k.beam(c+V(-.12,(q-2)*.05,k.r.uniform(-.1,.1)),c+d*L,.05+.05*L,.16+.20*L,'ice',up=(0,1,.3),ch=0,taper=.12,g=0,minlod=0,skip='s')
    for s in (-1,1): k.tube([(s*.9,top-1.5,.35),(s*2.6,5.2,2.6),(s*4.6,.2,5.2)],.055,'iron',5,minlod=.02); k.block((s*4.6,.25,5.2),(.6,.6,.6),'block',ch=.07); icicles(k,(s*1.4,top-2.6,.9),(s*4.0,1.8,4.4),7,.2,.7,.04)
    k.anchor('roar',(0,top-3,14),(0,0,-1)); k.anchor('perch',(0,top+2.0,0),(0,0,1)); k.anchor('ring_spot',(0,.05,4.),(0,0,-1))
def blue_frame(k):
    """the Blue Bell's stand: whole trunks lashed as three legs each side, older than Tolven"""
    H=5.6
    for s in (-1,1):
        for z in (-1.9,0,1.9): k.tube([(s*(3.0 if z else 3.7),-1.2,z),(s*(2.5 if z else 2.9),H*.5,z*.5),(s*2.05,H+.35,z*.05)],[.30,.26,.20],'timber',8,g=0,minlod=.05)
        ring=np.linspace(0,4*np.pi,17); k.tube(np.stack([s*2.12+.36*np.cos(ring),H-.35+.05*ring/np.pi,.36*np.sin(ring)],1),.05,'thatch',5,minlod=.2); k.ccyl((s*2.8,0,0),.9,H)
    k.tube([(-3.3,H,0),(0,H+.12,0),(3.3,H,0)],[.26,.30,.26],'timber',9,minlod=.05)
    [k.tube([(s*3.3,H,0),(s*3.9,H+.5,-.1),(s*4.2,H+1.2,-.5)],[.24,.17,.05],'timber',7,minlod=.05) for s in (-1,1)]; icicles(k,(-3.0,H-.15,0),(3.0,H-.15,0),22,.3,1.6); snow(k,(0,H+.30,0),5.6,.55,.22)
    k.anchor('bell_pivot',(0,H-.25,0),(0,0,1)); k.anchor('ring_spot',(0,0,3.2),(0,0,-1)); k.anchor('light',(0,2.6,.6),(0,0,1))
def blue_ice(k):
    """the ice round the Blue Bell. Its own object: fade or shrink it as it melts (origin at the foot of the stand)"""
    for i in range(13 if not k.lod else 7): a=i*2*np.pi/(13 if not k.lod else 7)+k.r.uniform(-.1,.1); flute(k,np.cos(a)*1.75,np.sin(a)*1.35,-.2,5.45+k.r.uniform(-.2,.2),k.r.uniform(.62,.92),10 if not k.lod else 5,.12)
    for i in range(9 if not k.lod else 3): a=k.r.uniform(0,6.3); flute(k,np.cos(a)*2.45,np.sin(a)*1.95,-.2,k.r.uniform(2.0,4.4),k.r.uniform(.28,.5),tip=.05)
    icicles(k,(-2.4,5.3,1.5),(2.4,5.3,1.6),12,.6,2.2,.12)
    for i in range(11 if not k.lod else 4): a=i*2*np.pi/11+k.r.uniform(-.2,.2); shard(k,(np.cos(a)*2.7,0,np.sin(a)*2.3),k.r.uniform(.22,.5),k.r.uniform(.7,1.9),np.sin(a)*.45,-np.cos(a)*.45,k.r.uniform(0,1))
    k.cbox((0,2.8,0),(5.4,6,4.2)); k.anchor('melt',(0,2.8,2.6),(0,0,1))
def grotto(k):
    """mouth of the ice cave under the frozen fall: 15 m wide, 11 m high, open to +z, set the back into the glacier"""
    n=37 if not k.lod else 11; m=10 if not k.lod else 4; A=np.linspace(-.06,np.pi+.06,n); Zs=np.linspace(4.2,-11,m)
    def P_(a,z,o): R=2.0+4.9*np.clip((z+11)/15.2,0,1)**.55+o; fl=(.55*np.sin(a*7+1.3)+.35*np.sin(a*13+z*.6)+.35*np.sin(z*.9+a*3))*(.5 if o==0 else 1); sy=np.sin(a); y=sy**.85*1.35 if sy>0 else sy; return V(-np.cos(a)*(R+fl),y*(R+fl)-.3,z+(.7*np.sin(a*5) if z>4 else 0))
    In=np.array([[P_(a,z,0) for a in A] for z in Zs]); mo=max(2,m//2); Ou=np.array([[P_(a,z,1.6+.9*np.sin(a*3+1)**2) for a in A] for z in Zs[:mo]]); h=n//2; up=lambda G:np.cross(G[0,h+1]-G[0,h],G[1,h]-G[0,h])[1]>0
    k.grid('ice',In,[[(a*2.2,z/3.) for a in A] for z in Zs],flip=up(In),g=0,aoff=.3); k.grid('ice',Ou,[[(a*2.8,z/3.) for a in A] for z in Zs[:mo]],flip=not up(Ou),g=0,aoff=.3)
    [k.quad('ice',[In[0,i],In[0,i+1],Ou[0,i+1],Ou[0,i]],n=(0,0,1),two=True,g=0,aoff=.2) for i in range(n-1)]; c=In[-1].mean(0)*V(1,0,1)+V(0,-.3,0); [k.tri('ice',t,g=0) for i in range(n-1) for t in ([c,In[-1,i],In[-1,i+1]],[c,In[-1,i+1],In[-1,i]])]
    for i in range(3,n-3): icicles(k,In[0,i]+V(0,.2,.2),In[0,i+1]+V(0,.2,-.4),3,.7,3.4*np.sin(A[i])**2+.6,.16)
    for i in range(9 if not k.lod else 3): p=P_(k.r.uniform(.5,np.pi-.5),k.r.uniform(-7,2),0); icicles(k,p+V(0,.3,0),p+V(.8,.3,.5),3,.8,2.6,.15)
    # the fall itself, frozen on its way down past the mouth
    for s in (-1,1):
        for i in range(9 if not k.lod else 4): q=i/8 if not k.lod else i/3; flute(k,s*(7.0+2.9*q+k.r.uniform(-.2,.2)),4.4-2.6*q+k.r.uniform(-.4,.5),-.6,(10.2-5.6*q)*k.r.uniform(.85,1.1),k.r.uniform(.65,1.15)*(1.3 if k.lod else 1),tip=.10)
    m_=17 if not k.lod else 6
    for i in range(m_): a=np.pi*(.10+.80*(i+.5)/m_)+k.r.uniform(-.03,.03); p=P_(a,3.4,1.0); c=nz(V(-np.cos(a),np.sin(a),0)); r=k.r.uniform(.5,.9)*(1.7 if k.lod else 1); L=k.r.uniform(1.0,3.4)*(.45+.55*np.sin(a)); k.tube([p+c*1.0+V(0,0,-4.),p+c*.9+V(0,0,-2.),p+c*.5+V(0,0,-.2),p+c*.1+V(0,0,.8),p+V(0,-L*.55,1.0),p+V(0,-L,.95)],[.2,r*1.0,r*1.1,r*.95,r*.45,.02],'ice',9,cap=False,minlod=0,g=0)
    for x,z,n_,h in ((-6.4,4.6,5,2.0),(6.6,4.4,6,1.7),(-5.2,-2.5,4,1.4),(4.9,-3.5,5,1.8),(-3.4,-7.5,4,1.6),(3.2,-8.2,4,1.3)):
        for i in range(n_ if not k.lod else 1): a=k.r.uniform(0,6.3); shard(k,(x+np.cos(a)*.7,0,z+np.sin(a)*.6),k.r.uniform(.2,.5),h*k.r.uniform(.5,1.2),np.sin(a)*.5,-np.cos(a)*.5,k.r.uniform(0,1))
    q=11 if not k.lod else 4; X,Z=np.meshgrid(np.linspace(-1,1,q),np.linspace(-1,1,q)); G=np.stack([X*(5.0+2.4*(Z+1)/2),.06+.10*noise3(np.stack([X*6,0*X,Z*7],-1).reshape(-1,3),.5,1).reshape(X.shape),-3.9+Z*8.4],-1); k.grid('ice',G,np.stack([G[...,0],G[...,2]],-1)/3.,flip=True,g=0,aoff=.3); k.floor((0,.08,-3.4),(9,15))
    for s in (-1,1): k.cbox((s*7.6,3,1),(2.6,8,6.5)); k.cbox((s*5.8,3,-6),(2.6,8,8))
    k.cbox((0,3,-11.5),(9,8,1.5)); k.anchor('bell_stand',(0,.08,-4.2),(0,0,1)); k.anchor('light',(0,4.5,-6),(0,0,1)); k.anchor('mouth',(0,3,5),(0,0,1))
W_=dict(warp=.06,wf=.08,damp=0.,ground=False,moss=.15,aodist=3.,soot=.18)
I_=dict(warp=.05,wf=.10,damp=0.,moss=0.,aodist=3.)
BELLS=[('spire_tower',spire_tower,dict(W_,seed=21,weed=1.05,lean=(.035,-.02),note='y=0 is the lake surface; foot at -14 m (lake bed is about -10); spire top +19.4 m; hang a bell at bell_pivot, it is under water')),('spire_nave',spire_nave,dict(W_,seed=22,weed=1.05,note='same origin and yaw as spire_tower, runs to z=-36; y=0 is the lake surface')),
('bell_frame_ice',highwarden,dict(I_,seed=23,note='levelled platform r 7.4 m at y=0, skirt to -10.5 m, rime points to +x')),('bell_cradle_blue',blue_frame,dict(I_,seed=24,ground=True,note='hang a bell at bell_pivot')),('blue_ice',blue_ice,dict(I_,warp=0.,seed=25,note='ice round the bell, same origin as bell_cradle_blue; fade or shrink it as it melts')),('ice_grotto',grotto,dict(I_,warp=0.,seed=26,note='open to +z; put bell_cradle_blue at the bell_stand anchor'))]
