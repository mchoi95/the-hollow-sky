"""Lowlantern: the stilt village. y=0 is the WATER SURFACE, every deck is at +1.40, legs reach -4 m."""
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../lib'))
from out import *; from shell import *; from tolven_houses import clad; from tolven_town import basket,barrel; from props import lantern_glass
Y=1.40; WW=2.4
def pile(k,x,z,top,r=.13,tilt=.05):
    """one leg: dark slimy foot, dry silver head"""
    a,b=k.r.uniform(-tilt,tilt,2) if not k.lod else (0,0); f=lambda y:V(x+a*(Y-y)*.6,y,z+b*(Y-y)*.6)
    if k.lod: k.tube([f(-4.),f(.32),f(top)],[r*1.1,r*1.0,r*.88],'timber',g=np.repeat([.88,.7,.10],5),cap=False,minlod=.05); return
    q=6; k.tube([f(-4.),f(.24),f(.40),f(.46),f(top)],[r*1.12,r*1.08,r*1.07,r,r*.88],'timber',q,g=np.concatenate([np.repeat([.88,.92,.92,.18,.08],q+1)]),cap=False); k.lathe([(r*.88,top),(0,top+.02)],q,'timber',c=(f(top)[0],0,f(top)[2]))
def ring_rope(k,x,y,z,r=.15,n=3,c=.022): 
    if not k.lod: a=np.linspace(0,n*2*np.pi,n*8+1); k.tube(np.stack([x+r*np.cos(a),y+.036*a/(2*np.pi),z+r*np.sin(a)],1),c,'thatch',4,cap=False)
def deck(k,x0,x1,z0,z1,along='x',step=2.3,braces=True,missing=0.,tops=None,rag=.05,joist=True,rows=None):
    """piles, joists and cross planks. Planks run across 'along'."""
    k.warpable=False; m=TB(k); L,W=(x1-x0,z1-z0); nx=max(1,int(round(L/step)));nz_=max(1,int(round(W/step))); xs=np.linspace(x0+.28,x1-.28,nx+1); zs=np.linspace(z0+.22,z1-.22,nz_+1)
    for i,x in enumerate(xs):
        for j,z in enumerate(zs):
            if 0<i<nx and 0<j<nz_ and k.lod: continue
            t=Y-.10; t=t if tops is None else tops.get((i if i<nx else -1,j if j<nz_ else -1),t); pile(k,x,z,t)
        k.beam((x+.13,Y-.24,z0+.02),(x+.13,Y-.24,z1-.02),.15,.20,'timber',minlod=.1,g=.2)
    for j,z in enumerate(zs): 
        if j in (0,nz_): k.beam((x0+.02,Y-.13,z),(x1-.02,Y-.13,z),.13,.15,'timber',minlod=.1,g=.12)
    if braces and not k.lod:
        for j,z in ((0,zs[0]),(1,zs[-1])):
            for i in range(nx): a,b=(xs[i],xs[i+1]) if (i+j)%2 else (xs[i+1],xs[i]); k.beam((a,-.35,z+.10*(1 if j else -1)),(b,Y-.35,z+.10*(1 if j else -1)),.09,.12,'timber',g=.35)
    A,B=(x0,x1) if along=='x' else (z0,z1); a,b=(z0,z1) if along=='x' else (x0,x1); n=int(round((B-A)/.27)) if not k.lod else max(2,int((B-A)/2.6))
    for i in range(n):
        q0=A+(B-A)*i/n;q1=A+(B-A)*(i+1)/n; c=(q0+q1)/2; w=q1-q0-(.022 if not k.lod else 0); e0,e1=(k.r.uniform(-rag,rag*.6,2) if not k.lod else (0,0)); y=Y-.03+(k.r.uniform(-.007,.004) if not k.lod else 0)
        if missing and noise3(np.array([[c,0,a+1.]]),.35,1)[0]>.9-missing*1.6:   # burnt through: two stubs
            s0,s1=k.r.uniform(.15,.42),k.r.uniform(.15,.42); sg=[(a+e0,a+(b-a)*s0),(b-(b-a)*s1,b-e1)]
        else: sg=[(a+e0,b-e1)]
        for u,v in sg: p=((c,y,u),(c,y,v)) if along=='x' else ((u,y,c),(v,y,c)); k.beam(*p,w,.06,'planks' if not (missing and k.r.uniform()<.75) else 'burnt',ch=0,jit=.004,minlod=0,g=.06,skip='b' if False else '')
    k.warpable=True
def rail(k,a,b,h=.98,rope=True,posts=None,nets=False):
    """pole handrail with a rope below, a,b=(x,z)"""
    a=V(a[0],Y,a[1]);b=V(b[0],Y,b[1]);L=np.linalg.norm(b-a); n=posts or max(1,int(round(L/1.9))); m=TB(k)
    for i in range(n+1): p=a+(b-a)*i/n; k.beam(p-V(0,.25,0),p+V(k.r.uniform(-.03,.03)*(k.lod==0),h+.08,0),.095,.095,m,minlod=.05,ch=.014)
    k.tube([a+(b-a)*t+V(0,h+(.015*np.sin(t*9)),0) for t in np.linspace(-.02,1.02,5)],.042,m,5,minlod=.02)
    if rope and not k.lod:
        for i in range(n): k.tube([a+(b-a)*((i+t)/n)+V(0,h*.52-.10*4*t*(1-t),0) for t in (0,.25,.5,.75,1)],.017,'thatch',4,cap=False)
