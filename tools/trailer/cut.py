# python cut.py <folder with shots> <out.mp4> [draft]   lays the shots end to end, rebuilds the sound from what the game asked for, sets the music under it, adds the words
import sys, json, os, subprocess as sp, numpy as np
from scipy.signal import fftconvolve, butter, sosfilt
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..'); AUD = os.path.join(ROOT, 'public/assets/audio/'); D, OUT = sys.argv[1], sys.argv[2]; DRAFT = len(sys.argv) > 3; SR = 48000; rng = np.random.default_rng(7)
SHOTS = ['moon', 'face', 'meet', 'off', 'rise', 'dive', 'skim', 'side', 'walker', 'pod', 'teal', 'marrin', 'pim', 'lamps', 'risen', 'stand', 'fight', 'fire', 'lord', 'leap', 'wyrm', 'end']; TAIL = 3.2
J = {s: json.load(open(f'{D}/{s}.json')) for s in SHOTS}; T = {}; t = 0
for s in SHOTS: T[s] = t; t += J[s]['n'] / 24
PIC = t; END = PIC + TAIL; F = json.load(open(AUD + 'manifest.json'))['files']; N = int((END + 0.5) * SR); mix = {b: np.zeros((N, 2), np.float32) for b in ('fx', 'music', 'send')}; memo = {}
print('length', round(END, 2), {s: round(T[s], 2) for s in SHOTS})
def load(k):
    if k not in memo: memo[k] = np.frombuffer(sp.run(['ffmpeg', '-v', 'error', '-i', AUD + F[k]['file'], '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True).stdout, np.float32).reshape(-1, 2).copy()
    return memo[k]
def lp(x, f): return x if f > 15000 else sosfilt(butter(1, max(200, f), 'low', fs=SR, output='sos'), x, axis=0).astype(np.float32)
def put(bus, x, at, g=1.0, pan=0.0, rev=0.0):
    i = int(at * SR); 
    if i < 0: x = x[-i:]; i = 0
    x = x[:max(0, N - i)]; a = np.array([min(1, 1 - pan), min(1, 1 + pan)], np.float32) * g; mix[bus][i:i + len(x)] += x * a
    if rev: mix['send'][i:i + len(x)] += x * a * rev
def shift(x, r): 
    if abs(r - 1) < 0.004: return x
    n = int(len(x) / r); p = np.arange(n) * r; i = np.minimum(p.astype(int), len(x) - 2); f = (p - i)[:, None].astype(np.float32); return x[i] * (1 - f) + x[i + 1] * f
def part(k, a, b, fin=0.05, fout=0.3): x = load(k)[int(a * SR):int(b * SR)].copy(); n, m = int(fin * SR), int(fout * SR); x[:n] *= np.linspace(0, 1, n)[:, None]; x[len(x) - m:] *= np.linspace(1, 0, m)[:, None] ** 1.5; return x
def env(x, at, pts): tt = at + np.arange(len(x)) / SR; return x * np.interp(tt, [p[0] for p in pts], [p[1] for p in pts]).astype(np.float32)[:, None]
# ---- what the game asked for
GAIN = {'end': 0.5, 'moon': 0.8, 'fire': 0.8, 'lord': 0.95}; seen = {}
for s in SHOTS:
    for o in J[s]['log']:
        g = GAIN.get(s, 1.0); at = T[s] + o['t']
        if 'thump' in o: f0, f1, ln, vol = o['thump']; n = int(ln * SR); k = np.arange(n) / n; f = f0 * (f1 / f0) ** k; x = (np.sin(2 * np.pi * np.cumsum(f) / SR) * (1 - k) ** 2).astype(np.float32); put('fx', np.stack([x, x], 1), at, vol * g * 0.7); continue
        if o['k'].startswith(('sting', 'music', 'ui_')): continue
        if o['v'] is None: continue
        put('fx', lp(shift(load(o['k']), o['rate'] * (0.97 + rng.random() * 0.06)), o.get('lp') or 20000), at, o['v'] * g, o['pan'], min(0.6, 0.12 + (o.get('rev') or 0)))
    for k, a in J[s]['loops'].items():
        if k.startswith('music'): continue
        a = np.nan_to_num(np.array(a, float)); 
        if a[:, 1].max() < 0.01: continue
        n = int(J[s]['n'] / 24 * SR); x = load(k); L0, L1 = F[k].get('loopStart', 0) or 0, F[k].get('loopEnd') or len(x) / SR; x = x[int(L0 * SR):int(L1 * SR)]; r = float(np.median(a[:, 2])); x = np.tile(x, (int(np.ceil((n * r + 9) / len(x))) + 1, 1)); x = shift(x, r)[:n + int(0.25 * SR)]
        e = np.interp(np.arange(len(x)) / SR, a[:, 0], a[:, 1]).astype(np.float32); q = int(0.12 * SR); e[:q] *= np.linspace(0, 1, q); q = int(0.25 * SR); e[-q:] *= np.linspace(1, 0, q); put('fx', x * e[:, None], T[s], GAIN.get(s, 1.0), float(np.median(a[:, 3])), 0.05)
# ---- wind, from how fast it is going
def wind(s, pts, g=1.0, f=(240, 1500)):
    n = int(J[s]['n'] / 24 * SR); w = rng.standard_normal((n, 2)).astype(np.float32); a = sosfilt(butter(2, f[0], 'low', fs=SR, output='sos'), w, axis=0) * 2.2; b = sosfilt(butter(2, [f[1] * 0.5, f[1] * 1.6], 'band', fs=SR, output='sos'), w, axis=0) * 0.55; e = np.interp(np.arange(n) / n, [p[0] for p in pts], [p[1] for p in pts])[:, None]; x = ((a + b * e) * e * g).astype(np.float32); q = int(0.06 * SR); x[:q] *= np.linspace(0, 1, q)[:, None]; x[-q:] *= np.linspace(1, 0, q)[:, None]; put('fx', x, T[s])
for a in (('rise', [(0, .10), (1, .16)]), ('dive', [(0, .20), (.5, .42), (1, .72)], .5, (260, 1900)), ('skim', [(0, .30), (1, .34)]), ('leap', [(0, .14), (.08, .16), (.42, .55), (.5, .3), (1, .16)], .5, (260, 1700)), ('wyrm', [(0, .2), (1, .25)])): wind(a[0], a[1], (a[2] if len(a) > 2 else .4), *(a[3:]))
# ---- things a listener needs to hear that no player triggered
for s, at, k, v, pan in [('moon', 0.5, 'whale_song_2', .22, .3), ('moon', 2.2, 'dragon_wing_huge_1', .16, -.4), ('moon', 4.2, 'dragon_wing_huge_2', .2, 0), ('meet', 0.7, 'dragon_growl_2', .5, -.4), ('meet', 2.7, 'dragon_chirrup_1', .5, -.2), ('off', 0.15, 'dragon_snort', .5, 0), ('dive', 1.5, 'dragon_roar_magnificent_1', .55, 0), ('skim', 2.0, 'flight_pass_1', .7, .3), ('side', 1.0, 'dragon_wing_heavy_1', .5, 0), ('side', 3.0, 'dragon_wing_heavy_3', .5, 0), ('walker', 1.1, 'walker_groan', .75, -.2), ('pod', 0.0, 'whale_song_1', .95, -.2), ('pim', 1.9, 'voice_boy_laugh', .5, -.3), ('pim', 0.7, 'dragon_chirrup_3', .55, .2), ('lamps', 0.2, 'bell_distant', .35, .3), ('risen', 0.9, 'unsaid_name_3', .5, 0), ('stand', 0.38, 'sword_draw', .9, 0), ('fire', 0.05, 'dragon_growl_3', .6, .3), ('lord', 0.0, 'unsaid_attack_3', .6, -.3), ('leap', 0.35, 'flight_pass_2', .6, 0), ('leap', 2.3, 'dragon_roar_grown_2', .7, -.2), ('wyrm', 0.0, 'hushwyrm_antiroar_1', .9, -.5), ('end', 1.2, 'bell_grandmother', .8, 0), ('end', 2.9, 'bell_ashtongue', .5, -.3), ('end', 4.3, 'bell_blue', .5, .3), ('end', 5.7, 'dragon_breath_calm_loop', .2, .4)]: put('fx', load(k)[:int(9 * SR)], T[s] + at, v, pan, .5)
# ---- the score. cuts fall on its bars
bar = 60 / 118 * 4; f0 = 6.82 + 3 * bar; A1 = T['lamps']; ln = A1 + 0.9
def stem(k, g, pts, off=0.0): put('music', env(part(k, f0 + off, f0 + off + ln, .02, 1.0), 0, pts), 0, g, 0, .18)
tk, dv, sk = T['off'], T['dive'], T['skim']
stem('music_flight_base', 1.25, [(0, 0), (1.5, .8), (tk, .9), (tk + .1, 1), (A1, 1)]); stem('music_flight_melody', 1.15, [(0, 0), (T['face'] - .1, .0), (T['face'] + 1, .55), (tk, .7), (tk + 1, 1), (A1, 1)], -.12); stem('music_flight_rhythm', 1.2, [(0, 0), (tk + .2, 0), (tk + .5, .8), (dv, 1), (A1, 1)]); stem('music_flight_high', 1.1, [(0, 0), (dv, 0), (sk, .9), (A1, 1)])
C0, E0 = T['stand'], T['end']; put('music', part('music_hush', 9, 9 + C0 - A1 + 1.5, .8, 1.2), A1 - .2, 2.2, 0, .3); put('music', load('sting_nightfall'), A1 - .1, .5, 0, .3); put('music', load('sting_danger')[:int(2.4 * SR)], C0 - 1.5, .55, 0, .2)
cb = 60 / 146 * 3.5; c0 = 5.0 + 13 * cb
for k, g, o in (('music_combat_base', 1.15, 0), ('music_combat_intense', 1.3, .11)): put('music', part(k, c0 + o, c0 + o + E0 - C0 + .5, .01, .5), C0, g, 0, .15)
put('music', load('sting_bell_restored'), E0 + .9, .55, 0, .3); put('music', part('music_callhome', 46.5, 46.5 + END - E0 + .3, 1.6, 3.4), E0 + .1, 1.0, 0, .15); put('music', load('sting_true_name'), E0 + 5.2, .5, 0, .3)
# ---- one room for everything, then bring it up
n = int(2.6 * SR); ir = rng.standard_normal((n, 2)).astype(np.float32) * np.exp(-np.arange(n) / SR * 2.6)[:, None].astype(np.float32); ir = sosfilt(butter(1, 4200, 'low', fs=SR, output='sos'), ir, axis=0); ir /= np.sqrt((ir ** 2).sum(0)); wet = fftconvolve(mix['send'], ir, axes=0)[:N] * .5
fx = np.tanh(mix['fx'] * .8) * 1.05; duck = np.sqrt(np.convolve((fx ** 2).mean(1), np.ones(4800) / 4800, 'same')); duck = 1 - np.clip(duck * 1.4, 0, .38); y = fx * .82 + mix['music'] * .80 * duck[:, None] + wet; y = np.tanh(y * .9)
q = int(1.4 * SR); y[-q:] *= np.linspace(1, 0, q)[:, None]; sec = np.sqrt((y[:N // SR * SR].reshape(-1, SR, 2) ** 2).mean((1, 2))); print('loudness by second, dB', np.round(20 * np.log10(sec + 1e-6)).astype(int).tolist()); y = (y * (10 ** (-15.5 / 20) / np.percentile(sec, 85))).astype(np.float32); wav = OUT.replace('.mp4', '.f32'); y.tofile(wav)
# ---- the words
W = json.load(open(f'{D}/words.json')) if os.path.exists(f'{D}/words.json') else []; ins, fc = [], []
for s in SHOTS: ins += ['-i', f'{D}/{s}.mp4']
size = '1920:804'; m = len(SHOTS)
for i, s in enumerate(SHOTS): fc.append(f'[{i}:v]fps=24,trim=0:{J[s]["n"] / 24:.4f},setpts=PTS-STARTPTS,scale={size}:flags=lanczos,setsar=1' + (f',fade=t=out:st={J[s]["n"] / 24 - .34:.3f}:d=0.32' if s == 'pim' else ',fade=t=in:st=0:d=0.6' if s == 'lamps' else '') + f'[v{i}]')
fc.append(''.join(f'[v{i}]' for i in range(m)) + f'concat=n={m}:v=1:a=0,fade=t=in:st=0:d=1.2,tpad=stop_mode=clone:stop_duration={TAIL},fade=t=out:st={PIC - .6:.3f}:d=2.2,pad=1920:1080:0:138[p0]')
for i, w in enumerate(W):
    a = T[w['s']] + w['a']; b = T[w['s']] + w['b']; ins += ['-loop', '1', '-framerate', '24', '-t', f'{b - a:.3f}', '-i', f'{D}/{w["png"]}']; fc.append(f'[{m + i}:v]format=rgba,fade=t=in:st=0:d={w.get("in", .7)}:alpha=1,fade=t=out:st={b - a - w.get("out", .7):.3f}:d={w.get("out", .7)}:alpha=1,setpts=PTS+{a:.3f}/TB[w{i}]'); fc.append(f'[p{i}][w{i}]overlay=eof_action=pass[p{i + 1}]')
fc.append(f'[p{len(W)}]format=yuv420p[out]')
cmd = ['ffmpeg', '-y', '-v', 'error', *ins, '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', wav, '-filter_complex', ';'.join(fc), '-map', '[out]', '-map', f'{m + len(W)}:a', '-af', 'alimiter=limit=0.87:attack=4:release=120:level=false', '-ar', '48000', '-c:v', 'libx264', '-preset', 'veryfast' if DRAFT else 'slow', '-crf', '26' if DRAFT else os.environ.get('CRF', '19'), '-r', '24', '-c:a', 'aac', '-b:a', '224k', '-movflags', '+faststart', '-t', f'{END:.3f}', OUT]
r = sp.run(cmd, capture_output=True, text=True); print(r.stderr[:400] if r.returncode else ''); os.remove(wav); print(OUT, os.path.getsize(OUT) // 1024, 'KB')
