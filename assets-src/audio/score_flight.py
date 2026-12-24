"""FLIGHT. 118 bpm, 4/4, 32 bars, D Dorian. The cell of the bells (root, +3, +5, +7) climbs by thirds: on D, on A, on C, on D again.
The whole seven-note call is never stated here: the line always turns away just before it would be complete."""
from engine import *; import voices
BPM = 118; BARS = 32; L = BARS * 4 * 60 / BPM; TAIL = 6.5; tp = Tempo(BPM)
ch = [(c, 4) for c in "Dm Dm7/C G/B Cadd9 Bbmaj7 F/A G Dsus2  Dm Dm/F G/B C Bbmaj9 F/A C/G C  Fmaj7 C/E Abmaj7 Eb/G Bb F/A Gm7".split()] + [("A7sus4", 2), ("A", 2)] + [(c, 4) for c in "Dm Bbmaj7 G/B C Bbmaj7 F/A Gm7".split()] + [("Dsus2", 4)]
A1 = "(D4:3 F4:1 | G4:1.5 A4:2.5) | (D5:2 C5:1 B4:1 | G4:3 E4:1 | F4:3) D4:1 | (C5:2 A4:2 | G4:1 A4:1 B4:1 D5:1 | A4:4) |"
A2 = "(D5:3 F5:1 | G5:1.5 A5:2.5) | (D6:2 C6:1 B5:1 | G5:3 E5:1 | F5:3 G5:1 | A5:3) G5:1 | (E5:4~ | E5:3) r:1 |"
B1 = "(A4:1.5 C5:.5 D5:2 | E5:4) | (C5:1.5 Eb5:.5 F5:2 | G5:4) | (D5:1.5 F5:.5 G5:2 | A5:3) C6:1 | (Bb5:2 A5:1 G5:1 | A5:2 G5:1 E5:1) |"
C1 = "(D5:3 F5:1 | G5:1.5 A5:2.5) | (D6:2 C6:1 D6:1 | E6:3 C6:1) | (D6:2 A5:2 | C6:2 A5:1 G5:1) | (F5:1 G5:1 A5:1 Bb5:1 | A5:4)"
low8 = lambda s: P(s, 4, tr=-12)
mel1, mel2, melB, melC = P(A1, 4), P(A2, 4, 32), P(B1, 4, 64), P(C1, 4, 96)
# horns: carry A; answer in long notes under the violins in A'; carry B an octave down; heroic in C
hA2 = P("r:4 | r:2 (D4:1 F4:1 | G4:4) | (E4:2 G4:2) | (D4:1 F4:1 G4:2 | A4:2 C5:2) | (G4:1 A4:1 C5:2~ | C5:2 G4:2) |", 4, 32)
hC = P("(D4:3 F4:1 | G4:1.5 A4:2.5) | (B4:2 A4:1 B4:1 | C5:3 G4:1) | (F4:2 D4:2 | A4:3 C5:1) | (Bb4:2 D5:2 | A4:4)", 4, 96)
# violas/cellos: a counter-line that moves when the tune holds, holds when the tune moves
cnt = P("""r:4 | r:2.5 (E3:.5 F3:.5 A3:.5 | G3:3 A3:1 | C4:2) (D4:1 C4:1 | D4:2 C4:1 Bb3:1 | A3:2 C4:2 | D4:3 B3:1 | A3:2 G3:1 E3:1) |
  F3:2 (A3:1 C4:1 | D4:1.5 C4:.5 A3:2 | G3:2 B3:1 D4:1 | E4:2 D4:1 C4:1 | D4:2 C4:1 Bb3:1 | C4:2 F4:2 | E4:1 D4:1 C4:1 D4:1 | E4:2 G4:1 E4:1) |
  (C4:2 E4:1 D4:1 | C4:1 B3:1 G3:2) | (Eb4:2 Db4:1 C4:1 | Bb3:1 C4:1 Eb4:2) | (F4:2 D4:1 C4:1 | A3:1 C4:1 F4:2) | (D4:2 F4:2 | D4:2 C#4:2) |
  (F3:2 A3:1 D4:1 | D4:2 C4:1 Bb3:1) | (D4:2 E4:1 F4:1 | G4:2 E4:1 C4:1) | (Bb3:1 D4:1 F4:2 | F4:2 E4:1 C4:1) | (D4:2 Bb3:1 G3:1 | A3:4)""", 4)
bass = bassline(ch, 38); sub = shift(bass, 0, -12)
v3 = parts(ch, [(48, 60), (55, 66), (62, 72)], start=(50, 57, 65))
desc = P("""r:32 | r:32 | (E6:4 | G6:4) | (Eb6:4 | Bb6:3 G6:1) | (F6:4 | C6:2 F6:2) | (D6:2 F6:2 | E6:4) |
  (A6:4 | F6:2 A6:2) | (G6:4~ | G6:2 E6:2) | (F6:4 | A6:4) | (Bb6:2 G6:2 | A6:4)""")
