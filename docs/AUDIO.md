# Sound and music

286 files, 21.8 MB in all, AAC in .m4a (plays in Safari on iPhone and in every other current browser). `public/assets/audio/manifest.json` describes every file; this page explains them. Scripts that make everything are in `assets-src/audio/`.

**Nobody has listened to any of this.** It was composed, mixed and checked by measurement only. See "What only an ear can judge" near the end before trusting it.

## Using it in the engine

```js
const ab  = await (await fetch('assets/audio/' + m.file)).arrayBuffer();
const buf = await new OfflineAudioContext(2, 1, m.decodeRate).decodeAudioData(ab);   // each file names the lowest rate that loses nothing audible: 16, 24, 32 or 44.1 kHz
const s = ctx.createBufferSource(); s.buffer = buf;
if (m.loopEnd) { s.loop = true; s.loopStart = m.loopStart; s.loopEnd = m.loopEnd; }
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

Decoded audio is far larger than the files. Everything at once would take **671 MB** as 48 kHz float, or **409 MB** at the suggested decode rates. **That is far over the 150 MB budget, so do not load everything together.** What to hold instead:

| Resident set | MB decoded at `decodeRate` |
|---|---|
| core (dragon, air, flight score, feet, interface, main stings) | 110 |
| plus the day or the night score (one pair at a time) | 36 / 35 |
| plus combat (drop day and night first) | 33 |
| plus village / Lowlantern / bard with voice | 17 / 17 / 27 |
| (for reference: every sound that is not music, all areas) | 133 |

Core plus the day score is 146 MB, right at the budget with no room for an area's own sounds. Two easy ways to make room: while flying, leave out `music_flight_high` (18 MB) until it is wanted; when the player has been on foot for a minute, let the whole flight score go. Load each area's sounds on arrival and drop them on leaving (`load: area`). Free a pair (drop the buffer reference) after its fade-out. The largest single item is the flight score (64 MB).

## The score

Everything grows from one seven-note figure, the bells' call: D F G A C D' E'. It is two copies of the same small shape (up a third, a step, a step) that share the A. Every piece uses the shape, turned, stretched or broken off; **the whole call is never stated anywhere except `music_callhome`** (`check_call.py` searches every part of every score and confirms it), where the last note, which the bells leave hanging, is finally answered by an F sharp no bell can ring.

- **flight** (118 bpm, 32 bars, 65 s): four stems. Base alone is held breath; rhythm gives it wings; melody is horn and strings in long arcs; high is a soprano line above it all. Save the fourth layer. It works because it is not always there.
- **day** and **night**: slow, open, mostly space. The lead stem rests for whole phrases; leave it out for whole passes too.
- **hush**: not music so much as a room listening. No pulse. Duck the world's other sounds to match.
- **combat**: 7/8 at 146, so it never settles into marching.
- **village**, **lowlantern**, **bard**: a hearth dance, a lullaby, and a lay. The bard's voice sings invented syllables; `lineTimes` gives the second at which each of the eight lines begins so the words on screen can follow.
- **callhome**: 77 s and a long ring, once, when all seven bells sound.

Orchestra: sampled real instruments played by a small phrase engine (dynamics, vibrato layers, round robins, human timing), voice-led by a script that penalises parallel fifths and semitone rubs, in a computed stone-and-valley reverb. Choir and bard: one real baritone vowel, moved to other pitches, vowels and singer sizes by a vocoder. Bells: additive synthesis from the partials of real tuned bells, with paired partials that beat.

## Playing the world

`src/audio/scape.js` plays the background: forest, lake, insects, dawn birds, market, inn, hearth, crows, waterfall, storm and snow wind,
plus owls, crows, things going by close, and Tolven's bell on the hour once Grandmother is mended. `node tools/checks/scape.cjs` lists what plays where.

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

## Every key

### Dragon
| key | bus | plays | length | loop points | LUFS | peak | what it is, how to use it |
|---|---|---|---|---|---|---|---|
| `dragon_breath_calm_loop` | fx | loop, mono | 12.5 s | 0.38 to 12.38 (= 12.00) | -25.1 | -10.2 | three slow breaths, none alike; through the saddle more than the air |
| `dragon_breath_tired_loop` | fx | loop, mono | 9.5 s | 0.15 to 9.15 (= 9.00) | -21.0 | -3.2 | blown: five ragged breaths with a rasp; cross-fade from calm by stamina |
| `dragon_chirrup_1..3` | fx | once, mono | 0.8 to 1.1 s | - | -18.1 | -7.8 to -6.3 | small questioning voice, unexpectedly sweet; asks, asks again, answers (3 lands on A) |
| `dragon_claw_stone_1..4` | fx | once, mono | 0.6 s | - | -19.4 to -16.6 | -1.5 to -1.3 | walking on stone: a heavy pad, then claws ticking down |
| `dragon_eat` | fx | once, mono | 3.0 s | - | -17.2 | -1.5 | tearing, three crunches, a swallow, a pleased rumble |
| `dragon_fire_end` | fx | once, mono | 1.8 s | - | -16.1 | -4.9 | jet chokes off, embers fall, one smoky breath |
| `dragon_fire_loop` | fx | loop, mono | 4.5 s | 0.19 to 4.19 (= 4.00) | -14.2 | -2.0 | roaring jet; add 5% pitch wobble with aim speed |
| `dragon_fire_start` | fx | once, mono | 1.6 s | - | -12.1 | -1.5 | inhale 0.55 s, then ignition at 0.55 s; start the loop at 0.75 s under it |
| `dragon_growl_1..3` | fx | once, mono | 1.3 to 2.1 s | - | -17.1 | -5.4 to -4.1 | 1 curious (rises), 2 annoyed, 3 warning with teeth |
| `dragon_hurt_1..2` | fx | once, mono | 1.9 to 2.5 s | - | -13.1 | -5.6 to -5.3 | 1 struck, 2 badly struck; both fall away |
| `dragon_jaw_snap` | fx | once, mono | 0.6 s | - | -16.5 | -1.6 | jaw shut on air or on something |
| `dragon_landing` | fx | once, mono | 3.0 s | - | -11.7 | -1.4 | four-beat landing: hind feet, forefeet, settle, scree running away downhill |
| `dragon_roar_grown_1..3` | fx | once, mono | 3.5 to 5.3 s | - | -10.9 to -10.6 | -1.8 to -1.2 | bond 3-5: full chest. 1 challenge, 2 long, 3 short and angry |
| `dragon_roar_magnificent_1..2` | fx | once, mono | 7.9 to 8.2 s | - | -11.2 | -1.6 to -1.2 | bond 6+: the voice becomes music. 1: D rising to A and holding; 2: A falling home to D. Use for bells, the high passes, the end of a great fight |
| `dragon_roar_young_1..2` | fx | once, mono | 2.6 to 2.7 s | - | -13.1 | -5.2 to -4.6 | bond 0-2: hoarse, cracks upward, runs out of breath; a voice nobody ever answered |
| `dragon_rumble_loop` | fx | loop, mono | 11.5 s | 0.11 to 11.11 (= 11.00) | -23.0 | -2.1 | contentment: a purr you feel in the saddle. Fade in when stroked, resting, or gliding at high bond |
| `dragon_snort` | fx | once, mono | 1.1 s | - | -16.8 | -2.0 | snort / sneeze with a lick of sparks; idle fidget |
| `dragon_takeoff` | fx | once, mono | 2.7 s | - | -12.0 | -1.8 | crouch, heave, ground lets go, first two enormous beats (0.75 s and 1.6 s) |
| `dragon_wing_fold` | fx | once, mono | 1.1 s | - | -19.1 | -6.7 | wings close: start of a dive |
| `dragon_wing_heavy_1..4` | fx | once, mono | 1.2 s | - | -13.3 to -13.0 | -2.2 to -1.1 | play on every down-beat under power; pitch by body size 0.94-1.06 |
| `dragon_wing_huge_1..2` | fx | once, mono | 1.8 s | - | -11.8 | -1.6 to -1.4 | far larger wings than yours: wild dragons and hushwyrms passing close |
| `dragon_wing_light_1..3` | fx | once, mono | 0.8 s | - | -18.1 | -4.2 to -3.4 | cruise and glide-correcting beats |
| `dragon_wing_open` | fx | once, mono | 1.4 s | - | -13.1 | -1.6 | wings snap open: end of a dive, air brake |

### Flight: air and water
| key | bus | plays | length | loop points | LUFS | peak | what it is, how to use it |
|---|---|---|---|---|---|---|---|
| `flight_cloud_loop` | ambience | loop, stereo | 14.5 s | 0.25 to 14.25 (= 14.00) | -27.2 | -16.6 | inside cloud: the world goes to wool; beads of water, a faint chest-tone on D and A. Duck the other wind layers by ~8 dB while this is up |
| `flight_pass_1..3` | fx | once, mono | 0.6 to 1.0 s | - | -15.2 | -2.9 to -1.4 | something solid goes by close: cliff, tower, pine. Trigger on near-miss, pan to its side |
| `flight_skim_loop` | ambience | loop, stereo | 8.5 s | 0.41 to 8.41 (= 8.00) | -17.3 | -3.3 | the goosebumps: water torn open under the tail, hiss, gurgle and spray. Gain = closeness x speed; playbackRate 0.92-1.18 with speed |
| `flight_tack_loop` | fx | loop, stereo | 12.5 s | 0.20 to 12.20 (= 12.00) | -27.0 | -7.8 | saddle leather, girth, one buckle: irregular on purpose. Gain with G-load and wing-beats; silent in a clean glide |
| `flight_wind_high_loop` | ambience | loop, stereo | 10.5 s | 0.16 to 10.16 (= 10.00) | -18.2 | -7.1 | speed: tearing air, buffet at 7-11 Hz, thin harness whistle. Gain from ~45 m/s, full at 100; playbackRate 0.9-1.25 with speed |
| `flight_wind_low_loop` | ambience | loop, stereo | 14.5 s | 0.43 to 14.43 (= 14.00) | -24.1 | -11.0 | glide: real storm wind plus a soft breathing band. Gain follows airspeed 5-40 m/s |
| `water_plunge` | fx | once, mono | 2.9 s | - | -12.2 | -1.6 | the dragon comes down in the lake |
| `water_tip_1..3` | fx | once, mono | 0.6 to 0.8 s | - | -18.5 to -18.1 | -3.5 to -1.8 | a wing-tip cuts the lake; pan to that wing |

### Music
| key | bus | plays | length | loop points | LUFS | peak | what it is, how to use it |
|---|---|---|---|---|---|---|---|
| `music_bard` | music | loop, stereo | 69.7 s | 4.69 to 69.49 (= 64.80) | -21.0 | -2.8 | the bard's lyre, fiddle and drum; loops without the voice as tavern music |
| `music_bard_voice` | music | loop, mono | 69.7 s | 4.67 to 69.47 (= 64.80) | -22.5 | -7.7 | solo voice, invented syllables, 8 lines. Start on the same clock time as music_bard. lineTimes = seconds at which each line starts |
| `music_callhome` | music | once, stereo | 84.0 s | - | -15.7 | -1.1 | all seven bells: the whole melody, once. Not looped. Silence every other music and most ambience first |
| `music_combat_base` | music | loop, stereo | 51.4 s | 5.00 to 51.03 (= 46.03) | -18.3 | -1.4 | 7/8 (quarter = 146). In as soon as something hunts you |
| `music_combat_intense` | music | loop, stereo | 51.4 s | 5.11 to 51.14 (= 46.03) | -17.2 | -1.9 | low brass, choir shouts, full drums. Fade in when blows land |
| `music_day_base` | music | loop, stereo | 79.6 s | 6.72 to 79.45 (= 72.73) | -22.4 | -7.3 | wandering by day: strings, harp, low winds |
| `music_day_lead` | music | loop, stereo | 79.6 s | 6.71 to 79.44 (= 72.73) | -22.2 | -9.8 | recorder and fiddle. Leave it out for whole passes at a time; bring it in on a view |
| `music_flight_base` | music | loop, stereo | 72.0 s | 6.82 to 71.90 (= 65.08) | -22.1 | -7.8 | strings, low choir, pads. Always on while airborne; alone it is a held breath |
| `music_flight_high` | music | loop, stereo | 72.0 s | 6.50 to 71.58 (= 65.08) | -27.5 | -10.7 | soprano line, bells and high strings. Skimming, above the cloud, top speed. This is the goosebumps layer; keep it rare |
| `music_flight_melody` | music | loop, stereo | 72.0 s | 6.70 to 71.78 (= 65.08) | -19.2 | -4.6 | horns, solo strings, choir. Fade in after ~8 s of committed flying, or on a dive that pulls out |
| `music_flight_rhythm` | music | loop, stereo | 72.0 s | 6.59 to 71.67 (= 65.08) | -22.1 | -2.3 | frame drums, tagelharpa, spiccato. Fade in with airspeed 35 -> 70 m/s |
| `music_hush` | music | loop, stereo | 56.4 s | 8.22 to 56.22 (= 48.00) | -26.4 | -12.9 | the Hush rising: no pulse, no key; cross-fade the night score out under it |
| `music_lowlantern` | music | loop, stereo | 66.4 s | 6.11 to 66.11 (= 60.00) | -20.6 | -7.1 | Lowlantern at evening: a lullaby |
| `music_night_base` | music | loop, stereo | 78.5 s | 7.11 to 78.22 (= 71.11) | -23.4 | -10.3 | night: glass, low strings, breath |
| `music_night_lead` | music | loop, stereo | 78.5 s | 7.20 to 78.31 (= 71.11) | -23.7 | -8.5 | night: solo cello and far voice |
| `music_village` | music | loop, stereo | 66.5 s | 4.10 to 66.17 (= 62.07) | -18.7 | -1.7 | Tolven by day: a hearth dance |

### Stings
| key | bus | plays | length | loop points | LUFS | peak | what it is, how to use it |
|---|---|---|---|---|---|---|---|
| `sting_bell_restored` | music | once, stereo | 10.5 s | - | -10.5 | -1.4 | one bell back |
| `sting_bond` | music | once, stereo | 7.5 s | - | -15.3 | -6.1 | the bond deepens |
| `sting_danger` | music | once, stereo | 5.5 s | - | -11.8 | -1.5 | something is near |
| `sting_dawn` | music | once, stereo | 10.0 s | - | -15.1 | -7.0 | first light |
| `sting_death` | music | once, stereo | 9.5 s | - | -15.0 | -4.8 | somebody dies |
| `sting_discovery` | music | once, stereo | 9.0 s | - | -13.4 | -4.5 | a new place on the map |
| `sting_name_learned` | music | once, stereo | 8.0 s | - | -14.9 | -5.5 | a piece of your dragon's name |
| `sting_nightfall` | music | once, stereo | 9.0 s | - | -17.4 | -9.0 | dusk turns |
| `sting_true_name` | music | once, stereo | 9.5 s | - | -16.6 | -8.1 | somebody's true name; play it under silence |

### The seven bells and the small ones
| key | bus | plays | length | loop points | LUFS | peak | what it is, how to use it |
|---|---|---|---|---|---|---|---|
| `bell_ashtongue` | fx | once, mono | 11.2 s | - | -17.0 | -5.1 | A3, Ashgrave |
| `bell_blue` | fx | once, mono | 11.0 s | - | -17.0 | -4.3 | D4, the Blue Stair |
| `bell_distant` | fx | once, mono | 10.3 s | - | -26.0 | -15.2 | a great bell two valleys away, nearly all air. For any of the seven: set playbackRate to 2^(n/12) from D3 |
| `bell_drowned` | fx | once, mono | 12.7 s | - | -17.0 | -6.6 | F3, the Drowned Spire, heard through water |
| `bell_grandmother` | fx | once, mono | 14.2 s | - | -16.8 | -4.3 | D3, Tolven |
| `bell_highwarden` | fx | once, mono | 11.4 s | - | -17.0 | -6.0 | G3, Hallowtooth |
| `bell_nobody` | fx | once, mono | 13.4 s | - | -17.0 | -7.2 | E4, the Rind; swells in from nothing, strike about 2.4 s after start |
| `bell_wandering` | fx | once, mono | 11.6 s | - | -17.0 | -4.7 | C4, the Walker's neck |
| `town_handbell_1..2` | fx | once, mono | 3.3 to 4.0 s | - | -21.0 | -10.9 to -9.5 | small town handbell: 1 the hour, 2 alarm |

### Weather and places
| key | bus | plays | length | loop points | LUFS | peak | what it is, how to use it |
|---|---|---|---|---|---|---|---|
| `amb_dawn_birds_loop` | ambience | loop, stereo | 18.5 s | 0.15 to 18.15 (= 18.00) | -28.2 | -12.8 | first light: many small birds at several distances |
| `amb_fire_hearth_loop` | ambience | loop, mono | 12.5 s | 0.17 to 12.17 (= 12.00) | -24.2 | -7.6 | hearth or camp-fire, positional, mono |
| `amb_forest_loop` | ambience | loop, stereo | 14.5 s | 0.17 to 14.17 (= 14.00) | -27.0 | -11.5 | wind through pine and birch, one trunk that creaks |
| `amb_ice_creak_1..3` | ambience | once, mono | 4.6 to 5.4 s | - | -19.2 to -18.6 | -8.8 to -5.4 | the Blue Stair settling: a crack that runs away through the ice (pitch falls as it goes) |
| `amb_lake_loop` | ambience | loop, stereo | 13.5 s | 0.29 to 13.29 (= 13.00) | -28.7 | -10.2 | the Listening, lapping at stones |
| `amb_night_loop` | ambience | loop, stereo | 15.5 s | 0.35 to 15.35 (= 15.00) | -30.3 | -19.6 | insects and still air. Fade out completely as the Hush rises: that silence is the warning |
| `amb_owl_1..2` | ambience | once, mono | 3.8 to 5.1 s | - | -22.0 | -14.3 to -13.9 | far off; one asks, one replies |
| `amb_rind_loop` | ambience | loop, stereo | 16.5 s | 0.31 to 16.31 (= 16.00) | -28.8 | -18.4 | among the floating shards: rindbronze ringing by itself in the cold. Tuned to the bells |
| `amb_waterfall_loop` | ambience | loop, mono | 8.5 s | 0.38 to 8.38 (= 8.00) | -20.0 | -6.6 | positional, mono: falling water close to |
| `weather_rain_loop` | ambience | loop, stereo | 12.5 s | 0.20 to 12.20 (= 12.00) | -24.2 | -9.4 | steady rain on stone and turf |
| `weather_snow_wind_loop` | ambience | loop, stereo | 14.5 s | 0.29 to 14.29 (= 14.00) | -24.1 | -10.8 | Hallowtooth: thin air, blown ice, a note in the rocks that is nearly A |
| `weather_storm_loop` | ambience | loop, stereo | 14.5 s | 0.26 to 14.26 (= 14.00) | -19.1 | -6.7 | driving rain and gale; cross-fade from rain by storm strength |
| `weather_thunder_far_1..3` | ambience | once, mono | 9.1 to 15.8 s | - | -19.1 to -18.9 | -7.1 to -4.4 | somebody else's storm, rolling round the peaks |
| `weather_thunder_near_1..3` | ambience | once, mono | 8.0 to 11.6 s | - | -12.0 | -1.5 to -1.3 | overhead: crack first, then the hill answers. Flash the sky at 0, play after distance/340 s |

### Living things
| key | bus | plays | length | loop points | LUFS | peak | what it is, how to use it |
|---|---|---|---|---|---|---|---|
| `life_crow_1..3` | fx | once, mono | 2.5 to 3.4 s | - | -20.0 | -12.2 to -4.3 | 1 near, 2 answering, 3 overhead and leaving |
| `life_crows_loop` | fx | loop, mono | 8.5 s | 0.31 to 8.31 (= 8.00) | -27.9 | -9.2 | a rookery; Ashgrave's towers |
| `life_deer_1..2` | fx | once, mono | 1.8 to 2.5 s | - | -18.0 | -5.2 to -2.8 | alarm bark: something has seen you |
| `life_hoarback_1..2` | fx | once, mono | 5.0 to 6.4 s | - | -18.1 | -9.7 to -8.5 | house-sized and patient: a low call that carries across a valley. 1 contentment, 2 calling the herd |
| `life_sheep_1..3` | fx | once, mono | 1.4 to 1.9 s | - | -20.1 to -19.9 | -5.6 to -4.8 | 1 ewe, 2 lamb, 3 old ram, unimpressed |
| `life_sheepbell_1..2` | fx | once, mono | 3.4 s | - | -25.1 | -11.7 | flat little iron bell as the animal grazes |
| `life_wolf_bite` | fx | once, mono | 0.6 s | - | -15.1 | -1.4 | lunge, teeth, cloth |
| `life_wolf_howl_1..2` | fx | once, mono | 5.8 to 7.8 s | - | -20.0 | -9.3 to -8.8 | 1 alone, 2 three voices sliding round each other |
| `life_wolf_snarl_1..2` | fx | once, mono | 0.9 to 1.1 s | - | -16.1 | -3.8 to -2.7 | closing in |
| `murmur_flock_1..2` | fx | once, mono | 2.6 to 3.4 s | - | -22.1 | -11.2 to -10.1 | a Murmur turning over you: ten thousand small wings, one breath |
| `life_goose_1..3` | fx | once, mono | short | - | - | - | great grey geese, computed by `assets-src/audio/geese.py`. Not yet heard by anyone |
| `walker_groan` | fx | once, mono | 9.0 s | - | -18.0 | -2.0 | its legs take the weight: old timber, old bell-rope, something like a voice |
| `walker_step_1..2` | fx | once, mono | 4.9 s | - | -13.4 | -1.6 to -1.3 | a cathedral puts its foot down, a long way off. Shake the camera at peakAt; dust off the eaves 0.3 s later |
| `whale_song_1..4` | fx | once, mono | 11.4 to 12.8 s | - | -17.1 | -8.2 to -6.8 | dusk, from inside the cloud. 1 asks (D F G), 2 answers higher (A C D), 3 comes down (G F D), 4 two of them together. Leave 20 to 60 s between; they are in the key of the flight score |
| `wild_dragon_1..3` | fx | once, mono | 4.5 to 6.2 s | - | -13.1 | -3.4 to -2.2 | other dragons: 1 distant territorial call, 2 a hooting challenge, 3 a high thin scream. None shares your dragon's timbre |

### People
| key | bus | plays | length | loop points | LUFS | peak | what it is, how to use it |
|---|---|---|---|---|---|---|---|
| `people_children_1..2` | fx | once, mono | 2.3 to 3.1 s | - | -21.1 | -7.9 | children laughing (a real recording): 1 a burst, 2 running past |
| `people_market_loop` | ambience | loop, stereo | 16.5 s | 0.23 to 16.23 (= 16.00) | -23.7 | -8.8 | Tolven market by day: voices, wood, coin, a handcart |
| `people_murmur_loop` | ambience | loop, stereo | 14.5 s | 0.33 to 14.33 (= 14.00) | -27.2 | -13.2 | a hall or a street with people in it, too far to follow; gain by how many are near |
| `town_anvil_1..3` | fx | once, mono | 1.8 to 1.9 s | - | -17.3 to -17.1 | -2.9 to -1.7 | Tolven's forge. Three weights of blow; play in uneven threes |
| `town_chop_1..2` | fx | once, mono | 0.8 s | - | -19.1 | -1.9 to -1.7 | axe into a round of pine; the halves fall |
| `town_door_close` | fx | once, mono | 0.8 s | - | -17.8 | -1.3 | a heavy door home in its frame; the street goes quiet |
| `town_door_open` | fx | once, mono | 1.8 s | - | -20.0 | -6.7 | iron latch, old hinge |
| `voice_boy_ask` | voice | once, mono | 1.6 s | - | -17.9 | -7.3 | a question |
| `voice_boy_greet` | voice | once, mono | 1.6 s | - | -17.8 | -3.9 | hello |
| `voice_boy_grief` | voice | once, mono | 2.2 s | - | -20.7 | -5.9 | a loss |
| `voice_boy_laugh` | voice | once, mono | 1.7 s | - | -17.1 | -4.3 | amused |
| `voice_boy_tale` | voice | once, mono | 2.3 s | - | -18.0 | -4.0 | a longer line, telling something |
| `voice_boy_thanks` | voice | once, mono | 1.1 s | - | -17.1 | -4.2 | gratitude |
| `voice_boy_warn` | voice | once, mono | 1.4 s | - | -15.1 | -2.4 | a shout of warning |
| `voice_boy_worry` | voice | once, mono | 1.6 s | - | -17.8 | -4.2 | fear for someone |
| `voice_girl_ask` | voice | once, mono | 1.1 s | - | -18.0 | -4.1 | a question |
| `voice_girl_greet` | voice | once, mono | 1.4 s | - | -18.0 | -1.9 | hello |
| `voice_girl_grief` | voice | once, mono | 2.0 s | - | -21.1 | -9.9 | a loss |
| `voice_girl_laugh` | voice | once, mono | 1.3 s | - | -17.0 | -1.6 | amused |
| `voice_girl_tale` | voice | once, mono | 2.3 s | - | -18.1 | -4.3 | a longer line, telling something |
| `voice_girl_thanks` | voice | once, mono | 1.5 s | - | -18.1 | -2.2 | gratitude |
| `voice_girl_warn` | voice | once, mono | 1.1 s | - | -15.0 | -1.8 | a shout of warning |
| `voice_girl_worry` | voice | once, mono | 1.6 s | - | -18.0 | -4.0 | fear for someone |
| `voice_hushed_ask` | voice | once, mono | 1.9 s | - | -18.7 | -3.3 | a question |
| `voice_hushed_greet` | voice | once, mono | 2.4 s | - | -18.6 | -5.3 | hello |
| `voice_hushed_grief` | voice | once, mono | 2.6 s | - | -18.7 | -1.2 | a loss |
| `voice_hushed_laugh` | voice | once, mono | 2.2 s | - | -22.1 | -2.0 | amused |
| `voice_hushed_tale` | voice | once, mono | 3.6 s | - | -18.6 | -4.9 | a longer line, telling something |
| `voice_hushed_thanks` | voice | once, mono | 1.2 s | - | -18.7 | -3.4 | gratitude |
| `voice_hushed_warn` | voice | once, mono | 1.9 s | - | -18.7 | -2.6 | a shout of warning |
| `voice_hushed_worry` | voice | once, mono | 2.2 s | - | -18.7 | -5.3 | fear for someone |
| `voice_man_ask` | voice | once, mono | 1.3 s | - | -17.9 | -2.7 | a question |
| `voice_man_greet` | voice | once, mono | 1.2 s | - | -17.7 | -1.6 | hello |
| `voice_man_grief` | voice | once, mono | 2.1 s | - | -20.5 | -2.2 | a loss |
| `voice_man_laugh` | voice | once, mono | 1.5 s | - | -17.3 | -1.6 | amused |
| `voice_man_tale` | voice | once, mono | 2.7 s | - | -18.0 | -2.5 | a longer line, telling something |
| `voice_man_thanks` | voice | once, mono | 1.4 s | - | -18.0 | -3.3 | gratitude |
| `voice_man_warn` | voice | once, mono | 1.3 s | - | -16.1 | -1.1 | a shout of warning |
| `voice_man_worry` | voice | once, mono | 1.5 s | - | -17.8 | -3.1 | fear for someone |
| `voice_oldman_ask` | voice | once, mono | 2.0 s | - | -17.9 | -1.7 | a question |
| `voice_oldman_greet` | voice | once, mono | 2.1 s | - | -18.0 | -1.6 | hello |
| `voice_oldman_grief` | voice | once, mono | 2.7 s | - | -20.7 | -6.6 | a loss |
| `voice_oldman_laugh` | voice | once, mono | 1.9 s | - | -17.0 | -3.4 | amused |
| `voice_oldman_tale` | voice | once, mono | 3.6 s | - | -18.0 | -1.2 | a longer line, telling something |
| `voice_oldman_thanks` | voice | once, mono | 2.4 s | - | -18.0 | -1.9 | gratitude |
| `voice_oldman_warn` | voice | once, mono | 1.5 s | - | -16.1 | -1.4 | a shout of warning |
| `voice_oldman_worry` | voice | once, mono | 2.3 s | - | -18.0 | -2.0 | fear for someone |
| `voice_oldwoman_ask` | voice | once, mono | 1.5 s | - | -18.1 | -6.0 | a question |
| `voice_oldwoman_greet` | voice | once, mono | 1.3 s | - | -18.1 | -6.6 | hello |
| `voice_oldwoman_grief` | voice | once, mono | 2.3 s | - | -20.6 | -1.2 | a loss |
| `voice_oldwoman_laugh` | voice | once, mono | 1.6 s | - | -17.0 | -2.9 | amused |
| `voice_oldwoman_tale` | voice | once, mono | 3.4 s | - | -18.1 | -4.5 | a longer line, telling something |
| `voice_oldwoman_thanks` | voice | once, mono | 1.7 s | - | -18.0 | -3.2 | gratitude |
| `voice_oldwoman_warn` | voice | once, mono | 1.4 s | - | -15.0 | -2.4 | a shout of warning |
| `voice_oldwoman_worry` | voice | once, mono | 1.7 s | - | -17.9 | -4.4 | fear for someone |
| `voice_smith_ask` | voice | once, mono | 1.5 s | - | -18.0 | -3.1 | a question |
| `voice_smith_greet` | voice | once, mono | 1.6 s | - | -18.0 | -3.5 | hello |
| `voice_smith_grief` | voice | once, mono | 2.0 s | - | -20.9 | -5.4 | a loss |
| `voice_smith_laugh` | voice | once, mono | 1.4 s | - | -17.5 | -1.7 | amused |
| `voice_smith_tale` | voice | once, mono | 2.5 s | - | -18.0 | -3.9 | a longer line, telling something |
| `voice_smith_thanks` | voice | once, mono | 1.8 s | - | -18.1 | -2.9 | gratitude |
| `voice_smith_warn` | voice | once, mono | 1.3 s | - | -15.0 | -1.8 | a shout of warning |
| `voice_smith_worry` | voice | once, mono | 1.7 s | - | -17.6 | -3.4 | fear for someone |
| `voice_woman_ask` | voice | once, mono | 1.5 s | - | -18.0 | -6.9 | a question |
| `voice_woman_greet` | voice | once, mono | 1.6 s | - | -18.1 | -4.3 | hello |
| `voice_woman_grief` | voice | once, mono | 2.2 s | - | -21.1 | -6.7 | a loss |
| `voice_woman_laugh` | voice | once, mono | 1.6 s | - | -17.9 | -2.6 | amused |
| `voice_woman_tale` | voice | once, mono | 2.3 s | - | -18.2 | -1.7 | a longer line, telling something |
| `voice_woman_thanks` | voice | once, mono | 1.1 s | - | -18.1 | -2.3 | gratitude |
| `voice_woman_warn` | voice | once, mono | 1.3 s | - | -14.9 | -2.9 | a shout of warning |
| `voice_woman_worry` | voice | once, mono | 1.6 s | - | -18.1 | -7.0 | fear for someone |

### Fighting and feet
| key | bus | plays | length | loop points | LUFS | peak | what it is, how to use it |
|---|---|---|---|---|---|---|---|
| `dodge_roll` | fx | once, mono | 1.0 s | - | -19.0 | -5.4 | over the shoulder: cloak, buckle, ground, up |
| `foot_grass_1..4` | fx | once, mono | 0.3 s | - | -24.1 to -22.2 | -2.0 to -1.6 | footsteps: turf and heather |
| `foot_snow_1..4` | fx | once, mono | 0.4 s | - | -21.6 | -2.8 to -1.6 | footsteps: dry snow, creaking |
| `foot_stone_1..4` | fx | once, mono | 0.3 s | - | -21.7 | -4.7 to -2.7 | footsteps: flagstone and rock |
| `foot_wood_1..4` | fx | once, mono | 0.2 s | - | -24.9 to -21.8 | -4.5 to -1.6 | footsteps: boards and jetties |
| `hit_block` | fx | once, mono | 0.5 s | - | -13.9 | -1.6 | taken on the shield: wood, strap and bone |
| `hit_husk_1..4` | fx | once, mono | 0.5 s | - | -15.3 to -13.9 | -2.4 to -1.1 | blade into cloth, dry reed and something hollow: what the Unsaid are made of. Freeze the picture 60 to 90 ms on it |
| `hit_metal_1..3` | fx | once, mono | 0.7 s | - | -15.4 to -14.5 | -2.6 to -1.1 | blade on shield or armour |
| `hit_parry` | fx | once, mono | 2.6 s | - | -15.9 | -1.9 | perfect parry: a true struck note (A5 over D). Slow time while it rings |
| `hushwyrm_antiroar_1..2` | fx | once, mono | 4.1 to 4.5 s | - | -14.2 | -3.1 to -2.8 | not a roar: a roar's shape with the sound pulled out of it. All other buses to zero at 1.9 s (1) / 2.4 s (2) for about 2 s, then let the world back in slowly |
| `music_combat_base` | music | loop, stereo | 51.4 s | 5.00 to 51.03 (= 46.03) | -18.3 | -1.4 | 7/8 (quarter = 146). In as soon as something hunts you |
| `music_combat_intense` | music | loop, stereo | 51.4 s | 5.11 to 51.14 (= 46.03) | -17.2 | -1.9 | low brass, choir shouts, full drums. Fade in when blows land |
| `player_hurt_f_1..3` | fx | once, mono | 0.3 to 0.4 s | - | -15.8 to -13.7 | -2.3 to -1.5 | rider hurt, higher voice (real recordings) |
| `player_hurt_m_1..3` | fx | once, mono | 0.4 s | - | -17.2 to -15.1 | -1.7 to -1.5 | rider hurt, lower voice (real recordings) |
| `sword_draw` | fx | once, mono | 1.4 s | - | -20.2 | -5.2 | blade out of leather, one clean ring at the end |
| `sword_sheathe` | fx | once, mono | 0.6 s | - | -23.6 | -1.7 | blade home |
| `sword_swing_1..4` | fx | once, mono | 0.4 to 0.6 s | - | -19.0 | -4.6 to -2.8 | heavy blade through air; 4 is the overhead |
| `unsaid_attack_1..3` | fx | once, mono | 1.3 to 1.6 s | - | -16.1 | -3.0 to -2.3 | breath drawn, then thrown at you |
| `unsaid_collapse_1..3` | fx | once, mono | 2.6 to 2.7 s | - | -18.2 | -6.1 to -4.5 | it comes apart into dust, almost gratefully. Follow with unsaid_name after 0.8 s of quiet |
| `unsaid_name_1..6` | fx | once, mono | 1.5 to 2.3 s | - | -24.1 to -23.9 | -12.2 to -9.4 | an Unsaid laid down says its name, once. In order: Hessa Marr, Torrel, Ilva Sorn, Odden Vey, Merrin, Annis Hollow. Write the same name in the Book |
| `unsaid_whisper_loop` | ambience | loop, stereo | 12.5 s | 0.37 to 12.37 (= 12.00) | -26.3 | -9.7 | many people trying to say who they were. Positional or all round; gain with nearness and the Hush |

### Magic and fire
| key | bus | plays | length | loop points | LUFS | peak | what it is, how to use it |
|---|---|---|---|---|---|---|---|
| `fire_building_loop` | fx | loop, mono | 10.5 s | 0.10 to 10.10 (= 10.00) | -18.1 | -1.2 | a house burning. Positional; add amb_fire_hearth_loop for detail when near |
| `fire_collapse` | fx | once, mono | 4.6 s | - | -11.6 | -1.6 | roof timbers go: crack, a held breath, then all of it |
| `fire_steam` | fx | once, mono | 2.6 s | - | -15.5 | -4.0 | water on fire |
| `magic_ember_cast` | fx | once, mono | 0.8 s | - | -15.3 | -2.4 | a word that burns: consonant, spark, gone |
| `magic_ember_flight_loop` | fx | loop, mono | 2.5 s | 0.15 to 2.15 (= 2.00) | -24.1 | -11.5 | the bolt in the air, positional; Doppler it |
| `magic_ember_impact` | fx | once, mono | 2.2 s | - | -14.8 | -4.8 | strikes, blooms, and drops sparks |
| `magic_hark_answer_1..3` | fx | once, mono | 2.8 s | - | -21.1 to -20.9 | -12.0 to -8.3 | what replies: 1 a living thing (two soft heart-knocks and a warm hum), 2 metal or a bell, 3 someone's name. Pan and delay by distance |
| `magic_hark_cast` | fx | once, mono | 4.9 s | - | -18.1 | -9.0 | the listening tone: one low D, its harmonics opening upward for 2.6 s while the line of light runs out. Duck the world 6 dB under it |
| `magic_toll_cast` | fx | once, mono | 4.9 s | - | -11.5 | -1.2 | a struck note the size of a door. Send the ring of force out at 0; grass flattens with it |

### Interface
| key | bus | plays | length | loop points | LUFS | peak | what it is, how to use it |
|---|---|---|---|---|---|---|---|
| `ui_back` | ui | once, mono | 0.7 s | - | -27.0 | -9.4 | the same wood, set down |
| `ui_confirm` | ui | once, mono | 0.9 s | - | -25.8 | -8.4 | a fingertip on wood and a breath of D and A |
| `ui_name_written` | ui | once, mono | 2.5 s | - | -22.8 | -9.9 | quill: five strokes, a lift, one last stroke; time the ink to it (2.1 s) |
| `ui_page` | ui | once, mono | 0.6 s | - | -24.2 | -6.8 | turning a leaf of the Book |
| `ui_saved` | ui | once, mono | 3.3 s | - | -26.0 | -12.0 | the Book closes; far off, one bell |

## What was recorded and what was made

- **Dragon voice:** a computed throat (a pulse source through a large vocal tract, with pitch written like a melody) blended with gorilla, bear, camel and monster recordings. Three ages of one voice: young cracks and runs out of breath; grown has a full chest; magnificent holds a true D and A, with real tuba, trombone, horn and tagelharpa buried inside the roar.
- **Air:** real storm recordings cut into overlapping pieces so nothing repeats on a grid, plus shaped noise.
- **Bells:** computed from scratch, partial by partial (hum, prime, tierce, quint, nominal and up), with paired partials that beat slowly. Their minor and major tierces were chosen so that all seven agree with each other when they ring together. `bell_drowned` is filtered as if heard through water.
- **Villagers' voices:** a speech model was given raw sounds of an invented language, then every line was re-pitched, re-timed and re-voiced for age and feeling. No real person is speaking and no real words are said. The child voices are adult voices moved up in pitch and throat size.
- **The Unsaid:** the same invented speech with the vocal folds taken out, so only breath is left.
- **Drift-whales, wolves' howls, owls, hoarbacks, wild dragons:** computed throats, some over real animal recordings. Sheep, crows, birds, insects, children laughing, the rider's cries, footsteps, steel, wood, water, thunder and fire start from real recordings, cut and layered.
- **Hark, Toll, Ember, interface:** designed. The listening tone is one low D whose own harmonics are picked out one after another, the way an overtone singer does it. Interface sounds are paper, wood, quill and very soft bell tones.

## What only an ear can judge

Measured and passing: loudness by category, true peak below -1 dBTP after encoding, no click at starts or ends, no DC, no unexpected silence, left/right correlation, spectral balance against broad orchestral targets, tuning of the samples, loop joins (checked twice: on the decoded files, and by playing every loop across its join in Chromium's audio engine).

**Not verified, and it needs a person with headphones and then the phone's own speaker:**
- whether the choir, the bard and the villagers sound like people or like a machine being people;
- whether the roars thrill or merely growl, and whether the three ages read as one dragon;
- whether the flight melody is memorable, and whether the four stems give the lift they were written for;
- whether blows feel heavy. They are short and dense on paper; freezing the picture for 60 to 90 ms on contact will do as much as the sound;
- whether any loop becomes tiresome after ten minutes. Wind, rain, storm, water and insects hold within about 2 dB with nothing sticking out. The hearth, dawn birds, crows, market, murmur and whisper loops contain single events that a listener will come to know after a few minutes: play those by distance and never at full level for long;
- the balance between music, wind and wing-beats at speed, on a phone speaker. `qa_mix.py` plays the shipped files together in five situations and finds the roars, wings, blows, spells, voices and bells all standing clear of the music and weather, and footsteps lost under a full fight or a busy market. That is a check, not a judgement.

**Not verified on a device:** any iPhone or any Safari. Chromium decoded and looped every file correctly; Safari's decoder, its handling of 16 to 32 kHz buffers in a 48 kHz context, and its memory use are untested here.

## Weakest items, honestly
In the order I would replace them if a real budget appeared:

1. **The bard's voice and the choir.** One real vowel, computed everything else. Consonants are the likeliest giveaway. The choir sits behind the orchestra for that reason; the bard is exposed.
2. **Laughter and grief in the villagers' barks.** Speech models do not laugh or weep. The laughs are shaped "ha ha"s and the griefs are slow, falling, shaking lines. If any bark makes you wince, drop `_laugh` first; `people_children` is a real recording and is safe.
3. **Child voices (`voice_girl_*`, `voice_boy_*`).** Adults made smaller.
4. **Solo fiddle, cello and horn lines.** Sampled notes joined by script: plausible phrasing, no true legato.
5. **`dragon_chirrup`.** Almost pure synthesis; it may sound like a toy beside the roars.
6. **One sheep, two crows.** Three sheep and three crows were made from very few recordings, so a large flock will sound related.
7. **AAC at 64 to 112 kbps.** Chosen to stay under 22 MB. Cymbals and strings in the quieter stems lose some air above 14 kHz. If there is room, raise `music_flight_melody` and `music_callhome` first (edit the numbers in `build.py` and re-run it).

## Sources and licences

Only CC0 and CC-BY material was used. Nothing here is quoted from existing music.

**Instrument libraries**

| Library | Licence | Used for |
|---|---|---|
| [VSCO 2 Community Edition (Versilian Studios, Sam Gossner)](https://github.com/sgossner/VSCO-2-CE) | CC0 1.0 | string sections, solo violin, contrabass, horn, trumpet, trombone, tuba, flute, oboe, clarinet, bassoon, harp, giant drums, snare, gong |
| [Versilian Community Sample Library (Versilian Studios)](https://github.com/sgossner/VCSL) | CC0 1.0 | recorders, psaltery, folk harp, organ pedal, wine glasses, bowed vibraphone, hand chimes, glockenspiel, timpani, frame drum, bass drum, toms, shaker, suspended cymbal, gong; anvil and cowbells in the sound effects |
| [Horse Pulse, bass tagelharpa (Karoryfer Lecolds)](https://github.com/sfzinstruments/Karoryfer.HorsePulse) | CC0 1.0 | tagelharpa plucks in the scores and under the magnificent roars |
| [Cithara Barbarica, lyre (Karoryfer Lecolds)](https://github.com/sfzinstruments/cithara-barbarica) | CC0 1.0 | the bard's lyre |
| [Aliexpress Erhu (Karoryfer Lecolds)](https://github.com/sfzinstruments/aliexpress-erhu) | CC0 1.0 | a bowed colour in the folk tunes and quiet scores |
| [Karoryfer x bigcat Cello, played by Kamila Borowiak](https://github.com/sfzinstruments/karoryfer-bigcat.cello) | CC0 1.0 | solo cello |
| [Legato Vocal Tutorial, baritone 'ah' (sfzinstruments)](https://github.com/sfzinstruments/legato_vocal_tutorial) | CC0 1.0 | the one real sung vowel every choir voice and the bard are built from |

**Recordings from OpenGameArt** (this list is generated from a log of the files each script opened)

| Recording | Author | Licence | Used in |
|---|---|---|---|
| [10 Book Page Flips](https://opengameart.org/content/10-book-page-flips) | StarNinjas | CC0 1.0 | ui_page |
| [100 CC0 metal and wood SFX](https://opengameart.org/content/100-cc0-metal-and-wood-sfx) | rubberduck | CC0 1.0 | amb_forest_loop, dragon_jaw_snap, fire_building_loop, fire_collapse, hit_block, hit_husk, life_wolf_bite, people_market_loop, town_chop, walker_groan, walker_step |
| [100 CC0 SFX](https://opengameart.org/content/100-cc0-sfx) | rubberduck | CC0 1.0 | amb_ice_creak, dragon_landing, hit_husk, people_market_loop, town_door_close, town_door_open, ui_name_written, walker_groan, walker_step |
| [100 CC0 SFX #2](https://opengameart.org/content/100-cc0-sfx-2) | rubberduck | CC0 1.0 | foot_wood, hit_metal |
| [15 vocal male strain/hurt/pain/jump sounds](https://opengameart.org/content/15-vocal-male-strainhurtpainjump-sounds) | qubodup | CC0 1.0 | player_hurt_m |
| [20 Rustles of dry leaves](https://opengameart.org/content/20-rustles-dry-leaves) | qubodup | CC0 1.0 | amb_forest_loop, dodge_roll, dragon_eat, foot_grass, hit_husk, unsaid_collapse |
| [20 Sword Sound Effects (Attacks and Clashes)](https://opengameart.org/content/20-sword-sound-effects-attacks-and-clashes) | StarNinjas | CC0 1.0 | hit_metal, hit_parry |
| [4 dry snow steps](https://opengameart.org/content/4-dry-snow-steps) | qubodup | CC0 1.0 | foot_snow |
| [40 CC0 water / splash / slime SFX](https://opengameart.org/content/40-cc0-water-splash-slime-sfx) | rubberduck | CC0 1.0 | amb_lake_loop, dragon_eat, fire_steam, flight_skim_loop, water_plunge, water_tip, weather_rain_loop, weather_storm_loop |
| [42 Snow and Gravel Footsteps](https://opengameart.org/content/42-snow-and-gravel-footsteps) | Corsica_S | CC0 1.0 | dragon_landing |
| [80 CC0 creature SFX](https://opengameart.org/content/80-cc0-creature-sfx) | rubberduck | CC0 1.0 | dragon_eat, dragon_hurt, dragon_roar_young, dragon_snort, life_deer, wild_dragon |
| [80 CC0 RPG SFX](https://opengameart.org/content/80-cc0-rpg-sfx) | rubberduck | CC0 1.0 | dragon_claw_stone, dragon_landing, dragon_takeoff, fire_collapse, people_market_loop, town_door_open, ui_back, ui_confirm, ui_saved, walker_step |
| [Ambient Bird Sounds](https://opengameart.org/content/ambient-bird-sounds) | isaiah658 | CC0 1.0 | amb_dawn_birds_loop |
| [Bear Growls](https://opengameart.org/content/bear-growls) | AntumDeluge | CC0 1.0 | dragon_eat, dragon_growl, dragon_roar_grown, dragon_roar_magnificent, hushwyrm_antiroar, wild_dragon |
| [Bird chirping sounds](https://opengameart.org/content/bird-chirping-sounds) | syncopika | CC0 1.0 | amb_dawn_birds_loop |
| [Camel Groan](https://opengameart.org/content/camel-groan) | AntumDeluge | CC0 1.0 | dragon_breath_tired_loop, dragon_hurt, dragon_roar_grown, dragon_roar_magnificent, hushwyrm_antiroar, life_hoarback |
| [Catching fire](https://opengameart.org/content/catching-fire) | themightyglider | CC0 1.0 | dragon_fire_end, dragon_fire_loop, dragon_fire_start, fire_building_loop, fire_collapse, magic_ember_cast, magic_ember_flight_loop, magic_ember_impact |
| [CC0 Deep Monster Roar](https://opengameart.org/content/cc0-deep-monster-roar) | trazzz123 | CC0 1.0 | dragon_roar_grown, dragon_roar_magnificent, hushwyrm_antiroar |
| [Crickets Ambient Noise - loopable](https://opengameart.org/content/crickets-ambient-noise-loopable) | Wolfgang_ | CC0 1.0 | amb_night_loop |
| [Crow](https://opengameart.org/content/crow) | fvcalderan | CC0 1.0 | life_crow |
| [Crow caw](https://opengameart.org/content/crow-caw) | zeroisnotnull | CC0 1.0 | life_crow |
| [Crows singing](https://opengameart.org/content/crows-singing) | IgnasD | CC0 1.0 | life_crows_loop |
| [Different steps on wood, stone, leaves, gravel and mud](https://opengameart.org/content/different-steps-on-wood-stone-leaves-gravel-and-mud) | TinyWorlds | CC0 1.0 | dragon_landing, dragon_takeoff |
| [Dog Snarl Grunt Grumble](https://opengameart.org/content/dog-snarl-grunt-grumble) | qubodup | CC0 1.0 | dragon_growl, life_wolf_bite, life_wolf_snarl |
| [Donkey Bray](https://opengameart.org/content/donkey-bray) | StarNinjas | CC0 1.0 | wild_dragon |
| [Dragon Flap](https://opengameart.org/content/dragon-flap-0) | VishwaJai | CC0 1.0 | dragon_takeoff, dragon_wing_heavy, dragon_wing_huge |
| [Fantasy Weapons and Apparel SFX Library](https://opengameart.org/content/fantasy-weapons-and-apparel-sfx-library) | Vehicle | CC0 1.0 | dodge_roll, dragon_wing_fold, flight_tack_loop, hit_block, sword_draw, sword_sheathe |
| [Fantozzi's Footsteps (Grass/Sand & Stone)](https://opengameart.org/content/fantozzis-footsteps-grasssand-stone) | Fantozzi | CC0 1.0 | dragon_claw_stone, foot_grass, foot_stone |
| [Female RPG Voice Starter Pack](https://opengameart.org/content/female-rpg-voice-starter-pack) | cicifyre | CC0 1.0 | player_hurt_f |
| [Fire Crackling](https://opengameart.org/content/fire-crackling) | AntumDeluge | CC0 1.0 | amb_fire_hearth_loop, dragon_fire_end, fire_building_loop, magic_ember_impact |
| [Fireplace Sound loop](https://opengameart.org/content/fireplace-sound-loop) | PagDev | CC0 1.0 | amb_fire_hearth_loop, dragon_fire_end, dragon_fire_loop, dragon_fire_start, fire_building_loop, fire_collapse, magic_ember_cast, magic_ember_flight_loop, magic_ember_impact |
| [Ghost breath](https://opengameart.org/content/ghost-breath) | qubodup | CC0 1.0 | dragon_breath_calm_loop |
| [Gorilla Sounds](https://opengameart.org/content/gorilla-sounds) | AntumDeluge | CC0 1.0 | dragon_growl, dragon_hurt, dragon_landing, dragon_roar_grown, dragon_roar_magnificent, dragon_roar_young, dragon_takeoff, hushwyrm_antiroar |
| [Group giggling](https://opengameart.org/content/group-giggling) | Nocturnal_Vanguard | CC0 1.0 | people_children |
| [Hammer on Anvil](https://opengameart.org/content/hammer-on-anvil) | themightyglider | CC0 1.0 | town_anvil |
| [Ice breaking/shattering](https://opengameart.org/content/ice-breakingshattering) | IgnasD | CC0 1.0 | amb_ice_creak |
| [Large Wings Flap](https://opengameart.org/content/large-wings-flap) | AntumDeluge | CC0 1.0 | dragon_landing, dragon_takeoff, dragon_wing_fold, dragon_wing_heavy, dragon_wing_huge, dragon_wing_light, dragon_wing_open |
| [Mild Wind Background Noise](https://opengameart.org/content/mild-wind-background-noise) | Bashar3A | CC0 1.0 | weather_snow_wind_loop |
| [Rain + Long Thunder](https://opengameart.org/content/rain-long-thunder) | WuxiaScrub | CC0 1.0 | weather_rain_loop, weather_storm_loop, weather_thunder_near |
| [RPG Sound Pack](https://opengameart.org/content/rpg-sound-pack) | artisticdude | CC0 1.0 | dodge_roll, dragon_claw_stone, dragon_landing, dragon_takeoff, dragon_wing_heavy, dragon_wing_light, hit_block, hit_husk, life_wolf_bite, people_market_loop, sword_draw, sword_swing, unsaid_attack, unsaid_collapse |
| [Sheep Baa](https://opengameart.org/content/sheep-baa) | AntumDeluge | CC0 1.0 | life_sheep |
| [Silent beast growls(4)](https://opengameart.org/content/silent-beast-growls4) | pauliuw | CC0 1.0 | dragon_rumble_loop |
| [Small Dino Raspy Calls](https://opengameart.org/content/small-dino-raspy-calls) | CaveboyTup | CC0 1.0 | dragon_chirrup, dragon_roar_young, wild_dragon |
| [Storm Arwen 2022](https://opengameart.org/content/storm-arwen-2022) | Tsorthan Grove | CC0 1.0 | flight_cloud_loop, flight_wind_high_loop, flight_wind_low_loop, weather_storm_loop |
| [Stream Sounds](https://opengameart.org/content/stream-sounds) | kurt | CC-BY 3.0 | amb_waterfall_loop, flight_skim_loop, water_plunge |
| [Swish - bamboo stick weapon swhoshes](https://opengameart.org/content/swish-bamboo-stick-weapon-swhoshes) | qubodup | CC0 1.0 | flight_pass, sword_swing |
| [Thunder](https://opengameart.org/content/thunder) | Jerimee | CC-BY 3.0 | weather_thunder_far, weather_thunder_near |
| [Thunder, Very Close, Rain, 01](https://opengameart.org/content/thunder-very-close-rain-01) | InspectorJ | CC-BY 3.0 | weather_thunder_near |
| [tree chop fall thud](https://opengameart.org/content/tree-chop-fall-thud) | kheetor | CC0 1.0 | fire_collapse, town_chop |
| [Yak Imitation](https://opengameart.org/content/yak-imitation) | AntumDeluge | CC0 1.0 | life_hoarback |

**Attribution required (CC-BY):**
- "Thunder" by Jerimee, https://opengameart.org/content/thunder, CC-BY 3.0. Edited (cut, filtered, layered).
- "Thunder, Very Close, Rain, 01" by InspectorJ, https://opengameart.org/content/thunder-very-close-rain-01, CC-BY 3.0. Edited (cut, filtered, layered).
- "Stream Sounds" by kurt, https://opengameart.org/content/stream-sounds, CC-BY 3.0. Edited (cut, filtered, layered).

**Tools, not shipped:** Kokoro-82M text-to-speech model (Apache 2.0) through kokoro-onnx (MIT) for a little speaker colour in the choir and for the raw speech behind the villagers' and the Unsaid's voices; WORLD vocoder (BSD); Rubber Band through ffmpeg for stretching; ffmpeg's AAC encoder. The generated audio contains no part of those programs. One library, Kudu Shofar by Starbirth, was downloaded, found to forbid redistribution, and **not used**.
