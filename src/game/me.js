import * as T from 'three';
import { clamp, damp, smooth } from '../core/math.js';
const a = new T.Vector3(), b = new T.Vector3();
/** You and what can happen to you. There is no "game over" here; there is waking up later, and what happened meanwhile. */
export class Me {
  constructor(g) { this.g = g; this.hp = 1; this.last = 99; this.hurtFx = 0; g.hurtMe = (d, i = {}) => this.hurt(d, i); g.meHit = (p, r) => { const f = g.foot; return f?.on ? a.copy(f.pos).setY(f.pos.y + 1).distanceTo(p) < r : g.dragon.F.pos.distanceTo(p) < 5; }; }
  get D() { return this.g.dragon; }
  hurt(d, i) {
    const g = this.g, D = this.D, f = g.foot; if (this.sleep || g.godmode) return; if (i.cone) { const [o, dir, L, cos] = i.cone; b.copy(f?.on ? f.pos : D.F.pos).sub(o); const l = b.length(); if (l > L || b.dot(dir) / l < cos) return; } d *= 1 - 0.05 * (g.bondLevel || 0); this.last = 0; this.hurtFx = Math.min(1, this.hurtFx + d * 2.6 + (i.dt ? 0 : 0.18));
    if (f?.on) { if (f.guard?.(d, i)) return; if (f.fine) d *= 0.78; this.hp -= d; f.struck?.(d, i); if (!i.dt) { g.rig.hit(0.3 + d); g.sound?.play(g.who === 'rider_b' ? 'player_hurt_m' : 'player_hurt_f', { vol: 0.8 }); } if (this.hp <= 0) this.fall(); return; }
    D.hp -= d * 0.85 * ((D.tack || 0) > 1 ? 0.7 : 1); if (!i.dt) { D.pain = 1; g.sound?.dragon('hurt', {}, D); g.rig.hit(0.4 + d); D.F.roll += (Math.random() - 0.5) * 5 * (i.k || 1); } if (D.hp <= 0) { D.hp = 0; if (!this.spent) { this.spent = true; g.onSpent?.(); } }
  }
  /** wings that have given out: the dragon will get you both down, and then it has to lie still */
  steer(w) { if (!this.spent) return w; const D = this.D, F = D.F; if (F.mode === 'air') { w.x = clamp(w.x * 0.35 + Math.sin(this.g.t * 1.3) * 0.25, -0.6, 0.6); w.y = F.h > 45 ? -0.3 + clamp(w.y, -1, 0.4) * 0.3 : Math.min(w.y, 0) * 0.3 + (F.vel.y < -9 ? 0.35 : 0); w.flap = F.h < 26 && F.vel.y < -6; w.dive = false; w.fire = false; w.land = F.h < 60; } else { w.flap = false; w.x = w.y = 0; w.rest = true; w.fire = false; } return w; }
  fall() { const g = this.g; this.hp = 0; this.sleep = 0.001; g.foot?.collapse?.(); g.fadeTo = 0; g.sound?.mus?.phrase('sting_death', 0.7); }
  update(dt) {
    const g = this.g, D = this.D; this.last += dt; this.hurtFx = damp(this.hurtFx, 0, 1.3, dt); const low = g.foot?.on ? this.hp : D.hp; g.pipe.fx.hurt = clamp(this.hurtFx + smooth(0.35, 0.05, low) * (0.4 + 0.15 * Math.sin(g.t * 3.2))); if (this.last > 7 && !this.sleep) this.hp = Math.min(1, this.hp + dt / 24); const grounded = D.F.mode === 'walk'; if (this.last > 9 && (grounded || !this.spent)) D.hp = Math.min(1, D.hp + dt / (this.spent ? 34 : grounded ? 45 : 160)); if (this.spent && D.hp > 0.42) { this.spent = false; g.onRisen?.(); }
    D.rig.curl = damp(D.rig.curl || 0, this.spent && grounded ? 1 : D.nap || 0, 1.2, dt); if (this.sleep) { this.sleep += dt; if (this.sleep > 3.4 && !this.woke) { this.woke = true; g.onWake?.(); this.hp = 0.7; } if (this.sleep > 4.4) { this.sleep = 0; this.woke = false; g.fadeTo = 1; } }
  }
}
