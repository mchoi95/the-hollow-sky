"""Tolven: forge, long hall, stalls, well, town wall, tower, gatehouse, shrine, casting pit and Grandmother's tower."""
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../lib'))
from out import *; from parts import *; from tolven_houses import ground,win,dormer,clad
def merlons(k,x0,x1,z,y,w=.95,gap=.7,h=.85,th=.5,mat='block'):
    n=max(1,int(round((x1-x0+gap)/(w+gap)))); st=(x1-x0+gap)/n
    for i in range(n):
        x=x0+st*i+(st-gap)/2; hh=h*(k.r.uniform(.9,1.05) if not k.lod else 1); k.block((x,y+hh/2,z),(st-gap,hh,th),mat,ch=0,g=.2,skip='bt' if not k.lod else 'b'); 
        if not k.lod: k.block((x,y+hh+.05,z),(st-gap+.12,.12,th+.14),'stone',ch=.04,g=.45)
def wall12(k):
    """12 m of town wall. Inside is -z, with a boarded wall walk at 4.2 m."""
    L,H,T=12.,5.0,1.5
    # battered outer face
    with face(k,(0,0,T/2),0): 
        k.wall((-L/2,0),(L/2,0),-.8,H,'stone',cell=1.6,bump=.05,uvo=(0,0))
    with face(k,(0,0,-T/2),np.pi): k.wall((-L/2,0),(L/2,0),-.8,H-.75,'stone',cell=2,bump=.05,uvo=(0,.3))
    n=8 if not k.lod else 2; w=L/n
    for i in range(n): k.block((-L/2+w*(i+.5),.05,T/2+.14),(w-.02,1.0,.5),'block',ch=.07,jit=.02,g=.1); 
    k.block((0,H+.02,T/2+.02),(L,.16,.62),'block',ch=.04,skip='lr'); merlons(k,-L/2+.02,L/2-.7+.70,T/2,H+.1)
    k.quad('cobble',[(-L/2,H-.75,T/2-.2),(L/2,H-.75,T/2-.2),(L/2,H-.75,-T/2),(-L/2,H-.75,-T/2)],n=(0,1,0)); k.wall((L/2,T/2-.25),(-L/2,T/2-.25),H-.75,H+.05,'stone',cell=3)
    # timber walk carried on posts
    for x in np.linspace(-L/2+.7,L/2-.7,5): k.beam((x,-.4,-T/2-1.15),(x,H-.85,-T/2-1.15),.2,.2,'timber'); k.beam((x,H-.9,-T/2-1.35),(x,H-.9,-T/2+.2),.16,.2,'timber'); k.beam((x,H-1.9,-T/2-1.12),(x,H-1.0,-T/2-.35),.13,.13,'timber'); k.beam((x,H-.75,-T/2-1.22),(x,H+.3,-T/2-1.22),.11,.11,'timber',minlod=.1)
    m=5 if not k.lod else 1
    for i in range(m): z=-T/2-1.25*(i+.5)/m; k.beam((-L/2,H-.77,z),(L/2,H-.77,z),1.25/m-.015,.055,'planks',ch=0 if i else .01,minlod=0)
    for y in (H-.22,H+.27): k.beam((-L/2,y,-T/2-1.22),(L/2,y,-T/2-1.22),.07,.10,'timber',minlod=.05)
    k.cbox((0,H/2,0),(L,H,T)); k.floor((0,H-.74,-.55),(L,2.3)); k.anchor('light',(0,H+.6,-T/2-1.1),(0,1,0))
def tower_round(k,R,H,mat='stone',seg=20,holes=(),batter=.06,base=.9,inner=None,c=(0,0,0),a0=0,a1=2*np.pi,jag=None,rows=6,g=None,cap=False):
    seg=seg if not k.lod else seg//2; ys=np.linspace(0,H,rows if not k.lod else 3); pr=[(R*(1+batter),-1.),(R*(1+batter),0)]+[(R*(1+batter*(1-y/H)),y) for y in ys[1:]]; k.lathe(pr,seg if not k.lod else seg*2,mat,c=c,a0=a0,a1=a1,jag=jag,g=g)
    if inner: k.lathe([(inner,-.1),(inner,H*.5),(inner,H)],seg if not k.lod else seg*2,mat,c=c,a0=a0,a1=a1,jag=jag,flipn=True,g=g)
def slit(k,a,R,y,h=1.3,w=.16,glow=.0):
    """arrow slit with a stone surround on a round wall; a = angle as in lathe (x=cos, z=sin)"""
    k.push((R*np.cos(a),y,R*np.sin(a)),np.pi/2-a); k.quad('burnt',[(-w,-h/2,.03),(w,-h/2,.03),(w,h/2,.03),(-w,h/2,.03)],g=0,b=glow,ao=.25)
    for sg in (-1,1): k.block((sg*(w+.13),0,.0),(.26,h+.1,.2),'block',ch=.03)
    k.block((0,h/2+.16,.0),(w*2+.62,.26,.24),'block',ch=.03); k.block((0,-h/2-.12,.02),(w*2+.62,.2,.26),'block',ch=.03,g=.4); k.pop()
def cone_roof(k,R,y,H,seg=14,mat='slate',over=.45,courses=9,c=(0,0),kick=.35):
    """conical slate roof in lapped courses with a bell-cast eave"""
    seg=seg if not k.lod else 9; courses=courses if not k.lod else 2; o=k.r.uniform(0,1); t=TILE[mat]; Rr=lambda f:(R+over)*(1-f)+kick*np.clip(.22-f,0,1)*1.2; Yy=lambda f:y-over*.75+(H+over*.75)*f; th=np.linspace(0,2*np.pi,seg+1); sl=np.hypot(R+over,H)
    for i in range(courses):
        f0,f1=i/courses,min(1,(i+1)/courses+.02); P=[];N=[];U=[];per=2*np.pi*(R+over)/t*(1-.5*i/courses)
        lift=.05 if not k.lod else 0
        for f,l in ((f0,lift),(f1,0)):
            for q,a in enumerate(th): r=max(.02,Rr(f)+l*.8); P.append([c[0]+r*np.cos(a),Yy(f)+l*.6+(k.r.uniform(-.02,.02) if (l and 0<q<seg) else 0),c[1]+r*np.sin(a)]); n=nz(V(H*np.cos(a),(R+over),H*np.sin(a))); N.append(n); U.append([per*q/seg+o,-f*sl/t])
        w=seg+1;F=[]
        for q in range(seg): F+=[[q,q+1,w+q+1],[q,w+q+1,w+q]]
        F=np.array(F);P=np.array(P);k.fixwind(P,N,F);G=np.clip(.12+noise3(P,.4,2)*.3,0,1);k.add(mat,P,N,U,F,G,aoff=.4)
        if not k.lod and i:
            Q=P[:w].copy();Q2=Q.copy();Q2[:,1]-=.07;Q2[:,0]=c[0]+(Q[:,0]-c[0])*.985;Q2[:,2]=c[1]+(Q[:,2]-c[1])*.985; PP=np.concatenate([Q2,Q]);NN=np.array([[np.cos(a),-.3,np.sin(a)] for a in th]*2);F2=F.copy();k.fixwind(PP,NN,F2);k.add(mat,PP,NN,np.concatenate([np.array(U[:w])+[0,.02],U[:w]]),F2,.3)
    q=np.array([[c[0]+Rr(0)*.98*np.cos(a),Yy(0)-.03,c[1]+Rr(0)*.98*np.sin(a)] for a in th[:-1]]+[[c[0],Yy(0)+.35,c[1]]]); k.add('planks',q,np.tile([0,-1.,0],(seg+1,1)),q[:,[0,2]]/1.6,[[i,(i+1)%seg,seg] for i in range(seg)],0)
    k.lathe([(.12,Yy(1)-.25),(.14,Yy(1)),(.05,Yy(1)+.12),(.09,Yy(1)+.26),(.02,Yy(1)+.55),(.012,Yy(1)+1.3)],6,'iron',c=(c[0],0,c[1]))
