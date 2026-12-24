"""Shared DSP for The Hollow Sky's score and sound effects. Everything is float32/64 at 44.1 kHz."""
import os, sys, subprocess, json, math
W = os.environ.get("HS_WORK", "/tmp/claude-0/s/517447042431/scratchpad/audio")
SRC = os.environ.get("HS_SRC", "/tmp/claude-0/s/517447042431/scratchpad/src")
sys.path.insert(0, W + "/pylib")
os.environ.setdefault("NUMBA_NUM_THREADS", "1"); os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np, scipy.signal as sg, scipy.fft as sf, soundfile as so
from numba import njit
SR = 44100
OUT = "/home/user/the-hollow-sky/public/assets/audio"
REND = W + "/render"; PLOTS = W + "/plots"
for d in (REND, PLOTS): os.makedirs(d, exist_ok=True)

def db(x): return 10 ** (np.asarray(x) / 20.0)
def todb(x): return 20 * np.log10(np.maximum(np.abs(x), 1e-12))
def m2f(m): return 440.0 * 2 ** ((np.asarray(m, float) - 69) / 12)
def f2m(f): return 69 + 12 * np.log2(np.maximum(f, 1e-6) / 440.0)
NOTE = {"C":0,"D":2,"E":4,"F":5,"G":7,"A":9,"B":11}
def n2m(s):
    s = s.strip(); p = NOTE[s[0].upper()]; i = 1
    while i < len(s) and s[i] in "#b": p += 1 if s[i] == "#" else -1; i += 1
    return p + 12 * (int(s[i:]) + 1)

