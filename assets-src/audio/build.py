"""Masters -> shippable .m4a + manifest.json. Usage: build.py <key prefix>... | all | manifest
Looping: every loop file is rendered so that the stretch [loopStart, loopEnd] is exactly periodic. The browser's own AudioBufferSourceNode.loop does the rest:
no timers, no second voice, and encoder padding at the ends of an AAC file cannot be heard because it lies outside the loop. All lengths are multiples of 10 ms (whole samples at 32, 44.1 and 48 kHz)."""
from sfxlib import *
import importlib, warnings
MODS = ["sfx_dragon", "sfx_flight", "sfx_world", "sfx_life", "sfx_people", "sfx_combat", "sfx_magic"]
R2 = lambda v: round(v, 2)
# key: (render file, group, stem, bpm, beats per bar, bars, true loop length, tail, kbps, load, decodeRate, note)
def M(f, g, stem, bpm, bpb, bars, L, tail, kb, load_, rate, note, **k): return dict(f=f, group=g, stem=stem, bpm=bpm, beatsPerBar=bpb, bars=bars, L=L, tail=tail, kb=kb, load=load_, rate=rate, note=note, **k)
FL_ = 32 * 4 * 60 / 118; DA = 20 * 4 * 60 / 66; NI = 16 * 4 * 60 / 54; CO = 32 * 3.5 * 60 / 146; VI = 40 * 3 * 60 / 116; BA = 36 * 3 * 60 / 100
MUSIC = {
 "music_flight_base": M("flight_base_mx", "flight", "base", 118, 4, 32, FL_, 6.5, 88, "core", 32000, "strings, low choir, pads. Always on while airborne; alone it is a held breath"),
 "music_flight_rhythm": M("flight_rhythm_mx", "flight", "rhythm", 118, 4, 32, FL_, 6.5, 104, "core", 32000, "frame drums, tagelharpa, spiccato. Fade in with airspeed 35 -> 70 m/s"),
 "music_flight_melody": M("flight_melody_mx", "flight", "melody", 118, 4, 32, FL_, 6.5, 112, "core", 32000, "horns, solo strings, choir. Fade in after ~8 s of committed flying, or on a dive that pulls out"),
 "music_flight_high": M("flight_high_mx", "flight", "high", 118, 4, 32, FL_, 6.5, 80, "core", 32000, "soprano line, bells and high strings. Skimming, above the cloud, top speed. This is the goosebumps layer; keep it rare"),
 "music_day_base": M("day_base_mx", "day", "base", 66, 4, 20, DA, 6.5, 88, "area", 32000, "wandering by day: strings, harp, low winds"),
 "music_day_lead": M("day_lead_mx", "day", "lead", 66, 4, 20, DA, 6.5, 88, "area", 32000, "recorder and fiddle. Leave it out for whole passes at a time; bring it in on a view"),
 "music_night_base": M("night_base_mx", "night", "base", 54, 4, 16, NI, 7.0, 80, "area", 32000, "night: glass, low strings, breath"),
 "music_night_lead": M("night_lead_mx", "night", "lead", 54, 4, 16, NI, 7.0, 88, "area", 32000, "night: solo cello and far voice"),
 "music_hush": M("hush_full_mx", "hush", "full", None, None, None, 48.0, 8.0, 64, "area", 24000, "the Hush rising: no pulse, no key; cross-fade the night score out under it"),
 "music_combat_base": M("combat_base_mx", "combat", "base", 146, 3.5, 32, CO, 5.0, 88, "area", 32000, "7/8 (quarter = 146). In as soon as something hunts you"),
 "music_combat_intense": M("combat_intense_mx", "combat", "intense", 146, 3.5, 32, CO, 5.0, 104, "area", 32000, "low brass, choir shouts, full drums. Fade in when blows land"),
 "music_village": M("village_full_mx", "village", "full", 116, 3, 40, VI, 4.0, 92, "area", 32000, "Tolven by day: a hearth dance"),
 "music_lowlantern": M("lowlantern_full_mx", "lowlantern", "full", 72, 3, 24, 60.0, 6.0, 80, "area", 32000, "Lowlantern at evening: a lullaby"),
 "music_bard": M("bard_accomp_mx", "bard", "accomp", 100, 3, 36, BA, 4.5, 88, "area", 32000, "the bard's lyre, fiddle and drum; loops without the voice as tavern music"),
 "music_bard_voice": M("bard_vox_mx", "bard", "voice", 100, 3, 36, BA, 4.5, 64, "area", 32000, "solo voice, invented syllables, 8 lines. Start on the same clock time as music_bard. lineTimes = seconds at which each line starts", mono=True, lineTimes=[6.6, 13.8, 21.0, 28.2, 35.4, 42.6, 49.8, 57.0], lineEnds=[13.8, 20.4, 28.2, 34.8, 42.6, 49.2, 57.0, 63.6]),
 "music_callhome": M("callhome_full_mx", "callhome", "full", None, None, None, None, 0, 116, "lazy", 44100, "all seven bells: the whole melody, once. Not looped. Silence every other music and most ambience first"),
}
ST = dict(discovery="a new place on the map", bond="the bond deepens", name_learned="a piece of your dragon's name", bell_restored="one bell back", true_name="somebody's true name; play it under silence", danger="something is near", death="somebody dies", nightfall="dusk turns", dawn="first light")
for k, n in ST.items(): MUSIC["sting_" + k] = M(f"sting_{k}_mx", "sting", k, None, None, None, None, 0, 88, "core" if k in ("discovery", "bond", "danger", "true_name", "death") else "area", 32000, n)
BEL = dict(grandmother=("D3", "Tolven"), drowned=("F3", "the Drowned Spire, heard through water"), highwarden=("G3", "Hallowtooth"), ashtongue=("A3", "Ashgrave"), wandering=("C4", "the Walker's neck"), blue=("D4", "the Blue Stair"), nobody=("E4", "the Rind; swells in from nothing, strike about 2.4 s after start"))
def buses(k): return "music" if k.startswith(("music_", "sting_")) else "ui" if k.startswith("ui_") else "voice" if k.startswith("voice_") else "ambience" if k.startswith(("weather_", "amb_", "flight_wind", "flight_cloud", "flight_skim", "people_m", "unsaid_whisper")) else "fx"
def rd(path): i = so.info(path).channels; x = load(path).astype(float); return mono(x) if i == 1 else x
def native_loop(x, L, tail):
    """x = one pass plus ring-out -> file whose [tail, tail+L] is periodic; the first `tail` seconds are a clean cold start"""
    Lr, tr = R2(L), math.ceil(tail * 100) / 100
    if abs(Lr - L) > 1e-6: x = interp(x, np.arange(int(len(x) * Lr / L)) * L / Lr) if x.ndim == 1 else np.stack([interp(x[:, c].astype(np.float64), np.arange(int(len(x) * Lr / L)) * L / Lr) for c in range(2)], 1)
    n, t = int(round(Lr * SR)), int(round(tr * SR)); e = int(.4 * SR); y = np.zeros((n + t + e,) + x.shape[1:]); k = min(len(x), n + t); y[:k] += x[:k]; m = min(len(x), t + e); y[n: n + m] += x[:m]; return y, tr, tr + Lr, Lr
