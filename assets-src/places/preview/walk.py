"""Walks routes through a composed place with the game's own rules (floorAt step .55, body radius .35, head 1.7 m) and reports where a person gets stuck.
usage: walk.py  -> ashgrave routes; imported by others"""
import json,math,sys,os
P=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../public/assets/places/'); O=json.load(open(P+'manifest.json'))['objects']
class World:
    def __init__(s,place,ground=lambda x,z:0.):
        s.c=[];s.f=[];s.g=ground
        for n,x,z,yaw,*y in place:
            y0=y[0] if y else 0; c,k=math.cos(yaw),math.sin(yaw); W=lambda p:(x+p[0]*c+p[2]*k,y0+p[1],z-p[0]*k+p[2]*c)
            for q in O[n]['collision']:
                p=W(q.get('center') or q['base'])
                if q['type']=='box': a=q['yaw']+yaw; s.c.append((n,1,p,q['half'],math.cos(a),math.sin(a),p[1]-q['half'][1],p[1]+q['half'][1]))
                else: s.c.append((n,0,p,q['radius'],0,0,p[1],p[1]+q['height']))
            for q in O[n]['walkable']:
                if q['type']=='rect': p=W(q['center']);a=q['yaw']+yaw; s.f.append((p[0],p[1],p[2],0,q['half'][0],q['half'][1],math.cos(a),math.sin(a)))
                else: a,b=W(q['a']),W(q['b']);l=math.hypot(b[0]-a[0],b[2]-a[2]); s.f.append(((a[0]+b[0])/2,(a[1]+b[1])/2,(a[2]+b[2])/2,(b[1]-a[1])/2,q['width']/2,l/2,(b[2]-a[2])/l,(b[0]-a[0])/l))
    def floor(s,x,z,y,step=.55):
        b=s.g(x,z)
        for fx,fy,fz,dy,hx,hz,c,n in s.f:
            dx,dz=x-fx,z-fz;u=dx*c-dz*n;v=dx*n+dz*c
            if abs(u)>hx or abs(v)>hz: continue
            h=fy+dy*v/hz
            if h<=y+step: b=max(b,h)
        return b
    def block(s,x,y,z,r=.35):
        hit=None
        for _ in range(2):
            for nm,box,p,h,c,n,y0,y1 in s.c:
                if y+1.7<y0 or y+.35>y1: continue
                dx,dz=x-p[0],z-p[2]
                if not box:
                    d=math.hypot(dx,dz)
                    if d<h+r: k=(h+r-d)/max(d,1e-4);x+=dx*k;z+=dz*k;hit=nm
                    continue
                u,v=dx*c-dz*n,dx*n+dz*c;cu,cv=max(-h[0],min(h[0],u)),max(-h[2],min(h[2],v));eu,ev=u-cu,v-cv;d=math.hypot(eu,ev)
                if d>=r: continue
                if d>1e-4: k=(r-d)/d;eu*=k;ev*=k
                elif h[0]-abs(u)<h[2]-abs(v): eu=math.copysign(h[0]-abs(u)+r,u);ev=0
                else: ev=math.copysign(h[2]-abs(v)+r,v);eu=0
                x+=eu*c+ev*n;z+=-eu*n+ev*c;hit=nm
        return x,z,hit
    def walk(s,name,pts,dt=.08):
        x,y,z=pts[0]; y=s.floor(x,z,y+.6); ok=True; L=0
        for q in pts[1:]:
            stuck=0;best=1e9;hit=None
            while math.hypot(q[0]-x,q[2]-z)>.45:
                d=math.hypot(q[0]-x,q[2]-z); nx,nz,h=s.block(x+(q[0]-x)/d*dt,y,z+(q[2]-z)/d*dt); hit=h or hit; ny=s.floor(nx,nz,y); L+=math.hypot(nx-x,nz-z)
                if ny<y-1.2: print('  ',name,'drops %.1f m at'%(y-ny),[round(v,1) for v in (nx,y,nz)])
                x,y,z=nx,ny,nz; best,stuck=(d,0) if d<best-.01 else (best,stuck+1)
                if stuck>60: print('  ',name,'STUCK at',[round(v,2) for v in (x,y,z)],'against',hit,'heading for',q); return False
            if abs(y-q[1])>.35: print('  ',name,'height %.2f, expected %.2f at'%(y,q[1]),q); ok=False
        print(name,'ok' if ok else 'reached, heights off','%.0f m'%L); return ok
if __name__=='__main__':
    LY=json.load(open(P+'ashgrave_layout.json')); w=World([(p['name'],p['x'],p['z'],p['yaw']) for p in LY['place']])
    w.walk('gate to bell',LY['route']); pt=lambda t,i=0:[p for p in LY['points'] if p['type']==t][i]['p']
    d=pt('hall_door'); w.walk('hall',[[0,0,8],[d[0],0,d[2]+1],[d[0],.12,d[2]-3],[-4,.12,-17.5],[-14.6,.45,-14.4]])
    for i in (0,1): f,h=pt('stair_foot',i),pt('stair_head',i); o=(1.1 if i==0 else 0,0.); w.walk(f'wall stair {i}',[[f[0]*.7,0,f[2]*.7],f,h])
    b=pt('breach'); w.walk('breach',[[b[0]+9,0,b[2]],[b[0]-7,0,b[2]]]); w.walk('front wall walk',[[-13.6,5.6,23.3],[-22,5.6,23.3]]);
    w.walk('round the platform',[[13,0,-6],[11.6,0,-18.5],[19,0,-21],[27.3,0,-17],[27,0,-8]])
    # Lowlantern: a street of walkways in open water (ground at -2 = fell in)
    h=math.pi/2; Y=1.4; T=[('walk_t',0,0,0),('walk_straight',6,0,0),('walk_straight',-6,0,0),('walk_t',12,0,math.pi),('walk_corner',-12,0,0),('walk_straight',18,0,0),('walk_landing',24,0,0),('walk_straight',0,6,h),('low_house_c',0,14.6,math.pi),('low_house_a',12,-7.7,0),('walk_straight',-12,6,h),('low_house_b',-12,15.3,math.pi)]
    w=World(T,lambda x,z:-2.); w.walk('street end to end',[[-12,Y,0],[24,Y,0],[24.9,Y,1.4],[24.9,.38,4.2]]); w.walk('to the lamp house door',[[0,Y,0],[0,Y,10.8]]); w.walk('to house a',[[12,Y,0],[11.2,Y,-3.9]]); w.walk('to house b doors',[[-12,Y,0],[-12,Y,10.5],[-9.1,Y,12.1],[-14.6,Y,12.1]])
