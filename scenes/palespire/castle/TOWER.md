# Palespire tower

One tower of the twin-tower castle on its own, for reuse in other layouts. It
is built by `build_single_tower()` in `castle.py` from the same constants, so a
correction there changes both modules.

- Base 11 x 11 (width USER, pilaster face to pilaster face; depth ESTIMATE:
  assumed square), 54 tall: shaft y 0-27, corner turrets from y 28 spanning
  13, eaves y 33, spire tips y 42, 48 and 53.
- Stone walls with stone brick trim, deepslate brick roofs and spires (USER).
- The same on all four faces: 2-block corner pilasters from the ground to the
  turrets; between them the plinth with four openings and the panel set back
  1 under a stepped pointed arch; inside it a second recess with the
  quatrefoil (stone stairs in its corners, USER), twin 10-tall lancets and
  a column of six small slit windows, each a stone stair under an
  upside-down one, leaving a slit half a block wide and a block tall (USER); 3 x 3 corner turrets on stepped
  corbels hanging 3 rows; three lit slits between the turrets; a 7 x 7
  central storey on the roof with two dark windows a face, 1 wide and 2
  tall (y 36-37, USER); nine spires, each one round cone to a single peak
  (USER).
- Inside: plank floors at walking surfaces y 4, 18 and 28 (belfry), a ladder
  in the back-left corner and one from the belfry to the roof deck. A tower
  that meets a curtain wall gets a doorway at the walk level
  (`build_tower(..., doors=(face,))`).

Sources and pixel measurements are in the style README. The export puts
design y 0 at in-game y 64; the paste corner is in
`palespire_tower_placement.txt` (two structure-block tiles, since the tower
is taller than 48).
