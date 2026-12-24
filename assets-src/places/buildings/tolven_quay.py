"""Tolven quay. Convention: y=0 is the WATER SURFACE, land is at -z, water at +z. Quay deck at +1.25 m."""
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../lib'))
from out import *; from parts import *; from tolven_houses import clad,win; from props import barrel,crate,lantern_glass
YD=1.25
def weed(k,L,z=0,y=.25):
    """weed and slime line drawn by the moss mask: a thin course of wet blocks"""
    pass
def quay(k,L=8.,steps=False):
    D=4.2; w0=-L/2; w1=L/2; sw=1.7
    segs=[(w0,w1)] if not steps else [(w0,-sw/2-.6),(sw/2+.6+1.2,w1)]
    if not steps:
        with face(k,(0,0,0),0): 
            n=5 if not k.lod else 1; hh=(YD+3.0)/7
            for r in range(7 if not k.lod else 1):
                h=(YD+3.0) if k.lod else hh; y=-3.0+h*(r+.5); 
                for i in range(n): off=(.5 if r%2 else 0)*L/n; x0=max(w0,w0+L/n*i-off); x1=min(w1,w0+L/n*(i+1)-off+ (off if i==n-1 else 0)); k.block(((x0+x1)/2,y,-.45),(x1-x0-.02,h-.02,.9),'block',ch=.05,jit=.03,skip='b',g=.75 if y<.5 else .2,minlod=0)
    else:
        for a,b in segs: k.block(((a+b)/2,(YD-3)/2,-.45),(b-a,YD+3,.9),'block',ch=.05,skip='b',g=.45)
        # steps run down along the quay face, sunk into it
        x0,x1=segs[0][1],segs[1][0]; ns=9; [k.block((x1-(x1-x0)*(i+.5)/ns,(YD-(i+1)*.21-3)/2,-.95),((x1-x0)/ns+.03,YD-(i+1)*.21+3,1.9),'block',ch=.03,skip='b',g=.2+.5*(i/ns),minlod=0) for i in range(ns)]
        k.wall((x0,-1.9),(x1,-1.9),-1.,YD,'block',cell=2.,g=.4); k.block((x0-.2,-.9,-.95),(.4,4.2,1.9),'block',ch=.04,g=.5); k.ramp((x0,YD-ns*.21,-.95),(x1,YD,-.95),1.8)
    m=7 if not k.lod else 1
    for a,b in segs: 
        q=max(1,int(m*(b-a)/L)); [k.block((a+(b-a)*(i+.5)/q,YD+.03,-.42),((b-a)/q-.02,.24,1.05),'block',ch=.05,jit=.015,g=.15,minlod=0) for i in range(q)]
        k.grid('cobble',[[(x,YD+.05-.03*(z<-3.9),z) for x in np.linspace(a,b,5)] for z in (-.9,-2.5,-D)],[[(x/2.2,z/2.2) for x in np.linspace(a,b,5)] for z in (-.9,-2.5,-D)],flip=False,g=.12)
    if steps: x0,x1=segs[0][1],segs[1][0]; k.grid('cobble',[[(x,YD+.05,z) for x in np.linspace(x0-.4,x1,3)] for z in (-1.9,-3,-D)],[[(x/2.2,z/2.2) for x in np.linspace(x0,x1,3)] for z in (-1.9,-3,-D)],g=.12)
    [k.quad('block',[(a,-3,-.12),(b,-3,-.12),(b,YD,-.12),(a,YD,-.12)],n=(0,0,1),ao=.2,g=.6) for a,b in segs if not k.lod]
    for x in ((-2.6,.2,3.0) if not steps else (-3.3,3.4)):
        k.beam((x,-2.6,.12),(x,YD-.05,.12),.24,.24,'timber',up=(0,0,1),g=.5,minlod=.1); 
        if not k.lod: a=np.linspace(0,2*np.pi,11); k.tube(np.stack([x+.75+.11*np.cos(a),YD-.55+.11*np.sin(a),np.full(11,.06)],1),.018,'iron',5,cap=False); k.block((x+.75,YD-.43,.03),(.09,.12,.08),'iron',ch=.01)
    for x in ((-1.4,2.2) if not steps else (-3.0,)):
        k.lathe([(.24,YD+.1),(.20,YD+.3),(.17,YD+.55),(.23,YD+.62),(.23,YD+.72),(.12,YD+.80)],9,'block',c=(x,0,-.55),cap=True,g=.15); k.ccyl((x,YD,-.55),.24,.8)
        if not k.lod: a=np.linspace(0,5*np.pi,22); k.tube(np.stack([x+.215*np.cos(a),YD+.34+.012*a,-.55+.215*np.sin(a)],1),.024,'thatch',4,cap=False)
    k.cbox((0,(YD-3)/2+.02,-D/2),(L,YD+3,D),climb=True) if not steps else [k.cbox(((a+b)/2,(YD-3)/2,-D/2),(b-a,YD+3,D),climb=True) for a,b in segs]
    k.floor((0,YD+.05,-D/2),(L,D)); k.anchor('mooring',(-1.4 if not steps else -3.,YD+.5,-.4),(0,0,1))
