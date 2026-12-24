"""The shared building material set: 15 layers x (albedo, normal, orm), 1024 WebP each. Order in LAYERS = texture-array index."""
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(__file__),'../lib')); sys.path.insert(0,os.path.join(os.path.dirname(__file__),'../terrain'))
from paths import *; import numpy as np, json
from PIL import Image,ImageDraw
from scipy import ndimage as ndi
from build_terrain import im,lin,srgb,wblur,norm01,LW
OUT=PLA+'/materials'; os.makedirs(OUT,exist_ok=True); SZ=1024
LAYERS=['stone','block','timber','planks','plaster','slate','thatch','turf','cobble','iron','bronze','burnt','ice','carving','cloth']
TILE=dict(stone=2.4,block=2.6,timber=1.3,planks=1.6,plaster=2.6,slate=3.0,thatch=1.1,turf=2.2,cobble=2.2,iron=1.2,bronze=1.6,burnt=1.0,ice=3.0,carving=1.0,cloth=1.0)
def base(a): return dict(c=lin(im(a,'Diffuse')),n=im(a,'nor_gl')*2-1,r=im(a,'Rough',gray=True),ao=im(a,'AO',gray=True),h=norm01(im(a,'Displacement',gray=True)),m=np.zeros((SZ,SZ),np.float32))
Yy=lambda c:(c*LW).sum(-1,keepdims=True)
def tone(L,lum,sat,tint=None,con=1.0,flat=.6,flatr=110,occ=.5,ns=1.0,rough=None):
    c=np.maximum(L['c'],1e-4); b=wblur(c,flatr); c=c*(b.mean((0,1))/np.maximum(b,1e-4))**flat; y=Yy(c); c=np.maximum(y+(c-y)*sat,1e-4)
    if tint is not None: t=np.array(tint,float);t/=(t*LW).sum();m=c.mean((0,1));m/=(m*LW).sum(); c=c*(t/m)
    y=Yy(c); med=np.median(y); c=c/y*med*(y/med)**con; c=c*(1-occ+occ*L['ao'][...,None]); c*=lum/Yy(c).mean(); L['c']=c
    n=L['n'].copy(); n[...,:2]*=ns; L['n']=n/np.linalg.norm(n,axis=-1,keepdims=True)
    if rough: L['r']=np.clip((L['r']-L['r'].mean())*rough[1]+rough[0],.08,1)
    return L
def h2n(h,k): gx=(np.roll(h,-1,1)-np.roll(h,1,1))*k/2; gy=(np.roll(h,-1,0)-np.roll(h,1,0))*k/2; n=np.stack([-gx,gy,np.ones_like(h)],-1); return n/np.linalg.norm(n,axis=-1,keepdims=True)
def addn(a,b): n=np.stack([a[...,0]+b[...,0],a[...,1]+b[...,1],a[...,2]*b[...,2]],-1); return n/np.linalg.norm(n,axis=-1,keepdims=True)
def nz_(sd,s,ax=None): g=np.random.default_rng(sd).normal(size=(SZ,SZ)); g=ndi.gaussian_filter(g,s if ax is None else ax,mode='wrap'); return g/g.std()
def cavity(h,r=6,k=6): return np.clip(1-np.clip(wblur(h,r)-h,0,1)*k,0,1)
# ------------------------------------------------------------------ relief drawing (4x supersampled polylines)
class Relief:
    def __init__(s,w,h,k=4): s.w,s.h,s.k=w,h,k; s.im=Image.new('L',(w*k,h*k),0); s.d=ImageDraw.Draw(s.im); s.H=np.zeros((h,w),np.float32)
    def line(s,pts,wd,v=255):
        pts=np.asarray(pts,float); wd=np.broadcast_to(np.asarray(wd,float),(len(pts),)); k=s.k
        for i in range(len(pts)-1):
            n=max(2,int(np.linalg.norm(pts[i+1]-pts[i])*s.w/.7)); 
            for t in np.linspace(0,1,n): p=(pts[i]*(1-t)+pts[i+1]*t)*np.array([s.w,s.w])*k; r=(wd[i]*(1-t)+wd[i+1]*t)*s.w*k/2; s.d.ellipse([p[0]-r,p[1]-r,p[0]+r,p[1]+r],fill=v)
    def poly(s,pts,v=255): s.d.polygon([tuple(np.array(p)*s.w*s.k) for p in pts],fill=v)
    def disc(s,c,r,v=255): s.d.ellipse([(c[0]-r)*s.w*s.k,(c[1]-r)*s.w*s.k,(c[0]+r)*s.w*s.k,(c[1]+r)*s.w*s.k],fill=v)
    def ring(s,c,r,wd,a0=0,a1=6.2832,v=255): t=np.linspace(a0,a1,max(8,int(90*(a1-a0)/6.28*max(r*3,.4)))); s.line(np.stack([c[0]+r*np.cos(t),c[1]+r*np.sin(t)],1),wd,v)
    def flush(s,height,round_px=3.0):
        a=np.asarray(s.im.resize((s.w,s.h),Image.LANCZOS)).astype(np.float32)/255; d=ndi.distance_transform_edt(a>.5); e=np.clip(d/round_px,0,1); e=np.sqrt(1-(1-e)**2); s.H=np.maximum(s.H,ndi.gaussian_filter(e*a,.7)*height); s.im.paste(0,(0,0,s.w*s.k,s.h*s.k)); return s
