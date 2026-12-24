from common import *
import glob
OG = W + "/oga/f/"
_c = {}; USED = set()                                       # every third-party recording touched while building a sound is logged, so the licence list is a fact and not a memory
def G(pat, i=0, tr=True, hpf=30):
    """load the i-th file matching a pattern in the OpenGameArt folder, mono, trimmed, peak 1"""
    k = (pat, i, tr, hpf)
    if k not in _c:
        fs = [f for f in sorted(glob.glob(OG + pat, recursive=True)) if f.lower().endswith((".wav", ".flac", ".ogg", ".mp3"))]
        if not fs: raise ValueError("no file " + pat)
        _p[k] = fs[i % len(fs)]; x = load(fs[i % len(fs)], mono=True).astype(float); x = hp(x - x.mean(), hpf)
        if tr: a = np.abs(x); th = a.max() * .012; w = np.where(a > th)[0]; x = x[max(0, w[0] - 90): w[-1] + 200]
        _c[k] = x / (np.abs(x).max() + 1e-9)
    USED.add(_p[k][len(OG):]); return _c[k].copy()
_p = {}
def N(pat): return len([f for f in glob.glob(OG + pat, recursive=True) if f.lower().endswith((".wav", ".flac", ".ogg", ".mp3"))])
def S(pat, mono_=True, i=0, mx=None):
    fs = sorted(glob.glob(SRC + "/" + pat, recursive=True)); USED.add("SRC/" + fs[i % len(fs)][len(SRC) + 1:]); x = load(fs[i % len(fs)]).astype(float); x = x - x.mean(0); x = mono(x) if mono_ else x; a = np.abs(mono(x)); w = np.where(a > a.max() * .01)[0]; x = x[max(0, w[0] - 60):]; x = x[: int(mx * SR)] if mx else x; return x / np.abs(x).max()
def rb(x, stretch=1., semis=0., formant=False):
    """Rubber Band time-stretch / pitch-shift through ffmpeg"""
    x = np.asarray(x, np.float32); ch = 1 if x.ndim == 1 else 2; f = f"rubberband=tempo={1/stretch:.6f}:pitch={2**(semis/12):.6f}" + (":formant=preserved" if formant else "") + ":pitchq=quality"
    p = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", str(ch), "-i", "-", "-af", f, "-f", "f32le", "-"], input=x.tobytes(), capture_output=True); y = np.frombuffer(p.stdout, np.float32).astype(float); return y if ch == 1 else y.reshape(-1, 2)
def sh(x, n): n = int(n * SR); return np.pad(x, (0, max(0, n - len(x))))[:n]

@njit(cache=True)
def _pulses(f0, jit, shim, sub, oq, u, v):
    """asymmetric glottal pulse train with jitter, shimmer and sub-harmonic alternation"""
    n = len(f0); y = np.zeros(n); ph = 0.0; k = 0; a = 1.0; s = 1.0
    for i in range(n):
        ph += f0[i] * s / 44100.0
        if ph >= 1: ph -= 1; k += 1; s = 1 + jit[i] * u[k % len(u)]; a = (1 + shim[i] * v[k % len(v)]) * (1 - sub[i] * (k & 1))
        if ph < oq: q = ph / oq; g = q * q * (3 - 2 * q) * (1 - q) * 3.2 if q < 1 else 0.0; y[i] = a * g
        else: y[i] = 0.0
    return y
