# The Hollow Sky: handover

An original 3D dragon-riding game for the browser: phone first (touch), richer on a laptop, progress saved in the browser.
Last rewritten 25 December 2026.

- Repo: https://github.com/mchoi95/the-hollow-sky (`main` = source, `gh-pages` = the published game)
- Live: https://mchoi95.github.io/the-hollow-sky/ — see the last line of `git log gh-pages` for which version is live
- Read next: `docs/WORLD.md` (story and tone), `docs/TECH.md` (rules), then `docs/PLACES.md`, `PEOPLE.md`, `CREATURES.md`, `AUDIO.md`

## What the user asked for

Not a developer: plain language. Their brief, in short:
- Original dark medieval world of magic with the scale and mood of Skyrim; names, creatures, lore and music all original. No set beginning or ending. "Surprise me."
- The world carries on without the player (weather, night, hunting, villages attacked) and remembers what they do. Always something on the horizon worth flying to.
- Flying is the heart: heavy takeoff, terrifying dives, goosebumps skimming the lake. A dragon with its own temperament and a bond that grows.
- Thrilling fights in the air and on foot: dragon fire, steel, spells, weight in every hit.
- Cinematic realism, including expressive faces seen up close. Free, openly licensed models and textures where they beat code-drawn ones; every source and licence listed.
- Smooth on their phone with touch, richer on a laptop, saves progress. A smaller world full of life over a huge empty one.
- Play it for long stretches at phone and laptop sizes and fix whatever is boring. Look at every face up close and redo flat ones.
- Publish on GitHub Pages, cut a trailer, keep an honest `EASY_VS_HARD.md` (including what not to trust in a real product), and flag every number not verified, including frame rate on real phones.

Their answers so far: title and repo name "The Hollow Sky"; phone is an iPhone from 2022 or newer; publish flying early, send the link, keep building and fold in their notes as they arrive. The link has been sent. Feedback so far: "It runs smoothly"; "Sound is great"; "I can't seem to get the knight on the ground for phone version" (two bugs, both fixed, see below); "Man as knight would be better" (done); and the story request, planned below.

## The knight

You are a knight from the first second, in worn steel with a road-stained red surcoat. Since 25 December the **man** (`rider_b`) is the default
("Man as knight would be better"); the woman (`rider_a`) can be picked in the book under Ways, and a save that picked her keeps her.
Three pieces of rindbronze taken to Hesk the smith earn a finer full harness (`rider_a_fine`, `rider_b_fine`; `Finds.suit`).
The trailer uses the fine harness. `?suit=fine` starts in it.

## Story and progression plan (requested 25 December; NOT approved yet, nothing below is built)

The user's request, in short: keep the flying, the look and the open world. Add one great mystery found in pieces in any order; a few
people with wants and secrets who remember; choices that cost something and visibly change the world; a dragon with a past tied to the
mystery that grows from wary, young and scarred to loyal and magnificent in how it looks, flies and fights; new spells, dragon abilities
and places instead of bigger numbers; always one clear thing to chase and one mystery nagging. Short moments, not blocks of text. The
existing save must keep working. Chapters close, the world never ends.
**Gate:** build nothing until they say yes. Then one chapter at a time, each finished and play-tested before the next.

### What playing the current game showed (25 December, phone size, real touches)

| When | What happened | Verdict |
|---|---|---|
| 0:00 to 2:00 | Five control tips, two place names, no reason to go anywhere | Lost |
| 2:20 | Oda is already leading me to the first bell rope. One other bell needs a fight and the last needs the rest; four can be rung at once | Over too soon |
| From the start | All three spells, full fire, every place and a full-grown dragon | Nothing to earn |
| First night | On foot the enemies are 16 to 27 m off in the dark; a newcomer swings at nothing | Lost |
| First raid, sword button mashed, no guard | Won in 90 s, health never under 0.85 | Overpowered |
| Fifth raid (15 enemies, shields; I told the game four nights were already won), same mashing | Won in 130 s, health never under 0.86 | Overpowered |
| The Castellan, same mashing | Knocked me down once | About right |
| Sitting on the dragon breathing fire in a street | Burned the village, dragon down in under 30 s | Good: keep |
| Walking about a village for 4 minutes | The same three remarks came round again; "Sun's going" at half past nine in the morning | Boring |

