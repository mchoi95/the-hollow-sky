"""Ashgrave, the burnt castle: reusable ruin pieces plus one composed layout (courtyard about 61 x 45 m, gate to +z)."""
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../lib'))
from out import *; from ruin import *; from tolven_town import arch_wall,vault,merlons
L=9.6; WK=5.6
def wall_a(k): curtain(k,L,lambda u:WK)
def wall_broken(k): curtain(k,L,lambda u:WK+.2-3.4*np.exp(-((u+1.2)/2.0)**2)-1.0*np.exp(-((u-3.4)/1.0)**2),broken=True); rubble(k,(-1.2,0,-1.6),2.4,1.5,.7,n=10); k.anchor('low_top',(-1.2,2.6,0),(0,0,1))
def wall_breach(k):
    curtain(k,L,lambda u:max(.12,WK-(WK+1.5)*np.clip(1.25-abs(u)/4.0,0,1)**.55),broken=True,amp=.6); rubble(k,(0,-.05,.6),4.2,5.0,1.35,n=34,smax=1.0); k.anchor('breach',(0,1.2,0),(0,0,1),width=4.6)
    k.ramp((0,0,-4.6),(0,.95,-.6),4.2); k.floor((0,.95,.4),(4.2,2.1)); k.ramp((0,.95,1.4),(0,-.1,6.0),4.2)
def wall_stair(k):
    """the way up to the wall walk"""
    curtain(k,L,lambda u:WK); n=28 if not k.lod else 7; W=1.8; x0,x1=-4.55,3.6; zc=-1.0-W/2
    dx=(x1-x0)/n; zi=zc-W/2+.04; t=2.6; F=lambda xa,xb,h:k.quad('block',[(xb,-.6,zi),(xa,-.6,zi),(xa,h,zi),(xb,h,zi)],uv=[[-xb/t,.6/t],[-xa/t,.6/t],[-xa/t,-h/t],[-xb/t,-h/t]],n=(0,0,-1),g=.08,aoff=.1)
    for i in range(n): h=WK*(i+1)/n; k.single=True; k.block((x0+dx*(i+.5),h-.13,zc),(dx+.05,.26,W+k.r.uniform(-.02,.06)),'block',ch=.03,jit=.012,skip='b' if k.lod==0 else 'be',g=.10,minlod=0); k.single=False; F(x0+dx*i,x0+dx*(i+1),h-.1)
    F(x1,L/2,WK-.1); k.quad('block',[(L/2,-.6,zi),(L/2,-.6,-1),(L/2,WK,-1),(L/2,WK,zi)][::-1],n=(1,0,0),g=.1)
    k.block(((x1+L/2)/2,WK-.12,zc),(L/2-x1,.26,W),'block',ch=.03,skip='be',g=.1); k.floor(((x1+L/2)/2,WK,zc+.2),(L/2-x1,W+.4)); k.ramp((x0,0,zc),(x1,WK,zc),W); k.anchor('stair_foot',(x0-.5,0,zc),(1,0,0)); k.anchor('stair_head',(x1+.6,WK,zc),(0,0,1))
    for i in range(4): a,b=(x0+(x1-x0)*(i+.35)/4 if i==0 else x0+(x1-x0)*i/4),x0+(x1-x0)*(i+1)/4; h=WK*((a-x0)/(x1-x0))-.35; k.cbox(((a+b)/2,h/2-.3,zc),(b-a,max(.2,h),W-.05)) if h>.5 else None
def tower_tall(k):
    """the one that stood: 20 m, roof burnt to a crown of rafters"""
    R=5.2;H=19.; drum(k,R,H,jag=1.0,seed=2,seg=22,slits=5,ys=(.45,8.2,14.6)); 
    for i in range(12):
        a=i*np.pi/6; r=k.r.uniform(); e=V((R+.35)*np.cos(a),H-1.3,(R+.35)*np.sin(a)); top=V(.2*np.cos(a),H+7.6,.2*np.sin(a))
        if r<.66: k.beam(e,top,.22,.24,'burnt',minlod=.1,taper=.8)
        elif r<.9: k.beam(e,e+(top-e)*k.r.uniform(.25,.55),.22,.24,'burnt',minlod=.1,taper=.5)
    [k.beam((r*np.cos(a),y,r*np.sin(a)),(r*np.cos(a+np.pi/6),y,r*np.sin(a+np.pi/6)),.15,.19,'burnt',minlod=.1) for r,y in ((3.45,H+1.9),(1.8,H+4.7)) for a in np.arange(12)*np.pi/6 if k.r.uniform()<.75]
    k.beam((0,H-3.4,0),(.1,H+8.9,0),.3,.3,'burnt',minlod=.1); [k.beam((np.cos(a)*(R-.8),H-3.4,np.sin(a)*(R-.8)),(-np.cos(a)*(R-.8),H-3.3,-np.sin(a)*(R-.8)),.3,.32,'burnt',minlod=.1) for a in (.3,1.9)]
    towerdoor(k,R); k.ccyl((0,-2.5,0),R*1.05,H+1.); k.anchor('perch',(R-.5,H-.6,0),(1,0,0)); k.anchor('smoke',(0,H,0),(0,1,0))
