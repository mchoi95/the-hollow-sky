"""Street, market, quay and wilderness props. All use the shared materials, so one batch draws every prop."""
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../lib'))
from out import *; from parts import *; from tolven_town import barrel,basket,bucket,bench,anvil,slack_tub
def crate(k,s=.62,h=.5,open_=False):
    n=3 if not k.lod else 1
    for yaw in (0,np.pi/2,np.pi,-np.pi/2):
        with face(k,(0,0,0),yaw):
            for i in range(n): k.beam((-s/2,h*(i+.5)/n,s/2-.02),(s/2,h*(i+.5)/n,s/2-.02),h/n-.012,.03,'planks',up=(0,0,1),ch=0,skip='bse' if not open_ else 'se',minlod=0)
            for x in (-s/2+.04,s/2-.04): k.beam((x,0,s/2+.005),(x,h+.01,s/2+.005),.075,.03,'timber',up=(0,0,1),ch=.006,minlod=.2,skip='b')
    if not open_:
        for i in range(n): k.beam((-s/2-.02,h+.012,-s/2+s*(i+.5)/n),(s/2+.02,h+.012,-s/2+s*(i+.5)/n),s/n-.01,.03,'planks',ch=0 if i else .005,minlod=0)
        k.beam((-s/2+.09,h+.035,-s/2+.02),(-s/2+.09,h+.035,s/2-.02),.07,.022,'timber',ch=0); k.beam((s/2-.09,h+.035,-s/2+.02),(s/2-.09,h+.035,s/2-.02),.07,.022,'timber',ch=0)
    k.cbox((0,h/2,0),(s,h,s))
def crates(k): crate(k); k.push((.75,0,.1),.3); crate(k,.5,.42); k.pop(); k.push((.1,.55,-.02),.5); crate(k,.46,.38); k.pop()
def lantern_glass(k,r=.075,h=.17):
    """six-sided horn lantern, base at 0; pane carries the glow"""
    n=6 if not k.lod else 4; a=np.linspace(0,2*np.pi,n+1); k.lathe([(r*1.25,0),(r*1.25,.018),(r,.03)],n,'iron',smooth=False); 
    for i in range(n): p0,p1=[(r*np.cos(q),0,r*np.sin(q)) for q in (a[i],a[i+1])]; k.quad('cloth',[(p1[0],.025,p1[2]),(p0[0],.025,p0[2]),(p0[0],.025+h,p0[2]),(p1[0],.025+h,p1[2])],uv=[[.80,.95],[.84,.95],[.84,.88],[.80,.88]],b=1.,g=0,ao=.8,n=((p0[0]+p1[0]),0,(p0[2]+p1[2]))); k.beam((p0[0],.02,p0[2]),(p0[0],.03+h,p0[2]),.014,.014,'iron',ch=0)
    k.lathe([(r*1.45,h+.02),(r*1.35,h+.035),(r*.55,h+.10),(r*.35,h+.105),(r*.4,h+.14),(.0,h+.15)],n*2,'iron'); q=np.linspace(0,np.pi,6); k.tube(np.stack([.045*np.cos(q),h+.14+.05*np.sin(q),0*q],1),.006,'iron',4,cap=False)
def lantern(k): lantern_glass(k,.085,.19); k.anchor('light',(0,.12,0),(0,1,0))
def lamp_post(k):
    """street lantern on an iron arm, with a hook for a basket of moss"""
    k.block((0,.12,0),(.5,.36,.5),'block',ch=.05,g=.3); k.beam((0,.25,0),(0,3.05,0),.17,.17,'timber',taper=.82,minlod=.05); k.beam((0,2.95,-.1),(0,2.95,.72),.09,.11,'timber',minlod=.05); a=np.linspace(0,np.pi/2,6); k.tube(np.stack([0*a,2.35+.5*np.sin(a),.08+.5*(1-np.cos(a))],1),.016,'iron',5); k.lathe([(.12,3.05),(.02,3.24)],6,'slate',c=(0,0,0)); k.tube([(0,2.9,.62),(0,2.74,.62)],.008,'iron',4)
    k.push((0,2.42,.62)); lantern_glass(k,.105,.24); k.pop(); k.anchor('light',(0,2.55,.62),(0,-1,0)); k.ccyl((0,0,0),.14,3)
