# Windmill

A NEW MODULE (proposal) in the `greymantle` style: a **tower mill** on **one
whole 16 x 16 plot**, to stand beside the food farm (the farm grows the grain,
the mill grinds it). Everything at grade stands on the usable 12 x 12 inside
the 2-block gravel lane; only the sails sweep out over the lane, at least 13
above it. Built with the style's roles and Canvas from
`scenes/greymantle/castlekit` (nothing in that folder changed).

Vanilla Minecraft has no milling: the millstones, shafts and wheels are
dressing; the barrels, chests and hay are working storage.

## Files

| File | What it is |
|---|---|
| `windmill_common.py` | plot rules, the role palette, octagon helpers, the walk check (with ladder climbing), the light count |
| `windmill_kit.py` | the constants (source-tagged) and `build()`; the walk routes |
| `windmill.py` | the eleven renders (below) |
| `export_windmill.py` | `.litematic`, `.nbt`, the layer-by-layer HTML viewer and the placement note in `out/windmill/` |
| `test_windmill.py` | plot fit, lane clearance, walk routes, ladders, taper, sails, shafts, millstones and chutes, hoist, glow, export checks |

```
python -m blockrender scenes/greymantle/windmill/windmill.py
python -m blockrender scenes/greymantle/windmill/export_windmill.py
python -m unittest scenes/greymantle/windmill/test_windmill.py
```

Renders (`out/*.png`): `windmill_iso_front`, `windmill_iso_rear`,
`windmill_front` (elevation), `windmill_side` (elevation from the east),
`windmill_plan_ground`, `windmill_plan_milling`, `windmill_plan_sack`,
`windmill_cutaway_ground`, `windmill_cutaway_milling`,
`windmill_cutaway_sack` and `windmill_section` (at x 7, looking west).

## Layout (plot frame: x east, y world Y, z south; the door and sails face north)

- **Tower**: an octagon round the column x 7, z 8 (straight sides 5 long,
  chamfers of 3 steps) that **tapers in two steps**, each marked by a sloped
  course of stairs: the **cobblestone ground storey** 11 across (x 2..12,
  z 3..13, Y 93..97) with its cobblestone course (Y 98); the **grey
  stone-brick milling storey** 9 across (x 3..11, z 4..12, Y 98..103) with
  its stone-brick course (Y 104); the top ring 7 across: a polished-andesite
  band (Y 104) and the **dark-oak curb** the cap turns on (Y 105). Floors 2
  thick (Y 98..99 and 104..105). Glass slits on the floors' faces.
- **Cap**: dark-oak plank walls 7 x 9 (x 4..10, z 4..12, Y 106..108, longer
  along the windshaft) with dark-oak corner posts and a pane in each side,
  riding the curb and overhanging the tower top on a spruce deck; a
  deepslate-tile gable roof, ridge along z (eaves Y 108, ridge slab Y 112),
  flush at the front and 1 over at the back.
- **Sails**: a dark-oak **windshaft** at Y 108 from the hub (7, 108, 2)
  through the cap's front gable to a bearing in the back wall; four
  spruce-log **stocks** 7 long; on the trailing side of each a 2-wide
  **white-wool cloth** (z 3) behind a **spruce-fence lattice** (z 2: an
  outer rail, cross bars every other block, a tip bar), starting 2 out from
  the hub. A pinwheel: the sails turn anticlockwise seen from the front, as
  most tower mills. They sweep x 0..14, Y 101..115: the lowest tip is **8
  above the ground** and the arms over the lane are at Y 106 and up.
- **Grain store** (walking Y 94, a step up from the lane): the **front
  door** (7, 3) from the lane and the **farm door** (12, 8) on the east face,
  each with a chiseled lintel and a cobblestone step; hay bales 2 high on the
  west wall, grain barrels 2 high along the back, five chests and more
  barrels round the walls; ladder A on a dark-oak post; a sack (barrel) on
  the hoist chain; a lantern.
- **Milling floor** (Y 100): two pairs of **millstones** (5, 8) and (9, 8),
  each a smooth-stone bed stone under a smooth-stone-slab runner, fed by a
  **hopper chute** (Y 102..105) down from its grain bin above; a meal
  barrel outside each; the **upright shaft** (7, 8) up the middle with its
  spur wheel (trapdoors, Y 103); a grindstone for dressing the stones;
  ladder B on its post; a lantern.
- **Sack floor** in the cap (Y 106): a **grain bin** (barrel) over each
  chute; the windshaft with its **brake wheel** (spruce rim and fence
  spokes, z 7) and the **wallower** (trapdoors) on top of the upright shaft;
  the head of the **sack hoist**, whose chain hangs from the roof at (6, 10)
  down through both floors to the ground floor; sacks by the head of ladder
  B; a lantern.
- **Pad**: grass on the usable area, the gravel lane in the 2-block border
  (Y 92).

Totals: box 16 x 24 x 16 (Y 92..115), 1,289 blocks incl. the pad and lane,
three lanterns. No entities.

## Decisions

- **One plot, sails over the lane.** The tower and everything below Y 101
  stand on the usable 12 x 12; the sails sweep the full plot width (x 0..14)
  so they can be 7 long. Over the lane they are at Y 106 and above, so the
  lane stays clear to head height (the test checks nothing over the lane
  below Y 97) and nothing leaves the plot.
- **Off-centre by half a block.** The tower's octagons have odd widths, so
  their axis is x 7, half a block west of the plot's middle; the sails then
  reach x 0 on the west and x 14 on the east.
- **Farm door on the east.** The farm side is not fixed until a site is
  chosen; the door faces east here. For a farm to the west, mirror the paste
  east-west.
- **Ladders, not a stair.** A stair between the 4-row floors does not fit
  inside the 9- and 7-across interiors without filling them; each ladder
  rises against a dark-oak post (the slab holds it through the floor).
- **Taper in two steps** with a sloped course at each, rather than a
  battered (stepped every row) wall: it reads at the render scales and keeps
  the floors round and usable.
- **Overdrift stones.** The millstones are driven from above (spur wheel on
  the upright shaft), so the ground floor stays clear for storage.
- **No fantail or tail pole.** The cap is shown pointing into the wind; the
  curb under it is labelled as the ring it turns on. A fantail at the back
  would leave the plot or crowd the back gable.

## Sources

The plot rules (16 x 16 plot, 2-block lane), the walking level Y 93 and the
2-thick floors are the user's (USER); the brief (a tower mill with sails, a
milling floor with millstones and a hopper, grain storage, a sack/hoist floor
in the cap, a door to the farm side, ladders) is the user's issue (USER).
**Every size is an ESTIMATE**: the tower radii and chamfer, the storey
heights beyond the style's standard, the cap, the sail length and cloth
width, the positions of the ladders, hoist, stones and storage. The
constants in `windmill_kit.py` and `windmill_common.py` carry the tags.

## 3D files and placement

No site is chosen yet, so the files are in the **plot frame**: X and Z from
the plot's north-west corner, Y world Y. Paste corner = the plot's north-west
corner X, **Y 92**, Z. The viewer (`windmill_viewer.html`) has a layer slider
for building it row by row.
