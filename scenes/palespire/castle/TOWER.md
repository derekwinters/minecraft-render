# Palespire tower

One tower of the twin-tower castle on its own, for reuse in other layouts.
`tower.mason.yaml` describes it (`gothic tower:`, every number with its
source), and the castle (`castle.mason.yaml`) builds both its towers from
that file, so a correction there changes both modules; the workshop street
stamps it too. Its sidecar `tower.mason.toml` names the views, labels and 3D
files. x and z are the file's frame: the shaft x 4-14, z 4-14.

- Base 11 x 11 (width USER, pilaster face to pilaster face; depth ESTIMATE:
  assumed square), 54 tall: shaft y 0-27, corner turrets from y 28 spanning
  13, eaves y 33, spire tips y 42, 48 and 53.
- Stone walls with stone brick trim, deepslate brick roofs and spires (USER).
- The same on all four faces but for the corner slits (below): 2-block corner pilasters from the ground to the
  turrets; between them the plinth with four openings and the panel set back
  1 under a stepped pointed arch; inside it a second recess, the inset
  wall (u 2-8 across a face, symmetric), with the quatrefoil (stone stairs in its
  corners, USER), twin 10-tall lancets and, on the same wall (USER), a
  column of six small slit windows on each side of the lancets, by the
  pilasters (u 2 and u 8, every face, USER), with full blocks between them
  and the lancets (USER); each slit is an inner-corner stone stair under an
  upside-down one in the inset wall's corner cell, a slit half a block wide
  and a block tall with half a block of stair between it and the corner
  (USER); each corner cell opens toward the front or back face, so the side
  faces show solid corner cells; 3 x 3 corner turrets on stepped
  corbels hanging 3 rows, a lit slit 4 tall (y 29-32) in each turret
  face; three lit slits 3 tall (y 29-31) between the turrets, one plain
  row under the eaves (USER); a 7 x 7
  central storey on the roof with two open windows a face, 1 wide and 2
  tall (y 36-37, USER); nine spires, each one round cone to a single peak
  (USER).
- Every window is open, no glass (USER: the openings read dark from
  shadow, not a dark block); only the belfry and turret slits are lit yellow glass.
- Inside: plank floors at walking surfaces y 4, 17 and 28 (belfry), a solid
  3 x 3 pier up the middle and a solid column in each corner (so a window
  looks into a dim bay, not through the tower), a ladder up the pier in the
  left bay and one from the belfry to the roof deck. A tower
  that meets a curtain wall (`twin towers:`) gets a doorway at the walk level
  that turns beside the room's corner
  column, and leaves out the corner slit beside the doorway passage.

Sources and pixel measurements are in the style README. The export puts
design y 0 at in-game y 64; the paste corner is in
`palespire_tower_placement.txt` (two structure-block tiles, since the tower
is taller than 48).
