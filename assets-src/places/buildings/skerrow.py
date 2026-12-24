"""Skerrow: turf-roofed steading of the hoarback herders, half sunk in the hill. y=0 is the ground outside the door."""
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../lib'))
from out import *; from shell import *; from tolven_houses import clad; from tolven_town import basket,barrel,bench; from props import lantern_glass
def fieldwall(k,a,b,h,th=.9,course=.34,batter=.16,cap=True,h1=None,g=.18,both=True,end=(0,0),cell=.85,hf=None):
    """drystone wall: leaning, bumpy faces with bigger stones standing proud and a rough cope. a,b=(x,z), front = +normal"""
    a=np.asarray(a,float);b=np.asarray(b,float);L=np.linalg.norm(b-a);d=(b-a)/L; k.push((a[0],0,a[1]),np.arctan2(-d[1],d[0])); h1=h if h1 is None else h1; H=hf if hf is not None else (lambda x:h+(h1-h)*x/L); o=k.r.uniform(0,1,2); r=k.r
    n=max(2,int(round(L/cell)))+1 if not k.lod else 2; X=np.linspace(0,L,n); vs=np.linspace(0,1,max(3,int((h+.4)/.7)+1) if not k.lod else 2)
    for s in ((1,-1) if both else (1,)):
        P=np.array([[(x,-.4+(H(x)+.4)*v,s*(th/2-batter*v)) for x in X] for v in vs]); 
        if not k.lod: q=noise3(k.w(P.reshape(-1,3)),1.3,1).reshape(P.shape[:2])*.045; q[:,[0,-1]]*=.0; P[...,2]+=s*q
        k.grid('stone',P,np.stack([P[...,0]/2.4*s+o[0],-P[...,1]/2.4+o[1]],-1),flip=s<0,g=g,aoff=.05)
        if not k.lod and L>1.5:
            k.single=True
            for i in range(int(L*h/1.5)): x=r.uniform(.3,L-.3);v=r.uniform(.05,.8); w=r.uniform(.4,.75);hh=r.uniform(.18,.30); k.block((x,-.0+H(x)*v,s*(th/2-batter*v-.07)),(w,hh,.28),'block',ch=.04,jit=.03,g=g,roll=r.uniform(-.06,.06),skip='s' if s>0 else 'e')
            k.single=False
    top=[(0,H(0)-.01,th/2-batter),(L,H(L)-.01,th/2-batter),(L,H(L)-.01,-th/2+batter),(0,H(0)-.01,-th/2+batter)]; k.quad('stone',top,g=g+.25)
    if k.lod:
        for x,s in ((0,-1),(L,1)): q=[(x,-.4,s*th/2),(x,-.4,-s*th/2),(x,H(x),-s*(th/2-batter)),(x,H(x),s*(th/2-batter))]; k.quad('stone',q,n=(s,0,0),g=g)
        k.pop(); return
    k.single=True
    if cap:
        x=0
        while x<L-.05:
            w=r.uniform(.42,.85); w=L-x if L-x-w<.3 else min(w,L-x); hh=r.uniform(.14,.24); k.block((x+w/2,H(x+w/2)+hh*.42,r.uniform(-.04,.04)),(w-.012,hh,th-2*batter+r.uniform(-.04,.14)),'block',ch=.045,jit=.04,g=g+.15,roll=r.uniform(-.06,.06),yaw=r.uniform(-.05,.05),skip='b'); x+=w
    for x,s in ((0,-1),(L,1)):
        if end[0 if s<0 else 1]:
            y=-.25
            while y<H(x)-.05: hh=min(r.uniform(.26,.42),H(x)-y+.05); k.block((x-s*.16,y+hh/2,0),(r.uniform(.34,.5),hh-.012,th-2*batter*max(0,y/h)+.05),'block',ch=.05,jit=.03,g=g); y+=hh
        else: k.quad('stone',[(x,-.4,s*th/2),(x,-.4,-s*th/2),(x,H(x),-s*(th/2-batter)),(x,H(x),s*(th/2-batter))],n=(s,0,0),g=g)
    k.single=False; k.pop()
def sinkf(z,b): return np.clip((1.2-np.asarray(z,float))/(1.2+b),0,1)**1.15
def turfroof(k,a,b,c,ye,yr,rc=1.2,up=.0,n=46,brow=(),th=.42,g=.10,sink=0.,sag=.0):
    """turf shell. sink: how far the eave drops towards the back, where the roof runs into the hill"""
    n=n if not k.lod else 20; O,per=rrect(a,b,rc,n); E=np.stack([O[:,0],np.full(n+1,ye),O[:,1]],1); Rx=np.clip(O[:,0],-c,c); R=np.stack([Rx,yr+up*(Rx/max(c,.1))**2-sag*(1-(Rx/max(c,.1))**2),0*Rx],1); lift=np.zeros(n+1)
    for x0,w,h,s in brow: lift+=h*np.exp(-((O[:,0]-x0)/w)**4)*(O[:,1]*s>b*.7)
    lift-=sink*sinkf(O[:,1],b)
    if k.burnt:
        from lowlantern import rafters
        rafters(k,E+V(0,.05,0),R,.5,f0=.38); shellroof(k,E,R,per,'burnt',th*.6,g=0,nv=6,soffit=.3,hole=lambda x,y,z:noise3(np.array([[x,y*.6,z]]),.22,1)[0]>-.30,lump=.12); return
    shellroof(k,E,R,per,'turf',th,g=g,lift=lift,sw=.06,lump=.13,rag=.09,soffit=1.6,moss=.5,crest=True,top=.93)
