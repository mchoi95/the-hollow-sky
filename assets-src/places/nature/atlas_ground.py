"""Broadleaf + ground cover card atlas 1024x1024, baked from Poly Haven plants plus a few modelled ones (heather, harebell, cottongrass, reed plumes)."""
from atlas_conifer import *
G=dict(birch_a=(0,0,288,384),birch_b=(288,0,224,384),grass_a=(512,0,256,224),grass_b=(768,0,256,224),grass_c=(512,224,256,160),tall=(768,224,256,320),
       heather=(0,384,256,224),fern_a=(256,384,128,384),fern_b=(384,384,128,320),reed=(512,384,256,384),cotton=(768,544,128,256),harebell=(896,544,128,256),
       celandine=(0,608,256,192),blade=(256,768,64,256),bladedry=(320,768,64,256),heather_b=(0,800,256,224),shroom=(384,704,128,128),dead_fern=(384,832,128,192),seed=(512,768,256,256),bramble=(768,800,256,224))
def quad(uvr,L,W,nl=3,bend=.0,cup=0.,uflip=False):
    """leaf quad from atlas rect (u0,v0,u1,v1): stem at bottom (v1), runs +y, faces +z"""
    u0,v0,u1,v1=uvr;P=[];U=[];N=[]
    for i in range(nl+1):
        f=i/nl
        for j in range(3):
            g=j/2-.5; P.append([g*W,f*L,-bend*f*f*L-cup*abs(g)*2*W]); U.append([u0+(u1-u0)*(j/2),v1+(v0-v1)*f]); N.append([-g*cup*2,bend*f,1])
    F=[]
    for i in range(nl):
        for j in range(2): a=i*3+j; F+=[[a,a+1,a+3],[a+1,a+4,a+3]]
    N=np.array(N,float); return dict(P=np.array(P,np.float32),N=(N/np.linalg.norm(N,axis=1,keepdims=True)).astype(np.float32),UV=np.array(U,np.float32),F=np.array(F))
def tubeg(pts,r,uv=(.5,.5,.02,.1)):
    pts=np.asarray(pts,float); n=len(pts); d=np.gradient(pts,axis=0); d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9; r=np.broadcast_to(np.asarray(r,float),(n,))
    a=np.where(np.abs(d[:,1:2])>.8,[[0,0,1.]],[[0,1.,0]]); X=np.cross(a,d);X/=np.linalg.norm(X,axis=1,keepdims=True)+1e-9;Y=np.cross(d,X); P=[];N=[];U=[]
    for i in range(n):
        for k in range(6): t=k*np.pi/3; D=X[i]*np.cos(t)+Y[i]*np.sin(t); P.append(pts[i]+D*r[i]);N.append(D);U.append([uv[0]+uv[2]*k/6,uv[1]+uv[3]*i/n])
    F=[]
    for i in range(n-1):
        for k in range(6): a0,b0=i*6+k,i*6+(k+1)%6; F+=[[a0,b0,a0+6],[b0,b0+6,a0+6]]
    return dict(P=np.array(P,np.float32),N=np.array(N,np.float32),UV=np.array(U,np.float32),F=np.array(F))
def ell(c,r,squash=(1,1,1),n=5):
    """little ellipsoid"""
    P=[];F=[]
    for i in range(n+1):
        for k in range(8): p=np.pi*i/n;t=k*np.pi/4; P.append([np.sin(p)*np.cos(t),np.cos(p),np.sin(p)*np.sin(t)])
    for i in range(n):
        for k in range(8): a,b=i*8+k,i*8+(k+1)%8; F+=[[a,b,a+8],[b,b+8,a+8]]
    P=np.array(P); return dict(P=(P*np.array(squash)*r+np.array(c)).astype(np.float32),N=P.astype(np.float32),UV=np.full((len(P),2),.5,np.float32),F=np.array(F))
