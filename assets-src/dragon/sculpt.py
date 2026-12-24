"""Sculpts the dragon as a signed-distance field, meshes it, rigs it, unwraps it, then grows ~25k individually
placed overlapping scales over it and writes textures. +Z forward, +Y up, metres. Left = +X."""
import numpy as np, sys, json, time, math
from numba import njit, prange
from skimage.measure import marching_cubes
import fast_simplification, xatlas
from scipy.spatial import cKDTree
OUT=sys.argv[1]; TMP=sys.argv[2]; FAST=len(sys.argv)>3 and sys.argv[3]=='fast'
t0=time.time()
def log(*a): print(*a,'%.1fs'%(time.time()-t0),flush=True)
# ------------------------------------------------------------------ spine: z, y, half width, half height, belly drop
S=np.array([(-10.6,1.62,.030,.034,0),(-9.6,1.60,.075,.080,0),(-8.2,1.62,.135,.145,0),(-6.6,1.72,.205,.225,.0),(-5.0,1.90,.300,.330,0),(-3.7,2.08,.420,.470,0),(-2.7,2.22,.560,.640,0),(-1.8,2.30,.690,.800,.0),(-.8,2.32,.680,.800,.02),(.2,2.36,.800,.930,.06),(1.1,2.42,.880,1.02,.12),(1.8,2.52,.800,.97,.12),(2.45,2.76,.660,.80,.05),(3.05,3.14,.510,.61,.0),(3.6,3.58,.425,.50,0),(4.15,3.93,.375,.45,0),(4.70,4.13,.35,.42,0),(5.20,4.20,.34,.39,0),(5.55,4.20,.30,.33,0)])
def cr(P,n):
    Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); o=[]
    for i in range(1,len(Q)-2):
        a,b,c,d=Q[i-1:i+3]; t=np.linspace(0,1,n,endpoint=False)[:,None]; o.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t**2+(-a+3*b-3*c+d)*t**3))
    return np.vstack(o+[P[-1:]])
SP=cr(S,10)
prim=[]  # type, group, k, data...
def cap(a,b,ra,rb,k=.12,fl=(1,1,1),g=0): prim.append([0,g,k,*a,*b,ra,rb,*fl,0,0,0,0])
def ell(c,r,k=.12,rot=(0,0,0),g=0,sub=0): prim.append([1,g,k,*c,*r,*rot,sub,0,0,0,0,0])
# ---- body muscles (mirrored on |x|)
ell((.50,2.05,1.55),(.46,.66,.78),.22,(.35,0,.25)); ell((.34,1.62,1.35),(.40,.36,.95),.22,(.1,0,.2))           # flight muscle, keel
ell((.62,2.92,1.22),(.36,.34,.62),.20,(-.15,.1,-.4)); ell((.40,3.05,.55),(.30,.22,.75),.22,(0,0,-.3))               # scapula, back strap
ell((.52,2.30,-1.75),(.44,.72,.80),.20,(-.25,0,.1)); ell((.34,2.62,-2.2),(.26,.30,.95),.2)                          # haunch, rump
ell((.26,3.30,3.0),(.18,.26,.75),.16,(-.65,0,0)); ell((.24,2.62,2.95),(.22,.34,.65),.18,(-.6,0,0)); ell((.23,3.85,4.3),(.15,.20,.6),.12,(-.4,0,0))
# ---- fore leg
FL=[(.72,2.00,1.55),(.98,1.22,1.12),(.95,.42,1.52),(.96,.12,1.62)]
cap(FL[0],FL[1],.40,.26,.20); ell((.86,1.70,1.42),(.24,.46,.32),.16,(.45,0,-.25)); cap(FL[1],FL[2],.25,.145,.09); ell((.98,.98,1.24),(.20,.34,.23),.10,(-.45,0,0)); ell((.98,1.22,1.02),(.12,.13,.13),.08)
cap(FL[2],FL[3],.15,.16,.07)
toesF=[]
for ang,l in ((-.42,.40),(-.02,.46),(.38,.40)):
    b=np.array([.96+math.sin(ang)*.10,.14,1.64]); m=b+np.array([math.sin(ang)*l*.55,.045,math.cos(ang)*l*.55]); e=b+np.array([math.sin(ang)*l,-.065,math.cos(ang)*l]); cap(b,m,.115,.092,.05); cap(m,e,.092,.066,.03); toesF.append((e,ang))
