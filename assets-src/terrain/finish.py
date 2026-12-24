import numpy as np, json, sys, heapq, time, zlib
from terrain import *
from numba import njit
from scipy.ndimage import gaussian_filter, map_coordinates, maximum_filter, minimum_filter
T=sys.argv[1]; PUB=sys.argv[2]; N=2048; dx=W/N
h=np.load(T+'/h1024.npy'); h=up(h,N); X,Z=grid(N); t0=time.time()
px=lambda x:(x+W/2)/dx-.5
def samp(f,x,z): return map_coordinates(f,[[px(z)],[px(x)]],order=1)[0]
# --- vertical character: gentle lowlands, steep heights
peak=h.max(); lk=seg(X,Z,LAKEP,LAKER)
b=np.median(h[(lk<0)]); q=np.maximum(h-b,0)/(peak-b); q=np.clip(q,0,1)
land=122+58*smooth(0,.10,q)+735*q**1.12+85*smooth(.55,1,q)
r=np.hypot(X,Z)/W*2; edge=np.where(h<b,(h-b),0)
low=smooth(0,1,(b-h)/max(b,1))                       # rim falls away below the basin level
isl=up(uplift(512)[1],N); H=np.where(h>=b,land,122-420*low**.8); cliff=smooth(.42,.05,isl+noise(N,40,57,3)*.05); H=H-330*cliff
# rock strata: terraced benches on steep ground
gy,gx=np.gradient(gaussian_filter(H,2),dx); slope=np.hypot(gx,gy)
st=noise(N,6,31,4)*30; band=17.0; v=(H+st)/band; fr=v-np.floor(v); ter=(np.floor(v)+smooth(.25,.95,fr))*band-st
wst=smooth(.65,1.15,slope)*smooth(150,260,H)*smooth(-.5,.4,noise(N,8,33,3)+.2); H=H+(ter-H)*.72*wst
H+=noise(N,90,41,4)*(1.0+3.6*smooth(.35,1.0,slope))*smooth(100,140,H)
# --- lake
lkn=lk+noise(N,7,51,2)*150+noise(N,17,53,3)*62+noise(N,60,52,3)*10+30
H+=smooth(60,420,lkn)*smooth(330,150,H)*(noise(N,13,54,3)*17+np.abs(noise(N,26,55,2))*9)*smooth(0,1,(.86-r)*12)
for (ix,iz,ir,ih) in ((430,60,62,17),(-560,690,46,11),(-470,610,30,8),(120,300,38,14),(700,-20,30,9)):
    dd_=np.hypot(X-ix,(Z-iz)*1.25)*(1+.35*noise(N,40,int(ir)+90,3))-ir; lkn=np.maximum(lkn,-dd_*.9); H=np.where(dd_<0,np.maximum(H,LAKE+ih*smooth(0,-ir*.8,dd_)*1.3),H)
H+=42*np.exp(-(np.hypot(X-1130,(Z+470)*1.1)/330)**2)
bed=LAKE-2-46*smooth(0,-150,lkn)**.8; shore=smooth(-14,120,lkn)
fl=LAKE+.35+1.4*smooth(0,60,lkn); near=(1-smooth(220,460,lkn))*(1-cliff); Hs=LAKE+.35+(np.maximum(H,fl)-LAKE-.35)*shore
H=np.where(lkn<0,np.minimum(bed,LAKE-1.5),np.where(lkn<120,Hs,H*(1-near)+np.maximum(H,fl)*near))
# --- settle sites
def flat(x,z,rad,y,blend=1.9,rough=.0,wob=.16):
    global H
    d=np.hypot(X-x,Z-z)*(1+wob*noise(N,20,int(abs(x))+3,2)); w=1-smooth(rad,rad*blend,d); H=H*(1-w)+(y+H*0+(gaussian_filter(H,6)-gaussian_filter(H,40))*rough)*w
hts={}
for k,(x,z,rad,y) in dict(tolven=(1105,-440,150,None),skerrow=(-1780,-330,150,None),ashgrave=(1800,700,86,None)).items():
    y0=float(np.mean(H[np.hypot(X-x,Z-z)<rad*.8])); hts[k]=y0; flat(x,z,rad,y0,rough=.25 if k!='ashgrave' else .1)
