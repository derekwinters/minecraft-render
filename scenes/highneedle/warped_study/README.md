# Warped family on the house

The user leaned toward the Warped mix of the palette study (`../palette_study/`)
and asked for "some other block combinations including warped with Blackstone
added in" (USER). This scene re-skins the style's own house
(`../house/house.py`, unchanged) with six mixes built around warped wood:
warped planks and stairs for the roofs, balcony and doors, and warped stems for
the posts. Each mix is a set of overrides on the working `verdigris` role table
(`../roles.py`); furnishing, greenery and setting stay the same. See
`palettes.WARPED_FAMILY` and `palettes.warped_palette(name)`.

    python -m blockrender scenes/highneedle/warped_study/warped_study.py

Every mix is a PROPOSAL. All the blocks are survival-easy: nether quartz,
blackstone and gilded blackstone (bastions and basalt deltas), warped wood and
wart (warped forests), calcite, tuff, deepslate, mud, copper and a little gold.
There is no purpur and no prismarine: dark prismarine needs an ocean monument,
which is not easy.

| Role | Warped (reference) | Onyx | Nightstone | Tuff | Clay | Patina |
|---|---|---|---|---|---|---|
| Plinth (`base`) | tuff bricks | polished blackstone bricks | blackstone | deepslate bricks | polished deepslate | stone bricks |
| Ground storey (`wall`) | diorite | calcite | polished blackstone bricks | tuff bricks | packed mud | calcite |
| Upper storey, turret, gables (`wall_smooth`) | diorite | smooth quartz | calcite | calcite | calcite | smooth quartz |
| Bands, arch surrounds (`trim`) | quartz block | polished blackstone | quartz bricks | polished tuff | mud bricks | quartz bricks |
| Arch heads, corbels (`trim_stairs`) | quartz stairs | smooth quartz stairs | smooth quartz stairs | polished tuff stairs | mud brick stairs | smooth quartz stairs |
| Corner ribs (`rib`) | quartz pillar | quartz pillar | stripped warped stem | stripped warped stem | warped stem | stripped warped stem |
| Keystones (`keystone`) | chiseled quartz block | gilded blackstone | gilded blackstone | chiseled tuff | warped wart block | chiseled quartz block |
| Roofs and spires (`roof`) | warped planks and stairs | the same | the same | the same | the same | the same |
| Eaves and spire flares (`eave_stairs`) | warped stairs | warped stairs | warped stairs | warped stairs | warped stairs | oxidized cut copper stairs |
| Spire collar (`gold`) | warped stem | gold block | gold block | gold block | warped wart block | gold block |
| Needle (`finial`) | warped fence | end rod | end rod | end rod | end rod | end rod |
| Posts (`post`) | warped stem | stripped warped stem | warped stem | warped stem | stripped warped stem | stripped warped stem |
| Windows (`glass`) | cyan glass pane | cyan glass pane | cyan glass pane | light blue glass pane | cyan glass pane | cyan glass pane |
| Lanterns (`light`) | soul lantern | soul lantern | soul lantern | lantern | lantern | lantern |

Every mix shares the warped woodwork: warped planks, stairs, slabs, fences,
doors and trapdoors.

## Decisions and swaps

- New library blocks: warped wart block, stripped warped stem, warped
  trapdoor, polished blackstone slab and chiseled polished blackstone (used
  by two of the variants below).
- **Onyx**: the arch heads and corbels are smooth quartz, not polished
  blackstone. All-blackstone trim striped the white walls black and white.
- **Tuff**: the upper storey is calcite. All tuff and deepslate came out too
  dark and gloomy for the brief.
- **Clay**: the trim is mud bricks and the plinth polished deepslate.
  Stripped warped trim made the walls teal on teal under the teal roofs.
- **Reference Warped**: the stand-in's accent (a warped stem) becomes the
  spire collar, and its warped fence finial stays the needle.

## Onyx and Nightstone variants

The user narrowed it to "Warped onyx or nightstone. Try a few more variants of
those." (USER). There are three variants of each family on the same house
(`palettes.VARIANT_CHANGES`). Each keeps its family's identity:

- **Onyx:** white walls with polished blackstone bands, gilded keystones and a
  gold collar.
- **Nightstone:** a blackstone ground storey under a light upper storey.

The table lists only the roles each variant changes from its parent.

| Variant | Parent | Changes |
|---|---|---|
| Onyx Gilt | Onyx | windows yellow stained glass pane; lanterns lantern (not soul) |
| Onyx Brick | Onyx | both storeys quartz bricks; bands polished blackstone bricks (sills polished blackstone brick slab); plinth blackstone (stairs, slab); keystones chiseled polished blackstone |
| Onyx Grove | Onyx | ribs stripped warped stem; upper storey calcite; posts warped stem |
| Nightstone Moon | Nightstone | upper storey smooth quartz; ribs quartz pillar; keystones chiseled polished blackstone |
| Nightstone Gilt | Nightstone | plinth gilded blackstone (polished blackstone stairs and slab); windows yellow stained glass pane; lanterns lantern |
| Nightstone Dusk | Nightstone | upper storey tuff bricks; arch heads polished tuff stairs, sills tuff brick slab; plinth deepslate tiles (stairs, slab); keystones and collar warped wart block |

- **Nightstone Gilt** first used gilded blackstone as the trim. That covered
  every window surround and turned the light upper storey black, so the gold
  went to the plinth instead.
- Chiseled polished blackstone, added earlier, is now used as the keystones
  of Onyx Brick and Nightstone Moon.
- **The pick.** The user chose Nightstone Moon ("Nightstone Moon", USER). It is
  now the style's palette (`roles.DEFAULT = 'nightstone_moon'` in
  `../roles.py`, the same table `palettes.warped_palette('nightstone_moon')`
  builds), and the buildings and the city Lothras use it. This study still
  builds each mix as overrides on the `verdigris` table, so its pictures are
  unchanged.
