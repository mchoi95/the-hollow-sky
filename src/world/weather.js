import * as T from 'three';
import { COMMON } from '../gfx/glsl.js';
import { clamp, damp, lerp, smooth, vnoise } from '../core/math.js';
const R = Math.random;
//            cover over  rain haze  wind bolt mist  how long (s)   what may follow
const S = {
  clear: { c: 0.36, o: 0, r: 0, h: 0.07, w: 2.2, b: 0, m: 0, d: [150, 330], n: ['fair', 'fair', 'gold', 'cloud'] },
  fair: { c: 0.49, o: 0.0, r: 0, h: 0.12, w: 3.2, b: 0, m: 0, d: [140, 300], n: ['clear', 'cloud', 'gold', 'cloud'] },
  gold: { c: 0.42, o: 0.0, r: 0, h: 0.34, w: 1.4, b: 0, m: 0.0012, d: [120, 240], n: ['fair', 'cloud'] },
  cloud: { c: 0.66, o: 0.38, r: 0, h: 0.18, w: 4.6, b: 0, m: 0, d: [110, 220], n: ['rain', 'fair', 'rain', 'storm'] },
  rain: { c: 0.80, o: 0.74, r: 0.55, h: 0.32, w: 6.0, b: 0, m: 0.0014, d: [100, 200], n: ['cloud', 'storm', 'fair', 'fair'] },
  storm: { c: 0.92, o: 0.93, r: 1, h: 0.34, w: 11.5, b: 1, m: 0, d: [110, 190], n: ['rain', 'cloud', 'fair'] },
};
export class Weather {
  constructor(g) {
    this.g = g; this.now = 'fair'; this.left = 200; this.c = { ...S.fair }; this.wa = 0.6; this.gust = 0; this.boltT = 6; this.flash = 0; this.hush = 0; this.hushWant = 0; this.mistTop = 125; this.mist = 0; this.local = 0; this.thunder = []; this.precip(); this.bolts();
    const P = g.terr.info.sites.hallowtooth; this.peak = P; g.wind = (p, out) => this.windAt(p, out);
  }
  set(k, now) { this.now = k; const s = S[k]; this.left = s.d[0] + R() * (s.d[1] - s.d[0]); if (now) Object.assign(this.c, s); }
  /** air has a shape: it pours over ridges, lifts off warm ground, and in a storm it has fists */
  windAt(p, out) {
    const g = this.g, t = g.t, w = g.G.uWind.value, h = p.y - g.terr.heightAt(p.x, p.z), st = clamp(this.c.w / 11 - 0.25) + this.local * 0.7; const e = 26, sx = (g.terr.heightAt(p.x + e, p.z) - g.terr.heightAt(p.x - e, p.z)) / (2 * e), sz = (g.terr.heightAt(p.x, p.z + e) - g.terr.heightAt(p.x, p.z - e)) / (2 * e); let up = clamp((w.x * sx + w.z * sz) * 0.75, -2.5, 5) * smooth(170, 12, h); this.ridge = up;
    up += smooth(0.62, 0.9, vnoise(p.x * 0.0032 + 40, p.z * 0.0032)) * 3.2 * g.sky.day * (1 - this.c.o) * smooth(20, 90, h) * smooth(700, 420, h); this.lift = up; const n = (k) => vnoise(t * 0.55 + k * 13, k * 3.1 + p.x * 0.004) * 2 - 1; const q = smooth(8, 60, h); return out.set(w.x * 0.10 + n(1) * st * 7 * q, up + n(2) * st * 6 * q, w.z * 0.10 + n(3) * st * 7 * q);
  }
  update(dt) {
    const g = this.g, W = g.W, G = g.G, c = this.c; this.left -= dt; if (this.left < 0 && !this.hold) { const n = S[this.now].n; this.set(n[Math.floor(R() * n.length)]); } const s = S[this.now], k = 1 - Math.exp(-dt / 16); for (const f of ['c', 'o', 'r', 'h', 'w', 'b', 'm']) c[f] += (s[f] - c[f]) * k * (f === 'r' && s.r > c.r ? 0.7 : 1);
    const p = g.focus || g.dragon.pos, P = this.peak, pd = Math.hypot(p.x - P[0], p.z - P[1]); this.local = (g.calmPeak ? 0.15 : 1) * smooth(950, 330, pd) * smooth(420, 640, p.y); const L = this.local, over = lerp(c.o, 0.96, L), rain = Math.max(c.r, L * 0.9);
    W.haze = c.h + L * 0.25; W.over = over; W.rain = rain * 0.9; W.wet = clamp(W.wet + dt * (rain > 0.2 ? 0.035 * rain : -0.011)); G.uCloud.value.x = lerp(c.c, 0.95, L * 0.7); const cam = g.cam.position; this.snow = damp(this.snow || 0, cam.y > W.snowLine - 130 ? 1 : 0, 1, dt);
    this.wa += dt * 0.004 + (vnoise(g.t * 0.02, 5) - 0.5) * dt * 0.05; this.gust = 0.72 + 0.6 * vnoise(g.t * 0.16, 3) + 0.25 * vnoise(g.t * 0.6, 8); const w = lerp(c.w, 13, L) * this.gust; G.uWind.value.set(Math.cos(this.wa) * w, 0, Math.sin(this.wa) * w); const o = G.uCloudOff.value; o.x += Math.cos(this.wa) * w * dt * 1.7 / 9000; o.y += Math.sin(this.wa) * w * dt * 1.7 / 9000; o.z += dt * w * 0.0007; o.w += dt * w * 0.0004;
    // breath on the water at first light, and the other thing that comes up at night
    const hr = g.sky.hour, dawn = smooth(4.2, 5.8, hr) * smooth(9.2, 7.2, hr) * (1 - over); this.hush = damp(this.hush, this.hushWant, 0.22, dt); const hu = this.hush; this.mist = Math.max(c.m, dawn * 0.0042, hu * 0.013); this.mistTop = lerp(dawn > 0.05 ? 134 : 128, 150, hu); W.hush = hu; g.pipe.fx.hush = hu * smooth(260, 150, cam.y) * 0.85;
    // lightning
    const B = Math.max(c.b, L * 0.85); if (B > 0.35) { this.boltT -= dt * B; if (this.boltT < 0) { this.boltT = 3.5 + R() * 10; this.strike(); } } this.flash = Math.max(0, this.flash - dt * 4.6); const fl = this.flash * (0.55 + 0.45 * Math.sin(g.t * 61)); G.uFlash.value = fl * 1.5; g.clouds.u.uStorm.value.set(0.75, 0.85, 1.25, fl * 6); this.bolt.visible = this.boltLife > 0; if (this.boltLife > 0) { this.boltLife -= dt; this.bolt.material.uniforms.uK.value = this.boltLife > 0 ? (0.5 + 0.5 * Math.sin(g.t * 90)) * smooth(0, 0.12, this.boltLife) : 0; }
    for (let i = this.thunder.length - 1; i >= 0; i--) { const t = this.thunder[i]; t.t -= dt; if (t.t < 0) { g.sound?.thunder?.(t.d); this.thunder.splice(i, 1); } }
    const u = this.pr.material.uniforms, wet = rain * smooth(1300, 1000, cam.y) * smooth(20, 45, cam.y); this.pr.visible = wet > 0.02; u.uK.value.set(wet, this.snow, g.t, 0); this.pv.copy(G.uWind.value).multiplyScalar(0.85); const f = g.dragon.F; u.uVel.value.set(this.pv.x, lerp(-17, -2.4, this.snow), this.pv.z); u.uCv.value.copy(this.cv ??= new T.Vector3()); if (dt > 0) { this.lc ??= cam.clone(); this.cv.lerp(this.pv.copy(cam).sub(this.lc).divideScalar(dt).clampLength(0, 130), 0.3); this.lc.copy(cam); } this.pr.geometry.instanceCount = Math.ceil(this.pn * clamp(wet * 1.1));
  }
  strike(x, z, y) {
    const g = this.g, c = g.cam.position; if (x === undefined) { const near = R() < 0.3, d = near ? 250 + R() * 500 : 700 + R() * 1800, a = R() < 0.65 ? Math.atan2(g.cam.matrixWorld.elements[8], g.cam.matrixWorld.elements[10]) + Math.PI + (R() - 0.5) * 1.6 : R() * 6.28; x = c.x + Math.sin(a) * d; z = c.z + Math.cos(a) * d; let best = -1e9, bx = x, bz = z; for (let i = 0; i < 14; i++) { const q = x + (R() - 0.5) * 240, w = z + (R() - 0.5) * 240, h = g.terr.surfaceAt(q, w); if (h > best) { best = h; bx = q; bz = w; } } x = bx; z = bz; } y ??= g.terr.surfaceAt(x, z); const d = Math.hypot(x - c.x, y - c.y, z - c.z); this.shape(x, y, z); this.boltLife = 0.34; this.flash = clamp(1.4 - d / 3200, 0.35, 1); g.clouds.u.uStormP.value.set(x, 950, z); this.thunder.push({ t: d / 340, d });
    if (y > 121 && y < 700) { g.marks.add(x, z, 4, 0.9, 1); g.marks.scar(x, z, 4, g.day || 0); if (g.terr.maskAt(x, z, 0) > 0.3) g.burn.light(x, z, 1.4, { fuel: 14 }); } g.onBolt?.(x, y, z, d);
  }
  shape(x, y, z) {
    const P = this.bolt.geometry.getAttribute('position'), a = P.array; let n = 0; const seg = (p, q, w) => { if (n + 6 > P.count) return; const dx = q[0] - p[0], dy = q[1] - p[1], dz = q[2] - p[2], c = this.g.cam.position; let sx = dy * (c.z - p[2]) - dz * (c.y - p[1]), sy = dz * (c.x - p[0]) - dx * (c.z - p[2]), sz = dx * (c.y - p[1]) - dy * (c.x - p[0]); const l = Math.hypot(sx, sy, sz) || 1; sx *= w / l; sy *= w / l; sz *= w / l; for (const [t, s] of [[p, -1], [p, 1], [q, 1], [p, -1], [q, 1], [q, -1]]) { a[n * 3] = t[0] + sx * s; a[n * 3 + 1] = t[1] + sy * s; a[n * 3 + 2] = t[2] + sz * s; n++; } };
    const run = (p, top, w, k) => { let q = p; const N = k ? 9 : 26, st = (top - p[1]) / N; for (let i = 0; i < N; i++) { const j = st * 0.62; const r = [q[0] + (R() - 0.5) * j * 2, q[1] + st, q[2] + (R() - 0.5) * j * 2]; seg(q, r, w * (0.6 + 0.6 * i / N)); if (!k && R() < 0.24 && i > 5) run(r, r[1] - st * (4 + R() * 7), w * 0.45, 1); q = r; } }; run([x, y, z], 960, 1.5, 0); a.fill(0, n * 3); P.needsUpdate = true;
  }
  bolts() { const geo = new T.BufferGeometry(); geo.setAttribute('position', new T.BufferAttribute(new Float32Array(900 * 3), 3)); this.bolt = new T.Mesh(geo, new T.ShaderMaterial({ uniforms: { ...this.g.G, uK: { value: 0 } }, transparent: true, depthWrite: false, side: T.DoubleSide, blending: T.AdditiveBlending, vertexShader: 'void main(){gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}', fragmentShader: 'uniform float uK;void main(){gl_FragColor=vec4(vec3(20.,24.,34.)*uK,1.);}' })); this.bolt.frustumCulled = false; this.bolt.visible = false; this.boltLife = 0; this.g.pipe.trans.add(this.bolt); }
  precip() {
    const n = (this.pn = this.g.q.parts > 3000 ? 3600 : 1500), q = new T.InstancedBufferGeometry(); q.setAttribute('position', new T.Float32BufferAttribute([-1, 0, 0, 1, 0, 0, 1, 1, 0, -1, 1, 0], 3)); q.setIndex([0, 1, 2, 0, 2, 3]); const s = new Float32Array(n * 4); for (let i = 0; i < s.length; i++) s[i] = R(); q.setAttribute('iS', new T.InstancedBufferAttribute(s, 4)); q.boundingSphere = new T.Sphere(new T.Vector3(), 1e6);
    this.pv = new T.Vector3(); this.pr = new T.Mesh(q, new T.ShaderMaterial({ uniforms: { ...this.g.G, uK: { value: new T.Vector4() }, uVel: { value: new T.Vector3() }, uCv: { value: new T.Vector3() } }, transparent: true, depthWrite: false, side: T.DoubleSide, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor,
      vertexShader: COMMON + /* glsl */`attribute vec4 iS;uniform vec4 uK;uniform vec3 uVel;uniform vec3 uCv;varying vec2 vQ;varying float vA;varying float vSn;void main(){float sn=step(iS.w,uK.y);vSn=sn;vec3 B=vec3(46.,34.,46.);vec3 V=uVel*mix(1.,.75+.5*iS.w,1.);vec3 p=iS.xyz*B+V*uK.z;if(sn>.5){p.x+=sin(uK.z*1.3+iS.w*50.)*.9;p.z+=cos(uK.z*1.1+iS.w*70.)*.9;}p=mod(p-uCam,B)-B*.5+uCam;vec3 rel=V-uCv;vec3 e=normalize(uCam-p);float D=distance(p,uCam);vec3 ax;vec3 sd;if(sn>.5){vec3 R=vec3(viewMatrix[0][0],viewMatrix[1][0],viewMatrix[2][0]),U=vec3(viewMatrix[0][1],viewMatrix[1][1],viewMatrix[2][1]);float s=.022+.02*iS.w;p+=R*position.x*s+U*(position.y-.5)*2.*s+rel*(position.y-.5)*.008;}else{ax=rel*.021;sd=normalize(cross(ax,e));p+=ax*(position.y-.5)+sd*position.x*.0085*(1.+D*.05);}vQ=vec2(position.x,position.y);vA=smoothstep(24.,12.,D)*smoothstep(.6,2.5,D);gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`,
      fragmentShader: COMMON + /* glsl */`varying vec2 vQ;varying float vA;varying float vSn;void main(){float a;vec3 c;if(vSn>.5){float r=length(vec2(vQ.x,vQ.y*2.-1.));a=smoothstep(1.,.3,r)*.85;c=(uAmbUp*.55+uAmbHor*.4+uSunCol*.10);}else{a=(1.-abs(vQ.x))*smoothstep(0.,.3,vQ.y)*smoothstep(1.,.7,vQ.y)*.34;c=(uAmbUp*.62+uAmbHor*.45)*(1.+uFlash*3.);}a*=vA;gl_FragColor=vec4(c*a,a);}` })); this.pr.frustumCulled = false; this.pr.visible = false; this.g.pipe.trans.add(this.pr);
  }
}