def pier(k,L=10.,W=2.7):
    """timber pier running out along +z"""
    y=.95
    for z in np.linspace(.3,L-.3,5):
        for s in (-1,1): t=k.r.uniform(.25,.75) if not k.lod else .5; k.tube([(s*(W/2-.12),-3.6,z),(s*(W/2-.1),y+(t if (z>L-1 or z<1 or s>0) else 0),z)],[.17,.15],'timber',7,g=.45,minlod=.05); 
        k.beam((-W/2-.1,y-.16,z),(W/2+.1,y-.16,z),.2,.24,'timber',minlod=.1); 
        if not k.lod: k.beam((-W/2+.1,-1.2,z),(W/2-.1,y-.3,z),.11,.14,'timber',g=.5)
    n=30 if not k.lod else 5
    for i in range(n): z=L*(i+.5)/n; k.beam((-W/2+k.r.uniform(-.06,.05),y+k.r.uniform(-.006,.01),z),(W/2+k.r.uniform(-.05,.06),y,z),L/n-.03,.055,'planks',ch=0,minlod=0) if k.lod or k.r.uniform()>.04 else None
    k.tube([(W/2-.05,y+.95,L-.35),(W/2-.05,y+1.35,L-.35)],.05,'timber',6); k.floor((0,y+.03,L/2),(W,L)); k.anchor('mooring',(-W/2,y+.2,L*.6),(-1,0,0)); k.anchor('light',(W/2-.05,y+1.6,L-.35),(0,1,0)); [k.ccyl((s*(W/2-.1),-3.6,z),.17,4.6) for s in (-1,1) for z in np.linspace(.3,L-.3,5)]
    k.push((W/2-.05,y+1.33,L-.35)); lantern_glass(k,.09,.2); k.pop()
def crane(k):
    """quay crane: post, jib and a hand winch, stands on the deck (y=0 deck level)"""
    k.block((0,.15,0),(1.5,.3,1.5),'block',ch=.06); k.beam((0,.2,0),(0,4.2,0),.36,.36,'timber',minlod=.1); [k.beam((sx*.62,.28,sz*.62),(sx*.1,1.7,sz*.1),.17,.17,'timber') for sx in (-1,1) for sz in (-1,1)]
    k.beam((0,3.9,-1.1),(0,5.2,3.3),.26,.28,'timber',taper=.75,minlod=.1); k.beam((0,2.2,.1),(0,4.62,1.9),.18,.2,'timber'); k.tube([(-.16,5.12,3.18),(.16,5.12,3.18)],.13,'timber',8); k.block((0,3.85,-1.05),(.7,.55,.6),'stone',ch=.06)
    k.tube([(-.5,1.25,-.38),(.5,1.25,-.38)],.12,'timber',8,minlod=.05); [k.beam((s*.42,.3,-.5),(s*.22,1.5,-.24),.12,.12,'timber') for s in (-1,1)]
    if not k.lod: [k.beam((s*.52,1.25-.4*np.cos(a),-.38-.4*np.sin(a)),(s*.52,1.25+.4*np.cos(a),-.38+.4*np.sin(a)),.045,.05,'timber',ch=0) for s in (-1,1) for a in (0,np.pi/2)]; a=np.linspace(0,12*np.pi,37); k.tube(np.stack([-.2+.4*a/a[-1],1.25+.14*np.cos(a),-.38+.14*np.sin(a)],1),.022,'thatch',3,cap=False)
    k.rope([(0,1.36,-.3),(0,5.24,3.08)],.022); k.rope([(0,5.0,3.3),(0,2.1,3.3)],.022,minlod=.01); k.tube([(0,2.12,3.3),(0,2.0,3.3),(.08,1.9,3.3),(.06,1.8,3.3),(-.03,1.79,3.3)],.024,'iron',5); k.push((0,.92,3.3)); crate(k,.7,.55); k.pop(); [k.rope([(0,1.8,3.3),(s*.33,1.47,3.3+t*.33)],.012) for s in (-1,1) for t in (-1,1)]
    k.col=[]; k.ccyl((0,0,0),.75,4.2); k.anchor('hook',(0,1.8,3.3),(0,-1,0))