def load(path, sr=SR, mono=False):
    try: x, r = so.read(path, dtype="float32", always_2d=True)
    except Exception:
        raw = subprocess.run(["ffmpeg","-v","error","-i",path,"-f","f32le","-ac","2","-ar",str(sr),"-"],capture_output=True).stdout
        x = np.frombuffer(raw, np.float32).reshape(-1, 2); r = sr
    if r != sr: x = sg.resample_poly(x, sr // math.gcd(sr, r), r // math.gcd(sr, r), axis=0).astype(np.float32)
    if x.shape[1] == 1: x = np.repeat(x, 2, 1)
    x = x[:, :2]
    return x.mean(1) if mono else x

def save(name, x, sr=SR):
    p = name if name.startswith("/") else f"{REND}/{name}.wav"
    os.makedirs(os.path.dirname(p), exist_ok=True); so.write(p, np.asarray(x, np.float32), sr, subtype="FLOAT"); return p

# ---------- filters ----------
def sos(kind, f, order=2): return sg.butter(order, np.clip(np.asarray(f, float) / (SR / 2), 1e-5, .999), kind, output="sos")
def lp(x, f, o=2): return sg.sosfilt(sos("low", f, o), x, axis=0)
def hp(x, f, o=2): return sg.sosfilt(sos("high", f, o), x, axis=0)
def bp(x, a, b, o=2): return sg.sosfilt(sos("band", [a, b], o), x, axis=0)
def _rbj(kind, f, g, q):
    A = 10 ** (g / 40); w = 2 * np.pi * f / SR; al = np.sin(w) / (2 * q); c = np.cos(w); s = 2 * np.sqrt(A) * al
    if kind == "peak": b = [1 + al * A, -2 * c, 1 - al * A]; a = [1 + al / A, -2 * c, 1 - al / A]
    elif kind == "low": b = [A*((A+1)-(A-1)*c+s), 2*A*((A-1)-(A+1)*c), A*((A+1)-(A-1)*c-s)]; a = [(A+1)+(A-1)*c+s, -2*((A-1)+(A+1)*c), (A+1)+(A-1)*c-s]
    elif kind == "high": b = [A*((A+1)+(A-1)*c+s), -2*A*((A-1)+(A+1)*c), A*((A+1)+(A-1)*c-s)]; a = [(A+1)-(A-1)*c+s, 2*((A-1)-(A+1)*c), (A+1)-(A-1)*c-s]
    elif kind == "res": b = [al, 0, -al]; a = [1 + al, -2 * c, 1 - al]
    return np.array(b) / a[0], np.array(a) / a[0]
def eq(x, *bands):
    for k, f, g, q in bands:
        b, a = _rbj(k, f, g, q); x = sg.lfilter(b, a, x, axis=0)
    return x
def reson(x, f, q): b, a = _rbj("res", f, 0, q); return sg.lfilter(b, a, x, axis=0)

@njit(cache=True, fastmath=True)
def svf(x, fc, q, mode, sr=44100.0):
    """time-varying state-variable filter, fc & q arrays; mode 0 lp 1 bp 2 hp"""
    y = np.empty_like(x); a = 0.0; b = 0.0
    for i in range(len(x)):
        g = np.tan(np.pi * min(max(fc[i], 10.0), sr * .45) / sr); k = 1.0 / q[i]
        a1 = 1.0 / (1.0 + g * (g + k)); a2 = g * a1; a3 = g * a2
        v3 = x[i] - b; v1 = a1 * a + a2 * v3; v2 = b + a2 * a + a3 * v3
        a = 2 * v1 - a; b = 2 * v2 - b
        y[i] = v2 if mode == 0 else (k * v1 if mode == 1 else x[i] - k * v1 - v2)
    return y
def tv(x, fc, q=.707, mode="lp"):
    n = len(x); fc = np.broadcast_to(np.asarray(fc, float), (n,)).copy(); q = np.broadcast_to(np.asarray(q, float), (n,)).copy()
    m = {"lp":0,"bp":1,"hp":2}[mode]; x = np.asarray(x, float)
    if x.ndim == 2: return np.stack([svf(x[:, c].copy(), fc, q, m) for c in range(x.shape[1])], 1)
    return svf(x.copy(), fc, q, m)

# ---------- variable-rate windowed-sinc interpolation ----------
_T, _P = 16, 512
def _sinctab():
    t = np.zeros((_P + 1, _T))
    for p in range(_P + 1):
        k = np.arange(_T) - (_T // 2 - 1) - p / _P
        t[p] = np.sinc(k) * np.kaiser(2 * 4096 + 1, 7.5)[np.clip(((k / (_T / 2)) * 4096 + 4096).round().astype(int), 0, 8192)]
        t[p] /= t[p].sum()
    return t
TAB = _sinctab()
@njit(cache=True, fastmath=True)
def _interp(x, pos, tab):
    n = len(pos); C = x.shape[1]; y = np.zeros((n, C), np.float32); N = len(x)
    for i in range(n):
        p = pos[i]; k = int(p); fr = (p - k) * 512.0; j = int(fr); w = fr - j; b = k - 7
        if b < 0 or b + 16 > N: continue
        for c in range(C):
            s = 0.0
            for t in range(16): s += x[b + t, c] * (tab[j, t] * (1 - w) + tab[j + 1, t] * w)
            y[i, c] = s
    return y
def interp(x, pos):
    x = np.asarray(x, np.float32); one = x.ndim == 1
    if one: x = x[:, None]
    y = _interp(np.ascontiguousarray(x), np.asarray(pos, np.float64), TAB); return y[:, 0] if one else y
def pitch(x, semis):
    """resample by constant (or array) semitone shift; length follows"""
    if np.isscalar(semis):
        r = 2 ** (semis / 12)
        if r > 1.02: x = lp(x, min(20000, SR * .47 / r), 4)
        return interp(np.pad(x, [(8, 8)] + [(0, 0)] * (x.ndim - 1)), 8 + np.arange(int(len(x) / r)) * r)
    r = 2 ** (np.asarray(semis) / 12); return interp(np.pad(x, [(8, 8)] + [(0, 0)] * (x.ndim - 1)), 8 + np.cumsum(r) - r[0])

# ---------- noise, envelopes ----------
def rng(seed): return np.random.default_rng(seed)
def T(d): return np.arange(int(round(d * SR))) / SR
def white(n, r): return r.standard_normal(n)
def pink(n, r, a=1.0):
    X = sf.rfft(r.standard_normal(n)); f = np.maximum(sf.rfftfreq(n, 1 / SR), 8); X *= (f / 100) ** (-a / 2); X[0] = 0
    y = sf.irfft(X, n); return y / (y.std() + 1e-12)
def wander(n, r, hz, lo=0., hi=1.):
    """smooth random curve, about hz changes per second, between lo and hi"""
    k = max(4, int(n / SR * hz) + 4); p = r.random(k); from scipy.interpolate import PchipInterpolator
    return lo + (hi - lo) * PchipInterpolator(np.linspace(0, n, k), p)(np.arange(n))
def env(n, pts, curve="lin"):
    """pts [(sec, val)...]"""
    t = np.arange(n) / SR; xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    if curve == "exp": return np.exp(np.interp(t, xs, np.log(np.maximum(ys, 1e-5)))) * (1 if min(ys) > 1e-5 else 1)
    if curve == "cos":
        i = np.clip(np.searchsorted(xs, t, "right") - 1, 0, len(xs) - 2); x0 = np.array(xs)[i]; x1 = np.array(xs)[i + 1]
        u = np.clip((t - x0) / np.maximum(x1 - x0, 1e-9), 0, 1); u = .5 - .5 * np.cos(np.pi * u); y = np.array(ys, float); return y[i] + (y[i + 1] - y[i]) * u
    return np.interp(t, xs, ys)
def fade(x, a=.005, b=.02):
    x = np.array(x, float); na = min(len(x), int(a * SR)); nb = min(len(x), int(b * SR)); s = (slice(None),) + (None,) * (x.ndim - 1)
    if na: x[:na] *= (.5 - .5 * np.cos(np.pi * np.arange(na) / na))[s]
    if nb: x[-nb:] *= (.5 + .5 * np.cos(np.pi * np.arange(nb) / nb))[s]
    return x
def norm(x, peak=-3): return x * (db(peak) / (np.abs(x).max() + 1e-12))
def add(buf, x, t, g=1.0):
    i = int(round(t * SR)); j = 0
    if i < 0: j = -i; i = 0
    n = min(len(buf) - i, len(x) - j)
    if n > 0:
        if buf.ndim == 2 and x.ndim == 1: buf[i:i + n] += (x[j:j + n] * g)[:, None]
        else: buf[i:i + n] += x[j:j + n] * g
def mixto(n, items):
    """[(x, t, gain_db)] -> mono/stereo buffer of n seconds"""
    st = any(np.ndim(i[0]) == 2 for i in items); b = np.zeros((int(n * SR), 2) if st else int(n * SR))
    for x, t, g in items: add(b, x, t, db(g))
    return b
def st(x, pan=0.):
    """mono -> stereo, constant power pan -1..1"""
    a = (pan + 1) * np.pi / 4; return np.stack([x * np.cos(a), x * np.sin(a)], 1) * 1.0
def mono(x): return x if x.ndim == 1 else x.mean(1)
def sat(x, d=1.0): return np.tanh(x * d) / np.tanh(d)

# ---------- loudness ----------
def _kw():
    K = np.tan(np.pi * 1681.974450955533 / SR); Q = .7071752369554196; Vh = 10 ** (3.999843853973347 / 20); Vb = Vh ** .4996667741545416; a0 = 1 + K / Q + K * K
    b1 = [(Vh + Vb * K / Q + K * K) / a0, 2 * (K * K - Vh) / a0, (Vh - Vb * K / Q + K * K) / a0]; a1 = [1, 2 * (K * K - 1) / a0, (1 - K / Q + K * K) / a0]
    K = np.tan(np.pi * 38.13547087602444 / SR); Q = .5003270373238773; d = 1 + K / Q + K * K; return b1, a1, [1, -2, 1], [1, 2 * (K * K - 1) / d, (1 - K / Q + K * K) / d]
_KW = _kw()
def kweight(x):
    b1, a1, b2, a2 = _KW; return sg.lfilter(b2, a2, sg.lfilter(b1, a1, x, axis=0), axis=0)
def lufs(x):
    x = np.asarray(x, float); x = x[:, None] if x.ndim == 1 else x
    y = kweight(x) ** 2; n = int(.4 * SR); h = int(.1 * SR)
    if len(y) < n: return -.691 + 10 * np.log10(y.mean(0).sum() + 1e-12)
    c = np.concatenate([np.zeros((1, y.shape[1])), np.cumsum(y, 0)]); i = np.arange(0, len(y) - n + 1, h)
    p = ((c[i + n] - c[i]) / n).sum(1); L = -.691 + 10 * np.log10(p + 1e-12); g = p[L > -70]
    if not len(g): return -70.
    g2 = g[(-.691 + 10 * np.log10(g)) > (-.691 + 10 * np.log10(g.mean()) - 10)]
    return -.691 + 10 * np.log10(g2.mean())
def momentary_max(x):
    x = np.asarray(x, float); x = x[:, None] if x.ndim == 1 else x; y = kweight(x) ** 2; n = min(int(.4 * SR), len(y))
    c = np.concatenate([np.zeros((1, y.shape[1])), np.cumsum(y, 0)]); i = np.arange(0, len(y) - n + 1, int(.05 * SR) or 1)
    return -.691 + 10 * np.log10((((c[i + n] - c[i]) / n).sum(1)).max() + 1e-12)
def tpeak(x):
    return 20 * np.log10(np.abs(sg.resample_poly(np.asarray(x, float), 4, 1, axis=0)).max() + 1e-12)
def limiter(x, ceil=-1.2, look=.004, rel=.12, gain=False):
    """look-ahead limiter; transparent for a few dB"""
    c = db(ceil); a = np.abs(x) if x.ndim == 1 else np.abs(x).max(1)
    up = np.abs(sg.resample_poly(x, 2, 1, axis=0)); up = up if up.ndim == 1 else up.max(1); a = np.maximum(a, np.maximum(up[::2][:len(a)], up[1::2][:len(a)]))
    if a.max() <= c: return np.ones(len(x)) if gain else x
    g = np.minimum(1, c / np.maximum(a, 1e-9)); L = int(look * SR)
    from scipy.ndimage import minimum_filter1d, uniform_filter1d
    g = minimum_filter1d(g, 2 * L + 1); g = _rel(g, math.exp(-1 / (rel * SR))); g = uniform_filter1d(g, L)
    if gain: return g
    return x * (g if x.ndim == 1 else g[:, None])
@njit(cache=True)
def _rel(g, k):
    y = g.copy(); s = 1.0
    for i in range(len(g)): s = min(g[i], 1 - (1 - s) * k); y[i] = s
    return y
def comp(x, thr=-20, ratio=2.5, att=.01, rel=.15, makeup=0):
    a = np.abs(x) if x.ndim == 1 else np.abs(x).max(1); e = _follow(a, math.exp(-1 / (att * SR)), math.exp(-1 / (rel * SR)))
    g = db(np.minimum(0, (thr - todb(e)) * (1 - 1 / ratio)) + makeup); return x * (g if x.ndim == 1 else g[:, None])
@njit(cache=True)
def _follow(a, ka, kr):
    y = np.empty_like(a); s = 0.0
    for i in range(len(a)):
        k = ka if a[i] > s else kr; s = a[i] + (s - a[i]) * k; y[i] = s
    return y

# ---------- space ----------
def make_ir(name="hall", seed=7):
    """Synthetic rooms. Early cluster from an image-source-like scatter, then a diffuse tail whose decay time falls with frequency.
    hall: big stone nave. valley: open mountains, late soft returns. room: a timber hearth-room. crypt: small dark stone."""
    r = rng(seed); P = {"hall":(3.4,2.7,1.15,.022,.075,34,.9), "valley":(5.6,4.1,1.3,.045,.16,18,.7), "room":(.75,.6,.35,.004,.018,26,1.), "crypt":(2.0,1.6,.6,.009,.03,30,1.)}[name]
    rl, rm, rh, pre, build, nref, ew = P; n = int((max(rl, rm) * 1.15 + .3) * SR); t = np.arange(n) / SR; out = np.zeros((n, 2))
    edges = [20, 90, 180, 360, 720, 1400, 2800, 5600, 11000, 19000]; rt = np.interp(np.log2([45, 130, 260, 520, 1000, 2000, 4000, 8000, 14000]), np.log2([60, 300, 1000, 4000, 12000]), [rl, rl * .97, rm, (rm + rh) / 2 * .8, rh * .75])
    for c in range(2):
        w = r.standard_normal(n); w2 = np.zeros(n)
        for i in range(9): w2 += bp(w, edges[i], edges[i + 1], 2) * 10 ** (-3 * t / rt[i]) * [1.05,1.05,1,1,.95,.8,.55,.33,.18][i]
        on = 1 - np.exp(-np.maximum(t - pre, 0) / build); w2 *= on; out[:, c] += w2 / np.sqrt((w2 ** 2).sum())
    if name == "valley":
        for k in range(7):                                  # far rock faces answering
            d = .32 + .21 * k + r.random() * .12; L = int(.22 * SR); b = r.standard_normal((L, 2)) * np.hanning(L)[:, None]; b = lp(hp(b, 180), 2600 / (1 + .35 * k), 2)
            i = int(d * SR); p = r.uniform(-.8, .8); b *= np.array([np.sqrt((1 - p) / 2), np.sqrt((1 + p) / 2)]) / np.sqrt((b ** 2).sum()) * .33 * .74 ** k; out[i:i + L] += b[:max(0, n - i)]
    er = np.zeros((n, 2))
    for k in range(nref):
        d = pre * .35 + (r.random() ** 1.4) * build * 1.3; p = r.uniform(-1, 1); a = .8 * np.exp(-d / (build * .9)) * r.choice([-1, 1]); i = int(d * SR); L = 90
        h = np.zeros(L); h[0] = 1; h = lp(h, r.uniform(2500, 7000), 1); er[i:i + L, 0] += a * h * np.sqrt((1 - p) / 2); er[i:i + L, 1] += a * h * np.sqrt((1 + p) / 2)
    er /= np.sqrt((er ** 2).sum() / 2); out = out + ew * .55 * er
    return (out / np.sqrt((out ** 2).sum() / 2)).astype(np.float64)
_IR = {}
def reverb(x, name="hall", hpf=140, lpf=9000):
    """returns wet only, unit-energy IR; length = len(x)+len(ir)"""
    if name not in _IR: _IR[name] = make_ir(name)
    ir = _IR[name]; x = st(x) * 1.0 if x.ndim == 1 else x; x = lp(hp(x, hpf, 1), lpf, 1)
    return np.stack([sg.oaconvolve(x[:, c], ir[:, c]) for c in range(2)], 1)
def wet(x, name="hall", mix=-14, tail=None, hpf=140, lpf=9000):
    w = reverb(x, name, hpf, lpf); m1 = x.ndim == 1; d = np.zeros((len(w), 2)); d[:len(x)] += (x[:, None] if m1 else x); y = d + w * db(mix)
    if tail is not None: y = fade(y[:len(x) + int(tail * SR)], 0, min(tail * .7, 1.5))
    return y.mean(1) if m1 else y
def shape_tail(x, L, tail, f=2.5):
    """cut to L+tail seconds with a long cosine so the ring-out never ends in a click"""
    n = int((L + tail) * SR); x = np.pad(x, [(0, max(0, n - len(x)))] + [(0, 0)] * (x.ndim - 1))[:n]; return fade(x, 0, f)

# ---------- seamless loop for textures: file is [loopLen + overlap]; engine starts the next pass at loopLen ----------
def loopify(x, L, ov):
    """crossfade-ready file: fade-in over ov at head, fade-out over ov at tail, equal power. Retrigger at L."""
    n = int(L * SR); o = int(ov * SR); x = np.array(x[:n + o], float); u = np.arange(o) / o; s = (slice(None),) + (None,) * (x.ndim - 1)
    x[:o] *= np.sin(u * np.pi / 2)[s]; x[n:n + o] *= np.cos(u * np.pi / 2)[s][: len(x) - n]; return x

def spec(x, path, title="", fmax=16000, extra=None):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    m = mono(np.asarray(x, float)); f, t, S = sg.spectrogram(m, SR, nperseg=2048, noverlap=1536, window="hann")
    fig, ax = plt.subplots(2, 1, figsize=(12, 6), height_ratios=[1, 3], sharex=True); tt = np.arange(len(m)) / SR; k = max(1, len(m) // 6000)
    ax[0].plot(tt[::k], m[::k], lw=.4); ax[0].set_title(title, fontsize=9); ax[1].pcolormesh(t[::max(1, len(t) // 1200)], f, (10 * np.log10(S + 1e-12))[:, ::max(1, len(t) // 1200)], vmin=-110, vmax=-35, shading="nearest", cmap="magma")
    ax[1].set_yscale("symlog", linthresh=400, linscale=.6); ax[1].set_ylim(30, fmax); fig.tight_layout(); fig.savefig(path, dpi=75); plt.close(fig)
