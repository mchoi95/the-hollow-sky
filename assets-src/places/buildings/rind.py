"""The Rind: pieces of the moon's rim that never fell the rest of the way."""
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../lib'))
from out import *
def flat(k,mat,P,F,cen,g=0.,b=None):
    """hard-faced sheet, every facet lit by itself. cen: nearest point of the core line, decides which side is out"""
    F=np.asarray(F); T=P[F]; n=nz(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])); out=((T.mean(1)-cen[F].mean(1))*n).sum(1)<0; F[out]=F[out][:,::-1]; T=P[F]; n[out]*=-1; Q=T.reshape(-1,3); N=np.repeat(n,3,0); ax=np.abs(N).argmax(1); t=TILE[mat]
    U=np.where((ax==0)[:,None],Q[:,[2,1]],np.where((ax==1)[:,None],Q[:,[0,2]],Q[:,[0,1]]))*[1,-1]/t; k.add(mat,Q,N,U,np.arange(len(Q)).reshape(-1,3),g,0. if b is None else b[F].reshape(-1),aoff=.15)
def piece(k,R,L,w,t,seed,deck=0.,n=None,m=None):
    """a length of rim: bright broken edge outside, hanging crust below, flat place in the middle if deck>0"""
    q=np.random.default_rng(seed); n=(n or 34) if not k.lod else 12; m=(m or 18) if not k.lod else 9; S=np.linspace(-1,1,n); A=np.linspace(0,2*np.pi,m+1)[:-1]; ph=q.uniform(0,6.3,8); P=np.zeros((n,m,3)); C=P.copy(); B=np.zeros((n,m))
    for i,s in enumerate(S):
        th=s*L/2/R; c=V(R*np.sin(th),0,R*np.cos(th)-R); rad=V(np.sin(th),0,np.cos(th)); e=max(.02,1-abs(s)**2.6)**.62*(1+.16*np.sin(s*9+ph[0])+.10*np.sin(s*21+ph[1])); C[i]=c+V(0,-t*.25*e,0)
        for j,a in enumerate(A):
            ca,sa=np.cos(a),np.sin(a); x=np.sign(ca)*abs(ca)**.75*w/2*e; hang=1+.55*np.sin(s*7+ph[2]+a)+.35*np.sin(s*17+ph[3]+a*2); y=sa*t*.20*e if sa>0 else sa*t*e*hang*(.55+.45*abs(sa)); p=c+rad*x+V(0,y,0); nn=noise3(p[None]+seed*13.7,.16,1)[0]*.9+noise3(p[None]+seed*7.1,.45,2)[0]*.45; f=np.clip(np.hypot(p[0],p[2])/max(deck,1e-3)-.85,0,1) if deck else 1.
            if sa>=-.05: p[1]=p[1]*f+nn*f*.9*min(1,w/9)
            else: p+=(rad*np.sign(ca)*.6+V(0,-.8,0))*nn*min(1.6,w/9)
            P[i,j]=p; B[i,j]=np.clip(ca,0,1)**4*np.clip(1-abs(sa)*1.2,0,1)
    I=lambda i,j:i*m+j%m; F=[]
    for i in range(n-1):
        for j in range(m): a,b_,c,d=I(i,j),I(i,j+1),I(i+1,j+1),I(i+1,j); F+=[[a,b_,c],[a,c,d]] if (i+j)%2 else [[a,b_,d],[b_,c,d]]
    Pf,Cf=P.reshape(-1,3),C.reshape(-1,3); Pf=np.vstack([Pf,P[0].mean(0)-V(1.2*min(1,w/8),0,0),P[-1].mean(0)+V(1.2*min(1,w/8),0,0)]); Cf=np.vstack([Cf,C[1],C[-2]]); z=len(Pf); F+=[[z-2,I(0,j),I(0,j+1)] for j in range(m)]+[[z-1,I(n-1,j),I(n-1,j+1)] for j in range(m)]; bb=np.append(B.reshape(-1),[0,0]); F=np.array(F)
    top=Pf[F][:,:,1].min(1)>-.25; rim=bb[F].max(1)>.35; [flat(k,mt,Pf,F[s_],Cf,g=0.,b=bb if mt=='bronze' else None) for mt,s_ in (('bronze',rim|~top),('cobble' if deck else 'bronze',top&~rim)) if s_.any()]
    return P
