import { clamp } from '../core/math.js';
// Thumbs, keys, mouse or pad: everything ends up as the same few wishes.
const KEYS = { KeyW: 'up', ArrowUp: 'up', KeyS: 'down', ArrowDown: 'down', KeyA: 'left', ArrowLeft: 'left', KeyD: 'right', ArrowRight: 'right', Space: 'flap', ShiftLeft: 'dive', ShiftRight: 'dive', KeyF: 'fire', KeyE: 'use', KeyC: 'land', KeyQ: 'spell', KeyR: 'call', KeyX: 'dodge', Tab: 'book', KeyM: 'book', Escape: 'menu', KeyP: 'photo', Digit1: 's1', Digit2: 's2', Digit3: 's3', Digit4: 's4', KeyG: 'give' };
export class Input {
  constructor(el, touch) {
    this.x = 0; this.y = 0; this.b = {}; this.hit = {}; this.look = { x: 0, y: 0 }; this.lookT = 9; this.touch = touch; this.stick = null; this.any = false; this.invert = localStorage.getItem('hs.invert') === '1'; this.el = el; this.mouse = false; this.sens = +(localStorage.getItem('hs.sens') || 1); this.pad = null; this.ts = {};
    addEventListener('keydown', (e) => { const k = KEYS[e.code]; if (!k || e.target.tagName === 'TEXTAREA' || e.target.tagName === 'INPUT') return; if (['Space', 'Tab', 'ArrowUp', 'ArrowDown'].includes(e.code)) e.preventDefault(); if (!e.repeat) this.press(k); this.kbd = true; }); addEventListener('keyup', (e) => { const k = KEYS[e.code]; if (k) this.b[k] = false; }); addEventListener('blur', () => { this.b = {}; });
    el.addEventListener('mousedown', (e) => { if (this.touch) return; this.any = true; this.mouse = true; if (document.pointerLockElement !== el) { if (this.wantLock !== false) el.requestPointerLock?.()?.catch?.(() => {}); } this.press(e.button === 2 ? 'alt' : 'main'); }); addEventListener('mouseup', (e) => { this.b[e.button === 2 ? 'alt' : 'main'] = false; }); addEventListener('contextmenu', (e) => e.preventDefault());
    addEventListener('mousemove', (e) => { if (this.touch) return; if (document.pointerLockElement === el || this.b.main) { this.look.x += e.movementX * 0.0024 * this.sens; this.look.y += e.movementY * 0.0022 * this.sens; this.lookT = 0; } });
    // left thumb: a stick that appears where you touch. right thumb: anywhere empty looks around.
    const o = { passive: false }; el.addEventListener('touchstart', (e) => { e.preventDefault(); this.any = true; for (const t of e.changedTouches) { if (t.clientX < innerWidth * 0.46 && !this.stick) this.stick = { id: t.identifier, x0: t.clientX, y0: t.clientY, x: t.clientX, y: t.clientY }; else this.ts[t.identifier] = { x: t.clientX, y: t.clientY, t: performance.now(), m: 0 }; } }, o);
    el.addEventListener('touchmove', (e) => { e.preventDefault(); for (const t of e.changedTouches) { const s = this.stick; if (s && s.id === t.identifier) { s.x = t.clientX; s.y = t.clientY; const R = this.R(), dx = s.x - s.x0, dy = s.y - s.y0, d = Math.hypot(dx, dy); if (d > R * 1.25) { s.x0 += dx * (1 - R * 1.25 / d); s.y0 += dy * (1 - R * 1.25 / d); } } const l = this.ts[t.identifier]; if (l) { const dx = t.clientX - l.x, dy = t.clientY - l.y; this.look.x += dx * 0.0055 * this.sens; this.look.y += dy * 0.0045 * this.sens; l.m += Math.abs(dx) + Math.abs(dy); this.lookT = 0; l.x = t.clientX; l.y = t.clientY; } } }, o);
    const end = (e) => { for (const t of e.changedTouches) { if (this.stick?.id === t.identifier) this.stick = null; const l = this.ts[t.identifier]; if (l && l.m < 12 && performance.now() - l.t < 260) this.hit.tap = { x: t.clientX, y: t.clientY }; delete this.ts[t.identifier]; } }; el.addEventListener('touchend', end, o); el.addEventListener('touchcancel', end, o);
    addEventListener('gesturestart', (e) => e.preventDefault());
  }
  R() { return clamp(Math.min(innerWidth, innerHeight) * 0.155, 46, 84); }
  press(k) { this.b[k] = true; this.hit[k] = true; this.any = true; }
  release(k) { this.b[k] = false; }
  /** wire an on-screen button */
  button(el, k) { const dn = (e) => { e.preventDefault(); e.stopPropagation(); el.classList.add('on'); this.press(k); navigator.vibrate?.(6); }, up = (e) => { e.preventDefault(); el.classList.remove('on'); this.release(k); }; el.addEventListener('touchstart', dn, { passive: false }); el.addEventListener('touchend', up, { passive: false }); el.addEventListener('touchcancel', up, { passive: false }); el.addEventListener('mousedown', dn); el.addEventListener('mouseup', up); el.addEventListener('mouseleave', up); }
  poll(dt) {
    this.lookT += dt; let x = 0, y = 0; const b = this.b; if (b.left) x -= 1; if (b.right) x += 1; if (b.up) y += 1; if (b.down) y -= 1; if (x && y) { x *= 0.8; y *= 0.8; }
    const k = 1 - Math.exp(-7 * dt); this.kx = (this.kx || 0) + (x - (this.kx || 0)) * k; this.ky = (this.ky || 0) + (y - (this.ky || 0)) * k; x = this.kx; y = this.ky; if (Math.abs(x) < 0.01) x = 0; if (Math.abs(y) < 0.01) y = 0;
    const s = this.stick; if (s) { const R = this.R(); const c = (v) => Math.sign(v) * Math.pow(clamp((Math.abs(v) - 0.06) / 0.94), 1.35); const dx = (s.x - s.x0) / R, dy = (s.y - s.y0) / R, d = Math.hypot(dx, dy), q = d > 1 ? 1 / d : 1; x = c(dx * q); y = -c(dy * q); }
    const g = navigator.getGamepads?.()?.[0]; if (g) { const z = (v) => (Math.abs(v) < 0.14 ? 0 : (v - Math.sign(v) * 0.14) / 0.86); const gx = z(g.axes[0] || 0), gy = z(g.axes[1] || 0); if (gx || gy) { x = gx; y = -gy; this.any = true; } const lx = z(g.axes[2] || 0), ly = z(g.axes[3] || 0); if (lx || ly) { this.look.x += lx * dt * 2.6; this.look.y += ly * dt * 2; this.lookT = 0; } const map = { 0: 'flap', 1: 'dive', 2: 'fire', 3: 'use', 4: 'spell', 5: 'fire', 6: 'dive', 7: 'main', 12: 's1', 13: 'land', 14: 's2', 15: 's3', 8: 'book', 9: 'menu' }; this.pp ??= {}; for (const i in map) { const p = !!g.buttons[i]?.pressed; if (p && !this.pp[i]) this.press(map[i]); if (!p && this.pp[i]) this.release(map[i]); this.pp[i] = p; } }
    this.x = x; this.y = y; return this;
  }
  /** once per press */
  took(k) { const h = this.hit[k]; this.hit[k] = false; return h; }
  end() { this.hit = {}; this.look.x = 0; this.look.y = 0; }
}
