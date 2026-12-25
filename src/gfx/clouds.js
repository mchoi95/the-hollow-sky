import * as T from 'three';
import { Pass, rt } from './pass.js';
import { COMMON } from './glsl.js';
const NOISE = /* glsl */`
float hh(vec3 p,float n){p=mod(p,n);return fract(sin(dot(p,vec3(127.1,311.7,74.7)))*43758.5453);}
vec3 hv(vec3 p,float n){p=mod(p,n);return fract(sin(vec3(dot(p,vec3(127.1,311.7,74.7)),dot(p,vec3(269.5,183.3,246.1)),dot(p,vec3(113.5,271.9,124.6))))*43758.5453);}
float pn(vec3 p,float n){p*=n;vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(mix(hh(i,n),hh(i+vec3(1,0,0),n),f.x),mix(hh(i+vec3(0,1,0),n),hh(i+vec3(1,1,0),n),f.x),f.y),mix(mix(hh(i+vec3(0,0,1),n),hh(i+vec3(1,0,1),n),f.x),mix(hh(i+vec3(0,1,1),n),hh(i+vec3(1,1,1),n),f.x),f.y),f.z);}
float wo(vec3 p,float n){p*=n;vec3 i=floor(p),f=fract(p);float m=1.;for(int a=-1;a<2;a++)for(int b=-1;b<2;b++)for(int c=-1;c<2;c++){vec3 g=vec3(a,b,c);vec3 d=g+hv(i+g,n)-f;m=min(m,dot(d,d));}return 1.-sqrt(m);}
`;
const FS = COMMON + /* glsl */`
precision highp sampler3D;
varying vec2 vUv;uniform sampler2D uDepth;uniform mat4 uInvVP;uniform mat4 uPrevVP;uniform sampler3D uVol;uniform sampler2D uCloudMap;uniform vec4 uCloud;uniform vec4 uCloudOff;uniform vec3 uCloudLit2;uniform vec3 uCloudAmb2;uniform sampler2D uPrev;uniform float uFrame;uniform float uBlend;uniform vec4 uStorm;uniform vec3 uStormP;
float dens(vec3 p,bool hi){float h=(p.y-uCloud.y)/(uCloud.z-uCloud.y);if(h<0.||h>1.)return 0.;vec2 q=p.xz*uCloud.w+uCloudOff.xy;vec4 mm=textureLod(uCloudMap,q,0.);float m=mm.r;float ty=mm.g;
  float cov=uCloud.x;float top=mix(.35,1.,ty);float prof=smoothstep(0.,.10,h)*smoothstep(top,top*.35,h);float d=(m-(1.-cov))*2.6;d=d*prof-(1.-prof)*.30;if(d<=0.)return 0.;
  vec3 w=p*vec3(1./520.,1./420.,1./520.)+vec3(uCloudOff.z,0.,uCloudOff.w);vec4 n=textureLod(uVol,w,0.);d-=(1.-n.r)*.52*(1.-d*.35);
  if(hi&&d>0.){vec4 n2=textureLod(uVol,w*4.3+.31,0.);d-=(1.-n2.g)*.22*(1.-sat(d));}
  return max(d,0.);}
float hg(float c,float g){return (1.-g*g)/pow(1.+g*g-2.*g*c,1.5)*.0796;}
void main(){
  float dz=texture(uDepth,vUv).r;vec4 w=uInvVP*vec4(vUv*2.-1.,dz*2.-1.,1.);vec3 wp=w.xyz/w.w;vec3 v=wp-uCam;float maxT=dz>=1.?60000.:length(v);vec3 d=normalize(v);
  float a=(uCloud.y-uCam.y)/d.y,b=(uCloud.z-uCam.y)/d.y;float t0=max(min(a,b),0.),t1=max(a,b);if(abs(d.y)<1e-4){t0=0.;t1=(uCam.y>uCloud.y&&uCam.y<uCloud.z)?9000.:-1.;}
  t1=min(t1,maxT);float reach=14000.;t1=min(t1,t0+5200.);vec4 o=vec4(0.,0.,0.,1.);float td=0.,tw=0.;
  if(t1>t0&&t0<reach){
    float jit=fract(ign(gl_FragCoord.xy)+uFrame*.61803);const int N=STEPS;float T_=1.;vec3 C=vec3(0.);float c=dot(d,uSunDir);float ph=mix(hg(c,.62),hg(c,-.12),.45)*3.2+.35;
    float inside=(uCam.y>uCloud.y&&uCam.y<uCloud.z)?1.:0.;float pw=mix(1.15,1.9,inside);float pt=t0;
    for(int i=0;i<N;i++){float f0=pow(float(i)/float(N),pw),f1=pow(float(i+1)/float(N),pw);float ds=(f1-f0)*(t1-t0);float t=t0+(f0+(f1-f0)*jit)*(t1-t0);vec3 p=uCam+d*t;float de=dens(p,t<3500.);
      if(de>0.){float ex=de*.017;float l=0.;float sl=34.;vec3 q=p;for(int j=0;j<3;j++){q+=uSunDir*sl;l+=dens(q,false)*sl;sl*=2.1;}
        float be=exp(-l*.0125)*.8+.28*exp(-l*.0030);float pow_=1.-exp(-de*3.2);float hgt=sat((p.y-uCloud.y)/(uCloud.z-uCloud.y));
        vec3 S=uCloudLit2*be*ph*mix(1.,pow_*1.6,.6)+uCloudAmb2*(.45+.75*hgt);S+=uStorm.rgb*uStorm.a*exp(-length(p-uStormP)*.0016);
        float tr=exp(-ex*ds);float far=exp(-t*uAir.x*.8);S=mix(skyAt(normalize(vec3(d.x,abs(d.y)*.5+.03,d.z)),2.),S,far);C+=S*(1.-tr)*T_;td+=t*(1.-tr)*T_;tw+=(1.-tr)*T_;T_*=tr;if(T_<.02){T_=0.;break;}}}
    float fade=smoothstep(reach,reach*.45,t0);o=vec4(C*fade,mix(1.,T_,fade));}
  float dist=tw>0.?td/tw:min(maxT,8000.);
  vec4 pc=uPrevVP*vec4(uCam+d*dist,1.);vec2 pu=pc.xy/pc.w*.5+.5;
  if(pu.x>0.&&pu.y>0.&&pu.x<1.&&pu.y<1.&&pc.w>0.){vec4 p=textureLod(uPrev,pu,0.);float k=uBlend*(dist<250.?.55:1.);p=clamp(p,o-.35-o*.5,o+.35+o*.5);o=mix(o,p,k);}
  gl_FragColor=o;}`;
