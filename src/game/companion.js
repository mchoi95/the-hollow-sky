import * as T from 'three';
import { K } from '../gfx/parts.js'; import { clamp, damp, lerp, smooth, wrapPi } from '../core/math.js';
const v = () => new T.Vector3(), a = v(), b = v(), c = v(), R = Math.random;
/** Turn a place to be into what a rider's hands would ask for. Returns distance. */
export function pilot(F, p, w, o = {}) {
  const dx = p.x - F.pos.x, dy = p.y - F.pos.y, dz = p.z - F.pos.z, h = Math.hypot(dx, dz), yaw = Math.atan2(dx, dz); w.x = w.y = 0; w.flap = w.dive = w.land = w.brake = false; if (F.mode === 'walk') { if (o.fly) { w.flap = true; return h; } const st = o.stop ?? 5; if (h > st) { w.cam = yaw; w.y = h > 26 ? 1 : h > 10 ? 0.74 : 0.5; } else if (Math.abs(wrapPi(yaw - F.heading)) > 1.0 && o.face) { w.cam = yaw; w.y = 0.16; } return h; }
  const d = wrapPi(yaw - F.heading), pi = Math.atan2(dy, h + 1); w.x = clamp(-d * 1.5, -1, 1); w.y = clamp(pi / 1.2, -0.9, 0.9); w.flap = pi > 0.12 || F.speed < 24; w.dive = pi < -0.55 && h < 260; if (o.land) { const over = F.pos.y - p.y; if (h < 34 + over * 1.15) { w.land = true; w.y = 0; w.dive = w.flap = false; } if (h < 16 && over > 40) w.x = 0.6; } return h;
}
/** What your dragon does when you are not telling it what to do. It has ideas. */
export class Companion {
  constructor(g) { this.g = g; g.comp = this; this.m = 'ridden'; this.t = 0; this.w = { x: 0, y: 0 }; this.next = 14; this.home = v(); this.look = null; this.gifts = []; this.err = 0; this.idleT = 0; }
  get D() { return this.g.dragon; }
  mounted() { this.m = 'ridden'; this.D.lookAt = null; this.D.nap = 0; this.away = false; }
  left() { this.m = 'stay'; this.t = 0; this.next = 16 + R() * 20; this.home.copy(this.D.pos); }
  /** the whistle. It comes; how fast depends on the two of you, and on its opinion of itself */
  call() { const g = this.g, D = this.D, F = D.F, d = F.pos.distanceTo(g.foot.pos); if (this.m === 'ridden' || this.m === 'catch') return; if (this.callT && g.t - this.callT < 1.4) return; this.callT = g.t; g.foot.body?.play('idle_call', { up: true, in: 0.15, rate: 1.2 }); g.sound?.play('town_handbell_1', { vol: 0.35, rate: 1.7 }); if (g.me.spent) { g.say('It lifts its head and puts it down again. Not yet.'); return; } const wait = clamp(1.8 - (g.bondLevel || 0) * 0.35 + (g.bond?.T.pride || 0) * 1.2, 0.2, 3); this.pend = wait; if (d > 60) g.sound?.play('dragon_roar_' + ((g.bondLevel || 0) >= 3 ? 'grown_3' : 'young_2'), { delay: wait * 0.8, at: [F.pos.x, F.pos.y, F.pos.z], ref: 90, late: 0.6, echo: 0.6 }); if (d > 900) { const an = R() * 6.28; F.mode = 'air'; F.pos.set(g.foot.pos.x + Math.cos(an) * 620, g.foot.pos.y + 190, g.foot.pos.z + Math.sin(an) * 620); F.pos.y = Math.max(F.pos.y, g.terr.heightAt(F.pos.x, F.pos.z) + 70); F.vel.set(-Math.cos(an) * 34, 0, -Math.sin(an) * 34); F.heading = Math.atan2(F.vel.x, F.vel.z); } }
  come() { this.m = 'come'; this.t = 0; }
  fetch() { this.m = 'come'; this.t = 0; this.pend = 0; }
  // ------------------------------------------------------------ the catch
  catch() {
    const g = this.g, F = this.D.F, B = g.bondLevel || 0; this.m = 'catch'; this.t = 0; if (F.mode !== 'air') { F.mode = 'air'; F.vel.set(Math.sin(F.heading) * 18, 9, Math.cos(F.heading) * 18); F.pos.y += 2; } if (F.pos.distanceTo(g.foot.pos) > 520) { b.copy(g.foot.vel).setY(0).normalize().multiplyScalar(-260); F.pos.copy(g.foot.pos).add(b); F.pos.y = Math.max(g.foot.pos.y + 120, g.terr.heightAt(F.pos.x, F.pos.z) + 60); F.vel.copy(g.foot.vel); }
    this.cWant = lerp(5.2, 1.7, clamp(B / 5)) * (0.85 + R() * 0.3); this.c0 = null; }
  catching(dt) {
    const g = this.g, f = g.foot, F = this.D.F; this.t += dt; const gh = g.terr.surfaceAt(f.pos.x + f.vel.x, f.pos.z + f.vel.z), h = f.pos.y - gh, vy = Math.max(4, -f.vel.y), tg = h / (vy + 6); const T0 = 1.45; const due = this.t > this.cWant || tg < T0 + 0.75;
    if (!this.c0 && due) { this.c0 = { p: F.pos.clone(), v: F.vel.clone(), t: 0, d: Math.min(T0, Math.max(0.5, tg - 0.35)) }; g.sound?.play('dragon_wing_fold', { at: F.pos.toArray(), ref: 40 }); }
    const w = this.w; if (!this.c0) { a.copy(f.pos).addScaledVector(f.vel, 0.7); pilot(F, a, w); w.dive = F.pos.y > f.pos.y + 6; w.flap = !w.dive; return w; }
    // a path that arrives under you already moving the way you are
    const C = this.c0; C.t += dt; const u = clamp(C.t / C.d), s = smooth(0, 1, u); a.copy(C.p).addScaledVector(C.v, C.t); b.copy(f.pos).addScaledVector(f.vel, 0); b.y -= 3.3 + (1 - s) * 3; const ox = F.pos.x, oy = F.pos.y, oz = F.pos.z; F.pos.lerpVectors(a, b, s); c.set(F.pos.x - ox, F.pos.y - oy, F.pos.z - oz).divideScalar(Math.max(dt, 1e-3)); if (c.lengthSq() > 9) F.vel.lerp(c.clampLength(10, 120), 1 - Math.exp(-14 * dt)); F.tuck = damp(F.tuck, 1 - s * 0.6, 6, dt); w.still = true; if (u >= 1) this.caught(); return w;
  }
  caught() { const g = this.g, f = g.foot, F = this.D.F; F.vel.copy(f.vel).multiplyScalar(1.12); const hs = Math.hypot(F.vel.x, F.vel.z); if (hs < 14) { F.vel.x += Math.sin(F.heading) * 14; F.vel.z += Math.cos(F.heading) * 14; } F.up.set(0, 1, 0); F.mode = 'air'; F.airT = 5; f.ride(); g.sound?.play('dragon_wing_open', { vol: 1.2 }); g.sound?.thump({ f0: 80, f1: 30, len: 0.5, vol: 1 }); g.rig.hit(0.75); g.combat.stop = 0.05; this.D.excite = 1; g.bond?.gain('caught', 1); g.onCaught?.(f.fallT); }
  // ------------------------------------------------------------ minding its own business
  brain(dt) {
    const g = this.g, D = this.D, F = D.F, f = g.foot, w = this.w, B = g.bond, Q = B?.T || {}; this.t += dt; w.x = w.y = 0; w.flap = w.dive = w.land = w.fire = w.rest = w.still = false; w.cam = F.heading; const d = F.pos.distanceTo(f.pos); D.nap = 0; if (this.pend > 0) { this.pend -= dt; if (this.pend <= 0) this.come(); } if (this.m === 'catch') return this.catching(dt); if (g.me.spent) { w.rest = true; w.land = F.mode === 'air'; D.lookAt = f.pos; return w; }
    // trouble near you is trouble near it
    let foe = null, fd = 1e9; if (g.threat > 0.1) for (const x of g.foes) { if (!x.alive || !x.angry) continue; const q = x.pos.distanceTo(f.pos); if (q < (x.big ? 160 : 34) && q < fd) { fd = q; foe = x; } } if (foe && d < 260 && this.m !== 'hunt') return this.fight(dt, foe, d);
    D.breath.aimAt = null; const M = this.m;
    if (M === 'come') { a.copy(f.pos); a.y += F.mode === 'air' ? 0 : 0; const near = pilot(F, a, w, { land: true, stop: 6.4 }); D.lookAt = this.eye(); if (F.mode === 'walk' && near < 7.2) { this.m = 'stay'; this.next = 22 + R() * 26; this.home.copy(F.pos); g.sound?.dragon('chirrup', { vol: 0.8 }, D); this.t = 0; } if (this.t > 26 && d > 40) { this.m = 'stay'; } return w; }
    if (M === 'stay') { D.lookAt = this.hold ? this.eye() : this.watch(dt); this.next = this.hold ? 8 : this.next - dt; if (F.mode === 'air') { w.land = true; return w; } if (d > 34 && g.bondLevel >= 1 && !g.villages?.inside(f.pos)) { this.m = 'follow'; return w; } const calm = this.t > 24 && d < 40; D.nap = calm && g.sky.day < 0.2 ? 1 : 0; if (this.next < 0) this.idea(); return w; }
    if (M === 'follow') { D.lookAt = this.eye(); const q = pilot(F, f.pos, w, { stop: 11 }); if (q < 12) this.m = 'stay'; if (q > 120) this.come(); return w; }
    if (M === 'visit') { D.lookAt = this.spot; const q = pilot(F, this.spot, w, { stop: 6 }); if (q < 7 || this.t > 16) { this.m = 'stay'; this.next = 12 + R() * 14; this.t = 0; if (q < 9) this.nose(); } return w; }
    if (M === 'hunt') { // off on business of its own. it always comes back, usually with something
      this.away = true; if (this.st === 0) { pilot(F, this.spot, w, { fly: true }); if (F.mode === 'air') { a.copy(this.spot).setY(g.terr.heightAt(this.spot.x, this.spot.z) + 70); const q = pilot(F, a, w); if (q < 45 || this.t > 45) { this.st = 1; this.t = 0; } } } else { const q = pilot(F, f.pos, w, { land: true, stop: 7 }); if (F.mode === 'walk' && q < 12) { this.m = 'stay'; this.t = 0; this.next = 40 + R() * 40; this.away = false; this.give(); } if (this.t > 60) this.come(); } D.lookAt = null; return w; }
    return w;
  }
  eye() { const p = this.eyeP ??= v(); p.copy(this.g.foot.pos).y += 1.5; return p; }
  /** what catches its eye: you, mostly; more so if it is fond of you */
  watch(dt) { this.lt = (this.lt || 0) - dt; if (this.lt < 0) { this.lt = 2 + R() * 5; const o = this.g.wonders?.(this.D.F.pos) || []; const fond = 0.45 + (this.g.bondLevel || 0) * 0.08 - (this.g.bond?.T.curiosity || 0) * 0.3; this.lookO = R() < fond || !o.length ? null : o[Math.floor(R() * o.length)]; } return this.lookO || this.eye(); }
  idea() {
    const g = this.g, Q = g.bond?.T || {}, F = this.D.F; this.t = 0; this.next = 18 + R() * 30; const o = g.wonders?.(F.pos) || []; const r = R(); if (r < 0.28 + (Q.curiosity || 0) * 0.35 && o.length) { this.spot = o[Math.floor(R() * o.length)]; if (this.spot.distanceTo?.(F.pos) < 60) { this.m = 'visit'; return; } } if (r > 0.80 - (Q.greed || 0) * 0.25 && !g.villages?.towns[g.villages.inside(F.pos)?.name]?.raid && g.threat < 0.05) { const an = R() * 6.28; this.spot = v().set(F.pos.x + Math.cos(an) * 420, 0, F.pos.z + Math.sin(an) * 420); this.m = 'hunt'; this.st = 0; g.sound?.dragon('growl_1', { vol: 0.6 }, this.D); return; } if (r < 0.5) { this.D.bored = 1; g.sound?.dragon('snort', { vol: 0.6 }, this.D); } else this.D.rig.tailWag = 0.6;
  }
  nose() { const g = this.g; g.sound?.dragon(R() < 0.5 ? 'snort' : 'chirrup', { vol: 0.7 }, this.D); g.onNose?.(this.spot); }
  give() { this.g.onGift?.(this.D.F); }
  fight(dt, foe, d) { const g = this.g, D = this.D, F = D.F, w = this.w, bold = 0.45 + (g.bond?.T.nerve ?? 0.5) * 0.4 + (g.bondLevel || 0) * 0.05; D.lookAt = foe.pos; const q = foe.pos.distanceTo(F.pos); D.breath.aimAt = foe.pos; this.fT = (this.fT || 0) - dt; if (this.fT < -3.4 * (1.4 - bold)) this.fT = 1.3; const safe = foe.pos.distanceTo(g.foot.pos) > 4.2; w.cam = Math.atan2(foe.pos.x - F.pos.x, foe.pos.z - F.pos.z); if (F.mode === 'air') { pilot(F, g.foot.pos, w, { land: true }); } else if (q > 22) { w.y = 0.8; } else if (Math.abs(wrapPi(w.cam - F.heading)) > 0.5) w.y = 0.2; if (q < 40 && this.fT > 0 && safe) w.fire = true; if (q < 6.5 && !foe.big && (this.bT = (this.bT || 0) - dt) < 0) { this.bT = 2.2; foe.hurt(0.6, { from: F.pos, k: 2.6 }); g.combat.impact(foe.pos, 1); g.sound?.dragon('jaw_snap', {}, D); } return w; }
}