def bez(p,n=24): p=np.asarray(p,float); t=np.linspace(0,1,n)[:,None]; return (1-t)**3*p[0]+3*(1-t)**2*t*p[1]+3*(1-t)*t*t*p[2]+t**3*p[3]
def curl(c,r0,r1,a0,turns,n=70): t=np.linspace(0,1,n); a=a0+turns*2*np.pi*t; r=r0+(r1-r0)*t; return np.stack([c[0]+r*np.cos(a),c[1]+r*np.sin(a)],1)
def dragon_curled(R,c,s,w=1.0):
    """asleep: nose to tail, one folded wing"""
    p=curl(c,.98*s,.34*s,2.3,1.22); wd=np.interp(np.linspace(0,1,len(p)),[0,.25,.62,.9,1],[.03,.13,.23,.13,.11])*s*w; R.line(p,wd)
    e=p[-1]; d=p[-1]-p[-4]; d/=np.linalg.norm(d); q=np.array([-d[1],d[0]]); R.poly([e-q*.09*s,e+d*.32*s-q*.02*s,e+d*.33*s+q*.035*s,e+q*.09*s]); R.line([e-q*.07*s,e-d*.20*s-q*.17*s],[.045*s,.01*s])
    for i in range(4): a=1.1+i*.33; R.line([[c[0]+.60*s*np.cos(a),c[1]+.60*s*np.sin(a)],[c[0]+(1.0-.10*i)*s*np.cos(a+.55),c[1]+(1.0-.10*i)*s*np.sin(a+.55)]],[.06*s,.022*s])
def dragon_flying(R,c,s,flip=1):
    x=lambda p:np.asarray(p,float)*np.array([flip,1])*s+np.array(c)
    # wing membranes first, low; scalloped trailing edge
    for sh,el,tp in ((x([.20,.0]),x([.02,-.52]),[x([-.62,-.80]),x([-.60,-.52]),x([-.80,-.42]),x([-.58,-.24]),x([-.68,-.08]),x([-.30,.02])]),(x([.18,.06]),x([.02*.72,.42]),[x([-.35,.86]),x([-.36,.66]),x([-.62,.62]),x([-.46,.44]),x([-.66,.36]),x([-.28,.22])])):
        R.poly([sh,el]+tp)
    R.flush(.42,3)
    b=bez(x([[-.95,.42],[-.45,-.10],[.05,.30],[.62,-.28]]),40); R.line(b,np.interp(np.linspace(0,1,40),[0,.35,.7,1],[.025,.11,.17,.085])*s); R.poly([b[-1]+np.array(q)*s for q in ([-.03*flip,-.05],[.20*flip,-.10],[.21*flip,-.055],[-.0*flip,.045])]); R.line([b[-1],b[-1]+np.array([-.13*flip,-.12])*s],[.035*s,.01*s])
    for sg,k in ((1,1.0),(-1,.72)):
        sh=x([.18,.02]); el=x([.02*k,-.52*k*1.0 if sg>0 else .42]); 
        tips=[x([-.62*k,-.80*k]),x([-.78*k,-.45*k]),x([-.66*k,-.12*k])] if sg>0 else [x([-.35,.86]),x([-.62,.66]),x([-.66,.42])]
        R.line([sh,el],[.085*s,.06*s])
        for t in tips: R.line(bez([el,el*.6+t*.4+np.array([0,-.04*s*sg]),el*.3+t*.7+np.array([0,-.05*s*sg]),t],16),np.linspace(.050,.020,16)*s)
