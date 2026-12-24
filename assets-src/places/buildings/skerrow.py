"""Skerrow: turf-roofed steading of the hoarback herders, half sunk in the hill. y=0 is the ground outside the door."""
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../lib'))
from out import *; from shell import *; from tolven_houses import clad; from tolven_town import basket,barrel,bench; from props import lantern_glass
def fieldwall(k,a,b,h,th=.9,course=.34,batter=.16,cap=True,h1=None,rag=.03,g=.2,both=True,end=(0,0)):
    """drystone wall of real stones laid in courses, faces lean in. a,b=(x,z), front = +normal"""
    a=np.asarray(a,float);b=np.asarray(b,float);L=np.linalg.norm(b-a);d=(b-a)/L; k.push((a[0],0,a[1]),np.arctan2(-d[1],d[0])); h1=h if h1 is None else h1; H=lambda x:h+(h1-h)*x/L
    if k.lod:
        for s in ((1,-1) if both else (1,)):
            P=[(0,-.4,s*th/2),(L,-.4,s*th/2),(L,H(L),s*(th/2-batter)),(0,H(0),s*(th/2-batter))]; k.quad('stone',P if s>0 else P[::-1],g=g)
        k.quad('stone',[(0,H(0),th/2-batter),(L,H(L),th/2-batter),(L,H(L),-th/2+batter),(0,H(0),-th/2+batter)],g=g+.3); [k.quad('stone',[(x,-.4,-s*th/2),(x,-.4,s*th/2),(x,H(x),s*(th/2-batter)),(x,H(x),-s*(th/2-batter))][::1],g=g) for x,s in ((0,1),(L,-1))]; k.pop(); return
    # a packed core so nothing shows through, then face stones
    for s in ((1,-1) if both else (1,)):
        P=[(0,-.4,s*(th/2-.10)),(L,-.4,s*(th/2-.10)),(L,H(L)-.03,s*(th/2-batter-.10)),(0,H(0)-.03,s*(th/2-batter-.10))]; k.quad('stone',P if s>0 else P[::-1],g=.1,ao=.22)
        y=-.12; r=0
        while y<max(h,h1)-.05:
            ch=course*k.r.uniform(.8,1.15); x=-.0 if r%2 else -.12*0; f=np.clip(y/max(h,h1),0,1)
            while x<L-.02:
                w=min(k.r.uniform(.38,.82),L-x); w=L-x if L-x-w<.22 else w
                if y<H(x+w/2)-.10: hh=min(ch,H(x+w/2)-y+.06); dp=k.r.uniform(.30,.42); k.block((x+w/2,y+hh/2,s*(th/2-batter*f-dp/2+k.r.uniform(-.02,.035))),(w-.012,hh-.012,dp),'stone',ch=min(hh,w)*.17,jit=.028,skip='b' if False else ('s' if s>0 else 'e'),g=g,roll=k.r.uniform(-.03,.03))
                x+=w
            y+=ch;r+=1
    if cap:
        x=0
        while x<L-.05:
            w=k.r.uniform(.5,.95); w=L-x if L-x-w<.3 else min(w,L-x); k.block((x+w/2,H(x+w/2)+.04,k.r.uniform(-.03,.03)),(w-.015,.17,th-2*batter+k.r.uniform(.0,.14)),'stone',ch=.035,jit=.03,g=g+.22,roll=k.r.uniform(-.03,.03),yaw=k.r.uniform(-.03,.03)); x+=w
    for x,s in ((0,-1),(L,1)):
        if end[0 if s<0 else 1]: [k.block((x-s*.17,y,0),(.36,.36,th-2*batter*(y/h)+.02),'stone',ch=.06,jit=.02,g=g,skip='b') for y in np.arange(.05,H(x),.37)]
    k.pop()
def bank(k,a,b,h,n=30,side=1.0,top=.5):
    """turf-covered stone bank hugging a house: outline half sizes a,b, sloping down to the ground"""
    pass
