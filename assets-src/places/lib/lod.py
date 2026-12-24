import numpy as np, meshoptimizer as mo, ctypes
from meshoptimizer import simplifier as _s
_f=_s.lib.meshopt_simplifyWithAttributes; _z=ctypes.c_size_t; _u=ctypes.POINTER(ctypes.c_uint); _p=ctypes.POINTER(ctypes.c_float)
_f.argtypes=[_u,_u,_z,_p,_z,_z,_p,_z,_p,_z,ctypes.POINTER(ctypes.c_ubyte),_z,ctypes.c_float,ctypes.c_uint,_p]; _f.restype=_z
def simplify(m,target,err=1.0,wn=.4,wuv=.6,lock_border=False):
    P=np.ascontiguousarray(m['P'],np.float32);F=np.ascontiguousarray(m['F'],np.uint32).reshape(-1)
    S=np.ptp(P,axis=0).max(); A=np.concatenate([m['N']*1.0,m['UV']*1.0],1).astype(np.float32); W=np.array([wn]*3+[wuv]*2,np.float32); out=np.zeros(len(F),np.uint32)
    n=mo.simplify_with_attributes(out,F,P,np.ascontiguousarray(A),W,target_index_count=target*3,target_error=err,options=1 if lock_border else 0)
    f=out[:n].reshape(-1,3).astype(np.int64); u,i=np.unique(f,return_inverse=True); r={k:m[k][u] for k in ('P','N','UV','C')}; r['F']=i.reshape(-1,3)
    for k in m:
        if k not in r: r[k]=m[k]
    return r
def merge(ms):
    o=0;out={k:[] for k in ('P','N','UV','C','F')}
    for m in ms:
        for k in ('P','N','UV','C'): out[k].append(np.asarray(m[k],float))
        out['F'].append(np.asarray(m['F'])+o); o+=len(m['P'])
    r={k:np.concatenate(v) for k,v in out.items()}
    return r
def place(m,yaw=0,s=1,t=(0,0,0),tilt=0,roll=0):
    c,q=np.cos(yaw),np.sin(yaw);R=np.array([[c,0,-q],[0,1,0],[q,0,c]]); c,q=np.cos(tilt),np.sin(tilt);R=R@np.array([[1,0,0],[0,c,-q],[0,q,c]]); c,q=np.cos(roll),np.sin(roll);R=R@np.array([[c,-q,0],[q,c,0],[0,0,1]])
    s=np.array(s) if np.ndim(s) else np.array([s,s,s],float); N=(m['N']/s)@R.T; N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9
    r=dict(m); r['P']=(m['P']*s)@R.T+np.array(t); r['N']=N; return r