def people(R,y,xs,h):
    for x in xs: R.disc((x,y-h),h*.17); R.poly([(x-h*.16,y),(x+h*.16,y),(x+h*.11,y-h*.80),(x-h*.11,y-h*.80)]); R.line([(x,y-h*.68),(x-h*.30,y-h*1.12)],h*.075); R.line([(x,y-h*.68),(x+h*.30,y-h*1.12)],h*.075)
def panels():
    """four tall story stones, pictures only"""
    P=[]
    def fr(R): R.line([(.07,.06),(.93,.06),(.93,1.94),(.07,1.94),(.07,.06)],.020); R.flush(.5,2)
    # 1: the whole moon, something asleep in it, people looking up
    R=Relief(256,512); fr(R); R.ring((.5,.62),.36,.035); R.flush(.9); dragon_curled(R,(.5,.62),.255); R.flush(1.0,4)
    for i in range(16): a=i*np.pi/8+.2; R.line([(.5+.41*np.cos(a),.62+.41*np.sin(a)),(.5+.455*np.cos(a),.62+.455*np.sin(a))],.016)
    R.flush(.6,2); people(R,1.80,[.22,.38,.62,.78],.24); 
    R.line([(.10,1.81),(.9,1.81)],.02); R.flush(.75,2.5); P.append(R.H)
    # 2: the shell opens; a wing comes out; shards fall
    R=Relief(256,512); fr(R); R.ring((.40,1.02),.30,.055,1.45,4.05); R.ring((.62,1.00),.30,.055,-.95,1.75); R.flush(.9)
    z=[(.36,.80),(.44,.86),(.38,.93),(.45,1.00)]; R.line(np.array(z)+[-.10,-.02],.016);R.line(np.array(z)*[-1,1]+[1.13,-.02],.016); R.flush(.6,2)
    dragon_flying(R,(.52,.50),.42,1); R.flush(1.,3.5)
    r=np.random.default_rng(4)
    for i in range(15): x,y=r.uniform(.15,.85),r.uniform(1.36,1.72); s=r.uniform(.022,.05); a=r.uniform(0,6.3); R.ring((x,y),s,.016,a,a+2.4)
    R.flush(.7,2); people(R,1.86,[.3,.52,.74],.13); R.flush(.7,2); P.append(R.H)
    # 3: the empty ring, a dragon going away, seven bells
    R=Relief(256,512); fr(R); R.ring((.5,.40),.26,.03); R.ring((.5,.40),.21,.012); R.flush(.9); dragon_flying(R,(.52,.96),.36,1); R.flush(1.,3.5)
    for i in range(7):
        x=.17+i*.11; y=1.52+.10*np.sin(i*np.pi/6)*-1; R.poly([(x-.018,y-.05),(x+.018,y-.05),(x+.030,y+.01),(x+.046,y+.055),(x-.046,y+.055),(x-.030,y+.01)]); R.disc((x,y+.065),.012); R.ring((x,y-.062),.014,.010)
    R.flush(.85,2.5)
    for k in range(4): R.ring((.5,1.92),.28+k*.075,.014,np.pi+.45,2*np.pi-.45)
    R.flush(.5,2); P.append(R.H)
    # 4: seven rings rising to the hollow, a small one coming back
    R=Relief(256,512); fr(R); R.ring((.5,.44),.31,.055); R.flush(1.0,4)
    for i in range(7): y=.95+i*.125; R.ring((.5+.16*np.sin(i*.9),y),.052-.002*i,.018)
    R.flush(.85,2.5); R.line(np.stack([.5+.16*np.sin(np.linspace(-.4,6.2,80)*.9),np.linspace(.90,1.76,80)],1),.010); R.flush(.45,2); dragon_curled(R,(.5,.44),.10,.9); R.flush(.8,2); people(R,1.88,[.36,.64],.12); R.flush(.7,2); P.append(R.H)
    return P