def turfroof(k,a,b,c,ye,yr,rc=1.2,up=.0,n=46,brow=(),th=.42,g=.10,ground=(),sag=.0):
    """turf shell. ground: list of (angle centre, width, dy) lowering the eave until it meets the hill"""
    n=n if not k.lod else 20; O,per=rrect(a,b,rc,n); E=np.stack([O[:,0],np.full(n+1,ye),O[:,1]],1); Rx=np.clip(O[:,0],-c,c); R=np.stack([Rx,yr+up*(Rx/max(c,.1))**2-sag*(1-(Rx/max(c,.1))**2),0*Rx],1); lift=np.zeros(n+1)
    for x0,w,h,s in brow: lift+=h*np.exp(-((O[:,0]-x0)/w)**4)*(O[:,1]*s>b*.7)
    for x0,z0,w,h in ground: lift-=h*np.exp(-(((O[:,0]-x0)**2+(O[:,1]-z0)**2)/w**2)**1.5)
    if k.burnt:
        from lowlantern import rafters
        rafters(k,E+V(0,.05,0),R,.45); shellroof(k,E,R,per,'burnt',th*.6,g=0,nv=6,soffit=.3,hole=lambda x,y,z:noise3(np.array([[x,y*.6,z]]),.22,1)[0]>-.30,lump=.12); return
    P=shellroof(k,E,R,per,'turf',th,g=g,lift=lift,sw=.06,lump=.10,rag=.07,soffit=1.5,moss=.5); X=np.linspace(-c-.1,c+.1,9 if not k.lod else 4)
    ry=lambda x:yr+th*.5+up*(x/max(c,.1))**2-sag*(1-(np.clip(x/max(c,.1),-1,1))**2); W=.75; sl=np.arctan2(yr-ye,b); ts=np.linspace(-1,1,5 if not k.lod else 3)
    k.grid('turf',[[(x,ry(x)+.03-abs(t)**1.4*W*np.sin(sl),t*W*np.cos(sl)) for t in ts] for x in X],[[(t*W/2.2,x/2.2) for t in ts] for x in X],flip=False if True else True,g=g,aoff=.2)
    # weights: split logs pegged along the eave and stones on ropes
    if not k.lod:
        for i in range(0,n,1):
            p=P[4,i]; q=P[4,i+1]
            if k.r.uniform()<.0: k.beam(p,q,.1,.1,'timber')
    return P,E,lift
def tuft(k,p,n=5,h=.42,w=.5):
    """grass and seed heads standing on the roof"""
    if k.lod: return
    for i in range(n):
        a=k.r.uniform(0,6.3); q=V(p[0]+k.r.normal(0,.22),p[1]-.04,p[2]+k.r.normal(0,.22)); hh=h*k.r.uniform(.6,1.25); d=V(np.cos(a),0,np.sin(a))*.018; tip=q+V(k.r.uniform(-.16,.16),hh,k.r.uniform(-.16,.16)); m=q*.5+tip*.5-V(0,0,0); k.add('turf',[q-d,q+d,m+d*.8,m-d*.8,tip],np.tile(V(0,1,0),(5,1)),[[0,0],[.03,0],[.03,.1],[0,.1],[.015,.2]],[[0,1,2],[0,2,3],[3,2,4],[2,1,0],[3,2,0],[4,2,3]],g=.25,ao=.85)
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
def cheeks(k,W,D,h,zf,th=1.05,back=True):
    """stone walls: two cheeks beside the front, long sides and back, sunk to -1 at the back"""
    for s in (-1,1):
        a,b=((s*(W/2+th/2),zf),(s*(W/2+th/2),-D/2)); 
        fieldwall(k,a if s>0 else b,b if s>0 else a,h,th=th,both=False,h1=h,cap=False,course=.42) if False else None
def shell_cols(k,W,D,h,th,door,zf):
    x,w=door; 
    if k.burnt:
        a=x-w/2+W/2;b=W/2-x-w/2; [k.cbox(c,s) for c,s in (((-W/2+a/2,h/2,zf),(a,h,.3)),((W/2-b/2,h/2,zf),(b,h,.3)),((0,h/2,-D/2-th/2),(W+2*th,h,th)),((-W/2-th/2,h/2,0),(th,h,D+th)),((W/2+th/2,h/2,0),(th,h,D+th)))]
    else: k.cbox((0,h/2+.4,-(D/2-zf)/2),(W+2*th,h+.8,D/2+zf+th))
