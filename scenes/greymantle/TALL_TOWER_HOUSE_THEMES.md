# Tall tower house themes

Derek asked for new styles for the tall tower house ("Different materials. Different
colors"), then for all of them as themes with materials easy to swap. Every look is a
generic Mason theme in `blockrender/mason/themes/`; `tall_tower_house_styles.py` builds
the module exactly as the ward does and re-skins it from the theme (walls, quoins and band,
corbels, roof, plinth, floors, door). Furniture, the stair and the plot pad stay as built.
Every palette is a proposal; none is chosen yet.

| | Look | Theme file | Main blocks |
|---|---|---|---|
| A | Sandstone and granite | `sandstone.theme` | layered sandstone walls, polished granite quoins, corbels and roof, cut sandstone plinth |
| B | Brick and dark oak | `brick.theme` | red brick walls, stripped dark oak quoins, dark oak corbels, spruce roof, stone brick plinth |
| C | Calcite and cherry | `cherry.theme` | white calcite walls, cherry quoins and corbels, pink cherry roof, quartz plinth |
| D | Deepslate and copper | `copper.theme` | deepslate brick walls, polished deepslate quoins, weathered copper corbels, oxidised cut copper roof |
| E | Blackstone and gold | `blackstone.theme` | polished blackstone brick walls, gold block quoins and band (about 240 gold blocks), blackstone roof |
| F | Prismarine coastal | `prismarine.theme` | prismarine brick walls, pale oak quoins and corbels, dark prismarine roof and plinth |
| G | Mud brick and mangrove | `mud.theme` | mud brick walls, mangrove log quoins, mangrove corbels and roof, packed mud plinth |
| H | Nether brick and crimson | `nether.theme` | nether brick walls, red nether brick quoins and corbels, crimson roof, blackstone plinth |
| I | Terracotta and acacia | `terracotta.theme` | white terracotta walls, orange terracotta quoins and band, acacia corbels and roof, terracotta plinth |
| J | End stone and warped | `endstone.theme` | end stone brick walls with some plain end stone, warped plank quoins, corbels and roof, end stone plinth |
| K | Purpur and end stone | `purpur.theme` | purpur block walls, end stone brick quoins, corbels and plinth, purpur roof |
| L | Birch and spruce | `birch.theme` | birch plank walls, spruce log quoins, spruce corbels and roof, cobblestone plinth |
| M | Bamboo | `bamboo.theme` | bamboo plank walls, green bamboo block quoins and plinth, bamboo corbels, bamboo mosaic roof |
| N | Mossy cobble ruin | `moss.theme` | mossy cobblestone walls, mossy stone brick quoins, dark oak corbels, mossy cobblestone roof, moss block plinth |
| O | Blue terracotta seaside | `seaside.theme` | light blue terracotta walls, white concrete quoins, quartz corbels, spruce roof, smooth stone plinth |
| P | Resin brick and pale oak | `resin.theme` | orange resin brick walls, stripped pale oak quoins, resin brick corbels, pale oak roof, resin block plinth |
| Q | Quartz and dark oak | `quartz.theme` | quartz brick walls, dark oak log quoins, dark oak corbels and roof, stone brick plinth |
| R | Lapis and quartz | `lapis.theme` | lapis block walls, quartz pillar quoins, quartz corbels and roof, quartz brick plinth, gold block over the door |

A Mason house uses one with a `theme:` line, for example `theme: seaside`
(see Themes in the Mason docs, `docs/tools/mason.md`). In Python,
`castlekit.themes.look(key, extras, swaps={'white_concrete': 'quartz_block'})` swaps a
block after the theme, with its stairs, slab, fence, gate, door, trapdoor and wall where
both blocks have them; the swap sheet and the last two views do that to theme O.

The block counts of every look are written to `out/tall_tower_house_styles.md`.
