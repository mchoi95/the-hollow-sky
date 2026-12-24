const K = 'hs.save';
/** Remembered in this browser, and as a code you can carry anywhere. */
export class Save {
  constructor(g) { this.g = g; g.save = this; this.parts = {}; this.t = 0; this.data = null; try { this.data = JSON.parse(localStorage.getItem(K) || 'null'); } catch {} if (g.test && !g.keepSave) this.data = null; const w = () => this.write(); addEventListener('pagehide', w); document.addEventListener('visibilitychange', () => document.hidden && w()); }
  /** name a part of the world that wants to be remembered */
  add(k, get, set) { this.parts[k] = { get, set }; }
  get fresh() { return !this.data; }
  pack() { const o = { v: 1, at: Date.now() }; for (const k in this.parts) { try { o[k] = this.parts[k].get(); } catch (e) { console.warn('save', k, e); if (this.data) o[k] = this.data[k]; } } return o; }
  write() { if (!this.g.ready || this.off || (this.g.test && !this.g.keepSave)) return; try { this.data = this.pack(); localStorage.setItem(K, JSON.stringify(this.data)); this.ok = true; } catch (e) { this.ok = false; } }
  load() { const d = this.data; if (!d) return false; for (const k in this.parts) if (d[k] !== undefined) try { this.parts[k].set(d[k]); } catch (e) { console.warn('restore', k, e); } return true; }
  code() { const s = unescape(encodeURIComponent(JSON.stringify(this.pack()))); return 'HOLLOW1:' + btoa(s); }
  /** take a code back in. Returns true if it was one of ours */
  accept(c) { try { const s = c.trim().replace(/\s+/g, ''); if (!s.startsWith('HOLLOW1:')) return false; const o = JSON.parse(decodeURIComponent(escape(atob(s.slice(8))))); if (!o || o.v !== 1) return false; localStorage.setItem(K, JSON.stringify(o)); this.off = true; location.reload(); return true; } catch { return false; } }
  wipe() { this.off = true; localStorage.removeItem(K); location.reload(); }
  update(dt) { this.t += dt; if (this.t > 20) { this.t = 0; this.write(); } }
}
