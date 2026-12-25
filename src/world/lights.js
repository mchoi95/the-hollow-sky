import * as T from 'three';
import { COMMON } from '../gfx/glsl.js';
import { clamp, damp } from '../core/math.js';
// Fires, lanterns and windows. The four that matter most light the world; all of them can be seen from far off.
export class Lights {
  constructor(g) {
    this.g = g; this.list = new Set(); this.sl = [0, 1, 2, 3].map(() => ({ l: null, k: 0 })); this.n = 320; const q = new T.InstancedBufferGeometry(); q.setAttribute('position', new T.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); q.setIndex([0, 1, 2, 0, 2, 3]); this.a = new T.InstancedBufferAttribute(new Float32Array(this.n * 4), 4); this.c = new T.InstancedBufferAttribute(new Float32Array(this.n * 4), 4); for (const x of [this.a, this.c]) x.setUsage(T.DynamicDrawUsage); q.setAttribute('iA', this.a); q.setAttribute('iC', this.c); q.boundingSphere = new T.Sphere(new T.Vector3(), 1e6); q.instanceCount = 0;
    this.mesh = new T.Mesh(q, new T.ShaderMaterial({ uniforms: { ...g.G }, transparent: true, depthWrite: false, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneFactor,
      vertexShader: COMMON + 'attribute vec4 iA;attribute vec4 iC;varying vec2 vQ;varying vec3 vK;void main(){vQ=position.xy;float D=distance(iA.xyz,uCam);float s=max(iA.w,D*.0042);vec3 e=normalize(uCam-iA.xyz);vec3 p=iA.xyz+e*min(iA.w*.6,D*.4);vec3 R=vec3(viewMatrix[0][0],viewMatrix[1][0],viewMatrix[2][0]),U=vec3(viewMatrix[0][1],viewMatrix[1][1],viewMatrix[2][1]);float k=iA.w/s;vK=iC.rgb*mix(k,1.,.35)*airBetween(iA.xyz).a*smoothstep(iA.w*.5,iA.w*2.2,D);gl_Position=projectionMatrix*viewMatrix*vec4(p+(R*vQ.x+U*vQ.y)*s,1.);}',
      fragmentShader: 'varying vec2 vQ;varying vec3 vK;void main(){float r=length(vQ);float g=exp(-r*r*9.)*1.2+exp(-r*3.4)*.35*smoothstep(1.,.5,r);if(g<.003)discard;gl_FragColor=vec4(vK*g,0.);}' }));
    this.mesh.frustumCulled = false; g.pipe.trans.add(this.mesh); this.t = 0;
  }
  /** o: x y z, c [r,g,b] 0..1, i strength, r reach, size of glow, flick 0..1, night (only after dark) */
  add(o) { o.ph = Math.random() * 100; o.on ??= true; o.i ??= 8; o.r ??= 18; o.size ??= 1.1; o.k = 0; this.list.add(o); return o; }
  remove(o) { this.list.delete(o); }
  update(dt) {
    this.t += dt; const g = this.g, c = g.cam.position, f = g.focus || g.dragon.pos, dark = 1 - g.sky.day * (1 - 0.7 * clamp(g.W.over)); let n = 0; const A = this.a.array, C = this.c.array; const best = this.best ??= []; best.length = 0; const G = g.G;
    for (const l of this.list) {
      const want = l.on ? (l.night ? clamp(dark * 1.6 - 0.35) : 1) : 0; l.k = damp(l.k, want, l.rate || 1.5, dt); if (l.k < 0.01) { l.w = 0; continue; } const fl = l.flick ? 1 + l.flick * (Math.sin(this.t * 11.3 + l.ph) * 0.16 + Math.sin(this.t * 23.7 + l.ph * 2) * 0.1 + Math.sin(this.t * 5.1 + l.ph * 3) * 0.12) : 1; l.v = l.k * fl; const dx = l.x - c.x, dy = l.y - c.y, dz = l.z - c.z, d2 = dx * dx + dy * dy + dz * dz; const near = Math.min(d2, (l.x - f.x) ** 2 + (l.y - f.y) ** 2 + (l.z - f.z) ** 2);
      l.w = (l.i * l.k) / (30 + near) * (near < 14000 || l.big ? 1 : 0); if (l.first) l.w *= 50; if (l.w > 0) best.push(l); if (l.noGlow || n >= this.n || d2 > 3.2e7) continue; const j = n * 4; A[j] = l.x; A[j + 1] = l.y; A[j + 2] = l.z; A[j + 3] = l.size * (l.big ? 1.6 : 1); const gi = l.v * (l.glow ?? 0.5) * (0.35 + 0.9 * dark); C[j] = l.c[0] * gi; C[j + 1] = l.c[1] * gi; C[j + 2] = l.c[2] * gi; n++;
    }
    this.mesh.geometry.instanceCount = n; this.mesh.visible = n > 0; for (const x of [this.a, this.c]) { x.clearUpdateRanges(); x.addUpdateRange(0, n * 4); x.needsUpdate = n > 0; }
    best.sort((a, b) => b.w - a.w); best.length = Math.min(4, best.length); // hand-over between lights is a cross-fade, never a pop
    for (const s of this.sl) if (s.l && !best.includes(s.l)) { s.k = damp(s.k, 0, 9, dt); if (s.k < 0.03 || !this.list.has(s.l)) s.l = null; } for (const l of best) if (!this.sl.some((s) => s.l === l)) { let s = this.sl.find((s) => !s.l); if (!s && l.big) s = this.sl.filter((s) => !best.includes(s.l)).sort((a, b) => a.k - b.k)[0]; /* dragon fire does not queue behind a lantern */ if (s) { s.l = l; s.k = l.big ? 1 : 0; } }
    this.sl.forEach((s, i) => { const l = s.l, P = G.uPL.value[i], K = G.uPLc.value[i]; if (!l) { P.w = 0; return; } if (best.includes(l)) s.k = damp(s.k, 1, 7, dt); const v = l.v * l.i * s.k; P.set(l.x, l.y, l.z, l.r); K.setRGB(l.c[0] * v, l.c[1] * v, l.c[2] * v); });
  }
}