def band_shell(w=512,h=128,n=8):
    R=Relief(w,h); y=h/w; R.line([(0,y*.05),(1,y*.05)],.012); R.line([(0,y*.95),(1,y*.95)],.012); R.flush(.6,2)
    for i in range(-1,n+1):
        c=((i+.5)/n,y*.80); r=.9/n*.62
        for k in range(7): a=np.pi+(k+.5)*np.pi/7; R.line([c,(c[0]+r*np.cos(a),c[1]+r*1.35*np.sin(a))],[.004,.0135])
        R.flush(.95,3); R.ring(c,r*1.22,.008,np.pi,2*np.pi); R.flush(.6,2); R.disc((c[0]+.5/n,y*.28),.011); R.flush(.8,3)
    return R.H
def band_wing(w=512,h=128,n=4):
    R=Relief(w,h); y=h/w; R.line([(0,y*.05),(1,y*.05)],.012); R.line([(0,y*.95),(1,y*.95)],.012); R.flush(.6,2)
    for i in range(n):
        for sg in (-1,1):
            c=np.array([(i+.5)/n,y*.68]); el=c+np.array([sg*.035,-y*.40]); R.line([c,el],[.012,.012])
            for k,(dx,dy) in enumerate([(.108,-.34),(.112,-.08),(.095,.12),(.060,.20)]): t=c+np.array([sg*dx,y*dy]); R.line(bez([el,el+np.array([sg*.03,-y*.05]),(el+t)/2+np.array([sg*.012,-y*.06]),t],14),np.linspace(.010,.0045,14))
        R.disc(((i+.5)/n,y*.70),.017); R.flush(.95,3); R.ring(((i)/n,y*.52),.020,.007); R.ring(((i+1)/n,y*.52),.020,.007); R.flush(.7,2)
    return R.H
def band_plait(w=1024,h=128,n=8):
    R=Relief(w,h); y=h/w; t=np.linspace(-.05,1.05,900)
    for k in range(3): R.line(np.stack([t,y*.5+y*.27*np.sin(2*np.pi*(t*n/2*1.0+k/3))],1),.0125,255); 
    R.flush(.8,5)
    for k in range(3):   # over/under: lift alternate crossings
        tt=[(j+.5*k/3)/n for j in range(n+1)]
        for a in tt: u=np.linspace(a-.018,a+.018,12); R.line(np.stack([u,y*.5+y*.27*np.sin(2*np.pi*(u*n/2+k/3))],1),.0125)
    R.flush(1.0,5); R.line([(0,y*.07),(1,y*.07)],.007); R.line([(0,y*.93),(1,y*.93)],.007); R.flush(.6,2); return R.H
def save(nm,L):
    c=np.clip(srgb(np.clip(L['c'],0,1)),0,1); n=L['n']; o=np.stack([np.clip(L['ao'],0,1),np.clip(L['r'],.04,1),np.clip(L['m'],0,1)],-1); q=QUAL.get(nm,(72,66,60)); s=0
    for x,k,ql in ((c,'albedo',q[0]),(n*.5+.5,'normal',q[1]),(o,'orm',q[2])):
        p=f'{OUT}/{nm}_{k}.webp'; Image.fromarray((np.clip(x,0,1)*255+.5).astype(np.uint8)).save(p,quality=ql,method=6); s+=os.path.getsize(p)
    ml=np.clip(L['c'],0,1).mean((0,1)); np.savez(f'{TMP}/mat_{nm}.npz',rgb=c.astype(np.float32),n=n.astype(np.float32),rough=o[...,1].astype(np.float32),ao=o[...,0].astype(np.float32)); return s//1024,[round(float(x),4) for x in ml]
