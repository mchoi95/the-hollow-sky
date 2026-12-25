// Standalone preview of the shipped GLBs with Standard/Physical-type shading, plus a small skin/eye patch.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { HDRLoader } from 'three/addons/loaders/HDRLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';

const loader = new GLTFLoader(); loader.setMeshoptDecoder(MeshoptDecoder);
let renderer, scene, camera, key, rim, fill, env = {}, cache = {}, cur = null, floor;

export async function init(o = {}) {
  renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true, canvas: document.getElementById('c') });
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap;
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = o.exposure || 1.0;
  scene = new THREE.Scene(); camera = new THREE.PerspectiveCamera(30, 1, .02, 100);
  key = new THREE.DirectionalLight(0xfff0dd, 2.2); key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.bias = -0.0003; key.shadow.normalBias = 0.002; key.shadow.radius = 5;
  rim = new THREE.DirectionalLight(0xbcd2ff, 1.4); fill = new THREE.DirectionalLight(0xbfd0e8, .25);
  scene.add(key, key.target, rim, rim.target, fill, fill.target);
  floor = new THREE.Mesh(new THREE.CircleGeometry(4, 40).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ color: 0x4a4c4e, roughness: 1 })); floor.receiveShadow = true; scene.add(floor);
  const pm = new THREE.PMREMGenerator(renderer);
  for (const h of o.hdrs || ['kloofendal_overcast_puresky']) { const t = await new HDRLoader().loadAsync('hdr/' + h + '.hdr'); t.mapping = THREE.EquirectangularReflectionMapping; env[h] = pm.fromEquirectangular(t).texture; t.dispose(); }
  scene.background = new THREE.Color(0x5b636b);
}

function patchSkin(m) {
  m.onBeforeCompile = s => {
    s.fragmentShader = s.fragmentShader.replace('#include <lights_physical_pars_fragment>', THREE.ShaderChunk.lights_physical_pars_fragment.replace(
      'vec3 irradiance = dotNL * directLight.color;',
      `vec3 w3 = vec3(0.42,0.20,0.13); float ndl = dot(geometryNormal, directLight.direction);
       vec3 wr = clamp((vec3(ndl)+w3)/(1.0+w3),0.0,1.0); wr = wr*wr*(1.0+w3*0.6);
       vec3 irradiance = dotNL * directLight.color; vec3 irrS = wr * directLight.color;`).replace(
      'reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseContribution );', 'reflectedLight.directDiffuse += irrS * BRDF_Lambert( material.diffuseContribution );').replace(
      'reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );', 'reflectedLight.directDiffuse += irrS * BRDF_Lambert( material.diffuseColor );'));
  };
}

function setup(g) {
  g.scene.traverse(o => {
    if (!o.isMesh) return; o.frustumCulled = false; o.castShadow = true; o.receiveShadow = true;
    const m = o.material; const n = (o.name + ' ' + (m.name || '')).toLowerCase();
    if (m.map) m.map.anisotropy = 8;
    if (m.vertexColors) m.vertexColors = true;
    if (/head|skin/.test(n)) { patchSkin(m); }
    if (/eyes/.test(n)) { m.envMapIntensity = .8; o.castShadow = false; }
    if (/cornea/.test(n)) { const c = new THREE.MeshPhysicalMaterial({ color: 0, roughness: .03, transparent: true, opacity: 1, blending: THREE.AdditiveBlending, depthWrite: false, specularIntensity: 1, ior: 1.4 }); o.material = c; o.castShadow = false; o.receiveShadow = false; o.renderOrder = 5; }
    if (/hair|fur|lash|cards/.test(n) && m.alphaTest === 0 || m.transparent) { m.alphaTest = .35; m.transparent = false; m.side = THREE.DoubleSide; }
    if (m.alphaTest > 0) m.alphaToCoverage = true;
  });
}

