"""Steel, bodies, boots, and the Unsaid."""
from sfxlib import *
from sfx_world import far, nz, stereo
FW = "fantasy-weapons-and-apparel-sfx-library/x/sfx/"; SW = "20-sword-sound-effects-attacks-and-clashes/**/"
def ring(f, d, seed, parts=((1, 1), (2.76, .6), (5.4, .45), (8.93, .25), (11.3, .12)), dec=.5):
    r = rng(seed); t = T(d); return sum(a * np.sin(2 * np.pi * f * h * (1 + e) * t + r.random() * 6) * np.exp(-t / (dec / (1 + .25 * j))) for j, (h, a) in enumerate(parts) for e in (0, r.uniform(.001, .004))) * np.minimum(1, t / .0004)
def smack(seed, a=180, b=900, d=.2, dec=.028): r = rng(seed); x = bp(white(len(T(d)), r), a, b) * np.exp(-T(d) / dec); return x / np.abs(x).max()
@sfx("sword_draw", lev=-20, group="combat", note="blade out of leather, one clean ring at the end")
def _(): y = np.zeros(int(1.5 * SR)); q = pitch(G(FW + "sword*unsheathe*.wav") if N(FW + "sword*unsheathe*.wav") else G(FW + "seax-unsheathe*.wav", 1), -3); add(y, fade(q[: int(1. * SR)], .005, .2), 0, .8); s = pitch(G("rpg-sound-pack/**/sword-unsheathe.wav"), -2); add(y, fade(s[: int(1. * SR)], .01, .2), .04, .5); add(y, ring(610, 1.1, 1, dec=.35), .32, .045); return eq(y, ("peak", 4500, -4, .8), ("low", 300, 3, .7))
@sfx("sword_sheathe", lev=-23, group="combat", note="blade home")
def _(): y = np.zeros(int(1.1 * SR)); q = pitch(G(FW + "knife-sheathe*.wav", 2), -4); add(y, fade(q[: int(.8 * SR)], .005, .1), 0, .8); add(y, smack(3, 200, 1200, .15, .02), max(0, min(len(q) / SR, .8) - .12), .4); return y
@var("sword_swing", 4, lev=-19, group="combat", note="heavy blade through air; 4 is the overhead")
def _(i):
    d = (.42, .46, .4, .62)[i]; pk = d * (.45, .5, .42, .62)[i]; y = whoosh(d, [(0, 300), (pk, 1500 + 150 * i), (d, 420)], 1.1, 50 + i, [(0, 0), (pk * .6, .25), (pk, 1), (pk + .07, .5), (d, 0)]) + .8 * whoosh(d, [(0, 160), (pk, 420), (d, 180)], .9, 60 + i, [(0, 0), (pk, 1), (d, 0)]); s = pitch(G("swish-bamboo*/**/*.flac", 3 + 8 * i), -8 - i); s = s / np.abs(s).max(); add(y, s * .3, max(0, pk - np.argmax(np.abs(s)) / SR)); add(y, hp(pitch(G("rpg-sound-pack/**/cloth.wav"), -2), 300), 0, .08); return y
@var("hit_husk", 4, lev=-12.5, group="combat", note="blade into cloth, dry reed and something hollow: what the Unsaid are made of. Freeze the picture 60 to 90 ms on it")
def _(i):
    y = np.zeros(int(.75 * SR)); add(y, thump(250 - 15 * i, 105, .4, .085, .8, i), 0, 1.); add(y, smack(70 + i, 180, 760, .35, .06), 0, 1.1); q = pitch(G("100-cc0-sfx/**/hit_0*.ogg", i), -5); add(y, fade(q[: int(.3 * SR)], .0004, .08), 0, .7); add(y, fade(pitch(G("20-rustles-dry-leaves/**/*.flac", 3 * i + 1), -5)[: int(.5 * SR)], .001, .2), .004, .55); add(y, pitch(G("rpg-sound-pack/**/cloth-heavy.wav"), -2 - i), .01, .45); w = pitch(G("100-cc0-metal-and-wood-sfx/**/wood_cracking_0*.ogg", i), -5); add(y, fade(w, .0004, .04), .008, .4); return sat(comp(y, -16, 3, .012, .1, 4), 1.9)
