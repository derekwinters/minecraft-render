# Stone arch bridge

**Chosen design (Derek): pointed (gothic) arches with the fence parapet**, a
stone-brick wall railing between stone-brick posts. These are the defaults
(`ARCH_STYLE = 'pointed'`, `PARAPET = 'fence'`) and every headline render shows
them: the short span, the long span with a flat deck and the stepped long span,
together in `arch_bridge_chosen_site.png`. The other arch shapes and parapets
stay as switches and comparison renders.

A sibling of the ward stone bridge: the same castle stone palette, different
details. The arch shape and the parapet are switches, so one builder makes every
combination: round, segmental, pointed (gothic) or flat-lintel openings, and a
fence, posts or solid parapet. No merlons: the crenellated parapet stays the ward
bridge's look. It works over water or over land, as a short span on the shore
abutments alone or as a long span on piers in the water, with a flat deck or, as
an option, a stepped deck. No suspension.

Concept renders only: no 3D exports yet. The user gave no measurements: every
dimension is an ESTIMATE (a design proposal), recorded with its tag in
`arch_kit.py`. Every block is in `blockrender/palette.py`; the polished
andesite slab (kerbs on the deck steps) was added for this module.

## Frame

x runs along the bridge, left bank to right bank, seen from downstream; y is up
(design y is in-game y, water surface at sea level 63); z runs into the build
across the deck: z = 0 is the downstream face, the deck is z 0..4 and the
cutwaters point upstream (+z). x = 0 is the first open cell beside the left
abutment; the abutments run back into the banks from x = -1 and x = span.

## Palette

The ward bridge's blocks (the castle's greymantle style, light colourway),
defined in `arch_kit.PALETTE` so this module does not depend on the castle
folder:

- **Masonry**: stone bricks, weathered by position with cracked (18%) and mossy
  (12%) stone bricks.
- **Arch ring**: polished diorite voussoirs and stairs, chiseled stone-brick
  keystones, deepslate-brick stair springers; the segmental arches add a
  deepslate-brick hood course over the ring.
