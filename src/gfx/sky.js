import * as T from 'three';
import { clamp, damp, lerp, smooth, V } from '../core/math.js';
import { Pass, rt } from './pass.js';
import { COMMON } from './glsl.js';
// ---- a small physical atmosphere, evaluated on the GPU for the picture and on the CPU for the light it casts
const RE = 6360e3, RA = 6420e3, HR = 8000, HM = 1300;
const BR = [5.8e-6, 13.5e-6, 33.1e-6], BO = [0.65e-6, 1.88e-6, 0.085e-6];
export const HOLLOW = V(0, Math.sin(0.62), -Math.cos(0.62)).normalize(); export const HOLLOW_R = 0.150;
const GL_ATM = /* glsl */`
const float RE=6360e3,RA=6420e3,HR=8000.,HM=1300.;const vec3 BR=vec3(5.8e-6,13.5e-6,33.1e-6),BO=vec3(.65e-6,1.88e-6,.085e-6);
float chap(float X,float h,float c){float k=sqrt(X+h);return c>=0.?k/(k*c+1.)*exp(-h):0.;}
vec3 trans(float alt,float mu,float bm){ /* sun transmittance from altitude */
  float t=max(mu,-.05);float ar=1./(max(t,0.)+.15*pow(93.885-degrees(acos(clamp(t,-1.,.9999))),-1.253));float am=1./(max(t,0.)+.0548*pow(92.65-degrees(acos(clamp(t,-1.,.9999)))+.6,-1.452));
  ar=min(ar,60.);am=min(am,90.);return exp(-max(0.,-.05-mu)*24.)*exp(-(BR*HR*exp(-alt/HR)*ar+BO*9000.*exp(-alt/20000.)*ar+vec3(bm*HM*exp(-alt/HM)*am)));}
`;
const chN = (deg, a, b, c) => Math.pow(a - deg, b) * c;
function trans(alt, mu, bm, out) {
  const t = Math.max(mu, -0.05), dk = Math.exp(-Math.max(0, -0.05 - mu) * 24), dg = Math.acos(clamp(t, -1, 0.9999)) * 57.29578;
  const ar = Math.min(60, 1 / (Math.max(t, 0) + chN(dg, 93.885, -1.253, 0.15))), am = Math.min(90, 1 / (Math.max(t, 0) + chN(dg, 93.25, -1.452, 0.0548)));
  for (let i = 0; i < 3; i++) out[i] = dk * Math.exp(-(BR[i] * HR * Math.exp(-alt / HR) * ar + BO[i] * 9000 * Math.exp(-alt / 20000) * ar + bm * HM * Math.exp(-alt / HM) * am));
  return out;
}
const _t = [0, 0, 0];
function scatterCPU(dy, dSun, sunY, bm, out) { // direction elevation, dot with sun
  const mu = dSun, g = 0.76, pr = 0.0596831 * (1 + mu * mu), pm = 0.1193662 * (1 - g * g) * (1 + mu * mu) / ((2 + g * g) * Math.pow(1 + g * g - 2 * g * mu, 1.5));
  const r0 = RE + 400, b = r0 * dy, L = -b + Math.sqrt(Math.max(0, b * b - r0 * r0 + RA * RA)); let odR = 0, odM = 0, odO = 0; out[0] = out[1] = out[2] = 0; const N = 14; let pt = 0;
  for (let i = 0; i < N; i++) {
    const t = Math.pow((i + 1) / N, 2) * Math.min(L, 4e5), ds = t - pt, tm = (t + pt) / 2; pt = t; const alt = Math.sqrt(r0 * r0 + tm * tm + 2 * r0 * tm * dy) - RE; const eR = Math.exp(-alt / HR), eM = Math.exp(-alt / HM), eO = Math.exp(-alt / 20000);
    odR += eR * ds; odM += eM * ds; odO += eO * ds; trans(alt, sunY, bm, _t);
    for (let k = 0; k < 3; k++) { const tr = Math.exp(-(BR[k] * odR + BO[k] * odO + bm * odM)); out[k] += tr * ds * (_t[k] * (BR[k] * eR * pr + bm * eM * pm) + _t[k] * (BR[k] * eR + bm * eM) * 0.045); }
  }
  return out;
}
const LUT_FS = COMMON + GL_ATM + /* glsl */`
varying vec2 vUv;uniform vec3 uTrueSun;uniform float uBm;uniform float uSunI;uniform vec3 uNight;uniform float uOver;uniform sampler2D uCloudMap;uniform vec4 uCloud;uniform vec4 uCloudOff;uniform vec3 uCloudLit;uniform vec3 uCloudAmb;
void main(){
  float e=(vUv.y*2.-1.);e=sign(e)*e*e*PI*.5;float a=(vUv.x-.5)*2.*PI;vec3 d=vec3(cos(a)*cos(e),sin(e),sin(a)*cos(e));
  float dy=max(d.y,-.02);vec3 dd=normalize(vec3(d.x,dy,d.z));float mu=dot(dd,uTrueSun),g=.76;
  float pr=.0596831*(1.+mu*mu),pm=.1193662*(1.-g*g)*(1.+mu*mu)/((2.+g*g)*pow(1.+g*g-2.*g*mu,1.5));
  float r0=RE+400.+max(uCam.y,0.);float b=r0*dy;float L=min(-b+sqrt(max(0.,b*b-r0*r0+RA*RA)),4e5);vec3 od=vec3(0.),c=vec3(0.);float pt=0.;
  for(int i=0;i<14;i++){float t=pow(float(i+1)/14.,2.)*L,ds=t-pt,tm=(t+pt)*.5;pt=t;float alt=sqrt(r0*r0+tm*tm+2.*r0*tm*dy)-RE;vec3 ex=exp(-vec3(alt/HR,alt/HM,alt/20000.));od+=ex*ds;
    vec3 sT=trans(alt,uTrueSun.y,uBm);vec3 tr=exp(-(BR*od.x+BO*od.z+uBm*od.y));c+=tr*ds*sT*(BR*ex.x*(pr+.045)+uBm*ex.y*(pm+.045));}
  c*=uSunI;
  float up=sat(dy);c+=uNight*(mix(1.5,.55,sqrt(up)));
  float lum=dot(c,vec3(.25,.6,.15));vec3 grey=vec3(.92,.97,1.05)*mix(lum,dot(uAmbUp,vec3(.33))*1.1,.6)*(.75+.35*up);
  c=mix(c,grey,uOver);
  if(d.y>.02){vec2 q=(uCam.xz+d.xz/d.y*(uCloud.y+150.-uCam.y))*uCloud.w+uCloudOff.xy;float m=textureLod(uCloudMap,q,1.5).r;float al=smoothstep(1.-uCloud.x,1.-uCloud.x+.3,m)*smoothstep(.02,.16,d.y)*step(uCam.y,uCloud.y)*(1.-uOver*.6);c=mix(c,uCloudAmb+uCloudLit*(.35+pm*2.),al*.85);}
  c*=1.+uFlash*1.5;
  if(d.y<0.)c=mix(c,mix(c,uMistCol,.6),sat(-d.y*3.));
  gl_FragColor=vec4(max(c,0.),1.);}`;
