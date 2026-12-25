import * as T from 'three';
import { K } from '../gfx/parts.js'; import { smooth } from '../core/math.js';
const R = Math.random, p = new T.Vector3(), q = new T.Quaternion(), s = new T.Vector3(), E = new T.Euler();
/** the pieces that never fell the rest of the way: they turn, they hum, and they shed a little light */
export class Rind {
  constructor(g) { this.g = g; this.t = 0; this.loose = []; g.villages.onTown((n, t) => { if (n !== 'wilds') return; this.at = t.plan.rind; this.loose = t.items.filter((e) => e.drift); }); }
  update(dt) {
    if (!this.at) return; const g = this.g, c = g.cam.position; this.t += dt; const [x, y, z] = this.at, d = Math.hypot(c.x - x, c.y - y, c.z - z); if (d > 4600) return;
    for (const e of this.loose) { const u = this.t * 0.021 * e.drift, b = e.dy0; E.set(Math.sin(u * 0.8 + b) * 0.35, e.yaw + u, Math.sin(u * 0.63 + b * 2) * 0.3, 'YXZ'); (e.m ??= new T.Matrix4()).compose(p.set(e.x, e.y + Math.sin(this.t * 0.11 * e.drift + b) * 3.5, e.z), q.setFromEuler(E), s.setScalar(e.s)); }
    const k = smooth(420, 60, d); g.sound?.loop('amb_rind_loop', k * 0.8, { at: this.at, ref: 160 }); if (k > 0 && g.sky.night > 0.2 && R() < dt * 26 * k) { const e = R() < 0.4 ? { x, y, z, s: 1 } : this.loose[Math.floor(R() * this.loose.length)]; if (e) g.parts.add(K.SPARK, e.x + (R() - 0.5) * 26 * e.s, e.y - R() * 4, e.z + (R() - 0.5) * 9, (R() - 0.5) * 0.6, -0.4 - R(), (R() - 0.5) * 0.6, { life: 5, s0: 0.05, a: 2.2, c: [1, 0.86, 0.55], g: 0.02, drag: 0.2 }); }
  }
}