def walls3(k,W,D,h,zf,th=1.0,cheek=1.2):
    """U of drystone round the house; front ends flank the timber front"""
    X=W/2+th/2; bh=h if not k.burnt else h*.9
    fieldwall(k,(X,zf+cheek),(X,-D/2-th*.5),bh,th=th,course=.40,both=k.burnt,cap=k.burnt,end=(1,0)); fieldwall(k,(-X,-D/2-th*.5),(-X,zf+cheek),bh,th=th,course=.40,both=k.burnt,cap=k.burnt,end=(0,1)); fieldwall(k,(X,-D/2-th/2),(-X,-D/2-th/2),bh,th=th,course=.42,both=k.burnt,cap=k.burnt)
def inwall(k,W,D,h,zf,cheek): 
    """inner faces of the cheeks beside the front"""
    for s in (-1,1): 
        a,b=(s*W/2,zf),(s*W/2,zf+cheek); a,b=(a,b) if s<0 else (b,a); k.push((0,0,0)); fieldwall(k,a if s<0 else a,b if s<0 else b,h,th=.36,batter=.03,course=.38,both=False,cap=False); k.pop()
def house_a(k):
    """the long hall: people at one end, beasts at the other, roof to the ground behind"""
    W,D,h,zf,ck=11.0,4.6,2.05,2.3,1.1; walls3(k,W,D,h,zf,cheek=ck)
    with face(k,(0,0,zf),0): front(k,W,h+.15,-2.2,[(.6,1.2,1.0,.6),(-4.4,1.2,.8,.55)]); 
    if not k.burnt: 
        with face(k,(3.7,0,zf+.03),0): k.door((0,0,0),1.5,1.7,anchor='byre_door',iron=True)
    turfroof(k,W/2+1.55,D/2+1.75,4.4,1.78,5.05,rc=1.5,sag=.16,n=54,brow=((-2.2,1.5,.30,1),(3.7,1.4,.18,1)),ground=((-6.5,-4,2.6,1.2),(0,-4.1,7.5,1.1),(6.5,-4,2.6,1.2)))
    shell_cols(k,W,D,h,1.0,(-2.2,1.08),zf); steps(k,-2.2,zf+.2)
    if k.burnt: mound(k,W-1.,D-1,.45); debris(k,W-2,D-1,14,h=.4); k.anchor('ember',(1,.5,0),(0,1,0)); return
    smokehood(k,(-1.2,5.15,0)); skull(k,(-2.2,2.62,zf+1.55),1.15); posts(k,[-5.35,-3.3,-1.1,1.7,5.35],zf+1.22,2.02); tufts(k,W,D,5.0,1.9)
    lamp(k,-1.25,1.72,zf+.42); k.push((1.3,0,zf+.62)); bench(k,1.7,.36,.45); k.pop()
    k.push((5.0,0,zf+1.6)); [k.push((x,y,0),0,0,0) or stack(k) or k.pop() for x,y in ((0,0),)]; k.pop()
def steps(k,x,z): k.block((x,.02,z+.42),(1.5,.16,.8),'stone',ch=.05,jit=.04,g=.3); k.block((x+.1,-.03,z+1.2),(1.7,.14,.75),'stone',yaw=.08,ch=.05,jit=.04,g=.4)
def stack(k): 
    """cut peat stacked to dry"""
    for r in range(5 if not k.lod else 1):
        n=5 if not k.lod else 1
        for i in range(n): k.block(((i-(n-1)/2)*.26*(1-.06*r),.10+.17*r if not k.lod else .42,k.r.uniform(-.03,.03)),(.23 if not k.lod else 1.25,.15 if not k.lod else .85,.42),'burnt',ch=.025,jit=.018,yaw=k.r.uniform(-.06,.06),g=.55)
