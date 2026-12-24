"""Tolven: four crooked, jettied slate houses. Each also burnt."""
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../lib'))
from out import *; from parts import *
def ground(k,W,D,h,front=(),right=(),back=(),left=(),mat='stone',th=.42,bump=.035,q=True,qmat='block',burnt=False):
    """four masonry faces; holes are (x0,y0,x1,y1) from the middle of each face"""
    for c,yaw,w,hs in (((0,0,D/2),0,W,front),((W/2,0,0),np.pi/2,D,right),((0,0,-D/2),np.pi,W,back),((-W/2,0,0),-np.pi/2,D,left)):
        with face(k,c,yaw): k.wall((-w/2,0),(w/2,0),-.4,h,mat,th=th,holes=[(a+w/2,b+.4,c_+w/2,d+.4) for a,b,c_,d in hs],bump=bump,top=burnt,back=burnt,toprag=(.28 if burnt else 0),cell=1.25)
    if q:
        for sx in (-1,1):
            quoins(k,sx*W/2,D/2,-.1,h,sx,1,qmat); 
            if k.lod==0: quoins(k,sx*W/2,-D/2,-.1,h,sx,-1,qmat,h=.62,w=.5,d=.36)
            else: quoins(k,sx*W/2,-D/2,-.1,h,sx,-1,qmat)
def win(k,x,y,w,h,z=0,burnt=False,**q):
    if burnt: 
        for sg in (-1,1): k.beam((x+sg*w/2,y-h/2,z-.06),(x+sg*w/2,y+h/2,z-.06),.11,.14,'burnt',up=(0,0,1),minlod=.3)
        k.beam((x-w/2-.1,y+h/2,z-.06),(x+w/2+.1,y+h/2,z-.06),.14,.12,'burnt',minlod=.3)
    else: k.window((x,y,z),w,h,**q)
def burnt_roof(k,L,S,y,pitch,seed=0,keep=.6,ridge=True,coll=.4):
    """what is left of a roof: charred rafter pairs, some snapped, a sagging ridge pole"""
    t=np.tan(pitch);yr=y+S/2*t; n=int(L/.95)
    for i in range(n+1):
        x=-L/2+.1+(L-.2)*i/n
        for sg in (1,-1):
            r=k.r.uniform(); a=V(x+k.r.uniform(-.05,.05),y-.1,sg*(S/2+.15)); b=V(x+k.r.uniform(-.1,.1),yr-.05,0)
            if r<keep: k.beam(a,b,.15,.17,'burnt',taper=.8,minlod=.1,bow=-.06)
            elif r<keep+.25: k.beam(a,a+(b-a)*k.r.uniform(.25,.6),.15,.17,'burnt',taper=.45,minlod=.1)
            elif r<keep+.36: k.beam(a+V(0,-.1,0),V(x+k.r.uniform(-1,1),.5,-sg*S*k.r.uniform(0,.25)),.15,.17,'burnt',taper=.7,minlod=.1)
    if ridge: k.beam((-L/2-.2,yr,0),(L*.12,yr-.25,.05),.2,.24,'burnt',minlod=.1); k.beam((L*.10,yr-.35,.1),(L*.42,y*.35,S*.2),.2,.24,'burnt',minlod=.1)
def surviving(seed,frac=.3):
    n=np.random.default_rng(seed); c=n.uniform(0,1,(3,3))
    def f(u,v,s):   # True = hole
        a=.5+.5*np.sin(u*7+seed+s)+.35*np.sin(v*5+u*3+seed*2); return not (a>1.0-frac*.6 and v<.55)
    return f
def col_house(k,W,D,H,**q): k.cbox((0,H/2,0),(W,H,D),**q)
def col_shell(k,W,D,H,door=None,th=.45):
    """burnt houses can be walked into"""
    if door: 
        x,w=door; a=x-w/2+W/2; b=W/2-(x+w/2); k.cbox((-W/2+a/2,H/2,D/2-th/2),(a,H,th)); k.cbox((W/2-b/2,H/2,D/2-th/2),(b,H,th))
    else: k.cbox((0,H/2,D/2-th/2),(W,H,th))
    k.cbox((0,H/2,-D/2+th/2),(W,H,th)); [k.cbox((s*(W/2-th/2),H/2,0),(th,H,D)) for s in (-1,1)]
