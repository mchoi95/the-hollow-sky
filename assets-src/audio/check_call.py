"""Runs every score without rendering sound and looks for the seven-note call in any part: it may appear whole only in callhome."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import engine, voices, numpy as np, importlib
REC=[]
def play(m,name,notes,*a,**k): REC.append((name,list(notes)))
def choir(m,p,notes,*a,**k): REC.append(("choir "+p,list(notes)))
nul=lambda *a,**k: None
engine.play=play; voices.choir=choir; engine.drum=nul
real_perc=engine.perc
class FM:
    def __init__(s,*a,**k): s.n=44100*100
    def put(s,*a,**k): pass
    def out(s,*a,**k): return np.zeros((10,2))
engine.Mix=FM
CALL=[3,2,2,3,2,2]
def scan(tag):
    hit=0;frag=0
    for nm,ns in REC:
        q=sorted([n for n in ns if n.m is not None],key=lambda n:(n.t,-n.m)); top=[]
        for n in q:
            if top and abs(top[-1].t-n.t)<.02: continue
            top.append(n)
        m=[n.m for n in top]; d=[b-a for a,b in zip(m,m[1:])]
        for i in range(len(d)-5):
            if [round(x) for x in d[i:i+6]]==CALL: hit+=1; print("   WHOLE CALL in",tag,nm,"beat",top[i].t,m[i:i+7])
        frag+=sum([round(x) for x in d[i:i+3]] in ([3,2,2],[-2,-2,-3]) for i in range(len(d)-2))
    print(f"{tag:22s} parts {len(REC):3d}  four-note cells {frag:3d}  whole call {hit}"); REC.clear()
for mod in ("score_flight","score_explore","score_combat","score_folk","score_stings","score_callhome"):
    M=importlib.import_module(mod); M.play=play; M.Mix=FM
    for n in ("drum",): setattr(M,n,nul)
    fs=[]
    if hasattr(M,"SETS"):
        for k,C in M.SETS.items():
            o=C(); fs+=[(f"{mod}.{k}.{f}",getattr(o,f)) for f in dir(o) if not f.startswith("_") and callable(getattr(o,f)) and f in ("base","lead","full","accomp","vox")]
    else: fs=[(f"{mod}.{f}",getattr(M,f)) for f in dir(M) if callable(getattr(M,f)) and getattr(getattr(M,f),"__module__","")==mod and not isinstance(getattr(M,f),type)]
    for t,f in fs:
        try: f()
        except Exception as e: err=repr(e)[:90]; 
        else: err=""
        if REC: scan(t+(" !"+err if err else ""))
        REC.clear()