def throat(f0, d, k=.35, rough=.3, sub=.3, breath=.15, vow=((0, "a"),), seed=1, amp=None, oq=.62, bw=1., tilt=0, noise_hp=300):
    """a large animal: pulse source through a scaled vocal tract. k = human/animal tract length ratio. f0: [(t, Hz)], vow: [(t, vowel)]"""
    r = rng(seed); n = int(d * SR); t = np.arange(n) / SR; c = lambda x: np.interp(t, [q[0] for q in x], [q[1] for q in x]) if not np.isscalar(x) else np.full(n, float(x))
    from scipy.ndimage import gaussian_filter1d
    ro, su, br = c(rough), c(sub), c(breath); f = np.exp(gaussian_filter1d(np.interp(t, [q[0] for q in f0], np.log([q[1] for q in f0])), .018 * SR, mode="nearest")); f *= 2 ** ((.35 * (wander(n, r, 9, -1, 1)) * (.3 + ro) + .12 * wander(n, r, 3, -1, 1)) / 12)
    src = _pulses(f, ro * .03, ro * .32, su * .8, oq, r.standard_normal(4096), r.uniform(-1, 1, 4096)); src = np.diff(src, prepend=0); src = src / src.std() + .7 * hp(src / src.std(), 350, 1) * 2; src /= np.sqrt((src ** 2).mean()) + 1e-9
    ns = white(n, r); fold = lp(np.abs(src), 400) ; ns = hp(ns, noise_hp) * (.4 + fold / (fold.mean() + 1e-9) * .6); ex = src * (1 - .5 * br) + ns * br * 1.1
    V = {"a":(730, 1150, 2500, 3400, 4500), "o":(480, 830, 2450, 3300, 4300), "u":(330, 720, 2300, 3200, 4200), "e":(520, 1750, 2500, 3500, 4600), "i":(300, 2150, 2900, 3600, 4700), "m":(230, 900, 2100, 3100, 4100), "r":(600, 1000, 1700, 3000, 4000)}
    y = np.zeros(n); G_ = (0, 0, -5, -8, -13)
    for j in range(5):
        fc = np.exp(np.interp(t, [q[0] for q in vow], np.log([V[q[1]][j] for q in vow]))) * k * (1 + .03 * wander(n, r, 4, -1, 1)); Q = np.array([5, 6, 7, 7, 6])[j] / bw; y += svf(ex, fc, np.full(n, Q), 1) * db(G_[j] + tilt * j)
    y += lp(src, 160 + 200 * k) * .07; y /= np.sqrt((y ** 2).mean()) + 1e-9
    if amp is not None: y *= env(n, amp, "cos")
    return y * .2
def grit(x, hz=28, depth=.5, seed=1, irr=.3):
    r = rng(seed); n = len(x); ph = np.cumsum(hz * (1 + irr * wander(n, r, 12, -1, 1))) / SR; m = (.5 + .5 * np.cos(2 * np.pi * ph)) ** 2; return x * (1 - depth + depth * m * 1.6)
def whoosh(d, f, q=1.2, seed=1, amp=None, tilt=.8):
    """air: f = [(t, Hz)] band centre"""
    r = rng(seed); n = int(d * SR); x = tv(pink(n, r, tilt), env(n, f, "exp"), q, "bp"); return x / (x.std() + 1e-9) * .2 * (env(n, amp, "cos") if amp else 1)
def thump(f0=90, f1=42, d=.5, dec=.12, click=.3, seed=1):
    t = T(d); f = f1 + (f0 - f1) * np.exp(-t / .035); x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / dec); r = rng(seed); c = lp(white(len(t), r), 1800) * np.exp(-t / .006) * click; return np.tanh((x + c) * 1.8) * .6
def debris(d, n, pat, seed=1, lo=-10, hi=4, spread=1.5, i0=None):
    r = rng(seed); k = N(pat); y = np.zeros(int(d * SR))
    for _ in range(n): x = pitch(G(pat, int(r.integers(k))).astype(np.float32), r.uniform(lo, hi)).astype(float); add(y, x, (r.random() ** spread) * d * .85, r.uniform(.15, 1) * (1 - .3))
    return fade(y, 0, .2)
def tex_loop(src, L, ov=1.2, seed=1, seg=2.4):
    """build an endless texture from a recording by overlapping randomly chosen windows, so no single event repeats on a grid"""
    r = rng(seed); n = int((L + ov) * SR); s = int(seg * SR); h = s // 2; w = np.sin(np.linspace(0, np.pi, s)); y = np.zeros((n + 2 * s,) + src.shape[1:]); o = 0; W_ = w if src.ndim == 1 else w[:, None]; last = -1
    while o < n + s:
        for _ in range(8):
            a = int(r.integers(0, max(1, len(src) - s)));
            if last < 0 or abs(a - last) > s * .6: break
        y[o: o + s] += src[a: a + s] * W_ if len(src) >= s else sh(src, seg) * W_; last = a; o += h
    return y[s: s + n]
