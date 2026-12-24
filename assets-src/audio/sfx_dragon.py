"""The dragon. Three ages of one voice: hoarse young, grown, magnificent (its resonances settle on D and A, the call's own notes)."""
from sfxlib import *
FL = "large-wings-flap/**/*.flac"; CL = "rpg-sound-pack/**/cloth*.wav"; LEA = "fantasy-weapons-and-apparel-sfx-library/x/sfx/*leather*.wav"
def flaps():
    x = G(FL, 0, hpf=40); n = len(x); return [x[int(a * n): int(b * n)] for a, b in ((0, .37), (.40, .77), (.79, 1.))]
# ---------- wings
@var("dragon_wing_heavy", 4, lev=-13, group="dragon", note="play on every down-beat under power; pitch by body size 0.94-1.06")
def _(i):
    r = rng(100 + i); n = int(1.15 * SR); y = np.zeros(n); f = pitch(flaps()[i % 3], -2.5 - .8 * i); pk = .15 + .02 * i                                # recorded wing beat, slowed
    add(y, fade(f, .03, .12), 0, 1.0); w = whoosh(1.1, [(0, 160), (pk, 620 - 40 * i), (.45, 240), (1.1, 120)], .8, 11 + i, [(0, 0), (pk, 1), (.3, .55), (1.1, 0)]); add(y, w, 0, 1.6)
    b = thump(150 - 8 * i, 78, .6, .11, .1, i); add(y, b, pk - .03, .5); mem = bp(white(int(.5 * SR), r), 170, 420) * env(int(.5 * SR), [(0, 0), (.015, 1), (.09, .35), (.5, 0)], "cos"); add(y, mem / np.abs(mem).max(), pk - .02, .5)        # the membrane filling: a drum-skin 'whump' at 170-420 Hz so a phone can carry it
    c = pitch(G(CL, i), -7); add(y, fade(hp(c, 350), .01, .1), pk + .04, .22); d = G("dragon-flap-0/*.wav"); add(y, fade(d[: int(1.05 * SR)], .02, .4), pk - .05, .5); return sat(y, .9)
@var("dragon_wing_huge", 2, lev=-11.5, group="dragon", note="far larger wings than yours: wild dragons and hushwyrms passing close")
def _(i):
    n = int(1.9 * SR); y = np.zeros(n); f = pitch(flaps()[i], -7 - i); add(y, fade(f, .06, .2), 0, 1.0); pk = .30 + .03 * i; r = rng(150 + i); add(y, whoosh(1.85, [(0, 120), (pk, 430), (.8, 190), (1.85, 90)], .7, 61 + i, [(0, 0), (pk, 1), (.55, .5), (1.85, 0)]), 0, 2.0)
    add(y, thump(140, 60, .9, .2, .1, i), pk - .03, .6); m = bp(white(int(.8 * SR), r), 150, 380) * env(int(.8 * SR), [(0, 0), (.03, 1), (.18, .35), (.8, 0)], "cos"); add(y, m / np.abs(m).max(), pk - .03, .6); add(y, fade(G("dragon-flap-0/*.wav")[: int(1.5 * SR)], .02, .6), pk - .08, .7); return sat(y, 1.0)
@var("dragon_wing_light", 3, lev=-18, group="dragon", note="cruise and glide-correcting beats")
def _(i):
    n = int(.8 * SR); y = np.zeros(n); f = pitch(flaps()[(i + 1) % 3], .5 - i); add(y, fade(f, .04, .15), 0, .8); pk = .13 + .02 * i
    add(y, whoosh(.78, [(0, 220), (pk, 760 + 60 * i), (.35, 330), (.78, 170)], .7, 31 + i, [(0, 0), (pk, 1), (.25, .5), (.78, 0)]), 0, 1.3); add(y, hp(pitch(G(CL, i + 1), -4), 500), pk + .02, .12); return y
@sfx("dragon_wing_fold", lev=-19, group="dragon", note="wings close: start of a dive")
def _():
    y = np.zeros(int(1.1 * SR)); r = rng(5)
    for k in range(7): c = pitch(G(LEA, int(r.integers(12))), r.uniform(-9, -4)); add(y, fade(hp(c, 160), .01, .05), .05 + .09 * k + r.uniform(0, .03), .5 - .03 * k)
    add(y, whoosh(1.0, [(0, 700), (.5, 300), (1, 150)], .9, 6, [(0, 0), (.12, .8), (1, 0)]), 0, 1.0); add(y, pitch(flaps()[1], -5)[: int(.4 * SR)] * .6, .55); return y
