# Nether portal room in the lava house (variant `portal_room`)

Plot (3, 1), chunk 168, -13 (the lava house moved there from (3, 2) in Dec 2026; paste corner X 2688, Y 92, Z -208). Built on the real ward-style lava house (form `cauldron_hall`, with the
smelting hall), as an option: the spec variant `portal_room` in `buildings/lava_house.json`, drawn by
`castlekit/forms/lava_house_portal.py`. Without the variant the house is unchanged.

    python -m blockrender scenes/modular-castle/portal_room.py     # checks + renders in out/
    python scenes/modular-castle/portal_room_export.py            # litematic, nbt, viewer, obj, placement
    # Ward('v10_ward').build(ids=['lava_house'], variants={'lava_house': 'portal_room'})

## Where, and why

The smelting hall fills the ground back room (furnace row z 10 with ore chests to y 2, output chain
sunk in the floor layer at z 11, stair along z 12, one-wide working aisle z 9). A 4 x 5 frame with its
bottom row sunk in the floor slab, headroom y 0..2 and approach cells on both sides does not fit
there, and across the cauldron hall it would cut the 4-wide central aisle. So the portal is on the
upper storey's back room: frame x 8..11 at z 10 (own frame, y 5..9), bottom row in the upper slab's top row
(y 5, slab row y 4 stays), portal walks at y 6, thresholds at z 9 and z 11, a 1-wide corridor at x 12
joins both sides and the stair arrival (x 10, z 12) to the gallery.

## Kept / dropped (all values ESTIMATE or BRIEF, in the variant)

- Kept: drop-off barrel (5, 6, 11) on a hopper (y 5) into a sunk chest (4, 5, 11); smithing table,
  crafting table and two stacked barrels on the x 3 wall (z 9..11); armour stand (11, 6, 12).
- Dropped: the blackstone bench (its wall holds the work wall), the ground-window surrounds with
  crying obsidian keystones (the upper windows are the house's own accent set), the lantern move (the
  hanging lantern at (7, 9, 10) stays, nothing hangs inside the frame).
- Replaced: the four upper dripstone benches (x 3 and x 12, z 10..11).

## Checks (run when the form builds; a failure raises)

Frame 14 obsidian + 6 portal blocks, slab under it intact; every reachable upper cell has y 6..8 clear;
both sides of the portal reachable from the stair top; nothing reachable before is cut off; work wall,
drop-off, chest and stand reachable; no overlay block on the stair or stairwell or below y 5 (so no
lava, cauldron, curb, furnace, hopper or ground cell changes); barrels more than 3 blocks from lava.
`test_castlekit.test_lava_house_portal_room_overlay` checks the diff against the plain house.