def lamp(k,x,y,z,r=.10,h=.22,arm=None):
    k.push((x,y,z)); lantern_glass(k,r,h); k.pop(); k.anchor('light',(x,y+h/2,z),(0,-1,0))
def signal(k,x,z,h=6.4,yaw=0,foot=None):
    """the lamp-speech mast: three shuttered lanterns on a yard, worked by cords from the deck"""
    foot=Y if foot is None else foot; k.push((x,foot,z),yaw); m=TB(k); k.tube([(0,-.4,0),(.04,h*.5,0),(0,h,0)],[.115,.10,.065],m,8,minlod=.05); k.beam((-1.15,h-.55,.10),(1.15,h-.50,.10),.09,.11,m,minlod=.05,ch=.015); k.beam((-.62,h-1.05,.08),(0,h-.50,.08),.06,.07,m) ; k.beam((.62,h-1.05,.08),(0,h-.50,.08),.06,.07,m)
    if not k.burnt:
        for i,(xx,d) in enumerate(((-1.0,.75),(0,1.25),(1.0,.75))):
            if xx==0: xx=.0; zz=.34; k.beam((0,h-.52,.05),(0,h-.50,.5),.07,.08,m)
            else: zz=.12
            y=h-.55-d; k.tube([(xx,h-.55,zz),(xx,y+.42,zz)],.010,'thatch',4); k.push((xx,y,zz)); lantern_glass(k,.13,.27); 
            if not k.lod: 
                for s in (-1,1): k.push((s*.17,.15,0),-s*.55); k.block((0,0,.12),(.02,.30,.26),'planks',ch=0,jit=.004); k.pop()
            k.pop(); k.anchor('signal',(xx,y+.13,zz),(0,0,1)); 
            if not k.lod: k.tube([(xx,h-.52,zz-.05),(xx*.5,h*.45,.16),(.10*(i-1),1.05,.14)],.008,'thatch',3,cap=False)
        if not k.lod: k.beam((-.24,1.05,.12),(.24,1.05,.12),.05,.06,m); [k.beam((-.17 if i%2 else .17,1.5+i*.55,0),(0,1.5+i*.55,0),.05,.05,m,ch=0) for i in range(5)]
    k.ccyl((0,0,0),.14,h); k.pop()
def reedwall(k,w,h,holes=(),post=1.25,kinds='rrw',seed=0,missing=0.,low=.92):
    """round posts, boards below, standing reed or woven panels above. Face frame, base y=0, outer face z=0"""
    if not k.burnt: k.quad('burnt',[(-w/2,0,-.34),(w/2,0,-.34),(w/2,h,-.34),(-w/2,h,-.34)],g=0,ao=.12)
    hs=sorted(holes); m=TB(k); xs=[-w/2,w/2]; edge=sorted([-w/2,w/2]+[q for a,_,c,_ in hs for q in (a-.09,c+.09)]); P=[]
    for a,b in zip(edge[:-1],edge[1:]):
        inh=any(q[0]-.1<(a+b)/2<q[2]+.1 for q in hs); n=1 if inh else max(1,int(round((b-a)/post))); P+=[(a+(b-a)*i/n,a+(b-a)*(i+1)/n,inh) for i in range(n)]
    for x in sorted({round(p[0],3) for p in P}|{round(w/2,3)}):
        hh=h*(k.r.uniform(.3,.9) if k.burnt and k.r.uniform()<.3 else 1); k.tube([(x,-.12,0),(x,hh,0)],[.105,.095],m,7,minlod=.05,g=.06)
    k.beam((-w/2-.18*(k.lod==0),h-.07,0),(w/2+.18*(k.lod==0),h-.07,0),.15,.17,m,minlod=.1) if not k.burnt else k.beam((-w/2-.18,h-.07,0),(w*.2,h-.07,0),.15,.17,m,minlod=.1)
    for i,(a,b,inh) in enumerate(P):
        L=b-a; kd=kinds[(i+seed)%len(kinds)]
        def panel(y0,y1,kind):
            if y1-y0<.12 : return
            if k.burnt:
                if k.r.uniform()<missing: return
                k.wall((a,-.03),(b,-.03),y0,y1,'burnt',th=.06,cell=.6,bump=.02,toprag=.5,back=True,top=True); return
            if kind=='b' and k.lod: k.quad('planks',[(a,y0,.03),(b,y0,.03),(b,y1,.03),(a,y1,.03)],rotuv=True,aoff=.28,g=.1)
            elif kind=='b': 
                n=max(3,int(round((y1-y0)/.31))) if not k.lod else 1
                for q in range(n): yy=y0+(y1-y0)*(q+.5)/n; k.beam((a,yy,.012 if q%2 else .0),(b,yy,.012 if q%2 else .0),.05,(y1-y0)/n+.02,'planks',ch=0,jit=.004,ends=False,skip='br' if not k.lod else 'btr',minlod=0,g=.10)
            elif kind=='r': 
                us=np.linspace(a,b,4 if not k.lod else 2); vs=[y0,(y0+y1)/2,y1] if not k.lod else [y0,y1]; o=k.r.uniform(0,1,2); k.grid('thatch',[[(u,v,.0+.035*np.sin((u-a)/L*np.pi)) for u in us] for v in vs],[[((u-a)/1.1+o[0],-v/1.1+o[1]) for u in us] for v in vs],flip=False,aoff=.28,g=.05)
                if not k.lod: 
                    for f in (.2,.8): yy=y0+(y1-y0)*f; k.beam((a,yy,.055),(b,yy,.055),.035,.05,m,ch=0,ends=False,skip='l'); [k.block((a+L*q,yy,.06),(.03,.085,.045),'thatch',ch=0) for q in (.25,.6)]
            elif kind=='w': k.uvbox=WICKER; k.quad('cloth',[(a,y0,.01),(b,y0,.01),(b,y1,.01),(a,y1,.01)],uv=[[0,(y1-y0)/1.2],[L/1.2,(y1-y0)/1.2],[L/1.2,0],[0,0]],aoff=.28,g=.0); k.uvbox=None
            else: k.quad('plaster',[(a,y0,.0),(b,y0,.0),(b,y1,.0),(a,y1,.0)],aoff=.28,g=.12)
        if inh:
            q=[q for q in hs if q[0]-.1<(a+b)/2<q[2]+.1][0]; panel(0,q[1]-.05,'b'); panel(q[3]+.05,h,'r'); continue
        panel(0,low,'b'); panel(low,h,kd)
        if not k.burnt: k.beam((a,low,.03),(b,low,.03),.12,.09,m,ch=.012,ends=False,minlod=.05) 
