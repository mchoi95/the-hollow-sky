"""Minimal GLB reader / writer."""
import json, struct, numpy as np
CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}
def read_glb(p):
    d = open(p, 'rb').read(); l = struct.unpack('<I', d[12:16])[0]; j = json.loads(d[20:20 + l]); return j, d[20 + l + 8:]
def acc(j, b, i):
    a = j['accessors'][i]; bv = j['bufferViews'][a['bufferView']]; dt = np.dtype(CT[a['componentType']]); n = NC[a['type']]
    o = bv.get('byteOffset', 0) + a.get('byteOffset', 0); st = bv.get('byteStride', 0)
    if st and st != dt.itemsize * n:
        r = np.lib.stride_tricks.as_strided(np.frombuffer(b, np.uint8, count=st * a['count'] - st + dt.itemsize * n, offset=o), (a['count'], dt.itemsize * n), (st, 1)).copy().view(dt).reshape(a['count'], n)
    else: r = np.frombuffer(b, dt, a['count'] * n, o).reshape(a['count'], n)
    if a.get('normalized'): r = np.maximum(r.astype(np.float32) / np.iinfo(dt).max, -1)
    return r

class GLB:
    def __init__(self, gen='The Hollow Sky people pipeline'):
        self.j = dict(asset=dict(version='2.0', generator=gen), scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], accessors=[], bufferViews=[], materials=[], textures=[], images=[], samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)], skins=[], animations=[])
        self.b = bytearray()
    def view(self, data, target=None):
        while len(self.b) % 4: self.b.append(0)
        v = dict(buffer=0, byteOffset=len(self.b), byteLength=len(data))
        if target: v['target'] = target
        self.b += data; self.j['bufferViews'].append(v); return len(self.j['bufferViews']) - 1
    def acc(self, arr, typ, target=None, normalized=False, minmax=False):
        arr = np.ascontiguousarray(arr); ct = {np.dtype(v): k for k, v in CT.items()}[arr.dtype]
        a = dict(bufferView=self.view(arr.tobytes(), target), componentType=ct, count=len(arr), type=typ)
        if normalized: a['normalized'] = True
        if minmax: r = arr.reshape(len(arr), -1); a['min'] = [float(x) for x in r.min(0)]; a['max'] = [float(x) for x in r.max(0)]
        self.j['accessors'].append(a); return len(self.j['accessors']) - 1
    def image(self, data, mime='image/webp', name=None):
        self.j['images'].append(dict(bufferView=self.view(data), mimeType=mime, name=name or 'img')); i = len(self.j['images']) - 1
        if mime == 'image/webp':
            self.j['textures'].append(dict(sampler=0, extensions=dict(EXT_texture_webp=dict(source=i))))
            for k in ('extensionsUsed', 'extensionsRequired'):
                e = self.j.setdefault(k, [])
                if 'EXT_texture_webp' not in e: e.append('EXT_texture_webp')
        else: self.j['textures'].append(dict(sampler=0, source=i))
        return len(self.j['textures']) - 1
    def node(self, **k): self.j['nodes'].append(k); return len(self.j['nodes']) - 1
    def save(self, p):
        j = {k: v for k, v in self.j.items() if not (isinstance(v, list) and not v)}
        while len(self.b) % 4: self.b.append(0)
        j['buffers'] = [dict(byteLength=len(self.b))]
        s = json.dumps(j, separators=(',', ':')).encode(); s += b' ' * (-len(s) % 4)
        with open(p, 'wb') as f:
            f.write(struct.pack('<4sII', b'glTF', 2, 12 + 8 + len(s) + 8 + len(self.b))); f.write(struct.pack('<I4s', len(s), b'JSON')); f.write(s); f.write(struct.pack('<I4s', len(self.b), b'BIN\0')); f.write(self.b)
