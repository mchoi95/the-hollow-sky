"""The three tones, fire, and the book."""
from sfxlib import *
from sfx_world import far, nz
from sfx_dragon import fire_core, fire_tex
D3 = 146.83
def overtone(d, f0, sweep, q=22, seed=1, amp=None, nh=18):
    """one low note whose own harmonics are picked out one after another, as a throat-singer does: the listening tone"""
    r = rng(seed); n = int(d * SR); t = np.arange(n) / SR; ph = 2 * np.pi * np.cumsum(f0 * 2 ** (.05 * wander(n, r, 2, -1, 1) / 12)) / SR; fc = env(n, sweep, "exp"); y = np.zeros(n)
    for h in range(1, nh + 1): y += np.sin(h * ph + h) * np.exp(-.5 * (np.log2(h * f0 / fc) / (2.2 / q)) ** 2) * (1 + .15 * np.sin(2 * np.pi * (4.1 + .1 * h) * t))
    b = sum(np.sin(h * ph) * .5 / h for h in (1, 2, 3)); return (y + b * .35) * env(n, amp or [(0, 0), (.1, 1), (d * .7, .8), (d, 0)], "cos")
@sfx("magic_ember_cast", lev=-14, group="magic", note="a word that burns: consonant, spark, gone")
def _():
    y = np.zeros(int(1.0 * SR)); n = int(.8 * SR); r = rng(1); t = np.arange(n) / SR; add(y, smack_(1), .06, .6); b = tv(pink(n, r, .5), 500 + 2600 * np.exp(-((t - .1) / .09) ** 2), .8, "bp"); add(y, nz(b) * env(n, [(0, 0), (.08, 1), (.25, .45), (.8, 0)], "cos") * .22, 0, 1.); add(y, throat([(0, 110), (.08, 165), (.35, 98)], .4, 1.05, .5, .3, .5, ((0, "o"), (.12, "a"), (.4, "e")), 4, [(0, 0), (.05, 1), (.4, 0)]), .02, .9); add(y, thump(260, 120, .3, .06, .3, 1), .06, .6); f = fire_core(.6, 3); add(y, f * env(len(f), [(0, 0), (.08, 1), (.6, 0)]), .08, .9); return y
def smack_(seed, a=300, b=2600, d=.15, dec=.015): x = bp(white(len(T(d)), rng(seed)), a, b) * np.exp(-T(d) / dec); return x / np.abs(x).max()
@sfx("magic_ember_flight_loop", "loop", lev=-24, group="magic", loop=(2.0, .3), note="the bolt in the air, positional; Doppler it")
def _(): r = rng(5); n = int(2.5 * SR); f = fire_core(2.5, 9); t = np.arange(n) / SR; return (f * (.7 + .3 * np.sin(2 * np.pi * 13 * t)) + nz(tv(pink(n, r, .4), 1500 + 400 * wander(n, r, 6, -1, 1), 2, "bp")) * .06)
@sfx("magic_ember_impact", lev=-11.5, group="magic", note="strikes, blooms, and drops sparks")
def _():
    y = np.zeros(int(1.9 * SR)); add(y, thump(230, 80, .5, .1, .8, 2), 0, 1.); b = bp(white(int(.5 * SR), rng(7)), 160, 1300) * np.exp(-T(.5) / .07); add(y, b / np.abs(b).max(), 0, .9); f = fire_core(1.2, 11); add(y, f * env(len(f), [(0, 0), (.02, 1), (.3, .5), (1.2, 0)], "cos"), .0, 1.5); C = G("fire-crackling/*", tr=False); add(y, fade(hp(C[int(.4 * SR): int(1.9 * SR)], 600), .05, .7), .25, .3); r = rng(8)
    for _ in range(22): k = int(.02 * SR); add(y, hp(white(k, r), 2400) * np.exp(-np.arange(k) / 130), .05 + r.random() ** 1.7 * 1.3, r.uniform(.02, .09))
    return fade(far(sat(y, 1.2), "valley", -14, 150, 3500, .4), .0005, .7)
@sfx("magic_toll_cast", lev=-10.5, group="magic", note="a struck note the size of a door. Send the ring of force out at 0; grass flattens with it")
def _():
    import bells; y = np.zeros(int(4.6 * SR)); g = bells.great("grandmother")[: int(4.4 * SR)]; add(y, g / np.abs(g).max(), .0, .75); h = bells.great("ashtongue")[: int(3. * SR)]; add(y, h / np.abs(h).max(), .004, .3); add(y, thump(150, 55, 1., .2, .4, 3), 0, .8); add(y, smack_(9, 170, 900, .3, .05), 0, .8); add(y, whoosh(1.4, [(0, 1600), (.25, 700), (1.4, 160)], .6, 12, [(0, 0), (.02, 1), (.4, .5), (1.4, 0)]), .01, 1.7); return fade(far(sat(y, 1.1), "valley", -11, 100, 3000, .8), .0005, 2.8)
