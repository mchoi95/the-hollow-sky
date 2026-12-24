"""People's music. VILLAGE: Tolven's hearth tune (3/4). LOWLANTERN: a lullaby for people who do not speak after dark. BARD: a strophic ballad with a sung verse."""
from engine import *; import voices
FD = "vcsl/Membranophones/Struck Membranophones/Frame Drum/"
fidpost = lambda x: eq(x, ("peak", 2600, -4, 1.1), ("peak", 420, 2.5, .9), ("high", 6500, -4, .7))
def chat(ch, b):
    t = 0
    for c, d in ch:
        if t - 1e-6 <= b < t + d - 1e-6: return c
        t += d
    return ch[-1][0]
def ladder(sym, lo, hi): p = chord(sym)[0]; return [q for q in range(lo, hi) if q % 12 in p]
class Village:
    BPM = 116; BARS = 40; L = BARS * 3 * 60 / BPM; TAIL = 4.; N = "village"
    ch = [(c, 3) for c in "Dm G C Am Dm C G Dm  Dm G C F Bb C Dm Dm  Am G Am C F G Em Am  Am G F C Dm G A7sus4 Dm  Dm G C F G C G Dsus2".split()]
    A = "D5:1.5 E5:.5 F5:1 | G5:1 (F5:.5 E5:.5) D5:1 | C5:1 E5:1 G5:1 | A5:2 (G5:.5 E5:.5) | F5:1.5 E5:.5 D5:1 | (E5:.5 F5:.5) E5:1 C5:1 | D5:1 (B4:.5 A4:.5) G4:1 | A4:2 (B4:.5 C5:.5) |"
    A2 = "D5:1.5 E5:.5 F5:1 | G5:1 (F5:.5 E5:.5) D5:1 | C5:1 E5:1 G5:1 | (A5:1 C6:1) A5:1 | F5:1 (D5:.5 F5:.5) Bb5:1 | (G5:.5 F5:.5) E5:1 C5:1 | (D5:.5 E5:.5) (D5:.5 C5:.5) A4:1 | D5:3 |"
    B = "(A4:1 B4:.5 C5:.5) E5:1 | D5:1.5 B4:.5 G4:1 | A4:1 (C5:.5 B4:.5) A4:1 | (G4:1 C5:1) E5:1 | F5:1.5 E5:.5 C5:1 | (D5:1 B4:1) G4:1 | (B4:.5 C5:.5) B4:1 G4:1 | A4:3 |"
    B2 = "(A4:1 B4:.5 C5:.5) E5:1 | D5:1.5 B4:.5 G4:1 | (A4:.5 C5:.5) F5:1 C5:1 | (E5:1 G5:1) E5:1 | F5:1.5 E5:.5 D5:1 | (B4:1 D5:1) G5:1 | (E5:.5 D5:.5) (C#5:.5 D5:.5) E5:1 | D5:3 |"
    CC = "F5:1 A5:1 (G5:.5 F5:.5) | (G5:1 B5:1) D5:1 | E5:1.5 F5:.5 G5:1 | (A5:1 F5:1) C5:1 | (B4:.5 D5:.5) G5:1 F5:1 | E5:1.5 D5:.5 C5:1 | (D5:.5 E5:.5) (D5:.5 B4:.5) G4:1 | A4:3 |"
    def full(s):
        m = Mix(s.L, s.TAIL); tp = Tempo(s.BPM); mel = P(s.A + s.A2 + s.B + s.B2 + s.CC, 3); d = [(0, .55), (24, .62), (48, .6), (72, .7), (96, .78), (114, .7), (120, .55)]; bs = bassline(s.ch, 38, slur=False)
        for n in mel:
            if n.d >= .5 and abs(n.t % 3) < .01: n.acc = .6
        play(m, "erhu", [n for n in mel if n.t < 48 or n.t >= 72], tp, d, lev=-20, seed=1, human=.014, post=fidpost); play(m, "sv", shift([n for n in mel if n.t >= 72], 0, -12), tp, d, lev=-25, seed=2, human=.014)
        play(m, "arec", [n for n in mel if 24 <= n.t < 72], tp, d, lev=-22, seed=3, human=.012); play(m, "trec", shift([n for n in mel if n.t >= 96], 0, -12), tp, .6, lev=-26, seed=4)
        th = [Note(n.t, n.d, max([q for q in ladder(chat(s.ch, n.t), 60, 90) if q <= n.m - 3] or [n.m - 12]), None, n.slur) for n in mel if n.t >= 96]; play(m, "erhu", th, tp, .55, lev=-26, seed=5, pan=.35, human=.016, post=fidpost)
        ly = []; tg = []; ps = []
        for b in range(s.BARS):
            c = s.ch[b][0]; ld = ladder(c, 62, 84); r = chord(c)[1] + 36; r = r if r >= 38 else r + 12; t = b * 3
            for o, vv in ((1, .55), (2, .5)): ly += [Note(t + o, 1.6, q, vv) for q in ld[(b % 2): (b % 2) + 3]]
            if b % 4 == 3: ly += [Note(t + 2.5, 1, ld[3], .4)]
            tg += [Note(t, 1.8, r, .75), Note(t + 2, 1, (chord(c)[2] + 7) % 12 + 48 if (chord(c)[2] + 7) % 12 + 48 < 62 else (chord(c)[2] + 7) % 12 + 36, .42)] + ([Note(t + 1.5, .5, r, .35)] if b % 2 else [])
            if b >= 16: ps += [Note(t + o, 1, ladder(c, 74, 91)[i], .4) for o, i in ((0, 0), (.5, 2), (1, 1), (1.5, 3), (2, 2), (2.5, 1))]
        play(m, "lyre", ly, tp, .5, lev=-23, seed=6, human=.010, strum=.012); play(m, "tagf", tg, tp, .6, lev=-22, seed=7, human=.01); play(m, "psp", ps, tp, .4, lev=-29, seed=8, human=.012)
        play(m, "vc", parts(s.ch, [(50, 62)])[0], tp, .45, lev=-29, seed=9); play(m, "va", [Note(b * 12, 12, 57 if b not in (4, 6) else 55, None) for b in range(10)], tp, .4, lev=-32, seed=10)
        drum(m, FD + "HDrumL_Hit_v2*.wav", [(b * 3, .7 if b >= 8 else .55) for b in range(s.BARS)], tp, lev=-21, seed=1, tune=-2); drum(m, FD + "HDrumS_Hit*_v2*.wav", [(b * 3 + o, v) for b in range(8, s.BARS) for o, v in ((1, .45), (1.5, .25), (2, .5))] + [(b * 3 + 2.5, .35) for b in range(9, s.BARS, 2)], tp, lev=-26, seed=2, pan=.25)
        drum(m, "vcsl/Idiophones/Struck Idiophones/Shaker, Large/*.wav", [(b * 3 + o, v) for b in range(24, s.BARS) for o, v in ((0, .4), (1, .3), (2, .35), (2.5, .2))], tp, lev=-33, seed=3, pan=-.35, maxs=.5)
        return m.out("room", -9, 160, 7500)
    BAL = dict(full=-18.5); TGT = -18.5; EQ = dict(full=[('high', 6500, -5.5, .7), ('peak', 110, 3, .7), ('peak', 3000, -1.5, .8)])