def wheel(k,R=.62,w=.075,spokes=10,mat='timber'):
    """in the local xy plane, axle along z"""
    n=16 if not k.lod else 8; a=np.linspace(0,2*np.pi,n+1); 
    for i in range(n): m=(a[i]+a[i+1])/2; k.beam((R*np.cos(a[i]),R*np.sin(a[i]),0),(R*np.cos(a[i+1]),R*np.sin(a[i+1]),0),w,.095,mat,up=(np.cos(m),np.sin(m),0),ends=False,ch=.012 if not k.lod else 0,minlod=0); 
    if not k.lod: k.push((0,0,0),0,np.pi/2); k.lathe([(R+.053,-w*.42),(R+.058,w*.42)],n,'iron'); k.pop()
    for i in range(spokes if not k.lod else 4): q=i*2*np.pi/(spokes if not k.lod else 4)+.1; k.beam((.06*np.cos(q),.06*np.sin(q),0),((R-.04)*np.cos(q),(R-.04)*np.sin(q),0),.045,.055,mat,up=(0,0,1),ch=0,minlod=0,ends=False)
    k.push((0,0,0),0,np.pi/2); k.lathe([(.05,-.13),(.085,-.11),(.10,0),(.085,.11),(.05,.13),(0,.13)],8,mat); k.pop()
def cart(k,load='sacks'):
    """two-wheeled dray resting on its shafts"""
    k.push((0,.66,0),0,.085); L,W=2.3,1.25
    for i in range(6 if not k.lod else 1): n=6 if not k.lod else 1; x=-W/2+W*(i+.5)/n; k.beam((x,.10,-L/2),(x,.10,L/2),W/n-.012,.04,'planks',ch=0,minlod=0)
    for x in (-W/2+.12,W/2-.12): k.beam((x,.02,-L/2-.05),(x,.02,L/2+1.75),.09,.12,'timber',taper=.75,minlod=.05)
    for z in (-L/2+.1,0,L/2-.1): k.beam((-W/2,.03,z),(W/2,.03,z),.09,.08,'timber')
    for x in (-W/2,W/2):
        for z in np.linspace(-L/2+.08,L/2-.08,5): k.beam((x,.1,z),(x+np.sign(x)*.10,.62,z),.05,.05,'timber',ch=0)
        for y in (.30,.52): k.beam((x+np.sign(x)*(y-.1)*.2,y,-L/2-.03),(x+np.sign(x)*(y-.1)*.2,y,L/2+.03),.035,.13,'planks',minlod=.1)
    for y in (.26,.46): k.beam((-W/2-.02,y,-L/2),(W/2+.02,y,-L/2),.035,.14,'planks',minlod=.1)
    k.tube([(-W/2-.32,-.04,-.1),(W/2+.32,-.04,-.1)],.045,'timber',6,minlod=.01)
    if load=='sacks':
        k.uvbox=CANVAS
        for x,z,y,r in ((-.28,-.7,.3,.30),(.3,-.62,.3,.32),(0,-.15,.28,.31),(-.3,.42,.27,.28),(.02,-.62,.62,.27)): k.push((x,y,z),k.r.uniform(0,3)); k.lathe([(.05,-r*.62),(r*.9,-r*.45),(r*1.02,0),(r*.7,r*.42),(r*.18,r*.62),(r*.26,r*.8),(0,r*.8)],9,'cloth'); k.pop()
        k.uvbox=None
    elif load=='hay': k.push((0,.12,0)); hay(k,1.35,2.2,1.05); k.pop()
    k.pop()
    for s in (-1,1): k.push((s*(W/2+.2),.66-.045,-.1),np.pi/2); wheel(k,.62); k.pop()
    k.cbox((0,.7,.2),(1.7,1.2,2.4)); k.anchor('hitch',(0,.35,2.6),(0,0,1))
def hay(k,w=2.0,d=2.0,h=1.6,round_=False):
    """hay heap: soft lump with a ragged foot"""
    n,m=(9,14) if not k.lod else (4,8); P=[];U=[]
    for i,f in enumerate(np.linspace(0,1,n)):
        row=[];ru=[]
        for j,a in enumerate(np.linspace(0,2*np.pi,m+1)):
            pw=.62; c,s=np.cos(a),np.sin(a); rr=(1-f**2.6)**.5 if f<1 else 0; q=V(np.sign(c)*abs(c)**pw*w/2*rr,h*f,np.sign(s)*abs(s)**pw*d/2*rr); e=1+.10*noise3(q[None]*1.0+V(3,0,1),1.1,1)[0]; row.append(q*[e,1,e]); ru.append((a*(w+d)/4/TILE['thatch'],-f*(h+w*.3)/TILE['thatch']))
        row[-1]=row[0]; P.append(row);U.append(ru)
    k.grid('thatch',P,U,flip=True,g=.05,aoff=.08); k.cbox((0,h/2,0),(w*.9,h,d*.9))
    if not k.lod:
        for i in range(26): a=k.r.uniform(0,6.3); b=V(np.cos(a)*w/2*1.0,k.r.uniform(.03,h*.7),np.sin(a)*d/2*1.0); b*=[1-.3*(b[1]/h)**2,1,1-.3*(b[1]/h)**2]; q=nz(k.r.normal(0,1,3)*[1,.5,1])*.28; k.tri('thatch',[b,b+q*.2+V(0,.03,0),b+q]); k.tri('thatch',[b,b+q,b+q*.2+V(0,.03,0)])