def arps(ch, lo, hi, r, step=.5, pat="up"):
    out = []; t = 0
    for sym, d in ch:
        pcs, b, rt = chord(sym); ns = [m for m in range(lo, hi) if m % 12 in pcs]; k = int(round(d / step)); 
        seq = (ns + ns[-2:0:-1]) if pat == "updown" else ns; 
        for i in range(k): out.append(Note(t + i * step, step * 3, seq[i % len(seq)], None))
        t += d
    return out
def tracks(): return {"bass": bass, "pad1": v3[0], "pad2": v3[1], "pad3": v3[2], "counter": cnt, "horn": mel1 + hA2 + shift(melB, 0, -12) + hC, "violin": mel2 + melB + melC, "descant": desc}
DY = [(0, .42), (24, .55), (31, .45), (34, .6), (44, .72), (60, .62), (64, .6), (80, .78), (88, .8), (95, .92), (96, .9), (112, 1.0), (120, .85), (127, .5), (128, .42)]
def dy(k, o=0): return [(b, np.clip(v * k + o, .05, 1.08)) for b, v in DY]

def base():
    m = Mix(L, TAIL); D = dy(.85)
    play(m, "cb", [Note(n.t, n.d, n.m - 12 if n.m >= 40 else n.m, None, n.slur) for n in bass], tp, D, lev=-25, seed=1); play(m, "vc", bass, tp, D, lev=-26, seed=2, det=3)
    play(m, "vc", v3[0], tp, D, lev=-29, seed=3); play(m, "va", v3[1], tp, D, lev=-28, seed=4); play(m, "vn2", v3[2], tp, D, lev=-29, seed=5)
    play(m, "va", cnt, tp, dy(.95), lev=-25, seed=6, pan=.05); play(m, "sc", cnt, tp, dy(.9), lev=-29, seed=16)
    play(m, "hn2", v3[0], tp, dy(.62), lev=-33, seed=7); play(m, "bn", bass, tp, dy(.7), lev=-34, seed=8, tr=0)
    # heartbeat of the wings: tagelharpa fifths and a felted drum
    pul = [Note(b * 4 + o, 1.5, 38 if o != 2.5 else 45, None) for b in range(32) for o in (0, 1.5, 2.5)]
    pul = [Note(n.t, n.d, {0: 0}.get(0) or (chord(ch_at(n.t))[1] + 36 if n.m == 38 else (chord(ch_at(n.t))[2] + 7) % 12 + 48), None) for n in pul]; play(m, "tagm", pul, tp, .55, lev=-30, seed=9)
    drum(m, "vcsl/Membranophones/Struck Membranophones/Bass Drum 2/bassdrum_hit_[mp]*.wav", [(b * 4 + o, v) for b in range(32) for o, v in ((0, .55), (2.5, .33))], tp, lev=-24, lpf=900, seed=3)
    choir_pad = [Note(n.t, n.d, n.m, None, n.slur) for n in v3[1]]; voices.choir(m, "T", choir_pad, tp, [(0, "u")], dy(.6), n=4, lev=-36, seed=2)
    return m.out("hall", -8)
def ch_at(b):
    t = 0
    for c, d in ch:
        if t <= b < t + d - 1e-6: return c
        t += d
    return ch[-1][0]
