import * as T from 'three';
import { clone as cloneSkinned } from 'three/addons/utils/SkeletonUtils.js';
import { gltf, dequant } from '../dragon/rig.js'; import { surface, register, depthOf } from '../gfx/surface.js';
import { clamp, damp, lerp, smooth, wrapPi } from '../core/math.js'; import { Face } from './face.js';
const A = 'assets/people/', v = () => new T.Vector3(), a = v(), b = v(), c = v(), q = new T.Quaternion(), q2 = new T.Quaternion(), q3 = new T.Quaternion(), e = new T.Euler(), LOW = /^(root|pelvis|thigh|calf|foot|ball)/, Y = new T.Vector3(0, 1, 0);
const rk = v(), rm = v(), rq = new T.Quaternion();
const LOCO = ['idle', 'walk', 'jog', 'sprint'];
/** Loads people once, then sends in as many of them as are needed. */
export class People {
  constructor(g) { this.g = g; g.people = this; this.tpl = {}; this.wait = {}; this.man = null; this.clips = {}; this.live = new Set(); }
  async boot() { const m = await fetch(A + 'manifest.json').then((r) => (r.ok ? r.json() : null)).catch(() => null); if (!m) return false; this.man = m; const an = await gltf.loadAsync(A + 'anims.glb').catch(() => null); if (!an) { this.man = null; return false; } const info = m.anims || m.clips || {}; for (const cl of an.animations) { const lo = cl.tracks.filter((t) => LOW.test(t.name)), up = cl.tracks.filter((t) => !LOW.test(t.name)); this.clips[cl.name] = { d: cl.duration, lo: new T.AnimationClip(cl.name + '.lo', cl.duration, lo), up: new T.AnimationClip(cl.name + '.up', cl.duration, up), ...(info[cl.name] || {}) }; } return true; }
  has(id) { const c = this.man?.characters || this.man?.people; return !!(c && c[id]); }
  load(id) { if (this.tpl[id]) return Promise.resolve(this.tpl[id]); if (!this.has(id)) return Promise.resolve(null); return (this.wait[id] ??= this.fetch(id)); }
  async fetch(id) {
    const C = (this.man.characters || this.man.people)[id], s = await gltf.loadAsync(A + (C.file || id + '.glb')).catch((x) => { console.warn('person', id, x); return null; }); if (!s) return null; dequant(s.scene); const mats = new Map(), g = this.g, half = g.q.tier !== 'desk';
    s.scene.traverse((o) => { if (!o.isMesh) return; const c = o.geometry.getAttribute('color'); if (c) { o.geometry.setAttribute('aCol', c); o.geometry.deleteAttribute('color'); } const m = o.material; if (!mats.has(m)) mats.set(m, this.mat(m, !!c, half)); o.material = mats.get(m); o.frustumCulled = false; });
    return (this.tpl[id] = { id, C, scene: s.scene });
  }
  mat(m, vc, half) {
    const n = m.name.toLowerCase(); for (const k of ['map', 'normalMap', 'roughnessMap']) if (m[k]) { m[k].colorSpace = T.NoColorSpace; m[k].anisotropy = half ? 2 : 6; } const base = { map: m.map, normalMap: m.normalMap, ormMap: m.roughnessMap, vc, snow: false, rough: 1, metal: m.roughnessMap ? 1 : 0 }; let o;
    if (/cornea/.test(n)) return null; if (/eye/.test(n)) o = { ...base, rough: 0.12, metal: 0, sss: 0.3, fragMod: 's.alb*=s.alb;s.ao*=.35+.65*vC.r;' };
    else if (/hair|brow|lash|beard/.test(n)) o = { ...base, metal: 0, rough: 0.62, alphaTest: 0.36, side: T.DoubleSide, sheen: 1, sss: 0.25, sssCol: [0.03, 0.02, 0.012], fragMod: 's.alb*=s.alb;s.ao*=vC.r;s.sheen=.6;' };
    else if (/head|skin|body/.test(n)) o = { ...base, sss: 0.62, sssCol: [0.34, 0.075, 0.035], fragMod: 's.alb*=s.alb;float th=smoothstep(.25,.85,vC.r);s.sssCol*=th*.55;s.rough=clamp(s.rough*.94,.22,1.);' };
    else o = { ...base, side: T.DoubleSide, sheen: 1, uniforms: { uTint: { value: new T.Vector4(1, 1, 1, 0) } }, fragPars: 'uniform vec4 uTint;', fragMod: `s.alb*=s.alb;s.sheen=.5*(1.-s.metal);s.rough=mix(s.rough,min(s.rough,.38),uAir2.z*.6);s.alb*=1.-.3*uAir2.z;${/tint/.test(n) ? 's.alb=mix(s.alb,uTint.rgb*dot(s.alb,vec3(.3,.6,.1))*2.,uTint.a);' : ''}` };
    if (o.color === undefined && !m.map) o.color = [m.color.r, m.color.g, m.color.b]; if (!m.roughnessMap && !/eye|hair/.test(n)) o.rough = m.roughness ?? 0.8; const M = surface(o); M.name = m.name; return M;
  }
  /** a thing to hold: sword, shield, lantern, staff */
  async prop(id) { const p = this.man?.props?.[id]; if (!p) return null; this.pt ??= {}; const s = await (this.pt[id] ??= gltf.loadAsync(A + p.file).then((s) => { dequant(s.scene); s.scene.traverse((o) => { if (!o.isMesh) return; const c = o.geometry.getAttribute('color'); if (c) { o.geometry.setAttribute('aCol', c); o.geometry.deleteAttribute('color'); } const m = o.material; for (const k of ['map', 'normalMap', 'roughnessMap']) if (m[k]) m[k].colorSpace = T.NoColorSpace; o.material = surface({ map: m.map, normalMap: m.normalMap, ormMap: m.roughnessMap, vc: !!c, rough: m.roughness ?? 0.5, metal: m.roughnessMap ? 1 : m.metalness ?? 0, color: m.map ? undefined : [m.color.r, m.color.g, m.color.b], snow: false, fragMod: m.map ? 's.alb*=s.alb;' : '' }); o.material.name = m.name; }); return s.scene; }).catch(() => null)); if (!s) return null; const o = s.clone(true); o.traverse((x) => { if (x.isMesh) { x.frustumCulled = false; register(this.g.pipe, x, { cast: 1, reflect: false }); } }); return o; }
  /** returns an Actor at once if the person is loaded, else null (and starts loading) */
  spawn(id, o = {}) { const t = this.tpl[id]; if (!t) { this.load(id); return null; } const x = new Actor(this, t, o); this.live.add(x); return x; }
}
/** One body: a base of walking or doing, an upper body that can do something else, a head that looks, and a face. */
export class Actor {
  constructor(P, t, o) {
    this.P = P; this.g = P.g; this.id = t.id; this.o = o; this.root = cloneSkinned(t.scene); this.pos = this.root.position; this.yaw = 0; this.speed = 0; this.B = {}; this.phase = Math.random(); this.meshes = []; this.lods = [[], []]; const faces = [];
    this.root.traverse((x) => { if (x.isBone || /^(grip|sheath)_|^sling$/.test(x.name)) this.B[x.name] = x; if (!x.isMesh) return; if (!x.material) { x.visible = false; return; } const l = /_lod1/.test(x.name) ? 1 : 0; this.lods[l].push(x); this.meshes.push(x); x.frustumCulled = false; if (o.tint && x.material.uniforms.uTint && /tint/.test(x.material.name)) { x.material = this.own(x.material); x.material.uniforms.uTint.value.set(...o.tint, 1); } if (x.morphTargetDictionary && !l) faces.push(x); register(P.g.pipe, x, { cast: o.cast ?? 1, reflect: false }); });
    for (const x of this.lods[1]) x.visible = false; this.hasLod = this.lods[1].length > 0; this.mix = new T.AnimationMixer(this.root); this.act = {}; this.full = []; this.over = []; this.face = new Face(faces); this.B.Head?.updateWorldMatrix(true, false); this.root.updateMatrixWorld(true); const H = this.B.Head; if (H) { this.eye0 = ['eye_l', 'eye_r'].map((n) => this.B[n]?.quaternion.clone()); this.hf = v().set(0, 0, 1).applyQuaternion(H.getWorldQuaternion(q).invert()); this.hu = v().set(0, 1, 0).applyQuaternion(q); }
    this.lk = { y: 0, p: 0, ey: 0, ep: 0, on: 0 }; this.sac = { x: 0, y: 0, t: 0 }; this.nod = 0; this.idle = o.idle || 'idle'; this.moves = { ...Object.fromEntries(LOCO.map((k) => [k, k])), ...(o.moves || {}) }; P.g.pipe.scene.add(this.root); this.vis = true; this.near = 0; this.acc = 0; this.wL = {}; if (o.scale) this.root.scale.setScalar(o.scale);
  }
  own(m) { const u = {}; for (const k in m.uniforms) u[k] = m.uniforms[k]; u.uTint = { value: new T.Vector4() }; const n = m.clone(); n.uniforms = u; n.userData = m.userData; n.name = m.name; return n; }
  clip(n) { return this.P.clips[n]; }
  pair(n) { let p = this.act[n]; if (p) return p; const C = this.P.clips[n]; if (!C) return null; p = { C, lo: this.mix.clipAction(C.lo), up: this.mix.clipAction(C.up) }; for (const k of [p.lo, p.up]) { k.play(); k.timeScale = 0; k.setEffectiveWeight(0); } return (this.act[n] = p); }
  /** do something. o: up (arms only), rate, in, out, hold (stay on the last frame), loop, at (start s), onEnd */
  play(n, o = {}) { const p = this.pair(n); if (!p) { o.onEnd?.(); return null; } const L = o.up ? this.over : this.full; for (const x of L) if (x.n === n && !x.leaving) { if (o.loop) return x; x.leaving = true; } const x = { n, p, t: o.at || 0, k: 0, in: o.in ?? 0.14, out: o.out ?? 0.22, rate: o.rate || 1, hold: o.hold, loop: o.loop ?? p.C.loop, onEnd: o.onEnd, ev: (o.hits ?? p.C.hits ?? []).slice(), onHit: o.onHit }; L.push(x); return x; }
  stop(n, out) { for (const L of [this.full, this.over]) for (const x of L) if (!n || x.n === n) { x.leaving = true; if (out) x.out = out; } }
  playing(n) { return [...this.full, ...this.over].find((x) => (!n || x.n === n) && !x.leaving); }
  busy() { return this.full.some((x) => !x.leaving && !x.loop); }
  run(L, dt) { for (let i = L.length - 1; i >= 0; i--) { const x = L[i], D = x.p.C.d; const t0 = x.t; x.t += dt * x.rate; while (x.ev.length && x.t >= x.ev[0]) { x.ev.shift(); x.onHit?.(x); } if (!x.leaving) { x.k = Math.min(1, x.k + dt / Math.max(0.01, x.in)); if (!x.loop && x.t >= D - (x.hold ? 0 : x.out * x.rate) && !x.done) { x.done = true; if (!x.hold) x.leaving = true; x.onEnd?.(x); } } else { x.k -= dt / Math.max(0.01, x.out); if (x.k <= 0) { L.splice(i, 1); continue; } } if (t0 === x.t) continue; } }
  /** where the feet are taking it: speed in m/s along its own facing */
  loco(dt) {
    const s = this.speed, C = this.P.clips, M = this.moves, sp = (k) => C[M[k]]?.speed || { walk: 1, jog: 3.4, sprint: 6.2 }[k]; const w = [0, 0, 0, 0], vw = sp('walk'), vj = sp('jog'), vs = sp('sprint'); if (s < vw * 0.9) { const k = smooth(0.05, vw * 0.9, s); w[0] = 1 - k; w[1] = k; } else if (s < vj) { const k = smooth(vw * 1.35, vj * 0.82, s); w[1] = 1 - k; w[2] = k; } else { const k = smooth(vj * 1.12, vs * 0.92, s); w[2] = 1 - k; w[3] = k; }
    let r = 0; const V = [0, vw, vj, vs]; for (let i = 1; i < 4; i++) if (w[i]) r += w[i] * s / V[i] / (C[M[LOCO[i]]]?.d || 1) ; const mv = w[1] + w[2] + w[3]; this.phase = (this.phase + dt * (mv > 0.02 ? clamp(r / mv, 0.2, 2.2) : 0)) % 1; const ph = this.phase; const f = Math.floor(ph * 2); if (f !== this.lf && s > 0.5) { this.lf = f; this.onStep?.(f, s); }
    return w;
  }
  update(dt) {
    const g = this.g, d = this.root.position.distanceTo(g.cam.position); this.near = d; const far = this.o.far || (g.q.tier === 'desk' ? 160 : 95); const vis = this.vis && d < far; this.root.visible = vis; if (!vis) { this.run(this.full, dt); this.run(this.over, dt); return; } this.acc += dt; if (d > 45 && !this.hero && (this.sk = (this.sk || 0) + 1) % (d > 80 ? 3 : 2)) return; dt = this.acc; this.acc = 0;
    if (this.hasLod) { const l = d > (g.q.tier === 'desk' ? 22 : 12) && !this.hero ? 1 : 0; if (l !== this.lod) { this.lod = l; for (const x of this.lods[0]) x.visible = !l; for (const x of this.lods[1]) x.visible = !!l; } }
    this.run(this.full, dt); this.run(this.over, dt); const w = this.loco(dt); let rem = 1; for (const k in this.act) { const p = this.act[k]; p.wl = p.wu = 0; } for (let i = this.full.length - 1; i >= 0; i--) { const x = this.full[i], k = smooth(0, 1, x.k) * rem; rem -= k; x.p.wl += k; x.p.wu += k; x.p.t = x.t; x.p.loop = x.loop; }
    if (rem > 0.001) LOCO.forEach((n, i) => { if (!w[i]) return; const nm = i ? this.moves[n] : this.idle; const p = this.pair(nm); if (!p) return; p.wl += w[i] * rem; p.wu += w[i] * rem; p.loop = true; p.t = i ? this.phase * p.C.d : (this.it = (this.it || Math.random() * 3) + (this.itD === g.t ? 0 : dt)); if (!i) this.itD = g.t; }); let ru = 1; for (const k in this.act) this.act[k].wo = 0; for (let i = this.over.length - 1; i >= 0; i--) { const x = this.over[i], k = smooth(0, 1, x.k) * ru; ru -= k; x.p.wo += k; x.p.to = x.t; x.p.lo2 = x.loop; }
    for (const k in this.act) { const p = this.act[k], D = p.C.d, wu = p.wu * ru + p.wo, tm = (t, l) => (l ? t % D : Math.min(t, D - 1e-3)); p.lo.setEffectiveWeight(p.wl); p.up.setEffectiveWeight(wu); if (p.wl > 0) p.lo.time = tm(p.t, p.loop); if (wu > 0) p.up.time = p.wo > p.wu * ru ? tm(p.to, p.lo2) : tm(p.t, p.loop); } this.clean ??= ['neck_01', 'Head', 'spine_01', 'upperarm_l', 'lowerarm_l', 'hand_l', 'upperarm_r', 'lowerarm_r', 'hand_r'].filter((n) => this.B[n]).map((n) => [this.B[n], this.B[n].quaternion.clone()]); // the mixer leaves a joint alone if its clip has not moved, so what we added last time has to come off first
    for (const [B, r] of this.clean) B.quaternion.copy(r); this.mix.update(0); for (const [B, r] of this.clean) r.copy(B.quaternion);
    if (this.seat) { this.onSeat?.(dt); return; } this.root.rotation.y = this.yaw; if (d < 60 || this.hero) this.gaze(dt, d); if (d < 26 || this.hero) this.face.update(dt, this); this.root.updateMatrixWorld(true);
  }
  headPos(o = b) { return this.B.Head ? this.B.Head.getWorldPosition(o).addScaledVector(Y, 0.07) : o.copy(this.pos).addScaledVector(Y, 1.6); }
  /** eyes go first, the head follows, and neither is ever quite still */
  gaze(dt, d) {
    const H = this.B.Head, N = this.B.neck_01; if (!H || !this.eye0) return; this.root.updateMatrixWorld(true); const L = this.lk, t = this.lookAt; let y = 0, p = 0, on = 0; H.getWorldPosition(a); if (t) { b.copy(t).sub(a); const yy = wrapPi(Math.atan2(b.x, b.z) - this.yaw), pp = Math.atan2(b.y, Math.hypot(b.x, b.z)); if (Math.abs(yy) < 1.9) { y = clamp(yy, -1.25, 1.25); p = clamp(pp, -0.7, 0.6); on = 1; } } L.on = damp(L.on, on, 4, dt); L.y = damp(L.y, y, on ? 5.5 : 2.5, dt); L.p = damp(L.p, p, on ? 5.5 : 2.5, dt);
    const S = this.sac; S.t -= dt; if (S.t < 0) { S.t = 0.35 + Math.random() * (on ? 1.6 : 2.6); const k = on ? 0.045 : 0.22; S.x = (Math.random() - 0.5) * 2 * k; S.y = (Math.random() - 0.5) * k; if (Math.random() < 0.25) this.face.blink(); } const nod = this.face.nod(this.g.t) , hy = L.y * 0.62, hp = L.p * 0.6 + nod; // head
    q.setFromAxisAngle(Y, this.yaw); a.set(1, 0, 0).applyQuaternion(q2.setFromAxisAngle(Y, this.yaw + hy)); for (const [B, k] of [[N, 0.4], [H, 0.6]]) { if (!B) continue; q2.setFromAxisAngle(a, -hp * k); q3.setFromAxisAngle(Y, hy * k); q2.multiply(q3); if (this.face.tilt) { c.set(Math.sin(this.yaw + hy), 0, Math.cos(this.yaw + hy)); q3.setFromAxisAngle(c, this.face.tilt * k); q2.premultiply(q3); } B.parent.getWorldQuaternion(q3); const inv = q.copy(q3).invert(); B.quaternion.premultiply(q3.premultiply(q2).premultiply(inv)); B.updateMatrixWorld(true); }
    const ey = damp(L.ey, clamp(L.y - hy + (y - L.y) * 0.8, -0.55, 0.55) + S.x, 28, dt), ep = damp(L.ep, clamp(L.p - hp + nod + (p - L.p) * 0.8, -0.35, 0.35) + S.y, 28, dt); L.ey = ey; L.ep = ep; const r = c.crossVectors(this.hu, this.hf).normalize(); ['eye_l', 'eye_r'].forEach((n, i) => { const E = this.B[n]; if (!E) return; q2.setFromAxisAngle(this.hu, ey); q3.setFromAxisAngle(r, -ep); E.quaternion.copy(this.eye0[i]).premultiply(q3).premultiply(q2); }); this.face.lid = ep;
  }
  /** turn a bone by a rotation given in the world */
  turnW(B, qw) { B.parent.getWorldQuaternion(q3); B.quaternion.premultiply(q2.copy(q3).invert().multiply(qw).multiply(q3)); B.updateMatrixWorld(true); }
  /** put a hand somewhere, bending the arm the way it already bends */
  reach(s, to, hq) {
    const U = this.B['upperarm_' + s], F = this.B['lowerarm_' + s], H = this.B['hand_' + s]; if (!H) return; const A0 = U.getWorldPosition(a), B0 = F.getWorldPosition(b), C0 = H.getWorldPosition(c); const l1 = A0.distanceTo(B0), l2 = B0.distanceTo(C0), d0 = A0.distanceTo(C0), d = clamp(A0.distanceTo(to), Math.abs(l1 - l2) + 0.02, (l1 + l2) * 0.995), ac = (x) => Math.acos(clamp(x, -1, 1));
    const e0 = ac((l1 * l1 + l2 * l2 - d0 * d0) / (2 * l1 * l2)), e1 = ac((l1 * l1 + l2 * l2 - d * d) / (2 * l1 * l2)); const ax = rk.copy(C0).sub(B0).cross(rm.copy(A0).sub(B0)).normalize(); this.turnW(F, rq.setFromAxisAngle(ax, e0 - e1)); H.getWorldPosition(c); this.turnW(U, rq.setFromUnitVectors(rk.copy(c).sub(a).normalize(), rm.copy(to).sub(a).normalize())); if (hq) { H.parent.getWorldQuaternion(q3); H.quaternion.copy(q3.invert().multiply(hq)); H.updateMatrixWorld(true); }
  }
  hold(name, mesh) { const B = this.B[name]; if (B) B.add(mesh); return mesh; }
  setVisible(v) { this.vis = v; this.root.visible = v; }
  dispose() { this.P.live.delete(this); this.g.pipe.scene.remove(this.root); for (const m of this.meshes) this.g.pipe.removeCaster(m); this.mix.stopAllAction(); this.root.traverse((x) => { if (x.isSkinnedMesh) x.skeleton.dispose(); }); }
}