def haystack(k):
    k.lathe([(1.35,0),(1.55,.5),(1.62,1.1),(1.40,1.8),(.85,2.5),(.28,3.05),(.12,3.2)],14,'thatch',jag=lambda a,i:.05*np.sin(a*3+i)); [k.lathe([(r,y),(r+.02,y-.05)],12,'thatch',g=.4) for r,y in ()]; k.beam((0,3.0,0),(.03,3.75,0),.09,.09,'timber',minlod=.05)
    if not k.lod: 
        for y,r in ((1.45,1.57),(2.05,1.25)): a=np.linspace(0,2*np.pi,15); k.tube(np.stack([r*np.cos(a),y+.06*np.sin(a*2),r*np.sin(a)],1),.022,'thatch',4,cap=False)
        for i in range(34): a=k.r.uniform(0,6.3); y=k.r.uniform(.02,1.2); b=V(np.cos(a)*1.52,y,np.sin(a)*1.52); q=nz(V(np.cos(a)*.8,-.9,np.sin(a)*.8)+k.r.normal(0,.35,3))*.34; s_=V(-np.sin(a),0,np.cos(a))*.035; k.tri('thatch',[b-s_,b+s_,b+q]); k.tri('thatch',[b+s_,b-s_,b+q])
    k.ccyl((0,0,0),1.5,3.1)
def woodpile(k,n=9,rows=6,L=1.0):
    r=.085
    if k.lod: k.block((0,rows*r*.87,0),(n*r*2,rows*r*1.75,L),'timber',minlod=0); 
    else:
        for j in range(rows):
            for i in range(n-(j%2)):
                R=r*k.r.uniform(.8,1.06); x=-n*r+r+i*2*r+(j%2)*r; y=r+j*r*1.74; dz=k.r.uniform(-.05,.05)
                k.push((x,y,dz),0,np.pi/2); k.lathe([(R,-L/2),(R,L/2)],6,'timber',a0=j,a1=j+2*np.pi); [k.add('planks',[(R*np.cos(q),s*L/2,R*np.sin(q)) for q in np.linspace(j,j+2*np.pi,7)[:-1]],np.tile([0,float(s),0],(6,1)),[(R*np.cos(q)*1.2,R*np.sin(q)*1.2) for q in np.linspace(0,2*np.pi,7)[:-1]],[[0,i2+1,i2+2] if s<0 else [0,i2+2,i2+1] for i2 in range(4)],0) for s in (-1,1)]; k.pop()
    for s in (-1,1): k.beam((s*(n*r+.05),0,.0),(s*(n*r+.09),rows*r*1.75+.12,0),.08,.08,'timber',minlod=.05)
    k.cbox((0,rows*r*.87,0),(n*r*2,rows*r*1.75,L))
def firepit(k):
    for i in range(11 if not k.lod else 6): n=11 if not k.lod else 6; a=i*2*np.pi/n; k.rock((.62*np.cos(a),.09,.62*np.sin(a)),k.r.uniform(.15,.2),'stone',flat=.8)
    k.lathe([(.56,.02),(.3,.07),(0,.10)],10,'burnt',smooth=True); 
    for i in range(6): a=i*np.pi/3+.2; k.beam((.42*np.cos(a),.09,.42*np.sin(a)),(-.02*np.cos(a),.42,-.02*np.sin(a)),.085,.085,'burnt',minlod=.05,b_=.25)
    for i in range(3): a=i*2*np.pi/3; k.beam((.95*np.cos(a),0,.95*np.sin(a)),(-.04*np.cos(a),1.55,-.04*np.sin(a)),.05,.05,'timber',minlod=.04)
    k.chain((0,1.5,0),(0,.92,0),0,r=.012); k.lathe([(0,.52),(.13,.55),(.19,.66),(.18,.80),(.15,.86),(.17,.90)],10,'iron'); k.lathe([(.15,.89),(0,.82)],10,'iron',smooth=False) ; a=np.linspace(0,np.pi,6); k.tube(np.stack([.16*np.cos(a),.88+.12*np.sin(a),0*a],1),.009,'iron',4,cap=False)
    k.anchor('fire',(0,.12,0),(0,1,0)); k.anchor('light',(0,.6,0),(0,1,0)); k.anchor('smoke',(0,1.2,0),(0,1,0)); k.ccyl((0,0,0),.8,.6)