def posts(k,xs,z,h):
    """forked props carrying the overhang"""
    for x in xs: k.tube([(x,-.4,z),(x+k.r.uniform(-.05,.05),h*.5,z),(x,h,z)],[.12,.105,.10],'timber',7,minlod=.05); [k.tube([(x,h*.78,z),(x+s*.34,h+.12,z)],[.07,.05],'timber',5) for s in (-1,1)]; k.ccyl((x,0,z),.12,h)
    k.beam((min(xs)-.3,h+.09,z),(max(xs)+.3,h+.09,z),.17,.18,'timber',minlod=.05)
def tufts(k,W,D,yr,ye):
    for i in range(16): x=k.r.uniform(-W/2,W/2);t=k.r.uniform(.0,.8);s=k.r.choice([-1,1]); tuft(k,(x*(1-.25*(1-t)),yr-(yr-ye)*t+.18,s*(D/2+1.7)*t),4)
def lamp(k,x,y,z): k.push((x,y,z)); lantern_glass(k,.09,.2); k.pop(); k.anchor('light',(x,y+.1,z),(0,-1,0)); (k.tube([(x,y+.33,z),(x,y+.36,z-.34)],.012,'iron',4) if not k.lod else None)
def house_b(k):
    """small round-shouldered croft with a stone porch, a boulder built into its wall"""
    W,D,h,zf,ck=6.4,4.8,1.95,2.4,1.15; walls3(k,W,D,h,zf,cheek=ck)
    with face(k,(0,0,zf),0): front(k,W,h+.15,.9,[(-1.5,1.2,1.0,.6)])
    turfroof(k,W/2+1.5,D/2+1.75,1.7,1.70,4.95,rc=2.3,n=44,brow=((.9,1.4,.32,1),),ground=((0,-4.2,4.5,1.15),(-4.6,-2.5,2.2,.9)))
    k.push((W/2+1.35,.45,-.4)); (k.rock((0,0,0),1.45,'stone',g=.35,flat=.85,sub=2)); k.pop()
    shell_cols(k,W,D,h,1.0,(.9,1.08),zf); steps(k,.9,zf+.2)
    if k.burnt: mound(k,W-1.,D-1,.45); debris(k,W-1.5,D-1,10,h=.4); k.anchor('ember',(.5,.5,0),(0,1,0)); return
    smokehood(k,(-.3,5.05,0),r=.24); posts(k,[-3.05,-.1,1.9,3.05],zf+1.26,1.93); skull(k,(.9,2.52,zf+1.62),.95); tufts(k,W,D,4.9,1.8); lamp(k,1.85,1.66,zf+.42)
    k.push((-2.2,0,zf+1.9),.2); stack(k); k.pop(); k.push((-1.5,0,zf+.62)); bench(k,1.3,.34,.42); k.pop()
