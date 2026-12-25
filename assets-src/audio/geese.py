"""Geese, made from nothing: a reedy source that breaks upward, through a long nose. Usage: geese.py <public/assets/audio folder>. Adds life_goose_1..3 to the manifest."""
import sys, json, subprocess, os, numpy as np
from scipy.signal import lfilter, butter, sosfilt
SR = 44100; OUT = sys.argv[1]; rng = np.random.default_rng(11)
def res(x, f, bw):
    r = np.exp(-np.pi * bw / SR); return lfilter([1 - r], [1, -2 * r * np.cos(2 * np.pi * f / SR), r * r], x)
def honk(f0=330, brk=1.42, d=.30, at=.32, nose=1.0, rough=.12):
    """one bird, one word: low, then a crack up to the second note, then a fall"""
    n = int(d * SR); t = np.arange(n) / n; k = 1 / (1 + np.exp(-(t - at) * 60)); f = f0 * (1 + (brk - 1) * k) * (1 - .10 * np.clip((t - .7) / .3, 0, 1)) * (1 + .012 * np.sin(2 * np.pi * 27 * t * d + rng.random() * 6))
    ph = np.cumsum(f) / SR; p = ph % 1; src = np.where(p < .28, np.sin(np.pi * p / .28) ** 2, 0) - .08; src = np.diff(src, prepend=0) * 9; src *= 1 + rough * np.sign(np.sin(np.pi * ph)) * (1 - k); src += rng.standard_normal(n) * .05
    y = 1.0 * res(src, 980 * nose, 130) + .75 * res(src, 1750 * nose, 200) + .42 * res(src, 2900 * nose, 320) + .16 * res(src, 480 * nose, 90)
    e = np.minimum(1, t / .06) * np.minimum(1, (1 - t) / .22) ** 1.3 * (.62 + .38 * k); return y * e
def lay(L, evs, air=0.0):
    y = np.zeros(int(L * SR))
    for at, g, kw in evs:
        h = honk(**kw) * g; i = max(0, int(at * SR)); m = min(len(h), len(y) - i); y[i:i + m] += h[:m]
        for dl, q in ((.031, .20), (.074, .13), (.140, .07)):
            j = i + int((dl + air) * SR); m = min(len(h), len(y) - j); y[j:j + m] += h[:m] * q if m > 0 else 0
    return y
def bird(lo=290, hi=380): return dict(f0=rng.uniform(lo, hi), brk=rng.uniform(1.34, 1.52), d=rng.uniform(.22, .36), at=rng.uniform(.22, .4), nose=rng.uniform(.93, 1.1))
A = bird(); near = lay(1.5, [(.02, 1, A), (.52, .8, {**A, 'd': .24})])
talk = lay(2.4, [(.02 + i * .27 + rng.uniform(-.06, .06), rng.uniform(.5, 1), bird(270, 420)) for i in range(8)])
far = sosfilt(butter(2, 2300, 'low', fs=SR, output='sos'), lay(4.2, [(.05 + i * .19 + rng.uniform(-.08, .08), rng.uniform(.3, .9) * (1 - .5 * abs(i / 18 - .5)), bird(260, 430)) for i in range(19)], .05))
man = json.load(open(OUT + '/manifest.json')); notes = ['one goose, one remark', 'a skein talking as it flies', 'the same, from a long way under']
for i, (y, lev) in enumerate(((near, -20), (talk, -20), (far, -24))):
    k = f'life_goose_{i + 1}'; w = int(.4 * SR); c = np.cumsum(np.concatenate([[0], y ** 2])); m = np.sqrt((c[w:] - c[:-w]).max() / w); y = y * 10 ** (lev / 20) / m; pk = np.abs(y).max(); y = np.tanh(y / .75) * .75 if pk > .75 else y; q = int(.05 * SR); y[-q:] *= np.linspace(1, 0, q)
    f = f'{OUT}/{k}.m4a'; subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'aac', '-b:a', '72k', '-ar', '32000', '-movflags', '+faststart', f], input=y.astype(np.float32).tobytes(), check=True)
    man['files'][k] = {'file': k + '.m4a', 'kind': 'oneshot', 'bus': 'fx', 'group': 'life', 'load': 'area', 'decodeRate': 32000, 'notes': notes[i], 'dur': round(len(y) / SR, 3), 'ch': 1, 'bytes': os.path.getsize(f), 'gainDb': 0.0, 'lufs': float(lev), 'lufsType': 'loudest 400 ms', 'truePeakDb': round(20 * np.log10(np.abs(y).max()), 1), 'peakAt': round(int(np.abs(y).argmax()) / SR, 3)}
    F = np.abs(np.fft.rfft(y * np.hanning(len(y)))); fr = np.fft.rfftfreq(len(y), 1 / SR); b = [round(10 * np.log10((F[(fr >= a) & (fr < c)] ** 2).sum() / (F ** 2).sum()), 1) for a, c in ((200, 500), (500, 900), (900, 1300), (1300, 2200), (2200, 4000), (4000, 9000))]; print(k, man['files'][k]['dur'], 's peak', man['files'][k]['truePeakDb'], 'dB by band', b)
man['sets']['life_goose'] = ['life_goose_1', 'life_goose_2']; J = lambda o: json.dumps(o, ensure_ascii=False)
with open(OUT + '/manifest.json', 'w') as f: f.write('{\n' + ',\n'.join(f' {J(k)}: ' + ('{\n' + ',\n'.join(f'  {J(a)}: {J(b)}' for a, b in v.items()) + '\n }' if k in ('sets', 'files') else J(v)) for k, v in man.items()) + '\n}\n')
