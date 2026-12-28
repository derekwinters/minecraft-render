# Timber covered bridge (concept)

A first, simple concept for a warm timber covered bridge in the palette of the modular
castle's farmhouse, spruce cottage and logging hut. It is not tied to a site. No measurements
were given, so **every size is an estimate** (a design proposal). It is written in Mason,
three files here, each with its `.mason` twin rewritten by `to-mason` and a sidecar
naming its pictures: `timber_bridge.mason.yaml` (the long span),
`timber_bridge_short.mason.yaml` (the short span) and `timber_bridge_short_land.mason.yaml`
(the short span over a dry gully). They replaced the Python `bridge_kit.py` and
`timber_bridge.py`; each line's note names the constant of theirs it follows.

    python -m blockrender.mason build scenes/greymantle/bridges/timber

## One family, two spans

Both spans are written with the same lines: the deck, truss sides, portals and roof are
the same, and only the clear span (the river's width and the bridge's length) and the
number of piers (`piers: 2` or `piers: 0`) change.

| | Short span | Long span |
|---|---|---|
| Deck length | 17 | 45 |
| Clear span (between the abutment faces) | 11 | 39 |
| Supports | two shore abutments only | abutments and 2 river piers, three 11-block bays |

## Frame and levels

x runs along the bridge, y is up, z runs across the deck. The deck's front-left corner is
at x 5, z 5 of the site (the old scripts' frame moved 5 along x and 5 across). The river or
gully runs along z, across the whole site; the banks run on to the site's edges.

- Water surface at y = 0 (3 deep, gravel bed); bank grass top at y = 3.
- Deck row at y = 3 (spruce planks across the full width, post feet at the two edges),
  so the walking level (y = 4) is **one stone stair** up from the bank.
- The sill logs and the middle stringer at y = 2 leave **2 clear rows** over the water.

## Cross-section and timber

- **Deck 5 wide** (z 0..4), **3 clear inside**: 3 rows of spruce planks at y = 3 on a
  middle stringer log (y = 2) over the open span, between the two truss sides.
- **One long sill log** on each truss side: a horizontal stripped-spruce log at y = 2
  runs continuously along the bottom of the whole bridge (resting on the abutments and
  pier caps); the posts stand on the deck's edge row (the old Python dropped them one row
  to the sill).
- **Deck edge under the fences**: between the posts the y = 3 row at each edge is the
  same spruce planks as the deck floor, so the floor runs out to the side.
- **Truss sides**: seen from outside, the side reads bottom to top as the sill log, the
  plank deck edge, then the fences standing **directly on the planks**.
  A stripped-spruce post every 4 blocks; **spruce fences** between the posts at railing
  height (an open railing, no solid knee wall); an open window row
  with upside-down spruce stairs as knee braces at each post (arched openings), and a
  dark-oak log top plate. Clear height 3 to the plate. The fences stand only on the two
  truss sides, so the 3 x 3 portals stay open.
- **Dark-oak tie beams** across each inner post pair, with a hanging lantern under every
  other one (inside, not visible in these renders).
- **Roof**: dark-oak stair gable, ridge along the bridge, dark-oak plank ridge with a slab
  cap; 1-block eaves on both sides and a 1-block hood past each portal.
- **Portals**: a 3 x 3 opening with braced upper corners under a dark-oak lintel, the
  gable over it open (the old Python filled it with spruce planks).

## Stone

- **Abutments**: 3 long, 1 wider than the deck on each side; cobblestone footing from the
  river bed to the water line, stone bricks (a little mossy and cracked) up to y = 2, flush
  with the bank grass; the sill logs are set into its top course so they bear on stone at
  y = 1, and stone-brick slab caps on the wings sit beside the plank deck edge.
- **Piers** (long span): 3 thick, cobblestone footing and a cutwater nose on both faces to
  the water line, one stone-brick course at y = 0, and a dark-oak log cap beam at y = 1
  under the sill logs and stringer (one row lower than before, to carry the lowered sill).
- **Approach**: one stone-brick stair across the deck width, an oak-fence lantern post each
  side of each portal (the farm's lantern post), a dirt path up to the step.

## Over water or over land

The design does not change: `ground: ..., dry` swaps the water for a grass gully
floor (`timber_bridge_short_land.mason.yaml`, `timber_bridge_short_land.png`). Over dry land the abutments are simply retaining
ends; the long span's piers stand on the ground.

## Palette sources (PROPOSAL)

| Role | Block | From |
|---|---|---|
| Deck, gable infill | spruce planks | spruce cottage |
| Side railing | spruce fence | spruce cottage (same wood) |
| Posts, sill and base logs, stringer | stripped spruce log | logging hut frame posts |
| Plate, ties, lintel, pier caps | dark oak log | logging hut timber |
| Roof | dark oak stairs, planks, slab | logging hut and spruce cottage roofs |
| Footing | cobblestone | farm walls and outbuildings |
| Abutments, piers | stone bricks | farm walls |
| Lantern posts | oak fence, lantern | farm lantern posts |

## Renders (out/)

- `timber_bridge_compare.png`: both spans side by side (the long span's sidecar puts the
  short span's file beside it)
- `timber_bridge_short_iso.png`, `timber_bridge_short_side.png`, `timber_bridge_short_land.png`
- `timber_bridge_long_iso.png`, `timber_bridge_long_side.png`

Each label quotes the line of the file it shows.

## Open (not done in this concept)

- No 3D exports, interiors or cutaways yet; no site.
- All sizes need real measurements, in particular the real span and bank heights.