def deadlow(k,x,z,h=2.0,w=.2): k.beam((x,-.4,z),(x,h,z),w,w,TB(k),minlod=.05)
def front(k,W,h,door,wins=(),seed=0,z=0,ms=.5):
    """timber front between stone cheeks, in face frame (base y=0)"""
    hs=[(door-.54,0,door+.54,1.92)]+[(x-w/2,y-hh/2,x+w/2,y+hh/2) for x,y,w,hh in wins]
    clad(k,W,h,[tuple(q) for q in hs],z=z,missing=ms)
    for x in np.concatenate([[-W/2+.09,W/2-.09],[door-.66,door+.66]]): k.beam((x,-.3,z+.05),(x,h,z+.05),.20,.20,TB(k),up=(0,0,1),minlod=.05)
    k.beam((-W/2,h-.05,z+.06),(W/2,h-.05,z+.06),.24,.22,TB(k),minlod=.05)
    if not k.burnt:
        k.quad('burnt',[(-W/2,0,z-.34),(W/2,0,z-.34),(W/2,h,z-.34),(-W/2,h,z-.34)],g=0,ao=.12); k.door((door,0,z-.03),1.08,1.90,frame=False); [k.window((x,y,z+.0),w,hh,frame=.09,open_=.25) for x,y,w,hh in wins]
        if not k.lod: k.quad('carving',[(door-.76,1.98,z+.16),(door+.76,1.98,z+.16),(door+.76,2.14,z+.16),(door-.76,2.14,z+.16)],uv=[[0,.86],[.7,.86],[.7,.765],[0,.765]],g=0)
def skull(k,p,s=1.,yaw=0,pitch=-.2):
    """hoarback skull over a door: long wedge face, two swept, ridged horns"""
    k.push(p,yaw,pitch); m='plaster'; k.push((0,0,0),0,0); k.beam((0,.12*s,0),(0,-.42*s,.16*s),.24*s,.17*s,m,taper=.45,up=(0,0,1),ch=.04*s,g=.12,minlod=.02); 
    for x in (-1,1):
        t=np.linspace(0,1,6); k.tube(np.stack([x*(.09+.44*t-.10*t**3)*s,(.10+.10*np.sin(t*3)-.28*t**2+.42*t**4)*s,(-.02+.30*t**2)*s],1),[.055*s,.06*s,.052*s,.042*s,.028*s,.008*s],m,6,g=.3,minlod=.02)
        if not k.lod: k.lathe([(.045*s,0),(0,.01)],6,'burnt',c=(x*.075*s,-.06*s,.135*s))
    k.pop(); k.pop()
def smokehood(k,p,h=.75,r=.26):
    """stone-ringed smoke hole with a turf-weighted board"""
    x,y,z=p; k.lathe([(r*1.5,y-.35),(r*1.35,y+.05),(r*1.15,y+h*.45),(r*.85,y+h*.45),(r*.8,y-.2)],9,'stone',c=(x,0,z),smooth=False,g=.2); [k.beam((x+a*r,y+h*.4,z+b*r),(x+a*r,y+h*.8,z+b*r),.06,.06,'timber') for a in (-.8,.8) for b in (-.8,.8)]; k.block((x,y+h*.84,z),(r*3.0,.06,r*2.8),'planks',roll=.08,minlod=.05); k.anchor('smoke',(x,y+h*.75,z),(0,1,0))
def shell_cols(k,W,D,h,th,door,zf):
    x,w=door; 
    if k.burnt:
        a=x-w/2+W/2;b=W/2-x-w/2; [k.cbox(c,s) for c,s in (((-W/2+a/2,h/2,zf),(a,h,.3)),((W/2-b/2,h/2,zf),(b,h,.3)),((0,h/2,-D/2-th/2),(W+2*th,h,th)),((-W/2-th/2,h/2,0),(th,h,D+th)),((W/2+th/2,h/2,0),(th,h,D+th)))]
    else: k.cbox((0,h/2+.4,-(D/2-zf)/2),(W+2*th,h+.8,D/2+zf+th))
def walls3(k,W,D,h,zf,th=1.0,cheek=1.2):
    """U of drystone round the house; front ends flank the timber front"""
    X=W/2+th/2; b=D/2+1.6; zz=lambda z:h-1.12*sinkf(z,b); L=zf+cheek+D/2+th*.5
    fieldwall(k,(X,zf+cheek),(X,-D/2-th*.5),h,th=th,cap=k.burnt,end=(1,0),hf=lambda x:zz(zf+cheek-x)); fieldwall(k,(-X,-D/2-th*.5),(-X,zf+cheek),h,th=th,cap=k.burnt,end=(0,1),hf=lambda x:zz(-D/2-th*.5+x)); fieldwall(k,(X,-D/2-th/2),(-X,-D/2-th/2),zz(-D/2-th/2),th=th,cap=k.burnt)
