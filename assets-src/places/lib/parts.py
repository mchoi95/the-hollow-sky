"""Bigger assemblies shared by the settlements: framed walls, jetties, roofs, chimneys, burnt remains."""
from kit import *
def face(k,c,yaw): return k.push(c,yaw)          # inside: local +z = outward, local x runs left->right seen from outside
TB=lambda k:'burnt' if getattr(k,'burnt',False) else 'timber'
def stud(k,a,b,w=.2,h=.2,mat=None,bow=0,ends=False,z=0,skip='b',**q):
    """timber lying in a wall plane; only what can be seen"""
    mat=mat or TB(k); a=(a[0],a[1],z);b=(b[0],b[1],z)
    if getattr(k,'burnt',False): skip=''   # burnt shells are seen from inside too
    if k.lod: q.pop('jit',0); k.beam(a,b,w,h,mat,up=(0,0,1),skip='blr' if skip else 'lr',ends=False,minlod=.12) if w>=.12 else None
    else: k.beam(a,b,w,h,mat,up=(0,0,1),skip=skip,ends=ends,bow=0,**q)
def framed(k,w,h,holes=(),gap=1.15,braces='ends',rail=True,depth=.06,infill='plaster',missing=0.,plates=True,tw=.19,herring=False,seed=0,corner=True):
    """timber-framed storey in the local face plane (z=0 is the timber centre line). holes: (x0,y0,x1,y1), x from the middle."""
    r=k.r; hs=[(a+w/2,b,c+w/2,d) for a,b,c,d in holes]; burnt=getattr(k,'burnt',False)
    # infill
    if missing<=0: k.wall((-w/2,-depth),(w/2,-depth),0,h,infill,th=.12,holes=hs,cell=1.1,bump=.018)
    # vertical positions
    xs=[-w/2+w*i/round(w/gap) for i in range(1,int(round(w/gap)))] ; xs=[x+r.uniform(-.05,.05)*(not k.lod) for x in xs if not any(a-.28<x<c+.28 for a,b,c,d in holes)]
    for a,b,c,d in holes: xs+=[a-tw*.5,c+tw*.5]
    xs=sorted(xs); keep=[]
    for x in xs:
        if keep and x-keep[-1]<tw*1.1: continue
        keep.append(x)
    xs=[x for x in keep if -w/2+tw*.9<x<w/2-tw*.9]
    lo,hi=tw*.9,h-tw*.9
    if plates:
        x=-w/2
        for q in sorted(hs_ for hs_ in holes if hs_[1]<.05): stud(k,(x,tw/2),(q[0],tw/2),tw*1.1,tw*1.15); x=q[2]
        stud(k,(x,tw/2),(w/2,tw/2),tw*1.1,tw*1.15); stud(k,(-w/2,h-tw/2),(w/2,h-tw/2),tw*1.1,tw*1.15)
    for x in xs:
        if burnt and r.uniform()<.18: stud(k,(x,lo),(x+r.uniform(-.1,.1),lo+(hi-lo)*r.uniform(.3,.8)),tw*.8,tw*.8,ends=True); continue
        stud(k,(x,lo),(x+(r.uniform(-.03,.03) if not k.lod else 0),hi),tw*r.uniform(.88,1.08),tw)
    ed=[-w/2+tw*.6]+xs+[w/2-tw*.6]; ry=h*.47
    for i,(a,b) in enumerate(zip(ed[:-1],ed[1:])):
        m=(a+b)/2; hh=[q for q in holes if q[0]-.01<=m<=q[2]+.01]
        if missing>0 and not (hh) and r.uniform()>missing:   # surviving ragged infill panels
            y0,y1=(lo,ry-tw/2) if r.uniform()<.6 else (lo,hi); k.wall((a,-depth),(b,-depth),y0,y1,infill,th=.1,cell=.5,bump=.02,toprag=.35,back=True,top=True)
        if hh:
            for q in hh:
                for yy,d in ((q[1]-tw*.3,q[1]-lo),(q[3]+tw*.3,hi-q[3])):
                    if d>.12: stud(k,(a,yy),(b,yy),tw*.8,tw*.95)
                if q[1]-lo>.65 and b-a>.5 : stud(k,((a+b)/2,lo),((a+b)/2,q[1]-tw*.5),tw*.7,tw*.85)
            continue
        end=(i==0 or i==len(ed)-2); sg=1 if i<len(ed)/2 else -1
        if end and braces in('ends','both') and b-a>.4:
            p,q=((a,lo+.02),(b,hi-.05)) if sg<0 else ((b,lo+.02),(a,hi-.05)); stud(k,p,q,tw*.92,tw*.86,z=-.008)
        elif rail:
            stud(k,(a,ry+r.uniform(-.03,.03)*(not k.lod)),(b,ry),tw*.8,tw*.86)
            if braces=='both' and not k.lod: 
                p,q=((a,ry),(b,lo)) if (i%2) else ((a,lo),(b,ry)); stud(k,p,q,tw*.7,tw*.75,z=-.012)
    return xs
