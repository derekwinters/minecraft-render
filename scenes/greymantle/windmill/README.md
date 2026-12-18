# Windmill

A NEW MODULE (proposal) in the `greymantle` style: a **slender tower mill
with a low granary beside it** on **one whole 16 x 16 plot**, to stand
beside the food farm (the farm grows the grain, the mill grinds it).
Everything at grade stands on the usable 12 x 12 inside the 2-block gravel
lane; only the sails sweep out over the lane, at least 15 above it. Built
with the style's roles and Canvas from `scenes/greymantle/castlekit`
(nothing in that folder changed).

Redesigned after review ("Make the building thinner. It can have a side
building but the big chunky tower isn't what I want."): the tower went from
11 / 9 / 7 across in a squat drum to **7 across tapering to 5** and four
floors tall, and all the grain storage moved out of it into the granary.

Vanilla Minecraft has no milling: the millstones, shafts and wheels are
dressing; the barrels, chests and hay are working storage.

## Files

| File | What it is |
|---|---|
| `windmill_common.py` | plot rules, the role palette, octagon helpers, the walk check (with ladder climbing), the light count |
| `windmill_kit.py` | the constants (source-tagged) and `build()`; the walk routes |
| `windmill.py` | the fourteen renders (below) |
| `export_windmill.py` | `.litematic`, `.nbt`, the layer-by-layer HTML viewer and the placement note in `out/windmill/` |
| `test_windmill.py` | plot fit, lane clearance, walk routes (through the granary, up all three ladders), ladders, a slender tower, a low attached granary holding the storage, sails, shafts, millstones and chute, hoist, glow, export checks |

```
python -m blockrender scenes/greymantle/windmill/windmill.py
python -m blockrender scenes/greymantle/windmill/export_windmill.py
python -m unittest scenes/greymantle/windmill/test_windmill.py
```

Renders (`out/*.png`): `windmill_iso_front`, `windmill_iso_rear`,
`windmill_front` (elevation), `windmill_side` (elevation from the east),
`windmill_plan_ground` (the tower's ground floor and the granary),
`windmill_plan_milling`, `windmill_plan_bin`, `windmill_plan_cap`,
`windmill_cutaway_ground`, `windmill_cutaway_granary`,
`windmill_cutaway_milling`, `windmill_cutaway_cap`, `windmill_section` (at
x 6, looking west) and `windmill_section_granary` (at z 6 through the tower
and the granary, looking south).

## Layout (plot frame: x east, y world Y, z south; the door and sails face north)

- **Tower**: an octagon round the column x 6, z 6 (straight sides 3 long,
  chamfers of 2 steps), **7 across** (x 3..9, z 3..9) for the two lower
  storeys: the **cobblestone ground storey** (Y 93..97) and the **grey
  stone-brick milling storey** (Y 98..103); a stone-brick **sloped course**
  (Y 104) where it steps in to **5 across** (x 4..8, z 4..8) for the bin
  storey (Y 104..109), the **polished-andesite band** (Y 110) and the
  **dark-oak curb** the cap turns on (Y 111). Floors 2 thick (Y 98..99,
  104..105, 110..111). Glass slits on every floor. 25 tall from the ground
  to the ridge: about 3.6 times its base width.
- **Cap**: dark-oak plank walls 5 x 6 (x 4..8, z 4..9, Y 112..114, longer
  along the windshaft) with dark-oak corner posts and a pane in each side,
  riding the curb, 1 over the tower top at the back on a spruce deck; a
  deepslate-tile gable roof, ridge along z (eaves Y 114, ridge slab Y 117),
  flush at the front and 1 over at the back.
- **Sails**: a dark-oak **windshaft** at Y 114 from the hub (6, 114, 2)
  through the cap's front gable to a bearing in the back wall; four
  spruce-log **stocks** 6 long; on the trailing side of each a 2-wide
  **white-wool cloth** (z 3) behind a **spruce-fence lattice** (z 2),
  starting 2 out from the hub. A pinwheel turning anticlockwise seen from
  the front. They sweep x 0..12, Y 108..120: the lowest tip is **15 above
  the ground**.
- **Ground floor** (walking Y 94, a step up from the lane): the **front
  door** (6, 3) from the lane with a chiseled lintel and a cobblestone
  step; the **granary door** (9, 6) in the east face; two meal barrels and a
  chest; the foot of the **sack hoist** (a barrel on the chain at (5, 5));
  ladder A on the back wall; a lantern.
- **Milling floor** (Y 100): **one pair of millstones** (6, 5), a
  smooth-stone bed stone under a smooth-stone-slab runner, fed by a
  **hopper chute** (Y 102..105) from the grain bin above; a meal barrel in
  front; the **upright shaft** (6, 6) up the middle with its spur wheel
  (trapdoors, Y 103); a grindstone; ladder B on a dark-oak post; a lantern.
- **Bin floor** (Y 106): the **grain bin** (a barrel) over the chute, the
  hoist chain, ladder C on the wall; a lantern.
- **Cap floor** (Y 112): the windshaft with its **brake wheel** (a 3 x 3
  spruce ring, z 8) and the **wallower** (trapdoors, Y 113) on top of the
  upright shaft; the head of the hoist, whose chain hangs from the roof at
  (5, 5) down through every floor; a lantern.
- **Granary** (the side building): x 9..13, z 4..12 on the tower's east
  face, its west wall the tower's own wall where they meet. One storey at
  **lane level** (spruce floor Y 92, walking Y 93, walls Y 93..96: a
  cobblestone footing, stone brick, dark-oak corner posts), under a
  deepslate-tile gable along z (eaves Y 97, ridge slab Y 99), 1 over at
  each gable. Inside: hay bales 2 high in the back corner, grain barrels 2
  high, three chests and a barrel; the **farm door** (13, 8) in the east
  wall straight onto the lane; a cobblestone step (10, 6) up to the tower
  door; windows in the east wall and both gables; a lantern.
- **Pad**: grass on the usable area, the gravel lane in the 2-block border
  (Y 92).

Totals: box 16 x 29 x 16 (Y 92..120), 1,116 blocks incl. the pad and lane,
five lanterns. No entities.

## Decisions

- **Slender tower, storage outside.** The tower is 7 across (5 inside) for
  two storeys and 5 across (3 inside) above, so it holds only the milling
  and the hoist; the hay, grain barrels and chests are in the granary. Four
  floors of the style's 6-row storey make it tall (ridge Y 117).
- **One pair of millstones.** A 5-across inside takes one pair with the
  upright shaft, a ladder, the hoist and a meal barrel; two pairs would
  need the old 9-across storey.
- **Granary at lane level.** The farm door opens straight onto the lane
  with no step outside (a step there would stand on the lane); the step is
  inside, up to the tower door, whose floor stays at the style's Y 94.
- **Granary on the east.** The tower stands west of the plot's middle
  (axis x 6) so the granary fits on the east, the farm side. The farm side
  is not fixed until a site is chosen: for a farm to the west, mirror the
  paste east-west.
- **One plot, sails over the lane.** The tower, the granary and everything
  below Y 108 stand on the usable 12 x 12; the sails sweep x 0..12 at Y 108
  and above, so the lane stays clear to head height and nothing leaves the
  plot.
- **Ladders, not a stair.** A stair does not fit a 5- or 3-across inside;
  ladder A and C hang on the tower wall, ladder B on a dark-oak post up to
  the 5-across wall.
- **One step in** with a sloped course, rather than a battered wall: it
  reads at the render scales and keeps the floors round and usable.
- **Overdrift stones.** The millstones are driven from above (spur wheel on
  the upright shaft), so the ground floor stays clear.
- **No fantail or tail pole.** The cap is shown pointing into the wind; the
  curb under it is labelled as the ring it turns on.

## Sources

The plot rules (16 x 16 plot, 2-block lane), the walking level Y 93 and the
2-thick floors are the user's (USER); the brief (a tower mill with sails, a
milling floor with millstones and a hopper, grain storage, a sack/hoist floor
in the cap, a door to the farm side, ladders) is the user's issue (USER); a
thinner tower with the storage in a side building is the user's review
(USER). **Every size is an ESTIMATE**: the tower radii and chamfer, the
number of storeys, the cap, the sail length and cloth width, the granary's
size, height and floor level, the positions of the doors, ladders, hoist,
stones and storage. The
constants in `windmill_kit.py` and `windmill_common.py` carry the tags.

## 3D files and placement

No site is chosen yet, so the files are in the **plot frame**: X and Z from
the plot's north-west corner, Y world Y. Paste corner = the plot's north-west
corner X, **Y 92**, Z. The viewer (`windmill_viewer.html`) has a layer slider
for building it row by row.
