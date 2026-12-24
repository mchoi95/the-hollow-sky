"""Voices. Source material: a real CC0 baritone singing 'ah' (Hadzi-Fia excerpt, Karoryfer) + vowel shapes measured from ~40 Kokoro speakers.
Every singer in the choir is a separate WORLD synthesis with its own throat length, vibrato, drift, timing and breath."""
from common import *
import bank, glob, pickle, pyworld as pw
FP = 5.0; FFT = 2048; NB = FFT // 2 + 1; FR = np.arange(NB) * SR / FFT
MEN = "am_adam am_echo am_eric am_fenrir am_liam am_michael am_onyx bm_daniel bm_fable bm_george bm_lewis em_alex hm_omega im_nicola pm_alex am_santa".split()
WOM = "af_alloy af_aoede af_bella af_heart af_kore af_nova af_river af_sarah af_sky bf_alice bf_emma bf_isabella bf_lily ff_siwis if_sara pf_dora ef_dora jf_alpha".split()
VOW = {"a":"hˈɑːːːː, ˈɑːːː", "o":"hˈɔːːːː, ˈoːːː", "u":"hˈuːːːː, ˈuːːː", "e":"hˈɛːːːː, ˈeːːː", "i":"hˈiːːːː, ˈiːːː", "m":"hˈʌmmmmm, mˈmmmm"}

def analyse(x, lo=60, hi=700):
    x = np.asarray(x, np.float64); f0, t = pw.harvest(x, SR, f0_floor=lo, f0_ceil=hi, frame_period=FP); f0 = pw.stonemask(x, f0, t, SR)
    return f0, pw.cheaptrick(x, f0, t, SR, f0_floor=lo, fft_size=FFT if lo >= 65 else None), pw.d4c(x, f0, t, SR, fft_size=FFT), t

def tables():
    p = W + "/cache/vowels.pkl"
    if os.path.exists(p): return pickle.load(open(p, "rb"))
    from tts import say44
    tb = {}
    for v in MEN + WOM:
        for k, ph in VOW.items():
            x = say44(ph, v, .8); f0, sp, ap, t = analyse(x, 65); e = 10 * np.log10(sp.sum(1) + 1e-12); ok = (f0 > 0) & (e > e.max() - 9)
            if ok.sum() < 12: continue
            L = 10 * np.log10(sp[ok] + 1e-14); L -= L[:, (FR > 100) & (FR < 4000)].mean(1)[:, None]; tb[v, k] = (np.median(L, 0), np.median(ap[ok], 0), float(np.median(f0[ok])))
        print(v, {k: round(tb[v, k][2]) for k in VOW if (v, k) in tb}, flush=True)
    real = []
    for f in sorted(glob.glob(SRC + "/sfz/legato_vocal_tutorial/Samples/vowel_sustain/a/*.wav")):
        x = load(f, mono=True).astype(np.float64); f0, sp, ap, t = analyse(x, 65); ok = np.where(f0 > 0)[0][60:-160]
        if len(ok) < 100: continue
        L = 10 * np.log10(sp[ok] + 1e-14); L -= L[:, (FR > 100) & (FR < 4000)].mean(1)[:, None]; real.append((float(np.median(f2m(f0[ok]))), np.median(L, 0), np.median(ap[ok], 0), L[::4].astype(np.float32)))
    tb["real"] = sorted(real, key=lambda q: q[0]); pickle.dump(tb, open(p, "wb")); return tb

def warp(L, k):
    """stretch the spectral envelope: k>1 shorter throat (formants up)"""
    return np.interp(FR / k, FR, L)
def smooth(L, hz=140):
    n = int(hz / (SR / FFT)) | 1; w = np.hanning(n + 2); return np.convolve(np.pad(L, n, "edge"), w / w.sum(), "same")[n:-n]

if __name__ == "__main__":
    tb = tables(); print(len(tb), [round(q[0], 1) for q in tb["real"]])
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; fig, a = plt.subplots(3, 1, figsize=(12, 11))
    for i, g in enumerate((MEN, WOM)):
        for k in VOW: a[i].plot(FR, np.mean([tb[v, k][0] for v in g if (v, k) in tb], 0), label=k)
        a[i].set_xlim(0, 9000); a[i].legend(); a[i].set_ylim(-60, 25); a[i].grid()
    for q in tb["real"][::4]: a[2].plot(FR, q[1], label=f"{q[0]:.0f}")
    a[2].set_xlim(0, 9000); a[2].legend(); a[2].grid(); fig.savefig(PLOTS + "/vowels.png", dpi=65)

# ---------- the choir ----------
# vowels by moving the measured formants of the real sung 'ah' (F1 ~600, F2 ~1070, F3 ~2550): target formants, then level of the region above F2, level around F2
VSH = {"a":((600, 1070, 2550, 3300), 0, 0), "o":((430, 800, 2500, 3300), -4, -1), "u":((330, 690, 2350, 3250), -10, -3), "e":((490, 1700, 2500, 3350), -1, -2), "i":((300, 2050, 2800, 3500), -3, -4), "m":((250, 980, 2250, 3200), -20, -15)}
def vowel(L, v, k=1.):
    F, hi, mid = VSH[v]; src = np.interp(FR, [0] + [f * k for f in F] + [SR / 2], [0] + [f * k for f in VSH["a"][0]] + [SR / 2]); o = np.interp(src, FR, L)
    return o + np.interp(FR, [0, F[0] * k * 1.25, F[1] * k, F[1] * k * 1.45, SR / 2], [0, 0, mid, hi, hi])
