"""Rocks GLB (with LOD1 + scree cluster), dead wood scans, and all ground-cover meshes. Writes raw GLBs into TMP; pack.mjs compresses them."""
import rocks as RK
from rocks import *
from gltfio import write_glb
from lod import simplify,merge,place
GR=json.load(open(f'{TMP}/foliage_broad.json'))
def deadwood():
    RK.AT=1024; RK.ALB=np.zeros((1024,1024,3),np.float32);RK.NOR=np.full((1024,1024,3),.5,np.float32);RK.NOR[...,2]=1;RK.MSK=np.zeros((1024,1024),bool); RK.CELL=dict(log_a=(0,0,1024,512),stump_a=(0,516,508,508),stump_b=(512,516,508,508)); out=[]
    for name,a,cnt,s in (('log_a','dead_tree_trunk',1100,1.0),('stump_a','tree_stump_01',800,1.0),('stump_b','tree_stump_02',800,1.0)):
        p,T,NT=load_hi(a,a); P=p['P'].astype(np.float64)*s; print(name,np.round(np.ptp(P,axis=0),2),np.round(P.min(0),2)); P-=[P[:,0].mean(),0,P[:,2].mean()]; hi=trimesh.Trimesh(P,p['F'],process=False); HN=p['N'].astype(np.float64); HT,HB=tangents(P,p['UV'].astype(np.float64),p['F'])
        def shade(tri,b,pos,gn):
            f=p['F'][tri]; uv=(p['UV'][f]*b[...,None]).sum(1); c=lin(smp(T[...,:3],uv)/255.); nt=smp(NT,uv)/127.5-1; n=nz((HN[f]*b[...,None]).sum(1)); t=nz(HT[tri]-n*(HT[tri]*n).sum(1,keepdims=True)); bb=nz(HB[tri]-n*(HB[tri]*n).sum(1,keepdims=True)); L=(c*[.2126,.7152,.0722]).sum(-1,keepdims=True); c=(L+(c-L)*.75)*(.085/L.mean()); return c,nz(t*nt[:,:1]+bb*nt[:,1:2]+n*np.maximum(nt[:,2:],.1))
        LP,LF=decim(P,p['F'],cnt); low=trimesh.Trimesh(LP,LF,process=False); P2,N2,UV,F2=finish_low(LP,LF,name); bake(P2,N2,UV,F2,hi,shade,name,moss=.8); ao=ao_v(P2,N2,low); C=np.stack([.25+.75*ao,0*ao,0*ao,0*ao+1],1); out.append((name,dict(P=P2,N=N2,UV=UV,C=C,F=F2)))
    i=ndi.distance_transform_edt(~RK.MSK,return_distances=False,return_indices=True); A=RK.ALB[tuple(i)];Nn=RK.NOR[tuple(i)]
    for q,X,ql in (('a',A,72),('n',Nn,62)): im=Image.fromarray((np.clip(X,0,1)*255+.5).astype(np.uint8)); im.save(f'{TMP}/deadwood_{q}.png'); im.save(f'{TMP}/deadwood_{q}.webp',quality=ql,method=6)
    return out
def card(cell,W,H,yaw=0,off=(0,0),lean=0.,bend=0.,nl=2,nu=1,upn=.8,y0=-.05,ao0=.62,flut=1.,fan=1.0,grid=False):
    x,y,w,h=GR[cell]; d=np.array([np.cos(yaw),0,np.sin(yaw)]); n=np.array([-np.sin(yaw),0,np.cos(yaw)]); P=[];N=[];U=[];C=[]
    for i in range(nl+1):
        f=i/nl
        for j in range(nu+1):
            g=j/nu-.5; p=d*g*W*(1+(fan-1)*f)+np.array([off[0],y0+f*H*np.cos(lean*f),off[1]])+n*(lean*f+bend*f*f)*H; P.append(p); N.append(nz(np.array([0,upn,0])+d*g*.9+n*.12+np.array([p[0],0,p[2]])*.5)); U.append([x+w*(.006+.988*(g+.5)),y+h*(.994-.988*f)]); C.append([ao0+(1-ao0)*min(1,f*1.3),flut*f**1.4,f,1])
    F=[]
    for i in range(nl):
        for j in range(nu): a=i*(nu+1)+j; F+=[[a,a+1,a+nu+1],[a+1,a+nu+2,a+nu+1]]
    return dict(P=np.array(P),N=np.array(N),UV=np.array(U),C=np.array(C),F=np.array(F))
