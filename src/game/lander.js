import * as T from 'three';
import { clamp, wrapPi } from '../core/math.js';
const p = new T.Vector3(), n = new T.Vector3();
/** "It will find a place to put its feet." One tap on Land: it picks dry, open, level ground, ahead of you if it can, and takes you there. Thumb on the stick: you choose. */
export class Lander {
  constructor(g) { this.g = g; this.at = null; this.t = 0; this.wait = 0; }
  /** can something this big stand here? */
  good(x, z) { const g = this.g, T_ = g.terr; if (Math.hypot(x, z) > 3000) return 0; const h = T_.heightAt(x, z); if (h < 60) return 0; for (let i = 0; i < 6; i++) { const a = i * 1.047, u = x + Math.cos(a) * 6, v = z + Math.sin(a) * 6; if (T_.waterAt(u, v) > T_.heightAt(u, v) + 0.25) return 0; } T_.normalAt(x, z, n, 4); if (n.y < 0.9) return 0; for (let i = 0; i < 5; i++) if (g.places.solidAt(x + Math.cos(i * 1.257) * 4 * (i > 0), h + 1.5, z + Math.sin(i * 1.257) * 4 * (i > 0))) return 0; let k = 0; g.veg.near?.(x, z, 7, () => k++); return k ? 0 : n.y; }
  find() { const g = this.g, F = g.dragon.F, hs = Math.max(18, F.speed); let b = null, bs = 1e9; const h = Math.max(0, F.h), d0 = clamp(h * 1.25 + 30, 45, 620); for (let r = d0; r < 1500; r = r * 1.14 + 8) { if (r / 70 > bs) break; for (let i = 0; i < 18; i++) { const o = (i % 2 ? 1 : -1) * Math.ceil(i / 2) * 0.349, x = F.pos.x + Math.sin(F.heading + o) * r, z = F.pos.z + Math.cos(F.heading + o) * r, s = r / 70 + Math.abs(o) * 1.7 * clamp(hs / 40, 0.5, 1.6); if (s >= bs || !this.good(x, z)) continue; bs = s; b = { x, z }; } } return b; }
  start() { this.t = 0; this.wait = 0; this.big = this.giant(); this.at = this.big ? null : this.find(); this.go = null; }
  /** something enormous and alive close by: that is what you meant */
  giant() { const g = this.g, F = g.dragon.F, o = []; if (g.walker?.built && g.walker.root.visible) o.push(g.walker.pos); if (g.whales?.on) for (const w of g.whales.pod) if (w.o[3] >= 0.5) o.push(w.p); let b = null, bd = 150; for (const q of o) { const d = Math.hypot(q.x - F.pos.x, q.z - F.pos.z), dy = F.pos.y - q.y; if (d < bd && dy > -14 && dy < 130) { bd = d; b = q; } } return b; }
  top(q) { let y = -1e9; for (const f of this.g.backs) y = Math.max(y, f(q.x, q.z, q.y + 30)); return y; }
  /** a long easy curve that ends standing on something that will not stand still */
  settle(w, dt) { const g = this.g, F = g.dragon.F, q = this.big, y = this.top(q); if (y < -1e8) { this.start(); return w; } const G_ = (this.go ??= { t: 0, p: F.pos.clone(), v: F.vel.clone(), d: clamp(Math.hypot(q.x - F.pos.x, q.y - F.pos.y, q.z - F.pos.z) / 24, 1.8, 6) }); G_.t += dt; const u = clamp(G_.t / G_.d), s = u * u * (3 - 2 * u), k = G_.d * 0.4 * (1 - Math.exp(-G_.t / (G_.d * 0.4))); p.copy(G_.p).addScaledVector(G_.v, k); n.set(q.x, y + 0.1 + 9 * (1 - u) * (1 - u), q.z); const ox = F.pos.x, oy = F.pos.y, oz = F.pos.z; F.pos.lerpVectors(p, n, s); n.set(F.pos.x - ox, F.pos.y - oy, F.pos.z - oz).divideScalar(Math.max(dt, 1e-3)); F.vel.lerp(n.clampLength(8, 90), 1 - Math.exp(-9 * dt)); if (u >= 1) { this.big = this.go = null; F.pos.y = y; F.touch(y, F.speed, { land: true }); F.gs = 0; return { ...w, x: 0, y: 0, flap: false, dive: false, land: true }; } return { ...w, x: 0, y: 0, flap: false, dive: false, land: u > 0.5, still: true }; }
  /** changes what the hands ask for while it is bringing you down */
  steer(w, dt) {
    const g = this.g, F = g.dragon.F; if (!g.landing || F.mode !== 'air') { this.on = false; return w; } if (!this.on) { this.on = true; this.start(); } this.t += dt;
    if (Math.hypot(w.x, w.y) > 0.25) { this.wait = 0.8; this.at = this.big = this.go = null; return w; } if (this.wait > 0) { this.wait -= dt; if (this.wait <= 0) this.start(); return w; } if (this.big) return this.settle(w, dt);
    if (!this.at || this.t > 60) return w; this.re = (this.re || 0) - dt; p.set(this.at.x, g.terr.heightAt(this.at.x, this.at.z), this.at.z);
    const dx = p.x - F.pos.x, dz = p.z - F.pos.z, d = Math.hypot(dx, dz), H = F.pos.y - p.y, e = wrapPi(Math.atan2(dx, dz) - F.heading), away = Math.abs(e);
    // too high or facing the wrong way to make this one: choose another further on, rather than circling over it
    if (this.re < 0 && ((d < 70 && H > 55) || (d < 110 && away > 1.3 && H > 25))) { this.re = 3; const q = this.find(); if (q) this.at = q; return w; }
    const x = clamp(-e * 1.7, -1, 1); if (H < 42 && d < 34 + H * 1.3) return { ...w, x, y: 0, flap: false, dive: false, land: true };
    const pi = Math.atan2(-(H - 14), Math.max(d - 30, 12)), stoop = pi < -0.62 && F.h > 110; return { ...w, x, y: clamp(pi / 0.9, -0.95, 0.9), flap: pi > 0.1 || F.speed < 22, dive: stoop, land: false };
  }
}
