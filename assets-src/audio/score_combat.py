"""COMBAT. 7/8 (2+2+3) at quarter = 146, 32 bars. The bells' cell with its fifth crushed flat: D F G A-flat. Low drums, low strings, brass.
base = hunted. intense = hunted back."""
from engine import *; import voices
BPM = 146; BAR = 3.5; BARS = 32; L = BARS * BAR * 60 / BPM; TAIL = 5.; tp = Tempo(BPM)
C = "Dm Dm Dm Eb/D Dm Dm Bb Eb  Dm Bb Gm A Dm Bb Eb A  Fm Db Bbm C Fm Db Gb C  Dm F Ab G Bb Gm Eb A".split(); ch = [(c, BAR) for c in C]
cat = lambda b: C[int(b // BAR) % BARS]
# brass: long uneven breaths over the seven
T1 = """(D4:2 F4:1.5 | G4:2 Ab4:1.5) | (G4:1 F4:1 D4:1.5 | E4:3.5) | (D4:2 F4:1.5 | Bb4:2 Ab4:1.5) | (G4:2 Bb4:1.5 | A4:2 C#5:1.5) |"""
T2 = """(C5:2 Ab4:1.5 | Db5:2 C5:1.5) | (Bb4:1 Db5:1 F5:1.5 | E5:2 C5:1.5) | (F5:2 Eb5:1.5 | F5:1 Ab5:1 F5:1.5) | (Gb5:2 Db5:1.5 | C5:2 E5:1.5) |"""
T3 = """(F5:2 D5:1.5 | A5:2 F5:1.5) | (Ab5:1 Bb5:1 C6:1.5 | B5:2 G5:1.5) | (D6:2 Bb5:1.5 | G5:1 A5:1 Bb5:1.5) | (G5:2 Eb5:1.5 | E5:2 C#5:1.5) |"""
th = P(T1, BAR, 8 * BAR) + P(T2, BAR, 16 * BAR) + P(T3, BAR, 24 * BAR)
cs = P("""(D3:1 r:.5 D3:.5 Ab3:1.5) | r:3.5 | (D3:1 r:.5 F3:.5 Ab3:1.5) | r:2 (G3:.5 Ab3:.5 G3:.5) | (D3:1 r:.5 D3:.5 Ab3:1.5) | r:3.5 | (F3:1 r:.5 F3:.5 D4:1.5) | (Eb4:1 r:.5 D4:.5 Bb3:1.5) |""".replace("(D3:1 r:.5", "D3:1 r:.5").replace("(F3:1 r:.5", "F3:1 r:.5").replace("(Eb4:1 r:.5", "Eb4:1 r:.5").replace("1.5)", "1.5").replace("(G3:.5 Ab3:.5 G3:.5)", "G3:.5 Ab3:.5 G3:.5"), BAR)
v = parts(ch, [(48, 60), (55, 68), (62, 75)], start=(50, 57, 65)); bs = bassline(ch, 35)
DY = [(0, .62), (28, .75), (55, .82), (56, .78), (84, .95), (98, 1.05), (111, .85), (112, .65)]
def dy(k, o=0): return [(b, np.clip(q * k + o, .05, 1.1)) for b, q in DY]
def riff(lo, hi, pt, acc=(0, 2, 4)):
    out = []
    for b in range(BARS):
        pcs, bb, rt = chord(C[b]); R = bb + 36 if bb >= 2 or True else bb + 48; lad = [m for m in range(lo, hi) if m % 12 in pcs or (m - R) % 12 == 0]
        for i, p in enumerate(pt[b % len(pt)]):
            if p is None: continue
            out.append(Note(b * BAR + i * .5, .5, lad[p % len(lad)], None, False, 1.2 if i in acc else -1))
    return out
def base():
    m = Mix(L, TAIL); D = dy(.95)
    lowr = []
    for b in range(BARS):
        pcs, bb, rt = chord(C[b]); R = bb + 36 if bb + 36 >= 36 else bb + 48; fl = R + 3 if (rt + 3) % 12 in pcs else R + 4
        for i, q in enumerate([[R, R, fl, R, R + 6 if b % 2 == 0 and b < 8 else R + 7, R, fl], [R, R, R + 12, R, R + 7, fl, R + 1 if b % 4 == 3 else R]][b % 2]): lowr.append(Note(b * BAR + i * .5, .5, q, None, False, 1.2 if i in (0, 2, 4) else -.8))
    play(m, "vcsp", lowr, tp, D, lev=-20, seed=1, human=.005); play(m, "cbsp", [n for n in lowr], tp, D, lev=-24, seed=2, tr=0, human=.005); play(m, "vasp", riff(50, 66, [[0, 1, 2, 1, 3, 2, 1], [2, 1, 0, 1, 3, 1, 2]]), tp, dy(.8), lev=-25, seed=3, human=.005); play(m, "tagf", [n for n in lowr if n.acc > 0], tp, .8, lev=-25, seed=4, human=.004)
    play(m, "cb", bs, tp, dy(.75), lev=-27, seed=5); play(m, "vctr", v[0], tp, dy(.7), lev=-29, seed=6); play(m, "tust", [Note(n.t, .5, n.m, None, False, n.acc) for n in lowr if n.acc > 0 and (n.t % BAR) in (0, 2)], tp, dy(.8), lev=-26, seed=7)
    big = []; lo_ = []; stk = []; hd = []
    for b in range(BARS):
        q = b * BAR; k = .78 if b < 8 else (.86 if b < 16 else .95); big += [(q, k), (q + 2, k * .85)] + ([(q + 1, k * .6)] if b % 2 else [(q + 3, k * .62)]); lo_ += [(q + i * .5, k * [.8, .35, .62, .38, .78, .42, .55][i]) for i in range(7)]; stk += [(q + 1, .6), (q + 2.5, .45)] + ([(q + 3.25, .5)] if b % 4 == 3 else [])
        if b % 8 == 7: hd += [(q + 1.5 + i * .25, .5 + .06 * i) for i in range(8)]
    drum(m, "vsco/VSCO 1 Percussion/drums/other/ethnic/giant/mallet/*_[mf]*.wav", big, tp, lev=-12.5, seed=1, tune=-2, human=.004); drum(m, "vcsl/Membranophones/Struck Membranophones/Bass Drum 2/bassdrum_hit_[mf]*.wav", [h for h in big if h[0] % BAR == 0], tp, lev=-15, seed=2)
    drum(m, "vsco/VSCO 1 Percussion/drums/other/ethnic/giant/hand/*hit_[mf]*.wav", lo_, tp, lev=-18, pan=-.25, seed=3, human=.004); drum(m, "vsco/VSCO 1 Percussion/drums/other/ethnic/giant/sticks/*hit*.wav", stk, tp, lev=-19, pan=.35, seed=4, human=.004); drum(m, "vcsl/Membranophones/Struck Membranophones/Tom 2/**/*HitM*.wav", hd, tp, lev=-17, pan=.2, seed=5, tune=-3)
    return m.out("crypt", -9, 160, 8000)
def intense():
    m = Mix(L, TAIL); D = dy(1.0, .03)
    lows = [n for n in th]; dn = lambda ns: [Note(n.t, n.d, n.m - 12 if n.m >= 65 else n.m, None, n.slur) for n in ns]
    play(m, "hn", dn(th), tp, D, lev=-17.5, seed=1); play(m, "hn2", dn(th), tp, dy(.95), lev=-20.5, seed=2, det=6); play(m, "tb", shift(dn(th), 0, -12), tp, D, lev=-18.5, seed=3); play(m, "tp", [n for n in th if n.t >= 16 * BAR and n.m <= 84], tp, dy(.85), lev=-22.5, seed=4)
    st_ = [n for n in cs]; play(m, "tbst", st_, tp, .9, lev=-19, seed=5, human=.004); play(m, "hnst", shift(st_, 0, 12), tp, .85, lev=-22, seed=6, human=.004); play(m, "tust", shift(st_, 0, -12), tp, .85, lev=-23, seed=7, human=.004)
    sv_ = []
    for b in range(BARS):
        pcs = chord(C[b])[0]; lad = [q for q in range(62, 84) if q % 12 in pcs]; sq = [0, 1, 2, 3, 2, 1, 2, 3, 4, 3, 2, 1, 3, 2]
        if b >= 4: sv_ += [Note(b * BAR + i * .25, .25, lad[(sq[i] + (1 if b >= 16 else 0)) % len(lad)], None, False, 1.2 if i in (0, 4, 8) else (-1.4 if i % 2 else -.6)) for i in range(14)]
    play(m, "vnsp", sv_, tp, D, lev=-22, seed=8, human=.005); play(m, "vn1", shift([n for n in th if n.t >= 16 * BAR], 0, 0), tp, D, lev=-19.5, seed=9); play(m, "vn2", shift([n for n in th if n.t >= 16 * BAR], 0, -12), tp, D, lev=-22, seed=10); play(m, "vntr", v[2], tp, dy(.8), lev=-26, seed=11)
    voc = [Note(b * BAR, 2 if b % 2 == 0 else 3.4, 0, None) for b in range(8, 32)]; vw = [(0, "a"), (55, "o"), (62, "a")]
    for s, i, n_, lv in (("A", 2, 4, -25), ("T", 1, 5, -23)): voices.choir(m, s, [Note(q.t, q.d, next(n.m for n in v[i] if n.t <= q.t + .01 < n.t + n.d), None) for q in voc], tp, vw, D, n=n_, lev=lv, seed=3, att=.05, rel=.15)
    voices.choir(m, "B", [Note(q.t, q.d, next(n.m for n in bs if n.t <= q.t + .01 < n.t + n.d) + (12 if next(n.m for n in bs if n.t <= q.t + .01 < n.t + n.d) < 40 else 0), None) for q in voc], tp, vw, D, n=6, lev=-22, seed=3, att=.05, rel=.15)
    tm = [Note(b * BAR + o, .5, chord(C[b])[1] + (36 if chord(C[b])[1] + 36 >= 41 else 48), None, False, a) for b in range(8, 32) for o, a in ((0, 1), (2, .5), (3, 0))] + [Note(28 * BAR - 3.5 + i * .25, .25, 43, .5 + .035 * i) for i in range(14)]; play(m, "timp", [n for n in tm if n.m <= 58], tp, dy(.95), lev=-18, seed=12, human=.004)
    cy = "vcsl/Idiophones/Struck Idiophones/Suspended Cymbal 1/"; drum(m, cy + "susCymb1_cresc_2s.wav", [(b * BAR - 1.1 * BPM / 60, .8) for b in (8, 16, 24)], tp, lev=-20, maxs=5); drum(m, cy + "susCymb1_hit_f1.wav", [(b * BAR, .9) for b in (8, 16, 24, 28)], tp, lev=-19, maxs=6); drum(m, "vcsl/Idiophones/Struck Idiophones/Anvil/Anvil_Hit*_v2*.wav", [(b * BAR + 2, .5) for b in range(16, 32, 2)], tp, lev=-26, maxs=2, tune=-4)
    drum(m, "vsco/VSCO 1 Percussion/drums/snare/drum3_marching/*.wav" if False else "vcsl/Membranophones/Struck Membranophones/Tom 1/**/TomH_HitS*.wav", [(b * BAR + o, vv) for b in range(8, 32) for o, vv in ((.5, .4), (1, .7), (1.5, .45), (2, .8), (2.5, .5), (2.75, .45), (3, .75), (3.25, .5))], tp, lev=-19.5, seed=6, pan=-.4, tune=-2, human=.004)
    return m.out("hall", -8, 180, 9000)
BAL = dict(base=-18.5, intense=-17); EQ = dict(intense=[("peak", 1000, -2, .6), ("peak", 3000, -4, .7), ("high", 7000, -2, .7)], base=[])
if __name__ == "__main__":
    if sys.argv[1] == "mix": import qa; qa.mixdown("combat", BAL, -14.5, .3, L=L, eqs=EQ)
    elif sys.argv[1] == "plot": check({"b": bs, "v1": v[0], "v2": v[1], "v3": v[2], "theme": th}, "combat"); score_plot({"b": bs, "v1": v[0], "v2": v[1], "v3": v[2], "theme": th, "stabs": cs}, PLOTS + "/combat_score.png", "combat", BARS * BAR, BAR)
    else:
        for k in sys.argv[1:]: x = dict(base=base, intense=intense)[k](); x = shape_tail(hp(x, 28), L, TAIL, 3); save(f"combat_{k}", x); print("combat", k, round(L, 3), round(lufs(x), 1), round(tpeak(x), 1), flush=True)
