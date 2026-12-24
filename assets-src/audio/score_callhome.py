"""CALL HOME. The only place in the game where the seven notes are heard whole: D F G A C D' E'.
1. the bells alone, one by one, each note caught and held by the strings until they hang in the air together
2. horns and men say it. 3. everyone says it. It has always ended on an unanswered E. This once, something answers: an F sharp no bell can ring.
4. the answer comes back down the way the call went up."""
from engine import *; import voices, bells
tp = Tempo(60, [(0, 57), (15, 60), (16, 66), (34, 66), (36, 65), (46, 62), (52, 55), (55.9, 48), (56, 58), (64, 57), (72, 50), (80, 48)]); END = float(tp(76)); TAIL = 7.0
S1 = [(0, 50), (2, 53), (4, 55), (6, 57), (8, 60), (10, 62), (12, 64)]
ch2 = [("Dm", 4), ("Bbmaj7", 2), ("F/A", 2), ("Am7", 2), ("Bbmaj7", 2), ("C/E", 4), ("Am7/C", 4), ("Dm", 4), ("Bbmaj7", 4), ("F/A", 2), ("G/B", 2), ("C", 4), ("A7sus4", 2), ("A", 2), ("D", 4), ("G/D", 4), ("D/F#", 4), ("Gm6/D", 4), ("Dadd9", 4)]
callA = P("r:16 (D4:3 F4:1 | G4:2 A4:2 | C5:2 D5:2 | E5:4~ | E5:4) r:40", 0)
callB = P("r:36 (D5:3 F5:1 | G5:2 A5:2 | C6:2 D6:2 | E6:4~ | E6:4) | (F#6:3 E6:1 | D6:2 B5:2 | A5:4) | (Bb5:2 A5:1 G5:1 | F#5:4)", 0)
hornB = P("r:36 (A4:2 D5:1 C5:1 | Bb4:2 D5:2 | C5:2 B4:1 A4:1 | G4:2 C5:1 D5:1 | E5:2 C#5:2) | (D5:3 A4:1 | B4:2 G4:2 | F#4:2 A4:2) | (G4:2 E4:2 | D4:4)", 0)
celloA = P("r:16 (A3:2 F3:1 A3:1 | D4:2 C4:2 | E4:1 C4:1 F4:1 D4:1 | G4:3 E4:1 | C4:2 A3:1 B3:1) r:40", 0)
bass = P('r:16 (D3:4 | Bb2:2 A2:2 | A2:2 Bb2:2 | E2:4 | C3:4) | (D3:2 C3:2 | Bb2:4 | A2:2 B2:2 | C3:4 | A2:4) | D2:8 | (F#2:4 | D2:8)', 0); v = parts(ch2, [(48, 60), (55, 67), (62, 74)], start=(50, 57, 65), t0=16)
DY = [(0, .25), (8, .4), (15.5, .55), (16, .5), (28, .66), (35, .6), (36, .8), (48, .95), (55.5, 1.05), (56, 1.1), (62, .95), (68, .62), (72, .45), (76, .22)]
def dy(k, o=0): return [(b, np.clip(q * k + o, .04, 1.1)) for b, q in DY]
after = lambda ns, a, b=99: [n for n in ns if a - .01 <= n.t < b]
def full():
    m = Mix(END, TAIL + 1); D = dy(.95)
    # 1. each bell note is caught and kept
    for i, (b, p) in enumerate(S1):
        nm = ["cb", "vc", "va", "va", "vn2", "vn1", "vn1"][i]; play(m, nm, [Note(b + .6, 16.2 - b - .6, p, None)], tp, [(b, .12), (b + 3, .34), (13, .42), (16, .5)], lev=-29 - (i == 6) * 1, seed=30 + i, swell=0)
        if i in (0, 3, 5): play(m, "vc" if i == 0 else "vibow", [Note(b + .3, 10, p if i else 38, None)], tp, .4, lev=-33, seed=60 + i)
    voices.choir(m, "B", [Note(4.5, 11.6, 50, None)], tp, [(0, "m"), (12, "u")], [(4, .2), (12, .4), (16, .45)], n=4, lev=-33, seed=3); voices.choir(m, "T", [Note(6.5, 9.6, 57, None)], tp, [(0, "m"), (12, "u")], [(6, .2), (12, .4), (16, .5)], n=4, lev=-32, seed=3); voices.choir(m, "A", [Note(12.5, 3.6, 64, None)], tp, [(0, "u")], [(12, .15), (16, .5)], n=5, lev=-31, seed=3)
    # low bed
    cbn = [Note(n.t, n.d, n.m - 12 if n.m >= 40 else n.m, None, n.slur) for n in bass]; play(m, "cb", cbn, tp, D, lev=-22, seed=1); play(m, "vc", bass, tp, D, lev=-23.5, seed=2); play(m, "orgp", after(cbn, 35), tp, dy(.9), lev=-27, seed=3, tr=12); play(m, "tu", after(bass, 35), tp, dy(.9), lev=-25, seed=4); play(m, "tb", after(v[0], 35), tp, dy(.92), lev=-23.5, seed=5)
    for i, nm in enumerate(("va", "vn2", "vn1")): play(m, nm, v[i], tp, dy(.85), lev=-27, seed=10 + i)
    play(m, "bn", v[0], tp, dy(.7), lev=-33, seed=14); play(m, "cl", v[1], tp, dy(.7), lev=-33, seed=15)
    # 2. horns, cellos under
    play(m, "hn", callA, tp, dy(1.05, .08), lev=-20, seed=20); play(m, "hn2", callA, tp, dy(1, .02), lev=-23, seed=21, det=-4); play(m, "vc", celloA, tp, dy(1, .1), lev=-23, seed=22, pan=.3); play(m, "sc", celloA, tp, dy(1, .1), lev=-27, seed=23)
    # 3. everyone
    play(m, "vn1", callB, tp, dy(1.0), lev=-16, seed=24); play(m, "vn2", shift(callB, 0, -12), tp, dy(1.0), lev=-18, seed=25); play(m, "sv", callB, tp, dy(.9), lev=-27, seed=26); play(m, "tp", shift(after(callB, 35, 60), 0, -12), tp, dy(.85), lev=-20.5, seed=27); play(m, "hn", hornB, tp, dy(1.0), lev=-18, seed=28); play(m, "hn2", hornB, tp, dy(.9), lev=-21, seed=29, det=5)
    play(m, "va", hornB, tp, dy(1), lev=-23, seed=31); play(m, "fl", after(callB, 55), tp, dy(.8), lev=-27, seed=32); play(m, "ob", shift(after(callB, 35, 56), 0, -12), tp, dy(.7), lev=-29, seed=33)
    vw = [(16, "o"), (36, "a"), (66, "o"), (70, "u"), (73, "m")]; cd = [(16, .42), (28, .58), (35, .5), (36, .75), (48, .92), (56, 1.08), (62, .9), (68, .6), (73, .35), (76, .18)]
    sop = shift(callB, 0, -12); sopH = P("r:44 (E5:2 D5:2 | G5:4 | A5:4) | (A5:4 | G5:4 | A5:4) r:8", 0)
    voices.choir(m, "S", sop, tp, vw, cd, n=9, lev=-19, seed=1); voices.choir(m, "S", sopH, tp, vw, cd, n=5, lev=-23, seed=9); voices.choir(m, "A", v[2], tp, vw, cd, n=7, lev=-22, seed=1); voices.choir(m, "T", callA + after(v[1], 35), tp, vw, cd, n=7, lev=-20.5, seed=1); voices.choir(m, "B", bass, tp, vw, cd, n=7, lev=-21, seed=1)
    # harp and shimmer
    ap = []; t = 16
    for sym, d in ch2:
        pcs, b, rt = chord(sym); ns = [q for q in range(50, 88) if q % 12 in pcs]
        for i in range(int(d * 2)): ap.append(Note(t + i * .5, 3, ns[(i * 1 + (0 if i < 8 else 0)) % len(ns)], None))
        t += d
    play(m, "harp", ap, tp, dy(.7, .05), lev=-25, seed=40, human=.012); play(m, "vntr", [n for q in parts(ch2[7:16], [(74, 81), (81, 90)], t0=36) for n in q], tp, dy(.75), lev=-26, seed=41)
    # drums: a slow walk, then the sky
    B2 = "vcsl/Membranophones/Struck Membranophones/Bass Drum 2/bassdrum_hit_[mf]*.wav"; GM = "vsco/VSCO 1 Percussion/drums/other/ethnic/giant/mallet/*_f*.wav"
    drum(m, B2, [(16, .3), (24, .35), (28, .4), (32, .45), (36, .8), (40, .7), (44, .8), (46, .7), (48, .9), (52, .9), (56, 1.05), (60, .8), (64, .6), (68, .4)], tp, lev=-13, seed=1); drum(m, GM, [(36, .8), (39, .6), (40, .8), (43, .6), (44, .8), (46, .8), (47, .7), (48, .95), (50, .7), (51, .7), (52, .95), (53, .75), (54, .8), (55, .9), (55.5, .9), (56, 1.1), (60, .8)], tp, lev=-14.5, seed=2, tune=-2)
    tr = [Note(52 + i / 6, .3, 45, .3 + .032 * i) for i in range(24)] + [Note(56, 2, 50, 1.05), Note(36, 1, 50, .75), Note(40, 1, 46, .75), Note(44, 1, 45, .75), Note(46, 1, 47, .8), Note(48, 1, 48, .9), Note(60, 1, 50, .75), Note(64, 1, 50, .5)]; play(m, "timp", tr, tp, .7, lev=-19, seed=3, human=.006)
    cy = "vcsl/Idiophones/Struck Idiophones/Suspended Cymbal 1/"; fb = lambda s: float(np.interp(tp(56) - s, tp.t, tp.b)); fc = lambda b0, s: float(np.interp(tp(b0) - s, tp.t, tp.b))
    drum(m, cy + "susCymb1_cresc_4s.wav", [(fc(16, 2.95), .45), (fc(36, 2.95), .7)], tp, lev=-22, maxs=9); drum(m, cy + "susCymb1_cresc_7.5s.wav", [(fb(7.0), .95)], tp, lev=-19, maxs=12); drum(m, cy + "susCymb1_hit_fff1.wav", [(56, 1.0)], tp, lev=-18, maxs=12); drum(m, cy + "susCymb1_hit_f1.wav", [(36, .8)], tp, lev=-21, maxs=9, pan=.2); drum(m, "vcsl/Idiophones/Struck Idiophones/Gong 1/gong_f.wav", [(56, .9)], tp, lev=-21, maxs=14, pan=.1)
    # the seven bells
    nm = list(bells.BELLS); G = {k: bells.great(k) if k not in ("nobody", "drowned") else bells.bell(bells.BELLS[k]["m"], bells.BELLS[k]["t"], bells.BELLS[k]["seed"], 18, 1, .75, .5, .4, 1.2) for k in nm}; pn = [-.1, -.5, .35, -.3, .55, .15, -.05]; buf = np.zeros((m.n, 2))
    for i, (b, p) in enumerate(S1): add(buf, st(G[nm[i]], pn[i]), float(tp(b)), .55 * [1, .95, .9, .85, .85, .8, .8][i])
    for i, b in enumerate((36, 39, 40, 42, 44, 46, 48)): add(buf, st(G[nm[i]], pn[i]), float(tp(b)), .42)
    for i, b in ((0, 56), (3, 56.02), (5, 56.05), (6, 56.09), (6, 60), (5, 62), (3, 64), (2, 66), (0, 68), (6, 73.5)): add(buf, st(G[nm[i]], pn[i]), float(tp(b)), .5 if b < 57 else (.34 if b < 70 else .26))
    m.put(buf, 0, dict(send=-6), -20 + 22 - lufs(buf) - 20)
    return m.out("valley", -6.5)
def tracks(): return {"bass": bass, "v1": v[0], "v2": v[1], "v3": v[2], "callA": callA, "cello": celloA, "callB": callB, "hornB": hornB, "bells": [Note(b, 2, p) for b, p in S1]}
if __name__ == "__main__":
    if sys.argv[1] == "plot": print("length", END); check(tracks(), "callhome"); score_plot(tracks(), PLOTS + "/callhome_score.png", "Call Home", 76)
    elif sys.argv[1] == "mix": import qa; qa.mixdown("callhome", dict(full=-14), -15.5, .25, ceil=-1.5, eqs=dict(full=[("peak", 1000, -2.5, .6), ("peak", 3200, -4, .7), ("high", 7000, -2.5, .7), ("peak", 95, 1.5, .8)]))
    else: x = full(); x = shape_tail(hp(x, 27), END, TAIL, 5); save("callhome_full", x); print("callhome", len(x) / SR, lufs(x), tpeak(x))