def towerdoor(k,R):
    """a door choked with fallen stone, on the +z side"""
    k.push((0,0,R*1.045)); k.arch((0,0,.10),1.5,2.5,.8,n=9,vs=.36,pointed=.2,proj=.15); k.quad('burnt',[(-.75,0,.03),(.75,0,.03),(.75,2.45,.03),(-.75,2.45,.03)],g=0,ao=.10); [loose(k,(k.r.uniform(-.6,.6),.2+.35*i*.6,.35+k.r.uniform(-.1,.25)-.05*i),.6) for i in range(6 if not k.lod else 1)]; k.pop()
def tower_broken(k): 
    drum(k,5.0,13.,jag=2.6,seed=4,seg=22,ys=(.45,7.6)); towerdoor(k,5.0); k.ccyl((0,-2.5,0),5.25,11.5); k.anchor('perch',(4.4,10.5,0),(1,0,0))
def tower_fallen(k):
    """stump, with the rest of it lying outwards (+x+z)"""
    f=drum(k,5.0,8.5,jag=1.3,cut=lambda a:5.4*np.clip(np.cos(a-.75),0,1)**.8,seed=3,seg=22,slits=1); rubble(k,(7.6,0,7.0),7.6,7.2,1.8,n=44,smax=1.15); rubble(k,(1.2,.2,1.2),3.0,3.0,1.5,n=12)
    k.push((10.4,.75,9.6),.8,0,1.42); jg=lambda a,i:.55*np.sin(a*9)*(1 if i else -1); q=6 if not k.lod else 5
    for r,fl in ((5.0,False),(4.05,True)): k.lathe([(r,-2.6),(r,0),(r,2.4)],q*2,'stone',a0=-.62,a1=.72,flipn=fl,jag=jg)
    for r0,r1,y in ((5.0,4.05,2.4),(4.05,5.0,-2.6)): k.lathe([(r0,y),(r1,y)],q*2,'stone',a0=-.62,a1=.72,jag=lambda a,i:.55*np.sin(a*9)*(1 if y>0 else -1),two=True)
    k.pop(); k.ccyl((0,-2.5,0),5.25,2.5+2.6); [k.ccyl((5.2*np.cos(a)*.93,0,5.2*np.sin(a)*.93),1.3,6.5) for a in (2.4,3.2,4.0,4.8)]; k.ccyl((10.4,0,9.6),2.2,2.6); k.anchor('perch',(-4.4,7.0,0),(-1,0,0))
