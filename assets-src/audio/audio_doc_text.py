GROUPS = [("Dragon", grp("dragon")), ("Flight: air and water", lambda k, v: v["group"] == "flight" and v["bus"] != "music"), ("Music", lambda k, v: k.startswith("music_")), ("Stings", lambda k, v: k.startswith("sting_")), ("The seven bells and the small ones", grp("bells")), ("Weather and places", grp("world")), ("Living things", grp("life")), ("People", grp("people")), ("Fighting and feet", grp("combat")), ("Magic and fire", grp("magic")), ("Interface", grp("ui"))]
def TEXT():
    tabs = "\n\n".join(f"### {n}\n{table(s)}" for n, s in GROUPS if any(s(k, v) for k, v in F.items())); lib = "\n".join(f"| [{a}]({b}) | {c} | {d} |" for a, b, c, d in SRCM); res = lambda *g: dec(grp(*g)); core = dec(lambda k, v: v["load"] == "core"); fx = dec(lambda k, v: v["bus"] != "music")
    return f"""# Sound and music

{T['files']} files, {mb(T['bytes'])} in all, AAC in .m4a (plays in Safari on iPhone and in every other current browser). `public/assets/audio/manifest.json` describes every file; this page explains them. Scripts that make everything are in `assets-src/audio/`.

**Nobody has listened to any of this.** It was composed, mixed and checked by measurement only. See "What only an ear can judge" near the end before trusting it.

## Using it in the engine

```js
const ab  = await (await fetch('assets/audio/' + m.file)).arrayBuffer();
const buf = await new OfflineAudioContext(2, 1, m.decodeRate).decodeAudioData(ab);   // each file names the lowest rate that loses nothing audible: 16, 24, 32 or 44.1 kHz
const s = ctx.createBufferSource(); s.buffer = buf;
if (m.loopEnd) {{ s.loop = true; s.loopStart = m.loopStart; s.loopEnd = m.loopEnd; }}
s.start(t0);
```

- **Loops.** The stretch from `loopStart` to `loopEnd` is exactly periodic, including the ring-out of the last bar over the first. The browser's own looping does everything: no timers, no re-triggering, and a slow frame cannot open a gap. The part before `loopStart` is a clean cold start, so always start at offset 0. This replaces the "re-trigger at loopLen" idea in the original brief; `loopLen` is still given for musical timing.
- **Stems.** Start every stem of a group at the *same* `t0` and only change their gains. They stay locked for ever (each wraps by the same length even where its loop points differ by a few hundredths). A stem loaded late can join in step: with `e = ctx.currentTime - t0`, call `s.start(0, e < m.loopEnd ? e : m.loopStart + (e - m.loopStart) % m.loopLen)`. Fade over 2 to 4 s, ideally from a bar line: `barLength = 60 / bpm * beatsPerBar`, bar 1 at time 0.
- **Levels.** Everything is already balanced: leave `gainDb` (0 everywhere so far) and trim on the buses. Suggested buses: music -3 dB, ambience 0, fx 0, voice 0, ui -4. Keep the engine's limiter on the master; a roar over full combat music will exceed full scale without it.
- **LUFS figures.** Loops and music: integrated. One-shots: the loudest 400 ms. Mono files are measured as one channel, which is how loud they are through a panner set to centre; played with no panner they are 3 dB louder.
- **`peakAt`** on one-shots is the moment of impact in seconds. To land a sound on an animation frame, start it `peakAt` early, or accept it as the natural wind-up.
- **`sets`** in the manifest lists the numbered variations. Never play the same one twice running, and vary `playbackRate` by about 0.96 to 1.04.
- **`load`**: `core` before flying, `area` when a region or situation comes near, `lazy` only when needed.

## Memory

Decoded audio is far larger than the files. Everything at once would take **{dec(lambda k, v: True, 48000):.0f} MB** as 48 kHz float, or **{dec(lambda k, v: True):.0f} MB** at the suggested decode rates. **That is far over the 150 MB budget, so do not load everything together.** What to hold instead:

| Resident set | MB decoded at `decodeRate` |
|---|---|
| core (dragon, air, flight score, feet, interface, main stings) | {core:.0f} |
| plus the day or the night score (one pair at a time) | {res('day'):.0f} / {res('night'):.0f} |
| plus combat (drop day and night first) | {res('combat'):.0f} |
| plus village / Lowlantern / bard with voice | {res('village'):.0f} / {res('lowlantern'):.0f} / {res('bard'):.0f} |
| (for reference: every sound that is not music, all areas) | {fx:.0f} |

Core plus the day score is {core + res('day'):.0f} MB, right at the budget with no room for an area's own sounds. Two easy ways to make room: while flying, leave out `music_flight_high` ({F['music_flight_high']['dur'] * 8 * F['music_flight_high']['decodeRate'] / 1e6:.0f} MB) until it is wanted; when the player has been on foot for a minute, let the whole flight score go. Load each area's sounds on arrival and drop them on leaving (`load: area`). Free a pair (drop the buffer reference) after its fade-out. The largest single item is the flight score ({dec(lambda k, v: k.startswith('music_flight')):.0f} MB).

## The score

Everything grows from one seven-note figure, the bells' call: D F G A C D' E'. It is two copies of the same small shape (up a third, a step, a step) that share the A. Every piece uses the shape, turned, stretched or broken off; **the whole call is never stated anywhere except `music_callhome`** (`check_call.py` searches every part of every score and confirms it), where the last note, which the bells leave hanging, is finally answered by an F sharp no bell can ring.

- **flight** (118 bpm, 32 bars, 65 s): four stems. Base alone is held breath; rhythm gives it wings; melody is horn and strings in long arcs; high is a soprano line above it all. Save the fourth layer. It works because it is not always there.
- **day** and **night**: slow, open, mostly space. The lead stem rests for whole phrases; leave it out for whole passes too.
- **hush**: not music so much as a room listening. No pulse. Duck the world's other sounds to match.
- **combat**: 7/8 at 146, so it never settles into marching.
- **village**, **lowlantern**, **bard**: a hearth dance, a lullaby, and a lay. The bard's voice sings invented syllables; `lineTimes` gives the second at which each of the eight lines begins so the words on screen can follow.
- **callhome**: 77 s and a long ring, once, when all seven bells sound.

Orchestra: sampled real instruments played by a small phrase engine (dynamics, vibrato layers, round robins, human timing), voice-led by a script that penalises parallel fifths and semitone rubs, in a computed stone-and-valley reverb. Choir and bard: one real baritone vowel, moved to other pitches, vowels and singer sizes by a vocoder. Bells: additive synthesis from the partials of real tuned bells, with paired partials that beat.

{SCENES}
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

**Not verified on a device:** any iPhone or any Safari. Chromium decoded and looped every file correctly; Safari's decoder, its handling of 16 to 32 kHz buffers in a 48 kHz context, and its memory use are untested here.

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
KOK = " and for the raw speech behind the villagers' and the Unsaid's voices"
EXTRA = """- **Bells:** computed from scratch, partial by partial (hum, prime, tierce, quint, nominal and up), with paired partials that beat slowly. Their minor and major tierces were chosen so that all seven agree with each other when they ring together. `bell_drowned` is filtered as if heard through water.
- **Villagers' voices:** a speech model was given raw sounds of an invented language, then every line was re-pitched, re-timed and re-voiced for age and feeling. No real person is speaking and no real words are said. The child voices are adult voices moved up in pitch and throat size.
- **The Unsaid:** the same invented speech with the vocal folds taken out, so only breath is left.
- **Drift-whales, wolves' howls, owls, hoarbacks, wild dragons:** computed throats, some over real animal recordings. Sheep, crows, birds, insects, children laughing, the rider's cries, footsteps, steel, wood, water, thunder and fire start from real recordings, cut and layered.
- **Hark, Toll, Ember, interface:** designed. The listening tone is one low D whose own harmonics are picked out one after another, the way an overtone singer does it. Interface sounds are paper, wood, quill and very soft bell tones."""
EARS = """- whether the choir, the bard and the villagers sound like people or like a machine being people;
- whether the roars thrill or merely growl, and whether the three ages read as one dragon;
- whether the flight melody is memorable, and whether the four stems give the lift they were written for;
- whether blows feel heavy. They are short and dense on paper; freezing the picture for 60 to 90 ms on contact will do as much as the sound;
- whether any loop becomes tiresome after ten minutes. Wind, rain, storm, water and insects hold within about 2 dB with nothing sticking out. The hearth, dawn birds, crows, market, murmur and whisper loops contain single events that a listener will come to know after a few minutes: play those by distance and never at full level for long;
- the balance between music, wind and wing-beats at speed, on a phone speaker. `qa_mix.py` plays the shipped files together in five situations and finds the roars, wings, blows, spells, voices and bells all standing clear of the music and weather, and footsteps lost under a full fight or a busy market. That is a check, not a judgement."""
WEAK = """In the order I would replace them if a real budget appeared:

