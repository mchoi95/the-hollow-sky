"""Writes docs/AUDIO.md: hand-written text plus tables generated from manifest.json and the log of recordings actually used."""
from common import *
import html, re
M = json.load(open(OUT + "/manifest.json")); F = M["files"]; T = M["totals"]; U = json.load(open(W + "/used_sfx.json")); DBJ = json.load(open(W + "/oga/db.json")); mb = lambda b: f"{b/1e6:.1f} MB"
def dec(sel, rate=None): return sum(v["dur"] * v["ch"] * 4 * (rate or v["decodeRate"]) for k, v in F.items() if sel(k, v)) / 1e6
grp = lambda *g: (lambda k, v: v["group"] in g)
def table(sel):
    o = ["| key | bus | plays | length | loop points | LUFS | peak | what it is, how to use it |", "|---|---|---|---|---|---|---|---|"]; done = set()
    for k, v in F.items():
        if not sel(k, v) or k in done: continue
        b, _, t = k.rpartition("_"); S_ = M["sets"].get(b) if t.isdigit() else None; ks = S_ or [k]; done |= set(ks); V = [F[q] for q in ks]; rg = lambda f, d=1: (lambda a: f"{min(a):.{d}f}" if max(a) - min(a) < 10 ** -d * 1.01 else f"{min(a):.{d}f} to {max(a):.{d}f}")([f(q) for q in V])
        o.append(f"| `{b}_1..{len(ks)}`" * bool(S_ and len(ks) > 1) + f"| `{k}`" * (not (S_ and len(ks) > 1)) + f" | {v['bus']} | {'loop' if 'loopStart' in v else 'once'}, {'stereo' if v['ch'] == 2 else 'mono'} | {rg(lambda q: q['dur'])} s | " + (f"{v['loopStart']:.2f} to {v['loopEnd']:.2f} (= {v['loopLen']:.2f})" if "loopStart" in v else "-") + f" | {rg(lambda q: q['lufs'])} | {rg(lambda q: q['truePeakDb'])} | {v['notes']} |")
    return "\n".join(o)
SRCM = [("VSCO 2 Community Edition (Versilian Studios, Sam Gossner)", "https://github.com/sgossner/VSCO-2-CE", "CC0 1.0", "string sections, solo violin, contrabass, horn, trumpet, trombone, tuba, flute, oboe, clarinet, bassoon, harp, giant drums, snare, gong"), ("Versilian Community Sample Library (Versilian Studios)", "https://github.com/sgossner/VCSL", "CC0 1.0", "recorders, psaltery, folk harp, organ pedal, wine glasses, bowed vibraphone, hand chimes, glockenspiel, timpani, frame drum, bass drum, toms, shaker, suspended cymbal, gong; anvil and cowbells in the sound effects"), ("Horse Pulse, bass tagelharpa (Karoryfer Lecolds)", "https://github.com/sfzinstruments/Karoryfer.HorsePulse", "CC0 1.0", "tagelharpa plucks in the scores and under the magnificent roars"), ("Cithara Barbarica, lyre (Karoryfer Lecolds)", "https://github.com/sfzinstruments/cithara-barbarica", "CC0 1.0", "the bard's lyre"), ("Aliexpress Erhu (Karoryfer Lecolds)", "https://github.com/sfzinstruments/aliexpress-erhu", "CC0 1.0", "a bowed colour in the folk tunes and quiet scores"), ("Karoryfer x bigcat Cello, played by Kamila Borowiak", "https://github.com/sfzinstruments/karoryfer-bigcat.cello", "CC0 1.0", "solo cello"), ("Legato Vocal Tutorial, baritone 'ah' (sfzinstruments)", "https://github.com/sfzinstruments/legato_vocal_tutorial", "CC0 1.0", "the one real sung vowel every choir voice and the bard are built from")]
def sources():
    by = {}
    for n, fs in U.items():
        if n not in F: continue
        for f in fs: by.setdefault(f.split("/")[0], {}).setdefault(f.split("/", 1)[1] if not f.startswith("SRC/") else f[4:], set()).add(re.sub(r"_\d+$", "", n))
    o = ["| Recording | Author | Licence | Used in |", "|---|---|---|---|"]; bad = []
    for s in sorted(by):
        if s == "SRC": continue
        d = DBJ.get(s) or next((v for k, v in DBJ.items() if k.startswith(s) or s.startswith(k)), None); L = d["lic"] if d else ["?"]; pick = "CC0 1.0" if any("CC0" in l for l in L) else next((l for l in L if re.match(r"CC-BY [34]", l)), None)
        if not pick: bad.append((s, L)); pick = "?? " + "/".join(L)
        o.append(f"| [{html.unescape(d['title']) if d else s}](https://opengameart.org/content/{s}) | {html.unescape(d['author']) if d else '?'} | {pick} | {', '.join(sorted(set().union(*by[s].values())))} |")
    if bad: print("LICENCE PROBLEM", bad)
    lib = sorted({(x.split('/')[0] + '/' + x.split('/')[1]) if x.startswith('sfz') else x.split('/')[0] for x in by.get("SRC", {})}); print("sample libraries used by sfx:", lib); return "\n".join(o)
def attributions():
    o = []
    for s, d in DBJ.items():
        if any(any(f.split('/')[0] == s for f in fs) for n, fs in U.items() if n in F) and not any("CC0" in l for l in d["lic"]): o.append(f"- \"{html.unescape(d['title'])}\" by {html.unescape(d['author'])}, https://opengameart.org/content/{s}, {next(l for l in d['lic'] if l.startswith('CC-BY'))}. Edited (cut, filtered, layered)." + (f" Author's requested credit: {html.unescape(d['attr'])}" if d.get("attr") else ""))
    return "\n".join(o) or "- none"
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "audio_doc_text.py")).read())
open("/home/user/the-hollow-sky/docs/AUDIO.md", "w").write(TEXT()); print("AUDIO.md", len(TEXT()), "chars")