- **Deck**: stone-brick paving, polished andesite kerbs (stone-brick and
  polished andesite slabs on the steps), a cornice of upside-down stone-brick stairs on both faces; the lintel
  style uses smooth-stone lintels (the castle's paving block).
- **Feet**: cobblestone footings with a cobblestone-stair ledge, a cobblestone
  foot where the abutment faces meet the bank, deepslate-brick stair caps on the
  cutwaters.
- **Lights**: a lantern on each of the four bank-end posts (cobblestone,
  stone-brick wall, polished diorite), nowhere else.

## Switches (`build(openings, arch=, parapet=, stepped=, dry=)`)

| Arch style (`ARCH_STYLE`) | Deck above water | Short span | Long span | Arch |
|---|---|---|---|---|
| `round` | 7 (walk y=70) | 9 clear, rise 5 | 5, 7, 9, 7, 5 on 4 piers (45 clear, 59 long) | semicircle; narrower arches spring higher (y=64, 65) so all share the crown |
| `segmental` | 6 (walk y=69) | 13 clear, rise 3 | 11, 13, 11 on 2 piers (41 clear, 53 long) | flat circular segment, springs at the waterline, hood course over the ring |
| `pointed` (default, chosen) | 8 (walk y=71) | 8 clear, rise 6 | 6, 8, 8, 8, 6 on 4 piers (48 clear, 64 long) | two-centred, radius 0.8 x width; the two apex columns meet in stairs |
| `lintel` | 5 (walk y=68) | 6 clear | 5 x 5 on 4 piers (37 clear, 47 long) | flat smooth-stone lintel, bearing 1 on each support |

The deck sits on the ring at the crown (one course; two for the segmental, whose
hood runs over the ring), so each style has its own deck height and its own
bank height; the banks slope 1:1, so each abutment runs back as far as the deck
is high.

| Parapet (`PARAPET`) | Blocks |
|---|---|
| `fence` (default, chosen) | a stone-brick wall railing (1 high) between stone-brick posts with polished diorite slab caps, a post every 4 columns and over each pier |
| `posts` | stone-brick posts with diorite slab caps every 3 columns, 2-wide gaps between |
| `solid` | a plain stone-brick wall 1 high with polished diorite slab coping |

- **Stepped deck** (`stepped=True`): from each bank the deck climbs one block at
  a time to a raised crown. Every walking slope is built from slabs, never
  stairs (Derek's rule for all bridges, as on the ward 1 castle entrance): each
  1-block rise is a row of bottom slabs across the full deck width (stone-brick
  slabs, polished andesite slabs on the kerbs) and then the full block, so the
  walk climbs in half-block steps over 2 columns (`STEP_PITCH`). The steps sit
  over the supports, so every bay stays level and its arch rises with it: on the
  long span one slab step on each abutment and one on the bank-side cell of each
  pier up to the middle (crown +3); on the short span two slab steps on each
  abutment, 2 columns apart (crown +2). The parapet steps with the deck (a post
  or a raised piece of wall beside each slab step). The approaches meet the deck
  level with the bank, so there are no ramps. Stairs stay only where nobody
  walks: the arch rings and soffits, the springers, the upside-down cornice, the
  cutwater caps and the footing ledges.
- **Over land** (`dry=True`): the channel becomes a dry grassy hollow at the old
  water level with a 3-wide lane under the bridge; the bridge is unchanged.

## Supports

- **Piers**: 3 thick along the bridge, weathered stone bricks from the bed to the
  deck, a cobblestone footing 1 proud on every face up to y=63 (one row out of
  the water), topped with a sloped cobblestone-stair ledge.
- **Cutwaters**: upstream only, a 2-row nose (full pier width, then the tip with
  lower shoulders), deepslate-brick stair caps stepping down from y=66 to y=64;
  the footing follows the nose. The downstream face is flat.
- **Abutments**: solid weathered stone bricks into each bank, with a cobblestone
  foot along the bank slope and a dirt approach path on the bank.

## Constants (all in `arch_kit.py`)

| Constant | Value | Source |
|---|---|---|
| ARCH_STYLE, PARAPET | 'pointed', 'fence' | user (Derek chose) |
| STEPPED, DRY | False, False (both rendered) | ESTIMATE |
| ARCH_STYLES (deck_h, crown, short, long, rise, ratio) | see the table above | ESTIMATE |
| WATER_SURFACE, WATER_DEPTH, BED | 63, 3, 59 | ESTIMATE, ESTIMATE, COUNT |
| DECK_W, WALK_W | 5, 3 | ESTIMATE, COUNT |
| END_POST_H | 3 | ESTIMATE |
| FENCE_POST_EVERY, POSTS_EVERY | 4, 3 | ESTIMATE |
| PIER_T, BATTER | 3, 1 | ESTIMATE |
| FOOTING_TOP, CUTWATER_TOP | 63, 65 | COUNT |
| SHORT_ABUT_STEPS, LONG_ABUT_STEPS | 2, 1 | ESTIMATE |
| STEP_PITCH (columns per 1-block slab rise) | 2 | COUNT (user: every slope is slabs) |
| ROAD_W, FLOOR_TOP (over land) | 3, 62 | ESTIMATE, COUNT |
| REACH, LAND (terrain shown) | 6, 3 | ESTIMATE |
| WEATHER (block mix) | stone / cracked / mossy bricks 70 / 18 / 12 | ESTIMATE |

Open questions: the real crossing
widths and bank heights (each style here sets its own deck height); deck width
(3-wide walk, or wider for carts); whether the pointed and round arches should
spring from the waterline on every pier (a hump or a stepped deck instead of a
shared crown); lanterns over the piers too.

## Renders

`python -m blockrender scenes/greymantle/bridges/stone-arch/arch_bridge.py` writes
`out/arch_bridge_*.png`: lineup (the four arch styles), elevations (the four long
spans on one sheet), parapets (fence, posts, solid), and long_segmental_iso
(a segmental, posts-parapet variant). Every other render shows the chosen
pointed arches and fence parapet: chosen_site (short span, long span and
stepped long span together), long_pointed_iso, long_pointed_upstream,
long_pointed_stepped_iso, short_pointed_iso, short_stepped_iso, short_land.
