import * as T from 'three';
import { clamp, damp, lerp, smooth, TAU, wrapPi } from '../core/math.js';
import { LAKE } from '../gfx/terrain.js';
const G = 9.81, Y = new T.Vector3(0, 1, 0), D2R = Math.PI / 180;
const v3 = () => new T.Vector3(); const f = v3(), l = v3(), p = v3(), a = v3(), t1 = v3(), t2 = v3(), t3 = v3(), n = v3(), m4 = new T.Matrix4(), rq = new T.Quaternion();
/**
 * Flight by forces. The rider asks for a direction; the wings must find the lift for it, the body must
 * roll to point that lift, and gravity and drag keep the accounts. Turns bleed speed, dives buy it back.
 */
export class Flight {
  constructor(terr) {
    this.terr = terr; this.pos = v3(); this.vel = new T.Vector3(0, 0, 30); this.up = new T.Vector3(0, 1, 0); this.q = new T.Quaternion(); this.fwd = new T.Vector3(0, 0, 1); this.nose = new T.Vector3(0, 0, 1);
    this.mode = 'air'; this.sx = 0; this.sy = 0; this.roll = 0; this.lift = G; this.load = 1; this.tuck = 0; this.brake = 0; this.effort = 0; this.ph = 0.5; this.beatT = 0; this.av = v3(); this.speed = 30; this.h = 50; this.trust = 0.2; this.heading = 0; this.crouch = 0; this.gs = 0; this.turn = 0; this.lazy = 0; this.lazyT = 3; this.tired = 0; this.save = 0; this.stall = 0; this.ev = []; this.wind = v3(); this.ge = 0; this.heavy = 1; this.lf = 0; this.slope = 0; this.loopT = 0;
  }
  emit(k, d) { this.ev.push([k, d]); }