const COMP = /* glsl */`
varying vec2 vUv;uniform sampler2D uScene;uniform sampler2D uC;uniform vec2 uCr;
void main(){vec4 s=texture(uScene,vUv);vec2 t=1./uCr;vec4 c=(texture(uC,vUv)*2.+texture(uC,vUv+vec2(t.x,t.y)*.6)+texture(uC,vUv+vec2(-t.x,t.y)*.6)+texture(uC,vUv+vec2(t.x,-t.y)*.6)+texture(uC,vUv-t*.6))/6.;gl_FragColor=vec4(s.rgb*c.a+c.rgb,1.);}`;
export class Clouds {
  constructor(G, q) {
    this.G = G; this.q = q; this.frame = 0;
    this.map = rt(256, 256, { type: T.UnsignedByteType, wrapS: T.RepeatWrapping, wrapT: T.RepeatWrapping, generateMipmaps: true, minFilter: T.LinearMipmapLinearFilter });
    this.vol = new T.WebGL3DRenderTarget(48, 48, 48, { depthBuffer: false, format: T.RGBAFormat, type: T.UnsignedByteType }); const t = this.vol.texture; t.wrapS = t.wrapT = t.wrapR = T.RepeatWrapping; t.minFilter = t.magFilter = T.LinearFilter; t.generateMipmaps = false;
    G.uCloudMap.value = this.map.texture;
    this.u = { ...G, uDepth: { value: null }, uInvVP: { value: new T.Matrix4() }, uPrevVP: { value: new T.Matrix4() }, uVol: { value: t }, uCloudLit2: { value: new T.Color() }, uCloudAmb2: { value: new T.Color() }, uPrev: { value: null }, uFrame: { value: 0 }, uBlend: { value: 0.86 }, uStorm: { value: new T.Vector4(0, 0, 0, 0) }, uStormP: { value: new T.Vector3() } };
    this.pass = new Pass(FS, this.u, { defines: { STEPS: q.cloudSteps } });
    this.comp = new Pass(COMP, { uScene: { value: null }, uC: { value: null }, uCr: { value: new T.Vector2() } });
  }
  bake(r) {
    new Pass(NOISE + 'varying vec2 vUv;void main(){vec3 p=vec3(vUv,.37);float a=pn(p,5.)*.5+pn(p,10.)*.27+pn(p,20.)*.15+pn(p,40.)*.08;float w=wo(p,7.)*.6+wo(p,15.)*.4;float m=clamp((a*.62+w*.52-.34)*1.75,0.,1.);float ty=clamp(pn(p+vec3(.3,.6,.1),4.)*1.5-.25,0.,1.);gl_FragColor=vec4(m,ty,w,1.);}', {}).render(r, this.map);
    const u = { z: { value: 0 } }, p = new Pass(NOISE + 'uniform float z;varying vec2 vUv;void main(){vec3 p=vec3(vUv,z);float w=wo(p,4.)*.6+wo(p,8.)*.28+wo(p,16.)*.12;float b=pn(p,4.)*.6+pn(p,8.)*.4;float f=wo(p,6.)*.6+wo(p,12.)*.4;gl_FragColor=vec4(clamp(w*.75+b*.35,0.,1.),f,b,1.);}', u);
    for (let i = 0; i < 48; i++) { u.z.value = (i + 0.5) / 48; p.render(r, this.vol, i); }
    r.setRenderTarget(null);
  }
  resize(w, h) { const s = this.q.cloudRes; for (const k of ['a', 'b']) { this[k]?.dispose(); this[k] = rt(w * s, h * s); } this.comp.u.uCr.value.set(this.a.width, this.a.height); this.fresh = true; }
  render(r, src, dst, depth, invVP, VP, sky) {
    const u = this.u; u.uDepth.value = depth; u.uInvVP.value.copy(invVP); u.uFrame.value = (this.frame++) % 64; u.uPrev.value = this.b.texture; u.uBlend.value = this.fresh ? 0 : 0.86; this.fresh = false;
    const sc = this.G.uSunCol.value, up = this.G.uAmbUp.value, ho = this.G.uAmbHor.value, ov = sky.over; u.uCloudLit2.value.copy(sc).multiplyScalar((0.16 + ov * 0.1) * (1 - 0.75 * sky.night)); u.uCloudAmb2.value.setRGB(up.r * 0.34 + ho.r * 0.22, up.g * 0.34 + ho.g * 0.22, up.b * 0.34 + ho.b * 0.22).multiplyScalar((1 - ov * 0.30) * (1 - 0.72 * sky.night));
    this.pass.render(r, this.a); u.uPrevVP.value.copy(VP);
    this.comp.u.uScene.value = src; this.comp.u.uC.value = this.a.texture; this.comp.render(r, dst); const t = this.a; this.a = this.b; this.b = t;
  }
}
