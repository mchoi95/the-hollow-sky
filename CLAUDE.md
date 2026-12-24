# The Hollow Sky: handover

An original 3D dragon-riding game for the browser: phone first (touch), richer on a laptop, progress saved in the browser.
Written 24 December 2026, when the user asked for work to stop here, be written up, saved to GitHub, and then to wait.

- Repo: https://github.com/mchoi95/the-hollow-sky (`main` = source, `gh-pages` = the published game)
- Live: https://mchoi95.github.io/the-hollow-sky/ — built from commit `c3336b4`, which is **older than `main`**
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

Their answers so far: title and repo name "The Hollow Sky"; phone is an iPhone from 2022 or newer; publish flying early, send the link, keep building and fold in their notes as they arrive. The link has been sent. No feedback has come back yet.

## Done and working

Checked by running it in a software-rendered browser and looking at screenshots.
- **Flying**: takeoff, dives, skimming, landing, fire, roar; leaping off and being caught (tested once from about 520 m).
- **The land**: 6 km country, lake, rivers, cloud sea, weather, day and night, woods, burning and scorch marks.
- **Phone layout**: steering, landing, stepping down, running on foot, the book (map and settings pages).
- **Tolven**, with lamps, chimneys, and roofs that burn and are rebuilt.
- **On `main` but not live**: Lowlantern, Skerrow and Ashgrave, laid out and photographed. The nearest town loads first and the others while you fly. The game starts and flies with this.
- **Rider**: seated, running, sword swings, face. **Animals**: deer and wolves seen in the game. **Sound**: 283 files. **Saving**: written, see below.
- `CREDITS.md` and `public/licences.txt`.

## Half-finished

**Written, but not connected to the game and never run.** They parse; nothing imports them:
- `src/life/talk.js`: conversations for nine named people, passing remarks, lantern signs
- `src/life/folk.js`: daily routines, talking camera, reactions, the bard's song, a boy petting the dragon
- `src/world/bells.js`: the seven bells and what happens when all have rung
- `src/world/finds.js`: rindbronze pieces, carved stones, the dragon's gifts, laying a stone

To connect them, create each in `World.boot()` (`src/world/world.js`) after `Names` and `Deeds`, call `update(dt)`, and set `g.answers` and `g.wonders`. They also expect things that do not exist yet:
- `g.flags` before `Finds`; `g.ui.beat()`; `mus.duck()`; `people.tidy()`
- `dragon.bow`, `comp.hold`, `F.agile`, `breath.deep` and `dragon.tack` are set but nothing reads them
- caption styles `bark`, `song`, `sign` and `body.talking` in `public/ui.css`
- `folk.js` reads `C.tints`; the people manifest calls it `tint` (three colours each)

**Assets**
- People present: rider_a, rider_b, oda, hesk, marrin, pim, folk_1, folk_2, folk_4. Missing: corvane, teal, noll, brannoch, isk, folk_3, unsaid, unsaid_shield, castellan, and every prop, so the sword is invisible.
- `public/assets/places/wilds.glb` holds only the pieces in `buildings/bells_places.py`, and is not in the places manifest, so the game does not show it. `landmarks.py` and `rind.py` were never written. `wilds()` in `src/world/towns.js` lists the object names the game expects.
- Creatures present: hart, wolf, sheep, hoarback. Missing: driftwhale, walker, birds, fish.

**Not started**: `unsaid.js` (night enemies and the Ashgrave captain), `director.js` (raids, whales, events), the Walker, wild dragon territories, feeding and resting, photo mode, choosing a rider in the book, background ambience, trailer, `EASY_VS_HARD.md`.

## Broken or doubtful

- `src/world/drakes.js` raid mode calls `snuff(V, this)`; `villages.snuff` now takes `(x, y, z, r, k)`. Nothing starts a raid yet, so it does not show.
- `src/life/beasts.js` asks for `creatures.json` (a harmless 404); the file is now `creatures/manifest.json`.
- First download is about 30 MB, against a 25 MB target.
- Looks: rock is brick-like up close, grass has streaks, dotted highlights on the wing bones and tail, soft clouds, the rider's hands sit off the pommel, the Blue Stair needs its frozen fall.
- Faces: Corvane's moustache looked pasted on, some locks and ear edges are rough. Not every face has been reviewed close up.
- The helpers were stopped mid-task and their last changes have not been reviewed. All asset files open and all scripts parse.

**Not verified**
- Frame rate, heat and memory on any real phone or graphics chip. This machine has none.
- How anything sounds: nobody has listened. Safari audio looping is also untested.
- A full save and reload, a wolf hunt ending in a kill, fighting on foot against real enemies, laptop play by keyboard, long play sessions.
- Any face or creature changed after `c3336b4`, inside the game.

## What to do next

1. Fold in whatever the user says about the live version, especially smoothness and sound on their iPhone.
2. Connect `folk`, `bells` and `finds`, fix the mismatches above, and test each in the browser.
3. Finish the missing people, props, wild places and creatures.
4. Write the night enemies and the director, then the Walker, whales and wild dragons.
5. Review every face up close; long play sessions at phone and laptop sizes; bring down the first download.
6. Publish again, then the trailer and `EASY_VS_HARD.md`.

## Working on it

- Build for testing: `node tools/build.mjs --dev`, then `node tools/serve.mjs dist 8123`. After a fresh clone run `npm install` first.
- Publish: `OUT=<empty folder> tools/publish.sh "message"`. It builds, then force-pushes `gh-pages`, a branch that holds only the built game.
- Browser tools need `export NODE_PATH=$(npm root -g)`. `tools/shot.mjs` takes stills; `tools/play.mjs` plays with touches or keys (`FAST=20` speeds it up). Example scripts are in `tools/checks/`; some hold paths from the old machine.
- Rendering here is slow: about 5 to 20 seconds per scripted step, so keep each run short.
- Conventions: metres, +Y up, things face +Z, left is +X, north is −Z. WebP textures only.
- The old machine's scratch folder is not saved: the Python/Blender setup and raw downloads used by `assets-src/` must be fetched again.
- Commits so far use `mchoi95@users.noreply.github.com`; no private email address is in the repo.
