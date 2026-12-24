"""Game trees: bent card boughs on a real trunk. LOD0 + LOD1 per tree. Vertex colour R=AO G=branch flutter B=trunk sway A=1.
Foliage normals are bent outwards from the crown; do NOT flip them on back faces."""
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(__file__),'../lib'))
from paths import *; from gltfio import write_glb
import numpy as np, json
CO=json.load(open(f'{TMP}/foliage_conifer.json')); 
BR=json.load(open(f'{TMP}/foliage_broad.json')) if os.path.exists(f'{TMP}/foliage_broad.json') else {}
BARK=['spruce','pine','birch','dead','burnt']; PAD,CW=14,512
def nrm(v): return v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9)
class Tree:
    def __init__(s,H,seed): s.H=H; s.rng=np.random.default_rng(seed); s.m={'foliage':[],'bark':[]}; s.leanA=s.rng.uniform(0,6.28); s.lean=0; s.bend=0
    def axis(s,h):
        t=np.asarray(h,float)/s.H; o=(s.lean*t+s.bend*np.sin(t*3.0)*(1-t*.3))*s.H; return np.stack([np.cos(s.leanA)*o,np.asarray(h,float),np.sin(s.leanA)*o],-1)
    def add(s,mat,P,N,UV,C,F): s.m[mat].append((np.asarray(P,float),np.asarray(N,float),np.asarray(UV,float),np.asarray(C,float),np.asarray(F,int)))
    def tube(s,pts,rad,col,sides,vscale=2.0,ao=None,flut=None,sway=None,flare=0,v0=0,cap=True):
        """tube through pts (n,3) with radii; bark column col"""
        pts=np.asarray(pts,float);n=len(pts);d=nrm(np.gradient(pts,axis=0)); a=np.array([0,0,1.]) if abs(d[0][1])>.7 else np.array([0,1.,0])
        X=nrm(np.cross(a,d));Y=np.cross(d,X); th=np.linspace(0,2*np.pi,sides+1); c,sn=np.cos(th),np.sin(th)
        L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))])
        k=BARK.index(col); u0=(k*CW+PAD)/(5*CW);du=(CW-2*PAD)/(5*CW)
        P=[];N=[];U=[];C=[]
        for i in range(n):
            r=rad[i]; rr=np.full(sides+1,r)
            if flare and i<3:
                lob=(np.cos(th*5+s.leanA)*.5+.5)**1.5*.55+(np.cos(th*3+1)*.5+.5)*.25; lob[-1]=lob[0]; rr=r*(1+flare*[1.,.45,.12][i]*lob)
            D=X[i]*c[:,None]+Y[i]*sn[:,None]; P.append(pts[i]+D*rr[:,None]); N.append(D)
            U.append(np.stack([u0+du*th/(2*np.pi),np.full(sides+1,(v0+L[i])/vscale)],1))
            C.append(np.tile([ao[i] if ao is not None else .8,flut[i] if flut is not None else 0,sway[i] if sway is not None else 0,1],(sides+1,1)))
        F=[]
        w=sides+1
        for i in range(n-1):
            for j in range(sides): a0=i*w+j; F+=[[a0,a0+w,a0+1],[a0+1,a0+w,a0+w+1]]
        P,N,U,C=map(np.concatenate,(P,N,U,C)); F=np.array(F)
        # orientation check
        t=F[0]; g=np.cross(P[t[1]]-P[t[0]],P[t[2]]-P[t[0]])
        if (g*N[t[0]]).sum()<0: F=F[:,::-1]
        s.add('bark',P,N,U,C,F)
    def trunk(s,col,r0,segs,sides,top=.97,flare=.9,below=.7,pw=.85,vs=2.0,crown=1e9):
        t=np.concatenate([[-below/s.H,0,.03,.09],np.linspace(.2,top,segs-3)]); h=t*s.H; r=r0*np.clip(1-t.clip(0),.02,1)**pw; r[0]*=1.05
        sw=(t.clip(0))**1.6; ao=np.where(t<.02,.45,np.where(t*s.H>crown,.28,np.clip(.55+t*2,0,.85))); s.tube(s.axis(h),r,col,sides,vs,ao=ao,sway=sw,flare=flare); s.r=lambda q:r0*np.clip(1-q/s.H,.02,1)**pw
    def card(s,base,yaw,L,W,cell,elev,nl=3,nw=2,fold=.12,roll=0,flip=False,A=CO,sway=None,aoin=.35,aoout=1.,vert=False,xo=0.0,cen=None,up=.55,vside=False,flut=1.,sag=0.0):
        """bough card. elev: list of elevation angles at each segment (rad). vert: card stands on edge (side-view cell)."""
        x,y,w,h=A[cell]; e=np.interp(np.linspace(0,1,nl),np.linspace(0,1,len(elev)),elev)
        d=np.array([np.cos(yaw),0,np.sin(yaw)]); sd=np.array([-np.sin(yaw),0,np.cos(yaw)])
        p=np.array(base,float); ctr=[p.copy()]; ups=[]
        for i in range(nl): st=L/nl; q=d*np.cos(e[i])+np.array([0,np.sin(e[i]),0]); p=p+q*st; ctr.append(p.copy()); ups.append(-d*np.sin(e[i])+np.array([0,np.cos(e[i]),0]))
        ups=[ups[0]]+[nrm(ups[i-1]+ups[i]) for i in range(1,nl)]+[ups[-1]]
        P=[];U=[];C=[];N=[];cn=s.axis(base[1]) if cen is None else cen
        for i in range(nl+1):
            f=i/nl; Uv=ups[i]
            for j in range(nw+1):
                g=j/nw-.5; lat=(sd*np.cos(roll)+Uv*np.sin(roll)) if not vert else Uv
                off=-abs(g)*2*fold*W*(.4+.6*f) if not vert else 0
                q=ctr[i]+lat*g*W+(Uv if not vert else 0)*off+np.array([0,-sag*L*f*f*abs(g)*2,0]); P.append(q)
                gv=(g+.5) if not vert else (.5-g); gv=1-gv if flip else gv
                U.append([x+w*(.004+.992*(xo+(1-xo)*f)),y+h*(.004+.992*gv)])
                ao=aoin+(aoout-aoin)*min(1,(f*.85+abs(g)*.45))**.9; C.append([ao,flut*(f**1.5)*.85+abs(g)*.25*flut,(max(q[1],0)/s.H)**1.6 if sway is None else sway,1])
                o=q-cn; o[1]*=.35; nn=nrm(nrm(o)*(1-up*.6)+np.array([0,1.,0])*up*(1.0 if not vert else .7)+ (sd*g*.9 if not vert else sd*.25)); N.append(nn)
        F=[];w1=nw+1
        for i in range(nl):
            for j in range(nw):
                a=i*w1+j; F+=[[a,a+1,a+w1],[a+1,a+w1+1,a+w1]] if (i+j)%2 else [[a,a+1,a+w1+1],[a,a+w1+1,a+w1]]
        s.add('foliage',np.array(P),np.array(N),np.array(U),np.clip(C,0,1),np.array(F))
    def mesh(s):
        out=[]
        for k in ('foliage','bark','broad'):
            if not s.m.get(k): continue
            o=0;Ps=[];Ns=[];Us=[];Cs=[];Fs=[]
            for P,N,U,C,F in s.m[k]: Ps.append(P);Ns.append(N);Us.append(U);Cs.append(C);Fs.append(F+o);o+=len(P)
            out.append(dict(k=k,P=np.concatenate(Ps),N=np.concatenate(Ns),UV=np.concatenate(Us),C=np.clip(np.concatenate(Cs),0,1),F=np.concatenate(Fs)))
        return out

