# Enchanting bell tower

Scene: `enchant_tower.py` (builder in the same file). A large octagonal bell
tower for the modular castle whose top storey is a full enchanting room.
Based on the chapel bell tower in `kit.py`, with this tower's accent set:
**polished diorite** used heavily, **purple stained glass** windows and
**amethyst** accents. Every size is a proposal (ESTIMATE) unless marked USER.

## Dimensions

| Item | Value | Source |
|---|---|---|
| Module plot | 16 x 16 | USER |
| Floors | 2 blocks thick | USER |
| Storey, floor to floor | 6 = 2 floor + 4 rows headroom | USER (6); the split is an interpretation |
| Tower, outer | 13 x 13 octagon, chamfer 3, walls 1 thick | ESTIMATE |
| Interior | 11 x 11 less the chamfers | from the above |
| Tower in the plot | x 1-13, z 2-14 (2-block yard in front, 1 behind) | ESTIMATE |
| Plinth / yard | 16 x 16 cobblestone, 2 rows, diorite coping, gravel yard | ESTIMATE |
| Enchanting-room windows | 3 x 3 purple panes on the 4 flat faces | ESTIMATE |
| Lower windows | 1 x 2 purple panes | ESTIMATE |
| Bell stage | 6 rows, arches 3 wide x 4 tall on 4 faces | ESTIMATE |
| Spire | octagonal, eaves overhang 1, 6 stages, y 26-46 | ESTIMATE |
| Overall height | 47 blocks above the plinth bottom (y 0) | from the above |
| Bookshelves | 15, 2 blocks from the table | USER / game rule |

## Storeys (y = block rows; the plinth bottom row is y 0)

| Storey | Floor rows | Walk level | Headroom | Contents |
|---|---|---|---|---|
| Ground floor: entrance hall | 0-1 | 2 | 2-5 | door, barrels, chest, banner, lantern |
| First floor: store room | 6-7 | 8 | 8-11 | chests and barrels, lantern |
| Second floor: enchanting room | 12-13 | 14 | 14-17 | enchanting table, 15 shelves, lectern, 2 chests, 5 lanterns |
| Bell stage | 18-19 | 20 | 20-24 | open arches, bell under a spruce beam |
| Spire | | | | eaves y 26, stages from y 27, finial to y 46 |

Route: one ladder column at x 10, z 13 against the back
wall, from the ground floor (y 2) to the bell stage (y 20),
through a 1 x 1 opening in every 2-thick floor.

## Enchanting room

