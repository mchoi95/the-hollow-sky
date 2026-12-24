"""One singer, close up. Every frame of the spectrum comes from a real baritone's sung 'ah' (CC0), re-shaped into other vowels and consonants and re-pitched with WORLD.
Consonants are articulated: nasals, a tapped r, l, v, breath h, and noise for s."""
from common import *
import voices, bank, glob, pickle, pyworld as pw
from voices import FP, FR, vowel, analyse
from scipy.ndimage import gaussian_filter1d, uniform_filter1d
def real():
    p = W + "/cache/solo.pkl"
    if os.path.exists(p): return pickle.load(open(p, "rb"))
    o = []
    for f in sorted(glob.glob(SRC + "/sfz/legato_vocal_tutorial/Samples/vowel_sustain/a/*.wav")):
        x = load(f, mono=True).astype(np.float64); f0, sp, ap, t = analyse(x, 65); i0, i1 = 70, len(f0) - 200; ok = (f0[i0:i1] > 0)
        if ok.mean() < .95 or i1 - i0 < 200: continue
        f = f0[i0:i1].copy(); f[f <= 0] = np.median(f[f > 0]); L = 10 * np.log10(sp[i0:i1] + 1e-14); L -= L[:, (FR > 100) & (FR < 4000)].mean(1)[:, None]; mid = float(np.median(f2m(f))); dv = 100 * (f2m(f) - mid); dv = np.clip(dv - gaussian_filter1d(dv, 120), -45, 45); o.append((mid, L.astype(np.float32), ap[i0:i1].astype(np.float32), dv))
    o.sort(key=lambda q: q[0]); pickle.dump(o, open(p, "wb")); return o
voices.VSH.update({"n":((280, 1450, 2450, 3300), -17, -12), "l":((370, 1150, 2650, 3350), -7, -4), "r":((440, 1250, 1850, 3200), -4, -3), "v":((320, 820, 2200, 3200), -15, -8)})
CON = {"n":(.075, -6.5), "m":(.08, -7.5), "l":(.065, -4.5), "r":(.075, -4), "v":(.065, -9), "h":(.07, -11), "s":(.10, -60), "":(0, 0), "g":(.07, -30), "d":(.05, -30), "t":(.07, -60), "k":(.08, -60)}
def parse(s):
    i = 0
    while s[i] not in "aoueiy": i += 1
    j = i
    while j < len(s) and s[j] in "aoueiy": j += 1
    return s[:i], s[i:j], s[j:]
