import * as T from 'three';
import { clamp, damp } from '../core/math.js';
const v = () => new T.Vector3(), at = v(), p = v(), el = (t, c, h) => { const e = document.createElement(t); if (c) e.className = c; if (h) e.innerHTML = h; return e; };
/** Stop and look. The world holds its breath; you walk round it. */
export class Photo {
  constructor(g) {
    this.g = g; g.photo = this; this.on = false; this.ptr = new Map(); const w = (this.el = el('div', 'photo')); const bar = el('div', 'bar'); this.lab = el('label', '', '<span>The hour</span>'); this.sl = el('input'); Object.assign(this.sl, { type: 'range', min: 0, max: 24, step: 0.05 }); this.sl.setAttribute('aria-label', 'The hour'); this.lab.append(this.sl); const save = el('button', 'btn', 'Keep the picture'), go = el('button', 'btn', 'Carry on'); bar.append(this.lab, save, go); w.append(bar); document.body.append(w); this.save = save;
    go.addEventListener('click', () => this.toggle()); save.addEventListener('click', () => this.keep()); this.sl.addEventListener('input', () => { g.sky.hour = +this.sl.value % 24; this.dirty = 2; }); addEventListener('keydown', (e) => { if (this.on && (e.code === 'KeyP' || e.code === 'Escape')) { e.stopImmediatePropagation(); this.toggle(); } }, true);
    w.addEventListener('pointerdown', (e) => { if (e.target !== w) return; w.setPointerCapture(e.pointerId); this.ptr.set(e.pointerId, [e.clientX, e.clientY]); }); const up = (e) => this.ptr.delete(e.pointerId); w.addEventListener('pointerup', up); w.addEventListener('pointercancel', up);
    w.addEventListener('pointermove', (e) => { const q = this.ptr.get(e.pointerId); if (!q) return; const dx = e.clientX - q[0], dy = e.clientY - q[1]; if (this.ptr.size === 1) { this.yaw -= dx * 0.0062; this.pit = clamp(this.pit + dy * 0.0052, -1.2, 1.35); } else { const o = [...this.ptr].find(([k]) => k !== e.pointerId)[1], d0 = Math.hypot(q[0] - o[0], q[1] - o[1]), d1 = Math.hypot(e.clientX - o[0], e.clientY - o[1]); if (d0 > 10) this.dist = clamp(this.dist * d0 / Math.max(d1, 10), 1.3, 90); this.lift = clamp(this.lift + dy * 0.004 * Math.min(this.dist, 20), -4, 14); } q[0] = e.clientX; q[1] = e.clientY; this.dirty = Math.max(this.dirty, 1); });
    w.addEventListener('wheel', (e) => { e.preventDefault(); this.dist = clamp(this.dist * Math.exp(e.deltaY * 0.0012), 1.3, 90); }, { passive: false });
  }
  toggle() {
    const g = this.g; if (!this.on && (g.talk || g.bells?.pulling || !g.ready)) return; this.on = !this.on; document.body.classList.toggle('still', this.on); this.ptr.clear(); if (!this.on) { if (Math.abs(g.sky.hour - this.h0) > 1e-4) { g.sky.hour = this.h0; g.terr.shFull = true; g.clouds.fresh = true; } g.cam.fov = this.fov0; g.cam.updateProjectionMatrix(); return; }
    this.h0 = g.sky.hour; this.fov0 = g.cam.fov; this.sl.value = this.h0; this.lift = 0; this.dirty = 0; const c = g.cam.position; this.target(at); p.copy(c).sub(at); this.dist = this.d = clamp(p.length(), 2.2, 40); this.yaw = this.y = Math.atan2(p.x, p.z); this.pit = this.q = Math.asin(clamp(p.y / p.length(), -1, 1)); this.l = 0; this.look0 = at.clone();
  }
  /** the rider's face on foot, the shoulders of the dragon in the saddle */
  target(o) { const g = this.g; if (g.foot?.on) { o.copy(g.foot.pos); o.y += 1.5; } else o.copy(g.dragon.F.pos).setY(g.dragon.F.pos.y + 2.4); return o; }
  frame(dt) {
    const g = this.g, c = g.cam; this.y = damp(this.y, this.yaw, 9, dt); this.q = damp(this.q, this.pit, 9, dt); this.d = damp(this.d, this.dist, 9, dt); this.l = damp(this.l, this.lift, 9, dt); this.target(at); at.y += this.l; const k = Math.cos(this.q); c.position.set(at.x + Math.sin(this.y) * k * this.d, at.y + Math.sin(this.q) * this.d, at.z + Math.cos(this.y) * k * this.d); const f = g.terr.surfaceAt(c.position.x, c.position.z) + 0.35; if (c.position.y < f) c.position.y = f; c.up.set(0, 1, 0); c.lookAt(at); c.fov = damp(c.fov, this.d < 6 ? 38 : 50, 5, dt); c.updateProjectionMatrix(); c.updateMatrixWorld(true); if (this.dirty > 1) { g.sky.update(0.0001, g.W, c); g.terr.shFull = true; g.clouds.fresh = true; } this.dirty = 0; const X = g.pipe.fx; X.speed = 0; X.hurt = 0; g.draw(0.0001); if (this.want) { this.want(); this.want = null; }
  }
  /** the picture has to be taken in the same breath it is drawn */
  keep() {
    const b = this.save, say = (t) => { b.textContent = t; setTimeout(() => (b.textContent = 'Keep the picture'), 1800); }; this.want = () => this.g.pipe.r.domElement.toBlob(async (blob) => { if (!blob) return say('It would not hold still'); const n = `the-hollow-sky-${Date.now().toString(36)}.jpg`, file = new File([blob], n, { type: 'image/jpeg' }); try { if (this.g.q.touch && navigator.canShare?.({ files: [file] })) { await navigator.share({ files: [file] }); return say('Kept'); } } catch (e) { if (e.name === 'AbortError') return; } const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = n; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 4000); say('Kept'); }, 'image/jpeg', 0.94);
  }
}