# Lowlantern: a shallow shelf in the lake's south-west
x,z=-1130,1085; d=np.hypot(X-x,Z-z); w=1-smooth(120,220,d); H=np.where(H<LAKE,np.maximum(H,H*(1-w)+(LAKE-2.6)*w),H); 
yy=H[np.hypot(X+1190,Z-1275)<60].mean(); flat(-1190,1275,55,max(LAKE+2.2,min(yy,LAKE+4)),2.2)
# Drowned spire mound
d=np.hypot(X+150,Z-420); H=np.where(d<60,np.maximum(H,LAKE-9-5*(d/60)**2),H)
# Hallowtooth: sharpen to a horn with a small level crown
i=np.unravel_index(np.argmax(np.where((np.abs(X-120)<700)&(np.abs(Z+2000)<500),H,-1e9)),H.shape); hx,hz=float(X[i]),float(Z[i])
d=np.hypot(X-hx,Z-hz); H+=165*np.exp(-(d/150)**1.25)*(1+.18*noise(N,30,61,3)); top=float(H[d<14].mean()); w=1-smooth(15,34,d); H=H*(1-w)+top*w
# Blue Stair: a hanging glacier that ends in a frozen fall
bx,bz=-1330,-1330; dv=np.array([.62,.78]); u=(X-bx)*dv[0]+(Z-bz)*dv[1]; vv=-(X-bx)*dv[1]+(Z-bz)*dv[0]
base=float(H[np.hypot(X-bx-40,Z-bz-50)<40].mean()); wv=1-smooth(120,240,np.abs(vv)); wu=1-smooth(170,420,np.abs(u)); wb=wv*wu
curve=u+vv**2/900+noise(N,40,71,2)*9
prof=np.where(curve<0,base+128+np.maximum(-u,0)*.10,base+4+np.maximum(u,0)*-.02); cl=smooth(8,-8,curve); prof=(base+3-np.clip(u,0,400)*.05)*(1-cl)+(base+128+np.clip(-u,0,400)*.16)*cl
H=H*(1-wb)+prof*wb
print('sites',hts,'hallow',hx,hz,top,'blue',base,time.time()-t0,flush=True)
# --- rivers: carve a monotone bed along a path
def poly(P,step=6):
    P=np.array(P,float); 
    # catmull-rom
    Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); out=[]
    for i in range(1,len(Q)-2):
        a,b_,c,d_=Q[i-1:i+3]; n=max(2,int(np.linalg.norm(c-b_)/step)); t=np.linspace(0,1,n,endpoint=False)[:,None]
        out.append(.5*((2*b_)+(-a+c)*t+(2*a-5*b_+4*c-d_)*t**2+(-a+3*b_-3*c+d_)*t**3))
    return np.vstack(out+[P[-1:]])
def dist_poly(P,vals,maxd):
    D=np.full(H.shape,1e9); V=np.zeros(H.shape)
    for (a,b_,va,vb) in zip(P[:-1],P[1:],vals[:-1],vals[1:]):
        lo=np.minimum(a,b_)-maxd; hi=np.maximum(a,b_)+maxd; i0,i1=int(max(0,px(lo[0]))),int(min(N,px(hi[0])+2)); j0,j1=int(max(0,px(lo[1]))),int(min(N,px(hi[1])+2))
        if i0>=i1 or j0>=j1: continue
        xs=X[j0:j1,i0:i1];zs=Z[j0:j1,i0:i1]; e=b_-a; L=e@e+1e-9; t=np.clip(((xs-a[0])*e[0]+(zs-a[1])*e[1])/L,0,1); d=np.hypot(xs-a[0]-t*e[0],zs-a[1]-t*e[1])
        m=d<D[j0:j1,i0:i1]; D[j0:j1,i0:i1][m]=d[m]; V[j0:j1,i0:i1][m]=(va+(vb-va)*t)[m]
    return D,V