QUAL=dict(thatch=(56,34,38),turf=(46,28,32),slate=(64,50,45),stone=(66,48,45),cobble=(64,54,48),timber=(66,52,45),burnt=(60,44,42),planks=(68,56,48),block=(66,46,45),iron=(60,46,45),bronze=(66,52,52),ice=(66,54,45),carving=(70,60,48))
def main():
    M={}
    M['stone']=tone(base('castle_wall_slates'),.135,.32,[.138,.135,.127],con=1.0,flat=.5,occ=.65,ns=1.15,rough=(.88,.6))
    for q in range(2): lb=wblur(np.squeeze(Yy(M['stone']['c'])),9); M['stone']['c']=M['stone']['c']*np.clip(1.28*np.median(lb)/lb,.35,1)[...,None]   # calm the few pale stones that would show the 2.4 m repeat from the air
    M['block']=tone(base('medieval_blocks_03'),.150,.35,[.152,.150,.143],con=1.05,flat=.6,occ=.6,ns=1.25,rough=(.86,.6))
    M['timber']=tone(base('rough_wood'),.072,.5,[.082,.069,.054],con=1.05,flat=.75,occ=.6,ns=1.1,rough=(.84,.8))
    M['planks']=tone(base('wood_trunk_wall'),.078,.55,[.090,.074,.057],con=.95,flat=.6,occ=.6,ns=1.1,rough=(.80,.7))
    # plaster: limewash over clay, hairline cracks, damp stains
    L=tone(base('medieval_wall_01'),.36,.34,[.375,.355,.305],con=.85,flat=.75,occ=.45,ns=.8,rough=(.90,.5)); w=base('worn_plaster_wall'); mk=np.clip((nz_(3,34)*.5+nz_(4,12)*.35-1.0)*2.2,0,1)[...,None]
    clay=w['c']/Yy(w['c']).mean()*.17*np.array([1.12,1.0,.80]); L['c']=L['c']*(1-mk)+clay*mk; L['n']=addn(L['n'],h2n(-wblur(mk[...,0],1.2)*2.2,1.0)); st=np.clip(nz_(9,None,(70,16))*.10,-.16,.12); L['c']*=(1-.05+st)[...,None]; M['plaster']=L
    M['slate']=tone(base('roof_slates_02'),.080,.22,[.076,.081,.088],con=1.05,flat=.6,occ=.6,ns=1.2,rough=(.62,.9))
    M['thatch']=tone(base('thatch_roof_angled'),.130,.35,[.150,.128,.090],con=.92,flat=.7,occ=.6,ns=1.1,rough=(.93,.3))
    a=np.load(f'{TMP}/grass_meadow.npz');b=np.load(f'{TMP}/grass_moor.npz'); k=np.clip(nz_(5,60)*.5+.45,0,1)[...,None]; k=.40+k*.42; T=dict(c=lin(np.clip(a['rgb'],0,1))*(1-k)*1.1+lin(np.clip(b['rgb'],0,1))*k,n=a['n']*(1-k)+b['n']*k,r=np.full((SZ,SZ),.93,np.float32),ao=a['ao']*(1-k[...,0])+b['ao']*k[...,0],h=a['h'],m=np.zeros((SZ,SZ))); M['turf']=tone(T,.085,.7,[.098,.092,.046],con=.85,flat=.35,occ=.5,ns=.9)
    M['cobble']=tone(base('cobblestone_floor_07'),.115,.45,[.116,.116,.108],con=1.0,flat=.6,occ=.6,ns=1.1,rough=(.74,.8))
    # iron: blackened, scale and rust in the pits
    w=base('rusty_metal_04'); y=norm01(Yy(w['c'])[...,0],3,97); ru=np.clip(.80-y*1.7+nz_(6,20)*.20,0,1)[...,None]; f=nz_(7,2.2)*.5+nz_(8,7)*.5; blk=np.array([.050,.050,.052])*(1+.16*f)[...,None]; rus=np.array([.115,.052,.024])*(1+.22*f)[...,None]; ru=ru*.62
    M['iron']=dict(c=blk*(1-ru)+rus*ru,n=addn(h2n(ndi.gaussian_filter(f,1,mode='wrap')*.9,1.),w['n']*np.array([.6,.6,1])),r=np.clip(.46+.40*ru[...,0]+.05*f,.2,1),ao=np.clip(1-.25*ru[...,0],0,1),m=np.clip(1-ru[...,0]*1.2,0,1),h=f)
    # rindbronze: dark brown-gold, pale verdigris running down out of the hollows
    g=base('rusty_metal_sheet'); run=nz_(11,None,(46,5))*.55+nz_(12,26)*.6+nz_(13,3)*.22; v=np.clip((run-.55)*1.15,0,1)[...,None]; f=nz_(14,1.6)*.35+nz_(15,14)*.65; br=np.array([.205,.128,.058])*(1+.14*f)[...,None]*(1+.10*nz_(16,60))[...,None]; ve=np.array([.155,.262,.215])*(1+.18*nz_(17,3))[...,None]; dk=np.clip(-run*.35,0,.45)[...,None]
    M['bronze']=dict(c=(br*(1-dk))*(1-v)+ve*v,n=addn(h2n(ndi.gaussian_filter(f,1.2,mode='wrap')*1.1,1.),h2n(wblur(v[...,0],1.5)*2.,1.)),r=np.clip(.34+.46*v[...,0]+.06*f+.2*dk[...,0],.15,1),ao=np.ones((SZ,SZ)),m=np.clip(1-v[...,0]*1.1,0,1),h=f)
    # char: alligatored timber
    w=base('rough_wood'); p=base('pine_bark') if os.path.exists(f'{DLT}/pine_bark/Diffuse_2k.jpg') else None
    if p is None: p=dict(c=lin(im('pine_bark','Diffuse','1k')),n=im('pine_bark','nor_gl','1k')*2-1,ao=im('pine_bark','AO','1k',gray=True),h=norm01(im('pine_bark','Displacement','1k',gray=True)))
    y=Yy(w['c'])/Yy(w['c']).mean(); ash=np.clip(nz_(21,16)*.5+nz_(22,4)*.35-.75,0,1)[...,None]; c=np.array([.0165,.0155,.0150])*y**.8*(.55+.9*p['h'][...,None]); c=c*(1-ash*.8)+np.array([.105,.10,.095])*ash*.8; em=np.clip(nz_(23,22)-1.3,0,1)[...,None]; c=c+np.array([.030,.014,.006])*em
    M['burnt']=dict(c=c,n=addn(p['n']*np.array([1.2,1.2,1]),w['n']),r=np.clip(.62+.30*ash[...,0]-.18*(p['h']-.5),.3,1),ao=p['ao']*w['ao'],m=np.zeros((SZ,SZ)),h=p['h'])
    # ice / rime
    h=nz_(31,26)*.6+nz_(32,9)*.3+nz_(33,3)*.10; cr=np.abs(nz_(34,18)); cr=np.exp(-(cr/.045)**2); f=np.clip(h*.35+.5,0,1)[...,None]; fr=np.clip(nz_(35,14)*.6+nz_(36,2)*.3,0,1)[...,None]; c=np.array([.30,.46,.56])*(1-f)+np.array([.56,.70,.78])*f; c=c*(1-fr*.8)+np.array([.80,.85,.90])*fr*.8+cr[...,None]*np.array([.10,.10,.09])
    M['ice']=dict(c=c,n=h2n(h*2.4+fr[...,0]*nz_(37,1.2)*.35,1.0),r=np.clip(.14+.55*fr[...,0]+.1*cr,.06,1),ao=np.clip(.75+.25*f[...,0],0,1),m=np.zeros((SZ,SZ)),h=h)
    # ---- carving atlas: top half four story panels on stone; then two bronze bands; then a timber plait; then gilded stone band
    S=base('medieval_blocks_03'); st=tone(base('castle_wall_slates'),.13,.2); H=np.zeros((SZ,SZ),np.float32)
    for i,p in enumerate(panels()): H[0:512,i*256:(i+1)*256]=p
    H[512:640,:512]=band_shell(); H[512:640,512:]=band_shell(); H[640:768,:512]=band_wing(); H[640:768,512:]=band_wing(); H[768:896]=band_plait(); H[896:1024]=band_plait(1024,128,16)
    zones=np.zeros((SZ,SZ),int); zones[512:768]=1; zones[768:896]=2
    grain=nz_(41,1.3)*.5+nz_(42,5)*.5+nz_(43,18)*.5; sc=np.array([.150,.148,.140])*(1+.13*grain)[...,None]*(1+.12*nz_(44,40))[...,None]; li=np.clip(nz_(45,9)*.6+nz_(46,3)*.4-1.05,0,1)[...,None]; sc=sc*(1-li)+np.array([.27,.27,.22])*li
    tz=M['timber']; bz=M['bronze']; Hh=ndi.gaussian_filter(H,.6); cav=np.clip(1-np.clip(ndi.gaussian_filter(H,5)-H,0,1)*1.5,.25,1); hl=np.clip(H,0,1)
    c=np.where((zones==0)[...,None],sc*(.80+.35*hl[...,None]),np.where((zones==1)[...,None],bz['c']*(.70+.50*hl[...,None]),tz['c'].transpose(1,0,2)*1.0*(.75+.5*hl[...,None])))*cav[...,None]**.8
    vg=((zones==1)*(1-hl)*.55)[...,None]; c=c*(1-vg)+np.array([.150,.250,.205])*vg*cav[...,None]
    nn=h2n(Hh*np.where(zones==0,7.0,np.where(zones==1,6.0,6.0))+grain*np.where(zones==0,.55,.12),1.0)
    M['carving']=dict(c=c,n=nn,r=np.where(zones==0,.90,np.where(zones==1,.40+.35*vg[...,0],.8)),ao=cav,m=np.where(zones==1,1-vg[...,0],0),h=H)
    # ---- cloth atlas: 2 banners (each 512x512 -> upper row), felt, canvas (lower row)
    yy,xx=np.mgrid[0:512,0:512]; wv=(np.sin(xx*np.pi/2)*.5+np.sin(yy*np.pi/2)*.5); wv2=np.where(((xx//2+yy//2)%2)==0,1,-1)*.5
    C=np.zeros((SZ,SZ,3));HH=np.zeros((SZ,SZ)); g4=nz_(51,5)[:512,:512];g5=nz_(52,24)[:512,:512]
    def ban(bg,fg,fg2,draw):
        R=Relief(512,512); draw(R,0); a=np.asarray(R.im.resize((512,512),Image.LANCZOS))/255.; R2=Relief(512,512); draw(R2,1); b=np.asarray(R2.im.resize((512,512),Image.LANCZOS))/255.
        fade=(1+.10*g5+.05*g4+.05*wv)[...,None]*(1-.22*(yy/512)**3)[...,None]; worn=np.clip(.86+.10*g4,0,1); c=np.array(bg)*(1-(a*worn)[...,None])+np.array(fg)*(a*worn)[...,None]; c=c*(1-(b*worn)[...,None])+np.array(fg2)*(b*worn)[...,None]; return c*fade,a*.6+b*.6
    def d1(R,l):   # Tolven: a bell inside the thin ring of the Hollow, seven strokes of sound
        if l==0:
            R.ring((.5,.44),.31,.022); R.line([(.06,.05),(.94,.05)],.018); R.line([(.06,.95),(.94,.95)],.018)
            for i in range(7): a=np.pi*.5+(i-3)*.27; R.line([(.5+.37*np.cos(a),.44+.37*np.sin(a)),(.5+.45*np.cos(a),.44+.45*np.sin(a))],.020)
        else: y=.44; R.poly([(.5+s*x,y+v) for s,x,v in [(-1,.045,-.19),(1,.045,-.19),(1,.095,-.13),(1,.115,.02),(1,.175,.13),(-1,.175,.13),(-1,.115,.02),(-1,.095,-.13)]]); R.disc((.5,.44+.155),.032); R.ring((.5,.44-.215),.030,.020)
    def d2(R,l):   # the riders' device: a broken shell, one wing
        if l==0:
            R.ring((.47,.56),.33,.034,1.75,4.05); R.ring((.53,.56),.33,.034,-.92,1.40)
            R.line([(.06,.05),(.94,.05)],.018); R.line([(.06,.95),(.94,.95)],.018)
        else:
            R.flush=lambda *k:R; dragon_flying(R,(.52,.52),.42,1)
    C[:512,:512],HH[:512,:512]=ban((.022,.060,.070),(.36,.31,.20),(.40,.27,.095),d1); C[:512,512:],HH[:512,512:]=ban((.125,.030,.022),(.36,.31,.22),(.42,.37,.27),d2)
    ft=nz_(61,1.5)[:512,:512]*.5+nz_(62,6)[:512,:512]*.4+nz_(63,None,(3,14))[:512,:512]*.4; C[512:,:512]=np.array([.165,.145,.115])*(1+.13*ft+.08*g5)[...,None]; C[512:,512:]=np.array([.30,.265,.20])*(1+.07*wv+.09*g4+.10*g5)[...,None]
    HH[:512]+=np.tile(wv*.10,(1,2)); HH[512:,:512]=ft*.30; HH[512:,512:]=wv*.16+g4*.1
    # wicker (x 768-1023, y 512-767): withies over and under upright stakes
    yy,xx=np.mgrid[0:256,0:256]; st=16; row=yy//8; ov=np.where(((xx//st)+row)%2==0,1,-1); ph=np.cos((xx%st-st/2)/st*np.pi)*ov; bod=np.sqrt(np.clip(1-((yy%8-3.5)/4.2)**2,0,1)); wh=bod*(.55+.45*ph); tn=np.random.default_rng(5).uniform(.75,1.2,(40,2))[row,(ov>0)*1]
    C[512:768,768:]=np.array([.185,.125,.066])*(.35+.75*np.clip(wh,0,1)*tn)[...,None]; HH[512:768,768:]=wh*2.0
    # leaded glass (x 768-1023, y 768-1023, 1.2 m across): small greenish panes, every one set at its own angle
    rg=np.random.default_rng(9); a=xx/25.6+yy/32.; b=xx/25.6-yy/32.; ia,ib=np.floor(a).astype(int)%64,np.floor(b).astype(int)%64; fa,fb=np.abs(a-np.round(a)),np.abs(b-np.round(b)); lead=np.clip(1.6-np.minimum(fa,fb)*25.6*.62,0,1); q=rg.uniform(0,1,(64,64,4))[ia,ib]
    gl=np.array([.030,.041,.043])*(.65+.8*q[...,:1])+np.array([.016,.009,.0])*(q[...,1:2]>.86); smud=(nz_(71,14)[:256,:256]*.5+.5)[...,None]; gl=gl*(.8+.3*smud); C[768:,768:]=gl*(1-lead[...,None])+.012*lead[...,None]; HH[768:,768:]=0
    N=h2n(ndi.gaussian_filter(HH,.6)*1.5,1.0); RR=np.full((SZ,SZ),.94); RR[768:,768:]=(.10+.16*q[...,2]+.10*smud[...,0])*(1-lead)+.55*lead; RR[512:768,768:]=.8
    n3=np.stack([(q[...,2]-.5)*.22,(q[...,3]-.5)*.22,np.ones_like(a)],-1); lx=ndi.sobel(ndi.gaussian_filter(lead,.8),1)*-.5; ly=ndi.sobel(ndi.gaussian_filter(lead,.8),0)*.5; n3[...,0]+=lx;n3[...,1]+=ly; n3/=np.linalg.norm(n3,axis=-1,keepdims=True); N[768:,768:]=n3
    M['cloth']=dict(c=C,n=N,r=RR,ao=np.ones((SZ,SZ)),m=np.zeros((SZ,SZ)),h=HH)
    J={};tot=0
    for i,k in enumerate(LAYERS): kb,ml=save(k,M[k]); tot+=kb; J['mat_'+k]=dict(layer=i,tile_m=TILE[k],albedo=f'materials/{k}_albedo.webp',normal=f'materials/{k}_normal.webp',orm=f'materials/{k}_orm.webp',mean_linear=ml,tiling=k not in('carving','cloth'),kb=kb); print(i,k,kb,'KB',ml)
    print('total',tot,'KB')
    json.dump(dict(size=SZ,layers=['mat_'+k for k in LAYERS],encoding='albedo sRGB; normal = OpenGL (+Y up) tangent space, linear; orm = R occlusion, G roughness, B metalness, linear',
      uv='building UVs are already divided by tile_m, so sample directly with repeat wrapping. carving and cloth are atlases: their UVs stay inside 0..1',
      vertex_colour='R baked AO, G moss/wetness/grime mask, B night window glow mask, A 1',materials=J),open(PLA+'/materials.json','w'),indent=1)
    from sheet_util import lit
    ims=[]
    for k in LAYERS: z=dict(np.load(f'{TMP}/mat_{k}.npz')); ims.append(lit(z,380,expo=1.3))
    ims.append(np.zeros_like(ims[0])); Image.fromarray(np.concatenate([np.concatenate(ims[i:i+5],1) for i in (0,5,10)],0)).save(f'{SHEETS}/materials.jpg',quality=88)
if __name__=='__main__': main()