def sfx_loop(x, L, ov):
    n = int(round(L * SR)); p = x[:n].copy(); r = x[n:]; p[: len(r)] += r; a, b = int(.1 * SR), int(.4 * SR); y = np.concatenate([p[-a:], p, p[:b]]); return fade(y, .004, .004), .1, .1 + L, L
def encode(x, path, kb):
    ch = 1 if x.ndim == 1 else 2; r = rng(1); x = np.clip(x + (r.random(x.shape) - r.random(x.shape)) / 32768 * .5, -1, 1)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", str(ch), "-i", "-", "-c:a", "aac", "-aac_coder", "twoloop", "-b:a", f"{kb}k", "-movflags", "+faststart", "-map_metadata", "-1", "-fflags", "+bitexact", "-flags:a", "+bitexact", path], input=np.asarray(x, np.float32).tobytes(), check=True)
def decode(path, ch): p = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ar", str(SR), "-ac", str(ch), "-"], capture_output=True, check=True); y = np.frombuffer(p.stdout, np.float32).astype(float); return y if ch == 1 else y.reshape(-1, 2)
def seam(y, a, b):
    """how unlike its surroundings is the wrap? jump at the join vs the 99.9th percentile of ordinary sample steps, and level just before vs just after"""
    i, j = int(round(a * SR)), int(round(b * SR)); m = mono(y); z = np.concatenate([m[j - 4410: j], m[i: i + 4410]]); hf = np.abs(hp(z, 6000)); s = hf[4410 - 40: 4410 + 40].max() / (np.percentile(np.abs(hp(m[i:j], 6000)), 99.9) + 1e-9); rm = lambda q: 10 * np.log10((q ** 2).mean() + 1e-12); st_ = abs(m[i] - m[j - 1]) / (np.percentile(np.abs(np.diff(m[i:j])), 99.9) + 1e-9); return round(float(min(s, max(st_, s * .5))), 2), round(rm(z[:4410]) - rm(z[4410:]), 1)