def brazier(k):
    for i in range(3): a=i*2*np.pi/3; k.tube([(.30*np.cos(a),0,.30*np.sin(a)),(.13*np.cos(a),.5,.13*np.sin(a)),(.27*np.cos(a),.95,.27*np.sin(a))],.018,'iron',5,minlod=.01)
    a=np.linspace(0,2*np.pi,13); [k.tube(np.stack([r*np.cos(a),np.full(13,y),r*np.sin(a)],1),.013,'iron',4,cap=False) for r,y in ((.155,.42),)]; k.lathe([(.05,.70),(.22,.76),(.29,.90),(.30,1.0),(.27,.99),(.20,.84),(0,.84)],12,'iron'); k.lathe([(.26,.93),(0,1.03)],9,'burnt',b=.55,smooth=False); k.anchor('fire',(0,1.0,0),(0,1,0)); k.anchor('light',(0,1.3,0),(0,1,0)); k.ccyl((0,0,0),.32,1.05)
def torch(k):
    """wall torch: back plate at z=0, flame forward"""
    k.block((0,0,.012),(.09,.28,.024),'iron',ch=.006); k.tube([(0,-.06,.02),(0,-.02,.12),(0,.06,.17)],.013,'iron',5); a=np.linspace(0,2*np.pi,9); k.tube(np.stack([.045*np.cos(a),np.full(9,.07),.17+.045*np.sin(a)],1),.009,'iron',4,cap=False); k.beam((0,-.16,.12),(0,.32,.21),.05,.05,'timber',minlod=.03); k.uvbox=CANVAS; k.lathe([(.03,.24),(.062,.29),(.06,.40),(.02,.44)],8,'burnt',c=(0,0,.205)); k.uvbox=None; k.anchor('fire',(0,.43,.22),(0,1,0)); k.anchor('light',(0,.55,.3),(0,0,1))
def fish_rack(k):
    for z in (-.75,.75): 
        for s in (-1,1): k.beam((s*.5,0,z),(-s*.06,1.98,z),.07,.07,'timber',minlod=.05)
    for y,x in ((1.88,0),(1.35,.20),(1.35,-.20)): k.tube([(x,y,-.98),(x,y+.02,.98)],.028,'timber',5,minlod=.02)
    for x,y,n in ((0,1.86,8),(.20,1.33,8),(-.20,1.33,7)):
        for i in range(n if not k.lod else 2):
            z=-.68+1.36*i/((n if not k.lod else 2)-1)+k.r.uniform(-.03,.03); L=k.r.uniform(.38,.5); w=.075; t=k.r.uniform(-.3,.3)
            k.push((x,y,z),t); P=np.array([[(-.004,-.02,0),(.004,-.02,0)],[(-w*.35,-.10*L/.4,.0),(w*.35,-.10*L/.4,0)],[(-w*.55,-.22*L/.4,0),(w*.55,-.22*L/.4,0)],[(-w*.4,-.33*L/.4,0),(w*.4,-.33*L/.4,0)],[(-w*.10,-.38*L/.4,0),(w*.10,-.38*L/.4,0)],[(-w*.45,-.45*L/.4,0),(w*.45,-.45*L/.4,0)]])
            q=np.concatenate([P[:,:1],(P[:,:1]+P[:,1:])/2+[0,0,.018],P[:,1:]],1); q2=q.copy();q2[:,1,2]*=-1; uv=np.stack([np.tile([0,.05,.1],(6,1)),np.linspace(0,.35,6)[:,None].repeat(3,1)],-1); k.uvbox=FELT; k.grid('plaster',q,uv,g=.45,flip=True); k.grid('plaster',q2,uv,g=.55); k.uvbox=None; k.pop()
    k.cbox((0,1,0),(1.0,2.0,1.9))
