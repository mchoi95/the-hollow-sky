"""Thick soft roofs (reed, turf) as one continuous shell: rounded hips, hanging eaves, eyebrows, sagging or horned ridges."""
from parts import *
def rrect(a,b,rc,n):
    """rounded rectangle outline (n+1 points, closed), half sizes a (x), b (z)"""
    p=[];q=np.linspace(0,np.pi/2,8)
    for cx,cz,t0 in ((a-rc,b-rc,0),(-(a-rc),b-rc,np.pi/2),(-(a-rc),-(b-rc),np.pi),(a-rc,-(b-rc),1.5*np.pi)): p+=[(cx+rc*np.cos(t0+t),cz+rc*np.sin(t0+t)) for t in q]
    p=np.array(p+p[:1]); L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]); s=np.linspace(0,L[-1],n+1); return np.stack([np.interp(s,L,p[:,0]),np.interp(s,L,p[:,1])],1),L[-1]
def shellroof(k,E,R,per,mat='thatch',th=.34,nv=7,g=.12,sw=.10,lump=.06,rag=.05,soffit=1.0,lift=None,hole=None,top=.985,moss=.28,closed=True,crest=False):
    """E,R: (n+1,3) eave and ridge points. lift: dy added at the eave (n+1,), fading up the slope. hole(x,y,z)->True removes."""
    E=np.asarray(E,float).copy();R=np.asarray(R,float); n=len(E)-1; t=TILE[mat]; r=k.r; lift=np.zeros(n+1) if lift is None else lift; E[:,1]+=lift
    tg=np.gradient(E,axis=0); 
    if closed: tg[0]=tg[-1]=E[1]-E[-2]
    d=R-E; Sl=np.linalg.norm(d,axis=1,keepdims=True); up=d/Sl; N=nz(np.cross(tg,up)); N=np.where(N[:,1:2]<0,-N,N); dn=-up; H=R[:,1]-E[:,1]
    q=th/.34; pr=[(-soffit,-th*.92),(-.05,-th*.95),(.16*q,-th*.72),(.20*q,-th*.35),(.10*q,-.03)] if not k.lod else [(-soffit*.8,-th*.9),(.02,-th*.9),(.15,-.05)]
    rows=[];U=[];acc=0;prev=None; j=r.uniform(-1,1,n+1)*rag*(k.lod==0); j[-1]=j[0]; uu=np.linspace(0,1,n+1)*per/t; o=r.uniform(0,1,2)
    for dd,h in pr:
        jj=j*(dd>.0); rows.append(E+dn*(dd+jj)[:,None]+N*(h+th*.5)); acc+=0 if prev is None else np.hypot(dd-prev[0],h-prev[1]); prev=(dd,h); U.append(np.stack([uu+o[0],np.full(n+1,-acc/t+o[1])],1))
    vs=np.linspace(0,top,(nv if not k.lod else 3)+1)[1:]
    for v in vs: P=E*(1-v)+R*v+N*th*.5; P[:,1]-=sw*H*4*v*(1-v)*.5; P[:,1]-=lift*0; rows.append(P); U.append(np.stack([uu+o[0],-(acc+v*Sl[:,0])/t+o[1]],1))
    if crest: P=R+V(0,th*.62,0); rows.append(P); U.append(U[-1]-np.array([0,th*.7/t])); N=np.asarray(N)
    P=np.array(rows);U=np.array(U); q=k.w(P.reshape(-1,3))
    if not k.lod: 
        w=(noise3(q,.55,0)*lump+noise3(q,1.5,1)*lump*.5).reshape(P.shape[:2]); w[:,-1]=w[:,0]; NN=np.repeat(N[None],len(P),0); NN[-1]=np.where(crest,[0,1.,0],NN[-1]); P=P+NN*w[...,None]
    G=np.clip(g+noise3(q,.30,2).reshape(P.shape[:2])*moss+np.linspace(0,-.05,len(P))[:,None],0,1); G[:,-1]=G[:,0]
    a=np.cross(P[-1,1]-P[-1,0],P[-2,0]-P[-1,0])@N[0]; keep=len(k.parts); k.grid(mat,P,U,g=G,flip=bool(np.cross(P[-2,1]-P[-2,0],P[-1,0]-P[-2,0])@N[0]<0),aoff=.5 if k.lod else .12)
    if hole is not None:
        p=k.parts[-1]; c=p['P'][p['F']].mean(1); m=np.array([not hole(*x) for x in c]); p['F']=p['F'][m]
        inn=dict(p); inn['P']=p['P']-np.repeat([[0,th*.8,0]],len(p['P']),0); inn['N']=-p['N']; inn['F']=p['F'][:,::-1]; k.parts.append(inn)
    return P
