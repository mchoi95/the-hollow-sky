# Sound and music

71 files, 11.4 MB in all, AAC in .m4a (plays in Safari on iPhone and in every other current browser). `public/assets/audio/manifest.json` describes every file; this page explains them. Scripts that make everything are in `assets-src/audio/`.

**Nobody has listened to any of this.** It was composed, mixed and checked by measurement only. See "What only an ear can judge" near the end before trusting it.

## Using it in the engine

```js
const ab  = await (await fetch('assets/audio/' + m.file)).arrayBuffer();
const buf = await new OfflineAudioContext(2, 1, m.decodeRate).decodeAudioData(ab);   // decoding at 32 kHz keeps memory down by a third
const s = ctx.createBufferSource(); s.buffer = buf;
if (m.loopEnd) { s.loop = true; s.loopStart = m.loopStart; s.loopEnd = m.loopEnd; }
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

Decoded audio is far larger than the files. Everything at once would take **330 MB** as 48 kHz float, or **217 MB** at the suggested decode rates. **That is over the 150 MB limit you set, so do not load everything together.** What to hold instead:

| Resident set | MB decoded at `decodeRate` |
|---|---|
| core (dragon, air, flight score, feet, interface, main stings) | 115 |
| add day or night score (one pair at a time) | 41 / 40 |
| or drop the flight score on foot and hold combat instead | 0 |
| village / Lowlantern / bard with voice | 0 / 0 / 0 |
| every sound that is not music | 31 |

Free a pair (drop the buffer reference) after its fade-out. The largest single item is the flight score (74 MB); on a phone short of memory, leave out `music_flight_high` first.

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

### Dragon
| key | bus | plays | length | loop points | LUFS | peak | what it is, how to use it |
|---|---|---|---|---|---|---|---|
| `dragon_breath_calm_loop` | fx | loop, mono | 12.5 s | 0.38 to 12.38 (= 12.00) | -25.1 | -9.8 | three slow breaths, none alike; through the saddle more than the air |
| `dragon_breath_tired_loop` | fx | loop, mono | 9.5 s | 0.22 to 9.22 (= 9.00) | -21.1 | -4.1 | blown: five ragged breaths with a rasp; cross-fade from calm by stamina |
| `dragon_chirrup_1..3` | fx | once, mono | 0.8 to 1.1 s | - | -18.1 | -8.2 to -6.3 | small questioning voice, unexpectedly sweet; asks, asks again, answers (3 lands on A) |
| `dragon_claw_stone_1..4` | fx | once, mono | 0.6 s | - | -19.4 to -16.6 | -1.8 to -1.4 | walking on stone: a heavy pad, then claws ticking down |
| `dragon_eat` | fx | once, mono | 3.0 s | - | -17.3 | -1.5 | tearing, three crunches, a swallow, a pleased rumble |
| `dragon_fire_end` | fx | once, mono | 1.8 s | - | -16.0 | -5.2 | jet chokes off, embers fall, one smoky breath |
| `dragon_fire_loop` | fx | loop, mono | 4.5 s | 0.29 to 4.29 (= 4.00) | -14.2 | -2.2 | roaring jet; add 5% pitch wobble with aim speed |
| `dragon_fire_start` | fx | once, mono | 1.6 s | - | -12.1 | -2.2 | inhale 0.55 s, then ignition at 0.55 s; start the loop at 0.75 s under it |
| `dragon_growl_1..3` | fx | once, mono | 1.3 to 2.1 s | - | -17.1 | -5.5 to -3.6 | 1 curious (rises), 2 annoyed, 3 warning with teeth |
| `dragon_hurt_1..2` | fx | once, mono | 1.9 to 2.5 s | - | -13.1 | -5.3 to -5.1 | 1 struck, 2 badly struck; both fall away |
| `dragon_jaw_snap` | fx | once, mono | 0.6 s | - | -16.5 | -1.6 | jaw shut on air or on something |
| `dragon_landing` | fx | once, mono | 3.0 s | - | -11.7 | -1.4 | four-beat landing: hind feet, forefeet, settle, scree running away downhill |
| `dragon_roar_grown_1..3` | fx | once, mono | 3.5 to 5.3 s | - | -11.3 to -10.6 | -2.8 to -1.1 | bond 3-5: full chest. 1 challenge, 2 long, 3 short and angry |
| `dragon_roar_magnificent_1..2` | fx | once, mono | 7.9 to 8.2 s | - | -11.4 to -11.2 | -1.8 to -1.5 | bond 6+: the voice becomes music. 1: D rising to A and holding; 2: A falling home to D. Use for bells, the high passes, the end of a great fight |
| `dragon_roar_young_1..2` | fx | once, mono | 2.6 to 2.7 s | - | -13.1 | -5.3 to -4.3 | bond 0-2: hoarse, cracks upward, runs out of breath; a voice nobody ever answered |
| `dragon_rumble_loop` | fx | loop, mono | 11.5 s | 0.12 to 11.12 (= 11.00) | -23.1 | -3.2 | contentment: a purr you feel in the saddle. Fade in when stroked, resting, or gliding at high bond |
| `dragon_snort` | fx | once, mono | 1.1 s | - | -16.8 | -1.5 | snort / sneeze with a lick of sparks; idle fidget |
| `dragon_takeoff` | fx | once, mono | 2.7 s | - | -12.0 | -1.6 | crouch, heave, ground lets go, first two enormous beats (0.75 s and 1.6 s) |
| `dragon_wing_fold` | fx | once, mono | 1.1 s | - | -19.1 | -6.0 | wings close: start of a dive |
| `dragon_wing_heavy_1..4` | fx | once, mono | 1.2 s | - | -13.3 to -13.0 | -2.1 to -1.2 | play on every down-beat under power; pitch by body size 0.94-1.06 |
| `dragon_wing_huge_1..2` | fx | once, mono | 1.8 s | - | -11.8 | -1.5 | far larger wings than yours: wild dragons and hushwyrms passing close |
| `dragon_wing_light_1..3` | fx | once, mono | 0.8 s | - | -18.0 | -4.1 to -3.4 | cruise and glide-correcting beats |
| `dragon_wing_open` | fx | once, mono | 1.4 s | - | -13.0 | -1.6 | wings snap open: end of a dive, air brake |

### Flight: air and water
| key | bus | plays | length | loop points | LUFS | peak | what it is, how to use it |
|---|---|---|---|---|---|---|---|
| `flight_cloud_loop` | ambience | loop, stereo | 14.5 s | 0.40 to 14.40 (= 14.00) | -27.0 | -16.6 | inside cloud: the world goes to wool; beads of water, a faint chest-tone on D and A. Duck the other wind layers by ~8 dB while this is up |
| `flight_pass_1..3` | fx | once, mono | 0.6 to 1.0 s | - | -15.2 | -2.9 to -1.5 | something solid goes by close: cliff, tower, pine. Trigger on near-miss, pan to its side |
| `flight_skim_loop` | ambience | loop, stereo | 8.5 s | 0.42 to 8.42 (= 8.00) | -17.3 | -3.6 | the goosebumps: water torn open under the tail, hiss, gurgle and spray. Gain = closeness x speed; playbackRate 0.92-1.18 with speed |
| `flight_tack_loop` | fx | loop, stereo | 12.5 s | 0.21 to 12.21 (= 12.00) | -27.1 | -9.0 | saddle leather, girth, one buckle: irregular on purpose. Gain with G-load and wing-beats; silent in a clean glide |
| `flight_wind_high_loop` | ambience | loop, stereo | 10.5 s | 0.16 to 10.16 (= 10.00) | -18.2 | -7.2 | speed: tearing air, buffet at 7-11 Hz, thin harness whistle. Gain from ~45 m/s, full at 100; playbackRate 0.9-1.25 with speed |
| `flight_wind_low_loop` | ambience | loop, stereo | 14.5 s | 0.10 to 14.10 (= 14.00) | -24.1 | -11.3 | glide: real storm wind plus a soft breathing band. Gain follows airspeed 5-40 m/s |
| `music_flight_base` | music | loop, stereo | 72.0 s | 6.59 to 71.67 (= 65.08) | -22.1 | -8.0 | strings, low choir, pads. Always on while airborne; alone it is a held breath |
| `music_flight_high` | music | loop, stereo | 72.0 s | 6.52 to 71.60 (= 65.08) | -27.5 | -11.1 | soprano line, bells and high strings. Skimming, above the cloud, top speed. This is the goosebumps layer; keep it rare |
| `music_flight_melody` | music | loop, stereo | 72.0 s | 6.70 to 71.78 (= 65.08) | -19.2 | -4.6 | horns, solo strings, choir. Fade in after ~8 s of committed flying, or on a dive that pulls out |
| `music_flight_rhythm` | music | loop, stereo | 72.0 s | 6.52 to 71.60 (= 65.08) | -22.1 | -2.4 | frame drums, tagelharpa, spiccato. Fade in with airspeed 35 -> 70 m/s |
| `water_plunge` | fx | once, mono | 2.9 s | - | -11.9 | -1.3 | the dragon comes down in the lake |
| `water_tip_1..3` | fx | once, mono | 0.6 to 0.8 s | - | -18.5 to -18.2 | -3.6 to -1.8 | a wing-tip cuts the lake; pan to that wing |

### Music
| key | bus | plays | length | loop points | LUFS | peak | what it is, how to use it |
|---|---|---|---|---|---|---|---|
| `music_day_base` | music | loop, stereo | 79.6 s | 6.57 to 79.30 (= 72.73) | -22.4 | -7.3 | wandering by day: strings, harp, low winds |
| `music_day_lead` | music | loop, stereo | 79.6 s | 6.54 to 79.27 (= 72.73) | -22.2 | -9.8 | recorder and fiddle. Leave it out for whole passes at a time; bring it in on a view |
| `music_flight_base` | music | loop, stereo | 72.0 s | 6.59 to 71.67 (= 65.08) | -22.1 | -8.0 | strings, low choir, pads. Always on while airborne; alone it is a held breath |
| `music_flight_high` | music | loop, stereo | 72.0 s | 6.52 to 71.60 (= 65.08) | -27.5 | -11.1 | soprano line, bells and high strings. Skimming, above the cloud, top speed. This is the goosebumps layer; keep it rare |
| `music_flight_melody` | music | loop, stereo | 72.0 s | 6.70 to 71.78 (= 65.08) | -19.2 | -4.6 | horns, solo strings, choir. Fade in after ~8 s of committed flying, or on a dive that pulls out |
| `music_flight_rhythm` | music | loop, stereo | 72.0 s | 6.52 to 71.60 (= 65.08) | -22.1 | -2.4 | frame drums, tagelharpa, spiccato. Fade in with airspeed 35 -> 70 m/s |
| `music_hush` | music | loop, stereo | 56.4 s | 8.12 to 56.12 (= 48.00) | -26.4 | -12.8 | the Hush rising: no pulse, no key; cross-fade the night score out under it |
| `music_night_base` | music | loop, stereo | 78.5 s | 7.30 to 78.41 (= 71.11) | -23.4 | -10.4 | night: glass, low strings, breath |
| `music_night_lead` | music | loop, stereo | 78.5 s | 7.24 to 78.35 (= 71.11) | -23.7 | -8.4 | night: solo cello and far voice |

### Stings
| key | bus | plays | length | loop points | LUFS | peak | what it is, how to use it |
|---|---|---|---|---|---|---|---|
| `sting_bell_restored` | music | once, stereo | 10.5 s | - | -10.5 | -1.3 | one bell back |
| `sting_bond` | music | once, stereo | 7.5 s | - | -15.3 | -6.2 | the bond deepens |
| `sting_danger` | music | once, stereo | 5.5 s | - | -11.8 | -1.5 | something is near |
| `sting_dawn` | music | once, stereo | 10.0 s | - | -15.1 | -6.7 | first light |
| `sting_death` | music | once, stereo | 9.5 s | - | -15.0 | -5.0 | somebody dies |
| `sting_discovery` | music | once, stereo | 9.0 s | - | -13.5 | -4.4 | a new place on the map |
| `sting_name_learned` | music | once, stereo | 8.0 s | - | -14.9 | -5.7 | a piece of your dragon's name |
| `sting_nightfall` | music | once, stereo | 9.0 s | - | -17.4 | -8.8 | dusk turns |
| `sting_true_name` | music | once, stereo | 9.5 s | - | -16.6 | -7.9 | somebody's true name; play it under silence |

## What was recorded and what was made

- **Dragon voice:** a computed throat (a pulse source through a large vocal tract, with pitch written like a melody) blended with gorilla, bear, camel and monster recordings. Three ages of one voice: young cracks and runs out of breath; grown has a full chest; magnificent holds a true D and A, with real tuba, trombone, horn and tagelharpa buried inside the roar.
- **Air:** real storm recordings cut into overlapping pieces so nothing repeats on a grid, plus shaped noise.


## What only an ear can judge

Measured and passing: loudness by category, true peak below -1 dBTP after encoding, no click at starts or ends, no DC, no unexpected silence, left/right correlation, spectral balance against broad orchestral targets, tuning of the samples, loop joins (checked twice: on the decoded files, and by playing every loop across its join in Chromium's audio engine).

**Not verified, and it needs a person with headphones and then the phone's own speaker:**
- whether the choir and the bard sound like people or like a machine being people;
- whether the roars thrill or merely growl, and whether the three ages read as one dragon;
- whether the flight melody is memorable, and whether the four stems give the lift they were written for;
- whether any loop becomes tiresome after ten minutes;
- the balance between music, wind and wing-beats at speed, on a phone speaker.

**Not verified on a device:** any iPhone or any Safari. Chromium decoded and looped every file correctly; Safari's decoder, its handling of 32 kHz buffers in a 48 kHz context, and its memory use are untested here.

## Weakest items, honestly
- **Choir and bard's voice.** Real vowel, computed everything else. Consonants are the likeliest giveaway. The mix keeps the choir behind the orchestra for that reason; the bard is exposed.
- **Solo fiddle and horn lines.** Sampled notes joined by script: phrasing is plausible on paper but has no true legato.
- **`dragon_chirrup`.** Almost pure synthesis; it may sound like a toy beside the roars.

## Sources and licences

Only CC0 and CC-BY material was used. Nothing here is quoted from existing music.

**Instrument libraries**

| Library | Licence | Used for |
|---|---|---|
| [VSCO 2 Community Edition (Versilian Studios, Sam Gossner)](https://github.com/sgossner/VSCO-2-CE) | CC0 1.0 | strings, brass, woodwind, harp, percussion, organ: most of the orchestra |
| [Versilian Community Sample Library (Versilian Studios)](https://github.com/sgossner/VCSL) | CC0 1.0 | recorders, psaltery, wine glasses, chimes, frame drums, gongs, bowed metal, anvil, didgeridoo |
| [Horse Pulse, bass tagelharpa (Karoryfer Lecolds)](https://github.com/sfzinstruments/Karoryfer.HorsePulse) | CC0 1.0 | tagelharpa plucks in flight and combat |
| [Cithara Barbarica, lyre (Karoryfer Lecolds)](https://github.com/sfzinstruments/cithara-barbarica) | CC0 1.0 | the bard's lyre |
| [Aliexpress Erhu (Karoryfer Lecolds)](https://github.com/sfzinstruments/aliexpress-erhu) | CC0 1.0 | a bowed colour under the folk fiddle |
| [Karoryfer x bigcat Cello, played by Kamila Borowiak](https://github.com/sfzinstruments/karoryfer-bigcat.cello) | CC0 1.0 | solo cello |
| [Legato Vocal Tutorial, baritone 'ah' (sfzinstruments)](https://github.com/sfzinstruments/legato_vocal_tutorial) | CC0 1.0 | the one real sung vowel every choir voice and the bard are built from |
| [272 Merry Orks (Karoryfer Lecolds)](https://github.com/sfzinstruments/karoryfer.272-merry-orks) | CC0 1.0 | consonants and growls in the choir shouts and some creatures |

**Recordings from OpenGameArt** (this list is generated from a log of the files each script opened)

| Recording | Author | Licence | Used in |
|---|---|---|---|
| [100 CC0 metal and wood SFX](https://opengameart.org/content/100-cc0-metal-and-wood-sfx) | rubberduck | CC0 1.0 | dragon_jaw_snap |
| [100 CC0 SFX](https://opengameart.org/content/100-cc0-sfx) | rubberduck | CC0 1.0 | dragon_landing |
| [20 Rustles of dry leaves](https://opengameart.org/content/20-rustles-dry-leaves) | qubodup | CC0 1.0 | dragon_eat |
| [40 CC0 water / splash / slime SFX](https://opengameart.org/content/40-cc0-water-splash-slime-sfx) | rubberduck | CC0 1.0 | dragon_eat, flight_skim_loop, water_plunge, water_tip |
| [42 Snow and Gravel Footsteps](https://opengameart.org/content/42-snow-and-gravel-footsteps) | Corsica_S | CC0 1.0 | dragon_landing |
| [80 CC0 creature SFX](https://opengameart.org/content/80-cc0-creature-sfx) | rubberduck | CC0 1.0 | dragon_eat, dragon_hurt, dragon_roar_young, dragon_snort |
| [80 CC0 RPG SFX](https://opengameart.org/content/80-cc0-rpg-sfx) | rubberduck | CC0 1.0 | dragon_claw_stone, dragon_landing, dragon_takeoff |
| [Bear Growls](https://opengameart.org/content/bear-growls) | AntumDeluge | CC0 1.0 | dragon_eat, dragon_growl, dragon_roar_grown, dragon_roar_magnificent |
| [Camel Groan](https://opengameart.org/content/camel-groan) | AntumDeluge | CC0 1.0 | dragon_breath_tired_loop, dragon_hurt, dragon_roar_grown, dragon_roar_magnificent |
| [Catching fire](https://opengameart.org/content/catching-fire) | themightyglider | CC0 1.0 | dragon_fire_end, dragon_fire_loop, dragon_fire_start |
| [CC0 Deep Monster Roar](https://opengameart.org/content/cc0-deep-monster-roar) | trazzz123 | CC0 1.0 | dragon_roar_grown, dragon_roar_magnificent |
| [Different steps on wood, stone, leaves, gravel and mud](https://opengameart.org/content/different-steps-on-wood-stone-leaves-gravel-and-mud) | TinyWorlds | CC0 1.0 | dragon_landing, dragon_takeoff |
| [Dog Snarl Grunt Grumble](https://opengameart.org/content/dog-snarl-grunt-grumble) | qubodup | CC0 1.0 | dragon_growl |
| [Dragon Flap](https://opengameart.org/content/dragon-flap-0) | VishwaJai | CC0 1.0 | dragon_takeoff, dragon_wing_heavy, dragon_wing_huge |
| [Fantasy Weapons and Apparel SFX Library](https://opengameart.org/content/fantasy-weapons-and-apparel-sfx-library) | Vehicle | CC0 1.0 | dragon_wing_fold, flight_tack_loop |
| [Fantozzi's Footsteps (Grass/Sand & Stone)](https://opengameart.org/content/fantozzis-footsteps-grasssand-stone) | Fantozzi | CC0 1.0 | dragon_claw_stone |
| [Fire Crackling](https://opengameart.org/content/fire-crackling) | AntumDeluge | CC0 1.0 | dragon_fire_end |
| [Fireplace Sound loop](https://opengameart.org/content/fireplace-sound-loop) | PagDev | CC0 1.0 | dragon_fire_end, dragon_fire_loop, dragon_fire_start |
| [Ghost breath](https://opengameart.org/content/ghost-breath) | qubodup | CC0 1.0 | dragon_breath_calm_loop |
| [Gorilla Sounds](https://opengameart.org/content/gorilla-sounds) | AntumDeluge | CC0 1.0 | dragon_growl, dragon_hurt, dragon_landing, dragon_roar_grown, dragon_roar_magnificent, dragon_roar_young, dragon_takeoff |
| [Large Wings Flap](https://opengameart.org/content/large-wings-flap) | AntumDeluge | CC0 1.0 | dragon_landing, dragon_takeoff, dragon_wing_fold, dragon_wing_heavy, dragon_wing_huge, dragon_wing_light, dragon_wing_open |
| [RPG Sound Pack](https://opengameart.org/content/rpg-sound-pack) | artisticdude | CC0 1.0 | dragon_claw_stone, dragon_landing, dragon_takeoff, dragon_wing_heavy, dragon_wing_light |
| [Silent beast growls(4)](https://opengameart.org/content/silent-beast-growls4) | pauliuw | CC0 1.0 | dragon_rumble_loop |
| [Small Dino Raspy Calls](https://opengameart.org/content/small-dino-raspy-calls) | CaveboyTup | CC0 1.0 | dragon_chirrup, dragon_roar_young |
| [Storm Arwen 2022](https://opengameart.org/content/storm-arwen-2022) | Tsorthan Grove | CC0 1.0 | flight_cloud_loop, flight_wind_high_loop, flight_wind_low_loop |
| [Stream Sounds](https://opengameart.org/content/stream-sounds) | kurt | CC-BY 3.0 | flight_skim_loop, water_plunge |
| [Swish - bamboo stick weapon swhoshes](https://opengameart.org/content/swish-bamboo-stick-weapon-swhoshes) | qubodup | CC0 1.0 | flight_pass |

**Attribution required (CC-BY):**
- "Stream Sounds" by kurt, https://opengameart.org/content/stream-sounds, CC-BY 3.0. Edited (cut, filtered, layered).

**Tools, not shipped:** Kokoro-82M text-to-speech model (Apache 2.0) through kokoro-onnx (MIT) for a little speaker colour in the choir; WORLD vocoder (BSD); Rubber Band through ffmpeg for stretching; ffmpeg's AAC encoder. The generated audio contains no part of those programs. One library, Kudu Shofar by Starbirth, was downloaded, found to forbid redistribution, and **not used**.
