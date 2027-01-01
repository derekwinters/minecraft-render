# Windmill

A module in the `greymantle` style: a **slender tower mill
on a low storage base** on **one whole 16 x 16 plot**, to stand beside the
food farm (the farm grows the grain, the mill grinds it, the base bakes
and stores it, the cool cellar under it keeps it). The mill stands
in the middle of the usable 12 x 12 inside the 2-block gravel lane with
open grass all round it; only the sails sweep out over the lane, at least
15 above it. Built with the style's roles and Canvas from
`scenes/greymantle/castlekit` (nothing in that folder changed).

Review history:

1. A thinner building, perhaps with a side building, not the big chunky
   tower. The tower went from 11 / 9 / 7 across
   in a squat drum to **7 across tapering to 5**, four floors tall, with
   the grain storage in a separate granary beside it.
2. The second building folded into the windmill's base, for a little more
   green space. The granary is gone: its store
   is now a **low one-storey octagonal base, 9 across**, round the tower's
   foot, under a short sloped roof ring the tower rises out of. The mill
   moved to the middle of the plot; it covers 71 of the 144 usable cells
   (it was 90), leaving **73 open** (it was 54).
3. Food processing and storage brought in from the Palespire mill: one
   windmill building rather than two. The base gains a **bake oven
   corner** (a lit smoker, the butcher's job block, and a lit furnace
   under a stone-brick hood, its stack on the back-right wall up through
   the roof ring), the **farmer's composter** and flour barrels; under it
   a **cool cellar** (barrels on packed ice, grain barrels, a double chest,
   hay, lanterns) down a walkable, railed stone-brick flight. The
   Palespire mill's loft has no room here (the base roof is 4 rows), so
   the extra grain storage went into the cellar. The above-ground
   footprint and the open grass are unchanged (73 of 144).

Vanilla Minecraft has no milling: the millstones, shafts and wheels are
dressing; the barrels, chests and hay are working storage, the smoker and
furnace really cook, and the smoker and composter are job blocks (butcher,
farmer). Packed ice keeps nothing fresh in the game (food does not spoil):
it is dressing that says "cool store".

## Files