def spruce(H,R,base,seed,lod=0,droop=1.0,belly=.12,thin=0.,snag=True,lean=.0,bend=.0,r0=None,small=False):
    t=Tree(H,seed); t.lean=lean;t.bend=bend; r=t.rng; r0=r0 or .0125*H+.09
    t.trunk('spruce',r0,9 if lod==0 else 6,8 if lod==0 else 4,flare=.8,crown=base+1,pw=1.0)
    h=base; whor=[]; sp=((.038 if H>5 else .075)*H) if lod==0 else (.058 if H>5 else .17)*H
    while h<H*.93:
        q=(h-base)/(H-base); whor.append((h,q)); h+=sp*(1.15-.62*q)*r.uniform(.85,1.15)
    ph=0
    for i,(h,q) in enumerate(whor):
        prof=(1-q)**.88*(1+belly*np.sin(q*3.1))*min(1,.62+q*3.2)
        n=(5 if q<.8 else 4) if lod==0 else (5 if q<.5 else 4); ph+=2.4+r.uniform(-.3,.3)
        for j in range(n):
            L=max(R*prof*r.uniform(.80,1.16),.05*H*(1-q)+min(.55,.05*H)); yaw=ph+j*2*np.pi/n+r.uniform(-.22,.22)
            if thin and r.random()<thin*(1-q): continue
            e0=np.interp(q,[0,.35,.7,1],[-.42,-.30,.05,.75])*droop+r.uniform(-.1,.1); e1=e0-.22*droop*(1-q); e2=e0+.30*(1-q*.5)
            bh=h+r.uniform(-.35,.35)*sp; b=t.axis(bh); inn=np.interp(q,[0,1],[.42,.62])
            cell=['fir_a','fir_b'][r.integers(2)] if L>1.3 or (lod and H>5) else 'fir_small'
            W=L*(.66 if cell!='fir_small' else .78)*r.uniform(.92,1.12)*(1.16 if lod==0 else 1.75)
            t.card(b,yaw,L,W,cell,[e0+.12,e1,e2],nl=3 if lod==0 and L>1.2 else 2 if lod==0 or H>5 else 1,nw=2 if lod==0 and L>1.2 else 1,fold=.16 if lod==0 else 0,roll=r.uniform(-.18,.18),flip=r.random()<.5,aoin=.22,aoout=inn+.42,up=.5)
            # curtain: hangs across the bough so the crown is closed when a bough points straight at you
            if q<.9 and (lod==0 or (i+j)%2==0):
                f=r.uniform(.30,.62) if lod==0 else .5; el=np.mean([e0,e1]); d=np.array([np.cos(yaw)*np.cos(el),np.sin(el),np.sin(yaw)*np.cos(el)]); sg=1 if r.random()<.5 else -1
                CW_=L*r.uniform(.80,1.0)*(1.0 if lod==0 else 1.55); tv=np.array([-np.sin(yaw),0,np.cos(yaw)])*sg
                t.card(b+d*L*f-tv*CW_*.46+np.array([0,.03*L,0]),yaw+sg*np.pi/2,CW_,L*r.uniform(.56,.7)*(1 if lod==0 else 1.5),'fir_side',[.18,-.18],nl=2 if lod==0 and L>2 else 1,nw=1,vert=True,xo=.13,aoin=(.22+.5*f)*(.8+.3*q),aoout=(.22+.5*f)*(.85+.3*q)+.12,up=.35,flut=.6)
            if lod==0 and q<.86 and j%2==(i%2) and j<4: t.card(b+np.array([0,.05*L,0]),yaw+r.uniform(-.1,.1),L*.96,L*.62,'fir_side',[e0+.08,e1,e2],nl=2,nw=1,vert=True,aoin=.2,aoout=inn+.3,up=.35)
            if lod==1 and q<.75 and j%3==0: t.card(b,yaw+.3,L*.95,L*.7,'fir_side',[e1],nl=1,nw=1,vert=True,aoin=.25,aoout=inn+.3,up=.35)
    hh=H*.86; LH=H*1.02-hh
    for k in range(3 if lod==0 else 2):
        a=k*np.pi/(3 if lod==0 else 2)+t.leanA; b=t.axis(hh); d=np.array([np.cos(a),0,np.sin(a)]); x,y,w,h_=CO['fir_leader']; W=LH*.86
        P=[b-d*W/2,b+d*W/2,b+np.array([0,LH,0])+d*W/2,b+np.array([0,LH,0])-d*W/2]; U=[[x,y+h_],[x+w,y+h_],[x+w,y],[x,y]]
        N=[nrm(-d*.7+[0,.6,0]),nrm(d*.7+[0,.6,0]),nrm(d*.3+[0,1,0]),nrm(-d*.3+[0,1,0])]; t.add('foliage',P,N,U,[[.7,.25,.8,1],[.7,.25,.8,1],[1,.5,1,1],[1,.5,1,1]],[[0,1,2],[0,2,3]])
    if snag and lod==0:
        for k in range(int(base/ H*34)):
            h=r.uniform(.4*base,base*1.05); t.card(t.axis(h),r.uniform(0,6.28),R*r.uniform(.22,.5),R*r.uniform(.25,.4),'snag',[-.1,-.25],nl=1,nw=1,vert=True,aoin=.4,aoout=.7,flut=.2)
    return t.mesh()