def corner_posts(k,W,D,y0,y1,z0=0,w=.24,mat=None):
    for sx in (-1,1):
        for sz in (-1,1): k.beam((sx*W/2,y0,z0+sz*D/2),(sx*W/2,y1,z0+sz*D/2),w,w,mat or TB(k),up=(0,0,1),ends=False,minlod=.05)
def gable_frame(k,w,h,win=None,tw=.18,depth=.06,infill='plaster',missing=0.,n=None):
    """triangular gable in the local face plane; base y=0, apex y=h"""
    f=lambda u:max(.02,h*(1-abs(u-w/2)/(w/2))); r=k.r; hs=()
    if win: hs=[(win[0]-win[2]/2+w/2,win[1]-win[3]/2,win[0]+win[2]/2+w/2,win[1]+win[3]/2)]
    if missing<=0:
        # triangle mesh with a hole is awkward in a grid: strips instead
        o=k.r.uniform(0,1,2); T=TILE[infill]; m=4 if not k.lod else 2; ys=sorted(set(np.linspace(0,h,m+1).tolist()+([hs[0][1],hs[0][3]] if hs else [])))
        for a,b in zip(ys[:-1],ys[1:]):
            wa,wb=w/2*(1-a/h),w/2*(1-b/h); sp=[(-1,1)]
            def q(x0,x1,x2,x3): 
                p=np.array([[x0,a,-depth],[x1,a,-depth],[x2,b,-depth],[x3,b,-depth]]); k.quad(infill,p,uv=p[:,:2]*[1,-1]/T+o,n=(0,0,1),aoff=.26) if abs(x2-x3)>.01 and k.lod else (lambda n_:[k.quad(infill,q_,uv=q_[:,:2]*[1,-1]/T+o,n=(0,0,1),aoff=.26) for i_ in range(n_) for q_ in [np.array([p[0]+(p[1]-p[0])*i_/n_,p[0]+(p[1]-p[0])*(i_+1)/n_,p[3]+(p[2]-p[3])*(i_+1)/n_,p[3]+(p[2]-p[3])*i_/n_])]])(max(1,int(np.ceil((x1-x0)/1.3)))) if abs(x2-x3)>.01 else k.add(infill,p[:3],np.tile([0,0,1.],(3,1)),p[:3,:2]*[1,-1]/T+o,[[0,1,2]],aoff=.26)
            if hs and a>=hs[0][1]-1e-6 and b<=hs[0][3]+1e-6: x0,x1=win[0]-win[2]/2,win[0]+win[2]/2; q(-wa,x0,x0,-wb); q(x1,wa,wb,x1)
            else: q(-wa,wa,wb,-wb)
    stud(k,(-w/2+.05,tw/2),(w/2-.05,tw/2),tw*1.1,tw*1.1)
    cy=h*.50; cw=w*(1-cy/h)
    if win: cy=max(cy,win[1]+win[3]/2+tw*.6); cw=w*(1-cy/h)
    stud(k,(-cw/2,cy),(cw/2,cy),tw,tw)
    n=n or max(3,int(w/1.15)); xs=[-w/2+w*i/n for i in range(1,n)]
    if win: xs=[x for x in xs if abs(x-win[0])>win[2]/2+.2]+[win[0]-win[2]/2-tw/2,win[0]+win[2]/2+tw/2]
    for x in xs:
        top=h*(1-abs(x)/(w/2))-.12; top=min(top,cy) if not (win is None and abs(x)<.1) else top; stud(k,(x,tw),(x,top),tw*.86,tw*.94)
    stud(k,(0,cy),(0,h-.1),tw*.9,tw*.95)
    if not k.lod: 
        for sg in (-1,1): stud(k,(sg*.05,cy+(h-cy)*.45),(sg*cw*.32,cy+.05),tw*.7,tw*.8)
    if win: stud(k,(win[0]-win[2]/2,win[1]-win[3]/2-tw*.3),(win[0]+win[2]/2,win[1]-win[3]/2-tw*.3),tw*.8,tw*.95)
