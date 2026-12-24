"""Weather and places."""
from sfxlib import *
def stereo(f): a, b = f(0), f(1); n = min(len(a), len(b)); return np.stack([a[:n], b[:n]], 1)
def lift(x, k=.6, win=.35):
    w = np.hanning(int(win * SR)); e = np.sqrt(np.maximum(sg.fftconvolve(x ** 2, w / w.sum(), "same"), 1e-12)); return x * (e.mean() / e) ** k
def nz(x): return x / (x.std() + 1e-12)
def far(x, name="valley", lev=-4, hpf=100, lpf=3500, tail=2.5): z = np.pad(x, (0, int(tail * SR))); w = mono(reverb(st(z), name, hpf, lpf)); w = np.pad(w, (0, len(z)))[: len(z)]; return z + w / (np.sqrt((w ** 2).mean()) + 1e-12) * np.sqrt((z ** 2).mean()) * db(lev)
def wind(d, r, c, lo, hi, q=1.4, hz=.35, a=.8): n = int(d * SR); return tv(pink(n, r, a), lo + (hi - lo) * wander(n, r, hz), q, "bp")
@sfx("weather_rain_loop", "loop", lev=-24, group="world", br=72, loop=(12.0, 1.0), note="steady rain on stone and turf")
def _():
    d = 13.3; A = G("rain-long-thunder/*", tr=False)[SR: 20 * SR]; B = G("40-cc0-water-splash-slime-sfx/**/loop_rain.ogg", tr=False)
    def ch(c):
        r = rng(3 + c); n = int(d * SR); y = nz(tex_loop(lift(A), d, .1, 1 + c, 3.)[:n]) * .8 + nz(tex_loop(B, d, .1, 5 + c, 2.)[:n]) * .45 + nz(bp(pink(n, r, .8), 180, 700)) * .35
        for _ in range(150): k = int(.03 * SR); f = r.uniform(500, 2400); q = np.sin(2 * np.pi * f * np.arange(k) / SR * (1 + .3 * np.arange(k) / k)) * np.exp(-np.arange(k) / SR / .004); add(y, q, r.uniform(0, d - .1), r.uniform(.2, .9))        # single drops close by
        return y
    return eq(stereo(ch), ("peak", 4500, -4, .6))
@sfx("weather_storm_loop", "loop", lev=-19, group="world", br=72, loop=(14.0, 1.2), note="driving rain and gale; cross-fade from rain by storm strength")
def _():
    d = 15.5; A = G("rain-long-thunder/*", tr=False)[SR: 20 * SR]; B = G("40-cc0-water-splash-slime-sfx/**/loop_rain.ogg", tr=False); W_ = G("storm-arwen-2022/**/*", tr=False)
    def ch(c):
        r = rng(13 + c); n = int(d * SR); g = .55 + .45 * wander(n, r, .4); wn = nz(tex_loop(hp(W_[(20 + 50 * c) * SR: (70 + 50 * c) * SR], 110), d, .1, 2 + c, 3.5)[:n]); how = nz(wind(d, r, c, 320, 780, 5, .5)); return nz(tex_loop(B, d, .1, 7 + c, 1.4)[:n]) * .55 * (.7 + .5 * g) + nz(tex_loop(lift(A), d, .1, 9 + c, 2.)[:n]) * .5 + wn * .9 * g + how * .34 * g ** 2 + nz(bp(pink(n, r, .7), 170, 900)) * .4 * g
    return eq(stereo(ch), ("peak", 4200, -4, .6))
def thunder_src(i): 
    if i == 0: x = G("thunder-very-close-rain-01/*", tr=False)[int(1.05 * SR): int(8.5 * SR)]
    elif i == 1: x = G("rain-long-thunder/*", tr=False)[int(21.2 * SR): int(31 * SR)]
    else: x = G("thunder/*", tr=False)[int(20.8 * SR): int(27.5 * SR)]
    return x / np.abs(x).max()
