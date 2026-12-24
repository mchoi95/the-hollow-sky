import numpy as np, sys, os, pickle, json, struct, math, time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from numba import njit, prange
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter, distance_transform_edt
from PIL import Image
import xatlas
OUT,TMP=sys.argv[1:3]; SZ=int(sys.argv[3]) if len(sys.argv)>3 else 2048
t0=time.time()
def log(*a): print(*a,'%.1fs'%(time.time()-t0),flush=True)
import sculpt; from sculpt import SP,PR,HP,JP,HO,hc,hs,evalp,FL,HL,WG
G=pickle.load(open(TMP+'/geo.pkl','rb')); J=G['J']; JN={j[0]:i for i,j in enumerate(J)}; NJ=len(J)
P=G['parts']; off=0; V=[];N=[];F=[];W=[];PT=[];SS=[];MR=[]
for i,p in enumerate(P):
    n=len(p['v']); V.append(p['v']);N.append(p['n']);F.append(p['f']+off);W.append(p['W']);PT.append(np.full(n,p['p']));SS.append(p['s']);MR.append(np.full(n,p['mirror'])); off+=n
V,N,F,W,PT,SS,MR=np.vstack(V),np.vstack(N),np.vstack(F),np.vstack(W),np.concatenate(PT),np.concatenate(SS),np.concatenate(MR)
lz=((V[:,1]-HO[1])*(-hs)+(V[:,2]-HO[2])*hc); sc=np.ones(len(V)); hd=np.clip((lz+.25)/.4,0,1)*(V[:,2]>4.5); sc+=hd*.85; 
sc=np.where(np.isin(PT,(3,4)),1.35,sc); sc=np.where(PT==6,.72,sc); sc=np.where(PT==2,np.where(hd>.5,1.15,.9),sc); sc=np.where((V[:,1]<.35)&(PT==0),1.4,sc)
fs=sc[F].min(1); fs=np.where((PT[F]==0).all(1),sc[F].mean(1),fs)
at=xatlas.Atlas(); 
# per-face scale: feed positions scaled about each vertex (keeps charts continuous)
at.add_mesh((V*sc[:,None]).astype(np.float32),F.astype(np.uint32),N.astype(np.float32)); co=xatlas.ChartOptions(); co.max_cost=9.; co.normal_deviation_weight=1.2; co.max_iterations=2; po=xatlas.PackOptions(); po.resolution=SZ; po.padding=3; po.bilinear=True; po.bruteForce=False
at.generate(co,po); vm,F2,UV=at[0]; V,N,W,PT,SS,MR=V[vm],N[vm],W[vm],PT[vm],SS[vm],MR[vm]; F=F2.astype(np.int64)
if at.width!=at.height: s=np.array([at.width,at.height])/max(at.width,at.height); UV=UV*s
log('uv',at.chart_count,at.width,at.height,at.utilization,len(F))
@njit(cache=True)
def raster(UV,F,A,S,out,fid):
    n=A.shape[1]
    for f in range(len(F)):
        a,b,c=F[f]; x0,y0=UV[a,0]*S-.5,UV[a,1]*S-.5;x1,y1=UV[b,0]*S-.5,UV[b,1]*S-.5;x2,y2=UV[c,0]*S-.5,UV[c,1]*S-.5; D=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0)
        if abs(D)<1e-12: continue
        for y in range(max(0,int(min(y0,y1,y2))-1),min(S-1,int(max(y0,y1,y2))+2)+1):
            for x in range(max(0,int(min(x0,x1,x2))-1),min(S-1,int(max(x0,x1,x2))+2)+1):
                w0=((x1-x)*(y2-y)-(x2-x)*(y1-y))/D;w1=((x2-x)*(y0-y)-(x0-x)*(y2-y))/D;w2=1-w0-w1; m=min(w0,w1,w2)
                if m<-.02 and (m<-.9 or fid[y,x]>=0 or m<-(1.0/ (abs(D)**.5+1e-6))*1.2): continue
                if m<-.001 and fid[y,x]>=0: continue
                fid[y,x]=f
                for k in range(n): out[y,x,k]=w0*A[a,k]+w1*A[b,k]+w2*A[c,k]
AT=np.concatenate([V,N,SS[:,None]],1); buf=np.zeros((SZ,SZ,7)); fid=np.full((SZ,SZ),-1); raster(UV,F,AT,SZ,buf,fid); ok=fid>=0; TP=buf[...,:3][ok]; TN=buf[...,3:6][ok]; TN/=np.linalg.norm(TN,axis=1,keepdims=True); TS=buf[...,6][ok]; TT=PT[F[fid[ok],0]]; log('texels',len(TP))
# ------------------------------------------------------------------ noise
@njit(cache=True,fastmath=True)
def hsh(x,y,z):
    h=(x*374761393+y*668265263+z*2147483647)&0xffffffff; h=((h^(h>>13))*1274126177)&0xffffffff; return ((h^(h>>16))&0xffffffff)/4294967295.
