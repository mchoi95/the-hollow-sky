import { clamp, damp, smooth } from '../core/math.js';
const R = Math.random, LV = [0, 5, 14, 27, 44, 66, 90];
export const TRAITS = ['pride', 'curiosity', 'greed', 'nerve', 'mischief'];
const PIECE = [['Ish', 'Var', 'Oru', 'Thel', 'Maro', 'Kesh', 'Sael', 'Ulva', 'Ynn', 'Drev', 'Hael', 'Corv'], ['a', 'en', 'ou', 'iri', 'eth', 'um', 'ael', 'o'], ['mar', 'veth', 'lun', 'drae', 'soth', 'win', 'khar', 'nell'], ['is', 'row', 'ath', 'une', 'or', 'iel', 'esh', 'ay']];
const rnd = (s) => () => { s |= 0; s = (s + 0x6d2b79f5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
// kind: [worth, seconds before it counts again, which leaning enjoys it]
const WORTH = { ride: [0.45, 0], skim: [0.55, 6, 'mischief'], dive: [0.7, 14, 'nerve'], thread: [0.9, 12, 'nerve'], storm: [0.8, 40, 'nerve'], high: [0.8, 90, 'pride'], roar: [0.25, 30, 'pride'], place: [1.6, 0, 'curiosity'], wonder: [1.8, 60, 'curiosity'], pet: [1.5, 75], feed: [2.2, 120, 'greed'], gift: [2.4, 60, 'greed'], rest: [2, 200], caught: [2.6, 45], fight: [2.2, 20, 'nerve'], race: [3, 60, 'pride'], buzz: [0.6, 25, 'mischief'], bell: [5, 0], guard: [3, 60] };
/** Who this dragon is, and what the two of you are becoming. */
export class Bond {
  constructor(g, seed) { this.g = g; g.bond = this; this.seed = seed ?? (Math.random() * 1e9 | 0); const r = rnd(this.seed); const T = (this.T = {}); for (const k of TRAITS) T[k] = 0.18 + r() * 0.34; const o = [...TRAITS].sort(() => r() - 0.5); T[o[0]] = 0.82 + r() * 0.16; T[o[1]] = 0.62 + r() * 0.16; T[o[4]] = 0.04 + r() * 0.1; this.order = o; this.name = PIECE.map((p) => p[Math.floor(r() * p.length)]); this.x = 0; this.cd = {}; this.count = {}; this.since = 0; this.sync(); }
  sync() { let l = 0; while (l < 6 && this.x >= LV[l + 1]) l++; this.g.bondLevel = l; const n = (this.known = [0, 1, 2, 2, 3, 4, 4][l]); this.said = this.name.slice(0, n).join(''); this.g.dragon.F.trust = 0.16 + l * 0.12; return l; }
  /** what you may call it so far */
  call(cap) { return this.known >= 4 ? this.said : this.known ? this.said + '…' : cap ? 'The dragon' : 'the dragon'; }
  gain(k, m = 1) { const W = WORTH[k]; if (!W || this.cd[k] > this.g.t) return 0; this.cd[k] = this.g.t + W[1]; const lk = W[2] ? 0.45 + this.T[W[2]] * 1.35 : 1; const n = (this.count[k] = (this.count[k] || 0) + 1); const d = W[0] * m * lk * (k === 'ride' || k === 'bell' ? 1 : 1 / (1 + n * 0.045)); return this.add(d, k); }
  add(d, k) { const g = this.g, a = g.bondLevel; this.x = clamp(this.x + d, 0, 100); if (d > 0.5) this.glow = 1; const l = this.sync(); if (l > a) g.onBond?.(l, a, k); return d; }
  hurt(d) { this.add(-d * (1.2 - this.T.nerve)); }
  update(dt) {
    const g = this.g, F = g.dragon.F; this.glow = damp(this.glow || 0, 0, 0.5, dt); if (g.foot?.on) return; this.rt = (this.rt || 0) + dt; if (this.rt > 60) { this.rt = 0; this.gain('ride'); } if (F.mode !== 'air') return;
    if (g.dragon.skim > 0.55 && F.speed > 34) { this.sk = (this.sk || 0) + dt; if (this.sk > 2.2) { this.sk = 0; this.gain('skim'); } } if (F.speed > 78) this.fast = 1; if (this.fast && F.speed > 48 && F.h < 14) { this.fast = 0; this.gain('dive'); } if (F.speed < 40) this.fast = 0; if (F.pos.y > 1000) this.gain('high'); if ((g.wx?.c?.rain || g.W.rain) > 0.7 && F.pos.y > 300) this.gain('storm');
  }
  save() { return { s: this.seed, x: +this.x.toFixed(2), c: this.count }; }
  static from(g, o) { const b = new Bond(g, o?.s); if (o) { b.x = o.x || 0; b.count = o.c || {}; b.sync(); } return b; }
}
/** how it would be put by somebody who has watched it for a while */
export function nature(b) { const T = b.T, W = { pride: ['Proud. It will not be hurried, and it does not care to be laughed at.', 'It has no vanity at all.'], curiosity: ['It has to put its nose in everything. New country pleases it more than food.', 'Nothing much surprises it.'], greed: ['It hoards. Feed it, and mind your buttons.', 'It would give you the last bite.'], nerve: ['It likes the steep way down. Storms make it sing.', 'It is careful, and it wishes you were.'], mischief: ['It thinks it is funny. The sheep do not.', 'It takes things seriously, being alive included.'] }; return [W[b.order[0]][0], W[b.order[1]][0], W[b.order[4]][1]]; }
