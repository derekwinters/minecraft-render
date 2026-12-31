# Palespire mining quarry

A small open stone quarry for the Palespire town: a stepped pit cut into the
grass, a timber crane tower standing on its floor, timber shoring on its sheer
walls, loose stone piled round it, and a small stone quarry house on the rim.

The user asked for a mining quarry for Palespire with three requirements
(USER): the pit kept **small**, the **crane tower kept**, and the **quarry
building small**. Every number below is an ESTIMATE chosen within those.

## Files

| File | What it is |
|---|---|
| `quarry.py` | the scene: the ground, the pit, the shoring, the ladders, the crane tower and the stone piles; stamps the house; writes every render and the 3D files |
| `quarry_house.mason.yaml` | the quarry house, written in Mason with the workshop hall words (`workshop hall:`, `hall opening:`, `hall blocks:`), every size on its line with its source |

Render and export with

```
python -m blockrender scenes/palespire/quarry/quarry.py
```

Renders: `out/palespire_quarry_iso.png` (front-left, labelled),
`_iso_back.png` (back-right), `_front.png` (front elevation),
`_plan.png` (plan cut at y 1), `_section.png` (section through the crane
tower, z >= 6), `_cutaway.png` (the house above y 2 taken off); 3D files in
`out/palespire_quarry_3d/`.

## Sizes

Coordinates as everywhere in the repo: x across the front, y up, z into the
build. The house's front-left corner is x 0, z 0; y 0 is the walking surface
(the grass at y -1).

| What | Size | Source |
|---|---|---|
| Pit | 15 x 13 (x 11-25, z -3-9), 4 blocks right of the house and 3 ahead of its front | USER (small), size ESTIMATE |
| Steps | down the front and left sides: a rim ledge 3 down, a middle ledge 5 down, each 3 wide | ESTIMATE |
| Pit floor | 7 below the grass (floor top y -7), 9 x 7 | ESTIMATE |
| Back and right walls | sheer, the full 7 down, about a third of their columns notched a block or more deeper in | ESTIMATE |
| Rock | a row of dirt under the grass, then stone patched with andesite (16 %), diorite (8 %), cobblestone (5 %) and gravel (3 %) in 2 x 2 x 2 lumps; one row under the pit floor | ESTIMATE |
| Rim | coarse dirt and gravel worn into the grass up to 2 out; a few grass cells just outside the cut dug a block down | ESTIMATE |
| Shoring | on the sheer back and right walls: a spruce log post every 4 blocks from the floor to the grass, stripped spruce log walers on rows -5 and -2 between them; the steps' low walls stand unshored | ESTIMATE |
| Ladders | down the left wall of each step at z 7 | ESTIMATE |
| Crane tower | 3 x 3 (x 21-23, z 5-7) toward the back-right of the floor, 2 in from the sheer walls; spruce log corner posts from the floor to y 5, stripped spruce log rings on rows -4, 0 and 4, spruce fence lattice in the middle of three faces, a plank back and a ladder on the left face | USER (keep it), sizes ESTIMATE |
| Platform | 5 x 5 spruce planks on y 6 (13 above the floor) with a fence rail and a lantern | ESTIMATE |
| Mast and jib | the mast from the platform to y 10 with a fence spike; the jib a spruce log on y 10 from x 14 to 25, knee braces of upside-down stairs under it | ESTIMATE |
| Hoist | a chain from the jib at x 15 holding a block of stone at y -3, 2 over the middle ledge | ESTIMATE |
| Counterweight | a block of cobblestone on a chain under the jib's tail (x 25) | ESTIMATE |
| Stone piles | six loose piles of stone, cobblestone, andesite and diorite, 1-2 high: in front of the pit, right of it, behind it, on the pit floor, on the middle ledge under the hoist and by the house's front | ESTIMATE |
| Quarry house | 7 x 7 (the workshops are 11 x 9), walls 5 rows with the ceiling on row 5, 1-wide stone brick corner pilasters, corbels under the side eaves, a 45-degree deepslate brick gable to the street (ridge y 9) and a stone brick chimney to y 11 | USER (small), sizes ESTIMATE; walls 5 rows USER (from the tower hall) |
| House openings | a spruce front door in a stone brick ring with a step, a side door toward the pit, open slits | ESTIMATE |
| House inside | a stonecutter (the mason's job block), a grindstone, two barrels, dressed stone bricks; a hanging lantern | ESTIMATE |
| Outside the house | a 2 x 2 stack of dressed stone bricks by the side door and a dirt path from the side door to the rim | ESTIMATE |
| World placement | the walking surface at Y 64, the house's front-left corner at X 0, Z 0; the front faces north. Paste corner X -4, Y 56, Z -7 | ESTIMATE: no site given yet |

## Decisions

- **Steps on two sides, sheer walls on two.** The front and left sides step
  down in ledges, so a worker can climb out by the ladders toward the house;
  the back and right walls drop sheer, so from the front-left the tall
  worked faces and their shoring face the viewer.
- **The tower stands on the floor**, toward the back-right, with its jib
  reaching over the steps toward the house, to lift stone up out of the pit.
- **The house is a workshop hall**, the same family as the glassmaker,
  brewery and stonemason (`../workshops/`), only smaller, so it reads as
  Palespire: stone walls on a stone brick foot, deepslate brick roof, stone
  brick trim, open slits, spruce floor and doors. A stonecutter makes it a
  villager workplace (mason), as the stonemason.
- **No ore blocks**: the library has none yet; the rock is stone with
  andesite, diorite, cobblestone and gravel patches.

## Open estimates

Every size above but the three requirements is an estimate and can change:
the pit's size and depth, the number and width of the steps, the tower's
height and the jib's reach, and the house's size and fittings.