def house_a(k):
    """the long hall: people at one end, beasts at the other, roof to the ground behind"""
    W,D,h,zf,ck=11.0,4.6,2.05,2.3,1.1; walls3(k,W,D,h,zf,cheek=ck)
    with face(k,(0,0,zf),0): front(k,W,h+.15,-2.2,[(.6,1.2,1.0,.6),(-4.4,1.2,.8,.55)]); 
    if not k.burnt: 
        with face(k,(3.7,0,zf+.03),0): k.door((0,0,0),1.5,1.7,anchor='byre_door',iron=True)
    turfroof(k,W/2+1.55,D/2+1.6,4.4,2.06,5.25,rc=1.5,sag=.16,n=56,brow=((-2.2,1.5,.26,1),(3.7,1.4,.16,1)),sink=1.35)
    shell_cols(k,W,D,h,1.0,(-2.2,1.08),zf); steps(k,-2.2,zf+.2)
    if k.burnt: mound(k,W-1.,D-1,.45); debris(k,W-2,D-1,14,h=.4); k.anchor('ember',(1,.5,0),(0,1,0)); return
    smokehood(k,(-1.2,5.35,0)); skull(k,(-3.3,1.62,zf+1.12),1.0); posts(k,[-5.3,-3.3,-1.1,1.7,5.3],zf+.98,1.93);
    lamp(k,-1.25,1.72,zf+.42); k.push((1.3,0,zf+.62)); bench(k,1.7,.36,.45); k.pop()
    k.push((5.0,0,zf+1.6)); [k.push((x,y,0),0,0,0) or stack(k) or k.pop() for x,y in ((0,0),)]; k.pop()
def steps(k,x,z): setattr(k,'single',True); k.block((x,.02,z+.42),(1.45,.16,.8),'block',ch=.05,jit=.05,g=.25); k.block((x+.1,-.03,z+1.2),(1.6,.14,.75),'block',yaw=.08,ch=.05,jit=.05,g=.35); setattr(k,'single',False)
def stack(k): 
    """cut peat stacked to dry"""
    for r in range(5 if not k.lod else 1):
        n=5 if not k.lod else 1
        for i in range(n): k.block(((i-(n-1)/2)*.26*(1-.06*r),.10+.17*r if not k.lod else .42,k.r.uniform(-.03,.03)),(.23 if not k.lod else 1.25,.15 if not k.lod else .85,.42),'burnt',ch=.025,jit=.018,yaw=k.r.uniform(-.06,.06),g=.55)
def posts(k,xs,z,h):
    """forked props carrying the overhang"""
    for x in xs: k.tube([(x,-.4,z),(x+k.r.uniform(-.05,.05),h*.5,z),(x,h,z)],[.12,.105,.10],'timber',7,minlod=.05); [k.tube([(x,h*.78,z),(x+s*.34,h+.12,z)],[.07,.05],'timber',5) for s in (-1,1)]; k.ccyl((x,0,z),.12,h)
    k.beam((min(xs)-.3,h+.09,z),(max(xs)+.3,h+.09,z),.17,.18,'timber',minlod=.05)
def lamp(k,x,y,z): k.push((x,y,z)); lantern_glass(k,.09,.2); k.pop(); k.anchor('light',(x,y+.1,z),(0,-1,0)); (k.tube([(x,y+.33,z),(x,y+.36,z-.34)],.012,'iron',4) if not k.lod else None)
def house_b(k):
    """small round-shouldered croft with a stone porch, a boulder built into its wall"""
    W,D,h,zf,ck=6.4,4.8,1.95,2.4,1.15; walls3(k,W,D,h,zf,cheek=ck)
    with face(k,(0,0,zf),0): front(k,W,h+.15,.9,[(-1.5,1.2,1.0,.6)])
    turfroof(k,W/2+1.5,D/2+1.6,1.7,2.02,5.15,rc=2.3,n=46,brow=((.9,1.4,.28,1),),sink=1.35)
    if not k.burnt: k.push((W/2+1.75,0,-.6),np.pi/2); stack(k); k.push((1.35,0,.05)); stack(k); k.pop(); k.pop()
    shell_cols(k,W,D,h,1.0,(.9,1.08),zf); steps(k,.9,zf+.2)
    if k.burnt: mound(k,W-1.,D-1,.45); debris(k,W-1.5,D-1,10,h=.4); k.anchor('ember',(.5,.5,0),(0,1,0)); return
    smokehood(k,(-.3,5.25,0),r=.24); posts(k,[-3.0,-.15,1.95,3.0],zf+.98,1.90); skull(k,(1.95,1.60,zf+1.12),.85); lamp(k,1.85,1.66,zf+.42)
    k.push((-2.2,0,zf+1.9),.2); stack(k); k.pop(); k.push((-1.5,0,zf+.62)); bench(k,1.3,.34,.42); k.pop()
