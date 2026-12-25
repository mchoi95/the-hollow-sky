"""Lonely things in the open: standing stones, a dead beacon tower, a hermit's hut, a wreck, a burial patch, a scarecrow."""
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../lib'))
from out import *; from ruin import *; from parts import *; from props import boat
from bells_places import STORY,flute,shard
def menhir(k,h,w,d,top=.5,lean=0.,waist=.0,seed=0,c=(0,0,0),yaw=0,flat=True,brk=False):
    """one undressed stone. The texture runs back and forth inside a single granite face, so it never shows a mortar line"""
    q=np.random.default_rng(seed); k.push(c,yaw,0,lean); m=17 if not k.lod else 8; n=max(5,int(round(h/.24))|1) if not k.lod else 5
    A=np.linspace(0,2*np.pi,m); V_=np.linspace(-.55,1,n)**1; V_=np.concatenate([np.linspace(-.18,0,2),np.linspace(0,1,n)[1:]]); ph=q.uniform(0,6.3,6); x0,y0,x1,y1=k.FACES[int(q.integers(5))]; P=[];U=[]
    for j,v in enumerate(V_):
        s=np.clip(v,0,1); bell=1-(1-top)*s**2.2-waist*np.sin(np.pi*min(1,s*1.25))+.10*(1-s)**3; row=[];uu=[]
        for i,a in enumerate(A):
            ca,sa=np.cos(a),np.sin(a); e=3.4; r=(abs(ca)**e+abs(sa)**e)**(-1/e); x,z=ca*r*w/2*bell,sa*r*d/2*(.62+.38*bell)
            b=.055*np.sin(a*2+ph[0]+v*5)+.05*np.sin(a*3+ph[1]-v*7)+.035*np.sin(a*5+ph[2]+v*13); b*=(.25 if flat and sa>.3 else 1.); y=v*h+(0 if v<.9 else (.16*np.sin(a+ph[3])+.10*np.sin(a*2+ph[4]))*h*.32*(1.6 if brk else 1))
            row.append((x*(1+b*2.0),y,z*(1+b*2.0))); t=(i%4); uu.append((x0+(x1-x0)*[0,.5,1,.5][t],y0+(y1-y0)*[0,.5,1,.5][j%4]))
        P.append(row);U.append(uu)
    P=np.array(P); P[:,-1]=P[:,0]; U=np.array(U); k.grid('block',P,U,flip=True,g=np.clip(.10+.35*(1-V_)[:,None]**2+.1*np.sin(A*2+ph[5])[None],0,1),aoff=.06)
    c0=P[-1,:-1].mean(0)+V(0,.05*h*.3,0); uc=np.array([(x0+x1)/2,(y0+y1)/2]); T=P[-1]; F=[[len(T),i+1,i] for i in range(len(T)-1)]; Q=np.vstack([T,c0]); UV=np.vstack([U[-1],uc]); N=nz(np.vstack([nz(T-c0)*V(.6,0,.6)+V(0,1,0),V(0,1,0)[None]])); k.fixwind(Q,N,np.array(F)); fn=np.cross(Q[F[0][1]]-Q[F[0][0]],Q[F[0][2]]-Q[F[0][0]]); F=np.array(F) if fn[1]>0 else np.array(F)[:,::-1]; k.add('block',Q,N,UV,F,.35,aoff=.05); k.pop(); return P
def foot(k,n,r,s=.34,seed=0):
    if k.lod: return
    q=np.random.default_rng(seed); k.single=True
    for i in range(n): a=q.uniform(0,6.3); k.rock((np.cos(a)*r*q.uniform(.8,1.3),.06,np.sin(a)*r*q.uniform(.6,1.1)),s*q.uniform(.6,1.2),'block',flat=.6,g=.45)
    k.single=False
