"""DAY, NIGHT and HUSH: the long quiet hours. Same key centre (D) as flight so any of them can fade into any other."""
from engine import *; import voices
def arr(ch, rows, lo, hi):
    """harp figure: rows = [(beat offset, index into chord-tone ladder)] per chord bar of 4"""
    out = []; t = 0
    for sym, d in ch:
        pcs, b, rt = chord(sym); lad = [b + 36 if b + 36 >= lo else b + 48] + [m for m in range(lo + 7, hi) if m % 12 in pcs]
        for k in range(int(d // 4)):
            for o, i, *v in rows[(int(t // 4) + k) % len(rows)]: out.append(Note(t + k * 4 + o, 3.2, lad[min(i, len(lad) - 1)], v[0] if v else None))
        t += d
    return out
# ------------------------------------------------------------------ DAY: 66 bpm, 4/4, 20 bars
class Day:
    BPM = 66; BARS = 20; L = BARS * 4 * 60 / BPM; TAIL = 6.5
    ch = [("Dsus2", 8), ("Fmaj7/C", 8), ("G/B", 8), ("Dsus2", 8), ("Am7", 8), ("Fmaj7", 8), ("C/E", 8), ("G", 8), ("Dm7", 8), ("Dsus2", 8)]
    rec = P("""r:4 | r:2 (A4:.5 C5:.5 D5:1~ | D5:2 F5:.5 E5:.5 D5:1 | C5:3) (A4:.25 C5:.75 | D5:2 E5:.5 D5:.5 B4:1 | G4:3) r:1 | r:1 (A4:1 D5:.75 E5:.25 F5:1 | E5:1.5 D5:.5 D5:2) |
      r:4 | r:4 | r:4 | r:4 | r:2 (E5:.5 G5:.5 A5:1~ | A5:2 G5:.5 E5:.5 D5:1 | D5:.25 E5:1.75 D5:1 B4:1 | D5:3) r:1 | r:4 | r:1 (C5:.5 D5:.5 F5:1 E5:1 | D5:4~ | D5:2) r:2 |""", 4)
    fid = P("""r:4 | r:4 | r:4 | r:4 | r:4 | r:4 | r:4 | r:3 (E4:.5 G4:.5 | A4:2 B4:.5 C5:.5 A4:1 | G4:1.5 E4:.5 G4:2) | (A4:1 C5:1 F5:1.5 E5:.5 | C5:2 A4:1 G4:1) | (G4:.25 A4:.75 G4:1 E4:2 | r:4 | r:4 | r:2 (B4:1 D5:1 | F5:1.5 E5:.5 D5:1 C5:1 | A4:2 F4:1 G4:1 | A4:4~ | A4:2) r:2 |""".replace("E4:2 | r:4", "E4:2) | r:4"), 4)
    def base(s):
        m = Mix(s.L, s.TAIL); tp = Tempo(s.BPM); br = [(0, .5), (12, .62), (20, .5), (36, .64), (44, .5), (52, .66), (64, .55), (72, .6), (80, .5)]
        dr = [Note(0, 80, 38, None)]; bs = bassline(s.ch, 38); v = parts(s.ch, [(50, 62), (57, 69), (64, 76)], start=(50, 57, 64))
        play(m, "vc", bs, tp, br, lev=-25, seed=1); play(m, "cb", [Note(0, 24, 38, None, True), Note(24, 40, 38, None, True), Note(64, 16, 38, None)], tp, br, lev=-28, seed=2, swell=.02)
        for i, nm in enumerate(("va", "va", "vn2")): play(m, nm, v[i], tp, br, lev=-28 - i, seed=3 + i, swell=.16)
        play(m, "cl", v[0], tp, [(q, w * .7) for q, w in br], lev=-33, seed=8); play(m, "fl", [n for n in v[2] if 36 <= n.t < 70], tp, .3, lev=-36, seed=9, tr=0)
        rows = [[(0, 0, .55), (1.5, 2), (2, 3), (3, 5, .45)], [(0, 1, .4), (.5, 3, .4), (2.5, 4, .5)], [(0, 0, .55), (1, 2), (1.5, 4), (2, 6, .5), (3.5, 3, .35)], [(1, 2, .4), (2, 5, .45)]]
        play(m, "fharp", arr(s.ch, rows, 38, 81), tp, .48, lev=-22.5, seed=10, human=.02, ringk=1.4)
        pl = [Note(b * 8 + o, 2, (chord(s.ch[b][0])[1] + 36 if o < 4 else chord(s.ch[b][0])[2] + 36 if chord(s.ch[b][0])[2] + 36 >= 38 else chord(s.ch[b][0])[2] + 48), vv) for b in range(10) for o, vv in ((0, .6), (3.5, .35), (6, .45))]; play(m, "tagm", pl, tp, .5, lev=-27, seed=11, human=.02)
        drum(m, "vcsl/Membranophones/Struck Membranophones/Frame Drum/HDrumL_Hand*.wav", [(b * 8 + o, v_) for b in range(10) for o, v_ in ((0, .4), (3.5, .25))], tp, lev=-31, seed=1, tune=-3)
        return m.out("valley", -7, 180, 7500)
    def lead(s):
        m = Mix(s.L, s.TAIL); tp = lilt(Tempo(s.BPM), .05, 8, 80); d1 = [(0, .5), (10, .7), (20, .55), (28, .68), (36, .5), (50, .72), (54, .85), (62, .6), (72, .62), (80, .4)]
        play(m, "trec", s.rec, tp, d1, lev=-20, seed=1, human=.018); play(m, "brec", [Note(n.t, n.d, n.m - 12, None, n.slur) for n in s.rec if n.t >= 68], tp, .5, lev=-29, seed=2, late=.02)
        # nyckelharpa-like: bowed erhu over its own sympathetic halo of bowed psaltery
        play(m, "erhu", s.fid, tp, [(28, .6), (40, .8), (48, .6), (60, .7), (66, .82), (80, .5)], lev=-20.5, seed=3, human=.02, post=lambda x: eq(x, ("peak", 2600, -4, 1.1), ("peak", 420, 3, .9), ("high", 6500, -5, .7)))
        play(m, "sc", [Note(n.t, n.d, n.m - 12, None, n.slur) for n in s.fid], tp, .5, lev=-27, seed=4); play(m, "psb", [Note(n.t + .05, max(n.d, 1.) + .8, n.m + 12, None) for n in s.fid if n.d >= 1], tp, .4, lev=-34, seed=5)
        play(m, "chimes", [Note(8, 5, 74, .4), Note(9, 5, 81, .3), Note(40, 5, 77, .4), Note(41, 5, 84, .3), Note(72, 6, 74, .4), Note(74, 6, 81, .3), Note(75, 6, 86, .25)], tp, .4, lev=-32, seed=6)
        return m.out("valley", -5, 220, 9000)
    BAL = dict(base=-20.5, lead=-20); EQ = dict(base=[("peak", 300, -1.5, .8)])
# ------------------------------------------------------------------ NIGHT: 54 bpm, 4/4, 16 bars. D is the one note that belongs to every chord but one.
class Night:
    BPM = 54; BARS = 16; L = BARS * 4 * 60 / BPM; TAIL = 7.
    ch = [("Dmadd9", 8), ("Bbmaj7", 8), ("Gm9", 8), ("Ebmaj7", 8), ("Dmadd9", 8), ("Fmaj7/C", 8), ("Abmaj7#11", 8), ("A7sus4", 8)]
    mel = P("""r:4 | r:2 (D4:1 F4:1 | A4:3 G4:1 | F4:2) (F4:1 D4:1 | Bb3:1 D4:1 A4:2~ | A4:1 G4:1 F4:1 D4:1 | G4:3 F4:1 | D4:2) r:2 | r:4 | r:1 (A4:1 C5:1 D5:1 | E5:3 C5:1 | A4:2) (G4:1 F4:1 | D4:2 C5:1 Bb4:1 | D5:3) r:1 | (E4:2 D4:1 G4:1 | A4:3) r:1 |""", 4)
    def base(s):
        m = Mix(s.L, s.TAIL); tp = Tempo(s.BPM); br = [(0, .35), (10, .5), (20, .4), (28, .58), (36, .4), (50, .62), (58, .5), (64, .35)]; v = parts(s.ch, [(50, 62), (57, 69), (62, 76), (69, 82)], start=(53, 57, 64, 69)); bs = bassline(s.ch, 36)
        play(m, "cb", bs, tp, br, lev=-25, seed=1, swell=.2); play(m, "vc", [Note(n.t, n.d, n.m, None, n.slur) for n in bs], tp, br, lev=-28, seed=2)
        play(m, "vatr", v[0], tp, [(b, q * .8) for b, q in br], lev=-31, seed=3); play(m, "vntr", v[2], tp, [(b, q * .7) for b, q in br], lev=-32, seed=4); play(m, "vn2", v[1], tp, br, lev=-30, seed=5, swell=.2)
        gl = [Note(b * 8 + o, 7, p, None) for b in range(8) for o, p in ((0, v[3][min(b, len(v[3]) - 1)].m), (4, v[2][min(b, len(v[2]) - 1)].m + 12 if v[2][min(b, len(v[2]) - 1)].m < 74 else v[2][min(b, len(v[2]) - 1)].m))]; 
        def at(vv, b): return next(n.m for n in vv if n.t <= b < n.t + n.d)
        gl = [Note(b * 8, 7.5, at(v[3], b * 8), None) for b in range(8)]; play(m, "wine", gl, tp, .5, lev=-27, seed=6, swell=.2); play(m, "vibow", [Note(b * 8 + 4, 5, at(v[2], b * 8) + (12 if at(v[2], b * 8) < 70 else 0), None) for b in range(8)], tp, .45, lev=-29, seed=7)
        vw = [(0, "u"), (28, "o"), (32, "u"), (50, "o"), (56, "u")]; voices.choir(m, "A", v[1], tp, vw, br, n=5, lev=-28, seed=1, att=.5, rel=.6); voices.choir(m, "S", v[2], tp, vw, [(b, q * .9) for b, q in br], n=5, lev=-29, seed=2, att=.6, rel=.7); voices.choir(m, "B", [Note(n.t, n.d, n.m + (12 if n.m < 40 else 0), None, n.slur) for n in bs], tp, vw, br, n=4, lev=-31, seed=2, att=.5, rel=.6)
        sub = T(s.L + s.TAIL); lf = 73.4 * 2 ** (np.interp(sub, [0, s.L], [0, 0])); 
        return m.out("valley", -4.5, 150, 7000)
    def lead(s):
        m = Mix(s.L, s.TAIL); tp = lilt(Tempo(s.BPM), .07, 8, 64); d = [(6, .5), (10, .72), (18, .6), (24, .7), (30, .5), (37, .62), (42, .85), (50, .6), (54, .78), (64, .4)]
        play(m, "sc", shift([n for n in s.mel if n.t < 34], 0, 0), tp, d, lev=-20, seed=1, human=.02); voices.choir(m, "A", [n for n in s.mel if n.t >= 34], tp, [(0, "o"), (40, "a"), (46, "o"), (54, "a"), (56, "u")], d, n=3, lev=-22, seed=7, att=.16, rel=.4); play(m, "sc", shift([n for n in s.mel if n.t >= 34], 0, -12), tp, d, lev=-25, seed=2, human=.02)
        hp_ = []
        for b, seq in enumerate(([0, 2, 3, 5], [0, 3, 4, 6], [0, 2, 4, 5], [1, 3, 5, 7], [0, 2, 3, 5], [1, 3, 4, 6], [0, 2, 4, 7], [1, 2, 4, 5])):
            pcs = chord(s.ch[b][0])[0]; lad = [q for q in range(57, 92) if q % 12 in pcs]; hp_ += [Note(b * 8 + 4 + i * .5, 5, lad[k], .5 - .06 * i) for i, k in enumerate(seq)] + [Note(b * 8 + .5, 6, lad[seq[-1]] , .35)]
        play(m, "harp", hp_, tp, .45, lev=-25, seed=3, human=.025); play(m, "chimes", [Note(b * 8 + (6.5 if b % 2 else 1.5), 6, [q for q in range(79, 96) if q % 12 in chord(s.ch[b][0])[0]][b % 3], .35) for b in range(8)], tp, .4, lev=-30, seed=4)
        play(m, "psb", P("r:28 | (Bb5:4 | A5:4) r:16 (C6:4 | D6:4) r:8 ".replace("r:28 | ", "r:28 "), 0), tp, .4, lev=-32, seed=5)
        import bells; f = bells.bell(62, 1.2, 12, 9, .8, .5, .4, .15, .7); f = lp(f, 1500, 2); b = np.zeros((m.n, 2)); add(b, st(f, .6), float(tp(0.0)), 1); add(b, st(bells.bell(69, 1.2, 13, 8, .8, .5, .5, .1, .6), .6), float(tp(32)), .6); m.put(b * db(-40 - lufs(b)), 0, dict(send=6)); return m.out("valley", -2.5, 200, 8000)
    BAL = dict(base=-20.5, lead=-20.5); EQ = {}
# ------------------------------------------------------------------ HUSH: 48 s. Almost nothing. The thing you notice is what is missing.
class Hush:
    L = 48.; TAIL = 8.; 
    def full(s):
        n = int((s.L + s.TAIL) * SR); r = rng(66); t = np.arange(n) / SR; m = Mix(s.L, s.TAIL); br = .5 - .5 * np.cos(2 * np.pi * t / 12)                 # breathes every 12 s
        # a floor: D and a quarter-tone above it, with enough overtone to exist on a phone
        fl = np.zeros(n)
        for f, a in ((36.7, .5), (37.6, .4), (73.4, .6), (75.0, .5), (110.1, .32), (147.6, .2), (220.9, .13), (296.5, .08), (441, .035)): fl += a * np.sin(2 * np.pi * f * t + r.random() * 6 + .6 * np.sin(2 * np.pi * r.uniform(.04, .11) * t)) * (.45 + .55 * wander(n, r, .22))
        fl = np.tanh(fl * 1.1) * (.55 + .45 * br); w = np.zeros((n, 2)); w[:, 0] = fl; w[:, 1] = np.roll(fl, 311); lo_ = lp(fl, 170); w = hp(w, 170) + lo_[:, None]; m.put(w * db(-27 - lufs(w)), 0, dict(send=-14))
        # air that is being listened with: filtered breath, in, and never quite out
        for c in range(2): a = tv(pink(n, r), 300 + 500 * br ** 2 + 200 * wander(n, r, .5), 1.6, "bp"); w[:, c] = a * (.12 + br ** 3)
        m.put(w * db(-34 - lufs(w)), 0, dict(send=-6))
        def tex(pat, times, lev, tune=0, rev=False, lpf=None, mx=9., pan=(-.6, .6)):
            L_ = perc(pat); b = np.zeros((n, 2))
            for i, tt in enumerate(times):
                x = L_[i % len(L_)][1][: int(mx * SR)]; x = pitch(x.astype(np.float32), tune + r.uniform(-1, 1)).astype(float); x = x[::-1] if rev else x; x = fade(x, .4 if rev else .05, .5); add(b, st(mono(x), r.uniform(*pan)), tt, r.uniform(.6, 1))
            if lpf: b = lp(b, lpf)
            m.put(b * db(lev - lufs(b)), 0, dict(send=-3))
        tex("vcsl/Idiophones/Struck Idiophones/Suspended Cymbal 1/susCymb1_bow_*.wav", [5, 17.5, 29, 40.5], -33, -5); tex("vcsl/Membranophones/Struck Membranophones/Bass Drum 2/bassdrum_rub*.wav", [1, 11, 22.5, 33, 43], -30, -4, lpf=1800); tex("vcsl/Idiophones/Struck Idiophones/Gong 1/gong_scrape_mf.wav", [25], -36, -7); tex("vsco/VSCO 1 Percussion/varMetal/Gong/gong_hit_p*.wav", [13, 37], -36, -9, True, 900)
        tp = Tempo(60); play(m, "wine", [Note(8, 9, 74, .3), Note(20, 8, 75, .3), Note(32, 9, 74, .28), Note(33.5, 8, 80, .2)], tp, .3, lev=-34, seed=1, det=-22); play(m, "vibow", [Note(14, 6, 76, .3), Note(26, 6, 74, .3), Note(38, 6, 69, .3)], tp, .3, lev=-36, seed=2, det=18)       # E, D, A: the call, going the wrong way
        play(m, "cbsp" if False else "cb", [Note(3, 9, 39, None), Note(27, 10, 38, None)], tp, .3, lev=-33, seed=3, det=-30); voices.choir(m, "B", [Note(16, 9, 39, None), Note(36, 9, 38, None)], tp, [(0, "m"), (18, "u"), (24, "m"), (38, "u"), (44, "m")], .4, n=5, lev=-35, seed=5, att=1.6, rel=1.8)
        return m.out("crypt", -5, 120, 5000)
    BAL = dict(full=-26)
SETS = dict(day=Day, night=Night, hush=Hush)
if __name__ == "__main__":
    S = SETS[sys.argv[1]]()
    if sys.argv[2] == "mix": import qa; qa.mixdown(sys.argv[1], S.BAL, dict(day=-19.5, night=-20.5, hush=-27)[sys.argv[1]], .3, L=S.L, eqs=getattr(S, "EQ", None))
    elif sys.argv[2] == "plot": v = parts(S.ch, [(50, 62), (57, 69), (64, 76)]); tr = {"b": bassline(S.ch, 36), "v1": v[0], "v2": v[1], "v3": v[2]}; tr.update({"rec": S.rec, "fid": S.fid} if sys.argv[1] == "day" else {"mel": S.mel}); check(tr, sys.argv[1]); score_plot(tr, f"{PLOTS}/{sys.argv[1]}_score.png", sys.argv[1], S.BARS * 4)
    else:
        for k in sys.argv[2:]: x = getattr(S, k)(); x = shape_tail(hp(x, 27), S.L, S.TAIL, 4); save(f"{sys.argv[1]}_{k}", x); print(sys.argv[1], k, round(S.L, 3), round(lufs(x), 1), round(tpeak(x), 1), flush=True)