### SPOILERS FROM HERE. If you want to play this fresh, stop reading at this line.

**The question.** What was done on the seventh night, and why does everyone old enough have a reason not to say?

**The truth.** The moon was an egg. On the seventh night its child came down the road, small, lost and calling, and its voice broke walls.
Seven people took its voice from it. Six cast their share into bells. The seventh would not, and let that note go: it rose by itself and
became the Bell Nobody Cast. The bells never kept anything out. They play a stolen voice to a mother at dusk, she thinks her child is
well, and she sleeps. When the ringing stopped she came down to look, and all she can find to hold on to are names. That is the Hush.
The child was kept in irons under Ashgrave for 330 winters. A dragon grows by its own voice, so it never grew.
**The child is your dragon.** You were sent to put it back.

**The seven pieces**, any order. The book has a page with a broken ring in seven parts; each piece fills one with a small drawing and one line.

| | Piece | Found by |
|---|---|---|
| 1 | It was an egg | exploring: the four carved stones, the shards |
| 2 | It came singing down the road | exploring: a road inside the ice of the Blue Stair, people still covering their ears |
| 3 | Seven people took its voice | exploring: the seven oldest cairns at Skerrow. The first regret anybody ever laid down |
| 4 | The voice is in the bells | meeting: Hesk hears it in the metal; or watch your dragon's mouth when a bell rings |
| 5 | It was kept | fighting: under Ashgrave, a wall where somebody marked its height every winter. The line never moves |
| 6 | Somebody let it go | meeting: Oda, or Marrin's roll of the dead |
| 7 | She is calling, not hunting | fighting and meeting: Ysolde's lantern sign, held up in the fog, and the fog stops |

An eighth place appears when the ring is full: your own letter. If its seal was broken early it said only "The bearer brings it. Let it be
put back", and nagged.
**The clue in plain sight.** From the first night the fog says one word in the captions. It is the part of your dragon's name that the
dragon has not told you yet (names are different in every game, `bond.js`). She has been calling it all along.

**The people** (each has a want, a secret and a memory of what you did)

| | Wants | Secret | Can end up |
|---|---|---|---|
| **Oda**, ringer of Tolven | to be forgiven by it before she dies | At nine years old she opened the irons, because it was crying with no sound. Sixty people burned. She knew it the moment you landed | ringer still; living alone in the gate at Ashgrave; or free of it |
| **Marrin**, captain | to know who burned Ashgrave; reads the roll every year | suspects Oda, and has never asked | your ally with eleven spears; or never opens the gate to you again |
| **Corvane**, bard | to finish the one song that matters | is paid by the Order. Every verse about you goes south in a letter | gone, and no more songs; or writes the Order one last lie for you |
| **Pim** | to be brave; to fly | answers her at the window at night, "so she's not worried" | loses his voice and signs; or keeps it. Never dies |
| **Sorrel Haight**, the other knight (whichever of the two you are not) | to bring you home alive | was told to kill you both, and has not decided | rival, dead, or the friend who rides beside you |

The Order of the Stopped Bell sent you: the broken ring on your shield is its sign, and the gap is the seventh who refused.
Ysolde, Noll, Isk, Hesk and Brannoch remember too, more lightly. A `ledger` holds what each person saw or heard of you; it changes their
greeting, face, price, help in a raid and whether they come when you need them.

**Choices that cost** (no "good" label, no undo, no warning beyond what people say)
1. **Each bell: take the note back, or let it learn.** Taking is at once and the bell never rings again: that place loses its ward, and
   you see it (Lowlantern moves out onto boats; the Walker stops for ever and trees grow on it; the Blue Stair thaws into a river).
   Learning means bringing the dragon to listen at dusk for several evenings and holding a worse night each time.