def eeltrap(k,c,yaw=0,L=1.15,roll=0):
    """long woven trap with a waist"""
    k.push(c,yaw,np.pi/2,roll); seg=9 if not k.lod else 5; pr=[(.17,0),(.13,L*.25),(.16,L*.5),(.11,L*.8),(.035,L)]; th=np.linspace(0,2*np.pi,seg+1); P=[(r*np.cos(a),y,r*np.sin(a)) for r,y in pr for a in th]; N=[(np.cos(a),.1,np.sin(a)) for _ in pr for a in th]; U=[(.76+.23*abs((q/seg*4)%2-1),.51+.23*i/4) for i in range(5) for q in range(seg+1)]; w=seg+1; F=np.array([f for i in range(4) for q in range(seg) for f in ((i*w+q,i*w+q+1,i*w+w+q+1),(i*w+q,i*w+w+q+1,i*w+w+q))]); k.fixwind(np.array(P),N,F); k.add('cloth',P,N,U,F)
    if not k.lod: [k.lathe([(r+.004,y-.015),(r+.018,y),(r+.004,y+.015)],seg,'thatch') for r,y in pr[:3]]; k.lathe([(.16,.03),(.05,.22)],seg,'burnt',flipn=True)
    k.pop()
def rafters(k,E,R,keep=.55,ring=True,f0=.25):
    """charred bones of a shell roof, standing on the wall plate (f0 of the way up the slope)"""
    n=len(E)-1; st=2; full=set()
    for i in range(0,n,st):
        r=k.r.uniform(); a,b=E[i]*(1-f0)+R[i]*f0-V(0,.12,0),R[i]
        if r<keep: k.beam(a,b,.12,.14,'burnt',taper=.8,minlod=.1,bow=-.05); full.add(i)
        elif r<keep+.28: k.beam(a,a+(b-a)*k.r.uniform(.2,.6),.12,.14,'burnt',taper=.5,minlod=.1)
    if ring and not k.lod:
        for f in (.5,.72): 
            for i in sorted(full): 
                j=(i+st)%n
                if j in full: k.beam(E[i]*(1-f)+R[i]*f,E[j]*(1-f)+R[j]*f,.06,.07,'burnt')
def hiproof(k,a,b,c,ye,yr,rc=1.5,up=.25,th=.36,n=46,brow=(),g=.12,riders=True,sw=.12):
    n=n if not k.lod else 20; O,per=rrect(a,b,rc,n); E=np.stack([O[:,0],np.full(n+1,ye),O[:,1]],1); Rx=np.clip(O[:,0],-c,c); R=np.stack([Rx,yr+up*(Rx/max(c,.1))**2,0*Rx],1); lift=np.zeros(n+1)
    for x0,w,h,s in brow: lift+=h*np.exp(-((O[:,0]-x0)/w)**2)*(O[:,1]*s>b*.7)
    if k.burnt:
        rafters(k,E+V(0,.1,0),R); f=lambda x,y,z:noise3(np.array([[x,y*.6,z]]),.22,1)[0]>-.42; shellroof(k,E,R,per,'burnt',th*.6,g=0,nv=6,soffit=.4,hole=f,lump=.1); return
    shellroof(k,E,R,per,'thatch',th,g=g,lift=lift,sw=sw,soffit=1.75); ridge_cap(k,c,yr,b-.3,yr-ye,up=up,riders=riders)
def shell_col(k,W,D,h,door):
    x,w=door; k.push((0,Y,0)); a=x-w/2+W/2;b=W/2-x-w/2; t=.25
    if k.burnt:
        [k.cbox(c,s) for c,s in (((-W/2+a/2,h/2,D/2),(a,h,t)),((W/2-b/2,h/2,D/2),(b,h,t)),((0,h/2,-D/2),(W,h,t)),((-W/2,h/2,0),(t,h,D)),((W/2,h/2,0),(t,h,D)))]
    else: k.cbox((0,h/2+.3,0),(W+.2,h+.6,D+.2)); 
    k.pop()
