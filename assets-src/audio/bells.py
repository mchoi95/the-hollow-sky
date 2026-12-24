"""The seven great bells: additive synthesis from real bell acoustics (hum, prime, tierce, quint, nominal and the rim partials above),
each partial a slightly split doublet so it beats, each with its own decay, plus clapper contact. Tierces are tuned minor or major so that all seven
agree with each other in D Dorian: D-F, F-A, G-B, A-C, C-E, D-F, E-G."""
from common import *
#  name: midi, tierce ratio, seed, params
BELLS = {
 "grandmother":  dict(m=50, t=1.2,  seed=1, dur=20, hum=1.15, bright=.55, beat=.42, click=.5,  t60=1.25),
 "drowned":      dict(m=53, t=1.25, seed=2, dur=18, hum=1.1,  bright=.5,  beat=.55, click=.3,  t60=1.1),
 "highwarden":   dict(m=55, t=1.25, seed=3, dur=17, hum=.8,   bright=1.0, beat=.8,  click=.9,  t60=1.0, quint=1.6),
 "ashtongue":    dict(m=57, t=1.19, seed=4, dur=16, hum=.75,  bright=.85, beat=2.3, click=1.0, t60=.85),
 "wandering":    dict(m=60, t=1.25, seed=5, dur=16, hum=.9,   bright=.6,  beat=.7,  click=.45, t60=.95),
 "blue":         dict(m=62, t=1.2,  seed=6, dur=17, hum=.55,  bright=1.35, beat=.9, click=.35, t60=1.15, tl=.35),
 "nobody":       dict(m=64, t=1.2,  seed=7, dur=18, hum=.9,   bright=.8,  beat=.33, click=0.,  t60=1.4, tl=.45),
}
def bell(m, t=1.2, seed=1, dur=16, hum=1., bright=.8, beat=.7, click=.7, t60=1., quint=1., tl=1., force=1.):
    r = rng(seed * 77 + 5); f = float(m2f(m)); n = int(dur * SR); tt = np.arange(n) / SR; y = np.zeros(n); sz = (146.8 / f) ** .55
    #      ratio  level(dB) T60(s)
    PT = [(.5, -6 + 20 * math.log10(hum), 30), (1., -3, 17), (t, -4 + 20 * math.log10(tl), 15), (1.5, -13 + 20 * math.log10(quint), 8), (2., 0, 9.5), (2.51, -14, 5.5), (2.66, -15, 5), (3.01, -4, 6.5), (4.17, -6, 4.6), (5.43, -10, 3.3), (6.79, -14, 2.4), (8.21, -20, 1.6), (9.7, -23, 1.2), (11.3, -26, .9), (13.0, -29, .7)]
    for i, (k, lv, T6) in enumerate(PT):
        k = k * (1 + (r.normal(0, .0016) if k not in (.5, 1., 2.) else r.normal(0, .0004))); fk = f * k
        if fk > 15000: continue
        a = db(lv + (12 * math.log2(max(1, k / 1.5)) * (bright - .8) * .8)) * force; T6 = T6 * t60 * sz * r.uniform(.88, 1.12); sp = beat * r.uniform(.6, 1.4) * (1 + .18 * i) / 2; bal = r.uniform(.45, .85); ph = r.random(2) * 6.28; at = .0015 + .010 / k ** 1.2 * sz + (.05 * sz if k == .5 else 0)
        e = (1 - np.exp(-tt / at)) * (.72 * 10 ** (-3 * tt / T6) + .28 * 10 ** (-3 * tt / (T6 * .28))); y += a * e * (np.sin(2 * np.pi * (fk - sp) * tt + ph[0]) + bal * np.sin(2 * np.pi * (fk + sp) * tt + ph[1])) / (1 + bal)
    # rim clatter: many weak inharmonic modes, gone in a breath
    m_ = int(.9 * SR); c = np.zeros(m_); tc = tt[:m_]
    for _ in range(70): q = f * r.uniform(5, 40); c += (r.normal(0, 1) * np.sin(2 * np.pi * q * tc + r.random() * 6.28) * np.exp(-tc / (r.uniform(.02, .16) * sz)) * (q / f / 12) ** -.7) if q < 13000 else 0
    y[:m_] += c * .035 * click * bright * force
    th = bp(r.standard_normal(m_), 180, 900) * np.exp(-tc / .012) * .5 + np.sin(2 * np.pi * (95 + 60 * np.exp(-tc / .01)) * tc) * np.exp(-tc / .03) * .5; y[:m_] += th * click * .35 * force        # iron on bronze: a dull knock under the ring
    return fade(y, .0008, min(5, dur * .3))