@njit(cache=True,parallel=True,fastmath=True)
def vn(P,f,seed):
    o=np.empty(len(P),np.float32)
    for i in prange(len(P)):
        x,y,z=P[i,0]*f+100,P[i,1]*f+100,P[i,2]*f+100; ix,iy,iz=int(math.floor(x)),int(math.floor(y)),int(math.floor(z)); a,b,c=x-ix,y-iy,z-iz; a=a*a*(3-2*a);b=b*b*(3-2*b);c=c*c*(3-2*c); s=0.
        for q in range(8):
            dx,dy,dz=q&1,(q>>1)&1,q>>2; s+=hsh(ix+dx,iy+dy,iz+dz+seed)*(a if dx else 1-a)*(b if dy else 1-b)*(c if dz else 1-c)
        o[i]=s
    return o
def fb(P,f,seed,o=4): s=0;a=.5; 
def fb(P,f,seed,o=4):
    s=np.zeros(len(P),np.float32);a=.5;t=0
    for i in range(o): s+=a*vn(P,f*2.07**i,seed+i*13);t+=a;a*=.5
    return s/t
# ------------------------------------------------------------------ flow and scale size over the surface
def segd(P,a,b): a=np.array(a);b=np.array(b);ab=b-a;t=np.clip(((P-a)@ab)/(ab@ab),0,1);return np.linalg.norm(P-a-t[:,None]*ab,axis=1),ab/np.linalg.norm(ab),t
def field(P,N):
    n=len(P); y=np.interp(P[:,2],SP[:,0],SP[:,1]); T=np.gradient(SP[:,1],SP[:,0]); ty=np.interp(P[:,2],SP[:,0],T); fl=np.stack([0*y,-ty,-np.ones(n)],1); 
    rr=np.interp(P[:,2],SP[:,0],SP[:,3]); r=.030+.052*np.clip(rr/.8,0,1); up=np.clip((P[:,1]-y)/np.maximum(rr,.05),-1.5,1.5); r*=1+.22*np.clip(up,0,1); vent=np.clip((-up-.35)/.35,0,1)
    dmin=np.maximum(np.hypot(P[:,0],P[:,1]-y)-rr*.95,0); w=np.exp(-dmin/.10); lim=np.zeros(n); D=[(dmin,None,0)]
    F_=fl*w[:,None]; R=r*w; Wt=w.copy()
    for ch,rad,rs in (((FL[0],FL[1],FL[2],(.96,.1,2.1)),(.40,.26,.17,.12),(.066,.052,.036,.030)),((HL[0],HL[1],HL[2],(.90,.1,-1.1)),(.54,.31,.2,.14),(.072,.058,.040,.032)),((WG['sh'],WG['el'],WG['wr'],(7.5,3.55,-.8)),(.30,.155,.12,.09),(.060,.044,.032,.026))):
        for i in range(len(ch)-1):
            d,u,t=segd(P,ch[i],ch[i+1]); ra=rad[i]; e=np.maximum(d-ra,0); ww=np.exp(-e/.06)*(d<ra*3)*np.clip((np.abs(P[:,0])-.35)/.3,0,1)*1.6; F_+=u*ww[:,None]; R+=(rs[i])*ww; Wt+=ww; lim=np.maximum(lim,np.clip(ww,0,1))
    F_+=np.array([.8,0,-.6])*1e-3; R+=.026*1e-3; Wt+=1e-3; F_/=Wt[:,None]; R=np.clip(R/Wt,.016,.12)
    lx,ly,lzz=P[:,0],(P[:,1]-HO[1])*hc+(P[:,2]-HO[2])*hs,(P[:,1]-HO[1])*(-hs)+(P[:,2]-HO[2])*hc; hw=np.clip((lzz+.35)/.5,0,1)*(P[:,2]>4.4); hr=.020+.022*np.clip((.9-lzz)/1.2,0,1)+.016*np.clip(ly/.3,0,1)*np.clip(1-lzz/1.5,0,1); hr=np.where(lzz>1.35,.017,hr)
    R=R*(1-hw)+hr*hw; hf=np.stack([0*lx,np.full(n,hs)*1.,-np.full(n,hc)],1); F_=F_*(1-hw[:,None])+hf*hw[:,None]; vent=vent*(1-lim)*(1-np.clip((lzz+.1)/.3,0,1)*(P[:,2]>4.6))*np.clip(1-np.abs(P[:,0])/np.maximum(rr*.82,.05),0,1)**.5
    F_-=N*(F_*N).sum(1,keepdims=True); F_/=np.maximum(np.linalg.norm(F_,axis=1,keepdims=True),1e-6); return F_,R,vent,up,hw,lim,ly,lzz
