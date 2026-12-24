import * as T from 'three';
import { Pass, rt } from './pass.js';
import { COMMON, SHADOWS, LIGHT } from './glsl.js';
import { LAKE } from './terrain.js';
const SZ = 160, N = 256; // metres and cells of the live ripple patch
export class Water {
  constructor(G, terr, q) {
    this.G = G; this.q = q; this.terr = terr;
    this.sim = [0, 1].map(() => rt(N, N, { type: T.HalfFloatType, minFilter: T.LinearFilter })); this.org = new T.Vector2(); this.drops = []; this.steps = 0; this.live = 0;
    this.simU = { uPrev: { value: null }, uShift: { value: new T.Vector2() }, uDrops: { value: Array.from({ length: 12 }, () => new T.Vector4()) }, uDrop2: { value: Array.from({ length: 12 }, () => new T.Vector4()) }, uN: { value: 0 } };
    this.simPass = new Pass(/* glsl */`varying vec2 vUv;uniform sampler2D uPrev;uniform vec2 uShift;uniform vec4 uDrops[12];uniform vec4 uDrop2[12];uniform int uN;
      void main(){vec2 e=vec2(1./${N}.,0.);vec2 u=vUv+uShift;vec4 c=texture(uPrev,u);float l=texture(uPrev,u-e.xy).r,r=texture(uPrev,u+e.xy).r,d=texture(uPrev,u-e.yx).r,t=texture(uPrev,u+e.yx).r;
        float h=(l+r+d+t)*.5-c.g;h=mix(h,(l+r+d+t)*.25,.012);h*=.9855;float foam=mix(c.b,(texture(uPrev,u-e.xy).b+texture(uPrev,u+e.xy).b+texture(uPrev,u-e.yx).b+texture(uPrev,u+e.yx).b)*.25,.16)*.984-.0006;
        for(int i=0;i<12;i++){if(i>=uN)break;vec2 a=uDrops[i].xy,b=uDrops[i].zw,p=vUv-a,q=b-a;float k=clamp(dot(p,q)/max(dot(q,q),1e-9),0.,1.);float D=length(p-q*k)*${SZ}.;float g=exp(-D*D/(uDrop2[i].x*uDrop2[i].x));h+=uDrop2[i].y*g;foam+=uDrop2[i].z*g;}
        vec2 ed=smoothstep(vec2(0.),vec2(.05),vUv)*smoothstep(vec2(1.),vec2(.95),vUv);float ok=ed.x*ed.y*step(0.,u.x)*step(u.x,1.)*step(0.,u.y)*step(u.y,1.);gl_FragColor=vec4(clamp(h,-2.,2.)*ok,c.r*ok,clamp(foam,0.,1.4)*ok,1.);}`, this.simU);
    this.wave = rt(256, 256, { type: T.UnsignedByteType, wrapS: T.RepeatWrapping, wrapT: T.RepeatWrapping, generateMipmaps: true, minFilter: T.LinearMipmapLinearFilter, anisotropy: 4 });
    this.refl = rt(4, 4, { depthBuffer: true });
    const U = (this.u = { ...G, uWave: { value: this.wave.texture }, uRefl: { value: this.refl.texture }, uRes: { value: new T.Vector2() }, uSim: { value: null }, uOrg: { value: this.org }, uReflOn: { value: 1 } });
    // rings that are fine near the eye and coarse far away
    const pos = [], idx = [], R = q.waterRings, S = 96; for (let i = 0; i <= R; i++) { const r = i === 0 ? 0 : 2 * Math.pow(1700, (i - 1) / (R - 1)); for (let j = 0; j <= S; j++) { const a = j / S * Math.PI * 2; pos.push(Math.cos(a) * r, 0, Math.sin(a) * r); } } for (let i = 0; i < R; i++) for (let j = 0; j < S; j++) { const a = i * (S + 1) + j, b = a + 1, c = a + S + 1, d = c + 1; idx.push(a, b, c, b, d, c); }
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.boundingSphere = new T.Sphere(new T.Vector3(), 1e6);
    const mat = new T.ShaderMaterial({ uniforms: U, transparent: true, depthWrite: true, defines: q.cheapShadow ? { CHEAP_SHADOW: 1 } : {},
      vertexShader: COMMON + `uniform sampler2D uSim;uniform vec2 uOrg;varying vec3 vP;void main(){vec3 p=position;p.xz+=floor(uCam.xz);p.y=${LAKE}.;vec2 s=(p.xz-uOrg)/${SZ}.+.5;if(s.x>0.&&s.y>0.&&s.x<1.&&s.y<1.)p.y+=clamp(texture(uSim,s).r,-1.2,1.2)*.8;float D=length(p.xz-uCam.xz);p.y+=(sin(p.x*.21+uTime*1.3)+sin(p.z*.17-uTime*1.1+p.x*.09))*.05*exp(-D*.01)*(1.+length(uWind)*.12);vP=p;gl_Position=projectionMatrix*viewMatrix*vec4(p+vec3(0.,min(D*.0022,1.6),0.),1.);}`,
      fragmentShader: COMMON + SHADOWS + LIGHT + WATER_FS });
    this.mesh = new T.Mesh(g, mat); this.mesh.frustumCulled = false; this.mesh.renderOrder = 60;
    this.rivers = new T.Group(); this.riverMat = new T.ShaderMaterial({ uniforms: { ...G, uWave: { value: this.wave.texture } }, transparent: true, depthWrite: true, side: T.DoubleSide, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -8,
      vertexShader: COMMON + 'attribute vec4 aF;attribute float aE;varying float vE;varying vec3 vP;varying vec4 vF;void main(){vP=position;vF=aF;vE=aE;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}',
      fragmentShader: COMMON + SHADOWS + LIGHT + RIVER_FS });
    for (const r of terr.info.rivers) this.rivers.add(this.ribbon(r));
  }
  ribbon(R) {
    let P = R.pts.map((p) => new T.Vector3(p[0], p[1], p[2])); const pos = [], f = [], en = [], idx = []; let s = 0; const fall = R.name === 'long_water';
    if (fall) this.fallI = 1e9;
    else { while (P.length > 4 && this.terr.lakeMask[((((P[P.length - 1].z + 3072) / 6) | 0) * 1024) + (((P[P.length - 1].x + 3072) / 6) | 0)] === 255 && P[P.length - 1].y <= LAKE) P.pop(); }
    const w = R.width * 0.5 + 3.4; for (let i = 0; i < P.length; i++) { const a = P[Math.max(0, i - 1)], b = P[Math.min(P.length - 1, i + 1)]; let tx = b.x - a.x, tz = b.z - a.z; const drop = Math.max(0, a.y - b.y) / Math.max(1, a.distanceTo(b)); const l = Math.hypot(tx, tz) || 1; tx /= l; tz /= l; if (i) s += P[i].distanceTo(P[i - 1]); for (let j = 0; j <= 4; j++) { const o = (j / 4 - 0.5) * 2; { const X = P[i].x - tz * o * w, Z = P[i].z + tx * o * w; const ff = fall && i >= this.fallI; const y = ff ? P[i].y - Math.abs(o) * 1.5 * Math.min(1, (i - this.fallI) / 6) : Math.max(P[i].y, Math.abs(o) < 0.8 ? this.terr.heightAt(X, Z) + 0.16 : 0); pos.push(X, y, Z); } f.push(s, o, drop, w); en.push(Math.min(1, i / 7) * (fall ? 1 : Math.min(1, (P.length - 1 - i) / 3))); } }
    for (let i = 0; i < P.length - 1; i++) for (let j = 0; j < 4; j++) { const a = i * 5 + j; idx.push(a, a + 1, a + 5, a + 1, a + 6, a + 5); }
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setAttribute('aF', new T.Float32BufferAttribute(f, 4)); g.setAttribute('aE', new T.Float32BufferAttribute(en, 1)); g.setIndex(idx); g.computeBoundingSphere(); const m = new T.Mesh(g, this.riverMat); m.renderOrder = 58; return m;
  }
  bake(r) {
    new Pass(/* glsl */`varying vec2 vUv;float w(vec2 p){float h=0.;float s=1.;for(int i=0;i<26;i++){float f=float(i);float a=f*2.399+.3*sin(f);vec2 k=floor(vec2(cos(a),sin(a))*(2.+f*.92)+.5);float ph=fract(sin(f*17.3)*913.7)*6.283;float q=sin(dot(k,p)*6.28318+ph);float am=1./(2.+length(k)*1.05);h+=am*(1.-pow(abs(q),.75)*2.)*.5+am*.25*sin(dot(k,p)*6.28318*2.+ph*2.);}return h;}
      void main(){float e=1./256.;float a=w(vUv-vec2(e,0.)),b=w(vUv+vec2(e,0.)),c=w(vUv-vec2(0.,e)),d=w(vUv+vec2(0.,e));gl_FragColor=vec4(clamp(vec2(a-b,c-d)*3.2*.5+.5,0.,1.),clamp(w(vUv)*.5+.5,0.,1.),1.);}`, {}).render(r, this.wave);
    for (const s of this.sim) { r.setRenderTarget(s); r.setClearColor(0, 0); r.clear(); } r.setRenderTarget(null); this.u.uSim.value = this.sim[0].texture;
  }
  /** disturb the surface: a stroke from (x0,z0) to (x1,z1) */
  stroke(x0, z0, x1, z1, radius, push, foam) { if (this.drops.length < 24) this.drops.push([x0, z0, x1, z1, radius, push, foam]); this.live = 6; }
  resize(w, h) { const s = this.q.reflRes; this.refl.setSize(Math.max(8, w * s | 0), Math.max(8, h * s | 0)); }
  stepSim(r, dt, focus) {
    if (this.live <= 0) return; this.live -= dt; this.acc = Math.min((this.acc || 0) + dt, 0.05); const U = this.simU, cell = SZ / N;
    while (this.acc >= 1 / 60) {
      this.acc -= 1 / 60; const nx = Math.round(focus.x / cell) * cell, nz = Math.round(focus.z / cell) * cell; U.uShift.value.set((nx - this.org.x) / SZ, (nz - this.org.y) / SZ); this.org.set(nx, nz); const n = Math.min(12, this.drops.length);
      for (let i = 0; i < n; i++) { const d = this.drops.shift(); U.uDrops.value[i].set((d[0] - nx) / SZ + 0.5, (d[1] - nz) / SZ + 0.5, (d[2] - nx) / SZ + 0.5, (d[3] - nz) / SZ + 0.5); U.uDrop2.value[i].set(d[4], d[5], d[6], 0); }
      U.uN.value = n; U.uPrev.value = this.sim[0].texture; this.simPass.render(r, this.sim[1]); this.sim.reverse(); this.u.uSim.value = this.sim[0].texture;
    }
  }
}
const WATER_FS = /* glsl */`
varying vec3 vP;uniform sampler2D uWave;uniform sampler2D uRefl;uniform vec2 uRes;uniform sampler2D uSim;uniform vec2 uOrg;uniform sampler2D uLake;uniform sampler2D uHeightLo;uniform float uReflOn;uniform vec4 uHark;uniform highp sampler2D uHeight;
float hAt(vec2 p){vec2 f=clamp((p+3072.)/3.-.5,vec2(0.),vec2(2046.99));ivec2 i=ivec2(f);vec2 u=fract(f);float a=texelFetch(uHeight,i,0).r,b=texelFetch(uHeight,i+ivec2(1,0),0).r,c=texelFetch(uHeight,i+ivec2(0,1),0).r,d=texelFetch(uHeight,i+ivec2(1,1),0).r;return mix(mix(a,b,u.x),mix(c,d,u.x),u.y);}
void main(){
  vec2 uv=vP.xz/6144.+.5;float lk=texture(uLake,uv).r;if(lk<.35)discard;float bed=length(vP.xz-uCam.xz)<900.?hAt(vP.xz):texture(uHeightLo,uv).r;float dep=max(120.-bed,.0);
  vec3 v=uCam-vP;float D=length(v);v/=D;float wind=length(uWind);
  float gust=smoothstep(.25,.75,vn(vP.xz*.008-uWind.xz*uTime*.0035))*(.45+wind*.055);
  vec2 p=vP.xz;vec2 wp=p+vec2(vn(p*.017),vn(p*.017+9.))*16.;mat2 r1=mat2(.8,.6,-.6,.8),r2=mat2(.28,.96,-.96,.28);vec2 a=texture(uWave,r1*wp*.0573+vec2(uTime*.016,uTime*.011)).xy*r1+texture(uWave,r2*p*.0387-vec2(uTime*.012,-uTime*.009)).xy*r2-(vec2(.5)*r1+vec2(.5)*r2);float fd=smoothstep(900.,120.,D);vec2 b=(texture(uWave,wp*.0113+uTime*.0035).xy-.5)*fd;vec2 f=texture(uWave,r2*p*.231+vec2(-uTime*.05,uTime*.03)).xy*r2-vec2(.5)*r2;
  float am=(.10+gust*.30);vec2 nn=(a*am+b*(.10+.22*gust))+f*am*.45*smoothstep(60.,6.,D);nn*=1./(1.+D*.0016);
  float foam=0.;vec2 s=(p-uOrg)/${SZ}.+.5;vec2 ef=smoothstep(vec2(0.),vec2(.06),s)*smoothstep(vec2(1.),vec2(.94),s);float ek=ef.x*ef.y;
  if(ek>0.){vec2 e=vec2(1./${N}.,0.);float hl=texture(uSim,s-e.xy).r,hr=texture(uSim,s+e.xy).r,hd=texture(uSim,s-e.yx).r,hu=texture(uSim,s+e.yx).r;vec2 sn=vec2(hl-hr,hd-hu)*1.5;nn+=sn/(1.+length(sn)*.9)*ek;foam=texture(uSim,s).b*ek;}
  float rn=uAir2.z;if(rn>.05&&D<90.){for(int i=0;i<2;i++){vec2 g=p*(i==0?1.7:2.6)+float(i)*9.;vec2 id=floor(g);float t=fract(uTime*1.3+h12(id));vec2 c=fract(g)-.2-.6*h22(id);float r=length(c);nn+=normalize(c+1e-4)*sin((r-t*.4)*60.)*smoothstep(.06,.0,abs(r-t*.4))*(1.-t)*.35*rn*smoothstep(90.,20.,D);}}
  vec3 n=normalize(vec3(nn.x,1.,nn.y));float nv=max(dot(n,v),.03);float F=.02+.98*pow(1.-nv,5.);
  vec2 sc=gl_FragCoord.xy/uRes;vec2 ru=vec2(sc.x,1.-sc.y);ru=vec2(sc.x,sc.y)+n.xz*vec2(.22,.42)*(.25+.75*smoothstep(0.,60.,D))*min(1.,30./D+.35);vec3 R=reflect(-v,n);R.y=abs(R.y);
  vec3 sky=skyAt(normalize(R+vec3(0.,.03,0.)),1.);vec4 rf=uReflOn>.5?texture(uRefl,clamp(ru,.002,.998)):vec4(0.);vec3 refl=sky*(1.-rf.a)+rf.rgb;
  float shw=sunShadow(vP,vec3(0,1,0));
  vec3 deep=vec3(.012,.030,.034),shal=vec3(.085,.115,.075);float ab=1.-exp(-dep*.30);vec3 body=mix(shal,deep,ab)*(uAmbUp*.75+uSunCol*sat(uSunDir.y)*shw*.28);
  body+=vec3(.012,.046,.050)*uSunCol*shw*pow(sat(dot(v,-uSunDir)*.5+.5),3.)*sat(length(nn)*1.1)*.16;
  float ro=.05+.10*gust+D*.00006;vec3 h=normalize(v+uSunDir);float nh=sat(dot(n,h));float al=max(ro*ro*2.,.004);float spec=D_G(nh,al)*.25*F_S(vec3(.02),sat(dot(v,h))).x/max(nv,.12);spec=min(spec,60.);
  vec3 c=mix(body,refl,F)+uSunCol*spec*shw*sat(uSunDir.y*8.);
  for(int i=0;i<4;i++){if(uPL[i].w<=0.)continue;vec3 L=uPL[i].xyz-vP;float d2=dot(L,L);L/=sqrt(d2);c+=uPLc[i]*(D_G(sat(dot(n,normalize(L+v))),.03)*.03+.02)/(1.+d2*.10)*sat(1.-sqrt(d2)/uPL[i].w);}
  float shoreT=vn(p*1.7+uTime*.12)*.5+vn(p*5.1-uTime*.2)*.5;float lap=sin(uTime*.9+dep*9.)*.5+.5;float sf=smoothstep(.55,.02,dep)*smoothstep(.35,.75,shoreT+lap*.25)*.55;
  float ft=texture(uWave,p*.31+nn*.1).b;float fo=sat(sf+smoothstep(.55-foam*.55,.95-foam*.45,ft+.12*vn(p*7.))*step(.012,foam)*min(foam*1.8,1.)+foam*foam*.35);
  float crest=smoothstep(.66,.95,ft*.7+texture(uWave,p*.043+uTime*.01).b*.45)*smoothstep(.75,1.4,gust)*.5;fo=max(fo,crest);
  vec3 fc=(uAmbUp*.75+uAmbHor*.25+uSunCol*sat(uSunDir.y+.15)*shw*.30)*.80;c=mix(c,fc,fo);
  float alpha=mix(1.-exp(-dep*1.4),1.,F);alpha=max(alpha,fo);alpha*=smoothstep(0.,.05,dep+.02);
  if(uHark.w>0.){float hd=distance(vP,uHark.xyz);c+=vec3(.35,.75,1.)*smoothstep(8.,0.,abs(hd-uHark.w))*exp(-uHark.w*.0016)*.8;}
  gl_FragColor=vec4(applyAir(c,vP),alpha);
}`;
const RIVER_FS = /* glsl */`
varying vec3 vP;varying vec4 vF;varying float vE;uniform sampler2D uWave;uniform sampler2D uHeightLo;
void main(){
  float fall=smoothstep(.25,.9,vF.z);float sp=1.6+vF.z*14.;vec2 q=vec2(vF.x*.05-uTime*sp*.05,vF.y*vF.w*.07);float ph=fract(uTime*.25);
  vec2 a=texture(uWave,q).xy+texture(uWave,q*2.3+.3).xy-1.;float fo=texture(uWave,vec2(vF.x*.035-uTime*sp*.035,vF.y*.8)).b;float fb=texture(uWave,vec2(vF.x*.012-uTime*sp*.022,vF.y*2.3+.4)).b;
  vec3 dxp=dFdx(vP),dyp=dFdy(vP);vec3 gn=normalize(cross(dxp,dyp));if(gn.y<0.)gn=-gn;vec3 n=normalize(gn+vec3(a.x,.0,a.y)*(.28+vF.z*.8));vec3 v=normalize(uCam-vP);float nv=max(dot(n,v),.05);float F=.02+.98*pow(1.-nv,5.);
  vec3 R=reflect(-v,n);R.y=abs(R.y)+.03;float shw=sunShadow(vP,vec3(0,1,0));vec3 body=vec3(.03,.055,.048)*(uAmbUp+uSunCol*sat(uSunDir.y)*shw*.3);vec3 c=mix(body,skyAt(normalize(R),2.)*.85,F);vec3 h=normalize(v+uSunDir);c+=uSunCol*shw*min(D_G(sat(dot(n,h)),.02)*.01,8.);
  float foam=smoothstep(.62-vF.z*1.3,.95-vF.z*.7,fo*.65+fb*.5);foam=max(foam,fall*(.45+.55*smoothstep(.2,.7,fb*.6+fo*.5)));foam=max(foam,smoothstep(.72,1.,abs(vF.y))*.35*fb*1.6);
  vec3 fc=(uAmbUp*.8+uAmbHor*.4+uSunCol*shw*.32)*.78;c=mix(c,fc,sat(foam));
  float bank=vn(vP.xz*.55)*.6+vn(vP.xz*1.9)*.4;float edge=smoothstep(1.,.74,abs(vF.y)+.42*(bank-.35))*smoothstep(0.,.7,vE+bank*.35-.2);float low=smoothstep(-15.,60.,vP.y);float al=edge*mix(.86,.95,sat(foam))*mix(1.,low*(.55+.6*fb),fall);
  gl_FragColor=vec4(applyAir(c,vP),al);
}`;
