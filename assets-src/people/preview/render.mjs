// node render.mjs shots.json   (shots: [{out, glb, w,h,pos,target,fov,morphs,clip,t,look,...}])
import http from 'http'; import fs from 'fs'; import path from 'path'; import { createRequire } from 'module';
const require = createRequire('/opt/node22/lib/node_modules/playwright/'); const { chromium } = require('playwright');
const HERE = path.dirname(new URL(import.meta.url).pathname), SP = process.env.PEOPLE_SCRATCH || '/tmp/claude-0/s/517447042431/scratchpad', WEB = SP + '/web';
const { build } = createRequire(WEB + '/')('esbuild');
await build({ entryPoints: [HERE + '/viewer.js'], bundle: true, outfile: WEB + '/viewer.bundle.js', format: 'iife', nodePaths: [WEB + '/node_modules'], logLevel: 'error' });
const roots = [WEB, HERE, '/home/user/the-hollow-sky/public/assets/people', SP + '/pw'];
const srv = http.createServer((q, r) => { const u = decodeURIComponent(q.url.split('?')[0]); let f = u.startsWith('/abs/') ? u.slice(4) : null; if (!f) for (const d of roots) if (fs.existsSync(d + u) && fs.statSync(d + u).isFile()) { f = d + u; break; } if (!f || !fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': f.endsWith('.html') ? 'text/html' : f.endsWith('.js') ? 'text/javascript' : 'application/octet-stream' }); fs.createReadStream(f).pipe(r); }).listen(0);
const port = srv.address().port; const shots = JSON.parse(fs.readFileSync(process.argv[2]));
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const p = await b.newPage(); p.on('console', m => { if (['error', 'warning'].includes(m.type()) && !/GPU stall|swiftshader/i.test(m.text())) console.log('[page]', m.text().slice(0, 400)); }); p.on('pageerror', e => console.log('[err]', e.message));
await p.goto(`http://localhost:${port}/index.html?auto`); await p.evaluate(h => V.init({ hdrs: h }), [...new Set(shots.map(s => s.env || 'kloofendal_overcast_puresky'))]);
for (const s of shots) { try { const d = await p.evaluate(async s => { await V.shot(s); return document.getElementById('c').toDataURL('image/png'); }, s); fs.writeFileSync(s.out, Buffer.from(d.split(',')[1], 'base64')); } catch (e) { console.log('FAIL', s.out, e.message.slice(0, 500)); } }
await b.close(); srv.close();