rivers=[]
def carve(P,y0,y1,width,gorge,name,shape=1.0,drop=None):
    global H
    P=poly(P); s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]); s/=s[-1]
    ground=map_coordinates(gaussian_filter(H,1.5),[px(P[:,1]),px(P[:,0])],order=1)
    if y0 is None: # follow the ground, forced downhill
        w=np.minimum.accumulate(ground-2.0); w=np.maximum(w,y1); 
        k=np.ones(9)/9; w=np.minimum(w,np.convolve(np.pad(w,4,mode='edge'),k,'valid')); w=np.minimum.accumulate(w)
    else: w=y0+(y1-y0)*s**shape
    D,V=dist_poly(P,w,gorge*3+60); wd=width*(.7+.3*np.sin(np.arange(len(P))*.13)**2)
    bedy=V-2.6; bank=smooth(width*.5,width*.5+7,D); 
    tgt=np.where(D<width*.5+7,bedy+(V+.7-bedy)*bank,V+.7+(D-width*.5-7)*.55); lim=smooth(width*.5+gorge*1.6,width*.5+7,D)
    H=np.where(D<width*.5+gorge*1.6,np.where(H>tgt,H*(1-lim)+np.minimum(H,tgt)*lim,np.where(D<width*.5+12,np.maximum(H,np.minimum(tgt,V+.6)),H)),H)
    rivers.append(dict(name=name,width=width,pts=[[round(float(a),1),round(float(y),2),round(float(c),1)] for (a,c),y in zip(P[::2],w[::2])]))
    return D
@njit(cache=True)
def astar(H,n,dx,sx,sy,gx_,gy_,slopew,watery,avoid):
    N=n*n; g=np.full(N,1e18); par=np.full(N,-1); s=sy*n+sx; t=gy_*n+gx_; g[s]=0; hp=[(0.0,s)]
    while hp:
        f,i=heapq.heappop(hp)
        if i==t: break
        y=i//n;x=i%n
        for a,b in ((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1),(2,1),(1,2),(-2,1),(-1,2),(2,-1),(1,-2),(-2,-1),(-1,-2)):
            xx=x+a;yy=y+b
            if xx<0 or yy<0 or xx>=n or yy>=n: continue
            j=yy*n+xx; L=dx*(a*a+b*b)**.5; sl=abs(H[yy,xx]-H[y,x])/L
            c=L*(1+slopew*sl*sl*(1+4*max(0.,sl-.25)))+L*avoid[yy,xx]
            if H[yy,xx]<watery: c+=L*30
            if g[i]+c<g[j]:
                g[j]=g[i]+c; par[j]=i; heapq.heappush(hp,(g[j]+((xx-gx_)**2+(yy-gy_)**2)**.5*dx,j))
    out=[]; i=t
    while i!=-1: out.append(i); i=par[i]
    return np.array(out[::-1])
def path(a,b_,slopew,avoid=None,n=512,water=LAKE+.3,ds=6):
    S=gaussian_filter(H,1.5)[2::4,2::4]; d=W/n; f=lambda v:int(np.clip((v+W/2)/d,0,n-1)); av=np.zeros((n,n)) if avoid is None else avoid
    p=astar(S,n,d,f(a[0]),f(a[1]),f(b_[0]),f(b_[1]),slopew,water,av); P=np.stack([((p%n)+.5)*d-W/2,((p//n)+.5)*d-W/2],1); P[0]=a;P[-1]=b_; return P[::ds] if (len(P)-1)%ds==0 else np.vstack([P[::ds],P[-1:]])
# inflows follow the valley floor from high ground (cost on climbing), outflow through the southern gap
def valley(a,b_):
    n=512; S=gaussian_filter(H,2)[2::4,2::4]; lowc=np.clip((S-gaussian_filter(S,9))*.10,0,None)+np.clip(S-LAKE,0,None)*.012; return path(a,b_,5.0,lowc,water=-1e9,ds=5)
def meander(P,amp,wl,seed=0.,end=60.):
    """water on level ground wanders; on steep ground it has no time to"""
    P=poly(P,6); P=np.stack([gaussian_filter(np.pad(P[:,k],12,mode='edge'),4)[12:-12] for k in (0,1)],1); s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))])
    G=gaussian_filter(H,7); gy_,gx_=np.gradient(G,W/N); sl=map_coordinates(np.hypot(gx_,gy_),[px(P[:,1]),px(P[:,0])],order=1); fl=gaussian_filter(np.pad(smooth(.30,.07,sl),10,mode='edge'),5)[10:-10]
    t=np.gradient(P,axis=0); t/=np.linalg.norm(t,axis=1,keepdims=True)+1e-9; nrm=np.stack([-t[:,1],t[:,0]],1); ph=2*np.pi*s/wl+seed; o=np.sin(ph+1.4*np.sin(2*np.pi*s/(wl*2.7)+seed*2))*(.75+.25*np.sin(2*np.pi*s/(wl*4.1)+seed)); tp=smooth(0,end,s)*smooth(0,end,s[-1]-s)
    Q=P+nrm*(o*amp*fl*tp)[:,None]; return np.vstack([Q[:-3:4],Q[-1:]])