def rhythm():
    m = Mix(L, TAIL); D = dy(1.0, .02); ost = []; osv = []; osn = []
    for b in range(32):
        for i in range(8):                                                   # eighths, 3+3+2
            c = ch_at(b * 4 + i * .5); pcs, bs, rt = chord(c); R = bs + 36 if bs + 36 >= 36 else bs + 48; f = [m_ for m_ in range(R + 1, R + 26) if m_ % 12 in pcs]; seq = [R, f[1], f[2], R, f[1], f[2], f[0], f[1]]
            if R < 36: continue
            ost.append(Note(b * 4 + i * .5, .5, seq[i], None, False, 1 if i in (0, 3, 6) else -1))
        for i in range(16):
            c = ch_at(b * 4 + i * .25); pcs, bs, rt = chord(c); f = [m_ for m_ in range(53, 74) if m_ % 12 in pcs]; pt = [0, 1, 2, 1, 2, 1, 0, 1, 2, 1, 3, 2, 1, 2, 0, 1]
            if b >= 8 and (b < 16 or b >= 20 or i % 2 == 0): osv.append(Note(b * 4 + i * .25, .25, f[pt[i] % len(f)], None, False, 1 if i in (0, 6, 12) else (-1.5 if i % 2 else -.7)))
        if b >= 20:
            for i in range(8): c = ch_at(b * 4 + i * .5); pcs, bs, rt = chord(c); f = [m_ for m_ in range(67, 86) if m_ % 12 in pcs]; osn.append(Note(b * 4 + i * .5, .5, f[[2, 1, 0, 2, 1, 0, 1, 2][i] % len(f)], None, False, 1 if i in (0, 3, 6) else -1))
    play(m, "vcsp", ost, tp, D, lev=-24, seed=1, human=.007); play(m, "cbsp", [n for n in ost if n.acc > 0], tp, D, lev=-28, seed=2, tr=0, human=.007)
    play(m, "vasp", osv, tp, dy(.9), lev=-27, seed=3, human=.006); play(m, "vnsp", osn, tp, dy(.9), lev=-29, seed=4, human=.006)
    big = []; mid = []; tom = []; fr = []
    for b in range(32):
        q = b * 4; s = 0 if b < 8 else (1 if b < 16 else (2 if b < 24 else 3)); v = [.62, .72, .8, .95][s]
        big += [(q, v), (q + 2.5, v * .72)] + ([(q + 1.5, v * .6)] if s >= 1 else []) + ([(q + 3.5, v * .55)] if s == 3 else [])
        if s >= 1: mid += [(q + o, v * k) for o, k in ((.75, .4), (1.5, .75), (2.25, .42), (3, .8), (3.5, .5))]
        fr += [(q + i * .5, v * (.62 if i in (0, 3, 6) else .34)) for i in range(8)]
        if b % 8 == 7: tom += [(q + 2 + i * .25, .45 + .07 * i) for i in range(8)]
        elif b % 4 == 3 and s: tom += [(q + 3 + i * .25, .5 + .1 * i) for i in range(4)]
    drum(m, "vsco/VSCO 1 Percussion/drums/other/ethnic/giant/mallet/*_[mf]*.wav", big, tp, lev=-16.5, w=.7, seed=1, tune=-1)
    drum(m, "vcsl/Membranophones/Struck Membranophones/Bass Drum 2/bassdrum_hit_[mf]*.wav", [h for h in big if h[0] % 4 == 0], tp, lev=-19, seed=2)
    drum(m, "vsco/VSCO 1 Percussion/drums/other/ethnic/giant/sticks/*hit*.wav", mid, tp, lev=-21, pan=-.3, seed=3)
    drum(m, "vcsl/Membranophones/Struck Membranophones/Tom 1/**/TomH_HitM*.wav", tom, tp, lev=-20, pan=.35, seed=4, tune=-3)
    drum(m, "vcsl/Membranophones/Struck Membranophones/Frame Drum/HDrumL_Hit_*.wav", fr, tp, lev=-26, pan=.2, seed=5)
    tm = [Note(b * 4 + o, 1, (chord(ch_at(b * 4 + o))[1] + 24 if chord(ch_at(b * 4 + o))[1] >= 5 else chord(ch_at(b * 4 + o))[1] + 36), None, False, a) for b in range(16, 32) for o, a in ((0, 1), (3, 0), (3.5, 0))]
    tm += [Note(92 + i * .25, .25, 45, .35 + .035 * i) for i in range(16)]; play(m, "timp", tm, tp, dy(.95), lev=-21, seed=6, human=.005)
    drum(m, "vcsl/Idiophones/Struck Idiophones/Suspended Cymbal 1/susCymb1_cresc_4s.wav", [(96 - 2.95 * BPM / 60, .8), (64 - 2.95 * BPM / 60, .5)], tp, lev=-24, maxs=9, seed=1, pan=-.2)
    drum(m, "vcsl/Idiophones/Struck Idiophones/Suspended Cymbal 1/susCymb1_hit_f1.wav", [(96, .9), (64, .5), (112, .8)], tp, lev=-23, maxs=9, seed=1, pan=.2)
    return m.out("hall", -8.5)
