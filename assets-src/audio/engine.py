"""A small orchestral sampler that performs a written score: legato joins, bow/breath swells, layer blending, round robins,
per-player drift, seat position, and a shared acoustic. Notes are written in a compact text notation (see `P`)."""
from common import *
import bank

# ---- instruments: how each family behaves ----
#        bank keys (soft->loud share one), family, pan, width, dry distance (dB of reverb send), att, rel, brightness range
I = {
 "vn1": dict(b="vn_sus", fam="str", pan=-.45, w=.8, send=-9, att=.09, rel=.16, div=2, vib=5.6, vd=6),
 "vn2": dict(b="vn_sus", fam="str", pan=-.18, w=.8, send=-8, att=.10, rel=.17, div=2, vib=5.4, vd=6),
 "va":  dict(b="va_sus", fam="str", pan=.18, w=.7, send=-8, att=.10, rel=.18, div=2, vib=5.2, vd=5),
 "vc":  dict(b="vc_sus", fam="str", pan=.42, w=.7, send=-10, att=.09, rel=.2, div=2, vib=5.0, vd=5),
 "cb":  dict(b="cb_sus", fam="str", pan=.3, w=.35, send=-13, att=.08, rel=.22, div=1, vib=4.6, vd=3),
 "vntr": dict(b="vn_trem", fam="str", pan=-.3, w=.9, send=-7, att=.15, rel=.25, div=1, vib=0, vd=0),
 "vatr": dict(b="va_trem", fam="str", pan=.2, w=.8, send=-7, att=.15, rel=.25, div=1, vib=0, vd=0),
 "vctr": dict(b="vc_trem", fam="str", pan=.4, w=.7, send=-8, att=.12, rel=.25, div=1, vib=0, vd=0),
 "sv":  dict(b="sv_sus", fam="solo", pan=-.12, w=.3, send=-9, att=.06, rel=.14, div=1, vib=5.7, vd=5),
 "sc":  dict(b="scello", fam="solo", pan=.1, w=.3, send=-9, att=.06, rel=.16, div=1, vib=5.3, vd=14),
 "erhu": dict(b="erhu_st", fam="solo", pan=-.05, w=.3, send=-8, att=.07, rel=.12, div=1, vib=5.4, vd=9),
 "psb": dict(b="psal_bow", fam="solo", pan=.12, w=.4, send=-7, att=.05, rel=.5, div=1, vib=0, vd=0),
 "hn":  dict(b="hn_sus", fam="brass", pan=-.3, w=.5, send=-6, att=.05, rel=.13, div=2, vib=4.8, vd=2),
 "hn2": dict(b="hn_sus", fam="brass", pan=-.1, w=.5, send=-6, att=.06, rel=.13, div=2, vib=4.6, vd=2),
 "tb":  dict(b="tb_sus", fam="brass", pan=.35, w=.4, send=-8, att=.04, rel=.12, div=2, vib=0, vd=0),
 "tu":  dict(b="tu_sus", fam="brass", pan=.25, w=.3, send=-9, att=.05, rel=.14, div=1, vib=0, vd=0),
 "tp":  dict(b="tp_sus", fam="brass", pan=.15, w=.4, send=-8, att=.04, rel=.12, div=2, vib=4.8, vd=2),
 "fl":  dict(b="fl_sus", fam="wind", pan=-.1, w=.3, send=-8, att=.06, rel=.13, div=1, vib=0, vd=0),
 "ob":  dict(b="ob_sus", fam="wind", pan=.05, w=.3, send=-8, att=.05, rel=.11, div=1, vib=0, vd=0),
 "cl":  dict(b="cl_sus", fam="wind", pan=.12, w=.3, send=-8, att=.06, rel=.13, div=1, vib=4.6, vd=3),
 "bn":  dict(b="bn_sus", fam="wind", pan=.16, w=.3, send=-9, att=.05, rel=.12, div=1, vib=4.8, vd=3),
 "brec": dict(b="brec", fam="wind", pan=-.08, w=.3, send=-7, att=.05, rel=.14, div=1, vib=0, vd=0),
 "trec": dict(b="trec", fam="wind", pan=-.08, w=.3, send=-7, att=.05, rel=.12, div=1, vib=0, vd=0),
 "arec": dict(b="arec", fam="wind", pan=-.08, w=.3, send=-7, att=.05, rel=.12, div=1, vib=0, vd=0),
 "wine": dict(b="wine", fam="glass", pan=.0, w=.9, send=-4, att=.5, rel=1.2, div=1, vib=0, vd=0),
 "vibow": dict(b="vibow", fam="glass", pan=.2, w=.8, send=-4, att=.4, rel=1.5, div=1, vib=0, vd=0),
 "organ": dict(b="organ", fam="organ", pan=.0, w=.8, send=-5, att=.12, rel=.3, div=1, vib=0, vd=0),
 "orgp": dict(b="organ_ped", fam="organ", pan=.0, w=.5, send=-8, att=.15, rel=.35, div=1, vib=0, vd=0),
 # struck / plucked
 "vnsp": dict(b="vn_spic", fam="hit", pan=-.42, w=.8, send=-9), "vasp": dict(b="va_spic", fam="hit", pan=.15, w=.7, send=-9), "vcsp": dict(b="vc_spic", fam="hit", pan=.4, w=.6, send=-11), "cbsp": dict(b="cb_spic", fam="hit", pan=.3, w=.3, send=-13),
 "vcpz": dict(b="vc_pizz", fam="hit", pan=.35, w=.6, send=-9), "cbpz": dict(b="cb_pizz", fam="hit", pan=.25, w=.3, send=-11),
 "hnst": dict(b="hn_stac", fam="hit", pan=-.3, w=.5, send=-7), "tbst": dict(b="tb_stac", fam="hit", pan=.35, w=.4, send=-8), "tust": dict(b="tu_stac", fam="hit", pan=.25, w=.3, send=-9),
 "harp": dict(b="harp", fam="ring", pan=-.3, w=.7, send=-9), "fharp": dict(b="fharp", fam="ring", pan=-.2, w=.7, send=-9), "lyre": dict(b="lyre_f", fam="ring", pan=.2, w=.6, send=-9), "lyren": dict(b="lyre_n", fam="ring", pan=.2, w=.6, send=-9),
 "tagf": dict(b="tagel_f", fam="ring", pan=.1, w=.4, send=-11), "tagm": dict(b="tagel_mp", fam="ring", pan=.1, w=.4, send=-10), "tagp": dict(b="tagel_p", fam="ring", pan=.1, w=.4, send=-10),
 "psp": dict(b="psal_pl", fam="ring", pan=.3, w=.6, send=-7), "chimes": dict(b="chimes", fam="ring", pan=.1, w=.8, send=-6), "tub": dict(b="tub", fam="ring", pan=.3, w=.6, send=-6), "glock": dict(b="glock", fam="ring", pan=.35, w=.6, send=-5), "timp": dict(b="timp", fam="hit", pan=.05, w=.5, send=-8),
}

