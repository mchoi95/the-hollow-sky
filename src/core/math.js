import { Vector3, Quaternion } from 'three';
export const TAU = Math.PI * 2;
export const clamp = (x, a = 0, b = 1) => (x < a ? a : x > b ? b : x);
export const lerp = (a, b, t) => a + (b - a) * t;
export const smooth = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
/** frame-rate independent approach: `rate` = how quickly (1/s) the gap closes */
export const damp = (a, b, rate, dt) => a + (b - a) * (1 - Math.exp(-rate * dt));
export const dampV = (v, t, rate, dt) => v.lerp(t, 1 - Math.exp(-rate * dt));
export const wrapPi = (a) => { a = (a + Math.PI) % TAU; if (a < 0) a += TAU; return a - Math.PI; };
export const dampAngle = (a, b, rate, dt) => a + wrapPi(b - a) * (1 - Math.exp(-rate * dt));
export const pick = (arr, r = Math.random) => arr[Math.floor(r() * arr.length) % arr.length];
/** seeded generator */
export function rng(seed) {
  let s = (seed >>> 0) || 1;
  const f = () => { s = (s + 0x6d2b79f5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  f.range = (a, b) => a + (b - a) * f(); f.int = (n) => Math.floor(f() * n); f.pick = (a) => a[Math.floor(f() * a.length)];
  f.sign = () => (f() < 0.5 ? -1 : 1);
  return f;
}
export const hash2 = (x, y) => { let h = Math.imul(x | 0, 374761393) + Math.imul(y | 0, 668265263); h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
export function vnoise(x, y) {
  const ix = Math.floor(x), iy = Math.floor(y); let fx = x - ix, fy = y - iy; fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy);
  return lerp(lerp(hash2(ix, iy), hash2(ix + 1, iy), fx), lerp(hash2(ix, iy + 1), hash2(ix + 1, iy + 1), fx), fy);
}
export const fbm = (x, y, o = 4) => { let v = 0, a = 0.5; for (let i = 0; i < o; i++) { v += a * vnoise(x, y); x *= 2.03; y *= 2.03; a *= 0.5; } return v; };
/** critically-damped-ish spring with overshoot control. s={x,v} */
export function spring(s, target, freq, ratio, dt) {
  const n = Math.max(1, Math.ceil(dt / 0.02)), h = dt / n, w = freq * TAU;
  for (let i = 0; i < n; i++) { s.v += (w * w * (target - s.x) - 2 * ratio * w * s.v) * h; s.x += s.v * h; }
  return s.x;
}
export class Spring3 {
  constructor(f, r) { this.x = new Vector3(); this.v = new Vector3(); this.f = f; this.r = r; this._a = new Vector3(); }
  update(t, dt) { const n = Math.max(1, Math.ceil(dt / 0.02)), h = dt / n, w = this.f * TAU; for (let i = 0; i < n; i++) { this._a.copy(t).sub(this.x).multiplyScalar(w * w).addScaledVector(this.v, -2 * this.r * w); this.v.addScaledVector(this._a, h); this.x.addScaledVector(this.v, h); } return this.x; }
}
export const V = (x = 0, y = 0, z = 0) => new Vector3(x, y, z);
export const Q = () => new Quaternion();
export const UP = new Vector3(0, 1, 0);
export const yawOf = (d) => Math.atan2(d.x, d.z);
