import * as T from 'three';
import { Pass } from '../gfx/pass.js';
const W = 6144;
// What has been done to the land: burnt, still hot, trodden, thawed. Kept in one small picture of the whole country.
export class Marks {
  constructor(g) {
    this.g = g; this.q = []; this.saved = []; this.hot = 0; const N = (this.N = 24), geo = new T.InstancedBufferGeometry(); geo.setAttribute('position', new T.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); geo.setIndex([0, 1, 2, 0, 2, 3]); this.a = new T.InstancedBufferAttribute(new Float32Array(N * 3), 3); this.b = new T.InstancedBufferAttribute(new Float32Array(N * 4), 4); geo.setAttribute('iA', this.a); geo.setAttribute('iB', this.b);
    this.scene = new T.Scene(); const m = (this.m = new T.Mesh(geo, new T.ShaderMaterial({ transparent: true, depthTest: false, depthWrite: false, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneFactor, blendSrcAlpha: T.OneFactor, blendDstAlpha: T.OneFactor, vertexShader: 'attribute vec3 iA;attribute vec4 iB;varying vec2 q;varying vec4 b;varying float s;void main(){q=position.xy;b=iB;s=iA.x*.37+iA.y;gl_Position=vec4((iA.xy+q*iA.z)/3072.,0.,1.);}', fragmentShader: 'varying vec2 q;varying vec4 b;varying float s;float h(vec2 p){return fract(sin(dot(p,vec2(12.98,78.2))+s)*43758.5);}void main(){float r=length(q);float e=smoothstep(1.,.35,r+.22*(h(floor(q*3.))-.5));gl_FragColor=b*e;}' }))); m.frustumCulled = false; this.scene.add(m); this.cam = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1);
    this.fade = new Pass('uniform vec4 k;void main(){gl_FragColor=k;}', { k: { value: new T.Vector4(0, 0, 0, 0) } }, { mat: { transparent: true, blending: T.CustomBlending, blendEquation: T.ReverseSubtractEquation, blendSrc: T.OneFactor, blendDst: T.OneFactor, blendSrcAlpha: T.OneFactor, blendDstAlpha: T.OneFactor, blendEquationAlpha: T.ReverseSubtractEquation } }); this.ft = 0;
  }
  /** r scorch, g heat, b trodden, a thaw; each 0..1 */
  add(x, z, rad, r, g = 0, b = 0, a = 0) { if (this.q.length < 200) this.q.push([x, z, rad, r, g, b, a]); if (g > 0) this.hot = 26; }
  /** the scars you leave are remembered between visits */
  scar(x, z, rad, day) { const s = this.saved, l = s[s.length - 1]; if (l && Math.hypot(l[0] - x, l[1] - z) < rad * 0.8) return; s.push([Math.round(x), Math.round(z), Math.round(rad * 10) / 10, Math.round(day * 10) / 10]); if (s.length > 260) s.shift(); }
  restore(list, day) { this.saved = (list || []).filter((s) => day - s[3] < 5); for (const s of this.saved) this.q.push([s[0], s[1], s[2], 0.9 * (1 - (day - s[3]) / 5), 0, 0, 0]); }
  render(r, dt) {
    const T0 = this.g.terr.mark; if (this.hot > 0) { this.hot -= dt; this.ft += dt; if (this.ft > 0.24) { this.ft = 0; this.fade.u.k.value.set(0, 0.0119, 0, 0); this.fade.render(r, T0); } }
    if (!this.q.length) return; const n = Math.min(this.N, this.q.length); for (let i = 0; i < n; i++) { const m = this.q.shift(); this.a.setXYZ(i, m[0], m[1], m[2]); this.b.setXYZW(i, m[3], m[4], m[5], m[6]); } this.a.needsUpdate = this.b.needsUpdate = true; this.m.geometry.instanceCount = n; const ac = r.autoClear; r.autoClear = false; r.setRenderTarget(T0); r.render(this.scene, this.cam); r.autoClear = ac; r.setRenderTarget(null);
  }
}