class Note:
    __slots__ = ("t", "d", "m", "v", "slur", "acc", "stac", "v2", "nv")
    def __init__(s, t, d, m, v=None, slur=False, acc=0, stac=False): s.t, s.d, s.m, s.v, s.slur, s.acc, s.stac = t, d, m, v, slur, acc, stac; s.v2 = None

def P(txt, bar=None, start=0., tr=0):
    """'D4:3 F4 | (G4:2 A4) r:1 [D4 A4]:4'  durations in beats, sticky. () = slur into next, > accent, . staccato, ~ tie, [] chord. '|' checks bar lengths."""
    t = start; d = 1.; out = []; slur = False; bt = start; nb = 1; tie = None
    for k in txt.replace("(", " ( ").replace(")", " ) ").replace("|", " | ").replace("[ ", "[").split():
        if k == "(": slur = True; continue
        if k == ")":
            slur = False
            if out: out[-1].slur = False
            continue
        if k == "|":
            if bar and abs((t - bt) - bar) > 1e-6: raise ValueError(f"bar {nb} has {t-bt} beats: ...{txt[:60]}")
            bt = t; nb += 1; continue
        acc = k.count(">"); stac = k.endswith("'"); tied = "~" in k; k = k.replace(">", "").replace("'", "").replace("~", "")
        if ":" in k: k, ds = k.split(":"); d = eval(ds)
        if k.lower() == "r": t += d; tie = None; continue
        ps = k[1:-1].split(",") if k[0] == "[" else [k]
        if tie and len(ps) == len(tie) and [n2m(q) + tr for q in ps] == [n.m for n in tie]:
            for n in tie: n.d += d
            new = tie
        else: new = [Note(t, d, n2m(q) + tr, None, slur, acc, stac) for q in ps]; out += new
        tie = new if tied else None; t += d
    if bar and abs((t - bt) - bar) > 1e-6 and t != bt: raise ValueError(f"last bar {nb} has {t-bt} beats: {txt[-60:]}")
    return out
