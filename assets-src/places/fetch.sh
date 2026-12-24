#!/bin/sh
# Download every Poly Haven (CC0) source into $ENVART/dl. Run from $ENVART.
H=$(cd "$(dirname "$0")" && pwd); cd "${ENVART:-.}" || exit 1
python "$H/fetch.py" tex 2k cliff_side rocks_ground_01 ganges_river_pebbles forrest_ground_03 brown_mud_03 bark_platanus pine_bark palm_tree_bark chinese_cedar_bark castle_wall_slates medieval_blocks_03 rough_wood wood_trunk_wall medieval_wall_01 worn_plaster_wall roof_slates_02 thatch_roof_angled cobblestone_floor_07 rusty_metal_04 rusty_metal_sheet
python "$H/fetch.py" model 1k grass_medium_01 grass_medium_02 grass_bermuda_01 moss_01 fir_sapling_medium fir_tree_01 pine_tree_01 shrub_01 fern_02 celandine_01 nettle_plant rock_moss_set_02 namaqualand_boulder_03 dead_tree_trunk tree_stump_01 tree_stump_02
