import sys, os; sys.argv=[sys.argv[0]]+sys.argv[1:]
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sculpt import *
import sculpt; v,f,vj,fj=sculpt.v,sculpt.f,sculpt.vj,sculpt.fj
from clay import normals
A=lambda *x: np.array(x,float)
LATE=dict(); S_=[None]
# ================================================================== skeleton (all joints axis-aligned at rest)
zs_=SP[:,0]; sy=lambda z: float(np.interp(z,zs_,SP[:,1]))
J=[]; JN={}
def joint(n,par,p): JN[n]=len(J); J.append((n,JN[par] if par else -1,np.array(p,float)))
joint('root',None,(0,0,0)); joint('hips','root',(0,sy(-1.7),-1.7)); joint('spine','hips',(0,sy(-.6),-.6)); joint('chest','spine',(0,sy(.7),.7))
nz=[2.25,2.85,3.4,3.9,4.4,4.85]; pr_='chest'
for i,z in enumerate(nz): joint('neck%d'%(i+1),pr_,(0,sy(z),z)); pr_='neck%d'%(i+1)
joint('head',pr_,HO); JAWP=H2W((0,-.17,.20)); joint('jaw','head',JAWP); EYE=np.array([.292,.118,.645]); EW=H2W(EYE)
for sd,sg in (('l',1),('r',-1)): joint('eye_'+sd,'head',EW*[sg,1,1]); joint('lid_'+sd,'head',EW*[sg,1,1])
tz=[-2.6,-3.6,-4.6,-5.6,-6.6,-7.6,-8.6,-9.6]; pr_='hips'
for i,z in enumerate(tz): joint('tail%d'%(i+1),pr_,(0,sy(z),z)); pr_='tail%d'%(i+1)
for sd,sg in (('l',1),('r',-1)):
    m=A(sg,1,1); joint('fl_upper_'+sd,'chest',A(*FL[0])*m); joint('fl_lower_'+sd,'fl_upper_'+sd,A(*FL[1])*m); joint('fl_foot_'+sd,'fl_lower_'+sd,A(*FL[2])*m); joint('fl_toe_'+sd,'fl_foot_'+sd,A(.96,.14,1.72)*m)
    joint('hl_upper_'+sd,'hips',A(*HL[0])*m); joint('hl_lower_'+sd,'hl_upper_'+sd,A(*HL[1])*m); joint('hl_foot_'+sd,'hl_lower_'+sd,A(*HL[2])*m); joint('hl_toe_'+sd,'hl_foot_'+sd,A(.90,.16,-1.60)*m)
    joint('w_upper_'+sd,'chest',A(*WG['sh'])*m); joint('w_fore_'+sd,'w_upper_'+sd,A(*WG['el'])*m); joint('w_hand_'+sd,'w_fore_'+sd,A(*WG['wr'])*m)
    for k in range(4):
        pp='w_hand_'+sd
        for q_ in range(1,3) if k==3 else range(1,3): n='w_f%d%s_'%(k+1,'ab'[q_-1])+sd; joint(n,pp,A(*WF[k][0 if q_==1 else 2 if k==0 else 1+0])*m if q_==1 else A(*WF[k][1])*m); pp=n
NJ=len(J); JP_=np.array([j[2] for j in J]); log('joints',NJ)
# ================================================================== weights
def segpar(P,a,b): ab=b-a; t=np.clip(((P-a)@ab)/(ab@ab),0,1); return t,np.linalg.norm(P-a-t[:,None]*ab,axis=1)
def chain(P,pts,names,rad,soft):
    """weights along a joint chain; returns per-joint dict and distance"""
    n=len(pts)-1; d=np.full((len(P),n),1e9); tt=np.zeros((len(P),n))
    for i in range(n): tt[:,i],d[:,i]=segpar(P,pts[i],pts[i+1])
    i=np.argmin(d,1); r=np.arange(len(P)); t=tt[r,i]; D=d[r,i]; L=np.linalg.norm(np.diff(pts,axis=0),axis=1); W=np.zeros((len(P),NJ)); 
    for k in range(n):
        m=i==k; s=t[m]*L[k]; w=np.zeros((m.sum(),3)); w[:,1]=1
        if k>0: f=np.clip(.5-.5*s/soft[k],0,.5); f=f*f*(3-2*f)*1.0 if False else f; w[:,0]=f; w[:,1]-=f
        if k<n-1: f=np.clip(.5-.5*(L[k]-s)/soft[k+1],0,.5); w[:,2]=f; w[:,1]-=f
        idx=np.where(m)[0]
        for o,kk in ((0,k-1),(1,k),(2,k+1)):
            if 0<=kk<n: np.add.at(W,(idx,JN[names[kk]]),w[:,o])
    R=np.array(rad); rr=R[i]+(R[i+1]-R[i])*t; return W,D-rr