@sfx("dragon_wing_open", lev=-13, group="dragon", note="wings snap open: end of a dive, air brake")
def _():
    y = np.zeros(int(1.5 * SR)); r = rng(8); w = whoosh(.25, [(0, 300), (.2, 1400)], .8, 9, [(0, 0), (.2, 1), (.25, 0)]); add(y, w, 0, .9)
    crack = bp(white(int(.12 * SR), r), 350, 3200) * np.exp(-T(.12) / .016); add(y, crack / np.abs(crack).max(), .19, .75); add(y, thump(190, 95, .5, .1, .5, 3), .19, 1.0)
    fl = pink(int(1.2 * SR), r, .8); t = T(1.2)[: len(fl)]; fl = tv(fl, 260 + 900 * np.exp(-t / .2), .9, "bp"); fl *= np.exp(-t / .33) * (.55 + .45 * np.sin(2 * np.pi * np.cumsum(17 - 6 * t) / SR)); add(y, fl / np.abs(fl).max(), .2, .9); add(y, pitch(flaps()[0], -3), .12, .9); return sat(y, 1.1)
@sfx("dragon_takeoff", lev=-12, group="dragon", note="crouch, heave, ground lets go, first two enormous beats (0.75 s and 1.6 s)")
def _():
    y = np.zeros(int(3.1 * SR)); r = rng(12); g = rb(G("gorilla-sounds/**/gorilla_snarl_0*.flac", 1), 1.5, -7); add(y, fade(g, .08, .2), .1, .5); br = throat([(0, 70), (.5, 96), (1.0, 62)], 1.1, .33, .5, .3, .5, ((0, "u"), (.5, "o"), (1.1, "a")), 2, [(0, 0), (.35, .7), (.6, 1), (1.1, 0)]); add(y, br, .05, 2.2)
    for k, (t0, a) in enumerate(((.0, .3), (.18, .3), (.42, .5))): c = pitch(G("different-steps*/x/gravel.ogg"), -5 - k); add(y, fade(c[: int(.5 * SR)], .01, .1), t0, a)
    add(y, thump(120, 55, .6, .13, .7, 5), .62, .8); add(y, debris(1.6, 26, "80-cc0-rpg-sfx/**/stones_0*.ogg", 4, -7, 2), .66, .3)
    for k, t0 in enumerate((.72, 1.62)): b = REG[f"dragon_wing_heavy_{k+1}"]["fn"](); b = pitch(b / np.abs(b).max(), -2 + k); add(y, b, t0 - .12, 1.15 - .15 * k)
    add(y, whoosh(2.0, [(0, 200), (.6, 700), (2, 250)], .6, 7, [(0, 0), (.6, .8), (2, 0)]), .7, .9); return sat(y, .8)
@sfx("dragon_landing", lev=-11, group="dragon", note="four-beat landing: hind feet, forefeet, settle, scree running away downhill")
def _():
    y = np.zeros(int(3.4 * SR)); r = rng(20)
    for k, (t0, a, f) in enumerate(((.025, 1., 105), (.165, .8, 125), (.44, .45, 140))):
        add(y, thump(f * 1.6, f * .6, .7, .14, .8, 30 + k), t0, a); s = pitch(G("100-cc0-sfx/**/slam_0*.ogg", k + 1), -8); add(y, fade(lp(s, 2500)[: int(.7 * SR)], .001, .2), t0, .55 * a); b = bp(white(int(.3 * SR), r), 170, 800) * np.exp(-T(.3) / .06); add(y, b / np.abs(b).max(), t0, .8 * a)
        c = pitch(G("different-steps*/x/gravel.ogg"), -7 + k); add(y, fade(c, .005, .1), t0 - .02, .7 * a)
    add(y, debris(2.9, 60, "80-cc0-rpg-sfx/**/stones_0*.ogg", 9, -9, 4, 1.6), .12, .32); add(y, debris(2.6, 40, "42-snow*/**/*gravel*.flac", 10, -6, 3, 1.8), .17, .25)
    g = rb(G("gorilla-sounds/**/gorilla_snarl_0*.flac", 2), 1.3, -9); add(y, fade(lp(g, 1500), .05, .2), .3, .3); add(y, pitch(flaps()[2], -4), .0, .5); add(y, hp(pitch(G("rpg-sound-pack/**/cloth-heavy.wav"), -6), 200), .6, .3); return sat(y, 1.0)
