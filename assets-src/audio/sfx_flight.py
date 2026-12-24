"""Air. The engine makes a live noise wind that follows every metre per second; these recorded/designed layers sit on top of it and give it a grain no oscillator has."""
from sfxlib import *
def stereo(f): a, b = f(0), f(1); n = min(len(a), len(b)); return np.stack([a[:n], b[:n]], 1)
def arwen(a, b): return G("storm-arwen-2022/**/*", tr=False)[int(a * SR): int(b * SR)]
def lift(x, k=.6, win=.35):
    """flatten slow level swings of a field recording so the loop has no landmark"""
    e = np.sqrt(np.maximum(sg.fftconvolve(x ** 2, np.hanning(int(win * SR)) / np.hanning(int(win * SR)).sum(), "same"), 1e-12)); return x * (e.mean() / e) ** k
@sfx("flight_wind_low_loop", "loop", lev=-24, group="flight", loop=(14.0, 1.2), br=80, note="glide: real storm wind plus a soft breathing band. Gain follows airspeed 5-40 m/s")
def _():
    d = 15.4
    def ch(c):
        a = tex_loop(hp(lift(arwen(10 + 60 * c, 70 + 60 * c)), 90), d, .1, 3 + c, 3.2); r = rng(20 + c); n = len(a); w = tv(pink(n, r, .9), 330 + 160 * wander(n, r, .45, -1, 1), 1.0, "bp"); f = tv(pink(n, r, .6), 900 + 300 * wander(n, r, .6, -1, 1), 2.2, "bp") * (.5 + .5 * wander(n, r, .5)); a = a / a.std(); return (a * .8 + w / w.std() * .7 + f / f.std() * .28) * (.85 + .15 * wander(n, r, .35, -1, 1))
    return eq(stereo(ch), ("low", 160, -4, .7))
@sfx("flight_wind_high_loop", "loop", lev=-18, group="flight", loop=(10.0, 1.0), note="speed: tearing air, buffet at 7-11 Hz, thin harness whistle. Gain from ~45 m/s, full at 100; playbackRate 0.9-1.25 with speed")
def _():
    d = 11.2; t = T(d); rs = rng(9); buf = 1 + .34 * np.sin(2 * np.pi * np.cumsum(9 + 2.2 * wander(len(t), rs, 1.2, -1, 1)) / SR) * wander(len(t), rs, .8, .3, 1)
    def ch(c):
        r = rng(40 + c); n = len(t); a = tex_loop(hp(lift(arwen(95 + 30 * c, 125 + 30 * c), .8, .2), 200), d, .1, 5 + c, 1.8)[:n]; roar = bp(pink(n, r, .8), 170, 620); tear = tv(white(n, r), 1500 + 500 * wander(n, r, 3, -1, 1), .7, "bp"); hiss = hp(lp(white(n, r), 9000), 3200) * wander(n, r, 5, .4, 1); wh = tv(white(n, r), 1180 + 90 * wander(n, r, .7, -1, 1), 26, "bp")
        return (roar / roar.std() * buf + a / a.std() * .5 + tear / tear.std() * .55 * (1.6 - .6 * buf) + hiss / hiss.std() * .16 + wh / wh.std() * .15 * wander(n, r, .6, .1, 1)) * (.9 + .1 * wander(n, r, 2.2, -1, 1))
    return eq(stereo(ch), ("peak", 3200, -3, .8))
@sfx("flight_skim_loop", "loop", lev=-17, group="flight", loop=(8.0, .8), note="the goosebumps: water torn open under the tail, hiss, gurgle and spray. Gain = closeness x speed; playbackRate 0.92-1.18 with speed")
def _():
    d = 9.0; W3 = [G("stream-sounds/**/waterfall3.ogg", tr=False), G("stream-sounds/**/loudstream.ogg", tr=False)]
    def ch(c):
        r = rng(60 + c); n = int(d * SR); s = tex_loop(lift(W3[c % 2], .8), d, .1, 7 + c, 1.3)[:n]; s2 = tex_loop(lift(W3[(c + 1) % 2], .8), d, .1, 17 + c, 1.1)[:n]; h = tv(white(n, r), 3300 + 900 * wander(n, r, 2.5, -1, 1), .6, "bp"); g = bp(pink(n, r, .8), 190, 560) * (.65 + .35 * wander(n, r, 11, -1, 1)); y = s / s.std() * .75 + s2 / s2.std() * .5 + h / h.std() * .3 + g / g.std() * .6
        for _ in range(34): k = int(r.integers(1, 16)); q = pitch(G("40-cc0-water-splash-slime-sfx/**/splash_*.ogg", k), r.uniform(1, 7)); q = fade(hp(q[: int(.35 * SR)], 600), .004, .12); add(y, q / q.std(), r.uniform(0, d - .4), r.uniform(.08, .3))
        return y
    return eq(stereo(ch), ("peak", 3000, -2.5, .7))
