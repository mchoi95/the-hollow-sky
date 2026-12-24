"""Living things."""
from sfxlib import *
from sfx_world import far, nz, lift, stereo
def verb(x, lev=-8, lpf=4000, tail=1.4): return fade(far(x, "valley", lev, 180, lpf, tail), .003, tail * .7)
@var("life_crow", 3, lev=-20, group="life", note="1 near, 2 answering, 3 overhead and leaving")
def _(i):
    y = np.zeros(int((1.3, 1.8, 2.2)[i] * SR)); a = G("crow/*"); b = G("crow-caw/*")
    if i == 0: add(y, a, .02, .9)
    elif i == 1: [add(y, fade(pitch(b, s), .01, .08) , t0, g) for t0, s, g in ((.02, -5, .7), (.62, -4.2, .9), (1.2, -5.6, .6))]
    else: [add(y, lp(pitch(a[: len(a) // 2], s), 5200 - 900 * k), t0, g) for k, (t0, s, g) in enumerate(((.02, .6, .9), (.5, .2, .7), (1.05, -.3, .5), (1.6, -.8, .33)))]
    return verb(eq(y, ("peak", 2200, -3, .8)), -12)
@sfx("life_crows_loop", "loop", lev=-28, group="life", loop=(8.0, .8), br=64, note="a rookery; Ashgrave's towers")
def _(): return eq(hp(tex_loop(G("crows-singing/*", tr=False), 9., .1, 3, 2.6), 500), ("peak", 2600, -4, .7))
@var("life_sheep", 3, lev=-20, group="life", note="1 ewe, 2 lamb, 3 old ram, unimpressed")
def _(i): x = rb(G("sheep-baa/*"), (1., .8, 1.35)[i], (-1, 4.5, -5.5)[i], True); x = eq(x, ("peak", 3000, -3, .8)); return verb(fade(x, .02, .1), -14, 3500, .8)
@var("life_sheepbell", 2, lev=-25, group="life", note="flat little iron bell as the animal grazes")
def _(i):
    y = np.zeros(int(2.6 * SR)); r = rng(6 + i)
    for t0, g in (((.02, .8), (.21, .5), (.95, .7), (1.5, .3)), ((.02, .5), (.4, .8), (.55, .45), (1.35, .6), (1.75, .35)))[i]:
        q = S("vcsl/**/Cowbell*/**/*.wav", i=int(r.integers(6)), mx=1.2) if glob.glob(SRC + "/vcsl/**/Cowbell*/**/*.wav", recursive=True) else None; t = T(1.1); f = 905 + 60 * i + r.uniform(-4, 4); s = sum(a * np.sin(2 * np.pi * f * h * t) * np.exp(-t / d) for h, a, d in ((1, 1, .22), (1.51, .7, .16), (2.37, .5, .1), (3.8, .3, .05), (.52, .4, .2))); add(y, s * np.minimum(1, t / .0008) * .5, t0, g)
        if q is not None: add(y, fade(pitch(q, -3), .0005, .2), t0, g * .45)
    return verb(y, -13, 4000, 1.)
def howl(f0s, d, seed, k=.86): return throat(f0s, d, k, .06, 0., .09, ((0, "u"), (d * .3, "o"), (d * .75, "o"), (d, "u")), seed, [(0, 0), (.25, .75), (d * .4, 1), (d * .8, .7), (d, 0)], bw=.8, tilt=-4)
@var("life_wolf_howl", 2, lev=-20, group="life", note="1 alone, 2 three voices sliding round each other")
def _(i):
    y = np.zeros(int(6.4 * SR)); add(y, howl([(0, 300), (.35, 470), (.9, 548), (2.2, 530), (2.9, 440), (3.5, 350)], 3.5, 1), .02, .9)
    if i == 1: y *= .8; add(y, howl([(0, 340), (.5, 610), (1.4, 668), (2.6, 590), (3.2, 420)], 3.2, 2, .8), 1.15, .6); add(y, howl([(0, 260), (.4, 392), (2.0, 415), (3.0, 370), (3.6, 290)], 3.6, 3, .95), 2.1, .65); return verb(y[: int(5.8 * SR)], -1, 2800, 2.6)
    return verb(y[: int(3.6 * SR)], -2, 2800, 2.6)
@var("life_wolf_snarl", 2, lev=-16, group="life", note="closing in")
def _(i): a = rb(G("dog-snarl-grunt-grumble/**/dog-%s.flac" % ("snarl", "growl")[i]), 1.7, -3 - i); t = throat([(0, 95), (.6, 120), (1.1, 88)], len(a) / SR, .78, .6, .5, .3, ((0, "r"), (.6, "e"), (1.1, "r")), 5 + i, [(0, 0), (.1, 1), (.8, .8), (len(a) / SR, 0)]); return grit(sat(nz(a) * .16 + t[: len(a)] * .6 if len(t) >= len(a) else nz(a) * .16, 1.4), 34, .35)
@sfx("life_wolf_bite", lev=-14, group="life", note="lunge, teeth, cloth")
def _():
    y = np.zeros(int(.8 * SR)); a = rb(G("dog-snarl-grunt-grumble/**/dog-snarl.flac"), .7, -1); add(y, fade(a, .01, .1), .02, .8); w = pitch(G("100-cc0-metal-and-wood-sfx/**/wood_hit_0*.ogg", 3), 2); add(y, fade(w[: int(.1 * SR)], .0005, .04), .24, .7); add(y, thump(240, 130, .2, .035, .5, 2), .24, .6); add(y, G("rpg-sound-pack/**/bite-small.wav"), .23, .7); add(y, pitch(G("rpg-sound-pack/**/cloth-heavy.wav"), 0), .3, .35); return y
@var("life_hoarback", 2, lev=-18, group="life", note="house-sized and patient: a low call that carries across a valley. 1 contentment, 2 calling the herd")
def _(i):
    d = (3.0, 4.4)[i]; f = ([(0, 62), (.8, 78), (2.0, 74), (3.0, 52)], [(0, 58), (.7, 87), (1.9, 98), (3.2, 92), (4.4, 55)])[i]; am = [(0, 0), (.4, .8), (d * .5, 1), (d * .8, .6), (d, 0)]
    y = throat(f, d, .42, .2, .22, .15, ((0, "m"), (d * .25, "u"), (d * .5, "o"), (d * .8, "u"), (d, "m")), 11 + i, am, bw=.8, tilt=-1); c = rb(G("camel-groan/**/camel_01.flac"), d / 3.3, -7); yk = rb(G("yak-imitation/*"), d / .55 * .5, -8); add(y, nz(c) * .05 * env(len(c), am), 0, 1.); add(y, nz(fade(yk, .15, .4)) * .06, d * .2, 1.); return verb(sat(y * 2.5, 1.) * .5, -5, 2500, 2.2)
@var("life_deer", 2, lev=-18, group="life", note="alarm bark: something has seen you")
def _(i):
    y = np.zeros(int(1.5 * SR))
    for t0, g in (((.02, 1),), ((.02, .9), (.72, .7)))[i]: q = throat([(0, 210), (.06, 330), (.28, 190)], .3, .8, .5, .3, .35, ((0, "e"), (.1, "a"), (.3, "o")), 21 + i, [(0, 0), (.015, 1), (.12, .7), (.3, 0)]); add(y, q, t0, g); b = pitch(G("80-cc0-creature-sfx/**/barking_0*.ogg", i), -5); add(y, nz(fade(b, .003, .08)) * .1, t0, g)
    return verb(y[: int((.5, 1.2)[i] * SR)], -7, 3800, 1.4)
# ---------- drift-whales: the great sound of the high air
@var("whale_song", 4, lev=-17, group="life", br=64, note="dusk, from inside the cloud. 1 asks (D F G), 2 answers higher (A C D), 3 comes down (G F D), 4 two of them together. Leave 20 to 60 s between; they are in the key of the flight score")
def _(i):
    D = {"D2": 73.4, "A2": 110., "C3": 130.8, "D3": 146.8, "F3": 174.6, "G3": 196., "A3": 220., "C4": 261.6, "D4": 293.7, "E4": 329.6, "F4": 349.2, "A4": 440.}; g = lambda *a: [(t, D[n] * c) for t, n, c in a]
    L = [([(g((0, "A2", 1), (.8, "D3", 1), (2.6, "D3", 1), (3.3, "F3", 1), (4.6, "F3", 1), (5.4, "G3", 1), (7.4, "G3", .995), (8.6, "D3", .97)), 8.8, 0, 1.)]),
         ([(g((0, "G3", .9), (.9, "A3", 1), (2.6, "A3", 1), (3.4, "C4", 1), (4.4, "C4", 1), (5.2, "D4", 1), (7.0, "D4", 1), (8.2, "A3", .98)), 8.4, 0, 1.)]),
         ([(g((0, "D4", .85), (.5, "D4", 1), (1.6, "G3", 1), (3.4, "G3", 1), (4.2, "F3", 1), (5.4, "F3", 1), (6.6, "D3", 1), (8.8, "D3", 1), (9.8, "A2", .98)), 10., 0, 1.)]),
         ([(g((0, "A2", 1), (1.1, "D3", 1), (4.2, "D3", 1), (5.2, "F3", 1), (7.6, "F3", 1), (9.0, "D3", .97)), 9.2, 0, .9), (g((0, "F3", 1), (.9, "A3", 1), (3.0, "A3", 1), (3.8, "C4", 1), (5.0, "A3", 1), (7.0, "A3", 1), (8.2, "G3", .97)), 8.4, 1.9, .75)])][i]
    tot = max(d + t0 for _, d, t0, _ in L); y = np.zeros(int((tot + .2) * SR))
    for j, (f, d, t0, ga) in enumerate(L):
        n = int(d * SR); r = rng(200 + 10 * i + j); am = [(0, 0), (.9, .7), (d * .45, 1), (d * .8, .75), (d, 0)]; tt = np.arange(n) / SR; fc = np.exp(np.interp(tt, [q[0] for q in f], np.log([q[1] for q in f])))
        from scipy.ndimage import gaussian_filter1d
        fc = np.exp(gaussian_filter1d(np.log(fc), .11 * SR, mode="nearest")) * 2 ** (.16 * np.sin(2 * np.pi * np.cumsum(3.6 + .5 * wander(n, r, 1, -1, 1)) / SR) * wander(n, r, .5) / 12); ph = 2 * np.pi * np.cumsum(fc) / SR
        v = throat([(q, c) for q, c in zip(tt[::2205], fc[::2205])], d, .62, .05, [(0, .25), (d * .3, 0), (d * .8, 0), (d, .3)], .1, ((0, "m"), (1., "u"), (d * .35, "o"), (d * .55, "a"), (d * .8, "o"), (d, "u")), 210 + i + j, None, bw=.7, tilt=-2)
        gl = sum(a * np.sin(h * ph + .5 * np.sin(2 * np.pi * (.21 * h) * tt + h)) * (.55 + .45 * wander(n, r, .5 + .1 * h)) for h, a in ((.5, .35), (1, .9), (2, .5), (3, .32), (4, .16), (5, .09), (6, .06)))                                   # glass-pure upper body over the throat
        ov = tv(nz(gl) * .5 + nz(white(n, r)) * .05, 420 + 1500 * (.5 + .5 * np.sin(2 * np.pi * .19 * tt + j)) ** 2, 3.2, "bp"); w = (v + gl * .06 + ov * .22) * env(n, am, "cos"); add(y, w, t0 + .05, ga)
        ck = np.zeros(n)
        for k in range(12): add(ck, bp(white(900, r), 700, 2600) * np.exp(-np.arange(900) / 160), .12 + .065 * k * (1 + .04 * k), .02 * (k + 1) / 12)                                     # the rattle before it opens its throat
        add(y, ck, t0, ga)
    z = np.pad(y, (0, int(3.6 * SR))); w1 = reverb(st(z), "valley", 90, 5200); w1 = np.pad(w1, ((0, len(z)), (0, 0)))[: len(z)]; w1 = mono(w1); e = np.pad(z, (int(.62 * SR), 0))[: len(z)]; e = lp(e, 1400); y = z + w1 / w1.std() * z.std() * .95 + e * .22; return fade(y, .05, 3.)
# ---------- the Walker
@var("walker_step", 2, lev=-13, group="life", note="a cathedral puts its foot down, a long way off. Shake the camera at peakAt; dust off the eaves 0.3 s later")
def _(i):
    y = np.zeros(int(3.4 * SR)); r = rng(300 + i); add(y, thump(110, 38, 1.2, .3, .2, i), .08, .55); add(y, thump(330, 165, .8, .12, .4, i + 5), .085, .9); b = bp(white(int(1. * SR), r), 150, 620) * np.exp(-T(1.) / .17); add(y, b / np.abs(b).max(), .08, 1.1); q = pitch(G("100-cc0-sfx/**/slam_0*.ogg", 2 + i), -12); add(y, fade(lp(q, 1500), .002, .3), .08, .7)
    add(y, debris(2.4, 40, "80-cc0-rpg-sfx/**/stones_0*.ogg", 31 + i, -12, -2, 1.5), .16, .2); k = pitch(G("100-cc0-metal-and-wood-sfx/**/wood_squeak_0*.ogg", i), -17); add(y, nz(fade(k, .1, .4)) * .1, .5, 1.); return fade(far(sat(y, 1.1), "valley", -5, 80, 1800, 2.4), .001, 1.8)
@sfx("walker_groan", lev=-18, group="life", note="its legs take the weight: old timber, old bell-rope, something like a voice")
def _():
    d = 7.; y = np.zeros(int(d * SR)); r = rng(310)
    for k, (t0, s, g) in enumerate(((.1, -19, .9), (1.6, -15, .7), (3.4, -21, .9), (4.9, -17, .5))): q = pitch(G("100-cc0-sfx/**/door_01.ogg") if k % 2 == 0 else G("100-cc0-metal-and-wood-sfx/**/wood_squeak_0*.ogg", k), s); q = fade(q[: int(2.9 * SR)], .25, .8); add(y, nz(q) * .16, t0, g)
    v = throat([(0, 41), (2, 55), (3.6, 49), (5.2, 61), (7, 37)], d, .3, .3, .4, .1, ((0, "m"), (2, "u"), (4, "o"), (7, "m")), 9, [(0, 0), (1.5, .7), (3, 1), (5.2, .8), (7, 0)]); y += v * .7; f = 220.; t = T(d)[: len(y)]; y += .02 * np.sin(2 * np.pi * 261.6 * t) * env(len(y), [(0, 0), (2.6, 0), (2.62, 1), (7, 0)]) + .012 * np.sin(2 * np.pi * 523.8 * t) * env(len(y), [(0, 0), (2.6, 0), (2.62, 1), (5, 0)])
    return fade(far(y, "valley", -3, 100, 2200, 2.6), .02, 2.)
@var("wild_dragon", 3, lev=-13, group="life", note="other dragons: 1 distant territorial call, 2 a hooting challenge, 3 a high thin scream. None shares your dragon's timbre")
def _(i):
    from sfx_dragon import roar
    if i == 0: return roar([(0, 95), (.5, 175), (1.6, 196), (2.4, 233), (2.7, 165), (3.4, 82)], 3.4, [(0, 0), (.5, .8), (2.4, 1), (3.4, 0)], ((0, "u"), (1, "o"), (2.4, "a"), (3.4, "u")), .5, .45, .35, .16, 400, (("bear-growls/**/bear_01.flac", 0, -4, .4, 0, 2.6), ("donkey-bray/*", 0, -11, .35, .4, 2.6)), voices=((0, .8), (3.1, .4)), tail=("valley", -1, 3.0), bed=.7)
    if i == 1: return roar([(0, 120), (.18, 262), (.5, 247), (.62, 130), (.75, 294), (1.2, 277), (1.32, 140), (1.45, 330), (2.5, 220)], 2.6, [(0, 0), (.15, 1), (.55, .6), (.63, .1), (.78, 1), (1.2, .7), (1.33, .1), (1.5, 1), (2.6, 0)], ((0, "u"), (1.4, "o"), (2.6, "u")), .6, .25, .15, .12, 420, (("80-cc0-creature-sfx/**/troll_0*.ogg", 0, -6, .3, 0, 2.4),), voices=((0, .9), (7.02, .2)), tail=("valley", -4, 2.6), bed=.6)
    return roar([(0, 380), (.12, 720), (.9, 830), (1.5, 640), (2.1, 300)], 2.1, [(0, 0), (.06, 1), (1.2, .9), (2.1, 0)], ((0, "e"), (.3, "a"), (1.4, "e"), (2.1, "o")), .7, .5, [(0, .3), (1, .6), (2.1, .3)], .3, 440, (("80-cc0-creature-sfx/**/scream_0*.ogg", 0, -5, .5, 0, 1.8), ("small-dino-raspy-calls/*", 0, -3, .3, .1, 1.9)), voices=((0, .8), (-5, .4)), tail=("valley", -4, 2.6), bed=.8)
@var("murmur_flock", 2, lev=-22, group="life", note="a Murmur turning over you: ten thousand small wings, one breath")
def _(i):
    d = (2.6, 3.4)[i]; n = int(d * SR); r = rng(500 + i); y = np.zeros(n); f = env(n, [(0, 700), (d * .45, 1900), (d, 600)], "exp"); w = tv(pink(n, r, .5), f, .7, "bp"); fl = np.zeros(n)
    for k in range(420): t0 = np.clip(r.normal(d * .45, d * .17), 0, d - .1); q = int(.045 * SR); s = bp(white(q, r), 700, 4200) * np.hanning(q); add(fl, s, t0, r.uniform(.2, 1))
    return (nz(w) * .6 * env(n, [(0, 0), (d * .45, 1), (d, 0)], "cos") + nz(fl) * .8 * env(n, [(0, 0), (d * .1, .6), (d * .9, .6), (d, 0)])) * .2
if __name__ == "__main__": main()