def gate(k):
    PW,PH,D=4.4,5.2,8.6; TW=6.0; X=PW/2+TW/2
    for sg,H,am in ((-1,12.4,.9),(1,9.2,1.7)):
        w=TW;d=D+1.4; k.push((sg*X,0,0))
        for c,yaw,ww in (((0,0,d/2),0,w),((w/2,0,0),np.pi/2,d),((0,0,-d/2),np.pi,w),((-w/2,0,0),-np.pi/2,d)):
            hf=steps_h(k,lambda u,H=H,ww=ww,yaw=yaw:H-1.6*abs(np.sin((u+ww/2)*.8+yaw*3))*(am>1),am*.5,1.05)
            with face(k,c,yaw): k.wall((-ww/2,0),(ww/2,0),-2.5,H,'stone',th=1.1,gable=lambda u:hf(u-ww/2)+2.5,cell=2.2,uadd=[c+ww/2 for c in hf.cuts(-ww/2,ww/2)],bump=.06,top=True,back=True)
        k.quad('cobble',[(-w/2+1,H-3.2,d/2-1),(w/2-1,H-3.2,d/2-1),(w/2-1,H-3.2,-d/2+1),(-w/2+1,H-3.2,-d/2+1)],n=(0,1,0),g=.2)
        for sx in (-1,1): [quoins(k,sx*w/2,z,-.4,H-2.8,sx,np.sign(z),h=1.0,w=.95,d=.55) for z in (d/2,-d/2)]
        for y in (4.4,8.4): 
            if y<H-2.5: [k.block((0,y,z),(w+.3,.3,.35),'block',ch=.05,minlod=.9) for z in (d/2+.05,-d/2-.05)]; [k.block((s*(w/2+.05),y,0),(.35,.3,d+.3),'block',ch=.05,minlod=.9) for s in (-1,1)]
        if not k.lod:
            with face(k,(0,0,d/2),0):
                for y in (2.6,6.4): 
                    if y<H-2.6: k.quad('burnt',[(-.12,y-.8,.07),(.12,y-.8,.07),(.12,y+.8,.07),(-.12,y+.8,.07)],g=0,ao=.2); [k.block((s*.30,y,.04),(.32,1.8,.26),'block',ch=.03) for s in (-1,1)]; k.block((0,y+1.0,.04),(1.0,.3,.30),'block',ch=.03)
        k.cbox((0,H/2-2,0),(w,H-1+3,d)); k.pop()
    arch_wall(k,PW+.2,9.0,PW-.4,PH,D/2,y0=-1); arch_wall(k,PW+.2,9.0,PW-.4,PH,D/2,yaw=np.pi,y0=-1); vault(k,PW-.4,PH,-D/2,D/2)
    for yaw in (0,np.pi): k.arch((0,0,D/2) if yaw==0 else (0,0,-D/2),PW-.4,PH,.6,n=13,vs=.55,yaw=yaw,pointed=.12,proj=.15)
    k.quad('cobble',[(-PW/2,8.98,D/2),(PW/2,8.98,D/2),(PW/2,8.98,-D/2),(-PW/2,8.98,-D/2)],n=(0,1,0)); merlons(k,-PW/2,PW/2,D/2-.2,9.0,w=.95,gap=.75,h=.95)
    z=D/2+.06; k.quad('carving',[(-1.1,PH+.65,z),(1.1,PH+.65,z),(1.1,PH+2.85,z),(-1.1,PH+2.85,z)],uv=[[.008,.262],[.242,.262],[.242,.022],[.008,.022]],n=(0,0,1),ao=.75); [k.beam((s*1.2,PH+.5,z),(s*1.2,PH+3.0,z),.24,.25,'block',up=(0,0,1)) for s in (-1,1)]; [k.beam((-1.45,y,z),(1.45,y,z),.3,.24,'block') for y in (PH+.52,PH+2.98)]
    # portcullis stuck half way down, one corner torn
    zz=D/2-1.0; yb=2.25; n=9 if not k.lod else 5
    for i in range(n): x=-PW/2+.35+(PW-.7)*i/(n-1); t=max(0,i-6) if not k.lod else 0; b=yb+.5*t; k.beam((x,PH+.2,zz),(x+.06*t,b,zz),.10,.10,'iron',minlod=.05,ch=.015); k.beam((x+.06*t,b,zz),(x+.09*t,b-.28,zz),.10,.10,'iron',taper=.1,minlod=.12,ch=0)
    for y in np.arange(yb+.35,PH-.2,.62): k.beam((-PW/2+.15,y,zz+.02),(PW/2-(.15 if y>yb+1 else .75),y,zz+.02),.11,.07,'iron',minlod=.05,ch=.012)
    k.push((-PW/2+.36,0,-1.2),np.pi/2*.96); [k.beam((-.95+i*.38,.05,0),(-.95+i*.38,3.4-abs(i-2)*.3*k.r.uniform(),0),.36,.14,'burnt',up=(0,0,1),minlod=.1) for i in range(6)]; [k.beam((-1.1,y,.1),(1.05,y,.1),.12,.2,'burnt') for y in (.7,2.2)]; k.pop()
    k.push((.7,.16,-6.3),.35,.03,.05); [k.beam((-1.0+i*.4,0,-1.7),(-1.0+i*.4,0,1.6-.3*(i%2)),.38,.13,'burnt',minlod=.1) for i in range(6)]; [k.beam((-1.1,.1,z_),(1.1,.1,z_),.18,.10,'iron') for z_ in (-1.1,1.0)]; k.pop()
    k.quad('cobble',[(-PW/2+.2,.04,D/2+1),(PW/2-.2,.04,D/2+1),(PW/2-.2,.04,-D/2-1),(-PW/2+.2,.04,-D/2-1)],n=(0,1,0),aoff=.4)
    k.anchor('gate',(0,0,D/2+1),(0,0,1),width=PW-.4,height=yb-.28); k.anchor('portcullis',(0,yb,zz),(0,-1,0)); k.cbox((0,(PH+9)/2,0),(PW,9-PH,D)); k.cbox((0,(PH+yb)/2,zz),(PW,PH-yb+.1,.3)); k.floor((0,9.,0),(PW,D)); k.anchor('perch',(-X,11.6,0),(0,0,1))
def lancet(k,x,y,w,h,tr=True):
    """light pointed window: dressed jambs, eight voussoirs, broken tracery"""
    R=w/2; pt=1.45; sp=h-R*pt; [k.beam((x+s*(R+.13),y,-.25),(x+s*(R+.13),y+sp,-.25),.30,.75,'block',up=(0,0,1),ch=.03,skip='bse',minlod=.05) for s in (-1,1)]; n=8 if not k.lod else 4
    for i in range(n):
        a0,a1=np.pi*i/n,np.pi*(i+1)/n; f=lambda a,o:V(x-np.cos(a)*(R+o),y+sp+np.sin(a)*(R*pt+o),-.25); p,q=f(a0,.14),f(a1,.14); m=(p+q)/2; k.beam(p,q,.75,.32,'block',up=nz(m-V(x,y+sp-.1,-.25)),ch=.03,skip='se',minlod=.05)
    if tr and not k.lod: k.beam((x,y,-.3),(x,y+h*.62,-.3),.13,.2,'block',ch=0,skip='s'); k.beam((x,y+h*.60,-.3),(x-w*.30,y+h*.86,-.3),.11,.18,'block',ch=0)