def house_a(k):
    """fisher's hut, low hips, ridge front to back; heron-necked"""
    W,D,h=5.0,6.2,2.35; bz=k.burnt; deck(k,-3.4,3.4,-3.7,5.7,along='z',missing=.35 if bz else 0,tops={(0,-1):Y+1.0,(-1,-1):Y+1.0})
    k.floor((0,Y,1.),(6.8,9.4)); k.anchor('join',(0,Y,5.7),(0,0,1),width=WW); dx=-.9; ms=.45
    with face(k,(0,Y,D/2),0): reedwall(k,W,h,[(dx-.52,0,dx+.52,1.98),(.85,.95,1.95,1.75)],missing=ms); (None if bz else (k.door((dx,0,-.02),1.04,1.95,frame=False,open_=.0),k.window((1.4,1.35,.0),1.1,.8,mull=(1,0),frame=.09)))
    with face(k,(W/2,Y,0),np.pi/2): reedwall(k,D,h,[(-.6,1.0,.4,1.75)],kinds='rwr',missing=ms); None if bz else k.window((-.1,1.375,0),1.0,.75,frame=.09)
    with face(k,(-W/2,Y,0),-np.pi/2): reedwall(k,D,h,[(-.1,1.0,.9,1.75)],kinds='wrr',seed=1,missing=ms); None if bz else k.window((.4,1.375,0),1.0,.75,frame=.09)
    with face(k,(0,Y,-D/2),np.pi): reedwall(k,W,h,kinds='rrr',missing=ms)
    k.push((0,0,0),np.pi/2); hiproof(k,D/2+.95,W/2+.85,1.75,Y+h-.42,Y+h+3.05,up=.32); k.pop()
    # smoke hole: a little pentroof of boards at the back of the ridge
    if not bz: k.anchor('smoke',(0,Y+h+3.3,-1.6),(0,1,0)); k.tube([(0,Y+h+2.2,-2.05),(0,Y+h+3.0,-2.2)],[.20,.18],'burnt',8,minlod=.05)
    shell_col(k,W,D,h,(dx,1.04)); signal(k,2.75,4.9,6.0,yaw=.15)
    rail(k,(3.3,-3.4),(3.3,4.3)); rail(k,(-3.3,5.55),(-1.5,5.55),posts=1); rail(k,(1.5,5.55),(3.3,5.55),posts=1)
    if bz: debrisdeck(k,W-1,D-1); k.anchor('ember',(0,Y+.4,0),(0,1,0)); return
    lamp(k,dx+.86,Y+1.75,D/2+.22); k.tube([(dx+.86,Y+2.12,D/2),(dx+.86,Y+2.14,D/2+.24)],.013,'iron',4) if not k.lod else None
    # drying fish under the eave, eel traps, a net over the rail
    k.tube([(.45,Y+2.02,D/2+.55),(2.6,Y+2.05,D/2+.55)],.026,'timber',5); [fish(k,.6+i*.21,Y+2.0,D/2+.55,k.r.uniform(-.5,.5)+1.2) for i in range(9 if not k.lod else 0)]; [k.tube([(x,Y+2.03,D/2+.55),(x,Y+2.32,D/2+.35)],.012,'thatch',4) for x in (.6,2.4)] if not k.lod else None
    eeltrap(k,(-2.85,Y+.18,2.6),.0); eeltrap(k,(-2.5,Y+.18,2.7),.12); eeltrap(k,(-2.7,Y+.46,2.65),-.06); k.push((-2.6,Y,4.6)); barrel(k,.29,.78); k.pop(); basket(k,(-1.95,Y,4.95),.26,.26,fill=None)
    net(k,lambda u,v:V(3.36+.05*np.sin(u*8)+.10*v,Y+1.02-v*(1.45+.2*np.sin(u*7)),-2.9+2.9*u),9,5); ladder(k,(-3.42,0,.6),-np.pi/2)
def debrisdeck(k,W,D):
    k.push((0,Y,0)); debris(k,W,D,16,h=.35,mats=('burnt','burnt','burnt','planks')); mound(k,W,D,.35,'burnt'); k.pop()
def ladder(k,c,yaw=0,h=None):
    """leaning from the water to the deck; c on the deck edge, facing +z = out over the water"""
    k.push(c,yaw); k.warpable=False; [k.tube([(s*.24,-.9,.42),(s*.23,Y+.75,.06)],.038,'timber',5,g=.3,minlod=.02) for s in (-1,1)]; n=9 if not k.lod else 0; [k.tube([(-.25,-.7+i*.30,.40-.36*(i*.30+.2)/2.6*1.),(.25,-.7+i*.30,.40-.36*(i*.30+.2)/2.6)],.024,'timber',4,g=.6 if i<4 else .1) for i in range(n)]; k.anchor('ladder',(0,Y,.1),(0,0,1),bottom=-.6); k.warpable=True; k.pop()