SPN=['tail%d'%i for i in range(8,0,-1)]+['hips','spine','chest']+['neck%d'%i for i in range(1,7)]
spz=[-10.7]+tz[::-1]+[-1.7,-.6,.7]+nz+[5.45]; 
def weights(P):
    """P on the +X side"""
    pts=np.array([[0,sy(z),z] for z in spz]); 
    # spine by projection on z: joints own the stretch in front of them
    names=['tail8']+SPN[0:8][0:0]; W=np.zeros((len(P),NJ))
    # segment k between spz[k] and spz[k+1] belongs to: tails own the stretch BEHIND them
    own=['tail8','tail7','tail6','tail5','tail4','tail3','tail2','tail1','hips','hips','spine','chest','neck1','neck2','neck3','neck4','neck5','neck6']
    own=own[:len(spz)-1]; zz=P[:,2].copy(); 
    # lean the slicing planes along the raised neck
    neck=np.clip((zz-2.2)/.8,0,1); zz=zz+neck*np.clip((P[:,1]-np.interp(P[:,2],zs_,SP[:,1]))*.55,-.5,.5)
    c=np.array([(spz[k]+spz[k+1])/2 for k in range(len(own))]); k=np.clip(np.searchsorted(c,zz)-1,0,len(own)-2); f=np.clip((zz-c[k])/(c[k+1]-c[k]),0,1); f=f*f*(3-2*f)
    r=np.arange(len(P)); 
    for kk in range(len(own)-1):
        m=k==kk; W[m,JN[own[kk]]]+=1-f[m]; W[m,JN[own[kk+1]]]+=f[m]
    dT=np.array([1e9]*len(P)); lz=(P[:,1]-HO[1])*(-hs)+(P[:,2]-HO[2])*hc; ly=(P[:,1]-HO[1])*hc+(P[:,2]-HO[2])*hs
    h=np.clip((lz+.10)/.35,0,1)*(ly>-1.0); h=h*h*(3-2*h); W*=(1-h)[:,None]; W[:,JN['head']]+=h
    base=evalp(P,SP,np.zeros((0,16))+0. if False else PR[:8],np.array([[0,0,.05,0,-90,0,0,-90,1,.1,.1,1,1,1,0,0,0,0]],float)[:, :HP.shape[1]],HO,hc,hs,0)
    G=[(W,base)]
    G.append(chain(P,np.array([FL[0],FL[1],FL[2],(.96,.14,1.72),(.96,.08,2.1)]),['fl_upper_l','fl_lower_l','fl_foot_l','fl_toe_l'],[.40,.26,.15,.12,.07],[.3,.22,.12,.08]))
    G.append(chain(P,np.array([HL[0],HL[1],HL[2],(.90,.16,-1.60),(.90,.08,-1.1)]),['hl_upper_l','hl_lower_l','hl_foot_l','hl_toe_l'],[.54,.31,.17,.14,.08],[.3,.26,.14,.08]))
    G.append(chain(P,np.array([WG['sh'],WG['el'],WG['wr'],(4.9,3.62,1.6)]),['w_upper_l','w_fore_l','w_hand_l'],[.30,.155,.115,.1],[.3,.22,.14]))
    D=np.stack([g[1] for g in G],1); k_=.16; e=np.exp(-np.clip(D-D.min(1,keepdims=True),0,5)/k_*1.6); e/=e.sum(1,keepdims=True); 
    return sum(g[0]*e[:,i:i+1] for i,g in enumerate(G))
