import * as T from 'three';
import { Pass, rt } from './pass.js';
import { LAKE } from './terrain.js';
import { clamp } from '../core/math.js';
const BRIGHT = 'varying vec2 vUv;uniform sampler2D t;uniform vec2 px;uniform float th;void main(){vec3 c=vec3(0.);for(int i=0;i<4;i++){vec2 o=vec2(i<2?-1.:1.,(i==0||i==2)?-1.:1.);vec3 s=min(texture(t,vUv+o*px).rgb,vec3(60.));if(!(s.r+s.g+s.b<1e6))s=vec3(0.);c+=s/(1.+max(s.r,max(s.g,s.b))*.15);}c*=.25;float l=max(c.r,max(c.g,c.b));c*=smoothstep(th*.6,th*1.8,l);gl_FragColor=vec4(c,1.);}';
const DOWN = 'varying vec2 vUv;uniform sampler2D t;uniform vec2 px;void main(){vec3 c=texture(t,vUv).rgb*.25;c+=(texture(t,vUv+px*vec2(-1.,-1.)).rgb+texture(t,vUv+px*vec2(1.,-1.)).rgb+texture(t,vUv+px*vec2(-1.,1.)).rgb+texture(t,vUv+px).rgb)*.1875;gl_FragColor=vec4(c,1.);}';
const UPS = 'varying vec2 vUv;uniform sampler2D t;uniform sampler2D b;uniform vec2 px;uniform float k;void main(){vec3 c=texture(t,vUv).rgb*4.;c+=2.*(texture(t,vUv+vec2(px.x,0.)).rgb+texture(t,vUv-vec2(px.x,0.)).rgb+texture(t,vUv+vec2(0.,px.y)).rgb+texture(t,vUv-vec2(0.,px.y)).rgb);c+=texture(t,vUv+px).rgb+texture(t,vUv-px).rgb+texture(t,vUv+vec2(px.x,-px.y)).rgb+texture(t,vUv+vec2(-px.x,px.y)).rgb;gl_FragColor=vec4(texture(b,vUv).rgb+c/16.*k,1.);}';
const FINAL = /* glsl */`varying vec2 vUv;uniform sampler2D t;uniform sampler2D bl;uniform float ex;uniform float time;uniform vec4 fx;/* speed, hurt, fade, letter */uniform vec3 tint;uniform vec2 sunP;uniform float sunK;uniform vec3 sunC;uniform float aspect;uniform vec4 fx2;/* hush, night, flash, desat */
  vec3 agx(vec3 c){c=mat3(.842479,.0423282,.0423756,.0784336,.878469,.0784336,.0792237,.0791661,.879142)*c;c=clamp(log2(max(c,1e-8)),-10.8,4.2);c=(c+10.8)/15.;vec3 x2=c*c,x4=x2*x2;c=15.5*x4*x2-40.14*x4*c+31.96*x4-6.868*x2*c+.4298*x2+.1191*c-.00232;c=pow(max(c,0.),vec3(1.16))*1.06;float l=dot(c,vec3(.2126,.7152,.0722));c=l+(c-l)*1.30;c=mat3(1.19688,-.0528969,-.0529716,-.0980209,1.1519,-.0980434,-.0990297,-.0989612,1.15107)*c;return clamp(c,0.,1.);}
  float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233))+time)*43758.5453);}
  void main(){vec2 u=vUv,d=u-.5;float r=dot(d*vec2(aspect,1.)*vec2(.62,1.),d*vec2(aspect,1.)*vec2(.62,1.));vec3 c;
    if(fx.x>.02){c=vec3(0.);float j=h(u*91.)*.5;vec2 q=d*fx.x*.026*smoothstep(.02,.35,r);for(int i=0;i<5;i++){vec2 o=q*(float(i)+j)*.5;c+=vec3(texture(t,u-o*1.06).r,texture(t,u-o).g,texture(t,u-o*.95).b);}c/=5.;}else c=texture(t,u).rgb;
    if(!(c.r+c.g+c.b<1e6))c=vec3(NANC);
    vec3 b=texture(bl,u).rgb;c+=b*.085;
    if(sunK>.01){vec3 s=vec3(0.);vec2 st=(sunP-u)*.085;vec2 q=u+st*h(u*37.);for(int i=0;i<8;i++){s+=texture(bl,q).rgb*(1.-float(i)*.11);q+=st;}c+=s*.012*sunK;}
    c*=ex;c=mix(c,vec3(dot(c,vec3(.25,.6,.15)))*vec3(.80,.94,1.08),fx2.x*.65);/* moonlight has no colour in it; lamplight does */{float q=dot(c,vec3(.25,.6,.15));c=mix(c,q*vec3(.70,.90,1.30),fx2.y*.50*(1.-smoothstep(.05,.50,q)));}c=agx(c*tint);c=pow(c,vec3(2.2));
    c*=1.-smoothstep(.10,.75,r)*(.42+fx2.x*.35+fx.y*.3);c=mix(c,c*vec3(1.25,.45,.40),fx.y*smoothstep(.03,.4,r));float g=dot(c,vec3(.3,.6,.1));c=mix(c,vec3(g),fx2.w);
    c=mix(c,vec3(1.),fx2.z);c*=fx.z;c=pow(max(c,0.),vec3(1./2.2));c+=(h(u*113.)-.5)*.014;
    if(fx.w>0.){float lb=.5*(1.-min(1.,aspect/2.39))*0.+fx.w*.105;c*=step(lb,u.y)*step(u.y,1.-lb);}
    gl_FragColor=vec4(c,dot(c,vec3(.3,.59,.11)));}`;
