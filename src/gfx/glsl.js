// Shared shader code. Every surface in the world goes through the same sun, sky, shadow and air.
export const COMMON = /* glsl */`
#define PI 3.14159265
uniform float uTime; uniform vec3 uCam; uniform vec3 uSunDir; uniform vec3 uSunCol; uniform vec3 uAmbUp; uniform vec3 uAmbHor; uniform vec3 uAmbDn;
uniform sampler2D uSkyTex; uniform vec4 uAir; /* haze density, haze falloff, mist density, mist top */ uniform vec4 uAir2; /* mist falloff, hush amount, wetness, snow line */
uniform vec3 uMistCol; uniform vec3 uWind; uniform float uFlash; uniform vec4 uHush; /* xyz centre, w radius */
float sat(float x){return clamp(x,0.,1.);} vec3 sat3(vec3 x){return clamp(x,0.,1.);}
float h12(vec2 p){vec3 p3=fract(vec3(p.xyx)*.1031);p3+=dot(p3,p3.yzx+33.33);return fract((p3.x+p3.y)*p3.z);}
float h13(vec3 p3){p3=fract(p3*.1031);p3+=dot(p3,p3.zyx+31.32);return fract((p3.x+p3.y)*p3.z);}
vec2 h22(vec2 p){vec3 p3=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));p3+=dot(p3,p3.yzx+33.33);return fract((p3.xx+p3.yz)*p3.zy);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h12(i),h12(i+vec2(1,0)),f.x),mix(h12(i+vec2(0,1)),h12(i+vec2(1,1)),f.x),f.y);}
float vn3(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(mix(h13(i),h13(i+vec3(1,0,0)),f.x),mix(h13(i+vec3(0,1,0)),h13(i+vec3(1,1,0)),f.x),f.y),mix(mix(h13(i+vec3(0,0,1)),h13(i+vec3(1,0,1)),f.x),mix(h13(i+vec3(0,1,1)),h13(i+vec3(1,1,1)),f.x),f.y),f.z);}
float fbm2(vec2 p){float v=0.,a=.5;for(int i=0;i<4;i++){v+=a*vn(p);p=mat2(1.6,1.2,-1.2,1.6)*p;a*=.5;}return v;}
float ign(vec2 p){return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715))));}
/* sky lookup: x = azimuth, y = signed sqrt elevation */
vec2 skyUV(vec3 d){float a=atan(d.z,d.x)/(2.*PI)+.5;float e=asin(clamp(d.y,-1.,1.))/(PI*.5);return vec2(a,.5+.5*sign(e)*sqrt(abs(e)));}
vec3 skyAt(vec3 d,float lod){return textureLod(uSkyTex,skyUV(d),lod).rgb;}
/* how much air is between the eye and a point; rgb = light added, a = what survives */
vec4 airBetween(vec3 p){
  vec3 v=p-uCam;float L=length(v);vec3 d=v/max(L,1e-3);
  float k=uAir.y;float dy=d.y*k;float od=uAir.x*exp(-max(uCam.y-120.,-60.)*k)*(abs(dy)>1e-5?(1.-exp(-clamp(L*dy,-30.,30.)))/dy:L);
  float mk=uAir2.x;float h0=uCam.y-uAir.w,h1=p.y-uAir.w;float a0=exp(-clamp(h0*mk,-1.5,40.)),a1=exp(-clamp(h1*mk,-1.5,40.));
  float dm=abs(h1-h0)*mk;float mist=uAir.z*L*(dm<1e-3?a0:abs(a0-a1)/max(dm,1e-3));
  float T=exp(-od),Tm=exp(-min(mist,30.));
  vec3 fd=normalize(vec3(d.x,max(d.y,.015)*.6+.02,d.z));vec3 sk=skyAt(fd,2.);
  float g=.72,c=dot(d,uSunDir);float mie=(1.-g*g)/pow(1.+g*g-2.*g*c,1.5)*.08;
  vec3 mc=uMistCol*(1.+mie*2.5);
  vec3 add=sk*(1.-T)*Tm+mc*(1.-Tm);
  return vec4(add,T*Tm);
}
vec3 applyAir(vec3 c,vec3 p){vec4 a=airBetween(p);return c*a.a+a.rgb;}
`;
export const SHADOWS = /* glsl */`
uniform highp sampler2DShadow uSh0; uniform highp sampler2DShadow uSh1; uniform mat4 uShM0; uniform mat4 uShM1; uniform vec4 uShP; /* texel0, texel1, on */
uniform sampler2D uTerrSh; uniform sampler2D uCloudMap; uniform vec4 uCloud; /* coverage, base, top, scale */ uniform vec4 uCloudOff;
float shTap(highp sampler2DShadow t,vec3 c,float r,vec2 rot){
  #ifdef CHEAP_SHADOW
  return texture(t,c);
  #else
  vec2 a=rot*r,b=vec2(-rot.y,rot.x)*r;return .25*(texture(t,vec3(c.xy+a,c.z))+texture(t,vec3(c.xy-a,c.z))+texture(t,vec3(c.xy+b,c.z))+texture(t,vec3(c.xy-b,c.z)));
  #endif
}
float cloudShade(vec3 p){vec2 q=(p.xz+uSunDir.xz/max(uSunDir.y,.15)*(uCloud.y-p.y))*uCloud.w+uCloudOff.xy;float m=texture(uCloudMap,q).r;return 1.-.82*smoothstep(1.-uCloud.x-.02,1.-uCloud.x+.22,m)*step(p.y,uCloud.z);}
float sunShadow(vec3 p,vec3 n){
  vec2 tuv=p.xz/6144.+.5;float s=1.;
  if(tuv.x>0.&&tuv.x<1.&&tuv.y>0.&&tuv.y<1.){vec2 t=texture(uTerrSh,tuv).rg;float top=t.r*1300.-100.;s=smoothstep(-6.,10.+t.g*60.,p.y-top+5.);}
  if(uShP.z>.5){float an=ign(gl_FragCoord.xy)*6.283;vec2 rot=vec2(cos(an),sin(an));
    vec3 q=p+n*.05;vec3 c=(uShM0*vec4(q,1.)).xyz;vec3 e=abs(c-.5);float m=max(e.x,max(e.y,e.z));
    float s0=1.,w=smoothstep(.5,.44,m);if(m<.5)s0=shTap(uSh0,c,uShP.x*1.6,rot);
    float s1=1.;if(w<1.){q=p+n*.35;c=(uShM1*vec4(q,1.)).xyz;e=abs(c-.5);m=max(e.x,max(e.y,e.z));if(m<.5)s1=mix(1.,shTap(uSh1,c,uShP.y*1.4,rot),smoothstep(.5,.42,m));}
    s*=mix(s1,s0,w);}
  return s*cloudShade(p);
}
`;
export const LIGHT = /* glsl */`
uniform vec4 uPL[4]; uniform vec3 uPLc[4];
float D_G(float nh,float a){float a2=a*a,d=nh*nh*(a2-1.)+1.;return a2/(PI*d*d+1e-5);}
float V_G(float nl,float nv,float a){float k=a*.5+.001;return .25/((nl*(1.-k)+k)*(nv*(1.-k)+k));}
vec3 F_S(vec3 f0,float vh){float f=pow(1.-vh,5.);return f0+(1.-f0)*f;}
vec3 ambient(vec3 n){float u=n.y;vec3 c=mix(uAmbHor,uAmbUp,sat(u)*sat(u)*.7+sat(u)*.3);c=mix(c,uAmbDn,sat(-u));return c*(1.+uFlash*3.);}
struct Surf{vec3 alb;vec3 n;float rough;float metal;float ao;vec3 emi;float sss;vec3 sssCol;float sheen;};
vec3 shade(Surf s,vec3 p,float shadow){
  vec3 v=normalize(uCam-p);float nv=max(dot(s.n,v),.02);float a=max(s.rough*s.rough,.012);vec3 f0=mix(vec3(.04),s.alb,s.metal);vec3 dif=s.alb*(1.-s.metal);
  float nl0=dot(s.n,uSunDir),nl=sat(nl0);vec3 h=normalize(v+uSunDir);float nh=sat(dot(s.n,h)),vh=sat(dot(v,h));
  vec3 spec=F_S(f0,vh)*(D_G(nh,a)*V_G(nl,nv,a));
  float w=s.sss*.5;float wr=sat((nl0+w)/((1.+w)*(1.+w)));
  vec3 dl=mix(vec3(nl),mix(vec3(wr),pow(vec3(wr),vec3(.75,1.05,1.2)),s.sss),step(.001,s.sss));
  vec3 c=(dif*dl/PI+spec*nl)*uSunCol*shadow;
  c+=s.sssCol*uSunCol*shadow*(pow(sat(dot(v,-normalize(uSunDir+s.n*.35))),3.)*.75+.18*sat(-nl0*.7+.3))/PI;
  vec3 r=reflect(-v,s.n);float occ=sat(s.ao*(1.+r.y*.35));
  vec3 fr=f0+(max(vec3(1.-s.rough),f0)-f0)*pow(1.-nv,5.);
  vec3 env=mix(skyAt(normalize(vec3(r.x,abs(r.y)+.02,r.z)),s.rough*5.5),ambient(r)*.9,smoothstep(.35,.9,s.rough));env=mix(env,uAmbDn,sat(-r.y*1.6)*.8);env=mix(env,vec3(dot(env,vec3(.32,.46,.22)))*vec3(1.12,1.10,1.06),s.metal*.62);
  c+=(dif*ambient(s.n)*s.ao+env*fr*occ*(1.-s.rough*.55))*(1.+.0*s.sheen);
  c+=dif*s.sheen*pow(1.-nv,3.)*ambient(s.n)*s.ao;
  for(int i=0;i<4;i++){if(uPL[i].w<=0.)continue;vec3 L=uPL[i].xyz-p;float d2=dot(L,L);float at=1./(1.+d2*.12);float R=uPL[i].w;at*=pow(sat(1.-d2*d2/(R*R*R*R)),2.);if(at<=0.0005)continue;L/=sqrt(d2);float pl=sat((dot(s.n,L)+w)/(1.+w));vec3 hh=normalize(L+v);
    c+=uPLc[i]*at*(dif*pl/PI+f0*D_G(sat(dot(s.n,hh)),a)*.25*pl);}
  return c+s.emi;
}
`;