def house_a(k):
    """two storeys and an attic, gable to the street, jettied"""
    W,D,h1,h2,J=6.2,8.6,2.75,2.55,.55; bz=k.burnt; dx=-1.35
    ground(k,W,D,h1+(0 if bz else .2),front=[(dx-.62,0,dx+.62,2.2),(.55,1.0,2.25,2.05)],right=[(-2.6,1.05,-1.6,2.0),(1.2,1.05,2.2,2.0)],left=[(-.5,1.05,.5,2.0)],back=[(.4,1.05,1.4,2.0)],burnt=bz)
    F=D/2
    if not bz:
        k.door((dx,0,F-.20),1.24,2.12,frame=False); k.arch((dx,0,F),1.24,2.2,.34,n=7,vs=.27,pointed=.0,proj=.05)
        win(k,1.4,1.52,1.7,1.05,z=F,mull=(3,1),frame=.11); 
        for s,xs in ((1,(-2.1,1.7)),):
            with face(k,(W/2,0,0),np.pi/2): [win(k,x,1.52,1.0,.95,mull=(1,1)) for x in xs]
        with face(k,(-W/2,0,0),-np.pi/2): win(k,0,1.52,1.0,.95)
        with face(k,(0,0,-D/2),np.pi): win(k,.9,1.52,1.0,.95)
        k.block((dx,.09,F+.38),(1.7,.2,.75),'block',ch=.04); k.block((dx+.1,.0,F+.95),(1.3,.16,.55),'stone',yaw=.06,ch=.04)
        house_bell(k,(dx+1.05,2.25,F+.04))
    y2=h1+.16; W2,D2=W+.30,D+J; zc=J/2; F2=zc+D2/2
    with face(k,(0,0,F),0): jetty(k,W,J,y2) if not bz else None
    if bz: 
        with face(k,(0,0,F),0): jetty(k,W,J,y2,corb=False)
    hs=[(-1.0,.95,1.0,2.02)]
    ms=.45 if bz else 0
    with face(k,(0,y2,F2),0): framed(k,W2,h2,[(-2.1,.95,-.75,2.0),(.75,.95,2.1,2.0)],braces='ends',missing=ms); [win(k,x,1.475,1.35,1.05,z=.03,burnt=bz,mull=(2,1)) for x in (-1.42,1.42)]
    with face(k,(W2/2,y2,zc),np.pi/2): framed(k,D2,h2,[(-.6,1.0,.6,1.95)],gap=1.3,missing=ms); win(k,0,1.475,1.2,.95,z=.03,burnt=bz)
    with face(k,(-W2/2,y2,zc),-np.pi/2): framed(k,D2,h2,[(1.3,1.0,2.4,1.95)],gap=1.3,missing=ms); win(k,1.85,1.475,1.1,.95,z=.03,burnt=bz)
    with face(k,(0,y2,-D/2),np.pi): framed(k,W2,h2,[],gap=1.3,missing=ms)
    corner_posts(k,W2,D2,y2,y2+h2,zc)
    p=np.radians(52); y3=y2+h2; H=W2/2*np.tan(p)
    if not bz:
        with face(k,(0,y3,F2),0): gable_frame(k,W2,H,(0,1.35,.95,1.05)); win(k,0,1.35,.95,1.05,z=.03)
        with face(k,(0,y3,-D/2),np.pi): gable_frame(k,W2,H)
        with k.push((0,0,zc),np.pi/2): roof(k,D2,W2,y3,p,oe=.42,og=.5,sag=.16)
        chimney(k,(1.75,-1.9),.95,.8,y3+.2,y3+H+.9,lean=-.04)
        col_house(k,W2,D2,y3); k.anchor('light',(dx+1.05,2.0,F+.5),(0,1,0))
    else:
        with face(k,(0,y3,F2),0): stud(k,(-W2/2,.1),(W2*.3,.1),.2,.2,ends=True)
        with k.push((0,0,zc),np.pi/2): burnt_roof(k,D2,W2,y3,p)
        chimney(k,(1.75,-1.9),.95,.8,0,y3+H*.8,lean=-.06,smoke=False); mound(k,W-.9,D-.9,.8); debris(k,W-1,D-1,14,h=.8)
        k.push((dx-.2,0,F-.1),.5); k.beam((-.4,.03,.9),(.5,.09,2.4),1.1,.08,'burnt',up=(0,1,0)); k.pop(); col_shell(k,W,D,h1,(dx,1.24)); k.anchor('ember',(.5,.7,0),(0,1,0)); k.anchor('smoke',(-.6,1.2,-1),(0,1,0))
