// node pack.mjs in.glb out.glb [clothTris] : simplify the clothes to budget, quantise, meshopt-compress. Names, sockets, extras and morph names survive.
import { createRequire } from 'module'; import fs from 'fs'; import path from 'path';
const SP = process.env.PEOPLE_SCRATCH || '/tmp/claude-0/s/517447042431/scratchpad'; const N = SP + '/web/node_modules/'; const rq = createRequire(N + 'x.js'); const im = (p) => import(rq.resolve(p));
const { NodeIO } = await im('@gltf-transform/core'); const X = await im('@gltf-transform/extensions'); const F = await im('@gltf-transform/functions'); const { MeshoptEncoder, MeshoptDecoder, MeshoptSimplifier } = await im('meshoptimizer'); await MeshoptEncoder.ready; await MeshoptDecoder.ready; await MeshoptSimplifier.ready;
const [, , inp, out, budget] = process.argv; const io = new NodeIO().registerExtensions(X.ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder });
const doc = await io.read(inp); const root = doc.getRoot(); const anim = root.listMeshes().length === 0;
function flat(a, n) { const o = new Float32Array(a.getCount() * n), e = []; for (let i = 0; i < a.getCount(); i++) { a.getElement(i, e); for (let k = 0; k < n; k++) o[i * n + k] = e[k]; } return o; }
function simplify(prim, target) {
  const P = flat(prim.getAttribute('POSITION'), 3), Nn = flat(prim.getAttribute('NORMAL'), 3), U = flat(prim.getAttribute('TEXCOORD_0'), 2), n = P.length / 3; const J = prim.getAttribute('JOINTS_0'), W = prim.getAttribute('WEIGHTS_0'); const A = new Float32Array(n * 5); for (let i = 0; i < n; i++) { A.set([Nn[i * 3], Nn[i * 3 + 1], Nn[i * 3 + 2], U[i * 2], U[i * 2 + 1]], i * 5); }
  const idx = new Uint32Array(prim.getIndices().getArray()); if (idx.length / 3 <= target) return; const [r] = MeshoptSimplifier.simplifyWithAttributes(idx, P, 3, A, 5, [.35, .35, .35, 1.2, 1.2], null, target * 3, .02, []); prim.getIndices().setArray(n < 65535 ? new Uint16Array(r) : r);
}
if (!anim) {
  const cl = root.listMeshes().filter((m) => /^cloth/.test(m.getName()) && !/_lod1/.test(m.getName())); const tot = cl.reduce((s, m) => s + m.listPrimitives()[0].getIndices().getCount() / 3, 0);
  if (budget) for (const m of cl) { const p = m.listPrimitives()[0]; simplify(p, Math.round(p.getIndices().getCount() / 3 * Math.min(1, budget / tot))); }
  for (const m of root.listMeshes()) if (m.getName() === 'facehair') for (const t of m.listPrimitives()[0].listTargets()) t.setAttribute('NORMAL', null);
  for (const m of root.listMeshes()) for (const p of m.listPrimitives()) { F.compactPrimitive ? F.compactPrimitive(p) : 0; }
}
await doc.transform(F.prune({ keepLeaves: true, keepAttributes: true, keepExtras: true }), F.reorder({ encoder: MeshoptEncoder, target: 'size' }));
const Q = { quantizationVolume: 'scene', quantizePosition: 16, quantizeTexcoord: 13, quantizeColor: 8, quantizeWeight: 8, quantizeGeneric: 12 };
if (!anim) await doc.transform(F.quantize({ ...Q, pattern: /^(?!NORMAL)/, patternTargets: /./, quantizeNormal: 8 }), F.quantize({ ...Q, pattern: /^NORMAL$/, patternTargets: /^$/, quantizeNormal: 10 })); // face normals keep 10 bits, face-shape normals 8
doc.createExtension(X.EXTMeshoptCompression).setRequired(true).setEncoderOptions({ method: X.EXTMeshoptCompression.EncoderMethod.QUANTIZE });
await io.write(out, doc);
const d2 = await io.read(out); const r = d2.getRoot(); const tris = {}; for (const m of r.listMeshes()) tris[m.getName()] = m.listPrimitives().reduce((s, p) => s + p.getIndices().getCount() / 3, 0);
console.log(JSON.stringify({ out: path.basename(out), bytes: fs.statSync(out).size, tris, total: Object.values(tris).reduce((a, b) => a + b, 0), materials: r.listMaterials().map((m) => m.getName()), textures: r.listTextures().map((t) => [t.getName(), t.getImage().byteLength, ...(t.getSize() || [])]) }));