# ---------- breath and body
def breath(d, up, seed, k=.33, rough=.2, wet_=.15, lo=260, hi=900):
    r = rng(seed); n = int(d * SR); f = env(n, [(0, lo), (d * .4, hi), (d, lo)] if up else [(0, hi * .85), (d * .3, hi * .7), (d, lo * .8)], "exp"); x = pink(n, r, .7); y = tv(x, f, 1.1, "bp") + .5 * tv(x, f * 2.3, 1.6, "bp") + .5 * bp(x, 120, 340); y /= y.std()
    fl = .5 + .5 * np.maximum(0, np.sin(2 * np.pi * np.cumsum(22 + 6 * wander(n, r, 5, -1, 1)) / SR)) ** 2; y *= (1 - rough + rough * fl * 1.5); return y * env(n, [(0, 0), (d * .35, 1), (d * .55, .8), (d, 0)] if up else [(0, 0), (d * .12, 1), (d * .4, .6), (d, 0)], "cos") * .15
@sfx("dragon_breath_calm_loop", "loop", lev=-25, group="dragon", loop=(12.0, .6), note="three slow breaths, none alike; through the saddle more than the air")
def _():
    L = 12.6; y = np.zeros(int(L * SR) + SR); gb = G("ghost-breath/*")
    for k, t0 in enumerate((.35, 4.3, 8.25)):
        a = 1.45 + .1 * k; add(y, breath(a, True, 40 + k), t0, .75); b = 1.95 - .1 * k; add(y, breath(b, False, 50 + k, lo=200, hi=640), t0 + a + .12, 1.0)
        e = fade(rb(gb, b / 3.3, -9), .2, .5); add(y, lp(e, 1400), t0 + a + .1, .09); p = throat([(0, 46 + 2 * k), (b, 38)], b, .3, .7, .5, .35, ((0, "u"), (b, "m")), 60 + k, [(0, 0), (.3, 1), (b, 0)]); add(y, p, t0 + a + .1, .16)
    return y
@sfx("dragon_breath_tired_loop", "loop", lev=-21, group="dragon", loop=(9.0, .5), note="blown: five ragged breaths with a rasp; cross-fade from calm by stamina")
def _():
    L = 9.5; y = np.zeros(int(L * SR) + SR); r = rng(3)
    for k in range(5):
        t0 = .25 + k * 1.78 + r.uniform(-.05, .05); add(y, breath(.7, True, 70 + k, rough=.5, lo=380, hi=1250), t0, .9); add(y, breath(.95, False, 80 + k, rough=.65, lo=260, hi=900), t0 + .74, 1.2)
        s = rb(G("camel-groan/**/camel_01.flac")[int(.4 * k * SR):][: int(.9 * SR)], 1, -5); add(y, fade(lp(s, 1800), .2, .4), t0 + .74, .07 + .03 * (k % 2))
    return y
@sfx("dragon_rumble_loop", "loop", lev=-23, group="dragon", loop=(11.0, .8), note="contentment: a purr you feel in the saddle. Fade in when stroked, resting, or gliding at high bond")
def _():
    d = 11.8; r = rng(17); n = int(d * SR); t = np.arange(n) / SR; am = .5 + .5 * env(n, [(0, .6), (2.4, 1), (4.6, .35), (7.2, 1), (9.2, .4), (11.8, .7)], "cos"); rate = 21 + 3.5 * am + 1.5 * wander(n, r, 3, -1, 1)
    body = throat([(0, 73.4), (3, 74.5), (6, 72), (9, 73.4), (12, 73.4)], d, .42, .25, .15, .2, ((0, "m"), (3, "u"), (6, "m"), (9, "o"), (12, "m")), 5); ph = np.cumsum(rate) / SR; pu = np.maximum(0, np.cos(2 * np.pi * ph)) ** 3
    body = eq(body, ('low', 150, -5, .7), ('peak', 330, 5, .6), ('peak', 700, 3, .7)); y = body * (.18 + pu * 1.3) * am + bp(pink(n, r, .8), 130, 900) * pu * am * .25 / 2 + .12 * am * np.sin(2 * np.pi * 146.8 * t + .7 * np.sin(2 * np.pi * .3 * t)) * (.4 + pu) * .4; pu2 = bp(G("silent-beast-growls4/silent_beast_growl_1.mp3"), 80, 1500); y += tex_loop(pu2, d - .5, .5, 4, 1.0)[: n] * .02 * am if len(pu2) > SR else 0; return y
