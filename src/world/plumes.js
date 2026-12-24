import * as T from 'three';
import { COMMON, SHADOWS } from '../gfx/glsl.js';
// Smoke you can navigate by: hearths by day, burning roofs by night.
export class Plumes {
  constructor(g) {
    this.g = g; const S = 14, N = (this.N = 72), pos = [], idx = []; for (let i = 0; i <= S; i++) pos.push(-1, i / S, 0, 1, i / S, 0); for (let i = 0; i < S; i++) { const a = i * 2; idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); }
    const q = new T.InstancedBufferGeometry(); q.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); q.setIndex(idx); this.a = new T.InstancedBufferAttribute(new Float32Array(N * 4), 4); this.b = new T.InstancedBufferAttribute(new Float32Array(N * 4), 4); q.setAttribute('iA', this.a); q.setAttribute('iB', this.b); q.boundingSphere = new T.Sphere(new T.Vector3(), 1e6); q.instanceCount = 0; this.list = new Set();
    this.mesh = new T.Mesh(q, new T.ShaderMaterial({ uniforms: { ...g.G }, transparent: true, depthWrite: false, side: T.DoubleSide, defines: { CHEAP_SHADOW: 1 }, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor,
      vertexShader: COMMON + /* glsl */`attribute vec4 iA;/* pos, height */attribute vec4 iB;/* width, density, darkness, glow */varying vec2 vQ;varying vec4 vB;varying vec3 vP;varying float vH;varying float vS;
        void main(){float y=position.y;vS=iA.x*.13+iA.z*.07;float w=iB.x*(.35+2.6*pow(y,.8));vec3 p=iA.xyz;float t=y*iA.w;vec2 wd=uWind.xz;p.y+=t;p.xz+=wd*pow(y,1.45)*iA.w*.085*(1.+.12*sin(uTime*.21+vS));p.x+=sin(y*7.-uTime*.55+vS)*w*.22;p.z+=cos(y*6.-uTime*.5+vS*2.)*w*.22;vec3 e=normalize(vec3(uCam.x-p.x,0.,uCam.z-p.z)+1e-4);p+=vec3(e.z,0.,-e.x)*position.x*w;vQ=position.xy;vB=iB;vP=p;vH=iA.w;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`,
      fragmentShader: COMMON + SHADOWS + /* glsl */`varying vec2 vQ;varying vec4 vB;varying vec3 vP;varying float vH;varying float vS;
        void main(){float y=vQ.y,x=vQ.x;float T0=pow(y,.75)*vH/max(vB.x,.3)*.20-uTime*(.42+.10/max(vB.x*.2,.3));vec2 q=vec2(x*1.15+vS,T0);float n=vn(q*1.7)*.5+vn(q*3.9+vec2(3.,-uTime*.3))*.3+vn(q*9.1+vec2(0.,-uTime*.5))*.2;float edge=1.-abs(x);float d=smoothstep(.18,.62,n*.75+edge*.72-.22-y*.12)*smoothstep(0.,.35,edge);
          float al=d*vB.y*smoothstep(0.,.03,y)*pow(1.-y,.9);float D=distance(vP,uCam);al*=smoothstep(4.,22.,D);if(al<.003)discard;
          vec3 lit=uAmbUp*.42+uAmbHor*.36+uSunCol*(.16+.12*n)*cloudShade(vP);vec3 c=mix(vec3(.62,.64,.68),vec3(.045,.042,.040),vB.z)*lit*(.62+.55*n);c+=vec3(3.2,.85,.14)*vB.w*exp(-y*vH*.075)*(.35+n)*1.2;
          vec4 ai=airBetween(vP);gl_FragColor=vec4((c*ai.a+ai.rgb)*al,al);}` }));
    this.mesh.frustumCulled = false; g.pipe.trans.add(this.mesh);
  }
  add(o) { o.k = o.k ?? 0; o.on ??= true; this.list.add(o); return o; } remove(o) { this.list.delete(o); }
  update(dt) {
    let n = 0; const A = this.a.array, B = this.b.array, c = this.g.cam.position; const L = this.sort ??= []; L.length = 0; for (const p of this.list) { p.k += ((p.on ? 1 : 0) - p.k) * Math.min(1, dt * (p.rate || 0.35)); if (p.k < 0.01) { if (p.once && !p.on) this.list.delete(p); continue; } p.d = (p.x - c.x) ** 2 + (p.z - c.z) ** 2; L.push(p); } L.sort((a, b) => b.d - a.d);
    for (const p of L) { if (n >= this.N) break; const j = n * 4; A[j] = p.x; A[j + 1] = p.y; A[j + 2] = p.z; A[j + 3] = p.h * (0.4 + 0.6 * p.k); B[j] = p.w; B[j + 1] = p.a * p.k; B[j + 2] = p.dark || 0; B[j + 3] = (p.glow || 0) * p.k; n++; }
    this.mesh.geometry.instanceCount = n; this.mesh.visible = n > 0; for (const x of [this.a, this.b]) { x.clearUpdateRanges(); x.addUpdateRange(0, n * 4); x.needsUpdate = n > 0; }
  }
}
