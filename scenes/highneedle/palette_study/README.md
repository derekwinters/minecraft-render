# Palette study house

A stand-in house to compare candidate material mixes for Highneedle. The real
highneedle buildings are designed separately; this one only shows the
materials, so its shape is the same in every mix and only the role palette
(`../palettes.py`) changes.

    python -m blockrender scenes/highneedle/palette_study/palette_study.py

## The house (every size an ESTIMATE)

- An octagonal tower, 7 x 7 with the corners cut, its walls rising to y 13.
  Each corner is a column of three logs or pillars. The tower has a belt course
  at y 8, a cornice at y 13 and 4-tall ground-floor windows with a trim head.
- A needle spire on top: a square ring of eave stairs, then octagon tiers 5
  and 3 wide, then a 1-wide needle up to y 26, capped by an accent block and a
  finial (top at y 28).
- A balcony across the tower front at y 8, 2 deep, with corbels, a fence
  railing, a lantern on each corner post and a door from the upper floor.
- A lower annex, 5 wide, beside the tower. Its walls rise to y 5 and it has a
  steep gable roof (2 up for every 1 across, ridge at y 10) facing the front,
  with an accent oculus. It has a timber post at each corner, the entrance
  door, two windows and steps.
- A plinth two blocks high, 14 x 9 overall, with greenery and a lantern on
  the terrace.

12 wide across the walls; the brief asked for roughly 7 to 11 wide (USER).

## The three mixes (PROPOSALS)

The brief (USER): blocks fairly easy to get in survival, no purpur. Quartz can
be one ingredient but not the base of every mix. Each mix should vary in
texture and colour while keeping one theme, and must not be just grey and
purple. Amethyst can be a small accent at most. The feel is elvish and light,
a bit like Zelda.

| Role | Verdigris | Blossom | Warped |
|---|---|---|---|
| Plinth, steps | stone bricks | mud bricks | tuff bricks |
| Walls | calcite | quartz bricks | diorite |
| Corner columns | birch log | stripped cherry log | quartz pillar |
| Trim (bands, cornice, window heads) | polished andesite | polished granite | quartz block |
| Roofs | oxidized cut copper | deepslate tiles | warped planks and stairs |
| Annex posts | stripped birch log | cherry log | warped stem |
| Balcony, railing, doors | birch | cherry | warped |
| Windows | light blue stained glass pane | pink stained glass pane | cyan stained glass pane |
| Accent (spire collar, gable oculus) | amethyst block | pink concrete | warped stem |
| Finial | amethyst cluster | cherry fence | warped fence |
| Lanterns | lantern | lantern | soul lantern |
| Greenery | birch leaves | cherry leaves | moss block |

Quartz appears in two mixes: as Blossom's walls (quartz bricks) and as
Warped's columns and trim. Verdigris has none.

## Decisions and swaps

- New library blocks: warped stem, stripped cherry log, and birch, cherry and
  warped doors. The palette had no stems, stripped cherry wood or doors in
  these woods.
- Blossom's corner columns are **stripped cherry**, not cherry log: cherry
  bark is nearly black and made the tower heavy. Cherry log stays on the
  annex posts for contrast.
- Blossom's accent is **pink concrete**: pink terracotta read as a dull
  brick red.
- Warped's walls are **diorite**: polished diorite's bordered tiles made the
  walls look like a busy checkerboard next to the quartz.
- The spire's eave is a single square ring. A wider ring of stairs read as a
  flat hat brim, and stair rings on a cut octagon left diagonal teeth.