# ---------- small voice
@var("dragon_growl", 3, lev=-17, group="dragon", note="1 curious (rises), 2 annoyed, 3 warning with teeth")
def _(i):
    d = (1.5, 1.3, 2.1)[i]; f = ([(0, 62), (.5, 70), (1.1, 95), (1.5, 88)], [(0, 88), (.3, 80), (1.3, 58)], [(0, 58), (.6, 66), (1.4, 74), (2.1, 52)])[i]; v = (((0, "m"), (.6, "u"), (1.4, "o")), ((0, "o"), (.4, "e"), (1.3, "m")), ((0, "m"), (.7, "r"), (1.5, "e"), (2.1, "m")))[i]
    y = throat(f, d, .36, (.35, .6, .75)[i], (.35, .5, .6)[i], (.2, .25, .3)[i], v, 90 + i, [(0, 0), (.15, .7), (d * .6, 1), (d, 0)]); y = grit(y, (31, 26, 23)[i], (.45, .6, .7)[i], i); a = rb(G(("bear-growls/**/bear_01.flac", "gorilla-sounds/**/gorilla_snarl_03.flac", "dog-snarl-grunt-grumble/**/dog-snarl.flac")[i]), 1.2, (-7, -8, -10)[i])
    add(y, fade(sh(a, d), .1, .3) * env(len(sh(a, d)), [(0, .4), (d * .6, 1), (d, 0)]), 0, (.12, .2, .2)[i]); return sat(y * 3, .9)
@sfx("dragon_snort", lev=-16, group="dragon", note="snort / sneeze with a lick of sparks; idle fidget")
def _():
    r = rng(33); y = np.zeros(int(1.5 * SR)); add(y, breath(.45, True, 91, lo=500, hi=1500), 0, .6); n = int(.5 * SR); x = pink(n, r, .5); t = np.arange(n) / SR; b = tv(x, 1100 * np.exp(-t / .25) + 250, .9, "bp") * (np.exp(-t / .09) + .25 * np.exp(-t / .25)) * np.minimum(1, t / .006); fl = .6 + .4 * np.sin(2 * np.pi * np.cumsum(38 - 20 * t) / SR); add(y, b * fl / np.abs(b).max(), .47, .8)
    add(y, thump(140, 75, .3, .05, .1, 2), .47, .4); g = rb(G("80-cc0-creature-sfx/**/nose.ogg"), 1.3, -6); add(y, g, .44, .4); add(y, throat([(0, 105), (.35, 68)], .4, .36, .5, .4, .4, ((0, "e"), (.4, "m")), 7, [(0, 0), (.03, 1), (.4, 0)]), .5, 1.0)
    for _ in range(14): k = int(.02 * SR); add(y, hp(white(k, r), 2500) * np.exp(-np.arange(k) / SR / .003), .55 + r.random() ** 2 * .6, r.uniform(.02, .07))
    return y