def stone_a(k):
    """the tall one, with a picture cut into the side that faces the middle"""
    menhir(k,3.7,1.35,.72,.62,.03,seed=3); k.push((0,0,.355),0,-.02); k.quad('carving',[(-.44,.95,.0),(.44,.95,.0),(.41,2.80,.0),(-.41,2.80,.0)],uv=STORY(0),g=.25,ao=.8); k.pop(); foot(k,6,.75,seed=2); k.ccyl((0,-.3,0),.62,3.9); k.anchor('relief',(0,1.8,.45),(0,0,1))
def stone_b(k):
    """snapped off; the rest of it lies where it fell, a long time ago"""
    menhir(k,1.75,1.5,.8,.86,-.05,seed=5,brk=True); k.push((1.15,.28,-.75),.5,0,-1.48); menhir(k,1.9,1.25,.62,.55,0,seed=6,flat=False); k.pop(); foot(k,9,1.1,seed=4); k.ccyl((0,-.3,0),.68,2.0); k.cbox((2.0,.3,-1.2),(1.9,.8,1.1))
def stone_c(k):
    """waisted like a bell, a knot band running right round it"""
    P=menhir(k,3.1,1.25,.95,.40,.05,.05,seed=9,flat=False); foot(k,5,.75,seed=8); k.ccyl((0,-.3,0),.6,3.4)
    k.push((0,0,0),0,0,.05); y=2.05; G=[];U=[]; A=np.linspace(0,1,P.shape[1])
    for v,dy in ((.988,-.15),(.892,.15)): G.append([V(*[np.interp(y+dy,P[:,i,1],P[:,i,q]) for q in range(3)])*V(1.035,1,1.05) for i in range(P.shape[1])]); U.append([(t*4.,v) for t in A])
    k.grid('carving',G,U,flip=True,g=.12,aoff=.05); k.pop()
def stone_d(k):
    """leaning, with an iron staple and a bell that has no tongue"""
    menhir(k,2.7,1.0,.66,.5,-.13,seed=12); foot(k,6,.65,seed=11); k.ccyl((-.05,-.3,0),.52,3.0); 
    k.tube([(.12,2.05,.26),(.12,2.10,.55),(.12,2.0,.60)],.022,'iron',5,minlod=.05)
    if not k.lod: k.bell((.12,1.62,.60),.32,seg=10,band=False,clapper=False); k.tube([(.12,2.0,.60),(.12,1.94,.60)],.012,'iron',4)
def watchtower(k):
    """a beacon tower with its top gone and the fire basket still up there"""
    R=3.3; H=10.5; k.push((0,0,0),0); f=drum(k,R,H,jag=1.7,cut=lambda a:3.4*np.clip(np.cos(a-2.2),0,1)**2,th=.95,seg=22,slits=4,seed=7,ys=(.45,6.6)); k.pop()
    k.door((0,0,R+.02),1.15,2.15,0,arch=True,open_=.9); k.arch((0,0,R+.02),1.35,2.3,.7)
    rubble(k,(3.6,0,-3.2),2.8,2.2,.9,20); rubble(k,(-3.9,0,1.2),1.6,1.5,.5,9)
    for i in range(5 if not k.lod else 2): z=-1.8+i*.85; k.beam((-2.3,6.4,z),(2.3 if i%2 else .4,6.3,z),.22,.24,'timber',ch=.02,jit=.03,g=.2)   # what is left of the upper floor
    p=V(np.cos(-.9)*(R-.45),H-.6,np.sin(-.9)*(R-.45)); a=np.linspace(0,2*np.pi,11)
    for y,r in ((1.6,.34),(1.95,.44),(2.35,.52)): k.tube(np.stack([p[0]+r*np.cos(a),p[1]+y+0*a,p[2]+r*np.sin(a)],1),.028,'iron',5,cap=False,minlod=.03)
    for i in range(7 if not k.lod else 4): t=i*2*np.pi/(7 if not k.lod else 4); d=V(np.cos(t),0,np.sin(t)); k.tube([p+V(0,1.35,0)+d*.1,p+V(0,1.6,0)+d*.34,p+V(0,2.5,0)+d*.56],.024,'iron',4,minlod=.03)
    k.tube([p+V(0,-.6,0),p+V(0,1.4,0)],.06,'iron',6,minlod=.05); k.anchor('beacon',tuple(p+V(0,2.0,0)),(0,1,0)); [k.beam(tuple(p+V(-.3+.2*i,1.75,-.25)),tuple(p+V(-.1+.12*i,2.25,.3)),.09,.09,'burnt',ch=.01) for i in range(4 if not k.lod else 1)]
    k.anchor('perch',(0,H-.4,0),(0,0,1)); n=10
    for i in range(n):
        t=(i+.5)*2*np.pi/n; 
        if abs(t-np.pi/2)<.32: continue
        k.push(((R-.35)*np.cos(t),H*.4,(R-.35)*np.sin(t)),-t+np.pi/2); k.cbox((0,0,0),(2.1,H*.8+2,.95)); k.pop()
