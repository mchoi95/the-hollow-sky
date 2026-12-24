GROUPS = [("Dragon", grp("dragon")), ("Flight: air and water", grp("flight")), ("Music", lambda k, v: k.startswith("music_")), ("Stings", lambda k, v: k.startswith("sting_")), ("The seven bells and the small ones", grp("bells")), ("Weather and places", grp("world")), ("Living things", grp("life")), ("People", grp("people")), ("Fighting and feet", grp("combat")), ("Magic and fire", grp("magic")), ("Interface", grp("ui"))]
def TEXT():
    tabs = "\n\n".join(f"### {n}\n{table(s)}" for n, s in GROUPS if any(s(k, v) for k, v in F.items())); lib = "\n".join(f"| [{a}]({b}) | {c} | {d} |" for a, b, c, d in SRCM); res = lambda *g: dec(grp(*g)); core = dec(lambda k, v: v["load"] == "core"); fx = dec(lambda k, v: v["bus"] != "music")
    return f"""# Sound and music

{T['files']} files, {mb(T['bytes'])} in all, AAC in .m4a (plays in Safari on iPhone and in every other current browser). `public/assets/audio/manifest.json` describes every file; this page explains them. Scripts that make everything are in `assets-src/audio/`.

**Nobody has listened to any of this.** It was composed, mixed and checked by measurement only. See "What only an ear can judge" near the end before trusting it.

## Using it in the engine

```js
const ab  = await (await fetch('assets/audio/' + m.file)).arrayBuffer();
const buf = await new OfflineAudioContext(2, 1, m.decodeRate).decodeAudioData(ab);   // decoding at 32 kHz keeps memory down by a third
const s = ctx.createBufferSource(); s.buffer = buf;
if (m.loopEnd) {{ s.loop = true; s.loopStart = m.loopStart; s.loopEnd = m.loopEnd; }}
s.start(t0);
```

- **Loops.** The stretch from `loopStart` to `loopEnd` is exactly periodic, including the ring-out of the last bar over the first. The browser's own looping does everything: no timers, no re-triggering, and a slow frame cannot open a gap. The part before `loopStart` is a clean cold start, so always start at offset 0. This replaces the "re-trigger at loopLen" idea in the original brief; `loopLen` is still given for musical timing.
- **Stems.** Start every stem of a group at the *same* `t0` and only change their gains. They stay locked for ever (each wraps by the same length even where its loop points differ by a few hundredths). Fade over 2 to 4 s, ideally from a bar line: `barLength = 60 / bpm * beatsPerBar`, bar 1 at time 0.
- **Levels.** Everything is already balanced: leave `gainDb` (0 everywhere so far) and trim on the buses. Suggested buses: music -3 dB, ambience 0, fx 0, voice 0, ui -4. Keep the engine's limiter on the master; a roar over full combat music will exceed full scale without it.
- **LUFS figures.** Loops and music: integrated. One-shots: the loudest 400 ms. Mono files are measured as one channel, which is how loud they are through a panner set to centre; played with no panner they are 3 dB louder.
- **`peakAt`** on one-shots is the moment of impact in seconds. To land a sound on an animation frame, start it `peakAt` early, or accept it as the natural wind-up.
- **`sets`** in the manifest lists the numbered variations. Never play the same one twice running, and vary `playbackRate` by about 0.96 to 1.04.
- **`load`**: `core` before flying, `area` when a region or situation comes near, `lazy` only when needed.

## Memory

Decoded audio is far larger than the files. Everything at once would take **{dec(lambda k, v: True, 48000):.0f} MB** as 48 kHz float, or **{dec(lambda k, v: True):.0f} MB** at the suggested decode rates. **That is over the 150 MB limit you set, so do not load everything together.** What to hold instead:

| Resident set | MB decoded at `decodeRate` |
|---|---|
| core (dragon, air, flight score, feet, interface, main stings) | {core:.0f} |
| add day or night score (one pair at a time) | {res('day'):.0f} / {res('night'):.0f} |
| or drop the flight score on foot and hold combat instead | {res('combat'):.0f} |
| village / Lowlantern / bard with voice | {res('village'):.0f} / {res('lowlantern'):.0f} / {res('bard'):.0f} |
| every sound that is not music | {fx:.0f} |

Free a pair (drop the buffer reference) after its fade-out. The largest single item is the flight score ({dec(lambda k, v: k.startswith('music_flight')):.0f} MB); on a phone short of memory, leave out `music_flight_high` first.

## The score

Everything grows from one seven-note figure, the bells' call: D F G A C D' E'. It is two copies of the same small shape (up a third, a step, a step) that share the A. Every piece uses the shape, turned, stretched or broken off; **the whole call is never stated anywhere except `music_callhome`**, where the last note, which the bells leave hanging, is finally answered by an F sharp no bell can ring.

- **flight** (118 bpm, 32 bars, 65 s): four stems. Base alone is held breath; rhythm gives it wings; melody is horn and strings in long arcs; high is a soprano line above it all. Save the fourth layer. It works because it is not always there.
- **day** and **night**: slow, open, mostly space. The lead stem rests for whole phrases; leave it out for whole passes too.
- **hush**: not music so much as a room listening. No pulse. Duck the world's other sounds to match.
- **combat**: 7/8 at 146, so it never settles into marching.
- **village**, **lowlantern**, **bard**: a hearth dance, a lullaby, and a lay. The bard's voice sings invented syllables; `lineTimes` gives the second at which each of the eight lines begins so the words on screen can follow.
- **callhome**: 77 s and a long ring, once, when all seven bells sound.

Orchestra: sampled real instruments played by a small phrase engine (dynamics, vibrato layers, round robins, human timing), voice-led by a script that penalises parallel fifths and semitone rubs, in a computed stone-and-valley reverb. Choir and bard: one real baritone vowel, moved to other pitches, vowels and singer sizes by a vocoder. Bells: additive synthesis from the partials of real tuned bells, with paired partials that beat.

## Every key

{tabs}

## What was recorded and what was made

- **Dragon voice:** a computed throat (a pulse source through a large vocal tract, with pitch written like a melody) blended with gorilla, bear, camel and monster recordings. Three ages of one voice: young cracks and runs out of breath; grown has a full chest; magnificent holds a true D and A, with real tuba, trombone, horn and tagelharpa buried inside the roar.
- **Air:** real storm recordings cut into overlapping pieces so nothing repeats on a grid, plus shaped noise.
{EXTRA}

## What only an ear can judge

Measured and passing: loudness by category, true peak below -1 dBTP after encoding, no click at starts or ends, no DC, no unexpected silence, left/right correlation, spectral balance against broad orchestral targets, tuning of the samples, loop joins (checked twice: on the decoded files, and by playing every loop across its join in Chromium's audio engine).

**Not verified, and it needs a person with headphones and then the phone's own speaker:**
{EARS}

**Not verified on a device:** any iPhone or any Safari. Chromium decoded and looped every file correctly; Safari's decoder, its handling of 32 kHz buffers in a 48 kHz context, and its memory use are untested here.

## Weakest items, honestly
{WEAK}

## Sources and licences

Only CC0 and CC-BY material was used. Nothing here is quoted from existing music.

**Instrument libraries**

| Library | Licence | Used for |
|---|---|---|
{lib}

**Recordings from OpenGameArt** (this list is generated from a log of the files each script opened)

{sources()}

**Attribution required (CC-BY):**
{attributions()}

**Tools, not shipped:** Kokoro-82M text-to-speech model (Apache 2.0) through kokoro-onnx (MIT) for a little speaker colour in the choir{KOK}; WORLD vocoder (BSD); Rubber Band through ffmpeg for stretching; ffmpeg's AAC encoder. The generated audio contains no part of those programs. One library, Kudu Shofar by Starbirth, was downloaded, found to forbid redistribution, and **not used**.
"""
EXTRA = ""; KOK = ""
EARS = """- whether the choir and the bard sound like people or like a machine being people;
- whether the roars thrill or merely growl, and whether the three ages read as one dragon;
- whether the flight melody is memorable, and whether the four stems give the lift they were written for;
- whether any loop becomes tiresome after ten minutes;
- the balance between music, wind and wing-beats at speed, on a phone speaker."""
WEAK = """- **Choir and bard's voice.** Real vowel, computed everything else. Consonants are the likeliest giveaway. The mix keeps the choir behind the orchestra for that reason; the bard is exposed.
- **Solo fiddle and horn lines.** Sampled notes joined by script: phrasing is plausible on paper but has no true legato.
- **`dragon_chirrup`.** Almost pure synthesis; it may sound like a toy beside the roars."""