def pine(H,R,base,seed,lod=0,lean=.03,bend=.02,flat=.5):
    t=Tree(H,seed); t.lean=lean;t.bend=bend;r=t.rng; r0=.0125*H+.10; t.trunk('pine',r0,10 if lod==0 else 6,8 if lod==0 else 5,flare=.6,pw=.7,top=.95)
    n=22 if lod==0 else 14
    for i in range(n):
        q=(i+.5)/n; h=base+(H*.95-base)*q**.92; yaw=i*2.399+r.uniform(-.35,.35); L=R*np.interp(q,[0,.3,.65,1],[.72,1.,.86,.42])*r.uniform(.78,1.18)
        e=np.interp(q,[0,.5,1],[.10,.32,.85])+r.uniform(-.15,.15); b=t.axis(h); d=np.array([np.cos(yaw),0,np.sin(yaw)])
        # limb
        rl=max(.022*L+.012,.02)*1.6; m=b+(d*np.cos(e)+np.array([0,np.sin(e)*.8,0]))*L*.5; tip=m+(d*np.cos(e+.35)+np.array([0,np.sin(e+.35),0]))*L*.42
        if lod==0 : t.tube([b,m,tip],[rl,rl*.65,rl*.22],'pine',4,2.0,ao=[.45,.6,.7],flut=[0,.15,.4],sway=[(h/H)**1.6]*3,v0=r.uniform(0,2))
        k=[(b*.62+m*.38,0,.95),(m,.75,.62),(m,-.75,.62),(m*.35+tip*.65,.25,.62),(b*.3+m*.7,1.15,.5),(b*.3+m*.7,-1.15,.5)] if lod==0 else [(b*.62+m*.38,0,1.05),(m,.75,.88),(m,-.75,.88)]
        for (p,dy,sc) in k:
            l=L*sc*r.uniform(.9,1.15); cell=['pine_a','pine_b'][r.integers(2)]
            t.card(p,yaw+dy+r.uniform(-.15,.15),l,l*.92*(1 if lod==0 else 1.2),cell,[e*.6+.1,e*.5+.28],nl=2,nw=2 if lod==0 else 1,fold=.10 if lod==0 else 0,roll=r.uniform(-.4,.4),flip=r.random()<.5,aoin=.34,aoout=.72+.32*q,cen=t.axis(base+(H-base)*.45),up=.6)
            if (lod==0 and sc>.6) or (lod==1 and sc>1): t.card(p+np.array([0,.03*L,0]),yaw+dy+r.uniform(-.2,.2),l*.98,l*.50*(1 if lod==0 else 1.4),'pine_side',[e*.6+.1,e*.5+.3],nl=2 if lod==0 else 1,nw=1,vert=True,aoin=.3,aoout=.7+.3*q,cen=t.axis(base+(H-base)*.45),up=.5)
    for k in range(3 if lod==0 else 2):
        a=k*np.pi/3; b=t.axis(H*.84); LH=H*.19; d=np.array([np.cos(a),0,np.sin(a)]); x,y,w,h_=CO['pine_tip']; W=LH*1.05
        P=[b-d*W/2,b+d*W/2,b+[0,LH,0]+d*W/2,b+[0,LH,0]-d*W/2]; N=[nrm(-d+[0,.5,0]),nrm(d+[0,.5,0]),nrm(d*.4+[0,1,0]),nrm(-d*.4+[0,1,0])]; t.add('foliage',P,N,[[x,y+h_],[x+w,y+h_],[x+w,y],[x,y]],[[.75,.3,.8,1],[.75,.3,.8,1],[1,.6,1,1],[1,.6,1,1]],[[0,1,2],[0,2,3]])
    if lod==0:
        for k in range(9): h=r.uniform(.2*H,base*1.02); t.card(t.axis(h),r.uniform(0,6.28),R*r.uniform(.25,.5),R*.3,'snag',[.1,-.1],nl=1,nw=1,vert=True,aoin=.45,aoout=.75,flut=.2)
    return t.mesh()
