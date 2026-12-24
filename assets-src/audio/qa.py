"""Measurement instead of ears."""
from common import *
CF = np.array([31.5,40,50,63,80,100,125,160,200,250,315,400,500,630,800,1000,1250,1600,2000,2500,3150,4000,5000,6300,8000,10000,12500,16000])
# broad film-orchestra long-term average, 1/3-octave dB relative to the 160-630 Hz mean (guide only)
REFC = np.interp(np.log2(CF), np.log2([31.5,63,125,250,500,1000,2000,4000,8000,16000]), [-12,-3,0,0,-1,-5,-11,-18,-27,-42])
def third(x):
    m = np.asarray(x, float); m = m[:, None] if m.ndim == 1 else m; f, P = sg.welch(m, SR, nperseg=16384, axis=0); P = P.mean(1); return np.array([10 * np.log10(P[(f >= c / 2 ** (1/6)) & (f < c * 2 ** (1/6))].sum() + 1e-15) if ((f >= c / 2 ** (1/6)) & (f < c * 2 ** (1/6))).any() else -150 for c in CF])
def corr(x, a=None, b=None):
    if x.ndim == 1: return 1.
    y = bp(x, a, b) if a else x; return float(np.corrcoef(y[:, 0], y[:, 1])[0, 1])
def st_lufs(x, win=3., hop=.5):
    y = (kweight(np.asarray(x, float)) ** 2); y = y.sum(1) if y.ndim == 2 else y; c = np.concatenate([[0], np.cumsum(y)]); n = int(win * SR); i = np.arange(0, max(1, len(y) - n), int(hop * SR)); return i / SR, -.691 + 10 * np.log10((c[np.minimum(i + n, len(y))] - c[i]) / n + 1e-12)
def report(x, name=""):
    t = third(x); t = t - t[(CF >= 160) & (CF <= 630)].mean(); d = t - REFC
    g = lambda a, b: round(float(d[(CF >= a) & (CF <= b)].mean()), 1)
    print(f"{name:18s} LUFS {lufs(x):6.1f} TP {tpeak(x):5.1f} crest {todb(np.abs(x).max())-todb(np.sqrt((x**2).mean())):4.1f} dc {np.abs(np.mean(x,0)).max():.5f} corr {corr(x):.2f} lo {corr(x,40,150):.2f} | dev from target: sub {g(31,63):+} bass {g(80,125):+} lomid {g(160,400):+} mid {g(500,1250):+} pres {g(1600,5000):+} air {g(6300,12500):+}")
    return t
def plots(files, path, title=""):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1 + 2, 1, figsize=(14, 11), height_ratios=[1.1, 1, 1.8]); tot = None
    for k, x in files.items():
        tot = x.copy() if tot is None else tot + x; a, b = st_lufs(x); ax[0].plot(a, b, label=k); ax[1].semilogx(CF, third(x), label=k)
    a, b = st_lufs(tot); ax[0].plot(a, b, "k", lw=2, label="sum"); T = third(tot); ax[1].semilogx(CF, T, "k", lw=2); ax[1].semilogx(CF, REFC + T[(CF >= 160) & (CF <= 630)].mean(), "k:", label="target")
    ax[0].legend(fontsize=7); ax[0].grid(); ax[0].set_ylim(-45, -5); ax[0].set_title(title + " short-term LUFS"); ax[1].legend(fontsize=7); ax[1].grid(which="both", alpha=.4); ax[1].set_ylim(T.max() - 60, T.max() + 3)
    m = tot.mean(1); f, t, S = sg.spectrogram(m, SR, nperseg=4096, noverlap=2048); k = max(1, len(t) // 1500); ax[2].pcolormesh(t[::k], f, (10 * np.log10(S + 1e-12))[:, ::k], vmin=-105, vmax=-35, cmap="magma", shading="nearest"); ax[2].set_yscale("symlog", linthresh=300, linscale=.6); ax[2].set_ylim(30, 16000)
    fig.tight_layout(); fig.savefig(path, dpi=62); plt.close(fig); return tot
def loop_test(x, L, reps=2):
    n = int(L * SR); y = np.zeros((n * reps + len(x) - n,) + x.shape[1:])
    for i in range(reps): y[i * n: i * n + len(x)] += x
    return y
def mixdown(g, bal, sum_lufs=-15.5, level=.4, eqs=None, ceil=-1.5, L=None):
    """bal: {stem: LUFS relative}. One slow gain curve is computed from the sum and applied to every stem, so live-faded balances stay true."""
    F = {}
    for k, t in bal.items():
        x = load(f"{REND}/{g}_{k}.wav").astype(float)
        if eqs and k in eqs: x = eq(x, *eqs[k])
        F[k] = x * db(t - lufs(x[: int(L * SR)] if L else x))
    tot = sum(F.values()); a, b = st_lufs(tot, 3, .25); a = a + 1.5; e = L or len(tot) / SR; ok = a < e - 1.5; a, b = a[ok], b[ok]; mu = lufs(tot); gc = np.clip(-(b - mu) * level, -6, 6); k = np.hanning(17); gc = np.convolve(np.pad(gc, 8, "edge"), k / k.sum(), "valid")
    G = db(np.interp(np.arange(len(tot)) / SR, a, gc))[:, None]; tot = tot * G; gg = db(sum_lufs - lufs(tot)); out = {}
    pk = tpeak(tot * gg)
    lg = limiter(tot * gg, ceil, gain=True)[:, None]; lg = lg * min(1, db(ceil + .1 - tpeak(tot * gg * lg)))                       # one limiter curve shared by all stems, so the sum is safe at full level
    for k, x in F.items(): y = limiter(x * G * gg * lg, ceil); out[k] = y; save(f"{g}_{k}_mx", y)
    for k, y in out.items(): report(y, k)
    tot = plots(out, f"{PLOTS}/{g}_qa.png", g); report(tot, "SUM"); print(f"   sum true peak before stem limiting {pk:.1f} dBTP; full-mix short-term range {np.percentile(st_lufs(tot)[1][:int((e-3)*2)],5):.1f}..{st_lufs(tot)[1].max():.1f}"); return out
if __name__ == "__main__":
    g = sys.argv[1]; ks = sys.argv[2:]; F = {k: load(f"{REND}/{g}_{k}.wav").astype(float) for k in ks}
    for k, x in F.items(): report(x, k)
    tot = plots(F, f"{PLOTS}/{g}_qa.png", g); report(tot, "SUM")