class Lantern:
    BPM = 72; BARS = 24; L = BARS * 3 * 60 / BPM; TAIL = 6.; N = "lowlantern"
    ch = [(c, 3) for c in "Dsus2 Am7 Fmaj7 C  Dm7 Am7 G G  Fmaj7 C/E Dm7 Am7 Bbmaj7 F/A Gm7 C  Dsus2 Am7 Fmaj7 C/E Bbmaj7 C7sus4 Dsus2 Dsus2".split()]
    T = """(A4:2 C5:1 | E5:2 D5:1 | C5:2 A4:1 | G4:3) | (F4:2 A4:1 | C5:2 A4:1 | B4:2 A4:1 | G4:3) | (A4:2 C5:1 | G4:2 C5:1 | F5:2 E5:1 | C5:3) | (D5:2 C5:1 | A4:2 C5:1 | Bb4:2 A4:1 | G4:3) | (A4:2 C5:1 | E5:2 D5:1 | C5:2 A4:1 | G4:3) | (F4:1 A4:1 D5:1 | C5:2 G4:1 | A4:3~ | A4:3) |"""
    def full(s):
        m = Mix(s.L, s.TAIL); tp = lilt(Tempo(s.BPM), .06, 12, 72); mel = P(s.T, 3); d = [(0, .42), (12, .5), (30, .62), (44, .5), (48, .45), (56, .52), (72, .36)]; v = parts(s.ch, [(50, 62), (57, 69), (62, 74)], start=(50, 57, 64)); hp_ = []
        for b in range(s.BARS):
            c = s.ch[b][0]; r = chord(c)[1] + 36; r = r if r >= 38 else r + 12; ld = [q for q in ladder(c, 55, 82)]; hp_ += [Note(b * 3, 3.5, r, .55)] + [Note(b * 3 + (i + 1) * .5, 3, ld[k], .42 - .02 * i) for i, k in enumerate(([1, 3, 4, 3, 2] if b % 2 == 0 else [0, 2, 4, 5, 3]))]
        play(m, "fharp", hp_, tp, .5, lev=-21, seed=1, human=.018, ringk=1.3); play(m, "brec", shift([n for n in mel if n.t < 24 or n.t >= 48], 0, 0), tp, d, lev=-20, seed=2, human=.016, swell=.16)
        low = [n for n in mel if 24 <= n.t < 48]; voices.choir(m, "A", low, tp, [(0, "m"), (30, "u"), (36, "m"), (42, "u")], [(24, .5), (33, .7), (47, .5)], n=2, lev=-20.5, seed=21, att=.09, rel=.3, send=-7); play(m, "brec", shift([n for n in low if n.t >= 36], 0, 0), tp, .35, lev=-29, seed=3)
        for i, nm in enumerate(("vc", "va", "vn2")): play(m, nm, [n for n in v[i] if n.t >= (24 if i else 12)], tp, [(12, .3), (36, .5), (72, .3)], lev=-29 - i, seed=5 + i, swell=.18)
        play(m, "psb", [Note(n.t, n.d + .6, n.m, None) for n in mel if n.t >= 48 and n.d >= 1.5], tp, .4, lev=-31, seed=8); play(m, "chimes", [Note(t, 5, p, .32) for t, p in ((9, 79), (21, 74), (22, 79), (33, 81), (45, 79), (66, 74), (67, 81), (68, 86))], tp, .4, lev=-31, seed=9); play(m, "wine", [Note(48, 11, 81, None), Note(60, 11, 77, None)], tp, .4, lev=-34, seed=10)
        return m.out("hall", -8, 180, 6500)
    BAL = dict(full=-20.5); TGT = -20.5