1. **The bard's voice and the choir.** One real vowel, computed everything else. Consonants are the likeliest giveaway. The choir sits behind the orchestra for that reason; the bard is exposed.
2. **Laughter and grief in the villagers' barks.** Speech models do not laugh or weep. The laughs are shaped "ha ha"s and the griefs are slow, falling, shaking lines. If any bark makes you wince, drop `_laugh` first; `people_children` is a real recording and is safe.
3. **Child voices (`voice_girl_*`, `voice_boy_*`).** Adults made smaller.
4. **Solo fiddle, cello and horn lines.** Sampled notes joined by script: plausible phrasing, no true legato.
5. **`dragon_chirrup`.** Almost pure synthesis; it may sound like a toy beside the roars.
6. **One sheep, two crows.** Three sheep and three crows were made from very few recordings, so a large flock will sound related.
7. **AAC at 64 to 112 kbps.** Chosen to stay under 22 MB. Cymbals and strings in the quieter stems lose some air above 14 kHz. If there is room, raise `music_flight_melody` and `music_callhome` first (edit the numbers in `build.py` and re-run it)."""
SCENES = """## Playing the world

- **Speed.** `flight_wind_low_loop` up to about 45 m/s, crossing into `flight_wind_high_loop`, full at 100 m/s with `playbackRate` 0.9 to 1.25. `flight_skim_loop` by closeness to water times speed. In cloud, bring up `flight_cloud_loop` and pull the other winds down 8 dB. The live noise wind already in `src/audio/sound.js` works under these; lower it by about 6 dB so the two do not add up to a hiss.
- **Wings.** `dragon_wing_heavy` on each powered down-beat, `dragon_wing_light` when cruising, `dragon_wing_fold` going into a dive, `dragon_wing_open` coming out. `dragon_wing_huge` is for other, larger dragons. For body size, `playbackRate` 1.12 (young) down to 0.9 (great).
- **Bond.** Roars: `young` at bond 0 to 2, `grown` at 3 to 5, `magnificent` after. `dragon_rumble_loop` fades in when stroked, resting, or in a long glide with a trusting dragon.
- **Fire.** `dragon_fire_start` at 0, `dragon_fire_loop` faded in at 0.75 s, `dragon_fire_end` over a 0.15 s fade of the loop.
- **The Hush.** Fade `amb_night_loop`, then everything else on the ambience bus, down over 6 s; then `music_hush`; then `unsaid_whisper_loop`. The missing insects are the warning. `hushwyrm_antiroar` needs every other bus cut to nothing for about two seconds from the moment given in its note.
- **Laying down an Unsaid.** `unsaid_collapse`, 0.8 s of nothing, `unsaid_name_N`, `ui_name_written`, `sting_true_name`. The six names spoken, in order: Hessa Marr, Torrel, Ilva Sorn, Odden Vey, Merrin, Annis Hollow. Show the same name on the page.
- **Bells.** Each of the seven carries for its whole length; do not cut it. After any bell: `sting_bell_restored` about 5 s later. When the seventh rings, let it sound for about 6 s, silence everything else, then `music_callhome`, which has the whole peal inside it.
- **Drift-whales.** `whale_song_1` then `whale_song_2` spells D F G A C D: the bells' call with its last note missing. Leave 20 to 60 s between songs. They fit over the flight score.
- **Voices.** Eight speakers (`oldwoman`, `oldman`, `woman`, `man`, `smith`, `girl`, `boy`, `hushed`), each with `greet`, `ask`, `worry`, `laugh`, `grief`, `thanks`, `warn`, `tale`. Play one as a line of dialogue opens, never one per sentence. `hushed` is for Lowlantern after dark.
- **Hark.** Duck the world 6 dB, `magic_hark_cast`, then for each thing found, `magic_hark_answer_1` (alive), `_2` (metal, bells) or `_3` (a name), panned, delayed by distance / 340 s, never more than five.
"""
