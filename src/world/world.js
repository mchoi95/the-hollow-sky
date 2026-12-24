import { Drake } from './drakes.js'; import { Beasts } from '../life/beasts.js'; import { Murmurs } from '../life/murmurs.js'; import { Names } from '../life/names.js'; import { Deeds } from '../life/deeds.js'; import { Guide } from '../life/guide.js';
import { damp } from '../core/math.js';
/** Everything that goes on whether you are there or not. */
export class World {
  constructor(g) { this.g = g; this.drakes = []; }
  async boot() { const g = this.g; new Names(g); new Deeds(g); new Beasts(g); new Murmurs(g); await g.creatures.boot(); this.parts = [g.creatures, g.murmurs, new Guide(g)]; this.herds(); }
  /** grass near water for the grazers, high ground for what eats them */
  spot(x, z, r = 220) { const C = this.g.creatures; for (let i = 0; i < 60; i++) { const a = i * 2.4, q = r * Math.sqrt(i / 60), u = x + Math.cos(a) * q, v = z + Math.sin(a) * q; if (C.ok(u, v) && this.g.terr.heightAt(u, v) < 520) return [u, v]; } return [x, z]; }
  herds() { const C = this.g.creatures, H = [['hart', 620, -620, 7], ['hart', -620, 1450, 6], ['hart', 1500, 180, 6], ['hart', -900, -500, 7], ['wolf', 300, -1050, 4, { dir: 1 }], ['wolf', -1500, 600, 4, { dir: -1 }], ['sheep', -1560, -210, 9, { range: 70 }], ['sheep', 1330, -560, 7, { range: 60 }], ['hoarback', -1450, -80, 4, { range: 160 }]]; for (const [k, x, z, n, o] of H) { const [u, v] = this.spot(x, z); C.herd(k, u, v, n, { back: 1, ...o }); } }
  wyrm(o) { const d = new Drake(this.g, this.g.DS, 'hush', o); this.drakes.push(d); return d; }
  wild(o) { const d = new Drake(this.g, this.g.DS, 'wild', o); this.drakes.push(d); return d; }
  /** what the map in the book knows */
  marksOnMap() { const g = this.g, o = []; for (const n in g.villages.towns) { const t = g.villages.towns[n]; o.push({ k: 'town', x: t.x, z: t.z, name: t.title, known: t.known }); } const S = g.terr.info.sites, W = { ashgrave: 'Ashgrave', spire: 'Drowned Spire', hallowtooth: 'Hallowtooth', bluestair: 'The Blue Stair', longfall: 'Longfall', skerrow: 'Skerrow', lowlantern: 'Lowlantern' }; for (const k in W) if (!g.villages.towns[k] && S[k]) o.push({ k: 'spot', x: S[k][0], z: S[k][1], name: W[k], known: this.seen?.has(k) }); return o; }
  /** the first time you see a place it is given its name */
  arrive(dt) { this.at = (this.at || 0) - dt; if (this.at > 0) return; this.at = 0.7; const g = this.g, p = g.focus || g.dragon.pos, S = g.terr.info.sites; this.seen ??= new Set(); const SAY = { tolven: ['Tolven', 'where time is kept by bell'], lowlantern: ['Lowlantern', 'where nobody speaks after dark'], skerrow: ['Skerrow', 'a stone for every word regretted'], ashgrave: ['Ashgrave', 'whose garrison never left'], spire: ['The Drowned Spire', 'still keeping its hours'], hallowtooth: ['Hallowtooth', 'straight under the Hollow'], bluestair: ['The Blue Stair', 'a river that stopped to listen'], longfall: ['Longfall', 'where the lake leaves the world'] }; for (const k in SAY) { if (!S[k] || this.seen.has(k)) continue; const d = Math.hypot(p.x - S[k][0], p.z - S[k][1]); if (d < (k === 'hallowtooth' ? 520 : 260)) { this.seen.add(k); if (g.villages.towns[k]) g.villages.towns[k].known = true; g.ui.place(...SAY[k]); g.sound?.mus?.phrase('sting_discovery', 0.55); g.bond.gain('place'); break; } } }
  store(S) { S.add('seen', () => [...(this.seen || [])], (o) => { this.seen = new Set(o); for (const k of o) if (this.g.villages.towns[k]) this.g.villages.towns[k].known = true; }); }
  update(dt) {
    this.arrive(dt);
    const g = this.g; g.hushNear = damp(g.hushNear || 0, 0, 1.2, dt); g.muted = Math.max(0, (g.muted || 0) - dt * 0.4); for (let i = this.drakes.length - 1; i >= 0; i--) { const d = this.drakes[i]; d.update(dt); if (d.gone) { d.dispose(); this.drakes.splice(i, 1); } } for (const p of this.parts) p.update(dt); g.pipe.fx.hush = Math.max(g.pipe.fx.hush, (g.hushNear || 0) * 0.7, g.muted || 0);
  }
}