def best_wrap(z, m):
    """the loop window may start anywhere in the periodic margin: pick the 10 ms step where the decoded AAC wraps most smoothly (codec noise differs at the two ends)"""
    b = None; L = m["loopLen"]
    for k in range(0, 34):
        a = round(m["loopStart"] + k * .01, 2); i, j = int(round(a * SR)), int(round((a + L) * SR))
        if j + 3 >= len(z) - 300: break
        e = np.abs(z[i - 1: i + 2] - z[j - 1: j + 2]).max()
        if b is None or e < b[0]: b = (e, a)
    m["loopStart"] = b[1]; m["loopEnd"] = round(b[1] + L, 2); return b[0]
def check(key, y, m, src):
    a = np.abs(mono(y)); pk = a.max(); fl = []
    if not np.isfinite(y).all(): fl.append("NAN")
    if tpeak(y) > -.9: fl.append(f"PEAK {tpeak(y):.2f}")
    if a[:12].max() > .04 * pk + .002 and "loopStart" not in m: fl.append("START-CLICK")
    if a[-12:].max() > .04 * pk + .002 and "loopStart" not in m: fl.append("END-CLICK")
    if abs(np.mean(y)) > (.001 if len(y) > SR else .004): fl.append("DC")
    if abs(len(y) - len(src)) > 3000: fl.append(f"LEN {len(y)-len(src)}")
    n = int(.05 * SR); e = np.array([a[i: i + n].max() for i in range(0, max(1, len(a) - n), n)]); q = e < .0006; run = mx = 0
    for v in q: run = run + 1 if v else 0; mx = max(mx, run)
    if mx * .05 > 1.2: fl.append(f"SILENCE {mx*.05:.1f}s")
    if "loopStart" in m:
        s, d = seam(y, m["loopStart"], m["loopEnd"]); m["_seam"] = s
        if s > 1.6: fl.append(f"SEAM {s}")
        if abs(d) > 6 and not key.startswith(("music", "dragon_breath", "flight_tack")): fl.append(f"SEAM-LEVEL {d}")
    c = np.corrcoef(y[:, 0], y[:, 1])[0, 1] if y.ndim == 2 else 1
    if c < -.05: fl.append(f"PHASE {c:.2f}")
    return fl
def load_man():
    p = OUT + "/manifest.json"; return json.load(open(p)) if os.path.exists(p) else dict(files={})
def write(man):
    F = {k: man["files"][k] for k in sorted(man["files"]) if os.path.exists(f"{OUT}/{man['files'][k]['file']}")}; sets = {}
    for k in F:
        b, _, t = k.rpartition("_")
        if t.isdigit(): sets.setdefault(b, []).append(k)
    dec = lambda sel, rate=None: round(sum(v["dur"] * v["ch"] * 4 * (rate or v["decodeRate"]) for v in F.values() if v["load"] in sel) / 1e6, 1)
    g = {}
    for k, v in F.items(): g.setdefault(v["group"], 0); g[v["group"]] += v["bytes"]
    out = dict(version=2, note="Loops: src.loop=true; src.loopStart; src.loopEnd (seconds). Start all stems of a group at the same time. gainDb is the suggested trim; levels are already balanced against each other at 0.", totals=dict(files=len(F), bytes=sum(v["bytes"] for v in F.values()), bytesByLoad={l: sum(v["bytes"] for v in F.values() if v["load"] == l) for l in ("core", "area", "lazy")}, decodedMB_allAt48k=dec(("core", "area", "lazy"), 48000), decodedMB_allAtDecodeRate=dec(("core", "area", "lazy")), decodedMB_coreAtDecodeRate=dec(("core",)), bytesByGroup=g), sets=sets, files=F)
    s = json.dumps(out, indent=1, ensure_ascii=False); import re; s = re.sub(r'\n   +"', ' "', s); s = re.sub(r'\n  +\}', ' }', s); s = re.sub(r'\[\s+([^\[\]]*?)\s+\]', lambda m: "[" + re.sub(r"\s+", " ", m.group(1)) + "]", s); json.loads(s); open(OUT + "/manifest.json", "w").write(s); return out
CORE = ("dragon_", "flight_", "water_", "foot_", "ui_", "bell_hand", "sword_", "hit_", "magic_ember", "magic_hark", "magic_toll", "player_", "dodge_")
def pick_rate(z, m):
    """lowest decode rate that loses nothing worth hearing. Bass and rhythm stems, which always sit under brighter ones, may lose a little more"""
    if m["decodeRate"] == 44100: return
    f, P = sg.welch(mono(z), SR, nperseg=4096); th = -46 if m["bus"] == "music" and m.get("stem") in ("base", "rhythm", "accomp") else -48 if m["bus"] == "music" else -52
    q = [r_ for r_ in (16000, 24000) if 10 * np.log10(P[f > r_ * .46].sum() / P.sum() + 1e-15) < th and not (r_ == 16000 and m["bus"] == "music")]; m["decodeRate"] = min(q) if q else 32000
