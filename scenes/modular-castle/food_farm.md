# Food farm (Greymantle ward, plan D)

Build code: `food_farm.py` (layout, renders), `food_farm_export.py` (3D files + README), `test_food_farm.py`.
Renders: `python -m blockrender scenes/modular-castle/food_farm.py` writes `out/food_farm_*.png`
(iso front, back, gate, west half, east half; plan with crops as stand-in colours; front elevation; section).
3D: `python scenes/modular-castle/food_farm_export.py` writes `out/food_farm_3d/` (litematic, nbt, obj/mtl,
responsive viewer, placement note, README).

## Where
1 x 3 strip on chunks 166..168, -11 (ward_map.md): X 2656..2703, Z -176..-161. Paste corner 2656, 92, -176.
Ground layer Y 92, walking level Y 93, gate faces north. The farmhouse (plot (3, 2), across the street) is not part of this model.

## Layout (local x 0..47 west to east, z 0..15 north to south)
- Lane border 2 wide (gravel); oak fence on z 1 (north, 2-wide gate at x 23..24) and x 1 (west).
- Main path 2 wide at z 2..3. Plots z 4..11 (2 x 8). South strip z 12..13: service bay (x 3..12),
  south walk (x 14..35), sweet berry bed 8 x 2 (x 36..43). Curtain z 14..15 and x 46..47; corner tower notch x 44..45, z 12..13 empty.
- 9 water channels (x 2, 5, 10, 16, 21, 27, 32, 38, 43), 15 plots in pairs round them, gap paths at x 13, 24, 35 and a 2-wide path at x 41..42.
- Plots west to east: sugar cane, cactus, wheat, carrots, potatoes, beetroot, torchflower, pitcher plant, pumpkin, melon,
  dye flowers, nether wart, mushrooms, cocoa, bamboo; the 16th is the sweet berry bed on the back wall.
- `check()` asserts every cell of all 16 plots is within 4 blocks of water, the columns tile the usable width, the gate is centred.

## Sources
USER / WARD: footprint, chunks, paste corner, plot 2 x 8, 16 crops, 2-wide gate in the middle of the north side, berry bed on the back wall, notch.
ESTIMATE: channel width, path layout, service bay, cane/bamboo/cocoa heights, lantern posts, curtain and tower heights (context only).

## Library changes (own commit)
New procedural blocks: cactus, bamboo, torchflower, pitcher_plant, sweet_berry_bush, red/brown mushroom, melon_stem, cocoa;
export states for them (farmland exported wet, 2-tall pitcher plant both halves).