rng=np.random.default_rng(5); fm=np.isin(PT[F[:,0]],(0,1)); FF=F[fm]; a,b,c=V[FF[:,0]],V[FF[:,1]],V[FF[:,2]]; ar=np.linalg.norm(np.cross(b-a,c-a),axis=1)/2; cc=(a+b+c)/3; _,rc,*_=field(cc,N[FF[:,0]]); dens=ar/rc**2; nC=int(min(420000,dens.sum()*7)); pf=rng.choice(len(FF),nC,p=dens/dens.sum()); u=rng.random((nC,2)); fl_=u.sum(1)>1; u[fl_]=1-u[fl_]; C=a[pf]+(b-a)[pf]*u[:,:1]+(c-a)[pf]*u[:,1:]; CN=N[FF[pf,0]]*(1-u.sum(1))[:,None]+N[FF[pf,1]]*u[:,:1]+N[FF[pf,2]]*u[:,1:]; CN/=np.linalg.norm(CN,axis=1,keepdims=True)
CF,CR,CVn,*_=field(C,CN); log('candidates',nC)
@njit(cache=True)
def poisson(C,R,cell,lo,dim,k):
    head=-np.ones(dim[0]*dim[1]*dim[2],np.int64); nxt=-np.ones(len(C),np.int64); acc=np.zeros(len(C),np.uint8)
    for i in range(len(C)):
        x,y,z=int((C[i,0]-lo[0])/cell),int((C[i,1]-lo[1])/cell),int((C[i,2]-lo[2])/cell); good=True
        for a in range(max(0,x-1),min(dim[0],x+2)):
            for b in range(max(0,y-1),min(dim[1],y+2)):
                for c in range(max(0,z-1),min(dim[2],z+2)):
                    j=head[(a*dim[1]+b)*dim[2]+c]
                    while j>=0 and good:
                        d=(C[i,0]-C[j,0])**2+(C[i,1]-C[j,1])**2+(C[i,2]-C[j,2])**2; r=k*(R[i]+R[j])*.5
                        if d<r*r: good=False
                        j=nxt[j]
                    if not good: break
                if not good: break
            if not good: break
        if good: q=(x*dim[1]+y)*dim[2]+z; nxt[i]=head[q]; head[q]=i; acc[i]=1
    return acc
lo=C.min(0)-.2; cell=.125; dim=((C.max(0)-lo)/cell).astype(int)+2; acc=poisson(C,CR,cell,lo,dim,1.0).astype(bool); C,CN,CF,CR=C[acc],CN[acc],CF[acc],CR[acc]; CB=np.cross(CN,CF); crn=rng.random(len(C)); log('scales',len(C))
# ------------------------------------------------------------------ per texel
sk=np.isin(TT,(0,1)); idx=np.where(sk)[0]; H=np.zeros(len(TP),np.float32); COL=np.zeros((len(TP),3),np.float32); RO=np.full(len(TP),.6,np.float32); EDG=np.zeros(len(TP),np.float32); GRV=np.zeros(len(TP),np.float32); RID=np.zeros(len(TP),np.float32); RH=np.zeros(len(TP),np.float32)
tr=cKDTree(C)
for s in range(0,len(idx),400000):
    ii=idx[s:s+400000]; p=TP[ii]+TN[ii]*0; w=(fb(p,9.,3,2)-.5)[:,None]*.012; d,nn=tr.query(p+w,k=9,workers=3); D=(p+w)[:,None]-C[nn]; r=CR[nn]; a=(D*CF[nn]).sum(-1)/r; b=(D*CB[nn]).sum(-1)/r; nrm=(CN[nn]*TN[ii][:,None]).sum(-1)
    bb=b*(1+.42*np.clip(a,0,2)); q=np.sqrt((bb/.98)**2+((a-.18)/1.12)**2); ins=(q<1)&(nrm>.2); key=np.where(ins,a,-9); k=key.argmax(1); rr=np.arange(len(ii)); has=ins.any(1); a,bb,q,r=a[rr,k],bb[rr,k],q[rr,k],r[rr,k]; rid=crn[nn[rr,k]]
    ed=np.clip((1-q)/.22,0,1); ed=ed*ed*(3-2*ed); h=ed*(.42+.38*np.clip((a+.9)/2,0,1)+.20*(1-np.clip(bb*bb,0,1))+.16*np.exp(-(bb/.13)**2)*np.clip(1-abs(a-.2),0,1)); h=np.where(has,h,0)
    H[ii]=h*r*.30; RH[ii]=r; EDG[ii]=np.where(has,np.exp(-((1-q)/.16)**2)*np.clip(a,0,1),0); GRV[ii]=np.where(has,1-ed,1); RID[ii]=rid