2. **Oda and Marrin:** tell, keep the secret, or bring Oda to tell it herself. Someone loses their place in Tolven or you lose a friend.
3. **Two fires, one dragon:** Pim walks into the fog the night a village burns. You reach one of them in time.
4. **Sorrel**, beaten and on the ground.
5. **The last night.** *Answer her:* the Unsaid come home at dawn and empty houses are lit again, the bells are dead metal, and the
   dragon goes up to her for a while. *Sing her to sleep:* the towns are safe, the dragon stays small-voiced, nobody comes back.
   *Give it back freely:* only if you never took a note by force and the people will say aloud what was done. The world carries on from each.

**The dragon grows** when it has both trust and voice. Five ages. The present flight feel is the middle of the range.

| Age | Looks | Flies | Fights |
|---|---|---|---|
| Stray | four fifths size, dull, scarred, holes in its wings, one broken horn, iron collar, rope for a saddle | quick, twitchy, short of breath above about 1,100 m | short coughing fire |
| Unchained (collar off, a scar right round the throat) | holes closing | first ability | bites and buffets on the ground |
| Grown | today's dragon and saddle | today's feel | today's fire |
| Voiced | horns and crest full, light in its seams when it sings | faster top end, holds the heights | white fire |
| Magnificent | bigger than today, wing veins lit, rindbronze harness | storms carry it | wild dragons answer it |

**What each note opens** (a new thing to do, and a place it reaches)

| Note | The dragon learns | Which opens |
|---|---|---|
| Grandmother | **Wingclap:** one great beat, from standing or in the air | shafts and narrow places it could not climb out of |
| Drowned Bell | **Long Breath:** dive under the lake | the church and the drowned street |
| Highwarden | **Storm-riding:** the storm carries it, lightning on call | the eye of the storm on Hallowtooth |
| Ash Tongue | **White Fire:** burns the quiet itself | doors of fog; the old road under the cloud below Longfall |
| Wandering Bell | **Stillness:** silent glide, snatch in the claws | hushwyrm nests |
| Blue Bell | **Answering:** wild dragons fly with you for a while | their ridge, and allies in a raid |
| Nobody's Bell | **Highsong:** thin air holds it | **the Hollow itself.** You can fly into the thing that has hung in the north since the first minute |

**Spells are taught by people.** New players start with sword, shield and Ember (also fewer buttons to learn at once). Hark from Oda,
Toll from the bell rope. New: **Name** (Marrin: say a name from the Book and that one stands beside you till light), **Held Breath**
(Ysolde: walk through fog unseen, still a fire), **Rise** (Brannoch: the word that lifts stones; roofs, ledges, a slam from above).

**One thing to chase, one thing nagging.** `thread`: one short line when it changes and at the top of the book, a glint on the horizon,
and the dragon turns its head that way. `nag`: one question under it in the book. Both can be ignored for ever. Never more than one of each.

**How it is told.** No line over about 20 words, no scene over about 20 seconds, never three lines without something to do. Things seen
come first (a wall of height marks), people second, captions last.

### Building it: five chapters (building order; pieces can be found in any order once their place is built)

1. **The Collar.** New opening, letter, stray dragon, `thread` and `nag`, the book's ring page, the ledger, Hark and Toll taught, a first night
   that teaches, the first bell and its choice, the collar comes off. Enemies that punish mashing. Pieces 1 and 4.
2. **The Drowned Street.** Lowlantern, Ysolde, Long Breath, underwater, Held Breath. Piece 7.
3. **The Gate.** Ashgrave and under it, Marrin and Oda, Name, White Fire, Sorrel in the air. Pieces 5 and 6.
4. **The High Cold.** Skerrow, the Walker, the Blue Stair, Hallowtooth, Rise, Corvane, the night of two fires. Pieces 2 and 3.
5. **The Hollow.** The letter, the way up, inside, the last night, and the world after.

