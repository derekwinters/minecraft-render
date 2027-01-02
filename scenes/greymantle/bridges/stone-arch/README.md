# Stone arch bridge

A stone bridge in the castle's ward palette with the castle wall's body: 20-block
bays, a stepped buttress under every other lantern post, and the drawn arch in
every opening, 5 wide throughout with the rail and posts on the deck edges.

It is written in Mason: `stone_arch_bridge.mason.yaml` builds every block of it,
its river and banks included, with the `arch bridge:` kind and its words
(`drawn arches:`, `cutwaters:`, `wall buttresses:`, `bridge posts:`,
`river banks:`; see `docs/tools/mason.md`). Its sidecar
`stone_arch_bridge.mason.toml` names the three pictures and the 3D files:

    python -m blockrender.mason build scenes/greymantle/bridges/stone-arch/stone_arch_bridge.mason.yaml

Where the source of a value is not `USER` (stated for the build) it is an
ESTIMATE or COUNT (it follows from other values), recorded on its line of the
file. Every block is in `blockrender/palette.py`.

The path's showcase stamps this bridge's short span, written in the same
words: `../../path/path_bridge.mason.yaml` (one drawn arch, 41 long).

## Frame

x runs along the bridge, left bank to right bank, seen from downstream; y is up;
z runs into the build across the deck, the cutwaters pointing upstream (+z).
The file's site is 87 x 17 blocks: the deck runs x 3..83 and z 6..10, the water
surface is y 0 and the arches spring there. In the game the file's corner goes
on (87, 63, -6) (the placement note says so), so file x + 87 is in-game x: the
west bank-end post stands on in-game x 90 and the water surface on y 63.

## Palette

- **Masonry**: stone bricks, weathered (cracked and mossy stone bricks mixed in
  by position).
- **Arch**: polished diorite faces (ring, slabs and stairs), stone-brick slabs
  and stairs between them, chiseled stone-brick keystones, deepslate-brick jamb
  stairs.
- **Deck**: stone-brick paving between polished andesite kerbs; a stone-brick
  wall rail on the deck faces.
- **Feet**: cobblestone footings with a cobblestone-stair ledge, a cobblestone
  plinth along the banks, deepslate-brick stair caps on the buttresses and
  cutwaters.
- **Lights**: a lantern on every lantern post (every in-game x ending in 0),
  the bank-end posts included.

## Layout

- **Bays** (USER: arches 20 long, a buttress on each 20, posts on each 10):
  3-thick piers centred on the in-game x that are multiples of 20 (119..121
  around 120, 139..141 around 140), one 17-clear arch between each pair, centred
  on the odd 10-line (102..118 around 110, 122..138 around 130, 142..158 around
  150).
- **Posts**: a lantern post on every in-game x ending in 0 (a stone brick at
  rail level, two stone-brick walls, a lantern) and a block post on every one
  ending in 5 (one stone brick in the rail, level with its top). The lantern
  posts on the 20s stand over their buttresses, the ones on 110, 130 and 150
  over the arch crowns on the chiseled keystones, and the block posts over the
  haunches. The bank-end posts are lantern posts too.
- **Abutments and ends**: each opening starts 2 past the first 20-line in from
  its bank, whose lantern post stands on the abutment's buttresses (both faces);
  the bank end is 10 beyond it, on an odd 10-line: abutment buttresses on 100
  and 160, ends 90..170 (81 long, `abutments 12 long`).

## The drawn arch

Columns are numbered 1-17 across each 17-clear opening; the soffit underside
over the springing line S:

| Column | Piece | Underside over S |
|---|---|---|
| 1 | deepslate-brick jamb stair | 0 / 0.5 |
| 2 | upside-down stair | 3 / 3.5 |
| 3 | upside-down stair | 4 / 4.5 |
| 4-5 | top slab | 4.5 |
| 6-7 | block | 5 |
| 8-10 | top slab | 5.5 |
| 9 (above) | chiseled keystone in the ring row | 6 |
| 11-17 | mirrored | |

The runs (8-10 slab, 6-7 block, 4-5 slab, each half a block lower) and the
stairs at 2-3 are USER; the jamb stair's level is an ESTIMATE. Polished diorite
faces, stone brick between, the diorite ring down each riser and up each jamb.
S is the water surface, so the keystone row (S + 6) sits right under the deck
face row and the walk is 8 over the water.

## Deck and parapet: 5 wide throughout

The rail and posts stand on the deck's edge rows, the walk is 3 (andesite kerbs
either side of a row of stone-brick paving), and nothing stands outside the 5
rows from the arch crown row up: no corbel course and no cornice.

## Supports

- **Buttresses** (`wall buttresses: every 20, from 10, 2 steps`): under every
  lantern post on the 20s, on the pier's downstream face and on both faces of
  the abutments (100 and 160). The first step rises in full bricks to meet the
  deck face under its lantern post; the second is 2 out with a deepslate-brick
  stair cap, over cobblestone base rows.
- **Piers**: 3 thick, weathered stone bricks from the bed to the deck, a
  cobblestone footing 1 proud on every face up to the water surface, topped with
  a sloped cobblestone-stair ledge.
- **Cutwaters**: upstream only, a 2-row nose with deepslate-brick stair caps.
  The downstream face carries the buttress.
- **Abutments**: solid weathered stone bricks into each bank, a battered
  cobblestone plinth along the bank from the waterline up the slope, and a dirt
  approach path on the bank.
- **River and banks** (`river banks: 3 deep, reach 6, banks 3 long, gravel
  bed`): water 3 deep over a gravel bed, the banks sloping a block a block up to
  the walking level.

Open questions: the real crossing width and bank heights; deck width (a 3-wide
walk, or wider for carts).

## Pictures and 3D files

- `out/arch_bridge_long_iso.png`: the bridge from downstream left.
- `out/arch_bridge_front.png`: its front elevation, the labels naming in-game x
  and y.
- The west arch's close-up (`[cuts.closeup]`, its columns 1-17 labelled) is
  kept in the sidecar but not drawn: the site publishes a module's 3D views,
  front elevation and floor plans. Add `closeup` to `views` to draw it.
- `out/arch_bridge_3d/`: `arch_bridge.litematic`, the structure-block file(s),
  `arch_bridge_viewer.html` and `arch_bridge_placement.txt`.

Tests: `python -m pytest -q tests/test_mason_stone_arch_bridge.py`.