@var("weather_thunder_near", 3, lev=-10, group="world", note="overhead: crack first, then the hill answers. Flash the sky at 0, play after distance/340 s")
def _(i):
    x = thunder_src(i); n = len(x); r = rng(30 + i); y = sat(x * 1.8, 1.4) * .7; m = nz(bp(x, 130, 520)); y = eq(y, ('low', 120, (-3, -6, -16)[i], .7), *([('low', 160, -8, .7)] if i == 2 else [])) + m * (.16, .2, .55)[i]; crk = np.zeros(n)
    for k in range(9 + 3 * i): q = int(.12 * SR); add(crk, bp(white(q, r), 400, 5200) * np.exp(-np.arange(q) / SR / r.uniform(.006, .03)), .004 + r.random() ** 2 * .45, r.uniform(.2, 1))
    y += crk / np.abs(crk).max() * .45; y[:60] *= np.linspace(0, 1, 60); return fade(far(y, "valley", -8, 90, 3000, 2.), 0, 2.)
@var("weather_thunder_far", 3, lev=-19, group="world", br=40, note="somebody else's storm, rolling round the peaks")
def _(i):
    x = [G("thunder/*", tr=False)[int(a * SR): int(b * SR)] for a, b in ((0, 9.5), (34.5, 41.5), (44, 55))][i]; x = pitch(x / np.abs(x).max(), (-3, -1, -4)[i]); x = lp(x, 520, 2); x = nz(x) * .15 + nz(np.tanh(nz(bp(x, 50, 160)) * 1.4)) * .02 + nz(bp(np.tanh(nz(bp(x, 60, 200)) * 1.6), 160, 520)) * .17; x = eq(x, ('low', 110, -7, .7)); return fade(far(x, "valley", -2, 80, 900, 2.5), .6, 3.)
@sfx("weather_snow_wind_loop", "loop", lev=-24, group="world", br=72, loop=(14.0, 1.5), note="Hallowtooth: thin air, blown ice, a note in the rocks that is nearly A")
def _():
    d = 15.9; W_ = G("mild-wind*/*", tr=False)
    def ch(c):
        r = rng(23 + c); n = int(d * SR); g = .4 + .6 * wander(n, r, .3); a = nz(tex_loop(hp(lift(W_, .5), 130), d, .1, 2 + c, 3.5)[:n]); w1 = nz(tv(pink(n, r, .4), 436 + 26 * wander(n, r, .5, -1, 1), 16, "bp")); w2 = nz(tv(pink(n, r, .4), 655 + 60 * wander(n, r, .4, -1, 1), 12, "bp")); ice = nz(hp(white(n, r), 5200)) * wander(n, r, 3) ** 3; return a * .6 * g + w1 * .4 * g ** 2 + w2 * .26 * wander(n, r, .35) ** 2 + ice * .1 + nz(bp(pink(n, r, .8), 220, 1200)) * .5 * g
    return stereo(ch)
@sfx("amb_forest_loop", "loop", lev=-27, group="world", br=72, loop=(14.0, 1.5), note="wind through pine and birch, one trunk that creaks")
def _():
    d = 15.9; Lv = np.concatenate([G("20-rustles-dry-leaves/**/*.flac", k) for k in range(20)])
    def ch(c):
        r = rng(43 + c); n = int(d * SR); g = .3 + .7 * wander(n, r, .32) ** 1.3; h = nz(tv(pink(n, r, .5), 900 + 900 * g, .7, "bp")); l = nz(hp(tex_loop(lift(Lv, .8, .2), d, .1, 4 + c, 1.2)[:n], 900)); y = h * .7 * g + l * .28 * g + nz(bp(pink(n, r, .9), 160, 480)) * .45 * g
        if c == 0:
            for t0, s in ((3.4, -10), (9.8, -12)): q = pitch(G("100-cc0-metal-and-wood-sfx/**/wood_squeak_0*.ogg", 0 if s == -10 else 1), s); add(y, fade(lp(q, 1500), .05, .2) / q.std(), t0, .3)
        return y
    return stereo(ch)