def house_c(k):
    """store and cheese house: gable front in timber, turf to the ground on both sides"""
    W,D,h=4.4,7.0,1.35; X=W/2+.5
    fieldwall(k,(X,D/2),(X,-D/2),h,th=.95,course=.38,both=k.burnt,cap=k.burnt,end=(1,1)); fieldwall(k,(-X,-D/2),(-X,D/2),h,th=.95,course=.38,both=k.burnt,cap=k.burnt,end=(1,1))
    p=np.arctan2(2.75,W/2+.55); yr=h+2.75; 
    for zz,yaw in ((D/2-.55,0),(-D/2+.55,np.pi)):
        with face(k,(0,0,zz),yaw):
            f=lambda x:h+2.62*(1-abs(x)/(W/2+.5)); n=15 if not k.lod else 5; w=W/n; x=-W/2
            for i in range(n):
                xc=x+w*(i+.5); top=min(f(xc-w/2),f(xc+w/2)); lo=0
                if yaw==0 and abs(xc)<.56: lo=1.95
                if yaw==0 and abs(xc)<.40 and False: continue
                if k.burnt and k.r.uniform()<.4: top=min(top,k.r.uniform(.5,1.8))
                if top>lo+.1: k.beam((xc,lo,0),(xc,top,0),w-.012,.055,'burnt' if k.burnt else 'planks',up=(0,0,1),ch=0,jit=.005,minlod=0,skip='b' if not k.burnt else '')
            if not k.burnt: k.quad('burnt',[(-W/2,0,-.2),(W/2,0,-.2),(W/2,h+.3,-.2),(-W/2,h+.3,-.2)],g=0,ao=.12); k.tri('burnt',[(-W/2,h+.3,-.2),(W/2,h+.3,-.2),(0,yr-.2,-.2)],g=0)
            for s in (-1,1): k.beam((s*.66,-.2,.05),(s*.66,2.6,.05),.17,.18,TB(k),up=(0,0,1),minlod=.05) if yaw==0 else None
            k.beam((-1.6,2.06,.06),(1.6,2.06,.06),.17,.18,TB(k),minlod=.05); 
            if yaw==0 and not k.burnt: k.door((0,0,.0),1.12,1.93,frame=False); k.window((0,2.62,.02),.55,.5,shutters=False,frame=.08); (k.quad('carving',[(-1.5,1.98,.16),(1.5,1.98,.16),(1.5,2.15,.16),(-1.5,2.15,.16)],uv=[[0,.86],[1,.86],[1,.765],[0,.765]],g=0) if not k.lod else None)
    if k.burnt: 
        k.push((0,0,0),np.pi/2); from_br(k,D-1,W+.6,h,p); k.pop(); mound(k,W-.6,D-1.4,.4); debris(k,W-1,D-2,10,h=.4); k.anchor('ember',(0,.5,0),(0,1,0)); [k.cbox((s*X,h/2,0),(.95,h,D)) for s in (-1,1)]; k.cbox((0,h,-D/2+.55),(W,2*h,.3)); [k.cbox((s*1.4,h,D/2-.55),(1.5,2*h,.3)) for s in (-1,1)]; return
    # two turf slopes running out into the bank
    n=9 if not k.lod else 4; vs=np.linspace(0,1,8 if not k.lod else 4); zs=np.linspace(-D/2-.25,D/2+.35,n)
    for s in (-1,1):
        f=lambda v,z:V(s*(W/2+2.3)*(1-v)**1.05*1.0,-.25+(yr+.42)*(1-(1-v)**1.25),z); P=np.array([[f(v,z) for z in zs] for v in vs]); q=noise3(P.reshape(-1,3),.5,1).reshape(P.shape[:2]); P=P+(np.array([s*.6,.8,0])*(q*.11)[...,None] if not k.lod else 0); 
        U=np.stack([P[...,2]/2.2,np.array(vs)[:,None]*5.2/2.2*np.ones_like(P[...,2])],-1); G=np.clip(.12+noise3(P.reshape(-1,3),.3,2).reshape(P.shape[:2])*.5,0,1); k.grid('turf',P,U,flip=s>0,g=G,aoff=.2)
        for j,sg in ((0,-1),(-1,1)):   # thick front edge of turf over birch bark and boards
            for a in range(len(vs)-1): p0,p1=P[a,j],P[a+1,j]; dn=V(-s*.30,-.34,0); q=[p0+dn,p1+dn,p1,p0]; k.quad('turf',q if (s*sg>0) else q[::-1],n=(0,0,sg),g=.25,aoff=.1)
        k.beam((s*(W/2+.62),h-.22,D/2+.30),(0,yr+.08,D/2+.30),.09,.30,'planks',minlod=.05,ch=.015); k.beam((s*(W/2+.62),h-.22,-D/2-.2),(0,yr+.08,-D/2-.2),.09,.30,'planks',minlod=.05)
        a,b=V(s*(W/2+.5),h-.10,0),V(0,yr-.02,0); q=[a+V(0,0,D/2+.3),a+V(0,0,D/2-.7),b+V(0,0,D/2-.7),b+V(0,0,D/2+.3)]; k.quad('planks',q if s>0 else q[::-1],n=(-s*.7,-.7,0),ao=.35)
    k.beam((-.35,yr-.25,D/2+.42),(.42,yr+.62,D/2+.42),.1,.12,'timber',taper=.6); k.beam((.35,yr-.25,D/2+.36),(-.42,yr+.62,D/2+.36),.1,.12,'timber',taper=.6); skull(k,(0,yr-.42,D/2+.48),.95); [tuft(k,(k.r.uniform(-.8,.8),yr+.35,k.r.uniform(-3,3)),4) for i in range(8)]
    lamp(k,.95,1.75,D/2-.1); steps(k,0,D/2-.4); k.cbox((0,1.5,0),(W+2.2,3.0,D-.4)); k.push((-1.55,0,D/2+.2)); barrel(k,.29,.8); k.pop(); basket(k,(1.5,0,D/2+.35),.27,.28)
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
def cairn(k,H=1.9,R=1.0,n=60,seed=0,arm=False):
    """regret-stones: one laid for every word taken back, small ones wedged between"""
    if k.lod: k.lathe([(R*1.15,-.2),(R*1.0,H*.2),(R*.66,H*.55),(R*.34,H*.88),(0,H)],8,'stone',jag=lambda a,i:.06*np.sin(a*3+i),g=.25); return k.ccyl((0,0,0),R,H)
    k.lathe([(R*.95,-.2),(R*.8,H*.2),(R*.5,H*.55),(R*.2,H*.86),(0,H*.9)],9,'stone',g=0); y=0;q=0
    while y<H*.9:
        f=y/H; r=R*(1-f)**.78; c=.24*(1-.35*f)*k.r.uniform(.85,1.1); m=max(3,int(2*np.pi*r/(.46*(1-.25*f)))); o=k.r.uniform(0,1)
        for i in range(m): a=(i+o)*2*np.pi/m; s=k.r.uniform(.85,1.2); k.push((r*.86*np.cos(a),y+c/2,r*.86*np.sin(a)),-a+np.pi/2+k.r.uniform(-.15,.15),k.r.uniform(-.1,.1)); k.block((0,0,0),(2*np.pi*r/m*.98,c*.97,.36*s),'stone',ch=c*.22,jit=.035,g=.18); k.pop()
        y+=c
    k.block((0,H*.93,0),(.42,.16,.34),'stone',yaw=.4,ch=.04,jit=.03,g=.3); k.block((.02,H*1.02,.0),(.26,.13,.22),'stone',yaw=1.0,ch=.03,jit=.02,g=.3)
    for i in range(12): a=k.r.uniform(0,6.3); d=R*k.r.uniform(1.0,1.5); k.rock((d*np.cos(a),.05,d*np.sin(a)),k.r.uniform(.07,.17),'stone',g=.2,sub=0 if False else 1)
    if arm: k.tube([(0,H*.6,0),(.05,H+1.3,0)],[.045,.03],'timber',6); [k.quad('cloth',[(.05,H+1.15-j*.34,.0),(.62,H+1.08-j*.34,.12*(j-1)),(.60,H+.94-j*.34,.12*(j-1)),(.05,H+.98-j*.34,.0)],uv=[[u,v],[u+.06,v],[u+.06,v+.03],[u,v+.03]],two=True,g=.4) for j,(u,v) in enumerate(((.02,.42),(.52,.42),(.60,.60)))]
    k.ccyl((0,0,0),R,H); k.anchor('lay_stone',(0,0,R+.6),(0,0,-1))
