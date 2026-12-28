# Tavern

A design proposal in the `greymantle` style: a standalone module, not part of
the castle ward, on **one 16 x 16 plot**. A drinking and lodging house: a grey
stone ground storey with the taproom, the hearth and the bar, a barrel cellar
under it, and a timber-and-plaster upper storey of guest rooms off a corridor,
jettied over the front, under a deepslate-tile gable roof with a stone
chimney.

It is written in Mason: `tavern.mason.yaml` is the source (its notes give each
size and where it comes from) and `tavern.mason.toml` names its pictures, the
section cut and the 3D files' frame. The tavern keeps to the plot rules (USER):
everything above grade, the eaves, verges, chimney, sign and lantern posts
included, stands on the plot's **usable 12 x 12** inside the 2-block gravel
lane border, and a small front lawn stays open. Apart from the plot rules,
every size is an estimate.

```
python -m blockrender.mason build scenes/greymantle/tavern/tavern.mason.yaml
```

## Layout (the plot frame: x left to right along the front, y up, z into the building)

- The **plot**: x 0..15, z 0..15 from its north-west corner; walking level
  Y 93 (USER, as every plot module), grass on the usable x, z 2..13, gravel in
  the 2-block lane border. The front door faces north onto the lane.
- The stone storey is x 3..12, z 5..12 (10 x 8); the upper storey juts one
  block out over the front on dark oak corbels.
- **Front lawn** z 2..4 either side of a 3-wide dirt path to the door, with a
  spruce-fence lantern post each side at the lane edge (x 5 and x 9) and a
  lantern by the path.
- **Cellar** (4 rows tall, under the stone storey only): cobblestone courses at
  the foot and top, a smooth-stone floor and dark-oak beams. Barrel racks
  2 barrels high with a spruce-slab shelf along the west, front and east walls
  and one down the middle; a double chest and two lanterns.
- **Ground storey** (5 rows): cobblestone plinth, stone bricks weathered as the
  style, a polished-diorite band under the upper floor, glass-pane windows
  2 high, a spruce floor.
  - **Taproom** (the west half): a long dark-oak table by the front window and
    a short one by the hearth, each with benches and a candle, and three
    hanging lanterns.
  - **Hearth** in the west wall: a campfire with deepslate-brick jambs, lintel
    and hearthstone and a stone-brick mantel; the chimney stands outside the
    wall on a cobblestone foot.
  - **Bar**: a stripped-spruce counter with a brewing stand and a cake on it
    and two stools; the back bar along the east wall has barrels 2 high, a
    brewing stand, a water cauldron and a smoker, and a chest at the counter's
    end.
- **Upper storey** (4 rows to the plate): dark-oak posts every 3 blocks,
  calcite infill and partitions, spruce doors; three guest rooms at the front,
  each with a bed (red, blue, green), a chest and a candle, and a corridor
  along the back with a hanging lantern. The ceiling closes off the attic.
- **Roof**: a 45-degree deepslate-tile gable along x, eaves one block out at
  the front and back, a block of verge past each gable; the gables are
  plastered with a dark-oak centre post and a small window in the east gable.
- **Chimney**: 3 wide outside the west wall, one row above the ridge, capped
  with two stone-brick slabs and a campfire between them.
- **Entrance**: a spruce hanging sign on an arm 2 out from the front wall,
  right of the door.

## The stairs

One 1-wide strip along the back wall (z 11) carries both flights: the spruce
flight climbs west on spruce-plank stringers, its top tread set in the upper
floor, and the stone-brick cellar flight starts under the taproom floor and
runs down under its high end, railed with spruce fence on the taproom side.

## Renders

The build writes, in `out/`: `tavern_iso_front`, `tavern_iso_rear`,
`tavern_front` (elevation), `tavern_plan_cellar`, `tavern_plan_ground`,
`tavern_plan_upper`, `tavern_cutaway_cellar`, `tavern_cutaway_ground`,
`tavern_cutaway_upper` and `tavern_section` (through the stair strip).

## 3D files

The same build writes, in `out/tavern_3d/`: `tavern.litematic`, `tavern.nbt`,
`tavern_viewer.html` (layer slider) and `tavern_placement.txt`, in the **plot
frame**: X and Z count from the plot's north-west corner, Y is world Y. They
hold 1,358 blocks, the building, its lawn and the lane. No site
is chosen yet; the placement note gives the paste corner (under the cellar
floor). Every block exports to a vanilla block.

## Decisions and open questions

- **One plot**: the stone storey is 10 x 8, the upper storey is jettied at the
  front only (the back eave stays on the usable edge) and the stair strip is
  1 wide.
- **Cellar under the stone storey only**: the lawn and the lane stay solid.
- **No kitchen** and no back door: the smoker in the back bar stands in for the
  kitchen.
- **Hanging sign**: `spruce_hanging_sign`; the board carries no text.
- **Plaster** is calcite, outside and on the partitions.
- **Open**: the closed attic under the roof could take a dormitory up a
  ladder.