@sfx("amb_lake_loop", "loop", lev=-28, group="world", br=72, loop=(13.0, 1.2), note="the Listening, lapping at stones")
def _():
    d = 14.4; P = [G(f"40-cc0-water-splash-slime-sfx/**/loop_water_0{k}.ogg", tr=False) for k in (1, 2, 3)]
    def ch(c):
        r = rng(53 + c); n = int(d * SR); y = nz(bp(pink(n, r, .7), 250, 1400)) * .1; t = r.uniform(0, .6)
        while t < d - 2.2: q = P[int(r.integers(3))]; a = int(r.integers(0, max(1, len(q) - int(1.9 * SR)))); L = r.uniform(1.1, 1.9); s = pitch(q[a: a + int(L * SR)], r.uniform(-6, -2)); s = s * env(len(s), [(0, 0), (L * .28, 1), (L * .6, .5), (len(s) / SR, 0)], "cos"); add(y, nz(s), t, r.uniform(.35, .9)); t += r.uniform(.7, 1.6)
        return lp(y, 5000)
    return stereo(ch)
@sfx("amb_waterfall_loop", "loop", lev=-20, group="world", br=64, loop=(8.0, .8), note="positional, mono: falling water close to")
def _(): d = 9.; r = rng(7); n = int(d * SR); a = nz(tex_loop(lift(G("stream-sounds/**/waterfall1.ogg", tr=False)[3 * SR: 38 * SR], .7), d, .1, 1, 2.)[:n]); b = nz(tex_loop(lift(G("stream-sounds/**/stream1.ogg", tr=False), .7), d, .1, 2, 1.7)[:n]); return eq(a * .8 + b * .5 + nz(bp(pink(n, r, .6), 170, 600)) * .3 * (.8 + .4 * wander(n, r, 7)), ("low", 120, -4, .7))
@var("amb_ice_creak", 3, lev=-19, group="world", note="the Blue Stair settling: a crack that runs away through the ice (pitch falls as it goes)")
def _(i):
    r = rng(60 + i); d = (3.2, 4.0, 3.6)[i]; y = np.zeros(int(d * SR)); q = pitch(G("ice-breakingshattering/**/*.ogg", i + 1), -7 - 2 * i); add(y, fade(q, .001, .2), .05, .6)
    for k in range(3 + i): t0 = .05 + k * r.uniform(.25, .7); L = r.uniform(.25, .6); t = T(L); f = 260 + r.uniform(1800, 3800) * np.exp(-t / .035); s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .11) * np.minimum(1, t / .001); add(y, s, t0, r.uniform(.25, .6))                    # dispersion chirp: high notes travel faster through ice
    g = pitch(G("100-cc0-sfx/**/door_01.ogg"), -12 - i); g = bp(fade(g[: int((d - .6) * SR)], .3, .8), 130, 1400); add(y, g / np.abs(g).max(), .5, .45); return fade(far(y, "valley", -7, 150, 4500, 1.6), .001, 1.2)
@sfx("amb_fire_hearth_loop", "loop", lev=-24, group="world", br=56, loop=(12.0, 1.0), note="hearth or camp-fire, positional, mono")
def _():
    d = 13.2; r = rng(71); n = int(d * SR); a = nz(tex_loop(G("fireplace-sound-loop/*", tr=False), d, .1, 3, 3.)[:n]); y = hp(a, 110) * .7 + nz(bp(pink(n, r, .9), 160, 520)) * .5 * (.7 + .5 * wander(n, r, 5)); C = G("fire-crackling/*", tr=False)
    for k in range(9): s = int(r.integers(0, len(C) - int(.5 * SR))); add(y, fade(hp(C[s: s + int(.45 * SR)], 500), .01, .15) / C.std(), r.uniform(0, d - .6), r.uniform(.2, .6))
    return y