b=np.array([.90,.16,1.50]); e=b+np.array([-.05,-.08,-.20]); cap(b,e,.065,.045,.05); toesF.append((e,math.pi))
# ---- hind leg
HL=[(.58,2.10,-1.75),(.92,1.40,-1.05),(.90,.72,-2.02),(.90,.16,-1.72)]
cap(HL[0],HL[1],.54,.31,.24); ell((.78,1.78,-1.42),(.30,.62,.44),.2,(.7,0,-.2)); cap(HL[1],HL[2],.30,.155,.10); ell((.92,1.22,-1.42),(.25,.42,.28),.12,(-.95,0,0)); ell((.92,1.42,-1.0),(.15,.16,.15),.10)
cap(HL[2],HL[3],.165,.17,.07); ell((.90,.74,-2.08),(.09,.12,.10),.06)
toesH=[]
for ang,l in ((-.45,.46),(-.03,.54),(.40,.46)):
    b=np.array([.90+math.sin(ang)*.11,.16,-1.66]); m=b+np.array([math.sin(ang)*l*.55,.045,math.cos(ang)*l*.55]); e=b+np.array([math.sin(ang)*l,-.075,math.cos(ang)*l]); cap(b,m,.135,.105,.05); cap(m,e,.105,.074,.03); toesH.append((e,ang))
b=np.array([.86,.18,-1.84]); e=b+np.array([-.05,-.09,-.24]); cap(b,e,.07,.05,.05); toesH.append((e,math.pi))
# ---- wing arm (rest pose: spread)
WG=dict(sh=(.62,3.02,1.28),el=(2.55,3.42,.30),wr=(4.75,3.62,1.62))
WF=[[(4.75,3.62,1.62),(6.9,3.66,1.95),(9.0,3.56,1.45),(10.9,3.38,.45)],[(4.75,3.62,1.62),(6.7,3.62,.75),(8.5,3.48,-.65),(9.75,3.30,-2.15)],[(4.75,3.62,1.62),(6.0,3.58,-.15),(7.1,3.42,-2.0),(7.7,3.24,-3.75)],[(4.75,3.62,1.62),(4.95,3.54,-.55),(5.05,3.38,-2.4),(4.95,3.20,-4.05)]]
cap(WG['sh'],WG['el'],.30,.155,.20); ell((1.25,3.16,.95),(.62,.20,.27),.14,(0,.45,.2)); cap(WG['el'],WG['wr'],.150,.115,.10); ell((3.25,3.50,.78),(.62,.13,.17),.10,(0,-.55,.05)); ell((4.75,3.62,1.62),(.17,.13,.17),.08)
# ------------------------------------------------------------------ head in its own frame
HO=np.array([0,4.20,5.20]); HA=.24; HK=1.16   # origin, pitch down, scale
hc,hs=math.cos(HA),math.sin(HA)
def H2W(p): p=np.asarray(p,float)*HK; y=p[...,1]*hc-p[...,2]*hs; z=p[...,1]*hs+p[...,2]*hc; return np.stack([p[...,0],y,z],-1)+HO
hp=[]
def hcap(a,b,ra,rb,k=.05,fl=(1,1,1)): hp.append([0,0,k,*a,*b,ra,rb,*fl,0,0,0,0])
def hell(c,r,k=.05,rot=(0,0,0),sub=0): hp.append([1,0,k,*c,*r,*rot,sub,0,0,0,0,0])
hell((0,.09,.20),(.34,.33,.46),.08); hell((0,.07,.66),(.27,.265,.52),.10); hcap((0,.055,.78),(0,-.015,1.40),.225,.155,.10,(1,.98,1)); hell((0,.005,1.48),(.175,.150,.18),.06)
hell((.118,.100,1.44),(.066,.060,.12),.045,(-.25,-.25,0)); hell((.29,-.08,.26),(.17,.27,.32),.09,(0,.1,0)); hcap((.30,.02,.36),(.235,-.01,.92),.085,.055,.06)
hcap((.185,.315,.28),(.300,.275,.78),.115,.080,.05); hcap((.285,.262,.76),(.165,.185,1.04),.068,.036,.05); hcap((0,.300,.52),(0,.140,1.32),.070,.046,.07)
hcap((.262,-.105,.46),(.140,-.100,1.44),.056,.056,.035); hell((.205,-.01,1.06),(.07,.11,.30),.05,(0,-.14,0)); hell((.185,.36,.16),(.15,.12,.20),.07)
hell((.350,.120,.640),(.125,.098,.135),.04,(0,-.14,0),1); hell((.172,.108,1.530),(.036,.026,.056),.02,(-.2,-.55,0),1); hell((.285,.045,.98),(.035,.055,.18),.05,(0,-.14,0),1)
hcap((.33,-.02,.02),(.42,-.02,-.22),.085,.04,.08)
HP=np.array(hp,float)
jp=[]
def jcap(a,b,ra,rb,k=.05,fl=(1,1,1)): jp.append([0,0,k,*a,*b,ra,rb,*fl,0,0,0,0])
def jell(c,r,k=.05,rot=(0,0,0),sub=0): jp.append([1,0,k,*c,*r,*rot,sub,0,0,0,0,0])
jcap((.240,-.21,.12),(.230,-.285,.52),.150,.115,.05); jcap((.230,-.285,.52),(.090,-.255,1.34),.108,.075,.05); jell((0,-.255,1.36),(.130,.095,.14),.05); jell((0,-.32,.72),(.21,.085,.62),.07); jell((0,-.35,1.32),(.05,.085,.09),.04); jcap((.25,-.36,.50),(.30,-.45,.36),.055,.02,.05)
JP=np.array(jp,float); PR=np.array(prim,float)
@njit(cache=True,fastmath=True)
def smin(a,b,k):
    h=max(k-abs(a-b),0.)/k; return min(a,b)-h*h*k*.25