@var("dragon_chirrup", 3, lev=-18, group="dragon", note="small questioning voice, unexpectedly sweet; asks, asks again, answers (3 lands on A)")
def _(i):
    d = (.75, 1.05, .95)[i]; f = ([(0, 180), (.15, 230), (.4, 220), (.7, 392)], [(0, 220), (.25, 294), (.45, 247), (.6, 262), (1.0, 440)], [(0, 294), (.25, 392), (.5, 349), (.9, 220)])[i]; r = rng(120 + i); n = int(d * SR)
    y = throat(f, d, .55, .12, [(0, .4), (d * .4, .05), (d, 0)], .18, ((0, "u"), (d * .5, "o"), (d, "u")), 130 + i, [(0, 0), (.06, .8), (d * .3, .5), (d * .75, 1), (d, 0)], bw=.7); tr = 1 - .55 * env(n, [(0, 1), (d * .5, .6), (d * .7, 0), (d, 0)]) * (.5 + .5 * np.cos(2 * np.pi * np.cumsum(np.full(n, 27.)) / SR)); y = y * tr; y += lp(np.roll(y, 40), 900) * .3; c = rb(G("small-dino-raspy-calls/*")[: int(.6 * SR)], d / .6, -9); add(y, lp(c, 2500) * env(len(c), [(0, .4), (d, 0)]), 0, .05); return y
@sfx("dragon_jaw_snap", lev=-13, group="dragon", note="jaw shut on air or on something")
def _():
    y = np.zeros(int(.7 * SR)); r = rng(6); add(y, breath(.18, True, 93, lo=500, hi=1400), 0, .5)
    for k, (t0, a) in enumerate(((.17, 1), (.182, .7), (.21, .35))): w = pitch(G("100-cc0-metal-and-wood-sfx/**/wood_hit_0*.ogg", k + 1), -5 - k); add(y, fade(w[: int(.25 * SR)], .0005, .08), t0, a * .7)
    c = bp(white(int(.06 * SR), r), 700, 4200) * np.exp(-T(.06) / .007); add(y, c / np.abs(c).max(), .17, .5); add(y, thump(210, 110, .3, .05, .3, 4), .17, .8); add(y, grit(throat([(0, 80), (.3, 60)], .35, .36, .6, .5, .3, ((0, "e"), (.35, "m")), 8, [(0, 0), (.05, 1), (.35, 0)]), 30, .5), .22, .8); return y
# ---------- roars
def roar(f, d, amp, vow, k, rough, sub, breath_, seed, beds, voices=((0, 1.),), tail=("valley", -9, 2.2), grain=0., harm=None, bed=1., tilt=3.):
    n = int(d * SR); y = np.zeros(n); E = env(n, amp, "cos")
    for j, (sm, g) in enumerate(voices): y += g * throat([(a, b * 2 ** (sm / 12)) for a, b in f], d, k * (1 if j != 1 else .85), rough, sub, breath_, vow, seed + 7 * j, None, bw=1.0, tilt=tilt)
    if grain: y = grit(y, grain, .3, seed)
    B = np.zeros(n)
    for j, (pat, i, sm, g, t0, dd) in enumerate(beds): a = G(pat, i) if isinstance(pat, str) else pat; a = hp(rb(a, dd / (len(a) / SR), sm), 110); a = fade(a, .06, dd * .3); add(B, a / (np.sqrt((a ** 2).mean()) + 1e-9) * .2, t0, g * bed)
    y = (y + B) * E; hot = hp(y, 700); y = y + hot * (E ** 2) * 1.5                                                        # vocal effort: the louder it gets, the brighter it gets
    y = sat(y * 1.9, 1.1) * .7                                                                                             # throat overdrive: the odd harmonics are what a phone speaker hears as size
    if harm is not None: add(y, harm, 0)
    z = np.pad(y, (0, int(tail[2] * SR))); w = mono(reverb(st(z), tail[0], 140, 6500)); w = w / (np.sqrt((w ** 2).mean()) + 1e-9) * np.sqrt((z ** 2).mean()); w = np.pad(w, (0, len(z)))[: len(z)]; return fade(z + w * db(tail[1]), 0, .9)
def brass_glow(d, notes, amp):
    """real low brass and bowed tagelharpa inside the voice, so it is felt as music and not heard as instruments"""
    import bank; y = np.zeros(int(d * SR)); r = rng(4)
    for key, m, g, t0 in notes:
        B = [b for b in bank.get(key)]; b = min(B, key=lambda q: abs(q["midi"] - m) - .3 * float(np.max(q["lv"]) if np.ndim(q["lv"]) or isinstance(q["lv"], (int, float)) else 0)); x = mono(np.asarray(b["x"], float)); x = pitch(x, m - b["midi"]); x = sh(x, min(d - t0, len(x) / SR)); x = fade(x, .25, .7); add(y, x / np.sqrt((x ** 2).mean() + 1e-12) * .2, t0, g)
    return lp(y, 2400) * env(len(y), amp, "cos")