def house_b(k):
    """long house of two families, ridge along the walkway, a deep porch on carved posts"""
    W,D,h=10.4,5.2,2.45; bz=k.burnt; deck(k,-6.0,6.0,-3.3,5.3,along='x',step=2.45,missing=.35 if bz else 0,tops={}); k.floor((0,Y,1.),(12.,8.6)); k.anchor('join',(0,Y,5.3),(0,0,1),width=WW); ms=.45
    for s in (-1,1): k.anchor('join',(s*6.0,Y,3.9),(s,0,0),width=WW)
    ds=(-2.9,2.6)
    with face(k,(0,Y,D/2),0): 
        reedwall(k,W,h,[(d-.54,0,d+.54,1.98) for d in ds]+[(-1.15,.9,.45,1.75),(4.0,.95,4.8,1.7),(-4.75,.95,-3.95,1.7)],missing=ms,kinds='rwp')
        if not bz: [k.door((d,0,-.02),1.08,1.95,frame=False) for d in ds]; k.window((-.35,1.325,0),1.6,.85,mull=(3,0),frame=.09); [k.window((x,1.325,0),.8,.75,frame=.08) for x in (4.4,-4.35)]
    with face(k,(W/2,Y,0),np.pi/2): reedwall(k,D,h,[(-.6,1.0,.5,1.8)],kinds='rrw',missing=ms); None if bz else k.window((-.05,1.4,0),1.1,.8,frame=.09)
    with face(k,(-W/2,Y,0),-np.pi/2): reedwall(k,D,h,[(-.5,1.0,.6,1.8)],kinds='wrr',missing=ms); None if bz else k.window((.05,1.4,0),1.1,.8,frame=.09)
    with face(k,(0,Y,-D/2),np.pi): reedwall(k,W,h,[(-3.2,1.0,-2.2,1.8),(1.6,1.0,2.6,1.8)],kinds='rrp',missing=ms); None if bz else [k.window((x,1.4,0),1.0,.8,frame=.09) for x in (-2.7,2.1)]
    hiproof(k,W/2+1.0,D/2+1.15,3.35,Y+h-.50,Y+h+3.2,up=.40,rc=1.7,n=58,brow=((-.35,1.5,.42,1),))
    # porch: posts carrying a second, thinner reed skirt
    zf=D/2+2.05
    for i,x in enumerate(np.linspace(-4.7,4.7,5)):
        if bz and i in(1,3): continue
        k.beam((x,Y-.1,zf),(x,Y+1.92,zf),.17,.17,TB(k),minlod=.05); None if bz else [k.beam((x,Y+1.45,zf),(x+s*.5,Y+1.92,zf),.08,.10,'timber') for s in (-1,1)]; k.ccyl((x,Y,zf),.12,2)
    if not bz: 
        k.beam((-5.0,Y+1.98,zf),(5.0,Y+1.98,zf),.15,.17,'timber',minlod=.1); k.thatch((-5.5,Y+1.84,zf+.42),(5.5,Y+1.84,zf+.42),(-5.3,Y+2.72,D/2+.42),(5.3,Y+2.72,D/2+.42),th=.20,cell=.75,lump=.04,sag=.0,nv=3)
        if not k.lod: k.uvbox=None; o=k.r.uniform(0,1); [k.quad('carving',[(x,Y+1.80,zf+.09),(x+2.3,Y+1.80,zf+.09),(x+2.3,Y+1.98,zf+.09),(x,Y+1.98,zf+.09)],uv=[[0,.86],[1,.86],[1,.765],[0,.765]],g=0) for x in (-4.65,-2.3,.05,2.35)]
    shell_col(k,W,D,h,(ds[1],1.08)); signal(k,-5.55,4.85,6.6,yaw=-.1)
    rail(k,(-5.9,-3.1),(-5.9,2.6)); rail(k,(5.9,-3.1),(5.9,2.6)); rail(k,(1.5,5.18),(5.9,5.18)); rail(k,(-4.9,5.18),(-1.5,5.18))
    if bz: debrisdeck(k,W-1.4,D-1); k.anchor('ember',(2,Y+.4,0),(0,1,0)); k.anchor('ember',(-3,Y+.4,0),(0,1,0)); return
    k.anchor('smoke',(1.2,Y+h+3.6,0),(0,1,0)); [lamp(k,d+.86,Y+1.55,zf-.02) for d in ds]; [k.tube([(d+.86,Y+1.92,zf),(d+.86,Y+1.82,zf)],.010,'iron',4) for d in ds] if not k.lod else None
    # fish on lines the length of the porch
    if not k.lod: k.tube([(-1.9,Y+1.86,zf-.7),(1.6,Y+1.80,zf-.7)],.02,'thatch',4); [fish(k,-1.75+i*.2,Y+1.83,zf-.7,1.4+k.r.uniform(-.4,.4)) for i in range(17) if i not in(6,7)]
    k.push((.55,Y,D/2+.42)); k.beam((-1.6,.42,0),(1.1,.42,0),.36,.06,'planks',minlod=.05); [k.beam((x,0,0),(x,.40,0),.28,.07,'timber',up=(0,0,1)) for x in (-1.3,.8)]; k.pop()
    k.push((4.6,Y,3.3)); barrel(k,.3,.82); k.pop(); k.push((5.2,Y,3.5)); barrel(k,.27,.7); k.pop(); basket(k,(3.7,Y,3.05),.28,.3); eeltrap(k,(-4.9,Y+.18,2.95),np.pi/2); eeltrap(k,(-4.85,Y+.46,2.98),np.pi/2+.08); [ring_rope(k,x,Y+.03,z,.22,3,.024) for x,z in ((-1.8,4.8),(1.9,3.4))]; ladder(k,(0,0,-3.32),np.pi); net(k,lambda u,v:V(1.7+3.4*u,Y+1.02-v*(1.3+.25*np.sin(u*8)),5.26+.04*np.sin(u*9)+.10*v),11,5)