class Bard:
    """36 bars of 3/4 at 100: 4 bars of introduction, then 8 lines of 4 bars. Each line has a pickup on the last beat before its bar."""
    BPM = 100; BARS = 36; L = BARS * 3 * 60 / BPM; TAIL = 4.5; N = "bard"
    ch = [(c, 3) for c in ("Dm C Dm Dm  Dm F G Dm  Dm C Dm Dm  Dm F G C  Dm C Dm Dm  Dm Bb G C  G G Dm Dm  Dm F G C  C C Dm Dm").split()]
    # melody, line by line; beat 0 = first beat of the line's first bar (pickup at -1)
    LN = ["D3:1 A3:2 G3:1 A3:2 C4:1 D4:2 C4:1 A3:2", "G3:1 F3:2 G3:1 E3:2 C3:1 D3:4", "D3:1 A3:2 G3:1 A3:2 C4:1 D4:2 E4:1 C4:2", "A3:1 (A3:1.5 G3:.5) F3:1 E3:2 C3:1 D3:4",
          "D4:1 F4:2 E4:1 D4:2 Bb3:1 D4:2 B3:1 C4:2", "A3:1 B3:2 D4:1 B3:2 G3:1 A3:4", "A3:1 D4:2 C4:1 A3:2 F3:1 (G3:1.5 A3:.5) B3:1 G3:2", "F3:1 (E3:1.5 D3:.5) E3:1 C3:2 E3:1 D3:4"]
    # invented words (onset, vowel, coda). They mean nothing; they are chosen for how they sing.
    SY = ["na |ve li|ro ne|ma la|va", "so |re mi|na lo|re", "na |ve li|ro ne|ma so|le", "ha |vi ra|no le|re", "o |ra ne|ve lo|mi na|ra", "se |vo la|ri ne|ro", "o |ra ne|ve lo|mi na|so", "ha |ve no|ra li|na"]
    WORDS = [["na","ve","lin","ro","ne","ma","lan","va"], ["so","re","min","na","lo","ren"], ["na","ve","lin","ro","ne","ma","so","le"], ["ha","vi","ra","no","le","ren"], ["o","ra","nel","ve","lo","mi","na","ran"], ["se","vo","la","ri","ne","ron"], ["o","ra","nel","ve","lo","mi","na","son"], ["ha","ve","no","ra","li","nan"]]
    def line_beats(s): return [12 + 12 * i - 1 for i in range(8)]
    def notes(s):
        out = []
        for i, l in enumerate(s.LN): out.append(P(l, start=s.line_beats()[i]))
        return out
    def accomp(s):
        m = Mix(s.L, s.TAIL); tp = Tempo(s.BPM); d = [(0, .58), (12, .5), (58, .55), (62, .62), (84, .55), (108, .55)]; ly = []; tg = []; fig = [[0, 2, 1, 3, 2, 1], [0, 1, 2, 3, 1, 2], [0, 2, 3, 2, 1, 2]]
        for b in range(s.BARS):
            c = s.ch[b][0]; ld = ladder(c, 57, 80); r = chord(c)[1] + 36; r = r if r >= 38 else r + 12; f = fig[b % 3]; ly += [Note(b * 3 + i * .5, 1.8, ld[(k + (1 if b < 4 and i > 2 else 0)) % len(ld)], (.62 if i == 0 else .4 + .06 * (i % 2 == 0))) for i, k in enumerate(f)]
            tg += [Note(b * 3, 2.5, r, .65)] + ([Note(b * 3 + 2, 1, r + 7 if (r + 7) % 12 in chord(c)[0] else r + 12, .4)] if b % 2 == 0 else [Note(b * 3 + 1.5, 1, r + 12, .33), Note(b * 3 + 2.5, .5, r + 7 if (r + 7) % 12 in chord(c)[0] else r + 12, .3)])
        play(m, "lyre", ly, tp, .5, lev=-20, seed=1, human=.013); play(m, "fharp", [Note(n.t, 2.5, n.m, n.v * .8) for n in ly if n.t % 3 < .01 or abs(n.t % 3 - 1.5) < .01], tp, .4, lev=-27, seed=2, human=.016); play(m, "tagm", tg, tp, .6, lev=-23, seed=3, human=.012)
        # drone: fiddle on open fifths, breathing with the lines; answers in the gaps between lines
        dr = [Note(i * 12, 11.6, 50, None) for i in range(9)]; play(m, "sc", dr, tp, .42, lev=-27, seed=4, swell=.25); play(m, "sc", shift(dr, .15, 7), tp, .36, lev=-30, seed=5, swell=.25)
        an = P("(D5:1.5 E5:.5 F5:1 | E5:2 C5:1 | A4:1.5 B4:.5 C5:1 | D5:2) r:1 | r:3 | r:3 | r:3 | r:3 | r:3 | r:3 | r:3 | r:.5 (A4:.5 C5:.5 D5:.5) r:1 | r:9 | r:.5 (E5:.5 D5:.5 C5:.5) r:1 | r:9 | r:.5 (F5:.5 E5:.5 D5:.5) r:1".replace("r:3 | r:3 | r:3 | r:3 | r:3 | r:3 | r:3 |", "r:21 |"), 0)
        play(m, "erhu", an, tp, .55, lev=-25, seed=6, human=.016, post=fidpost); drum(m, FD + "HDrumL_Hand*.wav", [(b * 3 + o, v) for b in range(s.BARS) for o, v in (((0, .5), (2, .28)) if b % 2 else ((0, .55), (1.5, .22), (2.5, .25)))], tp, lev=-26, seed=1, tune=-2)
        return m.out("room", -9, 150, 7500)
    def vox(s):
        import solo; m = Mix(s.L, s.TAIL); tp = Tempo(s.BPM); y = solo.sing(s.notes(), s.WORDS, tp, m.n / SR, seed=4); y = y * db(-20 - lufs(y)); m.put(st(y, -.05), 0, dict(send=-8)); return m.out("room", -10, 180, 7000)
    BAL = dict(accomp=-20.5, vox=-18.5); TGT = -17.5; EQ = dict(vox=[('low', 260, 3, .7), ('peak', 3000, -2, .8)])
