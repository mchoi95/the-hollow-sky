# Creatures

The wild (and half-tame) animals of the valley: what the files are, how to use them, how they move, and what is weak about
them. Files live in `public/assets/creatures/`; the scripts that make them live in `assets-src/creatures/`. Contact sheets to
look at are in `assets-src/creatures/sheets/`.

Everything here is made by our own scripts. **Nothing was downloaded**, so there is no licence list: no scans, no bought
models, no photographs. The designs are ours.

Made as model files here: hart, wolf, sheep, hoarback.
Built in code when the game starts, so they have no file: the drift-whales (`src/life/whales.js`), the Walker (`src/life/walker.js`),
the great grey geese (`src/life/birds.js`) the silverback fish that leap on the lake (`src/life/fish.js`)
and the wild dragons (`src/world/drakes.js`).

## Who they are

- **Hart.** A red-deer stag, 1.27 m at the shoulder, 2.6 m to the top of the antlers. The antlers are pale with bronze in the grain, and the two beams almost
  close into a ring over the head, with the tines standing off it like rays. A pale crescent on the forehead.
- **Wolf.** A fell wolf: narrow, long in the leg, all shoulder. A stiff dark ridge of mane runs from the skull to the middle
  of the back. Amber eyes. 0.93 m at the shoulder, a little over 1 m with the mane.
- **Sheep.** A hill sheep: dark speckled face, horns that go round one and a quarter times, a rough grey fleece nearly to the
  knee, and a faded red ownership mark on the rump. 0.74 m at the shoulder, fleece and all.
- **Hoarback.** The herders' beast from Skerrow, 4.5 m at the hump. Hair to the knees, brown below and hoar-white on the back,
  moss growing on the hump. The horns lie low and wide like a yoke (about 5 m across, tip to tip) with more moss, hanging lichen, rag
  ties and four sets of wind-chimes: two of bronze pipes, one of bone, one of slate. The ties are not the same on both sides;
  people did it by hand.

## Files

| file | what it is |
|---|---|
| `manifest.json` | sizes, triangle counts, bone names, clip lengths and speeds, eye / jaw / head bones, for every creature that exists |
| `<name>.glb` | all levels of detail and all clips, sharing one skeleton. No pictures inside |
| `<name>_a.webp` | colour (sRGB). Alpha is the cut-out for the hair |
| `<name>_n.webp` | red and green: surface bumps (y up, as in glTF). Blue: roughness |

Metres, +Y up, facing **+Z**, origin on the ground between the feet. Meshopt compression, quantised.

Meshes are called `<name>_lod0`, `<name>_lod1`, `<name>_lod2`. Show one at a time. They share the same two pictures; `lod2` uses
its own small patch of them. `lod_distance` in the manifest is a suggestion for when to switch, in metres, for a 1080p screen.

Vertex colour: **R** baked shade (1 open, 0 buried). **G** what the surface is, stored as number / 16: coat 0, horn 1, eye 2,
lid 3, ear 4, tooth 5, mouth 6, tied-on things 7, hair card 8. **B** how far along a hair card we are, 0 at the root and 1 at the
tip, for wind.

## Things to know when loading

1. **Do not flip normals on back faces.** The hair is made of flat cards seen from both sides, and their normals point out of
   the body on purpose. With flipping, hair seen from behind goes black (moss tufts and mane tips first). In our `surface()` that
   is `side: DoubleSide, noFlip: true, alphaTest: 0.5, nrmRough: true, vc: true`.
2. Never call `skeleton.pose()`. Positions are stored as whole numbers with the scale hidden in the bind matrices.
   `dequant()` in `src/dragon/rig.js` handles this kind of file.
3. The hair is alpha-tested, never blended. Far away, mip-mapping eats the thin tips; raising alpha a little with the mip level
   stops it (see the `alphatest` line in `assets-src/creatures/preview/viewer.js`).
4. The wolf and the hoarback are modelled with the mouth **open**. Every clip closes it. If you ever show one with no clip
   playing, turn the `jaw` bone by `jaw_closed_degrees` around x.
5. Eyes want to stay glossy: take the roughness from the picture and do not add fuzz or sheen to kind 2.

## Bones

Every bone rests in line with the world axes, so a turn around +x always means nose down, or foot back. All four animals use the
same names: `root, hips, spine1, spine2, ribs, chest, neck1..3, head, jaw, ear_l/r, eye_l/r, lid_l/r, tail1..`, front legs
`fl_scap, fl_upper, fl_lower, fl_cannon, fl_foot` and hind legs `hl_thigh, hl_shank, hl_cannon, hl_foot`, each with `_l` or `_r`.

- `ribs` carries the breathing (it is scaled) and the bounce of fleece and hair.
- `lid_l/r` close by turning around `lid_axis` from the manifest (mirror x for the right side, and turn the other way).
- `eye_l/r` are not used by the clips, so code can use them to make an animal look at something. Keep it under 20 degrees.
- The hoarback also has `skirt_l/r` (the hair curtain on each flank), `beard`, and `chime1_l/r`, `chime2_l/r`. The chime bones
  sit where the sound should come from.

## Clips

Clips stay in place; move the animal yourself at the speed given. If you play a gait faster or slower, scale the speed with it.

| creature | clip (seconds, ground speed) |
|---|---|
| hart | idle 8.0, graze 6.0, look 4.5 once, walk 1.14 at **1.16 m/s**, trot 0.65 at **3.1 m/s**, run 0.46 at **10.0 m/s**, die 3.2 once |
| wolf | idle 7.0, stalk 1.5 at **0.62 m/s**, trot 0.48 at **3.2 m/s**, run 0.42 at **9.2 m/s**, bite 1.0 once, hit 0.6 once, howl 5.0 once, die 2.7 once |
| sheep | idle 8.0, graze 6.0, walk 0.86 at **0.80 m/s**, run 0.40 at **5.6 m/s**, die 2.4 once |
| hoarback | idle 12.0, graze 10.0, walk 2.6 at **0.98 m/s**, rumble 7.0 once, lie 10.0, lie_down 5.6 once |

`lie` is the resting loop. `lie_down` gets it there from standing; play it backwards to stand up. The wolf's teeth meet at about
0.45 s into `bite`. The hoarback's call sounds from 1.5 to 5.0 s in `rumble`, then it shakes its head and the chimes ring until
about 6.5 s. The wolf's `trot`, the sheep's `die` and the hoarback's `lie_down` were not asked for; they fill gaps the game has.

## How they are made

`assets-src/creatures/<name>.py` describes one animal: its shape as a sculpt made of soft solids, its skeleton, how the coat lies
and what colour it is, where hair cards grow, and its clips. The shared tools are in `lib/`:

1. the sculpt is turned into a surface and thinned to the triangle budget, with more kept for the head and feet;
2. bone weights are spread by heat from bones that can see the skin;
3. the surface is laid out flat, and tens of thousands of locks of hair are laid over it like shingles along the lie of the coat.
   That gives the colour, the bumps and the roughness;
4. hair cards are planted where the coat breaks the outline: mane, chest, tail, fleece, skirts;
5. feet are put on the ground first and the legs are solved to reach them, so a planted foot moves back at exactly the ground speed.

To rebuild: `python make.py wolf`, then `python look.py wolf` for the sheets and the foot test, then `python manifest.py`.
`make.py wolf anim` redoes only the clips. It needs numpy, scipy, numba, scikit-image, xatlas, meshoptimizer, fast-simplification and
Pillow. The scratch paths at the top of `lib/pipeline.py`, `look.py`, `manifest.py` and `preview/render.mjs` point at the machine this
was made on.

