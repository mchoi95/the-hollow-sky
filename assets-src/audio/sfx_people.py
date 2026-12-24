"""People. The language is invented (the same sounds the bard sings: n v l r m s h th sh k g). A speech model reads raw phonemes of it, then every line is re-pitched, re-timed and re-voiced
with a vocoder for age and feeling. Nobody real is speaking and no real words are said."""
from sfxlib import *
from sfx_world import far, nz, stereo
FEEL = {   # speed, pitch shift st, range, end tilt st, breath, tremor, loudness contour
 "greet": (1.0, 0, 1.25, 0, .0, 0), "ask": (.98, .5, 1.35, 1.5, .0, 0), "worry": (1.08, 1.8, 1.1, -.5, .15, .35), "laugh": (1.05, 2., 1.5, -2, .15, 0), "grief": (.78, -1.6, .55, -2., .3, .5), "thanks": (.92, -.3, 1.05, -1.2, .1, 0), "warn": (1.12, 3., 1.3, -1., .0, 0), "tale": (.92, -.2, 1.2, -1, .05, 0)}
LINES = {
 "greet": ["sˈɑ ˈɔɹɪn, lˈɔɹə!", "hˈɛj lɑ, vˈɑnə ˈɔɹɪn.", "ˈɔɹɪn, ˈɔɹɪn. sˈɑ mˈiɹə."], "ask": ["ˈom θˈɛl nˈɑɹo vˈɛʃ?", "vˈɑ lˈinə ˈom tˈɑɹəl?", "hˈɛn mˈɔɹə vˈɛʃ, lˈɔɹə?"],
 "worry": ["ˈo nˈɑ, nˈɑ. hˈɔskə mˈiɹən ˈu.", "θˈɛl ˈom ʃˈɑðə, ʃˈɑðə vˈin.", "nˈɑ lˈɛmə vˈɛʃ, ˈu gɹˈɔnə."], "laugh": ["hˈɑ hɑ hɑ hɑ! vˈɛl ˈɔsə!", "hˈɛ hɛ hɛ. ˈo lˈɔɹə.", "hˈɑ! hɑ hɑ hɑ. tˈɑɹəl ˈom!"],
 "grief": ["ˈɑ... lˈɔnə mˈi. lˈɔnə mˈi.", "nˈɑ vˈɛlən... ˈu mˈɑɹə.", "ˈo mˈɛlɪ... sˈo lˈɔnə vˈin."], "thanks": ["θˈɔɹən. θˈɔɹən vˈɑ.", "sˈɑ θˈɔɹən, lˈɔɹə mˈi.", "vˈɛl θˈɔɹən."],
 "warn": ["skˈɛl! skˈɛl ˈom hˈɑvə!", "hˈɔɹ! ˈɑʃ gɹˈɔnə!", "skˈɛl, lˈɔɹə! tˈɛl, tˈɛl!"], "tale": ["vˈɛ lˈiɹo nˈɑ gɹˈɔnən, sˈɑ hˈɑlo mˈiɹə ðˈɔɹən.", "ˈom ʃˈɑðə lˈinə, vˈɛ mˈɔɹə sˈo tˈɑɹəl.", "hˈɛn ˈɔsə vˈɛlən, ˈɑʃ nˈɑɹo lˈiɹə."]}
FOLK = {   # voice mix, target median Hz, formant scale, speed, age tremor, breath, line offset, eq
 "oldwoman": ({"bf_emma": .5, "af_kore": .5}, 172, .96, .86, .55, .22, 0), "oldman": ({"bm_george": .6, "bm_lewis": .4}, 104, .97, .84, .5, .22, 1), "woman": ({"af_heart": .5, "bf_isabella": .5}, 205, 1., .98, 0, .04, 2), "man": ({"am_fenrir": .5, "bm_daniel": .5}, 118, .98, .98, 0, .03, 0),
 "smith": ({"am_onyx": .7, "am_adam": .3}, 92, .91, .94, .05, .05, 1), "girl": ({"af_bella": .5, "af_sky": .5}, 298, 1.2, 1.02, 0, .06, 1), "boy": ({"af_river": .6, "am_echo": .4}, 262, 1.17, 1.05, 0, .05, 2), "hushed": ("af_nicole", 150, .98, .9, .1, .3, 2)}