FLW,R_,VEN,UPP,HW,LIM,LY,LZ=field(TP,TN); log('scale heights')
# belly plates
yy=np.interp(TP[:,2],SP[:,0],SP[:,1]); ps=.11+.075*np.interp(TP[:,2],SP[:,0],SP[:,3])/.9; st=TP[:,2]+.22*np.abs(TP[:,0])**1.6+(fb(TP,3.,8,2)-.5)*.02; cs=np.cumsum(1/np.interp(np.linspace(-11,6,2000),SP[:,0],.11+.075*SP[:,3]/.9))*(17/2000); ph=np.interp(st,np.linspace(-11,6,2000),cs); fr=1-(ph-np.floor(ph)); hp=np.clip(fr/.12,0,1)*np.clip((1-fr)/.05,0,1)*(.35+.65*fr); m=np.clip((VEN-.35+(fb(TP,11.,21,2)-.5)*.35)/.12,0,1)*sk
H=H*(1-m)+hp*ps*.17*m; EDG=EDG*(1-m)+m*np.exp(-((1-fr)/.10)**2)*.8; GRV=GRV*(1-m)+m*(1-np.clip(fr/.10,0,1)); RID=RID*(1-m)+m*np.mod(np.floor(ph)*.617,1)
mic=fb(TP,55.,31,3)-.5; mac=fb(TP,1.1,41,4); mot=fb(TP,4.2,51,4); fin=fb(TP,19.,61,3)
S=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
rgb=lambda h:np.array([int(h[i:i+2],16)/255 for i in (0,2,4)])
dor,flk,ven,emb,dk=rgb('252c38'),rgb('565049'),rgb('b7a586'),rgb('8c4526'),rgb('14161b')
u=np.clip(UPP+ (mot-.5)*.9,-1.3,1.4); k1=S(-.15,.75,u)[:,None]; base=flk*(1-k1)+dor*k1; k2=(S(.05,.75,-u)*(1-LIM))[:,None]; base=base*(1-k2)+ven*k2*.92; 
lat=np.exp(-((UPP+.05)/.28)**2)*S(.42,.66,mac)*(1-LIM*.7); base=base*(1-.55*lat[:,None])+emb*.55*lat[:,None]
band=S(.55,.75,np.sin(TP[:,2]*3.1+mot*5)*.5+.5)*S(.1,.9,UPP)*.45; base=base*(1-band[:,None]*.55); lm=(LIM*S(1.2,.3,TP[:,1]))[:,None]; base=base*(1-lm*.6)+dk*lm*.6; base=np.where((LIM>.4)[:,None],base*(1-.35*S(.4,.8,LIM)[:,None])+dor*.35*S(.4,.8,LIM)[:,None],base)
# face: dark mask, pale jaw, ember round the eye
E=np.array([.292,.118,.645])*G['HK']; de=np.sqrt((np.abs(TP[:,0])-E[0])**2+(LY-E[1])**2+(LZ-E[2])**2); hb=dor*.9*S(-.12,.12,LY)[:,None]+(ven*.70)*(1-S(-.12,.12,LY)[:,None]); hb=hb*(1-.6*S(1.2,1.75,LZ)[:,None])+dk*.6*S(1.2,1.75,LZ)[:,None]; ek=np.exp(-(de/.17)**2)[:,None]; hb=hb*(1-ek*.75)+emb*ek*.75; ek2=np.exp(-(de/.125)**4)[:,None]; hb=hb*(1-ek2*.8)+dk*ek2*.8; hwk=HW[:,None]; base=base*(1-hwk)+hb*hwk
base*=(.74+.52*RID)[:,None]*(.80+.40*fin)[:,None]; base=base*(1-.30*S(.45,.8,mot)[:,None]*np.array([.2,.35,.5])); wear=(EDG*(.35+.65*S(.35,.7,mot)))[:,None]; base=base*(1-.42*wear)+(base*.4+np.array([.58,.55,.50])*.55)*.42*wear*1.6; base*=(1-.62*GRV*S(0,.02,R_))[:,None]
RO=np.where(sk,.50+.16*(mot-.5)+.26*GRV-.10*EDG+.10*m,RO); COL[sk]=base[sk]; H=np.where(sk,H+mic*.0016+(fin-.5)*.0022*(1-HW*.5),H)
# scars: three old rakes across the left... mirrored, so kept on the neck ridge where both sides carry them
def scar(p0,p1,w,dp):
    global H,COL
    d,_,t=segd(TP,p0,p1); d=d+(fin-.5)*.02; k=np.exp(-(d/w)**2)*sk*S(0,.1,t)*S(1,.85,t); H=H*(1-k*.8)-k*dp; COL=COL*(1-k[:,None]*.65)+rgb('8a6a5e')*k[:,None]*.65