def net_rack(k):
    """drying net as real cord: a sagging diamond mesh between poles"""
    for x in (-1.7,0,1.7): k.beam((x,-.3,0),(x+k.r.uniform(-.05,.05),2.25,0),.10,.10,'timber',minlod=.05); k.beam((x,-.1,-.65),(x,1.55,-.03),.07,.07,'timber',minlod=.05)
    k.tube([(-1.95,2.15,0),(1.95,2.18,0)],.035,'timber',6,minlod=.02); n,m=(15,9) if not k.lod else (1,1); X=lambda u:-1.65+3.3*u; f=lambda u,v:V(X(u),2.14-v*(1.45+.22*np.sin(u*np.pi*2)**2),.05+.30*v**1.5+.05*np.sin(u*9+v*4))
    if k.lod:
        us=np.linspace(0,1,7); k.uvbox=FELT
        for i in range(6): k.beam(f(us[i],0),f(us[i],1),.02,.02,'thatch',minlod=0,ends=False,skip='lb'); 
        k.uvbox=None; k.tube([f(u,1) for u in us],.035,'thatch',4,minlod=.01)
    else:
        def cord(a,b,w=.011): 
            d=nz(b-a); s=nz(np.cross(d,V(0,.2,1)))*w; k.quad('thatch',[a-s,a+s,b+s,b-s],two=True,uv=[[0,0],[.02,0],[.02,.2],[0,.2]])
        for i in range(n):
            for j in range(m):
                u0,u1,v0,v1=i/n,(i+1)/n,j/m,(j+1)/m; 
                if (i+j)%2: cord(f(u0,v0),f(u1,v1))
                else: cord(f(u1,v0),f(u0,v1))
        k.tube([f(u,1) for u in np.linspace(0,1,12)],.022,'thatch',4); [k.lathe([(0,-.06),(.05,-.03),(.05,.03),(0,.06)],6,'planks',c=tuple(f(u,1.02))) for u in np.linspace(.04,.96,8)]
    k.cbox((0,1.1,.05),(3.6,2.2,.5))
def table_set(k):
    bench(k,1.9,.8,.76); [(k.push((0,0,z)),bench(k,1.7,.30,.44),k.pop()) for z in (-.78,.78)]
    if not k.lod: k.lathe([(.05,.76),(.06,.84),(.05,.90),(.045,.90),(.04,.79),(0,.78)],8,'planks',c=(.5,0,.15)); k.lathe([(.05,.76),(.06,.84),(.05,.90),(.045,.90),(.04,.79),(0,.78)],8,'planks',c=(-.55,0,-.1)); k.lathe([(.06,.76),(.14,.80),(.13,.80),(0,.78)],10,'timber',c=(0,0,.1)); k.lathe([(.09,.78),(.11,.84),(.07,.89),(0,.90)],8,'thatch',c=(0,0,.1)); k.lathe([(.022,.76),(.02,.86),(.006,.87)],6,'plaster',c=(.1,0,-.2))
def benchp(k): bench(k,1.6,.34,.45)
def banner(k,v=0):
    """2.6 m banner on a crossbar; hang bar at origin, cloth falls to -2.55. Wind: vertex colour G runs 0 at the bar to 1 at the hem? no: use height"""
    k.tube([(-.72,0,0),(.72,0,0)],.03,'timber',6,minlod=.02); [k.lathe([(0,-.06),(.045,0),(0,.06)],6,'bronze',c=(s*.74,0,0)) for s in (-1,1)]; [k.tube([(s*.55,.02,0),(0,.35,0)],.007,'thatch',4) for s in (-1,1)]
    u0=0 if v==0 else .5; L=2.55; n=11 if not k.lod else 4; m=6 if not k.lod else 3; 
    def fold(x,y): return .05*np.sin(x*4.2+y*1.1)*(-y/L)**.8+.03*np.sin(x*9+y*2)*(-y/L)
    P=[];U=[]
    for y in np.linspace(0,-L,n): P.append([(x,y,fold(x,y)) for x in np.linspace(-.6,.6,m)]); vv=.012+.01*0; f=-y/L; vt=.02+.05*np.clip(f/.25,0,1) if f<.25 else (.07+.40*(f-.25)/.60 if f<.85 else .47+.0*(f-.85)); U.append([(u0+.03+.44*i/(m-1),vt) for i in range(m)])
    k.grid('cloth',P,U,flip=True,two=True,g=.05); y=-L
    for i in range(3): x0,x1=-.6+.4*i,-.2+.4*i; p=[(x0,y,fold(x0,y)),(x1,y,fold(x1,y)),((x0+x1)/2,y-.30,fold((x0+x1)/2,y-.2))]; k.add('cloth',p,np.tile([0,0,1.],(3,1)),[[u0+.05,.47],[u0+.09,.47],[u0+.07,.485]],[[0,2,1]],.1); k.add('cloth',p,np.tile([0,0,-1.],(3,1)),[[u0+.05,.47],[u0+.09,.47],[u0+.07,.485]],[[0,1,2]],.1)
