// node shoot.cjs shots.json  -> renders each {out,...} through real three.js in Chromium (SwiftShader)
const http=require('http'),fs=require('fs'),path=require('path');const W=process.env.ENVART||'/tmp/claude-0/s/517447042431/scratchpad/envart';
const {chromium}=require('/opt/node-tools/node_modules/playwright'.replace('/opt/node-tools',process.env.NT||'/opt/node-tools'));
const ROOT=path.resolve(__dirname,'../../..');
(async()=>{
 require(W+'/node/node_modules/esbuild').buildSync({entryPoints:[__dirname+'/page.js'],bundle:true,format:'iife',outfile:W+'/work/page.bundle.js',nodePaths:[W+'/node/node_modules'],logLevel:'error'});
 const mt={'.js':'text/javascript','.json':'application/json','.webp':'image/webp','.glb':'model/gltf-binary','.png':'image/png'};
 const srv=http.createServer((q,r)=>{const u=decodeURIComponent(q.url.split('?')[0]);let f=u=='/'?null:u=='/b.js'?W+'/work/page.bundle.js':u.startsWith('/p/')?ROOT+'/public/assets/'+u.slice(3):u.startsWith('/w/')?W+'/'+u.slice(3):null;
  if(u=='/'){r.setHeader('content-type','text/html');return r.end('<body style="margin:0"><script src="/b.js"></script>')}
  if(!f||!fs.existsSync(f)){r.statusCode=404;return r.end()}r.setHeader('content-type',mt[path.extname(f)]||'application/octet-stream');r.end(fs.readFileSync(f))}).listen(0);
 const port=srv.address().port;const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const p=await b.newPage({viewport:{width:1600,height:1000}});p.on('console',m=>{const t=m.text();if(!/GPU stall|DevTools|deprecat/.test(t))console.log('[page]',t.slice(0,300))});p.on('pageerror',e=>console.log('[err]',e.message));
 await p.goto(`http://127.0.0.1:${port}/`);await p.waitForFunction('window.ready');
 const shots=JSON.parse(fs.readFileSync(process.argv[2]));
 for(const s of shots){const t=Date.now();try{const r=await p.evaluate(s=>window.shot(s),s);const d=await p.evaluate(()=>document.querySelector('canvas').toDataURL('image/jpeg',.92));fs.writeFileSync(s.out,Buffer.from(d.split(',')[1],'base64'));console.log(path.basename(s.out),JSON.stringify(r),Date.now()-t,'ms')}catch(e){console.log(s.out,'FAIL',e.message.slice(0,400))}}
 await b.close();srv.close()})();