const DOME_FS = COMMON + /* glsl */`
varying vec2 vUv;uniform mat4 uInvVP;uniform vec3 uTrueSun;uniform vec3 uDisc;uniform float uNightK;uniform vec3 uHol;uniform float uRind[7];uniform float uAwake;uniform float uAur;
mat2 r2(float a){float s=sin(a),c=cos(a);return mat2(c,-s,s,c);}
float stars(vec3 d){vec3 a=abs(d);vec2 q;float f;if(a.x>a.y&&a.x>a.z){q=d.yz/d.x;f=1.+sign(d.x);}else if(a.y>a.z){q=d.xz/d.y;f=3.+sign(d.y);}else{q=d.xy/d.z;f=7.+sign(d.z);}
  float s=0.;for(int k=0;k<2;k++){float sc=k==0?90.:170.;vec2 g=q*sc,i=floor(g);vec2 h=h22(i+f*37.+float(k)*91.);float b=h12(i*1.7+f);vec2 w=fract(g)-.2-.6*h;float r=length(w);float tw=.75+.25*sin(uTime*(2.+5.*h.x)+h.y*40.);s+=step(.80,b)*pow((b-.80)*5.,4.)*smoothstep(.16,.0,r)*tw*(k==0?1.6:.8);}return s;}
void main(){
  vec4 w=uInvVP*vec4(vUv*2.-1.,1.,1.);vec3 d=normalize(w.xyz/w.w-uCam);vec3 c=skyAt(d,0.);
  float hor=smoothstep(-.01,.12,d.y);
  /* the Hollow */
  float ca=dot(d,uHol);float ang=acos(clamp(ca,-1.,1.));float R=${HOLLOW_R.toFixed(3)};vec3 hx=normalize(cross(vec3(0,1,0),uHol)),hy=cross(uHol,hx);vec2 hp=vec2(dot(d,hx),dot(d,hy));float th=atan(hp.x,hp.y);
  float jag=vn(vec2(th*9.,1.))*.5+vn(vec2(th*23.,7.))*.3+vn(vec2(th*61.,3.))*.2;float jin=R*(.90+.075*jag);
  float inside=smoothstep(R*1.003,R*.997,ang);float hole=smoothstep(jin+.0012,jin-.0012,ang);
  vec3 st=vec3(0.);
  if(uNightK>.01){float s=stars(d);vec3 mw=vec3(.10,.12,.20)*pow(sat(1.-abs(dot(d,normalize(vec3(.5,.35,.8))))*2.6),2.)*(.4+fbm2(d.xz*7.+d.y*5.)*1.4)*.12;st=(vec3(.75,.85,1.)*s*1.1+mw)*hor*uNightK*(1.-inside);}
  c+=st;
  if(uAur>.01&&d.y>.05){vec3 au=vec3(0.);for(int i=0;i<10;i++){float h=(1.+float(i)*.10+ign(gl_FragCoord.xy)*.1);vec2 p=d.xz/(d.y+.12)*h;float n=vn(p*1.3+vec2(uTime*.02,0.)+vn(p*.7-uTime*.015)*2.);float band=pow(sat(1.-abs(n-.5)*7.),2.5);float f=float(i)/9.;au+=band*mix(vec3(.10,.75,.42),vec3(.42,.16,.72),f)*exp(-f*1.6)*(.5+.5*vn(p*9.));}c+=au*.022*uAur*smoothstep(.05,.3,d.y)*smoothstep(.2,-.5,d.z)*(1.-hole);}
  float nightHole=mix(.80,.02,uNightK);c*=mix(1.,nightHole,hole);
  if(inside>0.){float seg=fract(th/(2.*PI)+.5)*7.;int si=int(floor(seg));float edge=min(fract(seg),1.-fract(seg));float lit=0.;for(int i=0;i<7;i++)if(i==si)lit=uRind[i];
    float body=inside*(1.-hole);float cr=.65+.5*vn(vec2(th*40.,ang*300.))-.35*smoothstep(.02,.0,edge);
    vec3 cold=vec3(.50,.58,.70)*.55,warm=vec3(1.25,1.0,.66)*3.2;vec3 rc=mix(cold,warm,lit)*cr;c=mix(c,c*.55+rc*mix(.30,1.,uNightK),body);
    float deep=hole*(.5+.5*sin(uTime*.13))*uAwake;c+=vec3(.55,.45,.9)*deep*.05*smoothstep(jin,0.,ang);}
  float glow=exp(-abs(ang-R)*26.);float totl=0.;for(int i=0;i<7;i++)totl+=uRind[i];c+=mix(vec3(.10,.13,.2),vec3(.5,.4,.27),totl/7.)*glow*(.08+.16*totl/7.)*uNightK*(1.-hole*.8);
  float sd=dot(d,uTrueSun);c+=uDisc*(smoothstep(.99988,.99994,sd)*60.+pow(sat(sd),900.)*.8+pow(sat(sd),60.)*.03)*smoothstep(-.02,.01,d.y);
  c*=1.+uFlash*.6;
  gl_FragColor=vec4(c,1.);gl_FragDepth=1.;}`;
