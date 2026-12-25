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
- **Night** (`unsaid.js`, `director.js`): the Unsaid rise, raid villages (first raid about 20:24 on the first night), snuff lamps, and can be laid down;
  each gives its name. The Castellan of Ashgrave. Wild dragons by day, a hushwyrm by night. Being knocked down and waking.
- **The eye**: exposure narrows when dragon fire lights the night; moonlight drains colour, lamplight keeps it.
- **Trailer tools** in `tools/trailer/`: see below.

## Not finished

- **Bells**: only two of seven hang in the game (Grandmother in Tolven, Ash Tongue in Ashgrave). The other five need their places:
  `public/assets/places/wilds.glb` holds only the pieces in `buildings/bells_places.py` and is not in the places manifest;
  `landmarks.py` and `rind.py` were never written. `wilds()` in `src/world/towns.js` lists the object names the game expects.
  The trailer's last shot shows the whole ring lit, which players cannot reach until this is done.
- **Creatures**: driftwhale, walker, birds, fish are missing (hart, wolf, sheep, hoarback exist).
- Feeding and resting, photo mode, choosing a rider in the book, background ambience in the wild.
- First download is above the 25 MB target.
- Looks: rock is brick-like close up, grass smears at speed, Corvane's moustache, some hairlines.

## Not verified

- Frame rate, heat and memory on any real device. The user says an earlier version "runs smoothly"; nothing was measured.
- How anything sounds. Nobody has reported back on sound.
- Long play sessions, wolf kill, petting, villagers' whole day, laptop play by keyboard, touch combat on a real phone.

## What to do next

1. Fold in what the user says about the knight, the night enemies and the trailer. Ask about sound: they have not mentioned it.
2. Hang the other five bells (build the wild places), then the whales and the Walker.
3. Long play sessions at phone and laptop sizes; bring down the first download.

## The trailer

`tools/trailer/shots.js` stages every shot inside the running game; `film.mjs` films it one frame at a time and writes down every
sound the game asks for; `words.mjs` draws the captions; `cut.py` joins the shots, rebuilds the sound and sets the music so that cuts
fall on its bars. `film.mjs preview` gives a few small frames per shot, `draft` a small moving cut, `final` the real thing
(about 3 seconds per frame here). When a script jumps the clock, set `g.terr.shFull = true` and `g.clouds.fresh = true`, or the light is stale.

## Working on it

- Build for testing: `node tools/build.mjs --dev`, then `node tools/serve.mjs dist 8123`. After a fresh clone run `npm install` first.
- Publish: `OUT=<empty folder> tools/publish.sh "message"`. It builds, then force-pushes `gh-pages`, a branch that holds only the built game.
- Browser tools need `export NODE_PATH=$(npm root -g)`. `tools/shot.mjs` takes stills; `tools/play.mjs` plays with touches or keys (`FAST=20` speeds it up). Example scripts are in `tools/checks/`; some hold paths from the old machine.
- Rendering here is slow: about 5 to 20 seconds per scripted step, so keep each run short.
- Conventions: metres, +Y up, things face +Z, left is +X, north is −Z. WebP textures only.
- The old machine's scratch folder is not saved: the Python/Blender setup and raw downloads used by `assets-src/` must be fetched again.
- Commits so far use `mchoi95@users.noreply.github.com`; no private email address is in the repo.