def shift(ns, beats=0, tr=0):
    o = []
    for n in ns: q = Note(n.t + beats, n.d, n.m + tr, n.v, n.slur, n.acc, n.stac); q.v2 = n.v2; o.append(q)
    return o

class Tempo:
    """beats -> seconds, with optional rubato map [(beat, bpm)...] (linear between points)"""
    def __init__(s, bpm, pts=None, total=None):
        s.bpm = bpm; N = 4000
        if pts:
            b = np.linspace(0, pts[-1][0] + 64, N); q = np.interp(b, [p[0] for p in pts], [p[1] for p in pts]); dt = np.diff(b) * 60 / ((q[1:] + q[:-1]) / 2); s.b = b; s.t = np.concatenate([[0], np.cumsum(dt)])
        else: s.b = np.array([-64., 4096.]); s.t = s.b * 60 / bpm
    def __call__(s, b): return np.interp(b, s.b, s.t)
def lilt(tp, amt, bar, total):
    """loop-safe micro-rubato: breathes inside each phrase of `bar` beats but every phrase boundary stays exact"""
    b = np.linspace(0, total, 4001); t = b * 60 / tp.bpm + amt * np.sin(2 * np.pi * b / bar) * -1; q = Tempo(tp.bpm); q.b = np.concatenate([[-64], b, [total + 64]]); q.t = np.concatenate([[-64 * 60 / tp.bpm], t, [(total + 64) * 60 / tp.bpm]]); return q

def dynf(pts):
    if np.isscalar(pts): return lambda b: np.full(np.shape(b), float(pts)) if np.ndim(b) else float(pts)
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; return lambda b: np.interp(b, xs, ys)

def _pick(b, m, v, r, avoid=None, alt=0):
    s = [q for q in b if q["midi"] is not None]; ls = sorted({q["layer"] for q in s}); L = min(ls, key=lambda l: abs(l - v)) if ls else None
    c = [q for q in s if q["layer"] == L]; c.sort(key=lambda q: abs(q["midi"] - m) + (.6 if q["midi"] < m - 4 else 0)); near = [q for q in c if abs(q["midi"] - m) <= abs(c[0]["midi"] - m) + .75]
    if len(near) > 1:
        n2 = [q for q in near if q["name"] != avoid]; return n2[r.integers(len(n2))]
    if alt and len(c) > alt and abs(c[alt]["midi"] - m) < 4.2: return c[alt]
    return c[0]

_ext = {}
def _sustain(q, need):
    """extend a sustained sample by overlapped re-entry at well-correlated points, so long notes never show a loop"""
    x = q["x"]; key = (q["name"], id(x)); a = int(min(.9 * SR, q["end"] * .3)); e = int(q["end"] - .12 * SR)
    if need <= e or e - a < int(.5 * SR): return x[: max(e, int(need))] if need <= e else x
    if key in _ext and len(_ext[key]) >= need: return _ext[key]
    xf = int(min(.45 * SR, (e - a) * .3)); y = [x[:e]]; tot = e; r = rng(len(x)); M = mono(x)
    tail = x[e - xf: e]
    while tot < need + SR:
        lo, hi = a, max(a + 1, a + int((e - a) * .45)); best = None; ref = M[e - xf: e][::4]
        for s in r.integers(lo, hi, 40):
            w = M[s: s + xf][::4]; c = float((w * ref).sum() / (np.linalg.norm(w) * np.linalg.norm(ref) + 1e-9))
            if best is None or c > best[0]: best = (c, s)
        c, s = best; u = np.linspace(0, 1, xf)[:, None]; c = max(0, min(.95, c)); fo, fi = np.cos(u * np.pi / 2), np.sin(u * np.pi / 2); nn = np.sqrt(fo ** 2 + fi ** 2 + 2 * c * fo * fi)
        y[-1] = y[-1][:-xf]; y.append((tail * fo + x[s: s + xf] * fi) / nn); y.append(x[s + xf: e]); tot += (e - s) - xf
    z = np.concatenate(y); _ext[key] = z; return z