_TB = None
def _sm(L, hz=180): return smooth(L, hz)
def singer(kind, r, idx=0):
    """one person: S A T B"""
    global _TB; _TB = _TB or tables(); men = kind in "TB"; pool = [v for v in (MEN if men else WOM) if all((v, k) in _TB for k in "aoum")]; v = pool[(idx * 5 + int(r.integers(3))) % len(pool)]
    g = [np.mean([_TB[q, k][0] for q in pool], 0) for k in "aouemi"]; k0 = {"B": .95, "T": 1.03, "A": 1.13, "S": 1.2}[kind] * (1 + r.normal(0, .025))
    ident = np.clip(_sm(_TB[v, "a"][0] - g[0], 260), -7, 7) * .55; D = {}
    return dict(kind=kind, k=k0, ident=ident, vk=1 + r.normal(0, .03), det=r.normal(0, 5), rate=r.uniform(4.7, 6.1), depth=r.uniform(14, 34) * (1 if kind in "TB" else 1.15), late=r.normal(0, .022), gain=r.normal(0, 1.6), breath=r.uniform(.6, 1.6), men=men)

def _f0curve(notes, tp, nf, p, r, glide=.085, scoop=70, t0=0.):
    """per-frame midi pitch, amplitude gate, note-age (for vibrato onset)"""
    tt = np.arange(nf) * FP / 1000; m = np.full(nf, np.nan); gate = np.zeros(nf); age = np.zeros(nf); prev = None; starts = []
    for n in notes:
        a = float(tp(n.t)) + t0 + p["late"] + r.normal(0, .012); b = float(tp(n.t + n.d)) + t0 + p["late"] + r.normal(0, .015); i, j = int(a * 1000 / FP), int(b * 1000 / FP); i = max(0, i); j = min(nf, j)
        if j <= i: continue
        leg = prev is not None and abs(prev[1] - n.t) < .02; tg = n.m + (p["det"] + r.normal(0, 4)) / 100; t = np.arange(j - i) * FP / 1000
        if leg: g = glide * (1 + .25 * min(5, abs(tg - prev[2])) / 5); cur = tg + (prev[2] - tg) * (1 / (1 + np.exp((t - g * .35) / (g * .16))))
        else: cur = tg - scoop / 100 * np.exp(-t / .05) * r.uniform(.4, 1.2)
        m[i:j] = cur; gate[i:j] = 1; age[i:j] = t if not leg else np.minimum(t + .12, 9); starts.append((i, j, n, leg)); prev = (n.t, n.t + n.d, tg)
    ok = ~np.isnan(m); m = np.interp(np.arange(nf), np.where(ok)[0], m[ok]) if ok.any() else np.full(nf, 50.)
    return m, gate, age, starts, tt