| File | What it is |
|---|---|
| `windmill.mason.yaml` | the windmill in Mason: the base, tower, cap, sails and works in words, a `furniture:` line for each thing in its rooms; each line's note names its measurement |
| `windmill.mason.toml` | its pictures (the sixteen below, the sidecar's cuts and labels) and its 3D files in `out/windmill/` |

```
python -m blockrender.mason build scenes/greymantle/windmill/windmill.mason.yaml
python -m pytest -q tests/test_mason_windmill.py
```

Renders (`out/*.png`): `windmill_iso_front`, `windmill_iso_rear`,
`windmill_front` (elevation), `windmill_side` (elevation from the east),
`windmill_plan_site` (the whole plot cut under the sails: the open grass),
`windmill_plan_cellar` (the cool cellar), `windmill_plan_ground` (the base
storey), `windmill_plan_milling`, `windmill_plan_bin`, `windmill_plan_cap`,
`windmill_cutaway_cellar` (the cellar in 3D), `windmill_cutaway_ground`
(the base storey in 3D: the oven corner and the stairs down),
`windmill_cutaway_milling`, `windmill_cutaway_cap`, `windmill_section` (at
x 7, looking west, the cellar under the base) and `windmill_section_farm`
(at z 7 through the cellar, the base, the tower and the farm door,
looking south).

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
  (7, 11). Inside (the room x 4..10, z 4..10), kept clear on the cross
  from the front door to the farm door and ladder A:
  - the **bake oven corner** at the back right: a lit **smoker** (the
    butcher's job block) at (10, 9) and a lit **furnace** at (9, 10), both
    facing the cook's cell (9, 9), under a **stone-brick hood** (masonry
    over each, Y 95..97, a lip of upside-down stone-brick stairs round
    it); the **chimney**, a 1 x 1 stone-brick stack on the chamfer wall at
    (11, 9), a block clear of the tower, from the roof ring's eaves (Y 97)
    up to Y 101 with a stone-brick wall on top;
  - the **farmer's composter** (10, 8) just inside the farm door, **meal
    sacks** (barrels) at (10, 5..6) for the cart, **flour barrels** (5..6,
    4) and **two chests** (8..9, 4) by the front door, **hay bales** 2 high
    (5..6, 10);
  - the **stairs down** to the cellar along the left wall (x 4): the top
    stair (4, 5) is stepped off sideways from (5, 5), the floor open over
    z 5..8, a spruce-fence rail on its room side (x 5, z 6..8) and across
    its far end (4, 9);
  - the foot of the **sack hoist** (a barrel on the chain at (6, 6));
    **ladder A** on a dark-oak post (7, 10) up through the ceiling into
    the tower; three lanterns hung from the ceiling, the lit smoker and
    furnace.
- **Cellar** (the cool store): under the base's octagon, the same 7-across
  room (45 cells) with **3 clear rows** (walking Y 90, floor Y 89 of stone
  bricks, ceiling the base's floor Y 93), cobblestone walls under the
  base's walls, earth round it. Down a flight of **four stone-brick
  stairs** along the left wall (x 4, z 5..8, Y 93 down to Y 90), closed
  under with cobblestone, landing straight on at (4, 9): no jumps, 2
  clear overhead all the way. Round the walls: **five barrels on packed
  ice** along the front (z 4), a **double chest** (10, 5..6) with a barrel
  beside it, **grain barrels** 2 high at (10, 8..9) and (7..9, 10), **hay
  bales** 2 high (5..6, 10); the middle 5 x 5 left open; three lanterns
  hung under the base's floor.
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

Totals: box 16 x 32 x 16 (Y 89..120), 1,717 blocks incl. the pad, the
lane and the earth round the cellar (561 dirt), nine lanterns. No
entities. Every walkable cell in the base and the cellar has block light
8 or more (the test measures it).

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
  cheap change of `XC`, `ZC`.
- **The cellar under the base, not the grass.** The cellar is the base's
  own octagon dug down, so nothing shows above ground and the plot keeps
  its 73 open cells; it holds 16 barrels, 2 chests and 4 hay, with the
  base's 5 barrels, 2 chests and 4 hay and the tower's 2 barrels: 23
  barrels, 4 chests and 8 hay in all (it was 15, 4 and 8), and the base is
  less crowded than before.
- **The stairs along the left wall.** The left wall's straight inside is 5
  long: four stairs and the landing at the foot. The flight starts at the
  front end (stepped off sideways from the top stair's high half) so its
  foot lands straight on; the back-left cell over the landing is railed.
  The cellar stays 3 rows tall because a 4-row cellar needs a fifth stair.
- **The oven in the back-right corner.** The farm door's side, away from
  the stairs and off the cross of paths; the stack stands on the chamfer
  wall a block clear of the tower (a stack against the tower reads as part
  of it) and far from the sails, which turn in front.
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
2-thick floors are USER; so are the brief (a tower mill with sails, a
milling floor with millstones and a hopper, grain storage, a sack/hoist floor
in the cap, a door to the farm side, ladders), a thin tower and the storage
folded into the base of the windmill for more green space (USER); the food
processing and storage of the Palespire mill (cool cellar, bake oven
corner, composter, more grain storage) in this one building (USER),
good lighting, clear walking paths and uncrowded rooms (USER, standing
preferences). **Every
size is an ESTIMATE**: the mill's position, the base's size, chamfer and
height, the tower radii and chamfer, the number of storeys, the cap, the
sail length and cloth width, the positions of the doors, ladders, hoist,
stones and storage, the cellar's depth and size, the stairs, the oven
corner, the chimney and every fitting. The notes in `windmill.mason.yaml`
carry the sources.

## 3D files and placement

No site is chosen yet, so the files are in the **plot frame**: X and Z from
the plot's north-west corner, Y world Y. Paste corner = the plot's north-west
corner X, **Y 89**, Z: the cellar goes 3 rows under the grass, so dig the plot
out to Y 89 first (or paste over the ground). The viewer (`windmill_viewer.html`) has a layer slider
for building it row by row.