FLAT=np.full((4,4,4),255,np.uint8); FLATN=np.full((4,4,3),(128,128,255),np.uint8)
class Shot:
    def __init__(s,W,H,x0,x1,y0,y1,ss=4): s.cv=Canvas(W,H,ss); s.sx,s.sy=W/(x1-x0),H/(y1-y0); s.x0,s.y1=x0,y1
    def draw(s,p,T=None,NT=None,col=(1,1,1),cut=.4):
        P,N=p['P'],p['N']; S=np.stack([(P[:,0]-s.x0)*s.sx,(s.y1-P[:,1])*s.sy,P[:,2]*s.sx],1); c=np.asarray(col,np.float32); C=np.tile(c,(len(P),1)) if c.ndim==1 else c
        s.cv.draw(S,p['UV'],N,p['F'],FLAT if T is None else T,FLATN if NT is None else NT,C=C,cut=cut)
    def done(s,st=.9): ao=s.cv.ao((3,9,24),st); rgb,a,n,(o,)=s.cv.resolve((ao,)); return rgb,a,n,o
def Tx(a,al='Alpha'): t=f'{DLM}/{a}/textures/'; return fixtex([load_tex(t+f'{a}_diff_1k.jpg',t+f'{a}_nor_gl_1k.jpg',t+al+'.png')])[0]
def nodes(a,pat): 
    g=Gltf(f'{DLM}/{a}/{a}.gltf'); return [list(g.prims(i))[0] for i,n in enumerate(g.j['nodes']) if any(p in n['name'] for p in pat)]