def wall_tower(k):
    R,H=3.1,8.4; tower_round(k,R,H,seg=18,rows=7); 
    k.lathe([(R*1.075,-.5),(R*1.09,.5),(R*1.055,.68)],18,'block',g=.3); k.lathe([(R*1.0,H-.75),(R*1.10,H-.45),(R*1.10,H-.2)],18,'block')
    n=12 if not k.lod else 0
    for i in range(n): a=i*2*np.pi/n; k.push((R*1.06*np.cos(a),H-.55,R*1.06*np.sin(a)),np.pi/2-a); k.block((0,0,.06),(.3,.5,.42),'block',ch=.03); k.pop()
    # boarded fighting gallery under a cone
    Rg=R+.55; m=10; yb,yt=H-.2,H+1.95
    k.lathe([(R*.2,yb),(Rg,yb)],m*2,'planks',flipn=False,smooth=False); k.lathe([(Rg,yb-.02),(Rg,yb+.95)],m,'planks',smooth=False,uvw=12)
    k.lathe([(Rg-.12,yb+.95),(Rg-.12,yb+.02)],m,'planks',smooth=False,uvw=12)
    for i in range(m): 
        a=i*2*np.pi/m; q=V(np.cos(a),0,np.sin(a)); k.beam(q*Rg+V(0,yb-.1,0),q*Rg+V(0,yt+.1,0),.17,.17,'timber',up=q,minlod=.1); b=(i+1)*2*np.pi/m; q2=V(np.cos(b),0,np.sin(b)); k.beam(q*(Rg+.02)+V(0,yb+.98,0),q2*(Rg+.02)+V(0,yb+.98,0),.17,.12,'timber',minlod=.1); k.beam(q*Rg+V(0,yt,0),q2*Rg+V(0,yt,0),.17,.2,'timber'); k.beam(q*Rg+V(0,yb-.02,0),q2*Rg+V(0,yb-.02,0),.17,.22,'timber')
        if i%2==0: s_=(q+q2)/2; t_=nz(q2-q); k.push(tuple(s_*Rg+V(0,yb+1.32,0)),np.arctan2(s_[0],s_[2])); k.beam((-.55,.0,0),(.55,.0,0),.06,.62,'planks',ch=.01) if i%4==0 else None; k.pop()
    cone_roof(k,Rg,yt+.12,4.3,14,courses=9)
    for a,y in ((np.pi/2,2.9),(np.pi/2-.9,5.4),(np.pi/2+1.0,4.6),(np.pi/2+.1,6.2)): slit(k,a,R*(1+.06*(1-y/H)),y,1.15,.09,glow=1. if y>5 else .0)
    k.push((0,0,-R*1.045),np.pi); k.arch((0,0,0),1.1,2.1,.5,n=7,vs=.3,proj=.16); k.door((0,0,.02),1.1,2.05,frame=False); k.pop()
    k.ccyl((0,-.5,0),R*1.05,H+.5); k.ccyl((0,yb,0),Rg,2.2); k.anchor('light',(0,yt-.3,0),(0,1,0)); k.anchor('flag',(0,yt+5.4,0),(0,1,0))
def vault(k,w,h,z0,z1,mat='stone',seg=9,pointed=.12):
    """barrel passage lining, walls and vault, facing inwards"""
    R=w/2; sp=h-R*(1+pointed); A=np.linspace(0,np.pi,(seg if not k.lod else 4)+1); pts=[(-R,-.2)]+[(-np.cos(a)*R,sp+np.sin(a)*R*(1+pointed)) for a in A]+[(R,-.2)]; pts=np.array(pts); L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))])/TILE[mat]; zs=np.linspace(z0,z1,4 if not k.lod else 2)
    G=np.array([[[x,y,z] for x,y in pts] for z in zs]); UV=np.array([[[-z/TILE[mat],-l] for l in L] for z in zs]); N=np.array([[x/R*-1 if y<=sp+.01 else -x/R,0 if y<=sp+.01 else -(y-sp)/R,0] for x,y in pts]); N=np.tile(nz(N),(len(zs),1)); F=[];m=len(pts)
    for i in range(len(zs)-1):
        for j in range(m-1): a=i*m+j;F+=[[a,a+1,a+m+1],[a,a+m+1,a+m]]
    F=np.array(F);P=G.reshape(-1,3);k.fixwind(P,N,F);k.add(mat,P,N,UV.reshape(-1,2),F,.15)
def arch_wall(k,W,H,w,h,z,mat='stone',yaw=0,th=.0,pointed=.12,y0=-.4,seg=9,g=None,top=False):
    """flat wall W x H at depth z facing +z with an arched opening w x h in the middle"""
    k.push((0,0,0),yaw); R=w/2; sp=h-R*(1+pointed); A=np.linspace(0,np.pi,(seg if not k.lod else 4)+1); t=TILE[mat]; o=k.r.uniform(0,1,2); n=(0,0,1)
    uv=lambda p:np.array([[q[0]/t+o[0],-q[1]/t+o[1]] for q in p]); q=lambda p:k.quad(mat,p,uv=uv(p),n=n,g=g,aoff=.25)
    m=2 if not k.lod else 1; ys=np.linspace(y0,sp,m+1)
    for a,b in zip(ys[:-1],ys[1:]):
        for sg in (-1,1): p=[(sg*W/2,a,z),(sg*R,a,z),(sg*R,b,z),(sg*W/2,b,z)]; q(p if sg<0 else [p[1],p[0],p[3],p[2]])
    arc=[(-np.cos(a)*R,sp+np.sin(a)*R*(1+pointed)) for a in A]
    for (x0,ya),(x1,yb) in zip(arc[:-1],arc[1:]):   # fan up to the top edge
        X=lambda x:x/R*W/2; q([(x0,ya,z),(x1,yb,z),(X(x1),H,z),(X(x0),H,z)])
    q2=[(-W/2,sp,z),(-R,sp,z),(-W/2,H,z)]; 
    k.add(mat,q2,np.tile(n,(3,1)).astype(float),uv(q2),[[0,1,2]],g,aoff=.25); q3=[(R,sp,z),(W/2,sp,z),(W/2,H,z)]; k.add(mat,q3,np.tile(n,(3,1)).astype(float),uv(q3),[[0,1,2]],g,aoff=.25)
    k.pop()