  floor(x, z, far) { if (this.over && (x - this.pos.x) ** 2 + (z - this.pos.z) ** 2 < 9e4) { const r = this.over(x, z); if (r > -1e8 && (far || this.pos.y > r - 1.6)) return r; } if (x * x + z * z > 9.2e6) { const h = this.terr.heightAt(x, z); return h < -60 ? -170 : h; }  const h = this.terr.heightAt(x, z), w = this.terr.waterAt(x, z); return w > h ? w : h; }
  step(dt, I, W) { this.ev.length = 0; dt = Math.min(dt, 0.06); const k = Math.ceil(dt / 0.0168); for (let i = 0; i < k; i++) this[this.mode](dt / k, I, W || {}); this.speed = this.vel.length(); return this.ev; }
  // ------------------------------------------------------------------ in the air
  air(dt, I, W) {
    const P = this.pos, Ve = this.vel; let v = Ve.length(); if (v < 0.5) { Ve.addScaledVector(this.fwd, 0.5); v = Ve.length(); } f.copy(Ve).multiplyScalar(1 / v);
    this.sx = damp(this.sx, clamp(I.x, -1, 1), 6.5, dt); this.sy = damp(this.sy, clamp(I.y, -1, 1), 6.5, dt); const sx = this.sx, sy = this.sy;
    const wantTuck = I.dive ? 1 : 0; this.tuck = damp(this.tuck, wantTuck, wantTuck ? 3.4 : 2.6, dt); this.brake = damp(this.brake, I.brake || I.land ? 1 : 0, 3, dt); const tuck = this.tuck;
    this.airT = (this.airT || 0) + dt; const gnd = this.floor(P.x, P.z), h = (this.h = P.y - gnd); this.overWater = this.terr.waterAt(P.x, P.z) >= gnd - 0.01;
    // reference frame: level with the world, except when standing on a wingtip or upside down
    const k = Math.max(smooth(0.86, 0.975, Math.abs(f.y)), smooth(0.25, -0.15, this.up.y)); n.copy(Y).lerp(this.up, k).normalize(); l.crossVectors(n, f).normalize(); p.crossVectors(f, l).normalize();
    // ---- what the rider asks for, as rates of turn
    const wT = (v < 35 ? lerp(1.10, 0.74, smooth(14, 35, v)) : lerp(0.74, 0.42, smooth(35, 95, v))) * (1 + this.brake * 0.35) * (this.agile || 1), wP = v < 35 ? lerp(1.35, 1.0, smooth(16, 35, v)) : lerp(1.0, 0.66, smooth(35, 95, v)); const ga = Math.asin(clamp(f.y, -1, 1));
    let wp; const free = Math.abs(sy) > 0.94 && (this.loopT += dt) > 0.25; if (Math.abs(sy) <= 0.94) this.loopT = 0; const inv = this.up.y < 0.05 && k > 0.4;
    if (Math.abs(sy) < 0.07) { const g0 = I.dive ? -62 * D2R : I.land ? this.landAngle(h, v) : this.effort > 0.8 && I.flap ? (v < 20 ? 0.16 : 0.24) : this.cruise(h); wp = clamp((g0 - ga) * (I.dive ? 1.5 : 1.7), -wP * 0.75, wP * 0.75); if (inv) wp = wP * 0.3; }
    else if (free || inv) wp = sy * wP; else { const g1 = sy > 0 ? sy * 78 * D2R : sy * 84 * D2R; wp = clamp((g1 - ga) * 2.6, -wP * Math.min(1, Math.abs(sy) * 1.5), wP * Math.min(1, Math.abs(sy) * 1.5)); }
    // ---- the dragon's own nerve: it will not fly into the ground, but the more it trusts you the later it says so
    const pull = lerp(3.1, 4.7, this.trust) * G, R = Math.max(12, (v * v) / pull), floorH = this.overWater ? 0.5 : 3.0; const hv = Math.hypot(f.x, f.z), dx = f.x / Math.max(hv, 0.05), dz = f.z / Math.max(hv, 0.05); let sl = -9, d0 = 0; const look = Math.max(16, v * hv * 2.7); for (let i = 1; i <= 7; i++) { const d = look * (i / 7) * (i / 7); const g2 = this.floor(P.x + dx * d, P.z + dz * d, 1); sl = Math.max(sl, Math.atan2(g2 - gnd + (i > 3 ? 2 : 0), d + 2)); if (g2 > P.y) d0 = d0 || d; } this.slope = sl;
    if (!I.land || h > 14) { const gm = sl - Math.acos(clamp(1 - (h - floorH - (d0 ? 4 : 0)) / R, -1, 1)), gn = h < floorH ? sl + clamp((floorH - h) * 1.2 / v, 0, 0.5) : gm; const e = gn - ga; if (e > 0) { const need = Math.min(e * 5.5, pull * 1.12 / v + 0.25); if (need > wp) { const s = clamp((need - Math.max(wp, 0)) * v / pull); if (s > 0.35 && ga < -0.3 && v > 45 && this.save <= 0) { this.save = 5; this.emit('nerve', { v }); } wp = need; } } if (d0 && d0 < look * 0.95) { const s = this.floor(P.x + dx * d0 * 0.7 + dz * 25, P.z + dz * d0 * 0.7 - dx * 25), s2 = this.floor(P.x + dx * d0 * 0.7 - dz * 25, P.z + dz * d0 * 0.7 + dx * 25); this.avoid = damp(this.avoid || 0, s < s2 ? 0.6 : -0.6, 3, dt); } else this.avoid = damp(this.avoid || 0, 0, 3, dt); }
    this.save = Math.max(0, this.save - dt);
    // ---- lift: enough to hold weight and bend the path
    const grav = t1.copy(Y).addScaledVector(f, -f.y).multiplyScalar(G); const tr = clamp(sx - (this.avoid || 0) * 0.7, -1, 1) * wT; a.copy(p).multiplyScalar(v * wp).addScaledVector(l, -v * tr).add(grav);
    const vert = a.dot(p), rollA = t2.copy(a).addScaledVector(p, Math.max(0, 0.42 * G * (1 - k) - vert)); rollA.addScaledVector(f, -rollA.dot(f)); if (rollA.lengthSq() < 4) rollA.copy(this.up);
    rollA.normalize(); this.up.addScaledVector(f, -this.up.dot(f)).normalize(); const er = Math.atan2(t3.crossVectors(this.up, rollA).dot(f), clamp(this.up.dot(rollA), -1, 1)); // the roll has weight: it starts late and settles soft
    const wn = TAU * lerp(0.80, 1.15, tuck) * lerp(0.7, 1.1, smooth(10, 45, v)); this.roll += (wn * wn * er - 2 * 0.80 * wn * this.roll) * dt; this.roll = clamp(this.roll, -3.4, 3.4); this.up.applyAxisAngle(f, this.roll * dt);
    // ---- the beat
    const press = I.flap ? 1 : 0; this.lazyT -= dt; if (this.lazyT < 0) { this.lazy = this.lazy ? 0 : 1; this.lazyT = this.lazy ? 2.6 + Math.random() * 2.5 : 3.5 + Math.random() * 5; } const slow = smooth(27, 15, v), climb = clamp(ga * 2.2, 0, 1); let eff = press; if (!press) eff = I.dive ? 0 : clamp(Math.max(slow, this.lazy && v < 36 && ga > -0.12 ? 0.42 : 0, climb * smooth(48, 28, v) * 0.9), 0, 1); if (I.land && h < 25) eff = Math.max(eff, 0.75);
    this.effort = damp(this.effort, eff, eff > this.effort ? 4.5 : 1.7, dt); const E = this.effort; const top = this.ph % TAU; const fr = lerp(0.58, 1.02, E) * lerp(1.12, 1, smooth(8, 30, v)) * (0.86 + 0.28 * (Math.sin(top) > 0 ? 0.6 : 1.1)); const glideHold = E < 0.06; if (!glideHold) { const o = this.ph; this.ph += fr * TAU * dt; if (Math.floor((o - 0.25) / TAU) !== Math.floor((this.ph - 0.25) / TAU)) { this.emit('beat', { e: E, v, h }); this.beats = (this.beats || 0) + 1; } } else { const tgt = Math.round((this.ph - Math.PI * 0.42) / TAU) * TAU + Math.PI * 0.42; this.ph = damp(this.ph, tgt, 2.4, dt); }
    const stroke = Math.max(0, Math.sin(this.ph)) * Math.PI * E * (1 - tuck);
    // ---- the accounts
    const Lcap = G * Math.pow(v / 13.2, 2) * (1 - 0.62 * tuck) * (1 + 0.5 * this.brake), Lm = Math.min(Lcap, 5.4 * G); const Lr = clamp(a.dot(this.up), -1.1 * G, Lm); this.lift = damp(this.lift, Lr, 8, dt); if (Math.abs(this.lift) > Lm) this.lift = Lm * Math.sign(this.lift); this.stall = smooth(1.0, 0.72, Lcap / G) * (1 - E * 0.6);
    this.ge = Math.exp(-Math.max(0, h - 1) / 6.5); const cd = lerp(9.2e-4, 5.9e-4, tuck) * (1 - 0.22 * this.ge) + this.brake * 0.0058 * (1 - this.ge * 0.3), Di = (2.05 * this.lift * this.lift) / Math.max(v * v, 60) * (1 - 0.6 * this.ge) * (1 - 0.35 * tuck), D = cd * v * v + Di + (this.brake > 0.02 ? this.brake * 1.6 : 0); const Th = Math.min(6.2, 165 / Math.max(v, 1)) * (I.land ? 0.25 : 1);
    this.load = this.lift / G; const hover = stroke * G * lerp(0.78, 1.14, clamp((this.airT || 0) / 4.5)) * smooth(30, 11, v) * (I.land ? 0.85 : 1);
    t1.copy(this.up).multiplyScalar(this.lift).addScaledVector(Y, -G).addScaledVector(f, stroke * Th - D + (f.y < 0 ? -f.y * G * 0.36 * tuck : 0)); t1.addScaledVector(t2.copy(this.up).lerp(Y, 0.5).normalize(), hover);
    if (stroke > 0 && v > 26) t1.addScaledVector(this.up, (stroke - E) * 1.5); // you feel each beat in the saddle
    if (I.land && h < 45) t1.set(0, (stroke - E) * 3, 0);
    Ve.addScaledVector(t1, dt);
    if (I.land) { const hs = Math.hypot(Ve.x, Ve.z), ht = clamp(4.5 + h * 0.55, 5, 24), vs = h > 45 ? -9 : -clamp(h * 0.42, 1.9, 8), kh = 1 - Math.exp(-(h < 45 ? 1.1 : 0.4) * dt), kv = 1 - Math.exp(-(h < 45 ? 2.2 : 0.8) * dt); const ns = lerp(hs, h < 45 ? ht : Math.min(hs, ht), kh) / Math.max(hs, 0.1); Ve.x *= ns; Ve.z *= ns; Ve.y = lerp(Ve.y, vs, kv); }
    if (W.wind) { W.wind(P, this.wind); } P.addScaledVector(Ve, dt).addScaledVector(this.wind, dt);
    v = Ve.length(); f.copy(Ve).multiplyScalar(1 / Math.max(v, 0.1)); this.fwd.copy(f);
    // ---- body follows the path, nose riding above it
    const al = clamp((this.lift + hover * 0.7) / Math.max(Lcap, 3), 0, 1.2) * 11 * D2R + this.brake * lerp(30, 12, smooth(12, 40, v)) * D2R + smooth(17, 6, v) * 26 * D2R * (1 - k) - 3 * D2R; this.alpha = damp(this.alpha || 0, al, 5, dt); this.attitude(f, this.alpha, dt);
    this.heading = Math.hypot(f.x, f.z) > 0.2 ? Math.atan2(f.x, f.z) : this.heading;
    // ---- contact
    const g3 = this.floor(P.x, P.z); if (P.y - g3 < (this.overWater ? 0.05 : I.land ? 0.3 : 1.0)) this.touch(g3, v, I);
  }
  cruise(h) { return h < 9 ? 0 : -0.02; }
  landAngle(h, v) { return h > 25 ? -0.32 : h > 6 ? -0.26 : -0.14; }
  attitude(f, al, dt) { // build body orientation, remember angular velocity for the tail and neck
    this.nose.copy(f).applyAxisAngle(t3.crossVectors(this.up, f).normalize(), -al); t1.copy(this.up).addScaledVector(this.nose, -this.up.dot(this.nose)).normalize(); t2.crossVectors(t1, this.nose); m4.makeBasis(t2, t1, this.nose); const o = rq.copy(this.q); this.q.setFromRotationMatrix(m4); o.invert().multiply(this.q); const s = o.w < 0 ? -2 : 2; this.av.lerp(t3.set(o.x * s / dt, o.y * s / dt, o.z * s / dt), 1 - Math.exp(-10 * dt));
  }
  touch(g, v, I) {
    const vy = this.vel.y; const P = this.pos; P.y = Math.max(P.y, g + (this.overWater ? 0.05 : I.land ? 0 : 1.0)); this.terr.normalAt(P.x, P.z, n); if (this.overWater) n.set(0, 1, 0); const into = -this.vel.dot(n);
    if (I.land || (v < 15 && n.y > 0.72)) { this.emit('touchdown', { v, into, water: this.overWater }); this.mode = 'walk'; this.gs = Math.min(13, Math.hypot(this.vel.x, this.vel.z)); this.vel.y = 0; this.crouch = clamp(0.5 + into * 0.09, 0.4, 1); this.up.set(0, 1, 0); this.roll = 0; this.brake = 0; this.tuck = 0; this.effort = 0; this.landT = 0; return; }
    if (into > 0) { const hard = into > 16; this.vel.addScaledVector(n, into * (hard ? 1.25 : 1.08)); this.vel.multiplyScalar(hard ? 0.62 : 0.965); this.emit(this.overWater ? 'splash' : 'scrape', { v, into, hard }); if (hard) this.roll += (Math.random() - 0.5) * 3; }
  }
  // ------------------------------------------------------------------ on the ground
  walk(dt, I, W) {
    const P = this.pos; this.landT = (this.landT || 0) + dt; const swim = this.terr.waterAt(P.x, P.z) - this.terr.heightAt(P.x, P.z) > 2.2 && !(P.y > this.terr.waterAt(P.x, P.z) - 0.4); this.swim = swim; this.overWater = swim; const mag = Math.min(1, Math.hypot(I.x, I.y)); const can = this.landT > 0.5 && !I.hold;
    // stick is relative to the camera
    let want = 0, dh = 0; if (mag > 0.12 && can) { const wh = (I.cam ?? this.heading) + Math.atan2(-I.x, I.y); dh = wrapPi(wh - this.heading); want = (mag < 0.75 ? mag * 4.6 : I.dive || this.runT > 0.9 ? 13.5 : 5.2) * (swim ? 0.55 : 1) * clamp(1.25 - Math.abs(dh) * 0.55, 0.25, 1); this.runT = mag > 0.9 ? (this.runT || 0) + dt : 0; } else this.runT = 0;
    this.turn = damp(this.turn, clamp(dh * 2.4, -1.5, 1.5) * (this.gs > 7 ? 0.7 : 1), 5, dt); this.heading += this.turn * dt; this.gs = damp(this.gs, want, want > this.gs ? 1.6 : this.landT < 1.4 ? 1.7 : 3.2, dt);
    f.set(Math.sin(this.heading), 0, Math.cos(this.heading)); const g0 = this.stand(P.x, P.z), g1 = this.stand(P.x + f.x * 3, P.z + f.z * 3), rise = (g1 - g0) / 3; if (rise > 1.15) this.gs *= Math.exp(-9 * dt); P.addScaledVector(f, this.gs * dt * clamp(1 - rise * 0.35, 0.4, 1.15)); this.vel.copy(f).multiplyScalar(this.gs);
    if (W.block) W.block(P, 2.6); const gy = this.stand(P.x, P.z); P.y = damp(P.y, gy, 14, dt); if (Math.abs(P.y - gy) > 1.5) P.y = gy;
    // lie along the slope
    const a1 = this.stand(P.x + f.x * 2.4, P.z + f.z * 2.4), a2 = this.stand(P.x - f.x * 2.4, P.z - f.z * 2.4), b1 = this.stand(P.x + f.z * 1.6, P.z - f.x * 1.6), b2 = this.stand(P.x - f.z * 1.6, P.z + f.x * 1.6); t1.set(f.x, clamp((a1 - a2) / 4.8, -0.7, 0.7), f.z).normalize(); t2.set(f.z, clamp((b1 - b2) / 3.2, -0.35, 0.35) * 0.7, -f.x).normalize(); n.crossVectors(t1, t2).normalize(); this.up.lerp(n, 1 - Math.exp(-6 * dt)).normalize(); this.nose.lerp(t1, 1 - Math.exp(-7 * dt)).normalize(); this.attitude(t3.copy(this.nose).normalize().clone(), 0, dt); this.fwd.copy(f);
    // the leap: legs first, then the sky has to be earned
    if (I.flap && can) { this.crouch = damp(this.crouch, 1, 5, dt); this.wind0 = (this.wind0 || 0) + dt; } else { if (this.wind0 > 0.12) this.leap(); this.wind0 = 0; this.crouch = damp(this.crouch, swim ? 0 : I.rest ? 1 : 0, 3.4, dt); } if (this.wind0 > 0.52) this.leap(); this.lift = G; this.load = 1; this.h = 0; this.effort = 0; this.ph = damp(this.ph % TAU, 0.0, 5, dt);
  }
  stand(x, z) { const h = this.terr.heightAt(x, z), w = this.terr.waterAt(x, z), b = w - h > 2.2 ? w - 1.75 : h; if (this.over) { const r = this.over(x, z); if (r > -1e8 && this.pos.y > r - 2) return r; const d = this.deck(x, z, this.pos.y); if (d > b) return d; } return b; }
  leap() { const c = clamp((this.wind0 || 0.3) / 0.52, 0.35, 1), sp = this.gs; this.wind0 = 0; this.mode = 'air'; this.vel.set(Math.sin(this.heading), 0, Math.cos(this.heading)).multiplyScalar(sp * 0.95 + 5.5 + 2.5 * c); this.vel.y = (this.swim ? 6.4 : 6.6) + 2.4 * c; this.pos.y += 1.1; this.up.set(0, 1, 0); this.roll = 0; this.effort = 1; this.airT = 0; this.ph = 0.15; this.lift = 0; this.tuck = 0; this.brake = 0; this.alpha = 0.3; this.emit('leap', { water: this.swim, c }); this.swim = false; }
}