def splinter(k,p,h,r,pitch,roll,yaw=0): k.push(p,yaw,pitch,roll); k.lathe([(r*.7,-h*.3),(r,0),(r*.75,h*.6),(0,h)],5 if not k.lod else 3,'bronze',smooth=False,g=0); k.pop()
def rind_a(k):
    """the largest, and the only one with somewhere to stand. Two horns of it have grown together over a bell"""
    piece(k,46.,50.,17.,7.,5,deck=8.2,n=40,m=20)
    for s in (-1,1):
        T=np.array([(s*5.3,-1.2,-.4),(s*6.3,1.8,-.7),(s*6.2,4.4,-.7),(s*4.7,6.7,-.4),(s*2.3,8.0,-.1),(s*.35,8.35,s*.12)]); k.tube(T,[1.15,.92,.72,.52,.34,.20],'bronze',9,minlod=0,g=0); k.tube([T[2],T[2]+V(s*1.6,1.7,-.7),T[2]+V(s*2.1,3.7,-1.6)],[.42,.26,.03],'bronze',7,minlod=0,g=0); k.ccyl((s*5.9,-1,-.6),1.0,6)
        for i in range(5 if not k.lod else 2): a=k.r.uniform(-1.2,1.2); splinter(k,(s*(6.6+k.r.uniform(-.6,1.2)),-.2,np.sin(a)*3.2),k.r.uniform(.8,2.6),k.r.uniform(.2,.45),np.sin(a)*.4,-s*.4,a)
    k.tube([(0,8.35,0),(0,7.5,0)],.10,'bronze',6); a=np.linspace(0,2*np.pi,13); k.tube(np.stack([.42*np.cos(a),7.15+.42*np.sin(a),0*a],1),.08,'bronze',6,cap=False,minlod=.05)
    r=np.linspace(0,2*np.pi,33 if not k.lod else 13)
    for q,(R0,w) in enumerate(((3.1,.10),(4.6,.07))): k.lathe([(R0,.035),(R0+w,.05),(R0+w*2,.035)],33 if not k.lod else 13,'bronze',g=0,b=.8)   # two rings worn into the floor
    k.floor((0,.02,0),(13.5,11.5)); k.anchor('bell_pivot',(0,6.75,0),(0,0,1)); k.anchor('ring_spot',(0,.05,2.4),(0,0,-1)); k.anchor('light',(0,4,2),(0,0,1)); k.anchor('perch',(0,.05,6),(0,0,1))
def rind_b(k): piece(k,30.,24.,7.5,4.2,8,n=22,m=13); [splinter(k,(k.r.uniform(-7,7),.0,k.r.uniform(-1,1)),k.r.uniform(1,3),k.r.uniform(.25,.5),k.r.uniform(-.5,.5),k.r.uniform(-.5,.5)) for _ in range(4 if not k.lod else 1)]
def rind_c(k): piece(k,14.,8.,3.0,1.9,11,n=12,m=9)
R_=dict(warp=0.,ground=False,moss=0.,damp=0.,aodist=4.)
RIND=[('rind_a',rind_a,dict(R_,seed=41,extra=dict(land=[0.02,6.4,5.4]),note='floats; deck about 13 x 11 m at y=0, bell at bell_pivot. land: height and half extents a dragon can set down on')),('rind_b',rind_b,dict(R_,seed=42,note='loose piece, 24 m, meant to turn slowly')),('rind_c',rind_c,dict(R_,seed=43,note='loose piece, 8 m'))]