def post_box(k,sx,W,D,y0,y1,z0=0): pass
def house_b(k):
    """three narrow storeys, two jetties, a shop counter below and a hoist beam above"""
    W,D,h1,h2,h3=5.0,7.4,2.7,2.45,2.35; bz=k.burnt; F=D/2; dx=1.45; ms=.5 if bz else 0
    ground(k,W,D,h1+(0 if bz else .2),front=[(dx-.55,0,dx+.55,2.1),(-2.0,.95,.35,2.15)],right=[(-1.6,1.1,-.7,1.95)],back=[(-.5,1.1,.5,2.0)],burnt=bz)
    if not bz:
        k.door((dx,0,F-.18),1.1,2.0,frame=True); k.block((dx,.07,F+.3),(1.5,.17,.6),'block',ch=.04)
        # shop front: one pane, a let-down counter on chains, a slate awning
        win(k,-.82,1.55,2.35,1.2,z=F,mull=(2,0),shutters=False,frame=.12,depth=.22)
        k.beam((-2.0,.93,F+.33),(.35,.93,F+.33),.62,.07,'planks',ch=.012,rotuv=False); [k.beam((x,.62,F+.02),(x,.90,F+.52),.07,.07,'timber',minlod=.2) for x in (-1.7,.05)]; [k.chain((x,.97,F+.6),(x,1.7,F+.06),.03) for x in (-1.95,.3)]
        k.slates((-2.15,2.12,F+.62),(.5,2.12,F+.62),(-2.15,2.52,F+.02),(.5,2.52,F+.02),exp=.36,cell=.7); [k.beam((x,1.95,F+.02),(x,2.16,F+.55),.08,.08,'timber',minlod=.2) for x in (-2.0,-.8,.38)]
        with face(k,(W/2,0,0),np.pi/2): win(k,-1.15,1.52,.9,.85)
        with face(k,(0,0,-D/2),np.pi): win(k,0,1.55,1.0,.9)
        house_bell(k,(dx-.86,2.2,F+.03),size=.2)
    y2=h1+.16; W2,D2=W+.26,D+.5; zc=.25; F2=zc+D2/2
    with face(k,(0,0,F),0): jetty(k,W,.5,y2,corb=not bz)
    with face(k,(0,y2,F2),0): framed(k,W2,h2,[(-1.0,.9,1.0,1.95)],braces='both',missing=ms); win(k,0,1.425,2.0,1.05,z=.03,burnt=bz,mull=(2,0))
    with face(k,(W2/2,y2,zc),np.pi/2): framed(k,D2,h2,[(-2.2,1.0,-1.2,1.9)],gap=1.35,missing=ms); win(k,-1.7,1.45,1.0,.9,z=.03,burnt=bz)
    with face(k,(-W2/2,y2,zc),-np.pi/2): framed(k,D2,h2,[],gap=1.35,missing=ms)
    with face(k,(0,y2,-D/2),np.pi): framed(k,W2,h2,[],gap=1.3,missing=ms)
    corner_posts(k,W2,D2,y2,y2+h2,zc); y3=y2+h2+.02; W3,D3=W2+.22,D2+.45; zc3=zc+.225; F3=zc3+D3/2; p=np.radians(57); H=W3/2*np.tan(p)
    if bz:
        with k.push((0,0,zc),np.pi/2): 
            for i in range(5): k.beam((-D2/2+.3+i*1.7,y3,-W2/2),(-D2/2+.3+i*1.7,y3-(.0 if i%2 else 1.3),W2/2),.2,.2,'burnt')
        with k.push((0,0,zc),np.pi/2): burnt_roof(k,D2,W2,y3,p,keep=.35)
        chimney(k,(-1.55,-1.6),.8,.75,0,y3+H*.75,lean=.05,smoke=False); mound(k,W-.9,D-.9,.9); debris(k,W-1,D-1,16,h=.9); col_shell(k,W,D,h1,(dx,1.1)); k.anchor('ember',(-.4,.8,0),(0,1,0)); k.anchor('smoke',(0,1.2,-1),(0,1,0)); return
    with face(k,(0,y2+h2,F2-.02),0): jetty(k,W2,.45,.03,corb=False)
    with face(k,(0,y3,F3),0): framed(k,W3,h3,[(-1.75,.9,-.65,1.85),(.65,.9,1.75,1.85)],braces='ends'); [win(k,x,1.375,1.1,.95,z=.03) for x in (-1.2,1.2)]
    with face(k,(W3/2,y3,zc3),np.pi/2): framed(k,D3,h3,[],gap=1.35)
    with face(k,(-W3/2,y3,zc3),-np.pi/2): framed(k,D3,h3,[(-.5,1.0,.5,1.85)],gap=1.35); win(k,0,1.425,1.0,.85,z=.03)
    with face(k,(0,y3,-D/2),np.pi): framed(k,W3,h3,[],gap=1.3)
    corner_posts(k,W3,D3,y3,y3+h3,zc3); y4=y3+h3; H=W3/2*np.tan(p)
    with face(k,(0,y4,F3),0):
        gable_frame(k,W3,H,(0,1.25,.95,1.3)); k.door((0,.62,-.02),.9,1.25,frame=False,anchor=None,iron=False)
        k.beam((0,2.35,-.2),(0,2.42,1.25),.17,.2,'timber'); k.lathe([(.03,0),(.12,.02),(.12,.06),(.03,.08)],8,'timber',c=(0,2.16,1.08)) if not k.lod else None; k.rope([(0,2.2,1.1),(0,1.2,1.1),(.02,.3,1.1)],.016)
        if not k.lod: k.tube([(0,.3,1.1),(.02,.18,1.1),(.07,.12,1.1),(.06,.03,1.1),(-.02,.02,1.1)],.014,'iron',5)
    with face(k,(0,y4,-D/2),np.pi): gable_frame(k,W3,H)
    with k.push((0,0,zc3),np.pi/2): roof(k,D3,W3,y4,p,oe=.36,og=.45,sag=.12)
    chimney(k,(-1.5,-1.4),.8,.75,y4+.4,y4+H+.8,lean=.05); col_house(k,W3,D3,y4)