def cover():
    r=np.random.default_rng(3); o={}
    def X(cell,W,H,n,spread=0.,**k): return merge([card(cell,W*r.uniform(.9,1.1),H*r.uniform(.85,1.12),yaw=i*np.pi/n+r.uniform(-.2,.2),off=r.normal(size=2)*spread,bend=r.uniform(-.12,.12),**k) for i in range(n)])
    o['grass_clump']=X('grass_a',.62,.50,3,.03); o['grass_clump_dry']=X('grass_b',.62,.50,3,.03); o['grass_short']=X('grass_c',.52,.27,3,.03); o['grass_tall']=X('tall',.80,1.0,3,.03)
    def blades(cell,n,H,R):
        ms=[]; x,y,w,h=GR[cell]
        for i in range(n):
            a=r.uniform(0,6.28); rr=R*r.random()**.6; b=np.array([rr*np.cos(a),-.02,rr*np.sin(a)]); la=a+r.normal()*.7; ln=r.uniform(.15,.75)*(.4+rr/R); L=H*r.uniform(.55,1.1); wd=r.uniform(.009,.015)*(H/.4)**.5; d=np.array([np.cos(la),0,np.sin(la)]); s_=np.array([-d[2],0,d[0]]); s_=nz(s_*np.cos(.5)+d*np.sin(.5)*r.choice([-1,1])); P=[];N=[];U=[];C=[]
            for k,f in enumerate((0,.38,.72,1)):
                c=b+np.array([0,L*(f-.28*ln*f*f),0])+d*L*ln*f*f*.8; q=[1,.95,.7,0][k]
                for sg in ((-1,1) if q else (0,)): P.append(c+s_*sg*wd*q); N.append(nz(np.array([0,1,0])*.8+d*.35+s_*sg*.35)); U.append([x+w*(.5+.42*sg*[.75,1,.8,0][k]),y+h*(.99-.98*f)]); C.append([.6+.4*min(1,f*1.4),f**1.5,f,1])
            ms.append(dict(P=np.array(P),N=np.array(N),UV=np.array(U),C=np.array(C),F=np.array([[0,1,2],[1,3,2],[2,3,4],[3,5,4],[4,5,6]])))
        return merge(ms)
    o['grass_blades']=blades('blade',26,.42,.17); o['grass_blades_dry']=blades('bladedry',26,.46,.17)
    o['heather']=merge([card(['heather','heather','heather_b'][i%3],.62*r.uniform(.9,1.1),.46*r.uniform(.85,1.1),yaw=i*np.pi/4+r.uniform(-.2,.2),off=r.normal(size=2)*.09,lean=r.uniform(-.25,.25),flut=.4,fan=1.1) for i in range(5)])
    o['heather_brown']=merge([card('heather_b',.66*r.uniform(.9,1.1),.44*r.uniform(.85,1.1),yaw=i*np.pi/4+r.uniform(-.2,.2),off=r.normal(size=2)*.08,lean=r.uniform(-.25,.25),flut=.4) for i in range(4)])
    def fern(cells,n,L,seed,flat=0.):
        r=np.random.default_rng(seed); ms=[]
        for i in range(n):
            a=i*2.399+r.uniform(-.25,.25); c=cells[i%len(cells)]; x,y,w,h=GR[c]; l=L*r.uniform(.75,1.12); W=l*w/h*1.25; d=np.array([np.cos(a),0,np.sin(a)]); s_=np.array([-d[2],0,d[0]]); e=r.uniform(.85,1.15)*(1-flat); p=np.array([0,.0,0])+d*.03; P=[];N=[];U=[];C=[]; nl=4
            for k in range(nl+1):
                f=k/nl; up=nz(np.array([-d[0]*np.sin(e),np.cos(e),-d[2]*np.sin(e)]))
                for g in (-.5,0,.5): P.append(p+s_*g*W-up*abs(g)*W*.30); N.append(nz(up+np.array([0,.6,0])+s_*g*.6)); U.append([x+w*(.01+.98*(g+.5)),y+h*(.995-.99*f)]); C.append([.35+.6*f**.6,f*.8+abs(g)*.3,f*.5,1])
                p=p+(d*np.cos(e)+np.array([0,np.sin(e),0]))*l/nl; e-=r.uniform(.36,.5)
            F=[]
            for k in range(nl):
                for j in range(2): q=k*3+j; F+=[[q,q+1,q+3],[q+1,q+4,q+3]]
            ms.append(dict(P=np.array(P),N=np.array(N),UV=np.array(U),C=np.array(C),F=np.array(F)))
        return merge(ms)
    o['fern']=fern(['fern_a','fern_b'],9,.78,4); o['fern_dead']=fern(['dead_fern'],7,.55,6,flat=.45)
    o['cottongrass']=merge([X('cotton',.26,.50,2),place(X('cotton',.22,.42,2),t=(.14,0,.08)),place(X('cotton',.2,.38,2),t=(-.09,0,.13))])
    o['harebell']=merge([X('harebell',.21,.40,2),place(X('harebell',.18,.33,2),t=(.10,0,-.07))]); o['celandine']=X('celandine',.40,.28,3,.03,upn=1.)
    o['nettles']=X('bramble',.62,.55,3,.06); o['reeds']=merge([X('reed',1.15,2.05,3,.1,nl=3),place(X('reed',.85,1.6,2,nl=3),t=(.45,0,.2))])
    x,y,w,h=GR['seed']; o['leaf_litter']=dict(P=np.array([[-.9,.015,-.9],[.9,.015,-.9],[.9,.015,.9],[-.9,.015,.9]]),N=np.tile([0,1.,0],(4,1)),UV=np.array([[x,y],[x+w,y],[x+w,y+h],[x,y+h]]),C=np.tile([1.,0,0,1],(4,1)),F=np.array([[0,2,1],[0,3,2]]))
    # mushrooms: lathed caps and stems
    ms=[]; x,y,w,h=GR['shroom']
    for i in range(5):
        a=i*2.4; rr=.03+.026*i; s=r.uniform(.55,1.15)*(1-.05*i); H=.095*s; R=.052*s; b=np.array([rr*np.cos(a),-.01,rr*np.sin(a)]); tl=np.array([np.cos(a)*.25,1,np.sin(a)*.25]); prof=[(.24,0,0,0),(.14,.80,0,1),(.55,.74,1,.95),(1.0,.70,1,1.),(.93,.86,1,.62),(.60,1.06,1,.3),(0,1.16,1,0)]; m=7; P=[];N=[];U=[];C=[]
        for k,(q,yy,isc,v) in enumerate(prof):
            for j in range(m+1): t=j*2*np.pi/m; P.append(b+tl*yy*H+np.array([q*R*np.cos(t),0,q*R*np.sin(t)])); ny=[.1,-.3,-1,-.4,.6,.9,1][k]; N.append(nz(np.array([np.cos(t)*(1-abs(ny)*.8),ny,np.sin(t)*(1-abs(ny)*.8)]))); U.append([x+w*(.02+.96*j/m),y+h*((.02+.46*v) if isc else (.52+.46*v))]); C.append([[.35,.3,.3,.7,1,1,1][k],0,0,1])
        F=[]
        for k in range(len(prof)-1):
            for j in range(m): q=k*(m+1)+j; F+=[[q,q+m+1,q+1],[q+1,q+m+1,q+m+2]]
        ms.append(dict(P=np.array(P),N=np.array(N),UV=np.array(U),C=np.array(C),F=np.array(F)))
    o['mushrooms']=merge(ms); return o
