// node pack.mjs in.glb out.glb ...   -> dedup, weld, vertex-cache order, quantise, EXT_meshopt_compression
// Positions stay float32 (meshopt exponential filter) ON PURPOSE: gltf-transform's position quantisation moves every mesh
// behind a node scale/offset, which silently breaks anybody who instances the geometry without the node matrix.
import {createRequire} from 'module';const W=process.env.ENVART||'/tmp/claude-0/s/517447042431/scratchpad/envart';const rq=createRequire(W+'/node/package.json');
const {NodeIO,Logger}=await import(rq.resolve('@gltf-transform/core'));const F=await import(rq.resolve('@gltf-transform/functions'));const {ALL_EXTENSIONS,EXTMeshoptCompression}=await import(rq.resolve('@gltf-transform/extensions'));const {MeshoptEncoder,MeshoptDecoder}=await import(rq.resolve('meshoptimizer'));
import fs from 'fs';await MeshoptEncoder.ready;await MeshoptDecoder.ready;
const io=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.encoder':MeshoptEncoder,'meshopt.decoder':MeshoptDecoder});
const a=process.argv.slice(2);let tot=0;for(let i=0;i<a.length;i+=2){const d=await io.read(a[i]);d.setLogger(new Logger(Logger.Verbosity.ERROR));
 await d.transform(F.dedup(),F.weld(),F.reorder({encoder:MeshoptEncoder,target:'size'}),F.quantize({pattern:/^(NORMAL|COLOR|TEXCOORD)(_\d+)?$/,quantizeNormal:8,quantizeTexcoord:14,quantizeColor:8}));
 d.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({method:EXTMeshoptCompression.EncoderMethod.FILTER});
 await io.write(a[i+1],d);const s=fs.statSync(a[i+1]).size/1024;tot+=s;console.log(a[i+1].split('/').pop(),s.toFixed(0)+' KB')}
console.log('packed',a.length/2,'files,',tot.toFixed(0),'KB')