def cairn_row(k):
    """long low regret-wall: generations of small stones piled along a line, some still white"""
    n=9 if not k.lod else 3
    for i in range(n): x=-3.2+6.4*i/(n-1); h=.35+.5*np.exp(-(x/2.2)**2)+.1*k.r.uniform(); k.lathe([(.62,-.15),(.5,h*.5),(.2,h*.92),(0,h)],8,'stone',c=(x,0,.1*np.sin(x*2)),g=.3,jag=lambda a,j:.05*np.sin(a*3+x)) if k.lod or True else None
    for i in range(110 if not k.lod else 0): x=k.r.uniform(-3.6,3.6); h=.35+.5*np.exp(-(x/2.2)**2); z=k.r.normal(0,.26); y=h*max(0,1-(z/.62)**2)*.93; k.block((x,y,z+.1*np.sin(x*2)),tuple(k.r.uniform((.16,.09,.14),(.34,.2,.28))),'plaster' if k.r.uniform()<.12 else 'stone',yaw=k.r.uniform(0,6.3),pitch=k.r.uniform(-.4,.4),roll=k.r.uniform(-.4,.4),ch=.03,jit=.02,g=.12)
    k.cbox((0,.4,0),(7,.9,1.1))
def shelter(k):
    """hoarback shelter: stone back, forked posts, turf lean-to, hay crib; big enough for a horse-sized beast"""
    W,D=8.0,4.4; fieldwall(k,(W/2,-D/2),(-W/2,-D/2),1.9,th=.95,course=.40,cap=False); 
    for s in (-1,1): a,b=(s*W/2,-D/2),(s*W/2,.2); a,b=(b,a) if s>0 else (a,b); fieldwall(k,a,b,1.5 if s>0 else 1.9,h1=1.9 if s>0 else 1.5,th=.8,course=.40,end=((1,0) if s>0 else (0,1)))
    xs=np.linspace(-W/2+.3,W/2-.3,4); [(k.tube([(x,-.4,D/2-.2),(x+k.r.uniform(-.08,.08),1.4,D/2-.2),(x,2.75,D/2-.2)],[.15,.13,.12],'timber',7,minlod=.05),[k.tube([(x,2.2,D/2-.2),(x+s*.42,2.86,D/2-.2)],[.08,.05],'timber',5) for s in (-1,1)],k.ccyl((x,0,D/2-.2),.15,2.8)) for x in xs]
    k.beam((-W/2-.2,2.85,D/2-.2),(W/2+.2,2.85,D/2-.2),.22,.24,'timber',minlod=.05); m=9 if not k.lod else 0; [k.beam((x,1.95,-D/2-.4),(x,3.05,D/2+.45),.13,.15,'timber') for x in np.linspace(-W/2,W/2,m)] if m else None
    n=14 if not k.lod else 5; vs=np.linspace(0,1,6 if not k.lod else 3); X=np.linspace(-W/2-.45,W/2+.45,n); f=lambda x,v:V(x,2.10+1.12*v,-D/2-.75+(D+1.35)*v); P=np.array([[f(x,v)+V(0,.36,0) for x in X] for v in vs]); q=noise3(P.reshape(-1,3),.6,1).reshape(P.shape[:2]); P[...,1]+=q*.09*(k.lod==0); e=np.array([[0,-.10,0]]); P[:,0]-=[0,.12,0];P[:,-1]-=[0,.12,0]
    G=np.clip(.10+noise3(P.reshape(-1,3),.3,2).reshape(P.shape[:2])*.5,0,1); k.grid('turf',P,np.stack([P[...,0]/2.2,P[...,2]/2.2],-1),flip=np.cross(P[0,1]-P[0,0],P[1,0]-P[0,0])[1]<0,g=G,aoff=.2); B=np.array([[f(x,v)+V(0,.10,0) for x in X] for v in vs]); k.quad('planks',[B[0,0],B[0,-1],B[-1,-1],B[-1,0]],n=(0,-1,.2),rotuv=False,g=.1)
    for row,rb,nn in ((P[-1],B[-1],V(0,0,1)),(P[0],B[0],V(0,0,-1))): [k.quad('turf',[rb[i],rb[i+1],row[i+1],row[i]] if nn[2]>0 else [rb[i+1],rb[i],row[i],row[i+1]],n=nn,g=.3,aoff=.1) for i in range(n-1)]
    for j,nn in ((0,V(-1,0,0)),(-1,V(1,0,0))): [k.quad('turf',[B[i,j],B[i+1,j],P[i+1,j],P[i,j]] if nn[0]<0 else [B[i+1,j],B[i,j],P[i,j],P[i+1,j]],n=nn,g=.3,aoff=.1) for i in range(len(vs)-1)]
    [k.beam(P[-1,i]+V(0,.02,-.06),P[-1,min(n-1,i+4)]+V(0,.04,-.06),.10,.10,'timber') for i in range(0,n-1,4)]; [tuft(k,P[k.r.integers(1,len(vs)-1),k.r.integers(1,n-1)],4) for i in range(9)]
    # crib of hay, trough, rubbing post
    k.push((-1.6,0,-D/2+1.1)); [k.beam((-1.2+i*.4,.35,-.35),(-1.2+i*.4,1.35,.25),.05,.05,'timber',minlod=.2) for i in range(7)]; [k.beam((-1.3,y,z),(1.3,y,z),.08,.08,'timber',minlod=.05) for y,z in ((.35,-.35),(1.35,.25))]; [k.beam((x,-.2,.2),(x,1.4,.2),.1,.1,'timber',minlod=.05) for x in (-1.25,1.25)]; k.grid('thatch',[[(x,.45+.75*v+.06*np.sin(x*5+v*3),-.42+.35*v+.10*np.sin(x*4)) for x in np.linspace(-1.15,1.15,7)] for v in (0,.5,1,1.25)],[[(x,v) for x in np.linspace(-1,1,7)] for v in (0,.5,1,1.25)],g=.1,two=True); k.pop()
    k.push((2.3,0,-D/2+1.0)); k.block((0,.3,0),(1.9,.5,.6),'block',ch=.05,g=.3,skip='t'); k.quad('burnt',[(-.8,.5,.2),(.8,.5,.2),(.8,.5,-.2),(-.8,.5,-.2)],n=(0,1,0),ao=.5); [k.block((x*s if x else 0,.52,z*s),(a,.12,b),'block',ch=.03,g=.3) for s in (-1,1) for x,z,a,b in ((0,.25,1.9,.12),(.88,0,.14,.4))]; k.pop(); k.cbox((0,.95,-D/2),(W,1.9,.95)); [k.cbox((s*W/2,.8,-D/4+.1),(.8,1.7,D/2+.2)) for s in (-1,1)]; k.anchor('beast',(0,0,.3),(0,0,1)); k.anchor('hay',(-1.6,1,-1.1),(0,0,1))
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
    for i in range(10): a=i*2*np.pi/10+.3; (k.rock((R*1.10*np.sin(a),.08,R*1.10*np.cos(a)),.2,'stone') if abs(((a+np.pi)%(2*np.pi))-np.pi)>.45 else None)
    k.anchor('smoke',(0,2.8,0),(0,1,0)); k.ccyl((0,0,0),R*1.02,2.6)