def gatehouse(k):
    """town gate: two square towers, arched passage 4 m wide, leaves folded open, room with windows above"""
    PW,PH,D,H=4.0,4.7,6.4,8.2; TW=3.6; X=PW/2+TW/2
    for sg in (-1,1):
        k.push((sg*X,0,0)); ground(k,TW,D+1.2,H,front=[(-.09,3.2,.09,4.5)],mat='stone',q=False,bump=.06); [quoins(k,sx*TW/2,z,.5,H,sx,np.sign(z),h=.62,w=.7,d=.42) for sx in (-1,1) for z in (D/2+.6,-D/2-.6) if not (sx*sg<0 and False)]
        with face(k,(0,0,D/2+.6),0): k.quad('burnt',[(-.3,3.1,-.3),(.3,3.1,-.3),(.3,4.6,-.3),(-.3,4.6,-.3)],ao=.2)
        k.block((0,.1,0),(TW+.4,.9,D+1.6),'block',ch=.10,g=.12); k.block((0,H+.05,0),(TW+.35,.25,D+1.5),'block',ch=.06)
        for z in (D/2+.62,-D/2-.62): merlons(k,-TW/2-.1,TW/2+.1,z,H+.16,w=.85,gap=.62,h=.8)
        k.push((0,0,0),np.pi/2)
        for z in (TW/2+.02,-TW/2-.02): merlons(k,-D/2+.1,D/2-.1,z,H+.16,w=.9,gap=.62,h=.8)
        k.pop(); k.quad('cobble',[(-TW/2,H+.16,D/2+.6),(TW/2,H+.16,D/2+.6),(TW/2,H+.16,-D/2-.6),(-TW/2,H+.16,-D/2-.6)],n=(0,1,0)); k.pop(); k.cbox((sg*X,H/2,0),(TW,H,D+1.2)); k.floor((sg*X,H+.17,0),(TW,D+1.2))
    arch_wall(k,PW+.1,H-1.4,PW-.5,PH,D/2); arch_wall(k,PW+.1,H-1.4,PW-.5,PH,D/2,yaw=np.pi); vault(k,PW-.5,PH,-D/2,D/2)
    for yaw in (0,np.pi): k.arch((0,0,D/2) if yaw==0 else (0,0,-D/2),PW-.5,PH,.5,n=13,vs=.46,yaw=yaw,pointed=.12,proj=.12)
    # carved band over the gate: the seven rings
    k.quad('carving',[(-1.0,PH+.35,D/2+.10),(1.0,PH+.35,D/2+.10),(1.0,PH+1.2,D/2+.10),(-1.0,PH+1.2,D/2+.10)],uv=[[.52,.46],[.735,.46],[.735,.34],[.52,.34]],n=(0,0,1),ao=.8); k.beam((-1.1,PH+.28,D/2+.1),(1.1,PH+.28,D/2+.1),.2,.14,'block'); k.beam((-1.1,PH+1.27,D/2+.1),(1.1,PH+1.27,D/2+.1),.24,.14,'block')
    for sg in (-1,1): k.beam((sg*1.07,PH+.3,D/2+.1),(sg*1.07,PH+1.25,D/2+.1),.14,.18,'block',up=(0,0,1))
    # timbered room across the gate
    y=H-1.4; 
    with face(k,(0,0,D/2),0): jetty(k,PW,.5,y+.02,corb=False)
    with face(k,(0,y,D/2+.5),0): framed(k,PW,2.3,[(-1.1,.85,1.1,1.85)],braces='ends'); win(k,0,1.35,2.2,1.0,z=.03,mull=(3,0),shutters=False)
    with face(k,(0,y,-D/2-.1),np.pi): framed(k,PW,2.3,[(-.7,.85,.7,1.85)]); win(k,0,1.35,1.4,1.0,z=.03)
    p=np.radians(50); k.push((0,0,.2),np.pi/2); roof(k,D+.6,PW,y+2.3,p,oe=.12,og=.45,sag=.12); k.pop(); hh=PW/2*np.tan(p)
    with face(k,(0,y+2.3,D/2+.5),0): gable_frame(k,PW,hh)
    with face(k,(0,y+2.3,-D/2-.1),np.pi): gable_frame(k,PW,hh)
    k.bell((0,y+2.3+.55,D/2+.86),.62,seg=14); k.beam((0,y+2.3+1.35,D/2+.2),(0,y+2.3+1.35,D/2+1.15),.15,.17,'timber')
    # open leaves
    for sg in (-1,1): k.push((sg*(PW/2-.36),0,D/2-.7),-sg*np.pi/2); k.push((0,0,0)); k.door((-sg*.85 if False else (.9 if sg<0 else -.9)*1.0,.05,0),1.72,3.5,frame=False,anchor=None,th=.14); k.pop(); k.pop()
    # raised portcullis teeth
    for i in range(7): x=-1.5+i*.5; k.beam((x,PH-.62,D/2-.4),(x,PH+.2,D/2-.4),.08,.08,'iron',minlod=.05,taper=1.) 
    k.beam((-1.7,PH-.35,D/2-.4),(1.7,PH-.35,D/2-.4),.08,.10,'iron',minlod=.05)
    for sg in (-1,1): k.anchor('light',(sg*2.6,2.8,D/2+1.2),(0,0,1)); k.push((sg*2.6,2.55,D/2+.6)); k.tube([(0,0,0),(0,.05,.3),(0,.2,.5)],.03,'iron',5); k.lathe([(.05,.18),(.13,.35),(.15,.42)],7,'iron',c=(0,0,.5)); k.pop(); k.anchor('banner',(sg*3.8,6.6,D/2+.68),(0,0,1))
    k.cbox((0,(PH+H)/2+.6,0),(PW,H-PH+1.6,D)); k.anchor('gate',(0,0,D/2),(0,0,1),width=PW-.5,height=PH)
