# Palisade, gate and watchtower

One straight run of the village defence; the village concept bends the same
builders into a ring. Every number is an ESTIMATE (design concept); they are
the constants at the top of `palisade.py` and `PAL_HEIGHT` / `PAL_WALK_Y` in
`viking_kit.py`.

| What | Value |
|---|---|
| Palisade | spruce logs on a cobble footing, alternately 5 and 6 rows tall; each taller log has a spruce fence point on top |
| Fighting walk | top spruce slabs at y=3 (walking surface y=4) on fence posts every third block, ladders up |
| Gate | 4 wide, 4 tall, dark oak posts, a stripped-log lintel at y=5, a gabled spruce hood with its ridge through the gate, red banners on the outer post faces, two plank leaves shown swung open inward |
| Watchtower | 5 x 5 dark oak posts, a stripped-log ring beam halfway, a plank deck at y=8 (walking surface y=9) with a fence rail, a hipped spruce roof with a gold finial, a ladder inside, a lantern and a banner |

## Decisions

- **Alternating heights.** Fences on every log joined into a rail along the
  top; putting a point only on every other, taller log keeps each point free
  (4-neighbours always differ in height), which reads as a sharpened
  palisade.