def hall(k):
    """roofless great hall 27 x 12.5 m, long axis x, door towards +z; a round ring window in the standing gable"""
    W,D=27.,12.5; H=8.0; T=1.2; dx=5.5; WX=[-10.2,-6.0,-1.8,9.6]; nd=lambda x,door:not (door is not None and abs(x-door)<1.8)
    def long(yaw,wins,door,f):
        with face(k,(0,0,D/2) if yaw==0 else (0,0,-D/2),yaw):
            hs=[(x-.75+W/2,2.6+2.5,x+.75+W/2,6.1+2.5) for x in wins]+([(door-1.1+W/2,0,door+1.1+W/2,3.4+2.5)] if door is not None else []); hf=steps_h(k,f,.45,1.2)
            k.wall((-W/2,0),(W/2,0),-2.5,H,'stone',th=T,holes=hs,gable=lambda u:hf(u-W/2)+2.5,cell=2.2,uadd=[c+W/2 for c in hf.cuts(-W/2,W/2)],bump=.05,top=True,back=True,g=.08)
            for x in wins: lancet(k,x,2.6,1.5,3.5,x!=wins[1]); k.block((x,2.5,.05),(2.1,.25,.8),'block',ch=.04,g=.3,minlod=.9)
            if door is not None: k.arch((door,0,.02),2.2,3.4,.9,n=11,vs=.42,pointed=.2,proj=.16)
            for i in range(5): 
                x=-W/2+W*i/4
                if nd(x,door): y=max(2.,f(x)-2.4); k.beam((x,-2.5,.42),(x,y,.42),1.0,.95,'block',up=(0,0,1),ch=.06,minlod=.05,skip='b'); k.beam((x,y,.40),(x,y+1.1,.05),1.0,.9,'block',up=(0,0,1),ch=.05,taper=.8,g=.4,minlod=.05,skip='b')
            if not k.lod: 
                k.single=True; [k.block((x,hf(x)+.05,-T/2),(k.r.uniform(.5,.9),k.r.uniform(.28,.45),T*k.r.uniform(.7,1.)),'block',ch=.05,jit=.04,g=.25,yaw=k.r.uniform(-.1,.1)) for x in np.arange(-W/2+.5,W/2-.4,1.05) if k.r.uniform()<.75]; k.single=False
    long(0,WX,dx,lambda u:H-2.6*np.exp(-((u-9.6)/3.2)**2)); long(np.pi,[-9,-4.5,0,4.5,9],None,lambda u:H+.3-3.8*np.exp(-((u+5.5)/4.)**2))
    gH=D/2*np.tan(np.radians(50))
    with face(k,(-W/2,0,0),-np.pi/2):
        k.wall((-D/2,0),(D/2,0),-2.5,H,'stone',th=T,holes=[(D/2-1.5,5.1+2.5,D/2+1.5,8.0+2.5)] if False else (),gable=None,cell=2.,bump=.05,back=True,g=.08) if False else None
        # gable wall with a true round hole: rings of quads between circle and rectangle
        cy=8.7; R0=1.5; n=24 if not k.lod else 12; hg=steps_h(k,lambda x:max(H*.6,H+gH*(1-abs(x)/(D/2))-.25),.28,.9)
        def edge(a):
            c,s=np.cos(a),np.sin(a); t=1e9
            if abs(c)>1e-6: t=min(t,(D/2)/abs(c))
            if s<-1e-6: t=min(t,(cy+2.5)/-s)
            if s>1e-6: # meet the ragged gable line
                for q in np.linspace(.5,12,60):
                    if cy+q*s>hg(q*c): t=min(t,q); break
            return c*t,cy+s*t
        A=np.linspace(0,2*np.pi,n+1); 
        for z,fl in ((0,False),(-T,True)):
            P=[];U=[]
            for v in (0,.5,1) if not k.lod else (0,1):
                P.append([]);U.append([])
                for a in A: x1,y1=edge(a%(2*np.pi)); x0,y0=R0*np.cos(a),cy+R0*np.sin(a); x,y=x0+(x1-x0)*v,y0+(y1-y0)*v; P[-1].append((x,y,z)); U[-1].append((x/2.4,-y/2.4))
            k.grid('stone',P,U,flip=not fl,g=.08)
        E=[edge(a%(2*np.pi)) for a in A]; [k.quad('stone',[(p[0],p[1],0),(p[0],p[1],-T),(q[0],q[1],-T),(q[0],q[1],0)],two=True,g=.3) for p,q in zip(E[:-1],E[1:]) if p[1]>cy or q[1]>cy]
        if not k.lod: 
            k.single=True; [k.block((x,hg(x)+.10,-T/2),(k.r.uniform(.62,.95),k.r.uniform(.34,.5),T*k.r.uniform(.95,1.06)),'block',ch=.05,jit=.03,g=.2) for x in np.arange(-D/2+.4,D/2-.3,.62)]; k.single=False
        n2=18 if not k.lod else 9
        for i in range(n2): a=i*2*np.pi/n2; k.push((1.6*np.cos(a),cy+1.6*np.sin(a),-.30),0,0,a); k.block((0,0,0),(.42,1.6*2*np.pi/n2*1.04,1.0),'block',ch=.04,jit=.01); k.pop()
        if not k.lod: [k.beam((1.42*np.cos(a),cy+1.42*np.sin(a),-.3),(.62*np.cos(a),cy+.62*np.sin(a),-.3),.13,.2,'block') for a in (np.arange(7)*2*np.pi/7+.3)[:5]]
        b=np.linspace(.0,2*np.pi*.86,14); k.tube(np.stack([.62*np.cos(b),cy+.62*np.sin(b),np.full(14,-.3)],1),.10,'block',6,minlod=.02)
    with face(k,(W/2,0,0),np.pi/2): ht=steps_h(k,lambda x:2.0+6.6*np.exp(-((x-3.6)/1.7)**2)+1.0*np.sin(x),.5,1.05); k.wall((-D/2,0),(D/2,0),-2.5,9.,'stone',th=T,gable=lambda u:ht(u-D/2)+2.5,cell=2.2,uadd=[c+D/2 for c in ht.cuts(-D/2,D/2)],bump=.05,back=True,top=True,g=.08)
    k.anchor('hall_door',(dx,0,D/2+1),(0,0,1),width=2.2,height=3.4); k.anchor('perch',(-W/2,H+gH-.4,0),(-1,0,0))
    for a,b in ((-W/2,dx-1.1),(dx+1.1,W/2)): k.cbox(((a+b)/2,H/2-1.6,D/2-T/2),(b-a,H+.8,T))
    k.cbox((0,H/2-1.6,-D/2+T/2),(W,H+.8,T)); k.cbox((-W/2+T/2,H/2-1.,0),(T,H+4,D)); k.cbox((W/2-T/2,0,0),(T,4.4,D)); k.floor((0,.12,0),(W-2.4,D-2.4))