@sfx("magic_hark_cast", lev=-18, group="magic", note="the listening tone: one low D, its harmonics opening upward for 2.6 s while the line of light runs out. Duck the world 6 dB under it")
def _():
    y = np.zeros(int(3.4 * SR)); a = overtone(3.2, D3, [(0, 300), (2.5, 2350), (3.2, 2500)], 20, 3, [(0, 0), (.25, .8), (2.3, 1), (3.2, 0)]); add(y, nz(a) * .13, 0, 1.); r = rng(4); n = int(3.2 * SR); add(y, nz(tv(pink(n, r, .4), env(n, [(0, 400), (2.6, 3000), (3.2, 3000)], "exp"), 3, "bp")) * env(n, [(0, 0), (2.2, 1), (3.2, 0)], "cos") * .035, 0, 1.); v = throat([(0, D3), (3.2, D3)], 3.2, .95, .02, 0, .15, ((0, "m"), (.8, "o"), (2., "a"), (3.2, "i")), 6, [(0, 0), (.4, .8), (2.2, .8), (3.2, 0)], bw=.6); add(y, v, 0, .35); return fade(far(y, "valley", -3, 150, 6000, 1.8), .01, 1.8)
@var("magic_hark_answer", 3, lev=-21, group="magic", note="what replies: 1 a living thing (two soft heart-knocks and a warm hum), 2 metal or a bell, 3 someone's name. Pan and delay by distance")
def _(i):
    y = np.zeros(int(1.8 * SR)); r = rng(20 + i); t = T(1.6)
    if i == 0: add(y, thump(210, 120, .3, .07, 0, 1), .01, .6); add(y, thump(195, 110, .3, .07, 0, 2), .23, .45); add(y, nz(overtone(1.3, 220., [(0, 440), (1.3, 660)], 14, 7)) * .07, .02, 1.)
    elif i == 1:
        for f, a, d in ((587.3, 1, .6), (588.4, .7, .6), (1174.7, .6, .45), (1409, .3, .35), (1762, .35, .3), (3530, .1, .15)): add(y, a * np.sin(2 * np.pi * f * t + r.random() * 6) * np.exp(-t / d) * np.minimum(1, t / .004), .005, .12)
    else: v = throat([(0, 220), (.25, 293.7), (.6, 261.6), (1.0, 220)], 1.05, 1.05, .03, 0, .7, ((0, "m"), (.25, "a"), (.6, "e"), (1.05, "m")), 24, [(0, 0), (.15, 1), (.7, .8), (1.05, 0)], bw=.8); add(y, v, .01, .8)
    return fade(far(y, "valley", -4, 200, 5000, 1.2), .002, 1.2)
@sfx("fire_building_loop", "loop", lev=-17, group="magic", loop=(10.0, 1.0), br=72, note="a house burning. Positional; add amb_fire_hearth_loop for detail when near")
def _():
    d = 11.2; r = rng(31); n = int(d * SR); y = nz(fire_core(d, 33)) * .7 * (.75 + .35 * wander(n, r, .7)) + nz(tex_loop(G("fireplace-sound-loop/*", tr=False), d, .1, 5, 2.)[:n]) * .35 + nz(tv(pink(n, r, .8), 420 + 200 * wander(n, r, 1.1, -1, 1), 1., "bp")) * .5 * (.6 + .5 * wander(n, r, 1.7)); C = G("fire-crackling/*", tr=False)
    for k in range(16): s = int(r.integers(0, len(C) - int(.5 * SR))); add(y, fade(pitch(hp(C[s: s + int(.45 * SR)], 300), r.uniform(-8, -2)), .005, .15) / C.std(), r.uniform(0, d - 1.), r.uniform(.3, .9))
    for k in range(5): w = pitch(G("100-cc0-metal-and-wood-sfx/**/wood_cracking_0*.ogg", k), r.uniform(-9, -4)); add(y, w / np.abs(w).max(), r.uniform(.5, d - 1.5), r.uniform(1.5, 3))
    return eq(y, ("low", 110, -4, .7))
@sfx("fire_collapse", lev=-11.5, group="magic", note="roof timbers go: crack, a held breath, then all of it")
def _():
    y = np.zeros(int(4.2 * SR)); r = rng(41); w = pitch(G("100-cc0-metal-and-wood-sfx/**/wood_breaking_0*.ogg", 0), -7); add(y, w / np.abs(w).max(), .02, .8); c = pitch(G("tree-chop-fall-thud/*"), -5); c = c[int(.5 * SR):]; add(y, c / np.abs(c).max(), .25, .5)
    for k in range(9): t0 = .95 + .5 * r.random() ** .7 + .1 * k; q = pitch(G("100-cc0-metal-and-wood-sfx/**/wood_falling_0*.ogg", k), r.uniform(-9, -4)); add(y, q / np.abs(q).max(), t0, r.uniform(.4, .8)); add(y, thump(r.uniform(150, 240), 70, .5, .09, .3, k), t0, .5)
    add(y, smack_(42, 150, 800, .9, .16), 1.1, 1.); f = fire_core(2.4, 43); add(y, f * env(len(f), [(0, 0), (.15, 1), (.7, .6), (2.4, 0)], "cos"), 1.1, 1.3); add(y, debris(2., 40, "80-cc0-rpg-sfx/**/item_wood_0*.ogg", 44, -8, 0, 1.4), 1.2, .3); return fade(far(sat(y, 1.2), "valley", -13, 120, 3000, .6), .001, 1.2)