REG = {}
def sfx(name, kind="oneshot", lev=-16, g=0., group="", loop=None, note="", br=None):
    """register: lev = target loudest-400ms (one-shots) or LUFS (loops); g = suggested playback gain; loop = (L, overlap)"""
    f = sys._getframe(1)
    while f.f_globals.get("__name__") == "sfxlib": f = f.f_back
    own = f.f_globals.get("__name__")                                                                                       # which script defined it, so running one script does not re-render what it imports
    def deco(fn): REG[name] = dict(own=own, fn=fn, kind=kind, lev=lev, g=g, group=group, loop=loop, note=note, br=br); return fn
    return deco
def var(base, n, **kw):
    def deco(fn):
        for i in range(n): sfx(f"{base}_{i+1}", **kw)(lambda i=i: fn(i))
        return fn
    return deco
def finish(name):
    USED.clear(); m = REG[name]; x = np.asarray(m["fn"](), float); up = W + "/used_sfx.json"; u = json.load(open(up)) if os.path.exists(up) else {}; u[name] = sorted(USED); json.dump(u, open(up, "w")); x = x - x.mean(0); x = hp(x, 28); L = None
    if m["loop"]:
        L, ov = m["loop"]; x = loopify(x, L, ov); y = np.zeros((int(L * SR) * 2 + int(ov * SR),) + x.shape[1:]); add(y, x, 0); add(y, x, L); lv = lufs(y[int(ov * SR): int(L * 2 * SR)]); k = db(m["lev"] - lv)
        if name.startswith(("amb_", "weather_", "people_m")): x = limiter(x * k, m["lev"] + 16) / k                             # no single drip or knock may stick out of a bed that repeats
        if m["kind"] == "loop" and tpeak(x * k) > -1.5: x = limiter(x * k, -1.6)
        else: x = x * k
    else:
        a = np.abs(mono(x)); w = np.where(a > a.max() * .0009)[0]; x = x[: min(len(x), w[-1] + 600)]; x = fade(x, .0015, min(.06, len(x) / SR * .15)); x = np.pad(x, (180, 0)) if np.abs(x[:20]).max() > .04 * np.abs(x).max() else x; x = x * db(m["lev"] - momentary_max(x))
        if tpeak(x) > -1.5: x = limiter(x, -1.6)
    save("sfx_" + name, x); m1 = mono(x); lev = lufs(x) if m["loop"] else momentary_max(x)
    F = np.abs(sf.rfft(m1)) ** 2; f = sf.rfftfreq(len(m1), 1 / SR); cen = (F * f).sum() / F.sum(); ph = F[(f > 150) & (f < 6000)].sum() / F.sum(); s0 = np.abs(m1[:20]).max() / np.abs(m1).max()
    flag = ("CLICK " if s0 > .05 and not m["loop"] else "") + ("LOW-ONLY " if ph < .25 else "") + ("QUIET " if lev < m["lev"] - 4 else "") + ("NAN " if not np.isfinite(x).all() else "")
    print(f"{name:26s} {len(x)/SR:6.2f}s ch{1 if x.ndim==1 else 2} lev {lev:6.1f} tp {tpeak(x):5.1f} centroid {cen:6.0f} phone-band {ph*100:4.0f}% {flag}", flush=True)
def main():
    ks = [k for k in REG if REG[k]["own"] == "__main__" and (len(sys.argv) < 2 or any(k.startswith(a) for a in sys.argv[1:]))]
    for k in ks:
        try: finish(k)
        except Exception as e: import traceback; print("FAIL", k, repr(e)); traceback.print_exc()
def sheet(names, path, dur=None, fmax=12000):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; n = len(names); c = min(5, n); r_ = -(-n // c); fig, ax = plt.subplots(r_, c, figsize=(3.4 * c, 2.5 * r_), squeeze=False)
    for a, k in zip(ax.ravel(), names):
        x = mono(load(f"{REND}/sfx_{k}.wav")); f, t, P_ = sg.spectrogram(x, SR, nperseg=1024, noverlap=768); a.pcolormesh(t, f, 10 * np.log10(P_ + 1e-12), vmin=-105, vmax=-40, cmap="magma", shading="nearest"); a.set_yscale("symlog", linthresh=500, linscale=.7); a.set_ylim(40, fmax); a.set_title(k, fontsize=8); a.tick_params(labelsize=6)
    for a in ax.ravel()[n:]: a.axis("off")
    fig.tight_layout(); fig.savefig(path, dpi=70); plt.close(fig)