def dormer(k,x,z,y,w,h,pitch,back,burnt=False):
    """small roofed window sitting on a slope, facing +z"""
    k.push((x,y,z)); 
    with face(k,(0,0,0),0): framed(k,w,h,[(-w*.30,.28,w*.30,h-.22)],gap=2,braces='none',rail=False,tw=.13); win(k,0,(h+.06)/2,w*.6,h-.5,z=.03,shutters=False,frame=.07)
    for s in (-1,1): k.quad('planks',[(s*w/2,0,0),(s*w/2,0,-back),(s*w/2,h,-back),(s*w/2,h,0)][::s],n=(s,0,0),rotuv=True)
    gable=w/2*np.tan(pitch)
    with face(k,(0,h,0),0): k.tri('plaster',[(-w/2,0,0),(w/2,0,0),(0,gable,0)])
    with k.push((0,0,-back/2),np.pi/2): roof(k,back,w,h,pitch,oe=.22,og=.0,sag=.02,ends=(1,0),tails=False,purl=False,exp=.36,cell=.8,roofup=.0)
    with k.push((0,0,-back/2),np.pi/2): pass
    k.pop()
def house_c(k):
    """long low cottage, eaves to the street, one dormer, chimney up the gable"""
    W,D,h1=9.2,6.0,2.45; bz=k.burnt; F=D/2; dx=-.6; p=np.radians(50); ms=.45 if bz else 0; ph=.95
    # stone to the sills, framing above
    ground(k,W,D,ph,front=[(dx-.6,0,dx+.6,ph)],burnt=False)
    with face(k,(0,ph,F-.02),0): framed(k,W-.1,h1-ph,[(dx-.6,0,dx+.6,h1-ph-.2),(-3.7,.2,-2.3,1.2),(1.3,.2,2.7,1.2)],gap=1.2,rail=False,braces='ends',missing=ms); [win(k,x,.70,1.4,1.0,z=.03,burnt=bz,mull=(2,0)) for x in (-3.0,2.0)]
    with face(k,(0,ph,-F+.02),np.pi): framed(k,W-.1,h1-ph,[(1.0,.3,2.1,1.15)],gap=1.35,rail=False,missing=ms); win(k,1.55,.725,1.1,.85,z=.03,burnt=bz)
    for sg in (1,-1):
        with face(k,(sg*(W/2-.02),ph,0),sg*np.pi/2): framed(k,D-.1,h1-ph,[] if sg<0 else [(-.6,.25,.6,1.15)],gap=1.2,rail=False,missing=ms); (win(k,0,.7,1.2,.9,z=.03,burnt=bz) if sg>0 else None)
    corner_posts(k,W-.04,D-.04,ph,h1); H=D/2*np.tan(p)
    if bz:
        burnt_roof(k,W-.2,D,h1,p,keep=.5); chimney(k,(-W/2-.3,.3),1.25,.9,-.3,h1+H+.8,lean=.03,smoke=False); mound(k,W-.9,D-.9,.7); debris(k,W-1.2,D-1,16,h=.7); col_shell(k,W,D,h1,(dx,1.2)); k.anchor('ember',(1.5,.6,0),(0,1,0)); k.anchor('smoke',(1.5,1.,0),(0,1,0)); return
    k.door((dx,0,F-.12),1.2,h1-.28,frame=True); k.block((dx,.05,F+.42),(1.7,.16,.7),'stone',ch=.04); house_bell(k,(dx+.98,2.05,F+.05),size=.2)
    for sg in (1,-1):
        with face(k,(sg*(W/2-.02),h1,0),sg*np.pi/2): gable_frame(k,D-.1,H,(0,1.25,.8,.9)); win(k,0,1.25,.8,.9,z=.03)
    roof(k,W,D,h1,p,oe=.55,og=.42,sag=.24); t=np.tan(p)
    dormer(k,2.1,F-.55,h1+.62,1.7,1.3,np.radians(48),2.5)
    # chimney breast climbing the gable, stepped
    x=-W/2-.30; k.beam((x,-.3,.3),(x,1.7,.3),1.9,.72,'stone',up=(1,0,0),ch=.04,skip='s',minlod=0); k.beam((x+.03,1.7,.3),(x+.05,2.2,.3),1.6,.66,'stone',up=(1,0,0),ch=.04,taper=.8,minlod=0); chimney(k,(x+.06,.3),.64,1.2,2.1,h1+H+1.0,lean=.05)
    if not k.lod:   # firewood under the eave, a bench by the door
        for r in range(4):
            for i in range(9-r%2): k.beam((3.15+i*.155+(r%2)*.08,.10+r*.135,F+.04),(3.15+i*.155+(r%2)*.08,.10+r*.135,F+.40),.145,.135,'timber',ch=0,jit=.012,skip='sb' if r else 's')
        k.beam((-2.5,.45,F+.32),(-4.1,.45,F+.32),.36,.07,'planks',ch=.012); [k.block((x,.21,F+.32),(.1,.42,.3),'timber',ch=0) for x in (-2.7,-3.9)]
    col_house(k,W,D,h1); k.cbox((x,1.2,.3),(.8,2.4,1.9))
