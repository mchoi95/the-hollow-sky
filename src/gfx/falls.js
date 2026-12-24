import * as T from 'three';
import { COMMON, SHADOWS, LIGHT } from './glsl.js';
import { K } from './parts.js';
import { SEA } from './cloudsea.js';
// Falling water: several torn sheets, each a fan of ballistic threads, and the mist they beat out of the air.
export class Falls {
  constructor(g, list) {
    this.g = g; this.group = new T.Group(); this.list = list; const G = g.G;
    this.mat = new T.ShaderMaterial({
      uniforms: { ...G }, transparent: true, depthWrite: false, side: T.DoubleSide, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor, defines: { CHEAP_SHADOW: 1 },
      vertexShader: COMMON + /* glsl */`attribute vec4 aW;/* across -1..1, fallen metres, sheet, seconds fallen */attribute vec3 aO;varying vec3 vP;varying vec4 vW;varying vec3 vO;
        void main(){vec3 p=position;float t=aW.w;float s=aW.z*17.3;p+=aO*(sin(uTime*1.7+s+aW.y*.06)*.5+sin(uTime*2.9+s*2.+aW.y*.13)*.3)*min(t*.55,1.6);p.xz+=uWind.xz*t*t*.045*(1.+.4*sin(uTime*.6+aW.y*.04));vP=p;vW=aW;vO=aO;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`,
      fragmentShader: COMMON + SHADOWS + LIGHT + /* glsl */`varying vec3 vP;varying vec4 vW;varying vec3 vO;uniform vec2 uSpan;
        void main(){float a=vW.x,y=vW.y,sh=vW.z,t=vW.w;float w=uSpan.x;
          /* packets fall together: the pattern is laid out in seconds, not metres, so it stretches as it speeds up */
          float T0=t*1.55-uTime*1.55+sh*3.7;float X=a*w*.5;
          float warp=(vn(vec2(X*.35+sh*5.,T0*1.1))-.5)*1.5*min(t,1.5);
          float n1=vn(vec2((X+warp)*.9+sh*11.,T0*1.7)),n2=vn(vec2((X+warp)*2.6+sh*23.,T0*3.4+n1)),n3=vn(vec2((X+warp*1.4)*7.5,T0*7.+n2*1.5));
          float body=n1*.5+n2*.32+n3*.26;
          float tear=smoothstep(0.,2.6,t);                       /* solid at the lip, rags further down */
          float ed=1.-pow(abs(a),mix(9.,1.7,tear));
          float d=smoothstep(mix(.10,.52,tear),mix(.50,.92,tear),body+ed*.42-.06);d*=smoothstep(0.,.25,ed);
          float comb=smoothstep(.25,.95,n3*.55+n2*.6);
          float end=smoothstep(uSpan.y,uSpan.y*.62,y);
          float shw=sunShadow(vP,vec3(0.,1.,0.));vec3 v=normalize(uCam-vP);float back=pow(sat(dot(-v,uSunDir)*.5+.5),4.);
          vec3 lit=uAmbUp*.55+uAmbHor*.42+uSunCol*shw*(.20+.42*back);
          vec3 c=mix(vec3(.30,.42,.46),vec3(.96,.99,1.),sat(comb*.75+tear*.35))*lit;
          float al=d*end*mix(.92,.60,tear)*(.45+.55*comb);
          /* the soft breath of it */
          float mist=smoothstep(.2,1.,ed)*tear*end*.20*(.5+n1);al=max(al,mist);
          vec4 ai=airBetween(vP);if(al<.004)discard;gl_FragColor=vec4((c*ai.a+ai.rgb)*al,al);}`,
    });
    for (const f of list) this.group.add(this.sheet(f));
  }
  /** f: p top middle, d flow direction (unit xz), w width, h drop, v speed over the lip */
  sheet(f) {
    const pos = [], W = [], O = [], idx = []; const nx = -f.d.z, nz = f.d.x, S = 5, R = 30, Cc = 8; const tEnd = Math.sqrt((2 * f.h) / 9.2);
    for (let s = 0; s < S; s++) { const u = s / (S - 1) - 0.5, sp = f.v * (1 + u * 0.55), off = u * 1.6, base = pos.length / 3;
      for (let i = 0; i <= R; i++) { const t = (i / R) * tEnd, y = 4.6 * t * t, flare = 1 + t * 0.16 + Math.abs(u) * t * 0.12; for (let j = 0; j <= Cc; j++) { const a = (j / Cc - 0.5) * 2, bow = (1 - a * a) * 0.9 * t * 0.35; const l = off * Math.min(1, t * 2) + sp * t + bow; pos.push(f.p.x + nx * a * f.w * 0.5 * flare + f.d.x * l, f.p.y + 0.25 - y, f.p.z + nz * a * f.w * 0.5 * flare + f.d.z * l); W.push(a, y, s, t); O.push(f.d.x, 0.1, f.d.z); } }
      for (let i = 0; i < R; i++) for (let j = 0; j < Cc; j++) { const q = base + i * (Cc + 1) + j; idx.push(q, q + 1, q + Cc + 1, q + 1, q + Cc + 2, q + Cc + 1); } }
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setAttribute('aW', new T.Float32BufferAttribute(W, 4)); g.setAttribute('aO', new T.Float32BufferAttribute(O, 3)); g.setIndex(idx); g.computeBoundingSphere(); g.boundingSphere.radius += 12;
    const mat = this.mat.clone(); mat.uniforms = { ...this.g.G, uSpan: { value: new T.Vector2(f.w, f.h) } }; const m = new T.Mesh(g, mat); m.renderOrder = 61; f.t = tEnd; f.foot = new T.Vector3(f.p.x + f.d.x * f.v * tEnd, f.p.y - f.h, f.p.z + f.d.z * f.v * tEnd); f.acc = 0; return m;
  }
  update(dt) { // spray and boiling mist, only for the ones near enough to matter
    const c = this.g.cam.position, P = this.g.parts; for (const f of this.list) {
      const dx = c.x - f.p.x, dy = c.y - f.p.y + f.h * 0.5, dz = c.z - f.p.z, d2 = dx * dx + dy * dy + dz * dz; if (d2 > 640 * 640) continue; const k = 1 - Math.sqrt(d2) / 640; f.acc += dt * (3 + 9 * k);
      while (f.acc > 1) { f.acc--; const s = (Math.random() - 0.5) * f.w * 1.6, nx = -f.d.z, nz = f.d.x; const low = Math.random() < 0.7; const q = low ? 1 : 0.35 + Math.random() * 0.6, t = f.t * Math.sqrt(q); const x = f.p.x + f.d.x * f.v * t + nx * s, z = f.p.z + f.d.z * f.v * t + nz * s, y = f.p.y - f.h * q + 1.5; P.add(K.DUST, x, y, z, f.d.x * (1 + Math.random() * 3) + nx * s * 0.35, low ? 1 + Math.random() * 2.5 : -3, f.d.z * (1 + Math.random() * 3) + nz * s * 0.35, { life: 3 + Math.random() * 3, s0: low ? 3 : 1.6, s1: low ? 13 : 6, a: low ? 0.3 : 0.2, c: MIST, drag: 0.35, wind: 0.6 }); }
    }
  }
}
const MIST = [0.95, 1.0, 1.05];
/** find where a river goes over a drop: returns falls for steep runs of its course */
export function findFalls(terr) {
  const out = []; const L = terr.info.rivers.find((r) => r.name === 'long_water'), P = L.pts, e = P[P.length - 1], [dx, dz] = terr.info.fallDir; out.push({ p: new T.Vector3(e[0], e[1], e[2]), d: new T.Vector3(dx, 0, dz), w: L.width * 0.92, h: e[1] - SEA + 26, v: 6.2 });
  return out;
}
