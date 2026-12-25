import * as T from 'three';
import { surface, register } from '../gfx/surface.js'; import { LAKE } from '../gfx/terrain.js'; import { K } from '../gfx/parts.js'; import { TAU, clamp } from '../core/math.js';
const R = Math.random, v = () => new T.Vector3(), a = v(), b = v(), s1 = v(), q = new T.Quaternion(), e = new T.Euler(0, 0, 0, 'YXZ'), M = new T.Matrix4(), N = 9, G = 7.5;
const RINGS = [[-0.62, 0.012, 0.05], [-0.46, 0.022, 0.045], [-0.22, 0.062, 0.115], [0.06, 0.085, 0.155], [0.3, 0.078, 0.135], [0.48, 0.05, 0.085], [0.58, 0.018, 0.03]];
const SAID = ['It has a fish. It would like you to know that it has a fish.', 'It does not offer you any.', 'The tail goes down last. It takes its time over the tail.', 'It licks its teeth, one at a time.'];
function fish() {
  const p = [], c = [], i = [], S = 8; for (const [z, w, h] of RINGS) for (let k = 0; k < S; k++) { const an = k / S * TAU; p.push(Math.cos(an) * w, Math.sin(an) * h, z); c.push(1, 0, 0, 1); }
  for (let r = 0; r < RINGS.length - 1; r++) for (let k = 0; k < S; k++) { const A = r * S + k, B = r * S + (k + 1) % S; i.push(A, A + S, B, B, A + S, B + S); }
  const fin = (l) => { const n = p.length / 3; for (const [y, z] of l) { p.push(0, y, z); c.push(1, 1, 0, 1); } for (let k = 1; k < l.length - 1; k++) i.push(n, n + k, n + k + 1); }; fin([[0, -0.56], [0.21, -0.86], [0.03, -0.75], [-0.2, -0.86]]); fin([[0.14, 0.1], [0.27, -0.08], [0.1, -0.2]]); fin([[-0.12, 0.16], [-0.22, 0.0], [-0.1, 0.04]]);
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(p, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(new Float32Array(p.length / 3 * 2), 2)); g.setAttribute('aCol', new T.Float32BufferAttribute(c, 4)); g.setIndex(i); g.computeVertexNormals(); return g;
}
/** Silverbacks. They leap where the water is deep, and a dragon that comes in low enough can have one. */
export class Fish {
  constructor(g) {
    this.g = g; g.fish = this; this.t = 0; this.st = 'none'; this.wait = 25; this.c = v(); this.held = null; this.n = 0;
    this.mat = surface({ vc: true, side: T.DoubleSide, snow: false, rough: 0.28, fragMod: `float up=vO.y*7.;s.alb=mix(vec3(.46,.48,.50),vec3(.035,.055,.060),smoothstep(-.1,.75,up));s.alb*=.86+.22*step(.5,fract(vO.z*17.+step(.5,fract(vO.y*22.))*.5));if(vC.g>.5)s.alb=vec3(.11,.075,.055);s.alb=mix(s.alb,vec3(.02),smoothstep(.028,.02,length(vec2(vO.z-.46,vO.y-.025))));s.metal=vC.g>.5?0.:.35;` });
    this.mesh = new T.InstancedMesh(fish(), this.mat, N + 1); this.mesh.frustumCulled = false; this.mesh.count = 0; this.mesh.instanceMatrix.setUsage(T.DynamicDrawUsage); register(g.pipe, this.mesh, { cast: 0 }); g.pipe.scene.add(this.mesh);
    this.m = Array.from({ length: N }, () => ({ p: v(), v: v(), up: 0, next: R() * 3, sc: 1.15 + R() * 0.55, yaw: 0 }));
  }
  /** somewhere deep, ahead of you, close enough to see from the saddle */
  settle() { const g = this.g, F = g.dragon.F, D = g.birds; for (let i = 0; i < 16; i++) { const an = F.heading + (R() - 0.5) * (i < 9 ? 1.1 : 5), d = 260 + R() * 340, x = F.pos.x + Math.sin(an) * d, z = F.pos.z + Math.cos(an) * d; if (D.deep(x, z) && D.deep(x + 26, z) && D.deep(x - 26, z) && D.deep(x, z + 26) && D.deep(x, z - 26) && D.rafts.every((r) => r.st === 'none' || Math.hypot(r.c.x - x, r.c.z - z) > 120)) { this.c.set(x, LAKE, z); this.st = 'here'; this.t = 0; for (const m of this.m) { m.up = 0; m.next = R() * 2.5; } return; } } this.wait = 6; }
  splash(x, z, k) { const P = this.g.parts; for (let i = 0; i < 7 * k; i++) P.add(K.SPRAY, x, LAKE + 0.08, z, (R() - 0.5) * 2.6 * k, 1.4 + R() * 2.2 * Math.sqrt(k), (R() - 0.5) * 2.6 * k, { life: 0.8, s0: 0.12, s1: 0.75, a: 0.55, g: 6, drag: 1 }); }
  update(dt) {
    const g = this.g, F = g.dragon.F, fly = F.mode === 'air' && !g.foot?.on; this.t += dt; let n = 0;
    if (this.st === 'none') { if ((this.wait -= dt) < 0) { this.wait = 5; if (fly && F.pos.y < 330 && g.sky.night < 0.85 && g.birds) this.settle(); } }
    else {
      const D = Math.hypot(F.pos.x - this.c.x, F.pos.z - this.c.z); if (D > 900 || this.t > 200) { this.st = 'none'; this.wait = 20 + R() * 40; }
      if (D < 330 && fly && F.pos.y < LAKE + 160) g.ui.teach('fish', 'Fish, leaping. Come in <b>low</b> over them.', 'Fish, leaping. Come in <b>low</b> over them.', 5);
      for (const m of this.m) {
        if (!m.up) { if ((m.next -= dt) < 0) { const an = R() * TAU, r = Math.sqrt(R()) * 15; m.up = 1; m.yaw = R() * TAU; const s = 2.6 + R() * 2.2, vy = 4.4 + R() * 2.4; m.p.set(this.c.x + Math.cos(an) * r, LAKE - 0.2, this.c.z + Math.sin(an) * r); m.v.set(Math.sin(m.yaw) * s, vy, Math.cos(m.yaw) * s); this.splash(m.p.x, m.p.z, 1); if (D < 160) g.sound?.play('water_tip', { at: m.p.toArray(), ref: 12, vol: 0.5, rate: 1.3 }); } continue; }
        m.v.y -= G * dt; m.p.addScaledVector(m.v, dt); if (m.p.y < LAKE - 0.4 && m.v.y < 0) { this.splash(m.p.x, m.p.z, 1.3); m.up = 0; m.next = 0.6 + R() * 3.4; continue; }
        e.set(-Math.atan2(m.v.y, Math.hypot(m.v.x, m.v.z)) * 0.9, m.yaw, Math.sin(this.t * 9 + m.sc * 20) * 0.35); M.compose(m.p, q.setFromEuler(e), s1.setScalar(m.sc)); this.mesh.setMatrixAt(n++, M);
      }
      if (this.st === 'here' && fly && !this.held && F.speed > 14) { const h = g.dragon.rig.b.head.getWorldPosition(a); if (Math.hypot(h.x - this.c.x, h.z - this.c.z) < 17 && F.pos.y < LAKE + 9.5) this.take(h); }
    }
    if (this.held) { const L = this.held; L.t += dt; const hd = g.dragon.rig.b.head; g.dragon.rig.jaw = Math.max(g.dragon.rig.jaw, L.t < 1.5 ? 0.42 : 0.5 * Math.max(0, Math.sin(L.t * 9)) * (L.t < 2.6 ? 1 : 0)); if (L.t < 1.7) { hd.getWorldPosition(a); b.copy(F.vel).normalize(); a.addScaledVector(b, 1.15); a.y -= 0.72; e.set(0, F.heading + Math.PI / 2, Math.sin(L.t * 24) * 0.4 * Math.max(0, 1 - L.t)); M.compose(a, q.setFromEuler(e), s1.setScalar(1.9)); this.mesh.setMatrixAt(n++, M); } else if (!L.ate) { L.ate = 1; g.sound?.dragon('eat', { vol: 0.8 }, g.dragon); } if (L.t > 3.2) this.held = null; }
    this.mesh.count = n; this.mesh.visible = n > 0; if (n) this.mesh.instanceMatrix.needsUpdate = true;
  }
  take(h) {
    const g = this.g, D = g.dragon, F = D.F; this.held = { t: 0 }; this.n++; this.st = 'none'; this.wait = 70 + R() * 70; for (let i = 0; i < 3; i++) this.splash(h.x + (R() - 0.5) * 3, h.z + (R() - 0.5) * 3, 2.6); g.sound?.dragon('jaw_snap', { vol: 1 }, D); g.sound?.play('water_plunge', { vol: 0.7 }); g.rig.hit(0.25);
    D.hp = clamp(D.hp + 0.35); D.breath.tank = 1; g.bond.gain('feed'); if (this.n <= SAID.length) g.say(SAID[this.n - 1], 4.5); g.onDeed?.('fish', {});
  }
}
