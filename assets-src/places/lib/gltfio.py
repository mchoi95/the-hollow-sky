"""Tiny glTF reader / GLB writer in numpy. No Blender needed."""
import json, os, struct
import numpy as np
CT={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32}
NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}

class Gltf:
    def __init__(s,path):
        s.path=path; s.dir=os.path.dirname(path)
        if path.endswith('.glb'):
            b=open(path,'rb').read(); n=struct.unpack('<I',b[12:16])[0]
            s.j=json.loads(b[20:20+n]); o=20+n; m=struct.unpack('<I',b[o:o+4])[0]; s.bufs=[np.frombuffer(b[o+8:o+8+m],np.uint8)]
        else:
            s.j=json.load(open(path)); s.bufs=[np.memmap(os.path.join(s.dir,x['uri']),np.uint8,'r') for x in s.j['buffers']]
    def acc(s,i):
        a=s.j['accessors'][i]; bv=s.j['bufferViews'][a['bufferView']]
        t=CT[a['componentType']]; n=NC[a['type']]; o=bv.get('byteOffset',0)+a.get('byteOffset',0)
        st=bv.get('byteStride',0); sz=np.dtype(t).itemsize*n
        b=s.bufs[bv['buffer']]
        if st and st!=sz:
            r=np.lib.stride_tricks.as_strided(b[o:],(a['count'],sz),(st,1)).copy().view(t).reshape(-1,n)
        else: r=np.frombuffer(b[o:o+sz*a['count']],t).reshape(-1,n)
        if a.get('normalized'):
            r=r.astype(np.float32)/np.iinfo(t).max
        return r
    def prims(s,node):
        """yield dict(P,N,UV,F,mat) for a node name or index (local space, no node transform)"""
        nd=s.j['nodes'][node] if isinstance(node,int) else [n for n in s.j['nodes'] if n.get('name')==node][0]
        for p in s.j['meshes'][nd['mesh']]['primitives']:
            at=p['attributes']; m=s.j['materials'][p['material']]
            uv=s.acc(at['TEXCOORD_0']).astype(np.float32) if 'TEXCOORD_0' in at else None
            uv1=s.acc(at['TEXCOORD_1']).astype(np.float32) if 'TEXCOORD_1' in at else None
            pb=m.get('pbrMetallicRoughness',{}).get('baseColorTexture',{})
            if pb.get('texCoord')==1: uv=uv1
            tr=pb.get('extensions',{}).get('KHR_texture_transform')
            if uv is not None and tr: uv=uv*np.array(tr.get('scale',[1,1]),np.float32)+np.array(tr.get('offset',[0,0]),np.float32)
            yield dict(P=s.acc(at['POSITION']).astype(np.float32),N=s.acc(at['NORMAL']).astype(np.float32),UV=uv,
                       F=s.acc(p['indices']).reshape(-1,3).astype(np.int64),mat=m['name'],m=m)
    def image(s,texinfo):
        t=s.j['textures'][texinfo['index']]; src=t.get('source',t.get('extensions',{}).get('EXT_texture_webp',{}).get('source'))
        return os.path.join(s.dir,s.j['images'][src]['uri'])