def banner_pole(k,v=0): k.block((0,.1,0),(.55,.3,.55),'block',ch=.05); k.beam((0,.1,0),(0,4.6,0),.13,.13,'timber',taper=.7,minlod=.05); k.lathe([(.03,4.55),(.09,4.65),(.03,4.78),(0,4.95)],7,'bronze'); k.beam((0,4.2,-.05),(0,4.2,.3),.08,.08,'timber',minlod=.05); k.push((0,4.15,.24)); banner(k,v); k.pop(); k.ccyl((0,0,0),.14,4.6)
def beehive(k):
    k.block((0,.42,0),(.85,.06,.75),'planks',ch=.01); [k.beam((x,0,z),(x*.9,.40,z*.9),.09,.09,'timber',minlod=.05) for x in (-.32,.32) for z in (-.27,.27)]; pr=[]; 
    for i in range(7): f=i/6; r=.30*np.sqrt(max(0,1-(f*.98)**2.4))+.01; y=.45+.50*f; pr+=[(r+.0,y),(r+.022,y+.035)]
    k.lathe(pr+[(.02,1.0)],13,'thatch'); k.block((0,.50,.315),(.12,.05,.03),'burnt',ch=0); k.slates((-.42,1.02,.40),(.42,1.02,.40),(-.42,1.26,0),(.42,1.26,0),exp=.2,cell=.4,under=False,butt=.015); k.slates((-.42,1.02,-.40),(.42,1.02,-.40),(-.42,1.26,0),(.42,1.26,0),exp=.2,cell=.4,under=False,butt=.015); [k.beam((x,.4,-.3),(x,1.05,-.3),.05,.05,'timber') for x in (-.36,.36)]; k.anchor('bees',(0,.52,.5),(0,0,1)); k.cbox((0,.6,0),(.85,1.2,.8))
def saddle_rack(k):
    """dragon saddle stand: high pommel, broad flaps, straps"""
    k.beam((-.55,1.0,0),(.55,1.0,0),.16,.16,'timber',minlod=.05); [k.beam((x,0,s*.38),(x,1.0,s*.03),.085,.085,'timber',minlod=.05) for x in (-.48,.48) for s in (-1,1)]; k.beam((-.48,.35,0),(.48,.35,0),.06,.08,'timber')
    k.uvbox=(.30,.55,.47,.95); us=np.linspace(-1,1,9 if not k.lod else 5); P=[];U=[]
    for i,x in enumerate(np.linspace(-.42,.42,6 if not k.lod else 3)): e=(x/.42); P.append([(x*(1-.12*abs(t)),1.13+.11*abs(e)**2.2-.50*max(0,abs(t)-.22)**1.2,.20*np.sign(t)*min(1,abs(t)*2.2)+.10*t) for t in us]); U.append([(t*.5,x) for t in us])
    k.grid('cloth',P,U,g=.35,two=True); k.tube([(.40,1.18,-.14),(.47,1.36,0),(.40,1.18,.14)],.045,'timber',6); k.tube([(-.40,1.18,-.18),(-.47,1.32,0),(-.40,1.18,.18)],.05,'timber',6); [k.beam((x,1.0,s*.26),(x+.02,.52,s*.30),.05,.012,'cloth',ch=0) for x in (-.2,.15) for s in (-1,1)]; k.uvbox=None; k.cbox((0,.6,0),(1.1,1.2,.7))
def trough(k): 
    k.block((0,.24,0),(1.7,.46,.62),'block',ch=.05,g=.25); k.quad('burnt',[(-.72,.475,.20),(.72,.475,.20),(.72,.475,-.20),(-.72,.475,-.20)],ao=.3,g=0); [k.beam((-.8,.50,z),(.8,.50,z),.12,.07,'block',ch=.02) for z in (-.25,.25)]; [k.beam((x,.50,-.3),(x,.50,.3),.12,.07,'block',ch=.02) for x in (-.78,.78)]; k.cbox((0,.27,0),(1.7,.54,.62)); k.anchor('water',(0,.47,0),(0,1,0),width=1.44,height=.4)