@var("hit_metal", 3, lev=-12.5, group="combat", note="blade on shield or armour")
def _(i):
    y = np.zeros(int(1.2 * SR)); c = pitch(G(SW + "sword_clash.*.ogg", 2 * i + 1), -5 - i); pk = np.argmax(np.abs(c)); add(y, fade(c[max(0, pk - 90): pk + int(.8 * SR)], .0004, .3), 0, 1.1); h = pitch(G("100-cc0-sfx-2/**/*metal_hit_0*.ogg", i), -3); add(y, fade(h[: int(.6 * SR)], .0004, .2), 0, .6); add(y, thump(310, 160, .4, .07, .7, i), 0, .7); add(y, smack(80 + i, 220, 1300, .3, .05), 0, .9); add(y, ring(330 + 60 * i, 1.0, 81 + i, dec=.12), .001, .045); return sat(eq(comp(y, -18, 4, .008, .1, 6), ("low", 170, -5, .7), ("peak", 900, 4, .6), ("peak", 4200, -3, .7), ("high", 8000, -4, .7)), 2.4)
@sfx("hit_block", lev=-13.5, group="combat", note="taken on the shield: wood, strap and bone")
def _(): y = np.zeros(int(.9 * SR)); add(y, thump(230, 100, .45, .1, .6, 3), 0, 1.); w = pitch(G("100-cc0-metal-and-wood-sfx/**/wood_slam_0*.ogg", 1), -4); add(y, fade(w[: int(.5 * SR)], .0004, .15), 0, .8); add(y, smack(90, 180, 900, .3, .055), 0, .9); add(y, pitch(G(FW + "belt-buckle*.wav", 2), -2)[: int(.3 * SR)], .03, .25); add(y, pitch(G("rpg-sound-pack/**/chainmail1.wav"), -3)[: int(.4 * SR)], .02, .3); return sat(comp(y, -16, 3, .012, .1, 4), 1.8)
@sfx("hit_parry", lev=-13, group="combat", note="perfect parry: a true struck note (A5 over D). Slow time while it rings")
def _():
    y = np.zeros(int(2.4 * SR)); c = pitch(G(SW + "sword_clash.*.ogg", 4), -3); pk = np.argmax(np.abs(c)); add(y, fade(c[max(0, pk - 60): pk + int(.5 * SR)], .0004, .3), 0, .6); add(y, smack(91, 260, 1500, .15, .02), 0, .6); add(y, thump(300, 150, .25, .04, .5, 3), 0, .5); t = T(2.3)
    for f, a, d in ((880, .5, .8), (881.7, .4, .8), (293.7, .3, .5), (587.3, .35, .7), (1760, .22, .45), (2427, .14, .3), (3510, .08, .2)): add(y, a * np.sin(2 * np.pi * f * t) * np.exp(-t / d) * np.minimum(1, t / .0008) * (1 - t / 2.3), .001, .35)
    return fade(far(y, "valley", -14, 300, 6000, .5), .0004, 1.)
@var("player_hurt_m", 3, lev=-14.5, group="combat", note="rider hurt, lower voice (real recordings)")
def _(i): x = G("15-vocal-male*/**/slightscream-*.flac", (2, 6, 11)[i]); return eq(fade(x[: int(.8 * SR)], .004, .15), ("peak", 3000, -2, .8))
@var("player_hurt_f", 3, lev=-13.5, group="combat", note="rider hurt, higher voice (real recordings)")
def _(i): x = G("female-rpg-voice-starter-pack/**/Type 1/damaged*.wav", i); return eq(fade(pitch(x[: int(.8 * SR)], -1.5), .004, .1), ("peak", 3200, -3, .8))
@sfx("dodge_roll", lev=-19, group="combat", note="over the shoulder: cloak, buckle, ground, up")
def _():
    y = np.zeros(int(.95 * SR)); add(y, whoosh(.5, [(0, 300), (.2, 800), (.5, 250)], .8, 95, [(0, 0), (.15, 1), (.5, 0)]), 0, .8); add(y, pitch(G("rpg-sound-pack/**/cloth-heavy.wav"), -2), .03, .7); add(y, thump(190, 95, .3, .05, .4, 2), .2, .7); add(y, smack(96, 160, 700, .2, .04), .2, .5); add(y, fade(pitch(G("20-rustles-dry-leaves/**/*.flac", 6), -3)[: int(.4 * SR)], .02, .15), .2, .45); add(y, pitch(G(FW + "boots-leather-jump-0*.wav", 1), -2), .52, .6); add(y, pitch(G("rpg-sound-pack/**/chainmail2.wav"), -3)[: int(.4 * SR)], .1, .2); return y
