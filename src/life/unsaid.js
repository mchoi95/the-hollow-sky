import * as T from 'three';
import { K } from '../gfx/parts.js'; import { clamp, damp, dampAngle, smooth, wrapPi } from '../core/math.js';
const v = () => new T.Vector3(), a = v(), b = v(), c = v(), R = Math.random, COLD = [0.55, 0.72, 1.05];
// sp: how they walk to a window. run: how they come at you. see: how close before they notice. poise: how much it takes to put one off its stroke
const KIND = {
  plain: { id: 'unsaid', hp: 0.62, sp: 1.15, run: 2.1, dmg: 0.1, reach: 1.45, r: 0.42, cool: 1.5, see: 13, poise: 0 },
  shield: { id: 'unsaid_shield', hp: 0.85, sp: 1.1, run: 2.5, dmg: 0.15, reach: 1.95, r: 0.48, cool: 1.8, see: 15, poise: 0.3, steel: 1 },
  lord: { id: 'castellan', hp: 7, sp: 1.2, run: 3, dmg: 0.22, reach: 2.75, r: 0.62, cool: 1.3, see: 17, poise: 2.4, steel: 1 },
};
const own = (m, ex) => { const u = {}; for (const k in m.uniforms) u[k] = m.uniforms[k]; const n = m.clone(); n.uniforms = Object.assign(u, ex); n.userData = m.userData; n.name = m.name; return n; };
/** Somebody whose name nobody says any more. They walk to lit windows because they want to be called in. */
class Shade {
  constructor(U, kind, x, z, o = {}) {
    const g = (this.g = U.g); this.U = U; this.kind = kind; this.k = KIND[kind]; this.o = o; this.f = v().set(x, g.villages.ground(x, z, o.y), z); this.pos = this.f.clone(); this.pos.y += 1.1; this.yaw = o.yaw ?? R() * 6.28; this.vel = v(); this.hp = this.hp0 = this.k.hp; this.r = this.k.r; this.alive = true; this.angry = false; this.hidden = true; this.blood = COLD; this.st = 'rise'; this.t = 0; this.rate = o.quick ? 2.4 : 1; this.fade = { value: 0 }; this.foot = { value: this.f.y }; this.cool = 0.5 + R(); this.step = 2 + R() * 4; this.side = R() < 0.5 ? 1 : -1; this.grd = 1; this.poise = this.k.poise; this.still = 0; this.sp = 0; this.fT = 0; g.foes.add(this); this.body();
  }
  body() {
    const g = this.g, k = this.k, x = g.people.spawn(k.id, { own: { uFade: this.fade, uFoot: this.foot }, lod: g.q.tier === 'desk' ? 16 : 7, far: 130, idle: k.steel ? 'sword_idle' : 'unsaid_idle', moves: k.steel ? { walk: this.kind === 'lord' ? 'walk_formal' : 'walk' } : { walk: 'unsaid_walk' } }); if (!x) return; this.x = x; x.pos.copy(this.f); x.yaw = this.yaw; x.face.set('sad');
    if (k.steel) this.arm();
  }
  async arm() { const P = this.g.people, L = await Promise.all([P.prop('sword'), this.kind === 'shield' ? P.prop('kite_shield') : null]); if (!this.x || this.gone) { for (const o of L) if (o) this.shed(o); return; } this.gear = L.filter(Boolean); L.forEach((o, i) => { if (!o) return; o.traverse((m) => { if (m.isMesh) m.material = own(m.material, { uFade: this.fade, uColor: { value: new T.Color(0.46, 0.36, 0.32) }, uMat: { value: new T.Vector4(1.7, 0.8, 1, 0) } }); }); if (this.kind === 'lord') o.scale.setScalar(1.22); this.x.B[i ? 'grip_l' : 'grip_r']?.add(o); }); if (L[1]) this.x.play('block_idle', { up: true, loop: true, in: 0.4 }); }
  shed(o) { o.removeFromParent(); o.traverse((m) => m.isMesh && this.g.pipe.removeCaster(m)); }
  /** who it can reach: you, or what you came on */
  want() { const g = this.g, f = g.foot; if (f.on) return f.mode === 'down' || g.me.sleep || f.mode === 'fall' ? null : ((this.tg ??= {}).p = f.pos, (this.tg.r = 0.3), this.tg); const F = g.dragon.F; return F.mode === 'walk' ? ((this.tg ??= {}).p = F.pos, (this.tg.r = 2.6), this.tg) : null; }
  anger() { if (this.angry) return; this.angry = true; this.x?.face.set('anger'); this.g.sound?.play('unsaid_attack', { at: this.pos.toArray(), ref: 7, vol: 0.6, rate: 0.85 }); this.U.woke(this); }
  facing(p, k = 1.15) { return Math.abs(wrapPi(Math.atan2(p.x - this.f.x, p.z - this.f.z) - this.yaw)) < k; }
  free() { this.U.att.delete(this); }
  go(st) { this.st = st; this.t = 0; if (st !== 'blow') this.free(); }
  // ------------------------------------------------------------ being hit
  hurt(d, i = {}) {
    if (!this.alive || this.st === 'gone' || (this.st === 'rise' && this.fade.value < 0.35)) return; const g = this.g, x = this.x, k = this.k; this.anger(); if (i.from) a.copy(this.f).sub(i.from).setY(0).normalize(); else a.set(0, 0, 0);
    if (this.kind === 'shield' && i.steel && !['stun', 'down', 'blow'].includes(this.st) && this.facing(i.from)) { // very loyal to the front
      this.grd -= i.k > 1.5 ? 1 : 0.36; g.sound?.play('hit_block', { at: this.pos.toArray(), ref: 8 }); b.copy(this.pos).addScaledVector(a, -0.5); for (let n = 0; n < 9; n++) g.parts.add(K.SPARK, b.x, b.y + 0.2, b.z, -a.x * 5 + (R() - 0.5) * 7, R() * 5, -a.z * 5 + (R() - 0.5) * 7, { life: 0.4, s0: 0.02, a: 5, c: [1, 0.75, 0.4], g: 12, str: 0.04 }); this.vel.addScaledVector(a, 2.4);
      if (this.grd <= 0) { this.stagger(1.9); g.sound?.play('hit_parry', { at: this.pos.toArray(), ref: 8, rate: 0.8 }); g.ui.teach('guardbreak', 'The third blow of a run breaks a shield open.', 'The third blow of a run breaks a shield open.', 5); } else { x?.play('block_hit', { rate: 1.5, in: 0.04 }); this.cool = Math.min(this.cool, 0.35); } return;
    }
    if (i.fire) { d *= this.kind === 'lord' ? 0.5 : 1.5; if (R() < (i.dt ? i.dt * 22 : 1)) g.parts.add(K.FIRE, this.f.x + (R() - 0.5) * 0.7, this.f.y + 0.3 + R() * 1.4, this.f.z + (R() - 0.5) * 0.7, 0, 1.6, 0, { life: 0.6, s0: 0.4, s1: 1.1, a: 1.1, g: -3 }); }
    this.hp -= d; this.poise -= d * (i.k || 1); if (i.steel) g.sound?.play('hit_husk', { at: this.pos.toArray(), ref: 8, vol: 0.75 + 0.2 * (i.k || 1) }); if (this.hp <= 0) return this.die(i); if (i.dt) return;
    for (let n = 0; n < 7; n++) g.parts.add(K.HUSH, this.pos.x, this.pos.y + 0.2, this.pos.z, a.x * 5 + (R() - 0.5) * 4, R() * 2.5, a.z * 5 + (R() - 0.5) * 4, { life: 0.8, s0: 0.2, s1: 1.3, a: 0.4, c: [0.6, 0.72, 0.95], drag: 2 });
    if (i.toll && this.kind !== 'lord') { this.go('down'); this.vel.addScaledVector(a, 5 + 4 * (i.k || 1)); x?.stop(null, 0.08); x?.play('hit_knockback', { hold: true, in: 0.05 }); return; }
    this.vel.addScaledVector(a, (this.kind === 'lord' ? 0.8 : 2.2) + (i.k || 1) * 1.6); if (this.poise <= 0) { this.poise = k.poise; this.go('stun'); this.stT = this.kind === 'lord' ? 0.75 : 0.42; x?.stop(null, 0.06); x?.play(R() < 0.5 ? 'hit_chest' : 'hit_head', { in: 0.04, rate: this.kind === 'lord' ? 0.6 : 1 }); if (this.kind === 'shield') x?.play('block_idle', { up: true, loop: true, in: 0.4 }); }
  }
  /** turned aside at the last moment, or beaten open */
  stagger(s) { if (!this.alive) return; this.go('stun'); this.stT = s * (this.kind === 'lord' ? 0.8 : 1); this.grd = 1; this.x?.stop(null, 0.08); this.x?.play('hit_knockback', { in: 0.05, rate: 0.75 }); }
  die(i) { const g = this.g; this.alive = this.angry = false; this.go('die'); g.foes.delete(this); this.hp = 0; const x = this.x; x?.stop(null, 0.1); x?.play('death', { hold: true, in: 0.08, rate: 1.05 }); x?.face.set('calm'); g.sound?.play('unsaid_collapse', { at: this.pos.toArray(), ref: 10, rev: 0.4 }); this.U.laid(this, i); }
  /** called in, or called off */
  release() { if (!this.alive) return; this.alive = this.angry = false; this.g.foes.delete(this); this.go('gone'); this.x?.stop(null, 0.5); this.x?.face.set('calm'); }
  // ------------------------------------------------------------ hitting
  swing() {
    const g = this.g, x = this.x, k = this.k; this.go('blow'); this.U.att.add(this); this.lung = 0; const cry = () => g.sound?.play('unsaid_attack', { at: this.pos.toArray(), ref: 8, vol: 0.8, rate: this.kind === 'lord' ? 0.72 : 0.95 + R() * 0.12 }); cry();
    if (this.kind === 'plain') { this.bT = 1.5; x?.play('unsaid_scratch', { in: 0.12, rate: 1.05, onHit: () => this.blow(k.dmg, k.reach + 0.35) }); return; }
    const whoosh = () => g.sound?.play('sword_swing', { at: this.pos.toArray(), ref: 8, rate: this.kind === 'lord' ? 0.75 : 0.9 }); x?.stop('block_idle', 0.12); this.glint();
    if (this.kind === 'shield') { this.bT = 1.25; x?.play('sword_heavy', { in: 0.16, rate: 0.8, hits: [0.5], onHit: () => { whoosh(); this.blow(k.dmg, k.reach + 0.3); } }); return; }
    if (this.far) { this.far = 0; this.dash = 1; this.bT = 1.7; x?.play('sword_dash', { in: 0.14, rate: 0.8, onHit: () => { whoosh(); this.blow(k.dmg * 1.2, k.reach + 0.6); } }); return; }
    const n = this.hp < this.hp0 * 0.5 ? 4 : 2 + (R() < 0.5 ? 1 : 0), H = [0.5, 1.17, 1.83, 2.6].slice(0, n); let i = 0; this.bT = [0, 0, 1.75, 2.45, 3.7][n] / 0.92; x?.play('sword_heavy', { in: 0.18, rate: 0.92, hits: H, onHit: () => { i++; whoosh(); this.blow(k.dmg * (i === 4 ? 1.35 : 1), k.reach + 0.45, i === 4 ? 3.2 : 1); if (i === 4) this.slam(); else this.glint(); } });
  }
  glint() { const B = this.x?.B.grip_r; if (!B) return; B.getWorldPosition(b); this.g.parts.add(K.FLASH, b.x, b.y + 0.3, b.z, 0, 0, 0, { life: 0.22, s0: 0.12, s1: 0.5, a: 1.1, c: [0.7, 0.85, 1.2] }); }
  slam() { const g = this.g, P = g.parts; g.rig.hit(0.7); g.sound?.thump({ f0: 80, f1: 30, len: 0.8, vol: 0.9 }); for (let i = 0; i < 26; i++) { const an = i / 26 * 6.283; P.add(K.DUST, this.f.x + Math.cos(an), this.f.y + 0.2, this.f.z + Math.sin(an), Math.cos(an) * 9, 1 + R(), Math.sin(an) * 9, { life: 0.9, s0: 0.4, s1: 2.2, a: 0.4, c: [0.45, 0.45, 0.5], drag: 2.2 }); } }
  blow(d, reach, arc = 0.95) { const g = this.g, w = this.want(); if (!w || this.st !== 'blow') return; a.copy(w.p).sub(this.f); if (Math.abs(a.y) > 2.4 || Math.hypot(a.x, a.z) - w.r > reach || !this.facing(w.p, arc)) return; g.hurtMe(d, { from: this.f.clone(), by: this, k: this.kind === 'lord' ? 1.6 : 1 }); if (g.foot.on && this.st === 'blow') g.sound?.play('hit_metal', { vol: 0.5 }); }
  // ------------------------------------------------------------ every step
  update(dt) {
    const g = this.g, f = this.f, k = this.k, U = this.U; if (!this.x) this.body(); const x = this.x; this.t += dt; this.cool -= dt; this.step -= dt; this.grd = Math.min(1, this.grd + dt * 0.16); this.poise = Math.min(k.poise, this.poise + dt * 0.12); const cd = f.distanceTo(g.cam.position); let sp = 0;
    if (cd < 60 && R() < dt * (this.st === 'rise' || this.st === 'sink' ? 26 : 5)) g.parts.add(K.HUSH, f.x + (R() - 0.5), f.y + R() * (this.st === 'rise' ? 1.4 : 0.35), f.z + (R() - 0.5), (R() - 0.5) * 0.7, 0.12, (R() - 0.5) * 0.7, { life: 2.4, s0: 0.45, s1: 1.7, a: 0.2, c: [0.5, 0.6, 0.8], drag: 0.6, wind: 0.05 });
    const S = this.st, w = this.want(), me = w && f.distanceTo(w.p) - w.r, dy = w ? Math.atan2(w.p.x - f.x, w.p.z - f.z) : 0;
    if (S === 'rise') { this.fade.value = clamp(this.t / 1.5 * this.rate); this.hidden = this.fade.value < 0.5; if (w && this.angry) this.yaw = dampAngle(this.yaw, dy, 5, dt); if (this.fade.value >= 1) this.go('walk'); }
    else if (S === 'sink') { this.fade.value = Math.max(0, 1 - this.t / 0.45); this.hidden = true; if (this.t > 0.6) { this.arrive(w); this.rate = 2.2; this.go('rise'); } }
    else if (S === 'die') { this.fade.value = 1 - smooth(1.3, 3.5, this.t); if (this.t > 0.9 && R() < dt * 26) g.parts.add(K.SPARK, f.x + (R() - 0.5) * 0.9, f.y + 0.2 + R() * 0.5, f.z + (R() - 0.5) * 1.1, (R() - 0.5) * 0.3, 0.6 + R() * 1.1, (R() - 0.5) * 0.3, { life: 2.6, s0: 0.022, a: 3.4, c: [1, 0.85, 0.55], g: -0.15, drag: 0.4, wind: 0.2 }); if (this.t > 3.6) this.gone = true; }
    else if (S === 'gone') { this.fade.value = 1 - smooth(0.4, 2.6, this.t); if (R() < dt * 20) g.parts.add(K.SPARK, f.x + (R() - 0.5) * 0.7, f.y + R() * 1.7, f.z + (R() - 0.5) * 0.7, 0, 0.9 + R(), 0, { life: 2.4, s0: 0.022, a: 3, c: [1, 0.85, 0.55], g: -0.1, drag: 0.4, wind: 0.2 }); if (this.t > 2.8) this.gone = true; }
    else if (S === 'stun') { if (this.t > this.stT) { this.go('walk'); this.cool = 0.35 + R() * 0.5; if (this.kind === 'shield') x?.play('block_idle', { up: true, loop: true, in: 0.3 }); } }
    else if (S === 'down') { if (this.t > 1.5 && !this.up1) { this.up1 = 1; x?.stop(null, 0.2); x?.play('get_up', { in: 0.15, rate: 1.05 }); } if (this.t > 2.8) { this.up1 = 0; this.go('walk'); if (this.kind === 'shield') x?.play('block_idle', { up: true, loop: true, in: 0.3 }); } }
    else if (S === 'blow') { const early = this.kind === 'lord' ? 2.7 : 0.42; if (w && this.t < early) this.yaw = dampAngle(this.yaw, dy, this.kind === 'lord' ? 2.6 : 5, dt); if (w && this.t < this.bT * 0.8 && me > k.reach * 0.62) { const s = this.dash ? (this.t > 0.18 && this.t < 0.6 ? 12 : 1) : this.kind === 'lord' ? 2.2 : 2.6; f.x += Math.sin(this.yaw) * s * dt; f.z += Math.cos(this.yaw) * s * dt; } if (this.t > this.bT) { this.dash = 0; x?.stop('sword_heavy', 0.3); this.go('walk'); this.cool = k.cool * (0.7 + R() * 0.7); if (this.kind === 'shield') x?.play('block_idle', { up: true, loop: true, in: 0.3 }); } }
    else sp = this.walk(dt, w, me, dy);
    f.addScaledVector(this.vel, dt); this.vel.multiplyScalar(Math.exp(-6 * dt)); if (S !== 'die' && S !== 'gone') for (const o of U.list) if (o !== this && o.alive) { const dx = f.x - o.f.x, dz = f.z - o.f.z, d = Math.hypot(dx, dz), m = this.r + o.r + 0.35; if (d < m && d > 0.01) { f.x += dx / d * (m - d) * 4 * dt; f.z += dz / d * (m - d) * 4 * dt; } }
    if (w && g.foot.on && this.alive && me < this.r + 0.25 && me > 0.01) { a.copy(f).sub(w.p).setY(0).normalize(); f.addScaledVector(a, (this.r + 0.25 - me) * 6 * dt); }
    g.places.block(f, 0.34); const y = g.villages.ground(f.x, f.z, f.y + 0.7); f.y = Math.abs(y - f.y) > 3 ? y : damp(f.y, y, 12, dt); this.foot.value = f.y - (S === 'die' ? 3 : 0); this.pos.set(f.x, f.y + 1.1, f.z); if (!x) return; this.sp = damp(this.sp, sp, 6, dt); x.pos.copy(f); x.yaw = this.yaw; x.speed = this.sp; if (w && this.angry) (this.eye ??= v()).copy(w.p).setY(w.p.y + 1.6); x.lookAt = this.alive ? (w && this.angry ? this.eye : this.goal ? (this.lk ??= v()).set(this.goal.x, this.goal.y ?? f.y + 2, this.goal.z) : null) : S === 'gone' && this.U.called ? this.U.called : null;
  }
  /** to a window, or to you */
  walk(dt, w, me, dy) {
    const g = this.g, f = this.f, k = this.k, U = this.U; if (!this.angry && w && me < k.see * (g.foot.on ? 1 : 0.7) && (this.facing(w.p, 1.9) || me < 5)) this.anger(); if (this.angry && (!w || me > (this.o.post ? 34 : 48))) { this.angry = false; this.x?.face.set('sad'); }
    if (this.angry) {
      this.yaw = dampAngle(this.yaw, dy, 5.5, dt); const turn = U.att.size < U.most || U.att.has(this) || this.kind === 'lord'; if (this.kind === 'lord' && me > 5 && me < 11 && this.cool < 0 && this.facing(w.p, 0.4)) { this.far = 1; this.swing(); return 0; }
      if (me < k.reach && this.cool < 0 && turn && this.facing(w.p, 0.7)) { this.swing(); return 0; } if (this.kind === 'plain' && this.step < 0 && me > 8.5 && g.foot.on) { this.step = 5 + R() * 5; this.go('sink'); g.sound?.play('unsaid_attack', { at: this.pos.toArray(), ref: 6, vol: 0.35, rate: 0.7 }); return 0; }
      const ring = turn && this.cool < 0.5 ? k.reach * 0.75 : this.kind === 'lord' ? 2.6 : 3.5; let s = 0; if (me > ring + 0.15) { s = k.run * clamp((me - ring) * 1.2, 0.35, 1) * (me > 9 ? 1.25 : 1); f.x += Math.sin(this.yaw) * s * dt; f.z += Math.cos(this.yaw) * s * dt; } else if (me < ring - 0.7) { f.x -= Math.sin(this.yaw) * 0.9 * dt; f.z -= Math.cos(this.yaw) * 0.9 * dt; s = 0.7; } if (!turn || this.cool > 0.3) { const e = 0.75 * this.side; f.x += Math.cos(this.yaw) * e * dt; f.z -= Math.sin(this.yaw) * e * dt; s = Math.max(s, 0.7); if (R() < dt * 0.2) this.side *= -1; } return s;
    }
    let G = this.goal; if (this.o.post) G = this.goal = this.o.post; else if (this.o.town) { if (!G || !G.on) { this.goal = G = null; let bd = 60; for (const l of this.o.town.lamps) { if (!l.on || l.e.gone || U.list.some((o) => o !== this && o.goal === l)) continue; const d = Math.hypot(l.x - f.x, l.z - f.z); if (d < bd) { bd = d; G = this.goal = l; } } } } if (!G) { if (w && this.o.town) { this.angry = true; } return 0; }
    const dx = G.x - f.x, dz = G.z - f.z, d = Math.hypot(dx, dz); if (this.o.post) { if (d < 0.8) { if (G.yaw !== undefined) this.yaw = dampAngle(this.yaw, G.yaw, 2, dt); return 0; } } else if (d < 3) { this.yaw = dampAngle(this.yaw, Math.atan2(dx, dz), 3, dt); this.reach = (this.reach || 0) + dt; if (this.reach > 1.6) { this.reach = 0; g.villages.snuff(G.x, G.y, G.z, 2.2); this.goal = null; } return 0; }
    this.yaw = dampAngle(this.yaw, Math.atan2(dx, dz), 2.5, dt); const ox = f.x, oz = f.z; f.x += Math.sin(this.yaw) * k.sp * dt; f.z += Math.cos(this.yaw) * k.sp * dt; if (g.places.solidAt(f.x + Math.sin(this.yaw) * 0.5, f.y + 1, f.z + Math.cos(this.yaw) * 0.5)) this.still += dt; else this.still = Math.max(0, this.still - dt); if (this.still > 1.6) { this.still = 0; f.x = ox; f.z = oz; this.go('sink'); } return k.sp;
  }
  /** through the quiet, and out of it somewhere nearer */
  arrive(w) { const g = this.g, f = this.f, t = this.angry && w ? w.p : this.goal || f, r0 = this.angry ? 3.8 : 2.4; for (let i = 0; i < 12; i++) { const an = this.angry && w ? (g.foot.yaw || 0) + Math.PI * (0.5 + R()) : R() * 6.28, r = r0 + R() * 1.8 + i * 0.12, x = t.x + Math.sin(an) * r, z = t.z + Math.cos(an) * r, y = g.villages.ground(x, z, (this.angry && w ? w.p.y : f.y) + 0.8); if (g.places.solidAt(x, y + 1, z) || Math.abs(y - (this.angry && w ? w.p.y : f.y)) > 2.5 || g.terr.waterAt(x, z) > y + 0.3) continue; f.set(x, y, z); this.yaw = Math.atan2(t.x - x, t.z - z); return; } }
  dispose() { this.gone = true; this.g.foes.delete(this); this.free(); for (const o of this.gear || []) this.shed(o); this.x?.dispose(); this.x = null; }
}
/** All of them that are about tonight. */
export class Unsaid {
  constructor(g) { this.g = g; g.unsaid = this; this.list = []; this.att = new Set(); this.most = 2; this.cap = g.q.tier === 'desk' ? 8 : g.q.tier === 'low' ? 4 : 5; this.nameT = 0; this.count = 0; g.save.add('unsaid', () => this.count, (o) => (this.count = o || 0)); }
  load(all) { const P = this.g.people; for (const k of ['unsaid', 'unsaid_shield', ...(all ? ['castellan'] : [])]) P.load(k); }
  get n() { let n = 0; for (const s of this.list) if (s.alive) n++; return n; }
  spawn(kind, x, z, o) { const id = KIND[kind].id; if (!this.g.people.tpl[id]) { this.g.people.load(id); return null; } const s = new Shade(this, kind, x, z, o); this.list.push(s); return s; }
  /** a place to come up out of the ground near here, out of walls and out of water */
  spot(x, z, r0, r1, y, ok) { const g = this.g; for (let i = 0; i < 16; i++) { const an = R() * 6.283, r = r0 + R() * (r1 - r0), u = x + Math.sin(an) * r, w = z + Math.cos(an) * r, h = g.villages.ground(u, w, y + 1.6); if (Math.abs(h - y) > 5 || g.terr.waterAt(u, w) > h + 0.2 || g.places.solidAt(u, h + 1, w) || (ok && !ok(u, w))) continue; return [u, w, h + 0.5]; } return null; }
  woke(s) { const g = this.g, F = g.flags; if (!F.unsaid) { F.unsaid = 1; g.say(s.kind === 'lord' ? 'He turns his head.' : 'You half know its face.', 4, { now: 1 }); } }
  laid(s, i) {
    const g = this.g; this.count++; this.att.delete(s); g.director?.laid?.(s); if (s.kind === 'lord') return; if (this.nameT <= 0 || !this.list.some((o) => o.alive)) { const n = g.names?.next(); if (n) { this.nameT = 16; setTimeout(() => g.names.write(n, s.pos.toArray()), 900); } }
  }
  /** the bell, or the morning */
  release(p) { this.called = p || null; for (const s of this.list) s.release(); }
  clear() { for (const s of this.list) s.dispose(); this.list.length = 0; this.att.clear(); }
  update(dt) {
    const g = this.g; this.nameT -= dt; this.most = 2 + ((g.bondLevel || 0) > 3 ? 1 : 0); let near = 1e9, P = null; for (let i = this.list.length - 1; i >= 0; i--) { const s = this.list[i]; s.update(dt); if (s.gone) { s.dispose(); this.list.splice(i, 1); continue; } if (!s.alive) continue; const d = s.f.distanceTo(g.focus || g.dragon.pos); if (d < near) { near = d; P = s.pos; } if (d > 220) { s.dispose(); this.list.splice(i, 1); } } if (P) (this.wp ??= v()).copy(P); g.sound?.loop?.('unsaid_whisper_loop', P ? smooth(46, 8, near) * 0.7 : 0, this.wp ? { at: this.wp.toArray(), ref: 9 } : {});
  }
}