H=dict(warp=.05,wf=.18,moss=.7,damp=.45)
S_=dict(warp=0.,moss=.7,damp=.5)
ALL=[('sker_house_a',house_a,dict(H,burnt=True,seed=3,note='long hall with byre; back eave comes down to the hill, sink the back 0.5 m into a slope if you can')),('sker_house_b',house_b,dict(H,burnt=True,seed=6,note='croft, boulder built into the right wall')),('sker_house_c',house_c,dict(H,burnt=True,seed=9,note='store house, gable front, turf to the ground both sides')),
('fold_wall',fold,dict(S_,seed=2,note='8 m along x, tiles; foot -0.4 m')),('fold_wall_gate',lambda k:fold(k,True),dict(S_,seed=5,note='8 m along x with a hurdle gate')),('fold_wall_corner',foldc,dict(S_,seed=7,note='quarter turn, radius 3 m, see join anchors')),
('regret_cairn_a',lambda k:cairn(k,1.9,1.0),dict(S_,seed=4)),('regret_cairn_b',lambda k:cairn(k,1.25,.8),dict(S_,seed=8)),('regret_cairn_c',lambda k:cairn(k,2.9,1.35,arm=True),dict(S_,seed=11)),('regret_row',cairn_row,dict(S_,seed=12,note='7 m long low bank of laid stones')),
('hoarback_shelter',shelter,dict(H,warp=.04,seed=13,note='open to +z, room for two beasts')),('felt_tent',tent,dict(S_,seed=14,damp=.3))]
if __name__=='__main__': emit('skerrow',ALL)