def mat(n,a,b,cut=None,r=.9): 
    d=dict(name=n,pbrMetallicRoughness=dict(baseColorTexture=dict(index=a),metallicFactor=0,roughnessFactor=r),normalTexture=dict(index=b)); 
    if cut: d.update(alphaMode='MASK',alphaCutoff=cut,doubleSided=True)
    return d
def glb(path,items,mats,tex): write_glb(path,[dict(name=n,prims=[dict(P=p['P'],N=p['N'],UV=p['UV'],C=p['C'],F=p['F'],mat=p.get('mat',0)) for p in (m if isinstance(m,list) else [m])]) for n,m in items],mats,[(t,open(f'{TMP}/{t}.webp','rb').read(),'image/webp') for t in tex])
if __name__=='__main__':
    rk=[(n,m) for n,m in np.load(f'{TMP}/rocks.npy',allow_pickle=True)]; items=[]; L1={}
    for n,m in rk:
        l=simplify(m,150 if n!='crag_a' else 380); L1[n]=l; items+=[(n+'_lod0',m),(n+'_lod1',l)]; print(n,len(m['F']),len(l['F']))
    r=np.random.default_rng(9); ks=[k for k in L1 if k!='crag_a']; sc=[];sc1=[]
    for i in range(24):
        k=ks[r.integers(len(ks))]; d=r.random()**.7*2.6; a=r.uniform(0,6.28); s=r.uniform(.09,.36)*(1.25-d/3.4); m=simplify(rkd[k],90) if (rkd:=dict(rk)) else None; q=place(m,r.uniform(0,6.28),s*np.array([1,r.uniform(.7,1.1),1]),(d*np.cos(a),-.12*s*2,d*np.sin(a)*.8),r.uniform(-.5,.5),r.uniform(-.5,.5)); sc.append(q)
        if i%2==0: sc1.append(place(simplify(L1[k],26),r.uniform(0,6.28),s*1.25,(d*np.cos(a),-.2*s,d*np.sin(a)*.8)))
    items+=[('scree_a_lod0',merge(sc)),('scree_a_lod1',merge(sc1))]; print('scree',len(items[-2][1]['F']),len(items[-1][1]['F']))
    glb(f'{TMP}/rocks_raw.glb',items,[mat('mat_rocks',0,1)],['rocks_a','rocks_n'])
    dw=deadwood(); it=[]
    for n,m in dw: it+=[(n+'_lod0',m),(n+'_lod1',simplify(m,180))]; print(n,len(m['F']),len(it[-1][1]['F']))
    glb(f'{TMP}/deadwood_raw.glb',it,[mat('mat_deadwood',0,1)],['deadwood_a','deadwood_n'])
    cv=cover(); print({k:len(v['F']) for k,v in cv.items()}); glb(f'{TMP}/cover_raw.glb',list(cv.items()),[mat('mat_foliage_ground',0,1,.4,.85)],['foliage_ground_a','foliage_ground_n'])