# ================================================================== collect geometry (left side + centre), mirrored at the end
parts=[]  # v,n,f,W,part,flow(3),scale
def add(v,f,W,part,n=None,flow=None,mirror=True): parts.append(dict(s=(S_[0] if S_[0] is not None and len(S_[0])==len(v) else np.zeros(len(v))),v=np.asarray(v,float),f=np.asarray(f,int),W=W,p=part,n=n if n is not None else normals(np.asarray(v,float),np.asarray(f,int)),flow=flow,mirror=mirror))
def one(n,name): W=np.zeros((n,NJ)); W[:,JN[name]]=1; return W
def grad(P,part,HPx=HP,e=.006):
    g=np.stack([evalp(P+d*e,SP,PR,HPx,HO,hc,hs,part)-evalp(P-d*e,SP,PR,HPx,HO,hc,hs,part) for d in np.eye(3)],1); return g/np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-9)
def half(v,f):
    k=~((v[f,0]<=0).all(1)); f=f[k]; v=v.copy(); v[v[:,0]<.004,0]=0; u,inv=np.unique(f,return_inverse=True); return v[u],inv.reshape(-1,3)
def deci(v,f,n): 
    o,g=fast_simplification.simplify(v.astype(np.float32),f.astype(np.int32),target_count=n,agg=3); return o.astype(float),g
vb,fb=half(v,f); lz=(vb[:,1]-HO[1])*(-hs)+(vb[:,2]-HO[2])*hc; isH=(lz[fb]>-.05).all(1)&(vb[fb][:,:,2]>4.9).all(1)
def sub(v,f): u,inv=np.unique(f,return_inverse=True); return v[u],inv.reshape(-1,3)
# decimate body and head at different densities by scaling space around the head first
sc=1+np.clip((lz+.2)/.5,0,1)*(vb[:,2]>4.6)*1.4+np.exp(-((vb[:,1]-.2)/.35)**2)*.5
def dec_nonuni(v,f,n,s):
    o,g=fast_simplification.simplify((v*s[:,None]).astype(np.float32),f.astype(np.int32),target_count=n,agg=2); tr=cKDTree(v*s[:,None]); _,i=tr.query(o); return v[i],g
c=np.array([0,HO[1],HO[2]]); vs=vb-c
def warp(v): d=v-c; r=np.linalg.norm(d,axis=1,keepdims=True); return c+d*(1+1.2*np.exp(-(r/1.6)**2))
o,g=fast_simplification.simplify(warp(vb).astype(np.float32),fb.astype(np.int32),target_count=9200,agg=6); _,i=cKDTree(warp(vb)).query(o); vb=vb[i]; fb=g; k=(fb[:,0]!=fb[:,1])&(fb[:,1]!=fb[:,2])&(fb[:,0]!=fb[:,2]); fb=fb[k]
vb[vb[:,0]<.012,0]=0; vb,fb=sub(vb,fb); add(vb,fb,weights(vb),0,grad(vb,0)); log('body lod',len(fb))
vj_,fj_=half(vj,fj); vj_,fj_=deci(vj_,fj_,1300); vj_[vj_[:,0]<.012,0]=0; add(vj_,fj_,one(len(vj_),'jaw'),1,grad(vj_,1,JP)); log('jaw lod',len(fj_))
def frames(P):
    T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); N=np.cross(T[0],[.3,1,.2]); N/=np.linalg.norm(N); Ns=[N]
    for i in range(1,len(P)): N=Ns[-1]-T[i]*(Ns[-1]@T[i]); N/=np.linalg.norm(N); Ns.append(N)
    N=np.array(Ns); return T,N,np.cross(T,N)