def birch(H,R,base,seed,lod=0):
    """slender white stem, thin upswept limbs, long hanging golden sprays"""
    t=Tree(H,seed); t.lean=.03;t.bend=.03;r=t.rng;r0=.0085*H+.055; t.trunk('birch',r0,10 if lod==0 else 6,8 if lod==0 else 5,flare=.5,pw=.8,top=.96,vs=1.2)
    n=26 if lod==0 else 15; C0=t.axis(base+(H-base)*.5)
    for i in range(n):
        q=(i+.5)/n; h=base+(H*.93-base)*q; yaw=i*2.399+r.uniform(-.3,.3); L=R*np.interp(q,[0,.35,.7,1],[.62,1.,.86,.30])*r.uniform(.8,1.15); e=np.interp(q,[0,1],[.45,1.05]); b=t.axis(h); d=np.array([np.cos(yaw),0,np.sin(yaw)])
        m=b+(d*np.cos(e)+np.array([0,np.sin(e),0]))*L*.55; tip=m+(d*np.cos(e*.35)+np.array([0,np.sin(e*.35)-.05,0]))*L*.5; rl=.013*L+.012
        if lod==0: t.tube([b,m,tip],[rl,rl*.6,rl*.2],'birch' if q<.5 else 'dead',3,1.2,ao=[.5,.7,.8],flut=[0,.2,.5],sway=[(h/H)**1.6]*3)
        ks=[(.28,.2),(.45,-.4),(.62,.6),(.70,-.6),(.86,.2),(1.0,-.3)] if lod==0 else [(.40,0),(.70,.8),(1.0,.5)]
        for f,dy in ks:
            p=(b+(m-b)*f/.55) if f<.55 else m+(tip-m)*(f-.55)/.45; p=p+np.array([r.uniform(-.3,.3),r.uniform(-.1,.3),r.uniform(-.3,.3)])*L*.4
            ln=min(r.uniform(.70,1.1)*(.95+.22*R)*(1.12-.35*q),p[1]*.55)*(1 if lod==0 else 1.4); wd=ln*(.74 if lod==0 else .95); cell=['birch_a','birch_b'][r.integers(2)]; x,y,w,hh=BR[cell]; ya=yaw+dy+r.uniform(-1.2,1.2)
            side=r.random()<.45; hang=np.array([0,-1.,0]) if not side else nrm(d*r.uniform(.5,1.1)+np.array([0,-r.uniform(.25,.8),0]))
            for kk in range(2):
                a=ya+kk*1.5; s_=np.array([-np.sin(a),0,np.cos(a)]); s_=nrm(s_-hang*(s_@hang)); s_=s_ if kk==0 or not side else np.cross(s_,hang); o=d*.10*ln; nl=2 if lod==0 else 1; P=[];U=[];N=[];C=[]
                for g in range(nl+1):
                    f_=g/nl
                    for sg in (-.5,.5):
                        v=p+s_*sg*wd+hang*ln*f_-np.array([0,.25*ln*f_*f_ if side else 0,0])+o*np.sin(f_*2.2); P.append(v); U.append([x+w*(.01+.98*(sg+.5)),y+hh*(.01+.98*f_)]); oo=v-C0; oo[1]*=.5; N.append(nrm(nrm(oo)+np.array([0,.45,0]))); rad=np.hypot(v[0]-C0[0],v[2]-C0[2])/R; C.append([np.clip(.42+.5*rad+.18*q,0,1),.25+.75*f_,(max(v[1],0)/H)**1.6,1])
                F=[]
                for g in range(nl): k=g*2; F+=[[k,k+1,k+2],[k+1,k+3,k+2]]
                t.m.setdefault('broad',[]).append((np.array(P),np.array(N),np.array(U),np.array(C),np.array(F)))
    return t.mesh()