def lv2amp(v): return 10 ** ((-22 + 22 * np.clip(v, 0, 1.15)) / 20)         # 0..1 dynamic -> amplitude
REF = -20.

def sus_note(b, m, dur, v, inst, r, leg_in=False, leg_out=False, prev=None, vcurve=None, alt=0, det=0., last=None):
    """one sustained note; vcurve: array of dynamic values over the note (len n) or None"""
    fam = inst["fam"]; vp = float(np.max(vcurve)) if vcurve is not None else v; q = _pick(b, m, vp, r, last, alt); att = inst["att"]; rel = inst["rel"]
    if leg_in: att = max(.045, att * .75)
    ov = .05 if leg_out else 0.; n = int((dur + ov + rel * 3) * SR); ratio = 2 ** ((m + det / 100 - q["midi"]) / 12)
    t = np.arange(n) / SR; cents = np.zeros(n)
    if inst.get("vd"):                                                         # added living vibrato on top of what the player did
        on = np.clip((t - .25) / .5, 0, 1); rate = inst["vib"] * (1 + .06 * wander(n, r, 1.2, -1, 1)); cents += inst["vd"] * on * (.6 + .8 * wander(n, r, .8)) * np.sin(2 * np.pi * np.cumsum(rate) / SR + r.random() * 6.28)
    cents += wander(n, r, 1.5, -3, 3) + r.normal(0, 1.8)
    if leg_in and prev is not None and fam in ("str", "solo", "vox"):
        iv = np.clip(prev - m, -7, 7) * 100; g = .055 if fam == "str" else .075; cents += iv * (.55 if fam == "str" else .8) * np.exp(-(t / g) ** 1.5)
    elif not leg_in and fam in ("brass", "wind"): cents += -14 * np.exp(-t / .035)
    rate = ratio * 2 ** (cents / 1200); s0 = int((.16 if fam in ("str",) else .11) * SR) if leg_in else 0
    pos = 8 + s0 + np.cumsum(rate) - rate[0]; src = _sustain(q, int(pos[-1]) + 64); src = np.pad(src, ((8, 40), (0, 0)))
    if ratio > 1.12: src = lp(src, SR * .46 / ratio, 2).astype(np.float32)
    y = interp(src, pos).astype(float)
    vc = np.full(n, v) if vcurve is None else np.interp(np.arange(n), np.linspace(0, max(1, (dur) * SR), len(vcurve)), vcurve)
    g = lv2amp(vc) * db(REF - q["lv"])
    # brightness follows dynamic: relative to the recorded layer's own loudness
    tilt = np.clip((vc - q["layer"]) * 16, -13, 5); split = 1300 if m < 60 else 2200; lo = lp(y, split, 1); y = lo + (y - lo) * db(tilt)[:, None]
    e = np.minimum(1, t / att); e = np.sin(e * np.pi / 2) ** (1.0 if not leg_in else 1.0); k = int((dur + ov) * SR); 
    if k < n: e[k:] *= np.exp(-(t[k:] - t[k]) / (rel * .42)) if not leg_out else np.cos(np.clip((t[k:] - t[k]) / (rel * .8), 0, 1) * np.pi / 2)
    y *= (e * g)[:, None]; y[-200:] *= np.linspace(1, 0, 200)[:, None]
    return y, q["name"]

def hit_note(b, m, dur, v, inst, r, last=None, det=0., ringk=1.):
    q = _pick(b, m, v, r, last); x = q["x"]; ratio = 2 ** ((m + det / 100 + r.normal(0, .03) - q["midi"]) / 12)
    ml = len(x) if inst["fam"] == "ring" else int(min(len(x), 2.2 * SR)); n = int(ml / ratio) - 40
    if inst["fam"] == "ring" and dur is not None: n = min(n, int((dur * ringk + .35) * SR))
    src = np.pad(x[:ml], ((8, 40), (0, 0))); 
    if ratio > 1.12: src = lp(src, SR * .46 / ratio, 2).astype(np.float32)
    y = interp(src, 8 + np.arange(max(400, n)) * ratio).astype(float)
    g = lv2amp(v) * db(REF - q["lv"]); tilt = np.clip((v - q["layer"]) * 18, -14, 5); lo = lp(y, 1500, 1); y = (lo + (y - lo) * db(tilt)) * g
    if inst["fam"] == "ring" and dur is not None: y = fade(y, .0006, min(.33, len(y) / SR * .5))
    else: y = fade(y, .0006, .05)
    return y, q["name"]

