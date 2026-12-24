"""Hollow Sky building kit: chamfered, slightly crooked, hand-built looking pieces in numpy.
UVs are in tile units (metres / tile size). Vertex colour: R AO, G moss/wetness/grime, B window glow, A 1.
Every primitive honours kit.lod: 0 = full, 1 = far version (no chamfers, no small stuff, coarse grids)."""
import sys,os; sys.path.insert(0,os.path.dirname(__file__))
from paths import *; import numpy as np, json
from gltfio import write_glb,weld
import trimesh
from trimesh.ray.ray_pyembree import RayMeshIntersector
TILE=dict(stone=2.4,block=2.6,timber=1.3,planks=1.6,plaster=2.6,slate=3.0,thatch=1.1,turf=2.2,cobble=2.2,iron=1.2,bronze=1.6,burnt=1.0,ice=3.0,carving=1.0,cloth=1.0)
V=lambda *a:np.array(a,float)
FELT=(.01,.52,.48,.98);CANVAS=(.515,.52,.735,.98);WICKER=(.755,.505,.995,.745);TEAL=(.42,.88,.49,.93);TEAL=(.01,.40,.07,.46);RED=(.51,.40,.57,.46)
def nz(v): v=np.asarray(v,float); return v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
_ng=np.random.default_rng(77).normal(size=(4,24,24,24))
def noise3(P,f=1.,k=0):
    """smooth 3D value noise, about -1..1"""
    from scipy import ndimage as ndi
    if not hasattr(noise3,'g'):
        noise3.g=[]
        for q in range(4): g=ndi.gaussian_filter(_ng[q],1.0,mode='wrap'); noise3.g.append(g/g.std()*.55)
    return ndi.map_coordinates(noise3.g[k],(np.asarray(P)*f*2.0+k*7.3).T%24,order=1,mode='wrap')
def rot(yaw=0,pitch=0,roll=0):
    c,s=np.cos(yaw),np.sin(yaw);R=np.array([[c,0,s],[0,1,0],[-s,0,c]]);c,s=np.cos(pitch),np.sin(pitch);X=np.array([[1,0,0],[0,c,-s],[0,s,c]]);c,s=np.cos(roll),np.sin(roll);Z=np.array([[c,-s,0],[s,c,0],[0,0,1]]);return R@X@Z