def jetty(k,w,out,y,n=None,corb=True,th=.2):
    """underside of an overhanging storey in face frame: joist ends, bressummer, curved brackets. z=0 lower wall face, storey face at z=out"""
    m=TB(k); n=n or max(3,int(w/.62)); 
    for i in range(n+1):
        x=-w/2+.14+(w-.28)*i/n
        if k.lod and i%2: continue
        k.beam((x,y-.13,-.05),(x,y-.13,out+.07),.15,.19,m,skip='ts',minlod=.1,ch=.02)
    if not k.lod or True: k.quad('planks',[(-w/2,y-.035,out),(-w/2,y-.035,-.1),(w/2,y-.035,-.1),(w/2,y-.035,out)],n=(0,-1,0),rotuv=True)
    if corb:
        for sg in (-1,1):
            if k.lod: continue
            x=sg*(w/2-.13); q=[]; 
            for a in np.linspace(0,np.pi/2,4): q.append((x,y-.95+.72*np.sin(a)*1.0,.03+(out-.02)*(1-np.cos(a))))
            for a,b in zip(q[:-1],q[1:]): k.beam(a,b,.15,.15,m,up=(0,0,1),ch=.02)
def roof(k,L,S,y,pitch,oe=.5,og=.38,sag=.10,mat='slate',ends=(1,1),exp=.42,barge=True,tails=True,purl=True,holes=None,ridge='stone',finial=True,cell=1.05,g=.12,slope=(1,1),tailgap=.72,roofup=.09):
    """gabled roof, ridge along local x at height y+S/2*tan(pitch). ends: which gables get barge boards."""
    t=np.tan(pitch); yr=y+S/2*t; x0,x1=-L/2-og*bool(ends[0]),L/2+og*bool(ends[1]); ye=y-oe*t; m=TB(k); out={}
    for sg,on in zip((1,-1),slope):
        if not on: continue
        e0,e1=V(x0,ye,sg*(S/2+oe)),V(x1,ye,sg*(S/2+oe)); r0,r1=V(x0,yr,0),V(x1,yr,0); up=V(0,.10+roofup,0)
        if mat=='slate': pt,n=k.slates(e0+up,e1+up,r0+up,r1+up,exp=exp,sag=sag,cell=cell,g=g,holes=(lambda u,v,s=sg:holes(u,v,s)) if holes else None); out[sg]=(pt,n)
        else: n=k.thatch(e0+up,e1+up,r0+up,r1+up,mat=mat,sag=sag,cell=cell); out[sg]=(None,n)
        if tails and not k.lod:
            q=max(2,int((L)/tailgap))
            for i in range(q+1):
                x=-L/2+.12+(L-.24)*i/q; dz=sg*(oe+.02); k.beam((x,ye+.0-.02,sg*(S/2+oe-.05)),(x,ye+(oe+.15)*t-.02,sg*(S/2-.20)),.11,.13,m,skip='te',ch=.012)
        for e,xx,ds in ((ends[0],x0+.04,-1),(ends[1],x1-.04,1)):
            if not e or not barge: continue
            ex=.30 if finial else 0; d=nz(V(0,yr-ye,-sg*(S/2+oe))); a=V(xx,ye-.05,sg*(S/2+oe+.02)); b=V(xx,yr-.05,0)+d*ex; k.beam(a,b,.06,.26 if not k.lod else .3,'planks' if m=='timber' else m,up=(0,1,0),taper=.8,ch=.012,minlod=.2,skip='' if not k.lod else 'se')
    if ridge: k.ridge((x0+.02,yr+.17,0),(x1-.02,yr+.17,0),sag=sag,mat=ridge) if ridge!='none' else None
    if purl and not k.lod:
        for e,xx,ds in ((ends[0],-L/2,-1),(ends[1],L/2,1)):
            if not e: continue
            for f in (-.62,-.0,.62):
                yy=y+(S/2-abs(f)*S/2)*t-.10; k.beam((xx-ds*.1,yy,f*S/2),(xx+ds*(og-.06),yy,f*S/2),.17,.19,m,skip='s',ch=.02)
    return yr,out