def signpost(k):
    """waymarker: carved boards with pictures, no letters"""
    k.rock((.12,.08,.1),.24,'stone'); k.rock((-.14,.07,-.05),.2,'stone'); k.beam((0,-.4,0),(.04,2.7,0),.15,.15,'timber',taper=.85,minlod=.05); k.slates((-.24,2.62,.2),(.28,2.62,.2),(-.24,2.82,0),(.28,2.82,0),exp=.2,cell=.4,under=True,butt=.012,th=.03); k.slates((-.24,2.62,-.2),(.28,2.62,-.2),(-.24,2.82,0),(.28,2.82,0),exp=.2,cell=.4,under=True,butt=.012,th=.03)
    for y,yaw,L in ((2.25,.25,.95),(1.92,2.5,.85),(1.6,-1.1,.75)):
        k.push((.03,y,0),yaw); k.beam((-.18,0,.10),(L-.12,0,.10),.05,.22,'planks',ch=.012,minlod=.02); k.beam((L-.12,0,.10),(L+.10,0,.10),.05,.20,'planks',taper=.1,ch=0,minlod=.02); 
        if not k.lod: k.push((L*.45,0,.135)); a=np.linspace(0,2*np.pi,9); (k.tube(np.stack([.055*np.cos(a),.055*np.sin(a),0*a],1),.007,'bronze',4,cap=False) if y>2 else [k.tube([(-.08+.05*i,-.05,0),(-.05+.05*i,.05,0)],.006,'bronze',4) for i in range(3)]); k.pop()
        k.pop()
    k.ccyl((0,0,0),.15,2.7)
def boat(k,L=4.6,W=1.45,oars=True,wreck=False):
    """clinker boat: seven strakes a side, stems like a drawn bow"""
    H=.62; n=13 if not k.lod else 7; S=6 if not k.lod else 3; zs=np.sin(np.linspace(-1,1,n)*np.pi/2)
    def sec(z,f):   # f 0 keel..1 gunwale -> x,y
        b=W/2*(1-abs(z)**2.1)**.92; r=.42*abs(z)**3.2; sh=H+.40*abs(z)**2.4; x=b*np.sin(f*np.pi/2)**.72; y=r*.55+(sh-r*.55)*(1-np.cos(f*np.pi/2))**.85; return x,y
    ZZ=lambda z,y:z*L/2+np.sign(z)*abs(z)**7*.30*y    # raked stems
    for sg in (-1,1):
        for i in range(S):
            f0,f1=i/S,(i+1)/S+.02; A=[];B=[];U=[]
            for q,z in enumerate(zs):
                x0,y0=sec(z,f0);x1,y1=sec(z,min(f1,1)); o=.016 if not k.lod else 0; A.append([(sg*(x0+o),y0-o*.2,ZZ(z,y0)),(sg*(x1),y1,ZZ(z,y1))]); U.append([(z*.02+i*.21,z*L/2/1.6),(z*.02+i*.21+.11,z*L/2/1.6)])
            if wreck and i>=S-3 and sg>0: 
                m=int(n*.35); 
                if i==S-1: continue
                A,U=A[:n-m+ (S-1-i)],U[:n-m+(S-1-i)]
            k.grid('planks',A,U,flip=sg>0,two=True,g=.35 if i<3 else .1)
            if not k.lod: 
                for a,b in zip(A[:-1],A[1:]): p0,p1=V(*a[0]),V(*b[0]); k.quad('planks',[p0,p1,p1-V(sg*.016,0,0),p0-V(sg*.016,0,0)],two=True,uv=[[0,0],[0,.1],[.01,.1],[.01,0]])
        if not wreck or sg<0: 
            g=[(sg*(sec(z,1)[0]+.01),sec(z,1)[1]+.01,ZZ(z,sec(z,1)[1])) for z in zs]; k.tube(g,.03,'timber',5,minlod=.01)
    for s in (-1,1): k.tube([(0,sec(q,0)[1]-.02,s*q*L/2) for q in (.55,.8,.93)]+[(0,y,s*(L/2+.30*y+.012)) for y in (.24,.6,1.02,1.26)]+[(0,1.40,s*(L/2+.30))],[.04,.05,.055,.055,.05,.045,.038,.022],'timber',6,minlod=.01)
    k.beam((0,.03,-L*.38),(0,.03,L*.38),.10,.12,'timber',minlod=.02)
    for z in (-.55,.05,.6): x,y=sec(z,.72); k.beam((-x,y,z*L/2),(x,y,z*L/2),.24,.035,'planks',up=(0,1,0),ch=.006,minlod=.02) if not (wreck and z>.3) else None
    if not k.lod:
        for z in np.linspace(-.78,.78,9): 
            for sg in (-1,1):
                if wreck and sg>0 and z>.3: continue
                q=[V(sg*sec(z,f)[0]*.97,sec(z,f)[1]+.015,z*L/2) for f in np.linspace(0,1,5)]; [k.beam(a,b,.045,.035,'timber',up=(0,0,1),ch=0,ends=False) for a,b in zip(q[:-1],q[1:])]
    if oars: [k.tube([(s*.3,.56,-1.3),(s*.42,.62,1.0),(s*.44,.60,1.3)],[.022,.022,.02],'timber',5) for s in (-1,1)]; [k.beam((s*.44,.60,1.3),(s*.47,.58,1.75),.12,.02,'planks',ch=0,taper=1.1) for s in (-1,1)]
    if not wreck: k.cbox((0,.4,0),(W,.9,L*.95)); k.anchor('seat',(0,.52,.2),(0,0,1)); k.anchor('mooring',(0,.95,L*.51),(0,0,1))
