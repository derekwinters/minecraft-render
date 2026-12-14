# Keeper's house on the animal farm

Ward id `animal_farm` (placeholder before), plots (0, 1) + (0, 2) + (0, 3): design x 24..39, z 40..87, world
X 2640..2655, Z -208..-161, chunks 165,-13..-11 (16 wide x 48 deep, usable 12 x 44). A NEW DESIGN (proposal) in the
greymantle style: form `farmhouse / keepers_house` (`castlekit/forms/farmhouse_keepers.py`), spec `buildings/animal_farm.json`,
measurements and sources in `styles/greymantle.json` under `forms.farmhouse`.

    python -m blockrender scenes/modular-castle/farmhouse_spec.py    # renders in out/
    python scenes/modular-castle/farmhouse_export.py                 # litematic, nbt, viewer, obj, placement, README
    python scenes/modular-castle/ward_map.py                         # the ward map shows the building

## Placement and why

House 12 x 8 at module x 2..13, z 2..9 (world X 2642..2653, Z -206..-199), door on the north (-z) wall toward the armory and gate
court, back door on the south wall onto the yard. It is at the end of the plot nearest the gate side (the kitchen house is beside
the middle plot, so a house there would split the pens). Export paste corner X 2642, Y 92, Z -208.

## Design

| What | Value | Source |
|---|---|---|
| Shell | stone-brick body (70/18/12 weathering), cobble base, dark oak doors, slate roof, steep gable along x | kit standard (CATALOG) |
| Floors / storey | 2-thick loft floor, one 6-row storey + loft, windows at floor + 1..2 | USER / agreed standard |
| Size | 12 x 8 | BRIEF (roughly) |
| Rooms | keeper's room (bed, chest, lantern, barrel, table) behind a partition with a door; feed store (hay, barrels, composter); kitchen corner (furnace, smoker, barrel, sink, serving table, campfire in the chimney); hay loft by ladder | BRIEF; layout ESTIMATE |
| Yard | fenced, z 10..20, 12 wide: crop bed, trough (2 water cauldrons), 2 composters, feed hay, barrel, dirt path to a fence gate with two lantern posts | ESTIMATE |
| Crop bed | wheat, carrots, potatoes, beetroot: 8 farmland each (rows along z, z 11..18), one water channel between carrots and potatoes | USER (farm conventions: multiples of 8, water within 4) |
| Remaining space | z 21..45 (about 25 rows x 12) is left open for pens and fields | |

## Checks

- Crop bed (`farmhouse_export.check_crops`, run by the export, the scene and the tests): 8 per crop, no bare farmland, 8 water blocks,
  every farmland block within 4 of water on the same level.
- All blocks stay inside the usable area from the walking level up to the lane overhead height; only the chimney's trapdoor ring
  overhangs the east lane high up (the same as the kitchen house).
- Export block count equals the World (1,391 with the pad layer); nothing unexported; viewer opens on desktop and phone size with
  no console errors.
- Hay, barrels and the chimney campfire are the only flammables; no lava on the plot.
