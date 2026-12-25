# Places and nature: what is here and how to use it

Everything is in `public/assets/places/` and `public/assets/nature/`. Each folder has a `manifest.json`, which is the
source of truth: file, node names, bounds, triangle counts, collision, doors, lights, smoke and fire points. The tables
here are generated from it.

Delivery state: **nature done, Tolven done** (houses with burnt variants, hall, forge, stalls, well, shrine, casting pit,
walls, gate, tower, quay, props, bells). Still to come: the other bell settings, Skerrow, Lowlantern, Ashgrave, wilderness.

## Conventions
- Metres, +Y up, fronts face **+Z**, origin at ground contact in the middle of the footprint. Walls go 0.3 to 1 m below
  y=0 so a gentle slope does not open a gap. Exceptions are in the `note` of each object (quay pieces: y=0 is the **water
  surface**; hanging things: y=0 is the hanging point; casting pit: floor at -1.65 m).
- Node names are `<object>_lod0` and `<object>_lod1`. Burnt houses are separate objects `<house>_burnt`, same origin and
  footprint, so a raid can swap one for the other in place. Every node transform is identity: geometry can be merged or
  instanced without looking at the node matrix.
- Manifest object: `file, nodes{lod0,lod1}, tris{lod0,lod1}, bounds, footprint, height, collision[], walkable[], anchors[], materials[], note`.
- Collision is in local space: `box {center, half, yaw}` and `cylinder {base, radius, height}`. `walkable` has
  `rect {center, half[x,z], yaw}` at floor height and `ramp {a, b, width}`. Houses are one solid box unless burnt; burnt
  houses, the forge, gatehouse passage, boat shed and the tower's ground floor can be walked into.
- Anchors: `door` (0.6 m in front of the leaf, facing out, with width and height), `window` (size), `light`, `smoke`, `fire`,
  `forge_fire`, `ember`, `torch`, `banner`, `mooring`, `bell_pivot`, `rope_top`, `relief`, and a few obvious one-offs.

## Buildings: one shared material set
`places/materials.json` lists 15 layers. All are 1024 px WebP: albedo (sRGB), normal (OpenGL, +Y up), ORM (R occlusion,
G roughness, B metal). They are made to go in a texture array, so a whole town is one material.
Building GLBs hold **no textures**, only material names `mat_stone`, `mat_block` and so on.
- UVs are already in tile units: sample directly, repeat wrapping. `carving` and `cloth` are atlases (UVs inside 0..1).
- Vertex colour: **R** baked ambient occlusion, **G** moss, damp and grime (0..1), **B** glow mask for window panes, lanterns
  and embers, **A** 1.
- Glow: multiply B by something like `smoothstep(.012,.045, albedo.g)` so the lead lattice of the windows stays dark.
  In the preview 0.008 by day and 1.5 at night looked right with a warm (1, .52, .18).
- Moss: blend towards a dark olive where G is high, a little more on bright parts of the albedo (`preview/page.js`, `kind=='place'`).
- 15 layers x 3 maps at 1024 is roughly 250 MB of GPU memory uncompressed with mipmaps. **On a phone load them at 512**
  (about 63 MB), or drop occlusion and pack normal.xy + roughness + metal into one map.

## Tower and bells
`grandmother_tower` has no bell in it. Put `bell_grandmother` at its anchor `bell_pivot` (origin = axle, swing about x),
`bell_grandmother_clapper` at that bell's own anchor `clapper`, and `bell_rope` at `rope_top` (17.2 m, origin at the top).
Inside, four carved panels (anchor `relief`, `panel` 1 to 4) tell the shell story in pictures. The ground floor is walkable
through the front door; the player stands at `ring_spot`. `bell_big` is the plain great bell for the other six.

## Nature
- Foliage: alpha test about 0.42 to 0.45, double sided. **Do not flip normals on back faces**: they are bent out from the crown on purpose.
- Vertex colour: R occlusion, G branch flutter, B trunk sway (0 at the ground).
- `impostors.json`: 8 views per tree, 256 px cells, view convention written in the file.
- Terrain: `terrain/terrain.json`, 8 layers, each `_ah` (albedo + height in alpha) and `_nra` (normal.xy, roughness, occlusion).

