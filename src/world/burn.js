import { K } from '../gfx/parts.js';
import { clamp, smooth } from '../core/math.js';
const R = Math.random, FLAME = { life: 0.8, s0: 0.5, s1: 1.2, a: 1, g: -3, drag: 1, wind: 0.4 }, SMK = [0.10, 0.095, 0.09];
/** Fire as a living thing: it climbs, spreads through dry grass, eats roofs, hates rain and lake water. */
export class Burn {
  constructor(g) { this.g = g; this.list = []; }
  /** o: x z y? r size, fuel seconds, on(done), house */
  light(x, z, r, o = {}) {
    const g = this.g; const y = o.y ?? g.terr.heightAt(x, z); if (!o.y && g.terr.waterAt(x, z) > y) return null; for (const b of this.list) if (!b.house && !o.house && Math.hypot(b.x - x, b.z - z) < (b.r + r) * 0.55) { b.fuel = Math.max(b.fuel, o.fuel || 6); b.r = Math.min(6, b.r + 0.05); return b; }
    if (this.list.length > 40) return null; const b = { x, y, z, r, fuel: o.fuel || 5 + R() * 6, t: 0, acc: 0, k: 0, spread: 0, ...o }; b.lamp = g.lights.add({ x, y: y + r * 0.9 + 0.5, z, c: [1, 0.42, 0.10], i: 14 * r + 10, r: 16 + r * 6, flick: 1, size: 1.6 + r * 1.3, glow: 0.8, rate: 3, big: r > 3 }); if (r > 1.6) b.plume = g.plumes.add({ x, y: y + r, z, h: 60 + r * 28, w: 1.2 + r * 0.9, a: 0.62, dark: 0.85, glow: 1, once: true, rate: 0.25 }); this.list.push(b); return b;
  }
  /** water, rain, wingbeats: k in fire-seconds */
  douse(x, y, z, rad, k) { let hit = 0; for (const b of this.list) { const d = Math.hypot(b.x - x, b.z - z); if (d < rad + b.r && Math.abs(b.y - y) < 40) { b.fuel -= k; hit++; b.wet = 1.5; } } return hit; }
  at(x, y, z) { let h = 0; for (const b of this.list) { const d = Math.hypot(b.x - x, b.z - z); if (d < b.r * 1.1 && Math.abs(b.y + b.r * 0.6 - y) < b.r * 1.6 + 1) h = Math.max(h, b.k); } return h; }
  update(dt) {
    const g = this.g, P = g.parts, c = g.cam.position, rain = g.W.rain, n0 = g.q.parts > 3000 ? 1 : 0.55; for (let i = this.list.length - 1; i >= 0; i--) {
      const b = this.list[i]; b.t += dt; b.fuel -= dt * (1 + rain * 5 * (b.house ? 0.25 : 1)); b.wet = Math.max(0, (b.wet || 0) - dt); b.k = clamp(b.k + dt * (b.fuel > 0 ? 0.7 : -0.6)); b.lamp.on = b.fuel > 0; if (b.plume) { b.plume.on = b.fuel > 0; b.plume.glow = b.k * (b.gk ?? 1); }
      if (b.fuel <= 0 && b.k <= 0) { g.lights.remove(b.lamp); if (b.plume) b.plume.on = false; b.done?.(b); this.list.splice(i, 1); continue; }
      b.tick?.(dt, b); const d = Math.hypot(b.x - c.x, b.y - c.y, b.z - c.z); if (d < 420) { const lod = smooth(420, 40, d); b.acc += dt * (6 + 9 * b.r) * b.k * (0.25 + 0.75 * lod) * n0; while (b.acc > 1) { b.acc--; const a = R() * 6.28, q = Math.sqrt(R()) * b.r, x = b.x + Math.cos(a) * q, z = b.z + Math.sin(a) * q, y = b.y + R() * b.r * (b.house ? 1.1 : 0.25), s = (0.45 + 0.5 * b.r * R()) * (1.4 - 0.5 * lod); P.add(K.FIRE, x, y, z, (R() - 0.5) * 1.2, 1.5 + R() * 2.2 + b.r * 0.6, (R() - 0.5) * 1.2, { ...FLAME, life: 0.6 + R() * 0.6, s0: s, s1: s * 1.7 }); if (R() < 0.30) P.add(K.SPARK, x, y + 1, z, (R() - 0.5) * 3, 3 + R() * 5, (R() - 0.5) * 3, { life: 1 + R() * 1.6, s0: 0.035, a: 5, c: [1, 0.45, 0.08], g: -0.8, drag: 0.6, wind: 0.9 }); if (R() < 0.35) P.add(K.SMOKE, x, y + b.r + 1, z, 0, 3 + R() * 2, 0, { life: 2.4 + R() * 1.5, s0: s * 1.6, s1: s * 5, a: 0.42, c: SMK, g: -0.5, drag: 0.4, wind: 0.8 }); if (b.wet > 0 && R() < 0.6) P.add(K.DUST, x, y + 0.5, z, 0, 3 + R() * 3, 0, { life: 2, s0: 1.2, s1: 5, a: 0.4, c: [1, 1, 1.02], g: -0.6, drag: 0.6, wind: 0.6 }); } }
      if (!b.house) { b.mk = (b.mk || 0) - dt; if (b.mk < 0) { b.mk = 0.5; g.marks.add(b.x, b.z, b.r * 1.25 + 1.6, 0.14, 0.16); } b.spread += dt; if (b.spread > 1.6 && b.fuel > 1.5 && !rain && g.W.wet < 0.3) { b.spread = 0; const w = g.G.uWind.value, a = Math.atan2(w.z, w.x) + (R() - 0.5) * 2.2, q = b.r + 1.2 + R() * 1.6, x = b.x + Math.cos(a) * q, z = b.z + Math.sin(a) * q; if (g.terr.maskAt(x, z, 2) < 0.4 && g.terr.heightAt(x, z) < 520 && R() < 0.55 && (b.gen || 0) < 5) { const nb = this.light(x, z, clamp(b.r * (0.8 + R() * 0.3), 0.5, 2), { fuel: 3 + R() * 5, gen: (b.gen || 0) + 1 }); if (nb) g.marks.scar(x, z, 3.4, g.day || 0); } } }
    }
  }
}
