import * as T from 'three';
import { TAU, clamp, vnoise } from '../core/math.js';
const v = () => new T.Vector3(), a = v(), b = v();
export const LAY = { stone: 0, timber: 2, thatch: 6, turf: 7, cloth: 14 };
/** a growing pile of skin and hair, turned into one mesh at the end */
export class Hide {
  constructor() { this.p = []; this.u = []; this.c = []; this.l = []; this.i = []; this.n = null; this.weld = []; }
  /** skin round a bent spine. rad(t, a) -> [across, up]. moss 0..1 */
  sweep(pts, rad, rings, segs, o = {}) {
    const C = new T.CatmullRomCurve3(pts.map((q) => new T.Vector3(...q))), b0 = this.p.length / 3, up0 = new T.Vector3(...(o.up || [0, 1, 0])), S = v(), U = v(), X = v(), P = v(), len = C.getLength(), sd = o.seed || 0;
    for (let i = 0; i <= rings; i++) { const t = i / rings; C.getPoint(t, P); C.getTangent(t, X); S.crossVectors(up0, X).normalize(); U.crossVectors(X, S); for (let j = 0; j <= segs; j++) { const an = (j % segs) / segs * TAU, ca = Math.cos(an), sa = Math.sin(an), [rx, ry] = rad(t, an), m = (rx + ry) / 2; const q = t * len, w = o.rough ?? 0.1, f = o.f || 1; const rg = 1 - Math.abs(vnoise(ca * 3.1 * f + sd + q * 0.05, sa * 3.1 * f + q * 0.16 * f + sd * 3) * 2 - 1), n = (rg * rg - 0.45) * w * m + (vnoise(ca * 7 + q * 0.5 + sd, sa * 7 + q * 0.23) - 0.5) * w * 0.6 * m; P.x += 0; this.p.push(P.x + S.x * ca * (rx + n) + U.x * sa * (ry + n), P.y + S.y * ca * (rx + n) + U.y * sa * (ry + n), P.z + S.z * ca * (rx + n) + U.z * sa * (ry + n)); this.u.push(j / segs * Math.max(1, Math.round(m * TAU / (o.tu || 2.2))), q / (o.tv || 2.6)); this.c.push(clamp((o.ao ?? 0.9) * (0.62 + 0.55 * rg) * (0.8 + 0.2 * sa)), o.moss ?? 0.4, 0, 1); this.l.push(o.lay ?? LAY.timber); } }
    const W = segs + 1; for (let i = 0; i < rings; i++) { this.weld.push([b0 + i * W, b0 + i * W + segs]); for (let j = 0; j < segs; j++) { const q = b0 + i * W + j; this.i.push(q, q + 1, q + W, q + 1, q + W + 1, q + W); } } this.weld.push([b0 + rings * W, b0 + rings * W + segs]); return C;
  }
  /** a hank of hair or moss, or a rag: hangs from p, leans out along o */
  hank(p, out, L, w, lay, seed, lean = 0.12) { const n = 3, b0 = this.p.length / 3, s = [out[2], 0, -out[0]], l = Math.hypot(s[0], s[2]) || 1, u0 = seed * 7.3 % 5; for (let i = 0; i <= n; i++) { const t = i / n, q = w * (1 - 0.35 * t * t) / 2, x = p[0] + out[0] * (lean * L * Math.sin(t * 1.9)), z = p[2] + out[2] * (lean * L * Math.sin(t * 1.9)), y = p[1] - L * t + 0.1 * L * Math.sin(t * 3); for (const e of [-1, 1]) { this.p.push(x + s[0] / l * q * e, y, z + s[2] / l * q * e); this.u.push(u0 + (e + 1) * w * 0.28, t * L * 0.34); this.c.push(0.55 + 0.45 * t, lay === LAY.cloth ? 0 : 0.35, 0.02 + 0.98 * t, 1); this.l.push(lay); } if (i < n) { const o = b0 + i * 2; this.i.push(o, o + 1, o + 2, o + 1, o + 3, o + 2); } } }
  geo() { const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(this.p, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(this.u, 2)); g.setAttribute('aCol', new T.Float32BufferAttribute(this.c, 4)); g.setAttribute('aLayer', new T.Float32BufferAttribute(this.l, 1)); g.setIndex(this.i); g.computeVertexNormals(); const N = g.attributes.normal; for (const [x, y] of this.weld) { a.fromBufferAttribute(N, x).add(b.fromBufferAttribute(N, y)).normalize(); N.setXYZ(x, a.x, a.y, a.z); N.setXYZ(y, a.x, a.y, a.z); } return g; }
}
/** rounds off the end of a sweep: a is how much of its length the cap takes */
export const cap = (t, a, e = 0) => { const q = Math.min(1, a ? t / a : 1), w = Math.min(1, e ? (1 - t) / e : 1); return Math.max(0.06, Math.sqrt(1 - (1 - q) ** 2) * Math.sqrt(1 - (1 - w) ** 2)); };