def tubeg(P,R,sides=8,fl=1.0,up=None,cap_=True):
    S_[0]=np.concatenate([np.repeat(np.linspace(0,1,len(P)),sides),[1.]*bool(cap_)])
    P=np.asarray(P,float);R=np.asarray(R,float); T,N,B=frames(P)
    if up is not None: up=np.asarray(up,float); N=up-T*(T@up)[:,None]; N/=np.linalg.norm(N,axis=1,keepdims=True); B=np.cross(T,N)
    a=np.arange(sides)/sides*2*np.pi; v=[];n=[]
    for i in range(len(P)): v.append(P[i]+R[i]*(np.cos(a)[:,None]*N[i]+np.sin(a)[:,None]*B[i]*fl))
    v=np.vstack(v); f=[]
    for i in range(len(P)-1):
        for j in range(sides): a0=i*sides+j;a1=i*sides+(j+1)%sides;b0=a0+sides;b1=a1+sides; f+=[(a0,a1,b0),(a1,b1,b0)]
    if cap_: v=np.vstack([v,P[-1:]+T[-1:]*R[-1]]); k=len(v)-1; f+=[((len(P)-1)*sides+j,(len(P)-1)*sides+(j+1)%sides,k) for j in range(sides)]
    f=np.array(f); nn=normals(v,f); cen=np.vstack([np.repeat(P,sides,0)]+([P[-1:]] if cap_ else [])); 
    if ((v-cen)*nn).sum()<0: f=f[:,::-1]
    return v,f
# ---- the broken-ring horns
t=np.linspace(0,1,26); ang=np.radians(-42)-t*np.radians(262); Rr=.62*(1-.10*t); cx=np.array([.205,.36,.20])+np.array([0,.53,-.50]); 
hx=.205+.30*np.sin(np.clip(t*1.25,0,1)*np.pi*.62)-.04*t; P=np.stack([hx,cx[1]+np.sin(ang)*Rr*1.02,cx[2]+np.cos(ang)*Rr*1.10],1); P[0]=[.205,.27,.22]; R=.112*(1-t**1.5*.90)*(1+.05*np.cos(t*70)); add(*tubeg(H2W(P),R*HK,10),one(261,'head'),2)
def spike(a,b,bend,r,name,part=2,n=5,sides=6,fl=1.,W=None,up=None,hd=True):
    a,b,bend=map(lambda x:np.asarray(x,float),(a,b,bend)); t=np.linspace(0,1,n)[:,None]; P=a*(1-t)**2+2*t*(1-t)*((a+b)/2+bend)+b*t*t; R=r*(1-t[:,0]**1.3*.93); 
    if hd: P=H2W(P); R=R*HK
    v,f=tubeg(P,R,sides,fl,up); add(v,f,one(len(v),name) if W is None else W(v),part)
for a,b,bd,r in (((.30,.16,.14),(.62,.20,-.50),(.06,-.03,0),.062),((.33,.00,.06),(.62,-.06,-.48),(.07,-.02,0),.055),((.33,-.16,.08),(.54,-.34,-.34),(.05,-.02,0),.045),((.27,.30,.72),(.36,.42,.50),(.02,.02,0),.036),((.245,.26,.92),(.30,.35,.74),(.01,.02,0),.026)): spike(a,b,bd,r,'head')
for z in (.86,1.04,1.22): spike((0,.255-.13*(z-.86)/.5,z),(0,.40-.18*(z-.86)/.5,z-.15),(0,.01,.02),.036,'head',fl=.6)
for a,b,r in (((.262,-.33,.42),(.36,-.50,.14),.045),((.225,-.34,.66),(.28,-.50,.46),.035),((0,-.39,1.30),(0,-.55,1.16),.036),((0,-.375,1.08),(0,-.50,.94),.028)): spike(a,b,(0,-.01,0),r,'jaw')
# ---- teeth
rng_=np.random.default_rng(3); 
for i,z in enumerate(np.linspace(.62,1.47,11)):
    x=np.interp(z,[.5,.9,1.4,1.52],[.262,.215,.150,.120]); L=(.062+.055*(i%3==1)+.075*np.exp(-((z-1.38)/.09)**2))*(1+.15*rng_.normal()); spike((x,-.105,z),(x*.97+.004,-.125-L*1.35,z-.012),(.004,0,.01),.021+.008*(i%3==1),'head',4,4,5)
for i,z in enumerate(np.linspace(.60,1.40,10)):
    x=np.interp(z,[.5,.9,1.3,1.42],[.232,.182,.112,.092]); L=(.055+.05*(i%3==0)+.065*np.exp(-((z-1.38)/.08)**2))*(1+.15*rng_.normal()); spike((x,-.175,z),(x*1.03+.006,-.155+L*1.25,z-.012),(.004,0,.01),.019+.008*(i%3==0),'jaw',4,4,5)