## Objects in places/
<!-- table:start -->
| Object | File | Footprint x*z, height (m) | LOD0 / LOD1 tris | Doors at (x,y,z) | Other points | Note |
|---|---|---|---|---|---|---|
| `ash_wall` | ashgrave.glb | 9.6 x 2.4, 7.4 | 854 / 72 | - | - | 9.6 m along x, outside +z, wall walk at 5.6 m; foot -2.5 m |
| `ash_wall_stair` | ashgrave.glb | 9.6 x 4.2, 7.6 | 1650 / 144 | - | stair_foot 1, stair_head 1 | as ash_wall, with a stair on the inner side (-z) |
| `ash_wall_broken` | ashgrave.glb | 9.8 x 4.8, 5.8 | 1899 / 174 | - | low_top 1 | 9.6 m, no walk |
| `ash_wall_breach` | ashgrave.glb | 9.6 x 11.0, 4.7 | 2225 / 192 | - | breach 1 | 9.6 m, gap 4.6 m wide you can walk through over rubble |
| `ash_tower_tall` | ashgrave.glb | 11.4 x 12.0, 27.9 | 3339 / 636 | - | perch 1, smoke 1 | blocked door at +z |
| `ash_tower_broken` | ashgrave.glb | 10.9 x 11.6, 14.2 | 2202 / 305 | - | perch 1 | blocked door at +z |
| `ash_tower_fallen` | ashgrave.glb | 21.4 x 20.3, 10.3 | 3319 / 499 | - | perch 1 | wreckage lies towards +x +z |
| `ash_gate` | ashgrave.glb | 16.9 x 13.6, 12.6 | 8528 / 1375 | (0, 0, 5.3) | portcullis 1, perch 1 | gatehouse 16.4 m wide; portcullis half down, 1.95 m clear under it |
| `ash_hall` | ashgrave.glb | 28.1 x 14.4, 15.1 | 9097 / 2211 | - | hall_door 1, perch 1 | 27 x 12.5 m, walk-in, door in the +z wall |
| `ash_hall_inside` | ashgrave.glb | 24.8 x 10.4, 9.0 | 3710 / 627 | - | ember 2, seat 1, light 1 | arches, fallen timbers, high table; same transform as ash_hall |
| `ash_bell_platform` | ashgrave.glb | 11.4 x 13.7, 7.3 | 2631 / 444 | - | bell_pivot 1, ring_spot 1, light 1, relief 2 | terrace +2.2 m, stair at +z; hang bell_big at bell_pivot |
| `ash_garrison` | ashgrave.glb | 11.1 x 5.2, 2.9 | 2819 / 820 | - | garrison 1 | planted spears and shields, no collision |
| `ash_stable` | ashgrave.glb | 12.5 x 6.4, 4.0 | 1852 / 495 | - | ember 2 | back (-z) goes against a wall |
| `ash_banner` | ashgrave.glb | 1.2 x 1.3, 6.4 | 225 / 38 | - | - |  |
| `ash_paving` | ashgrave.glb | 19.0 x 19.0, 0.1 | 648 / 128 | - | - | 17 m patch, sinks at the edge |
| `ash_rubble_a` | ashgrave.glb | 7.6 x 5.7, 1.3 | 1054 / 92 | - | - |  |
| `ash_rubble_b` | ashgrave.glb | 4.2 x 3.5, 1.3 | 774 / 80 | - | - |  |
| `ash_heap` | ashgrave.glb | 5.9 x 5.3, 0.7 | 574 / 56 | - | ember 1 |  |
| `bell_grandmother` | bells.glb | 5.4 x 3.6, 1.8 | 3311 / 676 | - | clapper 1 | 3 m bell with headstock, straps and rope wheel; origin on the axle, swing about x |
| `bell_grandmother_clapper` | bells.glb | 0.6 x 0.6, 0.0 | 169 / 87 | - | - | hang at bell_grandmother anchor clapper |
| `bell_big` | bells.glb | 2.8 x 2.7, -0.4 | 2026 / 510 | - | clapper 1 | plain great bell for the other six; origin at the hanging point |
| `bell_big_clapper` | bells.glb | 0.5 x 0.5, 0.0 | 169 / 87 | - | - | hang at bell_big anchor clapper |
| `bell_small` | bells.glb | 1.2 x 1.0, 0.2 | 1440 / 411 | - | - | 0.9 m bell on a short beam; origin on the beam |
| `bell_rope` | bells.glb | 0.1 x 0.1, 0.0 | 219 | - | - | 17.2 m rope with woollen grip, origin at the top |
| `low_house_a` | lowlantern.glb | 7.8 x 10.0, 7.9 | 9682 / 1743 | (-0.9, 1.4, 3.7) | join 1, window 3, smoke 1, signal 3, light 1, ladder 1 | y=0 water surface; deck +1.40; legs to -4 m; join anchor at the front edge |
| `low_house_a_burnt` | lowlantern.glb | 7.5 x 9.9, 7.4 | 5870 / 1053 | - | join 1, ember 1 | y=0 water surface; deck +1.40; legs to -4 m; join anchor at the front edge |
| `low_house_b` | lowlantern.glb | 13.2 x 9.5, 8.2 | 14770 / 2355 | (-2.9, 1.4, 3.2) (2.6, 1.4, 3.2) | join 3, window 7, signal 3, smoke 1, light 2, ladder 1 | y=0 water surface; deck +1.40; joins front and both sides |
| `low_house_b_burnt` | lowlantern.glb | 13.0 x 9.3, 8.0 | 8106 / 1374 | - | join 3, ember 2 | y=0 water surface; deck +1.40; joins front and both sides |
| `low_house_c` | lowlantern.glb | 9.2 x 9.7, 11.2 | 10690 / 2124 | (0, 1.4, 3.6) | join 4, window 4, light 2, signal 1, smoke 1, ladder 1 | the lamp house; y=0 water surface; deck +1.40; joins on all four sides |
| `low_house_c_burnt` | lowlantern.glb | 9.2 x 9.3, 9.8 | 7738 / 1415 | - | join 4, light 1, signal 1, ember 1 | the lamp house; y=0 water surface; deck +1.40; joins on all four sides |
| `walk_straight` | lowlantern.glb | 8.0 x 2.7, 2.5 | 1838 / 316 | - | join 2, mooring 2 | 8 m along x, 2.4 m wide, deck +1.40 |
| `walk_corner` | lowlantern.glb | 4.0 x 4.1, 4.3 | 1901 / 395 | - | join 2, light 1 | 4 x 4 m landing, open to +x and +z |
| `walk_t` | lowlantern.glb | 4.0 x 4.1, 4.3 | 1683 / 343 | - | join 3, light 1 | 4 x 4 m landing, open to -x, +x and +z |
| `walk_landing` | lowlantern.glb | 4.2 x 7.2, 4.3 | 2974 / 601 | - | join 1, light 1, boat 1, mooring 2 | 4 x 4 m end piece, open to -x; stairs at +z down to a mooring stage at +0.38 |
| `water_lantern` | lowlantern.glb | 1.1 x 0.3, 3.9 | 684 / 105 | - | light 1, mooring 1 | stands in water, legs to -4 m |
| `fish_weir` | lowlantern.glb | 8.1 x 0.5, 0.9 | 982 / 232 | - | - | 8 m along x, stands in water, foot -3.4 m |
| `talk_line` | lowlantern.glb | 8.2 x 0.2, 3.2 | 2204 / 672 | - | signal 8 | 8 m along x; y=0 is the deck |
| `barrel` | props.glb | 0.7 x 0.7, 0.9 | 444 / 62 | - | - |  |
| `barrel_open` | props.glb | 0.7 x 0.7, 0.7 | 444 / 86 | - | - |  |
| `barrels_group` | props.glb | 1.4 x 1.4, 0.9 | 1332 / 186 | - | - |  |
| `crate` | props.glb | 0.7 x 0.7, 0.6 | 341 / 20 | - | - |  |
| `crates_group` | props.glb | 1.4 x 0.8, 1.0 | 1016 / 66 | - | - |  |
| `basket` | props.glb | 0.6 x 0.6, 0.6 | 235 / 62 | - | - |  |
| `basket_full` | props.glb | 0.6 x 0.6, 0.3 | 405 / 67 | - | - |  |
| `bucket` | props.glb | 0.3 x 0.3, 0.5 | 138 / 15 | - | - |  |
| `sacks` | props.glb | 1.2 x 1.0, 0.8 | 432 / 220 | - | - |  |
| `lantern` | props.glb | 0.2 x 0.2, 0.4 | 227 / 73 | - | light 1 |  |
| `lamp_post` | props.glb | 0.5 x 1.0, 3.2 | 433 / 117 | - | light 1 |  |
| `firepit` | props.glb | 1.8 x 1.7, 1.6 | 1372 / 239 | - | fire 1, light 1, smoke 1 |  |
| `brazier` | props.glb | 0.6 x 0.6, 1.0 | 307 / 117 | - | fire 1, light 1 |  |
| `torch_wall` | props.glb | 0.1 x 0.3, 0.4 | 201 / 54 | - | fire 1, light 1 |  |
| `cart_sacks` | props.glb | 1.9 x 4.1, 1.6 | 1969 / 672 | - | hitch 1 |  |
| `cart_hay` | props.glb | 1.9 x 4.1, 1.8 | 1729 / 438 | - | hitch 1 |  |
| `haystack` | props.glb | 3.5 x 3.6, 3.8 | 495 / 96 | - | - |  |
| `hay_heap` | props.glb | 2.4 x 2.1, 1.6 | 261 / 40 | - | - |  |
| `woodpile` | props.glb | 1.8 x 1.1, 1.0 | 1074 / 36 | - | - |  |
| `anvil` | props.glb | 0.8 x 0.6, 0.8 | 224 / 47 | - | - |  |
| `workbench` | props.glb | 1.9 x 0.7, 0.9 | 305 / 76 | - | - |  |
| `bench` | props.glb | 1.6 x 0.3, 0.5 | 305 / 82 | - | - |  |
| `table_benches` | props.glb | 1.9 x 1.9, 0.9 | 1171 / 244 | - | - |  |
| `fish_rack` | props.glb | 1.1 x 2.0, 2.0 | 1122 / 312 | - | - |  |
| `net_rack` | props.glb | 3.9 x 1.1, 2.3 | 1055 / 120 | - | - |  |
| `banner_bell` | props.glb | 1.6 x 0.2, 0.4 | 268 / 58 | - | - | origin at the bar |
| `banner_shell` | props.glb | 1.6 x 0.2, 0.4 | 268 / 58 | - | - | origin at the bar |
| `banner_pole_bell` | props.glb | 1.6 x 0.6, 5.0 | 404 / 116 | - | - |  |
| `banner_pole_shell` | props.glb | 1.6 x 0.6, 5.0 | 405 / 116 | - | - |  |
| `beehive` | props.glb | 0.8 x 0.9, 1.3 | 615 / 248 | - | bees 1 |  |
| `saddle_rack` | props.glb | 1.1 x 0.8, 1.4 | 481 / 84 | - | - |  |
| `trough` | props.glb | 1.7 x 0.6, 0.5 | 166 / 12 | - | water 1 |  |
| `signpost` | props.glb | 1.7 x 1.5, 2.8 | 534 / 116 | - | - |  |
| `rowboat_a` | props.glb | 1.5 x 5.5, 1.4 | 2218 / 253 | - | seat 1, mooring 1 | origin at keel; floats with waterline at y=0.22 |
| `rowboat_b` | props.glb | 1.7 x 6.5, 1.4 | 2139 / 253 | - | seat 1, mooring 1 | origin at keel; waterline y=0.24 |
| `cobble_apron` | props.glb | 8.0 x 8.0, 0.1 | 288 / 32 | - | - | 8 m paving patch |
| `sker_house_a` | skerrow.glb | 14.6 x 8.6, 6.0 | 6357 / 932 | (-2.2, 0, 2.9) | window 2, byre_door 1, smoke 1, light 1 | long hall with byre; back eave comes down to the hill, sink the back 0.5 m into a slope if you can |
| `sker_house_a_burnt` | skerrow.glb | 14.4 x 8.2, 5.3 | 5885 / 503 | - | ember 1 | long hall with byre; back eave comes down to the hill, sink the back 0.5 m into a slope if you can |
| `sker_house_b` | skerrow.glb | 10.2 x 9.0, 6.0 | 7587 / 822 | (0.9, 0, 3) | window 1, smoke 1, light 1 | croft, boulder built into the right wall |
| `sker_house_b_burnt` | skerrow.glb | 9.2 x 8.4, 5.2 | 4879 / 353 | - | ember 1 | croft, boulder built into the right wall |
| `sker_house_c` | skerrow.glb | 9.1 x 8.5, 4.9 | 4488 / 639 | (0, 0, 3.5) | window 2, light 1 | store house, gable front, turf to the ground both sides |
| `sker_house_c_burnt` | skerrow.glb | 6.5 x 7.2, 4.1 | 3771 / 329 | - | ember 1 | store house, gable front, turf to the ground both sides |
| `fold_wall` | skerrow.glb | 8.0 x 1.1, 1.5 | 727 / 10 | - | - | 8 m along x, tiles; foot -0.4 m |
| `fold_wall_gate` | skerrow.glb | 8.0 x 1.1, 1.8 | 885 / 68 | (0, 0, 0.6) | - | 8 m along x with a hurdle gate |
| `fold_wall_corner` | skerrow.glb | 3.6 x 3.6, 1.5 | 296 / 40 | - | join 2 | quarter turn, radius 3 m, see join anchors |
| `regret_cairn_a` | skerrow.glb | 3.0 x 2.9, 2.0 | 3734 / 40 | - | lay_stone 1 |  |
| `regret_cairn_b` | skerrow.glb | 2.6 x 2.5, 1.4 | 2305 / 40 | - | lay_stone 1 |  |
| `regret_cairn_c` | skerrow.glb | 3.7 x 4.0, 4.2 | 6911 / 52 | - | lay_stone 1 |  |
| `regret_row` | skerrow.glb | 7.4 x 1.8, 0.8 | 2274 / 16 | - | lay_stone 1 | 7 m long low bank of laid stones |
| `hoarback_shelter` | skerrow.glb | 14.3 x 10.1, 7.2 | 4636 / 402 | - | beast 2, hay 1 | open to +z, 5.9 m clear at the front, room for two hoarbacks |
| `felt_tent` | skerrow.glb | 5.3 x 5.0, 3.5 | 1376 / 262 | (0, 0, 2.9) | smoke 1 |  |
| `tolven_house_a` | tolven_houses.glb | 7.6 x 10.4, 11.1 | 8147 / 1148 | (-1.4, 0, 4.7) | window 10, smoke 1, light 1 | two storeys and attic, gable to the street, jettied |
| `tolven_house_a_burnt` | tolven_houses.glb | 7.0 x 11.0, 9.7 | 5209 / 1112 | - | ember 1, smoke 1 | two storeys and attic, gable to the street, jettied |
| `tolven_house_b` | tolven_houses.glb | 6.4 x 10.2, 13.2 | 8269 / 1176 | (1.4, 0, 4.1) | window 8, smoke 1 | three narrow storeys, shop counter, hoist |
| `tolven_house_b_burnt` | tolven_houses.glb | 5.7 x 8.3, 9.5 | 4416 / 928 | - | ember 1, smoke 1 | three narrow storeys, shop counter, hoist |
| `tolven_house_c` | tolven_houses.glb | 10.4 x 7.4, 7.5 | 6008 / 863 | (-0.6, 0, 3.5) | window 7, smoke 1 | long cottage, dormer, gable chimney |
| `tolven_house_c_burnt` | tolven_houses.glb | 10.3 x 6.5, 7.4 | 3290 / 688 | - | ember 1, smoke 1 | long cottage, dormer, gable chimney |
| `tolven_house_d` | tolven_houses.glb | 8.2 x 9.0, 10.3 | 8288 / 1142 | (1.7, 0, 3.6) (-1.9, 2.9, 3.9) | window 8, smoke 1 | weaver house with outside stair and gallery |
| `tolven_house_d_burnt` | tolven_houses.glb | 7.6 x 8.3, 9.0 | 3950 / 1023 | - | ember 1, smoke 1 | weaver house with outside stair and gallery |
| `quay_straight` | tolven_quay.glb | 8.0 x 4.5, 2.0 | 2185 / 182 | - | mooring 1 | 8 m along x; y=0 water surface; deck +1.30; water at +z; foot at -3 m |
| `quay_steps` | tolven_quay.glb | 8.4 x 4.5, 2.0 | 1050 / 261 | - | mooring 1 | 8 m along x with a stair to the water |
| `pier` | tolven_quay.glb | 2.9 x 10.0, 2.7 | 1131 / 273 | - | mooring 1, light 1 | 10 m timber pier along +z from the quay edge; y=0 water; deck +0.98 |
| `quay_crane` | tolven_quay.glb | 1.5 x 5.0, 5.3 | 1141 / 154 | - | hook 1 | stands on the deck |
| `boat_shed` | tolven_quay.glb | 6.5 x 12.4, 5.6 | 4058 / 445 | (0, 0.1, -4.6) | light 1, boat 1 | open towards +z, slip runs down to the water |
| `grandmother_tower` | tolven_tower.glb | 10.2 x 11.0, 38.5 | 25383 / 3367 | (0, 0, 5.2) | relief 4, bell_pivot 1, rope_top 1, ring_spot 1, light 3, torch 2 | bell, clapper and rope are separate nodes: put them at anchors bell_pivot and rope_top. Belfry is open: safe to fly past, not through |
| `stall_a` | tolven_town.glb | 3.4 x 2.5, 2.4 | 3498 / 423 | - | light 1, stand 1 |  |
| `stall_b` | tolven_town.glb | 3.4 x 2.5, 2.4 | 900 / 330 | - | light 1, stand 1 |  |
| `well` | tolven_town.glb | 2.9 x 2.4, 3.7 | 2028 / 218 | - | - |  |
| `shrine_bells` | tolven_town.glb | 2.9 x 2.7, 4.3 | 3659 / 1195 | - | light 1, candle 2, ring 1 | seven small bells on a hoop |
| `casting_pit` | tolven_town.glb | 11.3 x 6.3, 5.2 | 3837 / 1229 | - | forge_fire 1, smoke 1, light 1, pit 1 | pit floor at -1.65 m: cut the terrain or place on a mound |
| `forge` | tolven_town.glb | 9.2 x 7.5, 7.9 | 5766 / 733 | - | window 1, smoke 1, forge_fire 1, light 1, anvil 1, spark 1 | open front, walk in |
| `inn` | tolven_town.glb | 17.6 x 11.3, 12.7 | 16425 / 2539 | (0.5, 0, 4.6) | window 21, smoke 2, light 2 | long hall / inn 16 m |
| `wall_straight` | tolven_town.glb | 12.1 x 3.2, 6.1 | 1548 / 337 | - | light 1 | 12 m, tiles end to end along x; outside is +z |
| `wall_tower` | tolven_town.glb | 8.5 x 8.3, 16.1 | 3795 / 900 | (0, 0, -3.9) | light 1, flag 1 | 8.4 m drum with boarded gallery |
| `gatehouse` | tolven_town.glb | 11.9 x 8.6, 11.7 | 12594 / 1442 | (0, 0, 3.2) | window 2, light 2, banner 2 | passage 3.5 m wide along z |
| `spire_tower` | wilds.glb | 9.3 x 9.3, 22.3 | 6045 / 1570 | - | bell_pivot 1, light 1, wake 1, perch 1, relief 1 | y=0 is the lake surface; foot at -14 m (lake bed is about -10); spire top +19.4 m; hang a bell at bell_pivot, it is under water |
| `spire_nave` | wilds.glb | 12.8 x 30.5, 7.2 | 10238 / 2135 | - | ribs 1, perch 1 | same origin and yaw as spire_tower, runs to z=-36; y=0 is the lake surface |
| `bell_frame_ice` | wilds.glb | 22.2 x 22.2, 17.1 | 6703 / 768 | - | bell_pivot 1, roar 1, perch 1, ring_spot 1 | levelled platform r 7.4 m at y=0, skirt to -10.5 m, rime points to +x |
| `bell_cradle_blue` | wilds.glb | 8.5 x 4.4, 6.8 | 1072 / 224 | - | bell_pivot 1, ring_spot 1, light 1 | hang a bell at bell_pivot |
| `blue_ice` | wilds.glb | 6.5 x 6.1, 5.7 | 2674 / 308 | - | melt 1 | ice round the bell, same origin as bell_cradle_blue; fade or shrink it as it melts |
| `ice_grotto` | wilds.glb | 23.2 x 18.8, 12.6 | 6119 / 622 | - | bell_stand 1, light 1, mouth 1 | open to +z; put bell_cradle_blue at the bell_stand anchor |
| `stone_a` | wilds.glb | 2.2 x 1.5, 4.0 | 885 / 79 | - | relief 1 | standing stone; the picture faces +z |
| `stone_b` | wilds.glb | 4.5 x 3.0, 1.9 | 1135 / 154 | - | - | snapped stone with its top beside it |
| `stone_c` | wilds.glb | 1.7 x 1.8, 3.3 | 786 / 91 | - | - |  |
| `stone_d` | wilds.glb | 1.6 x 1.7, 2.9 | 1073 / 77 | - | - | a bell without a tongue on a staple |
| `watchtower` | wilds.glb | 12.4 x 9.9, 12.4 | 4498 / 436 | (0, 0, 3.9) | beacon 1, perch 1 | beacon basket at `beacon`; door at +z |
| `hermit_hut` | wilds.glb | 6.1 x 6.8, 5.3 | 3821 / 355 | (-0.1, 0, 2.6) | window 1, smoke 1, seat 1 | turf roof, bells that will not ring under the eave |
| `wreck_boat` | wilds.glb | 5.7 x 9.4, 1.8 | 2856 / 339 | - | - |  |
| `graves` | wilds.glb | 8.6 x 7.0, 1.2 | 4072 / 654 | - | - | six graves in a ring of stones |
| `scarecrow` | wilds.glb | 1.8 x 0.7, 2.3 | 778 / 281 | - | - |  |
| `ice_step` | wilds.glb | 22.4 x 19.5, 2.5 | 4313 / 158 | - | - | y=0 is the pool, lip at +z, frozen fall hangs to about -9 m, pool runs back to z=-15 |
| `rind_a` | wilds.glb | 50.0 x 20.3, 8.6 | 2112 / 399 | - | bell_pivot 1, ring_spot 1, light 1, perch 1 | floats; deck about 13 x 11 m at y=0, bell at bell_pivot. land: height and half extents a dragon can set down on |
| `rind_b` | wilds.glb | 25.6 x 9.1, 2.5 | 618 / 227 | - | - | loose piece, 24 m, meant to turn slowly |
| `rind_c` | wilds.glb | 8.8 x 3.3, 0.7 | 214 / 214 | - | - | loose piece, 8 m |
<!-- table:end -->

