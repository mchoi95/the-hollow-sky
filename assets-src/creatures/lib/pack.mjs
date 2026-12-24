// quantise + meshopt a creature GLB:  node pack.mjs in.glb out.glb
import { createRequire } from 'module'; const rq = createRequire('/home/user/the-hollow-sky/package.json'); const imp = (n) => import(rq.resolve(n));
const { NodeIO } = await imp('@gltf-transform/core'), { ALL_EXTENSIONS } = await imp('@gltf-transform/extensions'), F = await imp('@gltf-transform/functions'), { MeshoptEncoder, MeshoptDecoder } = await imp('meshoptimizer'); import fs from 'fs';
await MeshoptEncoder.ready; await MeshoptDecoder.ready; const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder }); const d = await io.read(process.argv[2]);
await d.transform(F.dedup(), F.resample({ tolerance: 8e-5 }), F.prune({ keepLeaves: true, keepAttributes: true }), F.meshopt({ encoder: MeshoptEncoder, level: 'medium', quantizePosition: 14, quantizeNormal: 8, quantizeTexcoord: 14, quantizationVolume: 'scene' }));
await io.write(process.argv[3], d); console.log(process.argv[3].split('/').pop(), (fs.statSync(process.argv[3]).size / 1024).toFixed(0) + ' KB');