@sfx("flight_cloud_loop", "loop", lev=-27, group="flight", loop=(14.0, 1.5), br=56, note="inside cloud: the world goes to wool; beads of water, a faint chest-tone on D and A. Duck the other wind layers by ~8 dB while this is up")
def _():
    d = 15.8; t = T(d)
    def ch(c):
        r = rng(80 + c); n = len(t); a = lp(lift(arwen(20 + 70 * c, 60 + 70 * c)), 420); a = tex_loop(hp(a, 80), d, .1, 9 + c, 3.5)[:n]; m = tv(pink(n, r, 1.), 260 + 70 * wander(n, r, .3, -1, 1), 1.4, "bp"); y = a / a.std() * .7 + m / m.std() * .8
        for f, g in ((146.8, .16), (220.2, .13), (293.4, .07)): y += g * np.sin(2 * np.pi * (f + .13 * (c * 2 - 1)) * t + 2 * c) * wander(n, r, .22, 0, 1)
        for _ in range(46): k = int(.05 * SR); q = np.sin(2 * np.pi * r.uniform(900, 2600) * np.arange(k) / SR) * np.exp(-np.arange(k) / SR / .006); add(y, q, r.uniform(0, d - .1), r.uniform(.05, .22))
        return y
    return stereo(ch)
@sfx("flight_tack_loop", "loop", lev=-27, group="flight", loop=(12.0, .8), br=72, note="saddle leather, girth, one buckle: irregular on purpose. Gain with G-load and wing-beats; silent in a clean glide")
def _():
    d = 12.9; r = rng(77); y = np.zeros((int(d * SR), 2)); Q = "fantasy-weapons-and-apparel-sfx-library/x/sfx/"
    t = .15
    while t < d - .9: k = int(r.integers(15)); q = pitch(G(Q + "quiver-leather-squeeze*.wav", k), r.uniform(-6, 0)); q = fade(q[: int(.8 * SR)], .02, .12); add(y, st(q / np.abs(q).max(), r.uniform(-.5, .5)), t, r.uniform(.25, .9)); t += r.uniform(.38, .95)
    for k in range(7): q = pitch(G(Q + "sheath-squeeze*.wav", k), r.uniform(-8, -3)); q = fade(q[: int(.7 * SR)], .02, .1); add(y, st(q / np.abs(q).max(), r.uniform(-.5, .5)), r.uniform(0, d - .8), .5)
    for k in range(4): q = pitch(G(Q + "belt-buckle*.wav", k), -3); q = fade(q[: int(.35 * SR)], .003, .1); add(y, st(q / np.abs(q).max(), r.uniform(-.4, .4)), .8 + 2.9 * k + r.uniform(0, .8), .13)
    return y + np.stack([pink(len(y), r, .9), pink(len(y), r, .9)], 1) * .0008
@var("flight_pass", 3, lev=-15, group="flight", note="something solid goes by close: cliff, tower, pine. Trigger on near-miss, pan to its side")
def _(i):
    d = (.75, .95, .6)[i]; pk = d * .42; y = whoosh(d, [(0, 420), (pk, 1500 - 250 * i), (d, 230)], .8, 300 + i, [(0, 0), (pk * .6, .3), (pk, 1), (pk + .12, .5), (d, 0)]) + .7 * whoosh(d, [(0, 200), (pk, 380), (d, 140)], .9, 310 + i, [(0, 0), (pk, 1), (d, 0)]); s = pitch(G("swish-bamboo*/**/*.flac", 5 + 7 * i), -9); add(y, s / np.abs(s).max() * .25, max(0, pk - .1)); return y
@var("water_tip", 3, lev=-18, group="flight", note="a wing-tip cuts the lake; pan to that wing")
def _(i):
    y = np.zeros(int(.9 * SR)); r = rng(400 + i); s = G("40-cc0-water-splash-slime-sfx/**/splash_*.ogg", (0, 5, 9)[i]); add(y, fade(pitch(s, -2)[: int(.8 * SR)], .002, .3), 0, .8); add(y, whoosh(.6, [(0, 1800), (.6, 3600)], .5, 410 + i, [(0, 0), (.02, 1), (.2, .4), (.6, 0)], .3), 0, .8); b = bp(white(int(.2 * SR), r), 250, 900) * np.exp(-T(.2) / .04); add(y, b / np.abs(b).max(), 0, .4); return y
@sfx("water_plunge", lev=-11, group="flight", note="the dragon comes down in the lake")
def _():
    y = np.zeros(int(3.2 * SR)); r = rng(420); add(y, thump(150, 60, .7, .15, .6, 1), .02, .9); b = bp(white(int(.6 * SR), r), 170, 900) * np.exp(-T(.6) / .11); add(y, b / np.abs(b).max(), .02, .9)
    for k, t0 in enumerate((0, .05, .16, .35, .6, .9)): s = pitch(G("40-cc0-water-splash-slime-sfx/**/splash_*.ogg", 2 * k + 1), -6 + k * 1.2); add(y, fade(s, .001, .3), t0, .9 - .11 * k)
    w = tex_loop(G("stream-sounds/**/waterfall3.ogg", tr=False), 2.9, .1, 3, .9)[: int(2.9 * SR)]; add(y, w / np.abs(w).max() * env(len(w), [(0, 0), (.06, 1), (.5, .45), (2.9, 0)], "cos"), .05, 1.); return sat(y, 1.0)
if __name__ == "__main__": main()
