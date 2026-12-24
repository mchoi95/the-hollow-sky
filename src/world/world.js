import { Drake } from './drakes.js'; import { Beasts } from '../life/beasts.js'; import { Murmurs } from '../life/murmurs.js';
import { damp } from '../core/math.js';
/** Everything that goes on whether you are there or not. */
export class World {
  constructor(g) { this.g = g; this.drakes = []; }
  async boot() { const g = this.g; new Beasts(g); new Murmurs(g); await g.creatures.boot(); this.parts = [g.creatures, g.murmurs]; this.herds(); }
  /** grass near water for the grazers, high ground for what eats them */
  spot(x, z, r = 220) { const C = this.g.creatures; for (let i = 0; i < 60; i++) { const a = i * 2.4, q = r * Math.sqrt(i / 60), u = x + Math.cos(a) * q, v = z + Math.sin(a) * q; if (C.ok(u, v) && this.g.terr.heightAt(u, v) < 520) return [u, v]; } return [x, z]; }
  herds() { const C = this.g.creatures, H = [['hart', 620, -620, 7], ['hart', -620, 1450, 6], ['hart', 1500, 180, 6], ['hart', -900, -500, 7], ['wolf', 300, -1050, 4, { dir: 1 }], ['wolf', -1500, 600, 4, { dir: -1 }], ['sheep', -1560, -210, 9, { range: 70 }], ['sheep', 1330, -560, 7, { range: 60 }], ['hoarback', -1450, -80, 4, { range: 160 }]]; for (const [k, x, z, n, o] of H) { const [u, v] = this.spot(x, z); C.herd(k, u, v, n, { back: 1, ...o }); } }
  wyrm(o) { const d = new Drake(this.g, this.g.DS, 'hush', o); this.drakes.push(d); return d; }
  wild(o) { const d = new Drake(this.g, this.g.DS, 'wild', o); this.drakes.push(d); return d; }
  update(dt) {
    const g = this.g; g.hushNear = damp(g.hushNear || 0, 0, 1.2, dt); g.muted = Math.max(0, (g.muted || 0) - dt * 0.4); for (let i = this.drakes.length - 1; i >= 0; i--) { const d = this.drakes[i]; d.update(dt); if (d.gone) { d.dispose(); this.drakes.splice(i, 1); } } for (const p of this.parts) p.update(dt); g.pipe.fx.hush = Math.max(g.pipe.fx.hush, (g.hushNear || 0) * 0.7, g.muted || 0);
  }
}