def hall_in(k):
    """what stands and lies inside the hall; same origin as ash_hall"""
    W,D=27.,12.5; T=1.2
    for i,x in enumerate((-7.4,-1.2,5.0)):
        whole=i!=1; R=D/2-T-.75; n=17 if not k.lod else 7
        for s in (-1,1): k.beam((x,-.2,s*(D/2-T-.35)),(x,3.6,s*(D/2-T-.35)),.85,.75,'block',ch=.06,minlod=.05,skip='s'); k.block((x,3.7,s*(D/2-T-.4)),(1.05,.3,1.0),'block',ch=.05); k.block((x,.15,s*(D/2-T-.4)),(1.1,.5,1.05),'block',ch=.06,g=.25)
        for j in range(n):
            a=np.pi*(j+.5)/n
            if not whole and .24<(j+.5)/n<.66: continue
            y=3.8+np.sin(a)*(R*1.12); z=-np.cos(a)*R; l=np.pi*R/n*1.05*np.hypot(np.sin(a),1.12*np.cos(a)); k.push((x,y,z),0,-np.arctan2(np.cos(a)*1.12,np.sin(a))); k.block((0,0,0),(.72,.62*k.r.uniform(.95,1.06),l),'block',ch=.05,jit=.02); k.pop()
    mound(k,W-2.6,D-2.6,.45,'burnt',n=13); [k.beam((x,.2,z),(x+dx2,y,z+dz),.32,.34,'burnt',minlod=.1) for x,z,dx2,y,dz in ((-9,-3.4,3.5,4.9,1.4),(-3.5,2.8,4.4,.5,-1.8),(2.5,-3.9,.8,4.6,3.6),(7.2,1.2,3.4,.6,1.6),(9.5,-3,-3.2,3.2,-.6))]
    k.push((-10.9,0,0)); k.block((0,.22,0),(3.2,.45,8.4),'block',ch=.06); k.block((.3,.87,0),(.95,.12,4.6),'burnt',ch=.03); [k.block((.3,.62,z),(.8,.4,.2),'burnt') for z in (-1.9,1.9)]; k.push((-.95,.45,0),np.pi/2); k.beam((0,0,0),(0,1.0,0),.8,.6,'block',up=(0,0,1)); k.beam((0,.5,-.28),(0,2.5,-.28),.85,.2,'block',up=(0,0,1)); k.lathe([(.38,0),(.30,.12),(0,.14)],12,'block',c=(0,2.45,-.28)); k.pop(); k.pop()
    debris(k,W-5,D-4,16,h=.45,mats=('burnt','slate')); [loose(k,(k.r.uniform(8.6,12),.25,k.r.uniform(-4.6,4.6)),k.r.uniform(.5,.95)) for i in range(9 if not k.lod else 2)]
    [k.cbox((x,1.8,s*(D/2-T-.35)),(.9,3.8,.8)) for x in (-7.4,-1.2,5.0) for s in (-1,1)]; k.cbox((-10.6,.7,0),(1,1,4.6)); k.floor((-10.9,.45,0),(3.2,8.4)); [k.anchor('ember',p,(0,1,0)) for p in ((-5,.7,0),(3,.7,1.5))]; k.anchor('seat',(-11.8,.95,0),(1,0,0)); k.anchor('light',(-6,2.5,0),(0,1,0))
