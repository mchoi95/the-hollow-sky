"""Generates the Orrowfells. Stream-power erosion (Braun & Willett style ordering) on an uplift map,
refined 512 -> 1024 -> 2048, then lakes, river beds, terraces for settlements, roads, masks."""
import numpy as np, json, sys, time, os, heapq
from numba import njit, prange
from scipy.ndimage import gaussian_filter, zoom, distance_transform_edt, map_coordinates
OUT=sys.argv[1]; W=6144.0; LAKE=120.0; FOG=10.0
rng=np.random.default_rng(417)
def grid(n):
    a=(np.arange(n)+.5)/n*W-W/2; return np.meshgrid(a,a)
def noise(n,freq,seed,oct=5,gain=.5,ridge=False):
    r=np.random.default_rng(seed); out=np.zeros((n,n)); amp=1;tot=0
    for o in range(oct):
        f=int(freq*2**o); g=r.normal(size=(f+4,f+4)); 
        c=(np.arange(n)+.5)/n*f+1.5+r.random()*.0
        yy,xx=np.meshgrid(c,c,indexing='ij'); v=map_coordinates(g,[yy,xx],order=3,mode='wrap')
        v=v*.62
        if ridge: v=1-np.abs(v)*1.35; v=np.clip(v,-1,1); v=v*v*np.sign(v)
        out+=v*amp; tot+=amp; amp*=gain
        if f*2>n: break
    return out/tot