def sacks(k):
    k.uvbox=CANVAS
    for x,z,y,r in ((-.30,0,.2,.30),(.30,.04,.2,.31),(0,-.4,.2,.30),(.02,.02,.55,.27)): k.push((x,y,z),k.r.uniform(0,3),k.r.uniform(-.1,.1)); k.lathe([(.05,-r*.66),(r*.95,-r*.5),(r*1.03,0),(r*.72,r*.42),(r*.18,r*.62),(r*.27,r*.82),(0,r*.82)],10,'cloth',g=.3); k.pop()
    k.uvbox=None; k.cbox((0,.4,-.1),(1.2,.8,.9))
def barrels(k): barrel(k); barrel(k,.31,.88,c=(.72,0,.12)); k.push((.32,.0,-.62)); barrel(k,.33,.9); k.pop()
def cobble_apron(k):
    """8 x 8 m patch of paving with a broken edge, laid 2 cm proud"""
    n=13; X,Z=np.meshgrid(np.linspace(-1,1,n if not k.lod else 5),np.linspace(-1,1,n if not k.lod else 5)); P=np.stack([X*4,.03+0*X,Z*4],-1); e=np.maximum(abs(X),abs(Z)); q=P.reshape(-1,3); j=noise3(q,.9,1).reshape(X.shape); P[...,0]*=1-.10*(e>.95)*np.abs(j);P[...,2]*=1-.10*(e>.95)*np.abs(j); P[...,1]+=.02*noise3(q,.5,2).reshape(X.shape)*(e<.9)-.09*(e>.95); k.grid('cobble',P,np.stack([P[...,0],P[...,2]],-1)/2.2,flip=True,g=.1); 
SM=dict(warp=.02,damp=.22)
ALL=[('barrel',lambda k:barrel(k),SM),('barrel_open',slack_tub,SM),('barrels_group',barrels,SM),('crate',crate,SM),('crates_group',crates,SM),('basket',lambda k:basket(k,(0,0,0),.28,.3,handle=True),SM),('basket_full',lambda k:basket(k,(0,0,0),.30,.26,fill='bronze'),SM),('bucket',lambda k:bucket(k,.17,.3),SM),('sacks',sacks,SM),('lantern',lantern,SM),('lamp_post',lamp_post,SM),('firepit',firepit,dict(SM,moss=.4)),('brazier',brazier,SM),('torch_wall',torch,dict(SM,ground=False)),
 ('cart_sacks',lambda k:cart(k),SM),('cart_hay',lambda k:cart(k,'hay'),SM),('haystack',haystack,SM),('hay_heap',lambda k:hay(k),SM),('woodpile',woodpile,SM),('anvil',lambda k:anvil(k,(0,0,0)),SM),('workbench',lambda k:bench(k,1.9,.7,.86),SM),('bench',benchp,SM),('table_benches',table_set,SM),('fish_rack',fish_rack,SM),('net_rack',net_rack,SM),
 ('banner_bell',lambda k:banner(k,0),dict(SM,ground=False,note='origin at the bar')),('banner_shell',lambda k:banner(k,1),dict(SM,ground=False,note='origin at the bar')),('banner_pole_bell',lambda k:banner_pole(k,0),SM),('banner_pole_shell',lambda k:banner_pole(k,1),SM),('beehive',beehive,SM),('saddle_rack',saddle_rack,SM),('trough',trough,SM),('signpost',signpost,SM),('rowboat_a',lambda k:boat(k),dict(SM,ground=False,note='origin at keel; floats with waterline at y=0.22')),('rowboat_b',lambda k:boat(k,5.6,1.6,False),dict(SM,ground=False,seed=5,note='origin at keel; waterline y=0.24')),('cobble_apron',cobble_apron,dict(SM,ao=False,note='8 m paving patch'))]
ALL=[(a,b,dict(c,seed=c.get('seed',i+2))) for i,(a,b,c) in enumerate(ALL)]
if __name__=='__main__': emit('props',ALL)