@njit(cache=True,fastmath=True)
def pd(x,y,z,p):
    if p[0]==0:
        fx,fy,fz=p[11],p[12],p[13]; ax,ay,az=p[3],p[4],p[5]; bx,by,bz=p[6]-ax,p[7]-ay,p[8]-az; px,py,pz=x-ax,y-ay,z-az
        t=(px*bx+py*by+pz*bz)/(bx*bx+by*by+bz*bz); t=0. if t<0 else (1. if t>1 else t); r=p[9]+(p[10]-p[9])*t
        return math.sqrt(((px-bx*t)/fx)**2+((py-by*t)/fy)**2+((pz-bz*t)/fz)**2)-r
    px,py,pz=x-p[3],y-p[4],z-p[5]
    if p[9]!=0: c,s=math.cos(p[9]),math.sin(p[9]); py,pz=c*py+s*pz,-s*py+c*pz
    if p[10]!=0: c,s=math.cos(p[10]),math.sin(p[10]); px,pz=c*px-s*pz,s*px+c*pz
    if p[11]!=0: c,s=math.cos(p[11]),math.sin(p[11]); px,py=c*px+s*py,-s*px+c*py
    a,b,c=px/p[6],py/p[7],pz/p[8]; k0=math.sqrt(a*a+b*b+c*c); k1=math.sqrt((a/p[6])**2+(b/p[7])**2+(c/p[8])**2)
    return k0*(k0-1.)/k1 if k1>1e-9 else -min(p[6],p[7],p[8])
@njit(cache=True,fastmath=True)
def tube(x,y,z,SP):
    # nearest point on planar spine; distance scaled by an egg-shaped section
    n=len(SP); bd=1e9; bi=0
    for i in range(0,n,3):
        d=(z-SP[i,0])**2+(y-SP[i,1])**2
        if d<bd: bd=d;bi=i
    best=1e9
    for i in range(max(0,bi-4),min(n-1,bi+4)):
        az,ay=SP[i,0],SP[i,1]; ez,ey=SP[i+1,0]-az,SP[i+1,1]-ay; L=ez*ez+ey*ey; t=((z-az)*ez+(y-ay)*ey)/L; t=0. if t<0 else (1. if t>1 else t)
        l=math.sqrt(L); u=((y-ay-ey*t)*ez-(z-az-ez*t)*ey)/l; a=((z-az-ez*t)*ez+(y-ay-ey*t)*ey)/l
        rx=SP[i,2]+(SP[i+1,2]-SP[i,2])*t; ry=SP[i,3]+(SP[i+1,3]-SP[i,3])*t; dr=SP[i,4]+(SP[i+1,4]-SP[i,4])*t
        if u<0: ry+=dr; rx=rx*(1.-.22*min(1.,-u/ry)*(1. if dr>.01 else .4))
        else: rx=rx*(1.-.10*min(1.,u/ry))
        e=math.sqrt((abs(x)/rx)**2.15+(abs(u)/ry)**2.15) if True else 0.; e=((abs(x)/rx)**2.15+(abs(u)/ry)**2.15)**(1/2.15)
        d=(e-1.)*min(rx,ry); d=math.sqrt(d*d+a*a) if (abs(a)>1e-6 and d>0) else d+abs(a)
        if d<best: best=d
    return best
