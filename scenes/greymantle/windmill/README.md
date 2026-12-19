# Windmill

A NEW MODULE (proposal) in the `greymantle` style: a **slender tower mill
on a low storage base** on **one whole 16 x 16 plot**, to stand beside the
food farm (the farm grows the grain, the mill grinds it). The mill stands
in the middle of the usable 12 x 12 inside the 2-block gravel lane with
open grass all round it; only the sails sweep out over the lane, at least
15 above it. Built with the style's roles and Canvas from
`scenes/greymantle/castlekit` (nothing in that folder changed).

Review history:

1. "Make the building thinner. It can have a side building but the big
   chunky tower isn't what I want." The tower went from 11 / 9 / 7 across
   in a squat drum to **7 across tapering to 5**, four floors tall, with
   the grain storage in a separate granary beside it.
2. "Integrate the second building into the base of the windmill though.
   So we have a little more green space." The granary is gone: its store
   is now a **low one-storey octagonal base, 9 across**, round the tower's
   foot, under a short sloped roof ring the tower rises out of. The mill
   moved to the middle of the plot; it covers 71 of the 144 usable cells
   (it was 90), leaving **73 open** (it was 54).

Vanilla Minecraft has no milling: the millstones, shafts and wheels are
dressing; the barrels, chests and hay are working storage.

## Files

| File | What it is |
|---|---|
| `windmill_common.py` | plot rules, the role palette, octagon helpers, the walk check (with ladder climbing), the light count |
| `windmill_kit.py` | the constants (source-tagged) and `build()`; the walk routes |
| `windmill.py` | the fourteen renders (below) |
| `export_windmill.py` | `.litematic`, `.nbt`, the layer-by-layer HTML viewer and the placement note in `out/windmill/` |
| `test_windmill.py` | plot fit, lane clearance, the open grass, walk routes (round the store, out of the farm door, up all three ladders), ladders, a low base holding the storage with a closed roof ring, a slender tower, sails, shafts, millstones and chute, hoist, glow, export checks |

```
python -m blockrender scenes/greymantle/windmill/windmill.py
python -m blockrender scenes/greymantle/windmill/export_windmill.py
python -m unittest scenes/greymantle/windmill/test_windmill.py
```

Renders (`out/*.png`): `windmill_iso_front`, `windmill_iso_rear`,
`windmill_front` (elevation), `windmill_side` (elevation from the east),
`windmill_plan_site` (the whole plot cut under the sails: the open grass),
`windmill_plan_ground` (the base storey), `windmill_plan_milling`,
`windmill_plan_bin`, `windmill_plan_cap`, `windmill_cutaway_ground` (the
base storey in 3D), `windmill_cutaway_milling`, `windmill_cutaway_cap`,
`windmill_section` (at x 7, looking west) and `windmill_section_farm` (at
z 7 through the base, the tower and the farm door, looking south).

## Layout (plot frame: x east, y world Y, z south; the door and sails face north)

- **Base** (the store): a one-storey octagon round the column x 7, z 7,
  **9 across** (x 3..11, z 3..11; straight sides 5 long, chamfers of 3
  steps), 69 cells. Cobblestone walls Y 93..96 on a stone-brick floor
  (Y 93, walking Y 94, a step up from the grass); a **sloped roof ring of
  deepslate-tile stairs**: on the wall top at Y 97 (full tiles on the
  chamfers so the hips close) and round the tower's foot at Y 98, which is
  also the base's ceiling outside the tower; 4 clear rows inside (Y
  94..97). The **front door** (7, 3) north to the lane and the **farm
  door** (11, 7) east, each with a chiseled lintel and a cobblestone step
  outside on the grass (7, 2) and (12, 7). Windows west (3, 7) and back
  (7, 11). Inside, round the walls: **hay bales** 2 high (back-west),
  **grain barrels** 2 high (west and back), **meal sacks** (barrels) by the
  farm door for the cart, **store barrels** by the front door, **four
  chests**; the foot of the **sack hoist** (a barrel on the chain at
  (6, 6)); **ladder A** on a dark-oak post (7, 10) up through the ceiling
  into the tower; a lantern.
- **Tower**: an octagon round the same column (straight sides 3 long,
  chamfers of 2 steps) rising out of the base roof: **7 across** (x 4..10,
  z 4..10) for the **grey stone-brick milling storey** (walls from Y 99,
  the slab Y 98..99), a stone-brick **sloped course** (Y 104) where it
  steps in to **5 across** (x 5..9, z 5..9) for the bin storey (Y
  104..109), the **polished-andesite band** (Y 110) and the **dark-oak
  curb** the cap turns on (Y 111). Floors 2 thick (Y 98..99, 104..105,
  110..111). Glass slits on the milling and bin floors. 25 tall from the
  ground to the ridge; it rises 19 above the base roof.
- **Cap**: dark-oak plank walls 5 x 6 (x 5..9, z 5..10, Y 112..114,
  longer along the windshaft) with dark-oak corner posts and a pane in
  each side, riding the curb, 1 over the tower top at the back on a spruce
  deck; a deepslate-tile gable roof, ridge along z (eaves Y 114, ridge slab
  Y 117), flush at the front and 1 over at the back.
