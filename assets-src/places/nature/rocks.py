"""Boulders from Poly Haven scans: decimate -> new UVs (xatlas) -> bake colour + normal from the scan into one shared 2048 atlas.
Tall crag: scans fused into a stack, stratified, coloured with the same cliff layer as the terrain so it belongs to the hillside."""
from branches import *
import xatlas, fast_simplification, trimesh, json
from PIL import Image
from trimesh.ray.ray_pyembree import RayMeshIntersector
AT=2048; ALB=np.zeros((AT,AT,3),np.float32); NOR=np.zeros((AT,AT,3),np.float32); NOR[...]=(.5,.5,1); MSK=np.zeros((AT,AT),bool)
CELL=dict(boulder_a=(0,0,680,680),boulder_b=(684,0,680,680),boulder_c=(1368,0,680,680),boulder_d=(0,684,680,680),boulder_e=(684,684,680,680),slab_a=(1368,684,680,680),crag_a=(0,1368,2048,680))
nz=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
def vnormals(P,F):
    fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); N=np.zeros_like(P); [np.add.at(N,F[:,k],fn) for k in range(3)]; return nz(N)
def decim(P,F,n):
    k=np.round(P/1e-5).astype(np.int64);_,i,inv=np.unique(k,axis=0,return_index=True,return_inverse=True);inv=inv.reshape(-1);P=P[i];F=inv[F];F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])]
    for agg in (3,7,9,12):
        p,f=fast_simplification.simplify(P.astype(np.float32),F.astype(np.int32),target_count=n,agg=agg)
        if len(f)<n*1.1: break
        P,F=p,f
    return p.astype(np.float64),f.astype(np.int64)
def ao_v(P,N,mesh,n=96,dist=None,ground=True,eps=1e-3):
    """hemisphere AO per point with embree; ground plane at y=0 darkens the skirts"""
    ri=RayMeshIntersector(mesh); rng=np.random.default_rng(0); g=np.arange(n)+.5; ph=g*2.39996; z=np.sqrt(1-g/n); r=np.sqrt(g/n); D=np.stack([r*np.cos(ph),r*np.sin(ph),z],1)
    a=np.where(np.abs(N[:,1:2])>.9,[[1.,0,0]],[[0,1.,0]]);T=nz(np.cross(a,N));B=np.cross(N,T); occ=np.zeros(len(P)); S=np.ptp(P,axis=0).max(); dist=dist or S*.7
    for d in D:
        w=T*d[0]+B*d[1]+N*d[2]; o=P+N*S*eps
        hit,ray,_=ri.intersects_location(o,w,multiple_hits=False); h=np.zeros(len(P)); dd=np.linalg.norm(hit-o[ray],axis=1); h[ray]=np.clip(1-dd/dist,0,1)
        if ground: t=np.where(w[:,1]<-.02,o[:,1]/-np.minimum(w[:,1],-.02),1e9); h=np.maximum(h,np.where((t>0)|(o[:,1]<0),np.clip(1-np.maximum(t,0)/dist,0,1)*.8*(w[:,1]<-.02),0))
        occ+=h
    return 1-occ/n
def uv_pages(P,F,cell,pages):
    """wide cell: fill it with several square xatlas pages side by side"""
    x,y,w,h=cell; best=None; lo,hi=1.,400.
    for _ in range(11):
        t=(lo+hi)/2; at=xatlas.Atlas(); at.add_mesh(P.astype(np.float32),F.astype(np.uint32)); co=xatlas.ChartOptions(); co.max_iterations=3; co.normal_deviation_weight=1.2; po=xatlas.PackOptions(); po.padding=4; po.resolution=h-4; po.texels_per_unit=t; at.generate(co,po)
        if at.atlas_count<=pages: lo=t; best=at
        else: hi=t
    at=best; vm,idx,uv=at[0]; pg=at.get_mesh_vertex_assignment(0)[0].astype(np.int64); uv=uv*np.array([at.width,at.height])+np.stack([pg*(w/pages)+x+2,np.full(len(pg),y+2.)],1); print('crag pages',at.atlas_count,'texels/m',round(lo,1)); return P[vm],idx.astype(np.int64),uv/AT,vm