def write_glb(path,meshes,materials,images=(),nodes=None,extras=None):
    """meshes: list of dict(name, prims=[dict(P,N,UV,C,F,mat,T?)]); materials: list of glTF material dicts;
    images: list of (name, bytes, mime). nodes optional list of node dicts (default one per mesh)."""
    j=dict(asset=dict(version='2.0',generator='hollow-sky kit'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=materials,accessors=[],bufferViews=[],buffers=[])
    blob=bytearray()
    def view(b,target=None):
        while len(blob)%4: blob.append(0)
        o=len(blob); blob.extend(b); v=dict(buffer=0,byteOffset=o,byteLength=len(b))
        if target: v['target']=target
        j['bufferViews'].append(v); return len(j['bufferViews'])-1
    def accs(a,ty,ct,target,norm=False,mm=False):
        d=dict(bufferView=view(a.tobytes(),target),componentType=ct,count=len(a),type=ty)
        if norm: d['normalized']=True
        if mm: d['min']=[float(x) for x in a.min(0)]; d['max']=[float(x) for x in a.max(0)]
        j['accessors'].append(d); return len(j['accessors'])-1
    for m in meshes:
        pr=[]
        for p in m['prims']:
            if len(p['F'])==0: continue
            at=dict(POSITION=accs(p['P'].astype('<f4'),'VEC3',5126,34962,mm=True),NORMAL=accs(p['N'].astype('<f4'),'VEC3',5126,34962))
            if p.get('UV') is not None: at['TEXCOORD_0']=accs(p['UV'].astype('<f4'),'VEC2',5126,34962)
            if p.get('C') is not None:
                c=np.clip(np.round(p['C']*255),0,255).astype(np.uint8)
                if c.shape[1]==3: c=np.concatenate([c,np.full((len(c),1),255,np.uint8)],1)
                at['COLOR_0']=accs(c,'VEC4',5121,34962,norm=True)
            F=p['F'].astype('<u4') if len(p['P'])>65535 else p['F'].astype('<u2')
            d=dict(attributes=at,indices=accs(F.reshape(-1),'SCALAR',5125 if F.dtype==np.dtype('<u4') else 5123,34963),material=p['mat'])
            pr.append(d)
        j['meshes'].append(dict(name=m['name'],primitives=pr))
    if images:
        j['images']=[];j['textures']=[]
        for n,b,mime in images:
            j['images'].append(dict(name=n,mimeType=mime,bufferView=view(b)))
            t=dict()
            if mime=='image/webp': t['extensions']={'EXT_texture_webp':{'source':len(j['images'])-1}}
            else: t['source']=len(j['images'])-1
            j['textures'].append(t)
        if any(i[2]=='image/webp' for i in images):
            j['extensionsUsed']=['EXT_texture_webp'];j['extensionsRequired']=['EXT_texture_webp']
    if nodes is None:
        nodes=[dict(name=m['name'],mesh=i) for i,m in enumerate(meshes)]; roots=list(range(len(nodes)))
    else: roots=[i for i,n in enumerate(nodes) if not any(i in q.get('children',[]) for q in nodes)]
    j['nodes']=nodes; j['scenes'][0]['nodes']=roots
    if extras: j['asset']['extras']=extras
    while len(blob)%4: blob.append(0)
    j['buffers']=[dict(byteLength=len(blob))]
    js=json.dumps(j,separators=(',',':')).encode()
    while len(js)%4: js+=b' '
    with open(path,'wb') as f:
        f.write(struct.pack('<4sII',b'glTF',2,12+8+len(js)+8+len(blob)));f.write(struct.pack('<I4s',len(js),b'JSON'));f.write(js)
        f.write(struct.pack('<I4s',len(blob),b'BIN\0'));f.write(bytes(blob))

def weld(P,N,UV,C,F,dp=1e-4,dn=2e-2,du=1e-3):
    """merge identical corners, drop degenerate tris"""
    k=np.concatenate([np.round(P/dp),np.round(N/dn),np.round(UV/du),np.round(C*127)],1).astype(np.int64)
    _,i,inv=np.unique(k,axis=0,return_index=True,return_inverse=True); inv=inv.reshape(-1)
    F=inv[F]; ok=(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2]); F=F[ok]
    P2=P[i]; a=np.linalg.norm(np.cross(P2[F[:,1]]-P2[F[:,0]],P2[F[:,2]]-P2[F[:,0]]),axis=1); F=F[a>1e-9]
    u,inv2=np.unique(F.reshape(-1),return_inverse=True)
    i=i[u]; return P[i],N[i],UV[i],C[i],inv2.reshape(-1,3)