@sfx("amb_dawn_birds_loop", "loop", lev=-28, group="world", br=72, loop=(18.0, 1.5), note="first light: many small birds at several distances")
def _():
    d = 19.9; A = G("ambient-bird-sounds/*", tr=False); B = G("bird-chirping-sounds/*"); r = rng(81); n = int(d * SR); y = np.zeros((n, 2)); near = A[SR: SR + n]; add(y, st(nz(hp(near, 900)), -.35), 0, .5); fr = pitch(A[: int(28 * SR)], -2.4); fr = np.roll(fr, 9 * SR)[:n]; w = reverb(st(fr, .4), "valley", 700, 5000)[:n]; add(y, w / w.std(), 0, .33)
    for t0, p, s, g in ((2.2, .6, -1, .5), (8.6, -.6, 2, .35), (14.1, .3, -4, .4)): q = hp(pitch(B, s), 1500); add(y, st(fade(q, .05, .2) / np.abs(q).max(), p), t0, g * 3)
    y += np.stack([nz(bp(pink(n, rng(82 + c), .7), 200, 1500)) * .1 for c in (0, 1)], 1); return eq(y, ("high", 7000, -4, .7))
@sfx("amb_night_loop", "loop", lev=-30, group="world", br=72, loop=(15.0, 1.5), note="insects and still air. Fade out completely as the Hush rises: that silence is the warning")
def _():
    d = 16.9; A = G("crickets*/*", tr=False)
    def ch(c):
        r = rng(91 + c); n = len(T(d)); a = nz(hp(tex_loop(A, d, .1, 1 + c, 4.)[:n], 1500)) * (.45 + .55 * wander(n, r, .25)); f = 2350 + 140 * c; t = T(d); ph = np.cumsum(2.1 + .15 * wander(n, r, .5, -1, 1)) / SR; tr = np.sin(2 * np.pi * f * t) * np.maximum(0, np.sin(2 * np.pi * 31 * t)) * (np.mod(ph, 1) < .3) * wander(n, r, .3); return lp(a, 7000) * .45 + tr * .16 + nz(bp(pink(n, r, .8), 170, 900)) * .42 * (.6 + .4 * wander(n, r, .3))
    return stereo(ch)
@var("amb_owl", 2, lev=-22, group="world", note="far off; one asks, one replies")
def _(i):
    pat = (((0, .28), (.55, .22), (.85, .75)), ((0, .9), (1.35, .3), (1.75, .3), (2.1, .8)))[i]; f0 = (342, 288)[i]; y = np.zeros(int((pat[-1][0] + pat[-1][1] + .3) * SR)); r = rng(95 + i)
    for t0, L in pat: t = T(L); f = f0 * (1 + .035 * np.sin(np.pi * np.minimum(t / L * 1.1, 1))) * (1 + .006 * np.sin(2 * np.pi * 6.2 * t)); p = 2 * np.pi * np.cumsum(f) / SR; s = np.sin(p) + .16 * np.sin(2 * p) + .07 * np.sin(3 * p) + .1 * nz(tv(white(len(t), r), f * 1.0, 4, "bp")); add(y, s * env(len(t), [(0, 0), (.06, 1), (L * .7, .85), (L, 0)], "cos"), t0, .5)
    return fade(far(y, "valley", 0, 200, 2500, 2.), .01, 1.4)
@sfx("amb_rind_loop", "loop", lev=-29, group="world", br=72, loop=(16.0, 2.0), note="among the floating shards: rindbronze ringing by itself in the cold. Tuned to the bells")
def _():
    d = 18.4; t = T(d); n = len(t)
    def ch(c):
        r = rng(101 + c); y = np.zeros(n)
        for m, g in ((50, .5), (57, .45), (62, .4), (64, .28), (69, .3), (74, .22), (77, .14), (81, .12), (88, .07)):
            f = float(m2f(m)); e = wander(n, r, .16) ** 2.2
            for h, a in ((1, 1), (2.0, .3), (2.4, .22), (3.0, .16)): y += g * a * e * np.sin(2 * np.pi * (f * h + r.uniform(-.35, .35)) * t + r.random() * 6)
        return y + nz(tv(pink(n, r, .5), 1300 + 500 * wander(n, r, .3, -1, 1), 1., "bp")) * .1
    y = stereo(ch); w = reverb(y, "valley", 150, 6000)[:n]; return y + w / w.std() * y.std() * .6
if __name__ == "__main__": main()