for x in (.03,.08): spike((x,-.095,1.565-x*.3),(x,-.195,1.575-x*.3),(0,0,.005),.020,'head',4,4,5); spike((x,-.205,1.43-x*.3),(x,-.125,1.44-x*.3),(0,0,.005),.017,'jaw',4,4,5)
# tongue
t=np.linspace(0,1,9); v_,f_=tubeg(H2W(np.stack([0*t,-.175+.015*np.sin(t*3.1),.30+t*1.0],1)),(.085*(1-t**3*.7)+.006)*HK,8,.42,(1,0,0)); add(v_,f_,one(len(v_),'jaw'),7,mirror=False)
# ---- claws
for toes,nm,L in ((toesF,'fl',.24),(toesH,'hl',.28)):
    for e,a in toes:
        d=np.array([math.sin(a),0,math.cos(a)]); b=e+d*(L)+np.array([0,-.035,0]); spike(e-d*.02+np.array([0,.012,0]),b,(0,.055,0),.052 if abs(a)<3 else .042,nm+('_toe_l' if abs(a)<3 else '_foot_l'),3,5,6,hd=False)
spike(A(4.75,3.62,1.70),A(4.86,3.40,2.12),(0,.06,.03),.055,'w_hand_l',3,5,6,hd=False)
# ---- wing fingers
for k in range(4):
    P=cr(np.array(WF[k]),6); s=np.linspace(0,1,len(P)); R=(.092-.012*k)*(1-s**.8*.80)+.022*np.exp(-((s-1/3)/.05)**2); v_,f_=tubeg(P,R,6); W,_=chain(v_,np.array([WF[k][0],WF[k][1],WF[k][3]]),['w_f%da_l'%(k+1),'w_f%db_l'%(k+1)],[.1,.05,.02],[.2,.3]); 
    add(v_,f_,W,0)
# ---- back plates: slivers of shell, in a line from skull to tail tip
zsp=list(np.linspace(4.95,2.98,9))+list(np.linspace(1.15,-9.9,34)); 
for i,z in enumerate(zsp):
    y=sy(z); top=y+np.interp(z,zs_,SP[:,3]); 
    for _ in range(8): 
        d=evalp(A([0,top,z]),SP,PR,HP,HO,hc,hs,0)[0] if False else evalp(np.array([[0,top,z]]),SP,PR,HP,HO,hc,hs,0)[0]; top-=d*.9
    h_=.34*np.interp(z,[-10,-8,-3,.5,1.2,2.9,4,5],[.45,.55,1.0,1.1,.75,.7,.85,.6])*(1+.12*math.sin(i*2.3)); sl=(sy(z+.1)-sy(z-.1))/.2
    a=A(0,top-.06,z+.10); b=A(0,top+h_*.95,z-h_*.85+sl*0); spike(a,b,(0,h_*.10,h_*.12),h_*.36,None,6,6,8,.34,W=lambda v:weights(np.abs(v)*[1,0,0]+v*[0,1,1]) ,up=(0,.6,.8),hd=False); parts[-1]['mirror']=False
# tail blade: the ring again, broken open at the back
for sg in (1,):
    t=np.linspace(0,1,14); a=np.pi*.5+t*np.pi*.86; P=np.stack([np.sin(a-np.pi/2)*.42*(1-.12*t),0*t+1.62+.02*t,-10.42-.42+np.cos(a-np.pi/2)*.42],1); P[0,0]=.0; v_,f_=tubeg(P,.085*(1-t**1.6*.93),6,.45,(0,1,0)); add(v_,f_,one(len(v_),'tail8'),6)
# ---- eyelids
def cap_shell(c,r,th0,th1,nu,nv,name,tilt):
    v=[];f=[]
    for i in range(nv+1):
        th=th0+(th1-th0)*i/nv
        for j in range(nu+1): ph=np.pi*(j/nu); p=np.array([np.sin(ph)*np.cos(th),np.sin(ph)*np.sin(th),np.cos(ph)])*r; v.append(p)
    for i in range(nv):
        for j in range(nu): a=i*(nu+1)+j; f+=[(a,a+1,a+nu+1),(a+1,a+nu+2,a+nu+1)]
    v=np.array(v); w=H2W(v/HK*1.0+c); f=np.array(f); nn=normals(w,f); 
    if ((w-H2W(np.array(c)))*nn).sum()<0: f=f[:,::-1]
    add(w,f,one(len(w),name),0)