## Pipeline
All geometry for buildings and props is generated by Python, no Blender scene to keep. `assets-src/places/`:
`fetch.sh` downloads the sources; `build_nature.sh all` and `build_places.sh materials` rebuild everything.
`lib/kit.py` holds the pieces (chamfered beams, block walls, lapped slates, thatch, arches, doors, windows, bells),
`lib/parts.py` the assemblies (timber framing, jetties, roofs, burnt remains), `buildings/*.py` the objects.
After building, triangles nobody can see are removed, ambient occlusion is ray traced per vertex (embree), and
`lib/pack_places.mjs` writes `EXT_meshopt_compression`. `preview/shoot.cjs` renders any object through real three.js.

## Sources and licences
Every downloaded source is from Poly Haven, licence **CC0 1.0** (https://polyhaven.com/license). Nothing CC-BY is used, so
credit is a courtesy, not a condition. Two Poly Haven sky images were used only to light the previews and are not shipped.
Carvings, banner devices, wicker, leaded glass, ice, snow and all buildings and props are original to this project.

| Used for | Asset | Author | Page | Licence |
|---|---|---|---|---|
| terrain | Cliff Side (`cliff_side`) | James Ray Cock, Jenelle van Heerden, Dario Barresi | https://polyhaven.com/a/cliff_side | CC0 |
| terrain | Rocks Ground 01 (`rocks_ground_01`) | Rob Tuytel | https://polyhaven.com/a/rocks_ground_01 | CC0 |
| terrain | Ganges River Pebbles (`ganges_river_pebbles`) | Amal Kumar | https://polyhaven.com/a/ganges_river_pebbles | CC0 |
| terrain | Forest Ground 03 (`forrest_ground_03`) | Rob Tuytel | https://polyhaven.com/a/forrest_ground_03 | CC0 |
| terrain | Brown Mud 03 (`brown_mud_03`) | Rob Tuytel | https://polyhaven.com/a/brown_mud_03 | CC0 |
| terrain | Grass Medium 01 (`grass_medium_01`) | Rob Tuytel, Rico Cilliers | https://polyhaven.com/a/grass_medium_01 | CC0 |
| terrain | Grass Medium 02 (`grass_medium_02`) | Rico Cilliers | https://polyhaven.com/a/grass_medium_02 | CC0 |
| terrain | Grass Bermuda 01 (`grass_bermuda_01`) | Rico Cilliers | https://polyhaven.com/a/grass_bermuda_01 | CC0 |
| terrain | Moss 01 (`moss_01`) | Rob Tuytel | https://polyhaven.com/a/moss_01 | CC0 |
| trees | Fir Sapling Medium (`fir_sapling_medium`) | Rob Tuytel, Rico Cilliers | https://polyhaven.com/a/fir_sapling_medium | CC0 |
| trees | Fir Tree 01 (`fir_tree_01`) | Rob Tuytel, Rico Cilliers | https://polyhaven.com/a/fir_tree_01 | CC0 |
| trees | Pine Tree 01 (`pine_tree_01`) | Rob Tuytel, Rico Cilliers | https://polyhaven.com/a/pine_tree_01 | CC0 |
| trees | Shrub 01 (`shrub_01`) | Rico Cilliers | https://polyhaven.com/a/shrub_01 | CC0 |
| trees | Bark Platanus (`bark_platanus`) | Dimitrios Savva | https://polyhaven.com/a/bark_platanus | CC0 |
| trees | Pine Bark (`pine_bark`) | Dimitrios Savva | https://polyhaven.com/a/pine_bark | CC0 |
| trees | Palm Tree Bark (`palm_tree_bark`) | Dimitrios Savva, Rico Cilliers | https://polyhaven.com/a/palm_tree_bark | CC0 |
| trees | Chinese Cedar Bark (`chinese_cedar_bark`) | Charlotte Baglioni | https://polyhaven.com/a/chinese_cedar_bark | CC0 |
| ground cover | Fern 02 (`fern_02`) | Rob Tuytel, Rico Cilliers | https://polyhaven.com/a/fern_02 | CC0 |
| ground cover | Celandine 01 (`celandine_01`) | Rob Tuytel, Rico Cilliers | https://polyhaven.com/a/celandine_01 | CC0 |
| ground cover | Nettle Plant (`nettle_plant`) | Rob Tuytel, Rico Cilliers | https://polyhaven.com/a/nettle_plant | CC0 |
| rocks | Rock Moss Set 02 (`rock_moss_set_02`) | Kless Gyzen | https://polyhaven.com/a/rock_moss_set_02 | CC0 |
| rocks | Namaqualand Boulder 03 (`namaqualand_boulder_03`) | Jenelle van Heerden, Dario Barresi | https://polyhaven.com/a/namaqualand_boulder_03 | CC0 |
| dead wood | Dead Tree Trunk (`dead_tree_trunk`) | Rob Tuytel | https://polyhaven.com/a/dead_tree_trunk | CC0 |
| dead wood | Tree Stump 01 (`tree_stump_01`) | Rob Tuytel | https://polyhaven.com/a/tree_stump_01 | CC0 |
| dead wood | Tree Stump 02 (`tree_stump_02`) | Rob Tuytel | https://polyhaven.com/a/tree_stump_02 | CC0 |
| building materials | Castle Wall Slates (`castle_wall_slates`) | Rob Tuytel | https://polyhaven.com/a/castle_wall_slates | CC0 |
| building materials | Medieval Blocks 03 (`medieval_blocks_03`) | Rob Tuytel | https://polyhaven.com/a/medieval_blocks_03 | CC0 |
| building materials | Rough Wood (`rough_wood`) | Rob Tuytel | https://polyhaven.com/a/rough_wood | CC0 |
| building materials | Wood Trunk Wall (`wood_trunk_wall`) | Amal Kumar | https://polyhaven.com/a/wood_trunk_wall | CC0 |
| building materials | Medieval Wall 01 (`medieval_wall_01`) | Rob Tuytel | https://polyhaven.com/a/medieval_wall_01 | CC0 |
| building materials | Worn Plaster Wall (`worn_plaster_wall`) | Dimitrios Savva | https://polyhaven.com/a/worn_plaster_wall | CC0 |
| building materials | Roof Slates 02 (`roof_slates_02`) | Rob Tuytel | https://polyhaven.com/a/roof_slates_02 | CC0 |
| building materials | Thatch Roof Angled (`thatch_roof_angled`) | Rob Tuytel, Dimitrios Savva | https://polyhaven.com/a/thatch_roof_angled | CC0 |
| building materials | Cobblestone Floor 07 (`cobblestone_floor_07`) | Rob Tuytel | https://polyhaven.com/a/cobblestone_floor_07 | CC0 |
| building materials | Rusty Metal 04 (`rusty_metal_04`) | Amal Kumar | https://polyhaven.com/a/rusty_metal_04 | CC0 |
| building materials | Rusty Metal Sheet (`rusty_metal_sheet`) | Amal Kumar | https://polyhaven.com/a/rusty_metal_sheet | CC0 |

## Honest weak spots
- **Nothing here has been run on a phone.** Frame rate, memory and load time are unmeasured. Previews ran in Chromium with a
  software renderer. Triangle counts and file sizes are exact.
- LOD switch distances are suggestions by eye, not measurements.
- Collision boxes were written by hand from the same numbers as the walls; they were not tested by walking a character through them.
- Hero buildings are over the 2,000 to 6,000 triangle brief: the tower is about 25,000, the inn 16,000, the gatehouse 12,500, houses 6,000 to 8,300.
- Ambient occlusion is per vertex, so contact shadows are soft and a little approximate, and large flat walls have none in the middle.
- Stone and block textures repeat every 2.4 to 2.6 m. Moss and grime break it up close to; it is still visible on the plain back of a long wall.
- Window panes are opaque. There are no interiors except the tower's ground floor, the forge and the sheds.
- LOD1 loses small bells, chains, brackets and shutters' battens, and round towers show their facets if used too near.
- Burnt houses assume the fire is out. Flames, smoke and embers are the game's particles at the `ember` and `smoke` points.
