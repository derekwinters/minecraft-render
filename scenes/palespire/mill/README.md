# Palespire mill and granary

A building for food processing and storage in the Palespire town: a tall,
slender square stone **windmill tower** with four sails on its front, joined
to a **granary hall** with a grain loft under its roof, a bake oven corner and
a cool storage cellar under its floor.

The user asked for "something for food processing or storage" in Palespire
(USER), and for good lighting (every room lit), clear walking paths (doors,
stairs and ladders that really connect every level, 2 high) and rooms that
aren't crowded (USER, standing preferences). The mill-and-granary design and
every number below are proposals (ESTIMATE).

It is told apart from the other styles' food buildings by its Palespire shape:
a square tower about four times as tall as it is wide with corner pilasters,
string courses, open slits under stone brick lintels and a deepslate brick
pyramid cap, beside a workshop-family stone hall with a pointed door and a
45-degree deepslate brick gable (not greymantle's bakery, butcher or food
farm, nor Frosthaven's timber granary).

## Files

| File | What it is |
|---|---|
| `mill.py` | the scene: the cellar, the windmill tower and its floors, the mill works and sails, the stairs, ladder and rails, the fittings and the lights; stamps the hall; checks the walks and the light; writes every render and the 3D files |
| `granary.mason.yaml` | the granary hall, written in Mason with the workshop hall words (`workshop hall:`, `hall opening:`), every size on its line with its source |

Render and export with

```
python -m blockrender scenes/palespire/mill/mill.py
```

Renders (`out/palespire_mill_*.png`): `iso` (front-left, labelled),
`iso_back` (back-right), `front` (front elevation with rulers), a plan per
floor (`plan_cellar` y -3, `plan_ground` y 2, `plan_loft` y 6, `plan_bin`
y 12, `plan_sack` y 17, `plan_cap` y 25), `section` (z >= 4, through the
tower's shaft and the hall) and a cutaway per floor (`cutaway_cellar`,
`_ground`, `_loft`, `_bin`, `_sack`, `_cap`); 3D files in
`out/palespire_mill_3d/` (litematic, nbt, mcstructure, Bedrock mcpack,
viewer, placement note).

Before it draws anything the scene checks itself and stops if a check fails:
a player can walk (no jumps, 2 clear overhead) from the street to the hall,
the cellar, the loft, the tower and both back and tower doors; the ladder is
whole from the ground to the cap floor with room to step off at every floor;
every walkable cell inside has a block light of at least 8 (no mob
spawning, rooms well lit); and the windmill stays out of the roofs (the
sails' whole sweep a block clear of the cap, the hall's roof and the
ground, no block poking through a roof).

## Sizes

Coordinates as everywhere in the repo: x across the front, y up, z into the
build. The hall's front-left corner is x 0, z 0; y 0 is the floor course
(the walking surface inside y 1, the grass y -1). The tower stands at
negative x, against the hall's left wall.

| What | Size | Source |
|---|---|---|
| Granary hall | 11 x 9 (x 0-10, z 0-8), walls 5 rows with the ceiling on row 5 (the loft floor), 2 x 2 stone brick pilasters on the right corners, corbels under the side eaves, a 45-degree deepslate brick gable to the street (ridge y 11) with finials | walls USER (workshops); sizes ESTIMATE |
| Hall openings | a pointed front door (x 4-6, a spruce door in the middle and open sidelights, stone brick ring) with a step; open lancets at x 2 and 8 in front, z 2 and 6 down the right, x 3 at the back; a back door at x 6 to the fields; in the gable, the loft's loading door (x 5, y 6-7) under a spruce hoist beam with a chain and a hay bale, and a slit in the back gable | ESTIMATE |
| Windmill tower | walls 7 x 7 (x -8 to -2, z 1-7), 1 thick, stone on a stone brick foot; a 2 x 2 stone brick pilaster on every corner, 1 proud (footprint 9 x 9, x -9 to -1, z 0-8); stone brick string courses at y 10 and 20; walls to y 26 | ESTIMATE |
| Tower floors | five, floor blocks at y 0, 5, 10, 15, 20 (walking y 1, 6, 11, 16, 21), 4 rows of air each, the cap floor 6 | ESTIMATE |
| Cap | a corbel table of upside-down stone brick stairs on y 26, a deepslate brick eave band on y 27 (11 x 11, 1 out from the pilasters), a pyramid of deepslate brick stairs to y 31, a deepslate brick tip, a wall post and a chain to y 34 | ESTIMATE |
| Tower openings | open 1 x 2 slits under stone brick lintels in each face's middle (left: floors 2-5, the meal floor has the door; back: all five; front: floors 2-4; right: floors 3-5, over the hall roof); a spruce door in the left face with a step; a 1 x 2 passage from the hall (x -2 to 0, z 4) | ESTIMATE |
| Ladder | up the tower's back-right inside corner (x -3, z 6) on the back wall, from y 1 through a hole in every floor to the cap floor | ESTIMATE |
| Mill works | the millstone on the stone floor (walking y 6): a grindstone on a bed of smooth stone slabs, the floor smooth stone; an upright stripped spruce shaft from it to y 24; the windshaft through the front wall at y 24 and 3 out from it to a spruce plank hub on z -3, a 3 x 3 spruce brake wheel on it in the cap room | ESTIMATE |
| Sails | four stripped spruce stocks, 8 long, in a + on z -3, 2 in front of the cap's eave (y 16-32, x -13 to 3; the sweep, radius 8.9 round the hub, keeps a block of air from the cap, the tower's front, the hall's roof and the ground), white wool cloth 2 wide from 3 out to each tip, trailing each stock | ESTIMATE |
| Cellar | under the whole hall (x 0-10, z 0-8): stone brick walls and floor, floor blocks y -5, 4 rows of air (y -4 to -1) under the hall floor | ESTIMATE |
| Loft stair | spruce stairs along the hall's back wall, x 2 (y 1) to x 6 (y 5), up to the loft at x 7; a hole in the loft floor over x 3-5 with a spruce fence rail round it | ESTIMATE |
| Cellar stair | stone brick stairs along the hall's right wall, z 2 (y 0) down to z 6 (y -4), the cellar floor at z 7; a hole in the hall floor over z 3-5 with a spruce fence rail round it; entered from the front-right corner (x 9, z 1) | ESTIMATE |
| World placement | the hall's floor course at Y 64, its front-left corner at X 0, Z 0; the front faces north. Paste corner X -13, Y 59, Z -3 (the cellar goes 5 rows down: dig it out first) | ESTIMATE: no site given yet |

## Rooms

| Room | What's in it | Light |
|---|---|---|
| Hall ground floor (y 1) | the bake oven corner at the back-right (a lit smoker, the butcher's job block, and a lit furnace under a stone brick hood, its chimney up through the loft and roof to y 11); the composter (the farmer's job block) and three flour barrels by the front door; a crafting table; a hay bale; the middle of the floor left open | four lanterns hanging from the loft floor |
| Cellar (y -4) | the cool store: three barrels on a strip of packed ice along the front; three chests along the left wall; seven barrels along the back wall | four lanterns hanging from the hall floor |
| Grain loft (y 6) | hay bales along both low eaves (where there is only 1 row of headroom), three barrels of grain; walkable 2 high from x 2 to x 8 | four lanterns hanging from the roof, 2 clear under them |
| Tower meal floor (y 1) | flour sacks (four barrels) and a chest; the doors from the hall and the outside on one straight line across | two lanterns |
| Tower stone floor (y 6) | the millstone and its bed in the middle, a barrel of grain | two lanterns |
| Tower bin floor (y 11) | grain bins: three hay bales and a barrel | two lanterns |
| Tower sack floor (y 16) | two chests and a barrel for sacks | two lanterns |
| Tower cap floor (y 21) | the windshaft, the brake wheel and the top of the upright shaft | three wall torches |

Outside: a torch on the wall either side of the front door; dirt paths to the
front, back and tower doors.

## Decisions

- **A mill and a granary in one building**: processing (the millstone, the
  bake oven) and storage (the loft, the tower's bin and sack floors, the
  cellar) together, so it answers both halves of "food processing or
  storage".
- **A square tower, not a round one**: Palespire's towers are square with
  corner pilasters (the brewery already has the round tower); a smock or
  tower mill reads as a windmill from its sails and cap.
- **Sails fixed in a +**: block sails can't turn. The + reads cleaner in
  blocks than an X, and keeps the lowest tip (y 16) well over the hall roof
  (ridge y 11).
- **Sails clear of every roof**: the sails stand on z -3, on a windshaft 3
  out from the front wall, 2 in front of the cap's eave band (which reaches
  z -1). On z -1 the top sail ran through the cap's eave at y 27 and lay
  flat against its slope, and the whole sail cross touched the tower's
  pilasters. The check also asks that the circle the sails would sweep
  turning (radius 8.9) keeps a block of air from the cap, the tower, the
  hall's roof and the ground, that nothing of the mill works sits in or
  against a roof, and that nothing but the oven chimney and the finial
  stands above one.