def fscale(sp, k):
    """move the whole spectral envelope up or down: a shorter or longer throat"""
    n = sp.shape[1]; q = np.clip(np.arange(n) / k, 0, n - 1); i = q.astype(int); f = q - i; j = np.minimum(i + 1, n - 1); L = np.log(sp + 1e-16); return np.exp(L[:, i] * (1 - f) + L[:, j] * f) * (np.where(np.arange(n) / k > n - 1, .1, 1))[None]
_say = {}
def speak(who, feel, i=None, seed=0):
    import pyworld as pw; from tts import say44
    V, hz, fk, spd, age, br, off = FOLK[who]; s, up, rg, tilt, b2, trem = FEEL[feel]; ph = LINES[feel][(off if i is None else i) % 3].replace('g', 'ɡ'); k = (who, feel, ph)
    if k in _say: return _say[k].copy()
    import hashlib; cf = W + "/cache/say_" + hashlib.md5(repr((k, FOLK[who], FEEL[feel], 2 if who == "hushed" else 1)).encode()).hexdigest() + ".npy"
    if os.path.exists(cf): _say[k] = np.load(cf); return _say[k].copy()
    r = rng(sum(map(ord, who + feel)) + seed); x = say44(ph, V, s * spd * (.97 if who != "hushed" else 1)); x = hp(x, 60); x = x / np.abs(x).max()
    f0, t = pw.harvest(x, SR, f0_floor=60, f0_ceil=600, frame_period=5.0); f0 = pw.stonemask(x, f0, t, SR); sp = pw.cheaptrick(x, f0, t, SR, fft_size=2048); ap = pw.d4c(x, f0, t, SR, fft_size=2048); n = len(f0); v = f0 > 0
    if v.sum() < 8: _say[k] = x; return x.copy()
    lg = np.log2(np.where(v, f0, 1)) * 12; med = np.median(lg[v]); u = np.linspace(0, 1, n); tr = age * .5 + trem * .5
    w = np.interp(np.arange(n), np.linspace(0, n, max(4, n // 9)), r.normal(0, 1, max(4, n // 9))); sh_ = np.sin(2 * np.pi * np.cumsum(5.3 + .8 * w) * .005) * tr * .55 + w * (.12 + .25 * tr)
    lg2 = 12 * np.log2(hz) + (lg - med) * rg + up * .8 + tilt * np.clip((u - .6) / .4, 0, 1) + sh_; f2 = np.where(v, 2 ** (lg2 / 12), 0.); sp2 = fscale(sp, fk)
    a = np.clip(br + b2, 0, .6); fr = np.arange(1025) / 1025; ap2 = np.clip(ap + a * (.25 + .75 * fr[None] ** .5) * (1 - ap), 0, 1)
    if feel == "grief": sp2 *= (np.interp(u, [0, .15, .7, 1], [.8, 1, .75, .35]) ** 2)[:, None]
    if age: sp2 *= (1 + .3 * tr * np.sin(2 * np.pi * np.cumsum(5.6 + .7 * w) * .005))[:, None]
    y = pw.synthesize(f2, sp2.copy(order="C"), ap2.copy(order="C"), SR, 5.0); y = y / np.abs(y).max()
    if who != "hushed": y = eq(y, ("peak", 250, 1.5, .8), ("peak", 3400, -2.5, .8), ("high", 7500, -2, .7))
    else: y = eq(hp(y, 160), ("low", 300, -9, .7), ("peak", 1800, 4, .6), ("high", 6500, -3, .7))
    y = comp(y, -20, 2.5, .008, .12); m = np.abs(y); w_ = np.where(m > m.max() * .02)[0]; y = y[max(0, w_[0] - 400): w_[-1] + 1800]; _say[k] = fade(y, .004, .035); np.save(cf, _say[k]); return _say[k].copy()
def _reg(who, feel): sfx(f"voice_{who}_{feel}", lev=-18.5 if who == "hushed" else {"warn": -15, "laugh": -17, "grief": -21, "worry": -18}.get(feel, -18), group="people", br=48, note={"greet": "hello", "ask": "a question", "worry": "fear for someone", "laugh": "amused", "grief": "a loss", "thanks": "gratitude", "warn": "a shout of warning", "tale": "a longer line, telling something"}[feel])(lambda: speak(who, feel))
for w_ in FOLK:
    for f_ in FEEL: _reg(w_, f_)
def talkers(d, n, seed, who=None):
    r = rng(seed); y = np.zeros((int(d * SR), 2)); W_ = list(FOLK)[:-1] if who is None else who
    for k in range(n): x = speak(W_[int(r.integers(len(W_)))], ("tale", "greet", "ask", "thanks", "tale", "laugh" if r.random() < .5 else "tale")[int(r.integers(6))], int(r.integers(3))); x = pitch(x, r.uniform(-1, 1)); D = r.uniform(.25, 1); x = lp(x, 1200 + 3000 * D); add(y, st(x / np.sqrt((x ** 2).mean()), r.uniform(-.8, .8)), r.uniform(0, d - .5 - len(x) / SR), D)
    return y
@sfx("people_murmur_loop", "loop", lev=-27, group="people", loop=(14.0, 1.5), br=64, note="a hall or a street with people in it, too far to follow; gain by how many are near")
def _(): y = talkers(20., 56, 3)[2 * SR: int(17.9 * SR)]; w = reverb(y, "room", 180, 4000)[: len(y)]; return lp(y * .5 + w / w.std() * y.std() * .8, 3200)
@sfx("people_market_loop", "loop", lev=-24, group="people", loop=(16.0, 1.5), br=80, note="Tolven market by day: voices, wood, coin, a handcart")
def _():
    y = talkers(22., 54, 9)[2 * SR: int(19.9 * SR)]; r = rng(10); w = reverb(y, "room", 180, 5000)[: len(y)]; y = nz(y * .7 + w / w.std() * y.std() * .5)
    for pat, n, g in (("80-cc0-rpg-sfx/**/item_coins_0*.ogg", 6, 3.), ("80-cc0-rpg-sfx/**/item_wood_0*.ogg", 9, 3.), ("100-cc0-metal-and-wood-sfx/**/wood_hit_0*.ogg", 7, 2.4), ("100-cc0-sfx/**/dishes_0*.ogg", 5, 1.8), ("rpg-sound-pack/**/cloth*.wav", 7, 1.6)):
        for k in range(n): x = pitch(G(pat, k), r.uniform(-4, 1)); x = lp(fade(x, .002, .1), 5200); add(y, st(x / np.abs(x).max(), r.uniform(-.8, .8)), r.uniform(0, 16.5), g * r.uniform(.3, 1))
    return eq(y, ("peak", 3000, -2, .7))
@var("people_children", 2, lev=-21, group="people", note="children laughing (a real recording): 1 a burst, 2 running past")
def _(i): x = G("group-giggling/*", tr=False); a, b = ((0.05, 2.0), (2.1, 4.95))[i]; x = fade(x[int(a * SR): int(b * SR)], .03, .4); x = eq(hp(x, 180), ("peak", 3000, -3, .8)); return fade(far(x, "room", -9, 200, 5000, .5), .01, .4)
@var("town_anvil", 3, lev=-17, group="people", note="Tolven's forge. Three weights of blow; play in uneven threes")
def _(i):
    y = np.zeros(int(2.4 * SR)); x = G("hammer-on-anvil/*", tr=False)[int((.0, .36, .62)[i] * SR):]; k = np.argmax(np.abs(x[: int(.3 * SR)])); x = x[max(0, k - 60): k + int((.34, .24, 1.6)[i] * SR)]; add(y, fade(pitch(x, -3), .0004, .12), .001, .55); f = sorted(glob.glob(SRC + "/vcsl/Idiophones/*/Anvil/*.wav")); v = S(f[(i * 7 + 3) % len(f)][len(SRC) + 1:], mx=2.); add(y, fade(pitch(v, -2), .0004, .5), .001, .5); t = T(1.9); r = rng(5)
    for h, a, d in ((1, 1, .55), (1.506, .55, .5), (2.31, .4, .32), (3.13, .3, .22), (4.4, .2, .14)): add(y, a * np.sin(2 * np.pi * 612 * h * t + r.random() * 6) * np.exp(-t / d) * np.minimum(1, t / .0005) * (1 - t / 1.9), .001, .11)
    add(y, thump(330, 190, .25, .04, .3, i), .001, (.4, .3, .55)[i]); return eq(fade(far(y, "room", -10, 200, 7000, .3), .0004, .8), ("peak", 3800, -5, .7), ("high", 8000, -4, .7))
@sfx("town_door_open", lev=-20, group="people", note="iron latch, old hinge")
def _(): y = np.zeros(int(1.9 * SR)); add(y, pitch(G("80-cc0-rpg-sfx/**/lock_02.ogg"), -3)[: int(.5 * SR)], .0, .5); q = pitch(G("100-cc0-sfx/**/door_open.ogg"), -2); add(y, fade(q[: int(1.6 * SR)], .01, .1), .18, .6); c = pitch(G("100-cc0-sfx/**/door_01.ogg"), -2); add(y, fade(c[: int(1.45 * SR)], .15, .5), .3, .75); add(y, thump(200, 110, .3, .05, .3, 2), .2, .4); return eq(y, ("peak", 300, 3, .8))
@sfx("town_door_close", lev=-16, group="people", note="a heavy door home in its frame; the street goes quiet")
def _(): y = np.zeros(int(1.3 * SR)); q = pitch(G("100-cc0-sfx/**/door_close_0*.ogg", 1), -4); add(y, fade(q[: int(1.1 * SR)], .001, .3), .0, .8); pk = np.argmax(np.abs(q)) / SR; add(y, thump(220, 110, .4, .08, .3, 3), min(pk, .6), .7); return y
@var("town_chop", 2, lev=-16, group="people", note="axe into a round of pine; the halves fall")
def _(i): y = np.zeros(int(1.1 * SR)); a = pitch(G("tree-chop-fall-thud/*")[: int(.22 * SR)], -2 - i); add(y, fade(a, .0005, .06), .01, .9); add(y, thump(260, 140, .25, .04, .5, i), .01, .7); [add(y, fade(pitch(G("100-cc0-metal-and-wood-sfx/**/wood_falling_0*.ogg", 2 * i + k), -2)[: int(.5 * SR)], .001, .1), t0, .35) for k, t0 in enumerate((.16, .27))]; return far(y, "room", -14, 200, 5000, .3)
@var("town_handbell", 2, lev=-21, group="bells", note="small town handbell: 1 the hour, 2 alarm")
def _(i):
    import bells; y = np.zeros(int((3.2, 4.0)[i] * SR)); t = T(2.8); f = 1046.5
    def hb(g, s): r = rng(s); z = sum(a * np.sin(2 * np.pi * f * h * (1 + c) * t + r.random() * 6) * np.exp(-t * 6.9 / d) for h, a, d in ((1, 1., 2.6), (2.0, .55, 1.4), (3.01, .5, .9), (4.2, .25, .5), (5.4, .16, .3), (.5, .22, 2.2)) for c in (0, .0011)); return z * np.minimum(1, t / .0006) * g + np.pad(hp(white(400, r), 3000) * np.exp(-np.arange(400) / 60) * .3 * g, (0, len(t) - 400))
    for k, t0 in enumerate(((0, .62), (0, .23, .47, .7, .95, 1.2))[i]): add(y, hb(.4 if k % 2 == 0 else .3, k), t0, 1.)
    return eq(fade(far(y, "valley", -12, 300, 6000, .8), .0004, 1.5), ("high", 6000, -4, .7))
@sfx("bell_distant", lev=-26, group="bells", note="a great bell two valleys away, nearly all air. For any of the seven: set playbackRate to 2^(n/12) from D3")
def _(): import bells; y = bells.great("grandmother")[: int(9 * SR)]; y = eq(hp(lp(y, 1500), 190), ("peak", 420, 5, .8)); z = far(y, "valley", 6, 160, 1500, 2.5); e = np.pad(z, (int(.8 * SR), 0))[: len(z)]; return fade(z * .7 + e * .45, .06, 5.)
if __name__ == "__main__": main()
