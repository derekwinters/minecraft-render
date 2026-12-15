# Pale oak bridge

A concept for a light masonry arch bridge in the white pale-oak farmhouse palette
(the "white pale oak" cottage, `scenes/modular-castle/farmhouse_ranch/cottage_palettes.py`
option `a`). Starting concept renders only: no 3D exports yet. Every size is a
PROPOSAL (estimate); the user gave none.

```
python -m blockrender scenes/pale-oak-bridge/pale_oak_bridge.py
```

## The design

- **One arch module, repeated.** A short crossing is one arch between two shore
  abutments, no piers. A long crossing is the same arch three times on two piers in
  the water. The bridge is the same over water or land; over land the hollow under
  the arch is grass at the water-surface level (`pale_oak_bridge_short_land.png`).
- **Arches**: segmental, near-elliptical, rise about 0.45 of the open span
  (10 to 12 open: rise 5; 14 open: rise 6), springing under the water so the ring
  leaves the water at the surface. Polished diorite ring, each step of the
  underside smoothed with an upside-down polished diorite stair.
- **Spandrels and abutments**: calcite (the whitest stone), on stone-brick footings;
  a polished diorite course on the abutment face toward the water.
- **Piers** (long span): 3 thick, pointed cutwaters on both faces capped with
  polished diorite stairs just above the water, and a slim polished diorite pilaster
  up each face to the coping.
- **Deck**: 5 wide (a 3-wide pale-oak plank walkway between two polished diorite
  coping rows). It rises in one-row steps (pale-oak stairs on the walkway) from
  walking level 0 at the banks to 2 over the short arch and 3 over the long
  bridge's middle arch; it never dips over a pier.
- **Railings**: pale-oak fence on the coping, two high on the low side of each step.
- **Lights**: stripped pale-oak posts with a lantern at both ends of the bridge and
  over each pier.

## Sizes (as rendered)

| | Short span | Long span |
|---|---|---|
| Open between the banks | 11 | 40 (10 + 3 + 14 + 3 + 10) |
| Deck length (with 3 on each bank) | 17 | 46 |
| Arches | 1 x 11, rise 5 | 10 + 14 + 10, rise 5 / 6 / 5 |
| Piers | none | 2, 3 thick |
| Walking level at the crown | 2 above the banks | 3 above the banks |

Shared: deck width 5, water surface 3 below the banks, water 4 deep.

## Code

- `bridge_kit.py`: the role palette (`PALETTE`), the shared dimensions and
  `build_bridge(world, spans, pier_w, camber, water)`, which builds the bridge and
  its banks for any list of arch spans (one span = abutments only).
- `pale_oak_bridge.py`: the scene; span lists and view settings as constants.

## Open questions and estimates

- All sizes are estimates: deck width, arch spans and rise, pier thickness, water
  depth and bank height.
- No exports yet; add a Litematica export and the module `exports` once a design
  is chosen.
