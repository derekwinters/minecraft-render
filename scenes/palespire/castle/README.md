# Palespire twin-tower castle

Two gothic towers joined by a crenellated curtain wall, after the user's
reference picture. Every size, its source and how it was measured is in the
style README (`scenes/palespire/README.md`); the constants are at the top of
`castle.py`.

## As built

| Part | Size |
|---|---|
| Towers | 11 x 11 (width USER, depth ESTIMATE), 2-thick walls, the left at x 0-10, the right at x 28-38 |
| Shaft | y 0-21: plinth y 0-2 with four openings a face, ledge y 3, corner strips |
| Arch recess | every face: 7 wide (x 2-8), 1 deep, y 4-17 with a pointed head to y 20, deepslate frame; quatrefoil y 14-17, twin lancets y 6-12, small holes up both edges |
| Belfry | 13 x 13, corbelled out 1 at y 21; pale walls y 22-26 with five lit slits a face (y 23-26), dark cornice y 27, eaves and roof deck y 28 |
| Spires | a spire on each belfry corner (tip y 33); a 7 x 7 central storey (y 29-32) with pale 3 x 3 turrets in its corners (tips y 39); the middle spire on a pale 3 x 3 body (tip y 42) |
| Curtain wall | x 11-27 (17 long), front face at z 3 (set back 3), 3 thick; five stepped buttresses and four slits (y 6-10); machicolation corbels y 13, band and walk floor y 14 (walk surface y 15), parapet y 15, merlons y 16 |
| Interiors | floors at walking surfaces y 4, 15 (the walk) and 22 (belfry); ladders; a doorway from each tower onto the walk |

## Files

- `castle.py`: the constants and the builder (`build_tower`, `build_curtain`,
  `build_castle`, `build_single_tower`).
- `castle_renders.py`: every render of this module and of the tower module.
- `castle_export.py`: Litematica, structure block and viewer files for both.
- `compare_reference.py`: the reference picture next to a render from a
  similar camera. Not a site scene (the reference is not in the repo); run it
  by hand.

## Placing it in game

The exports leave the grass out. Design y 0 (the first stone course) is put
at in-game y 64 (`GROUND_Y` in `castle_export.py`, an ESTIMATE: no site is
given yet), x runs east and z south, so the front faces north. The paste
corner is in `palespire_castle_placement.txt`: X -2, Y 64, Z -2 with the
default offset. The belfry slits are yellow stained glass: put a light
behind them to get the lit look of the reference.
