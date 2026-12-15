# Timber covered bridge (concept)

A first, simple concept for a warm timber covered bridge in the palette of the modular
castle's farmhouse, spruce cottage and logging hut. It is not tied to a site. The user gave
no measurements, so **every size is an estimate** (a design proposal), recorded as a named
constant: the cross-section, levels and blocks in `bridge_kit.py`, the two spans in
`timber_bridge.py`.

    python -m blockrender scenes/timber-bridge/timber_bridge.py

## One family, two spans

Both spans are built by the same code (`bridge_kit.build`): the deck, truss sides, portals
and roof are the same, and only the clear span and the number of piers change.

| | Short span | Long span |
|---|---|---|
| Deck length | 17 | 45 |
| Clear span (between the abutment faces) | 11 | 39 |
| Supports | two shore abutments only | abutments and 2 river piers, three 11-block bays |

## Frame and levels

x runs along the bridge, y is up, z runs across the deck (z = 0 is the front truss). The
river or gully runs along z.

- Water surface at y = 0 (3 deep, gravel bed); bank grass top at y = 3.
- Deck row at y = 3 (planks inside, the sill logs at the two edges), so the walking level
  (y = 4) is **one stone stair** up from the bank.
- The sill logs at y = 3 leave **3 clear rows** over the water at the sides; the middle
  stringer at y = 2 leaves 2.

## Cross-section and timber

- **Deck 5 wide** (z 0..4), **3 clear inside**: the two outer deck-edge blocks are a
  horizontal stripped-spruce **sill log** on each truss side, running the full length of the
  bridge (one long log laid along the bridge, resting on the abutments and pier caps), with
  3 rows of spruce planks between them on a middle stringer log over the open span.
- **Truss sides**: seen from outside, the side reads bottom to top as the sill log, then
  the fences and posts standing **directly on it** (no plank row or other block between).
  A stripped-spruce post every 4 blocks; **spruce fences** between the posts at railing
  height (an open railing, no solid knee wall); an open window row
  with upside-down spruce stairs as knee braces at each post (arched openings), and a
  dark-oak log top plate. Clear height 3 to the plate. The fences stand only on the two
  truss sides, so the 3 x 3 portals stay open.
- **Dark-oak tie beams** across each inner post pair, with a hanging lantern under every
  other one (inside, not visible in these renders).
- **Roof**: dark-oak stair gable, ridge along the bridge, dark-oak plank ridge with a slab
  cap; 1-block eaves on both sides and a 1-block hood past each portal.
- **Portals**: a 3 x 3 opening with braced upper corners under a dark-oak lintel, spruce
  gable infill above.

## Stone

- **Abutments**: 3 long, 1 wider than the deck on each side; cobblestone footing from the
  river bed to the water line, stone bricks (a little mossy and cracked) up to the deck
  seat, stone-brick slab caps on the wings.
- **Piers** (long span): 3 thick, cobblestone footing and a cutwater nose on both faces,
  stone bricks above, a dark-oak log cap beam under the sills and stringer.
- **Approach**: one stone-brick stair across the deck width, an oak-fence lantern post each
  side of each portal (the farm's lantern post), a dirt path up to the step.

## Over water or over land

The design does not change: `build(..., over='land')` swaps the water for a grass gully
floor (`timber_bridge_short_land.png`). Over dry land the abutments are simply retaining
ends; the long span's piers stand on the ground.

## Palette sources (PROPOSAL)

| Role | Block | From |
|---|---|---|
| Deck, gable infill | spruce planks | spruce cottage |
| Side railing | spruce fence | spruce cottage (same wood) |
| Posts, sill logs, stringer | stripped spruce log | logging hut frame posts |
| Plate, ties, lintel, pier caps | dark oak log | logging hut timber |
| Roof | dark oak stairs, planks, slab | logging hut and spruce cottage roofs |
| Footing | cobblestone | farm walls and outbuildings |
| Abutments, piers | stone bricks | farm walls |
| Lantern posts | oak fence, lantern | farm lantern posts |

## Renders (out/)

- `timber_bridge_compare.png`: both spans side by side
- `timber_bridge_short_iso.png`, `timber_bridge_short_side.png`, `timber_bridge_short_land.png`
- `timber_bridge_long_iso.png`, `timber_bridge_long_side.png`

The iso views cut the bank and the river open at the front of the abutment wings
(`ISO_CUT_Z`) so the abutments and piers show.

## Open (not done in this concept)

- No 3D exports, interiors or cutaways yet; no site.
- All sizes need the user's numbers, in particular the real span and bank heights.