def step(src, i, st_, body, seed, hpf=90): q = pitch(G(src, i), st_); a = np.abs(q); y = np.zeros(int(.42 * SR)); add(y, fade(hp(q[: int(.38 * SR)], hpf), .002, .1), .004, .9); pk = np.argmax(np.abs(lp(np.abs(y), 60))) / SR; add(y, thump(170, 95, .18, .03, .3, seed), max(0, pk - .012), body); return y
@var("foot_grass", 4, lev=-22, group="combat", note="footsteps: turf and heather")
def _(i): y = step("fantozzis*/**/flac/*Sand*.flac", i, -2, .3, i); add(y, lp(pitch(G("20-rustles-dry-leaves/**/*.flac", 2 * i + 3), -4)[: int(.22 * SR)] * env(int(.22 * SR), [(0, 0), (.05, 1), (.22, 0)]) if len(G("20-rustles-dry-leaves/**/*.flac", 2 * i + 3)) > .2 * SR else np.zeros(10), 5000), .02, .3); return y
@var("foot_stone", 4, lev=-21.5, group="combat", note="footsteps: flagstone and rock")
def _(i): return step("fantozzis*/**/flac/*Stone*.flac", i, -2, .35, i + 9)
@var("foot_snow", 4, lev=-21.5, group="combat", note="footsteps: dry snow, creaking")
def _(i): return step("4-dry-snow*/**/*.flac", i, -1.5, .3, i + 19, 120)
@var("foot_wood", 4, lev=-21.5, group="combat", note="footsteps: boards and jetties")
def _(i): return eq(step("100-cc0-sfx-2/**/*footstep_wood_0*.ogg", i, -1, .2, i + 29), ("low", 180, -7, .7), ("peak", 600, 7, .6), ("peak", 2200, 5, .7))
# ---------- the Unsaid
def whisper(ph, voice="af_nicole", sp=.85, semis=0., seed=1):
    """all breath, no voice: a vocoder with the vocal folds taken out"""
    import pyworld as pw; from tts import say44
    x = say44(ph.replace("g", "ɡ"), voice, sp); x = hp(x, 60); x = x / np.abs(x).max(); f0, t = pw.harvest(x, SR, f0_floor=60, f0_ceil=500, frame_period=5.0); s = pw.cheaptrick(x, f0, t, SR, fft_size=2048); y = pw.synthesize(np.zeros(len(f0)), s, np.ones_like(s), SR, 5.0); y = pitch(y / np.abs(y).max(), semis); y = eq(y, ("low", 500, -5, .7), ("peak", 1600, 3, .7), ("high", 7000, -5, .7)); a = np.abs(y); w = np.where(a > a.max() * .02)[0]; return fade(y[max(0, w[0] - 300): w[-1] + 900], .004, .05)
NAMES = [("Hessa Marr", "hˈɛsə mˈɑɹ"), ("Torrel", "tˈɔɹəl"), ("Ilva Sorn", "ˈilvə sˈɔɹn"), ("Odden Vey", "ˈɑdən vˈeɪ"), ("Merrin", "mˈɛɹɪn"), ("Annis Hollow", "ˈænɪs hˈɑloʊ")]
def _nm(i): sfx(f"unsaid_name_{i+1}", lev=-24, group="combat", note="an Unsaid laid down says its name, once. In order: " + ", ".join(n for n, _ in NAMES) + ". Write the same name in the Book")(lambda: fade(far(whisper(NAMES[i][1], ("af_nicole", "bm_lewis", "bf_emma", "am_adam", "af_nicole", "bf_isabella")[i], .74, (-1, 0, 1, -1, 1.5, 0)[i], i), "crypt", -7, 300, 5000, .9), .004, .7))
for i in range(6): _nm(i)
FR_ = ["vˈin ˈom lˈɔnə", "sˈɑ mˈiɹə", "hˈɛn ˈu", "nˈɑɹo ʃˈɑðə", "lˈinə lˈinə", "ˈɔɹɪn vˈɑ", "θˈɛl ˈom", "ˈɑʃ vˈɛlən"]
@sfx("unsaid_whisper_loop", "loop", lev=-26, group="combat", loop=(12.0, 1.2), br=80, note="many people trying to say who they were. Positional or all round; gain with nearness and the Hush")
def _():
    d = 13.4; y = np.zeros((int(d * SR), 2)); r = rng(111); Wp = [whisper(p, ("af_nicole", "bm_lewis", "bf_emma", "am_adam")[k % 4], .8, 0, k) for k, p in enumerate(FR_)]
    for k in range(34): x = pitch(Wp[int(r.integers(8))], r.uniform(-4, 2)); x = x[::-1] if r.random() < .3 else x; x = x * env(len(x), [(0, 0), (.15, 1), (len(x) / SR * .7, .8), (len(x) / SR, 0)]); add(y, st(nz(x), r.uniform(-.9, .9)), r.uniform(0, d - 2.), r.uniform(.25, .9))
    w = reverb(y, "crypt", 300, 5000)[: len(y)]; b = np.stack([nz(tv(pink(len(y), rng(112 + c), .6), 420 + 260 * wander(len(y), rng(114 + c), .4), 2.4, "bp")) for c in (0, 1)], 1); return y + w / w.std() * y.std() * .9 + b * .32 * y.std()
