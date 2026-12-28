# Ward 1 front wall: texture and depth mockups (proposal)

There are two rounds; round 2 is described at the end.

## Round 1

Ward 1's front curtain was built in game, close to the greymantle stone wall rail
curtain (`buttressed_wallrail`) but with a different tall corner tower. The user finds it
boring. In game the stone bricks blend smoothly, and the black block outlines in the old
renders had made plain brick look busier than it is. These mockups are drawn **without block outlines**,
with soft edge shading in place of Minecraft's smooth lighting, and all from one viewpoint
so they compare fairly. Everything here except (a) is a **proposal**. Ward 1's ward file
(`scenes/greymantle/wards/v10_ward.json`) and the greymantle curtain are not changed.

```
python -m blockrender scenes/jarngard/wall_texture/wall_texture_scene.py
```

| Image | What it shows |
|---|---|
| `wall_texture_a_as_built.png` | (a) As built, approximating the screenshot |
| `wall_texture_b_texture.png` | (b) The block mix alone, on the wall as built |
| `wall_texture_c_fortress.png` | (c) Fortress: built-out flat arches, string course, arrow slits, block mix, corbelled and crenellated tower top |
| `wall_texture_d_gothic.png` | (d) Gothic: twin pointed lancets per bay, a banner per bay, block mix, tower with an overhang and a deepslate spire with purple glass |
| `wall_texture_compare.png` | (a) to (d) side by side at one scale |
| `wall_texture_c_bay.png`, `wall_texture_d_bay.png` | One bay of (c) and (d), labelled block by block |

### The wall it starts from

Every mockup starts from ward 1's own blocks: the ring is built from the ward file by the
greymantle castlekit and cropped to the free front run between the north-west corner
tower and the gatehouse (world X 2644..2673), as
`scenes/greymantle/curtain_wallrail_section.py` does. Then the mockup's blocks are added.

Wall numbers (CODE: `styles/greymantle.json` and `castlekit/forms/curtain_walk.py`):

- The wall is 4 thick and solid from the ground to the walk. You stand on the walk at g + 6.
- The parapet is corbelled 1 out on upside-down stairs at row 5 (walk - 1), with a second
  tier of corbels ("teeth") on every other column at row 4. So the walk is 3 wide (face rows
  d 0..2) with the inner railing on d 3.
- Buttresses stand under the lantern posts every 10 (world X 2650, 2660, 2670). They are 1
  out up to the corbel row and 2 out at the foot, so a bay is 9 blocks clear.
- From the tower end, the bays are: 6 wide (X 2644..2649), 9, 9, and 3 against the gatehouse.

### Do the ideas fit the standing wall?

- **Arches, string course, banners (c, d):** yes, with nothing taken down. The arches are
  built at d -1, in front of the existing face and flush with the buttress faces, on row 4
  (they replace the corbel teeth there) with stair springers on row 3. The string course
  swaps the row 5 corbel stairs and post corbels for deepslate brick ones. The walk, the
  rail and the posts stay as they are.
- **Arrow slits (c):** 1 x 3 on rows 1..3, cleared 2 deep (d 0..1). That leaves 2 rows of wall
  behind them. Rows 4..5, which carry the walk, are untouched.
- **Deep lancets (d):** the face row (d 0) is cleared inside each lancet, rows 1..3. That
  leaves the wall 3 thick there, and rows 4..5 under the walk are untouched. Without that
  step (`LANCET_CARVE = False`) the lancets are 1 deep, and nothing is cleared from the wall.
- **Height is the limit.** Only rows 1..4 sit between the plinth and the parapet corbels, so
  every arch is low: a flat arch over 9 blocks, or two 4-wide pointed lancets.
- **Texture (b):** this means swapping blocks in place. The as-built holes and recesses are
  filled back in (c) and (d), so they don't fight the new features.

### Sources

USER = stated by the user. COUNT = counted from the in-game screenshot (Dec 2026). CODE = read from
the ward and style data. ESTIMATE / PROPOSAL = made here. Every constant at the top of
`wall_texture_scene.py` carries its source. Still estimates:

- **Corner tower** (ESTIMATE): plain stone bricks on the design's 8 x 8 footprint, body 16
  high (about twice the wall's height to its rail top in the screenshot), a 2 x 2 pillar 4
  high on each corner (the "two-prong" top), and a polished andesite base course. Please
  count its height, width and prong size.
- **The texture experiment** (COUNT, approximate): 1 x 1 recesses 1 deep on every other column
  (between the corbel teeth) just above the cobblestone, drawn on row 2. On row 1 the
  design's plinth stair would hide them, so the wall as built may not have that plinth. Also 1 x 1
  holes on row 3 under the teeth, in the bay next to the gatehouse only.
- **Wall height:** drawn to the design (walk at g + 6). The screenshot hints that the face
  may be a row taller. Please count the rows from the ground to the walk.
- The style's cracked and mossy weathering mix is left out of every mockup, because the
  wall is plain stone bricks in game.

### View

The library has orthographic cameras only, with no perspective. The views use the
lowest-angle axonometric view that still reads: 9 degrees down, turned 20 degrees toward
the east so the tower's east side shows, as in the screenshot. They are drawn with
`Style(outline=1.0, silhouette=1.0)` (no outlines), edge shading (`ao`) and sky-light
darkening (`sky`, from full sky down), so a 1-deep hole or the face under an arch reads
darker. That approximates Minecraft's smooth lighting. It is not a real shadow.

## Round 2: greymantle detailing

The user turned down all of round 1 as not fitting the building style. Round 2 uses only
details the greymantle buildings already have:

- **Gatehouse** (`castlekit/forms/gate_twin_tower.py`): machicolation corbels and arch
  voussoirs in accent A (polished diorite), springers in deepslate brick, chiseled keystones,
  slits in the flanking towers.
- **Enchanting bell tower** (`castlekit/forms/tower_enchanting.py`):
  - a cobblestone base course, and diorite string courses at every floor band;
  - diorite quoins on the vertices (every other 3-row step) and diorite sills under the
    1 x 2 windows;
  - diorite posts round the top storey and a diorite corbel cornice;
  - a slate eave, then the stepped octagonal deepslate-tile spire
    (`parts.octagon_stages`), purple lucarnes and an amethyst finial.
- **Tall tower house** (`castlekit/forms/tower_house_crow.py`): long and short diorite
  quoins, 3 rows each.
- **Ward keep** (`ward-keep/`): corner pilasters with diorite quoins, a diorite band with
  only a thin deepslate-brick edge, tall narrow windows.

On these buildings deepslate is roof, or at most a thin edge line, never a band on a wall
face. Their contrast is light diorite. The stone wall rail and its posts stay all stone,
because the user replaced the diorite-capped parapet with it. So the diorite goes lower
down.

```
python -m blockrender scenes/jarngard/wall_texture/wall_round2_scene.py
```

Every view shows the wall with the greymantle gatehouse on its left and the enchanting
tower behind it, at one scale, so you can judge the fit. These two are the design's own
buildings, not the in-game ones.

| Image | What it shows |
|---|---|
| `wall_round2_as_built.png` | As built, with heights re-counted from the screenshot |
| `wall_round2_a_corbels.png` | (A) The parapet corbels and teeth in diorite, as on the gatehouse. Long and short diorite quoins and a band on the tower, diorite caps on its corner pillars, the style's own weathering mix. |
| `wall_round2_b_pilasters.png` | (B) A, plus: buttress fronts faced in diorite (the enchanting tower's posts), a diorite string course at row 1 as the sill line, and two tall 1 x 3 slits per bay with chiseled heads. The tower gets quoins, a band, 1 x 2 slits with sills and the gatehouse towers' machicolated head. |
| `wall_round2_c_belltower.png` | (C) B's wall. The corner tower is crowned as the enchanting tower: diorite cornice, slate eave, octagonal deepslate-tile spire on its stages scaled to 8 wide, purple lucarnes, amethyst finial. |
| `wall_round2_compare.png` | As built, A, B and C side by side |
| `wall_round2_a_bay.png`, `wall_round2_b_bay.png`, `wall_round2_c_tower.png` | Labelled close-ups |

### Heights re-counted (COUNT)

These are counted in brick courses from the in-game screenshot. A stone brick block shows 2
courses.

- **Wall:** 10 courses (5 rows) from the top of the cobblestone row to the underside of the
  parapet corbels. So the corbels sit on row 6 and the walk is at g + 7, one row above the
  design's g + 6. Round 2 rebuilds the curtain with the style's `storey_clear` overridden
  for the curtain only. The gatehouse and the enchanting tower keep the design's heights.
- **No plinth stair:** no cobblestone stair cap shows above the cobblestone row.
- **Corner tower:** 24 courses (12 rows) from the top of the base course to the deck, so the
  body is rows 0..12. A 2 x 2 pillar on each corner rises 3 rows (6 courses). The face reads
  7 to 8 blocks wide, so it is drawn on the design's 8 x 8 footprint. The base course is
  smooth stone, 1 out, with a slab ledge.

### Fit on the standing wall

- **A** only swaps blocks: corbel stairs for diorite stairs, plus the tower's quoins, band and
  caps.
- **B** also faces the buttress fronts, swaps the row 1 face blocks for a diorite course and
  clears 2 x 3 slots (rows 2..4, 2 deep). That leaves the wall 2 thick behind each slit, and
  the rows under the walk are untouched. The holes and recesses already there are filled.
- **B's tower head** and **C's spire** rebuild the top of the corner tower.

### View

The views use the library's default look since the block-seam change: no seams between
coplanar blocks, with crease and silhouette lines. They add soft edge shading and sky-light
darkening that starts one level below full sky (`sky_full=14`), so the wall face under the
corbel overhang reads as bright as the parapet while slits stay dark. The camera
is the same low axonometric view as round 1; the library has no perspective camera.

## Round 3: variations of B

The user leans toward round 2's B and asked for a few iterations on it. Each variation
changes one or two things about B. Everything else stays as round 2 drew it:

- the counted heights;
- the all-stone wall rail and posts;
- the diorite parapet corbels and the style's weathering mix;
- the camera, with the gatehouse and enchanting tower beside the wall.

The scene reuses round 2's code.

```
python -m blockrender scenes/jarngard/wall_texture/wall_round3_scene.py
```

| Image | What it shows |
|---|---|
| `wall_round3_b1_lighter.png` | B1, lighter: long-and-short diorite quoins up each buttress front, with a plain stone course between each (rows 2 up: long = the front block and the face block either side, stone, short = the front block only, stone) instead of a fully diorite face. One centred slit per bay; the sill course kept. |
| `wall_round3_b2_framed.png` | B2, framed slits: two slits per bay, each in a diorite surround (jambs, sill and head, as the enchanting tower's windows). No sill course. The buttresses are stone, with a diorite cap at the corbel row (it joins the diorite corbel line). |
| `wall_round3_b3_courses.png` | B3, two courses: B plus a second diorite course in the face at row 5, just under the corbels. It replaces the slit heads, so each bay reads as a framed panel. The second tier of corbel teeth comes off inside the bays: with the teeth, the course either merged into one band or broke into a checker. |
| `wall_round3_b4_tower.png` | B4: B's wall, but the corner tower keeps its own 2 x 2 corner pillars, with diorite caps, long and short quoins, a band at the corbel row and slits with sills. This replaces B's machicolated head. |
| `wall_round3_compare.png` | B1 to B4 at one scale |
| `wall_round3_bays.png` | One bay of B and of each variation, front elevation at one scale |

Round 2's B placed its two slits off-centre, 2 apart. In round 3, a pair of slits sits
symmetrically, 3 either side of the bay's middle, on columns between the corbel teeth. The
B tile on the bays sheet is round 2's B as it was drawn.

On the standing wall:

- B1, B2 and B4 add or swap blocks and clear the slits (2 deep, rows 2..4).
- B3 also takes off the second tier of corbel teeth inside the bays.
- B4 keeps the tower's pillars; B1 to B3 rebuild the tower head as B did.

## Round 4: deepslate on B1

The user picked round 3's B1 and asked to try deepslate on the top of the wall: the rail
only, the lantern posts only, and everything above the diorite, plus a few more variations
of those. Round 4 draws 3D views only, no front elevations. The camera, the counted heights,
the gatehouse and enchanting tower beside the wall, and all of B1's diorite are unchanged.

How the user's words are read:

- "fences": the wall rail on the parapet (stone brick wall blocks, row walk + 1).
- "buttresses to the light posts": the lantern posts that rise from each buttress, from the
  rail row up to the lantern. The rail between them stays stone (D2). D7 reads it as one
  continuous dark vertical instead: the buttress itself and the post above it.
- "the block underneath": the parapet course between the diorite corbel line and the rail
  (row walk). With the rail and posts, that is everything above the diorite.

Full blocks become deepslate bricks and wall blocks deepslate brick wall. Cracked stone
bricks become cracked deepslate bricks; mossy ones become plain deepslate bricks, since
deepslate has no mossy form. Code: `wall_round4_scene.py` (`DEEP`, `rail`, `posts`,
`parapet`, `tower_head`, `buttresses`).

| Image | What it shows |
|---|---|
| `wall_round4_d1_rail.png` | D1: the rail in deepslate brick wall; posts and parapet stone. |
| `wall_round4_d2_posts.png` | D2: the lantern posts in deepslate; the rail between stays stone. |
| `wall_round4_d3_above.png` | D3: everything above the diorite corbels: parapet course, rail and posts. |
| `wall_round4_d4_rail_posts.png` | D4: rail and posts in deepslate; the parapet course stays stone. |
| `wall_round4_d5_parapet.png` | D5: only the parapet course on the corbels in deepslate bricks; rail and posts stone. |
| `wall_round4_d6_tower.png` | D6: D3, plus the corner tower's parapet and merlons on its diorite corbel ring, so the tower top matches the wall top. |
| `wall_round4_d7_buttresses.png` | D7: each buttress (from the top of its cobblestone foot, stepped foot and post corbel included) and the lantern post above it in deepslate: one dark vertical per buttress. B1's diorite long-and-short quoins stay on the buttress fronts; the rail and parapet between the posts stay stone. |
| `wall_round4_compare.png` | B1 and D1 to D7, one camera and scale |
| `wall_round4_bays.png` | One bay of B1 and of each variant, the same low angle, closer, one scale |

On the standing wall every variant only swaps blocks; nothing is added or removed.

## Round 5: full renders of D1, D8 and D9

The user liked D1 and asked to try D7 (deepslate buttresses and lantern posts) with the rail
as in D4 or the whole top as in D3, as full renders. Round 5 reuses round 4's cell sets and
deepslate swap, the camera and the lighting. 3D only.

| Image | What it shows |
|---|---|
| `wall_round5_d1_full.png` | D1 (round 4): the rail in deepslate brick wall; all else B1. |
| `wall_round5_d8_full.png` | D8: D7's buttresses and lantern posts plus D4's rail in deepslate; the parapet course stays stone. |
| `wall_round5_d9_full.png` | D9: D7's buttresses plus everything above the diorite corbels (parapet course, rail, posts) as in D3. |
| `wall_round5_d1_close.png`, `_d8_close.png`, `_d9_close.png` | The corner tower and the two bays next to it, the same low angle, closer. |
| `wall_round5_compare.png` | D1, D8 and D9 side by side, one scale |

The full renders are at 44 px per block (round 4's main views: 30); the close views at 72.
B1's diorite quoins stay on the deepslate buttresses in D8 and D9.

## Round 6: D8 on the corner tower and the gatehouse

The user picked D8 and asked for the corner tower and the entrance to match it, and for the
gatehouse to lose the black roof behind its parapet: flat stone bricks instead, a second
standing area. 3D only. The wall is D8 as round 5 drew it; the enchanting tower is
unchanged.

D8's top is a diorite corbel line, a stone parapet course and deepslate above. The corner
tower and the gatehouse take that top. A first pass also gave every tower corner a deepslate
pier with diorite quoins, like the buttresses. The user turned that down ("the towers
shouldn't have deepslate and diorite on the corners"), so every tower corner is plain
stone brick with the style's weathering mix, like the wall face. The wall's buttresses keep
their deepslate and diorite quoins.

- **Corner tower.**
  - The corners are plain stone. Round 2's diorite quoins come off too.
  - Kept: the diorite band at row 6, the slits, the diorite corbel ring and the stone
    parapet course.
  - The merlons turn deepslate bricks.
- **Gatehouse.** These are changes to the castlekit gatehouse already in the scene.
  - The flanking towers' corners and the gate block's corners stay plain stone, as built.
  - The diorite corbel rings and the stone parapet courses stay.
  - The merlons on the gate block's parapet and on both towers' tops turn deepslate bricks.
- **Gatehouse deck.** The deepslate tile roof is gone. The gate block's top row (row 11,
  stone bricks) is left flat and open inside the parapet, a second standing area level
  with the corbel ring. The gate passage, portcullis, banners and the towers' footprint
  are unchanged.

| Image | What it shows |
|---|---|
| `wall_round6_full.png` | The whole front at round 5's camera and scale (44 px per block). |
| `wall_round6_tower_close.png` | The corner tower and the two bays next to it, closer. |
| `wall_round6_gate_close.png` | The gatehouse and the bay beside it, closer. |
| `wall_round6_gate_deck.png` | The gatehouse from behind and above: the new flat deck. |
| `wall_round6_vs_d8.png` | Round 5's D8 beside round 6, one scale. |

Code: `wall_round6_scene.py` (`corner_tower`, `gatehouse`).

## Round 7: the tower tops railed like the wall

The user asked to try "fences on the top of the towers": the wall's rail in place of the
merlons. Round 7 is round 6 as revised (plain stone tower corners, the flat deck behind
the gate, D8's wall, the enchanting tower unchanged) with one change. On the corner tower,
both gatehouse flanking towers and the gate block's parapet round the deck, the deepslate
merlons give way to a continuous deepslate brick wall rail.

- **Rail.** It sits where the wall's does relative to its corbels: the diorite corbels, the
  stone parapet course one row up, then the rail one row above that. That is row 14 on the
  corner tower, row 13 round the gate deck and row 19 on the gatehouse towers.
- **Gatehouse towers.** Where the towers stand through the gate block's parapet, the rail
  stops against them.
- **Corner lantern posts.** The user asked for "tall light posts like the wall" at the
  tower corners. So each corner of each top has a lantern post identical to the wall's D8
  posts: a deepslate brick block in the rail, two deepslate brick wall blocks on it and a
  lantern on top (`CORNER_LANTERNS = True`, `POST_ROWS = 2`).
  - That is four on the corner tower, four on each gatehouse tower and two on the gate
    deck's back corners.
  - The gate deck's two front corners stand against the gatehouse towers, directly under
    their corbel rings. They keep a plain deepslate post block with no lantern post.

- **Pillar swap.** The user marked up the tower close view: "swap these blocks on the
  pillars". On every buttress, two front blocks trade places (`SWAP_PILLAR_BLOCKS`), so the
  diorite line now runs unbroken across each pillar:
  - row 6, the diorite corbel line under the parapet, was deepslate and becomes polished
    diorite;
  - row 4, the buttress's top quoin, was polished diorite and becomes deepslate.

  The top quoin is a short one (the front block only), so no side blocks move. Rounds 5 and
  6 keep D8 as delivered; the swap is in round 7 only.

- **Post feet.** The user circled the corner tower's front-left top corner on the full
  render: "make these corner blocks deepslate too". That block is the stone parapet course
  directly under the corner lantern post, sitting on the diorite corbel ring. At every
  corner with a lantern post (`POST_FOOT`), that block is now deepslate brick, so each post
  runs down to the diorite corbels as the wall's posts do over the buttresses. That is 14
  blocks:
  - the corner tower's 4, at row 13;
  - the gatehouse towers' 8, at row 18;
  - the gate deck's 2 back corners, at row 12.

| Image | What it shows |
|---|---|
| `wall_round7_full.png` | The whole front at round 6's camera and scale (44 px per block). |
| `wall_round7_tower_close.png` | The corner tower and the two bays next to it, closer. |
| `wall_round7_gate_close.png` | The gatehouse and the bay beside it, closer. |
| `wall_round7_gate_deck.png` | The gatehouse from behind and above: the deck and its rail. |
| `wall_round7_vs_round6.png` | Round 6 (merlons) beside round 7 (rails), one scale. |