@sfx("fire_steam", lev=-16, group="magic", note="water on fire")
def _(): n = int(2.6 * SR); r = rng(51); t = np.arange(n) / SR; s = tv(white(n, r), 5200 * np.exp(-t / 1.3) + 700, .5, "bp"); b = bp(pink(n, r, .5), 250, 1100); w = G("40-cc0-water-splash-slime-sfx/**/splash_*.ogg", 6); y = nz(s) * np.minimum(1, t / .02) * np.exp(-t / .62) * .22 * (.8 + .4 * wander(n, r, 18)) + nz(b) * np.minimum(1, t / .05) * np.exp(-t / .5) * .14; add(y, w / np.abs(w).max(), 0, .5); C = G("40-cc0-water-splash-slime-sfx/**/loop_bubbles_1.ogg", tr=False); add(y, fade(nz(C[: int(1.4 * SR)]) * .05, .1, .8), .2, 1.); return eq(y, ("high", 7000, -5, .7))
# ---------- interface: paper, wood, ink. Nothing electronic
@sfx("ui_page", lev=-24, group="ui", note="turning a leaf of the Book")
def _(): x = G("10-book-page-flips/**/*.ogg", 4); return eq(fade(x[: int(1.1 * SR)], .004, .2), ("high", 6000, -5, .7), ("low", 250, 3, .7))
@sfx("ui_confirm", lev=-26, group="ui", note="a fingertip on wood and a breath of D and A")
def _(): y = np.zeros(int(.9 * SR)); w = pitch(G("80-cc0-rpg-sfx/**/item_wood_0*.ogg", 1), 1); add(y, fade(w[: int(.15 * SR)], .0008, .05) / np.abs(w).max(), 0, .4); t = T(.85); [add(y, a * np.sin(2 * np.pi * f * t) * np.minimum(1, t / .006) * np.exp(-t / d), .004, .16) for f, a, d in ((587.3, 1, .18), (880, .7, .15), (1174.7, .25, .09))]; return y
@sfx("ui_back", lev=-27, group="ui", note="the same wood, set down")
def _(): y = np.zeros(int(.7 * SR)); w = pitch(G("80-cc0-rpg-sfx/**/item_wood_0*.ogg", 2), -4); add(y, fade(w[: int(.2 * SR)], .0008, .06) / np.abs(w).max(), 0, .5); t = T(.65); [add(y, a * np.sin(2 * np.pi * f * t) * np.minimum(1, t / .008) * np.exp(-t / d), .004, .13) for f, a, d in ((440, 1, .13), (293.7, .8, .16))]; return y
@sfx("ui_name_written", lev=-23, group="ui", note="quill: five strokes, a lift, one last stroke; time the ink to it (2.1 s)")
def _():
    y = np.zeros(int(2.5 * SR)); r = rng(61)
    for t0, L, a in ((.03, .16, .8), (.24, .11, .6), (.4, .24, .9), (.72, .13, .7), (.9, .33, 1.), (1.62, .42, .9)): n = int(L * SR); s = tv(white(n, r), env(n, [(0, 2300), (L * .5, 3500), (L, 2000)]), 1.3, "bp") * (.5 + .5 * wander(n, r, 70)) * np.maximum(.15, np.abs(np.sin(np.pi * np.linspace(0, 1 + 2 * L / .16, n)))) ; add(y, nz(s) * .16 * env(n, [(0, 0), (.012, 1), (L * .8, .8), (L, 0)]), t0, a); add(y, lp(nz(s), 900) * .05 * env(n, [(0, 0), (.01, 1), (L, 0)]), t0, a)
    p = G("100-cc0-sfx/**/paper_0*.ogg", 1); add(y, fade(lp(p, 3000)[: int(.5 * SR)], .02, .2), 2.0, .16); return y
@sfx("ui_saved", lev=-26, group="ui", note="the Book closes; far off, one bell")
def _(): y = np.zeros(int(2.8 * SR)); b = pitch(G("80-cc0-rpg-sfx/**/book_0*.ogg", 2), -3); add(y, fade(b[: int(.5 * SR)], .002, .15) / np.abs(b).max(), 0, .5); t = T(2.4); [add(y, a * np.sin(2 * np.pi * f * t) * np.minimum(1, t / .01) * np.exp(-t / d), .28, .1) for f, a, d in ((293.7, 1, .8), (294.3, .6, .8), (587.3, .6, .5), (352.4, .25, .5), (880.5, .2, .35))]; return fade(far(y, "valley", -9, 250, 4000, .6), .001, 1.)
if __name__ == "__main__": main()