def place(x, inst, pan=None):
    """narrow the sample's own stereo image and seat it on the stage"""
    p = inst["pan"] if pan is None else pan; w = inst["w"]; M = (x[:, 0] + x[:, 1]) * .5; S = (x[:, 0] - x[:, 1]) * .5 * w; a = (p + 1) * np.pi / 4
    return np.stack([M * np.cos(a) * 1.414 + S, M * np.sin(a) * 1.414 - S], 1)

class Mix:
    """dry bus + reverb send bus for one stem"""
    def __init__(s, secs, tail=8.): s.n = int((secs + tail) * SR); s.dry = np.zeros((s.n, 2)); s.send = np.zeros((s.n, 2)); s.log = {}
    def put(s, x, t, inst, g=0., send=None):
        k = db(g); add(s.dry, x, t, k); add(s.send, x, t, k * db(inst["send"] if send is None else send))
    def out(s, ir="hall", wd=-7., hpf=150, lpf=8500): 
        w = reverb(s.send, ir, hpf, lpf)[: s.n]; w *= db(wd - (lufs(w) - lufs(s.dry))); return s.dry + w

def play(mix, name, notes, tp, dyn=.6, gain=0., seed=1, human=.012, swell=.12, send=None, pan=None, det=0., t0=0., div=None, late=0., tr=0, ringk=1., strum=0., lev=None, post=None):
    """perform a list of notes. dyn: scalar or [(beat, 0..1)] ; swell: extra rise/fall inside long notes"""
    inst = I[name]; b = bank.get(inst["b"]); r = rng(seed * 7919 + sum(map(ord, name))); D = dynf(dyn); fam = inst["fam"]; ns = sorted(notes, key=lambda n: (n.t, n.m)); nd = div or inst.get("div", 1)
    buf = np.zeros((mix.n, 2)); last = None
    for dv in range(nd):
        prev = None; drift = 0.
        for i, n in enumerate(ns):
            drift = .7 * drift + r.normal(0, human * .7); t = float(tp(n.t)) + t0 + late; dur = float(tp(n.t + n.d)) + t0 + late - t; j = drift + r.normal(0, human * .5); m = n.m + tr
            if strum:
                same = [q for q in ns if abs(q.t - n.t) < 1e-6]; j += strum * same.index(n)
            v0 = float(D(n.t)) if n.v is None else n.v; v0 += .10 * n.acc
            if fam in ("hit", "ring"):
                y, last = hit_note(b, m, None if fam == "hit" else max(dur, .25), np.clip(v0 + r.normal(0, .03), .02, 1.1), inst, r, last, det, ringk); add(buf, y, t + j, 1.0); continue
            leg_in = prev is not None and prev.slur and abs(prev.t + prev.d - n.t) < 1e-3; leg_out = n.slur
            if n.stac: dur *= .55
            k = max(4, int(dur * 40)); bb = np.linspace(n.t, n.t + n.d, k); vc = D(bb) if n.v is None else np.full(k, v0); vc = np.array(vc, float) + .10 * n.acc * np.exp(-np.arange(k) / 40 / .25)
            u = np.linspace(0, 1, k); L = min(1, dur / 1.6); vc = vc + swell * L * (np.sin(np.pi * np.clip(u * 1.0, 0, 1)) - .55)
            y, last = sus_note(b, m, dur if not leg_out else dur, v0, inst, r, leg_in, leg_out, prev.m + tr if prev else None, np.clip(vc, .01, 1.12), alt=dv, det=det + (dv * 5 - (nd - 1) * 2.5), last=last)
            add(buf, y, t + j - (.03 if leg_in else 0) + dv * .011, 1 / nd ** .5); prev = n
    x = place(buf, inst, pan)
    if post is not None: x = post(x)
    if lev is not None: gain = lev - lufs(x)
    mix.put(x, 0, inst, gain, send); mix.log[name + f"@{seed}"] = todb(np.sqrt((x ** 2).mean())) + gain
    return x

