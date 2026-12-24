import * as T from 'three';
import { G } from './uniforms.js';
import { COMMON, SHADOWS, LIGHT } from './glsl.js';
const WIND = /* glsl */`
vec3 sway(vec3 wp,vec3 base,vec3 vc){float w=length(uWind);vec2 wd=uWind.xz/max(w,.01);float ph=dot(base.xz,vec2(.071,.093));float g=.55+.45*sin(uTime*.55+ph*.7)+.25*sin(uTime*1.7+ph*2.1);
  float t=vc.b*vc.b*w*.055*g;wp.xz+=wd*t*4.;float f=vc.g*(.03+w*.011);wp+=vec3(sin(uTime*3.1+wp.x*.9+wp.y*.7),sin(uTime*2.6+wp.z*1.1)*.7,cos(uTime*2.9+wp.z*.8+wp.y*.5))*f;return wp;}`;
const VERT = (o) => COMMON + (o.wind ? WIND : '') + /* glsl */`
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
varying vec3 vP;varying vec3 vN;varying vec2 vUv;varying vec4 vC;varying vec3 vO;
#ifdef USE_VC
attribute vec4 aCol;
#endif
#ifdef USE_LAYER
attribute float aLayer;varying float vLay;
#endif
${o.vertPars || ''}
void main(){
  vUv=uv;vC=vec4(1.,0.,0.,1.);
  #ifdef USE_VC
  vC=aCol;
  #endif
  #ifdef USE_LAYER
  vLay=aLayer;
  #endif
  vec3 objectNormal=normal;
  #include <morphnormal_vertex>
  #include <skinbase_vertex>
  #include <skinnormal_vertex>
  vec3 transformed=position;
  #include <morphtarget_vertex>
  #include <skinning_vertex>
  vO=position;
  ${o.vertMod || ''}
  mat4 M=modelMatrix;
  #ifdef USE_INSTANCING
  M=modelMatrix*instanceMatrix;
  #endif
  vec4 w=M*vec4(transformed,1.);vN=normalize(mat3(M)*objectNormal);
  ${o.wind === true ? 'w.xyz=sway(w.xyz,M[3].xyz,vC.rgb);' : ''}
  ${o.vertWorld || ''}
  vP=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;
}`;
const FRAG = (o) => COMMON + SHADOWS + LIGHT + /* glsl */`
varying vec3 vP;varying vec3 vN;varying vec2 vUv;varying vec4 vC;varying vec3 vO;
uniform vec3 uColor;uniform vec4 uMat;/* rough, metal, normal strength, sss */uniform vec3 uSss;uniform vec3 uEmi;uniform float uClip;uniform float uFade;uniform vec4 uHark;uniform float uSnow;
#ifdef USE_MAPX
uniform sampler2D tMap;
#endif
#ifdef USE_NRMX
uniform sampler2D tNrm;
#endif
#ifdef USE_ORM
uniform sampler2D tOrm;
#endif
#ifdef USE_LAYER
precision highp sampler2DArray;varying float vLay;uniform sampler2DArray tLA;uniform sampler2DArray tLN;uniform sampler2DArray tLO;uniform float uNightWin;
#endif
${o.fragPars || ''}
vec3 bump(vec3 n,vec3 t,vec2 uv,float k){vec3 q0=dFdx(vP),q1=dFdy(vP);vec2 s0=dFdx(uv),s1=dFdy(uv);vec3 a=cross(q1,n),b=cross(n,q0);vec3 T=a*s0.x+b*s1.x,B=a*s0.y+b*s1.y;float d=max(dot(T,T),dot(B,B));float sc=d==0.?0.:inversesqrt(d);return normalize(T*(t.x*sc*k)+B*(t.y*sc*k)+n*t.z);}
void main(){
  if(vP.y<uClip)discard;
  if(uFade<1.&&ign(gl_FragCoord.xy)>uFade)discard;
  vec4 al=vec4(uColor,1.);float ao=1.,ro=uMat.x,me=uMat.y;
  #ifdef USE_MAPX
  al*=texture(tMap,vUv);
  #endif
  #ifdef USE_LAYER
  al*=texture(tLA,vec3(vUv,vLay));
  #endif
  #ifdef ALPHA_T
  #ifdef USE_MAPX
  {vec2 tz=vec2(textureSize(tMap,0));vec2 a=dFdx(vUv*tz),b=dFdy(vUv*tz);al.a*=1.+max(0.,.5*log2(max(dot(a,a),dot(b,b))+1e-6))*.22;}
  #endif
  if(al.a<ALPHA_T)discard;
  #endif
  vec3 n=normalize(vN);${o.noFlip ? '' : 'if(!gl_FrontFacing)n=-n;'}vec3 gn=n;
  #ifdef USE_ORM
  vec3 orm=texture(tOrm,vUv).rgb;ao*=orm.r;ro*=orm.g;me*=orm.b;
  #endif
  #ifdef USE_LAYER
  vec3 orm=texture(tLO,vec3(vUv,vLay)).rgb;ao*=orm.r;ro=orm.g;me=orm.b;{vec3 t=texture(tLN,vec3(vUv,vLay)).xyz*2.-1.;t.y=-t.y;n=bump(n,t,vUv,uMat.z);}
  #endif
  #ifdef USE_NRMX
  {vec3 t=texture(tNrm,vUv).xyz*2.-1.;
  #ifdef NRM_XY
  t.z=sqrt(max(0.,1.-dot(t.xy,t.xy)));
  #endif
  t.y=-t.y;
  #ifdef NRM_ROUGH
  ro*=texture(tNrm,vUv).b;
  #endif
  n=bump(n,t,vUv,uMat.z);}
  #endif
  #ifdef USE_VC
  ao*=vC.r;
  #endif
  Surf s;s.alb=al.rgb;s.n=n;s.rough=ro;s.metal=me;s.ao=ao;s.emi=uEmi;s.sss=uMat.w;s.sssCol=uSss;s.sheen=0.;
  ${o.fragMod || ''}
  #ifdef SNOWY
  float sk=uSnow*smoothstep(.35,.75,gn.y+(s.n.y-gn.y)*.4+(vn(vP.xz*2.3)-.5)*.35);s.alb=mix(s.alb,vec3(.80,.84,.90),sk);s.rough=mix(s.rough,.75,sk);
  s.alb*=1.-.32*uAir2.z*(1.-sk);s.rough=mix(s.rough,min(s.rough,.32),uAir2.z*.7*(1.-sk));
  #endif
  s.rough=clamp(s.rough,.06,1.);float sh=sunShadow(vP${o.shOff ? `+gn*sign(dot(gn,uSunDir))*${o.shOff.toFixed(2)}` : ''},gn);
  ${o.shadowMod || ''}
  vec3 c=shade(s,vP,sh);
  ${o.litMod || ''}
  if(uHark.w>0.){float hd=distance(vP,uHark.xyz);float rg=smoothstep(7.,0.,abs(hd-uHark.w));c+=vec3(.35,.75,1.)*rg*(.15+pow(1.-abs(dot(gn,normalize(uCam-vP))),2.)*2.)*exp(-uHark.w*.0016);${o.harkMod || ''}}
  gl_FragColor=vec4(applyAir(c,vP),${o.alpha || '1.'});
}`;
let ZERO = null;
export const windowGlow = { value: 0 };
/** Build a world material. Options mirror the shader's switches. */
export function surface(o = {}) {
  const d = {}; if (o.map) d.USE_MAPX = 1; if (o.normalMap) d.USE_NRMX = 1; if (o.nrmXY) d.NRM_XY = 1; if (o.nrmRough) { d.NRM_XY = 1; d.NRM_ROUGH = 1; } if (o.ormMap) d.USE_ORM = 1; if (o.vc) d.USE_VC = 1; if (o.layers) d.USE_LAYER = 1; if (o.alphaTest) d.ALPHA_T = o.alphaTest.toFixed(3); if (o.snow !== false) d.SNOWY = 1; if (surface.cheap) d.CHEAP_SHADOW = 1; Object.assign(d, o.defines);
  const u = { ...G, uColor: { value: o.color?.isColor ? o.color : new T.Color(...(o.color || [1, 1, 1])) }, uMat: { value: new T.Vector4(o.rough ?? 0.8, o.metal ?? 0, o.normalScale ?? 1, o.sss ?? 0) }, uSss: { value: new T.Color(...(o.sssCol || [0, 0, 0])) }, uEmi: { value: new T.Color(...(o.emissive || [0, 0, 0])) }, uClip: { value: -1e9 }, uFade: { value: 1 }, uSnow: { value: o.snowAmt ?? 0 }, tMap: { value: o.map || null }, tNrm: { value: o.normalMap || null }, tOrm: { value: o.ormMap || null }, uNightWin: windowGlow, ...(o.uniforms || {}) };
  if (o.layers) { u.tLA = { value: o.layers.a }; u.tLN = { value: o.layers.n }; u.tLO = { value: o.layers.o }; }
  const m = new T.ShaderMaterial({ uniforms: u, defines: d, vertexShader: VERT(o), fragmentShader: FRAG(o), side: o.side ?? T.FrontSide, transparent: !!o.transparent, depthWrite: o.depthWrite ?? !o.transparent });
  m.userData.o = o; m.userData.isSurface = true; return m;
}
export function depthOf(mat) {
  const o = mat.userData.o; const d = {}; if (o.map && o.alphaTest) { d.USE_MAPX = 1; d.ALPHA_T = o.alphaTest.toFixed(3); } if (o.vc) d.USE_VC = 1; if (o.layers) d.USE_LAYER = 1; Object.assign(d, o.defines);
  return new T.ShaderMaterial({ uniforms: mat.uniforms, defines: d, vertexShader: VERT(o), side: T.DoubleSide, colorWrite: false, fragmentShader: `varying vec2 vUv;varying vec3 vO;varying vec3 vP;varying vec4 vC;\n#ifdef USE_MAPX\nuniform sampler2D tMap;\n#endif\n${o.depthPars || ''}\nvoid main(){\n#ifdef USE_MAPX\nif(texture(tMap,vUv).a<ALPHA_T*.8)discard;\n#endif\n${o.depthMod || ''}\ngl_FragColor=vec4(1.);}` });
}
/** set up a mesh for all the passes: 0 main, 2 reflection; shadows through the caster list */
export function register(pipe, mesh, { cast = 3, reflect = true } = {}) { if (reflect) mesh.layers.enable(2); if (cast) pipe.addCaster(mesh, depthOf(mesh.material), cast); return mesh; }
export const setClip = (v) => { for (const m of surface.all) m.uniforms.uClip.value = v; };
surface.all = new Set();