def limbs(H,seed,col,lod,n,R,broken=0.,snags=0,base=.2,r0=None,up=.35,twist=.0):
    t=Tree(H,seed); t.lean=.05;t.bend=-.03;r=t.rng;r0=r0 or .016*H+.12; t.trunk(col,r0,10 if lod==0 else 5,8 if lod==0 else 5,flare=1.0,pw=.65,top=1-broken,vs=2.0)
    if broken:   # splintered crown
        top=t.axis(H*(1-broken)); rr=r0*broken**.65
        for k in range(5 if lod==0 else 2):
            a=k*1.257+r.uniform(-.3,.3); d=np.array([np.cos(a),0,np.sin(a)]); t.tube([top+d*rr*.55-[0,.3,0],top+d*rr*.6+[0,r.uniform(.4,1.3),0]],[rr*.45,.012],col,3,2.0,ao=[.6,.9])
    def limb(b,d,L,rl,dep,h):
        k=4 if lod==0 else 2; pts=[b]; rr=[rl]
        for i in range(k): d=nrm(d+r.normal(size=3)*.30+np.array([0,.10,0])); pts.append(pts[-1]+d*L/k); rr.append(rl*(1-(i+1)/k)**.8+.006)
        t.tube(pts,rr,col,(5 if dep==0 else 3) if lod==0 else 3,2.0,ao=np.linspace(.6,.95,k+1),flut=np.linspace(0,.4,k+1)*(dep+1)/2,sway=[(h/H)**1.6]*(k+1),v0=r.uniform(0,2))
        if dep<1 and lod==0:
            for j in range(3): m=r.integers(1,k+1); q_=pts[m]; t.card(q_,r.uniform(0,6.28),L*r.uniform(.5,.8),L*.45,'snag',[.3,.1],nl=1,nw=1,vert=True,aoin=.3 if col=='burnt' else .6,aoout=.45 if col=='burnt' else .95,flut=.4)
            for j in range(3): m=r.integers(1,k+1); limb(pts[m],nrm(d+r.normal(size=3)*.75+np.array([0,.15,0])),L*r.uniform(.35,.6),rr[m]*.6+.006,dep+1,h)
    for i in range(n if lod==0 else max(4,n//2)):
        q=(i+.5)/(n if lod==0 else max(4,n//2)); h=H*(base+(1-broken-base-.03)*q); a=i*2.399+r.uniform(-.4,.4); L=R*(1-.6*q)*r.uniform(.45,1.1); limb(t.axis(h),np.array([np.cos(a),up+r.uniform(-.2,.4),np.sin(a)]),L,r0*(1-q*.8)*.32+.015,0,h)
    for i in range(snags if lod==0 else 0): h=r.uniform(.1,.8)*H; t.card(t.axis(h),r.uniform(0,6.28),R*r.uniform(.4,.7),R*.4,'snag',[.1,-.1],nl=1,nw=1,vert=True,aoin=.3 if col=='burnt' else .5,aoout=.5 if col=='burnt' else .85,flut=.3)
    return t.mesh()
def tri(m): return sum(len(p['F']) for p in m)
def export(path,items,mats,images):
    """items: (name, mesh list)"""
    ms=[]
    for n,m in items: ms.append(dict(name=n,prims=[dict(P=p['P'],N=p['N'],UV=p['UV'],C=p['C'],F=p['F'],mat={'foliage':0,'bark':1,'broad':2}[p['k']]) for p in m]))
    write_glb(path,ms,mats,images)
def material(name,a,n,cut=None,rough=.8):
    d=dict(name=name,pbrMetallicRoughness=dict(baseColorTexture=dict(index=a),metallicFactor=0,roughnessFactor=rough),normalTexture=dict(index=n))
    if cut: d.update(alphaMode='MASK',alphaCutoff=cut,doubleSided=True)
    return d
SPEC=dict(
 spruce_a=lambda l:spruce(24,4.1,2.4,3,l), spruce_b=lambda l:spruce(30,4.7,4.2,21,l,droop=1.12,belly=.05,thin=.06), spruce_c=lambda l:spruce(17,3.5,1.0,33,l,droop=.9,belly=.2,lean=.02,bend=.012,thin=.10),
 pine_a=lambda l:pine(19,4.2,9.5,5,l), pine_b=lambda l:pine(14.5,4.6,5.6,17,l,lean=.10,bend=.07),
 birch_a=lambda l:birch(12.5,2.9,3.3,8,l),
 dead_a=lambda l:limbs(13,41,'dead',l,15,4.4,broken=.10,snags=5,base=.22,r0=.26), burnt_a=lambda l:limbs(15,52,'burnt',l,13,2.9,broken=.16,snags=8,base=.18,up=.15,r0=.27),
 sapling_a=lambda l:spruce(3.1,.95,.25,61,l,droop=.4,snag=False,r0=.045), sapling_b=lambda l:spruce(1.7,.62,.12,67,l,droop=.25,snag=False,r0=.03))
MATS=['mat_foliage_conifer','mat_bark','mat_foliage_ground']
def build():
    items=[]
    for k,f in SPEC.items():
        for l in (0,1): m=f(l); items.append((f'{k}_lod{l}',m)); print(f'{k}_lod{l}',tri(m))
    return items
TEX=['foliage_conifer_a','foliage_conifer_n','bark_a','bark_n','foliage_ground_a','foliage_ground_n']
def mats(): return [material('mat_foliage_conifer',0,1,.45,.82),material('mat_bark',2,3,None,.9),material('mat_foliage_ground',4,5,.45,.8)]
if __name__=='__main__':
    rd=lambda f:open(f'{TMP}/{f}.webp','rb').read()
    items=build(); export(f'{TMP}/trees_raw.glb',items,mats(),[(n,rd(n),'image/webp') for n in TEX])
    out=TMP+'/'; g='/w/work/trees_raw.glb'; ks=list(SPEC)
    json.dump([dict(out=out+'s1.jpg',w=1600,h=900,items=[dict(glb=g,at=[dict(n=k+'_lod0',p=[i*7.6-34,0,0]) for i,k in enumerate(ks)])],cam=[0,9,56],at=[0,13.5,0],ext=50,ground=2,fov=40,man=[-22,0,6]),
      dict(out=out+'s2.jpg',w=1600,h=900,items=[dict(glb=g,at=[dict(n=k+'_lod1',p=[i*7.6-34,0,0]) for i,k in enumerate(ks)])],cam=[0,9,56],at=[0,13.5,0],ext=50,ground=2,fov=40,man=[-22,0,6]),dict(out=out+'s3.jpg',w=1600,h=900,items=[dict(glb=g,at=[dict(n='birch_a_lod0',p=[-5,0,0]),dict(n='dead_a_lod0',p=[2.5,0,-1]),dict(n='sapling_a_lod0',p=[-1.2,0,4]),dict(n='sapling_b_lod0',p=[5,0,5]),dict(n='burnt_a_lod0',p=[9.5,0,-1])])],cam=[2,2.2,17],at=[2,5.6,0],ext=18,ground=2,fov=48,man=[1.2,0,4])],open(TMP+'/shots.json','w'))