class Kit:
    def __init__(s,name,seed=1,lod=0):
        s.name=name;s.lod=lod;s.r=np.random.default_rng(seed);s.parts=[];s.M=np.eye(3);s.T=np.zeros(3);s.stack=[];s.anchors=[];s.col=[];s.floors=[];s.g=0.;s.noao=False;s.warpable=True;s.node=None;s.nodes={};s.uvbox=None;s.deform=None;s.single=False
    # ---- transform stack (local frame of a sub-assembly)
    def push(s,t=(0,0,0),yaw=0,pitch=0,roll=0,scale=1.): s.stack.append((s.M,s.T)); s.T=s.M@np.asarray(t,float)+s.T; s.M=s.M@rot(yaw,pitch,roll)*scale; return s
    def pop(s): s.M,s.T=s.stack.pop()
    def __enter__(s): return s
    def __exit__(s,*a): s.pop()
    def w(s,p): return np.asarray(p,float)@s.M.T+s.T
    # ---- raw
    def add(s,mat,P,N,UV,F,g=None,b=0.,ao=None,aoff=.012,aoP=None):
        P=np.asarray(P,float).reshape(-1,3);n=len(P);N=nz(np.asarray(N,float).reshape(-1,3)@s.M.T); G=np.full(n,s.g) if g is None else np.broadcast_to(np.asarray(g,float),(n,)); B=np.broadcast_to(np.asarray(b,float),(n,))
        UV=np.asarray(UV,float).reshape(-1,2)
        if s.uvbox is not None and mat in ('cloth','carving'): a,b_,c,d=s.uvbox; lo=UV.min(0); UV=(UV-lo)/max(1e-6,np.ptp(UV,axis=0).max())*[c-a,d-b_]+[a,b_]
        if s.single and mat=='block': UV=s.oneface(P,N@s.M)
        s.parts.append(dict(mat=mat,P=s.w(P),N=N,UV=UV,F=np.asarray(F,int).reshape(-1,3),G=G,B=B,ao=ao,warp=s.warpable,node=s.node,aoff=aoff,deform=s.deform,aoP=None if aoP is None else s.w(aoP)))
    FACES=((.03,.42,.36,.60),(.635,.42,.98,.60),(.33,.625,.72,.80),(.04,.625,.285,.80),(.15,.02,.46,.19))
    def oneface(s,P,N):
        """k.single: every face of a stone falls inside ONE rough granite face of the ashlar layer, so loose stones carry no mortar lines"""
        Q=P-(P.max(0)+P.min(0))/2; ax=np.abs(N).argmax(1); U=np.zeros((len(P),2)); t=TILE['block']
        for a,(i,j) in enumerate(((2,1),(0,2),(0,1))):
            m=ax==a
            if not m.any(): continue
            e=np.abs(Q).max(0)*2; i,j=(j,i) if e[j]>e[i] else (i,j); x0,y0,x1,y1=s.FACES[s.r.integers(5)]; sc=min(1/t,(x1-x0)/max(e[i],1e-3),(y1-y0)/max(e[j],1e-3)); dx=max(0,(x1-x0-e[i]*sc)/2);dy=max(0,(y1-y0-e[j]*sc)/2); U[m]=Q[m][:,[i,j]]*[sc,-sc]+[(x0+x1)/2+s.r.uniform(-dx,dx),(y0+y1)/2+s.r.uniform(-dy,dy)]
        return U
    def quad(s,mat,p,uv=None,n=None,rotuv=False,g=None,b=0.,off=None,ao=None,two=False,aoff=.012):
        """p: 4 corners counter-clockwise seen from outside"""
        p=np.asarray(p,float); n=np.cross(p[1]-p[0],p[3]-p[0]) if n is None else np.asarray(n,float); n=nz(n)
        if uv is None:
            e=nz(p[1]-p[0]); f=np.cross(n,e); o=s.r.uniform(0,1,2) if off is None else np.asarray(off); q=np.stack([(p-p[0])@e,-(p-p[0])@f],1)/TILE[mat]; uv=(q[:,::-1] if rotuv else q)+o
        s.add(mat,p,np.tile(n,(4,1)),uv,[[0,1,2],[0,2,3]],g,b,ao,aoff)
        if two: s.add(mat,p,np.tile(-n,(4,1)),uv,[[0,2,1],[0,3,2]],g,b,ao)
    def tri(s,mat,p,g=None): p=np.asarray(p,float);n=nz(np.cross(p[1]-p[0],p[2]-p[0]));e=nz(p[1]-p[0]);f=np.cross(n,e);uv=np.stack([(p-p[0])@e,-(p-p[0])@f],1)/TILE[mat]+s.r.uniform(0,1,2);s.add(mat,p,np.tile(n,(3,1)),uv,[[0,1,2]],g)
    def grid(s,mat,pts,uv,g=None,b=0.,flip=False,smooth=True,two=False,aoff=.012):
        """pts (n,m,3), uv (n,m,2): smooth-shaded sheet. Outside = cross(d/dm, d/dn)"""
        pts=np.asarray(pts,float);n,m=pts.shape[:2];du=np.gradient(pts,axis=1);dv=np.gradient(pts,axis=0);N=nz(np.cross(du,dv)); N=-N if flip else N
        F=[];I=lambda i,j:i*m+j
        for i in range(n-1):
            for j in range(m-1):
                a,b_,c,d=I(i,j),I(i,j+1),I(i+1,j+1),I(i+1,j); F+=[[a,b_,c],[a,c,d]] if (i+j)%2 else [[a,b_,d],[b_,c,d]]
        F=np.array(F);F=F[:,::-1] if flip else F; gg=None if g is None else np.broadcast_to(g,(n,m)).reshape(-1); b=np.broadcast_to(b,(n,m)).reshape(-1)
        s.add(mat,pts,N,uv,F,gg,b,aoff=aoff)
        if two: s.add(mat,pts,-N,uv,F[:,::-1],gg,b)
    # ---- beams and blocks
    def beam(s,a,b,w,h,mat='timber',up=(0,1,0),ch=None,skip='',taper=1.,bow=0.,jit=None,g=None,ends=True,minlod=None,rotuv=False,twist=0.,b_=0.):
        """chamfered bar a->b. w across, h along 'up'. skip: any of l r t b (sides), s e (ends)."""
        a=np.asarray(a,float);b=np.asarray(b,float);L=np.linalg.norm(b-a)
        if L<1e-4: return
        if s.lod and (max(w,h)<(.17 if minlod is None else minlod)) : return
        z=(b-a)/L;up=np.asarray(up,float); 
        if abs(up@z)>.95: up=V(1,0,0) if abs(z[0])<.9 else V(0,0,1)
        x=nz(np.cross(up,z)); y=np.cross(z,x); ch=min(w,h)*.13 if ch is None else ch; jit=min(w,h)*.045 if jit is None else jit; t=TILE[mat]
        if s.lod: ch=0;jit=0;bow=0
        k=2 if (bow and not s.lod) else 1; secs=[]
        for i in range(k+1):
            f=i/k; q=1+(taper-1)*f; hw,hh=w*q/2,h*q/2; c=a+z*L*f+y*bow*np.sin(np.pi*f); r=lambda:s.r.uniform(-jit,jit) if jit else 0.; tw=twist*f; ct,st=np.cos(tw),np.sin(tw)
            co=np.array([(-hw+r(),-hh+r()),(hw+r(),-hh+r()),(hw+r(),hh+r()),(-hw+r(),hh+r())]); co=co@np.array([[ct,st],[-st,ct]]); secs.append((c,co))
        o=s.r.uniform(0,1,2); sides=[('b',0,1,V(0,-1)),('r',1,2,V(1,0)),('t',2,3,V(0,1)),('l',3,0,V(-1,0))]
        P=[];N=[];U=[];F=[];peri=0.
        chz=ch if ends and ch and L>ch*4 else 0.; zs=[]
        for i,(c,co) in enumerate(secs): zs.append((c,co))
        for nm,i,j,nn in sides:
            wd=np.linalg.norm(secs[0][1][j]-secs[0][1][i])
            if nm in skip: peri+=wd; continue
            n3=x*nn[0]+y*nn[1]; base=len(P)
            for q,(c,co) in enumerate(secs):
                p0,p1=co[i],co[j]; e=(p1-p0)/(np.linalg.norm(p1-p0)+1e-9); A=p0+e*ch;B=p1-e*ch; zz=z*(chz if q==0 else -chz if q==k else 0)
                for pp,uu in ((A,peri+ch),(B,peri+wd-ch)): P.append(c+x*pp[0]+y*pp[1]+zz);N.append(n3); uv=np.array([uu/t,-(np.linalg.norm(c-a))/t]); U.append((uv[::-1] if rotuv else uv)+o)
            for q in range(k): v=base+q*2; F+=[[v,v+1,v+3],[v,v+3,v+2]]
            peri+=wd
        if ch:  # long chamfers share the face normals, so edges shade as if rounded
            for (nm,i,j,nn),(nm2,i2,j2,nn2) in zip(sides,sides[1:]+sides[:1]):
                if nm in skip or nm2 in skip: continue
                base=len(P)
                for q,(c,co) in enumerate(secs):
                    p0,p1=co[i],co[j];e=(p1-p0)/(np.linalg.norm(p1-p0)+1e-9);A=p1-e*ch;p2=co[j2];e2=(p2-p1)/(np.linalg.norm(p2-p1)+1e-9);B=p1+e2*ch; zz=z*(chz if q==0 else -chz if q==k else 0)
                    for pp,n_,du in ((A,nn,0),(B,nn2,ch*1.4)): P.append(c+x*pp[0]+y*pp[1]+zz);N.append(x*n_[0]+y*n_[1]); uv=np.array([du/t,-(np.linalg.norm(c-a))/t]);U.append((uv[::-1] if rotuv else uv)+o)
                for q in range(k): v=base+q*2;F+=[[v,v+1,v+3],[v,v+3,v+2]]
        if ends:
            for q,sg,key in ((0,-1,'s'),(k,1,'e')):
                if key in skip: continue
                c,co=secs[q]; base=len(P); ins=co*(1-2*ch/np.array([w,h])) if ch else co
                for pp in ins: P.append(c+x*pp[0]+y*pp[1]);N.append(z*sg);U.append(pp/t*.6+o)
                F+=[[base,base+2,base+1],[base,base+3,base+2]] if sg<0 else [[base,base+1,base+2],[base,base+2,base+3]]
                if ch:
                    for m,(nm,i,j,nn) in enumerate(sides):
                        if nm in skip: continue
                        p0,p1=co[i],co[j];e=(p1-p0)/(np.linalg.norm(p1-p0)+1e-9);A=p0+e*ch;B=p1-e*ch;b2=len(P);n3=x*nn[0]+y*nn[1]
                        for pp,off,n_ in ((A,-sg*chz,n3),(B,-sg*chz,n3),(ins[j],0,z*sg),(ins[i],0,z*sg)): P.append(c+x*pp[0]+y*pp[1]+z*off);N.append(n_);U.append(pp/t+o)
                        F+=[[b2,b2+2,b2+1],[b2,b2+3,b2+2]] if sg>0 else [[b2,b2+1,b2+2],[b2,b2+2,b2+3]]
        P=np.array(P);F=np.array(F); s.fixwind(P,N,F); tt=(P-a)@z; mg=min(.45,.28*L); s.add(mat,P,N,U,F,g,b_,aoff=.02,aoP=(P+z*(np.where(np.abs(np.asarray(N)@z)>.5,0,np.clip(tt,mg,L-mg)-tt))[:,None]) if L>3*max(w,h) else None)
    def fixwind(s,P,N,F):
        N=np.asarray(N,float); fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); m=(fn*(N[F[:,0]]+N[F[:,1]]+N[F[:,2]])).sum(1)<0; F[m]=F[m][:,::-1]
    def block(s,c,size,mat='block',yaw=0,ch=None,jit=None,skip='',g=None,pitch=0,roll=0,minlod=0.,**k):
        """chamfered box, centre c, size (x,y,z)"""
        s.push(c,yaw,pitch,roll); x,y,z=size; s.beam((0,0,-z/2),(0,0,z/2),x,y,mat,ch=ch,jit=jit,skip=skip,g=g,minlod=minlod,**k); s.pop()
    def rock(s,c,r,mat='stone',g=None,flat=.7,sub=1):
        """irregular rounded stone"""
        if s.lod: return s.block(c,(r*1.6,r*1.6*flat,r*1.6),mat,yaw=s.r.uniform(0,3),jit=0,g=g)
        m=trimesh.creation.icosphere(subdivisions=sub); P=m.vertices.copy(); d=s.r.uniform(.72,1.12,len(P)); f=np.abs(P).max(1,keepdims=True); P=P/f**.55*d[:,None]; P=P*np.array([1,flat,s.r.uniform(.75,1.1)])*r@rot(s.r.uniform(0,6.3)).T; F=m.faces.copy(); fn=nz(np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]])); N=np.zeros_like(P); [np.add.at(N,F[:,k],fn) for k in range(3)]; N=nz(N); t=TILE[mat]; o=s.r.uniform(0,1,2)
        # box-project per face
        Pq=P[F].reshape(-1,3);Nq=(N[F]*.6+fn[:,None]*.4).reshape(-1,3);ax=np.abs(fn).argmax(1).repeat(3); U=np.where((ax==0)[:,None],Pq[:,[2,1]],np.where((ax==1)[:,None],Pq[:,[0,2]],Pq[:,[0,1]]))*np.array([1,-1])/t+o
        if s.single and mat=='block': q=s.FACES[s.r.integers(5)]; U=(U-o)*t*min(1/t,.082/(r*.72))+[(q[0]+q[2])/2,(q[1]+q[3])/2]; sv,s.single=s.single,False; s.add(mat,Pq+np.asarray(c,float),Nq,U,np.arange(len(Pq)).reshape(-1,3),g); s.single=sv; return
        s.add(mat,Pq+np.asarray(c,float),Nq,U,np.arange(len(Pq)).reshape(-1,3),g)
    # ---- walls
    def wall(s,p0,p1,y0,y1,mat='stone',th=.5,holes=(),cell=1.3,bump=.03,top=False,ends=False,back=False,g=None,gable=None,toprag=0.,uvo=None,yt=None,cellv=None,uadd=()):
        """vertical wall face from p0 to p1 (x,z); outside is to the RIGHT of travel p0->p1 seen from above (cross(up,dir) flipped -> see n).
        holes: (u0,v0,u1,v1) metres along / above y0, with reveals th deep. gable: function u->height (overrides y1). toprag: ruined top edge."""
        p0=np.asarray(p0,float);p1=np.asarray(p1,float);d=p1-p0;L=np.linalg.norm(d);d/=L; D=V(d[0],0,d[1]);n=V(-d[1],0,d[0]); t=TILE[mat]; H=y1-y0; O=V(p0[0],y0,p0[1])
        cell=cell*(3.2 if s.lod else 1); cellv=cell if cellv is None else cellv*(2 if s.lod else 1); us={0.,L}|{float(u) for u in uadd if 0<u<L};vs={0.,H}
        for h in holes: us|={h[0],h[2]};vs|={h[1],h[3]}
        def fill(a,c):
            a=sorted(a);o=[a[0]]
            for q in a[1:]: m=max(1,int(np.ceil((q-o[-1])/c-.25)));st=o[-1];o+=[st+(q-st)*k/m for k in range(1,m+1)]
            return np.array(o)
        us=fill(us,cell);vs=fill(vs,cellv); nu,nv=len(us),len(vs); uo=s.r.uniform(0,1,2) if uvo is None else np.asarray(uvo)
        hh=np.full(nu,H) if gable is None else np.array([gable(u) for u in us]); 
        if toprag: rr=s.r.uniform(-1,.25,nu)*toprag; rr[0]=rr[-1]=0 if toprag<.3 else rr[0]*.3; hh=hh+rr
        Pg=np.zeros((nv,nu,3))
        for i,v in enumerate(vs):
            for j,u in enumerate(us): Pg[i,j]=O+D*u+V(0,v*(hh[j]/H) if (gable is not None or toprag) else v,0)
        interior=np.ones((nv,nu)); interior[:,0]=interior[:,-1]=0; interior[0,:]*=.4; 
        for h in holes: interior[np.ix_((vs>=h[1]-1e-6)&(vs<=h[3]+1e-6),(us>=h[0]-1e-6)&(us<=h[2]+1e-6))]=0
        disp=noise3(Pg.reshape(-1,3),.42,1).reshape(nv,nu)*bump*2+noise3(Pg.reshape(-1,3),1.1,2).reshape(nv,nu)*bump; disp=disp*interior*(0 if s.lod else 1); Pd=Pg+n*disp[...,None]
        F=[];I=lambda i,j:i*nu+j
        for i in range(nv-1):
            for j in range(nu-1):
                um,vm=(us[j]+us[j+1])/2,(vs[i]+vs[i+1])/2
                if any(h[0]<um<h[2] and h[1]<vm<h[3] for h in holes): continue
                a,b,c,e=I(i,j),I(i,j+1),I(i+1,j+1),I(i+1,j); F+=[[a,b,c],[a,c,e]] if (i+j)%2 else [[a,b,e],[b,c,e]]
        UV=np.stack([np.tile(us,(nv,1))/t,-(Pg[...,1]-y0)/t],-1)+uo; du=np.gradient(Pd,axis=1) if nu>1 else 0;dv=np.gradient(Pd,axis=0);N=nz(np.cross(du,dv)); N=np.where(((N@n)[...,None])<0,-N,N); F=np.array(F);P=Pd.reshape(-1,3);N=N.reshape(-1,3);s.fixwind(P,np.tile(n,(len(P),1)),F); s.add(mat,P,N,UV.reshape(-1,2),F,g,aoff=.26)   # sample AO in front of the wall: many of its corners hide behind timbers and quoins
        ins=-n*th
        for h in holes:
            q=[O+D*h[0]+V(0,h[1],0),O+D*h[2]+V(0,h[1],0),O+D*h[2]+V(0,h[3],0),O+D*h[0]+V(0,h[3],0)]
            for a,b in ((0,1),(1,2),(2,3),(3,0)): s.quad(mat,[q[a],q[b],q[b]+ins,q[a]+ins],g=g)
        if top or toprag or gable is not None and top: 
            for j in range(nu-1): s.quad(mat,[Pd[-1,j],Pd[-1,j+1],Pd[-1,j+1]+ins,Pd[-1,j]+ins],g=.35 if g is None else g)
        if ends:
            s.quad(mat,[Pd[0,0]+ins,Pd[0,0],Pd[-1,0],Pd[-1,0]+ins],g=g); s.quad(mat,[Pd[0,-1],Pd[0,-1]+ins,Pd[-1,-1]+ins,Pd[-1,-1]],g=g)
        if back:
            Pb=Pg+ins-n*disp[...,None]*.5; Fb=F[:,::-1]; s.add(mat,Pb.reshape(-1,3),-N,UV.reshape(-1,2)*np.array([-1,1]),Fb,g,aoff=.2)
        return n
    # ---- roofs
    def slates(s,e0,e1,r0,r1,mat='slate',exp=.45,cell=.95,butt=.03,sag=.0,rag=.035,g=.12,holes=None,under=True,th=.10):
        """roof slope: eave e0->e1, ridge r0->r1 (r0 above e0). Lapped courses with real steps. Outside up. sag: ridge/rafter dip."""
        e0,e1,r0,r1=map(lambda q:np.asarray(q,float),(e0,e1,r0,r1)); W=np.linalg.norm(e1-e0);Sl=np.linalg.norm((r0+r1-e0-e1)/2); n=nz(np.cross(e1-e0,r0-e0)); n=n if n[1]>0 else -n; t=TILE[mat]; o=s.r.uniform(0,1,2)
        nc=max(2,int(round(Sl/exp))); nu=max(2,int(round(W/cell)))+1
        if s.lod: nc=2;nu=min(nu,4)
        def pt(u,v): p=(e0*(1-u)+e1*u)*(1-v)+(r0*(1-u)+r1*u)*v; return p-V(0,1,0)*sag*np.sin(np.pi*u)*(.08+.92*v)-n*sag*.35*np.sin(np.pi*v)
        us=np.linspace(0,1,nu)
        if s.lod:
            Pp=np.array([[pt(u,v)+n*.03 for u in us] for v in np.linspace(0,1,nc+1)]); ed=(e1-e0)/W; UV=np.array([[(((pt(u,v)-e0)@ed)/t+o[0],-v*Sl/t+o[1]) for u in us] for v in np.linspace(0,1,nc+1)]); s.grid(mat,Pp,UV,g=g,flip=(np.cross(Pp[0,1]-Pp[0,0],Pp[1,0]-Pp[0,0])@n)<0,aoff=.7)
        else:
            rows=9.0/ t  # texture has about 27 slate rows per 3 m tile
            for i in range(nc):
                v0,v1=i/nc,(i+1)/nc; lo=[];hi=[]
                jl=s.r.uniform(-1,1,nu)*rag; jb=s.r.uniform(.6,1.25,nu)*butt
                for j,u in enumerate(us): dv=(jl[j]-.05*(i>0))/Sl; lo.append(pt(u,v0+dv)+n*jb[j]); hi.append(pt(u,min(v1+.04/Sl,1))+n*.006)
                lo=np.array(lo);hi=np.array(hi); uo=o[0]+s.r.uniform(0,.3); vb=round(v0*Sl*9)/9.; ed=(e1-e0)/W; UVl=np.stack([(lo-e0)@ed/t+uo,np.full(nu,-vb/t)+o[1]],1);UVh=np.stack([(hi-e0)@ed/t+uo,UVl[:,1]-(Sl/nc+.05)/t],1)
                keep=np.ones(nu-1,bool) if holes is None else np.array([not holes((us[j]+us[j+1])/2,(v0+v1)/2) for j in range(nu-1)])
                P=np.concatenate([lo,hi]);N=np.tile(n,(2*nu,1)); F=[]
                for j in range(nu-1):
                    if keep[j]: F+=[[j,j+1,nu+j+1],[j,nu+j+1,nu+j]]
                if not F: continue
                F=np.array(F);s.fixwind(P,N,F); gg=np.concatenate([np.full(nu,g+.10),np.full(nu,g*.6)])+noise3(s.w(P),.35,3)*.22; s.add(mat,P,N,np.concatenate([UVl,UVh]),F,np.clip(gg,0,1))
                bt=lo-n*(jb[:,None]+.012); P=np.concatenate([bt,lo]); dn=nz((e0-r0)); N=np.tile(nz(dn+n*.15),(2*nu,1)); F=[]
                for j in range(nu-1):
                    if keep[j]: F+=[[j,j+1,nu+j+1],[j,nu+j+1,nu+j]]
                F=np.array(F);s.fixwind(P,N,F); s.add(mat,P,N,np.concatenate([UVl+[0,.012],UVl]),F,np.full(2*nu,g+.15))
        if under:
            c=[pt(0,0),pt(1,0),pt(1,1),pt(0,1)]; q=[p-n*th for p in c]; 
            if s.lod: s.quad('planks',[q[1],q[0],q[3],q[2]] if np.cross(q[0]-q[1],q[2]-q[1])@n<0 else q,n=-n,rotuv=False)
            else:
                m=4; Pp=np.array([[pt(u,v)-n*th for u in np.linspace(0,1,m)] for v in (0,.5,1)]); UV=np.array([[(u*W/1.6,-v*Sl/1.6) for u in np.linspace(0,1,m)] for v in (0,.5,1)]); s.grid('planks',Pp,UV,g=0,flip=(np.cross(Pp[0,1]-Pp[0,0],Pp[1,0]-Pp[0,0])@n)>0)
        return pt,n
    def ridge(s,a,b,sag=0.,w=.32,mat='stone',step=.85,g=.3):
        """ridge stones following the sag"""
        a,b=np.asarray(a,float),np.asarray(b,float);L=np.linalg.norm(b-a);m=max(2,int(L/step)) if not s.lod else 3; pt=lambda u:a*(1-u)+b*u-V(0,sag*np.sin(np.pi*u),0)
        for i in range(m): p,q=pt(i/m),pt((i+1)/m+.0); s.beam(p+V(0,s.r.uniform(-.012,.02),0),q,w*s.r.uniform(.92,1.06),w*.42,mat,ch=.03,skip='b' if s.lod else '',ends=not s.lod,g=g,minlod=0)
    def thatch(s,e0,e1,r0,r1,mat='thatch',th=.34,cell=.8,sag=.0,lump=.05,g=.12,rnd=True,gable_ends=(True,True),nv=None):
        """thick soft roof slope with a rounded, hanging eave"""
        e0,e1,r0,r1=map(lambda q:np.asarray(q,float),(e0,e1,r0,r1));W=np.linalg.norm(e1-e0);Sl=np.linalg.norm(r0-e0);n=nz(np.cross(e1-e0,r0-e0));n=n if n[1]>0 else -n; nu=max(3,int(W/cell))+1 if not s.lod else 4; dn=nz(e0-r0);t=TILE[mat];o=s.r.uniform(0,1,2)
        # profile across: under edge -> round nose -> up the slope
        pr=[(-th*.05,-th*.95,.9),(.16*th/.34,-th*.75,.9),(.20*th/.34,-th*.35,1.),(.10*th/.34,-.04,1.)]; vs=np.linspace(0,1,(nv or (max(3,int(Sl/.95)))) if not s.lod else 3)[1:]
        if s.lod: pr=[(0,-th*.9,.9),(.14,-.05,1.)]
        us=np.linspace(0,1,nu);R=[];U=[];acc=0;prev=None
        for (d,h,_) in pr: R.append([e0*(1-u)+e1*u+dn*d+n*(h+th*.5) for u in us]); acc+=0 if prev is None else np.hypot(d-prev[0],h-prev[1]); prev=(d,h); U.append([(u*W/t+o[0],-acc/t+o[1]) for u in us])
        for v in vs: R.append([(e0*(1-u)+e1*u)*(1-v)+(r0*(1-u)+r1*u)*v+n*th*.5-V(0,1,0)*sag*np.sin(np.pi*u)*v for u in us]); U.append([(u*W/t+o[0],-(acc+v*Sl)/t+o[1]) for u in us])
        R=np.array(R);U=np.array(U); 
        if not s.lod: q=s.w(R.reshape(-1,3)); R=R+n*((noise3(q,.55,0)*lump+noise3(q,1.5,1)*lump*.45).reshape(R.shape[:2])[...,None])
        gg=np.clip(g+noise3(s.w(R.reshape(-1,3)),.3,2).reshape(R.shape[:2])*.28,0,1); fl=(np.cross(R[-1,1]-R[-1,0],R[-1,0]-R[-2,0])@n)<0; s.grid(mat,R,U,g=gg,flip=fl,aoff=.5 if s.lod else .1)
        for k,(j,ok) in enumerate(((0,gable_ends[0]),(-1,gable_ends[1]))):   # gable thickness
            if not ok: continue
            top=R[len(pr)-1:,j];bot=top-n*th*.95; m=len(top); P=np.concatenate([bot,top]);out=nz((e0-e1) if j==0 else (e1-e0)); F=[]
            for i in range(m-1): F+=[[i,i+1,m+i+1],[i,m+i+1,m+i]]
            F=np.array(F);N=np.tile(out,(2*m,1));N[m:]=nz(N[m:]+n*.8);s.fixwind(P,np.tile(out,(2*m,1)),F); q=np.concatenate([np.stack([np.zeros(m),np.arange(m)*.4],1),np.stack([np.full(m,th/t),np.arange(m)*.4],1)]); s.add(mat,P,N,q,F,g)
        a,b_=(e0+dn*.02-n*th*.45),(e1+dn*.02-n*th*.45); s.quad(mat,[a,b_,r1-n*th*.45,r0-n*th*.45] if np.cross(b_-a,r0-a)@n<0 else [b_,a,r0-n*th*.45,r1-n*th*.45],n=-n)
        return n
    # ---- round things
    def lathe(s,prof,seg=16,mat='stone',c=(0,0,0),g=None,cap=False,a0=0,a1=2*np.pi,smooth=True,uvw=None,jag=None,two=False,b=0.,vv=None,flipn=False):
        """prof [(r,y)...] bottom to top on the outside. jag: function(angle,i)->dy for ruined rims."""
        prof=np.asarray(prof,float); seg=max(5,seg//2) if s.lod else seg; t=TILE[mat]; m=len(prof);full=abs(a1-a0-2*np.pi)<1e-6; th=np.linspace(a0,a1,seg+1); L=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(prof,axis=0).T))]); rm=prof[:,0].max(); per=uvw or max(1,round((a1-a0)*rm/t)); o=s.r.uniform(0,1,2) if uvw is None else np.zeros(2)
        d=np.gradient(prof,axis=0) if smooth else None; P=[];N=[];U=[];F=[]
        def nn(dr,dy): q=V(dy,-dr);q/=np.linalg.norm(q)+1e-9; return q
        rows=[(i,nn(*d[i])) for i in range(m)] if smooth else sum([[(i,nn(*(prof[i+1]-prof[i]))),(i+1,nn(*(prof[i+1]-prof[i])))] for i in range(m-1)],[])
        for i,q in rows:
            for k,a in enumerate(th):
                dy=jag(a,i) if jag else 0; P.append([prof[i,0]*np.cos(a),prof[i,1]+dy,prof[i,0]*np.sin(a)]);N.append([q[0]*np.cos(a),q[1],q[0]*np.sin(a)]);U.append([per*k/seg+o[0],(-L[i]/t+o[1]) if vv is None else vv[i]])
        w=seg+1; pairs=[(i,i+1) for i in range(m-1)] if smooth else [(2*i,2*i+1) for i in range(m-1)]
        for i,j in pairs:
            for k in range(seg): a,b2,c_,e=i*w+k,i*w+k+1,j*w+k+1,j*w+k;F+=[[a,b2,c_],[a,c_,e]]
        P=np.array(P)+np.asarray(c,float);N=np.array(N)*(-1 if flipn else 1);F=np.array(F)
        ar=np.linalg.norm(np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]),axis=1);F=F[ar>1e-8]; s.fixwind(P,N,F); s.add(mat,P,N,U,F,g,b)
        if two: s.add(mat,P,-N,U,F[:,::-1],g,b)
        if cap: r,y=prof[-1]; q=np.array([[r*np.cos(a),y,r*np.sin(a)] for a in th[:-1]]+[[0,y,0]])+np.asarray(c,float);k=len(q)-1;s.add(mat,q,np.tile([0,1.,0],(k+1,1)),q[:,[0,2]]/t,[[(i+1)%k,i,k] for i in range(k)],.3 if g is None else g)
    def tube(s,pts,r,mat='iron',seg=6,g=None,cap=True,minlod=.07):
        pts=np.asarray(pts,float);n=len(pts);r=np.broadcast_to(np.asarray(r,float),(n,)); 
        if s.lod:
            if r.max()<minlod: return
            seg=4; k=np.unique(np.linspace(0,n-1,8 if n>12 else 3).astype(int)) if n>3 else list(range(n)); pts=pts[k];r=r[k];n=len(k)
        d=nz(np.gradient(pts,axis=0));up=V(0,1,0) if abs(d[0][1])<.8 else V(1,0,0);X=nz(np.cross(up,d));Y=np.cross(d,X);th=np.linspace(0,2*np.pi,seg+1);L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]);t=TILE[mat];o=s.r.uniform(0,1,2)
        D=X[:,None]*np.cos(th)[None,:,None]+Y[:,None]*np.sin(th)[None,:,None];P=(pts[:,None]+D*r[:,None,None]).reshape(-1,3);N=D.reshape(-1,3);per=max(2*np.pi*r.max()/t,.15);U=np.array([[per*k/seg+o[0],-L[i]/t+o[1]] for i in range(n) for k in range(seg+1)]);F=[];w=seg+1
        for i in range(n-1):
            for k in range(seg):a=i*w+k;F+=[[a,a+1,a+w+1],[a,a+w+1,a+w]]
        F=np.array(F);s.fixwind(P,N,F);s.add(mat,P,N,U,F,g)
        if cap and not s.lod:
            for i,sg in ((0,-1),(n-1,1)):
                q=np.concatenate([P[i*w:i*w+seg],[pts[i]]]);F=np.array([[k,(k+1)%seg,seg] for k in range(seg)]);N2=np.tile(d[i]*sg,(seg+1,1));s.fixwind(q,N2,F);s.add(mat,q,N2,q[:,[0,1]]/t,F,g)
    # ---- openings
    def arch(s,c,w,h,depth,mat='block',vs=.34,n=9,yaw=0,pointed=.18,jamb=True,g=None,proj=.06):
        """stone surround with real voussoirs. c = bottom centre at the wall face, facing +z in local yaw. h = full height."""
        s.push(c,yaw); R=w/2; sp=h-R*(1+pointed); n=n if not s.lod else 5
        f=lambda a:V(-np.cos(a)*R,sp+np.sin(a)*R*(1+pointed),0)
        if jamb:
            y=0;i=0
            while y<sp-.05:
                hh=min(s.r.uniform(.34,.52) if not s.lod else sp,sp-y)
                for sg in (-1,1): ww=vs*(1.25 if (i+(sg>0))%2 else .9) if not s.lod else vs; s.block((sg*(R+ww/2),y+hh/2,-depth/2+proj),(ww,hh-.015,depth),mat,g=g,ch=.025)
                y+=hh;i+=1
        for i in range(n):
            a0,a1=np.pi*i/n,np.pi*(i+1)/n; am=(a0+a1)/2; key=(i==n//2); p=f(am);d=nz(V(-np.cos(am)*1.0,np.sin(am)*(1+pointed*.5),0)); L=np.linalg.norm(f(a1)-f(a0))*1.02; tt=vs*(1.25 if key else s.r.uniform(.92,1.05)); q=p+d*tt/2; s.push((q[0],q[1],-depth/2+proj+(.03 if key else 0)),0,0,np.arctan2(-d[0],d[1])); s.block((0,0,0),(L,tt,depth),mat,g=g,ch=.025); s.pop()
        s.pop()
    def door(s,c,w,h,yaw=0,arch=False,open_=0.,iron=True,mat='planks',th=.09,frame=True,anchor='door',carve=False):
        """boarded door with ledges, studs, strap hinges and a ring. c = bottom centre on the plane of the leaf, facing +z."""
        s.push(c,yaw)
        if frame:
            for sg in (-1,1): s.beam((sg*(w/2+.09),0,.02),(sg*(w/2+.09),h+.16,.02),.18,.2,'timber',up=(0,0,1),skip='b' if s.lod else '',minlod=.1)
            s.beam((-w/2-.24,h+.10,.03),(w/2+.24,h+.10,.03),.24,.2,'timber',minlod=.1)
        s.push((-w/2,0,0),-open_); nb=max(3,int(round(w/.24))) if not s.lod else 1; x=0
        for i in range(nb):
            bw=w/nb; s.beam((x+bw/2,.03,0),(x+bw/2,h-(.0 if s.lod else s.r.uniform(0,.02)),0),bw-.008,th,mat,up=(0,0,1),ch=.010,jit=.003,minlod=0,skip='se' if s.lod else ''); x+=bw
        if not s.lod:
            for y in (.28,h*.52,h-.32): s.beam((.04,y,-th*.8),(w-.04,y,-th*.8),.05,.16,'timber')
            if iron:
                for y in (.34,h-.36):
                    s.beam((-.02,y,th/2+.008),(w*.74,y,th/2+.008),.02,.065,'iron',taper=.6,ch=.004); s.tube([(-.02,y-.06,th/2+.02),(-.02,y+.06,th/2+.02)],.022,'iron',5)
                    for i in range(3): s.block((w*(.12+.24*i),y,th/2+.02),(.035,.035,.02),'iron',ch=.008)
                a=np.linspace(0,2*np.pi,9); s.tube(np.stack([w*.86+.055*np.cos(a),h*.46+.055*np.sin(a)-.05,np.full(9,th/2+.03)],1),.010,'iron',4,cap=False); s.block((w*.86,h*.46,th/2+.012),(.07,.10,.02),'iron')
        s.pop()
        if anchor: s.anchor(anchor,(0,0,.6),(0,0,1),width=w,height=h)
        s.pop()
    def window(s,c,w,h,yaw=0,glow=1.,shutters=True,mull=(1,0),depth=.16,frame=.10,sill=True,mat='timber',leaded=False,open_=None):
        """deep-set window. c = centre on the wall face, facing +z. The pane carries the glow mask."""
        s.push(c,yaw); d=-depth
        s.glass([(-w/2,-h/2,d),(w/2,-h/2,d),(w/2,h/2,d),(-w/2,h/2,d)],w,h,glow)
        f=frame; k=dict(minlod=.05)
        s.beam((-w/2-f*.6,h/2+f*.35,0),(w/2+f*.6,h/2+f*.35,0),f*1.5,f*1.2,mat,**k)
        if sill: s.beam((-w/2-f,-h/2-f*.4,.03),(w/2+f,-h/2-f*.4,.03),f*2.2,f*.9,mat,**k)
        for sg in (-1,1): s.beam((sg*(w/2+f*.35),-h/2,-.05),(sg*(w/2+f*.35),h/2,-.05),f*1.2,f*1.6,mat,up=(0,0,1),ends=False,skip='b',**k)
        if not s.lod:
            for i in range(1,mull[0]+1): x=-w/2+w*i/(mull[0]+1); s.beam((x,-h/2,d+.03),(x,h/2,d+.03),.045,.05,mat,up=(0,0,1),ends=False,skip='b',ch=0,jit=0)
            for i in range(1,mull[1]+1): y=-h/2+h*i/(mull[1]+1); s.beam((-w/2,y,d+.025),(w/2,y,d+.025),.045,.045,mat,up=(0,0,1),ends=False,skip='b',ch=0,jit=0)
        if shutters:
            for sg in (-1,1):
                a=(s.r.uniform(.05,.5) if open_ is None else open_); s.push((sg*(w/2+f*.8),0,.055),0); s.push((0,0,0),-sg*a if sg>0 else a); sw=w/2*1.04; nb=2 if not s.lod else 1
                for i in range(nb): x=sg*(sw/nb)*(i+.5); s.beam((x,-h/2-.02-.02*i,0),(x,h/2+.02-.012*i,0),sw/nb-.012,.035,'planks',up=(0,0,1),ch=0,jit=.003,minlod=0,skip='s' if not s.lod else 'selrb')
                if not s.lod:
                    for y in (-h*.28,h*.28): s.beam((sg*.03,y,.03),(sg*(sw-.03),y,.03),.03,.07,'planks',ch=0,jit=0,ends=False,skip='r' if sg>0 else 'l')
                s.pop();s.pop()
        s.anchor('window',(0,0,.05),(0,0,1),size=[round(w,2),round(h,2)]); s.pop()
    def glass(s,p,w,h,glow=1.):
        """leaded pane from the cloth atlas (256 px = 1.2 m)"""
        x=min(w/1.2,.98)*.25;y=min(h/1.2,.98)*.25;u,v=.752+s.r.uniform(0,max(.0,.246-x)),.752+s.r.uniform(0,max(.0,.246-y)); s.quad('cloth',p,uv=[[u,v+y],[u+x,v+y],[u+x,v],[u,v]],b=glow,g=0,ao=.75)
    def stairs(s,c,w,rise,run,n,yaw=0,mat='block',solid=True,g=.15,rail=False,floor=True):
        """steps climbing towards -z from c (bottom front centre)"""
        s.push(c,yaw); m=n if not s.lod else max(3,n//3); k=n/m
        for i in range(m):
            h=(i+1)*rise*k; zc=-(i+.5)*run*k
            s.block((s.r.uniform(-.012,.012) if not s.lod else 0,h-rise*k/2 if not solid else h/2,zc-.02),(w,rise*k if not solid else h,run*k+.05),mat,ch=.025,jit=.012,skip='b',g=g)
        if floor: s.ramp((0,0,0),(0,n*rise,-n*run),w)
        s.pop()
    def chain(s,a,b,sag=.2,mat='iron',r=.014,step=.11):
        if s.lod: return
        a,b=np.asarray(a,float),np.asarray(b,float); m=max(3,int(np.linalg.norm(b-a)/.45)); t=np.linspace(0,1,m+1); s.tube([a*(1-q)+b*q-V(0,sag*4*q*(1-q),0) for q in t],r,mat,4)
    def rope(s,pts,r=.018,mat='thatch',seg=5,minlod=.03): s.tube(pts,r,mat,seg,minlod=minlod)
    def bell(s,c,h,mat='bronze',seg=20,band=True,clapper=True,yoke=False,g=None,crown=True,ring=None):
        """c = lip centre. h = height of the bell body. Classic long-waisted northern profile."""
        R=h*.52; pr=[(1.0,0),(1.02,.02),(.985,.07),(.90,.14),(.80,.24),(.705,.36),(.635,.50),(.60,.64),(.585,.76),(.555,.84),(.47,.905),(.34,.94),(.0,.955)]; pr=[(a*R,b*h) for a,b in pr]; s.push(c)
        sg=seg if h>.5 else 12
        if band and not s.lod:
            pr0=pr; s.lathe(pr0[:4],sg,mat,g=g); s.lathe([pr0[3],pr0[4]],sg,mat,g=g); 
            A=np.array(pr0); y=A[:,1]; rr=lambda q:np.interp(q,y,A[:,0]); lo,hi=.245*h,.42*h; s.lathe([(rr(lo),lo),(rr((lo+hi)/2)+.012*h,(lo+hi)/2),(rr(hi),hi)],sg,'carving',uvw=2.,vv=[.625,.5625,.502],g=g); s.lathe([(rr(hi),hi),(rr(.50*h),.5*h),(rr(.60*h),.6*h)],sg,mat,g=g); lo2,hi2=.60*h,.76*h; s.lathe([(rr(lo2),lo2),(rr((lo2+hi2)/2)+.008*h,(lo2+hi2)/2),(rr(hi2),hi2)],sg,'carving',uvw=2.,vv=[.749,.695,.641],g=g); s.lathe([(rr(hi2),hi2)]+pr0[9:],sg,mat,g=g)
            for q in (.235,.43,.59,.77): s.lathe([(rr(q*h)-.002,(q-.012)*h),(rr(q*h)+.016*h,q*h),(rr(q*h)-.002,(q+.012)*h)],sg,mat,g=g)
        else: s.lathe(pr if h>.45 else pr[::2]+[pr[-1]],sg,mat,g=g)
        inn=[(a*.90,b) for a,b in pr[1:-2:2]]; s.lathe([(pr[0][0],0)]+inn+[(0,.88*h)],sg,mat,flipn=True,g=.1)
        if crown and not s.lod:
            for i in range(3 if h>.5 else 1):
                a=i*np.pi/3; t=np.linspace(0,np.pi,7); s.tube(np.stack([np.cos(a)*np.cos(t)*.17*h,.94*h+np.sin(t)*.17*h,np.sin(a)*np.cos(t)*.17*h],1),.032*h,mat,5)
        if clapper: s.tube([(0,.86*h,0),(0,.16*h,0)],.022*h,'iron',5); s.lathe([(.0,.02*h),(.07*h,.05*h),(.085*h,.11*h),(.06*h,.17*h),(.02*h,.20*h)],8,'iron')
        s.pop()
    # ---- bookkeeping
    def anchor(s,type,p,d=(0,0,1),**k): q=s.w(p);v=nz(np.asarray(d,float)@s.M.T); s.anchors.append(dict(type=type,p=[round(float(x),3) for x in q],dir=[round(float(x),3) for x in v],**{a:(b if isinstance(b,(str,list)) else round(float(b),3)) for a,b in k.items()}))
    def yaw(s): return float(np.arctan2(s.M[0,2],s.M[2,2]))
    def cbox(s,c,size,**k): q=s.w(c); s.col.append(dict(type='box',center=[round(float(x),3) for x in q],half=[round(float(x)/2,3) for x in size],yaw=round(s.yaw(),4),**k))
    def ccyl(s,c,r,h,**k): q=s.w(c); s.col.append(dict(type='cylinder',base=[round(float(x),3) for x in q],radius=round(float(r),3),height=round(float(h),3),**k))
    def floor(s,c,size,**k): q=s.w(c); s.floors.append(dict(type='rect',center=[round(float(x),3) for x in q],half=[round(size[0]/2,3),round(size[1]/2,3)],yaw=round(s.yaw(),4),**k))
    def ramp(s,a,b,w,**k): p,q=s.w(a),s.w(b); s.floors.append(dict(type='ramp',a=[round(float(x),3) for x in p],b=[round(float(x),3) for x in q],width=round(float(w),3),**k))
    # ---- finish
    def build(s,warp=.045,lean=(0,0),wf=.16,ao=True,ground=True,aodist=2.4,moss=1.,damp=.7,aon=48,cull=1e9):
        by={}
        for p in s.parts: by.setdefault((p['node'],p['mat']),[]).append(p)
        allP=[];meshes=[]
        for (nd,m),ps in by.items():
            o=0;P=[];N=[];U=[];F=[];G=[];B=[];A=[];W=[];OF=[]
            for p in ps: P.append(p['P']);N.append(p['N']);U.append(p['UV']);F.append(p['F']+o);G.append(p['G']);B.append(p['B']);A.append(np.full(len(p['P']),-1. if p['ao'] is None else p['ao']));W.append(np.full(len(p['P']),1. if p['warp'] else 0.));OF.append(np.full(len(p['P']),p['aoff']));o+=len(p['P'])
            P=np.concatenate(P);W=np.concatenate(W)[:,None]
            Q=np.concatenate([p['P'] if p['aoP'] is None else p['aoP'] for p in ps]); de=[p['deform'] for p in ps]
            if any(de): o2=0; P=P.copy();Q=Q.copy(); ex=[(P.__setitem__(slice(a,b),d(P[a:b])),Q.__setitem__(slice(a,b),d(Q[a:b]))) for (a,b),d in zip([(int(x),int(x+len(p['P']))) for x,p in zip(np.cumsum([0]+[len(p['P']) for p in ps[:-1]]),ps)],de) if d]
            P0=P
            if warp:   # one slow crooked field over the whole building: nothing gaps, nothing is straight
                y=np.clip(P[:,1:2]/3.,0,1.4); D=np.stack([noise3(P,wf,0),noise3(P,wf,1)*.6,noise3(P,wf,2)],1)*warp; P=P+D*W*(.25+.75*np.clip(y,0,1)); P[:,0]+=(lean[0]*np.maximum(P[:,1],0)*W[:,0]);P[:,2]+=(lean[1]*np.maximum(P[:,1],0)*W[:,0])
            Q=Q+(P-P0); meshes.append(dict(node=nd,mat=m,P=P,Q=Q,N=np.concatenate(N),UV=np.concatenate(U),F=np.concatenate(F),G=np.concatenate(G),B=np.concatenate(B),A=np.concatenate(A),O=np.concatenate(OF)))
        FF=[];o=0
        for m in meshes: FF.append(m['F']+o);o+=len(m['P'])
        Pall=np.concatenate([m['P'] for m in meshes]);Fall=np.concatenate(FF)
        if cull:   # drop triangles nobody can ever see (backs of quoins, buried beam ends, inner faces)
            vis=visible(Pall,Fall,np.concatenate([m['N'] for m in meshes]),cull,ground); o=0
            for m in meshes: k=len(m['F']); m['F']=m['F'][vis[o:o+k]]; o+=k
        if ao:
            Nall=np.concatenate([m['N'] for m in meshes]); AO=ao_fast(np.concatenate([m['Q'] for m in meshes]),Nall,Pall,Fall,aodist,aon if not s.lod else 32,ground,np.concatenate([m['O'] for m in meshes])); o=0
            for m in meshes: k=len(m['P']);m['AO']=AO[o:o+k];o+=k
        out=[]
        for m in meshes:
            P,N=m['P'],m['N']; a=m.get('AO',np.ones(len(P))); a=np.where(m['A']>=0,m['A'],a); n1=noise3(P,.33,3)*.5+noise3(P,.9,1)*.3; up=np.clip(N[:,1],0,1)
            base=np.clip(1-P[:,1]/.8,0,1)*damp*.8 if ground else 0; auto=base*(.35+.65*np.clip(.6+n1,0,1))+up**2*.30*np.clip(.5+n1*1.3,0,1.2)+np.clip(.45-a,0,1)*.35+np.clip(-N[:,2],0,1)*.10*np.clip(.5+n1,0,1)
            if m['mat'] in ('iron','bronze','cloth','ice','turf','burnt'): auto=auto*.3
            g=np.clip(m['G']+auto*moss,0,1); g=np.where(m['B']>0,m['G']*.4,g); C=np.stack([np.clip(a,0,1),g,m['B'],np.ones(len(P))],1); p,n_,u,c,f=weld(P,N,m['UV'],C,m['F']); 
            if len(f): out.append(dict(node=m['node'],mat='mat_'+m['mat'],P=p,N=n_,UV=u,C=c,F=f))
        return out
def visible(P,F,N,free,ground,n=72):
    t=P[F]; fn=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); fn=nz(fn); ri=RayMeshIntersector(trimesh.Trimesh(P,F,process=False)); g=np.arange(n)+.5;ph=g*2.39996;z=1-g/n*.97;r=np.sqrt(1-z*z);D=np.stack([r*np.cos(ph),r*np.sin(ph),z],1)
    a=np.where(np.abs(fn[:,1:2])>.9,[[1.,0,0]],[[0,1.,0]]);T=nz(np.cross(a,fn));B=np.cross(fn,T); vis=np.zeros(len(F),bool)
    big=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)>.25; rb=np.random.default_rng(3).dirichlet((1,1,1),26)
    for ib,bw in enumerate([(.34,.33,.33),(.86,.07,.07),(.07,.86,.07),(.07,.07,.86),(.47,.47,.06),(.06,.47,.47),(.47,.06,.47)]+list(rb)):
        c=np.einsum('nij,i->nj',t,bw)+fn*.004
        for d in D:
            i=np.nonzero(~vis&(big if ib>6 else True))[0]
            if not len(i): break
            w=T[i]*d[0]+B[i]*d[1]+fn[i]*d[2]; o=c[i]; loc,ray,_=ri.intersects_location(o,w,multiple_hits=False); dist=np.full(len(i),1e12); dist[ray]=np.linalg.norm(loc-o[ray],axis=1)
            if ground: tg=np.where((w[:,1]<-.01)&(o[:,1]>.0),o[:,1]/-np.minimum(w[:,1],-.01),1e12); tg=np.where((tg>.6),1e12,tg); dist=np.minimum(dist,tg)
            vis[i]=dist>free*.999 if free<1e8 else dist>1e8
    return vis