def sing_choir(p, notes, tp, secs, vowels, dyn, seed, t0=0., att=.13, rel=.22):
    """render one singer -> mono"""
    from scipy.ndimage import uniform_filter1d, gaussian_filter1d
    r = rng(seed); nf = int(secs * 1000 / FP) + 1; m, gate, age, starts, tt = _f0curve(notes, tp, nf, p, r, t0=t0)
    # breaths are staggered: a held note may dip once
    vib = np.clip((age - .25) / .7, 0, 1) * p["depth"] * (.6 + .8 * wander(nf, r, 1 / (1000 / FP) * SR * .7 / 1, 0, 1)[:nf]) if False else np.clip((age - .25) / .7, 0, 1) * p["depth"] * (.55 + .9 * np.interp(np.arange(nf), np.linspace(0, nf, max(4, int(tt[-1] * .8) + 2)), r.random(max(4, int(tt[-1] * .8) + 2))))
    drift = gaussian_filter1d(r.standard_normal(nf), 60); drift *= 6 / (drift.std() + 1e-9); jit = gaussian_filter1d(r.standard_normal(nf), 2); jit *= 2.2 / (jit.std() + 1e-9)
    ph = np.cumsum(p["rate"] * (1 + .07 * np.interp(np.arange(nf), np.linspace(0, nf, max(4, int(tt[-1]) + 2)), r.uniform(-1, 1, max(4, int(tt[-1]) + 2))))) * FP / 1000 * 2 * np.pi + r.random() * 6.28
    f0 = m2f(m + (vib * np.sin(ph) + drift + jit) / 100); D = dynf_(dyn); beats = np.interp(tt - t0, tp.t, tp.b) if hasattr(tp, "t") else tt; dv = D(beats)
    # vowel track
    ks = list(VSH); Wt = np.zeros((nf, len(ks))); vb = [v[0] for v in vowels]; 
    idx = np.clip(np.searchsorted(vb, beats + 1e-6, "right") - 1, 0, len(vowels) - 1); Wt[np.arange(nf), [ks.index(vowels[i][1]) for i in idx]] = 1; Wt = gaussian_filter1d(Wt, 14, axis=0)
    real = _TB["real"]; mr = np.array([q[0] for q in real]); mm = np.median(m) - (0 if p["men"] else 13); qi = np.argsort(np.abs(mr - np.clip(mm, mr[0], mr[-1])))[:3]; base = np.mean([real[i][1] for i in qi], 0); ap0 = np.mean([real[i][2] for i in qi], 0)
    base = warp(base, p["k"]) + p["ident"]; L = Wt @ np.stack([vowel(base, k, p["k"] * p["vk"]) for k in ks])
    sl = np.gradient(L.mean(0), FR); wob = gaussian_filter1d(r.standard_normal(nf), 35); wob *= .010 / (wob.std() + 1e-9); L -= (wob[:, None] * (FR * sl)[None])
    o = np.log2(np.maximum(FR, 40) / 1000); tilt = np.clip(o, -.5, 3.2); L += ((dv - .72) * 9)[:, None] * tilt[None]                                    # louder = brighter
    ring = np.exp(-((FR - (2850 if p["men"] else 3250)) / 420) ** 2); L += (np.clip(dv - .4, 0, 1) * 7)[:, None] * ring[None]
    if not p["men"]:                                                                                                                 # sopranos open the jaw so the first formant follows the note
        up = np.clip((f0 - 520) / 250, 0, 1); L += (up * 6)[:, None] * np.exp(-(np.log2(np.maximum(FR, 40)[None] / f0[:, None]) / .28) ** 2)
    L -= 5.5 * np.clip((FR - 6500) / 3500, 0, 4)[None]; ap = np.clip(ap0[None] * (1 + .5 * p["breath"] * np.clip(.8 - dv, 0, 1))[:, None], 1e-4, .9); ap = np.maximum(ap, .012 * p["breath"] * np.clip(FR / 3000, 0, 1)[None])
    y = pw.synthesize(f0.copy(order="C").astype(np.float64), np.ascontiguousarray(10 ** (L / 10)), np.ascontiguousarray(ap.astype(np.float64)), SR, FP); n = int(secs * SR); y = np.pad(y, (0, max(0, n - len(y))))[:n]
    e = np.sqrt(np.maximum(uniform_filter1d(y ** 2, int(.09 * SR)), 1e-14)); y = y / np.maximum(e, e.max() * .02)
    g = np.zeros(nf)
    k1, k2 = math.exp(-FP / 1000 / (att * .5)), math.exp(-FP / 1000 / (rel * .55)); s = 0.
    for i in range(nf): k = k1 if gate[i] > s else k2; s = gate[i] + (s - gate[i]) * k; g[i] = s
    A = g ** 1.3 * lv2amp_(dv + .05 * np.interp(np.arange(nf), np.linspace(0, nf, max(4, int(tt[-1] * 1.2) + 2)), r.uniform(-1, 1, max(4, int(tt[-1] * 1.2) + 2)))); return y * np.interp(np.arange(n) / SR, tt, A) * db(p["gain"])
def lv2amp_(v): return 10 ** ((-22 + 22 * np.clip(v, 0, 1.15)) / 20) * .1
def dynf_(pts):
    if np.isscalar(pts): return lambda b: np.full(np.shape(b), float(pts))
    return lambda b: np.interp(b, [p[0] for p in pts], [p[1] for p in pts])
STAGE = {"S": (-.55, .12), "A": (-.05, .5), "T": (-.3, .3), "B": (.1, .65)}
def choir(mix, sect, notes, tp, vowels, dyn, n=6, gain=0., seed=1, send=-4, t0=0., att=.13, rel=.22, dist=6500, lev=None):
    off = max(0., float(tp(min(q.t for q in notes))) + t0 - .5); secs = mix.n / SR - off; end = float(tp(max(q.t + q.d for q in notes))) + t0 + 1.2 - off; secs = min(secs, end); buf = np.zeros((mix.n, 2)); r = rng(seed * 101 + ord(sect)); lo, hi = STAGE[sect]
    for i in range(n):
        p = singer(sect, r, i); y = sing_choir(p, notes, tp, secs, vowels, dyn, seed * 1000 + ord(sect) * 17 + i, t0 - off, att, rel); pan = lo + (hi - lo) * (i + .5) / n + r.normal(0, .04)
        z = st(y, np.clip(pan, -1, 1)); d = int(abs(pan) * .0005 * SR); 
        if pan > 0: z[:, 0] = np.concatenate([np.zeros(d), z[: len(z) - d, 0]])
        elif d: z[:, 1] = np.concatenate([np.zeros(d), z[: len(z) - d, 1]])
        add(buf, z, off, 1.6 / n ** .5)
    buf = lp(buf, dist, 1); gain = gain if lev is None else lev - lufs(buf); mix.put(buf, 0, dict(send=send), gain); return buf