SETS = dict(village=Village, lowlantern=Lantern, bard=Bard)
if __name__ == "__main__":
    S = SETS[sys.argv[1]]()
    if sys.argv[2] == "mix": import qa; qa.mixdown(S.N, S.BAL, S.TGT, .25, L=S.L, eqs=getattr(S, 'EQ', None))
    elif sys.argv[2] == "plot":
        if sys.argv[1] == "village": tr = {"mel": P(S.A + S.A2 + S.B + S.B2 + S.CC, 3), "b": bassline(S.ch, 38)}
        elif sys.argv[1] == "lowlantern": tr = {"mel": P(S.T, 3), "b": bassline(S.ch, 38)}
        else:
            tr = {"mel": sum(S.notes(), []), "b": bassline(S.ch, 38)}
            for i, (l, w) in enumerate(zip(S.notes(), S.WORDS)): print(i + 1, "notes", len(l), "syllables", len(w), "start", round(l[0].t * 60 / S.BPM, 3), "end beat", l[-1].t + l[-1].d)
        v = parts(S.ch, [(50, 62), (57, 69)]); tr["v1"], tr["v2"] = v; check(tr, S.N); score_plot(tr, f"{PLOTS}/{S.N}_score.png", S.N, S.BARS * 3, 3)
    else:
        for k in sys.argv[2:]: x = getattr(S, k)(); x = shape_tail(hp(x, 30), S.L, S.TAIL, 2.5); save(f"{S.N}_{k}", x); print(S.N, k, round(S.L, 3), round(lufs(x), 1), round(tpeak(x), 1), flush=True)
