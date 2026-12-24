"""Sample bank. Every sample is trimmed to its true onset, measured for real pitch (names are not trusted) and level."""
from common import *
import glob, re, pickle
VS, VC, SZ = SRC + "/vsco/", SRC + "/vcsl/", SRC + "/sfz/"
CACHE = W + "/cache"; os.makedirs(CACHE, exist_ok=True)

def detect(x, guess=None, lo=25, hi=2600):
    """fundamental in Hz by normalised autocorrelation on several windows, then refined on the harmonic comb. returns (hz, clarity, spread_cents)"""
    m = mono(x).astype(float); m = hp(m, 25); a = np.sqrt(sg.fftconvolve(m ** 2, np.ones(2048) / 2048, "same").clip(0)); 
    if len(m) < 3000: return 0., 0., 0.
    pk = np.argmax(a); base = max(0, min(pk, len(m) - 9000)); N = 8192 if (guess is None or guess > 60) else 16384; res = []
    ss = [base + int(k * SR * .12) for k in range(1, 9)]; ss = [s for s in ss if s + N < len(m)] or [max(0, min(base, len(m) - N))]
    if guess: lo, hi = guess / 2 ** (1.5), guess * 2 ** 1.5
    for s in ss:
        w = m[s:s + N]; 
        if len(w) < N: w = np.pad(w, (0, N - len(w)))
        w = w * np.hanning(N); F = np.abs(sf.rfft(w, 2 * N)) ** 2; ac = sf.irfft(F); ww = sf.irfft(np.abs(sf.rfft(np.hanning(N), 2 * N)) ** 2); ac = ac[:N] / np.maximum(ww[:N], ww[0] * .05); ac /= ac[0] + 1e-12
        l0, l1 = int(SR / hi), min(int(SR / lo), N * 3 // 4); r = ac[l0:l1]
        if len(r) < 3: continue
        loc = np.where((r[1:-1] > r[:-2]) & (r[1:-1] >= r[2:]))[0] + 1
        if not len(loc): continue
        if r[loc].max() <= 0: continue
        good = loc[r[loc] > .9 * r[loc].max()]; j = good[0] + l0
        y0, y1, y2 = ac[j - 1], ac[j], ac[j + 1]; d = .5 * (y0 - y2) / (y0 - 2 * y1 + y2 + 1e-12); f0 = SR / (j + d)
        # refine: weighted partial frequencies
        S = np.abs(sf.rfft(w, 4 * N)); df = SR / (4 * N); num = den = 0.
        for h in range(1, 9):
            c = f0 * h / df; b = int(max(2, .02 * c)); i0 = int(c) - b; i1 = int(c) + b + 2
            if i1 >= len(S) - 1: break
            q = i0 + np.argmax(S[i0:i1]); 
            if q in (i0, i1 - 1): continue
            al, be, ga = np.log(S[q - 1:q + 2] + 1e-12); d = .5 * (al - ga) / (al - 2 * be + ga); wgt = S[q] * h; num += wgt * (q + d) * df / h; den += wgt
        res.append((num / den if den else f0, r[loc].max()))
    if not res: return 0., 0., 0.
    f = np.array([q[0] for q in res]); c = np.array([q[1] for q in res]); med = np.median(f); ok = np.abs(1200 * np.log2(f / med)) < 80; ok = ok if ok.any() else np.ones(len(f), bool)
    return float(np.median(f[ok])), float(np.median(c)), float(1200 * np.log2(f[ok].max() / f[ok].min()))

def refine(x, f0, span=90):
    """centre pitch from a long averaged spectrum: slide a harmonic comb +-span cents and take the best fit (robust for sections with vibrato)"""
    m = mono(x).astype(float); a = int(.12 * SR); m = m[a: a + int(3.5 * SR)] if len(m) > a + 8000 else m; N = 32768 if f0 < 1200 else 16384
    if len(m) < N: m = np.pad(m, (0, N - len(m)))
    f, P = sg.welch(m, SR, "hann", N, N * 3 // 4); A = np.sqrt(P); cs = np.arange(-span, span + 1, 2.); sc = np.zeros(len(cs)); H = [h for h in range(1, 11) if f0 * h < 9000]
    for h in H:
        c = f0 * h * 2 ** (cs[:, None] / 1200 + np.linspace(-9, 9, 7)[None] / 1200); v = np.interp(c, f, A).mean(1); w = np.interp(f0 * h * 2 ** (np.linspace(-300, 300, 80) / 1200), f, A).mean(); sc += np.log1p(3 * v / (w + 1e-15)) * (v.max() / (A.max() + 1e-15)) ** .5
    k = int(np.argmax(sc)); 
    if 0 < k < len(cs) - 1: d = .5 * (sc[k - 1] - sc[k + 1]) / (sc[k - 1] - 2 * sc[k] + sc[k + 1] - 1e-12)
    else: d = 0
    return f0 * 2 ** ((cs[k] + d * 2) / 1200), float(sc[k] / (np.median(sc) + 1e-9))

def onset(x, thr=.06):
    a = np.abs(mono(x)); e = sg.lfilter([.004], [1, -.996], a[::-1])[::-1]; e = np.maximum(e, 0); k = np.argmax(e[: int(3 * SR)] > thr * e[: int(4 * SR)].max()); return max(0, k - int(.004 * SR))

def name_midi(b, shift=0):
    m = re.search(r"(?<![A-Za-z])([A-Ga-g])(#|b)?(-?\d)(?![0-9])", b); 
    return n2m(m.group(1).upper() + (m.group(2) or "") + m.group(3)) + shift if m else None

def build(key, pats, shift=0, kind="sus", layers=None, pitched=True, maxlen=None, hpf=None, tone_tol=1.6):
    """layers: function(basename)->float 0..1 loudness layer"""
    p = f"{CACHE}/{key}.pkl"
    if os.path.exists(p): return pickle.load(open(p, "rb"))
    fs = sorted(sum([glob.glob(q, recursive=True) for q in pats], [])); out = []
    for f in fs:
        b = os.path.basename(f)
        try: x = load(f)
        except Exception as e: print("bad", b, e); continue
        if np.abs(x).max() < 1e-4 or len(x) < 2000: continue
        x = x - x.mean(0); o = onset(x); x = x[o:]
        if maxlen: x = fade(x[: int(maxlen * SR)], 0, .3)
        if hpf: x = hp(x, hpf)
        g = name_midi(b, shift); hz = cl = sp = 0.
        if pitched:
            hz, cl, sp = detect(x, m2f(g) if g is not None else None); mm = float(f2m(hz)) if hz else g
            if g is not None:
                d = mm - g; k = round(d / 12) * 12
                if abs(d - k) > tone_tol: base = g; flag = "NAME"            # detector disagrees with a clear name: centre the search on the name, and report it
                elif k and cl < .8: base = g; flag = "OCT"
                else: base = g + k; flag = ""
                mm = float(f2m(refine(x, float(m2f(base)))[0]))
            else: flag = ""
        else: mm = None; flag = ""
        a = mono(x); e = np.sqrt(sg.fftconvolve(a.astype(float) ** 2, np.ones(4410) / 4410, "same").clip(0)); pk = e.max()
        # sustain region: above 35% of robust peak, excluding attack
        th = .3 * np.percentile(e, 90); idx = np.where(e > th)[0]; end = int(idx[-1]) if len(idx) else len(x)
        lv = float(-.691 + 10 * np.log10((kweight(x[int(.15 * SR): max(int(.3 * SR), min(end, int(3 * SR)))].astype(float)) ** 2).mean(0).sum() + 1e-12)) if kind == "sus" else float(momentary_max(x[: int(1.2 * SR)]))
        out.append(dict(name=b, midi=mm, x=x.astype(np.float32), end=end, lv=lv, layer=(layers(b) if layers else .5), clar=cl, spread=sp, flag=flag, guess=g))
    if pitched and len(out) > 3 and all(q["guess"] is not None for q in out):      # a library is consistent about octaves: take the majority and re-measure the outliers
        ks = [round((q["midi"] - q["guess"]) / 12) * 12 for q in out if q["flag"] != "NAME"] or [0]; k = max(set(ks), key=ks.count)
        for q in out:
            if abs(q["midi"] - q["guess"] - k) > .7:
                q["midi"] = float(f2m(refine(q["x"], float(m2f(q["guess"] + k)))[0])); q["flag"] += "*"
        for q in out: q["guess"] += k
    if key.startswith("tagel"):                                                  # 0.2 s plucks: too short for a comb fit to be trusted beyond +-45 cents
        for q in out:
            if abs(q["midi"] - q["guess"]) > .45: q["midi"] = float(q["guess"]); q["flag"] = "SHORT"
    if key == "timp":                                                            # drums carry no note names: principal tone = strongest low partial, median over all strokes on one drum
        grp = {}
        for q in out:
            m = mono(q["x"]).astype(float)[int(.08 * SR): int(1.6 * SR)]; F = np.abs(sf.rfft(m * np.hanning(len(m)), 1 << 18)); f = sf.rfftfreq(1 << 18, 1 / SR); b = (f > 58) & (f < 240); q["midi"] = float(f2m(f[b][np.argmax(F[b])])); grp.setdefault(q["name"].split("_")[0], []).append(q)
        for g in grp.values():
            md = float(np.median([q["midi"] for q in g]))
            for q in g: q["spread"] = q["midi"] - md; q["midi"] = md
        out = [q for q in out if abs(q["spread"]) < .6 and q["name"].split("_")[0] not in ("Timpani2A", "Timpani3A")]
    pickle.dump(out, open(p, "wb"), protocol=4); return out

def vl(m, dflt=.5):
    def f(b):
        for k, v in m.items():
            if re.search(k, b): return v
        return dflt
    return f
V2 = vl({"_v1":.25, "_v2":.8, "_v3":.9, "_v4":1.}); V3 = vl({"_v1":.2, "_v2":.55, "_v3":.85, "_v4":1., "_v5":1.})
S = "Strings/"; B = "Brass/"; WW = "Woodwinds/"
DEF = {
 "vn_sus": ([VS + S + "Violin Section/susVib/*.wav"], 12, "sus", V2), "vn_spic": ([VS + S + "Violin Section/Spic/*.wav"], 12, "hit", V2), "vn_trem": ([VS + S + "Violin Section/Trem/*.wav"], 12, "sus", V2),
 "va_sus": ([VS + S + "Viola Section/susvib/*.wav"], 12, "sus", V2), "va_spic": ([VS + S + "Viola Section/spic/*.wav"], 12, "hit", V2), "va_trem": ([VS + S + "Viola Section/trem/*.wav"], 12, "sus", V2),
 "vc_sus": ([VS + S + "Cello Section/susvib/*.wav"], 12, "sus", V2), "vc_spic": ([VS + S + "Cello Section/spic/*.wav"], 12, "hit", V2), "vc_trem": ([VS + S + "Cello Section/trem/*.wav"], 12, "sus", V2), "vc_pizz": ([VS + S + "Cello Section/pizzT/*.wav"], 12, "hit", V2),
 "cb_sus": ([VS + S + "Solo Contrabass/SusVib/*.wav", VS + S + "Solo Contrabass/SusNV/*.wav"], 12, "sus", V2), "cb_spic": ([VS + S + "Solo Contrabass/Spic/*.wav"], 12, "hit", V2), "cb_pizz": ([VS + S + "Solo Contrabass/Pizz/*.wav"], 12, "hit", V2), "cb_trem": ([VS + S + "Solo Contrabass/Trem/*.wav"], 12, "sus", V2),
 "sv_sus": ([VS + S + "Solo Violin/Arco Vib/*.wav"], 0, "sus", vl({"_p\\.":.25, "_f\\.":.8})),
 "harp": ([VS + S + "Harp/*.wav"], 0, "hit", None), "fharp": ([VC + "Chordophones/Composite Chordophones/Folk Harp/*.wav"], 12, "hit", V3),
 "hn_sus": ([VS + B + "F Horn/sus/*.wav"], 12, "sus", V3), "hn_stac": ([VS + B + "F Horn/stac/*.wav"], 12, "hit", V3),
 "tb_sus": ([VS + B + "Tenor Trombone/sus/*.wav"], 12, "sus", V3), "tb_stac": ([VS + B + "Tenor Trombone/stac/*.wav"], 12, "hit", V3),
 "tu_sus": ([VS + B + "Tuba/sus/*.wav"], 12, "sus", V3), "tu_stac": ([VS + B + "Tuba/stac/*.wav"], 12, "hit", V3), "tp_sus": ([VS + B + "Trumpet/sus/*.wav"], 12, "sus", V3),
 "fl_sus": ([VS + WW + "Flute/susvib/*.wav"], 12, "sus", None), "fl_exp": ([VS + WW + "Flute/expvib/*.wav"], 12, "sus", None), "fl_nv": ([VS + WW + "Flute/susNV/*.wav"], 12, "sus", None),
 "ob_sus": ([VS + WW + "Oboe/Vib/*.wav"], 12, "sus", V3), "cl_sus": ([VS + WW + "Clarinet/susLong/*.wav"], 12, "sus", V3), "bn_sus": ([VS + WW + "Bassoon/sus/*.wav"], 12, "sus", V3),
 "brec": ([VC + "Aerophones/Edge-blown Aerophones/Baroque Bass Recorder/SusVib/*.wav"], 0, "sus", None), "brec_nv": ([VC + "Aerophones/Edge-blown Aerophones/Baroque Bass Recorder/Sustain/*.wav"], 0, "sus", None),
 "trec": ([VC + "Aerophones/Edge-blown Aerophones/Baroque Tenor Recorder/SusVib/*.wav"], 0, "sus", None), "trec_nv": ([VC + "Aerophones/Edge-blown Aerophones/Baroque Tenor Recorder/Sustain/*.wav"], 0, "sus", None), "arec": ([VC + "Aerophones/Edge-blown Aerophones/Baroque Alto Recorder/SusVib/*.wav"], 0, "sus", None),
 "psal_bow": ([VC + "Chordophones/Zithers/Psaltery, Bowed and Plucked/LongBow/*.wav"], 0, "sus", None), "psal_pl": ([VC + "Chordophones/Zithers/Psaltery, Bowed and Plucked/Pluck/*.wav"], 0, "hit", None),
 "wine": ([VC + "Idiophones/Friction Idiophones/Wine Glasses/Sustains/Slow/*.wav"], 0, "sus", None), "vibow": ([VC + "Idiophones/Struck Idiophones/Vibraphone/Bowed/*.wav"], 12, "sus", None),
 "chimes": ([VC + "Idiophones/Struck Idiophones/Hand Chimes/*.wav"], 0, "hit", None), "tub": ([VC + "Idiophones/Struck Idiophones/Tubular Bells 1/*.wav"], 12, "hit", vl({"_pp?_":.3, "_ff?f?_":.9})), "glock": ([VC + "Idiophones/Struck Idiophones/Glockenspiel/*.wav"], 0, "hit", vl({"soft":.25, "medium":.55, "loud":.9})),
 "organ": ([VC + "Aerophones/Edge-blown Aerophones/Pipe Organ/Quiet/*.wav"], 12, "sus", None), "organ_ped": ([VC + "Aerophones/Edge-blown Aerophones/Pipe Organ/Quiet Pedal/*.wav"], 12, "sus", None),
 "tagel_f": ([SZ + "Karoryfer.HorsePulse/Samples/f/*.wav"], -12, "hit", None), "tagel_mp": ([SZ + "Karoryfer.HorsePulse/Samples/mp/*.wav"], -12, "hit", None), "tagel_p": ([SZ + "Karoryfer.HorsePulse/Samples/p/*.wav"], -12, "hit", None),
 "lyre_f": ([SZ + "cithara-barbarica/Samples/finger/*.wav"], 0, "hit", None), "lyre_n": ([SZ + "cithara-barbarica/Samples/nail/*.wav"], 0, "hit", None),
 "erhu_st": ([SZ + "aliexpress-erhu/Samples/st/*.wav"], 0, "sus", None), "erhu": ([SZ + "aliexpress-erhu/Samples/sus/*.wav"], 0, "sus", None),
 "scello": ([SZ + "karoryfer-bigcat.cello/Samples/sus/*.wav"], 0, "sus", vl({"_p_":.2, "_mp_":.4, "_mf_":.6, "_f_":.85, "_ff":1.})),
 "timp": ([VC + "Membranophones/Struck Membranophones/Timpani 2/Hit/*.wav"], 0, "hit", vl({"_v2":.3, "_v3":.6, "_v5":1.})),
 "didge": ([VC + "Aerophones/Lip Aerophones/Didgeridoo/*.wav"], 0, "sus", None),
}
_L = {}
def get(k):
    if k not in _L: p, s, kd, l = DEF[k]; _L[k] = build(k, p, s, kd, l)
    return _L[k]
if __name__ == "__main__":
    for k in sys.argv[1:] or DEF:
        s = get(k)
        if not s: print(k, "EMPTY"); continue
        m = [q["midi"] for q in s if q["midi"]]
        off = [round(1200 * (q["midi"] - q["guess"]) / 12) for q in s if q["midi"] and q["guess"] is not None]
        print(f"{k:9s} n={len(s):3d} range {min(m):.1f}-{max(m):.1f}  len {np.median([len(q['x']) for q in s])/SR:.1f}s end {np.median([q['end'] for q in s])/SR:.1f}s  lv {min(q['lv'] for q in s):.0f}..{max(q['lv'] for q in s):.0f}  cents vs name med {np.median(off):.0f} [{min(off)},{max(off)}] clar {np.median([q['clar'] for q in s]):.2f}  flags {[(q['name'],q['flag']) for q in s if q['flag']][:4]}")