PH_=2.2
def platform(k):
    """bell terrace: 11 x 9 m, 2.2 m high, broad stair on the front (+z), the bell frame still standing on it"""
    A,B=11.,9.; 
    for c,yaw,w in (((0,0,B/2),0,A),((A/2,0,0),np.pi/2,B),((0,0,-B/2),np.pi,A),((-A/2,0,0),-np.pi/2,B)):
        with face(k,c,yaw):
            for a,b in (((-w/2,-2.0),(2.0,w/2)) if yaw==0 else ((-w/2,w/2),)): k.wall((a,0),(b,0),-1.5,PH_-.2,'stone',th=.3,cell=1.6,bump=.04,g=.1); 
            m=int(w/1.1) if not k.lod else 1; [k.block((-w/2+w*(i+.5)/m,PH_-.09,-.16),(w/m-.015,.24,.72),'block',ch=.05,jit=.012,g=.18) for i in range(m) if yaw or abs(-w/2+w*(i+.5)/m)>1.9 or k.lod]
    n=7 if not k.lod else 2; k.grid('cobble',[[(x,PH_-.0,z) for x in np.linspace(-A/2+.3,A/2-.3,n)] for z in np.linspace(-B/2+.3,B/2-.3,n)],[[(x/2.2,z/2.2) for x in np.linspace(-A/2,A/2,n)] for z in np.linspace(-B/2,B/2,n)],flip=True,g=.12,aoff=.2)
    q=11 if not k.lod else 4; SW=4.0; run=.36*11
    for i in range(q): h=PH_*(q-i)/q; k.block((0,h/2-.25,B/2+run*(i+.5)/q-.05),(SW,h+.5,run/q+.03),'block',ch=.035,jit=.012,skip='bs',g=.12,minlod=0)
    [k.block((s*(SW/2+.32),.45,B/2+run/2-.2),(.62,2.0,run-.2),'block',ch=.07,g=.2,skip='s',pitch=0) if False else k.beam((s*(SW/2+.3),PH_-.15,B/2-.3),(s*(SW/2+.3),.25,B/2+run),.55,.7,'block',ch=.06,g=.2,minlod=.1) for s in (-1,1)]
    [k.block((s*(SW/2+.3),.35,B/2+run+.15),(.8,1.3,.8),'block',ch=.07,g=.2) for s in (-1,1)]; [k.lathe([(.32,1.0),(.34,1.12),(.22,1.2),(.36,1.42),(.36,1.52),(.24,1.52),(.18,1.40),(0,1.38)],10,'block',c=(s*(SW/2+.3),0,B/2+run+.15),g=.2) for s in (-1,1)]
    k.ramp((0,PH_,B/2-.05),(0,0,B/2+run),SW-.1); k.floor((0,PH_,0),(A,B)); [k.cbox((s*(SW/2+.3),.4,B/2+run/2+.1),(.6,1.6,run+.6)) for s in (-1,1)]
    k.cbox((0,PH_/2-.2,-.2),(A-.3,PH_-.4,B-.7)); [k.cbox((s*(A/4+1.1),PH_/2-.2,B/2-.3),(A/2-2.2,PH_-.4,.55)) for s in (-1,1)]
    # frame
    y0=PH_; ya=y0+4.9; k.push((0,0,-1.2))
    for x in (-2.35,2.35):
        for z in (-1.9,1.9): k.beam((x,y0-.05,z),(x*.98,ya-.15,z*.22),.42,.46,'burnt',minlod=.1)
        k.beam((x,ya-.3,-1.3),(x,ya-.3,1.3),.46,.5,'burnt',minlod=.1); k.beam((x,y0+.25,-2.5),(x,y0+.25,2.5),.5,.5,'burnt',minlod=.1); k.beam((x,y0+2.2,-1.25),(x,y0+2.2,1.25),.3,.3,'burnt',minlod=.1); k.block((x,ya,0),(.42,.28,.55),'iron',ch=.03); [k.block((x,y0+yy,z),(.56,.14,.56),'iron',ch=.02,minlod=.6) for yy,z in ((1.1,-1.52),(1.1,1.52),(3.4,-.85),(3.4,.85))]
    [k.beam((-2.6,y0+.25,z),(2.6,y0+.25,z),.44,.46,'burnt',minlod=.1) for z in (-2.3,2.3)]; [k.beam((s*2.35,y0+.4,2.2),(s*.5,y0+.4,2.25),.2,.3,'burnt') for s in (-1,1)]
    k.anchor('bell_pivot',(0,ya+.14,0),(0,0,1)); k.anchor('ring_spot',(0,y0,3.2),(0,0,-1)); [k.cbox((x,y0+2.4,0),(.5,4.8,3.6)) for x in (-2.35,2.35)]; k.anchor('light',(0,y0+3.,3.4),(0,0,1)); k.pop()
    [k.quad('carving',[(s*(2.9+.8)-.8,.35,B/2+.05),(s*3.7+.8,.35,B/2+.05),(s*3.7+.8,1.75,B/2+.05),(s*3.7-.8,1.75,B/2+.05)],uv=[[u,.48],[u+.23,.48],[u+.23,.02],[u,.02]] if False else [[u,.46],[u+.23,.46],[u+.23,.04],[u,.04]],g=.1,ao=.7) for s,u in ((-1,.26),(1,.51))]; k.anchor('relief',(-3.7,1.1,B/2+.1),(0,0,1)); k.anchor('relief',(3.7,1.1,B/2+.1),(0,0,1))
def garrison(k):
    """the watch that never left: three ranks of planted spears with shields leaning on them"""
    for r in range(3):
        for i in range(7):
            x=(i-3)*1.7+k.r.uniform(-.12,.12); z=(r-1)*2.3+k.r.uniform(-.12,.12); t=k.r.uniform(-.09,.09,2)
            if k.r.uniform()<.12: continue
            top=V(x+t[0]*2.5,2.55,z+t[1]*2.5); k.tube([(x,-.3,z),tuple(top)],.028,'burnt',5,minlod=.02); k.push(tuple(top)); k.beam((0,-.05,0),(t[0]*.35,.38,t[1]*.35),.085,.018,'iron',taper=.1,ch=0,minlod=.02); k.pop()
            if i%2==r%2: k.push((x+.04,.38,z+.16),k.r.uniform(-.3,.3),-.32); k.push((0,0,0),0,np.pi/2); k.lathe([(.42,-.02),(.42,.03),(.12,.055),(.11,.10),(0,.13)],12,'planks'); k.lathe([(.425,-.025),(.445,.0),(.425,.035)],12,'iron') if not k.lod else None; k.pop(); k.pop()
            if i%2!=r%2 and not k.lod: k.push((x+.02,2.0,z+.03),k.r.uniform(-1,1)); k.lathe([(.145,-.01),(.15,.03),(.13,.13),(.07,.21),(0,.235)],9,'iron'); k.lathe([(.155,.0),(.165,.02),(.155,.04)],9,'bronze'); k.pop()   # a helmet hung on the shaft
    k.anchor('garrison',(0,0,0),(0,0,1))
