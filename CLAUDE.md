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

Their answers so far: title and repo name "The Hollow Sky"; phone is an iPhone from 2022 or newer; publish flying early, send the link, keep building and fold in their notes as they arrive. The link has been sent. Feedback so far: "It runs smoothly", and the knight request below.

## The knight (the user's latest request, 25 December)

"It runs smoothly, can you make the main character a knight (could be progression, but have the knight in the trailer)."
What was decided: you are a knight from the first second, in worn steel with a road-stained red surcoat (`rider_a`, `rider_b`).
Three pieces of rindbronze taken to Hesk the smith earn a finer full harness (`rider_a_fine`, `rider_b_fine`; `Finds.suit`).
The trailer uses the fine harness. `?suit=fine` starts in it.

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

The steering hint used to say "push up to go down", which was wrong: up climbs. Fixed 25 December.

## Not finished

- Swimming, and any weapon but the sword.
- Looks: cliffs are a little flat close up, grass texture stretches on steep slopes.
- Faces: every person was rebuilt and looked at close up on 25 December (`beard.py`; `loose=False` in `locks.py` for the knights).
  Left over: a faint stepped edge on the neck below the ear (needs a new head layout), hair tips that break into dots at 0.7 m
  (hair is cut out with a hard edge), a blurry helm on the Castellan up close.

## Not verified

- Frame rate, heat and memory on any real device. The user says an earlier version "runs smoothly"; nothing was measured.
- How anything sounds, the trailer and the goose calls included. Nobody has reported back on sound.
- Hours-long play. The longest run is 20 minutes with a robot rider (`SECS=1200 node tools/checks/nights.mjs long`).
- Wolf kill, petting, the Unsaid that wander outside towns.

## What to do next

1. Ask about sound: the user has not mentioned it. Fold in what they say about the knight, the night and the trailer.
2. Cliffs close up.
3. Long play by real touch and keyboard.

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
- Rendering here is slow: about 5 to 20 seconds per scripted step, so keep each run short.
- Phones fetch half-size textures from the `s/` folders. After changing a big texture run `python tools/half.py` (needs Pillow).
- Conventions: metres, +Y up, things face +Z, left is +X, north is −Z. WebP textures only.
- The old machine's scratch folder is not saved: the Python/Blender setup and raw downloads used by `assets-src/` must be fetched again.
- Commits so far use `mchoi95@users.noreply.github.com`; no private email address is in the repo.