def one(p,R=np.eye(3),s=1,t=(0,0,0)): return xf([p],R,s,t)[0]
def main():
    at=Atlas(); rng=np.random.default_rng(12); U=rng.uniform
    # ---------- birch: hanging golden sprays
    T,NT=Tx('shrub_01'); l=(T[...,:3]*np.array([.3,.6,.1])).sum(-1,keepdims=True)/255.; l=l/np.median(l[T[...,3]>200])
    gold=T.copy(); gold[...,:3]=np.clip(np.clip(l,0.2,1.9)*np.array([.56,.40,.085])*255,0,255)
    leaves=[(.44,.015,.69,.35),(.74,.12,.88,.33),(.20,.40,.475,.755),(.71,.39,.93,.71),(.055,.075,.205,.29)]
    def spray(w,h,W,H,main,sd):
        r=np.random.default_rng(sd); sh=Shot(w,h,-W/2,W/2,-H,.02,4); tw=(.16,.10,.075)
        for (x0,x1,ln) in main:
            n=26; f=np.linspace(0,1,n); pts=np.stack([x0+(x1-x0)*f+.02*np.sin(f*7+sd),-ln*f**1.0,.05*np.sin(f*5)],1); sh.draw(tubeg(pts,np.interp(f,[0,1],[.0065,.0016])),col=tw)
            for i in range(2,n):
                for sgn in (-1,1):
                    if r.random()<.12: continue
                    a=np.array(pts[i]); L=r.uniform(.05,.17)*(1-.35*f[i]); g=np.linspace(0,1,7); q=a+np.stack([sgn*L*np.sin(g*1.1)*1.0,-L*g*r.uniform(.55,1.1),L*.4*g*r.uniform(-1,1)],1); sh.draw(tubeg(q,.0015),col=tw)
                    for k in range(1,7,1):
                        if r.random()<.12: continue
                        c=leaves[r.integers(len(leaves))]; s=r.uniform(.036,.058); R_=rz(np.pi+r.uniform(-.8,.8)+sgn*.3)@ry(r.uniform(-1.0,1.0))@rx(r.uniform(-.5,.5)); br=r.uniform(.62,1.18); hue_=r.uniform(0,1)
                        co=np.array([1,1,1])*br*np.array([1.0,.88+.24*hue_,.8+.5*hue_])
                        sh.draw(one(quad(c,s,s*.82,bend=.2,cup=.12),R_,1,q[k]+[0,0,.004*k]),gold,NT,col=co)
        return sh.done(.8)
    at.put(G['birch_a'],spray(288,384,.86,1.15,[(0,-.05,1.08),(-.02,-.26,.82),(.02,.25,.86),(0,.12,.98),(0,-.14,.95)],3))
    at.put(G['birch_b'],spray(224,384,.60,1.03,[(0,.04,.98),(0,-.15,.75),(0,.15,.7)],8))
    # ---------- grass clumps from real blades
    T1,N1=Tx('grass_medium_01'); T2,N2=Tx('grass_medium_02'); TB,NB_=Tx('grass_bermuda_01')
    A=nodes('grass_medium_01',['tall','mid','small']); Lg=nodes('grass_medium_01',['large']); Tl=nodes('grass_medium_01',['tall']); B2=nodes('grass_medium_02',['']); 
    def clump(cell,W,H,items,sd,st=.9):
        x,y,w,h=G[cell]; r=np.random.default_rng(sd); sh=Shot(w,h,-W/2,W/2,-.012,H,4)
        for lib,Tq,Nq,n,s0,s1,spread,col in items:
            for i in range(n):
                p=lib[r.integers(len(lib))]; hh=p['P'][:,1].max(); s=r.uniform(s0,s1); xx=r.normal()*spread*W*.5; xx=np.clip(xx,-W*.27,W*.27)
                q=one(p,rz(-xx/W*r.uniform(.2,1.0))@ry(r.uniform(0,6.3)),s,(xx,-.01,r.uniform(-.06,.06))); g=np.clip(q['P'][:,1:2]/H,0,1); c=np.array(col(r))*(.66+.48*g**.7); sh.draw(q,Tq,Nq,col=c)
        rgb,a,n,o=sh.done(st); o=o*.6+.4
        nx=ndi.gaussian_filter(np.random.default_rng(sd).normal(size=(h,w)),(5,.9)); nx/=nx.std(); yy=np.arange(h)[::-1,None]; a=a*np.clip((yy-8-7*nx)/3.,0,1); return rgb,a,n,o
    gr=lambda r:np.array([1.05,1.12,.72])*r.uniform(.8,1.15)+np.array([.25,.1,0])*r.random()
    def lumtex(T,m): t=T.astype(np.float32).copy(); l=(t[...,:3]*[.3,.6,.1]).sum(-1,keepdims=True); l=l/np.median(l[t[...,3]>200]); t[...,:3]=np.clip(l.clip(.35,2)*np.array(m)*255,0,255); return t.astype(np.uint8)
    D1=lumtex(T1,(.365,.325,.205)); D2=lumtex(T2,(.385,.335,.215)); GB=lumtex(TB,(.24,.27,.12)); G2=lumtex(T2,(.27,.30,.135)); G1=lumtex(T1,(.225,.255,.105))
    one_=lambda r:np.array([1,1,1])*r.uniform(.7,1.2)*np.array([1+.12*r.normal(),1,1])
    at.put(G['grass_a'],clump('grass_a',.56,.49,[(Lg,G1,N1,8,1.1,1.7,.34,one_),(A,G1,N1,26,1.0,1.7,.38,one_),(B2,G2,N2,5,.55,.8,.3,one_),(Tl,D1,N1,5,1.1,1.5,.5,one_)],1))
    at.put(G['grass_b'],clump('grass_b',.56,.49,[(Lg,D1,N1,8,1.1,1.7,.34,one_),(A,D1,N1,30,1.0,1.8,.38,one_),(B2,D2,N2,6,.55,.8,.3,one_)],2))
    at.put(G['grass_c'],clump('grass_c',.40,.25,[(Lg,G1,N1,11,.7,1.15,.38,one_),(A,G1,N1,30,.6,1.0,.42,one_)],3))
    # tall seeding grass
    x,y,w,h=G['tall']; r=np.random.default_rng(5); sh=Shot(w,h,-.38,.38,-.01,.94,4)
    for i in range(16): p=B2[r.integers(len(B2))]; q=one(p,rz(r.uniform(-.2,.2))@ry(r.uniform(0,6)),r.uniform(.8,1.3),(r.uniform(-.1,.1),-.01,r.uniform(-.05,.05))); sh.draw(q,D2 if i%3 else G2,N2,col=np.array([1,1,1])*(.45+.7*np.clip(q['P'][:,1:2]/.6,0,1)))
    for i in range(12):
        a=r.uniform(-.34,.34); H=r.uniform(.55,.88); f=np.linspace(0,1,16); pts=np.stack([a*.3+a*f**1.7*.9,H*f,.05*np.sin(f*3+i)],1); sh.draw(tubeg(pts,.0017),col=(.38,.33,.20))
        for k in range(60):
            t=r.uniform(.70,1.0); j=int(t*15); c=pts[j]*(1-(t*15-j))+pts[min(j+1,15)]*(t*15-j); o=r.normal(size=3)*np.array([.011,.012,.011])*(1.25-t); sh.draw(ell(c+o,.0055,(.45,1.5,.45),3),col=np.array([.40,.345,.23])*r.uniform(.7,1.2))
    at.put(G['tall'],sh.done(.8))
    # ---------- heather: woody stems, tiny leaves, mauve bells
    def heather(cell,sd,bloom):
        x,y,w,h=G[cell]; r=np.random.default_rng(sd); sh=Shot(w,h,-.26,.26,-.01,.445,4)
        for i in range(46):
            a=r.uniform(-1,1); H=r.uniform(.20,.42)*(1-.38*a*a); f=np.linspace(0,1,14); pts=np.stack([a*.07+a*.15*f**1.2+.012*np.sin(f*6+i),H*f,r.uniform(-.09,.09)*f],1); sh.draw(tubeg(pts,np.interp(f,[0,1],[.0024,.0009])),col=(.17,.115,.08))
            for k in range(95):
                t=r.uniform(.12,1.0); j=min(int(t*13),12); c=pts[j]*(1-(t*13-j))+pts[j+1]*(t*13-j); 
                if t>.52 and r.random()<bloom: o=r.normal(size=3)*.0075; b=r.uniform(.6,1.25); sh.draw(ell(c+o,r.uniform(.0038,.0056),(.8,1.15,.8),3),col=np.array([.36,.205,.30])*b if r.random()<.8 else np.array([.46,.33,.39])*b)
                else: o=r.normal(size=3)*.006; sh.draw(ell(c+o,.0042,(.38,1.5,.38),3),col=np.array([.155,.175,.085])*r.uniform(.55,1.25) if r.random()<.75 else np.array([.26,.17,.10])*r.uniform(.7,1.2))
        return sh.done(.95)
    at.put(G['heather'],heather('heather',6,.85)); at.put(G['heather_b'],heather('heather_b',7,.18))
    # ---------- ferns straight from the photo atlas (fronds)
    TF,NF=Tx('fern_02')
    def frond(cell,uvr,m,sat):
        x,y,w,h=G[cell]; sh=Shot(w,h,-.5,.5,0,1,4); u0,v0,u1,v1=uvr; sh.draw(quad(uvr,1,1),TF,NF); rgb,a,n,o=sh.done(0); l=(rgb*[.3,.6,.1]).sum(-1,keepdims=True); return np.clip((l+(rgb-l)*sat)*np.array(m),0,1),a,n,o
    at.put(G['fern_a'],frond('fern_a',(.085,.105,.24,.955),(1.0,.92,.72),.75)); at.put(G['fern_b'],frond('fern_b',(.31,.02,.46,.765),(1.05,.93,.7),.75)); at.put(G['dead_fern'],frond('dead_fern',(.71,.105,.86,.90),(1.15,.80,.52),.2))
    # ---------- reeds
    x,y,w,h=G['reed']; r=np.random.default_rng(9); sh=Shot(w,h,-.62,.62,-.02,2.1,4)
    strips=[(.045,.02,.13,.75),(.11,.03,.175,.82),(.34,.23,.40,.72),(.865,.02,.94,.88)]
    def ribbon(pts,wd,uvr):
        n=len(pts); d=np.gradient(pts,axis=0); s_=np.stack([d[:,1],-d[:,0],d[:,2]*0],1); s_/=np.linalg.norm(s_,axis=1,keepdims=True)+1e-9; P=np.concatenate([pts-s_*wd[:,None],pts+s_*wd[:,None]]); f=np.linspace(0,1,n); U_=np.concatenate([np.stack([np.full(n,uvr[0]),uvr[3]+(uvr[1]-uvr[3])*f],1),np.stack([np.full(n,uvr[2]),uvr[3]+(uvr[1]-uvr[3])*f],1)])
        F=[[i,n+i,i+1] for i in range(n-1)]+[[n+i,n+i+1,i+1] for i in range(n-1)]; N=np.tile([0,0,1.],(2*n,1)); N[:n,0]=-.35;N[n:,0]=.35; return dict(P=P.astype(np.float32),N=N.astype(np.float32),UV=U_.astype(np.float32),F=np.array(F))
    def fib(c,sd):
        rr=np.random.default_rng(sd); n=ndi.gaussian_filter(rr.normal(size=(256,64)),(26,.8),mode='wrap'); n/=n.std(); n2=ndi.gaussian_filter(rr.normal(size=(256,64)),(9,6),mode='wrap'); n2/=n2.std(); u=np.abs(np.linspace(-1,1,64))[None]
        v=(1+.10*n+.07*n2)*(1-.32*np.exp(-(u/.09)**2)+.10*np.exp(-((u-.16)/.1)**2)); t=np.array(c)*v[...,None]; return np.concatenate([np.clip(t,0,1)*255,np.full((256,64,1),255)],2).astype(np.uint8)
    RT,RG=fib((.41,.36,.225),1),fib((.255,.29,.125),2); strips=[(.02,0,.98,1)]*4; N2f=np.full((256,64,3),(128,128,255),np.uint8)
    for i in range(44):
        a=r.uniform(-1,1); H=r.uniform(.8,1.75); f=np.linspace(0,1,14); lean=a*.35+r.normal()*.08; dr=r.uniform(0,.35)*np.sign(lean); pts=np.stack([a*.12+lean*f**1.6+dr*np.clip(f-.72,0,1)*1.3,H*f-abs(dr)*np.clip(f-.72,0,1)**1.5*2.2,np.full(14,r.uniform(-.1,.1))],1)
        wd=np.interp(f,[0,.25,.8,1],[.007,.011,.008,.0005])*r.uniform(.7,1.3); q=ribbon(pts,wd,strips[r.integers(4)]); sh.draw(q,RT if r.random()<.62 else RG,N2f,col=np.tile((.45+.6*f)[:,None],(2,1))*np.array([[1,1,1.]])*r.uniform(.75,1.15),cut=0)
    for i in range(9):
        a=r.uniform(-.8,.8); H=r.uniform(1.55,2.0); f=np.linspace(0,1,20); pts=np.stack([a*.1+a*.3*f**1.5,H*f,np.full(20,.1)],1); sh.draw(tubeg(pts,.0045),col=(.42,.35,.20))
        for k in range(230):
            t=r.uniform(.82,1.0); j=min(int(t*19),18); c=pts[j]*(1-(t*19-j))+pts[j+1]*(t*19-j); e=(1-t)/.18; o=np.array([r.normal()*.022*(e+.15)+.03*np.sign(a)*e,-r.uniform(0,.05),r.normal()*.02]); sh.draw(ell(c+o,.0065,(.35,2.2,.35),3),col=np.array([.30,.245,.18])*r.uniform(.6,1.3))
    at.put(G['reed'],sh.done(.8))
    # ---------- cottongrass
    r=np.random.default_rng(10); sh=Shot(128,256,-.12,.12,-.005,.475,4)
    for i in range(16): p=A[r.integers(len(A))]; sh.draw(one(p,rz(r.uniform(-.25,.25))@ry(r.uniform(0,6)),r.uniform(.7,1.),(r.uniform(-.04,.04),-.005,0)),G1,N1,col=(.9,.9,.9))
    for i in range(6):
        a=(i-2.5)/3; H=r.uniform(.30,.43); f=np.linspace(0,1,12); pts=np.stack([a*.02+a*.07*f**1.5,H*f,np.full(12,.02)],1); sh.draw(tubeg(pts,.0013),col=(.27,.27,.13))
        for k in range(170):
            v=r.normal(size=3); v/=np.linalg.norm(v); rr=.017*r.random()**.4; c=pts[-1]+[0,-.004,0]+v*rr*np.array([.95,1.0,.95])+np.array([.006,-.006,0])*rr/.017; ln=ell(c,.0042,(.30,1.7,.30),3); sh.draw(ln,col=np.array([.80,.79,.755])*r.uniform(.8,1.12))
    at.put(G['cotton'],sh.done(.6))
    # ---------- harebell (blue, nodding)
    r=np.random.default_rng(11); sh=Shot(128,256,-.10,.10,-.005,.395,4)
    for i in range(14): p=A[r.integers(len(A))]; sh.draw(one(p,rz(r.uniform(-.3,.3))@ry(r.uniform(0,6)),r.uniform(.5,.9),(r.uniform(-.03,.03),-.005,-.02)),G1,N1,col=(.9,.95,.9))
    for i in range(6):
        a=(i-2.5)/3; H=r.uniform(.21,.35); f=np.linspace(0,1,14); pts=np.stack([a*.015+a*.05*f**1.4,H*f,np.full(14,.02)],1); hk=np.array([[np.sign(a+.01)*.009*np.sin(t),.006*np.sin(2*t)-.010*(1-np.cos(t)),0] for t in np.linspace(0,2.2,6)]); pts=np.concatenate([pts,pts[-1]+hk]); sh.draw(tubeg(pts,.0009),col=(.22,.25,.13))
        for (c,s) in ((pts[-1],1.0),(pts[9]+[np.sign(a+.01)*.012,-.004,.004],.75)):
            P=[];N=[];F=[];n=7;m=15
            for y_ in range(n):
                g=y_/(n-1); R0=.011*s*np.interp(g,[0,.15,.6,.85,1],[.12,.62,.86,1.0,1.38])
                for k in range(m): th=k*2*np.pi/m; pet=1+.10*np.cos(5*th)*g**3; P.append([R0*pet*np.cos(th),-.021*s*g+(.004*s*np.cos(5*th) if y_==n-1 else 0)*-1,R0*pet*np.sin(th)]); N.append([np.cos(th),.25,np.sin(th)])
            for y_ in range(n-1):
                for k in range(m): a0,b0=y_*m+k,y_*m+(k+1)%m; F+=[[a0,b0,a0+m],[b0,b0+m,a0+m]]
            g=np.repeat(np.linspace(0,1,n),m)[:,None]; P=np.array(P)@rz(np.sign(a+.01)*.25).T+c; sh.draw(dict(P=P.astype(np.float32),N=np.array(N,np.float32),UV=np.full((len(P),2),.5,np.float32),F=np.array(F)),col=np.array([.27,.27,.62])*(.75+.5*g))
    at.put(G['harebell'],sh.done(.6))
    # ---------- celandine (real scan), brambly nettle
    T,NT=Tx('celandine_01'); L_=nodes('celandine_01',['a_LOD0','b_LOD0','c_LOD0','d_LOD0','e_LOD0']); sh=Shot(256,192,-.21,.21,-.004,.31,4); r=np.random.default_rng(13)
    for i in range(7):
        p=L_[i%len(L_)]; s=.175/max(p['P'][:,1].max(),1e-3)*r.uniform(.7,1.1); q=one(p,rx(.35)@ry(r.uniform(0,6)),s,((i-3)*.022,0,r.uniform(-.03,.03))); sh.draw(q,T,NT,col=np.array([.85,.88,.8])*(.5+.6*np.clip(q['P'][:,1:2]/.16,0,1)))
    at.put(G['celandine'],sh.done(.8))
    T,NT=Tx('nettle_plant'); L_=nodes('nettle_plant',['medium','tall']); sh=Shot(256,224,-.34,.34,-.01,.585,4)
    for i in range(8):
        p=L_[i%len(L_)]; s=.50/np.ptp(p['P'],axis=0).max()*r.uniform(.75,1.05); q=one(p,rx(.1)@ry(r.uniform(0,6)),s,((i-3.5)*.055,0,r.uniform(-.05,.05))); sh.draw(q,T,NT,col=np.array([.85,.88,.8])*(.45+.6*np.clip(q['P'][:,1:2]/.4,0,1)))
    at.put(G['bramble'],sh.done(.9))
    # ---------- single blades for the blade-mesh clump, mushroom colour ramp, seed/leaf litter
    f=np.linspace(0,1,16)
    for cell,TT in (('blade',RG),('bladedry',RT)):
        sh=Shot(64,256,-.5,.5,0,1,4); pts=np.stack([np.zeros(16),f,np.zeros(16)],1); q=ribbon(pts,np.interp(f,[0,.3,.75,1],[.30,.42,.30,.02]),strips[1]); sh.draw(q,TT,N2f,col=np.tile((.75+.45*f)[:,None],(2,1))*np.ones((1,3)),cut=0); at.put(G[cell],sh.done(0))
    yy,xx=np.mgrid[0:128,0:128]/127.; n=ndi.gaussian_filter(np.random.default_rng(3).normal(size=(128,128)),(1,5)); n/=n.std(); n2=ndi.gaussian_filter(np.random.default_rng(4).normal(size=(128,128)),3); n2/=n2.std()
    cap=np.array([.30,.155,.075])*(1+.10*n[...,None])*(1.35-.6*yy[...,None]); spots=np.clip(n2-1.7,0,1)*1.1; cap=cap*(1-spots[...,None])+np.array([.7,.66,.56])*spots[...,None]; stem=np.array([.62,.56,.46])*(1+.05*n[...,None])*(1.05-.35*yy[...,None])
    m=np.where((yy<.5)[...,None],cap,stem); x,y,w,h=G['shroom']; at.rgb[y:y+h,x:x+w]=np.clip(m,0,1); at.a[y:y+h,x:x+w]=1
    x,y,w,h=G['seed']; sh=Shot(w,h,-.5,.5,-.5,.5,4); T,NT=Tx('shrub_01'); r=np.random.default_rng(21)
    for i in range(110):
        c=leaves[r.integers(len(leaves))]; s=r.uniform(.05,.085); rr=.44*r.random()**.6;t=r.uniform(0,6.28); sh.draw(one(quad(c,s,s*.82,bend=.2,cup=.2),rz(r.uniform(0,6.3))@rx(r.uniform(-.7,.7)),1,(rr*np.cos(t),rr*np.sin(t),i*.0006)),gold,NT,col=np.array([1,1,1])*r.uniform(.45,1.1)*np.array([1,.8+.3*r.random(),1]))
    at.put(G['seed'],sh.done(.8))
    A,N=at.save('foliage_ground',q=78,ql=70,gain=1.2)
    bg=np.array([.62,.68,.76]); v=A[...,:3]*A[...,3:]+bg*(1-A[...,3:]); Image.fromarray((np.concatenate([v**.8,N],1)*255).astype(np.uint8)).save(f'{TMP}/v.png')
    json.dump({k:[c/AT for c in v] for k,v in G.items()},open(f'{TMP}/foliage_broad.json','w'))
if __name__=='__main__': main()