def forge(k):
    """open-fronted smithy: hearth, hood and big chimney at the back, lean-to for coal"""
    W,D,h=8.2,6.0,2.9; F=D/2
    with face(k,(0,0,-F),np.pi): k.wall((-W/2,0),(W/2,0),-.4,h,'stone',cell=1.3,back=True,th=.45)
    with face(k,(-W/2,0,0),-np.pi/2): k.wall((-F,0),(F,0),-.4,h,'stone',cell=1.3,back=True,th=.45,holes=[(3.6,1.4,4.7,2.35)],ends=True)
    with face(k,(-W/2,0,0),-np.pi/2): win(k,1.15,1.875-.4,1.1,.95); k.glass([(1.7,1.0,-.2),(.6,1.0,-.2),(.6,1.95,-.2),(1.7,1.95,-.2)],1.1,.95,.1)
    with face(k,(W/2,0,0),np.pi/2): k.wall((0,0),(F,0),-.4,h,'stone',cell=1.3,back=True,th=.45,ends=True)
    for sx in (-1,1): quoins(k,sx*W/2,-F,-.1,h,sx,-1)
    quoins(k,-W/2,F,-.1,h,-1,1)
    for x in (-1.3,1.5,W/2-.15): k.block((x,.15,F-.15),(.5,.5,.5),'block',ch=.05); k.beam((x,.38,F-.15),(x,h-.1,F-.15),.26,.26,'timber'); [k.beam((x,h-.95,F-.15),(x+s*.8,h-.12,F-.15),.15,.15,'timber') for s in (-1,1) if abs(x+s*.8)<W/2]
    k.beam((W/2-.15,.38,.1),(W/2-.15,h-.1,.1),.24,.24,'timber')
    k.beam((-W/2,h,F-.15),(W/2+.1,h,F-.15),.28,.32,'timber'); k.beam((W/2-.15,h,-F),(W/2-.15,h,F),.26,.3,'timber'); k.beam((-W/2+.1,h,-F),(-W/2+.1,h,F),.26,.28,'timber'); k.beam((0,h-.02,-F),(0,h-.02,F),.24,.28,'timber'); k.beam((-W/2,h,-F+.15),(W/2,h,-F+.15),.26,.28,'timber')
    p=np.radians(46); H=D/2*np.tan(p)
    for sg in (1,-1):
        with face(k,(sg*W/2,h+.1,0),sg*np.pi/2): gable_frame(k,D,H-.1,infill='planks'); k.tri('planks',[(D/2,0,-.12),(-D/2,0,-.12),(0,H-.1,-.12)])
    roof(k,W,D,h+.1,p,oe=.6,og=.45,sag=.16)
    # hearth
    hx=-1.7; hz=-F+.45; k.block((hx,.42,hz+.75),(2.4,.86,1.5),'stone',ch=.05); [k.block((hx+a,.93,hz+.75+b),(c,.2,d),'block',ch=.03) for a,b,c,d in ((0,.64,2.5,.24),(-1.12,0,.24,1.1),(1.12,0,.24,1.1))]
    k.grid('burnt',[[(hx-1.+i*.5,.88+.12*np.exp(-((i-2)**2+(j-1)**2)/2),hz+.1+j*.5) for i in range(5)] for j in range(3)],[[(i*.5,j*.5) for i in range(5)] for j in range(3)],flip=True,b=[[.1,.6,1,.6,.1],[.2,.9,1,.9,.2],[.1,.3,.6,.3,.1]])
    k.push((hx,2.0,hz+.75)); q0=[(-1.25,0,.72),(1.25,0,.72),(1.25,0,-.72),(-1.25,0,-.72)]; q1=[(-.55,1.25,-.02),(.55,1.25,-.02),(.55,1.25,-.72),(-.55,1.25,-.72)]
    for i in (0,1,3): j=(i+1)%4; k.quad('stone',[q0[i],q0[j],q1[j],q1[i]],two=True,g=.1,aoff=.25)
    k.beam((-1.32,0,.74),(1.32,0,.74),.17,.2,'timber'); [k.beam((s*1.27,0,.74),(s*1.27,0,-.7),.15,.18,'timber') for s in (-1,1)]; k.pop(); chimney(k,(hx,hz+.38),1.15,.95,3.2,h+H+1.3,lean=.04)
    # bellows
    k.push((hx+1.75,.95,hz+.75),0,0,.12); [k.beam((-.35,s*.16,0),(.95,s*.02+(.0),0),.62,.05,'planks',ch=.01) for s in (-1,1)]; setattr(k,'uvbox',FELT); k.beam((-.3,0,0),(.8,0,0),.54,.24,'cloth',taper=.4,ch=.05); setattr(k,'uvbox',None); k.tube([(-.35,0,0),(-.75,-.02,0)],[.05,.03],'iron',6); k.pop(); [k.beam((hx+1.75+s,0,hz+.5),(hx+1.75+s,1.0,hz+.5),.1,.1,'timber') for s in (-.1,.7)]
    anvil(k,(.9,0,.6),.4)
    k.push((2.7,0,-1.6)); bench(k,1.9,.7,.86); k.pop(); k.push((3.2,0,.9)); slack_tub(k); k.pop()
    if not k.lod:
        k.beam((.2,2.1,-F+.5),(3.4,2.1,-F+.5),.07,.10,'timber')
        for i in range(8): x=.45+i*.38; l=k.r.uniform(.5,.85); k.tube([(x,2.05,-F+.56),(x+.01,2.05-l*.7,-F+.57)],.014,'iron',4); k.block((x,2.05-l*.8,-F+.57),(.05+.1*(i%3),.10,.05),'iron',ch=.01)
        for i in range(7): x=2.4+k.r.uniform(0,1.4); k.beam((x,0,-F+.62),(x+k.r.uniform(-.1,.1),k.r.uniform(1.,1.7),-F+.48),.03,.03,'iron',ch=0)
    k.quad('cobble',[(-W/2+.4,.03,F+.3),(W/2+.2,.03,F+.3),(W/2+.2,.03,-F+.4),(-W/2+.4,.03,-F+.4)],n=(0,1,0))
    k.cbox((0,h/2,-F+.22),(W,h,.45)); k.cbox((-W/2+.22,h/2,0),(.45,h,D)); k.cbox((W/2-.22,h/2,-F/2),(.45,h,F)); [k.cbox((x,h/2,F-.15),(.4,h,.4)) for x in (-1.3,1.5,W/2-.15)]; k.cbox((hx,.5,hz+.75),(2.5,1.0,1.5)); k.anchor('forge_fire',(hx,1.1,hz+.75),(0,1,0)); k.anchor('light',(hx,1.5,hz+1.2),(0,0,1)); k.anchor('anvil',(.9,.95,.6),(0,1,0)); k.floor((0,.03,0),(W,D)); k.anchor('spark',(hx,1.0,hz+.75),(0,1,0))
def anvil(k,c,yaw=0):
    k.push(c,yaw); k.lathe([(.30,0),(.29,.1),(.27,.5)],9,'timber',cap=True); k.push((0,.5,0)); k.block((0,.05,0),(.36,.10,.24),'iron',ch=.02); k.block((0,.15,0),(.20,.14,.15),'iron',ch=.02); k.beam((-.24,.27,0),(.22,.27,0),.16,.13,'iron',ch=.012); 
    a=np.linspace(0,1,5); k.tube([(.20+.32*q,.275+.03*q**2,0) for q in a],[.062,.058,.046,.03,.008],'iron',8); k.pop(); k.ccyl((0,0,0),.33,.85); k.pop()
def bench(k,w,d,h,mat='planks'):
    for i in range(3): z=-d/2+d*(i+.5)/3; k.beam((-w/2,h-.04,z),(w/2,h-.04,z),d/3-.012,.08,mat,ch=.012,minlod=0)
    for sx in (-1,1):
        for sz in (-1,1): k.beam((sx*(w/2-.12),0,sz*(d/2-.08)),(sx*(w/2-.16),h-.08,sz*(d/2-.10)),.10,.10,'timber',minlod=.05)
        k.beam((sx*(w/2-.13),.2,-d/2+.08),(sx*(w/2-.13),.2,d/2-.08),.07,.09,'timber')
    k.beam((-w/2+.1,.2,0),(w/2-.1,.2,0),.07,.09,'timber'); k.cbox((0,h/2,0),(w,h,d))
