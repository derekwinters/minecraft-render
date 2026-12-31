# Enchanting house

A seer's and rune-carver's house where enchanting is done, written in Mason
(`enchanting_house.mason.yaml`: one `norse hall:` 13 long with a `side door`
and `porch`, the lantern, the bookshelf ring and the fittings in its `blocks:`
lines). A square timber lantern rises through the ridge straight over the
enchanting table, its louvres lighting the table below: the silhouette that
sets it apart from the dwelling and the longhouse. Every number is an
ESTIMATE (design concept). Rows (y) count from the footing course, y 0, as in
the Mason file; the floor and the yard's grass are row -1.

| What | Value |
|---|---|
| Hall | 13 x 9, walls to row 3 (cobble footing, stripped sill beam, posts every 4 at x 0, 4, 8, 12, packed mud and mud brick daub), eaves 2 past the long walls, overhang 1 past each gable, ridge row 8, lifted 1 over the end bays and overhangs (sheer 1 and 1), dragon-head finials; no smoke louvre and no inner posts (the lantern and the ring take their place) |
| Door and porch | a spruce door in the middle of the front wall (x 6) between dark oak jambs, under the hall builder's gabled porch 3 deep (x 3 to 9): posts, a carved lintel with red-painted ends, horned finial, benches |
| Lantern | x 4 to 8, z 2 to 6 (5 x 5 outside, its walls straight over the bookshelf ring's lines), on stripped-log tie beams on row 4; each face planked from where it clears the hall's roof up to row 12, dark oak corner posts, a stripped-log band on row 8 and a plate on row 12, spruce fence louvres on rows 9 to 11 on all four sides; a gabled roof x 3 to 9, z 1 to 7, its ridge (row 15) front to back across the hall's, dark oak eaves and verges, dark oak gable triangles with a red-painted board, crossed horns at both apexes to row 17 |
| Shaft | the 3 x 3 inside the lantern (x 5 to 7, z 3 to 5) open from row 4 to the lantern roof; a lantern hangs on a chain to row 6 over the table |
| Enchanting table | x 6, z 4, row 0, on a polished andesite floor with lapis at the corners |
| Bookshelf ring | 15 bookshelves on the table's own row, on the 5 x 5 ring 2 out (x 4 to 8, z 2 to 6), every ring cell but the front middle one (x 6, z 2), which lines up with the door; the 3 x 3 round the table air on rows 0 and 1. By the vanilla rule (every cell 2 out on the ring, at the table's row or the one above, counts if the block half-way back is air) all 15 count: level 30. Candles on the ring's four corners (row 1; they block nothing) |
| Fittings | back left an anvil and grindstone corner with a barrel and tools on the wall; front left the lapis store (two chests, a lapis block, a barrel with a candle, lapis in a frame); on the right a lectern facing the table, an amethyst geode on a stand, a brewing stand, two chests and a barrel with a candle, an enchanted book in a frame |
| Outside | dark oak props under the back eave at the wall posts (x 4 and 8; the porch takes the front), shields either side of the porch, a woodpile along the back eave line, a dirt path to the porch, two lantern poles, two spruces |
| Rune stones | to the right of the hall (x 15 to 19, z 2 to 6): four standing stones of stone and chiseled stone bricks (one mossy) round an amethyst seeing stone on mossy cobble, two candles, on gravel |

The views: an iso from the front-left and one from the back-right, the front
elevation, a cutaway with the roof, the lantern and the front wall taken off
(the yard cropped), a section through the table looking at the ring's back row
and up the lantern, and a plan.

The ring is laid by `blocks:` lines, not the greymantle enchanting tower's
`enchanting room:` word, which belongs to that tower's octagon. The ring's
count is checked in tests/test_mason_frosthaven.py.

In the village concept (`village/village.py`) it stands at the head of the
village, behind the longhouse on the gate's axis between the two store-wing
dwellings, its porch facing the hall and its back to the woods; the path from
the gate runs on up the axis to the porch, edged in gravel. The whole lot
comes with it, rune stones and all, but for its front-right spruce, which
would stand in the store-wing dwelling's roof.

## Open questions

- Every size: the hall, the lantern's height, the ring's place.
- Whether the bookshelves should be two high (more than 15 adds nothing) or
  have the ring's corners left for posts or candles instead.
- Its place in the village is a proposal: behind the hall now; outside the
  palisade, by the woods, would also suit a seer.
