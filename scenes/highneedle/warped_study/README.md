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
  trapdoor, polished blackstone slab and chiseled polished blackstone. The
  chiseled block is not used yet.
- **Onyx**: the arch heads and corbels are smooth quartz, not polished
  blackstone. All-blackstone trim striped the white walls black and white.
- **Tuff**: the upper storey is calcite. All tuff and deepslate came out too
  dark and gloomy for the brief.
- **Clay**: the trim is mud bricks and the plinth polished deepslate.
  Stripped warped trim made the walls teal on teal under the teal roofs.
- **Reference Warped**: the stand-in's accent (a warped stem) becomes the
  spire collar, and its warped fence finial stays the needle.