@var("dragon_roar_young", 2, lev=-13, group="dragon", note="bond 0-2: hoarse, cracks upward, runs out of breath; a voice nobody ever answered")
def _(i):
    if i == 0: f = [(0, 120), (.2, 185), (.62, 205), (.66, 330), (.78, 345), (.82, 190), (1.25, 150), (1.5, 105)]; d = 1.55; am = [(0, 0), (.12, .9), (.6, 1), (.8, .7), (1.2, .5), (1.55, 0)]
    else: f = [(0, 140), (.15, 210), (.5, 235), (.9, 180), (.95, 120), (1.3, 170), (1.35, 260), (1.6, 140)]; d = 1.7; am = [(0, 0), (.1, 1), (.5, .9), (.92, .35), (1.15, .75), (1.4, .4), (1.7, 0)]
    return roar(f, d, am, ((0, "u"), (.15, "a"), (d * .6, "a"), (d, "o")), .56, .75, [(0, .4), (.6, .7), (d, .8)], .38, 140 + 20 * i, (("gorilla-sounds/**/gorilla_roar.flac", 0, -1, .55, 0, 1.3), ("80-cc0-creature-sfx/**/roar_0*.ogg", i, -3, .35, .02, d * .9), ("small-dino-raspy-calls/*", 0, -5, .22, .1, d)), tail=("valley", -13, 1.1), bed=.8, tilt=2)
@var("dragon_roar_grown", 3, lev=-10.5, group="dragon", note="bond 3-5: full chest. 1 challenge, 2 long, 3 short and angry")
def _(i):
    d = (2.5, 3.3, 1.5)[i]; f = ([(0, 62), (.25, 110), (.9, 131), (1.7, 104), (2.5, 58)], [(0, 58), (.4, 98), (1.2, 147), (2.0, 139), (2.7, 98), (3.3, 55)], [(0, 90), (.12, 139), (.6, 124), (1.5, 62)])[i]; am = ([(0, 0), (.2, .9), (1.0, 1), (1.8, .65), (2.5, 0)], [(0, 0), (.35, .7), (1.2, 1), (2.2, .85), (3.3, 0)], [(0, 0), (.06, 1), (.6, .8), (1.5, 0)])[i]
    return roar(f, d, am, ((0, "u"), (d * .15, "o"), (d * .4, "a"), (d * .8, "o"), (d, "u")), .56, .4, [(0, .7), (d * .4, .35), (d, .8)], [(0, .35), (d * .4, .14), (d, .5)], 180 + 20 * i, (("gorilla-sounds/**/gorilla_roar.flac", 0, -7, .55, 0, d * .8), ("bear-growls/**/bear_02.flac", 0, -5, .45, .05, d * .95), ("cc0-deep-monster-roar/*", 0, 1, .35, 0, d), ("camel-groan/**/camel_01.flac", 0, -4, .25, d * .3, d * .7)), voices=((0, .8), (-12, .45)), grain=(34, 29, 38)[i], tail=("valley", -9.5, 2.2), bed=.75)