def house_c(k):
    """store and cheese house: gable front in timber, turf to the ground on both sides"""
    W,D,h=4.4,7.0,1.35; X=W/2+.5; yr=4.15; A=W/2+2.35; gz=D/2-.55; zf,zb=D/2+.35,-D/2-.25
    fieldwall(k,(X,D/2),(X,-D/2),h,th=.95,both=True,cap=k.burnt,end=(1,1)); fieldwall(k,(-X,-D/2),(-X,D/2),h,th=.95,both=True,cap=k.burnt,end=(1,1))
    V_=lambda x:1-(abs(x)/A)**(1/1.05); T=lambda v:-.25+(yr+.42)*(1-(1-v)**1.25); under=lambda x:T(V_(x))-.40
    for zz,yaw in ((gz,0),(-gz,np.pi)):
        with face(k,(0,0,zz),yaw):
            n=16 if not k.lod else 4; w=W/n
            for i in range(n):
                x0=-W/2+w*i; x1=x0+w; y0,y1=under(x0),under(x1); lo=1.98 if yaw==0 and abs((x0+x1)/2)<.58 and not k.lod else 0
                if k.burnt and k.r.uniform()<.4: y0=min(y0,k.r.uniform(.5,1.8)); y1=min(y1,y0+k.r.uniform(-.2,.2))
                if min(y0,y1)<lo+.05: continue
                z=(i%2)*.022*(k.lod==0); u=k.r.uniform(0,1); m='burnt' if k.burnt else 'planks'; k.quad(m,[(x0,lo,z),(x1,lo,z),(x1,y1,z),(x0,y0,z)],uv=[[u,0],[u+w/1.6,0],[u+w/1.6,-y1/1.6],[u,-y0/1.6]],two=k.burnt,aoff=.2,g=.08)
                if not k.lod and not k.burnt: k.beam((x0,lo,.035),(x0,y0-.02,.035),.05,.035,'planks',up=(0,0,1),ch=0,skip='bse')
            if not k.burnt and yaw==0: k.quad('burnt',[(-.6,0,-.15),(.6,0,-.15),(.6,2,-.15),(-.6,2,-.15)],g=0,ao=.12)
            if yaw==0: [k.beam((s*.67,-.2,.06),(s*.67,2.02,.06),.17,.18,TB(k),up=(0,0,1),minlod=.05) for s in (-1,1)]
            k.beam((-1.95,2.09,.07),(1.95,2.09,.07),.17,.18,TB(k),minlod=.05); k.beam((0,2.6,.06),(0,yr-.1,.06),.15,.15,TB(k),up=(0,0,1),minlod=.05)
            if yaw==0 and not k.burnt: 
                k.door((0,0,.0),1.12,1.93,frame=False); [k.window((x,2.62,.05),.5,.45,shutters=False,frame=.08,depth=-.01) for x in (-.72,.72)]
                if not k.lod: k.quad('carving',[(-1.6,2.005,.17),(1.6,2.005,.17),(1.6,2.175,.17),(-1.6,2.175,.17)],uv=[[0,.86],[1,.86],[1,.765],[0,.765]],g=0)
    if k.burnt: 
        k.push((0,0,0),np.pi/2); from_br(k,D-1,W+.6,h,np.arctan2(2.75,W/2+.55)); k.pop(); mound(k,W-.6,D-1.4,.4); debris(k,W-1,D-2,10,h=.4); k.anchor('ember',(0,.5,0),(0,1,0)); [k.cbox((s*X,h/2,0),(.95,h,D)) for s in (-1,1)]; k.cbox((0,h,-gz),(W,2*h,.3)); [k.cbox((s*1.4,h,gz),(1.5,2*h,.3)) for s in (-1,1)]; return
    # one turf blanket, ground to ridge to ground
    m=17 if not k.lod else 7; n=10 if not k.lod else 3; t=np.linspace(-1,1,m); zs=np.linspace(zb,zf,n); vv=1-abs(t); XX=np.sign(t)*A*(1-vv)**1.05; YY=T(vv); P=np.array([[(x,y,z) for z in zs] for x,y in zip(XX,YY)]); L=np.concatenate([[0],np.cumsum(np.hypot(np.diff(XX),np.diff(YY)))])
    if not k.lod: q=noise3(P.reshape(-1,3),.5,1).reshape(P.shape[:2])*.12+noise3(P.reshape(-1,3),1.4,0).reshape(P.shape[:2])*.05; q[[0,-1]]=0; P[...,1]+=q; P[...,0]+=np.sign(t)[:,None]*q*.5; P[:,[0,-1],1]-=.07
    G=np.clip(.10+noise3(P.reshape(-1,3),.3,2).reshape(P.shape[:2])*.5,0,1); k.grid('turf',P,np.stack([np.tile(zs/2.2,(m,1)),np.tile(L[:,None]/2.2,(1,n))],-1),flip=np.cross(P[m//2,1]-P[m//2,0],P[m//2+1,0]-P[m//2,0])[1]<0,g=G,aoff=.15)
    for j,sg in ((0,-1),(-1,1)):   # cut edge of the turf, then the solid bank below the wall top
        z=zs[j]
        for i in range(m-1):
            a,b=P[i,j],P[i+1,j]; f=lambda p:V(p[0]*.93,p[1]-.42,z) if abs(p[0])<W/2+.9 else V(p[0],-.4,z-sg*.0)
            q=[f(a),f(b),b,a]; k.quad('turf',q if sg>0 else q[::-1],n=(0,0,sg),g=.25,aoff=.1)
        for s in (-1,1):   # barge boards follow the curve
            xs=np.linspace(W/2+.75,.0,4); pts=[V(s*x,under(x)+.13,z+sg*.05) for x in xs]; [k.beam(p,q+(q-p)*.02,.06,.26,'planks',ch=.012,minlod=.05) for p,q in zip(pts[:-1],pts[1:])]
            a,b=[(s*x,under(x)+.06) for x in (W/2+.4,0)]; zi=sg*(gz-.05); q=[(a[0],a[1],z),(a[0],a[1],zi),(b[0],b[1],zi),(b[0],b[1],z)]; k.quad('planks',q,n=(-s*.7,-.7,0),ao=.35); k.quad('planks',q[::-1],n=(-s*.7,-.7,0),ao=.35)
    for s in (-1,1): k.beam((s*.40,yr-.55,zf+.10),(-s*.42,yr+.75,zf+.10+.05*s),.10,.13,'timber',taper=.6,minlod=.05)
    skull(k,(0,yr-.38,zf+.24),.95); lamp(k,.98,1.62,gz+.42); steps(k,0,gz+.1); k.cbox((0,1.5,0),(W+2.0,3.0,2*gz)); k.push((-1.55,0,D/2+.55)); barrel(k,.29,.8); k.pop(); basket(k,(1.6,0,D/2+.6),.27,.28)
def from_br(k,L,S,y,p): from tolven_houses import burnt_roof; burnt_roof(k,L,S,y,p,keep=.5)
def fold(k,gate=False):
    """8 m of drystone fold wall that tiles; both ends stop flush at x=+-4"""
    if not gate: fieldwall(k,(-4,0),(4,0),1.25,th=.95,batter=.14,course=.33); k.cbox((0,.6,0),(8,1.3,.95)); return
    fieldwall(k,(-4,0),(-1.35,0),1.25,th=.95,batter=.14,course=.33,end=(0,1)); fieldwall(k,(1.35,0),(4,0),1.25,th=.95,batter=.14,course=.33,end=(1,0)); [k.cbox((s*2.67,.6,0),(2.65,1.3,.95)) for s in (-1,1)]
    [k.beam((s*1.22,-.4,0),(s*1.24,1.75,0),.20,.22,'timber',minlod=.05) for s in (-1,1)]; [k.tube([(-1.45,y,.17+.02*np.sin(y*9)),(1.42,y+k.r.uniform(-.05,.05),.17)],.05,'timber',6,minlod=.02) for y in (.35,.72,1.08)]; k.beam((-1.1,.30,.24),(1.1,1.10,.24),.07,.06,'timber'); k.anchor('gate',(0,0,.6),(0,0,1),width=2.3,height=2)
def foldc(k):
    """curved corner of the fold: quarter turn, radius 3; ends at (-3,0) heading -x... see joins"""
    n=4; R=3.0
    for i in range(n): a0,a1=np.pi/2*i/n,np.pi/2*(i+1)/n; p=lambda a:(R*np.sin(a),R*np.cos(a)-R); a,b=p(a0),p(a1); fieldwall(k,a,b,1.25,th=.95,batter=.14,course=.33); m=((a[0]+b[0])/2,(a[1]+b[1])/2); k.push((m[0],0,m[1]),(a0+a1)/2); k.cbox((0,.6,0),(1.25,1.3,.95)); k.pop()
    k.anchor('join',(0,0,0),(-1,0,0)); k.anchor('join',(R,0,-R),(0,0,-1))
def cairn(k,H=1.9,R=1.0,arm=False):
    """regret-stones: one laid for every word taken back, small ones wedged between"""
    r=k.r; prof=lambda f:R*(1-f)**.74*(1+.10*np.sin(f*5))
    if k.lod: k.lathe([(prof(0)*1.12,-.2),(prof(.2)*1.03,H*.2),(prof(.5)*1.03,H*.5),(prof(.8),H*.8),(0,H*1.04)],8,'stone',jag=lambda a,i:.05*np.sin(a*3+i),g=.2); (k.beam((0,H*.8,0),(.05,H+1.3,0),.08,.08,'timber',minlod=0) if arm else None); return k.ccyl((0,0,0),R,H)
    k.lathe([(prof(f)*.80,H*f-.2*(f==0)) for f in (0,.25,.5,.75,.92)],9,'stone',g=0,b=0); y=-.06; k.single=True
    while y<H*.90:
        f=max(0,y/H); rr=prof(f); c=r.uniform(.15,.29)*(1-.35*f); a=r.uniform(0,6.3); a1=a+2*np.pi
        while a<a1-.05:
            w=r.uniform(.24,.62)*(1-.35*f); da=min(w/max(rr,.12),a1-a); w=da*rr; cc=c*r.uniform(.80,1.22); am=a+da/2; ro=rr*r.uniform(.84,.93); k.push((ro*np.cos(am),y+cc/2+r.uniform(-.02,.03),ro*np.sin(am)),-am+np.pi/2+r.uniform(-.22,.22),r.uniform(-.16,.10),r.uniform(-.10,.10)); k.block((0,0,0),(w*1.02,cc,r.uniform(.30,.46)),'block',ch=min(cc,w)*.2,jit=.035,g=.16,skip='s'); k.pop(); a+=da
        y+=c*.93
    for i,(sx,sy,sz) in enumerate(((.44,.17,.36),(.30,.13,.25),(.17,.10,.15))): k.block((r.uniform(-.03,.03),H*(.90+.065*i)+.03,r.uniform(-.03,.03)),(sx*R**.5,sy,sz*R**.5),'block',yaw=r.uniform(0,3),ch=.035,jit=.03,g=.25)
    for i in range(14): a=r.uniform(0,6.3); d=R*r.uniform(1.0,1.6); q=r.uniform(.10,.26); k.block((d*np.cos(a),q*.2,d*np.sin(a)),(q*1.5,q*.7,q),'plaster' if r.uniform()<.12 else 'block',yaw=r.uniform(0,6),pitch=r.uniform(-.3,.3),roll=r.uniform(-.3,.3),ch=q*.14,jit=.02,g=.15)
    k.single=False
    if arm: k.tube([(0,H*.8,0),(.05,H+1.3,0)],[.045,.03],'timber',6); [k.grid('cloth',[[(.05+.62*u,H+1.18-j*.30-v*.17-.10*u*u,.10*np.sin(u*4+j)*u) for u in (0,.33,.66,1)] for v in (0,1)],[[(a_+.05*u,b_+.03*v) for u in (0,.33,.66,1)] for v in (0,1)],two=True,g=.35) for j,(a_,b_) in enumerate(((.02,.42),(.52,.42),(.60,.60)))]
    k.ccyl((0,0,0),R,H); k.anchor('lay_stone',(0,0,R+.6),(0,0,-1))
def cairn_row(k):
    """long low regret-wall: generations of small stones laid along a line, the newest still white"""
    r=k.r; hh=lambda x:.34+.46*np.exp(-(x/2.2)**2)+.06*np.sin(x*3.1); zc=lambda x:.12*np.sin(x*1.6); n=13 if not k.lod else 5; X=np.linspace(-3.7,3.7,n); T=np.linspace(-1,1,7 if not k.lod else 3)
    k.grid('stone',[[(x,-.1+max(0,hh(x)*np.sqrt(max(0,1-(x/3.75)**4))*(1-abs(t)**1.6)),zc(x)+t*.72) for x in X] for t in T],[[(x/2.4,t*.9/2.4) for x in X] for t in T],flip=True,g=.25); k.single=True
    for i in range(125 if not k.lod else 0):
        x=r.uniform(-3.6,3.6); t=np.clip(r.normal(0,.42),-1,1); y=-.1+hh(x)*np.sqrt(max(0,1-(x/3.75)**4))*(1-abs(t)**1.6); s=r.uniform(.16,.42); k.block((x,y+s*.12,zc(x)+t*.72),(s,s*r.uniform(.35,.6),s*r.uniform(.6,.95)),'plaster' if r.uniform()<.09 else 'block',yaw=r.uniform(0,6.3),pitch=r.uniform(-.35,.35)+t*.5,roll=r.uniform(-.3,.3),ch=s*.12 if s>.27 else 0,jit=.025,g=.1,skip='b')
    k.single=False; k.cbox((0,.35,0),(7,.8,1.1)); k.anchor('lay_stone',(0,0,1.3),(0,0,-1))
def shelter(k):
    """hoarback shelter: the beasts stand 5 m tall, so this is the biggest roof in Skerrow. Stone back, whole trunks, turf lean-to, hay crib"""
    W,D=13.0,8.6; HB,HF=4.3,6.5; zb,zf=-D/2,D/2; fieldwall(k,(W/2,zb),(-W/2,zb),2.7,th=1.2,cap=False,cell=1.3)
    for s in (-1,1): a,b=(s*W/2,zb),(s*W/2,-.4); a,b=(b,a) if s>0 else (a,b); fieldwall(k,a,b,1.6 if s>0 else 2.7,h1=2.7 if s>0 else 1.6,th=1.0,end=((1,0) if s>0 else (0,1)),cell=1.3)
    xs=np.linspace(-W/2+.4,W/2-.4,4); zp=zf-.6; yp=HB+(HF-HB)*(zp-zb)/D-.25
    for x in xs:
        k.tube([(x,-.6,zp),(x+k.r.uniform(-.12,.12),yp*.5,zp+k.r.uniform(-.08,.08)),(x,yp-.12,zp)],[.27,.23,.20],'timber',8,minlod=.05); [k.tube([(x,yp-1.5,zp),(x+s*1.0,yp-.05,zp)],[.13,.09],'timber',6,minlod=.05) for s in (-1,1)]; k.ccyl((x,0,zp),.28,yp)
        k.tube([(x,2.4,zb+.1),(x,HB-.3,zb+.1)],.17,'timber',7,minlod=.05)
    k.tube([(-W/2-.4,yp,zp),(0,yp+.04,zp),(W/2+.4,yp,zp)],[.20,.22,.18],'timber',8,minlod=.05); k.tube([(-W/2-.4,HB-.28,zb+.1),(W/2+.4,HB-.28,zb+.1)],.18,'timber',7,minlod=.05)
    f=lambda x,v:V(x,HB-.18+(HF-HB+.36)*v,zb-.7+(D+1.4)*v); [k.tube([f(x,.0)-V(0,.02,0),f(x,1.0)-V(0,.02,0)],[.12,.10],'timber',6) for x in (np.linspace(-W/2,W/2,9) if not k.lod else ())]
    n=17 if not k.lod else 5; vs=np.linspace(0,1,8 if not k.lod else 3); X=np.linspace(-W/2-.6,W/2+.6,n); dip=lambda x:-.22*np.sin(np.pi*(x+W/2+.6)/(W+1.2)); P=np.array([[f(x,v)+V(0,.52,0) for x in X] for v in vs]); q=noise3(P.reshape(-1,3),.45,1).reshape(P.shape[:2]); P[...,1]+=q*.13*(k.lod==0)+dip(X); P[:,[0,-1],1]-=.16
    G=np.clip(.10+noise3(P.reshape(-1,3),.3,2).reshape(P.shape[:2])*.5,0,1); k.grid('turf',P,np.stack([P[...,0]/2.2,P[...,2]/2.2],-1),flip=np.cross(P[0,1]-P[0,0],P[1,0]-P[0,0])[1]<0,g=G,aoff=.2); B=np.array([[f(x,v)+V(0,.10+dip(x),0) for x in X] for v in vs]); k.grid('planks',B,np.stack([B[...,0]/1.6,B[...,2]/1.6],-1),flip=np.cross(B[0,1]-B[0,0],B[1,0]-B[0,0])[1]>0,g=.1)
    for row,rb,nn in ((P[-1],B[-1],1),(P[0],B[0],-1)): [k.quad('turf',[rb[i],rb[i+1],row[i+1],row[i]] if nn>0 else [rb[i+1],rb[i],row[i],row[i+1]],n=(0,0,nn),g=.3,aoff=.1) for i in range(n-1)]
    for j,nn in ((0,-1),(-1,1)): [k.quad('turf',[B[i,j],B[i+1,j],P[i+1,j],P[i,j]] if nn<0 else [B[i+1,j],B[i,j],P[i,j],P[i+1,j]],n=(nn,0,0),g=.3,aoff=.1) for i in range(len(vs)-1)]
    for i in range(0,n-1,4): k.beam(P[-1,i]+V(0,.04,-.08),P[-1,min(n-1,i+4)]+V(0,.06,-.08),.15,.15,'timber')
    # crib as tall as a man, stone trough, a post rubbed smooth
    k.push((-2.6,0,zb+1.9)); [k.beam((-1.9+i*.42,.8,-.6),(-1.9+i*.42,2.4,.4),.07,.07,'timber',minlod=.2) for i in range(10)]; [k.beam((-2.05,y,z),(2.05,y,z),.13,.13,'timber',minlod=.05) for y,z in ((.8,-.6),(2.4,.4))]; [k.beam((x,-.3,.32),(x,2.5,.32),.17,.17,'timber',minlod=.05) for x in (-2.0,2.0)]; xs=np.linspace(-1.85,1.85,9 if not k.lod else 3); vv=(0,.4,.8,1.2); k.grid('thatch',[[(x,.95+1.3*v+.12*np.sin(x*3+v*3),-.72+.62*v+.14*np.sin(x*2.6)) for x in xs] for v in vv],[[(x,v*1.5) for x in xs] for v in vv],g=.08,two=True); k.pop()
    k.push((3.4,0,zb+1.7)); k.block((0,.5,0),(3.2,.95,1.1),'block',ch=.07,g=.3,skip='t'); k.quad('ice',[(-1.4,.86,.4),(1.4,.86,.4),(1.4,.86,-.4),(-1.4,.86,-.4)],n=(0,1,0),ao=.25); [k.block((0,.93,s*.46),(3.2,.2,.2),'block',ch=.03,g=.3) for s in (-1,1)]; [k.block((s*1.5,.93,0),(.2,.2,.72),'block',ch=.03,g=.3) for s in (-1,1)]; k.pop()
    k.tube([(5.0,-.4,1.6),(5.05,1.5,1.6),(4.95,3.1,1.6)],[.24,.19,.22],'timber',8,minlod=.05); k.ccyl((5.0,0,1.6),.25,3)
    k.cbox((0,1.3,zb),(W,2.7,1.2)); [k.cbox((s*W/2,1.0,zb/2-.2),(1.0,2.3,D/2-.4)) for s in (-1,1)]; k.cbox((-2.6,1.2,zb+1.8),(4.2,2.4,1.1)); k.cbox((3.4,.5,zb+1.7),(3.2,1.0,1.1)); k.anchor('beast',(-2.6,0,1.0),(0,0,-1)); k.anchor('beast',(3.0,0,1.0),(0,0,-1)); k.anchor('hay',(-2.6,1.8,zb+2.4),(0,0,1))
def tent(k):
    """felt tent of the summer pastures: round, laced, painted ring over the door"""
    R=2.3; n=26 if not k.lod else 10; vs=[(1.0,-.1),(1.02,.45),(1.0,1.05),(.93,1.5),(.72,1.95),(.44,2.35),(.17,2.68)]; vs=vs if not k.lod else [vs[0],vs[2],vs[4],vs[6]]; th=np.linspace(0,2*np.pi,n+1); gap=.24; P=[];U=[]
    for r,y in vs:
        row=[];ur=[]
        for a in th: sg=(1-.045*np.cos(a*8)**2*(y>.3)*(k.lod==0)); row.append((R*r*sg*np.sin(a),y-.04*np.cos(a*8)**2*(y>1),R*r*sg*np.cos(a))); ur.append((a/(2*np.pi)*3%1.0001 if False else abs((a/(2*np.pi)*8)%2-1),y/3))
        P.append(row);U.append(ur)
    k.uvbox=FELT; k.grid('cloth',P,U,g=.12,flip=False,aoff=.05); k.uvbox=None
    # door flap with the ring, straps, poles
    k.uvbox=None; k.push((0,0,R*1.02)); k.quad('cloth',[(-.55,0,.03),(.55,0,.03),(.48,1.62,-.08),(-.48,1.62,-.08)],uv=[[.03,.485],[.47,.485],[.47,.03],[.03,.03]],g=.1); [k.beam((s*.62,-.1,.03),(s*.52,1.72,-.09),.09,.09,'timber',minlod=.05) for s in (-1,1)]; k.beam((-.66,1.72,-.08),(.66,1.72,-.08),.10,.12,'timber',minlod=.05); k.anchor('door',(0,0,.6),(0,0,1),width=1.0,height=1.6); k.pop()
    for y,r in ((.55,1.03),(1.18,1.0)): k.tube([(R*r*np.sin(a),y,R*r*np.cos(a)) for a in np.linspace(.3,2*np.pi-.3,28)],.022,'thatch',4,cap=False,minlod=.05)
    k.tube([(R*.18*np.sin(a),2.70,R*.18*np.cos(a)) for a in np.linspace(0,2*np.pi,11)],.05,'timber',5,cap=False,minlod=.02); [k.tube([(R*.17*np.sin(a),2.62,R*.17*np.cos(a)),(-R*.10*np.sin(a),3.35+.1*np.sin(a*3),-R*.10*np.cos(a))],[.035,.022],'timber',5,minlod=.02) for a in np.arange(7)*2*np.pi/7]
    for i in range(10): a=i*2*np.pi/10+.3; (k.block((R*1.10*np.sin(a),.08,R*1.10*np.cos(a)),(.38,.2,.28),'block',yaw=a,ch=.05,jit=.05) if abs(((a+np.pi)%(2*np.pi))-np.pi)>.45 else None)
    k.anchor('smoke',(0,2.8,0),(0,1,0)); k.ccyl((0,0,0),R*1.02,2.6)
H=dict(warp=.05,wf=.18,moss=.6,damp=.4)
S_=dict(warp=0.,moss=.5,damp=.3)
ALL=[('sker_house_a',house_a,dict(H,burnt=True,seed=3,note='long hall with byre; back eave comes down to the hill, sink the back 0.5 m into a slope if you can')),('sker_house_b',house_b,dict(H,burnt=True,seed=6,note='croft, boulder built into the right wall')),('sker_house_c',house_c,dict(H,burnt=True,seed=9,note='store house, gable front, turf to the ground both sides')),
('fold_wall',fold,dict(S_,seed=2,note='8 m along x, tiles; foot -0.4 m')),('fold_wall_gate',lambda k:fold(k,True),dict(S_,seed=5,note='8 m along x with a hurdle gate')),('fold_wall_corner',foldc,dict(S_,seed=7,note='quarter turn, radius 3 m, see join anchors')),
('regret_cairn_a',lambda k:cairn(k,1.9,1.0),dict(S_,seed=4)),('regret_cairn_b',lambda k:cairn(k,1.25,.8),dict(S_,seed=8)),('regret_cairn_c',lambda k:cairn(k,2.9,1.35,arm=True),dict(S_,seed=11)),('regret_row',cairn_row,dict(S_,seed=12,note='7 m long low bank of laid stones')),
('hoarback_shelter',shelter,dict(H,warp=.04,seed=13,note='open to +z, 5.9 m clear at the front, room for two hoarbacks')),('felt_tent',tent,dict(S_,seed=14,damp=.3))]
if __name__=='__main__': emit('skerrow',ALL)
