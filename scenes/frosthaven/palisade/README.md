# Palisade, gate and watchtower

One straight run of the village defence, written in Mason
(`palisade.mason.yaml`: the `palisade:` run with its gate gap and buttresses,
`palisade gate:` and `watchtower:`). The village's ring is the same words
round a circle (`palisade_ring.mason.yaml`, `palisade: ring 81 across`), which
the village stamps; it is drawn out 62 east of the ring into a D
(`extended 62 east, corners rounded 12`: the ring's west half, straight runs
on to an east wall at x 102, its corners rounded) so the farm, the granary
and the animal pens stand inside the wall (see the village README). Every number is an ESTIMATE (design concept). Rows (y) count from the footing course, y 0, as in the Mason file; the yard's grass is row -1.

| What | Value |
|---|---|
| Palisade | spruce logs on a cobble footing, alternately 5 and 6 rows tall (rows 0 to 4 or 5); each taller log has a spruce fence point on top; a raking dark oak buttress on the field side every 6 logs (`buttresses every 6`) |
| Fighting walk | top spruce slabs on row 2 (walking surface y 3) on fence posts every third block, ladders up |
| Gate | 4 wide, 4 tall, dark oak posts, a carved stripped-log lintel on row 4 with red-painted ends on dark oak stair corbels, a deep gabled spruce hood (4 rows, dark oak verges front and back, a dark oak shingle band) with its ridge through the gate and crossed horn finials at both ends, red banners on the outer post faces, two plank leaves shown swung open inward |
| Watchtower | 5 x 5 dark oak posts, a stripped-log ring beam halfway, dark oak knee braces under the overhanging deck, a plank deck on row 7 (`deck on row 7`; walking surface y 8) with a fence rail, a hipped spruce roof with dark oak rings at the eave and halfway up, a carved finial (dark oak post, fence spike, gilded knob), a ladder inside, a lantern and a banner |

## Decisions

- **Alternating heights.** Fences on every log joined into a rail along the
  top; putting a point only on every other, taller log keeps each point free
  (4-neighbours always differ in height), which reads as a sharpened
  palisade.