for i in range(3): scar((.42,3.25+i*.0,3.3+i*.13),(.30,3.95,3.05+i*.13),.014,.006)
scar(sculpt.H2W((.20,.22,1.2)),sculpt.H2W((.30,-.05,.95)),.010,.004)
# mouth interior: any head texel facing the gap
_ly,_lz=LY/G['HK'],LZ/G['HK']; mo=(sk&(HW>.6)&(((TT==0)&(TN@np.array([0,hc,hs])<-.45)&(_ly>-.175)&(_ly<-.06)&(_lz>.34)&(np.abs(TP[:,0])<.26*G['HK']-.05*_lz))|((TT==1)&(TN@np.array([0,hc,hs])>.55)&(_lz>.3)&(_ly>-.21)))); COL[mo]=(rgb('6e2a2a')*(.6+.6*fin[:,None]))[mo]; RO[mo]=.32; H[mo]=((np.sin(_lz*95)*.003)+(fin-.5)*.004)[mo]
# keratin, claws, teeth, shell plates, tongue
def setp(k,f): 
    i=TT==k
    if i.any(): c,r,h=f(i); COL[i]=c;RO[i]=r;H[i]=h
L=lambda c,k:c[None]*k[:,None]
def horn(i): s=TS[i]; q=fb(TP[i]*[1,1,1],24.,71,3); rg=np.sin(s*170+q*3)*.5+.5; st=fb(TP[i],90.,72,2); c0=rgb('2c2620')*(1-S(.1,.8,s)[:,None])+rgb('a08f72')*S(.1,.8,s)[:,None]; c=c0*(.62+.45*q)[:,None]*(.75+.35*rg)[:,None]; return c,.46+.2*q,rg*.0042*(1-s)+st*.0022+q*.006
def claw(i): s=TS[i]; q=fb(TP[i],40.,73,3); return L(rgb('1d1a18'),.8+.9*q*0+.6*(1-s))*(.7+.5*q[:,None]),.30+.25*q,q*.002
def tooth(i): s=TS[i]; q=fb(TP[i],60.,74,3); c=rgb('9a8058')*(1-S(.0,.45,s)[:,None])+rgb('ded3b8')*S(0,.45,s)[:,None]; return c*(.8+.3*q[:,None]),.26+.2*q,q*.0012
def plate(i): s=TS[i]; q=fb(TP[i],16.,75,4); g=np.sin(s*26+q*4)*.5+.5; c=rgb('4a4640')*(1-S(.05,.7,s)[:,None])+rgb('cfc3a8')*S(.05,.7,s)[:,None]; ir=np.stack([.5+.5*np.sin(q*14+s*6),.5+.5*np.sin(q*14+s*6+2.1),.5+.5*np.sin(q*14+s*6+4.2)],1); return (c*(.8+.35*q[:,None]))*(1-.10)+ir*.075*S(.3,1,s)[:,None],.30+.22*q-.05*g,g*.003+q*.004
def tong(i): q=fb(TP[i],45.,76,3); return rgb('7d3030')*(.65+.6*q[:,None]),np.full(i.sum(),.28),q*.006
setp(2,horn);setp(3,claw);setp(4,tooth);setp(6,plate);setp(7,tong)
# ------------------------------------------------------------------ occlusion from the form itself, then normals from height
AO=np.ones(len(TP)); acc_=np.zeros(len(TP)); 
for h_ in (.04,.12,.3,.7): dd=evalp(TP+TN*h_,SP,PR,HP,HO,hc,hs,0); acc_+=np.clip((h_-np.maximum(dd,0))/h_,0,1)*[.3,.3,.25,.2][(.04,.12,.3,.7).index(h_)]
AO=np.clip(1-acc_*.95,.12,1); jw=TT==1; AO[jw]=np.clip(AO[jw]*1.4,.25,1); AO=np.where(mo,.38,AO); AO*=(1-.45*GRV*sk); log('ao')
def img(a,d=0.): o=np.full((SZ,SZ)+a.shape[1:],d,np.float32); o[ok]=a; return o
HI=img(H); PI=img(TP.astype(np.float32)); NI=img(TN.astype(np.float32)); 
@njit(cache=True,parallel=True)
def nmap(H,P,N,ok,S,out):
    for yy in prange(S):
        y=np.int64(yy)
        for x in range(S):
            if not ok[y,x]: continue
            xa=x-1 if x>0 and ok[y,x-1] and np.abs(P[y,x-1]-P[y,x]).sum()<.12 else x; xb=x+1 if x<S-1 and ok[y,x+1] and np.abs(P[y,x+1]-P[y,x]).sum()<.12 else x
            ya=y-1 if y>0 and ok[y-1,x] and np.abs(P[y-1,x]-P[y,x]).sum()<.12 else y; yb=y+1 if y<S-1 and ok[y+1,x] and np.abs(P[y+1,x]-P[y,x]).sum()<.12 else y
            if xa==xb or ya==yb: out[y,x,0]=0;out[y,x,1]=0;out[y,x,2]=1; continue
            du=(P[y,xb]-P[y,xa])/(xb-xa); dv=(P[yb,x]-P[ya,x])/(yb-ya); n=N[y,x]; du=du-n*(du*n).sum(); dv=dv-n*(dv*n).sum(); lu=(du*du).sum()**.5+1e-9; lv=(dv*dv).sum()**.5+1e-9; hu=(H[y,xb]-H[y,xa])/(xb-xa)/lu; hv=(H[yb,x]-H[ya,x])/(yb-ya)/lv
            q=1/(1+hu*hu+hv*hv)**.5; out[y,x,0]=-hu*q; out[y,x,1]=-hv*q; out[y,x,2]=q