ER=.098; cap_shell(EYE,ER*1.10,np.radians(38),np.radians(150),10,6,'lid_l',0); cap_shell(EYE,ER*1.09,np.radians(-140),np.radians(-46),10,4,'head',0)
log('parts',len(parts),'tris(half)',sum(len(p['f']) for p in parts))
# ================================================================== membranes
MV=[];MF=[];MW=[];MA=[];ME=[]
def fing(k,t): P=cr(np.array(WF[k]),12); s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]); s/=s[-1]; return np.stack([np.interp(t,s,P[:,i]) for i in range(3)],-1)
def fw(k,P): return chain(P,np.array([WF[k][0],WF[k][1],WF[k][3]]),['w_f%da_l'%(k+1),'w_f%db_l'%(k+1)],[.1,.05,.02],[.2,.3])[0]
def panel(Pa,Pb,Wa,Wb,nt,nu,scal,arch):
    base=len(MV) and sum(len(x) for x in MV); base=base or 0; V=[];W=[];Q=[]
    t=np.linspace(0,1,nt)
    for i in range(nt):
        for j in range(nu):
            u=j/(nu-1); s=math.sin(math.pi*u); k=scal*s*t[i]**2.2; ii=t[i]*(1-k); q=ii*(nt-1); a=min(int(q),nt-2); fr=q-a; pa=Pa[a]*(1-fr)+Pa[a+1]*fr; pb=Pb[a]*(1-fr)+Pb[a+1]*fr; wa=Wa[a]*(1-fr)+Wa[a+1]*fr; wb=Wb[a]*(1-fr)+Wb[a+1]*fr
            p=pa*(1-u)+pb*u; p=p+np.array([0,arch*s*min(1,t[i]*2),0]); V.append(p); W.append(wa*(1-u)+wb*u); Q.append((s*min(1,t[i]*1.6),t[i],u))
    F=[]
    for i in range(nt-1):
        for j in range(nu-1): a=base+i*nu+j; F+=[(a,a+1,a+nu),(a+1,a+nu+1,a+nu)]
    MV.append(np.array(V)); MF.append(np.array(F)); MW.append(np.array(W)); ME.append(np.array(Q))
nt=15; t=np.linspace(0,1,nt); FP=[fing(k,t) for k in range(4)]; FW=[fw(k,FP[k]) for k in range(4)]
for k in range(3): panel(FP[k],FP[k+1],FW[k],FW[k+1],nt,8,.20-.03*k,.10)
el=A(*WG['el']); E_=np.stack([el*(1-s)+A(2.75,3.02,-3.35)*s for s in t]); WE=np.zeros((nt,NJ)); 
for i,s in enumerate(t): WE[i,JN['w_fore_l']]=(1-s)*.6+.05; WE[i,JN['w_upper_l']]=(1-s)*.4+.10*s; WE[i,JN['w_f4a_l']]=.35*s; WE[i,JN['w_f4b_l']]=.10*s; WE[i,JN['spine']]=.10*s; WE[i,JN['hips']]=.25*s; WE[i]/=WE[i].sum()
Bd=np.stack([A(.70,2.98,.95)*(1-s)+A(.50,2.72,-2.25)*s for s in t]); 
for i in range(nt):
    for _ in range(6): d=evalp(Bd[i:i+1],SP,PR,HP,HO,hc,hs,0)[0]; Bd[i,0]-=(d+.05)*.8