def clad(k,w,h,holes=(),z=0,mat='planks',missing=0):
    """upright boards with cover strips"""
    hs=[(a+w/2,b,c+w/2,d) for a,b,c,d in holes]; bz=getattr(k,'burnt',False); mat='burnt' if bz else mat; r=k.r
    if bz:
        x=-w/2
        while x<w/2-.1:
            b=r.uniform(.2,.3)
            if r.uniform()>missing and not any(q[0]-.05<x+b/2<q[2]+.05 for q in holes): k.beam((x+b/2,0,z),(x+b/2+r.uniform(-.05,.05),h*r.choice([1,1,.6,.4]),z),b,.04,mat,up=(0,0,1),ch=0,minlod=.18)
            x+=b
        return
    k.wall((-w/2,z),(w/2,z),0,h,mat,th=.1,holes=hs,cell=2.,bump=.006)
    if k.lod: return
    x=-w/2+.2
    while x<w/2-.1:
        if any(q[0]-.05<x<q[2]+.05 for q in holes):
            for q in holes:
                if q[0]-.05<x<q[2]+.05 : k.beam((x,0,z+.018),(x,q[1],z+.018),.055,.03,mat,up=(0,0,1),ch=0,skip='bse') if q[1]>.2 else None; k.beam((x,q[3],z+.018),(x,h,z+.018),.055,.03,mat,up=(0,0,1),ch=0,skip='bse') if h-q[3]>.1 else None
        else: k.beam((x,0,z+.018),(x+r.uniform(-.01,.01),h,z+.018),.055,.03,mat,up=(0,0,1),ch=0,skip='bse')
        x+=r.uniform(.34,.42)
