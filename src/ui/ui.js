import { clamp, damp, smooth } from '../core/math.js'; import { Book } from './book.js';
const $ = (i) => document.getElementById(i), el = (t, c, p, h) => { const e = document.createElement(t); if (c) e.className = c; if (h !== undefined) e.innerHTML = h; p?.append(e); return e; };
/** As little on the glass as will do. Words come when they are needed and go when they are not. */
export class UI {
  constructor(g) {
    this.g = g; g.ui = this; const u = $('ui'); this.cap = el('div', '', u); this.cap.id = 'cap'; this.big = el('div', '', u); this.big.id = 'place'; this.q = []; this.capT = 0; this.word = $('word'); this.talk = el('div', '', u); this.talk.id = 'talk'; this.tip = el('div', '', u); this.tip.id = 'tip'; this.bars = el('div', '', u, '<i id="hp"></i><i id="tank"></i>'); this.bars.id = 'bars'; g.say = (t, s, o) => this.say(t, s, o); this.book = new Book(g, this); const b = $('bookb'); if (b) { const f = (e) => { e.preventDefault(); e.stopPropagation(); this.book.toggle(); }; b.addEventListener('click', f); }
    if (localStorage.getItem('hs.large') === '1') document.body.classList.add('large'); this.fire = $('b-fire'); this.seen = new Set(JSON.parse(localStorage.getItem('hs.tips') || '[]')); this.tt = 0; this.tq = []; this.idle = 0;
  }
  // ---- a line at the foot of the picture
  say(t, s, o = {}) { if (!t) return; const d = s || clamp(1.6 + t.length * 0.055, 2.4, 9); if (o.now) { this.q.length = 0; this.capT = 0; } if (this.q.length > 2 && !o.keep) return; if (this.q.some((x) => x.t === t) || this.cur === t) return; this.q.push({ t, d, c: o.c || '' }); }
  /** the name of where you are, once, large */
  place(t, s) { const b = this.big; b.innerHTML = `<b>${t}</b>${s ? `<span>${s}</span>` : ''}`; b.classList.remove('on'); void b.offsetWidth; b.classList.add('on'); }
  // ---- one thing to know, at the moment it is useful, once ever
  teach(k, touch, keys, d = 7) { if (this.seen.has(k)) return false; this.seen.add(k); try { localStorage.setItem('hs.tips', JSON.stringify([...this.seen])); } catch {} this.tq.push({ t: this.g.q.touch ? touch : keys, d }); return true; }
  update(dt) {
    const g = this.g, I = g.input; this.capT -= dt; if (this.capT < 0.35 && this.cur) { this.cap.classList.remove('on'); } if (this.capT <= 0) { this.cur = null; const n = this.q.shift(); if (n && !this.open) { this.cap.innerHTML = n.t; this.cap.className = 'on ' + n.c; this.capT = n.d; this.cur = n.t; } } this.tt -= dt; if (this.tt < 0.4) this.tip.classList.remove('on'); if (this.tt <= 0 && this.tq.length && !g.talk) { const n = this.tq.shift(); this.tip.innerHTML = n.t; this.tip.classList.add('on'); this.tt = n.d; }
    if (I.took('book')) this.book.toggle(); if (I.took('menu')) this.book.toggle('ways'); const f = g.foot, F = g.dragon.F; let w = ''; if (!g.talk && !this.book.open && !g.folk?.scene && g.fadeTo !== 0) { if (f.on) w = f.ctx?.label || (g.q.touch && F.pos.distanceTo(f.pos) > 30 && g.comp.m !== 'come' && !g.me.spent ? 'Call' : ''); else if (F.mode === 'walk' && !g.me.spent) w = F.gs < 2 && !F.swim ? 'Step down' : ''; else if (F.mode === 'air' && F.h > 60 && F.speed < 200) w = 'Leap'; } if (w !== this.w) { this.w = w; const e = this.word; if (e) { e.innerHTML = w ? (g.q.touch ? w : `<kbd>E</kbd>${w}`) : ''; e.style.display = w ? '' : 'none'; e.classList.toggle('faint', w === 'Leap'); } document.body.classList.toggle('prompt', !!w && w !== 'Leap'); }
    const hp = f.on ? g.me.hp : g.dragon.hp, tk = g.dragon.breath?.tank ?? 1; this.sh = damp(this.sh || 0, hp < 0.97 || (tk < 0.97 && !f.on) ? 1 : 0, 3, dt); if (Math.abs(this.sh - (this.sh0 ?? -1)) > 0.01 || this.sh > 0.02) { this.sh0 = this.sh; this.bars.style.opacity = this.sh; $('hp').style.transform = `scaleX(${clamp(hp)})`; $('tank').style.transform = `scaleX(${f.on ? 0 : tk})`; } if (this.fire && g.q.touch && Math.abs(tk - (this.tk ?? -1)) > 0.02) { this.tk = tk; this.fire.style.setProperty('--k', f.on ? 1 : tk); }
    if (this.listEl && g.talk) this.keys(); this.book.update(dt);
  }
  // ---- talking
  /** show a line. opts: [{t, go}] ; resolves through go() */
  line(name, text, opts, o = {}) { const T = this.talk; T.innerHTML = ''; T.className = 'on'; if (name) el('div', 'who', T, name); el('div', 'said', T, text); if (opts?.length) { const L = (this.listEl = el('div', 'opts', T)); this.opts = opts; opts.forEach((p, i) => { const b = el('button', 'opt', L, (this.g.q.touch ? '' : `<kbd>${i + 1}</kbd>`) + p.t); const go = (e) => { e?.preventDefault?.(); e?.stopPropagation?.(); this.choose(i); }; b.addEventListener(this.g.q.touch ? 'touchend' : 'mousedown', go); }); } else { this.listEl = null; this.opts = null; } this.g.sound?.play('ui_talk', { vol: 0.3 }); }
  choose(i) { const p = this.opts?.[i]; if (!p || performance.now() - (this.ct || 0) < 220) return; this.ct = performance.now(); this.opts = null; this.g.sound?.play('ui_select', { vol: 0.4 }); p.go(); }
  keys() { const I = this.g.input; for (let i = 0; i < 4; i++) if (I.took('s' + (i + 1))) this.choose(i); if (I.took('use') && this.opts) this.choose(0); }
  /** a ring that fills when the rope is coming down */
  beat(k) { const b = (this.bt ??= Object.assign(el('div', '', $('ui')), { id: 'beat' })); b.className = this.g.bells?.pulling ? (k ? 'on hit' : 'on') : ''; }
  hush() { this.talk.className = ''; this.listEl = null; this.opts = null; }
}
export { el };