i1=valley((bx+95,bz+120),(-820,640)); i1=meander(i1,34,175,.4); carve(i1,None,LAKE-.4,8,20,'stairwater')
i2=valley((1330,-1180),(830,-170)); i2=meander(i2,26,130,1.9); carve(i2,None,LAKE-.4,6,16,'tollbeck')
out=valley((-330,830),(20,2290)); out=meander(out,48,300,.9,110.); out=np.vstack([out,[[30,2420],[35,2560],[38,2660]]]); D=carve(out,LAKE-.15,LAKE-16,15,34,'long_water',1.3)
print('rivers',time.time()-t0,flush=True)
H=droplets_out if False else H
hh=H.copy(); m=(H>LAKE+2); sed=droplets(H,N,420000,5,.55); H=np.where(m,H,hh); H=np.where(D<20,hh,H)
for k,(x,z,rad) in dict(tolven=(1105,-440,150),skerrow=(-1780,-330,150),ashgrave=(1800,700,86)).items(): 
    w=1-smooth(rad*.9,rad*1.3,np.hypot(X-x,Z-z)); H=H*(1-w)+hh*w
print('drops',time.time()-t0,flush=True)
# --- roads
roads=[]; road=np.full(H.shape,1e9)
def rd(name,a,b_,wid=3.4,cut=True):
    global H,road
    P=path(a,b_,26.0,ds=4); P=poly(P,5); g=map_coordinates(gaussian_filter(H,3),[px(P[:,1]),px(P[:,0])],order=1); g=gaussian_filter(np.pad(g,12,mode='edge'),6)[12:-12]; g=np.maximum(g,LAKE+1.1)
    D,V=dist_poly(P,g,26); w=1-smooth(wid*.6,wid*.6+9,D); wet=D<1e8; H=np.where(wet,H*(1-w)+V*w,H); road=np.minimum(road,D-wid*.5)
    roads.append(dict(name=name,pts=[[round(float(a_),1),round(float(y),2),round(float(c),1)] for (a_,c),y in zip(P[::3],g[::3])]))