def house_c(k):
    """the lamp house: round, two reed skirts and a glazed lamp room; the village speaks from here at night"""
    bz=k.burnt; R=3.1; h=2.5; n=12; m=TB(k); deck(k,-4.6,4.6,-4.6,4.6,along='x',step=2.3,missing=.35 if bz else 0); k.floor((0,Y,0),(9.2,9.2))
    for a in range(4): s=[(0,1),(1,0),(0,-1),(-1,0)][a]; k.anchor('join',(s[0]*4.6,Y,s[1]*4.6),(s[0],0,s[1]),width=WW)
    sw=2*R*np.sin(np.pi/n)
    for i in range(n):
        a=i*2*np.pi/n; c=(R*np.cos(np.pi/n)*np.sin(a),Y,R*np.cos(np.pi/n)*np.cos(a))
        with face(k,c,a):
            hs=[(-.52,0,.52,1.98)] if i==0 else [(-.42,1.0,.42,1.75)] if i in(2,5,7,10) else []
            reedwall(k,sw,h,hs,post=2,kinds='rwr',seed=i,missing=.45); 
            if not bz: k.door((0,0,-.02),1.04,1.95,frame=False) if i==0 else k.window((0,1.375,0),.84,.75,frame=.08) if hs else None
    def ring(re,ye,ri,yi,N=36): N=N if not k.lod else 12; t=np.linspace(0,2*np.pi,N+1); return np.stack([re*np.cos(t),0*t+ye,re*np.sin(t)],1),np.stack([ri*np.cos(t),0*t+yi,ri*np.sin(t)],1),2*np.pi*re
    E,Q,per=ring(R+1.15,Y+h-.50,1.55,Y+h+2.05); y2=Y+h+1.75; r2=1.62; h2=1.75
    if bz: rafters(k,E+V(0,.1,0),Q,f0=.42); shellroof(k,E,Q,per,'burnt',.22,g=0,nv=5,soffit=.4,hole=lambda x,y,z:noise3(np.array([[x,y,z]]),.25,1)[0]>-.35,lump=.1)
    else: shellroof(k,E,Q,per,'thatch',.36,g=.14,nv=5,sw=.10,soffit=1.7)
    # lamp room
    N8=8
    for i in range(N8):
        a=(i+.5)*2*np.pi/N8; k.beam((r2*np.sin(a),Y-.0 if False else y2-1.2,r2*np.cos(a)),(r2*np.sin(a),y2+h2*(1 if not bz else 1.2 if i%2==0 else k.r.uniform(.2,.9)),r2*np.cos(a)),.15,.15,m,minlod=.05)
        with face(k,(r2*np.cos(np.pi/N8)*np.sin(a+np.pi/N8),y2,r2*np.cos(np.pi/N8)*np.cos(a+np.pi/N8)),a+np.pi/N8):
            w=2*r2*np.sin(np.pi/N8)
            if bz: k.beam((-w/2,.55,0),(w/2,.55,0),.12,.12,m,minlod=.05) if i%3 else None; k.beam((-w/2,h2*1.17,0),(w/2,h2*1.17,0),.12,.14,m,minlod=.05); continue
            k.quad('planks',[(-w/2,h2-.12,.01),(w/2,h2-.12,.01),(w/2,h2+.5,.01),(-w/2,h2+.5,.01)],ao=.35)
            k.quad('planks',[(-w/2,-.6,0),(w/2,-.6,0),(w/2,.55,0),(-w/2,.55,0)]); k.glass([(-w/2,.55,-.03),(w/2,.55,-.03),(w/2,h2-.1,-.03),(-w/2,h2-.1,-.03)],w,h2-.65,1.); k.beam((-w/2,.55,.03),(w/2,.55,.03),.14,.10,m,ends=False,minlod=.05); k.beam((-w/2,h2-.1,.0),(w/2,h2-.1,.0),.14,.14,m,ends=False,minlod=.05)
            if not k.lod: k.beam((0,.55,.0),(0,h2-.1,.0),.05,.05,m,up=(0,0,1),ch=0,ends=False); [(k.push((s*w*.5,(.55+h2-.1)/2,.06),s*-.9 if s<0 else .9),k.beam((-s*.0,-(h2-.65)/2,.0+.17),(-s*.0,(h2-.65)/2,.17),.03,.32,'planks',up=(0,0,1),ch=0,jit=.004),k.pop()) for s in (1,)]
    k.anchor('light',(0,y2+1.0,0),(0,0,1)); k.anchor('signal',(0,y2+1.0,r2),(0,0,1))
    E2,Q2,per2=ring(r2+.85,y2+h2-.28,.10,y2+h2+2.35,28)
    if bz: rafters(k,E2+V(0,.1,0),Q2,.6,f0=.33); debrisdeck(k,4.6,4.6); k.anchor('ember',(0,Y+.4,0),(0,1,0))
    else:
        shellroof(k,E2,Q2,per2,'thatch',.30,g=.10,nv=5,sw=.16,soffit=1.35,top=.97); yt=y2+h2+2.35; k.lathe([(.62,yt-.62),(.58,yt-.42),(.30,yt+.02),(.12,yt+.22),(0,yt+.24)],14,'thatch',g=.05,jag=lambda a,i:.05*np.sin(a*7)*(i==0)); [k.lathe([(r+.01,y-.02),(r+.035,y),(r+.01,y+.02)],12,'timber') for r,y in ((.52,yt-.30),(.40,yt-.12))] if not k.lod else None
        k.tube([(0,yt,0),(0,yt+1.35,0)],[.055,.03],'timber',6,minlod=.02); t=np.linspace(.35,2*np.pi-.35,14); k.tube(np.stack([.34*np.sin(t),yt+1.05+.34*np.cos(t)*-1+.0,0*t],1),.022,'bronze',5,minlod=.01)   # the broken ring
    if bz: 
        for i in range(n): 
            if i: a=i*2*np.pi/n; k.push((R*np.sin(a),Y,R*np.cos(a)),a); k.cbox((0,h/2,0),(sw,h,.25)); k.pop()
        rail(k,(-4.45,-4.2),(-4.45,-1.4)); rail(k,(4.45,1.4),(4.45,4.2)); return
    k.ccyl((0,Y,0),R+.1,h+3); k.anchor('smoke',(.9,Y+h+2.3,-.9),(0,1,0)); lamp(k,.80,Y+1.75,R+.2)
    for sx,sz in ((1,1),(1,-1),(-1,1),(-1,-1)): rail(k,(sx*4.45,sz*1.45),(sx*4.45,sz*4.45),posts=2); rail(k,(sx*1.45,sz*4.45),(sx*4.45,sz*4.45),posts=2)
    k.push((3.6,Y,2.9)); barrel(k,.3,.82); k.pop(); eeltrap(k,(-3.7,Y+.18,2.6),.5); eeltrap(k,(-3.5,Y+.18,3.1),.7); ring_rope(k,3.7,Y+.03,-3.4,.24,3,.024); ladder(k,(-3.2,0,4.62),0)
    if not k.lod: 
        for i in range(12): a=2.1+i*.075; k.push((0,0,0)); fish(k,(R+.75)*np.sin(a),Y+2.0,(R+.75)*np.cos(a),a+1.4); k.pop()
        t=np.linspace(2.05,3.0,8); k.tube(np.stack([(R+.75)*np.sin(t),0*t+Y+2.02,(R+.75)*np.cos(t)],1),.022,'timber',4)
