# People

Everybody in the valley: who they are as files, how their bones, faces and clips are named, how to use them, where the raw
material came from, and what is weak about them. Files live in `public/assets/people/`; the scripts that make them live in
`assets-src/people/`. Contact sheets to look at are in `assets-src/people/sheets/`.

Nothing here was made in Blender. Each person is a short description in `assets-src/people/lib/cast.py` (bones, face, skin,
hair, clothes, bearing) and the scripts turn that into a finished file.

## Files

| file | what it is |
|---|---|
| `manifest.json` | the list of everything below, with sizes, triangle counts, clip lengths, hit times, resting faces, tints and voices. Only people whose files exist are listed. |
| `anims.glb` | skeleton and clips only, no mesh. Every clip plays on every person. |
| `<id>.glb` | one person: near version and far version in the same file, sharing one skeleton |

Metres, +Y up, everyone faces **+Z**, origin on the ground between the feet. Meshopt compression, quantised, WebP textures only.

### Meshes inside a person

| mesh | material | notes |
|---|---|---|
| `head` | `head` | face, ears, neck, mouth, teeth, tongue. Has all 29 face shapes. 1024 px colour, normal, ORM |
| `eyes` | `eyes` | both eyeballs, weighted to `eye_l` / `eye_r`. The iris is a sunken cone, so it has real depth. 512 x 256 colour, shading from the lids already painted in |
| `cornea` | `cornea` | clear dome over each iris, for a wet highlight. Skip it if you do not want the extra draw |
| `facehair` | `hair` | brow hairs, lashes, beards. Has the same 29 face shapes, so set the same weights on it as on `head` |
| `hair` | `hair` | alpha-tested. 512 px wide colour + alpha |
| `body` | `body` | hands and forearms (hidden skin is deleted) |
| `cloth` | `cloth` | all clothes, one 1024 px set of colour, normal, ORM shared with `body` |
| `cloth_tint` | `cloth_tint` | villagers only: the main garment, painted in pale undyed wool so it can be coloured. Tints to use are in the manifest |
| `body_lod1` | `hair_lod1` | the whole person in about 3,000 triangles, one 768 x 512 picture, no face shapes. Alpha-tested |
| `cloth_tint_lod1` | `cloth_tint_lod1` | the same, for the tintable garment |

Vertex colour R is baked shade (1 = open, 0 = buried). ORM: R shade, G roughness, B metal.

**Two things to know when loading.** Positions are stored as whole numbers with the scale hidden in the skeleton's bind
matrices, so never call `skeleton.pose()` on these; `dequant()` in `src/dragon/rig.js` handles this kind of file. And show
either the near meshes or the `_lod1` meshes, not both.

## Bones

69 joints, the same names, order and rest pose for everybody. Names follow the Unreal mannequin, so the clip library needed no renaming.

```
root
  pelvis
    spine_01 > spine_02 > spine_03
      neck_01 > Head > eye_l, eye_r
      clavicle_l > upperarm_l > lowerarm_l > lowerarm_twist_l
                                           > hand_l > thumb_01..03_l, index_01..03_l, middle_01..03_l, ring_01..03_l, pinky_01..03_l
      clavicle_r > ... the same on the right
      cloak_l_01 > 02 > 03 > 04      cloak_m_01 > ... > 04      cloak_r_01 > ... > 04
    thigh_l > calf_l > foot_l > ball_l
    thigh_r > ...
```

