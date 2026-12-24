import * as T from 'three';
import { COMMON, SHADOWS, LIGHT } from './glsl.js';
export const SEA = 26;
/** The Low Quiet: the white floor the whole country stands out of. */
export class CloudSea {
  constructor(G) {
    const pos = [], idx = [], R = 54, S = 96; for (let i = 0; i <= R; i++) { const r = i === 0 ? 0 : 14 * Math.pow(1300, (i - 1) / (R - 1)); for (let j = 0; j <= S; j++) { const a = j / S * Math.PI * 2; pos.push(Math.cos(a) * r, 0, Math.sin(a) * r); } } for (let i = 0; i < R; i++) for (let j = 0; j < S; j++) { const a = i * (S + 1) + j, b = a + 1, c = a + S + 1, d = c + 1; idx.push(a, b, c, b, d, c); }
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.boundingSphere = new T.Sphere(new T.Vector3(), 1e6);
    const H = /* glsl */`float seaH(vec2 p){vec2 q=p*.0011+uTime*vec2(.0016,.0009);float a=vn(q*1.)*.5+vn(q*2.7+3.)*.28;float b=1.-abs(vn(q*6.1+uTime*.004)*2.-1.);float c=1.-abs(vn(q*15.3-uTime*.006)*2.-1.);float d=vn(q*38.+uTime*.01);return a*92.+b*22.+c*9.+d*5.-78.;}`;
    const m = (this.mat = new T.ShaderMaterial({ uniforms: { ...G }, transparent: true, depthWrite: true, side: T.DoubleSide, defines: { CHEAP_SHADOW: 1 }, vertexShader: COMMON + H + `varying vec3 vP;void main(){vec3 p=position;p.xz+=floor(uCam.xz/20.)*20.;float D=length(p.xz-uCam.xz);p.y=${SEA}.+seaH(p.xz)*mix(1.,.6,smoothstep(3000.,12000.,D));vP=p;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`,
      fragmentShader: COMMON + SHADOWS + LIGHT + H + /* glsl */`varying vec3 vP;uniform sampler2D uHeightLo;void main(){vec2 u=vP.xz/6144.+.5;float gh=(u.x>0.&&u.x<1.&&u.y>0.&&u.y<1.)?texture(uHeightLo,u).r:-400.;float soft=smoothstep(0.,34.,vP.y-gh);if(soft<=.002)discard;
        float D=length(vP-uCam);float e=3.+D*.012;float h=seaH(vP.xz),hx=seaH(vP.xz+vec2(e,0.)),hz=seaH(vP.xz+vec2(0.,e));float f1=vn(vP.xz*.045+uTime*.05)*.6+vn(vP.xz*.12-uTime*.07)*.4;vec3 n=normalize(vec3((h-hx)/e*1.5,1.,(h-hz)/e*1.5)+vec3(f1-.5,0.,vn(vP.xz*.06+7.)-.5)*.9*smoothstep(1600.,100.,D));vec3 v=normalize(uCam-vP);
        float nl=dot(n,uSunDir);float cr=smoothstep(-38.,22.,h);float sh=cloudShade(vP);vec3 c=mix(vec3(.86,.93,1.06),vec3(1.),cr)*uSunCol*sh*(pow(sat(nl*.6+.4),1.4)*.23+.22*pow(sat(dot(-v,uSunDir)),5.)*cr)+mix(uAmbDn*.4+uAmbHor*.13,uAmbUp*.50+uAmbHor*.22,cr)*(.55+.45*n.y);
        float al=soft*mix(.80,1.,cr);al*=mix(1.,smoothstep(.22,.55,f1+cr*.4),smoothstep(120.,10.,D)*.75);al*=smoothstep(2.,26.,D);gl_FragColor=vec4(applyAir(c,vP),al);}` }));
    this.mesh = new T.Mesh(g, m); this.mesh.frustumCulled = false; this.mesh.renderOrder = 55;
  }
}
