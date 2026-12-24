import * as T from 'three';
// Full-screen passes
const tri = new T.BufferGeometry();
tri.setAttribute('position', new T.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3));
const cam = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1);
export const VS = 'varying vec2 vUv; void main(){vUv=position.xy*.5+.5;gl_Position=vec4(position.xy,0.,1.);}';
export class Pass {
  constructor(fragmentShader, uniforms, extra = {}) {
    this.mat = new T.ShaderMaterial({ vertexShader: extra.vs || VS, fragmentShader, uniforms, depthTest: false, depthWrite: false, toneMapped: false, ...extra.mat });
    if (extra.defines) this.mat.defines = extra.defines;
    this.mesh = new T.Mesh(tri, this.mat); this.mesh.frustumCulled = false; this.scene = new T.Scene(); this.scene.add(this.mesh); this.scene.matrixWorldAutoUpdate = false;
    this.u = uniforms;
  }
  render(r, target, layer) { const a = r.autoClear; r.autoClear = false; r.setRenderTarget(target, layer); r.render(this.scene, cam); r.autoClear = a; }
}
export function rt(w, h, o = {}) {
  return new T.WebGLRenderTarget(Math.max(1, w | 0), Math.max(1, h | 0), { type: T.HalfFloatType, format: T.RGBAFormat, depthBuffer: false, minFilter: T.LinearFilter, magFilter: T.LinearFilter, generateMipmaps: false, colorSpace: T.NoColorSpace, ...o });
}
