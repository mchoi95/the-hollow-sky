"""Grandmother's tower: 34 m, walk-in ground floor, rope, day-ring with seven small bells, open belfry; and the bells themselves."""
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../lib'))
from out import *; from parts import *; from tolven_houses import ground,win; from tolven_town import arch_wall,vault,cone_roof,merlons,slit
S0=9.2; YB=19.6; YE=26.6       # base width, belfry floor, eave
TAP=lambda y:1-.0105*np.clip(y,0,YB)
def taper(P): P=P.copy(); f=TAP(P[:,1]); P[:,0]*=f; P[:,2]*=f; return P
def big_bell(k,h=3.05,axle=True,wheel=True):
    """origin = axle. Bell mouth hangs below."""
    lip=-(h*1.12+.42); k.bell((0,lip,0),h,seg=30,clapper=False); k.anchor('clapper',(0,lip+.88*h,0),(0,-1,0))
    if not k.lod:   # two more fine cords and a row of studs round the shoulder
        R=h*.52
        for i in range(16): a=i*2*np.pi/16; k.push((.585*R*np.cos(a)*1.02,lip+.80*h,.585*R*np.sin(a)*1.02)); k.lathe([(.05,-.05),(.07,0),(.0,.06)],5,'bronze'); k.pop()
    if axle:
        k.beam((-2.1,.0,0),(2.1,.0,0),.62,.66,'timber',ch=.07); k.tube([(-2.7,0,0),(2.7,0,0)],.09,'iron',8,minlod=.05)
        for x in (-.85,-.32,.32,.85): k.beam((x,-.62,.34),(x,.40,.34),.13,.05,'iron',up=(0,0,1)); k.beam((x,-.62,-.34),(x,.40,-.34),.13,.05,'iron',up=(0,0,1)); k.beam((x,.36,-.36),(x,.36,.36),.13,.05,'iron')
        for x in (-1.75,1.75): k.beam((x,.0,-.36),(x,.0,.36),.12,.72,'iron',up=(0,1,0),ch=.02)
        for sg in (-1,1): k.beam((0,.33,sg*.0),(sg*1.0,.86,0),.2,.2,'timber') if not k.lod else None
        k.beam((-1.2,.52,0),(1.2,.52,0),.42,.4,'timber',ch=.05)
    if wheel:
        x=2.0; R=1.65; n=16 if not k.lod else 8; 
        for i in range(n):
            a,b=i*2*np.pi/n,(i+1)*2*np.pi/n; p=lambda q,r:(x,r*np.sin(q),r*np.cos(q)); k.beam(p(a,R),p(b,R),.20,.15,'timber',up=(0,np.sin((a+b)/2),np.cos((a+b)/2)),minlod=.1,ends=False,ch=.02)
            for s in (-1,1): 
                if not k.lod: k.beam((x+s*.12,(R+.07)*np.sin(a),(R+.07)*np.cos(a)),(x+s*.12,(R+.07)*np.sin(b),(R+.07)*np.cos(b)),.045,.13,'planks',up=(0,np.sin((a+b)/2),np.cos((a+b)/2)),ends=False,ch=0)
        for i in range(4): a=i*np.pi/4; k.beam((x,-R*np.sin(a),-R*np.cos(a)),(x,R*np.sin(a),R*np.cos(a)),.13,.15,'timber',minlod=.1)
def clapper(k,h=3.05):
    """origin = where it hangs (inside the crown), swings about x or z"""
    k.tube([(0,0,0),(0,-.62*h,0)],[.075,.055],'iron',7,minlod=.02); k.lathe([(0,-.80*h),(.09*h,-.775*h),(.105*h,-.72*h),(.085*h,-.65*h),(.03*h,-.60*h),(.03*h,-.56*h)],12,'iron'); k.lathe([(0,-.92*h),(.03*h,-.91*h),(.035*h,-.84*h),(.02*h,-.79*h)],8,'iron')