def slack_tub(k,r=.36,h=.72): 
    barrel(k,r,h,open_=True)
def barrel(k,r=.33,h=.92,open_=False,mat='planks',c=(0,0,0)):
    pr=[(r*.86,0),(r*.96,h*.22),(r*1.0,h*.5),(r*.96,h*.78),(r*.86,h)]; k.lathe(pr,12 if not k.lod else 14,mat,c=c,uvw=2)
    for y in (.08,.30,.70,.92): R=np.interp(y,[0,.22,.5,.78,1],[.86,.96,1,.96,.86])*r+.006; k.lathe([(R-.003,h*y-.028),(R+.006,h*y-.02),(R+.006,h*y+.02),(R-.003,h*y+.028)],12,'iron',c=c) if not k.lod else None
    if open_: k.lathe([(r*.80,h),(r*.80,h*.8),(0,h*.8)],12,mat,c=c,flipn=False,smooth=False); k.lathe([(r*.86,h),(r*.79,h)],12,mat,c=c,smooth=False); q=c
    else: k.lathe([(r*.84,h-.03),(0,h-.03)],12,mat,c=c,smooth=False,uvw=1); k.lathe([(r*.86,h),(r*.80,h),(r*.80,h-.03)],12,mat,c=c,smooth=False) if not k.lod else None
    k.ccyl(c,r,h)
def inn(k):
    """the long hall: stone ground floor, framed upper floor, three gables, porch, big sign of a ringing bell"""
    W,D,h1,h2=16.0,8.4,3.0,2.5; F=D/2; p=np.radians(50); y2=h1+.16; dx=0.
    ground(k,W,D,h1+.2,front=[(-.95,0,.95,2.5),(-6.6,1.0,-4.6,2.15),(-3.9,1.0,-2.1,2.15),(2.1,1.0,3.9,2.15),(4.6,1.0,6.6,2.15)],back=[(-5,1.1,-3.8,2.05),(2.0,1.1,3.2,2.05)],left=[(-1.6,1.1,.0,2.1)],right=[(.0,1.1,1.6,2.1)])
    for x,w in ((-5.6,2.0),(-3.0,1.8),(3.0,1.8),(5.6,2.0)): win(k,x,1.575,w,1.15,z=F,mull=(2,0),frame=.12)
    with face(k,(0,0,-F),np.pi): [win(k,x,1.575,1.2,.95) for x in (-4.4,2.6)]
    for sg in (1,-1):
        with face(k,(sg*W/2,0,0),sg*np.pi/2): win(k,.8*sg,1.6,1.6,1.0,mull=(2,0))
    k.arch((0,0,F),1.9,2.55,.4,n=9,vs=.34,pointed=.05,proj=.08); 
    for sg in (-1,1): k.push((sg*.475,0,F-.22)); k.door((0,.02,0),.95,2.45,frame=False,anchor='door' if sg>0 else None); k.pop()
    W2,D2=W+.3,D+.6; zc=.15; F2=zc+D2/2
    with face(k,(0,0,F),0): jetty(k,W,.45,y2)
    fr=[(x-.8,.9,x+.8,1.95) for x in (-6.1,-2.05,2.05,6.1)]
    with face(k,(0,y2,F2),0): framed(k,W2,h2,fr,gap=1.15,braces='ends'); [win(k,x,1.425,1.6,1.05,z=.03,mull=(2,0)) for x in (-6.1,-2.05,2.05,6.1)]
    with face(k,(0,y2,zc-D2/2),np.pi): framed(k,W2,h2,[(-4,.9,-2.6,1.9),(3,.9,4.4,1.9)],gap=1.5); [win(k,x,1.4,1.4,1.0,z=.03) for x in (-3.3,3.7)]
    for sg in (1,-1):
        with face(k,(sg*W2/2,y2,zc),sg*np.pi/2): framed(k,D2,h2,[(-.8,.9,.8,1.95)],gap=1.3); win(k,0,1.425,1.6,1.05,z=.03)
    corner_posts(k,W2,D2,y2,y2+h2,zc,w=.28); y3=y2+h2; H=D2/2*np.tan(p)
    for sg in (1,-1):
        with face(k,(sg*W2/2,y3,zc),sg*np.pi/2): gable_frame(k,D2,H,(0,1.6,1.1,1.2)); win(k,0,1.6,1.1,1.2,z=.03)
    k.push((0,0,zc)); roof(k,W2,D2,y3,p,oe=.5,og=.55,sag=.28,cell=1.15)
    t=np.tan(p)
    for x in (-5.0,0,5.0):   # cross gables towards the street
        gw=3.0; hw=1.15; y=y3+.15; z=D2/2-.05; k.push((x,y,z)); gh=gw/2*np.tan(np.radians(54))
        with face(k,(0,-.25,.10),0): framed(k,gw,hw+.25,[(-.6,.45,.6,hw+.03)],gap=2,braces='none',rail=False,tw=.15); win(k,0,.74,1.2,.6,z=.03,shutters=False,frame=.08)
        for s in (-1,1): k.quad('planks',[(s*gw/2,-.2,.1),(s*gw/2,-.2,-2),(s*gw/2,hw,-2),(s*gw/2,hw,.1)][::s],n=(s,0,0),rotuv=True)
        with face(k,(0,hw,.10),0): gable_frame(k,gw,gh,tw=.15)
        k.push((0,0,-1.75),np.pi/2); roof(k,3.7,gw,hw,np.radians(54),oe=.3,og=.32,sag=.05,ends=(0,1),tails=False,purl=False,cell=.95); k.pop(); k.pop()
    k.pop()
    chimney(k,(-6.4,-1.6),1.2,1.0,y3+.5,y3+H+1.1,lean=.05); chimney(k,(3.4,-1.4),1.1,.95,y3+.8,y3+H+1.0,lean=-.04)
    # porch
    for sg in (-1,1): k.block((sg*1.75,.2,F+1.9),(.5,.6,.5),'block',ch=.05); k.beam((sg*1.75,.45,F+1.9),(sg*1.75,2.5,F+1.9),.24,.24,'timber'); k.beam((sg*1.75,1.75,F+1.9),(sg*1.0,2.5,F+1.9),.14,.14,'timber'); k.beam((sg*1.75,2.55,F-.1),(sg*1.75,2.55,F+2.05),.2,.22,'timber')
    k.beam((-1.95,2.6,F+1.9),(1.95,2.6,F+1.9),.22,.26,'timber')
    k.quad('carving',[(-1.55,2.49,F+2.022),(1.55,2.49,F+2.022),(1.55,2.71,F+2.022),(-1.55,2.71,F+2.022)],uv=[[0,.872],[1,.872],[1,.752],[0,.752]],n=(0,0,1))
    k.push((0,0,F+1.0),np.pi/2); roof(k,2.2,3.7,2.62,np.radians(42),oe=.3,og=.3,sag=.05,ends=(0,1),tails=False,purl=False,cell=.9,roofup=.02); k.pop()
    with face(k,(0,2.7,F+1.95),0): gable_frame(k,3.7,1.55,tw=.15,infill='planks')
    k.stairs((0,-.02,F+.95),2.6,.09,.42,2,mat='block',floor=False); k.floor((0,.17,F+.3),(2.6,.6))
    # sign: ringing bell on an iron scroll
    k.push((-3.95,3.05,F+.45)); k.beam((0,.9,0),(0,.95,1.5),.12,.14,'timber'); k.tube([(0,.1,.05),(0,.35,.75),(0,.88,1.2)],.025,'iron',5); [k.tube([(x,.88,.95),(x,.58,.95)],.012,'iron',4) for x in (-.25,.25)]
    k.quad('cloth',[(-.42,-.36,.955),(.42,-.36,.955),(.42,.58,.955),(-.42,.58,.955)],uv=[[.045,.485],[.455,.485],[.455,.02],[.045,.02]],n=(0,0,1)); k.quad('cloth',[(.42,-.36,.945),(-.42,-.36,.945),(-.42,.58,.945),(.42,.58,.945)],uv=[[.045,.485],[.455,.485],[.455,.02],[.045,.02]],n=(0,0,-1)); [k.beam((-.46,y,.95),(.46,y,.95),.05,.06,'timber') for y in (-.38,.6)]; k.pop()
    house_bell(k,(1.4,2.35,F+.05),size=.3,out=.5); [k.anchor('light',(x,2.1,F+1.9),(0,0,1)) for x in (-1.75,1.75)]
    k.push((-5.4,0,F+.75)); k.beam((-1.2,.46,0),(1.2,.46,0),.38,.08,'planks'); [k.block((x,.21,0),(.12,.42,.32),'timber',ch=.01) for x in (-.9,.9)]; k.pop(); [barrel(k,.36,.98,c=(4.4+i*.82,0,F+.5+.1*(i%2))) for i in range(2)]
    k.cbox((0,y3/2,zc),(W2,y3,D2)); [k.ccyl((s*1.75,0,F+1.9),.25,2.6) for s in (-1,1)]
