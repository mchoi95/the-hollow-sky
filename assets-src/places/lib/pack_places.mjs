// node pack_places.mjs in.glb out.glb   Small packer for texture-less building GLBs.
// One shared, meshopt-compressed buffer view per attribute; float32 positions and UVs rounded by the exponential filter
// (about 2 mm and 1/1000 tile) so node transforms stay identity and materials keep their names.
import {createRequire} from 'module';import fs from 'fs';const W=process.env.ENVART||'/tmp/claude-0/s/517447042431/scratchpad/envart';const rq=createRequire(W+'/node/package.json');
const {MeshoptEncoder:E}=await import(rq.resolve('meshoptimizer'));await E.ready;
const [,,inp,out]=process.argv;const b=fs.readFileSync(inp);const n=b.readUInt32LE(12);const j=JSON.parse(b.subarray(20,20+n));const bin=b.subarray(20+n+8);
const TA={5120:Int8Array,5121:Uint8Array,5123:Uint16Array,5125:Uint32Array,5126:Float32Array},NC={SCALAR:1,VEC2:2,VEC3:3,VEC4:4};
const acc=i=>{const a=j.accessors[i],v=j.bufferViews[a.bufferView];const T=TA[a.componentType],l=a.count*NC[a.type];const o=(v.byteOffset||0)+(a.byteOffset||0);return new T(bin.buffer.slice(bin.byteOffset+o,bin.byteOffset+o+l*T.BYTES_PER_ELEMENT))};
const S={POSITION:{l:[],c:0,k:3},NORMAL:{l:[],c:0,k:4},TEXCOORD_0:{l:[],c:0,k:2},COLOR_0:{l:[],c:0,k:4}};const I16=[],I32=[];let c16=0,c32=0;const A=[];const has=j.meshes.flatMap(m=>m.primitives);
for(const p of has){const idx=new Uint32Array(acc(p.indices));const [remap,uq]=E.reorderMesh(idx,true,true);  // idx is rewritten in place
  const at={};for(const k in p.attributes){const src=acc(p.attributes[k]),m=src.length/(j.accessors[p.attributes[k]].count),q=S[k];const dst=new (k=='COLOR_0'?Uint8Array:Float32Array)(uq*(k=='NORMAL'?4:m));const st=k=='NORMAL'?4:m;for(let i=0;i<remap.length;i++){const r=remap[i];if(r==0xffffffff)continue;for(let c=0;c<m;c++)dst[r*st+c]=src[i*m+c]}
    const a={bufferView:k,byteOffset:q.c,componentType:k=='COLOR_0'?5121:k=='NORMAL'?5120:5126,count:uq,type:{POSITION:'VEC3',NORMAL:'VEC3',TEXCOORD_0:'VEC2',COLOR_0:'VEC4'}[k]};if(k=='COLOR_0'||k=='NORMAL')a.normalized=true;if(k=='POSITION'){a.min=[1e9,1e9,1e9];a.max=[-1e9,-1e9,-1e9];for(let i=0;i<uq;i++)for(let c=0;c<3;c++){a.min[c]=Math.min(a.min[c],dst[i*3+c]);a.max[c]=Math.max(a.max[c],dst[i*3+c])}a.min=a.min.map(x=>+(x-.004).toFixed(3));a.max=a.max.map(x=>+(x+.004).toFixed(3))}
    q.l.push(dst);q.c+=uq*{POSITION:12,NORMAL:4,TEXCOORD_0:8,COLOR_0:4}[k];A.push(a);at[k]=A.length-1}
  p.attributes=at;const big=uq>65535;const a={bufferView:big?'I32':'I16',byteOffset:big?c32:c16,componentType:big?5125:5123,count:idx.length,type:'SCALAR'};if(big){I32.push(idx);c32+=idx.length*4}else{I16.push(new Uint16Array(idx));c16+=idx.length*2}A.push(a);p.indices=A.length-1}