- Enchanting table at x 7, y 14, z 8 (the tower's centre).
- 15 bookshelves on the ring 2 blocks from the table, **no corner
  positions** (so the layout is valid however the corners are treated):
  - 11 at table level: all 12 side cells of the 5 x 5 ring except the front
    middle, which is the 1-wide entrance gap;
  - 4 one block up, on the outer cells of the left and right sides
    (x 5 and x 9, z 7 and z 9).
- The 3 x 3 ring round the table is air at table level and one above; the
  entrance gap is air at both levels. `check_enchanting()` asserts all of
  this and counts 15 valid shelves every time the scene runs.
- Ring corners hold amethyst blocks with amethyst clusters (decoration, not
  shelves); candles sit on the middle shelves; the floor under the 3 x 3 air
  ring is amethyst inlay.
- Lectern behind the ring, chests on the left wall, lanterns hang from the
  ceiling (row 17), above the air ring, never inside it.

## Accents

- Polished diorite: base course row over a cobblestone row, quoins on all 8
  octagon vertices (full height), a string course at every floor, window
  sills / heads / jambs, door jambs, bell-stage arch surrounds and top
  course, corbel cornice under the spire, lucarne sills, finial, plinth
  coping, floor checker inside.
- Purple stained glass: panes in every window, glass blocks on the chamfer
  faces and the spire lucarnes.
- Amethyst: enchanting-room sills, keystones over the door, the 3 x 3
  windows and the bell arches, clusters on the sills, finial, the floor
  inlay and ring corners inside.

## Block bill (whole module, terrain excluded)

| Block | Count | Detail |
|---|---|---|
| Stone bricks (stone / cracked / mossy) | 756 | stone_bricks 530, cracked_stone_bricks 135, mossy_stone_bricks 91 |
| Polished diorite (+ stairs, slab) | 773 | polished_diorite 713, polished_diorite_stairs 60 |
| Diorite wall | 4 | diorite_wall 4 |
| Cobblestone | 144 | cobblestone 144 |
| Deepslate tiles (spire) | 1,154 | deepslate_tiles 1038, deepslate_tile_stairs 116 |
| Purple stained glass panes | 50 | purple_stained_glass_pane 50 |
| Purple stained glass blocks | 28 | purple_stained_glass 28 |
| Amethyst blocks | 42 | amethyst_block 42 |
| Amethyst clusters | 13 | amethyst_cluster 13 |
| Smooth stone (floor checker, path) | 210 | smooth_stone 210 |
| Stone-brick stairs (front steps) | 6 | stone_brick_stairs 6 |
| Bookshelves | 15 | bookshelf 15 |
| Enchanting table | 1 | enchanting_table 1 |
| Lectern | 1 | lectern 1 |
| Ladders | 18 | ladder 18 |
| Bell | 1 | bell 1 |
| Spruce log (bell beam) | 11 | spruce_log 11 |
| Dark oak door | 1 | dark_oak_door 1 |
| Chests | 6 | chest 6 |
| Barrels | 7 | barrel 7 |
| Lanterns | 10 | lantern 10 |
| Candles | 3 | candle 3 |
| Red banner | 1 | red_banner 1 |
| Gravel (yard) | 48 | gravel 48 |
| **Total** | **3,303** | |

The spire is modelled solid; built as a 1-block shell it needs far fewer
deepslate tiles. Diorite walls are the two lantern posts at the door.

Library blocks added for this module: diorite, diorite wall, amethyst block,
amethyst cluster, purple stained glass (+ pane), bookshelf, enchanting
table, lectern, ladder, bell, chest.

## Stair options for the short tower (Dec 2026, PROPOSAL)

**Current pick (USER, Dec 2026, tentative): the winding wall stair.** The user:
"Probably circular". The switchback stays documented, rendered and in the
building spec as the alternative, in case they change their mind.

The user built the short variant in survival and disliked its ladder (and their
own in-game stairs). Two stair options replace the ladder, as building-spec
variants that extend `short` (`short_switchback`, `short_spiral`; the
form's `stair` measurement, `parts.landing_stair`), scene
`enchant_tower_stairs.py`:

| Option | Footprint | Per storey | Floor opening | Moves |
|---|---|---|---|---|
| Switchback (alternative) | 2 x 5 against the south wall (the ladder's corner), stacked | 3 treads, 2-cell half-landing, 3 treads, top tread in the floor | 6 cells | nether wart (level 2), enchanting lectern |
| Winding wall stair (current pick) | the wall lane, one lap over both storeys | 3 treads per flat face, flat 5-cell landing per chamfer | 9 cells | level 2's wall furniture, the ground floor's east-wall desk and barrels, enchanting lectern |

Both: 12 treads (polished andesite stairs), flat polished andesite landings,
spruce fence rails (stone brick wall on the ground floor), 2 rows of headroom
minimum, and the enchanting ring (15 shelves, the 1-block air gap) block for
block as built, checked on every render and in `test_castlekit.py`. The scene
writes the retrofit list (`out/enchant_stairs_retrofit.md`) from a diff of
the built tower. The `stair` measurement takes any loop, so J (4 storeys)
can get either option once it has its own furniture moves; on J the winding
stair would reach the enchanting room on the north wall, by the ring's
entrance, so it needs its own start.
