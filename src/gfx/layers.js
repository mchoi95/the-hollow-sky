import * as T from 'three';
import { Pass } from './pass.js';
/** pack loose images into a texture array on the GPU (keeps alpha exact, lets the phone tier use half size) */
export function loadTex(url, o = {}) { return new Promise((ok, no) => new T.TextureLoader().load(url, (t) => { t.flipY = o.flipY ?? false; t.colorSpace = o.srgb ? T.SRGBColorSpace : T.NoColorSpace; t.wrapS = t.wrapT = o.clamp ? T.ClampToEdgeWrapping : T.RepeatWrapping; t.anisotropy = o.aniso || 1; t.needsUpdate = true; ok(t); }, undefined, no)); }
export async function packArray(r, urls, size, { gamma = false, aniso = 4 } = {}) {
  const a = new T.WebGLArrayRenderTarget(size, size, urls.length, { depthBuffer: false, type: T.UnsignedByteType, format: T.RGBAFormat, minFilter: T.LinearMipmapLinearFilter, magFilter: T.LinearFilter, generateMipmaps: true, wrapS: T.RepeatWrapping, wrapT: T.RepeatWrapping, anisotropy: aniso });
  a.texture.wrapS = a.texture.wrapT = T.RepeatWrapping; a.texture.anisotropy = aniso; const u = { t: { value: null } }; const p = new Pass(`varying vec2 vUv;uniform sampler2D t;void main(){vec4 c=texture(t,vUv);${gamma ? 'c.rgb=pow(c.rgb,vec3(1.1));' : ''}gl_FragColor=c;}`, u);
  const half = (x) => (size > 512 ? loadTex(x) : loadTex(x.replace(/([^/]+)$/, 's/$1')).catch(() => loadTex(x))); const tex = await Promise.all(urls.map((x) => (x ? half(x) : null))); // phones draw these at half size, so they fetch half-size copies (tools/half.py)
  tex.forEach((t, i) => { if (!t) return; u.t.value = t; p.render(r, a, i); t.dispose(); }); r.setRenderTarget(null); return a.texture;
}
