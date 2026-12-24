import * as T from 'three';
const v = new T.Vector3();
/** unpack a loaded mesh into plain metres, in the space of its scene */
export function bakeGeo(mesh, keepNode = false) {
  mesh.updateWorldMatrix(true, false); const g = mesh.geometry, o = new T.BufferGeometry(), M = keepNode ? new T.Matrix4() : mesh.matrixWorld, N = new T.Matrix3().getNormalMatrix(M); const p = g.getAttribute('position'), n = p.count, P = new Float32Array(n * 3); for (let i = 0; i < n; i++) { v.fromBufferAttribute(p, i).applyMatrix4(M).toArray(P, i * 3); } o.setAttribute('position', new T.BufferAttribute(P, 3));
  const nn = g.getAttribute('normal'); if (nn) { const A = new Int8Array(n * 4); for (let i = 0; i < n; i++) { v.fromBufferAttribute(nn, i).applyMatrix3(N).normalize(); A[i * 4] = v.x * 127; A[i * 4 + 1] = v.y * 127; A[i * 4 + 2] = v.z * 127; } const ib = new T.InterleavedBuffer(A, 4); o.setAttribute('normal', new T.InterleavedBufferAttribute(ib, 3, 0, true)); }
  const uv = g.getAttribute('uv'); if (uv) { const U = new Float32Array(n * 2); for (let i = 0; i < n; i++) { U[i * 2] = uv.getX(i); U[i * 2 + 1] = uv.getY(i); } o.setAttribute('uv', new T.BufferAttribute(U, 2)); }
  const c = g.getAttribute('color'); if (c) { const C = new Uint8Array(n * 4); for (let i = 0; i < n; i++) { C[i * 4] = c.getX(i) * 255; C[i * 4 + 1] = c.getY(i) * 255; C[i * 4 + 2] = c.getZ(i) * 255; C[i * 4 + 3] = c.itemSize > 3 ? c.getW(i) * 255 : 255; } o.setAttribute('aCol', new T.BufferAttribute(C, 4, true)); }
  if (g.index) o.setIndex(new T.BufferAttribute(n > 65535 ? new Uint32Array(g.index.array) : new Uint16Array(g.index.array), 1)); o.computeBoundingSphere(); o.computeBoundingBox(); return o;
}
export const inst = (g) => { const o = new T.InstancedBufferGeometry(); for (const k in g.attributes) o.setAttribute(k, g.attributes[k]); o.setIndex(g.index); o.boundingSphere = new T.Sphere(new T.Vector3(), 1e6); return o; };
