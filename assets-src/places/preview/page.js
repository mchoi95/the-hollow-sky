import * as THREE from 'three';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
import {HDRLoader} from 'three/examples/jsm/loaders/HDRLoader.js';
import {MeshoptDecoder} from 'three/examples/jsm/libs/meshopt_decoder.module.js';
const R=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});document.body.appendChild(R.domElement);
R.toneMapping=THREE.ACESFilmicToneMapping;R.shadowMap.enabled=true;R.shadowMap.type=THREE.PCFShadowMap;
const L=new GLTFLoader();L.setMeshoptDecoder(MeshoptDecoder);const TL=new THREE.TextureLoader();const cache={};
const tex=async(u,srgb,rep=true)=>{const k=u+srgb;if(cache[k])return cache[k];const t=await TL.loadAsync(u);t.wrapS=t.wrapT=rep?THREE.RepeatWrapping:THREE.ClampToEdgeWrapping;t.flipY=false;t.anisotropy=8;if(srgb)t.colorSpace=THREE.SRGBColorSpace;return cache[k]=t};
let env,envU;
function patch(m,kind,o={}){
  m.vertexColors=false;m.customProgramCacheKey=()=>kind+(o.night?1:0)+(o.glow??'');
  m.onBeforeCompile=s=>{
    s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nattribute vec4 color;varying vec4 vC;').replace('#include <begin_vertex>','#include <begin_vertex>\nvC=color;');
    s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec4 vC;')
      .replace('#include <aomap_fragment>','#include <aomap_fragment>\n float vao=vC.r; reflectedLight.indirectDiffuse*=vao; reflectedLight.indirectSpecular*=vao*vao; reflectedLight.directDiffuse*=mix(.35,1.,smoothstep(.0,.7,vao));');
    if(kind=='foliage') s.fragmentShader=s.fragmentShader.replace('#include <normal_fragment_begin>',THREE.ShaderChunk.normal_fragment_begin.replace('gl_FrontFacing ? 1.0 : - 1.0','1.0'));
    if(kind=='place'){
      s.fragmentShader=s.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
        float mg=smoothstep(.15,.75,vC.g+(diffuseColor.g-.25)*.25); vec3 moss=mix(vec3(.030,.036,.018),vec3(.085,.095,.030),smoothstep(.2,.9,diffuseColor.g*2.)); diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*vec3(.62,.62,.56),smoothstep(0.,.4,vC.g)*.7); diffuseColor.rgb=mix(diffuseColor.rgb,moss,mg*.75);`)
        .replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>
        totalEmissiveRadiance+=vC.b*smoothstep(.012,.045,diffuseColor.g)*vec3(1.,.52,.18)*${(o.glow??(o.night?1.5:.008)).toFixed(3)};`);
    }
  };return m}
window.PLACEMATS=null;
async function fix(root,sh){
  const ms=[];root.traverse(o=>{if(o.isMesh)ms.push(o)});
  for(const o of ms){
    o.castShadow=o.receiveShadow=true;const n=o.material.name;
    if(!o.geometry.attributes.color)o.geometry.setAttribute('color',new THREE.BufferAttribute(new Float32Array(o.geometry.attributes.position.count*4).fill(1).map((v,i)=>i%4==1||i%4==2?0:1),4));
    if(n.startsWith('mat_')&&!o.material.map&&PLACEMATS&&PLACEMATS[n]){
      const p=PLACEMATS[n];o.material=patch(new THREE.MeshStandardMaterial({name:n,map:await tex(p.albedo,true),normalMap:await tex(p.normal,false),roughnessMap:await tex(p.orm,false),metalnessMap:await tex(p.orm,false),aoMap:await tex(p.orm,false),metalness:1,roughness:1,side:p.double?THREE.DoubleSide:THREE.FrontSide}),'place',sh);
      o.material.aoMap.channel=0;
    }else{
      const fo=o.material.alphaTest>0||o.material.transparent||/foliage|ground/.test(n);
      if(sh.plain)continue;
      if(fo){o.material.alphaTest=.42;o.material.transparent=false;o.material.side=THREE.DoubleSide;o.material.alphaToCoverage=false;patch(o.material,'foliage');o.material.roughness=.85;o.customDepthMaterial=new THREE.MeshDepthMaterial({depthPacking:THREE.RGBADepthPacking,map:o.material.map,alphaTest:.42,side:THREE.DoubleSide})}
      else patch(o.material,'solid')}
    if(o.material.map)o.material.map.anisotropy=8;
  }}