# ---- harmony: voice-led inner parts from chord symbols ----
QUAL = {"":(0,4,7), "m":(0,3,7), "m7":(0,3,7,10), "7":(0,4,7,10), "maj7":(0,4,7,11), "sus4":(0,5,7), "sus2":(0,2,7), "add9":(0,2,4,7), "madd9":(0,2,3,7), "5":(0,7), "m9":(0,2,3,7,10), "maj9":(0,2,4,7,11), "6":(0,4,7,9), "m6":(0,3,7,9), "maj7#11":(0,4,6,7,11), "7sus4":(0,5,7,10), "dim":(0,3,6), "add4":(0,4,5,7), "msus":(0,2,7), "add11":(0,3,5,7)}
def chord(s):
    b = s.split("/"); c = b[0]; k = 2 if len(c) > 1 and c[1] in "#b" else 1; rt = n2m(c[:k] + "0") % 12; pcs = [(rt + q) % 12 for q in QUAL[c[k:]]]; return pcs, (n2m(b[1] + "0") % 12 if len(b) > 1 else rt), rt
def voice(chords, ranges, start=None, avoid_top=None):
    """chords: [(sym, beats)]; ranges: [(lo,hi)] low->high. DP over voicings: small steps, no parallel fifths/octaves, all chord tones covered, spacing sensible."""
    from itertools import product
    prev = {None: (0., [])}; nv = len(ranges)
    for sym, _ in chords:
        pcs, bass, rt = chord(sym); cand = []
        opts = [[m for m in range(lo, hi + 1) if m % 12 in pcs] for lo, hi in ranges]
        for v in product(*opts):
            if any(v[i + 1] - v[i] < 1 or v[i + 1] - v[i] > 14 for i in range(nv - 1)): continue
            have = {m % 12 for m in v} | {bass}; need = set(pcs) - {(rt + 7) % 12}; c = 6. * len(need - have) + 1.5 * (((rt + 7) % 12) not in have)
            third = [p for p in pcs if (p - rt) % 12 in (3, 4)]
            if third and sum(m % 12 == third[0] for m in v) > 1: c += 2.5
            c += sum(4.5 for i in range(nv) for j in range(i + 1, nv) if (v[j] - v[i]) % 12 == 1 and v[j] - v[i] > 2) + sum(2. for i in range(nv - 1) if v[i + 1] - v[i] <= 1) + sum(1.2 for i in range(nv - 1) if v[i] < 50 and v[i + 1] - v[i] < 5); cand.append((v, c))
        cur = {}
        for v, c in cand:
            best = None
            for pv, (pc, path) in prev.items():
                k = pc + c
                if pv is not None:
                    k += sum(.35 * abs(a - b) + (.9 if abs(a - b) > 4 else 0) + (2 if abs(a - b) > 7 else 0) for a, b in zip(v, pv))
                    for i in range(nv):
                        for j in range(i + 1, nv):
                            if v[i] != pv[i] and (v[j] - v[i]) % 12 in (0, 7) and (v[j] - v[i]) == (pv[j] - pv[i]): k += 3.
                elif start: k += sum(.3 * abs(a - b) for a, b in zip(v, start))
                if best is None or k < best[0]: best = (k, path)
            cur[v] = (best[0], best[1] + [v])
        top = sorted(cur.items(), key=lambda q: q[1][0])[:140]; prev = dict(top)
    path = min(prev.values(), key=lambda q: q[0])[1]; return path
def parts(chords, ranges, start=None, tie=True, slur=True, t0=0.):
    """-> list of note lists, one per voice, repeated tones tied"""
    v = voice(chords, ranges, start); out = [[] for _ in ranges]; t = t0
    for (sym, d), q in zip(chords, v):
        for i, m in enumerate(q):
            if tie and out[i] and out[i][-1].m == m and abs(out[i][-1].t + out[i][-1].d - t) < 1e-6 and out[i][-1].d < 12: out[i][-1].d += d
            else: out[i].append(Note(t, d, m, None, slur))
        t += d
    return out
