import { damp } from '../core/math.js';
const R = Math.random, TITLE = { tolven: 'Tolven', lowlantern: 'Lowlantern', skerrow: 'Skerrow' };
const WOKE = ['It has put a wing over you. It pretends that this was an accident.', 'Frost on the saddle. In a circle around the two of you, the grass is dry.', 'You wake before it does. It snores on two notes.', 'Something very large went by in the night. The prints go around you both, with care.', 'You dreamed of a bell, and of nobody ringing it.', 'It is already awake. It has been watching the road for you.', 'There is a feather in your glove. You do not remember a feather.'];
/** Lie down against its side until the light changes. The world does not wait for you. */
export class Rest {
  constructor(g) { this.g = g; g.rest = this; this.t = 0; this.i = Math.floor(R() * WOKE.length); this.k = 0; }
  get night() { const h = this.g.sky.hour; return h > 17.5 || h < 5.5; }
  /** why not, if not */
  no() { const g = this.g, F = g.dragon.F, X = g.director?.raid; if (this.t) return 'In a moment'; if (F.mode !== 'walk' || F.speed > 6) return 'Land first'; if (F.swim) return 'Not on the water'; if (g.me.spent) return 'It is hurt. Somebody has to stay awake'; if (g.foot.on && (g.foot.mode !== 'ground' || g.foot.pos.distanceTo(F.pos) > 40)) return 'Not without your dragon'; if ((g.threat || 0) > 0.15 || g.unsaid?.n > 0 || (X && Math.hypot(X.t.x - F.pos.x, X.t.z - F.pos.z) < 500)) return 'Not here. Not now'; return null; }
  start() { const g = this.g; if (this.no()) return false; if (!g.foot.on) g.foot.down(); this.t = 0.001; this.done = 0; g.fadeTo = 0; g.sound?.dragon('snort', { vol: 0.5 }, g.dragon); return true; }
  update(dt) {
    const g = this.g, D = g.dragon, h = g.sky.hour; if (this.tell && (this.tell.t -= dt) < 0) { const [w, n] = this.tell.l; this.tell = null; g.say(w, 5.5); if (n) g.say(n, 6, { keep: 1 }); } if (!this.t) { if (g.foot.on && (h > 21.4 || h < 4) && !this.hint && !this.no()) { this.hint = 1; g.ui.teach('rest', 'Enough for one night? The <b>book</b> has a page for sleeping.', 'Enough for one night? The <b>book</b> <kbd>M</kbd> has a page for sleeping.', 6); } return; }
    this.t += dt; D.rig.curl = damp(D.rig.curl || 0, 1, 1.5, dt); if (this.t > 2.4 && !this.done) { this.done = 1; this.pass(); } if (this.t > 3.6) { this.t = 0; g.fadeTo = 1; }
  }
  pass() {
    const g = this.g, h0 = g.sky.hour, h1 = this.night ? 6.05 : 18.2, span = (h1 - h0 + 24) % 24, A = g.director, p = A.plan, X = A.raid, D = g.dragon; let news = null;
    // whatever was going to happen tonight happens without you
    const at = X ? X.n : p && (p.h - h0 + 24) % 24 < span ? p.n : null; if (at) { const t = g.villages.towns[at], won = R() < 0.25 + 0.3 * (g.chances?.watch() || 0) + (X ? X.laid * 0.08 : 0); A.plan = null; if (!X) { A.last = g.day; A.raid = { t, n: at, left: 0, laid: 0, taken: won ? 0 : 3, dark: 0, T: 0 }; } A.end(won); news = won ? `In the night, ${TITLE[at] || t.title} held without you.` : `You slept. ${TITLE[at] || t.title} did not. You will hear about it.`; }
    if (h1 < h0) g.day++; g.sky.hour = h1; g.me.hp = 1; D.hp = 1; D.breath.tank = 1; if (D.F.tired) D.F.tired = 0; g.unsaid?.clear?.(); g.wx.left = Math.min(g.wx.left, 5 + R() * 60); if (g.wx.now === 'storm') g.wx.set('fair', true); g.terr.shFull = true; g.clouds.fresh = true; g.bond.gain('rest'); g.save.write?.(); this.i = (this.i + 1 + Math.floor(R() * 3)) % WOKE.length; this.tell = { t: 1.6, l: [WOKE[this.i], news] };
  }
}
