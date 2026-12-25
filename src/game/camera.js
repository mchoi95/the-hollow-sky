import * as T from 'three';
import { clamp, damp, lerp, smooth, vnoise, wrapPi } from '../core/math.js';
const Y = new T.Vector3(0, 1, 0), a = new T.Vector3(), b = new T.Vector3(), c = new T.Vector3(), d = new T.Vector3(), q = new T.Quaternion(), m = new T.Matrix4();
/** A camera operator hanging on to the same dragon: a beat late in turns, dragged back by speed, thrown about by the air. */
export class Rig {
  constructor(cam, terr) { this.cam = cam; this.terr = terr; this.dir = new T.Vector3(0, 0, 1); this.pos = new T.Vector3(); this.at = new T.Vector3(); this.roll = 0; this.fov = 60; this.dist = 14; this.shake = 0; this.kick = new T.Vector3(); this.oy = 0; this.op = 0; this.t = 0; this.init = false; this.yaw = 0; this.pitch = 0.2; this.base = 58; this.trauma = 0; this.low = 0; this.punch = 0; this.calm = localStorage.getItem('hs.calm') === '1'; }
  hit(x) { this.trauma = Math.min(1, this.trauma + x); }
  setFov(dt, v) { this.fov = dt ? damp(this.fov, v, 3.2, dt) : v; const c = this.cam, asp = c.aspect; let f = this.fov + this.punch; if (asp < 1) f = 2 * Math.atan(Math.tan(f * Math.PI / 360) * Math.min(1.42, 1 / Math.pow(asp, 0.55))) * 180 / Math.PI; if (Math.abs(c.fov - f) > 0.02) { c.fov = f; c.updateProjectionMatrix(); } this.punch = damp(this.punch, 0, 5, dt); }
  jolt(dt, base) { this.t += dt; this.trauma = Math.max(0, this.trauma - dt * 1.5); const s = (this.trauma * this.trauma + base) * (this.calm ? 0.25 : 1); const n = (k) => vnoise(this.t * 17 + k * 31, k * 7.7) * 2 - 1; return [n(1) * s, n(2) * s, n(3) * s]; }
  fly(dt, F, I, o = {}) {
    const sp = F.speed, fast = smooth(28, 105, sp), D = F.fwd; if (!this.init) { this.dir.copy(D); this.pos.copy(F.pos); this.init = true; }
    // looking around with the free thumb / mouse, then drifting back to the road ahead
    this.oy += I.look.x * -1; this.op = clamp(this.op + I.look.y, -0.9, 1.1); if (Math.abs(this.oy) > Math.PI) this.oy = wrapPi(this.oy); const back = I.lookT > (o.hold ?? 1.1) ? (F.mode === 'walk' ? (F.gs > 1 ? 1.4 : 0) : 2.4) : 0; if (back) { this.oy = damp(this.oy, 0, back, dt); this.op = damp(this.op, 0, back, dt); }
    const walk = F.mode === 'walk'; const lead = a.copy(D); if (walk) lead.y = -0.10; lead.normalize(); const k = 1 - Math.exp(-(walk ? 3.2 : lerp(3.9, 5.2, fast)) * dt); this.dir.lerp(lead, k).normalize();
    // left alone on a calm glide, it drifts in beside the rider, and is back in its place before you have finished moving your thumb
    const idle = !walk && !this.calm && !o.zoom && Math.hypot(I.x, I.y) < 0.25 && !I.b?.fire && !I.b?.dive && F.h > 22 && sp < 62 && I.lookT > 3; this.idleT = idle ? (this.idleT || 0) + dt : 0; const near = (this.near = damp(this.near || 0, smooth(6, 7, this.idleT), this.idleT > 0 ? 0.55 : 2.6, dt)); const sway = near * Math.sin((this.swT = this.idleT > 0 ? (this.swT || 0) + dt : this.swT || 0) * 0.17) * 0.75;
    this.dist = damp(this.dist, (walk ? 13.5 : lerp(13.6, 11.2, fast) - near * 6.8) * (o.zoom || 1) + (F.brake || 0) * 2.5, 2.2, dt); const low = (this.low = damp(this.low, !walk && F.h < 9 && sp > 22 ? 1 - F.h / 9 : 0, 3, dt));
    const up = b.copy(Y).lerp(F.up, walk ? 0 : 0.30 + 0.35 * smooth(0.8, 0.98, Math.abs(this.dir.y)) + (F.up.y < 0 ? 0.35 : 0)).normalize(); const rt = c.crossVectors(this.dir, up).normalize(); d.crossVectors(rt, this.dir).normalize();
    const view = this.view ??= new T.Vector3(); view.copy(this.dir); if (this.oy || this.op || near > 0.002) { q.setFromAxisAngle(d, this.oy + sway); view.applyQuaternion(q); const r2 = new T.Vector3().crossVectors(view, d).normalize(); q.setFromAxisAngle(r2, -this.op); view.applyQuaternion(q); }
    const hgt = walk ? 3.4 : lerp(5.3, 3.6, fast) - low * 1.35 - near * 1.5; const want = this._w ??= new T.Vector3(); want.copy(F.pos).addScaledVector(Y, walk ? 2.6 : 2.4).addScaledVector(view, -this.dist).addScaledVector(d, hgt);
    // stay just out of the ground and the water, close enough to hear it
    const g = this.terr.surfaceAt(want.x, want.z) + (F.overWater ? 0.75 : 1.5); if (want.y < g) want.y = g + (want.y - g) * 0.0; const off = this.off ??= new T.Vector3(); want.sub(F.pos); if (this.snap || this.snap === undefined) { off.copy(want); this.snap = false; } off.lerp(want, 1 - Math.exp(-14 * dt)); const acc = this.acc ??= new T.Vector3(), ov = this.ov ??= F.vel.clone(); if (dt > 0) { a.copy(F.vel).sub(ov).multiplyScalar(-0.055 / dt).clampLength(0, 2.6); acc.lerp(a, 1 - Math.exp(-3.5 * dt)); ov.copy(F.vel); } this.pos.copy(F.pos).add(off).add(acc); // thrown back when it surges, forward when it brakes
    const g2 = this.terr.surfaceAt(this.pos.x, this.pos.z) + 0.55; if (this.pos.y < g2) this.pos.y = g2;
    this.at.copy(F.pos).addScaledVector(Y, 2.2).addScaledVector(d, walk ? 1.2 : 1.7).addScaledVector(view, walk ? 3 : lerp(9, 4.5, near) + fast * 16); const n = this.jolt(dt, (walk ? 0 : fast * fast * 0.16 + low * fast * 0.12 + (F.tuck || 0) * fast * 0.12) * (o.shake ?? 1));
    const C = this.cam; C.position.copy(this.pos); C.position.x += n[0] * 0.5; C.position.y += n[1] * 0.45; m.lookAt(C.position, this.at, up); C.quaternion.setFromRotationMatrix(m); this.roll = damp(this.roll, 0, 4, dt); q.setFromAxisAngle(Z, n[2] * 0.05); C.quaternion.multiply(q);
    this.setFov(dt, (this.base + fast * 31 + low * smooth(25, 60, sp) * 7) * (o.fov || 1)); this.yaw = Math.atan2(view.x, view.z);
  }
}
const Z = new T.Vector3(0, 0, 1);