def bassline(chords, lo=36, t0=0., slur=True):
    out = []; t = t0; p = None
    for sym, d in chords:
        pc = chord(sym)[1]; c = [m for m in range(lo - 1, lo + 14) if m % 12 == pc]; m = min(c, key=lambda q: abs(q - p)) if p is not None else c[0]
        if out and out[-1].m == m: out[-1].d += d
        else: out.append(Note(t, d, m, None, slur))
        p = m; t += d
    return out

# ---- unpitched percussion ----
import glob
_pc = {}
def perc(pattern):
    if pattern not in _pc:
        fs = sorted(glob.glob(SRC + "/" + pattern, recursive=True)); L = []
        for f in fs:
            x = load(f); x = x - x.mean(0); o = bank.onset(x, .1); x = x[o:].astype(float); L.append((os.path.basename(f), x / db(momentary_max(x[: SR]) - REF)))
        if not L: raise ValueError("no samples " + pattern)
        _pc[pattern] = L
    return _pc[pattern]
def drum(mix, pattern, hits, tp, gain=0., pan=0., w=.6, send=-9, seed=1, human=.006, tune=0., tilt=0, lpf=None, maxs=4., lev=None):
    """hits: [(beat, vel 0..1)]"""
    L = perc(pattern); r = rng(seed); last = -1; inst = dict(pan=pan, w=w, send=send); buf = np.zeros((mix.n, 2))
    for b, v in hits:
        i = int(r.integers(len(L))); i = (i + 1) % len(L) if i == last and len(L) > 1 else i; last = i; x = L[i][1][: int(maxs * SR)]
        if tune or True: x = pitch(x.astype(np.float32), tune + r.normal(0, .12)).astype(float)
        c = 700 + 7000 * v; lo = lp(x, 900, 1); x = lo + (x - lo) * db(np.clip((v - .75) * 14, -12, 3)); add(buf, fade(x, 0, .1), float(tp(b)) + r.normal(0, human), lv2amp(np.clip(v + r.normal(0, .03), .03, 1.1)))
    if lpf: buf = lp(buf, lpf)
    x = place(buf, inst)
    if lev is not None: gain = lev - momentary_max(x)
    mix.put(x, 0, inst, gain); return x

def score_plot(tracks, path, title, beats, bar=4):
    """piano-roll of the written score, for checking the voice-leading by eye"""
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(17, 7)); cm = plt.get_cmap("tab20")
    for i, (k, ns) in enumerate(tracks.items()):
        for n in ns: ax.plot([n.t, n.t + n.d * .96], [n.m, n.m], lw=3.2, color=cm(i % 20), solid_capstyle="butt")
        ax.plot([], [], lw=3, color=cm(i % 20), label=k)
    for b in np.arange(0, beats + .1, bar): ax.axvline(b, lw=.3 if (b / bar) % 4 else 1, c="k", alpha=.4)
    ax.set_yticks([m for m in range(28, 100) if m % 12 in (2, 9)]); ax.set_yticklabels([("D" if m % 12 == 2 else "A") + str(m // 12 - 1) for m in range(28, 100) if m % 12 in (2, 9)]); ax.grid(axis="y", alpha=.3); ax.legend(ncol=8, fontsize=7, loc="upper center"); ax.set_title(title); fig.tight_layout(); fig.savefig(path, dpi=65); plt.close(fig)
def check(tracks, title=""):
    """report strong-beat clashes (minor 2nd / minor 9th held against melody) and range problems"""
    al = [(n.t, n.t + n.d, n.m, k) for k, ns in tracks.items() for n in ns]; bad = {}
    for i in range(len(al)):
        for j in range(i + 1, len(al)):
            a, b = al[i], al[j]; ov = min(a[1], b[1]) - max(a[0], b[0])
            if ov >= 1 and abs(a[2] - b[2]) % 12 == 1 and abs(a[2] - b[2]) < 26: bad[(round(max(a[0], b[0]), 2), min(a[2], b[2]), max(a[2], b[2]))] = (a[3], b[3], round(ov, 2))
    print(title, "semitone rubs held >=1 beat:", len(bad)); [print("   ", k, v) for k, v in sorted(bad.items())[:14]]