def ridge_cap(k,c,yr,b,H,up=0.,mat='thatch',w=.62,th=.16,riders=True,pins=True,over=.35,g=.05):
    """thick sewn cap along x with pegged spars and crossed timber riders"""
    p=np.arctan2(H,b); n=max(5,int(2*c/.55)) if not k.lod else 3; X=np.linspace(-c-over,c+over,n+1); Y=lambda x:yr+up*(np.minimum(abs(x),c+.1)/max(c,.1))**2-.10*np.maximum(0,abs(x)-c)/over; ts=np.linspace(-1,1,7) if not k.lod else np.array([-1,0,1.]); 
    f=lambda x,t,o,e=1:V(x,Y(x)+o+.05-abs(t)**1.35*w*e*np.sin(p),np.sign(t)*abs(t)**.9*w*e*np.cos(p)+np.sign(t)*o*np.sin(p)); off=th+.14
    zig=lambda i:(1.0 if i%2 else .86); P=[[f(x,t,off,zig(i) if abs(t)>.99 and not k.lod else 1) for t in ts] for i,x in enumerate(X)]; U=[[(t*w/TILE[mat]*.9+x*.0,x/TILE[mat]) for t in ts] for x in X]; U=[[(b_,a_) for a_,b_ in r_] for r_ in U]
    P=np.array(P); k.grid(mat,P,U,flip=np.cross(P[0,-2]-P[0,-3],P[1,-3]-P[0,-3])[1]<0,g=g,aoff=.1)
    lo=np.array([[p_-V(0,th*1.2,0) for p_ in r_] for r_ in P])
    for j in (0,-1): 
        for i in range(n): q=[lo[i,j],lo[i+1,j],P[i+1,j],P[i,j]]; k.quad(mat,q if j==-1 else q[::-1],g=.25)
    for i,s in ((0,-1),(n,1)):
        for j in range(len(ts)-1): q=[lo[i,j],lo[i,j+1],P[i,j+1],P[i,j]]; k.quad(mat,q if s<0 else q[::-1],n=(s,0,0),g=.2)
    if pins and not k.lod:
        for s in (-1,1):
            for t in (.42,.86): k.tube([f(x,s*t,off+.02) for x in X],.016,'timber',4,cap=False)
            for i in range(n): a,b_=(.42,.86) if i%2 else (.86,.42); k.tube([f(X[i],s*a,off+.025),f(X[i+1],s*b_,off+.025)],.013,'timber',3,cap=False)
    if riders:
        m=max(2,int(2*c/1.5)+1) if not k.lod else 2
        for x in np.linspace(-c,c,m):
            x+=k.r.uniform(-.06,.06)
            for s in (-1,1): k.beam(f(x+s*.05,s*1.12,off+.07),f(x+s*.05,0,off)+V(0,.42,-s*.30*np.cos(p)),.10,.09,TB(k),taper=.7,minlod=.05,ch=.012)
def fish(k,x,y,z,yaw=0,L=.44):
    w=.075; k.push((x,y,z),yaw); T=[0,-.10,-.22,-.33,-.38,-.45]; W=[.004,w*.35,w*.55,w*.4,w*.1,w*.45]; P=np.array([[(-b,a*L/.4,0),(b,a*L/.4,0)] for a,b in zip(T,W)]); q=np.concatenate([P[:,:1],(P[:,:1]+P[:,1:])/2+[0,0,.018],P[:,1:]],1); q2=q.copy();q2[:,1,2]*=-1; uv=np.stack([np.tile([0,.05,.1],(6,1)),np.linspace(0,.35,6)[:,None].repeat(3,1)],-1); k.grid('plaster',q,uv,g=.16,flip=True); k.grid('plaster',q2,uv,g=.24); k.pop()
def net(k,f,n,m,w=.011,mat='thatch'):
    """cord mesh over a surface f(u,v)->point"""
    if k.lod: return
    def cord(a,b): d=nz(b-a); s=nz(np.cross(d,V(0,.25,1)))*w; k.quad(mat,[a-s,a+s,b+s,b-s],two=True,uv=[[0,0],[.02,0],[.02,.2],[0,.2]],g=.3)
    for i in range(n):
        for j in range(m):
            u0,u1,v0,v1=i/n,(i+1)/n,j/m,(j+1)/m; cord(f(u0,v0),f(u1,v1)) if (i+j)%2 else cord(f(u1,v0),f(u0,v1))