def stall(k,v=0):
    W,D=3.0,1.9; hf,hb=2.35,2.0
    for sx in (-1,1): k.beam((sx*W/2,0,D/2),(sx*(W/2-.03),hf,D/2),.11,.11,'timber',minlod=.05); k.beam((sx*W/2,0,-D/2),(sx*(W/2-.03),hb,-D/2),.11,.11,'timber',minlod=.05); k.beam((sx*W/2,hf,D/2+.3),(sx*W/2,hb-.05,-D/2-.1),.08,.10,'timber',minlod=.05)
    k.beam((-W/2-.1,hf,D/2),(W/2+.1,hf,D/2),.09,.11,'timber',minlod=.05); k.beam((-W/2-.1,hb,-D/2),(W/2+.1,hb,-D/2),.09,.11,'timber',minlod=.05)
    for i in range(4): z=D/2-.62+i*.2; k.beam((-W/2-.05,.86-.02*i*0,z),(W/2+.05,.86,z),.19,.045,'planks',ch=0,minlod=0)
    k.beam((-W/2,.80,D/2-.05),(W/2,.80,D/2-.05),.07,.12,'timber'); k.quad('planks',[(-W/2+.03,.05,D/2-.02),(W/2-.03,.05,D/2-.02),(W/2-.03,.8,D/2-.02),(-W/2+.03,.8,D/2-.02)],n=(0,0,1),rotuv=True,two=True,ao=.7)
    # sagging awning, patched
    nu=9 if not k.lod else 4; us=np.linspace(-W/2-.2,W/2+.2,nu); A=[];U=[]; cell=(.02,.02) if v==0 else (.52,.02)
    for j,f in enumerate(np.linspace(0,1,5 if not k.lod else 2)): A.append([(x,hf+.07+(hb-hf)*f-.13*np.sin(np.pi*f)*(.6+.4*np.cos((x)*2*np.pi/W*2)),D/2+.42-(D+.62)*f) for x in us]); U.append([(.515+.23*(i/(nu-1)),.52+.46*f) for i in range(nu)])
    k.grid('cloth',A,U,flip=False,two=True,g=.2); sc=(D/2+.42)
    if not k.lod:
        for i in range(8):   # scalloped hem, alternating dyed cloth
            x0,x1=np.interp([i,i+1],[0,8],[-W/2-.2,W/2+.2]); yh=hf+.07; uvb=(.02+.02*(i%2),.03) if v==0 else (.54,.03); col='cloth'; u0=(.06 if (i%2==0) else .56) if v==0 else (.56 if i%2==0 else .60); vv=.90 if (v==0 or i%2==0) else .55; vv=.44 if u0<.5 else (.45 if i%2==0 else .60); uu=u0
            for s in (1,-1): p=[(x0,yh-.18,sc+.01),((x0+x1)/2,yh-.28,sc+.02),(x1,yh-.18,sc+.01),(x1,yh,sc),(x0,yh,sc)]; k.add('cloth',p,np.tile([0,0,float(s)],(5,1)),[[uu,vv+.03],[uu+.03,vv+.045],[uu+.06,vv+.03],[uu+.06,vv],[uu,vv]],[[0,1,2],[0,2,3],[0,3,4]] if s>0 else [[0,2,1],[0,3,2],[0,4,3]],.1)
    if v==0:   # bread and turnips in baskets, a hanging row of small bells
        for i in range(4): basket(k,(-1.1+i*.72,.885,.45),.24,.16,fill=('thatch','bronze','turf','plaster')[i])
        for i in range(5): k.bell((-1.0+i*.5,hf-.42-.05*(i%2),D/2),.15+.02*(i%3),seg=8,band=False,clapper=False,crown=False) if not k.lod else None; k.rope([(-1.0+i*.5,hf-.05,D/2),(-1.0+i*.5,hf-.28,D/2)],.006)
    else:      # cloth bolts, pots, hanging pelts
        for i in range(5): k.push((-1.0+i*.42,.96,.42),k.r.uniform(-.1,.1)); k.uvbox=(TEAL,RED,FELT,CANVAS,RED)[i]; k.tube([(0,.0,-.32),(0,.0,.32)],.09,'cloth',8,minlod=.05); k.uvbox=None; k.pop()
        for i in range(3): k.lathe([(.07,0),(.13,.08),(.12,.18),(.06,.24),(.08,.27)],9,'plaster',c=(1.0+.0*i,.885,.65-.27*i),g=.5)
        for i in range(3): x=-1.0+i*.95; k.quad('cloth',[(x-.24,hf-1.0,D/2-.02),(x+.24,hf-1.0,D/2),(x+.27,hf-.07,D/2),(x-.27,hf-.07,D/2)],uv=[[.05,.95],[.22,.95],[.22,.6],[.05,.6]],two=True)
    k.cbox((0,.45,.4),(W,.9,.95)); k.anchor('light',(0,hf-.3,.2),(0,1,0)); k.anchor('stand',(0,0,-.6),(0,0,1))