def uv_unwrap(P,F,cell):
    if cell[2]>2*cell[3]: return uv_pages(P,F,cell,3)
    at=xatlas.Atlas(); at.add_mesh(P.astype(np.float32),F.astype(np.uint32)); co=xatlas.ChartOptions(); co.max_iterations=3; co.normal_deviation_weight=1.2; po=xatlas.PackOptions(); po.padding=5; x,y,w,h=cell; po.resolution=max(w,h); at.generate(co,po)
    vm,idx,uv=at[0]; uv=uv*np.array([at.width,at.height]); 
    # keep square texels: scale to fit the cell
    asp=at.width/at.height; s=min((w-8)/at.width,(h-8)/at.height); uv=(uv*s+4+np.array([x,y]))/AT
    return P[vm],idx.astype(np.int64),uv,vm
def texels(P,N,UV,F):
    """rasterise UV space -> per texel tri id + barycentrics"""
    ids=np.full((AT,AT),-1,np.int64); W=np.zeros((AT,AT,3))
    for i,f in enumerate(F):
        a,b,c=UV[f]*AT; x0,y0=np.floor(np.minimum(np.minimum(a,b),c)-1).astype(int);x1,y1=np.ceil(np.maximum(np.maximum(a,b),c)+1).astype(int); X,Y=np.meshgrid(np.arange(x0,x1)+.5,np.arange(y0,y1)+.5)
        ar=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]); 
        if abs(ar)<1e-9: continue
        w0=((b[0]-X)*(c[1]-Y)-(b[1]-Y)*(c[0]-X))/ar;w1=((c[0]-X)*(a[1]-Y)-(c[1]-Y)*(a[0]-X))/ar;w2=1-w0-w1; m=np.minimum(np.minimum(w0,w1),w2); e=-2.0/np.sqrt(abs(ar))
        yy,xx=np.nonzero(m>e); g=(yy+y0,xx+x0); old=ids[g]; ok=(old<0)|(m[yy,xx]>=0); g=(g[0][ok],g[1][ok]); ids[g]=i; w=np.stack([w0,w1,w2],-1)[yy,xx][ok]; w=np.clip(w,0,1); W[g]=w/w.sum(-1,keepdims=True)
    return ids,W
def tangents(P,UV,F):
    e1,e2=P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]];d1,d2=UV[F[:,1]]-UV[F[:,0]],UV[F[:,2]]-UV[F[:,0]]; r=1/(d1[:,0]*d2[:,1]-d2[:,0]*d1[:,1]+1e-20)
    T=(d2[:,1:2]*e1-d1[:,1:2]*e2)*r[:,None];B=(d1[:,0:1]*e2-d2[:,0:1]*e1)*r[:,None]; return nz(T),nz(-B)   # green up = -v
def smp(tex,uv):
    h,w=tex.shape[:2]; x=(uv[:,0]%1)*w-.5;y=(uv[:,1]%1)*h-.5;ix=np.floor(x).astype(int);iy=np.floor(y).astype(int);fx=(x-ix)[:,None];fy=(y-iy)[:,None]; g=lambda j,i:tex[j%h,i%w].astype(np.float32); return (g(iy,ix)*(1-fx)+g(iy,ix+1)*fx)*(1-fy)+(g(iy+1,ix)*(1-fx)+g(iy+1,ix+1)*fx)*fy
def grade(c,lum=.135,sat=.42,tint=(1.0,1.0,.965),con=1.0):
    L=(c*[.2126,.7152,.0722]).sum(-1,keepdims=True); mean=c.mean(0); mean/= (mean*[.2126,.7152,.0722]).sum(); c=c/mean; L2=(c*[.2126,.7152,.0722]).sum(-1,keepdims=True); c=np.clip(L2+(c-L2)*1.0*sat*2,.001,None); c=c*(np.clip(L/np.median(L),.12,3.2)**con)/np.maximum(L2,.05)*L2
    c=c*np.array(tint); return c*(lum/(c*[.2126,.7152,.0722]).sum(-1).mean())