rd('lake_road_north',(1000,-330),(-1190,1250)); rd('lake_road_south',(1040,-330),(-1150,1290)); rd('castle_way',(1120,-330),(1722,688)); rd('drovers_way',(-1000,700),(-1690,-300)); rd('high_way',(1040,-530),(hx+260,hz+560)); rd('stair_path',(-1640,-330),(bx+150,bz+190),2.4); rd('south_track',(300,760),(150,2200),2.6)
print('roads',time.time()-t0,flush=True)
# smooth numeric noise
H=np.where(H<LAKE,gaussian_filter(H,1.2),H)
# --- masks (1024): forest, flow, road, ao
n=1024; h1=H.reshape(n,2,n,2).mean((1,3)); rec,od,f=order(h1.copy(),((h1<LAKE)|(h1<20)).ravel()); rec=steepest(f,rec,n,3,.2); od=np.argsort(f,kind='stable'); A=accum(rec,od,n).reshape(n,n)
flow=np.clip(np.log(A)/np.log(4e4),0,1); flow=gaussian_filter(flow,.8)
gy,gx=np.gradient(h1,W/n); sl=np.hypot(gx,gy); XX,ZZ=grid(n)
ao=np.zeros((n,n)); 
for sg in (2,6,18): ao+=np.clip((gaussian_filter(h1,sg)-h1)/(sg*4.2),-1,1)
ao=np.clip(.80-ao*.42,0,1)
rmask=road.reshape(n,2,n,2).min((1,3)); roadm=1-smooth(-.5,3.5,rmask)
fn=noise(n,9,81,5); alt=h1; forest=smooth(-.28,.34,fn+.25*smooth(120,240,alt)-.10)*smooth(.95,.55,sl)*smooth(520,400,alt+60*fn)*smooth(LAKE+2,LAKE+9,alt)
for x,z,rad in ((1105,-440,205),(-1780,-330,330),(1800,700,120),(-1190,1275,130),(-1130,1085,150),(bx+60,bz+80,170)): forest*=smooth(rad*.85,rad*1.35,np.hypot(XX-x,ZZ-z))
forest*=1-smooth(6,1,rmask)*1.0
for rv in rivers:
    P=np.array(rv['pts'])[:,[0,2]]
    for p in P[::2]: 
        a=np.hypot(XX-p[0],ZZ-p[1]) if False else None
rvd=np.full((n,n),1e9)
for rv in rivers:
    P=np.array(rv['pts'])[:,[0,2]]
    for p in P:
        i0=int((p[0]+W/2)/6);j0=int((p[1]+W/2)/6); a=slice(max(0,j0-8),j0+9);b2=slice(max(0,i0-8),i0+9); rvd[a,b2]=np.minimum(rvd[a,b2],np.hypot(XX[a,b2]-p[0],ZZ[a,b2]-p[1])-rv['width']*.5)
forest*=smooth(3,14,rvd); flow=np.maximum(flow*.8,1-smooth(-1,9,rvd))*(h1>40)
masks=np.stack([forest,flow,roadm,ao],-1); M=(masks*255).clip(0,255).astype(np.uint8)
np.save(T+'/H.npy',H.astype(np.float32)); np.save(T+'/M.npy',M)
STEP=.05; LO=-160.0; Hc=np.clip(H,LO+1,2900); q=np.round((Hc-LO)/STEP).astype(np.int64); q=q.clip(0,65535); d=q.copy(); d[:,1:]=q[:,1:]-q[:,:-1]; d[1:,0]=q[1:,0]-q[:-1,0]
dd=d.copy(); dd[1:,1:]=d[1:,1:]-d[:-1,1:]; zz=((dd<<1)^(dd>>63)).astype(np.uint16); raw=(zz&255).astype(np.uint8).tobytes()+(zz>>8).astype(np.uint8).tobytes()
open(PUB+'/height.bin','wb').write(zlib.compress(raw,9)); 
md=M.astype(np.int16); md[:,1:]-=M[:,:-1].astype(np.int16); 
md=((md+0)&255).astype(np.uint8); open(PUB+'/masks.bin','wb').write(zlib.compress(np.moveaxis(md,-1,0).tobytes(),9))
json.dump(dict(size=W,n=N,mask=n,step=STEP,lo=LO,lake=LAKE,rivers=rivers,roads=roads,sites=dict(tolven=[1105,-440,hts['tolven']],skerrow=[-1780,-330,hts['skerrow']],ashgrave=[1800,700,hts['ashgrave']],lowlantern=[-1130,1085,LAKE],spire=[-150,420,LAKE],hallowtooth=[round(hx,1),round(hz,1),round(top,1)],bluestair=[bx,bz,round(base,1)],longfall=[38,2560,LAKE-14])),open(PUB+'/world.json','w'))
import os; print({f:os.path.getsize(PUB+'/'+f)//1024 for f in os.listdir(PUB)},'done',time.time()-t0,H.min(),H.max())
