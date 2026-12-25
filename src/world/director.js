import * as T from 'three';
import { clamp, damp, smooth } from '../core/math.js';
const R = Math.random, v = () => new T.Vector3(), a = v(), COMP = ['south', 'south-east', 'east', 'north-east', 'north', 'north-west', 'west', 'south-west'];
const LORD = { n: 'Aldren Voss', w: 'Castellan of Ashgrave. He was told to hold the gate, and nobody came back to say he could stop.' };
const TITLE = { tolven: 'Tolven', lowlantern: 'Lowlantern', skerrow: 'Skerrow' };
/** What happens tonight, and where. It happens whether you come or not. */
export class Director {
  constructor(g) {
    this.g = g; g.director = this; this.U = g.unsaid; this.raid = null; this.plan = null; this.won = 0; this.lost = 0; this.last = -1; this.walkT = 70; this.quietT = 0; this.hush = 0; this.post = null; this.lampT = 0; this.sky = 20; const n = (this.near = { x: 0, y: -99, z: 0, r: 2.4, label: 'Light it again', ok: () => !!this.dead && !g.talk, act: () => this.relight() }); g.foot.things.add(n);
    g.save.add('nights', () => ({ w: this.won, l: this.lost, d: this.last }), (o) => { this.won = o.w || 0; this.lost = o.l || 0; this.last = o.d ?? -1; }); g.onWake = () => this.wake(); g.onSpent = () => { this.stood = 0; g.say(g.dragon.F.mode === 'air' ? 'Its wings have given out. It will get you down. After that it is your turn.' : 'It lies down. It cannot get up yet. It is your turn.', 5.5, { now: 1 }); }; g.onRisen = () => { if (this.stood) g.onDeed('guard', {}); g.say('It gets up, and looks at you for some time.', 4.5); };
    const f0 = g.fireCone; g.fireCone = (o, d, L, c, dt, br) => { f0(o, d, L, c, dt, br); if (br.D.me) this.kindle(o, d, L, c); }; for (const k of ['ashgrave', 'tolven', 'lowlantern', 'skerrow']) g.villages.onTown((n, t) => { if (n === k && k === 'ashgrave') this.yard(t); });
  }
  forecast() { const p = this.plan; return p && !this.raid ? TITLE[p.n] : null; }
  dir(t) { const p = this.g.focus, an = Math.atan2(t.x - p.x, t.z - p.z); return COMP[((Math.round(an / (Math.PI / 4)) % 8) + 8) % 8]; }
  // ------------------------------------------------------------ the night's work
  think() {
    const g = this.g, h = g.sky.hour, d = g.day; if (h > 16 && this.day !== d) { this.day = d; this.plan = null; const first = !this.won && !this.lost, safe = g.bells?.rungDay === d; if (first || R() < (this.last === d - 1 ? 0.4 : 0.75)) { const L = Object.values(g.villages.towns).filter((t) => TITLE[t.name] && !(safe && t.name === 'tolven')).sort((p, q) => Math.hypot(p.x - g.focus.x, p.z - g.focus.z) - Math.hypot(q.x - g.focus.x, q.z - g.focus.z)); const t = first ? L[0] : L[Math.floor(R() * Math.min(3, L.length))]; if (t) this.plan = { n: t.name, h: first ? 20.4 : 20.6 + R() * 2.2 }; } }
    if (h > 18.5 || h < 5) this.U.load(); const p = this.plan; if (p && !this.raid && h > p.h && this.day === d) { this.plan = null; this.begin(p.n); }
  }
  begin(n) {
    const g = this.g, t = g.villages.towns[n], watch = g.chances?.watch() || 0; if (!t || this.raid) return; if (n === 'tolven' && g.bells?.rungDay === g.day) return; this.U.load(); this.last = g.day; t.raid = 1; t.alarm = 1; this.raid = { t, n, left: Math.max(4, 7 + 2 * Math.min(4, this.won) - watch * 2), laid: 0, spT: 1, farT: 5 + watch * 14, taken: 0, dark: 0, T: 0 }; const d = Math.hypot(t.x - g.focus.x, t.z - g.focus.z); g.sound?.mus?.phrase('sting_danger', 0.7); g.sound?.play('town_handbell_1', { at: [t.x, t.y + 8, t.z], ref: 120, late: 1, rate: 0.8 });
    g.say(d < 260 ? `The lamps are going out.` : `${this.dir(t)[0].toUpperCase() + this.dir(t).slice(1)} of you, the lamps of ${t.title} are going out.`, 6.5, { now: 1 }); if (watch) g.say(watch > 1 ? 'But both the towers are burning, and they had warning. There are fewer than there might have been.' : 'But the tower is burning, and they had warning.', 5, { keep: 1 }); if (d > 260) g.ui.teach('raid', 'Somebody should <b>go</b>. The book will show you where.', 'Somebody should <b>go</b>. The book <kbd>M</kbd> will show you where.', 6);
  }
  night(dt) {
    const g = this.g, U = this.U, X = this.raid, t = X.t, p = g.focus, d = Math.hypot(p.x - t.x, p.z - t.z), h = g.sky.hour, here = d < t.r + 70 && p.y < t.y + 80; X.T += dt; this.hush = here ? 0.62 : d < 700 ? 0.3 : 0; if (h > 5.1 && h < 12) return this.end(X.laid >= 4);
    if (here) {
      if (!X.met) { X.met = 1; g.bond.gain('place', 0.4); } X.spT -= dt; const n = U.n; if (X.left > 0 && n < Math.min(U.cap, 3 + Math.floor(X.laid / 2)) && X.spT < 0) { const foot = g.foot.on, c = foot ? p : t.landing || t, s = U.spot(c.x ?? t.x, c.z ?? t.z, foot ? 9 : 4, foot ? 20 : t.r * 0.7, foot ? p.y : t.y, (x, z) => Math.hypot(x - t.x, z - t.z) < t.r * 1.05); X.spT = 0.6; if (s) { const heavy = this.won + this.lost > 0 || X.laid > 2; if (U.spawn(heavy && R() < 0.34 ? 'shield' : 'plain', s[0], s[1], { y: s[2], town: t })) { X.left--; X.spT = n < 2 ? 0.7 : 3 + R() * 3; } } }
      if (X.left <= 0 && U.n === 0) return this.end(true); if (t.dark > 0.96) { X.dark += dt; if (X.dark > 26) { X.dark = 0; X.taken++; if (X.taken === 1) g.say('It is quite dark now. Somebody indoors has stopped answering.', 5); } }
    } else { X.farT -= dt; if (X.farT < 0) { X.farT = 7 + R() * 5; const L = t.lamps.filter((l) => l.on && !l.e.gone); if (L.length) { const l = L[Math.floor(R() * L.length)]; g.villages.snuff(l.x, l.y, l.z, 5); } else if (++X.taken > 5) return this.end(false); } }
  }
  end(won) {
    const g = this.g, X = this.raid, t = X.t; this.raid = null; t.raid = 0; this.hush = 0; this.U.release(); const near = Math.hypot(g.focus.x - t.x, g.focus.z - t.z) < 400; if (won) { this.won++; g.onDeed('raid_won', { t }); g.sound?.mus?.phrase('sting_dawn', 0.8); if (near) { g.say('It goes back down to the low ground. Behind you, somebody opens a door.', 6); g.bond.gain('fight', 2); } } else { this.lost++; g.onDeed('raid_lost', { t, n: 2 + Math.min(3, X.taken >> 1) }); if (near || X.met) g.say(`${t.title} stays dark until morning.`, 5); } g.save.write?.();
  }
  /** a bell, and they can all go home */
  peace(p) { this.U.release(p); if (this.raid) this.end(true); this.plan = null; this.quietT = 200; }
  // ------------------------------------------------------------ out on the low ground
  wander(dt) {
    const g = this.g, U = this.U, f = g.foot; const out = f.on && f.mode === 'ground' && g.sky.night > 0.5 && !this.raid && !g.talk && !f.busy && !g.villages.inside(f.pos, 1.3) && g.threat < 0.1; if (!out) { if (g.threat < 0.1) this.walkT = Math.max(this.walkT, 28); if (!this.raid) this.hush = g.villages.inside(g.focus, 1.3) ? 0 : U.n ? 0.5 : 0; return; }
    this.walkT -= dt; this.hush = U.n ? 0.55 : this.walkT < 9 ? 0.5 * smooth(9, 2, this.walkT) : 0; if (this.walkT < 0 && !U.n && f.pos.y < 420) { this.walkT = 95 + R() * 90; const n = 2 + (R() < 0.4 ? 1 : 0) + (this.won > 2 ? 1 : 0); for (let i = 0; i < n; i++) { const s = U.spot(f.pos.x, f.pos.z, 11, 17, f.pos.y); if (s) U.spawn(this.won > 0 && i === 0 && R() < 0.5 ? 'shield' : 'plain', s[0], s[1], { y: s[2], post: { x: f.pos.x, z: f.pos.z } }); } }
  }
  // ------------------------------------------------------------ the garrison
  yard(t) { const P = t.plan; this.ash = { t, S: P.spawn, to: (p) => P.to(p), yaw: P.yaw }; }
  garrison() {
    const g = this.g, A = this.ash; if (!A || g.flags.ashFree || g.bells?.lit[3]) return; const d = Math.hypot(g.focus.x - A.t.x, g.focus.z - A.t.z); if (d < 420) this.U.load(true); if (d < 130 && !this.post && g.people.tpl.castellan && g.people.tpl.unsaid_shield) { this.post = []; const L = A.S.foes, n = this.U.cap >= 8 ? 5 : 4; L.slice(0, n + 1).forEach((q, i) => { const [x, y, z] = A.to(q), lord = i === 2, yaw = A.yaw + (i % 2 ? 0.3 : -0.3); const s = this.U.spawn(lord ? 'lord' : i % 3 === 1 ? 'plain' : 'shield', x, z, { y: y + 0.6, yaw, post: { x, z, yaw } }); if (s) { this.post.push(s); if (lord) this.lord = s; } }); }
    if (this.post && d > 200) { for (const s of this.post) if (!s.gone) s.gone = true; this.post = this.lord = null; } const L = this.lord; if (L?.alive && L.angry && !L.said) { L.said = 1; g.sound?.mus?.phrase('sting_danger', 1); g.ui.place('The Castellan', 'hold the gate'); } if (L?.alive && !L.half && L.hp < L.hp0 * 0.5) { L.half = 1; g.say('“Hold,” he says. It is the only word he has kept.', 4.5, { now: 1 }); for (let i = 0; i < 2; i++) { const s = this.U.spot(L.f.x, L.f.z, 5, 9, L.f.y); if (s) { const q = this.U.spawn('plain', s[0], s[1], { y: s[2], quick: 1, post: { x: L.f.x, z: L.f.z } }); q?.anger(); } } }
  }
  /** one of them has been laid down */
  laid(s) {
    const g = this.g; if (g.me.spent) this.stood = 1; if (this.raid) this.raid.laid++; if (s.kind !== 'lord') return; this.post = this.lord = null; g.flags.ashFree = 1; g.combat.slow = 0.35; setTimeout(() => (g.combat.slow = 1), 1100); setTimeout(() => { g.names.write(LORD, s.pos.toArray()); this.U.release(s.pos); }, 1500); setTimeout(() => { g.onDeed('castle', {}); g.sound?.mus?.phrase('sting_discovery', 0.8); g.say('One after another, along the wall, they put down what they were carrying.', 6, { keep: 1 }); g.say('Nobody is guarding the Ash Tongue now.', 5, { keep: 1 }); }, 9000); g.bond.gain('fight', 4);
  }
  // ------------------------------------------------------------ lamps, relit
  kindle(o, d, L, cos) { const V = this.g.villages, t = V.inside(o, 1.6); if (!t || !t.dark) return; for (const l of t.lamps) { if (!l.snuffed || l.e.gone) continue; a.set(l.x - o.x, l.y - o.y, l.z - o.z); const q = a.length(); if (q < L * 0.8 && a.dot(d) / q > cos) { V.relight(l); return; } } }
  relight() { const l = this.dead; if (!l) return; this.g.foot.body?.play('interact', { up: true, in: 0.12, rate: 1.4 }); this.g.villages.relight(l); this.g.bond.gain('place', 0.15); this.dead = null; }
  lamps(dt) { this.lampT -= dt; if (this.lampT > 0) return; this.lampT = 0.3; this.dead = null; const g = this.g, f = g.foot; if (!f.on) return; const t = g.villages.inside(f.pos, 1.2); if (!t?.dark) return; let bd = 2.6; for (const l of t.lamps) { if (!l.snuffed || l.e.gone || Math.abs(l.y - f.pos.y) > 4.5) continue; const d = Math.hypot(l.x - f.pos.x, l.z - f.pos.z); if (d < bd) { bd = d; this.dead = l; } } const l = this.dead; if (l) { this.near.x = l.x; this.near.y = f.pos.y; this.near.z = l.z; } }
  // ------------------------------------------------------------ other dragons
  skies(dt) {
    this.sky -= dt; if (this.sky > 0) return; this.sky = 6; const g = this.g, W = g.world, p = g.focus, H = g.terr.info.sites.hallowtooth, night = g.sky.night > 0.6; for (const d of W.drakes) { const q = Math.hypot(d.pos.x - p.x, d.pos.z - p.z); if (q > 2600 || (d.kind === 'hush' && g.sky.night < 0.25 && d.mode !== 'die')) d.gone = true; } if (W.drakes.length || g.t < 60) return;
    if (!night && H) { const L = [[H[0] - 700, H[1] + 500, 0.3, 1], [1700, -300, 0.62, -1]]; for (const [x, z, temper, dir] of L) if (Math.hypot(x - p.x, z - p.z) < 1700) { W.wild({ home: [x, z], homeR: 520, alt: 380, temper, dir, eyeHue: 0.4 }); break; } } else if (night && g.day > 0 && !g.foot.on && this.wyrmDay !== g.day && R() < 0.05) { this.wyrmDay = g.day; W.wyrm({ home: [p.x * 0.6, p.z * 0.6], homeR: 560, alt: Math.max(260, p.y) }); g.say('Everything has gone quiet. Even the wind over the wings.', 5); }
  }
  // ------------------------------------------------------------ waking up
  wake() {
    const g = this.g, f = g.foot, F = g.dragon.F, W = g.world; this.U.clear(); this.post = this.lord = null; if (this.raid && this.raid.met) this.end(false); const h = g.sky.hour + 3; if (h >= 24) g.day++; g.sky.hour = h % 24; let [x, z] = W.spot(f.pos.x, f.pos.z, 90); f.wake(v().set(x, g.villages.ground(x, z), z), f.yaw); f.mode = 'ground'; F.mode = 'walk'; F.vel.set(0, 0, 0); F.landT = 5; const an = f.yaw + 1.9; F.pos.set(x + Math.sin(an) * 5.4, 0, z + Math.cos(an) * 5.4); F.pos.y = g.terr.heightAt(F.pos.x, F.pos.z); F.heading = an + Math.PI * 0.72; F.gs = 0; g.comp.left?.(); g.comp.next = 40; g.threat = 0; f.draw(false); f.sm = null; setTimeout(() => g.say('You wake with its chin across your legs. It has not slept.', 6, { now: 1 }), 900); g.bond.gain('rest');
  }
  update(dt) {
    const g = this.g; this.quietT -= dt; this.think(); if (this.raid) this.night(dt); else { if (this.quietT < 0) this.wander(dt); else this.hush = 0; if (this.U.n && !this.post && g.sky.night < 0.12) this.U.release(); } this.garrison(); this.lamps(dt); this.skies(dt); g.wx.hushWant = damp(g.wx.hushWant || 0, clamp(this.post && this.lord?.angry ? 0.35 : this.hush), 1.5, dt);
  }
}