lin=lambda s:np.where(s<=.04045,s/12.92,((s+.055)/1.055)**2.4); srgb=lambda l:np.where(l<=.0031308,l*12.92,1.055*np.clip(l,0,None)**(1/2.4)-.055)
def bake(P,N,UV,F,hi,shade,name,moss=.5,nblend=1.0):
    """hi: trimesh of the high mesh; shade(tri,bary,pos,geomN)-> linear rgb, world normal"""
    ids,W=texels(P,N,UV,F); ys,xs=np.nonzero(ids>=0); t=ids[ys,xs]; w=W[ys,xs]; f=F[t]
    pos=(P[f]*w[...,None]).sum(1); n=nz((N[f]*w[...,None]).sum(1)); S=np.ptp(P,axis=0).max(); ri=RayMeshIntersector(hi)
    tri=np.full(len(pos),-1); hp=pos.copy()
    for d in (.05,.12):
        q=np.nonzero(tri<0)[0]
        if len(q)==0: break
        loc,ray,tr=ri.intersects_location(pos[q]+n[q]*S*d,-n[q],multiple_hits=False); tri[q[ray]]=tr; hp[q[ray]]=loc
    miss=tri<0
    if miss.any():
        _,tri[miss]=cKDTree(hi.triangles_center).query(pos[miss])
    tv=hi.triangles[tri]; b=np.clip(trimesh.triangles.points_to_barycentric(tv,hp),0,1); b/=b.sum(1,keepdims=True)
    rgb,wn=shade(tri,b,hp,n)
    T,B=tangents(P,UV,F); T=T[t];B=B[t]; T=nz(T-n*(T*n).sum(1,keepdims=True)); B=nz(B-n*(B*n).sum(1,keepdims=True)-T*(B*T).sum(1,keepdims=True))
    tn=np.stack([(wn*T).sum(1),(wn*B).sum(1),np.maximum((wn*n).sum(1),.15)],1); tn=nz(tn)
    x,y,w_,h_=CELL[name]
    # moss gathers on upward faces, broken up by the stone's own brightness
    L=(rgb*[.2126,.7152,.0722]).sum(1); up=np.clip((wn[:,1]*.6+n[:,1]*.4-.45)*2.2,0,1); g=np.random.default_rng(5); nm=ndi.gaussian_filter(g.normal(size=(64,64,64)),1.6,mode='wrap'); nm/=nm.std(); u=(hp/S*46)%64; nv=ndi.map_coordinates(nm,u.T,order=1,mode='wrap')
    m=np.clip(up*1.5-.55+nv*.45-(L-np.median(L))*2,0,1)*moss; mc=np.array([.062,.072,.022])*(1+.35*np.clip(nv,-1,1))[:,None]; rgb=rgb*(1-m[:,None])+mc*m[:,None]
    ALB[ys,xs]=srgb(rgb);NOR[ys,xs]=tn*.5+.5;MSK[ys,xs]=True
def finish_low(P,F,name,n_ao=128):
    P2,F2,UV,vm=uv_unwrap(P,F,CELL[name]); N=vnormals(P,F)[vm]; return P2,N,UV,F2
SRC=dict(boulder_a=('rock_moss_set_02','rock13',1.35,1300,(0,0)),boulder_b=('rock_moss_set_02','rock08',2.1,1100,(0,.4)),boulder_c=('rock_moss_set_02','rock12',1.5,1500,(0,0)),boulder_d=('rock_moss_set_02','rock11',1.2,1000,(0,0)),boulder_e=('namaqualand_boulder_03','boulder_03',1.1,1200,(.0,0)),slab_a=('rock_moss_set_02','rock07',1.15,900,(0,0)))
GP=dict(boulder_e=(.105,.22),boulder_d=(.115,.42)); GC=dict(boulder_e=.75,boulder_d=.62)
def load_hi(a,nn):
    g=Gltf(f'{DLM}/{a}/{a}.gltf'); i=[k for k,n in enumerate(g.j['nodes']) if nn in n['name']][0]; p=list(g.prims(i))[0]; T,NT=load_tex(g.image(p['m']['pbrMetallicRoughness']['baseColorTexture']),g.image(p['m']['normalTexture'])); return p,T,NT
