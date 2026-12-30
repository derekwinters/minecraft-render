# Palisade, gate and watchtower

One straight run of the village defence; the village concept bends the same
builders into a ring. Every number is an ESTIMATE (design concept); they are
the constants at the top of `palisade.py` and `PAL_HEIGHT` / `PAL_WALK_Y` in
`viking_kit.py`.

| What | Value |
|---|---|
| Palisade | spruce logs on a cobble footing, alternately 5 and 6 rows tall; each taller log has a spruce fence point on top; a raking dark oak buttress on the field side every 6 logs (`BUTTRESS_STEP`) |
| Fighting walk | top spruce slabs at y=3 (walking surface y=4) on fence posts every third block, ladders up |
| Gate | 4 wide, 4 tall, dark oak posts, a carved stripped-log lintel at y=5 with red-painted ends on dark oak stair corbels, a deep gabled spruce hood (4 rows, dark oak verges front and back, a dark oak shingle band) with its ridge through the gate and crossed horn finials at both ends, red banners on the outer post faces, two plank leaves shown swung open inward |
| Watchtower | 5 x 5 dark oak posts, a stripped-log ring beam halfway, dark oak knee braces under the overhanging deck, a plank deck at y=8 (walking surface y=9) with a fence rail, a hipped spruce roof with dark oak rings at the eave and halfway up, a carved finial (dark oak post, fence spike, gilded knob), a ladder inside, a lantern and a banner |

## Decisions

- **Alternating heights.** Fences on every log joined into a rail along the
  top; putting a point only on every other, taller log keeps each point free
  (4-neighbours always differ in height), which reads as a sharpened
  palisade.