def stable(k):
    """burnt lean-to: back against a wall at -z"""
    [k.beam((x,-.5,z),(x+k.r.uniform(-.2,.2),h,z),.24,.24,'burnt',minlod=.1) for x in np.linspace(-6,6,5) for z,h in ((2.4,k.r.uniform(1.6,2.9)),(-2.4,k.r.uniform(2.6,3.8)))]; k.beam((-6.2,2.8,2.4),(1.5,2.75,2.4),.24,.26,'burnt',minlod=.1); k.beam((-6.2,3.6,-2.4),(6.2,3.5,-2.4),.24,.26,'burnt',minlod=.1); [k.beam((x,2.85,2.7),(x+.2,3.85,-2.6),.15,.17,'burnt',minlod=.1) for x in (-5.6,-4.1,-2.7,-.8)]; k.beam((1.5,2.7,2.4),(4.2,.1,3.1),.24,.26,'burnt',minlod=.1)
    for x in (-3,0,3): [k.beam((x,y,-2.2),(x+.1,y,.4+k.r.uniform(-.6,.6)),.06,.24,'burnt',minlod=.2) for y in (.4,.8,1.15)]
    mound(k,12,4.6,.45,'burnt'); debris(k,11,4,10,h=.4,mats=('burnt','burnt','slate')); k.cbox((0,1.5,-2.4),(12,3.4,.5)); k.anchor('ember',(-2,.5,0),(0,1,0)); k.anchor('ember',(3.4,.4,.6),(0,1,0))
    from props import wheel
    k.push((5.0,.62,3.4),.5,-.32); wheel(k,.62,mat='burnt'); k.pop()
def torn(k,c,s):
    """rag of a banner"""
    xs=np.linspace(-.55,.55,6 if not k.lod else 3); P=[];U=[]
    for f in np.linspace(0,1,6 if not k.lod else 3): P.append([(c[0]+x+.05*np.sin(f*4+x*3),c[1]-f*(1.45+.8*abs(np.sin(x*5.1+s))),c[2]+.10*np.sin(x*4+f*3)*f) for x in xs]); U.append([(.53+.44*(x+.55)/1.1,.015+.36*f) for x in xs])
    k.grid('cloth',P,U,flip=True,two=True,g=.6); k.tube([(c[0]-.62,c[1]+.02,c[2]),(c[0]+.62,c[1]+.02,c[2])],.03,'burnt',5)
def banner(k): k.block((0,.25,0),(.8,.9,.8),'block',ch=.06,g=.2); k.beam((0,.6,0),(.1,6.4,0),.17,.17,'burnt',minlod=.1); k.beam((0,5.7,-.1),(0,5.7,.9),.12,.12,'burnt'); torn(k,(0,5.62,.72),1); k.ccyl((0,0,0),.4,6)
def paving(k):
    """15 m patch of courtyard paving, sinks at its ragged edge; lay several, turned"""
    n=19 if not k.lod else 9; X,Z=np.meshgrid(np.linspace(-1,1,n),np.linspace(-1,1,n)); P=np.stack([X*9.5,0*X,Z*9.5],-1); q=noise3(P.reshape(-1,3),.13,1).reshape(X.shape)*.7+noise3(P.reshape(-1,3),.34,2).reshape(X.shape)*.35; d=np.maximum(np.sqrt(X**2+Z**2),np.maximum(abs(X),abs(Z))*.98); P[...,1]=.05+.02*q-.42*np.clip((d*1.05-.72+q*.55)*2.4,0,1); k.grid('cobble',P,np.stack([P[...,0],P[...,2]],-1)/2.2,flip=True,g=np.clip(.05+q*.2,0,1),aoff=.4)