def smooth(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def seg(X,Z,pts,rad):
    """signed distance-ish to a polyline with varying radius (negative inside)"""
    d=np.full(X.shape,1e9)
    for (a,ra),(b,rb) in zip(zip(pts[:-1],rad[:-1]),zip(pts[1:],rad[1:])):
        ax,az=a;bx,bz=b; dx,dz=bx-ax,bz-az; t=np.clip(((X-ax)*dx+(Z-az)*dz)/(dx*dx+dz*dz),0,1)
        d=np.minimum(d,np.hypot(X-ax-t*dx,Z-az-t*dz)-(ra+(rb-ra)*t))
    return d
LAKEP=[(-1150,980),(-700,760),(-150,420),(380,150),(820,-60)]; LAKER=[190,300,350,290,170]
SITES=dict(tolven=(1010,-420,175,185),lowlantern=(-1085,1130,122,120),skerrow=(-1900,-240,190,330),ashgrave=(1960,610,120,318),
           hallowtooth=(120,-2130,26,905),bluestair=(-1480,-1660,60,430),spire=(-150,400,0,0))
def uplift(n):
    X,Z=grid(n); wx=noise(n,3,1,4)*330; wz=noise(n,3,2,4)*330; x=X+wx; z=Z+wz
    r=np.hypot(x*.98,z*1.0)/W*2                                   # island
    isl=1-smooth(.80,.96,r)
    g=lambda cx,cz,sx,sz,a=0:(lambda u,v:np.exp(-(u/sx)**2-(v/sz)**2))((x-cx)*np.cos(a)+(z-cz)*np.sin(a),-(x-cx)*np.sin(a)+(z-cz)*np.cos(a))
    m=1.55*g(120,-2050,620,560)+1.0*g(-1450,-1750,900,520,.25)+.95*g(1500,-1650,900,480,-.35)+.62*g(-2150,-250,420,950,-.1)+.52*g(2150,250,420,1000,.12)+.34*g(-1500,2100,900,420,-.25)+.30*g(1400,2000,800,420,.2)
    m=m*(1-.42*smooth(.1,.75,noise(n,4,21,3)+.12))+.40*g(-420,-880,260,210,.4)+.30*g(620,1180,330,240,-.4)+.24*g(-900,1560,300,200,.2)+.34*g(1500,-420,240,300,.1)
    lake=seg(X,Z,LAKEP,LAKER); basin=smooth(-50,900,lake)
    rg=noise(n,5,3,5,ridge=True); fb=noise(n,4,4,6)
    u=(.10+m*(.72+.40*rg)+.10*fb)*(.16+.84*basin)*isl
    return np.clip(u,0.004,None)*isl+1e-4*isl, isl, lake
@njit(cache=True)
def order(h,base):
    """priority flood from base cells: returns receivers + processing order with depressions filled"""
    n=h.shape[0]; N=n*n; rec=np.arange(N); done=np.zeros(N,np.uint8); od=np.empty(N,np.int64); k=0
    f=h.ravel().copy(); hp=[(0.0,0)]; hp.pop()
    for i in range(N):
        if base[i]: heapq.heappush(hp,(f[i],i)); done[i]=1
    while hp:
        v,i=heapq.heappop(hp); od[k]=i;k+=1; y=i//n;x=i%n
        for dy in (-1,0,1):
            for dx in (-1,0,1):
                if dy==0 and dx==0: continue
                yy=y+dy;xx=x+dx
                if yy<0 or xx<0 or yy>=n or xx>=n: continue
                j=yy*n+xx
                if done[j]: continue
                done[j]=1; rec[j]=i
                if f[j]<=v: f[j]=v+1e-4
                heapq.heappush(hp,(f[j],j))
    return rec,od[:k],f
@njit(cache=True)
def steepest(f,rec,n,seed,jit):
    np.random.seed(seed)
    for i in range(n*n):
        y=i//n;x=i%n; best=0.0
        if rec[i]==i: continue
        for dy in (-1,0,1):
            for dx in (-1,0,1):
                if dy==0 and dx==0: continue
                yy=y+dy;xx=x+dx
                if yy<0 or xx<0 or yy>=n or xx>=n: continue
                j=yy*n+xx; s=(f[i]-f[j])/(1.41421356 if dy and dx else 1.0)
                if s>0: s*=1-jit+2*jit*np.random.random()
                if s>best: best=s; rec[i]=j
    return rec
@njit(cache=True)
def accum(rec,od,n):
    A=np.ones(n*n)
    for k in range(len(od)-1,-1,-1):
        i=od[k]
        if rec[i]!=i: A[rec[i]]+=A[i]
    return A
@njit(cache=True)
def sp(h,u,rec,od,A,n,dx,K,m,dt):
    for k in range(len(od)):
        i=od[k]; r=rec[i]
        if r==i: continue
        d=dx*(1.41421356 if (i//n!=r//n and i%n!=r%n) else 1.0)
        c=K*dt*(A[i]*dx*dx)**m/d
        h[i]=(h[i]+dt*u[i]+c*h[r])/(1+c)
    return h
@njit(cache=True,parallel=True)
def thermal(h,n,dx,tan,it):
    for _ in range(it):
        g=h.copy()
        for y in prange(1,n-1):
            for x in range(1,n-1):
                s=0.0
                for dy in (-1,0,1):
                    for dxx in (-1,0,1):
                        if dy==0 and dxx==0: continue
                        L=dx*(1.41421356 if dy and dxx else 1.0); e=g[y+dy,x+dxx]-g[y,x]; T=tan*L
                        if e>T: s+=(e-T)
                        elif e<-T: s+=(e+T)
                h[y,x]=g[y,x]+s*.055
    return h
@njit(cache=True)
def droplets(h,n,count,seed,wear):
    np.random.seed(seed); sed=np.zeros((n,n))
    for _ in range(count):
        x=np.random.random()*(n-3)+1;y=np.random.random()*(n-3)+1;dx=0.;dy=0.;v=1.;w=1.;s=0.
        for _ in range(60):
            ix=int(x);iy=int(y)
            if ix<1 or iy<1 or ix>=n-2 or iy>=n-2: break
            fx=x-ix;fy=y-iy;a=h[iy,ix];b=h[iy,ix+1];c=h[iy+1,ix];d=h[iy+1,ix+1]
            gx=(b-a)*(1-fy)+(d-c)*fy;gy=(c-a)*(1-fx)+(d-b)*fx;H=a*(1-fx)*(1-fy)+b*fx*(1-fy)+c*(1-fx)*fy+d*fx*fy
            dx=dx*.12-gx*.88;dy=dy*.12-gy*.88;l=(dx*dx+dy*dy)**.5
            if l<1e-6: break
            dx/=l;dy/=l;nx=x+dx;ny=y+dy;jx=int(nx);jy=int(ny)
            if jx<1 or jy<1 or jx>=n-2 or jy>=n-2: break
            ex=nx-jx;ey=ny-jy;H2=h[jy,jx]*(1-ex)*(1-ey)+h[jy,jx+1]*ex*(1-ey)+h[jy+1,jx]*(1-ex)*ey+h[jy+1,jx+1]*ex*ey
            dh=H2-H;cap=max(-dh,.02)*v*w*5
            if dh>0 or s>cap:
                q=min(dh,s) if dh>0 else (s-cap)*.25; s-=q
                h[iy,ix]+=q*(1-fx)*(1-fy);h[iy,ix+1]+=q*fx*(1-fy);h[iy+1,ix]+=q*(1-fx)*fy;h[iy+1,ix+1]+=q*fx*fy; sed[iy,ix]+=q
            else:
                q=min((cap-s)*.28*wear,-dh*.8); s+=q
                h[iy,ix]-=q*(1-fx)*(1-fy);h[iy,ix+1]-=q*fx*(1-fy);h[iy+1,ix]-=q*(1-fx)*fy;h[iy+1,ix+1]-=q*fx*fy
            v=max(.2,(v*v+max(-dh,0)*.6)**.5*.97); v=min(v,4.); w*=.975; x=nx;y=ny
    return sed
@njit(cache=True,parallel=True)
def diffuse(h,n,k):
    g=h.copy()
    for y in prange(1,n-1):
        for x in range(1,n-1):
            h[y,x]=g[y,x]+k*(g[y-1,x]+g[y+1,x]+g[y,x-1]+g[y,x+1]+.7071*(g[y-1,x-1]+g[y-1,x+1]+g[y+1,x-1]+g[y+1,x+1])-6.8284*g[y,x])
    return h
def evolve(n,h,its,dt,K,U0,isl,jit,kd,talus):
    dx=W/n; b=np.zeros((n,n),bool); b[0]=b[-1]=b[:,0]=b[:,-1]=True; base=((isl<.02)|b).ravel()
    U=(U0*(1+.55*noise(n,9,int(n)+5,6))).clip(0).ravel(); KK=K*(1+.45*noise(n,14,int(n)+6,5)).clip(.3); h=h.ravel()
    for i in range(its):
        rec,od,f=order(h.reshape(n,n),base); rec=steepest(f,rec,n,i*77+n,jit); od=np.argsort(f,kind='stable'); A=accum(rec,od,n)
        h=spk(np.maximum(h,f),U,rec,od,A,n,dx,KK.ravel(),.45,dt)
        h=diffuse(h.reshape(n,n),n,kd).ravel()
        if i%3==2: h=thermal(h.reshape(n,n),n,dx,talus,1).ravel()
    return h.reshape(n,n)
@njit(cache=True)
def spk(h,u,rec,od,A,n,dx,K,m,dt):
    for k in range(len(od)):
        i=od[k]; r=rec[i]
        if r==i: continue
        d=dx*(1.41421356 if (i//n!=r//n and i%n!=r%n) else 1.0)
        c=K[i]*dt*(A[i]*dx*dx)**m/d
        h[i]=(h[i]+dt*u[i]+c*h[r])/(1+c)
    return h
def up(h,n): return zoom(h,n/h.shape[0],order=3,mode='nearest',grid_mode=True)
if __name__=='__main__':
    t=time.time(); n=256; u,isl,lake=uplift(n)
    h=isl*(noise(n,5,8,6)*120+u*260+60)
    for n,its,dt,K,jit,kd,tal in ((256,60,22.,.0030,.45,.02,1.0),(512,26,12.,.0031,.40,.025,1.0),(1024,10,8.,.0032,.35,.03,1.05)):
        if h.shape[0]!=n: h=up(h,n)+noise(n,n//10,n+3,3)*(2600/n)
        u,isl,lake=uplift(n); h=evolve(n,h,its,dt,K,u*1.0,isl,jit,kd,tal); print(n,h.min(),h.max(),time.time()-t,flush=True)
    np.save(OUT+'/h1024.npy',h)