def hermit_hut(k):
    """somebody lived up here with every bell in the hills that would not ring"""
    L,W,H=5.0,3.9,2.0
    for a,b,holes in (((-L/2,W/2),(L/2,W/2),[(L/2-.55,0,L/2+.45,1.85),(L/2+1.05,.85,L/2+1.7,1.45)]),((L/2,-W/2),(-L/2,-W/2),())): k.wall(a,b,-1.2,H,'stone',th=.6,holes=[(x0,y0+1.2,x1,y1+1.2) for x0,y0,x1,y1 in holes],cell=.8,bump=.07,back=True,g=.15)
    t=np.tan(.80)
    for a,b in (((L/2,W/2),(L/2,-W/2)),((-L/2,-W/2),(-L/2,W/2))): k.wall(a,b,-1.2,H+W/2*t,'stone',th=.6,cell=.8,bump=.07,back=True,g=.15,gable=lambda u:H+1.2+(W/2-abs(u-W/2))*t)
    roof(k,L,W,H,.80,oe=.55,og=.40,sag=.22,mat='turf',ridge='none',finial=False,barge=True)
    k.door((-.05,0,W/2+.02),.95,1.82,0,open_=0); k.window((1.38-.5+.5,.85,W/2+.02),.6,.58,0,glow=1.,shutters=True)
    chimney(k,(-L/2-.25,0),.85,.8,-.4,H+W/2*t+.75); k.quad('cobble',[(-L/2,.03,W/2),(L/2,.03,W/2),(L/2,.03,-W/2),(-L/2,.03,-W/2)],n=(0,1,0),g=.1)
    if not k.lod:   # the ones that would not ring
        for i,(x,s) in enumerate(((-2.1,.26),(-1.55,.18),(-1.05,.32),(.75,.2),(1.95,.28),(2.35,.17))): y=H-.42-.05*(i%2); z=W/2+.50; k.tube([(x,y+.28,z-.04),(x,y,z)],.010,'iron',4); k.bell((x,y-s,z),s,seg=9,band=False,clapper=False)
    k.block((1.9,.22,W/2+.85),(1.5,.12,.42),'planks',ch=.02,g=.2); [k.rock((1.9+s*.55,.08,W/2+.85),.2,'stone') for s in (-1,1)]
    for i in range(16 if not k.lod else 4): r=i//6 if not k.lod else i//2; q=i%6 if not k.lod else i%2; k.beam((-L/2-.2,.14+r*.2,-W/2-.50-(q*.22+r*.1)*(1 if not k.lod else 2.5)),(-L/2+1.0,.14+r*.2,-W/2-.50-(q*.22+r*.1)*(1 if not k.lod else 2.5)),.19 if not k.lod else .4,.19 if not k.lod else .4,'timber',ch=.05,g=.2)
    k.anchor('seat',(1.9,.28,W/2+.95),(0,0,1)); k.cbox((0,1.6,0),(L+.5,4,W+.5)); k.cbox((1.9,.1,W/2+.85),(1.5,.4,.45)); k.cbox((-L/2+.4,.3,-W/2-1.1),(1.4,.8,1.4))
