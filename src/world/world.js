import { Drake } from './drakes.js'; import { Beasts } from '../life/beasts.js'; import { Murmurs } from '../life/murmurs.js';
import { damp } from '../core/math.js';
/** Everything that goes on whether you are there or not. */
export class World {
  constructor(g) { this.g = g; this.drakes = []; }
  async boot() { const g = this.g; new Beasts(g); new Murmurs(g); await g.creatures.boot(); this.parts = [g.creatures, g.murmurs]; }
  wyrm(o) { const d = new Drake(this.g, this.g.DS, 'hush', o); this.drakes.push(d); return d; }
  wild(o) { const d = new Drake(this.g, this.g.DS, 'wild', o); this.drakes.push(d); return d; }
  update(dt) {
    const g = this.g; g.hushNear = damp(g.hushNear || 0, 0, 1.2, dt); g.muted = Math.max(0, (g.muted || 0) - dt * 0.4); for (let i = this.drakes.length - 1; i >= 0; i--) { const d = this.drakes[i]; d.update(dt); if (d.gone) { d.dispose(); this.drakes.splice(i, 1); } } for (const p of this.parts) p.update(dt); g.pipe.fx.hush = Math.max(g.pipe.fx.hush, (g.hushNear || 0) * 0.7, g.muted || 0);
  }
}
