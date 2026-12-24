import * as T from 'three';
import { clamp, lerp } from '../core/math.js';
import { Pass, rt } from './pass.js';
import { COMMON, SHADOWS, LIGHT } from './glsl.js';
async function inflate(url) { const r = await fetch(url); if (!r.ok) throw new Error(url + ' ' + r.status); return new Uint8Array(await new Response(r.body.pipeThrough(new DecompressionStream('deflate'))).arrayBuffer()); }
export const WORLD = 6144, HALF = 3072, LAKE = 120;
export class Terrain {
  constructor(G, q) { this.G = G; this.q = q; }
  async load(base, onProg, before) {
    const [info, hb, mb] = await Promise.all([fetch(base + 'world.json').then((r) => r.json()), inflate(base + 'height.bin'), inflate(base + 'masks.bin')]);
    onProg?.(0.5); this.info = info; const n = (this.n = info.n), N = n * n; this.dx = WORLD / n;
    const h = (this.h = new Float32Array(N)); const step = info.step, lo = info.lo; const d = new Int32Array(n); let q0 = 0;
    for (let y = 0, i = 0; y < n; y++) {
      let q = 0; for (let x = 0; x < n; x++, i++) { const z = hb[i] | (hb[i + N] << 8); const s = (z >>> 1) ^ -(z & 1); if (x === 0) { if (y === 0) q0 = s; else q0 += s; q = q0; } else { d[x] = y ? d[x] + s : s; q += d[x]; } h[i] = q * step + lo; }
    }
    const m = (this.m = info.mask), M = m * m; const mk = (this.mask = new Uint8Array(M * 4)); for (let c = 0; c < 4; c++) for (let y = 0, i = c * M, o = c; y < m; y++) { let v = 0; for (let x = 0; x < m; x++, i++, o += 4) { v = (v + mb[i]) & 255; mk[o] = v; } }
    this.trimFall(); before?.(this); this.buildLake(); this.buildTree();
    return this;
  }
  /** the last river must end at the cliff, not carry its own wall out over the cloud */
  trimFall() {
    const R = this.info.rivers.find((r) => r.name === 'long_water'), P = R.pts, n = this.n; let cut = P.length;
    // the lip: the first place near the end where the land has dropped away on both sides
    for (let i = Math.max(3, P.length - 40); i < P.length; i++) { const a = P[i - 2], b = P[i], l = Math.hypot(b[0] - a[0], b[2] - a[2]) || 1, nx = -(b[2] - a[2]) / l, nz = (b[0] - a[0]) / l; const s1 = this.heightAt(b[0] + nx * 25, b[2] + nz * 25), s2 = this.heightAt(b[0] - nx * 25, b[2] - nz * 25); if (Math.max(s1, s2) < b[1] - 60) { cut = i; break; } }
    this.info.fallAt = cut; const e = P[cut - 1], f = P[Math.max(0, cut - 5)], dl = Math.hypot(e[0] - f[0], e[2] - f[2]) || 1, dx = (e[0] - f[0]) / dl, dz = (e[2] - f[2]) / dl; this.info.fallDir = [dx, dz];
    // take the wall down beyond the lip: everything within reach of the old course, past the lip, becomes a steep face into the cloud
    const done = new Set(); for (let i = cut; i < P.length + 30; i++) { const q = i < P.length ? P[i] : [P[P.length - 1][0] + dx * (i - P.length) * 6, 0, P[P.length - 1][2] + dz * (i - P.length) * 6]; for (let a = -12; a <= 12; a++) for (let b = -12; b <= 12; b++) { const ix = Math.round((q[0] + HALF) / this.dx + a), iz = Math.round((q[2] + HALF) / this.dx + b); if (ix < 0 || iz < 0 || ix >= n || iz >= n) continue; const o = iz * n + ix; if (done.has(o)) continue; done.add(o); const wx = (ix + 0.5) * this.dx - HALF, wz = (iz + 0.5) * this.dx - HALF, al = (wx - e[0]) * dx + (wz - e[2]) * dz; if (al < 2) continue; const t = Math.max(-158, e[1] - 2 - (al - 2) * 9 - Math.max(0, al - 8) * 6); if (this.h[o] > t) this.h[o] = t; } }
    P.length = cut;
  }
  /** height of the ground at world x,z */
  heightAt(x, z) {
    const n = this.n, fx = clamp((x + HALF) / this.dx - 0.5, 0, n - 1.001), fz = clamp((z + HALF) / this.dx - 0.5, 0, n - 1.001), ix = fx | 0, iz = fz | 0, u = fx - ix, v = fz - iz, i = iz * n + ix, h = this.h;
    return (h[i] * (1 - u) + h[i + 1] * u) * (1 - v) + (h[i + n] * (1 - u) + h[i + n + 1] * u) * v;
  }
  normalAt(x, z, out, e = 3) { const a = this.heightAt(x - e, z), b = this.heightAt(x + e, z), c = this.heightAt(x, z - e), d = this.heightAt(x, z + e); return out.set(a - b, 2 * e, c - d).normalize(); }
  maskAt(x, z, c) { const m = this.m, ix = clamp(((x + HALF) / WORLD * m) | 0, 0, m - 1), iz = clamp(((z + HALF) / WORLD * m) | 0, 0, m - 1); return this.mask[(iz * m + ix) * 4 + c] / 255; }
  /** water surface height or -1e9 */
  waterAt(x, z) {
    const m = this.m, ix = clamp(((x + HALF) / WORLD * m) | 0, 0, m - 1), iz = clamp(((z + HALF) / WORLD * m) | 0, 0, m - 1), k = iz * m + ix; if (this.lakeMask[k] > 100) return LAKE; const r = this.riverMap[k]; if (r) { const R = this.info.rivers[r >> 16], P = R.pts; const a = r & 65535; let best = 1e9, by = -1e9; for (let i = Math.max(0, a - 2); i < Math.min(P.length - 1, a + 3); i++) { const p = P[i], q = P[i + 1], ex = q[0] - p[0], ez = q[2] - p[2], t = clamp(((x - p[0]) * ex + (z - p[2]) * ez) / (ex * ex + ez * ez + 1e-6)), dd = Math.hypot(x - p[0] - ex * t, z - p[2] - ez * t); if (dd < best) { best = dd; by = p[1] + (q[1] - p[1]) * t; } } if (best < R.width * 0.5 + 1.5) return by; }
    return -1e9;
  }
  /** what you'd stand on or splash into */
  surfaceAt(x, z) { return Math.max(this.heightAt(x, z), this.waterAt(x, z)); }
  buildLake() {
    const m = this.m, M = m * m, lk = (this.lakeMask = new Uint8Array(M)); const lowH = new Float32Array(M), n = this.n; for (let y = 0; y < m; y++) for (let x = 0; x < m; x++) { const i = (y * 2) * n + x * 2; lowH[y * m + x] = Math.min(this.h[i], this.h[i + 1], this.h[i + n], this.h[i + n + 1]); }
    this.lowH = lowH; this.riverMap = new Uint32Array(M); const W2M = m / WORLD;
    this.info.rivers.forEach((R, ri) => { const w = Math.ceil((R.width * 0.5 + 3) * W2M) + 1; R.pts.forEach((p, i) => { const cx = ((p[0] + HALF) * W2M) | 0, cz = ((p[2] + HALF) * W2M) | 0; for (let a = -w; a <= w; a++) for (let b = -w; b <= w; b++) { const x = cx + a, z = cz + b; if (x >= 0 && z >= 0 && x < m && z < m && !this.riverMap[z * m + x]) this.riverMap[z * m + x] = (ri << 16) | i; } }); });
    const out = this.info.rivers.find((r) => r.name === 'long_water').pts; const s = out[0], block = (x, z) => { const wx = x / W2M - HALF, wz = z / W2M - HALF; return wz > s[2] + 70 && Math.abs(wx - s[0]) < 700 && wz > 860 && this.riverMap[z * m + x] !== 0; };
    const st = [(((-150 + HALF) * W2M) | 0) + ((((350 + HALF) * W2M) | 0) * m)]; const seen = new Uint8Array(M); seen[st[0]] = 1;
    while (st.length) { const k = st.pop(), x = k % m, y = (k / m) | 0; lk[k] = 255; for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const xx = x + a, yy = y + b, j = yy * m + xx; if (xx < 1 || yy < 1 || xx >= m - 1 || yy >= m - 1 || seen[j]) continue; seen[j] = 1; if (lowH[j] < LAKE - 0.02 && !block(xx, yy)) st.push(j); } }
    // grow one cell so the shoreline is decided by the depth test, not by this mask
    for (let it = 0; it < 2; it++) { const lk = this.lakeMask; const g = lk.slice(); for (let y = 1; y < m - 1; y++) for (let x = 1; x < m - 1; x++) { const k = y * m + x; if (!lk[k] && !block(x, y) && (lk[k - 1] || lk[k + 1] || lk[k - m] || lk[k + m])) g[k] = 200; } this.lakeMask = g; }
  }
  buildTree() { // min/max pyramid for level-of-detail selection
    this.leaf = 48; this.levels = 7; const c0 = 128; let mn = new Float32Array(c0 * c0), mx = new Float32Array(c0 * c0); const k = this.n / c0; for (let y = 0; y < c0; y++) for (let x = 0; x < c0; x++) { let a = 1e9, b = -1e9; for (let j = 0; j <= k; j++) for (let i = 0; i <= k; i++) { const v = this.h[Math.min(this.n - 1, y * k + j) * this.n + Math.min(this.n - 1, x * k + i)]; if (v < a) a = v; if (v > b) b = v; } mn[y * c0 + x] = a; mx[y * c0 + x] = b; }
    this.pyr = [{ c: c0, mn, mx }]; for (let c = c0 / 2; c >= 2; c /= 2) { const p = this.pyr[this.pyr.length - 1], a = new Float32Array(c * c), b = new Float32Array(c * c); for (let y = 0; y < c; y++) for (let x = 0; x < c; x++) { const i = y * 2 * p.c + x * 2; a[y * c + x] = Math.min(p.mn[i], p.mn[i + 1], p.mn[i + p.c], p.mn[i + p.c + 1]); b[y * c + x] = Math.max(p.mx[i], p.mx[i + 1], p.mx[i + p.c], p.mx[i + p.c + 1]); } this.pyr.push({ c, mn: a, mx: b }); }
  }
  init(r, layers) {
    const G = this.G, n = this.n; const ht = new T.DataTexture(this.h, n, n, T.RedFormat, T.FloatType); ht.minFilter = ht.magFilter = T.NearestFilter; ht.needsUpdate = true; G.uHeight = { value: ht };
    const lo = new Float32Array(1024 * 1024); for (let y = 0; y < 1024; y++) for (let x = 0; x < 1024; x++) { const i = y * 2 * n + x * 2; lo[y * 1024 + x] = (this.h[i] + this.h[i + 1] + this.h[i + n] + this.h[i + n + 1]) / 4; } const half = new Uint16Array(lo.length); for (let i = 0; i < lo.length; i++) half[i] = T.DataUtils.toHalfFloat(lo[i]);
    const lt = new T.DataTexture(half, 1024, 1024, T.RedFormat, T.HalfFloatType); lt.minFilter = lt.magFilter = T.LinearFilter; lt.needsUpdate = true; G.uHeightLo = { value: lt };
    const mt = new T.DataTexture(this.mask, 1024, 1024, T.RGBAFormat); mt.minFilter = T.LinearMipmapLinearFilter; mt.magFilter = T.LinearFilter; mt.generateMipmaps = true; mt.needsUpdate = true; G.uMask = { value: mt };
    const lk = new T.DataTexture(this.lakeMask, 1024, 1024, T.RedFormat); lk.minFilter = lk.magFilter = T.LinearFilter; lk.needsUpdate = true; G.uLake = { value: lk };
    this.nrm = rt(n, n, { type: T.UnsignedByteType, generateMipmaps: true, minFilter: T.LinearMipmapLinearFilter, anisotropy: 4 });
    new Pass(/* glsl */`varying vec2 vUv;uniform highp sampler2D uH;void main(){ivec2 p=ivec2(gl_FragCoord.xy);int m=${n - 1};
      #define H(a,b) texelFetch(uH,clamp(p+ivec2(a,b),ivec2(0),ivec2(m)),0).r
      float l=H(-1,0),r=H(1,0),d=H(0,-1),u=H(0,1),c=H(0,0);vec3 n=normalize(vec3(l-r,${(2 * this.dx).toFixed(3)},d-u));float cur=clamp(.5+(l+r+d+u-4.*c)*.09,0.,1.);float big=clamp(.5+(H(-6,0)+H(6,0)+H(0,-6)+H(0,6)-4.*c)*.012,0.,1.);gl_FragColor=vec4(n.x*.5+.5,n.z*.5+.5,cur,big);}`, { uH: { value: ht } }).render(r, this.nrm); G.uNrm = { value: this.nrm.texture };
    // where the sun does not reach: a height field of shadow tops, refreshed in strips
    this.sh = rt(768, 768, { type: T.HalfFloatType, format: T.RGFormat }); G.uTerrSh.value = this.sh.texture;
    this.shPass = new Pass(COMMON + /* glsl */`varying vec2 vUv;uniform sampler2D uHeightLo;void main(){vec2 p=(vUv-.5)*6144.;float h=texture(uHeightLo,vUv).r;vec2 d=uSunDir.xz;float l=length(d);float sl=uSunDir.y/max(l,1e-3);d/=max(l,1e-3);float top=-90.,at=0.;float t=9.;for(int i=0;i<56;i++){vec2 q=(p+d*t)/6144.+.5;if(q.x<0.||q.y<0.||q.x>1.||q.y>1.)break;float k=textureLod(uHeightLo,q,0.).r-t*sl;if(k>top){top=k;at=t;}t*=1.095;t+=4.;if(1180.-t*sl<h-20.)break;}gl_FragColor=vec4((top+100.)/1300.,clamp(at/2600.,0.,1.),0.,1.);}`, { ...G }); this.shRow = 0; this.shFull = true;
    // things done to the land: r scorch, g heat, b trodden/wet, a thaw
    this.mark = rt(1024, 1024, { type: T.UnsignedByteType }); G.uMark = { value: this.mark.texture }; r.setRenderTarget(this.mark); r.setClearColor(0, 0); r.clear(); r.setRenderTarget(null);
    G.uLayA = { value: layers.a }; G.uLayN = { value: layers.n }; G.uLayMean = { value: layers.mean };
    const g = this.q.patch, pos = [], idx = []; for (let y = 0; y <= g; y++) for (let x = 0; x <= g; x++) pos.push(x / g, 0, y / g); for (let y = 0; y < g; y++) for (let x = 0; x < g; x++) { const a = y * (g + 1) + x, b = a + 1, c = a + g + 1, d = c + 1; if ((x + y) & 1) idx.push(a, c, b, b, c, d); else idx.push(a, c, d, a, d, b); }
    { const at = (x, y) => y * (g + 1) + x, edge = (f, flip) => { const s0 = pos.length / 3; for (let i = 0; i <= g; i++) { const [x, y] = f(i); pos.push(x / g, -1, y / g); } for (let i = 0; i < g; i++) { const a = at(...f(i)), b = at(...f(i + 1)), a2 = s0 + i, b2 = a2 + 1; if (flip) idx.push(a, a2, b, b, a2, b2); else idx.push(a, b, a2, b, b2, a2); } }; edge((i) => [i, 0], false); edge((i) => [i, g], true); edge((i) => [0, i], true); edge((i) => [g, i], false); } // skirts hide the hairline seams between levels
    const mk = () => { const geo = new T.InstancedBufferGeometry(); geo.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); geo.setIndex(idx); const ia = new T.InstancedBufferAttribute(new Float32Array(900 * 4), 4); ia.setUsage(T.DynamicDrawUsage); geo.setAttribute('iP', ia); geo.boundingSphere = new T.Sphere(new T.Vector3(), 1e6); return geo; };
    this.mat = this.material(false); this.matR = this.material(true);
    this.mesh = new T.Mesh(mk(), this.mat); this.mesh.frustumCulled = false; this.mesh.renderOrder = 30; this.meshR = new T.Mesh(mk(), this.matR); this.meshR.frustumCulled = false;
    this.fr = new T.Frustum(); this.box = new T.Box3(); this.pm = new T.Matrix4();
  }
  material(cheap) {
    const u = { ...this.G, uGrid: { value: this.q.patch }, uRange: { value: this.q.lodRange * (cheap ? 0.5 : 1) }, uClip: { value: cheap ? LAKE - 0.15 : -1e9 } };
    return new T.ShaderMaterial({
      uniforms: u, defines: cheap ? { CHEAP: 1, CHEAP_SHADOW: 1 } : this.q.cheapShadow ? { CHEAP_SHADOW: 1 } : {},
      vertexShader: COMMON + /* glsl */`attribute vec4 iP;uniform highp sampler2D uHeight;uniform float uGrid;uniform float uRange;varying vec3 vP;
        float hAt(vec2 p){vec2 f=clamp((p+3072.)/${this.dx.toFixed(4)}-.5,vec2(0.),vec2(${(this.n - 1.001).toFixed(3)}));ivec2 i=ivec2(f);vec2 u=fract(f);float a=texelFetch(uHeight,i,0).r,b=texelFetch(uHeight,i+ivec2(1,0),0).r,c=texelFetch(uHeight,i+ivec2(0,1),0).r,d=texelFetch(uHeight,i+ivec2(1,1),0).r;return mix(mix(a,b,u.x),mix(c,d,u.x),u.y);}
        void main(){vec2 g=position.xz;vec2 p=iP.xy+g*iP.z;float h=hAt(p);float r=uRange*exp2(iP.w);float D=distance(uCam,vec3(p.x,h,p.y));float k=clamp((D/r-.62)/.32,0.,1.);vec2 fr=fract(g*uGrid*.5)*2./uGrid;p-=fr*iP.z*k;h=hAt(p)+position.y*(iP.z*.05+1.);vP=vec3(p.x,h,p.y);gl_Position=projectionMatrix*viewMatrix*vec4(vP,1.);}`,
      fragmentShader: 'precision highp sampler2DArray;\n' + COMMON + SHADOWS + LIGHT + TERR_FS,
    });
  }
  select(cam, mesh, scale) {
    this.pm.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse); this.fr.setFromProjectionMatrix(this.pm); const R0 = this.q.lodRange * scale, ia = mesh.geometry.getAttribute('iP'), a = ia.array, c = cam.position; let n = 0; const L = this.pyr.length - 1, max = a.length / 4, box = this.box, fr = this.fr;
    const go = (l, x, y) => {
      const p = this.pyr[l], i = y * p.c + x, s = this.leaf * (1 << l), ox = -HALF + x * s, oz = -HALF + y * s, mn = p.mn[i], mx = p.mx[i]; if (mx < -30) return; box.min.set(ox, mn - 2, oz); box.max.set(ox + s, mx + 2, oz + s); if (!fr.intersectsBox(box)) return;
      if (l > 0) { const r = R0 * (1 << (l - 1)); const dx = Math.max(ox - c.x, 0, c.x - ox - s), dy = Math.max(mn - c.y, 0, c.y - mx), dz = Math.max(oz - c.z, 0, c.z - oz - s); if (dx * dx + dy * dy + dz * dz < r * r) { go(l - 1, x * 2, y * 2); go(l - 1, x * 2 + 1, y * 2); go(l - 1, x * 2, y * 2 + 1); go(l - 1, x * 2 + 1, y * 2 + 1); return; } }
      if (n < max) { a[n * 4] = ox; a[n * 4 + 1] = oz; a[n * 4 + 2] = s; a[n * 4 + 3] = l; n++; }
    };
    const t = this.pyr[L]; for (let y = 0; y < t.c; y++) for (let x = 0; x < t.c; x++) go(L, x, y); mesh.geometry.instanceCount = n; ia.needsUpdate = true; ia.clearUpdateRanges(); ia.addUpdateRange(0, n * 4); return n;
  }
  shadowStep(r, full) { const S = 768, k = full || this.shFull ? S : 48; this.shFull = false; this.sh.scissorTest = true; this.sh.scissor.set(0, this.shRow, S, k); this.sh.viewport.set(0, 0, S, S); this.shPass.render(r, this.sh); this.shRow = (this.shRow + k) % S; }
}
const TERR_FS = /* glsl */`
varying vec3 vP;uniform sampler2D uNrm;uniform sampler2D uMask;uniform sampler2D uMark;uniform sampler2DArray uLayA;uniform sampler2DArray uLayN;uniform vec3 uLayMean[8];uniform float uClip;uniform vec4 uHark;uniform sampler2D uLake;
vec3 gx,gy_;
void lay(int i,vec2 uv,vec2 dx,vec2 dy,float w,inout vec4 A,inout vec4 N,inout float W){
  #ifdef CHEAP
  A+=vec4(uLayMean[i],.5)*w;N+=vec4(.5,.5,.9,1.)*w;W+=w;
  #else
  vec4 a=textureGrad(uLayA,vec3(uv,float(i)),dx,dy);float k=w*(.15+a.a*a.a*2.2);A+=a*k;N+=textureGrad(uLayN,vec3(uv,float(i)),dx,dy)*k;W+=k;
  #endif
}
void main(){
  if(vP.y<uClip)discard;
  vec2 uv=vP.xz/6144.+.5;vec4 nm=texture(uNrm,uv);vec3 n;n.xz=nm.xy*2.-1.;n.y=sqrt(max(.02,1.-dot(n.xz,n.xz)));n=normalize(n);vec4 mk=texture(uMask,uv);vec4 mark=texture(uMark,uv);
  float D=length(vP-uCam);
  float n1=vn(vP.xz*.021),n2=vn(vP.xz*.11+7.),n3=vn(vP.xz*.0043+3.);
  float sl=1.-n.y;float rock=smoothstep(.17,.34,sl+(n2-.5)*.12+(nm.b-.5)*-.25);float cliff=smoothstep(.30,.52,sl+(n2-.5)*.1);
  float alt=vP.y+(n1-.5)*70.+(n2-.5)*22.;float north=-n.z*70.;
  float snow=smoothstep(uAir2.w-40.,uAir2.w+60.,alt+north)*smoothstep(.52,.26,sl+(n2-.5)*.16);
  float sh=smoothstep(3.2,.7,vP.y-120.+(n2-.5)*1.4)*texture(uLake,uv).r;sh=max(sh,smoothstep(.42,.86,mk.g+(n2-.5)*.30+(n1-.5)*.16)*step(vP.y,700.));
  float w[8];
  w[3]=smoothstep(.25,.7,mk.b+(n2-.5)*.3);
  w[2]=smoothstep(.18,.55,mk.r+(n2-.5)*.25)*(1.-w[3]);
  float g=(1.-w[2])*(1.-w[3]);float moor=smoothstep(.38,.62,n3*.7+n1*.3+(alt-230.)*.0014);
  w[0]=g*(1.-moor);w[1]=g*moor;
  float scr=smoothstep(.10,.20,sl+(n1-.5)*.12+(alt-420.)*.0004)*(1.-cliff);scr=max(scr,smoothstep(420.,620.,alt)*.8);
  for(int i=0;i<4;i++)w[i]*=(1.-scr)*(1.-rock);
  w[5]=scr*(1.-rock*.7);w[4]=rock;w[7]=sh*1.4;for(int i=0;i<6;i++)w[i]*=1.-sat(sh);
  w[6]=snow*2.4*(1.-mark.r*.8)*(1.-mark.a);for(int i=0;i<6;i++)w[i]*=1.-sat(snow*1.15*(1.-mark.r*.8)*(1.-mark.a));
  vec4 A=vec4(0.),N=vec4(0.);float W=0.;
  vec2 q=vP.xz*.31+vec2(n1,n3)*vec2(5.3,-4.1)+(n2-.5)*.7;vec2 dx=dFdx(q),dy=dFdy(q);
  for(int i=0;i<8;i++){if(i==4||w[i]<.03)continue;lay(i,q,dx,dy,w[i],A,N,W);}
  if(w[4]>.03){ /* rock is projected from the side so strata run level */
    vec3 an=abs(n);float kx=an.x/(an.x+an.z+1e-4);kx=smoothstep(.35,.65,kx);vec2 qa=vec2(vP.z,-vP.y)*.115,qb=vec2(vP.x,-vP.y)*.115;
    vec2 dax=dFdx(qa),day=dFdy(qa),dbx=dFdx(qb),dby=dFdy(qb);if(kx>.02)lay(4,qa,dax,day,w[4]*kx,A,N,W);if(kx<.98)lay(4,qb+.37,dbx,dby,w[4]*(1.-kx),A,N,W);}
  A/=max(W,1e-3);N/=max(W,1e-3);vec3 alb=A.rgb;
  #ifndef CHEAP
  /* a second, larger scale so nothing repeats from the air */
  {vec3 mean=vec3(0.);float ww=0.;for(int i=0;i<8;i++){mean+=uLayMean[i]*w[i];ww+=w[i];}mean/=max(ww,1e-3);float far=smoothstep(24.,320.,D);alb=mix(alb,mix(alb,mean,.8),far);
   int dom=w[4]>.5?4:(w[6]>.8?6:(w[2]>w[1]&&w[2]>w[0]?2:(w[1]>w[0]?1:0)));vec3 c2=dom==4?textureGrad(uLayA,vec3(vec2(vP.x+vP.z,-vP.y)*.013,4.),vec2(dFdx(vP.x+vP.z),-dFdx(vP.y))*.013,vec2(dFdy(vP.x+vP.z),-dFdy(vP.y))*.013).rgb:textureGrad(uLayA,vec3(mat2(.83,.56,-.56,.83)*vP.xz*.0263+vec2(n1,n2)*.55,float(dom)),dx*.085,dy*.085).rgb;
   alb*=mix(vec3(1.),clamp(c2/max(uLayMean[dom],vec3(.02)),.45,1.8),.62*smoothstep(8.,70.,D));float m1=vn(vP.xz*.037+n1*3.),m2=vn(mat2(.6,.8,-.8,.6)*vP.xz*.0127);alb*=mix(1.,.72+.56*m1*(.5+m2),far*(1.-rock*.6));}
  #endif
  alb*=alb;
  alb*=.80+.42*n1*mix(1.,n3+.5,.5);
  float gr=(w[0]+w[1])/max(w[0]+w[1]+w[2]+w[3]+w[4]+w[5]+w[6]+w[7],1e-3);
  alb=mix(alb,alb*mix(vec3(1.22,1.02,.66),vec3(.80,1.02,.80),smoothstep(.3,.7,vn(vP.xz*.0061+11.))),gr*.75);
  alb*=mix(vec3(1.),vec3(.78,.96,.74),smoothstep(.25,.6,mk.g)*gr);
  vec2 nd=N.xy*2.-1.;float ndk=mix(1.25,.0,smoothstep(120.,900.,D));vec3 tn;
  if(w[4]>.45){vec3 t=normalize(cross(vec3(0,1,0),n)+vec3(1e-4,0,0));vec3 b=cross(n,t);tn=normalize(n+(t*nd.x+b*nd.y)*ndk*1.3);}else tn=normalize(n+vec3(nd.x,0.,nd.y)*ndk);
  float macro=mix(0.,1.,smoothstep(60.,700.,D))*rock;if(macro>.01){float e=vn3(vP*vec3(.05,.16,.05)),e2=vn3(vP*vec3(.11,.42,.11)+5.);tn=normalize(tn+vec3(dFdx(e)+0.,0.,0.)*0.+n*0.+(vec3(e-.5,e2-.5,vn3(vP*.09+9.)-.5))*.75*macro);alb*=.74+.52*e2*e+.1;}
  float cav=mix(1.,smoothstep(.2,.62,nm.a)*.0+1.,1.);float ao=mk.a*mix(1.,.55+.9*nm.b,.6)*mix(1.,N.a,.8);ao=clamp(ao,0.,1.);
  float wet=max(uAir2.z*(1.-snow)*.7,smoothstep(1.6,.1,vP.y-120.)*texture(uLake,uv).r);wet=max(wet,smoothstep(.75,1.,mk.g)*.6*step(vP.y,700.));alb*=1.-.45*wet;float rough=mix(N.b,.28,wet*.75);
  /* burnt ground, still warm */
  float sc=smoothstep(.08,.75,mark.r+(n2-.5)*.35*step(.02,mark.r)+(A.a-.5)*.3*mark.r);alb=mix(alb,vec3(.016,.014,.013)*(.6+A.a),sc*.93);rough=mix(rough,.95,sc);
  vec3 emi=vec3(0.);float heat=mark.g*smoothstep(.42,.75,vn(vP.xz*1.9+uTime*.05)*.6+A.a*.5);emi+=vec3(4.2,.85,.10)*heat*heat*(.75+.25*sin(uTime*3.+vP.x));
  float snowK=sat(w[6]/max(W*.0+w[0]+w[1]+w[2]+w[3]+w[4]+w[5]+w[6]+w[7],1e-3));
  Surf s;s.alb=alb;s.n=tn;s.rough=clamp(rough,.12,1.);s.metal=0.;s.ao=ao;s.emi=emi;s.sss=snowK*.6;s.sssCol=vec3(.10,.16,.26)*snowK*.5;s.sheen=gr*.55;
  float sun=sunShadow(vP,n);vec3 c=shade(s,vP,sun);
  #ifndef CHEAP
  if(snowK>.4&&D<60.){float gl=step(.9965,h13(floor(vP*26.)))*pow(sat(dot(tn,normalize(normalize(uCam-vP)+uSunDir))),20.);c+=gl*uSunCol*sun*2.*smoothstep(60.,8.,D);}
  #endif
  if(uHark.w>0.){float hd=distance(vP,uHark.xyz);float ring=smoothstep(9.,0.,abs(hd-uHark.w))+.35*smoothstep(uHark.w-90.,uHark.w,hd)*step(hd,uHark.w);float iso=smoothstep(.06,.0,abs(fract(vP.y*.125)-.5)*fwidth(vP.y*.125)*0.+abs(fract(vP.y*.125)-.5)-.0);c+=vec3(.35,.75,1.)*ring*(.25+iso*1.6)*exp(-uHark.w*.0016);}
  /* everything below the Low Quiet goes white */
  {float dk=smoothstep(34.,-34.,vP.y+(vn(vP.xz*.02+uTime*.02)-.5)*26.);if(dk>0.){vec3 q=uSunCol*cloudShade(vP)*.16+uAmbUp*.42+uAmbHor*.30;c=mix(c,q,dk);}}
  gl_FragColor=vec4(applyAir(c,vP),1.);
}`;
