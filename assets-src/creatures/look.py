"""python look.py <creature> [body|head|strips|lod|feet ...]  -> sheets/<creature>_*.jpg and foot-contact numbers"""
import sys, json, subprocess, math, os, importlib, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); TMP = '/tmp/claude-0/s/517447042431/scratchpad/creatures'
def main():
    n = sys.argv[1]; what = sys.argv[2:] or ['body', 'head', 'strips', 'lod', 'feet']; I = json.load(open(TMP+f'/{n}_info.json')); V = I['view']; jobs = []; c, d = V['centre'], V['dist']; gr = V.get('grid', .5); sz = V.get('size', 1.); idle = V.get('clip', 'idle')
    if 'body' in what:
        t = lambda **k: dict(glb=n, clip=idle, t=.4, target=c, dist=d, size=sz, **k); jobs.append(dict(out=f'{H}/sheets/{n}_body.jpg', w=960, h=720, cols=2, tiles=[t(az=math.pi/2, el=.05), t(az=.72, el=.12), t(az=math.pi+.65, el=.16), t(az=.02, el=.06)]))
    if 'head' in what:
        hc, hd = V['head'], V['hdist']; t = lambda **k: dict(glb=n, clip=idle, t=.4, target=hc, dist=hd, size=sz, **k); jobs.append(dict(out=f'{H}/sheets/{n}_head.jpg', w=960, h=760, cols=2, tiles=[t(az=1.15, el=.05), t(az=.35, el=.08), dict(t(az=V.get('eaz', math.pi/2), el=V.get('eel', .02)), dist=V.get('edist', hd*.42), target=V['eye']), t(az=2.2, el=.25)]))
    if 'strips' in what:
        for k, q in I['clips'].items():
            if [w for w in what if w.startswith('=')] and '='+k not in what: continue
            N = 8; L = q['length']; tl = [dict(glb=n, clip=k, t=L*(i/N if q['loop'] else i/(N-1)), travel=q['speed'], target=V.get('strip', c), dist=V.get('sdist', d*1.12), az=math.pi/2, el=.03, size=sz, grid=gr, label=f'{k} {L*(i/N if q["loop"] else i/(N-1)):.2f}s') for i in range(N)]; jobs.append(dict(out=f'{H}/sheets/{n}_{k}.jpg', w=480, h=360, cols=4, tiles=tl))
    if 'lod' in what:
        m = len(I['triangles']); jobs.append(dict(out=f'{H}/sheets/{n}_lods.jpg', w=640, h=480, cols=m, tiles=[dict(glb=n, clip=idle, t=.4, lod=i, target=c, dist=d*f, az=.9, el=.1, size=sz, label=f'lod{i}  {I["triangles"][f"lod{i}"]} tris') for f in (1, 4) for i in range(m)]))
    fj = []
    if 'feet' in what:
        for k, q in I['clips'].items():
            if q['speed'] > 0: fj.append((k, q)); jobs.append(dict(out=TMP+f'/feet_{n}_{k}.json', feet=dict(name=n, clip=k, n=48, speed=q['speed'], scale=sz)))
    json.dump(jobs, open(TMP+f'/jobs_{n}.json', 'w')); r = subprocess.run(['node', H+'/preview/render.mjs', TMP+f'/jobs_{n}.json'], capture_output=True, text=True); print(r.stdout[-3000:], r.stderr[-1500:])
    for k, q in fj:
        F = json.load(open(TMP+f'/feet_{n}_{k}.json')); res = []; T = q['length']; 
        for ft in F[0]['r']:
            A = np.array([f['r'][ft] for f in F]); low = A[:, :, 1].min(1); on = low < .006*sz; vz = []; 
            for i in range(len(F)):
                j = (i+1) % len(F); dz = A[j]-A[i]; dz[:, 2] += q['speed']*T if j == 0 else 0
                if on[i] and on[j]: m = np.argmin(A[i][:, 1]+A[j][:, 1]); vz.append(np.linalg.norm(dz[m][[0, 2]]))
            res.append(f'{ft}: on ground {on.mean()*100:.0f}%  lowest {low.min()*1000:+.0f} mm  slip/stance {sum(vz)*1000:.0f} mm')
        print(k, '|', ' | '.join(res))
if __name__ == '__main__': main()