def wreck(k):
    """a bigger boat than anybody on this lake builds now, half gone back into the shingle"""
    k.push((0,.12,0),0,-.05,.42); boat(k,L=8.6,W=2.7,oars=False,wreck=True)
    for i in range(7 if not k.lod else 4):
        z=-3.0+i*(1.0 if not k.lod else 1.9); w=1.28*(1-abs(z/4.3)**2.1)**.9
        for s in (-1,1): k.tube([(0,.06,z),(s*w*.62,.14,z),(s*w*.95,.45,z),(s*(w+.05),.95+k.r.uniform(-.25,.35)*(1 if s>0 else .3),z)],[.07,.065,.055,.035],'timber',5,minlod=.02,g=.5)
    k.pop(); k.beam((1.7,.05,-2.6),(2.6,.18,2.4),.20,.20,'timber',g=.6,ch=.03); k.cbox((0,.4,0),(2.4,1.2,8.0))
    foot(k,8,2.2,.3,seed=3)
def graves(k):
    """six low mounds and what was theirs"""
    for i,(x,z,yaw,h) in enumerate(((-2.6,-1.4,.08,1.0),(-.7,-1.6,-.05,.8),(1.3,-1.3,.04,1.1),(-1.9,1.5,-.1,.7),(.2,1.7,.06,.95),(2.3,1.6,-.04,.6))):
        k.push((x,0,z),yaw); n=9 if not k.lod else 5; u=np.linspace(-1,1,n); X,Z=np.meshgrid(u,u); e=np.clip(1-(X**2)**1.2,0,1)*np.clip(1-(Z**2)**2,0,1); P=np.stack([X*.62,-.12+.46*e**.7,Z*1.15],-1); k.grid('turf',P,np.stack([P[...,0],P[...,2]],-1)/2.2,flip=True,g=.5,aoff=.1); menhir(k,h,.52,.17,.7,k.r.uniform(-.1,.1),seed=30+i,c=(0,0,-1.25)) 
        if not k.lod and i in (0,4): k.bell((0,.30,.1),.22,seg=9,band=False,clapper=False)
        k.ccyl((0,-.2,-1.25),.26,h+.2); k.pop()
    if not k.lod:
        for i in range(22): a=i*2*np.pi/22; k.single=True; k.rock((np.cos(a)*4.1,.05,np.sin(a)*3.3),.24*k.r.uniform(.6,1.2),'block',flat=.6,g=.5); k.single=False
def scarecrow(k):
    """it has a bell for a head. the crows are not fooled; other things are"""
    k.beam((0,-.4,0),(.05,2.15,0),.09,.09,'timber',taper=.9,minlod=.02); k.beam((-.85,1.52,.02),(.85,1.60,.02),.07,.07,'timber',minlod=.02,taper=.9); k.uvbox=(.02,.05,.24,.45)
    n=9 if not k.lod else 5; A=np.linspace(0,2*np.pi,n); rows=[(1.74,.16,.12),(1.58,.34,.17),(1.15,.30,.20),(.75,.38,.26),(.42,.46,.32)]; q=np.random.default_rng(4); P=[[(np.cos(a)*rx*(1+.10*np.sin(a*4+j)),y+(0 if j<4 else .16*np.sin(a*5)+.1*np.sin(a*3)),np.sin(a)*rz*(1+.12*np.sin(a*5+j))) for a in A] for j,(y,rx,rz) in enumerate(rows)]; k.grid('cloth',P,[[(a/6.28*.5,y*.5) for a in A] for y,_,_ in rows],two=True,g=.3,flip=True)
    for s in (-1,1): G=[[(s*x,1.60-dy-.05*(x-.2)+(.05 if x>.5 else 0),.03+z) for dy,z in ((-.05,0),(.09,.11),(.22,.02),(.09,-.08),(-.05,0))] for x in (.18,.45,.74)]; k.grid('cloth',G,[[(j*.1,i*.12) for j in range(5)] for i in range(3)],two=True,g=.3); (None if k.lod else [k.tube([(s*.74,1.56,.03),(s*(.86+.05*q.uniform(-1,1)),1.44+.12*q.uniform(-1,1),.03+.1*q.uniform(-1,1))],.008,'thatch',3) for _ in range(7)])
    k.uvbox=None; k.tube([(-.2,1.70,.12),(0,1.62,.2),(.2,1.70,.12)],.03,'thatch',5); k.push((.05,1.84,0),0,.12,.10); k.bell((0,0,0),.40,seg=12,band=False,clapper=True); k.pop(); k.ccyl((0,0,0),.18,2.2)