window.shot=async sh=>{
  const W=sh.w||900,H=sh.h||700;R.setPixelRatio(1);R.setSize(W,H);R.toneMappingExposure=sh.expo||.9;
  const S=new THREE.Scene();
  const hd=await new HDRLoader().loadAsync('/w/hdri/'+(sh.hdri||'kloofendal_misty_morning_puresky')+'.hdr');hd.mapping=THREE.EquirectangularReflectionMapping;
  S.environment=hd;S.environmentIntensity=sh.night?.05:(sh.envI||.8);S.background=sh.bg?new THREE.Color(sh.bg):hd;S.backgroundBlurriness=.15;S.backgroundIntensity=sh.night?.03:.8;
  if(sh.fog)S.fog=new THREE.FogExp2(sh.fogc||0x9aa6b2,sh.fog);
  const sun=new THREE.DirectionalLight(sh.night?0x8fb0ff:0xffe2bd,sh.night?.25:(sh.sunI??3.2));const sd=sh.sun||[-.6,.62,.55];const T=new THREE.Vector3(...sh.at);const ext=sh.ext||20;
  sun.position.set(...sd).normalize().multiplyScalar(ext*3).add(T);sun.target.position.copy(T);S.add(sun,sun.target);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);const c=sun.shadow.camera;c.left=c.bottom=-ext;c.right=c.top=ext;c.near=1;c.far=ext*7;sun.shadow.bias=-.0004;sun.shadow.normalBias=.03;
  if(!PLACEMATS){const j=await (await fetch('/p/places/materials.json')).json();PLACEMATS={};for(const k in j.materials){const m=j.materials[k];PLACEMATS[k]={};for(const c of ['albedo','normal','orm'])PLACEMATS[k][c]='/p/places/'+m[c]}}
  if(sh.ground!==false){const i=sh.ground||0;const t=await (await fetch('/p/nature/terrain/terrain.json')).json();const l=t.layers[i];const a=(await tex('/p/nature/terrain/'+l.albedo_height,true)).clone();a.repeat.set(400/l.tile_m,400/l.tile_m);a.needsUpdate=true;const n=(await tex('/p/nature/terrain/'+l.normal_rough_ao,false)).clone();n.repeat.copy(a.repeat);n.needsUpdate=true;
    const g=new THREE.Mesh(new THREE.PlaneGeometry(400,400),new THREE.MeshStandardMaterial({map:a,normalMap:n,roughness:.95}));g.material.onBeforeCompile=s=>{s.fragmentShader=s.fragmentShader.replace('#include <map_fragment>','diffuseColor.rgb*=texture2D(map,vMapUv).rgb;').replace('#include <normal_fragment_maps>','vec3 mapN; mapN.xy=texture2D(normalMap,vNormalMapUv).xy*2.-1.; mapN.z=sqrt(max(0.,1.-dot(mapN.xy,mapN.xy))); normal=normalize(tbn*mapN);')};g.rotation.x=-Math.PI/2;g.position.y=sh.gy||0;g.receiveShadow=true;S.add(g)}
  if(sh.water!==undefined){const w=new THREE.Mesh(new THREE.PlaneGeometry(600,600),new THREE.MeshStandardMaterial({color:0x0c1a1e,roughness:.12,metalness:.0,transparent:true,opacity:.88}));w.rotation.x=-Math.PI/2;w.position.y=sh.water;S.add(w)}
  let tris=0;const names=[];
  for(const it of sh.items){const g=await L.loadAsync(it.glb);await fix(g.scene,sh);
    let root=g.scene;const add=(o,p)=>{o.position.set(...(p.p||[0,0,0]));o.rotation.y=p.r||0;o.scale.setScalar(p.s||1);S.add(o)};
    if(it.list){for(const c of root.children)names.push(c.name)}
    const mk=n=>{if(!n)return root.clone();const o=root.getObjectByName(n);if(!o)throw new Error('no node '+n+' in '+root.children.map(c=>c.name));const g=new THREE.Group();const k=o.clone();k.position.set(0,0,0);g.add(k);return g};
    for(const p of (it.at||[{}]))add(mk(p.n||it.node),p);
  }
  for(const l of sh.lights||[]){const p=new THREE.PointLight(l.c||0xff9a45,l.i||30,l.d||20);p.position.set(...l.p);S.add(p)}
  if(sh.man){const m=new THREE.Mesh(new THREE.CapsuleGeometry(.24,1.32,4,10),new THREE.MeshStandardMaterial({color:0x5a2f22}));m.position.set(sh.man[0],sh.man[1]+.9,sh.man[2]);m.castShadow=true;S.add(m)}
  const cam=new THREE.PerspectiveCamera(sh.fov||45,W/H,.05,3000);cam.position.set(...sh.cam);cam.lookAt(T);
  R.render(S,cam);tris=R.info.render.triangles;
  S.traverse(o=>{if(o.isMesh)o.geometry.dispose()});
  return {tris,calls:R.info.render.calls,names}};
window.ready=true;