def main():
    out=[]
    HI={}
    for name,(a,nn,s,cnt,_) in SRC.items():
        p,T,NT=load_hi(a,nn); P=p['P'].astype(np.float64)*s; P-=[P[:,0].mean(),np.percentile(P[:,1],.5),P[:,2].mean()]; hi=trimesh.Trimesh(P,p['F'],process=False); HN=p['N'].astype(np.float64); HT,HB=tangents(P,p['UV'].astype(np.float64),p['F']); HI[name]=(P,p['F'])
        def shade(tri,b,pos,gn):
            f=p['F'][tri]; uv=(p['UV'][f]*b[...,None]).sum(1); c=lin(smp(T[...,:3],uv)/255.); nt=smp(NT,uv)/127.5-1; n=nz((HN[f]*b[...,None]).sum(1)); t=nz(HT[tri]-n*(HT[tri]*n).sum(1,keepdims=True)); bb=nz(HB[tri]-n*(HB[tri]*n).sum(1,keepdims=True)); return grade(c,*GP.get(name,(.13,.42)),con=GC.get(name,.85)),nz(t*nt[:,:1]+bb*nt[:,1:2]+n*np.maximum(nt[:,2:],.1))
        LP,LF=decim(P,p['F'],cnt); low=trimesh.Trimesh(LP,LF,process=False); P2,N2,UV,F2=finish_low(LP,LF,name)
        bake(P2,N2,UV,F2,hi,shade,name,moss=.6); ao=ao_v(P2,N2,low); C=np.stack([.25+.75*ao,np.zeros(len(P2)),np.zeros(len(P2)),np.ones(len(P2))],1)
        out.append((name,dict(P=P2,N=N2,UV=UV,C=C,F=F2))); print(name,len(F2),np.round(np.ptp(P2,axis=0),2))
    # ---- crag: scans stacked, voxel-fused, stratified
    import bpy
    def R(yaw,sc,t,tilt=0): c,s=np.cos(yaw),np.sin(yaw); M=np.array([[c,0,-s],[0,1,0],[s,0,c]])@np.array([[1,0,0],[0,np.cos(tilt),-np.sin(tilt)],[0,np.sin(tilt),np.cos(tilt)]]); return M*np.array(sc)[None,:],np.array(t)
    parts=[('boulder_a',R(.4,(3.4,5.4,3.6),(0,-1.5,0))),('boulder_e',R(1.2,(2.6,5.5,2.3),(1.4,-1.5,-1.2))),('boulder_a',R(2.6,(2.5,4.6,2.6),(-.8,5.2,.2))),('boulder_b',R(.9,(2.3,4.4,2.4),(.3,8.8,-.2))),('boulder_c',R(2.0,(2.6,3.2,2.6),(-1.6,-1.0,1.4))),('boulder_e',R(.3,(1.5,4.4,1.6),(-2.2,-1.0,-.8))),('boulder_d',R(1.0,(1.6,2.6,1.7),(1.2,8.2,.8)))]
    bpy.ops.wm.read_factory_settings(use_empty=True); V=[];Fs=[];o=0
    for n,(M,t) in parts: P,F=HI[n]; Q=P@M.T+t; V.append(Q);Fs.append(F+o);o+=len(Q)
    me=bpy.data.meshes.new('c'); me.from_pydata(np.concatenate(V).tolist(),[],np.concatenate(Fs).tolist()); ob=bpy.data.objects.new('c',me); bpy.context.collection.objects.link(ob); bpy.context.view_layer.objects.active=ob
    md=ob.modifiers.new('r','REMESH'); md.mode='VOXEL'; md.voxel_size=.085; d=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); P=np.empty(len(d.vertices)*3);d.vertices.foreach_get('co',P);P=P.reshape(-1,3);d.calc_loop_triangles();F=np.empty(len(d.loop_triangles)*3,np.int32);d.loop_triangles.foreach_get('vertices',F);F=F.reshape(-1,3).astype(np.int64)
    m=trimesh.Trimesh(P,F,process=False); cc=trimesh.graph.connected_components(m.face_adjacency,nodes=np.arange(len(F))); F=F[max(cc,key=len)]; u,i=np.unique(F,return_inverse=True); P=P[u];F=i.reshape(-1,3); 
    # strata: horizontal beds of varying hardness step in and out, tilted a little
    N=vnormals(P,F); rng=np.random.default_rng(6); yb=np.cumsum(rng.uniform(.22,1.15,40))-2; off=rng.uniform(-.17,.17,41); yy=P[:,1]+.10*P[:,0]-.06*P[:,2]+.12*np.sin(P[:,0]*.9)+.1*np.sin(P[:,2]*1.3); k=np.searchsorted(yb,yy); lo=np.concatenate([[-9],yb])[k];hi_=np.concatenate([yb,[99]])[k]; e=np.minimum(yy-lo,hi_-yy); groove=np.exp(-(e/.045)**2)*.10
    P=P+N*np.array([1,.2,1])*(off[k]-groove)[:,None]; hi=trimesh.Trimesh(P,F,process=False); HN=vnormals(P,F); print('crag hi',len(F),np.round(np.ptp(P,axis=0),1))
    z=np.load(f'{TMP}/terr_4.npz'); TC,TN=lin(z['rgb']),z['n']
    def shade(tri,b,pos,gn):
        n=nz((HN[F[tri]]*b[...,None]).sum(1)); w=np.abs(n)**4; w/=w.sum(1,keepdims=True); s=1/6.5; yy=pos[:,1]+.10*pos[:,0]-.06*pos[:,2]; ux=np.stack([pos[:,2]*s,-yy*s],1);uz=np.stack([pos[:,0]*s,-yy*s],1);uy=np.stack([pos[:,0]*s,pos[:,2]*s],1)
        c=smp(TC,ux)*w[:,:1]+smp(TC,uz)*w[:,2:3]+smp(TC,uy)*w[:,1:2]; k=np.searchsorted(yb,yy+.12*np.sin(pos[:,0]*.9)+.1*np.sin(pos[:,2]*1.3)); c=c*(1+.9*off[k])[:,None]
        a=smp(TN,ux);d_=smp(TN,uz); q=n.copy(); q[:,2]+=(a[:,0]*w[:,0]); q[:,1]+=(a[:,1]*w[:,0]+d_[:,1]*w[:,2]); q[:,0]+=d_[:,0]*w[:,2]; return c,nz(q)
    LP,LF=decim(P,F,2500); keep=LP[LF][:,:,1].max(1)>-1.4; LF=LF[keep]; u,i=np.unique(LF,return_inverse=True); LP=LP[u];LF=i.reshape(-1,3); low=trimesh.Trimesh(LP,LF,process=False); P2,N2,UV,F2=finish_low(LP,LF,'crag_a'); bake(P2,N2,UV,F2,hi,shade,'crag_a',moss=.7)
    ao=ao_v(P2,N2,low); C=np.stack([.25+.75*ao,np.zeros(len(P2)),np.zeros(len(P2)),np.ones(len(P2))],1); out.append(('crag_a',dict(P=P2,N=N2,UV=UV,C=C,F=F2))); print('crag_a',len(F2),np.round(np.ptp(P2,axis=0),2))
    # fill gutters
    i=ndi.distance_transform_edt(~MSK,return_distances=False,return_indices=True); A=ALB[tuple(i)];Nn=NOR[tuple(i)]
    Image.fromarray((np.clip(A,0,1)*255+.5).astype(np.uint8)).save(f'{TMP}/rocks_a.png');Image.fromarray((np.clip(Nn,0,1)*255+.5).astype(np.uint8)).save(f'{TMP}/rocks_n.png')
    Image.open(f'{TMP}/rocks_a.png').save(f'{TMP}/rocks_a.webp',quality=74,method=6);Image.open(f'{TMP}/rocks_n.png').save(f'{TMP}/rocks_n.webp',quality=64,method=6); print([os.path.getsize(f'{TMP}/rocks_{q}.webp')//1024 for q in 'an'],'KB')
    np.save(f'{TMP}/rocks.npy',np.array(out,dtype=object),allow_pickle=True)
if __name__=='__main__': main()