def ao_fast(P,N,MP,MF,dist,n,ground=True,off=None):
    ri=RayMeshIntersector(trimesh.Trimesh(MP,MF,process=False)); g=np.arange(n)+.5;ph=g*2.39996;z=np.sqrt(1-g/n*.98);r=np.sqrt(1-z*z);D=np.stack([r*np.cos(ph),r*np.sin(ph),z],1)
    k=np.concatenate([np.round(P/.01),np.round(N*8)],1).astype(np.int64);_,i,inv=np.unique(k,axis=0,return_index=True,return_inverse=True);inv=inv.reshape(-1);p=P[i];q=nz(N[i]);of=np.full((len(i),1),.012) if off is None else off[i][:,None]
    a=np.where(np.abs(q[:,1:2])>.9,[[1.,0,0]],[[0,1.,0]]);T=nz(np.cross(a,q));B=np.cross(q,T);occ=np.zeros(len(p))
    for d in D:
        w=T*d[0]+B*d[1]+q*d[2];o=p+q*of+w*.004; loc,ray,_=ri.intersects_location(o,w,multiple_hits=False); h=np.zeros(len(p));dd=np.linalg.norm(loc-o[ray],axis=1);h[ray]=np.clip(1-dd/dist,0,1)**.8
        if ground: t=np.where(w[:,1]<-.02,o[:,1]/-np.minimum(w[:,1],-.02),1e9);h=np.maximum(h,np.where(w[:,1]<-.02,np.clip(1-np.maximum(t,0)/dist,0,1)*.75,0))
        occ+=h
    a=np.clip(1-occ/n*1.06,0,1); return .06+.94*a[inv]
MATN=['mat_'+k for k in TILE]
def tris(ms): return sum(len(m['F']) for m in ms)
def write(path,groups):
    """groups: list of (node name, meshes). Materials are bare names; the game supplies the texture array."""
    used=[n for n in MATN if any(m['mat']==n for _,ms in groups for m in ms)]; mats=[dict(name=n,pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=.9)) for n in used]
    write_glb(path,[dict(name=n,prims=[dict(P=m['P'],N=m['N'],UV=m['UV'],C=m['C'],F=m['F'],mat=used.index(m['mat'])) for m in sorted(ms,key=lambda q:MATN.index(q['mat']))]) for n,ms in groups],mats)