def rub_a(k): rubble(k,(0,0,0),3.4,2.6,1.1,n=22,smax=.95); k.ccyl((0,-.5,0),1.7,1.4)
def rub_b(k): rubble(k,(0,0,0),1.9,1.6,.7,n=13,smax=.75); [k.beam((-1.4,.35,.2),(1.7,1.15,-.5),.26,.28,'burnt',minlod=.1) for _ in (0,)]; k.ccyl((0,-.5,0),1.0,1.1)
def ash_heap(k): rubble(k,(0,0,0),2.7,2.4,.62,n=0,mat='burnt'); debris(k,3.6,3.4,8,h=.45,mats=('burnt',)); k.anchor('ember',(0,.45,0),(0,1,0))
C=dict(warp=.10,wf=.06,soot=.5,moss=.18,damp=.25,cull=1e9,aodist=3.2)
G=dict(C,cull=1e9)
ALL=[('ash_wall',wall_a,dict(C,cull=1e9,seed=31,note='9.6 m along x, outside +z, wall walk at 5.6 m; foot -2.5 m')),('ash_wall_stair',wall_stair,dict(C,cull=1e9,seed=32,note='as ash_wall, with a stair on the inner side (-z)')),('ash_wall_broken',wall_broken,dict(C,cull=1e9,seed=33,note='9.6 m, no walk')),('ash_wall_breach',wall_breach,dict(C,cull=1e9,seed=34,note='9.6 m, gap 4.6 m wide you can walk through over rubble')),
('ash_tower_tall',tower_tall,dict(C,seed=35,note='blocked door at +z')),('ash_tower_broken',tower_broken,dict(C,seed=36,note='blocked door at +z')),('ash_tower_fallen',tower_fallen,dict(C,seed=37,note='wreckage lies towards +x +z')),
('ash_gate',gate,dict(C,seed=38,note='gatehouse 16.4 m wide; portcullis half down, 1.95 m clear under it')),('ash_hall',hall,dict(C,seed=39,note='27 x 12.5 m, walk-in, door in the +z wall')),('ash_hall_inside',hall_in,dict(C,seed=48,note='arches, fallen timbers, high table; same transform as ash_hall')),('ash_bell_platform',platform,dict(C,seed=40,soot=.35,cull=1e9,note='terrace +2.2 m, stair at +z; hang bell_big at bell_pivot')),
('ash_garrison',garrison,dict(C,warp=0,seed=41,soot=.2,note='planted spears and shields, no collision')),('ash_stable',stable,dict(C,seed=42,note='back (-z) goes against a wall')),('ash_banner',banner,dict(C,warp=0,seed=43)),('ash_paving',paving,dict(C,warp=0,seed=44,soot=.3,note='17 m patch, sinks at the edge')),('ash_rubble_a',rub_a,dict(C,warp=0,seed=45,soot=.2)),('ash_rubble_b',rub_b,dict(C,warp=0,seed=46,soot=.2)),('ash_heap',ash_heap,dict(C,warp=0,seed=47,soot=0))]
X,Z=31.4,23.5; h=np.pi/2; mod=lambda a,i:a+L*(i+.5)
PLACE=[('ash_gate',0,Z-1.4,0),('ash_wall',mod(-27.4,0),Z,0),('ash_wall_stair',mod(-27.4,1),Z,0),('ash_wall',mod(8.2,0),Z,0),('ash_wall_broken',mod(8.2,1),Z,0),
('ash_tower_broken',-X,Z,np.pi*.75),('ash_tower_fallen',X,Z,0),('ash_tower_tall',-X,-Z,.8),('ash_tower_broken',X,-Z,-.8),
('ash_wall',-X,mod(-19.2,0),-h),('ash_wall_broken',-X,mod(-19.2,1),-h),('ash_wall',-X,mod(-19.2,2),-h),('ash_wall_stair',-X,mod(-19.2,3),-h),
('ash_wall',X,mod(-19.2,0),h),('ash_wall_breach',X,mod(-19.2,1),h),('ash_wall_broken',X,mod(-19.2,2),h),('ash_wall',X,mod(-19.2,3),h),
('ash_wall_broken',mod(-27.6,0),-Z,np.pi),('ash_hall',-4.5,-Z-1+6.25,0),('ash_hall_inside',-4.5,-Z-1+6.25,0),('ash_wall',mod(9,0),-Z,np.pi),('ash_wall',mod(9,1),-Z,np.pi),
('ash_bell_platform',19.5,-14.5,0),('ash_garrison',11.5,7.5,0),('ash_stable',-27.6,3.,h),('ash_banner',-4.7,14.5,0),('ash_banner',4.7,14.5,0),
('ash_paving',0,9,0),('ash_paving',-10,-2,2.1),('ash_paving',8,-4,4.0),('ash_paving',16,2,1.2),('ash_paving',0,17,.7),('ash_rubble_a',24.5,14.5,.6),('ash_rubble_b',-20,-7.5,1.),('ash_rubble_b',7.5,-9.2,3.),('ash_heap',-14,10,0),('ash_heap',23,5.5,1.),('ash_heap',2.5,-2,2.)]
def layout():
    m=json.load(open(MAN+'/ashgrave.json')); P=[]
    for n,x,z,y in PLACE:
        for a in m[n]['anchors']: c,s=np.cos(y),np.sin(y); p=a['p'];d=a['dir']; P.append(dict(piece=n,type=a['type'],p=[round(float(q),2) for q in (x+p[0]*c+p[2]*s,p[1],z-p[0]*s+p[2]*c)],dir=[round(float(q),2) for q in (d[0]*c+d[2]*s,d[1],-d[0]*s+d[2]*c)]))
    json.dump(dict(note='Ashgrave put together. Local space: origin = middle of the courtyard, y=0 = courtyard floor, gate faces +z. Flatten the ground to y=0 inside flat (half sizes); walls reach 2.5 m below that, so outside the ground may fall away. Collision and floors come from each piece in manifest.json. yaw is about +Y, same sense as the manifest.',
      size=[74,58],flat=[36,28],place=[dict(name=n,x=round(float(x),2),z=round(float(z),2),yaw=round(float(y),4)) for n,x,z,y in PLACE],bell=dict(node='bell_big',at='bell_pivot of ash_bell_platform'),
      points=P,route=[[0,0,32],[0,0,22],[0,0,12],[14,0,1],[19.5,0,-5.5],[19.5,2.2,-11]],spawn=dict(outside=[0,0,38],courtyard=[0,0,8],foes=[[-14,0,4],[8,0,2],[1,0,-6],[-4.5,.12,-17],[20,0,10],[-10,0,15],[14,5.6,23]])),open(PLA+'/ashgrave_layout.json','w'),separators=(',',':'))
if __name__=='__main__': emit('ashgrave',ALL); layout()