NM=np.zeros((SZ,SZ,3),np.float32); NM[...,2]=1; nmap(HI,PI,NI,ok,SZ,NM); log('normals')
def dil(a):
    i=distance_transform_edt(~ok,return_distances=False,return_indices=True); return a[i[0],i[1]]
os.makedirs(OUT,exist_ok=True)
alb=np.clip(img(COL.astype(np.float32)),0,1); Image.fromarray((dil(alb)*255).astype('u1')).save(OUT+'/skin_a.webp',quality=88,method=6)
nr=np.dstack([NM[...,0]*.5+.5,-NM[...,1]*.5+.5,np.clip(img(RO.astype(np.float32),.6),.05,1)]); Image.fromarray((np.clip(dil(nr),0,1)*255).astype('u1')).save(OUT+'/skin_n.webp',quality=92,method=6)
AOI=img(AO.astype(np.float32),1); AOI=dil(AOI); log('saved skin')
# vertex AO sampled from the map
vi=np.clip((UV*SZ).astype(int),0,SZ-1); vAO=gaussian_filter(AOI,1.5)[vi[:,1],vi[:,0]]
# ================================================================== membrane texture (planar map of one wing)
MS=1024; MV,MF,MN,MW,ME=G['MV'],G['MF'],G['MN'],G['MW'],G['ME']; MU=np.stack([(MV[:,0]-.4)/10.7,(2.2-MV[:,2])/6.4],1); mb=np.zeros((MS,MS,6)); mf=np.full((MS,MS),-1); raster(MU,MF,np.concatenate([MV,ME],1),MS,mb,mf); mk=mf>=0; X=mb[mk][:,:3]; e_=mb[mk][:,3:]
Xp=X*[1,0,1]; n1=fb(Xp,1.3,81,5); n2=fb(Xp,6.,82,4); n3=fb(Xp,30.,83,3); wr=np.array(WG['wr'])*[1,0,1]; ang=np.arctan2(Xp[:,2]-wr[2],Xp[:,0]-wr[0]); rad=np.linalg.norm(Xp-wr,axis=1)
def ridged(x): return 1-np.abs(x*2-1)
v1=ridged(vn(np.stack([ang*7+n1*1.8,rad*.55,0*ang],1),1.,84)); v2=ridged(vn(np.stack([ang*4+n2*.7,rad*2.3+n1*3,0*ang],1),1.,85)); v3=ridged(vn(np.stack([Xp[:,0]*5+n2*2,Xp[:,2]*5+n1*3,0*ang],1),1.,86)); vein=np.clip(S(.90,.995,v1)*.9+S(.93,.998,v2)*.7+S(.94,1.0,v3)*.35,0,1)
wrk=np.sin(ang*85+n1*16)*.5+.5; bone=1-e_[:,0]; edge=S(.86,1.0,e_[:,1])
c=rgb('6b3324')*(.55+.6*n1)[:,None]*(.75+.45*n2)[:,None]; c=c*(1-.55*S(.45,.75,n1)[:,None])+rgb('2b2530')*.55*S(.45,.75,n1)[:,None]; bk=np.clip(bone*1.25-.2,0,1)[:,None]**1.5; c=c*(1-bk*.7)+dor*bk*.7; c=c*(1-vein[:,None]*.45)+rgb('2a1414')*vein[:,None]*.45; c*=(1-.35*edge*n2)[:,None]
thin=np.clip((1-bk[:,0])*(1-vein*.75)*(.55+.7*n1),0,1); hole=np.zeros(len(X)); 
for (hx,hz,hr) in ((6.8,-1.6,.10),(8.2,-.55,.07),(5.6,-2.7,.12),(3.7,-2.35,.09),(9.0,.15,.05),(7.05,-1.95,.05)): d=np.hypot((Xp[:,0]-hx),(Xp[:,2]-hz)*.6)+(n3-.5)*.07; hole=np.maximum(hole,S(hr,hr*.72,d)); c=c*(1-np.exp(-((d-hr)/.05)**2)[:,None]*.5)
tat=edge*S(.60,.66,n2+n3*.25-.12+edge*.02); hole=np.maximum(hole,tat*S(.95,1.0,e_[:,1])); 
Hm=(wrk*.004*(1-bk[:,0])+vein*.007+n3*.0025); mi=lambda a,d=0.:(lambda o:(o.__setitem__(mk,a),o)[1])(np.full((MS,MS)+a.shape[1:],d,np.float32)); hi=mi(Hm.astype(np.float32)); gy,gx=np.gradient(gaussian_filter(hi,.6)); px=10.7/MS; py=6.4/MS; nx,ny=-gx/px*1.4,-gy/py*1.4; q=1/np.sqrt(1+nx*nx+ny*ny)
di=distance_transform_edt(~mk,return_distances=False,return_indices=True); D2=lambda a:a[di[0],di[1]]
al=(np.clip(D2(mi(c.astype(np.float32))),0,1)*255).astype('u1'); Image.fromarray(np.dstack([al,((1-D2(mi(hole.astype(np.float32))))*255).astype('u1')])).save(OUT+'/wing_a.webp',quality=86,method=6,exact=True); Image.fromarray((np.clip(np.dstack([nx*q*.5+.5,-ny*q*.5+.5,D2(mi(thin.astype(np.float32)))]),0,1)*255).astype('u1')).save(OUT+'/wing_n.webp',quality=88,method=6); log('membrane')
# ================================================================== write GLB
swap=np.arange(NJ); 
for n,i in JN.items():
    if n.endswith('_l'): swap[i]=JN[n[:-2]+'_r']; swap[JN[n[:-2]+'_r']]=i