export const NAN = { c: '.0' };
const FXAA = /* glsl */`varying vec2 vUv;uniform sampler2D t;uniform vec2 px;uniform float sh;
  void main(){vec4 m=texture(t,vUv);float nw=texture(t,vUv+px*vec2(-.5,-.5)).a,ne=texture(t,vUv+px*vec2(.5,-.5)).a,sw=texture(t,vUv+px*vec2(-.5,.5)).a,se=texture(t,vUv+px*vec2(.5,.5)).a;float mn=min(m.a,min(min(nw,ne),min(sw,se))),mx=max(m.a,max(max(nw,ne),max(sw,se)));vec3 c=m.rgb;
    if(mx-mn>max(.035,mx*.11)){vec2 dir=vec2(-((nw+ne)-(sw+se)),(nw+sw)-(ne+se));float rd=max((nw+ne+sw+se)*.03125,.0078);float k=1./(min(abs(dir.x),abs(dir.y))+rd);dir=clamp(dir*k,-6.,6.)*px;vec3 a=.5*(texture(t,vUv+dir*(-1./6.)).rgb+texture(t,vUv+dir*(1./6.)).rgb);vec3 b=a*.5+.25*(texture(t,vUv-dir*.5).rgb+texture(t,vUv+dir*.5).rgb);float l=dot(b,vec3(.3,.59,.11));c=(l<mn||l>mx)?a:b;}
    vec3 bl=(texture(t,vUv+px*vec2(1.,0.)).rgb+texture(t,vUv-px*vec2(1.,0.)).rgb+texture(t,vUv+px*vec2(0.,1.)).rgb+texture(t,vUv-px*vec2(0.,1.)).rgb)*.25;c+=clamp(c-bl,-.12,.12)*sh;gl_FragColor=vec4(c,1.);}`;