WB=weights(Bd); WB[:, [JN[n] for n in JN if n.startswith('fl_') or n.startswith('hl_')]]*=.2; WB/=WB.sum(1,keepdims=True)
# F4 to elbow line: at the top it runs down the forearm
fore=np.stack([A(*WG['wr'])*(1-s)+el*s for s in np.linspace(0,1,nt)]); 
panel(FP[3],E_,FW[3],WE,nt,9,.16,.10); panel(E_,Bd,WE,WB,nt,8,.10,.05)
# forearm web: triangle wrist-elbow is already closed by the panel's first row (wrist to elbow); leading edge web:
arm=np.stack([A(*WG['sh'])*(1-2*s)+el*2*s if s<=.5 else el*(2-2*s)+A(*WG['wr'])*(2*s-1) for s in t]); lead=np.stack([A(.55,3.02,1.95)*(1-s)+A(4.75,3.63,1.72)*s-np.array([0,.03,.42*math.sin(math.pi*s)]) for s in t]); 
Wa=weights(arm+[0,.02,0]); Wl=np.zeros((nt,NJ)); 
for i,s in enumerate(t): Wl[i,JN['w_hand_l']]=max(0,s*2-1)*.5; Wl[i,JN['w_fore_l']]=s*(1-max(0,s*2-1)*.5); Wl[i,JN['w_upper_l']]=(1-s)*.6; Wl[i,JN['chest']]=(1-s)*.4; Wl[i]/=Wl[i].sum()
panel(arm,lead,Wa,Wl,nt,4,.0,.0)
MV=np.vstack(MV);MF=np.vstack(MF);MW=np.vstack(MW);ME=np.vstack(ME); mn=normals(MV,MF); fl=mn[:,1]<0; 
fn=np.cross(MV[MF[:,1]]-MV[MF[:,0]],MV[MF[:,2]]-MV[MF[:,0]]); MF[fn[:,1]<0]=MF[fn[:,1]<0][:,::-1]; mn=normals(MV,MF); log('membrane',len(MF))
# ================================================================== saddle and harness
TK=[]
@njit(cache=True)
def ray_(dx,dy,z,y,SP,PRb,HP,HO,hc,hs):
    r=1.6
    for _ in range(24):
        e=full(abs(dx*r),y+dy*r,z,SP,PRb,HP,HO,hc,hs,0); r-=e*.8
        if abs(e)<.002: break
    return r
def surf_r(z,th,off=0,tilt=0):
    """distance out from the spine at angle th (0=up) to the skin"""
    y=sy(z); d=np.array([math.sin(th),math.cos(th),0]); r=1.6
    r=ray_(d[0],d[1],z,y,SP,PR[:8],HP,HO,hc,hs)
    return np.array([0,y,z])+d*(r+off)
def addt(v,f,W,part,col): TK.append(dict(v=np.asarray(v,float),f=np.asarray(f),W=W,p=part,c=col))
def bandW(v): return weights(np.stack([np.abs(v[:,0]),v[:,1],v[:,2]],1)) 
def bodyW(v):
    W=bandW(v); bad=[JN[n] for n in JN if n[:3] in('fl_','hl_','w_u','w_f','w_h')]; W[:,bad]=0; W/=W.sum(1,keepdims=True); return W
def strap(zf,w=.13,th=.022,n=56,a0=-np.pi,a1=np.pi,closed=True):
    v=[];f=[]
    for i in range(n+(0 if closed else 1)):
        a=a0+(a1-a0)*i/n; z=zf(a)
        for dz,o in ((-w/2,.004),(-w/2,th),(w/2,th),(w/2,.004)): v.append(surf_r(z+dz,a,o))
    m=n if closed else n+1
    for i in range(n):
        for k in range(3): a=i*4+k;b=((i+1)%m)*4+k; f+=[(a,a+1,b),(a+1,b+1,b)]
    v=np.array(v);f=np.array(f); nn=normals(v,f); c=np.array([[0,sy(p[2]),p[2]] for p in v]); 
    if ((v-c)*nn).sum()<0: f=f[:,::-1]
    addt(v,f,bodyW(v),8,(.16,.095,.055))
strap(lambda a:2.02-.05*(1-math.cos(a))); strap(lambda a:2.74-.10*(1-math.cos(a)),.11)
# seat
nu,nv=17,15; v_=[]; th=1.02
for i in range(nv):
    s=i/(nv-1); z=1.52+s*1.18
    for j in range(nu):
        u=j/(nu-1)*2-1; prof=.075+.20*math.exp(-((s-.04)/.13)**2)*(1-.55*u*u)+.17*math.exp(-((s-.97)/.10)**2)*(1-.75*u*u)+.03*math.cos(u*1.5); wid=th*(.92-.25*abs(s-.45)); e=max(abs(u)**6,(abs(2*s-1))**10); v_.append(surf_r(z,u*wid,prof*(1-e*.88)+.01))