def mirror(v,n,f,uv,W,c,mr): # mr: per-vertex flag
    fm=mr[f[:,0]]; g=f[fm][:,::-1]; u,inv=np.unique(g,return_inverse=True); inv=inv.reshape(-1,3)+len(v); return np.vstack([v,v[u]*[-1,1,1]]),np.vstack([n,n[u]*[-1,1,1]]),np.vstack([f,inv]),np.vstack([uv,uv[u]]),np.vstack([W,W[u][:,swap]]),np.vstack([c,c[u]])
def top4(W): i=np.argsort(-W,1)[:,:4]; w=np.take_along_axis(W,i,1); w[w<.01]=0; w/=w.sum(1,keepdims=True); q=np.round(w*255).astype(int); q[:,0]+=255-q.sum(1); i[q==0]=0; return i.astype('u1'),q.astype('u1')
meshes={}
col=np.stack([vAO,PT/16.,0*vAO,0*vAO+1],1); meshes['skin']=mirror(V,N,F,UV,W,col,MR.astype(bool))
mc=np.stack([np.clip(.55+.45*ME[:,0],0,1),ME[:,1],ME[:,0],0*ME[:,0]+1],1); meshes['wing']=mirror(MV,MN,MF,MU,MW,mc,np.ones(len(MV),bool))
from clay import normals
tv=[];tn=[];tf=[];tu=[];tw=[];tc=[];o=0
for p in G['TK']:
    v=p['v'];n=normals(v,p['f']); tv.append(v);tn.append(n);tf.append(p['f']+o);tw.append(p['W']);u=np.stack([np.arctan2(v[:,0],v[:,1]-np.interp(v[:,2],SP[:,0],SP[:,1])+1e-6)*1.1,v[:,2]*1.0],1) if p['p']==8 else np.stack([v[:,0]*2+v[:,2],v[:,1]*2],1); tu.append(u); tc.append(np.tile(np.array([*p['c'],1.]),(len(v),1)));o+=len(v)