export class Pipeline {
  constructor(canvas, G, q) {
    this.G = G; this.q = q; const r = (this.r = new T.WebGLRenderer({ canvas, antialias: false, alpha: false, depth: false, stencil: false, powerPreference: 'high-performance', preserveDrawingBuffer: !!q.keep }));
    r.outputColorSpace = T.LinearSRGBColorSpace; r.toneMapping = T.NoToneMapping; r.autoClear = false; r.info.autoReset = false; r.shadowMap.enabled = false; T.ColorManagement.enabled = false;
    this.scene = new T.Scene(); this.trans = new T.Scene(); this.casters = new Set(); this.scale = q.scale; this.fx = { speed: 0, hurt: 0, fade: 1, letter: 0, hush: 0, flash: 0, desat: 0 }; this.tint = new T.Vector3(1, 1, 1);
    const S = q.shadow; const mk = () => { const d = new T.DepthTexture(S, S, T.UnsignedIntType); d.compareFunction = T.LessEqualCompare; d.minFilter = d.magFilter = T.LinearFilter; const t = new T.WebGLRenderTarget(S, S, { depthTexture: d, depthBuffer: true, type: T.UnsignedByteType, format: T.RGBAFormat }); return t; };
    this.sh = [mk(), mk()]; G.uSh0.value = this.sh[0].depthTexture; G.uSh1.value = this.sh[1].depthTexture; this.shCam = [new T.OrthographicCamera(), new T.OrthographicCamera()]; this.shR = [34, 210]; this.focus = new T.Vector3();
    this.reflCam = new T.PerspectiveCamera(); this.vp = new T.Matrix4(); this.ivp = new T.Matrix4(); this.frame = 0;
    const P = (f, u) => new Pass(f, u); this.pB = P(BRIGHT, { t: { value: null }, px: { value: new T.Vector2() }, th: { value: 1 } }); this.pD = P(DOWN, { t: { value: null }, px: { value: new T.Vector2() } }); this.pU = P(UPS, { t: { value: null }, b: { value: null }, px: { value: new T.Vector2() }, k: { value: 0.9 } });
    this.pF = P(FINAL.replace('NANC', q.keep ? '9.,0.,9.' : '.02'), { t: { value: null }, bl: { value: null }, ex: { value: 1 }, time: { value: 0 }, fx: { value: new T.Vector4(0, 0, 1, 0) }, tint: { value: this.tint }, sunP: { value: new T.Vector2() }, sunK: { value: 0 }, sunC: { value: new T.Color() }, aspect: { value: 1 }, fx2: { value: new T.Vector4() } }); this.pA = P(FXAA, { t: { value: null }, px: { value: new T.Vector2() }, sh: { value: 0.35 } });
  }
  resize(w, h) {
    this.w = w; this.h = h; const d = Math.min(window.devicePixelRatio || 1, this.q.dpr); this.r.setPixelRatio(1); this.r.setSize(Math.round(w * d), Math.round(h * d), false); this.cw = Math.round(w * d); this.ch = Math.round(h * d); this.alloc();
  }
  alloc() {
    const w = Math.max(16, Math.round(this.cw * this.scale)), h = Math.max(16, Math.round(this.ch * this.scale)); this.iw = w; this.ih = h; for (const k of ['a', 'b', 'l']) this[k]?.dispose();
    const d = new T.DepthTexture(w, h, T.UnsignedIntType); d.minFilter = d.magFilter = T.NearestFilter; this.a = rt(w, h, { depthBuffer: true, depthTexture: d, samples: this.q.msaa }); this.b = rt(w, h, { depthBuffer: true, depthTexture: d }); this.l = rt(w, h, { type: T.UnsignedByteType });
    this.bl?.forEach((x) => x.dispose()); this.bl2?.forEach((x) => x.dispose()); this.bl = []; this.bl2 = []; let bw = w / 2, bh = h / 2; for (let i = 0; i < this.q.bloom; i++) { this.bl.push(rt(bw, bh)); this.bl2.push(rt(bw, bh)); bw /= 2; bh /= 2; }
    this.clouds?.resize(w, h); this.water?.resize(w, h); if (this.water) this.water.u.uRes.value.set(w, h);
  }
  /** keep the frame rate by trading resolution, a little at a time */
  adapt(ms, dt) { const q = this.q; if (q.minScale >= q.scale) return; this.ema = this.ema ? this.ema * 0.95 + ms * 0.05 : ms; this.adT = (this.adT || 0) + dt; if (this.adT < 1.5) return; const tgt = 1000 / 60; let s = this.scale; if (this.ema > tgt * 1.22) s = Math.max(q.minScale, s * 0.88); else if (this.ema < tgt * 1.06 && s < q.scale) s = Math.min(q.scale, s * 1.05); if (Math.abs(s - this.scale) > 0.02) { this.scale = s; this.alloc(); } this.adT = 0; }
  addCaster(m, depthMat, cascade = 3) { m.userData.depthMat = depthMat; m.userData.cascade = cascade; this.casters.add(m); }
  removeCaster(m) { this.casters.delete(m); }
  shadows() {
    const G = this.G, r = this.r, L = G.uSunDir.value; this.swap ??= []; const S = this.q.shadow; this.sc2 ??= new T.Scene(); 
    for (let c = 0; c < 2; c++) {
      if (c === 1 && this.frame % 3 !== 0 && this.frame > 4) continue; const R = this.shR[c], cam = this.shCam[c]; const f = this.focus; cam.left = -R; cam.right = R; cam.top = R; cam.bottom = -R; cam.near = 1; cam.far = R * 6; cam.position.copy(f).addScaledVector(L, R * 3); cam.up.set(0, 1, 0); if (L.y > 0.98) cam.up.set(0, 0, 1); cam.lookAt(f); cam.updateMatrixWorld(); // snap to texels so edges don't crawl
      const e = cam.matrixWorld.elements, tx = 2 * R / S, px = e[12] * e[0] + e[13] * e[1] + e[14] * e[2], py = e[12] * e[4] + e[13] * e[5] + e[14] * e[6]; const ox = Math.round(px / tx) * tx - px, oy = Math.round(py / tx) * tx - py; cam.position.x += e[0] * ox + e[4] * oy; cam.position.y += e[1] * ox + e[5] * oy; cam.position.z += e[2] * ox + e[6] * oy; cam.updateMatrixWorld(); cam.updateProjectionMatrix();
      r.setRenderTarget(this.sh[c]); r.clear(true, true, false); const on = []; for (const m of this.casters) { if (!(m.userData.cascade & (1 << c)) || !m.visible) continue; let p = m.parent, vis = true; while (p) { if (!p.visible) { vis = false; break; } p = p.parent; } if (!vis) continue; m.userData.mat0 = m.material; m.material = m.userData.depthMat; m.layers.enable(3); on.push(m); }
      cam.layers.set(3); r.render(this.scene, cam); for (const m of on) { m.material = m.userData.mat0; m.layers.disable(3); }
      const M = (c ? G.uShM1 : G.uShM0).value; M.set(0.5, 0, 0, 0.5, 0, 0.5, 0, 0.5, 0, 0, 0.5, 0.5 - 0.0009 * (c ? 1.6 : 1), 0, 0, 0, 1).multiply(cam.projectionMatrix).multiply(cam.matrixWorldInverse);
    }
    G.uShP.value.set(1 / S, 1 / S, 1, 0);
  }
  reflect(cam) {
    const W = this.water; if (!W) return; const r = this.r, y = cam.position.y - LAKE; const on = y > 0 && y < 700 && this.lakeSeen(cam); W.u.uReflOn.value = on ? 1 : 0; if (!on) return; if (y > 160 && this.frame % 2) return;
    const c = this.reflCam; c.fov = cam.fov; c.aspect = cam.aspect; c.near = cam.near; c.far = cam.far; const flip = this._flip ??= new T.Matrix4().set(1, 0, 0, 0, 0, -1, 0, 2 * LAKE, 0, 0, 1, 0, 0, 0, 0, 1);
    c.matrixAutoUpdate = false; c.matrixWorldAutoUpdate = false; c.matrixWorld.multiplyMatrices(flip, cam.matrixWorld); const s = this._s ??= new T.Matrix4().makeScale(1, -1, 1); c.matrixWorld.multiply(s); c.matrixWorldInverse.copy(c.matrixWorld).invert(); c.position.setFromMatrixPosition(c.matrixWorld); c.projectionMatrix.copy(cam.projectionMatrix); // the picture comes out upside down: flip it in projection
    const p = c.projectionMatrix.elements; p[1] *= -1; p[5] *= -1; p[9] *= -1; p[13] *= -1; c.projectionMatrixInverse.copy(c.projectionMatrix).invert();
    const G = this.G, sv = this._sv ??= new T.Vector3(); sv.copy(G.uCam.value); G.uCam.value.copy(c.position); this.onReflect?.(c, true); r.setRenderTarget(W.refl); r.setClearColor(0, 0); r.clear(true, true, false); c.layers.set(2); const gl = r.getContext(); this.scene.matrixWorldAutoUpdate = false; gl.frontFace(gl.CCW); r.render(this.scene, c); this.scene.matrixWorldAutoUpdate = true; this.onReflect?.(c, false); G.uCam.value.copy(sv);
  }
  lakeSeen(cam) { const p = cam.position; if (Math.hypot(p.x, p.z - 350) < 1500) return true; const e = cam.matrixWorld.elements; return -e[8] * (0 - p.x) - e[10] * (350 - p.z) > 0; }
  render(cam, sky, time) {
    const r = this.r, G = this.G; this.frame++; r.info.reset(); cam.updateMatrixWorld(); G.uCam.value.copy(cam.position); this.vp.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse); this.ivp.copy(this.vp).invert();
    this.scene.updateMatrixWorld(); sky.render(r); this.terrain?.shadowStep(r); this.shadows(); this.terrain?.select(cam, this.terrain.mesh, 1); this.reflect(cam);
    sky.domeU.uInvVP.value.copy(this.ivp); cam.layers.set(0); r.setRenderTarget(this.a); r.setClearColor(0, 1); r.clear(true, true, false); r.render(this.scene, cam); 
    let out = this.a; if (this.clouds && this.cloudsOn !== false) { this.clouds.render(r, this.a.texture, this.b, this.a.depthTexture, this.ivp, this.vp, sky); out = this.b; } else { this._cp ??= new Pass('varying vec2 vUv;uniform sampler2D t;void main(){gl_FragColor=texture(t,vUv);}', { t: { value: null } }); this._cp.u.t.value = this.a.texture; this._cp.render(r, this.b); out = this.b; }
    if (this.trans.children.length) { this.trans.updateMatrixWorld(); r.setRenderTarget(out); r.render(this.trans, cam); }
    // light spill
    const B = this.bl, B2 = this.bl2, n = B.length, ex = sky.exposure; this.pB.u.t.value = out.texture; this.pB.u.px.value.set(0.5 / this.iw, 0.5 / this.ih); this.pB.u.th.value = 1.1 / ex; this.pB.render(r, B[0]); for (let i = 1; i < n; i++) { this.pD.u.t.value = B[i - 1].texture; this.pD.u.px.value.set(1 / B[i - 1].width, 1 / B[i - 1].height); this.pD.render(r, B[i]); }
    let up = B[n - 1]; for (let i = n - 2; i >= 0; i--) { this.pU.u.t.value = up.texture; this.pU.u.b.value = B[i].texture; this.pU.u.px.value.set(1 / up.width, 1 / up.height); this.pU.render(r, B2[i]); up = B2[i]; }
    const F = this.pF.u, X = this.fx; F.t.value = out.texture; F.bl.value = up.texture; F.ex.value = ex * (this.exMul ?? 1); F.time.value = (time * 7.13) % 10; F.fx.value.set(X.speed, X.hurt, X.fade, X.letter); F.fx2.value.set(X.hush, sky.night, X.flash, X.desat); F.aspect.value = this.cw / this.ch;
    const sp = this._sp ??= new T.Vector4(); sp.set(cam.position.x + G.uSunDir.value.x * 1e4, cam.position.y + G.uSunDir.value.y * 1e4, cam.position.z + G.uSunDir.value.z * 1e4, 1).applyMatrix4(this.vp); const vis = sp.w > 0 ? clamp(1.6 - Math.max(Math.abs(sp.x / sp.w), Math.abs(sp.y / sp.w))) : 0; F.sunP.value.set(sp.x / sp.w * 0.5 + 0.5, sp.y / sp.w * 0.5 + 0.5); F.sunK.value = vis * (sky.isSun ? 1 : 0.4) * (1 - sky.over);
    this.pF.render(r, this.l); this.pA.u.t.value = this.l.texture; this.pA.u.px.value.set(1 / this.iw, 1 / this.ih); this.pA.render(r, null);
  }
}