def house_d(k):
    """weaver's house: stone below, boarded loft above, stair and gallery outside"""
    W,D,h1,h2=7.0,6.4,2.7,2.3; bz=k.burnt; F=D/2; p=np.radians(48); ms=.5 if bz else 0; dx=1.7
    ground(k,W,D,h1+(0 if bz else .18),front=[(dx-.62,0,dx+.62,2.15),(-2.4,1.0,-1.0,2.05)],left=[(-.6,1.05,.6,2.0)],back=[(-.5,1.05,.6,2.0)],right=[],burnt=bz)
    y2=h1+.14; W2,D2=W+.2,D+.2
    dd=-1.9; hf=[(dd-.5,.02,dd+.5,1.95),(.1,.85,1.3,1.75),(2.0,.85,3.0,1.75)]
    with face(k,(0,y2,D2/2),0): clad(k,W2,h2,hf,missing=ms); [win(k,x,1.3,w,.9,z=.02,burnt=bz,**({} if bz else dict(depth=.09))) for x,w in ((.7,1.2),(2.5,1.0))]
    for sg in (1,-1):
        with face(k,(sg*W2/2,y2,0),sg*np.pi/2): clad(k,D2,h2,[(-.55,.9,.55,1.75)],missing=ms); win(k,0,1.325,1.1,.85,z=.02,burnt=bz,**({} if bz else dict(depth=.09)))
    with face(k,(0,y2,-D2/2),np.pi): clad(k,W2,h2,[],missing=ms)
    corner_posts(k,W2,D2,y2,y2+h2); y3=y2+h2; H=D2/2*np.tan(p); m=TB(k)
    for z in (-D2/2,D2/2): k.beam((-W2/2-.1,y2-.02,z),(W2/2+.1,y2-.02,z),.26,.24,m); k.beam((-W2/2-.1,y3,z),(W2/2+.1,y3,z),.24,.22,m)
    for x in (-W2/2,W2/2): k.beam((x,y2-.02,-D2/2),(x,y2-.02,D2/2),.24,.24,m,ends=False)
    if bz:
        burnt_roof(k,W2,D2,y3,p,keep=.45); mound(k,W-.9,D-.9,.8); debris(k,W-1,D-1,16,h=.8); col_shell(k,W,D,h1,(dx,1.24)); chimney(k,(2.2,-1.3),.95,.85,0,y3+H*.9,lean=-.05,smoke=False)
        for x in (-3.4,-1.7,0.1): k.beam((x,-.1,F+1.35),(x+k.r.uniform(-.15,.15),y2*k.r.uniform(.5,1.),F+1.35),.17,.17,'burnt')
        k.beam((-3.4,y2-.1,F+1.35),(-1.2,1.2,F+1.5),.17,.17,'burnt'); k.anchor('ember',(0,.8,0),(0,1,0)); k.anchor('smoke',(0,1.1,0),(0,1,0)); return
    k.door((dx,0,F-.2),1.24,2.05,frame=False); k.arch((dx,0,F),1.24,2.15,.34,n=7,vs=.26,pointed=0,proj=.05); k.block((dx,.06,F+.4),(1.7,.16,.7),'block',ch=.04); win(k,-1.7,1.525,1.4,1.05,z=F,mull=(2,0)); house_bell(k,(dx-1.02,2.2,F+.05),size=.22)
    with face(k,(-W/2,0,0),-np.pi/2): win(k,0,1.525,1.2,.95)
    with face(k,(0,0,-D/2),np.pi): win(k,.05,1.525,1.1,.95)
    k.push((dd,y2,D2/2+.02)); k.door((0,.03,-.06),1.0,1.9,frame=True,anchor='door_upper'); k.pop()
    # gallery and stair along the front
    gz=F+.75; gd=1.3; gx0,gx1=-3.6,-.9; [k.beam((x,y2-.06,F+.05),(x,y2-.06,F+gd+.1),.15,.17,'timber') for x in np.linspace(gx0+.1,gx1-.1,4)]; n=6 if not k.lod else 1
    for i in range(n): zz=F+.12+gd*(i+.5)/n; k.beam((gx0,y2+.05,zz),(gx1,y2+.05,zz),gd/n-.015,.05,'planks',ch=.0,minlod=0,rotuv=False)
    for x in (gx0+.08,gx1-.08): k.beam((x,-.1,F+gd),(x,y2-.1,F+gd),.17,.17,'timber'); k.beam((x,y2,F+gd),(x,y3+.12,F+gd),.14,.14,'timber',minlod=.1); k.beam((x,y2-.75,F+gd),(x+(.55 if x<-2 else -.55),y2-.12,F+gd),.11,.11,'timber')
    k.beam((gx0,y3+.1,F+gd),(gx1,y3+.1,F+gd),.16,.16,'timber'); 
    ns=11; rise=(y2+.07)/ns; run=.25; xs=gx1
    for i in range(ns-1):
        if k.lod and i%2: continue
        y=(i+1)*rise; x=xs+(ns-1-i)*run-.05; k.beam((x,y-.03,F+.2),(x,y-.03,F+gd-.03),run+.05,.055,'planks',ch=0,minlod=0)
    for z in (F+.18,F+gd-.03): k.beam((xs+ns*run-.1,.03,z),(xs-.02,y2-.05,z),.08,.26,'timber',ch=.012,minlod=.2)
    k.ramp((xs+ns*run,0,F+.7),(xs,y2+.07,F+.7),1.1); k.floor(((gx0+gx1)/2,y2+.075,F+.12+gd/2),(gx1-gx0,gd))
    for yy in (.55,1.0): k.beam((gx0+.05,y2+yy,F+gd),(gx1-.05,y2+yy,F+gd),.07,.09,'timber',minlod=.2) if yy<.9 else k.beam((gx0+.05,y2+yy,F+gd),(gx1-.05,y2+yy,F+gd),.09,.09,'timber',minlod=.05); k.beam((gx0+.08,y2+yy,F+.1),(gx0+.08,y2+yy,F+gd),.07,.09,'timber',minlod=.2)
    k.beam((xs+ns*run-.15,1.0,F+gd),(xs,y2+1.0,F+gd),.08,.09,'timber',minlod=.05); k.beam((xs+ns*run-.15,0,F+gd),(xs+ns*run-.15,1.05,F+gd),.12,.12,'timber')
    for sg in (1,-1):
        with face(k,(sg*W2/2,y3,0),sg*np.pi/2): gable_frame(k,D2,H,(0,1.2,.7,.8) if sg>0 else None,infill='planks'); (win(k,0,1.2,.7,.8,z=.03) if sg>0 else None)
    roof(k,W2,D2,y3,p,oe=.5,og=.45,sag=.18); t=np.tan(p)
    # catslide over the gallery
    k.slates((gx0-.35,y3+.10,F+gd+.45),(gx1+.35,y3+.10,F+gd+.45),(gx0-.35,y3+.1+1.45*.62,F-.60),(gx1+.35,y3+.1+1.45*.62,F-.60),exp=.42,sag=.03)
    chimney(k,(2.1,-1.3),.95,.85,y3+.4,y3+H+.9,lean=-.04); col_house(k,W2,D2,y3); k.ccyl((gx0+.08,0,F+gd),.12,y2)
KW=dict(burnt=True,warp=.09)
ALL=[('tolven_house_a',house_a,dict(KW,seed=11,lean=(.006,.008),note='two storeys and attic, gable to the street, jettied')),('tolven_house_b',house_b,dict(KW,seed=5,lean=(-.012,.006),note='three narrow storeys, shop counter, hoist')),
 ('tolven_house_c',house_c,dict(KW,seed=8,lean=(.004,.004),note='long cottage, dormer, gable chimney')),('tolven_house_d',house_d,dict(KW,seed=21,lean=(.0,.008),note='weaver house with outside stair and gallery'))]
if __name__=='__main__': emit('tolven_houses',ALL)