@var("unsaid_attack", 3, lev=-16, group="combat", note="breath drawn, then thrown at you")
def _(i):
    d = (.9, 1.05, .8)[i]; pk = d * .55; y = np.zeros(int((d + .2) * SR)); s = pitch(G("rpg-sound-pack/**/shade%d.wav" % (1, 5, 9)[i]), -2); s = s / np.abs(s).max(); add(y, s, max(0, pk - np.argmax(np.abs(s)) / SR), .7); add(y, whoosh(d, [(0, 500), (pk, 2300 - 300 * i), (d, 600)], 1.3, 120 + i, [(0, 0), (pk * .7, .35), (pk, 1), (d, 0)], .3), 0, 1.2); v = throat([(0, 90), (pk, 190), (d, 110)], d, .95, .9, .6, 1.6, ((0, "u"), (pk, "e"), (d, "a")), 124 + i, [(0, 0), (pk, 1), (d, 0)]); add(y, v, 0, 1.4); return fade(far(y, "crypt", -12, 250, 5000, .4), .004, .4)
@var("unsaid_collapse", 3, lev=-18, group="combat", note="it comes apart into dust, almost gratefully. Follow with unsaid_name after 0.8 s of quiet")
def _(i):
    y = np.zeros(int(2.6 * SR)); r = rng(130 + i); add(y, thump(170, 80, .3, .05, .2, i), .02, .5); add(y, pitch(G("rpg-sound-pack/**/cloth-heavy.wav"), -5 - i), .02, .7); n = int(2.2 * SR); t = np.arange(n) / SR; s = tv(white(n, r), 3200 * np.exp(-t / 1.1) + 500, .7, "bp"); gr = (r.random(n) < 260 * np.exp(-t / .6) / SR) * r.uniform(.3, 1, n); gr = sg.lfilter([1], [1, -.93], gr); gr = bp(gr, 900, 6000); add(y, nz(s) * np.minimum(1, t / .08) * np.exp(-t / .5) * .2, .05, 1.); add(y, gr / np.abs(gr).max() * .5, .05, .8); add(y, debris(1.2, 14, "20-rustles-dry-leaves/**/*.flac", 131 + i, -6, 0, 1.2), .05, .3); b = whisper("hˈɑː", ("af_nicole", "am_adam", "bf_emma")[i], .6); add(y, nz(b) * .09, .45, 1.); return fade(far(y, "crypt", -10, 250, 5000, .5), .002, 1.)
@var("hushwyrm_antiroar", 2, lev=-14, group="combat", note="not a roar: a roar's shape with the sound pulled out of it. All other buses to zero at 1.9 s (1) / 2.4 s (2) for about 2 s, then let the world back in slowly")
def _(i):
    c = (1.9, 2.4)[i]; n = int((c + 2.2) * SR); r = rng(140 + i); t = np.arange(n) / SR; up = np.clip(t / c, 0, 1); from sfx_dragon import REG as R_; ro = R_["dragon_roar_grown_%d" % (2 - i)]["fn"](); ro = ro[: int(2.6 * SR)][::-1]; ro = rb(ro, c / 2.6, -5)[: int(c * SR)]; y = np.zeros(n); add(y, nz(ro) * .16 * (np.arange(len(ro)) / len(ro)) ** 1.6, 0, 1.)                     # a real roar, backwards
    s = tv(pink(n, r, .5), 260 * (12 ** up), 1.6, "bp"); y += nz(s) * up ** 3 * .22; tn = np.sin(2 * np.pi * np.cumsum(180 * 2 ** (-2.2 * up ** 2)) / SR) * up ** 2 * .22; y += np.tanh(2.4 * tn) * .4; y *= (t < c) * np.minimum(1, np.maximum(0, (c - t) / .004))
    q = t - c; k = q > 0; y[k] += (.018 * np.sin(2 * np.pi * 3520 * q[k]) * np.minimum(1, q[k] / .15) * np.exp(-q[k] / .7)); add(y, lp(thump(95, 58, .5, .09, 0, 1), 400), c + .5, .5); add(y, lp(thump(90, 55, .5, .09, 0, 2), 400), c + .82, .3); return y
if __name__ == "__main__": main()