- The left side is +X (the person's own left, when they face +Z).
- `eye_l`, `eye_r`: pivots at the centre of each eyeball. No clip moves them; aim them yourself. Rotate about the Head's up and right axes. Up to about 30 degrees sideways and 20 up or down looks natural.
- `cloak_*`: three hanging strands of four joints. Every clip already contains a baked cloth simulation for them, so cloaks move without any work. If you want live wind, overwrite these twelve joints after the mixer runs.
- `lowerarm_twist_*` is already filled in by every clip.
- People of different height are the same skeleton under a scale on the top node (`scale` in the manifest). Pim also has a larger head.

Four empty nodes for holding things (not joints, parent them or read their matrix):

| node | parent | use |
|---|---|---|
| `grip_l`, `grip_r` | hand | origin in the closed fist. +Y runs up the blade or shaft, +Z is the cutting edge |
| `sheath_hip` | pelvis | hilt up, blade hanging at the left hip |
| `sheath_back` | spine_03 | blade across the back |

## Faces

29 shapes, exactly these names, on `head` and `facehair`:

`blinkL blinkR browUpL browUpR browDownL browDownR browInnerUp squintL squintR cheekUpL cheekUpR noseWrinkle smileL smileR
frownL frownR jawOpen mouthPress mouthPucker mouthWide lipUpperUp lipLowerDown jawFwd jawSide aa ee oo mm ff`

- `aa ee oo mm ff` already include the jaw. If you add `jawOpen` on top of `aa`, keep the sum at or under about 1.
- Blinks close fully on every person. `blink` + `squint` together is fine.
- Each person's `rest` in the manifest is their resting face. Add it underneath whatever else is happening; without it they look like mannequins.
- Ready-made mixtures for smile, fear, grief and anger are in `expressions` in the manifest.
- Shapes are strong at 1. For ordinary talk, 0.4 to 0.7 is natural; keep brows moving a little.

## Clips

All at 30 frames a second, in place unless the manifest gives `travel` (x, z in metres moved by the end; subtract it or follow it).
`hits` are the seconds at which a blow lands, measured from the fastest moment of the blade tip. `speed` is the ground speed in
metres a second at which the feet do not slide.

| group | clips |
|---|---|
| standing | `idle` `idle_talk` `idle_arms_folded` `idle_torch` `idle_lantern` `idle_call` |
| moving | `walk` `walk_formal` `jog` `sprint` `crouch_idle` `crouch_walk` `carry_walk` `push` `swim_idle` `swim` |
| sitting | `sit_enter` `sit_idle` `sit_talk` `sit_exit` |
| sword | `sword_idle`, `sword_a` > `sword_a_rec`, `sword_b` > `sword_b_rec`, `sword_c`, `sword_heavy` (four blows), `sword_dash` |
| shield | `block` `block_idle` `block_hit` `shield_bash` |
| magic | `spell_enter` > `spell_idle` > `spell_shoot` > `spell_exit` |
| hurt | `hit_chest` `hit_head` `hit_knockback` `death` `get_up` |
| moving about | `dodge` `jump_start` `jump_loop` `jump_land` `climb_up` `throw` `pickup` `interact` `consume` |
| work | `kneel_fix` `farm_harvest` `farm_plant` `farm_water` `chop` `kneel_bell_pull` |
| talk with the hands | `talk_open` `talk_point` `talk_shrug` `talk_heart` `yes` `no` `wave` `lantern_sign` `pet_dragon` `dance` |
| on the dragon | `mount` `ride_idle` `ride_low` `ride_left` `ride_right` `ride_back` `ride_look_back` `ride_pat` `ride_cast` `ride_sword` `ride_leap` |
| in the air | `freefall` `freefall_dive` `reach_up` |
| the Unsaid | `unsaid_idle` `unsaid_walk` `unsaid_scratch` |

The sword clips end in the follow-through: play the `_rec` clip to come back to guard, or go straight into the next blow for a combination.

### Riding

For every `ride_*` clip and `mount`, the root is **the seat**, not the ground. Put the person's origin at the lead's saddle point
(0, 3.52, 1.98 on the dragon) with no rotation. The hands were fitted to the two horns at (+-0.165, 0.468, 0.672) from the seat
and the feet hang at (+-0.655, -0.285, 0.06).

- The stirrup rings on the present saddle, at about (+-0.77, -0.75, 0.12) from the seat, are out of reach of a rider 1.75 m tall. Raise and narrow them to about (+-0.66, -0.38, 0.08) and the feet will sit in them.
- `mount` starts with the rider hanging on the dragon's left flank, 0.80 m out and 0.42 m below the seat, and ends exactly in `ride_idle`.
- `ride_leap` pushes off at its hit time. After it, move the person into the world and play `freefall` (pelvis 1 m above its root).
- `ride_left`, `ride_right`, `ride_back` are poses to blend in with the dragon's roll and pitch, over `ride_idle`.

## The knight

- `rider_a` and `rider_b` are the player: worn steel, mail and a road-stained red surcoat. `rider_a_fine` and `rider_b_fine` wear the
  finer harness Hesk the smith makes from three pieces of rindbronze (`Finds.suit` in `src/world/finds.js`). `?suit=fine` starts in it.
- `src/game/me.js` puts the chosen model on the saddle and on foot, and swaps it when the suit changes.
- The Unsaid and the Castellan are people too, drawn with their own material in `src/life/unsaid.js`.

## Making them again

```
python assets-src/people/lib/anims.py             all clips (about four minutes); add names to redo only those
python one.py oda                                 one person, to a raw file (about forty seconds)
python lib/lod.py raw/oda.glb raw/oda_lod1.glb raw/oda_all.glb     far version, put into the same file
node lib/pack.mjs raw/oda_all.glb oda.glb 7600    clothes cut to 7,600 triangles, quantised, compressed
python lib/manifest.py                            rewrites manifest.json from what is there
```

The scripts expect the source material below in a scratch folder (paths at the top of `lib/mhlib.py`), and Python with numpy,
scipy, numba, Pillow and embreex. `preview/` is a small viewer that takes the pictures.

How a person is built: the CC0 body is shaped by its own sliders, moved onto the shared skeleton and given its face shapes from
the CC0 expression units (jaw, eyelids and lips are reworked by my scripts). The head is cut out and re-laid at about 6,400
triangles with its own 1024 px picture: the photographed skin with its baked light removed, then pores, wrinkles by age,
freckles, scars, stubble, wind-burn, grime and brow hairs drawn in, with matching height and roughness. Clothes are grown from the
body surface, given folds by a small cloth solver, and baked. Hair is a fitted shell of drawn strands with loose cards over it.
Beards (`lib/beard.py`) are some 400 narrow, tapering locks that lean together in clumps, over a darker layer near the skin; the
moustache is combed over the lip, and the cheek line ends in single hairs, one triangle each, then in stubble drawn on the skin.
Brows are drawn on the skin with single hairs along the ridge. Two things matter for how hair looks in the game: a card must face
the side it is lit from (`merge` in `lib/hair.py` sees to that), or its back turns up as a blue flake, and the game cuts hair out
hard, with no soft edges, so anything thinner than about a millimetre breaks into dots at arm's length.
A known weak spot: a few faces under the jaw share picture space with the nape (piece 3 in `lib/headtopo.py`), so a faint stepped
edge can show below the ear at arm's length, most clearly on Noll. The cure is a new head layout, which means building everybody again.

## Where the material came from

| used for | source | author | licence |
|---|---|---|---|
| body shape, face shapes, teeth, tongue, joint positions | MakeHuman base mesh, targets, expression units and rig, https://github.com/makehumancommunity/makehuman and https://github.com/makehumancommunity/mpfb2 | the MakeHuman team | CC0 1.0 for the bundled assets (section C of their LICENSE.md) |
| starting point for skin colour | the photographic skins bundled with MakeHuman (Debian package makehuman-data 1.1.1) | the MakeHuman team | CC0 1.0, see note |
| 61 of the clips | Universal Animation Library and Universal Animation Library 2 (Standard), https://quaternius.com | Quaternius | CC0 1.0 |
| wool | Poly Wool Herringbone, https://polyhaven.com/a/poly_wool_herringbone | colormass, Rico Cilliers | CC0 1.0 |
| felt | Caban, https://polyhaven.com/a/caban | colormass, Rico Cilliers | CC0 1.0 |
| linen, quilting | Rough Linen, https://polyhaven.com/a/rough_linen | colormass, Rico Cilliers | CC0 1.0 |
| sacking | Hessian 230, https://polyhaven.com/a/hessian_230 | colormass, Rico Cilliers | CC0 1.0 |
| leather | Fabric Leather 02, https://polyhaven.com/a/fabric_leather_02, and Brown Leather, https://polyhaven.com/a/brown_leather | Rob Tuytel | CC0 1.0 |
| suede | Scuba Suede, https://polyhaven.com/a/scuba_suede | colormass, Rico Cilliers | CC0 1.0 |
| plate and buckles | Rusty Metal 02, https://polyhaven.com/a/rusty_metal_02 | Rob Tuytel | CC0 1.0 |
| fleece | Curly Teddy Natural, https://polyhaven.com/a/curly_teddy_natural | colormass, Rico Cilliers | CC0 1.0 |
| light in the preview pictures only, not shipped | Kloofendal Overcast (Pure Sky), https://polyhaven.com/a/kloofendal_overcast_puresky | Greg Zaal | CC0 1.0 |

Everything else (faces as individuals, hair, clothes, patterns, eyes, mail, riding and talking clips, props) was made for this game.
CC0 asks for no credit; it is given anyway.

**Licence note.** The old Debian package that holds the skins carries a copyright file from 2015 which puts its data under GPL-3
"or MakeHuman output exception", the exception being that anything made with it is CC0. The project's present licence says the
bundled assets themselves, textures named among them, are CC0. Both readings allow what is done here. Anyone selling this should
still read the two texts.