Until a chapter is built its secret places stay shut in a way that fits the world (ice, water, a barred gate), and `thread` never points at one.

**Old saves.** A new save part, `story`. A save without it is marked `old`: it keeps its bells, armour, spells, fire, name pieces and every
place, and its dragon is never smaller-voiced or weaker than it was. The collar and the letter are noticed on the next flight. Bells
already rung stay rung and can be given back later. Test with: a fresh save, a save from today with two bells and fine armour, and one with all seven.
"Begin again" goes in the book, and hands over a code for the old game first.

**Done means, for every chapter:** played from a new save and from an old one, by touch at phone size and by keys at laptop size; every
new face and place looked at close up; every choice played each way with before and after pictures; the first two hours replayed from the
start; `EASY_VS_HARD.md` updated.

### Balance numbers: every one is a guess until played

| Number | First guess |
|---|---|
| Stray: size, beat strength, dive speed, turning | 0.80, 0.92, 0.90, 1.10 of today's |
| Magnificent: size, beat strength, dive speed | 1.15, 1.10, 1.15 of today's |
| Fire, first and last age | 1.8 s and 6 s (today 4.4 s) |
| Height where a young dragon tires | 1,100 m (the Rind is at 1,585 m) |
| Trust plus notes for each age | trust 1, 2, 4, 6 with 0, 1, 3, 6 notes |
| Dusks to learn a note by listening | 3, and that night's raid half as big again |
| Collar comes off | 35 to 45 minutes in |
| Bells or choices in the first two hours | 2 to 3 |
| Mashing the sword in the first raid | should win at about half health; in the fifth it should lose |
| Length of the whole story | not known. Do not quote one |

## Done and working

Checked by running it in a software-rendered browser and looking at pictures.
- **Flying, land, weather, day and night, water, fire that spreads and scorches.** Leaping off and being caught.
- **Four towns**, loaded nearest first while you fly.
- **Twenty people.** Nine named people talk (`talk.js`, `folk.js`); villagers have daily rounds. Distant bodies are simpler copies.
- **The forge scene** and the finer armour; it survives a reload.
- **Rindbronze** (`finds.js`): it rings when you fly near, and shows on the map once heard.
- **All seven bells** hang and can be rung (`bells.js`, `landmarks` built by `assets-src`), and the ring of lights fills as they are lit.
- **The Walker** (`walker.js`) and **drift-whales** at dusk (`whales.js`): both can be landed on and ridden.
- **Geese** (`birds.js`): two rafts sit on the lake and burst up when you skim them; a flying V leaves you a gap to slot into.
- **Small happenings** (`chances.js`), one at a time: a burning hayrick, a lost kite, a young dragon that races you, a stray lamb,
  two dead watch-fires that shorten that night's raid once lit. Weights and limits are in `K`.
- **Night** (`unsaid.js`, `director.js`): the Unsaid rise, raid villages (first raid about 20:24 on the first night), snuff lamps, and can be laid down;
  each gives its name. The Castellan of Ashgrave. Wild dragons by day, a hushwyrm by night. Being knocked down and waking.
- **Fighting on foot** has been played through with simulated taps at phone size, and with mouse and keys at laptop size (one night raid each: won by touch; the laptop run was cut off with one enemy left and no wounds).
- **Photo mode** (`photo.js`): "Stop and look" in the book, or P. The world freezes; drag, pinch, change the hour, keep the picture.
- **Fish** (`fish.js`): silverbacks leap where the lake is deep; a low pass and the dragon has one (heals it, and the bond grows).
- **Rest** (`rest.js`): "Sleep till light" / "Rest till evening" in the book. The night happens without you, raids included.
- **Background sound** (`src/audio/scape.js`). Until 25 December about fifteen ambience sounds existed and were never played.
- **Grass** (`veg.js`) bends in an arc, with gusts; over half of it stays within a few metres of the camera.
- **The eye**: exposure narrows when dragon fire lights the night; moonlight drains colour, lamplight keeps it.
- **First download** is 22.8 MB on a phone (measured live, 25 December).
- **Trailer** (97 s, 22 shots), at `/trailer/` on the live site; its files are in `site/trailer/`, copied in by `publish.sh`.

