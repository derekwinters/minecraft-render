# Palespire tower

One tower of the twin-tower castle on its own, for reuse in other layouts. It
is built by `build_single_tower()` in `castle.py` from the same constants, so a
correction there changes both modules.

- Base 11 x 11 (width USER, depth ESTIMATE: assumed square), shaft to y 21,
  belfry 13 x 13 to y 28, middle spire tip y 42.
- The same on all four faces: plinth with openings, a 7-wide pointed-arch
  recess with a quatrefoil and twin lancets, the corbelled belfry with five
  lit slits a face, and nine spires.
- Inside: plank floors at walking surfaces y 4, 15 and 22 (belfry), a ladder
  in the back-left corner and one from the belfry to the roof deck. A tower
  that meets a curtain wall gets a doorway at the walk level
  (`build_tower(..., doors=(face,))`).

Sources and pixel measurements are in the style README. The export puts
design y 0 at in-game y 64; the paste corner is in
`palespire_tower_placement.txt`.