def straight(k):
    deck(k,-4,4,-WW/2,WW/2,step=2.67,rag=.05); rail(k,(-3.72,-WW/2+.05),(3.72,-WW/2+.05),posts=4); [k.anchor('join',(s*4,Y,0),(s,0,0),width=WW) for s in (-1,1)]; k.floor((0,Y,0),(8,WW))
    for x in (-1.35,1.4): k.tube([(x,.4,WW/2+.10),(x+.02,Y+.62,WW/2+.10)],[.10,.085],'timber',7,g=.1,minlod=.05); ring_rope(k,x,Y+.26,WW/2+.10,.115,2,.02); k.anchor('mooring',(x,Y+.4,WW/2+.2),(0,0,1))
    k.cbox((0,Y+.5,-WW/2+.05),(8,1.0,.1)); basket(k,(2.9,Y,.75),.25,.25) if False else None
def node(k,open_):
    """4 x 4 m landing with a lantern post; open_ sides out of '+x -x +z -z'"""
    deck(k,-2,2,-2,2,step=1.8); k.floor((0,Y,0),(4,4)); S={'+x':((1.88,-1.88),(1.88,1.88),(1,0)),'-x':((-1.88,1.88),(-1.88,-1.88),(-1,0)),'+z':((1.88,1.88),(-1.88,1.88),(0,1)),'-z':((-1.88,-1.88),(1.88,-1.88),(0,-1))}
    for s,(a,b,d) in S.items():
        if s in open_: k.anchor('join',(d[0]*2,Y,d[1]*2),(d[0],0,d[1]),width=WW)
        else: rail(k,a,b,posts=2); k.cbox((d[0]*1.88,Y+.5,d[1]*1.88),(.1 if d[0] else 3.8,1.,.1 if d[1] else 3.8))
    x,z=[(sx*1.82,sz*1.82) for sx in (-1,1) for sz in (-1,1) if ('+x' if sx>0 else '-x') not in open_ or ('+z' if sz>0 else '-z') not in open_][0]; lpost(k,x,z)
def lpost(k,x,z,h=2.9,foot=None):
    """lantern post: a bent reed-wrapped pole with a horn lantern and a shutter"""
    foot=Y if foot is None else foot; dx,dz=-np.sign(x) if x else 1,-np.sign(z) if z else 0; d=nz(V(dx,0,dz)); f=lambda y,o:V(x,foot+y,z)+d*o; k.tube([f(-.3,0),f(h*.55,.0),f(h*.88,.06),f(h,.26),f(h+.02,.52)],[.085,.075,.06,.045,.03],'timber',7,minlod=.02); q=f(h-.44,.50); k.tube([q+V(0,.40,0),q+V(0,.34,0)],.008,'iron',4)
    lamp(k,q[0],q[1],q[2],.115,.24); ring_rope(k,x,foot+1.2,z,.095,4,.018); k.ccyl((x,foot,z),.1,h)
