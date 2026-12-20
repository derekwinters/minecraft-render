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
  stone-brick wall, polished diorite), nowhere else; on the world grid also on
  the fence posts whose world x ends in 0 (see *World grid placement*).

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
| `fence` (default, chosen) | a stone-brick wall railing (1 high) between stone-brick posts with polished diorite slab caps, a post every 4 columns and over each pier (on the world grid: a post with a lantern only on every world x ending in 0, see below) |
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

## World grid placement (`build(..., grid=True, west_x=100)`)

Derek's rule for placing bridges and paths in game: **fence posts on the bridge
surface stand only on world coordinates ending in 0 (`POST_GRID` = 10), each
with a lantern (`LIGHT_GRID` = 10); nothing but the rail on the 5s.** The
coordinate is the in-game one along the bridge (world X or world Z, whichever
the bridge runs along), so paths started anywhere line up. Grid mode is opt-in
and works with the fence parapet only (the chosen one); with it off, every
build is the approved one block for block.

- **Placement**: `grid_origin(openings, arch, west_x)` gives the offset that puts
  the west bank-end post on world x = `west_x` (a multiple of 10, i.e. on a 0;
  100 in the renders, `GRID_WEST_X`). `build(..., grid=True, west_x=...)`
  returns the World in world x; `info` keeps the bridge's local x and gives the
  offset as `info['ox']` (world x = local x + ox) and the posts as
  `info['grid_posts']`, `(local x, world x, lit)` (every grid post is lit).
- **Posts**: a post on both faces at every column strictly between the bank-end
  posts whose world x ends in 0, and none anywhere else (no post on the 5s).
  These replace the approved fence's post every 4 columns, the posts over the
  pier middles and the posts beside the slab steps. Short span with the west
  post on 100: posts on 110 and 120 (approved: 104, 108, 112, 116, 120). Long
  span: 110, 120, 130, 140, 150, 160 (approved: every 4 from 104 to 160 plus
  115, 126, 137 and 148 over the piers).
- **Post style** (`LIT_POST`, one of `LIT_POSTS`): a body at rail level, a top
  piece above it, and the lantern standing on the top piece (in game a lantern
  stands on a wall post). Pending Derek's pick; `build(..., lit_post=...)`
  overrides it per build and an unknown name raises `ValueError`.

  | `LIT_POST` | Body (rail level) | Top piece |
  |---|---|---|
  | `'stone'` (default) | stone bricks (the weathered mix) | stone-brick wall |
  | `'stone_diorite_top'` | stone bricks (the weathered mix) | diorite wall |
  | `'diorite_wall'` | diorite wall | diorite wall (a thin 2-high diorite post) |
  | `'diorite_block'` | polished diorite | diorite wall |

- **Rail**: the stone-brick wall railing between posts, as approved, including on
  every x ending in 5. On the stepped deck, where a slab step has no post the
  rail just steps: it rises one block on a stone-brick block over the step cell
  (the approved wall-under logic).
- **Bank-end posts**: unchanged (cobblestone, stone-brick wall, polished diorite,
  lantern), both lit. With the west one on 100 the east one lands on 123 (short
  span, 24 long) or 163 (long span, 64 long), not on the grid. Pending Derek:
  extending the deck one block onto each bank would put the ends on 100 and 125
  (short) or 100 and 165 (long); `GRID_END_EXTEND` (0) is kept for it and the
  builder refuses other values until that is decided.

### Fence material (`build(..., grid=True, fence_material=...)`)

Derek: "Can we try different materials for the fences? Keep the fence and post
materials the same. Try deepslate variants, diorite, etc." `FENCE_MATERIAL`
(default `'stone_brick'`, pending Derek's pick) names one of `FENCE_MATERIALS`;
`build(..., fence_material=...)` overrides it per build and an unknown name
raises `ValueError`. Any material but the default is built on the grid only
(`grid=True`, otherwise `ValueError`):

- **Rail**: that wall block everywhere between the posts (the 5s included).
- **Grid posts** (the 0s): `FENCE_POST_H` (2) blocks of the same wall, the lower
  one at rail level, lantern on top; no full block (Derek dislikes blocks on the
  posts). `lit_post` is unused.
- **Bank-end posts**: as approved (cobblestone, stone-brick wall, polished
  diorite, lantern).

The default `'stone_brick'` keeps the approved stone-brick rail and the
`LIT_POST` posts; with the grid off every build is unchanged.

| `FENCE_MATERIAL` | Wall block |
|---|---|
| `'stone_brick'` (default, current) | `stone_brick_wall` |
| `'deepslate_brick'` | `deepslate_brick_wall` |
| `'polished_deepslate'` | `polished_deepslate_wall` |
| `'cobbled_deepslate'` | `cobbled_deepslate_wall` |
| `'deepslate_tile'` | `deepslate_tile_wall` |
| `'diorite'` | `diorite_wall` |
| `'tuff_brick'` | `tuff_brick_wall` |
| `'polished_blackstone_brick'` | `polished_blackstone_brick_wall` |
| `'andesite'` | `andesite_wall` |

Renders: `arch_bridge_grid.py` (see *Renders*).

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
| POST_GRID (grid mode: fence posts only on world x divisible by) | 10 (none on the 5s) | user (Derek) |
| LIGHT_GRID (grid mode: lanterns on posts divisible by) | 10 (every grid post) | user (Derek) |
| LIT_POSTS (grid mode: post styles, body + top piece) | stone, stone_diorite_top, diorite_wall, diorite_block | user (Derek) |
| LIT_POST (grid mode: the post style built) | 'stone' | ESTIMATE (pending Derek's pick) |
| FENCE_MATERIALS (grid mode: rail and post wall block per name) | see *Fence material* | user (Derek: one material, deepslate variants, diorite, etc.) |
| FENCE_MATERIAL (the fence material built) | 'stone_brick' | ESTIMATE (pending Derek's pick) |
| FENCE_POST_H (grid post height in a non-default fence material, walls) | 2 | user (Derek: no block on the posts) |
| GRID_WEST_X (grid mode: example world x of the west bank-end post) | 100 | ESTIMATE |
| GRID_END_EXTEND (deck extended onto each bank) | 0 (only 0 is built) | pending Derek |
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

`python -m blockrender scenes/greymantle/bridges/stone-arch/arch_bridge_grid.py`
writes `out/arch_bridge_grid_*.png`, the chosen design on the world grid with the
west bank-end post on x = 100: short_iso and long_iso (flat decks), short_front
(front elevation with in-game X and Y rulers, gold dashed lines on the 0s where
the posts stand and faint grey ones on the 5s, rail only), long_stepped_iso (the
rail stepping between posts) and lit_posts (close-ups of the post on x = 110 in
the four `LIT_POSTS` styles, 2x2), fence_materials (the same close-up in each
of the nine `FENCE_MATERIALS`, 2 across, the current stone brick first) and
fence_deepslate_iso (the whole short span with a deepslate-brick rail and
posts). Tests:
`python -m unittest scenes/greymantle/bridges/stone-arch/test_arch_grid.py`.