meshes['tack']=(np.vstack(tv),np.vstack(tn),np.vstack(tf),np.vstack(tu),np.vstack(tw),np.clip(np.vstack(tc),0,1))
def sphere(c,r,name,nu=20,nv=14):
    v=[];f=[]
    for i in range(nv+1):
        for j in range(nu+1): a=math.pi*i/nv;b=2*math.pi*j/nu; v.append((math.cos(a),math.sin(a)*math.cos(b),math.sin(a)*math.sin(b)))
    for i in range(nv):
        for j in range(nu): a=i*(nu+1)+j; f+=[(a,a+1,a+nu+1),(a+1,a+nu+2,a+nu+1)]
    v=np.array(v);f=np.array(f); W=np.zeros((len(v),NJ)); W[:,JN[name]]=1; return v*r+c,v,f,v[:,1:]*.5+.5,W,np.ones((len(v),4))
e1=sphere(G['EYE'],G['ER'],'eye_l'); e2=mirror(*[np.array(x) for x in e1],np.ones(len(e1[0]),bool)); meshes['eyes']=e2
bin_=bytearray(); acc=[];bv=[]
def push(a,ct,ty,tgt=None,norm=False,mm=False):
    a=np.ascontiguousarray(a); 
    while len(bin_)%4: bin_.append(0)
    b=dict(buffer=0,byteOffset=len(bin_),byteLength=a.nbytes); 
    if tgt: b['target']=tgt
    bv.append(b); bin_.extend(a.tobytes()); d=dict(bufferView=len(bv)-1,componentType=ct,count=len(a) if ty!='SCALAR' else a.size,type=ty)
    if norm: d['normalized']=True
    if mm: d['min']=a.min(0).tolist();d['max']=a.max(0).tolist()
    acc.append(d); return len(acc)-1
nodes=[];pos=np.array([j[2] for j in J])
for i,(n,p,q) in enumerate(J): t=pos[i]-(pos[p] if p>=0 else 0); nodes.append(dict(name=n,translation=[round(float(x),5) for x in t]))
for i,(n,p,q) in enumerate(J):
    if p>=0: nodes[p].setdefault('children',[]).append(i)
ibm=np.tile(np.eye(4,dtype='f4'),(NJ,1,1)); ibm[:,3,:3]=-pos; ib=push(ibm.reshape(NJ,16),5126,'MAT4'); ms=[]; rep={}
for k,(v,n,f,uv,W_,c) in meshes.items():
    n=n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9); ji,jw=top4(W_); at_=dict(POSITION=push(v.astype('f4'),5126,'VEC3',34962,mm=True),NORMAL=push(n.astype('f4'),5126,'VEC3',34962),TEXCOORD_0=push(uv.astype('f4'),5126,'VEC2',34962),JOINTS_0=push(ji,5121,'VEC4',34962),WEIGHTS_0=push(jw,5121,'VEC4',34962,True),COLOR_0=push((c*255).round().astype('u1'),5121,'VEC4',34962,True)); ms.append(dict(name=k,primitives=[dict(attributes=at_,indices=push(f.astype('u4').ravel(),5125,'SCALAR',34963),material=0)])); nodes.append(dict(name=k,mesh=len(ms)-1,skin=0)); rep[k]=(len(v),len(f))
g=dict(asset=dict(version='2.0',generator='hollow-sky sculpt'),scene=0,scenes=[dict(nodes=[0]+list(range(NJ,len(nodes))))],nodes=nodes,meshes=ms,materials=[dict(name='m')],skins=[dict(inverseBindMatrices=ib,joints=list(range(NJ)),skeleton=0)],accessors=acc,bufferViews=bv,buffers=[dict(byteLength=len(bin_))]); js=json.dumps(g).encode(); js+=b' '*((4-len(js)%4)%4); 
while len(bin_)%4: bin_.append(0)
open(TMP+'/dragon_raw.glb','wb').write(struct.pack('<III',0x46546C67,2,28+len(js)+len(bin_))+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(bin_),0x004E4942)+bytes(bin_)); log('glb',rep)
Image.open(OUT+'/skin_a.webp').resize((1024,1024)).save(TMP+'/skin.png')