def sing(lines, words, tp, secs, seed=1, k=.985, tr=0, dyn=None, vibd=17, breath=True, t0=0., style="folk"):
    R = real(); r = rng(seed); nf = int(secs * 1000 / FP) + 1; tt = np.arange(nf) * FP / 1000; mid = np.full(nf, np.nan); amp = np.zeros(nf); vib = np.zeros(nf); segs = []; noise = []; vt = lambda b: float(tp(b)) + t0
    for li, (ns, ws) in enumerate(zip(lines, words)):
        # group slurred notes under one syllable
        syl = []; cur = []
        for n in ns:
            cur.append(n)
            if not n.slur: syl.append(cur); cur = []
        if cur: syl.append(cur)
        if len(syl) != len(ws): raise ValueError(f"line {li+1}: {len(syl)} syllable groups, {len(ws)} words")
        a0, a1 = vt(ns[0].t), vt(ns[-1].t + ns[-1].d)
        if breath: noise.append(("breath", a0 - .46 - r.random() * .05, .36))
        prev = None
        for si, (g, w) in enumerate(zip(syl, ws)):
            on, vw, co = parse(w); s = vt(g[0].t) + r.normal(0, .010) + (.012 if si else 0); e = vt(g[-1].t + g[-1].d) - (0 if si < len(ws) - 1 else .10); cd = CON[on[:1]][0]; nx = parse(ws[si + 1])[0][:1] if si < len(ws) - 1 else ""; e2 = e - CON[nx][0] if si < len(ws) - 1 else e
            st_ = .55 + .45 * np.sin(np.pi * np.clip((s - a0) / (a1 - a0) * .82 + .14, 0, 1)); st_ += .09 if abs(g[0].t % 3) < .01 else -.03
            if si == len(ws) - 1: st_ -= .06
            segs.append(dict(on=on[:1], v=vw, co=co, s=s, e=e2, lev=st_, first=si == 0, last=si == len(ws) - 1, c0=s - cd))
            for ni, n in enumerate(g):
                p0 = vt(n.t) + (0 if ni else s - vt(g[0].t)); p1 = vt(n.t + n.d); i, j = int(max(0, (p0 - (cd if ni == 0 else 0)) / FP * 1000)), int(p1 / FP * 1000) + 4; q = n.m + tr + r.normal(0, .035); t = np.arange(j - i) * FP / 1000
                if prev is None: c = q - r.uniform(.6, 1.3) * np.exp(-t / .06)
                else: gl = .07 if ni == 0 else .055; c = q + (prev - q) / (1 + np.exp((t - gl * .7) / (gl * .2)))
                if style == "folk" and prev is not None and n.d >= 1.9 and r.random() < .3: c = c + 2.0 * np.exp(-((t - cd - .045) / .022) ** 2)         # a cut: the quick flick above the note
                j2 = min(nf, j); mid[i:j2] = c[: j2 - i]; L = p1 - p0; vib[i:j2] = (np.clip((t - .35) / .5, 0, 1) * np.clip(L - .5, 0, 1.2) / 1.2)[: j2 - i]; prev = q
    ok = ~np.isnan(mid); last = np.where(ok)[0]; m = np.interp(np.arange(nf), last, mid[ok]); m = gaussian_filter1d(m, 1.2)
    # frames from the real singer
    ph = 0; Lg = np.zeros((nf, len(FR))); ap = np.zeros((nf, len(FR))); dv = np.zeros(nf); wv = []; A = np.full(nf, -90.); apx = np.zeros(nf)
    ref = {}; mids = np.array([q[0] for q in R]); pos = {i: 37 * i for i in range(len(R))}
    def frames(i, n):
        N = len(R[i][1]); u = (pos[i] + np.arange(n)) % (2 * N - 2); u = np.where(u < N, u, 2 * N - 2 - u); pos[i] += n; return u
    target = [None] * nf; marks = []
    for sg_ in segs:                                                       # phone timeline: (start, end, shape, level, extra breath)
        lv = 22 * (sg_["lev"] - 1)
        if sg_["on"] and sg_["on"] not in "stk": marks.append((sg_["c0"], sg_["s"], {"h": sg_["v"][0], "g": "u", "d": "n"}.get(sg_["on"], sg_["on"]), lv + CON[sg_["on"]][1], .9 if sg_["on"] == "h" else (.3 if sg_["on"] == "v" else 0), sg_["on"]))
        elif sg_["on"]: noise.append(("s" if sg_["on"] == "s" else "t", sg_["c0"], CON[sg_["on"]][0]))
        cl = .085 if sg_["co"] else 0; vs = sg_["v"]; T0, T1 = sg_["s"], sg_["e"] - cl
        for q, vv in enumerate(vs): marks.append((T0 + (T1 - T0) * q / len(vs), T0 + (T1 - T0) * (q + 1) / len(vs), vv, lv, 0, ""))
        if sg_["co"]: marks.append((T1, sg_["e"] + (.05 if sg_["last"] else 0), sg_["co"][0], lv - 6, 0, ""))
    shapes = {s: None for s in {q[2] for q in marks}}; names = sorted(shapes); Wt = np.zeros((nf, len(names))); 
    for s, e, sh, lv, bx, c in marks:
        i, j = int(s / FP * 1000), min(nf, int(e / FP * 1000)); Wt[i:j] = 0; Wt[i:j, names.index(sh)] = 1; A[i:j] = lv; apx[i:j] = bx
        if c == "r": k0 = i + int((j - i) * .55); A[k0 - 2: k0 + 3] -= 11
        if c in "gdt" and c: A[i: j - 2] = lv - 30
    act = Wt.sum(1) > 0; idx = np.where(act)[0]; near = np.interp(np.arange(nf), idx, idx).round().astype(int); Wt = Wt[near]; Wt = gaussian_filter1d(Wt, 4.2, axis=0); Wt /= Wt.sum(1)[:, None] + 1e-9; Ae = gaussian_filter1d(np.maximum(A, -48), 3.0); apx = gaussian_filter1d(apx, 3)
    B = 400
    for b in range(0, nf, B):
        e = min(nf, b + B); mm = float(np.median(m[b:e])); i = int(np.argmin(np.abs(mids - np.clip(mm, mids[0], mids[-1])))); u = frames(i, e - b); base = R[i][1][u].astype(float); ap[b:e] = R[i][2][u]; dv[b:e] = R[i][3][u]; mbase = base.mean(0)
        for si, nme in enumerate(names):
            w = Wt[b:e, si]
            if w.max() > 1e-3: Lg[b:e] += w[:, None] * vowel(voices.warp(mbase, k), nme, k)[None]
        Lg[b:e] += np.clip(base - mbase, -6, 6) * .8
    Lg = gaussian_filter1d(Lg, .8, axis=0); lev = Ae; Lg += (np.clip((lev + 6) * .45, -7, 4))[:, None] * np.clip(np.log2(np.maximum(FR, 40) / 900), 0, 3)[None]; Lg -= 3.5 * np.clip((FR - 7000) / 3000, 0, 4)[None]
    vph = np.cumsum(5.3 * (1 + .05 * wander(nf, r, 1.2 * SR * FP / 1000 / 1, -1, 1)[:nf]) * FP / 1000) * 2 * np.pi if False else np.cumsum(np.full(nf, 5.35) * (1 + .06 * np.interp(np.arange(nf), np.linspace(0, nf, int(tt[-1]) + 3), r.uniform(-1, 1, int(tt[-1]) + 3)))) * FP / 1000 * 2 * np.pi
    f0 = m2f(m + (dv * .8 + vib * vibd * np.sin(vph)) / 100); ap = np.clip(ap * 1.05 + apx[:, None] * np.clip(FR / 2500, .15, 1)[None], 1e-4, .98)
    y = pw.synthesize(f0.astype(np.float64), np.ascontiguousarray(10 ** (Lg / 10)), np.ascontiguousarray(ap.astype(np.float64)), SR, FP); n = int(secs * SR); y = np.pad(y, (0, max(0, n - len(y))))[:n]
    e = np.sqrt(np.maximum(uniform_filter1d(y ** 2, int(.045 * SR)), 1e-14)); e = np.maximum(e, np.percentile(e, 90) * .03); y = y / e
    tn = np.arange(n) / SR; Aa = Ae.copy(); Aa[~act] = -80; Aa = np.where(gaussian_filter1d(act.astype(float), 1) > .02, gaussian_filter1d(np.maximum(A, -70), 2.4), -90); g = db(np.interp(tn, tt, Aa)); from math import exp
    y = y * uniform_filter1d(g, int(.012 * SR)) * .1
    for knd, t, d in noise:
        L = int(d * SR); 
        if t < 0: continue
        if knd == "breath": z = bp(pink(L, r, .6), 500, 5200) ; z = eq(z, ("peak", 1500, 6, 1.5), ("peak", 3200, 5, 2)) * np.sin(np.pi * np.linspace(0, 1, L) ** .8) ** 1.5; add(y, z / z.std(), t, .0052)
        elif knd == "s": z = bp(white(L, r), 4300, 9000) * np.sin(np.pi * np.linspace(0, 1, L)) ** .7; add(y, z / z.std(), t - .01, .010)
        else: z = bp(white(int(.03 * SR), r), 1500, 6000) * np.exp(-np.arange(int(.03 * SR)) / 300); add(y, z / z.std(), t + d - .025, .014)
    y = eq(hp(y, 70), ("low", 180, 1.5, .7), ("peak", 420, -1.5, 1), ("peak", 2900, 2.5, .9)); return comp(y, todb(np.percentile(np.abs(y), 97)) - 8, 2.2, .008, .12)
if __name__ == "__main__":
    from engine import *; import score_folk as F, time
    S = F.Bard(); t = time.time(); y = sing(S.notes()[:2], S.WORDS[:2], Tempo(100), 21., seed=4); y = norm(y, -3); print(time.time() - t); save("solo_test", y); spec(y[int(6 * SR): int(14.2 * SR)], PLOTS + "/solo.png", "line 1", 8000)
    f0, *_ = analyse(y[int(6 * SR): int(20.5 * SR)], 65); import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; fig, a = plt.subplots(figsize=(13, 4)); q = f2m(f0); q[f0 <= 0] = np.nan; a.plot(6 + np.arange(len(q)) * .005, q); a.set_yticks(range(46, 66)); a.grid(); fig.savefig(PLOTS + "/solo_f0.png", dpi=65)