def great(name):
    p = dict(BELLS[name]); y = bell(**p); n = len(y); tt = np.arange(n) / SR; r = rng(p["seed"])
    if name == "drowned":                                                     # heard through forty metres of lake
        a = tv(y, 520 + 380 * np.exp(-tt / .5) + 160 * wander(n, r, 1.1), .9); b = bp(y, 900, 2600) * db(-22); y = a * 1.3 + b; w = np.interp(tt - .011 * (1 + .35 * np.sin(2 * np.pi * .31 * tt) + .25 * np.sin(2 * np.pi * .73 * tt + 1)), tt, y); y = y * .7 + w * .6
        for _ in range(34): t0 = .1 + r.random() ** 1.6 * (p["dur"] - 5); L = int(r.uniform(.02, .07) * SR); q = np.arange(L) / SR; f0 = r.uniform(320, 900); b = np.sin(2 * np.pi * (f0 * q + f0 * r.uniform(2, 7) * q ** 2)) * np.hanning(L); add(y, b, t0, .020 * r.uniform(.3, 1))
    if name == "highwarden":                                                  # storm pulls at it
        y *= 1 - .16 * wander(n, r, 2.2) * np.clip(tt / 1.5, 0, 1); y += hp(y, 1500) * .12
    if name == "ashtongue":                                                   # an old hairline crack: a faint dry buzz that dies quickly
        z = np.tanh(y * 5) - np.tanh(y * 5 * .6); y = y + bp(z, 700, 3800) * .16 * np.exp(-tt / 1.1)
    if name == "wandering":                                                   # swings as the Walker walks
        s = np.sin(2 * np.pi * .47 * tt + .6); y = interp(np.pad(y, 200), 200 + np.arange(n) + 11 * s * np.clip(tt / 1, 0, 1)) * (1 + .22 * s * np.clip(tt / 1, 0, 1))
        c2 = bell(60, 1.25, 5, 11, .9, .5, .7, .3, .95, force=.4); add(y, c2, 1.72, .5)     # clapper falls back once
    if name == "blue":                                                        # glass over ice
        f = float(m2f(62))
        for k, l, T6 in ((4., -14, 9), (6., -19, 8), (8.02, -23, 6), (12.03, -29, 5)): y += db(l) * np.sin(2 * np.pi * f * k * tt + r.random() * 6) * 10 ** (-3 * tt / T6) * (1 - np.exp(-tt / .06)) * (1 + .3 * np.sin(2 * np.pi * r.uniform(.6, 1.4) * tt))
    if name == "nobody":                                                      # nobody struck it: the ring gathers out of the air, then sounds
        f = float(m2f(64)); L = int(2.4 * SR); pre = y[:L][::-1] * (np.arange(L) / L) ** 2.6 * .8; z = np.zeros(n + L); z[:L] += pre; z[L:] += y * (1 - np.exp(-tt / .02)); y = z[:n]; y = fade(y, .02, 5); tt = np.arange(n) / SR
        for k, l in ((3., -17), (1.5, -20), (6., -26)): y += db(l) * np.sin(2 * np.pi * f * k * tt) * np.clip((tt - 1.5) / 2, 0, 1) * 10 ** (-3 * np.maximum(tt - 2.4, 0) / 14)
    y = hp(y, 45); return fade(y, .001 if name != "nobody" else .02, 4)
if __name__ == "__main__":
    import bank
    for k, p in BELLS.items():
        y = great(k); y = norm(y, -3); save("bell_" + k, y); hz = 0
        F = np.abs(sf.rfft(y[int(.4 * SR): int(.4 * SR) + 131072] * np.hanning(131072))); fr = sf.rfftfreq(131072, 1 / SR); pk = sg.find_peaks(F, height=F.max() * .06, distance=10)[0]; f = float(m2f(p["m"]))
        print(k, "partials x strike:", [(round(fr[i] / f, 3), round(20 * np.log10(F[i] / F.max()))) for i in pk][:12], "LUFS", round(lufs(y), 1))
        if k in ("grandmother", "nobody", "drowned"): spec(y, f"{PLOTS}/bell_{k}.png", k, 9000)
