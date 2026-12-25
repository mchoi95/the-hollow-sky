// What the land sounds like when nothing is happening: leaves, water, birds at first light, insects at night, a market, an owl.
// It is quiet on purpose, and it thins out with speed and height, so that slowing down and coming low is worth something.
import { clamp, smooth, lerp } from '../core/math.js';
const R = Math.random;
export class Scape {
  constructor(s) { this.s = s; this.k = { wood: 0, lake: 0, gy: 0 }; this.n = 0; this.owl = 14; this.crow = 20; this.pass = 0; this.h0 = null; this.toll = []; this.v = {}; }
  /** a slow look around: how much forest, how near the shore, which town */
  look(c) {
    const g = this.s.g, T = g.terr, k = this.k; let w = 0, l = 0; for (let i = 0; i < 9; i++) { const r = i ? (i % 2 ? 34 : 80) : 0, a = i * 0.785, x = c.x + Math.cos(a) * r, z = c.z + Math.sin(a) * r; w += T.maskAt(x, z, 0) * (r > 40 ? 0.7 : 1); if (T.waterAt(x, z) > T.heightAt(x, z)) l = Math.max(l, r < 1 ? 1 : r < 40 ? 0.9 : 0.5); }
    k.wood = clamp(w / 4.2); k.lake = l; k.gy = T.surfaceAt(c.x, c.z); k.town = g.villages?.nearest(c); let f = null, fd = 1e9; for (const q of g.falls?.list || []) { const d = Math.hypot(q.p.x - c.x, q.p.z - c.z); if (d < fd) { fd = d; f = q; } } k.fall = fd < 1500 ? f : null;
  }
  /** eased levels, so nothing switches on */
  bed(key, want, dt, o) { const v = (this.v[key] = lerp(this.v[key] || 0, want, 1 - Math.exp(-dt * 0.9))); this.s.loop(key, v < 0.006 ? 0 : v, o); }
  update(dt) {
    const s = this.s, g = s.g, c = g.cam.position, F = g.dragon.F, fly = F.mode === 'air' && !g.foot?.on, k = this.k; if (!g.terr || !g.villages) return; if ((this.n -= dt) < 0) { this.n = 0.4; this.look(c); }
    const H = g.sky.hour, night = g.sky.night, up = c.y - k.gy, slow = fly ? lerp(1, 0.10, smooth(16, 52, F.speed)) : 1, low = smooth(150, 14, up) * slow, dry = 1 - 0.85 * g.W.rain, wind = g.wx?.c.w ?? 3, snow = smooth(g.W.snowLine - 90, g.W.snowLine + 50, c.y), hush = smooth(0.02, 0.4, g.pipe.fx.hush || 0), green = 1 - snow;
    this.bed('amb_forest_loop', k.wood * low * green * (0.5 + 0.08 * wind) * (1 - 0.6 * hush), dt);
    this.bed('amb_dawn_birds_loop', low * green * dry * (0.35 + 0.65 * k.wood) * (1 - hush) * (smooth(4.3, 5.6, H) * smooth(10, 8, H) + 0.28 * smooth(8, 9.5, H) * smooth(18.6, 17, H) * k.wood), dt);
    this.bed('amb_lake_loop', k.lake * smooth(55, 4, up) * slow * 1.1, dt);
    this.bed('amb_night_loop', night * low * green * dry * (1 - hush) * 1.25, dt); // the insects stop before anything comes. That is the warning
    this.bed('amb_waterfall_loop', k.fall ? 1 : 0, dt, k.fall ? { at: [k.fall.p.x + k.fall.d.x * 12, clamp(c.y, k.fall.p.y - k.fall.h, k.fall.p.y), k.fall.p.z + k.fall.d.z * 12], ref: 46 } : {});
    this.bed('weather_storm_loop', smooth(6.5, 11.5, wind) * 0.8 * (1 - 0.5 * hush), dt); this.bed('weather_snow_wind_loop', snow * smooth(260, 20, up) * (fly ? 0.35 : 0.75), dt);
    const t = k.town, T = t && t.d < 260 ? t.t : null, N = T?.nodes, calm = T && !T.raid; const at = (q) => q && { at: [q.x, q.y + 1.5, q.z] };
    const mk = N && (N.stalle || N.stallw || N.s3), inn = N && (N.inn || N.fire), hearth = N && (N.forge || N.fire); // Lowlantern does not speak after dark
    this.bed('people_market_loop', calm && mk ? smooth(7.4, 9, H) * smooth(18.2, 16.8, H) * dry * 0.9 : 0, dt, { ...at(mk), ref: 13 }); this.bed('people_murmur_loop', calm && inn && T.name !== 'lowlantern' && T.name !== 'ashgrave' ? smooth(17.2, 18.4, H) * smooth(23.4, 22.4, H) : 0, dt, { ...at(inn), ref: 8 });
    this.bed('amb_fire_hearth_loop', calm && hearth && T.name !== 'ashgrave' ? 0.9 : 0, dt, { ...at(hearth), ref: 5 });
    const ash = T?.name === 'ashgrave'; this.bed('life_crows_loop', ash ? (1 - night) * dry * 0.7 : 0, dt, ash ? { at: [T.x, k.gy + 24, T.z], ref: 40 } : {});
    if ((this.owl -= dt) < 0) { this.owl = 22 + R() * 50; if (night > 0.5 && k.wood > 0.15 && low > 0.25 && !hush && g.W.rain < 0.3) { const a = R() * 6.28, r = 30 + R() * 60; s.play('amb_owl', { at: [c.x + Math.cos(a) * r, k.gy + 9, c.z + Math.sin(a) * r], ref: 30, rev: 0.45, late2: 1 }); } }
    if ((this.crow -= dt) < 0) { this.crow = 35 + R() * 80; if (night < 0.2 && low > 0.25 && dry > 0.6 && !snow) { const a = R() * 6.28, r = 25 + R() * 70; s.play('life_crow', { at: [c.x + Math.cos(a) * r, k.gy + 16, c.z + Math.sin(a) * r], ref: 22, rev: 0.25, vol: 0.7, late2: 1 }); } }
    this.hours(H); this.near(dt, F, fly);
  }
  /** once Grandmother hangs true again, Tolven keeps the hours, and you can hear them from a long way off */
  hours(H) {
    const g = this.s.g, h = Math.floor(H); if (this.h0 === null) this.h0 = h; if (h !== this.h0) { const step = (h - this.h0 + 24) % 24; this.h0 = h; const n = { 6: 1, 9: 2, 12: 3, 15: 2, 18: 1, 21: 1 }[h]; if (n && step === 1 && g.bells?.lit[0]) for (let i = 0; i < n; i++) this.toll.push(g.t + i * 4.2); }
    const eve = H > 19.3 && H < 20; if (eve && !this.eve && this.eve !== undefined && (g.threat || 0) < 0.1 && !g.talk) this.s.mus?.phrase('sting_nightfall', 0.6); this.eve = eve;
    if (this.toll.length && g.t > this.toll[0]) { const late = g.t - this.toll.shift(), T = g.villages.towns.tolven, c = g.cam.position, d = Math.hypot(T.x - c.x, T.z - c.z); if (late < 3 && d > 260 && !(g.pipe.fx.hush > 0.2)) this.s.play('bell_distant', { at: [T.x, T.y ?? c.y, T.z], ref: 420, vol: 0.9, late2: 1, rev: 0.3 }); }
  }
  /** something solid goes by close, on one side */
  near(dt, F, fly) {
    if ((this.pass -= dt) > 0 || !fly || F.speed < 30) return; const g = this.s.g, p = F.pos, rx = -Math.cos(F.heading), rz = Math.sin(F.heading); for (const q of [1, -1]) for (const r of [13, 19]) { const x = p.x + rx * r * q, z = p.z + rz * r * q; if (g.terr.heightAt(x, z) > p.y + 1.5 || g.places.solidAt(x, p.y, z)) { this.pass = 0.8 + R() * 0.5; this.s.play('flight_pass', { vol: clamp(F.speed / 75, 0.35, 1.1) * (r < 15 ? 1 : 0.6), pan: q * 0.75 }); return; } } this.pass = 0.06;
  }
}