def chimney(k,c,w,d,y0,y1,mat='stone',smoke=True,pots=1,lean=0.):
    x,z=c; k.beam((x,y0,z),(x+lean,y1,z),d,w,mat,up=(1,0,0),taper=.88,ch=.035,jit=.02,skip='s',minlod=0,g=.12)
    k.block((x+lean,y1+.06,z),(w*1.06,.14,d*1.08),'block',ch=.03,g=.25); k.block((x+lean,y1+.17,z),(w*.86,.12,d*.86),'stone',ch=.03,g=.1,minlod=.5)
    if not k.lod:
        for sg in (-1,1): k.block((x+lean+sg*w*.26,y1+.33,z),(.09,.26,d*.7),'slate',ch=.015)
        k.block((x+lean,y1+.49,z),(w*.92,.07,d*.86),'slate',ch=.015,roll=.05,g=.3)
    if smoke: k.anchor('smoke',(x+lean,y1+.55,z),(0,1,0))
def house_bell(k,c,yaw=0,size=.24,out=.42):
    """the Tolven custom: a small bell on an iron arm beside every door"""
    if k.lod: return
    k.push(c,yaw); k.tube([(0,0,0),(0,.02,out*.6),(0,.0,out),(0,-.05,out+.03)],.014,'iron',5); k.tube([(0,-.26,.0),(0,-.16,out*.35),(0,-.01,out*.72)],.010,'iron',4,cap=False); k.block((0,-.12,.0),(.07,.40,.025),'iron',ch=.006); k.bell((0,-.10-size,out),size,seg=10,crown=True,band=False,clapper=False); k.rope([(0,-.05-size*.9,out),(0,-.32-size,out+.01)],.008,'thatch',4); k.pop()
def quoins(k,x,z,y0,y1,sx,sz,mat='block',w=.52,d=.30,h=.36):
    if k.lod: k.beam((x-sx*.13,y0,z-sz*.13),(x-sx*.13,y1,z-sz*.13),.36,.36,mat,up=(0,0,1),ends=False,minlod=0); return
    y=y0;i=0
    while y<y1-.08:
        hh=min(h*k.r.uniform(.85,1.2),y1-y); a,b=(w,d) if i%2 else (d,w); a*=k.r.uniform(.9,1.1);b*=k.r.uniform(.9,1.1); k.block((x-sx*(a/2-.05),y+hh/2,z-sz*(b/2-.05)),(a,hh-.012,b),mat,ch=.022,jit=.008); y+=hh;i+=1
def debris(k,W,D,n=14,y=0.,mats=('burnt','burnt','stone','plaster','slate'),h=.6):
    for i in range(n if not k.lod else n//4):
        x,z=k.r.normal(0,.26,2)*[W,D]; x=np.clip(x,-W*.45,W*.45);z=np.clip(z,-D*.45,D*.45); m=mats[k.r.integers(len(mats))]; yy=y+h*np.exp(-(x*x/W/W+z*z/D/D)*9)*k.r.uniform(.3,1.)
        if m=='burnt': a=k.r.uniform(0,6.3);l=k.r.uniform(.7,2.2)/2;t=k.r.uniform(-.35,.5); k.beam((x-np.cos(a)*l,max(.05,yy-t*l),z-np.sin(a)*l),(x+np.cos(a)*l,yy+abs(t)*l+.1,z+np.sin(a)*l),.17,.17,'burnt',minlod=.1)
        elif m=='stone': k.rock((x,yy*.5,z),k.r.uniform(.16,.34),'stone')
        else: k.block((x,yy*.6+.05,z),(k.r.uniform(.4,.9),.05,k.r.uniform(.3,.6)),m,yaw=k.r.uniform(0,6),pitch=k.r.uniform(-.5,.5),roll=k.r.uniform(-.5,.5),ch=.01,minlod=.5)
def mound(k,W,D,h,mat='burnt',n=9,y=0.02):
    """low heap of ash and rubble filling a shell"""
    u=np.linspace(-1,1,n if not k.lod else 4); X,Z=np.meshgrid(u,u); P=np.stack([X*W/2,np.zeros_like(X),Z*D/2],-1); e=np.clip(1-np.maximum(abs(X),abs(Z))**3,0,1); P[...,1]=y+h*e*(.45+.55*(noise3(P.reshape(-1,3),.6,2).reshape(X.shape)*.8+.5)); k.grid(mat,P,np.stack([P[...,0],P[...,2]],-1)/TILE[mat],flip=True)