def basket(k,c,r=.28,h=.3,fill=None,handle=False):
    k.push(c); seg=10; U=lambda n:[(0.752,.748-.24*i/(n-1)) for i in range(n)]; vv=[.745,.62,.505]; 
    pr=[(r*.78,0),(r*.95,h*.5),(r,h)]; th=np.linspace(0,2*np.pi,(seg if not k.lod else 6)+1); P=[];N=[];UV=[];F=[];w=len(th)
    for (rr,y),v in zip(pr,vv):
        for q,a in enumerate(th): P.append([rr*np.cos(a),y,rr*np.sin(a)]);N.append([np.cos(a),.1,np.sin(a)]);UV.append([.755+.24*abs(((q/(w-1))*4)%2-1),.51+(v-.505)*min(1,h/.5)])
    for i in range(2):
        for q in range(w-1): a=i*w+q;F+=[[a,a+1,a+w+1],[a,a+w+1,a+w]]
    F=np.array(F);k.fixwind(np.array(P),N,F);k.add('cloth',P,N,UV,F); k.add('cloth',np.array(P)*[.94,1,.94],-np.array(N),UV,F[:,::-1])
    a=np.linspace(0,2*np.pi,11); k.tube(np.stack([r*np.cos(a),np.full(11,h),r*np.sin(a)],1),.022,'thatch',5,cap=False,minlod=.01)
    if handle: a=np.linspace(0,np.pi,7); k.tube(np.stack([r*np.cos(a),h+np.sin(a)*h*1.0,0*a],1),.016,'thatch',5)
    if fill and not k.lod:
        for i in range(9): q=k.r.uniform(0,6.3);d=r*.62*np.sqrt(i/9); s=r*k.r.uniform(.22,.34); k.lathe([(0,-s),(s*.8,-s*.4),(s,0),(s*.75,s*.5),(0,s*.8)],6,fill,c=(d*np.cos(q),h*.82+s*.3,d*np.sin(q)))
    elif fill: k.lathe([(r*.95,h*.85),(0,h*1.05)],6,fill)
    k.pop()
def well(k):
    n=9
    for row in range(3):
        for i in range(n if not k.lod else 0): a=(i+.5*(row%2))*2*np.pi/n; k.push((.98*np.cos(a),.14+row*.29,.98*np.sin(a)),np.pi/2-a); k.block((0,0,-.0),(.68,.27,.36),'block',ch=.04,jit=.02,g=.25 if row else .55); k.pop()
    if k.lod: k.lathe([(1.15,0),(1.15,.87),(.8,.87),(.8,0)],9,'block',smooth=False)
    k.lathe([(1.2,.86),(1.2,.98),(.76,.98),(.76,.80)],16,'block',smooth=False,g=.3); k.lathe([(.80,.0),(.80,.9)],14,'stone',flipn=True,g=.7); k.lathe([(.8,.12),(0,.12)],14,'burnt',smooth=False,g=0)
    for sg in (-1,1): k.beam((sg*1.06,.9,0),(sg*1.0,2.5,0),.17,.17,'timber'); k.beam((sg*1.0,2.0,0),(sg*1.0,2.5,.5),.1,.1,'timber'); k.beam((sg*1.0,2.0,0),(sg*1.0,2.5,-.5),.1,.1,'timber')
    k.tube([(-1.25,1.75,0),(1.25,1.75,0)],.075,'timber',8,minlod=.05); k.tube([(1.25,1.75,0),(1.4,1.75,0),(1.42,1.45,0),(1.6,1.45,0)],.018,'iron',5)
    if not k.lod: a=np.linspace(0,12*np.pi,37); k.tube(np.stack([-.25+a/a[-1]*.5,1.75+.095*np.cos(a),.095*np.sin(a)],1),.018,'thatch',3,cap=False); k.rope([(.1,1.68,.08),(.1,1.2,.08)],.018)
    k.push((.1,.83,.08)); bucket(k); k.pop(); roof(k,1.9,1.7,2.5,np.radians(48),oe=.25,og=.35,sag=.05,cell=.75,exp=.34,purl=False,roofup=.0); [k.quad('planks',[(s*.95,2.5,.85*s),(s*.95,2.5,-.85*s),(s*.95,3.43,0),(s*.95,3.43,0)],n=(s,0,0),rotuv=True) for s in (1,-1)]
    k.ccyl((0,0,0),1.2,1.0); k.quad('cobble',[(-2.1,.03,2.1),(2.1,.03,2.1),(2.1,.03,-2.1),(-2.1,.03,-2.1)],n=(0,1,0)) if False else None
def bucket(k,r=.17,h=.28):
    k.lathe([(r*.8,0),(r,h)],10,'planks',uvw=1); k.lathe([(r*.9,h),(r*.7,.03),(0,.03)],10,'planks',flipn=False,smooth=False) if not k.lod else k.lathe([(r,h),(0,h*.8)],10,'planks',smooth=False)
    if k.lod: return
    for y in (.25,.78): k.lathe([(r*(.8+.2*y)+.004,h*y-.018),(r*(.8+.2*y)+.008,h*y+.018)],10,'iron')
    a=np.linspace(0,np.pi,7); k.tube(np.stack([r*np.cos(a),h+np.sin(a)*.2,0*a],1),.008,'iron',4)
def shrine(k):
    """roadside shrine: a slate roof on four posts, seven small bells on a hoop, a carved panel, candles"""
    k.block((0,.12,0),(2.9,.3,2.5),'block',ch=.06,g=.3); k.block((0,.34,-.1),(2.3,.2,1.9),'block',ch=.05,g=.2)
    for sx in (-1,1):
        for sz in (-1,1): k.beam((sx*.92,.4,-.1+sz*.72),(sx*.88,2.55,-.1+sz*.68),.17,.17,'timber'); 
        k.beam((sx*.9,2.55,-.95),(sx*.9,2.55,.8),.17,.19,'timber'); k.beam((sx*.9,1.95,.6),(sx*.42,2.5,.6),.11,.11,'timber')
    for z in (.58,-.8): k.beam((-1.15,2.62,z),(1.15,2.62,z),.17,.19,'timber')
    k.quad('carving',[(-.62,.62,-.72),(.62,.62,-.72),(.62,2.35,-.72),(-.62,2.35,-.72)],uv=[[.252,.498],[.498,.498],[.498,.03],[.252,.03]],n=(0,0,1),ao=.85); [k.beam((s*.70,.44,-.74),(s*.70,2.42,-.74),.18,.22,'block',up=(0,0,1)) for s in (-1,1)]; k.beam((-.85,2.45,-.74),(.85,2.45,-.74),.24,.18,'block'); k.quad('planks',[(.85,.4,-.84),(-.85,.4,-.84),(-.85,2.5,-.84),(.85,2.5,-.84)],n=(0,0,-1),rotuv=True)
    k.block((0,.58,-.45),(1.3,.28,.45),'block',ch=.04); [k.lathe([(.035,0),(.033,h),(.012,h+.01)],6,'plaster',c=(x,.72,-.42+z)) for x,h,z in ((-.5,.16,0),(-.4,.1,.08),(.42,.19,.02),(.52,.08,-.06),(.3,.12,.1))]
    k.push((0,0,-.1),np.pi/2); roof(k,1.9,1.9,2.68,np.radians(55),oe=.35,og=.4,sag=.04,cell=.8,exp=.34,purl=False); k.pop()
    with face(k,(0,2.7,.85),0): gable_frame(k,1.9,1.35,tw=.13,infill='planks')
    with face(k,(0,2.7,-1.05),np.pi): gable_frame(k,1.9,1.35,tw=.13,infill='planks')
    a=np.linspace(0,2*np.pi,15); k.tube(np.stack([.52*np.cos(a),np.full(15,2.18),-.02+.42*np.sin(a)],1),.02,'iron',5,cap=False); [k.tube([(x,2.18,z),(x*.3,2.62,z*.3)],.01,'iron',4) for x,z in ((.52,0),(-.52,0),(0,.4),(0,-.42))]
    for i in range(7): q=i*2*np.pi/7+.2; h=.15+.022*i; k.bell((.52*np.cos(q),2.14-h-.03,-.02+.42*np.sin(q)),h,seg=9,band=False,clapper=not k.lod,crown=False)
    k.cbox((0,.2,0),(2.9,.4,2.5)); k.cbox((0,1.4,-.8),(1.8,2.4,.3)); [k.ccyl((s*.9,.4,.6),.12,2.2) for s in (-1,1)]; k.anchor('light',(0,1.1,-.3),(0,0,1)); k.anchor('candle',(-.45,.92,-.42),(0,1,0)); k.anchor('candle',(.45,.95,-.42),(0,1,0)); k.anchor('ring',(0,2.1,0),(0,1,0))
