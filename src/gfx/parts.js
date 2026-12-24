import * as T from 'three';
import { COMMON, SHADOWS, LIGHT } from './glsl.js';
// Every spark, puff, drop and flame in the world: one pool, one draw call. Colour is premultiplied so light and smoke can share it.
export const K = { SMOKE: 0, FIRE: 1, SPARK: 2, SPRAY: 3, DROP: 4, DUST: 5, LEAF: 6, FLASH: 7, RUNE: 8, SNOW: 9, FEATHER: 10, HUSH: 11 };
export class Parts {
  constructor(G, terr, n) {
    this.n = n; this.i = 0; this.live = 0; const g = new T.InstancedBufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); const mk = (k) => { const a = new T.InstancedBufferAttribute(new Float32Array(n * 4), 4); a.setUsage(T.DynamicDrawUsage); g.setAttribute(k, a); return a; };
    this.a = mk('iA'); this.b = mk('iB'); this.c = mk('iC'); this.d = mk('iD'); g.boundingSphere = new T.Sphere(new T.Vector3(), 1e6); this.p = Array.from({ length: n }, () => ({ on: 0, x: 0, y: 0, z: 0, vx: 0, vy: 0, vz: 0, t: 0, life: 1, s0: 1, s1: 1, rot: 0, vr: 0, k: 0, g: 0, drag: 0, r: 1, gg: 1, b: 1, a: 1, seed: 0, floor: 0 }));
    this.mat = new T.ShaderMaterial({ uniforms: { ...G }, transparent: true, depthWrite: false, depthTest: true, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor, blendEquation: T.AddEquation, defines: { CHEAP_SHADOW: 1 },
      vertexShader: COMMON + /* glsl */`attribute vec4 iA;/* pos size */attribute vec4 iB;/* age rot kind seed */attribute vec4 iC;/* rgba */attribute vec4 iD;/* vel stretch */varying vec2 vQ;varying vec4 vB;varying vec4 vC;varying vec3 vP;
        void main(){vec3 R=vec3(viewMatrix[0][0],viewMatrix[1][0],viewMatrix[2][0]),U=vec3(viewMatrix[0][1],viewMatrix[1][1],viewMatrix[2][1]);float s=sin(iB.y),c=cos(iB.y);vec2 q=position.xy;vQ=q;vB=iB;vC=iC;vec3 w=iA.xyz;
        if(iD.w>0.){vec3 V=iD.xyz;vec3 e=normalize(uCam-w);vec3 sd=normalize(cross(V,e)+vec3(1e-4));w+=sd*q.x*iA.w+V*q.y*iD.w;}
        else if(iD.w<-1.5){w.xz+=q*iA.w;}
        else{vec2 r=vec2(c*q.x-s*q.y,s*q.x+c*q.y);if(iB.z>5.5&&iB.z<6.5||iB.z>9.5&&iB.z<10.5)r.x*=abs(sin(uTime*3.+iB.w*20.))*.8+.2;w+=(R*r.x+U*r.y)*iA.w;}
        vP=w;gl_Position=projectionMatrix*viewMatrix*vec4(w,1.);}`,
      fragmentShader: COMMON + SHADOWS + LIGHT + /* glsl */`varying vec2 vQ;varying vec4 vB;varying vec4 vC;varying vec3 vP;uniform sampler2D uHeightLo;
        void main(){float r=length(vQ),t=vB.x,k=vB.z,sd=vB.w;float gh=max(texture(uHeightLo,vP.xz/6144.+.5).r,-400.);vec4 o=vec4(0.);
        vec3 lit=uAmbUp*.42+uAmbHor*.30+uSunCol*.13*(1.-.5*k*0.);
        if(k<.5||(k>4.5&&k<5.5)||(k>2.5&&k<3.5)||k>10.5){ /* soft puffs */
          vec2 q=vQ*(k>2.5&&k<3.5?1.6:1.25)+sd*37.;float n=vn(q*1.7+t*.7)*.55+vn(q*4.3-t)*.3+vn(q*9.)*.15;float d=smoothstep(1.,.15,r+(.5-n)*.95);float fd=sat(t*9.)*(1.-t);float al=d*fd*vC.a;
          if(k>2.5&&k<3.5){float n2=vn(q*13.+sd*9.);float g=smoothstep(.46+.25*t,.80,n*.72+n2*.34+.22*(1.-r));al=smoothstep(1.,.25,r)*mix(g,d,.14)*fd*vC.a*1.25;lit=uAmbUp*.55+uAmbHor*.35+uSunCol*(.20+.55*pow(sat(dot(normalize(vP-uCam),uSunDir)),6.));}
          al*=smoothstep(.0,1.,(vP.y-gh)*1.2+.4);vec3 c=vC.rgb*lit*(.72+.5*n);for(int i=0;i<4;i++){if(uPL[i].w<=0.)continue;float d2=dot(uPL[i].xyz-vP,uPL[i].xyz-vP);c+=vC.rgb*uPLc[i]*.10/(1.+d2*.12);}
          if(k>10.5)c=vC.rgb*(.05+.6*dot(uAmbUp,vec3(.33)));vec4 ai=airBetween(vP);o=vec4((c*ai.a+ai.rgb)*al,al);
        }else if(k<1.5){ /* flame: rises through its own noise */
          vec2 q=vQ;q.y+=.2;float n=vn(vec2(q.x*2.1+sd*19.,q.y*1.7-t*3.2+sd*7.))*.6+vn(vec2(q.x*5.+sd*31.,q.y*3.7-t*6.))*.4;float d=smoothstep(1.,.05,r*1.05+(n-.5)*1.15+t*.35);float hot=sat(d*1.6-t*1.05);vec3 fire=mix(vec3(1.,.13,.012),mix(vec3(1.,.42,.06),vec3(1.,.83,.42),smoothstep(.55,1.,hot)),smoothstep(.12,.62,hot));
          float al=d*(1.-t*t);vec3 e=fire*hot*hot*vC.rgb*vC.a;float sm=al*smoothstep(.45,1.,t)*.42;o=vec4(e*uFire+lit*.05*sm,sm+al*.10);
        }else if(k<2.5){float d=pow(sat(1.-r),2.);o=vec4(vC.rgb*d*vC.a*(1.-t),0.);
        }else if(k<4.5){float d=smoothstep(1.,.2,r);vec3 l2=skyAt(vec3(0,.8,.6),2.)*.8+uSunCol*.35*(.3+pow(sat(dot(normalize(vP-uCam),uSunDir)),8.)*3.);o=vec4(vC.rgb*l2,1.)*d*vC.a*(1.-t*t);
        }else if(k<6.5||k>9.5){float d=k<7.?step(abs(vQ.x)*1.4,1.-vQ.y*vQ.y-.05*0.):step(abs(vQ.x)*3.2,(1.-vQ.y*vQ.y)*(.7+.3*vQ.y))*step(.02,abs(vQ.x));float al=d*vC.a*smoothstep(1.,.85,t)*sat(t*12.);vec4 ai=airBetween(vP);o=vec4((vC.rgb*lit*1.2*ai.a+ai.rgb)*al,al);
        }else if(k<7.5){float d=pow(sat(1.-r),2.5);o=vec4(vC.rgb*d*vC.a*(1.-t)*(1.-t),0.);
        }else if(k<8.5){float rg=smoothstep(.10,.0,abs(r-.82))+smoothstep(.06,.0,abs(r-.62))*.6;float an=atan(vQ.y,vQ.x);float ru=step(.55,vn(vec2(an*8.+sd*40.,floor(r*9.))))*smoothstep(.62,.66,r)*smoothstep(.82,.78,r);float f=(rg+ru)*sat(t*6.)*(1.-t);o=vec4(vC.rgb*f*vC.a,0.);
        }else{float d=smoothstep(1.,.3,r);float al=d*vC.a*sat(t*8.)*(1.-t);o=vec4(vec3(.9)*lit*al*1.4,al);}
        if(o.a+o.r+o.g+o.b<.002)discard;gl_FragColor=o;}` });
    this.mat.uniforms.uFire = { value: 1 }; this.mat.fragmentShader = this.mat.fragmentShader.replace('uniform sampler2D uHeightLo;', 'uniform sampler2D uHeightLo;uniform float uFire;');
    this.mesh = new T.Mesh(g, this.mat); this.mesh.frustumCulled = false; this.terr = terr; this.scaleN = 1;
  }
  /** k, position, velocity, options */
  add(k, x, y, z, vx, vy, vz, o) { const p = this.p[this.i]; this.i = (this.i + 1) % this.n; p.on = 1; p.k = k; p.x = x; p.y = y; p.z = z; p.vx = vx; p.vy = vy; p.vz = vz; p.t = 0; p.life = o.life; p.s0 = o.s0; p.s1 = o.s1 ?? o.s0; p.rot = o.rot ?? Math.random() * 6.3; p.vr = o.vr ?? (Math.random() - 0.5) * 1.2; p.g = o.g ?? 0; p.drag = o.drag ?? 0; const c = o.c || W1; p.r = c[0]; p.gg = c[1]; p.b = c[2]; p.a = o.a ?? 1; p.seed = Math.random(); p.str = o.str || 0; p.floor = o.floor || 0; p.wind = o.wind ?? 0.3; return p; }
  update(dt, wind) {
    let m = 0; const A = this.a.array, B = this.b.array, C = this.c.array, D = this.d.array; for (const p of this.p) {
      if (!p.on) continue; p.t += dt / p.life; if (p.t >= 1) { p.on = 0; continue; } const dr = Math.exp(-p.drag * dt), w = p.wind; p.vx = (p.vx - wind.x * w) * dr + wind.x * w; p.vz = (p.vz - wind.z * w) * dr + wind.z * w; p.vy = p.vy * dr - p.g * dt; p.x += p.vx * dt; p.y += p.vy * dt; p.z += p.vz * dt; p.rot += p.vr * dt;
      if (p.floor) { const h = this.terr.surfaceAt(p.x, p.z); if (p.y < h) { if (p.floor === 2) { p.on = 0; continue; } p.y = h; p.vy *= -0.3; p.vx *= 0.6; p.vz *= 0.6; } }
      const j = m * 4; A[j] = p.x; A[j + 1] = p.y; A[j + 2] = p.z; A[j + 3] = p.s0 + (p.s1 - p.s0) * (p.k === 2 ? p.t : Math.sqrt(p.t)); B[j] = p.t; B[j + 1] = p.rot; B[j + 2] = p.k; B[j + 3] = p.seed; C[j] = p.r; C[j + 1] = p.gg; C[j + 2] = p.b; C[j + 3] = p.a; D[j] = p.vx; D[j + 1] = p.vy; D[j + 2] = p.vz; D[j + 3] = p.str; m++;
    }
    this.mesh.geometry.instanceCount = m; this.mesh.visible = m > 0; this.live = m; for (const x of [this.a, this.b, this.c, this.d]) { x.clearUpdateRanges(); x.addUpdateRange(0, m * 4); x.needsUpdate = m > 0; }
  }
}
const W1 = [1, 1, 1];