@njit(cache=True,fastmath=True)
def headsd(x,y,z,HP):
    d=1e9; 
    for i in range(len(HP)):
        p=HP[i]; e=pd(x,y,z,p)
        if p[0]==1 and p[12]==1: d=-smin(-d,e,p[2])
        else: d=smin(d,e,p[2]) if d<1e8 else e
    return d
@njit(cache=True,fastmath=True)
def full(x,y,z,SP,PR,HP,HO,hc,hs,part):
    ax=abs(x); hy=(y-HO[1])/HK; hz=(z-HO[2])/HK; ly=hy*hc+hz*hs; lz=-hy*hs+hz*hc
    if part==1: # lower jaw
        d=headsd(ax/HK,ly,lz,HP); cut=ly-(-.158+.022*math.cos(min(max((lz-.2)/1.5,0.),1.)*8.)-.012*max(0.,1.-lz/.5)); return -smin(-d,-cut,.022)*HK
    d=tube(x,y,z,SP)
    for i in range(len(PR)):
        p=PR[i]
        if d<1e8:
            e=pd(ax,y,z,p); d=smin(d,e,p[2])
    if lz>-1.1 and ly>-1.2:
        h=headsd(ax/HK,ly,lz,HP); mouth=-ly-(.140-.022*math.cos(min(max((lz-.2)/1.5,0.),1.)*8.)); m2=max(mouth,-(lz-.34)) ; 
        hh=-smin(-h,-(mouth+max(0.,.34-lz)*-3.),.035) if lz>.26 else h
        if lz>.12:
            f=(lz-.12)/.25; f=1. if f>1 else f; d=d+f*.6   # the neck tube fades out inside the skull
        d=smin(d,hh*HK,.13*(1.-min(max((lz-.1)/.35,0.),.98)))
    return d
@njit(cache=True,parallel=True,fastmath=True)
def grid(xs,ys,zs,SP,PR,HP,HO,hc,hs,part):
    o=np.empty((len(xs),len(ys),len(zs)),np.float32)
    for i in prange(len(xs)):
        for j in range(len(ys)):
            for k in range(len(zs)): o[i,j,k]=full(xs[i],ys[j],zs[k],SP,PR,HP,HO,hc,hs,part)
    return o
@njit(cache=True,parallel=True,fastmath=True)
def evalp(P,SP,PR,HP,HO,hc,hs,part):
    o=np.empty(len(P))
    for i in prange(len(P)): o[i]=full(P[i,0],P[i,1],P[i,2],SP,PR,HP,HO,hc,hs,part)
    return o
def axis(*seg):
    o=[seg[0][0]]
    for a,b,d in seg: n=max(1,int(round((b-a)/d))); o+=list(np.linspace(a,b,n+1)[1:])
    return np.array(o)
q=1.6 if FAST else 1.0
def mesh(xs,ys,zs,part,HPx=HP):
    g=grid(xs,ys,zs,SP,PR,HPx,HO,hc,hs,part); v,f,_,_=marching_cubes(g,0.,allow_degenerate=False); w=np.stack([np.interp(v[:,0],np.arange(len(xs)),xs),np.interp(v[:,1],np.arange(len(ys)),ys),np.interp(v[:,2],np.arange(len(zs)),zs)],1); return w,f
# half body (x>=0), mirrored afterwards so both sides match
xs=axis((-.02*q,.62,.018*q),(.62,1.5,.03*q),(1.5,5.1,.055*q)); ys=axis((-.02,.6,.026*q),(.6,2.9,.034*q),(2.9,4.95,.020*q)); zs=axis((-10.7,-3,.055*q),(-3,2.9,.034*q),(2.9,5.2,.03*q),(5.2,7.4,.016*q))
import os
if not os.environ.get('NOMESH'):
    v,f=mesh(xs,ys,zs,0); log('body',len(v),len(f),(len(xs),len(ys),len(zs)))
    xj=axis((-.012*q,.42,.012*q)); yj=axis((3.2,4.4,.013*q)); zj=axis((5.0,7.3,.016*q)); vj,fj=mesh(xj,yj,zj,1,JP); log('jaw',len(vj),len(fj))
    np.savez(TMP+'/raw.npz',v=v,f=f,vj=vj,fj=fj)