def casting_pit(k):
    """bell-founders' yard: ring pit with a buried mould, half a finished bell on a cradle, sheer-legs, furnace"""
    R=2.3; k.lathe([(R+.45,-.1),(R+.45,.32),(R,.32),(R,-1.7)],20,'block',smooth=False,g=.2); k.lathe([(R,-1.65),(0,-1.65)],20,'cobble',smooth=False,g=.5)
    k.lathe([(1.35,-1.65),(1.32,-1.2),(1.12,-.6),(.95,.0),(.86,.42),(.70,.62),(.38,.72),(.0,.74)],18,'plaster',g=.55); [k.lathe([(r,y-.05),(r+.03,y),(r,y+.05)],18,'iron') for r,y in ((1.325,-1.2),(1.13,-.6),(.96,0.),(.88,.36))]; k.lathe([(.16,.70),(.2,.95),(.13,.95),(.10,.80)],9,'plaster',g=.6)
    top=V(0,4.9,0)
    for a in (.55,2.62,4.72): b=V(np.cos(a)*3.3,-.1,np.sin(a)*3.3); k.beam(b,top+V(-np.cos(a)*.12,.28,-np.sin(a)*.12),.22,.22,'timber',up=(np.cos(a),0,np.sin(a)),minlod=.1); k.block(tuple(b+V(0,.1,0)),(.5,.3,.5),'stone',yaw=a,ch=.05)
    k.tube([(-.22,4.72,0),(.22,4.72,0)],.13,'timber',8,minlod=.1); k.lathe([(.05,0),(.05,.06)],6,'iron',c=(0,4.6,0)); [k.rope([(x,4.68,0),(x*.6,2.55,0)],.022,minlod=.02) for x in (-.08,.0,.08)]; k.block((0,2.42,0),(.22,.34,.16),'timber',ch=.03); k.tube([(0,2.25,0),(.0,2.1,0),(.1,1.98,0),(.09,1.85,0),(-.03,1.82,0)],.028,'iron',5); k.rope([(.13,4.7,0),(1.4,2.5,-1.1),(2.35,.8,-2.0)],.02,minlod=.02)
    # furnace
    k.push((4.6,0,-1.6),-.5); k.lathe([(1.35,-.2),(1.38,.3),(1.30,1.1),(1.05,1.75),(.62,2.15)],14,'stone',g=.1); k.lathe([(.62,2.1),(.58,2.6),(.50,4.6),(.58,4.7),(.58,4.85),(.42,4.85),(.42,4.2)],12,'stone',smooth=False); k.arch((0,.35,1.32),.62,.85,.35,n=7,vs=.2,proj=.12); k.quad('burnt',[(-.32,.35,1.33),(.32,.35,1.33),(.32,1.2,1.33),(-.32,1.2,1.33)],n=(0,0,1),b=.9,ao=.5); k.ccyl((0,0,0),1.4,2.2); k.anchor('forge_fire',(0,.7,1.45),(0,0,1)); k.anchor('smoke',(0,4.9,0),(0,1,0)); k.anchor('light',(0,.9,1.8),(0,0,1)); k.pop()
    # clay runner from the furnace to the pit
    k.beam((3.4,.42,-1.05),(1.9,.36,-.45),.42,.2,'plaster',g=.7,minlod=0); k.beam((3.35,.56,-1.03),(1.85,.48,-.43),.14,.04,'bronze',ch=0)
    # finished bell on timbers
    k.push((-4.1,0,1.3),.5); [k.beam((-1.1,.12,z),(1.1,.12,z),.24,.24,'timber') for z in (-.45,.45)]; k.bell((0,.25,0),1.45,seg=18); k.ccyl((0,0,0),.95,1.9); k.pop()
    k.push((-3.3,0,-2.4),.2); bench(k,2.0,.75,.85); k.pop(); [k.rock((k.r.uniform(2.9,3.8),.12,k.r.uniform(1.4,2.6)),k.r.uniform(.14,.3),'stone') for _ in range(7)]
    k.ccyl((0,0,0),1.4,.8); k.anchor('pit',(0,-1.6,0),(0,1,0)); [k.ccyl((np.cos(a)*3.1,0,np.sin(a)*3.1),.25,3) for a in (.55,2.62,4.72)]
KW=dict(warp=.07)
SMALL=[('stall_a',lambda k:stall(k,0),dict(seed=3,warp=.03)),('stall_b',lambda k:stall(k,1),dict(seed=4,warp=.03)),('well',well,dict(seed=6,warp=.03)),('shrine_bells',shrine,dict(seed=9,warp=.03,note='seven small bells on a hoop')),('casting_pit',casting_pit,dict(seed=12,warp=.04,ground=False,note='pit floor at -1.65 m: cut the terrain or place on a mound'))]
BIG=[('forge',forge,dict(KW,seed=2,cull=2.5,note='open front, walk in')),('inn',inn,dict(KW,seed=7,warp=.12,note='long hall / inn 16 m')),('wall_straight',wall12,dict(seed=3,warp=.0,note='12 m, tiles end to end along x; outside is +z')),('wall_tower',wall_tower,dict(seed=4,warp=.05,note='8.4 m drum with boarded gallery')),('gatehouse',gatehouse,dict(seed=5,warp=.03,cull=3.,note='passage 3.5 m wide along z'))]
if __name__=='__main__': emit('tolven_town',SMALL+BIG)
