# Nether portal room in the lava house

Plot (3, 2), chunk 168, -12 (world X 2688..2703, Z -192..-177). The room is the `portal_room=True`
option of `lava_house.lava_house` (builder `lava_house.portal_fit`), so the lava house is still built
and exported on its own. Scene and checks: `portal_room.py`; export: `portal_room_export.py`.

    python -m blockrender scenes/modular-castle/portal_room.py     # checks + renders in out/
    python scenes/modular-castle/portal_room_export.py            # litematic, nbt, viewer, obj, placement

## Design (cell frame: x, z from the plot corner, y 0 = walking level)

| What | Value | Source |
|---|---|---|
| Frame | 4 x 5 obsidian, x 6..9, z 10, y -1..3 (inner portal 2 x 3 at x 7..8, y 0..2) | BRIEF size; ESTIMATE position (centred on the door aisle x 6..9) |
| Bottom row | sunk in the ground slab (y -1); top row meets the upper slab (y 4) | BRIEF |
| Thresholds | polished blackstone bricks, floor top row, z 9 (approach) and z 11 (back exit), x 6..9 | BRIEF |
| Drop-off | barrel (6, 0, 11) on a hopper (6, -1, 11) pointing -x into a chest (5, -1, 11) | ESTIMATE (the full castle runs this hopper into the storage line) |
| Work wall | smithing table (12, 0, 9), crafting table (12, 0, 10), barrels (12, 0..1, 11) | ESTIMATE |
| Bench | polished blackstone stairs x 3, z 9..10 (west wall) | ESTIMATE |
| Armour stand | (11, 0, 12), entity | ESTIMATE |
| Windows | the two z 10 ground windows get a blackstone surround and a crying obsidian keystone | ESTIMATE |

Changes to the existing lava house, and why:
- The east dripstone bench (x 12, z 9..10) and the 1-high stalagmite at (12, 0, 11) are replaced by the
  work wall; the west dripstone bench becomes the blackstone bench.
- The hanging lantern at (7, 3, 10) would sit inside the frame's top row, so it moves to (7, 3, 9).
- Nothing at z <= 8 changes (cauldrons, dripstone, lava, curb). The tall gable window of the old design does
  not fit: the ground storey has only y 0..3 under the upper slab band, so the window stays y 1..2.

## Checks (run by `portal_room.py`, all pass)

- Frame: 14 obsidian, 6 portal blocks, bottom row sunk, slab under it intact.
- All 62 ground cells reachable from the door have y 0..2 clear; the stair foot (3, 12), approach,
  back exit, drop-off, work wall, bench and armour stand are all reachable; side passages x 4..5 and x 10..11
  keep both sides of the frame connected.
- Differs from the lava-only house in 58 blocks, all at z 9..12; no lava, cauldron or curb cell changed.
- Barrels are 4 blocks from the nearest lava (fire range 3); the original lava house checks still pass.
- Export block count equals the World (1,625; 1,607 for the lava house alone); the armour stand is the only
  unexported entity.