def ice_step(k):
    """one tread of the river that stopped: a flat pool, a lip, and the fall below it caught halfway down"""
    W=20.; n=19 if not k.lod else 8
    lip=lambda x:3.2*(1-(x/(W/2))**2)+.7*np.sin(x*.9)+.4*np.sin(x*2.3+1)
    for row,(dz,h,r0) in enumerate(((0,1.,1.),(-1.1,.92,1.15))):
        if row and k.lod: continue
        for i in range(n+row): x=-W/2+W*(i+.5-.5*row)/n; e=1-.55*abs(x/(W/2))**3; flute(k,x+k.r.uniform(-.25,.25),lip(x)+dz-.3,-9.5*e*k.r.uniform(.72,1.05),.25,k.r.uniform(.55,.95)*r0*(1.7 if k.lod else 1),9 if not k.lod else 5,.2,.5)
    q,m=(15,9) if not k.lod else (6,4); X,V_=np.meshgrid(np.linspace(-1,1,q),np.linspace(0,1,m)); x=X*W/2*(1-.12*V_); z=lip(x)*(1-V_)+.35*(1-V_)-15*V_; y=.32-.55*np.clip(1-V_*9,0,1)+.35*np.sin(X*3+V_*5)*V_+.5*np.abs(X)**4+1.3*V_**2; k.grid('ice',np.stack([x,y,z],-1),np.stack([x,z],-1)/3.4,flip=True,g=0,aoff=.3)
    if not k.lod:
        for i in range(14): x=k.r.uniform(-W/2,W/2); L=k.r.uniform(1.2,4.5); k.tube([(x,.1,lip(x)+.5),(x+.05,-L*.6,lip(x)+.62),(x,-L,lip(x)+.6)],[.22,.12,.01],'ice',5,cap=False,g=0)
        for i in range(7): x=k.r.uniform(-W/2.4,W/2.4); shard(k,(x,-.1,k.r.uniform(-9,1)),k.r.uniform(.3,.7),k.r.uniform(.7,2.0),k.r.uniform(-.5,.5),k.r.uniform(-.5,.5),k.r.uniform(0,1))
L_=dict(warp=.05,wf=.2,damp=1.,moss=1.25); T_=dict(warp=.05,moss=.9,soot=.15)
LAND=[('stone_a',stone_a,dict(L_,seed=31,note='standing stone; the picture faces +z')),('stone_b',stone_b,dict(L_,seed=32,note='snapped stone with its top beside it')),('stone_c',stone_c,dict(L_,seed=33,note='')),('stone_d',stone_d,dict(L_,seed=34,note='a bell without a tongue on a staple')),
('watchtower',watchtower,dict(T_,seed=35,note='beacon basket at `beacon`; door at +z')),('hermit_hut',hermit_hut,dict(T_,seed=36,note='turf roof, bells that will not ring under the eave')),('wreck_boat',wreck,dict(L_,seed=37,note='')),('graves',graves,dict(L_,seed=38,note='six graves in a ring of stones')),('scarecrow',scarecrow,dict(L_,moss=.4,seed=39,note='')),('ice_step',ice_step,dict(warp=0.,damp=0.,moss=0.,ground=False,aodist=3.,seed=40,note='y=0 is the pool, lip at +z, frozen fall hangs to about -9 m, pool runs back to z=-15'))]
