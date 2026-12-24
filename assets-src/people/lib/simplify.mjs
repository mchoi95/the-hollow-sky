// stdin: json {n, P:[], T:[], A:[], na, w:[], lock:[], target, err, flags:[]} -> stdout json {T:[], err}
import { createRequire } from 'module'; import fs from 'fs';
const SP = process.env.PEOPLE_SCRATCH || '/tmp/claude-0/s/517447042431/scratchpad';
const m = await import(SP + '/web/node_modules/meshoptimizer/index.js'); const S = m.MeshoptSimplifier; await S.ready;
const d = JSON.parse(fs.readFileSync(0)); const T = new Uint32Array(d.T), P = new Float32Array(d.P);
let r; if (d.na) r = S.simplifyWithAttributes(T, P, 3, new Float32Array(d.A), d.na, d.w, d.lock ? new Uint8Array(d.lock) : null, d.target * 3, d.err ?? 1, d.flags || []); else r = S.simplify(T, P, 3, d.target * 3, d.err ?? 1, d.flags || []);
fs.writeFileSync(1, JSON.stringify({ T: Array.from(r[0]), err: r[1] }));
