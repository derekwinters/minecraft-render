# Palespire twin-tower castle

Two gothic towers joined by a crenellated curtain wall, after the user's
reference picture. Plain stone walls and deepslate brick roofs (USER). Every
size, its source and how it was measured is in the style README
(`scenes/palespire/README.md`); the constants are at the top of `castle.py`.

## As built

| Part | Size |
|---|---|
| Towers | 11 x 11 (width USER, depth ESTIMATE), 54 tall (y 0-53), the left at x 0-10, the right at x 28-38 |
| Shaft | y 0-27: a 2 x 2 corner pilaster on every corner from the ground to the turrets; between them a 4-row plinth (y 0-3, four openings a face) flush with the pilasters, with a slab ledge on top |
| Arch recess | every face: the 7-wide panel (x 2-8) set back 1, up to a stepped pointed head (apex y 26); inside it the inset wall, x 2-8 (symmetric, USER), set back 1 more (head y 23-25, single-cell apex) with the quatrefoil (y 20-23, stone stairs in its four corner cells), twin lancets (y 8-17) and a column of six small slit windows on each side of them, by the pilasters (x 2 and x 8, y 6-22, USER height and place; on every face, USER), with full blocks between them and the lancets (USER); each an inner-corner stair under an upside-down one in the inset wall's corner cell, the tall back into the wall and the front quarter at the reveal, leaving a slit half a block wide half a block in from the reveal (x 2.5-3.0 / 8.0-8.5, USER; in the inset wall, USER); each corner cell opens toward the front or back face only, so the side faces show solid corner cells; the two corner columns by the curtain wall leave out the y 18-19 slit beside the doorway |
| Belfry | corner turrets 3 x 3, overhanging the shaft by 1 on both axes (13 across), on stepped corbels hanging to y 25; turret walls y 28-33 with a 4-tall lit slit (y 29-32, USER) in each outer face; belfry walls between them flush with the pilasters, y 28-32, three 3-tall lit slits a face (y 29-31, USER), with one plain stone row (y 32) under the eave band |
| Roof | deepslate brick eave band and roof deck at y 33; a spire on each corner turret (tip y 42); a 7 x 7 central storey (y 34-38, merlons y 39) with two open 1 x 2 windows a face (y 36-37, USER height) with 3 x 3 turrets in its corners (to y 41, spire tips y 48); the tallest spire in the middle on a stone body (tip y 53). Every spire is one round cone of deepslate brick stair rows with the corners pulled in (USER) |
| Windows | every window is an open hole, no glass (USER: "It looked dark just from shadows not deepslate"); only the belfry and turret slits are lit yellow glass. In the renders the openings read dark from the renderer's sky light |
| Curtain wall | x 11-27 (17 long), front face at z 2 (set back 2), 3 thick; a flat face with four inset arched bays (USER: inset arches, not buttresses), 3 wide and recessed 1 at a 4-block pitch (x 13-15, 17-19, 21-23, 25-27; the piers between them the unrecessed face), each full width to y 12, then a one-row head (USER) at y 13: upside-down stairs each side, the middle cell open with a slit centred in it (y 8-11, 1 deep into the bay's back, plain back); a 1-wide inset at the left end (x 11); stone brick stairs at the foot: a stepped sill in each bay and a stepped plinth at each pier, never above y 6; machicolation corbels y 15 (stone brick stairs), a 1-row stone brick band y 16, then the deepslate brick parapet (USER): a continuous base row y 17 and merlons on every other block y 18; walk floor y 16 (surface y 17), a deepslate brick rail along the back at y 17 |
| Interiors | floors at walking surfaces y 4, 17 (the walk) and 28 (belfry); a solid 3 x 3 pier up the middle of each room and a solid column in each corner, so each room is four window bays; a ladder up the pier in the left bay and one from the belfry to the roof deck; a doorway from each tower onto the walk, turning beside the room's corner column |

## Files

- `castle.py`: the constants and the builder (`build_tower`, `build_curtain`,
  `build_castle`, `build_single_tower`).
- `castle_renders.py`: every render of this module and of the tower module.
- `castle_export.py`: Litematica, structure block and viewer files for both.
- `compare_reference.py`: side-by-side sheets of the reference picture and
  the renders (the whole castle, the tower at the same block height with
  lines at the key heights, and close-ups of the quatrefoil and the roof at
  one scale). Not a site scene (the reference is not in the
  repo); run it by hand.

## Placing it in game

The exports leave the grass out. Design y 0 (the first stone course) is put
at in-game y 64 (`GROUND_Y` in `castle_export.py`, an ESTIMATE: no site is
given yet), x runs east and z south, so the front faces north. The paste
corner is in `palespire_castle_placement.txt`: X -2, Y 64, Z -2 with the
default offset. The build is 54 tall, so the structure-block export comes in
two tiles (y 0-47 and 48-53); the placement note gives each tile's corner.
The belfry slits are yellow stained glass: put a light behind them to get
the lit look of the reference.