export class Sky {
  constructor(G) {
    this.G = G; this.hour = 7.2; this.rind = new Array(7).fill(0); this.awake = 0;
    this.sun = V(0, 1, 0); this.light = V(0, 1, 0); this.day = 1; this.night = 0;
    this.lut = rt(192, 128, { generateMipmaps: true, minFilter: T.LinearMipmapLinearFilter, wrapS: T.RepeatWrapping });
    G.uSkyTex.value = this.lut.texture;
    this.uLut = { ...G, uTrueSun: { value: this.sun }, uBm: { value: 4e-6 }, uSunI: { value: 20 }, uNight: { value: new T.Color() }, uOver: { value: 0 }, uCloudLit: { value: new T.Color() }, uCloudAmb: { value: new T.Color() } };
    // the LUT must not read itself
    this.uLut.uSkyTex = { value: null };
    this.lutPass = new Pass(LUT_FS, this.uLut);
    this.domeU = { ...G, uInvVP: { value: new T.Matrix4() }, uTrueSun: { value: this.sun }, uDisc: { value: new T.Color() }, uNightK: { value: 0 }, uHol: { value: HOLLOW }, uRind: { value: this.rind }, uAwake: { value: 0 }, uAur: { value: 0 } };
    this.dome = new Pass(DOME_FS, this.domeU, { mat: { depthTest: true, depthFunc: T.LessEqualDepth } }); this.dome.mesh.renderOrder = 50;
    this._a = [0, 0, 0]; this._b = [0, 0, 0]; this._c = [0, 0, 0]; this.acc = 9; this.exposure = 1; this.hollowLight = 0;
  }
  sunAt(h, out) { const a = (h - 6) / 12 * Math.PI; return out.set(Math.cos(a), Math.sin(a) * 0.76, Math.sin(a) * 0.62 + 0.06).normalize(); }
  update(dt, w, cam) {
    const G = this.G, s = this.sunAt(this.hour, this.sun), el = s.y; const day = smooth(-0.10, 0.12, el), night = smooth(0.03, -0.16, el); this.day = day; this.night = night;
    const bm = 3.2e-6 + w.haze * 9e-6 + w.rain * 9e-6, SI = 21; const over = clamp(w.over); this.over = over;
    trans(500, el, bm, this._a); const st = this._a, vis = smooth(-0.045, 0.02, el);
    const dim = 1 - over * 0.88; const rl = this.rind.reduce((a, b) => a + b, 0) / 7; this.hollowLight = rl;
    const useSun = el > -0.045; this.isSun = useSun;
    if (useSun) { G.uSunDir.value.copy(s); if (G.uSunDir.value.y < 0.02) { G.uSunDir.value.y = 0.02; G.uSunDir.value.normalize(); } G.uSunCol.value.setRGB(st[0] * SI * vis * dim, st[1] * SI * vis * dim * 0.97, st[2] * SI * vis * dim * 0.92); }
    else { const k = smooth(-0.05, -0.17, el) * (0.34 + 0.75 * rl) * (1 - over * 0.8); G.uSunDir.value.copy(HOLLOW); G.uSunCol.value.setRGB(0.50 * k, 0.66 * k, 1.0 * k).lerp(new T.Color(0.95 * k, 0.86 * k, 0.72 * k), rl * 0.5); }
    // ambient from three sky directions
    const a = this._a, b = this._b, c = this._c; scatterCPU(0.95, s.y * 0.95, el, bm, b); scatterCPU(0.16, s.y * 0.16, el, bm, c); scatterCPU(0.12, s.y * 0.12 + 0.75 * Math.sqrt(Math.max(0, 1 - el * el)), el, bm, a);
    const n0 = 0.020 + 0.022 * rl, nr = n0 * 0.50, ng = n0 * 0.72, nb = n0 * 1.18, nk = night;
    const mixo = (col, i, x) => { const lum = (col[0] * 0.25 + col[1] * 0.6 + col[2] * 0.15) * SI; return lerp(col[i] * SI, lum * [0.9, 0.96, 1.06][i], over) * x; };
    G.uAmbUp.value.setRGB(mixo(b, 0, 3.0) + nr * nk * 3, mixo(b, 1, 2.8) + ng * nk * 3, mixo(b, 2, 2.35) + nb * nk * 3);
    G.uAmbHor.value.setRGB(mixo(c, 0, 1.35) + mixo(a, 0, 0.55) + nr * nk * 2.4, mixo(c, 1, 1.35) + mixo(a, 1, 0.55) + ng * nk * 2.4, mixo(c, 2, 1.25) + mixo(a, 2, 0.5) + nb * nk * 2.4);
    if (over > 0) { const m = 1 - over * 0.45; G.uAmbUp.value.multiplyScalar(m); G.uAmbHor.value.multiplyScalar(m); }
    const sc = G.uSunCol.value, up = G.uAmbUp.value; const gy = Math.max(0.05, G.uSunDir.value.y);
    G.uAmbDn.value.setRGB((sc.r * gy * 0.32 + up.r) * 0.13, (sc.g * gy * 0.32 + up.g) * 0.12, (sc.b * gy * 0.32 + up.b) * 0.085);
    G.uAir.value.set(w.airDensity ?? (3.2e-5 + w.haze * 2.6e-4 + w.rain * 2.6e-4 + over * 4e-5), 1 / (900 + 900 * over), w.mist, w.mistTop); G.uAir2.value.set(w.mistFall, w.hush, w.wet, w.snowLine);
    const mc = G.uMistCol.value, h = G.uAmbHor.value; mc.setRGB(h.r * 0.42 + up.r * 0.22 + sc.r * 0.035, h.g * 0.42 + up.g * 0.22 + sc.g * 0.035, h.b * 0.42 + up.b * 0.22 + sc.b * 0.034);
    if (w.hush > 0.01) mc.lerp(new T.Color(mc.g * 0.52, mc.g * 0.66, mc.g * 0.78), w.hush * 0.6);
    const L = this.uLut; L.uBm.value = bm; L.uSunI.value = SI; L.uOver.value = over; L.uNight.value.setRGB(nr * nk, ng * nk, nb * nk);
    const ck = 0.055 * (1 - over * 0.35); L.uCloudLit.value.setRGB(sc.r * ck, sc.g * ck, sc.b * ck); L.uCloudAmb.value.copy(up).multiplyScalar(0.30).add(new T.Color(h.r * 0.12, h.g * 0.12, h.b * 0.12));
    const D = this.domeU; D.uDisc.value.setRGB(st[0] * SI * 0.6 * vis * (1 - over), st[1] * SI * 0.6 * vis * (1 - over), st[2] * SI * 0.5 * vis * (1 - over)); D.uNightK.value = night * (1 - over * 0.85); D.uAwake.value = this.awake; D.uAur.value = night * (1 - over) * (w.aurora || 0);
    // the eye opens in the dark
    const lum = up.g * 0.5 + h.g * 0.35 + sc.g * gy * 0.10; this.exposure = clamp(0.80 / Math.pow(lum + 0.012, 0.72), 0.25, 7.5) * lerp(1, 0.80, night);
    /* and narrows again when fire fills it */ this.gl = damp(this.gl || 0, this.glare || 0, (this.glare || 0) > (this.gl || 0) ? 10 : 2, dt || 0); this.glare = 0; this.exposure /= 1 + this.gl * night;
  }
  render(r) { this.lutPass.render(r, this.lut); }
}