f_=[]
for i in range(nv-1):
    for j in range(nu-1): a=i*nu+j; f_+=[(a,a+1,a+nu),(a+1,a+nu+1,a+nu)]
v_=np.array(v_); f_=np.array(f_); nn=normals(v_,f_); f_=f_ if nn[:,1].mean()>0 else f_[:,::-1]; addt(v_,f_,bodyW(v_),8,(.20,.105,.055))
top=surf_r(2.62,0,.20)
for sg in (1,-1): v_,f_=tubeg(np.array([top+[sg*.02,-.05,0],top+[sg*.05,.10,.03],top+[sg*.17,.17,.05],top+[sg*.27,.13,.03]]),[.030,.030,.027,.024],7); addt(v_,f_,one(len(v_),'neck1'),9,(.30,.27,.22))
# stirrups, bedroll, chest bell
for sg in (1,-1):
    P=np.array([surf_r(2.05,sg*.62,.05),surf_r(2.08,sg*.95,.05),surf_r(2.10,sg*1.22,.07)]); v_,f_=tubeg(P,[.035]*3,6,.35,(0,0,1)); addt(v_,f_,bodyW(v_),8,(.15,.09,.05)); c=P[-1]; a=np.linspace(0,2*np.pi,11); r_=np.stack([0*a+c[0]+sg*.02,c[1]-.11+np.cos(a)*.10,c[2]+np.sin(a)*.085],1); v_,f_=tubeg(r_,[.013]*11,5); addt(v_,f_,one(len(v_),'chest')*.5+one(len(v_),'neck1')*.5,9,(.34,.29,.22))
P=np.stack([np.linspace(-.42,.42,7),0*np.arange(7)+surf_r(1.42,0,.20)[1],0*np.arange(7)+1.36],1); v_,f_=tubeg(np.vstack([P,P[-1:]+[.002,0,0]]),[.02,.125,.13,.13,.13,.125,.02,.001],10); addt(v_,f_,one(len(v_),'chest'),10,(.23,.21,.17))
c=surf_r(2.10,np.pi,.06); s=np.linspace(0,1,8); rb=np.array([.02,.055,.068,.074,.082,.098,.118,.112]); v_,f_=tubeg(np.stack([0*s,c[1]-.02-s*.20,c[2]+0*s+.05],1),rb,12,cap_=False); addt(v_,f_,one(len(v_),'chest')*.6+one(len(v_),'neck1')*.4,11,(.42,.30,.13))
log('tack',sum(len(x['f']) for x in TK))
import pickle; pickle.dump(dict(parts=parts,J=[(a,b,c.tolist()) for a,b,c in J],MV=MV,MF=MF,MN=mn,MW=MW,ME=ME,TK=TK,EYE=EW,ER=ER,HO=HO,hc=hc,hs=hs,HK=HK),open(TMP+'/geo.pkl','wb'))
# clay look
V=[];F=[];C=[];o=0
cols={0:(.62,.62,.64),1:(.62,.62,.64),2:(.45,.40,.34),3:(.25,.22,.2),4:(.9,.88,.78),6:(.8,.78,.72),7:(.6,.25,.22)}
for p in parts:
    V.append(p['v']);F.append(p['f']+o);C.append(np.tile(cols[p['p']],(len(p['v']),1)));o+=len(p['v'])
V.append(MV);F.append(MF+o);C.append(np.tile((.55,.36,.28),(len(MV),1)));o+=len(MV)
for p in TK: k=(p['v'][:,0]>-1e9); V.append(p['v']);F.append(p['f']+o);C.append(np.tile(p['c'],(len(p['v']),1)));o+=len(p['v'])
V=np.vstack(V);F=np.vstack(F);C=np.vstack(C); from clay import *
h=(0,4.15,6.0); sheet([((V,F,math.pi/2,.0,(0,2.6,-1.5),19),dict(col=C)),((V,F,.6,.30,(0,2.6,0),20),dict(col=C)),((V,F,math.pi/2,0.0,h,3.4),dict(col=C)),((V,F,.6,.12,h,3.4),dict(col=C)),((V,F,.0,1.45,(0,0,-1),24),dict(col=C)),((V,F,.8,.5,(0,3.2,2.2),5),dict(col=C))],TMP+'/a.png'); log('done')