@var("dragon_roar_magnificent", 2, lev=-9.5, group="dragon", note="bond 6+: the voice becomes music. 1: D rising to A and holding; 2: A falling home to D. Use for bells, the high passes, the end of a great fight")
def _(i):
    D2, A2, D3 = 73.42, 110., 146.83
    if i == 0: d = 5.0; f = [(0, 55), (.35, D2), (1.05, D2 * 1.01), (1.5, A2), (3.4, A2 * 1.005), (4.2, 98), (5, 60)]; am = [(0, 0), (.4, .7), (1.1, .75), (1.7, 1), (3.3, .95), (5, 0)]; nt = (("tu_sus", 38, .7, .2), ("tb_sus", 45, .8, 1.35), ("hn_sus", 57, .5, 1.6), ("tagel_f", 50, .35, .3), ("hn_sus", 62, .35, 2.1))
    else: d = 5.4; f = [(0, 80), (.3, A2), (1.7, A2 * 1.01), (2.1, 131), (2.6, A2), (3.1, D2), (4.6, D2), (5.4, 50)]; am = [(0, 0), (.3, .95), (1.6, .9), (2.2, 1), (3.1, .85), (4.4, .7), (5.4, 0)]; nt = (("tb_sus", 45, .8, .15), ("hn_sus", 57, .55, .3), ("tu_sus", 38, .9, 2.9), ("hn_sus", 50, .5, 2.95), ("tagel_f", 45, .35, .4))
    vow = ((0, "u"), (.5, "o"), (1.6, "a"), (3.2, "a"), (4.2, "o"), (d, "u"))
    return roar(f, d, am, vow, .55, [(0, .5), (1.2, .22), (3.4, .22), (d, .7)], [(0, .5), (1.3, .12), (3.6, .15), (d, .7)], [(0, .4), (1.3, .09), (3.6, .1), (d, .5)], 260 + 20 * i, (("gorilla-sounds/**/gorilla_roar.flac", 0, -9, .3, 0, d * .5), ("bear-growls/**/bear_02.flac", 0, -7, .35, .1, d * .85), ("cc0-deep-monster-roar/*", 0, -2, .4, 0, d), ("camel-groan/**/camel_02.flac", 0, -5, .22, d * .2, d * .75)), voices=((0, .85), (-12, .4), (7.02, .28), (12, .22)), grain=0, harm=brass_glow(d, nt, [(0, 0), (.6, .6), (d * .45, 1), (d * .8, .7), (d, 0)]) * 1.0, tail=("valley", -7, 3.2), bed=.45)
@var("dragon_hurt", 2, lev=-13, group="dragon", note="1 struck, 2 badly struck; both fall away")
def _(i):
    d = (.95, 1.6)[i]; f = ([(0, 150), (.08, 262), (.3, 233), (.95, 98)], [(0, 130), (.1, 247), (.45, 262), (.5, 175), (1.0, 147), (1.6, 73)])[i]
    return roar(f, d, [(0, 0), (.04, 1), (d * .4, .8), (d, 0)], ((0, "e"), (.15, "a"), (d * .7, "o"), (d, "u")), .6, .4, [(0, .2), (d, .7)], .22, 320 + 20 * i, (("80-cc0-creature-sfx/**/hurt_0*.ogg", 2 + i, -7, .4, 0, d * .8), ("gorilla-sounds/**/gorilla_snarl_04.flac", 0, -5, .4, 0, d), ("camel-groan/**/camel_01.flac", 0, 0, .3, d * .3, d * .7)), voices=((0, .9), (-12, .3)), tail=("valley", -14, 1.0))
# ---------- fire
def fire_tex(d, seed=1): x = np.concatenate([G("catching-fire/*", tr=False), G("fireplace-sound-loop/*", tr=False)[: 12 * SR]]); return tex_loop(x, d, .1, seed, .9)
def fire_core(d, seed, lo=240, hi=1500):
    r = rng(seed); n = int(d * SR); x = pink(n, r, .9); fl = .72 + .28 * wander(n, r, 14, -1, 1) + .15 * wander(n, r, 31, -1, 1); y = bp(x, 90, 420) * 1.3 + tv(x, 700 + 350 * wander(n, r, 6, -1, 1), .8, "bp") * .9 + hp(lp(white(n, r), 5200), 2200) * .035; y = y / y.std() * .2 * np.clip(fl, .1, 1.5); f = fire_tex(d, seed)[: n]; f = f / (f.std() + 1e-9) * .09; return sat((sh(y, d) + sh(f, d)) * 2.2, 1.2) * .5
@sfx("dragon_fire_start", lev=-12, group="dragon", note="inhale 0.55 s, then ignition at 0.55 s; start the loop at 0.75 s under it")
def _():
    y = np.zeros(int(1.6 * SR)); add(y, breath(.6, True, 99, lo=350, hi=1700, rough=.4), 0, .9); add(y, throat([(0, 60), (.55, 110)], .55, .36, .5, .5, .5, ((0, "u"), (.55, "a")), 3, [(0, 0), (.5, .7), (.55, 0)]), 0, .8)
    add(y, thump(170, 62, .8, .16, .6, 4), .55, .9); r = rng(5); n = int(1.05 * SR); t = np.arange(n) / SR; b = tv(pink(n, r, .7), 2200 * np.exp(-t / .12) + 420, .7, "bp"); add(y, b / np.abs(b).max() * np.minimum(1, t / .02) * (np.exp(-t / .22)), .54, 1.0); f = fire_core(1.05, 6); add(y, f * env(n, [(0, 0), (.12, 1), (.6, .8), (1.05, 0)], "cos"), .55, 1.7); return sat(y, 1.0)