def corner(k): node(k,('+x','+z'))
def tee(k): node(k,('+x','-x','+z'))
def landing(k):
    """dead end with a stair-ladder to a low mooring stage"""
    deck(k,-2,2,-2,2,step=1.8); k.floor((0,Y,0),(4,4)); k.anchor('join',(-2,Y,0),(-1,0,0),width=WW); rail(k,(-1.88,-1.88),(1.88,-1.88),posts=2); rail(k,(1.88,-1.88),(1.88,1.88),posts=2); rail(k,(-1.88,1.88),(-.55,1.88),posts=1); lpost(k,1.82,-1.82)
    k.cbox((0,Y+.5,-1.88),(3.8,1,.1)); k.cbox((1.88,Y+.5,0),(.1,1,3.8)); k.warpable=False; yl=.38
    for i in range(4 if not k.lod else 2): t=(i+.5)/(4 if not k.lod else 2); k.beam((.2,Y-t*(Y-yl),2.0+t*1.25),(1.75,Y-t*(Y-yl),2.0+t*1.25),.32,.055,'planks',minlod=.05,g=.2)
    [k.beam((x,Y-.05,1.95),(x,yl-.1,3.35),.07,.22,'timber',minlod=.05,g=.3) for x in (.18,1.78)]; k.ramp((.97,Y,1.98),(.97,yl,3.3),1.5)
    for x in (-1.9,-.0,1.9): [pile(k,x,z,yl+(.75 if z>4 else -.06),.11) for z in (3.3,4.9)]
    [k.beam((-2,yl-.13,z),(2,yl-.13,z),.12,.15,'timber',g=.5,minlod=.05) for z in (3.3,4.9)]; n=15 if not k.lod else 3; [k.beam((-2+4*(i+.5)/n,yl-.03,3.1+k.r.uniform(-.04,.04)),(-2+4*(i+.5)/n,yl-.03,5.05+k.r.uniform(-.05,.05)),4/n-.02,.055,'planks',ch=0,jit=.004,minlod=0,g=.42) for i in range(n)]
    k.floor((0,yl,4.08),(4,1.95)); [ring_rope(k,x,yl+.35,4.9,.13,2,.02) for x in (-1.9,1.9)]; k.anchor('boat',(0,0,6.0),(1,0,0)); [k.anchor('mooring',(x,yl+.6,5.),(0,0,1)) for x in (-1.9,1.9)]; k.warpable=True
def water_lantern(k):
    """lantern pole standing in open water: marks the channel, legs to -4"""
    pile(k,0,0,1.3,.12,0); lpost(k,0,0,2.6,1.25); k.beam((-.42,.95,0),(.42,.95,0),.09,.09,'timber',ch=.01); net(k,lambda u,v:V(-.4+.8*u,.95-v*.9,.05+.1*np.sin(v*3)),4,4); k.anchor('mooring',(0,.9,.2),(0,0,1))
def weir(k):
    """woven fish fence, 8 m, stands in water 1-3 m deep"""
    n=21 if not k.lod else 9; z=lambda x:.18*np.sin(x*.8)
    for i in range(n): x=-4+8*i/(n-1); t=.55+k.r.uniform(-.12,.4)*(k.lod==0); k.tube([(x,-3.4,z(x)),(x,.12,z(x)),(x+k.r.uniform(-.04,.04)*(k.lod==0),t,z(x))],[.05,.045,.035],'timber',5,g=.6,minlod=.02)
    xs=np.linspace(-4,4,17 if not k.lod else 7); P=np.array([[(x,y,z(x)+(.05 if i%2 else -.05)*(k.lod==0)) for i,x in enumerate(xs)] for y in (-2.6,-1.2,.0,.30)]); L=lambda x,y:(.757+.236*abs(((x+4)/1.2)%2-1),.507+.236*abs((y/1.2)%2-1))
    U=[[L(x,y) for x in xs] for y in (-2.4,-1.2,0,.3)]; k.grid('cloth',P,U,g=.35,two=True); k.tube([(x,.31,z(x)) for x in xs],.035,'thatch',5,minlod=.02,g=.3); k.cbox((0,-1.3,0),(8,3.4,.3))
def talk_line(k):
    """a line of small unlit and lit lanterns between two poles, 8 m: a sentence hung out to be read"""
    for s in (-1,1): k.tube([(s*4,-.3,0),(s*3.95,2.7,0),(s*4.05,3.2,0)],[.09,.075,.05],'timber',7,minlod=.05)
    f=lambda x:3.05-.55*(1-(x/4)**2); k.tube([(x,f(x),0) for x in np.linspace(-4,4,13)],.013,'thatch',4,minlod=.01)
    for i,x in enumerate((-3.1,-2.3,-1.7,-.5,.4,1.1,2.4,3.0)):
        y=f(x)-.42-(i%3)*.09; k.tube([(x,f(x),0),(x,y+.30,0)],.006,'thatch',3); k.push((x,y,0)); lantern_glass(k,.075,.17); k.pop(); k.anchor('signal',(x,y+.09,0),(0,0,1))
H=dict(warp=.05,wf=.16,moss=.55,damp=0.,ground=False)
W_=dict(warp=0.,moss=.5,damp=0.,ground=False)
ALL=[('low_house_a',house_a,dict(H,burnt=True,seed=3,note='y=0 water surface; deck +1.40; legs to -4 m; join anchor at the front edge')),
('low_house_b',house_b,dict(H,burnt=True,seed=5,note='y=0 water surface; deck +1.40; joins front and both sides')),
('low_house_c',house_c,dict(H,burnt=True,seed=8,note='the lamp house; y=0 water surface; deck +1.40; joins on all four sides')),
('walk_straight',straight,dict(W_,seed=2,note='8 m along x, 2.4 m wide, deck +1.40')),('walk_corner',corner,dict(W_,seed=3,note='4 x 4 m landing, open to +x and +z')),('walk_t',tee,dict(W_,seed=4,note='4 x 4 m landing, open to -x, +x and +z')),('walk_landing',landing,dict(W_,seed=5,note='4 x 4 m end piece, open to -x; stairs at +z down to a mooring stage at +0.38')),
('water_lantern',water_lantern,dict(W_,seed=6,note='stands in water, legs to -4 m')),('fish_weir',weir,dict(W_,seed=7,note='8 m along x, stands in water, foot -3.4 m')),('talk_line',talk_line,dict(W_,seed=8,warp=0.,note='8 m along x; y=0 is the deck'))]
if __name__=='__main__': emit('lowlantern',ALL)
