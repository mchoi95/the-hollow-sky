import esbuild from 'esbuild'; import fs from 'fs'; import http from 'http'; import path from 'path';
const serve = process.argv.includes('--serve'); fs.mkdirSync('dist', { recursive: true });
const ver = process.env.VER || Date.now().toString(36);
await esbuild.build({ entryPoints: ['src/main.js'], bundle: true, minify: !process.argv.includes('--dev'), format: 'esm', target: ['safari16'], outfile: 'dist/game.js', define: { VERSION: JSON.stringify(ver) }, logLevel: 'warning', legalComments: 'none', loader: { '.glsl': 'text' } });
for (const f of fs.readdirSync('public')) if (f !== 'assets') fs.cpSync('public/' + f, 'dist/' + f, { recursive: true });
fs.writeFileSync('dist/index.html', fs.readFileSync('public/index.html', 'utf8').replaceAll('__V__', ver));
fs.rmSync('dist/assets', { recursive: true, force: true });
if (serve || process.argv.includes('--dev')) fs.symlinkSync(path.resolve('public/assets'), 'dist/assets'); else fs.cpSync('public/assets', 'dist/assets', { recursive: true });
console.log('built', (fs.statSync('dist/game.js').size / 1024 | 0) + ' KB');