@sfx("dragon_fire_loop", "loop", lev=-14, group="dragon", loop=(4.0, .5), note="roaring jet; add 5% pitch wobble with aim speed")
def _(): y = fire_core(4.6, 21); v = throat([(0, 82), (2, 86), (4.6, 82)], 4.6, .4, .8, .6, .5, ((0, "a"), (4.6, "a")), 5); return y + v[: len(y)] * .22
@sfx("dragon_fire_end", lev=-16, group="dragon", note="jet chokes off, embers fall, one smoky breath")
def _():
    y = np.zeros(int(2.0 * SR)); n = int(.7 * SR); f = fire_core(.7, 23); add(y, f * env(n, [(0, 0), (.012, 1), (.15, .7), (.7, 0)], "cos"), 0, 1.2); r = rng(9); c = G("fire-crackling/*", tr=False); add(y, fade(c[SR: int(2.6 * SR)], .3, .8), .3, .25); add(y, breath(1.1, False, 97, lo=220, hi=700, rough=.5), .55, .9); return y
# ---------- feet and food
@var("dragon_claw_stone", 4, lev=-16, group="dragon", note="walking on stone: a heavy pad, then claws ticking down")
def _(i):
    r = rng(200 + i); y = np.zeros(int(.75 * SR)); add(y, thump(230 - 12 * i, 125, .4, .045, .4, i), .02, .8); b = bp(white(int(.15 * SR), r), 180, 800) * np.exp(-T(.15) / .025); add(y, b / np.abs(b).max(), .02, .5); s = pitch(G("fantozzis*/**/flac/*Stone*.flac", i), -8); add(y, fade(s, .001, .05), .015, .7)
    for k in range(4): c = pitch(G("80-cc0-rpg-sfx/**/item_stone_0*.ogg", int(r.integers(4))), r.uniform(-4, 2)); add(y, fade(hp(c[: int(.12 * SR)], 500), .0005, .04), .05 + k * .022 + r.uniform(0, .012), .33 - .05 * k)
    sc = bp(pink(int(.22 * SR), r, .3), 900, 2600) * env(int(.22 * SR), [(0, 0), (.04, 1), (.22, 0)]) ; add(y, sc / np.abs(sc).max(), .2, .1 + .05 * (i % 2)); add(y, pitch(G("rpg-sound-pack/**/cloth.wav"), -8), .1, .12); return y
@sfx("dragon_eat", lev=-17, group="dragon", note="tearing, three crunches, a swallow, a pleased rumble")
def _():
    y = np.zeros(int(3.0 * SR)); r = rng(44)
    for k, t0 in enumerate((.0, .55, 1.02, 1.5)): e = pitch(G("80-cc0-creature-sfx/**/eat_0*.ogg", k), -6); add(y, fade(e[: int(.6 * SR)], .01, .1), t0, .8 - .1 * k); add(y, thump(180, 100, .25, .04, .2, k), t0 + .03, .35); add(y, fade(pitch(G("20-rustles-dry-leaves/**/*.flac", k), -8)[: int(.25 * SR)], .001, .1), t0 + .03, .25)
    add(y, pitch(G("40-cc0-water-splash-slime-sfx/**/slime_0*.ogg", 3), -7), .3, .3); sw = throat([(0, 70), (.12, 110), (.3, 60)], .35, .33, .3, .3, .3, ((0, "o"), (.35, "u")), 9, [(0, 0), (.1, 1), (.35, 0)]); add(y, lp(sw, 500), 1.95, 1.2); p = REG["dragon_growl_1"]["fn"](); add(y, lp(p / np.abs(p).max(), 900)[: int(.9 * SR)] * env(int(.9 * SR), [(0, 0), (.3, 1), (.9, 0)], "cos"), 2.1, .3); return y
if __name__ == "__main__": main()