def boat_shed(k):
    """slipway shed, open to the lake, y=0 at the sill (place ~0.3 m above water)"""
    W,D,h=5.4,8.0,2.5; m='timber'
    for x in (-W/2,W/2):
        for z in np.linspace(-D/2,D/2,4): k.beam((x,-1.2,z),(x,h,z),.24,.24,m,minlod=.1); 
        k.beam((x,h,-D/2-.2),(x,h,D/2+.2),.24,.26,m); k.beam((x,.05,-D/2),(x,.05,D/2),.24,.26,m)
    for sg in (1,-1):
        with face(k,(sg*W/2,.1,0),sg*np.pi/2): clad(k,D,h-.1,[(-1.0,1.1,.0,1.8)] if sg>0 else [],z=-.02); 
        k.quad('planks',[(sg*(W/2-.14),.1,-D/2*sg),(sg*(W/2-.14),.1,D/2*sg),(sg*(W/2-.14),h,D/2*sg),(sg*(W/2-.14),h,-D/2*sg)],n=(-sg,0,0),rotuv=True)
    with face(k,(0,.1,-D/2),np.pi): clad(k,W,h-.1,[(-.55,0,.55,2.0)]); k.door((0,0,-.04),1.05,1.95,frame=False)
    k.quad('planks',[(-W/2,.1,-D/2+.13),(W/2,.1,-D/2+.13),(W/2,h,-D/2+.13),(-W/2,h,-D/2+.13)],n=(0,0,1),rotuv=True)
    p=np.radians(46); H=W/2*np.tan(p); 
    for z in (-D/2,0,D/2): k.beam((-W/2,h,z),(W/2,h,z),.2,.22,m)
    with face(k,(0,h,-D/2),np.pi): gable_frame(k,W,H,infill='planks')
    with face(k,(0,h,D/2),0): gable_frame(k,W,H,(0,1.2,.8,.8),infill='planks'); k.quad('burnt',[(-.4,.8,-.05),(.4,.8,-.05),(.4,1.6,-.05),(-.4,1.6,-.05)],ao=.3)
    k.push((0,0,0),np.pi/2); roof(k,D,W,h,p,oe=.45,og=.5,sag=.2); k.pop(); 
    n=16 if not k.lod else 2; [k.beam((-W/2+.2,.0-.0*i,-D/2+D*(i+.5)/n),(W/2-.2,.0,-D/2+D*(i+.5)/n),D/n-.03,.07,'planks',ch=0,minlod=0) for i in range(n)]
    for i in range(5 if not k.lod else 0): k.tube([(-1.2,-.05-.16*i,D/2+.35+i*.75),(1.2,-.05-.16*i,D/2+.35+i*.75)],.1,'timber',6,g=.5)
    [k.beam((x,-.1,D/2),(x,-1.0,D/2+3.8),.16,.2,m,g=.4) for x in (-1.,1.)]
    [k.tube([(-W/2+.3,1.9,-2.8+i*.0),(-W/2+.32,1.88,2.6)],.05,'timber',5) for i in range(1)]; k.anchor('light',(0,h-.1,1.0),(0,-1,0)); k.push((0,h-.45,1.0)); lantern_glass(k,.09,.2); k.pop(); k.anchor('boat',(0,.1,.5),(0,0,1))
    [k.cbox((s*W/2,h/2,0),(.3,h,D)) for s in (-1,1)]; k.cbox((0,h/2,-D/2),(W,h,.3)); k.floor((0,.04,0),(W,D))
Q=dict(warp=0.,damp=0.,ground=False)
ALL=[('quay_straight',lambda k:quay(k),dict(Q,seed=2,note='8 m along x; y=0 water surface; deck +1.30; water at +z; foot at -3 m')),('quay_steps',lambda k:quay(k,8.,True),dict(Q,seed=3,note='8 m along x with a stair to the water')),('pier',pier,dict(Q,seed=4,warp=.03,note='10 m timber pier along +z from the quay edge; y=0 water; deck +0.98')),('quay_crane',crane,dict(seed=5,warp=.02,damp=.2,note='stands on the deck')),('boat_shed',boat_shed,dict(seed=6,warp=.06,cull=2.5,damp=.4,note='open towards +z, slip runs down to the water'))]
if __name__=='__main__': emit('tolven_quay',ALL)