def small_bell(k): k.push((0,-1.1,0)); k.bell((0,0,0),.9,seg=20,clapper=True); k.pop(); k.beam((-.62,.02,0),(.62,.02,0),.2,.22,'timber',ch=.03); [k.beam((s*.2,-.2,0),(s*.2,.16,0),.05,.24,'iron',up=(0,0,1),ch=.008) for s in (-1,1)]
def rope(k,L=17.2):
    """origin = top, hangs to -L. Woollen grip near the end, a coil on the floor is part of the tower."""
    n=9; k.rope([(0,-L*i/n,0) for i in range(n+1)],.028,seg=6,minlod=.01); k.uvbox=RED; k.tube([(0,-L+2.35,0),(0,-L+2.2,0),(0,-L+1.35,0),(0,-L+1.2,0)],[.03,.062,.062,.03],'cloth',8,minlod=.01); k.uvbox=None; k.lathe([(.0,-L-.02),(.06,-L+.03),(.05,-L+.10),(.03,-L+.14)],7,'thatch')
def tower(k):
    H=S0/2; k.deform=taper; dw,dh=2.3,3.5; T=1.35; HI=7.0
    # --- shaft
    with face(k,(0,0,0),0): arch_wall(k,S0,6.4,dw,dh,H,y0=-1.0,pointed=.22)
    for c,yaw,hs in (((H,0,0),np.pi/2,[(-.35,3.2,.35,4.9)]),((0,0,-H),np.pi,[(-.35,3.2,.35,4.9)]),((-H,0,0),-np.pi/2,[(-.35,3.2,.35,4.9)])):
        with face(k,c,yaw): k.wall((-H,0),(H,0),-1.0,6.4,'stone',th=T,holes=[(a+H,b+1,c_+H,d+1) for a,b,c_,d in hs],cell=1.9,bump=.05); k.glass([(-.35,3.2,-.5),(.35,3.2,-.5),(.35,4.9,-.5),(-.35,4.9,-.5)],.7,1.7); k.glass([(.35,3.2,-.52),(-.35,3.2,-.52),(-.35,4.9,-.52),(.35,4.9,-.52)],.7,1.7,.15); [k.block((s*.52,4.05,-.05),(.34,1.75,.3),'block',ch=.03) for s in (-1,1)]; k.block((0,5.08,-.05),(1.5,.36,.34),'block',ch=.04); k.block((0,3.05,.03),(1.5,.28,.42),'block',ch=.04)
    for i,(c,yaw) in enumerate((((0,0,H),0),((H,0,0),np.pi/2),((0,0,-H),np.pi),((-H,0,0),-np.pi/2))):
        with face(k,c,yaw):
            hs=[] if i==0 else [(-.3,11.2,.3,13.0)]
            k.wall((-H,0),(H,0),6.4,YB,'stone',th=.6,holes=[(a+H,b-6.4,c_+H,d-6.4) for a,b,c_,d in hs]+([(H-.3,9.6,H+.3,11.4)] if False else []),cell=2.2,bump=.06)
            if i: k.glass([(-.3,11.2,-.45),(.3,11.2,-.45),(.3,13.,-.45),(-.3,13.,-.45)],.6,1.8); [k.block((s*.46,12.1,-.05),(.32,1.85,.3),'block',ch=.03) for s in (-1,1)]; k.block((0,13.16,-.04),(1.3,.32,.32),'block',ch=.04); k.block((0,11.05,.02),(1.3,.26,.4),'block',ch=.04)
            # string courses
            for y,h,o in ((6.4,.34,.13),(13.9,.30,.10),(YB-.25,.5,.22)): 
                m=5 if not k.lod else 1
                for q in range(m): w=(S0+o*2)/m; k.block((-S0/2-o+w*(q+.5),y,o/2-.1),(w-.015,h,o+.3),'block',ch=.05,skip='b' if False else '')
            # corbel table under the gallery
            for x in np.linspace(-H+.35,H-.35,8 if not k.lod else 0): k.block((x,YB-.75,.16),(.34,.55,.5),'block',ch=.05)
    # corner buttresses with sloped offsets
    for sx in (-1,1):
        for sz in (-1,1):
            for y0,y1,w in ((-1.,3.0,1.75),(3.0,6.6,1.45),(6.6,12.5,1.15)):
                x,z=sx*(H-.42),sz*(H-.42); k.beam((x,y0,z),(x,y1,z),w,w,'block',up=(0,0,1),ch=.07,skip='s',minlod=0); 
                if k.lod==0: k.beam((x,y1-.02,z),(x,y1+.42,z),w*.98,w*.98,'stone',up=(0,0,1),taper=.72,ch=.05,skip='s',g=.4)
            quoins(k,sx*H,sz*H,12.9,YB-.5,sx,sz,h=.72,w=.8,d=.46)
    # --- doorway
    k.arch((0,0,H+.0),dw,dh,.6,n=13,vs=.44,pointed=.22,proj=.16); k.arch((0,0,H+.12),dw+.86,dh+.50,.35,n=15,vs=.26,pointed=.22,proj=.14,jamb=not k.lod); vault(k,dw,dh,H-T,H,'block',pointed=.22)
    k.quad('carving',[(-1.6,4.75,H+.10),(1.6,4.75,H+.10),(1.6,5.35,H+.10),(-1.6,5.35,H+.10)],uv=[[0,.998],[.75,.998],[.75,.877],[0,.877]],n=(0,0,1),ao=.8) if False else None
    k.stairs((0,-.02,H+1.35),3.4,.085,.42,2,mat='block',floor=False); 
    for s in (-1,1): k.push((s*(dw/2-.03),0,H-T+.12),-s*np.pi/2*.96); k.push((s*-(dw/4),0,0)); k.door((0,.16,0),dw/2,2.75,frame=False,anchor=None,th=.11); k.pop(); k.pop()
    # --- interior room
    r=H-T; yf=.16; k.quad('cobble',[(-r,yf,H),(r,yf,H),(r,yf,-r),(-r,yf,-r)],n=(0,1,0),aoff=.3)
    with face(k,(0,0,0),np.pi): arch_wall(k,2*r,HI,dw,dh,-r,y0=yf-.1,pointed=.22)
    for c,yaw,hs in (((r,0,0),-np.pi/2,1),((0,0,-r),0,1),((-r,0,0),np.pi/2,1)):
        with face(k,c,yaw): k.wall((-r,0),(r,0),yf-.1,HI,'stone',th=.01,holes=[(r-.35,3.2-yf+.1,r+.35,4.9-yf+.1)],cell=2.2,bump=.03)
    for i,z in enumerate(np.linspace(-r+.4,r-.4,4)): k.beam((-r,HI-.2,z),(r,HI-.2,z),.3,.36,'timber',ch=.04)
    for (x0,x1,z0,z1) in ((-r,-.4,-r,r),(.4,r,-r,r),(-.4,.4,-r,-.4),(-.4,.4,.4,r)): k.quad('planks',[(x0,HI-.02,z0),(x1,HI-.02,z0),(x1,HI-.02,z1),(x0,HI-.02,z1)],n=(0,-1,0),aoff=.5)
    for s in (-1,1): k.beam((-.6,HI-.12,s*.46),(.6,HI-.12,s*.46),.14,.2,'timber'); k.beam((s*.46,HI-.12,-.6),(s*.46,HI-.12,.6),.14,.2,'timber')
    # the story told in stone round the room: sleeping, opening, the empty ring, the seven
    for i,(x,z,yaw) in enumerate(((-r+.03,0+1.55,np.pi/2),(-1.6,-r+.03,0),(1.6,-r+.03,0),(r-.03,1.55,-np.pi/2))):
        k.push((x,0,z),yaw); k.quad('carving',[(-.62,.95,.05),(.62,.95,.05),(.62,2.95,.05),(-.62,2.95,.05)],uv=[[i*.25+.006,.495],[i*.25+.244,.495],[i*.25+.244,.006],[i*.25+.006,.006]],n=(0,0,1),ao=.9); [k.beam((s*.70,.85,.03),(s*.70,3.05,.03),.17,.2,'block',up=(0,0,1),minlod=.1) for s in (-1,1)]; k.beam((-.82,3.1,.05),(.82,3.1,.05),.26,.2,'block',minlod=.1); k.beam((-.85,.82,.08),(.85,.82,.08),.34,.18,'block',minlod=.1); k.anchor('relief',(0,1.9,.3),(0,0,1),panel=i+1); k.pop()
    if not k.lod:   # rope circle, benches, ladder stair into the dark
        k.lathe([(1.5,yf),(1.5,yf+.07),(1.15,yf+.07),(1.15,yf)],22,'block',smooth=False); a=np.linspace(0,7*np.pi,30); k.tube(np.stack([(.34-.05*a/a[-1])*np.cos(a),yf+.03+a/a[-1]*.10,(.34-.05*a/a[-1])*np.sin(a)],1)+[.0,0,0],.028,'thatch',4,cap=False)
        for s in (-1,1): k.beam((s*(r-.45),yf+.46,-r+.6),(s*(r-.45),yf+.46,-.4),.4,.08,'planks'); [k.block((s*(r-.45),yf+.21,z),(.34,.42,.1),'timber',ch=.01) for z in (-r+.8,-.6)]
        k.beam((r-.5,yf,1.9),(r-.5,HI,-.9),.09,.2,'timber'); k.beam((r-1.25,yf,1.9),(r-1.25,HI,-.9),.09,.2,'timber'); [k.beam((r-1.25,yf+.35+i*.45,1.9-.14-i*.184),(r-.5,yf+.35+i*.45,1.9-.14-i*.184),.22,.05,'planks',up=(0,1,0),ch=0) for i in range(14)]
    # --- the day-ring on the front
    k.push((0,10.4,H*1.0+.02)); R=1.9; a=np.linspace(0,2*np.pi,29 if not k.lod else 13); 
    k.lathe([(R+.36,0),(R+.36,.16),(R-.02,.16),(R-.02,.0)],28,'block',smooth=False,c=(0,0,0)) if False else None
    k.push((0,0,-.06),0,np.pi/2); k.lathe([(R+.35,-.1),(R+.35,.22),(R-.05,.22),(R-.05,.05),(0,.05)],28,'stone',smooth=False,g=.05); k.pop()
    k.tube(np.stack([R*.86*np.cos(a),R*.86*np.sin(a),np.full(len(a),.36)],1),.055,'bronze',7,cap=False,minlod=.01); k.lathe([(0,.62),(.12,.6),(.2,.5),(.24,.3),(.3,.05)],10,'bronze') if False else None
    k.push((0,0,.0),0,np.pi/2); k.lathe([(.34,.05),(.30,.22),(.16,.30),(.10,.52),(0,.54)],12,'bronze'); k.pop()
    for i in range(7): q=np.pi/2-(i-3)*2*np.pi/8.2; x,y=R*.86*np.cos(q),R*.86*np.sin(q); k.beam((x*.12,y*.12,.24),(x,y,.34),.05,.05,'iron',minlod=.04); k.bell((x,y-.50,.40),.40,seg=10,band=False,crown=True,clapper=False) if not k.lod else None
    k.beam((-.25,-.38,.46),(.62,.98,.46),.09,.04,'iron',up=(0,0,1),taper=.4,minlod=.01); k.lathe([(0,-.07),(.10,0),(0,.07)],8,'bronze',c=(-.25,-.38,.46)); k.pop()
    # weight chains of the day-ring and the slot with its gear
    for s in (-1,1): k.tube([(s*2.9,13.1,H*.90+.32),(s*2.9,8.0+s*1.2,H*.95+.32)],.022,'iron',5); k.lathe([(0,0),(.17,.02),(.17,.62),(.05,.72)],9,'iron',c=(s*2.9,7.4+s*1.2,H*.955+.32)); k.beam((s*2.9,13.2,H*.86),(s*2.9,13.2,H*.86+.62),.16,.2,'timber')
    k.beam((-2.9,13.35,H*.86+.4),(2.9,13.35,H*.86+.4),.13,.13,'iron',minlod=.05)
    for gx,gr,nt in ((-1.05,.75,14),(.42,.62,12)):
        k.push((gx,13.05,H*.86+.42),0,np.pi/2); 
        if not k.lod: k.lathe([(gr,-.06),(gr,.06),(gr*.78,.06),(gr*.78,-.06)],nt,'bronze',smooth=False); [k.block(((gr+.05)*np.cos(q),0,(gr+.05)*np.sin(q)),(.12,.11,.09),'bronze',yaw=-q,ch=0,skip='') for q in np.arange(nt)*2*np.pi/nt]; [k.beam((-gr*.8*np.cos(q),0,-gr*.8*np.sin(q)),(gr*.8*np.cos(q),0,gr*.8*np.sin(q)),.07,.07,'bronze',ch=0) for q in np.arange(3)*np.pi/3]
        k.pop()
    # --- belfry
    k.deform=None if False else taper; f=1.0; P=1.45; W=S0; y0=YB
    k.quad('planks',[(-H-1.0,y0+.02,H+1.0),(H+1.0,y0+.02,H+1.0),(H+1.0,y0+.02,-H-1.0),(-H-1.0,y0+.02,-H-1.0)],n=(0,1,0),aoff=.4); 
    aw,ah=S0-2*P,YE-YB-1.0
    for i in range(4):
        k.push((0,y0,0),i*np.pi/2); arch_wall(k,S0,YE-YB,aw,ah,H,'block',y0=0,pointed=.05,seg=12); k.push((0,0,0),np.pi); arch_wall(k,S0-2.2,YE-YB,aw,ah,-H+1.1,'block',y0=0,pointed=.05,seg=12); k.pop(); vault(k,aw,ah,H-1.1,H,'stone',pointed=.05,seg=12); k.arch((0,0,H),aw,ah,.4,n=17,vs=.42,pointed=.05,proj=.10,jamb=False)
        for s in (-1,1): k.block((s*(H-P/2),ah*.44,H-.45),(P+.16,.3,1.2),'block',ch=.05); k.block((s*(H-P/2),.2,H-.45),(P+.2,.5,1.3),'block',ch=.06)
        # gallery
        n=6; g=H+.95
        for q in range(n+1): x=-g+2*g*q/n; k.beam((x,.02,g),(x,1.15,g),.13,.13,'timber',up=(0,0,1),minlod=.1); 
        for y in (.55,1.12): k.beam((-g-.1,y,g),(g+.1,y,g),.11,.13,'timber',minlod=.1)
        k.beam((-g-.15,-.08,g-.02),(g+.15,-.08,g-.02),.16,.24,'timber'); [k.beam((x,-.12,H-.2),(x,-.12,g+.05),.15,.2,'timber',minlod=.17) for x in np.linspace(-g+.6,g-.6,6)]; [k.beam((x,-1.15,H-.02),(x,-.22,g-.1),.14,.14,'timber',minlod=.17) for x in np.linspace(-g+1.0,g-1.0,4)]
        k.beam((-H-.1,YE-YB-.05,H+.05),(H+.1,YE-YB-.05,H+.05),.5,.42,'block',ch=.05)
        k.pop()
    # bell frame
    ya=YB+4.75; k.deform=None
    for x in (-2.55,2.55):
        for z in (-1.7,1.7): k.beam((x,y0,z),(x*1.0,ya-.1,z*.28),.32,.34,'timber',minlod=.1)
        k.beam((x,ya-.28,-1.1),(x,ya-.28,1.1),.36,.4,'timber',minlod=.1); k.beam((x,y0+.2,-2.2),(x,y0+.2,2.2),.38,.4,'timber',minlod=.1); k.block((x,ya-.02,0),(.34,.24,.44),'iron',ch=.03); k.beam((x,y0+2.1,-1.1),(x,y0+2.1,1.1),.24,.26,'timber',minlod=.1)
    for z in (-2.1,2.1): k.beam((-2.7,y0+.2,z),(2.7,y0+.2,z),.36,.38,'timber',minlod=.1)
    k.anchor('bell_pivot',(0,ya+.12,0),(0,0,1)); k.anchor('rope_top',(0,ya-3.0,0),(0,-1,0)); k.anchor('ring_spot',(0,yf,.9),(0,0,-1))
    k.quad('planks',[(-H+1.1,YE-.25,-H+1.1),(H-1.1,YE-.25,-H+1.1),(H-1.1,YE-.25,H-1.1),(-H+1.1,YE-.25,H-1.1)],n=(0,-1,0),aoff=.5)
    # --- spire: bell-cast skirt, then steep slates, crowned with the thin ring
    f=TAP(YB); k.deform=None; h1=1.35; o=.85; a0=H*f+o; a1=H*f*.80; y1=YE+h1; top=YE+h1+8.1
    for i in range(4):
        k.push((0,0,0),i*np.pi/2); c=(-1 if False else 1)
        k.slates((-a0,YE-.35,a0),(a0,YE-.35,a0),(-a1,y1,a1),(a1,y1,a1),exp=.42,cell=1.1,th=.12); k.slates((-a1,y1-.03,a1),(a1,y1-.03,a1),(-.10,top,.10),(.10,top,.10),exp=.52,cell=1.0,under=False)
        k.beam((a0+.02,YE-.32,a0+.02),(a1+.03,y1+.03,a1+.03),.2,.12,'stone',ch=.03,minlod=0,g=.3); k.beam((a1+.03,y1+.02,a1+.03),(.1,top+.05,.1),.18,.12,'stone',ch=.03,minlod=0,g=.3)
        if not k.lod: [k.beam((x,YE-.28,a0-1.1),(x,YE-.42,a0-.06),.13,.15,'timber') for x in np.linspace(-a0+.5,a0-.5,8)]
        # lucarne
        k.push((0,y1+1.3,a1*(1-1.3/8.1)-.12)); k.block((0,.42,.0),(.95,1.15,.7),'planks',ch=.0,skip='s',minlod=.2); k.quad('burnt',[(-.26,.05,.36),(.26,.05,.36),(.26,.85,.36),(-.26,.85,.36)],n=(0,0,1),ao=.3); k.slates((-.62,.86,.55),(-.62,.86,-.8),(0,1.75,.5),(0,1.75,-1.1),exp=.36,cell=.7,under=False); k.slates((.62,.86,.55),(.62,.86,-.8),(0,1.75,.5),(0,1.75,-1.1),exp=.36,cell=.7,under=False); k.tri('planks',[(-.5,.98,.355),(.5,.98,.355),(0,1.68,.355)]); k.pop(); k.pop()
    k.lathe([(.26,top-.35),(.24,top),(.12,top+.15),(.2,top+.4),(.08,top+.6),(.05,top+1.2)],10,'bronze'); q=np.linspace(-np.pi/2+.0,1.5*np.pi,21 if not k.lod else 9); k.tube(np.stack([.62*np.cos(q),top+1.85+.62*np.sin(q),0*q],1),.045,'bronze',7,cap=False,minlod=.01)
    # --- light, collision, floors
    k.anchor('light',(0,3.9,H+.5),(0,0,1)); k.anchor('light',(0,3.2,0),(0,1,0)); k.anchor('light',(0,YE-1.2,0),(0,1,0)); k.anchor('door',(0,0,H+.6),(0,0,1),width=dw,height=dh); [k.anchor('torch',(s*1.95,2.4,H+.45),(0,0,1)) for s in (-1,1)]
    for s in (-1,1): k.cbox((s*(H+dw/2)/2,3.2,H-T/2),(H-dw/2,6.4,T)); k.cbox((s*(H-T/2),3.2,0),(T,6.4,S0)); [k.cbox((s*(H-.42),6,z*(H-.42)),(1.6,12,1.6)) for z in (-1,1)]
    k.cbox((0,3.2,-H+T/2),(S0,6.4,T)); k.cbox((0,(dh+6.4)/2,H-T/2),(dw,6.4-dh,T)); k.cbox((0,(6.4+YB)/2+.3,0),(S0*.9,YB-6.4,S0*.9)); k.cbox((0,YE+4.5,0),(4.5,8,4.5)); [k.cbox((sx*(H-P/2)*f,(YB+YE)/2,sz*(H-P/2)*f),(P,YE-YB,P)) for sx in (-1,1) for sz in (-1,1)]
    k.floor((0,yf,.5),(2*r,2*r+T+1)); k.floor((0,YB+.02,0),(2*g*f,2*g*f)); k.floor((0,.08,H+.9),(3.4,1.0))
B=dict(warp=0.,ground=False,moss=.25)
ALL=[('grandmother_tower',tower,dict(seed=17,warp=.05,cull=2.4,aodist=3.2,note="bell, clapper and rope are separate nodes: put them at anchors bell_pivot and rope_top. Belfry is open: safe to fly past, not through"))]
BELLS=[('bell_grandmother',lambda k:big_bell(k),dict(B,seed=1,note='3 m bell with headstock, straps and rope wheel; origin on the axle, swing about x')),('bell_grandmother_clapper',lambda k:clapper(k),dict(B,seed=1,note='hang at bell_grandmother anchor clapper')),
 ('bell_big',lambda k:big_bell(k,2.6,axle=False,wheel=False),dict(B,seed=2,note='plain great bell for the other six; origin at the hanging point')),('bell_big_clapper',lambda k:clapper(k,2.6),dict(B,seed=2,note='hang at bell_big anchor clapper')),('bell_small',small_bell,dict(B,seed=3,note='0.9 m bell on a short beam; origin on the beam')),('bell_rope',lambda k:rope(k),dict(B,seed=4,lods=1,note='17.2 m rope with woollen grip, origin at the top'))]
if __name__=='__main__': emit('tolven_tower',ALL); emit('bells',BELLS)