export async function load(url) {
  if (!cache[url]) { const g = await loader.loadAsync(url); setup(g); g.mixer = new THREE.AnimationMixer(g.scene); g.names = ''; g.scene.traverse(o => { g.names += ' ' + o.name; o.userData.rest = [o.position.clone(), o.quaternion.clone(), o.scale.clone()]; }); cache[url] = g; }
  return cache[url];
}
const anims = {};
export async function shot(s) {
  renderer.setSize(s.w || 800, s.h || 800, false); camera.aspect = (s.w || 800) / (s.h || 800);
  if (cur) scene.remove(...cur);
  cur = [];
  const list = s.items || [s];
  for (const it of list) {
    const g = await load(it.glb); const r = g.scene; r.position.set(...(it.at || [0, 0, 0])); r.rotation.set(0, it.yaw || 0, 0); scene.add(r); cur.push(r);
    r.traverse(o => {
      if (o.isMesh && o.morphTargetInfluences) { o.morphTargetInfluences.fill(0); for (const k in it.morphs || {}) { const i = o.morphTargetDictionary[k]; if (i !== undefined) o.morphTargetInfluences[i] = it.morphs[k]; } }
      if (o.isMesh) { o.visible = !(it.hide || []).some(h => (o.name + o.material.name).includes(h)); if (/_lod1/.test(o.name) !== !!it.lod && /_lod1/.test(g.names || '')) o.visible = false; if (it.only) o.visible = it.only.some(h => (o.name + o.material.name).includes(h));
        if (it.clay) { o.userData.m0 = o.userData.m0 || o.material; const c = new THREE.MeshStandardMaterial({ color: 0x9a948c, roughness: .6, side: 2, vertexColors: false }); if (it.clay === 2) { c.normalMap = o.userData.m0.normalMap; } if (it.clay === 3) { c.wireframe = true } o.material = c; } else if (o.userData.m0) o.material = o.userData.m0; }
      if (o !== r && o.userData.rest) { o.position.copy(o.userData.rest[0]); o.quaternion.copy(o.userData.rest[1]); o.scale.copy(o.userData.rest[2]); }
    });
    r.traverse(o => { if (o.userData.held) o.userData.gone = 1; }); for (const o of [...(g.held || [])]) o.removeFromParent(); g.held = [];
    for (const k in it.hold || {}) { const h = await load(it.hold[k]); const m = h.scene.clone(true); r.getObjectByName(k.split('#')[0]).add(m); g.held.push(m); } // things in the hands
    if (it.clip) {
      const A = await load(it.anims || 'anims.glb'); const c = A.animations.find(a => a.name === it.clip); if (!c) throw new Error('no clip ' + it.clip);
      g.mixer.stopAllAction(); const a = g.mixer.clipAction(c); a.reset().play(); g.mixer.setTime((it.t || 0) * (it.norm ? c.duration : 1));
    } else g.mixer.stopAllAction();
    if (it.look) for (const e of ['eye_l', 'eye_r']) { const b = r.getObjectByName(e); if (b) { b.rotation.set(-it.look[1], it.look[0], 0); } }
    if (it.bones) for (const k in it.bones) { const b = r.getObjectByName(k); b.rotation.x += it.bones[k][0]; b.rotation.y += it.bones[k][1]; b.rotation.z += it.bones[k][2]; }
  }
  const T = new THREE.Vector3(...s.target), P = new THREE.Vector3(...s.pos); camera.fov = s.fov || 24; camera.position.copy(P); camera.lookAt(T); camera.updateProjectionMatrix();
  const e = s.env || Object.keys(env)[0]; scene.environment = env[e]; scene.environmentIntensity = s.envI ?? .55;
  const kd = new THREE.Vector3(...(s.key || [.7, .75, 1])).normalize(); key.position.copy(T).addScaledVector(kd, 6); key.target.position.copy(T); key.intensity = s.keyI ?? 2.4;
  rim.position.copy(T).add(new THREE.Vector3(...(s.rim || [-1.5, 1.2, -2]))); rim.target.position.copy(T); rim.intensity = s.rimI ?? 1.6; fill.position.copy(T).add(new THREE.Vector3(-2, .2, 2)); fill.target.position.copy(T);
  const e2 = s.shadow || Math.max(.35, P.distanceTo(T) * Math.tan(camera.fov * Math.PI / 360) * 1.6); const sc = key.shadow.camera; sc.left = sc.bottom = -e2; sc.right = sc.top = e2; sc.near = 1; sc.far = 12; sc.updateProjectionMatrix();
  renderer.toneMappingExposure = s.exposure || 1.0; floor.visible = s.floor !== false; scene.background = new THREE.Color(s.bg || '#5b636b');
  renderer.render(scene, camera); renderer.render(scene, camera);
  return true;
}
export function clearCache() { cache = {}; }
window.V = { init, shot, load, clearCache, THREE };

// ---- interactive mode (open preview/index.html through any static server) ----
window.interactive = async function (base) {
  const man = await (await fetch(base + 'manifest.json')).json(); await init({});
  const { OrbitControls } = await import('three/addons/controls/OrbitControls.js');
  const ui = document.getElementById('ui'); const ctl = new OrbitControls(camera, renderer.domElement); ctl.target.set(0, 1.6, 0); camera.position.set(.25, 1.65, .9);
  let who = Object.keys(man.characters)[0], clip = 'idle', morphs = {}, t0 = performance.now();
  const sel = (opts, cb) => { const s = document.createElement('select'); for (const o of opts) s.add(new Option(o)); s.onchange = () => cb(s.value); ui.append(s); return s; };
  sel(Object.keys(man.characters), v => { who = v; morphs = { ...(man.characters[v].restExpression || {}) }; }); sel(Object.keys(man.clips), v => { clip = v; t0 = performance.now(); });
  for (const m of man.morphs) { const l = document.createElement('label'); l.textContent = m; const r = Object.assign(document.createElement('input'), { type: 'range', min: 0, max: 1, step: .01, value: 0 }); r.oninput = () => morphs[m] = +r.value; l.append(r); ui.append(l); }
  morphs = { ...(man.characters[who].restExpression || {}) };
  const loop = async () => { const d = man.clips[clip].duration; const p = camera.position.toArray(), t = ctl.target.toArray(); await shot({ w: innerWidth, h: innerHeight, glb: base + man.characters[who].file, anims: base + 'anims.glb', clip, t: ((performance.now() - t0) / 1000) % d, morphs, pos: p, target: t, fov: 30 }); ctl.update(); requestAnimationFrame(loop); }; loop();
};