- **Sails**: a dark-oak **windshaft** at Y 114 from the hub (7, 114, 3)
  through the cap's front gable to a bearing in the back wall; four
  spruce-log **stocks** 6 long; on the trailing side of each a 2-wide
  **white-wool cloth** (z 4) behind a **spruce-fence lattice** (z 3),
  starting 2 out from the hub. A pinwheel turning anticlockwise seen from
  the front. They sweep x 1..13, Y 108..120: the lowest tip is **15 above
  the ground** and 10 above the base roof.
- **Milling floor** (Y 100): **one pair of millstones** (7, 6), a
  smooth-stone bed stone under a smooth-stone-slab runner, fed by a
  **hopper chute** (Y 102..105) from the grain bin above; a meal barrel in
  front; the **upright shaft** (7, 7) up the middle with its spur wheel
  (trapdoors, Y 103); a grindstone; ladder B on a dark-oak post; a lantern.
- **Bin floor** (Y 106): the **grain bin** (a barrel) over the chute, the
  hoist chain, ladder C on the wall; a lantern.
- **Cap floor** (Y 112): the windshaft with its **brake wheel** (a 3 x 3
  spruce ring, z 9) and the **wallower** (trapdoors, Y 113) on top of the
  upright shaft; the head of the hoist, whose chain hangs from the roof at
  (6, 6) down through every floor to the base; a lantern.
- **Pad**: grass on the usable area, the gravel lane in the 2-block border
  (Y 92). Open grass round the mill: x 2 on the west, x 12..13 on the east
  (the farm side), z 2 in front, z 12..13 behind.

Totals: box 16 x 29 x 16 (Y 92..120), 1,039 blocks incl. the pad and lane,
four lanterns. No entities.

## Decisions

- **The store is the base.** The granary's hay, grain barrels and chests
  moved into a one-storey stage round the tower's foot, so the mill is one
  building. The base is 9 across, the smallest octagon that leaves a store
  round the ladder and the hoist with a roof ring that reads; the tower
  above stays 7 / 5 across and four floors tall, so it stays the dominant
  shape (the base roof is at Y 98, the ridge at Y 117).
- **One room, no tower wall inside it.** The tower's walls start on the
  base's ceiling (Y 98..99) rather than coming down to the ground, so the
  base is a single 7-across room (45 cells), not a ring corridor round a
  tower. In vanilla blocks need no support.
- **Centred.** The mill stands on the plot's middle (axis x 7, z 7), the
  open grass a ring round it, 2 wide on the farm side and behind. A
  corner position would give one wider yard but the same area; it is a
  cheap change of `XC`, `ZC` if the user prefers it.
- **No cellar.** The base holds 8 hay bales, 13 barrels and 4 chests
  (the granary and the old ground floor held 8 hay, 12 barrels, 4 chests), so a
  cellar was not needed.
- **Hip tiles.** On the base's chamfers the eaves row is full deepslate
  tiles rather than stairs: stairs there leave a half-block gap into the
  room at each hip.
- **Steps outside, on the grass.** Both doors are a step up (Y 94); the
  steps stand on the usable area, never on the lane.
- **Farm door east.** The farm side is not fixed until a site is chosen:
  for a farm to the west, mirror the paste east-west.
- **One plot, sails over the lane.** Everything below Y 108 stands on the
  usable 12 x 12; the sails sweep x 1..13 at Y 108 and above, so the lane
  stays clear to head height and nothing leaves the plot.
- **One pair of millstones.** A 5-across inside takes one pair with the
  upright shaft, a ladder, the hoist and a meal barrel.
- **Ladders, not a stair.** A stair does not fit a 5- or 3-across inside;
  ladders A and B hang on dark-oak posts, ladder C on the tower wall.
- **One step in** with a sloped course, rather than a battered wall: it
  reads at the render scales and keeps the floors round and usable.
- **Overdrift stones.** The millstones are driven from above (spur wheel on
  the upright shaft), so the base stays clear.
- **No fantail or tail pole.** The cap is shown pointing into the wind; the
  curb under it is labelled as the ring it turns on.

## Sources

The plot rules (16 x 16 plot, 2-block lane), the walking level Y 93 and the
2-thick floors are the user's (USER); the brief (a tower mill with sails, a
milling floor with millstones and a hopper, grain storage, a sack/hoist floor
in the cap, a door to the farm side, ladders) is the user's issue (USER); a
thinner tower (review 1) and the storage folded into the base of the
windmill for more green space (review 2) are the user's (USER). **Every
size is an ESTIMATE**: the mill's position, the base's size, chamfer and
height, the tower radii and chamfer, the number of storeys, the cap, the
sail length and cloth width, the positions of the doors, ladders, hoist,
stones and storage. The constants in `windmill_kit.py` and
`windmill_common.py` carry the tags.

## 3D files and placement

No site is chosen yet, so the files are in the **plot frame**: X and Z from
the plot's north-west corner, Y world Y. Paste corner = the plot's north-west
corner X, **Y 92**, Z. The viewer (`windmill_viewer.html`) has a layer slider
for building it row by row.