def melody():
    m = Mix(L, TAIL); H = mel1 + hA2 + shift(melB, 0, -12) + hC; V = mel2 + melB + melC
    play(m, "hn", H, tp, dy(1.0, .06), lev=-19, seed=1); play(m, "hn2", H, tp, dy(.9, .04), lev=-22, seed=11, det=-4, late=.012)
    play(m, "vc", mel1, tp, dy(1.0, .1), lev=-24, seed=2, pan=.3); play(m, "sc", mel1, tp, dy(1, .08), lev=-28, seed=3)
    play(m, "vn1", V, tp, dy(1.0, .05), lev=-19.5, seed=4); play(m, "vn2", shift(V, 0, -12), tp, dy(.95, .05), lev=-23, seed=5); play(m, "sv", V, tp, dy(.9, .05), lev=-29, seed=6)
    play(m, "tp", shift(melC, 0, -12), tp, dy(.92), lev=-26, seed=7); play(m, "tb", [n for n in v3[0] if n.t >= 95], tp, dy(.9), lev=-25, seed=8); play(m, "tu", [n for n in sub if n.t >= 95], tp, dy(.85), lev=-26, seed=9, tr=12)
    # choir: enters on the first climb of B, opens in C
    cb = [Note(n.t, n.d, n.m, None, n.slur) for n in bass if n.t >= 64]; cS = melB + shift(melC, 0, -12)
    vw = [(64, "o"), (72, "a"), (76, "o"), (80, "a"), (96, "a"), (120, "o"), (124, "u")]; cd = [(64, .5), (80, .72), (95, .85), (96, .92), (112, 1.0), (124, .7), (128, .4)]
    voices.choir(m, "S", cS, tp, vw, cd, n=7, lev=-24, seed=1); voices.choir(m, "A", [n for n in v3[2] if n.t >= 63.9], tp, vw, cd, n=5, lev=-27, seed=1)
    voices.choir(m, "T", [n for n in v3[1] if n.t >= 63.9], tp, vw, cd, n=5, lev=-26, seed=1); voices.choir(m, "B", cb, tp, vw, cd, n=6, lev=-25, seed=1)
    return m.out("hall", -6)
def high():
    m = Mix(L, TAIL); a = arps(ch, 62, 87, rng(1), .5, "updown"); play(m, "harp", a, tp, dy(.75, .05), lev=-26, seed=1, human=.009); a2 = arps(ch, 74, 99, rng(2), .25, "updown"); play(m, "harp", [n for n in a2 if n.t >= 64], tp, dy(.6), lev=-30, seed=2, pan=.35)
    play(m, "vn1", desc, tp, dy(.8), lev=-25, seed=3, pan=-.6); play(m, "vntr", [n for v in parts(ch, [(74, 82), (81, 91)]) for n in v], tp, dy(.62), lev=-29, seed=4)
    fl = P("""r:28 | r:1 (A5:.5 B5:.5 C6:.5 D6:.5 E6:.5 G6:.5) | r:28 | r:.5 (E5:.5 G5:.5 A5:.5 C6:.5 D6:.5 E6:.5 G6:.5) | r:16 | (F6:1.5 D6:.5 C6:2) | r:12 | (A6:2 F6:1 E6:1 | D6:1 F6:1 A6:2) | (G6:2 F6:1 G6:1 | G6:3 E6:1) | (F6:1 A6:1 F6:2 | A6:2 G6:1 E6:1) | r:8""")
    play(m, "fl", fl, tp, dy(.8, .05), lev=-27, seed=5)
    bl = [Note(n.t, 4, n.m, None) for n in desc] + [Note(b * 4, 4, 74 + [0, 3, 5, 7, 0, 3, 5, 7][b % 8], None) for b in (0, 1, 4, 5)]; play(m, "chimes", bl, tp, dy(.7), lev=-29, seed=6); play(m, "glock", [Note(n.t, 3, n.m + 12, None) for n in desc if n.d >= 2], tp, dy(.5), lev=-34, seed=7)
    voices.choir(m, "S", [Note(n.t, n.d, n.m - 12 if n.m > 84 else n.m, None, n.slur) for n in desc], tp, [(0, "a"), (96, "a")], [(60, .4), (96, .7), (112, .85), (128, .4)], n=4, lev=-30, seed=5)
    drum(m, "vcsl/Idiophones/Struck Idiophones/Suspended Cymbal 1/susCymb1_roll_mp1_nloop.wav", [(80, .4), (100, .5)], tp, lev=-32, maxs=9)
    return m.out("valley", -3.5, 250, 11000)
EQ = dict(melody=[("peak", 1000, -3, .6), ("peak", 3200, -4.5, .7), ("high", 7000, -2.5, .7)], high=[("peak", 1000, -2.5, .7), ("peak", 3500, -4, .7), ("high", 7000, -2, .7)], base=[("peak", 2500, -3, .7)])
STEMS = dict(base=base, rhythm=rhythm, melody=melody, high=high)
if __name__ == "__main__":
    if sys.argv[1] == "plot": check({k: v for k, v in tracks().items()}, "flight"); score_plot(tracks(), PLOTS + "/flight_score.png", "Flight", BARS * 4)
    elif sys.argv[1] == "mix":
        import qa; qa.mixdown("flight", dict(base=-20.5, rhythm=-20, melody=-17, high=-25.5), -15.5, .35, L=L, eqs=EQ)
    else:
        for k in sys.argv[1:]:
            x = STEMS[k](); x = hp(x, 28); x = shape_tail(x, L, TAIL, 3.5); save(f"flight_{k}", x); print(k, round(L, 3), "LUFS", round(lufs(x), 1), "TP", round(tpeak(x), 1), flush=True)