def one(k, man):
    if k in MUSIC:
        q = MUSIC[k]; x = load(f"{REND}/{q['f']}.wav").astype(float); x = mono(x) if q.get("mono") else x; m = dict(file=k + ".m4a", kind="music" if k.startswith("music") else "sting", bus="music", group=q["group"], stem=q["stem"], load=q["load"], decodeRate=q["rate"], notes=q["note"])
        if q["L"]:
            y, a, b, L = native_loop(x, q["L"], q["tail"]); m.update(loopStart=round(a, 2), loopEnd=round(b, 2), loopLen=L)
            if q["bpm"]: m.update(bpm=q["bpm"], beatsPerBar=q["beatsPerBar"], bars=q["bars"])
        else: y = fade(x, .004, .3)
        for z in ("lineTimes", "lineEnds"):
            if z in q: m[z] = q[z]
        kb = q["kb"]
    elif k.startswith("bell_") and k[5:] in BEL:
        n = k[5:]; x = rd(f"{REND}/bell_{n}.wav"); d = 13.5 if n not in ("grandmother", "nobody") else 15.; x = x[: int(d * SR)]; x = fade(x, 0, 5.); x = x[: np.where(np.abs(x) > np.abs(x).max() * .0012)[0][-1] + 2000]; x = fade(x, 0, .5); y = x * db(-17 - momentary_max(x)); y = limiter(y, -1.6); m = dict(file=k + ".m4a", kind="oneshot", bus="fx", group="bells", load="area", decodeRate=32000, note=BEL[n][0], notes=f"{BEL[n][0]}, {BEL[n][1]}"); kb = 76
    else:
        q = REG[k]; x = rd(f"{REND}/sfx_{k}.wav"); m = dict(file=k + ".m4a", kind="loop" if q["loop"] else "oneshot", bus=buses(k), group=q["group"], load=q.get("load") or ("core" if k.startswith(CORE) else "area"), decodeRate=32000, notes=q["note"])
        if q["loop"]: y, a, b, L = sfx_loop(x, *q["loop"]); m.update(loopStart=a, loopEnd=R2(b), loopLen=L)
        else: y = x
        kb = q["br"] or ((104 if len(y) < 1.3 * SR and q["group"] == "combat" else 64) if y.ndim == 1 else 88)
    p = f"{OUT}/{m['file']}"; encode(y, p, kb); z = decode(p, 1 if y.ndim == 1 else 2)
    for _ in range(5):                                                                                                      # AAC overshoots: re-encode until the decoded true peak is safe
        if tpeak(z) <= -1.0: break
        y = limiter(y, min(-1.3, tpeak(y) - (tpeak(z) + 1.3))); encode(y, p, kb); z = decode(p, 1 if y.ndim == 1 else 2)
    if "loopStart" in m: best_wrap(z, m)
    pick_rate(z, m)
    fl = check(k, z, m, y); iv = lufs(z) if m["kind"] in ("music", "loop") else momentary_max(z)
    m.update(dur=round(len(z) / SR, 3), ch=1 if y.ndim == 1 else 2, bytes=os.path.getsize(p), gainDb=REG[k]["g"] if k in REG else 0, lufs=round(float(iv), 1), lufsType="integrated" if m["kind"] in ("music", "loop") else "loudest 400 ms", truePeakDb=round(float(tpeak(z)), 1)); sm = m.pop("_seam", "")
    if m["kind"] == "oneshot": e = np.sqrt(np.maximum(sg.fftconvolve(mono(z) ** 2, np.ones(441) / 441, "same"), 0)); m["peakAt"] = round(float(np.argmax(e > e.max() * .7)) / SR, 3); man["files"][k] = m
    man["files"][k] = m
    print(f"{k:28s} {m['dur']:6.2f}s {m['bytes']/1024:6.0f}K {m['lufs']:6.1f} tp {m['truePeakDb']:5.1f} @{m['decodeRate']//1000}k {'seam '+str(sm) if sm != '' else ''} {' '.join(fl)}", flush=True)
if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for m in MODS:
        if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), m + ".py")): importlib.import_module(m)
    import sfxlib; man = load_man(); allk = list(MUSIC) + ["bell_" + b for b in BEL] + list(sfxlib.REG); a = sys.argv[1:]
    if a == ["rates"]:
        for k, m in man["files"].items(): pick_rate(decode(f"{OUT}/{m['file']}", m["ch"]), m)
    for k in ([] if a in (["manifest"], ["rates"]) else allk if a == ["all"] else [k for k in allk if any(k.startswith(p) for p in a)]):
        try: one(k, man); write(man)
        except Exception as e: print("FAIL", k, repr(e))
    print(json.dumps(write(man)["totals"]))