**Getting down on a phone** had two bugs, both fixed 25 December: the Land button never appeared (`hudTick` compared words with a button that
already held them), and Step down vanished when the dragon collapsed in a fight (`ui.js`). `lander.js` now finds dry, flat ground by itself,
or the back of the Walker or a whale. Checked by real taps at three phone shapes, from 15 starting points, by keyboard at laptop size, and on a whale's back.

The steering hint used to say "push up to go down", which was wrong: up climbs. Fixed 25 December.

## Not finished

- Swimming, and any weapon but the sword.
- Looks: cliffs are a little flat close up, grass texture stretches on steep slopes.
- Faces: every person was rebuilt and looked at close up on 25 December (`beard.py`; `loose=False` in `locks.py` for the knights).
  Left over: a faint stepped edge on the neck below the ear (needs a new head layout), hair tips that break into dots at 0.7 m
  (hair is cut out with a hard edge), a blurry helm on the Castellan up close.

## Not verified

- Frame rate, heat and memory on any real device. The user says an earlier version "runs smoothly"; nothing was measured.
- How anything sounds, by me. The user says "Sound is great".
- Hours-long play. The longest run is 20 minutes with a robot rider (`SECS=1200 node tools/checks/nights.mjs long`).
- Wolf kill, petting, the Unsaid that wander outside towns.

## What to do next

1. Wait for the user's yes to the story plan, then build chapter one.
2. Villagers' remarks ignore the time of day and repeat too soon (goes into chapter one).
3. Cliffs close up. Long play by real touch and keyboard.

## The trailer

`tools/trailer/shots.js` stages every shot inside the running game; `film.mjs` films it one frame at a time and writes down every
sound the game asks for; `words.mjs` draws the captions; `cut.py` joins the shots, rebuilds the sound and sets the music so that cuts
fall on its bars. `film.mjs preview` gives a few small frames per shot, `draft` a small moving cut, `final` the real thing
(about 3 seconds per frame here). `cut.py <shots folder> out.mp4` takes about four minutes. When a script jumps the clock, set `g.terr.shFull = true` and `g.clouds.fresh = true`, or the light is stale.

## Working on it

- Build for testing: `node tools/build.mjs --dev`, then `node tools/serve.mjs dist 8123`. After a fresh clone run `npm install` first.
- Publish: `OUT=<empty folder> tools/publish.sh "message"`. It builds, then force-pushes `gh-pages`, a branch that holds only the built game.
- Browser tools need `export NODE_PATH=$(npm root -g)`. `tools/shot.mjs` takes stills; `tools/play.mjs` plays with touches or keys (`FAST=20` speeds it up). Example scripts are in `tools/checks/`. `nights.mjs <name>` plays out one hard-to-reach event with no drawing, in seconds; `live.cjs <png>` checks the published page.
- `play.mjs` gives up on a step after 60 real seconds, so use `FAST=5` at phone size and `FAST=14` at laptop size.
- `tools/pilot.mjs` keeps one game open and plays it with real touches or keys, a few steps per request, and reports every line of text a
  player would have seen. `chat`, `mount`, `walk`, `to` and `fight` do the common things. This is the tool for play-testing chapters.
- Rendering here is slow: about 5 to 20 seconds per scripted step, so keep each run short.
- Phones fetch half-size textures from the `s/` folders. After changing a big texture run `python tools/half.py` (needs Pillow).
- Conventions: metres, +Y up, things face +Z, left is +X, north is −Z. WebP textures only.
- The old machine's scratch folder is not saved: the Python/Blender setup and raw downloads used by `assets-src/` must be fetched again.
- Commits so far use `mchoi95@users.noreply.github.com`; no private email address is in the repo.