const cat=(l,T)=>{let n=0;for(const x of l)n+=x.length;const o=new T(n);n=0;for(const x of l){o.set(x,n);n+=x.length}return o};
const views=[],blobs=[];let off=0;let fb=0;const id={};const add=(name,buf,count,stride,mode,filter,target)=>{while(off%4){blobs.push(Buffer.from([0]));off++}id[name]=views.length;views.push({buffer:1,byteOffset:fb,byteLength:count*stride,...(mode=='ATTRIBUTES'?{byteStride:stride}:{}),target,extensions:{EXT_meshopt_compression:{buffer:0,byteOffset:off,byteLength:buf.length,mode,byteStride:stride,count,...(filter?{filter}:{})}}});fb+=count*stride;while(fb%4)fb++;blobs.push(Buffer.from(buf));off+=buf.length;console.log(' ',name,count,buf.length)};
const bits=(a,step)=>{let m=0;for(const x of a)m=Math.max(m,Math.abs(x));return Math.min(20,Math.ceil(Math.log2(m/step))+1)};
{const P=cat(S.POSITION.l,Float32Array),n=P.length/3;const f=E.encodeFilterExp(P,n,12,bits(P,.003),'SharedComponent');add('POSITION',E.encodeVertexBuffer(f,n,12),n,12,'ATTRIBUTES','EXPONENTIAL',34962)}
{const N=cat(S.NORMAL.l,Float32Array),n=N.length/4;const f=E.encodeFilterOct(N,n,4,7);add('NORMAL',E.encodeVertexBuffer(f,n,4),n,4,'ATTRIBUTES','OCTAHEDRAL',34962)}
{const U=cat(S.TEXCOORD_0.l,Float32Array),n=U.length/2;const f=E.encodeFilterExp(U,n,8,bits(U,1/640),'SharedComponent');add('TEXCOORD_0',E.encodeVertexBuffer(f,n,8),n,8,'ATTRIBUTES','EXPONENTIAL',34962)}
{const C=cat(S.COLOR_0.l,Uint8Array),n=C.length/4;for(let i=0;i<C.length;i++)C[i]=C[i]==255?255:C[i]&0xF8;add('COLOR_0',E.encodeVertexBuffer(C,n,4),n,4,'ATTRIBUTES',null,34962)}
if(I16.length){const x=cat(I16,Uint16Array);add('I16',E.encodeIndexBuffer(new Uint8Array(x.buffer),x.length,2),x.length,2,'TRIANGLES',null,34963)}
if(I32.length){const x=cat(I32,Uint32Array);add('I32',E.encodeIndexBuffer(new Uint8Array(x.buffer),x.length,4),x.length,4,'TRIANGLES',null,34963)}
for(const a of A)a.bufferView=id[a.bufferView];while(off%4){blobs.push(Buffer.from([0]));off++}
for(const a of A)if(a.min){a.min=a.min.map(v=>Math.floor(v*100)/100);a.max=a.max.map(v=>Math.ceil(v*100)/100)}
j.accessors=A;j.bufferViews=views;j.buffers=[{byteLength:off},{byteLength:fb,extensions:{EXT_meshopt_compression:{fallback:true}}}];j.extensionsUsed=['EXT_meshopt_compression','KHR_mesh_quantization'];j.extensionsRequired=[...j.extensionsUsed];
let js=Buffer.from(JSON.stringify(j));while(js.length%4)js=Buffer.concat([js,Buffer.from(' ')]);const h=Buffer.alloc(20);h.write('glTF',0);h.writeUInt32LE(2,4);h.writeUInt32LE(28+js.length+off,8);h.writeUInt32LE(js.length,12);h.write('JSON',16);const h2=Buffer.alloc(8);h2.writeUInt32LE(off,0);h2.write('BIN\0',4);
fs.writeFileSync(out,Buffer.concat([h,js,h2,...blobs]));console.log(out.split('/').pop(),'json',js.length,'total',Math.round((28+js.length+off)/1024)+' KB');
