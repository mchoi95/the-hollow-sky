import * as T from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { clone as cloneSkinned } from 'three/addons/utils/SkeletonUtils.js';
import { surface, register } from '../gfx/surface.js';
import { loadTex } from '../gfx/layers.js';
import { clamp, damp, lerp, smooth, spring, TAU, wrapPi } from '../core/math.js';
export const gltf = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
const D2R = Math.PI / 180, _e = new T.Euler(), _q = new T.Quaternion(), _q2 = new T.Quaternion(), _a = new T.Vector3(), _b = new T.Vector3(), _c = new T.Vector3(), _d = new T.Vector3(), _m = new T.Matrix4(), _m2 = new T.Matrix4();
export const SEAT = new T.Vector3(0, 3.52, 1.98);
/** packed files store positions as small integers with the scale hidden in the bind matrices; undo that so shaders can think in metres */
export function dequant(scene) { // several meshes may hang on one skeleton, and faces carry their expressions packed the same way
  const done = new Map(), v = new T.Vector3(); scene.updateMatrixWorld(true); scene.traverse((o) => { if (!o.isSkinnedMesh) return; const p = o.geometry.getAttribute('position'); if (p.array instanceof Float32Array) return; const sk = o.skeleton; let D = done.get(sk); if (!D) { D = new T.Matrix4().multiplyMatrices(sk.bones[0].matrixWorld, sk.boneInverses[0]); /* at rest bone*inverse = the packing transform */ done.set(sk, D); const iv = D.clone().invert(); sk.boneInverses = sk.boneInverses.map((m) => m.clone().multiply(iv)); }
    const un = (q, L) => { const n = q.count, a = new Float32Array(n * 3), e = D.elements; for (let i = 0; i < n; i++) { v.fromBufferAttribute(q, i); if (L) v.set(v.x * e[0] + v.y * e[4] + v.z * e[8], v.x * e[1] + v.y * e[5] + v.z * e[9], v.x * e[2] + v.y * e[6] + v.z * e[10]); else v.applyMatrix4(D); a[i * 3] = v.x; a[i * 3 + 1] = v.y; a[i * 3 + 2] = v.z; } return new T.BufferAttribute(a, 3); };
    o.geometry.setAttribute('position', un(p)); const M = o.geometry.morphAttributes; if (M.position) M.position = M.position.map((q) => (q.array instanceof Float32Array ? q : un(q, 1))); o.geometry.computeBoundingSphere(); });
}
let SRC = null;
export async function loadDragon(q) {
  if (SRC) return SRC; const A = 'assets/dragon/', s = q.tex; const [g, sa, sn, wa, wn] = await Promise.all([gltf.loadAsync(A + 'dragon.glb'), loadTex(A + 'skin_a.webp', { gamma: true, scale: s }), loadTex(A + 'skin_n.webp', { scale: s }), loadTex(A + 'wing_a.webp', { gamma: true }), loadTex(A + 'wing_n.webp')]);
  dequant(g.scene); g.scene.traverse((o) => { if (o.isMesh) { const c = o.geometry.getAttribute('color'); if (c) { o.geometry.setAttribute('aCol', c); o.geometry.deleteAttribute('color'); } } });
  return (SRC = { scene: g.scene, sa, sn, wa, wn });
}
// ---- what the hide, the wings and the eyes are made of
const SKIN_PARS = 'uniform vec4 uWreck;/* moth holes, dissolve, pale glow, _ */uniform vec4 uHide;/* hue-mix rgb, amount */uniform vec4 uLive;/* throat fire, breath, wet, wound */uniform float uGlow;';
const matsFor = (S, L) => ({
  skin: surface({ map: S.sa, normalMap: S.sn, nrmRough: true, vc: true, snow: false, normalScale: 1.15, sheen: 1, uniforms: L, vertPars: SKIN_PARS, vertMod: 'transformed+=objectNormal*uLive.y*.075*exp(-pow((position.z-.75)/1.25,2.))*smoothstep(3.3,2.2,position.y);',
    fragPars: SKIN_PARS + 'uniform vec3 uEyeC;', fragMod: /* glsl */`float part=floor(vC.g*16.+.5);{vec3 e=vec3(abs(vO.x),vO.yz)-uEyeC;float d=length(e)/.098;if(d<2.2){float al2=dot(e,vec3(.86,.10,.50))/.098;float rd=sqrt(max(0.,d*d-al2*al2));if(d<1.035||(al2>0.&&rd<.93&&d>1.13))discard;}}float gum=smoothstep(.28,.42,al.r-al.g)*step(4.6,vO.z);s.alb*=s.alb;s.alb=mix(s.alb,vec3(.055,.010,.010)*(.7+al.r),gum);s.rough=mix(s.rough,.22,gum);float hideK=uHide.a*step(part,1.5);float lm=dot(s.alb,vec3(.3,.6,.1));s.alb=mix(s.alb,uHide.rgb*(lm*2.6+.02),hideK);
      float bl=smoothstep(.10,.45,s.alb.b-s.alb.r+.12);s.alb*=1.-.35*uLive.z;s.rough=mix(s.rough,s.rough*.45,uLive.z);
      s.alb=mix(s.alb,vec3(.10,.008,.006)*(.5+s.alb),uLive.w*smoothstep(.62,.80,vn3(vO*1.9+3.)));
      /* fire behind the scales of the breast and throat */
      float th=exp(-pow((vO.z-3.2)/1.9,2.))*smoothstep(.35,-.5,vO.y-(2.55+max(vO.z-1.2,0.)*.62))*step(part,1.5);float seam=smoothstep(.62,.30,al.r*1.3+al.g*.6)*.75+.25;s.emi+=vec3(7.,1.5,.16)*uLive.x*uLive.x*th*seam*(.75+.25*sin(uTime*23.+vO.z*4.));
      s.sheen=.25;if(uWreck.y>0.){float dn=vn3(vO*1.7)*.6+vn3(vO*6.1)*.4;if(dn<uWreck.y)discard;s.emi+=vec3(.55,.75,1.)*smoothstep(uWreck.y+.09,uWreck.y,dn)*2.5;}s.emi+=vec3(.30,.42,.55)*uWreck.z*pow(1.-abs(dot(n,normalize(uCam-vP))),3.);` }),
  wing: surface({ map: S.wa, normalMap: S.wn, nrmXY: true, vc: true, snow: false, alphaTest: 0.5, side: T.DoubleSide, rough: 0.52, normalScale: 1.3, shOff: 0.28, uniforms: L, vertPars: SKIN_PARS + 'uniform vec4 uAirW;/* billow, flutter, phase, speed */',
    vertMod: 'float mb=aCol.b;float edge=aCol.g;transformed+=objectNormal*(mb*uAirW.x+mb*uAirW.y*(sin(position.x*3.1+position.z*2.3-uAirW.z)*.55+sin(position.x*7.3-position.z*4.1-uAirW.z*1.9)*.25)*(.3+edge));',
    fragPars: SKIN_PARS, fragMod: /* glsl */`if(uWreck.x>0.){float mo=vn(vO.xz*2.1+3.)*.55+vn(vO.xz*6.3)*.3+vn(vO.xz*17.)*.15;if(mo<uWreck.x*.62)discard;if(uWreck.y>0.&&mo<uWreck.y*1.05)discard;}s.alb*=s.alb;float thin=texture(tNrm,vUv).b;float lm=dot(s.alb,vec3(.4,.5,.1));s.alb=mix(s.alb,mix(uHide.rgb*(lm*2.6+.01),s.alb,thin*.35),uHide.a);s.alb*=1.-.3*uLive.z;s.rough=mix(s.rough,.2,uLive.z);
      s.ao=mix(1.,vC.r,.6);s.sheen=.3;s.sss=.5*thin;vec3 tr=mix(vec3(1.35,.36,.10),uHide.rgb*4.+vec3(.25,.12,.08),uHide.a);s.sssCol=tr*thin*(.35+s.alb*4.);`,
    litMod: /* glsl */`{float tl=sat(-dot(gn,uSunDir));c+=s.sssCol*uSunCol*sh*(tl*.16+pow(sat(dot(-normalize(uCam-vP),uSunDir)),6.)*.22)*(.35+.65*al.a);}` }),
  tack: surface({ vc: true, snow: false, rough: 0.7, uniforms: L, fragMod: 'vec3 k=vC.rgb;s.alb=k*k*(.75+.5*vn3(vO*42.));s.ao=1.;float mt=smoothstep(.10,.02,abs(k.r-k.g*1.12))*step(.42,k.g);s.metal=mt*.9;s.rough=mix(.72+.2*vn3(vO*17.),.34,mt);' }),
  eyes: surface({ vc: true, snow: false, rough: 0.08, uniforms: L, fragPars: SKIN_PARS + 'uniform vec4 uEye;/* pupil, lid glow, hue, _ */uniform vec3 uEyeC;', fragMod: /* glsl */`
      vec3 e=normalize(vec3(abs(vO.x),vO.y,vO.z)-uEyeC);vec3 ax=normalize(vec3(.86,.10,.50));vec3 rx=normalize(cross(vec3(0,1,0),ax)),ry=cross(ax,rx);vec2 q=vec2(dot(e,rx),dot(e,ry));float r=length(q);float an=atan(q.y,q.x);
      float iris=smoothstep(.80,.74,r);float pw=mix(.05,.36,uEye.x)*sqrt(max(0.,1.-pow(q.y/.62,2.)));float pup=smoothstep(pw+.035,pw,abs(q.x))*step(abs(q.y),.64);
      float fib=vn(vec2(an*14.,r*5.))*.6+vn(vec2(an*37.,r*9.))*.4;vec3 gold=mix(vec3(.95,.42,.05),vec3(1.,.80,.22),smoothstep(.15,.6,r+fib*.25));gold=mix(gold,gold.brg,uEye.z);
      vec3 ic=gold*(.35+.95*fib)*smoothstep(.82,.60,r+.0)*(.45+.55*smoothstep(pw,pw+.25,abs(q.x)));vec3 scl=vec3(.13,.075,.05);s.alb=mix(scl,ic*(1.-pup),iris);s.alb*=smoothstep(1.05,.66,r)*.9+.1;s.emi=ic*(1.-pup)*iris*(.10+uEye.y*1.5);s.rough=.10;s.ao=.30;s.emi+=ic*(1.-pup)*iris*ambient(n)*.35;s.sheen=0.;` }),
});
const sideNames = ['_l', '_r'];
/** One dragon body: geometry, bones, and everything that moves without being told to. */
export class DragonRig {
  constructor(pipe, G, S, o = {}) {
    this.o = o; const L = (this.L = { uHide: { value: new T.Vector4(...(o.hide || [0, 0, 0, 0])) }, uLive: { value: new T.Vector4(0, 0, 0, 0) }, uGlow: { value: 0 }, uWreck: { value: new T.Vector4(...(o.wreck || [0, 0, 0, 0])) }, uAirW: { value: new T.Vector4(0, 0, 0, 0) }, uEye: { value: new T.Vector4(0.3, 0, o.eyeHue || 0, 0) }, uEyeC: { value: new T.Vector3() } });
    this.root = new T.Group(); this.body = new T.Group(); this.root.add(this.body); this.scene = cloneSkinned(S.scene); this.body.add(this.scene); if (o.scale) this.root.scale.setScalar(o.scale); this.size = o.scale || 1;
    this.b = {}; this.scene.traverse((n) => { if (n.isBone) this.b[n.name] = n; }); this.rest = {}; for (const k in this.b) this.rest[k] = this.b[k].position.clone();
    this.root.updateMatrixWorld(true); this.p0 = {}; for (const k in this.b) this.p0[k] = this.root.worldToLocal(this.b[k].getWorldPosition(new T.Vector3())); L.uEyeC.value.copy(this.p0.eye_l);
    const M = matsFor(S, L); this.mats = M; this.meshes = []; this.scene.traverse((n) => { if (!n.isSkinnedMesh) return; const k = n.name in M ? n.name : 'skin'; n.material = M[k]; n.frustumCulled = false; n.visible = !(k === 'tack' && o.wild); register(pipe, n, { cast: k === 'eyes' ? 0 : 3 }); this.meshes.push(n); if (k === 'tack') this.tack = n; });
    // motion state
    this.ph = 0; this.wing = { fold: 0, tuck: 0, amp: 0, dihedral: 0, bend: 0, asym: 0, brake: 0 }; this.look = { yaw: 0, pitch: 0, roll: 0 }; this.lk = { y: { x: 0, v: 0 }, p: { x: 0, v: 0 }, r: { x: 0, v: 0 } }; this.jaw = 0; this.blink = 0; this.nextBlink = 1; this.tail = Array.from({ length: 8 }, () => ({ y: { x: 0, v: 0 }, p: { x: 0, v: 0 } })); this.av = new T.Vector3(); this.t = Math.random() * 100; this.crouch = 0; this.gait = 0; this.legs = 0; this.landing = 0; this.gaze = new T.Vector2(); this.fire = 0; this.breath = 0; this.tailWag = 0; this.headLow = 0; this.air = 1; this.heave = { x: 0, v: 0 }; this.sleep = 0; this.curl = 0;
    this.feet = ['fl_l', 'hl_r', 'fl_r', 'hl_l'].map((n, i) => { const [k, s] = n.split('_'); return { k, s, sg: s === 'l' ? 1 : -1, off: [0, 0.03, 0.5, 0.53][i], p: new T.Vector3(), from: new T.Vector3(), to: new T.Vector3(), sw: 1, lift: 0, set: false }; });
  }
  set(n, x, y, z) { const b = this.b[n]; b.quaternion.setFromEuler(_e.set(x * D2R, y * D2R, z * D2R, 'YXZ')); }
  /** both sides at once; mirrored */
  pair(n, x, y, z) { this.set(n + '_l', x, y, z); this.set(n + '_r', x, -y, -z); }
  one(n, i, x, y, z) { const m = i ? -1 : 1; this.set(n + sideNames[i], x, y * m, z * m); }
  update(dt, s) {
    this.t += dt; const t = this.t, W = this.wing, b = this.b; const flapK = clamp(W.amp);
    // ---- wings: shoulder leads, elbow and wrist follow, fingers trail like cloth
    const ph = this.ph;
    for (let i = 0; i < 2; i++) {
      const sg = i ? -1 : 1, as = clamp(W.asym * sg, -1, 1); const c0 = Math.cos(ph), c1 = Math.cos(ph - 0.55), c2 = Math.cos(ph - 1.15), c3 = Math.cos(ph - 1.7), up = Math.max(0, -Math.sin(ph)); // up: how much of the upstroke we are in (ph 0 = top)
      const A = W.amp * (1 + as * 0.12); let f = clamp(W.fold + up * up * 0.20 * flapK * (1 - W.tuck)), tk = clamp(W.tuck + Math.max(0, as) * 0.16); f = Math.max(f, tk * 0.56);
      const f2 = f * f * (3 - 2 * f); const g = 1 - smooth(0.6, 1, W.fold); const twist = Math.sin(ph) * -15 * flapK * g;
      const shZ = (A * 40 * c0 + (W.dihedral + 5) - 7 * W.brake * 0) * g + as * -9 - tk * 10 * g + f2 * lerp(-14, 10, W.fold);
      this.one('w_upper', i, twist * 0.55 + W.brake * -24 * g + f2 * 8, lerp(0, 46, f2) + W.brake * -10, shZ);
      this.one('w_fore', i, twist * 0.35, lerp(0, -92, f2) + W.brake * 6, (A * 17 * c1 * g) + f2 * lerp(6, -16, W.fold) + (W.bend || 0) * 6);
      this.one('w_hand', i, twist * 0.3, lerp(0, 121, f2), (A * 21 * c2 * g) + f2 * lerp(-4, -4, W.fold) + W.bend * 9);
      const fan = [6, -13, -39, -62], nat = [0, 1, 2, 3]; const flex = A * 13 * c3 * g + W.bend * 7; const flu = Math.sin(t * 7.3 + i * 2) * 0.8 * W.fold * 0;
      for (const k of nat) { this.one('w_f' + (k + 1) + 'a', i, 0, fan[k] * f2 + (k - 1.5) * -2.4 * (1 - f2) * (W.spread || 0), flex * (0.75 + k * 0.1) + flu); this.one('w_f' + (k + 1) + 'b', i, 0, f2 * (k < 2 ? 3 : -2), flex * 0.9 - f2 * 4); }
    }
    const U = this.L.uAirW.value; const load = s?.load ?? 1; U.x = damp(U.x, clamp(0.10 + 0.20 * load * (0.5 + 0.5 * Math.sin(ph) * flapK + 0.5 * (1 - flapK)), -0.2, 0.75) * (1 - W.fold) * (1 - 0.7 * W.tuck) * this.air, 9, dt); U.y = (0.018 + (s?.speed || 0) * 0.0011) * (1 - W.fold * 0.8) * (1 + W.tuck); U.z += dt * (8 + (s?.speed || 0) * 0.42);
    // ---- spine breathes, rocks against the beat
    const br = Math.sin(this.breathPh = (this.breathPh || 0) + dt * (this.breathRate || 1.25)); this.L.uLive.value.y = br * (0.6 + 0.6 * clamp((this.breathRate || 1.25) / 3)); const hv = this.air * flapK; const rock = Math.sin(ph + 0.4) * hv;
    this.body.position.y = -this.crouch * 1.05 * (1 - this.air) - Math.cos(ph - 0.25) * 0.42 * hv + br * 0.015 - this.sleep * 1.22; this.body.position.z = 0;
    const cr = this.crouch * (1 - this.air); this.set('hips', rock * 2.2 + cr * 6, 0, 0); this.set('spine', rock * -2 - cr * 4, 0, 0); this.set('chest', rock * -2.6 - cr * 5 + br * 0.4, 0, 0);
    // ---- the head has opinions
    const L = this.look, K = this.lk; const hf = this.o.headFreq || 1.35; spring(K.y, clamp(L.yaw, -2.3, 2.3), hf, 0.72, dt); spring(K.p, clamp(L.pitch, -1.2, 1.2), hf, 0.75, dt); spring(K.r, clamp(L.roll, -1, 1), hf, 0.8, dt);
    const ny = K.y.x / D2R, np = K.p.x / D2R, nr = K.r.x / D2R; const ext = this.air * smooth(12, 60, s?.speed || 0), low = this.headLow, rh = Math.cos(ph - 0.25) * 2.0 * hv;
    // rest neck climbs; at speed it reaches forward flat, head level
    const base = [6, 7, 6, 2, -3, -6], walk = Math.sin(this.gait * TAU * 2) * 1.6 * (1 - this.air);
    let sum = 0; for (let i = 0; i < 6; i++) { const w = [0.13, 0.15, 0.17, 0.17, 0.18, 0.2][i]; const p = base[i] * ext * 0.95 + low * [16, 15, 12, 6, -4, -10][i] - np * w * 0.86 + rh * (i < 3 ? -0.8 : 0.6) + walk * (i % 2 ? 1 : -0.4) + Math.sin(t * 0.9 + i * 0.6) * 0.7; sum += p; this.set('neck' + (i + 1), p, ny * w * 0.86 + Math.sin(t * 0.63 + i) * 0.6 + this.curl * 17, -nr * w * 0.55); }
    this.set('head', -sum * 0.72 - np * 0.45 + this.jaw * -9 + low * 12, ny * 0.16, -nr * 0.4 + (this.tilt || 0) * 22); this.jawX = damp(this.jawX || 0, this.jaw, 16, dt); this.set('jaw', this.jawX * 36 + br * 0.3 + 0.4, 0, 0);
    // eyes, lids
    this.nextBlink -= dt; if (this.nextBlink < 0) { this.blinkT = 0.22; this.nextBlink = 1.6 + Math.random() * 5; } this.blinkT = Math.max(0, (this.blinkT || 0) - dt); const bl = Math.max(Math.sin(clamp(this.blinkT / 0.22) * Math.PI), this.sleep, this.squint || 0);
    for (const i of [0, 1]) { this.b['eye' + sideNames[i]].quaternion.setFromEuler(_e.set(clamp(-this.gaze.y, -0.35, 0.35), clamp(this.gaze.x, -0.45, 0.45), 0)); this.one('lid', i, 0, 0, -bl * 86); }
    // ---- tail: each joint chases the last a little late
    const av = this.av, sp = s?.speed || 0; for (let i = 0; i < 8; i++) { const j = this.tail[i], k = (i + 1) / 8; const ty = clamp(-av.y * (3 + 7 * k) + Math.sin(t * (0.8 + this.tailWag * 3) - i * 0.62) * (1.6 + 3 * k + this.tailWag * 9) + this.curl * 21 - (this.swerve || 0) * 4, -26, 26), tp = clamp(av.x * (3 + 6 * k) + rock * (1.5 + 3.5 * k) + Math.sin(t * 0.57 - i * 0.5) * 1.1 + (1 - this.air) * [2, 2, 0, -1, -3, -3, -3, -2][i] * (1 - this.sleep * 1.6) - W.brake * 3, -20, 20); spring(j.y, ty, 1.5 - k * 0.5, 0.42, dt); spring(j.p, tp, 1.5 - k * 0.5, 0.45, dt); this.set('tail' + (i + 1), j.p.x, j.y.x, av.z * 1.5 * k); }
    // ---- legs in the air: gathered when cruising, reaching when landing
    if (this.air > 0.01) {
      const g = this.air, ld = this.landing, sway = Math.sin(ph - 0.8) * 3 * hv, lg = av.x * 6; const fu = lerp(46, -34, ld) + sway + lg, fl = lerp(-78, 26, ld) + sway, ff = lerp(60, 0, ld), hu = lerp(74, 8, ld) + sway + lg, hl = lerp(-42, 10, ld) + sway * 0.7, hf = lerp(84, -18, ld);
      for (const i of [0, 1]) { const j = Math.sin(t * 1.3 + i * 1.7) * 1.6; this.one('fl_upper', i, (fu + j) * g, -6 * g * (1 - ld), 6 * g * (1 - ld)); this.one('fl_lower', i, (fl + j) * g, 0, 0); this.one('fl_foot', i, ff * g, 0, 0); this.one('fl_toe', i, lerp(26, -14, ld) * g, 0, 0); this.one('hl_upper', i, (hu - j) * g, 4 * g * (1 - ld), -4 * g * (1 - ld)); this.one('hl_lower', i, (hl + j) * g, 0, 0); this.one('hl_foot', i, hf * g, 0, 0); this.one('hl_toe', i, lerp(20, -10, ld) * g, 0, 0); }
    } else if (s?.ground) this.walk(dt, s);
    const V = this.L.uLive.value; V.x = this.fire; this.L.uEye.value.x = damp(this.L.uEye.value.x, this.pupil ?? 0.3, 5, dt);
  }
  /** planted feet: a foot stays where it was put until the gait lifts it */
  walk(dt, s) {
    const R = this.root, sc = this.size; R.updateMatrixWorld(true); const sp = s.speed, run = smooth(5, 13, sp), stride = lerp(2.3, 6.2, run) * sc, duty = lerp(0.66, 0.42, run); const moving = sp > 0.15 || Math.abs(s.turn || 0) > 0.12; if (moving) this.gait = (this.gait + dt * Math.max(sp / stride, Math.abs(s.turn || 0) * 0.55)) % 1; const v = s.vel;
    for (const f of this.feet) {
      const an = this.p0[f.k + '_foot_' + f.s], to = this.p0[f.k + '_toe_' + f.s]; const off = run > 0.5 ? (f.k === 'fl' ? (f.s === 'l' ? 0 : 0.12) : f.s === 'l' ? 0.5 : 0.6) : f.off; let p = (this.gait + off) % 1; const swing = moving && p > duty; const home = _a.set(an.x * (1 + 0.12 * this.crouch), 0, an.z).applyMatrix4(R.matrixWorld);
      if (!f.set) { f.p.copy(home); f.p.y = s.ground(f.p.x, f.p.z); f.set = true; }
      if (swing) { if (!f.sw) { f.from.copy(f.p); f.sw = 1; } const k = (p - duty) / (1 - duty), e = k * k * (3 - 2 * k); f.to.copy(home).addScaledVector(v, (stride * duty * 0.5) / Math.max(sp, 1.2)); f.to.y = s.ground(f.to.x, f.to.z); f.p.lerpVectors(f.from, f.to, e); f.lift = Math.sin(k * Math.PI) * lerp(0.34, 0.8, run) * sc; f.p.y = lerp(f.from.y, f.to.y, e); }
      else { if (f.sw) { f.sw = 0; f.lift = 0; s.onStep?.(f, sp); } const d = Math.hypot(f.p.x - home.x, f.p.z - home.z); if (d > 2.6 * sc) { f.p.copy(home); } if (!moving && d > 0.5 * sc && !f.fix) f.fix = 0.001; if (f.fix) { f.fix += dt * 2.6; f.p.lerp(home, 1 - Math.exp(-7 * dt)); f.lift = Math.sin(clamp(f.fix) * Math.PI) * 0.22; if (f.fix > 1) f.fix = 0; } f.p.y = s.ground(f.p.x, f.p.z); }
      // ankle sits above the paw; heel rolls up through the swing
      const roll = f.lift * (f.k === 'hl' ? 30 : 42); const par = this.b[f.k === 'fl' ? 'chest' : 'hips']; const sl = this.sleep; const tgt = _b.copy(f.p); tgt.y += f.lift; const loc = R.worldToLocal(tgt); loc.y += an.y - (sl ? 0.0 : 0); if (sl > 0) { loc.y += -0.55 * sl; loc.z += (f.k === 'hl' ? 1.0 : 0.9) * sl; loc.x *= 1 + 0.35 * sl; }
      this.ik(f, par, R.localToWorld(loc)); const bone = this.b[f.k + '_foot_' + f.s]; bone.parent.getWorldQuaternion(_q).invert(); R.getWorldQuaternion(_q2); bone.quaternion.copy(_q.multiply(_q2)).multiply(_q2.setFromAxisAngle(_a.set(1, 0, 0), (roll + sl * 60) * D2R)); this.set(f.k + '_toe_' + f.s, -roll * 0.8, 0, 0);
    }
  }
  ik(f, par, tw) {
    const u = this.b[f.k + '_upper_' + f.s], l = this.b[f.k + '_lower_' + f.s], ft = this.b[f.k + '_foot_' + f.s]; par.updateWorldMatrix(true, false); const T_ = _c.copy(tw).applyMatrix4(_m.copy(par.matrixWorld).invert()), H = u.position, a = l.position.length(), b = ft.position.length(); const d = _d.copy(T_).sub(H); const D = clamp(d.length(), Math.abs(a - b) + 0.05, (a + b) * 0.998); d.normalize();
    // bend plane from the way the knee points at rest
    const rk = l.position, rt = f.rt ??= rk.clone().add(ft.position).normalize(), n0 = f.n0 ??= rt.clone().cross(rk).normalize(); const pole = f.pole ??= new T.Vector3().crossVectors(n0, rt).normalize(); const nn = _a.crossVectors(d, pole).normalize(); const pd = _b.crossVectors(nn, d).normalize(); const ca = (a * a + D * D - b * b) / (2 * a * D), sa = Math.sqrt(Math.max(0, 1 - ca * ca)); const K = new T.Vector3().copy(d).multiplyScalar(ca * a).addScaledVector(pd, sa * a), F = new T.Vector3().copy(d).multiplyScalar(D).sub(K);
    const align = (r0, r1, out) => { const n = f.n0; const x0 = r0.clone().normalize(), z0 = n.clone().addScaledVector(x0, -n.dot(x0)).normalize(), y0 = new T.Vector3().crossVectors(z0, x0); const x1 = r1.clone().normalize(), z1 = nn.clone().negate().addScaledVector(x1, nn.dot(x1)).normalize(); if (z1.dot(z0) < -0.2) z1.negate(); const y1 = new T.Vector3().crossVectors(z1, x1); _m.makeBasis(x1, y1, z1); _m2.makeBasis(x0, y0, z0).transpose(); return out.setFromRotationMatrix(_m.multiply(_m2)); };
    const qu = align(rk, K, new T.Quaternion()); u.quaternion.copy(qu); const F2 = F.applyQuaternion(_q.copy(qu).invert()); const nk = nn.clone(); nn.applyQuaternion(_q); l.quaternion.copy(align(ft.position, F2, new T.Quaternion())); nn.copy(nk);
  }
  headPos(out = new T.Vector3()) { return this.b.head.localToWorld(out.set(0, -0.05, 1.3)); }
  headDir(out = new T.Vector3()) { this.b.head.getWorldQuaternion(_q); return out.set(0, 0, 1).applyQuaternion(_q); }
  tip(i, out = new T.Vector3()) { return this.b['w_f2b' + sideNames[i]].localToWorld(out.set(i ? -2.0 : 2.0, 0, -0.9)); }
}