- **Every floor reachable**: the hall's floors by real stairs (the walk
  check passes them), the tower's by one ladder through all five floors
  (a 5 x 5 room has no space for a stair with landings). There is no
  loft-level door between the loft and the tower: the hall's roof meets the
  tower wall there, with 1 row of headroom; the two are joined on the ground
  floor.
- **Railed holes**: each stair's hole in the floor above is closed off by a
  spruce fence on its open sides, so nobody walks into it.
- **Job blocks**: a composter (farmer) and a smoker (butcher) in the hall,
  each with free floor in front of it; the grindstone stands in for a
  millstone (it is also the weaponsmith's job block, so a villager may take
  it).
- **Open windows**, as on the castle and the workshops: slits and lancets are
  open holes, no glass.

## Limitations and open estimates

- Mason has no words yet for a cellar, a stair between floors, a ladder, a
  square tower's floors, a mill's works or sails, so only the hall is in
  Mason; the rest is built in `mill.py` (as the quarry builds its pit and
  crane).
- The hall's front door has open sidelights (the workshop hall's pointed
  door), so the lancet at the back is set out of line with them and with the front lancets: no window looks straight through the hall.
- Every size above is an estimate and can change: the tower's height and
  number of floors, the sails' length, the hall's size, the cellar's depth
  and the fittings.
