# Highneedle

Highneedle is the style of the sky city Lothras (the city itself is a separate
piece of work). It came out of the Needlecrown city concept: a slender city
with tall, pointed spires, rings and balconies. The user described the feel
as "elvish or even Zelda like". These four small buildings flesh out the
architecture at the scale of one house before the big city is redone. Each
one is a real build you could make in survival, with a furnished interior.

Every size is a proposal (ESTIMATE): the user gave no dimensions. The
materials are a **working palette**, and the final one is still being chosen
(see *Palette roles*).

## What makes it Highneedle

- **Tall and narrow.** Gables face the street and are steep: each roof
  course steps in one block and up two. Above the eaves, the first course
  rises only one, so every roof flares out a little at its foot (a bell-cast
  eave).
- **Needle spires.** Round copper cones narrow to a one-block stem, with a
  ring of weathered copper flaring out at the foot. Each spire is finished
  with a gold collar, one more copper block and a white end rod. Every gable
  end also carries a needle.
- **Pointed arches everywhere.** Upside-down smooth quartz stairs point the
  head of each opening, quartz bricks frame the jambs and a chiseled quartz
  keystone sits over the point. Gables have round windows (a plus shape with
  rounded corners).
- **White stone in mixed textures.** In the user's words: "variety in
  textures and colors but keep a solid theme". Calcite fills the wall fields,
  smooth quartz covers the upper storeys and round shafts, quartz bricks make
  the bands and frames, fluted quartz pillars form the corner ribs and
  buttresses, and polished diorite makes the plinth.
- **Corbelled rings.** Turrets and lookouts stand out on stepped,
  upside-down stair corbels.
- **Pale birch** for balconies, brackets, jetties, half-timbering, floors and
  furniture. **Verdigris copper** for every roof. **Gold** only on spire
  collars and the chapel altar.
- **Greenery**: vines under the window sills, flowering azaleas on moss
  planters by the doors, and potted flowers inside.

## Palette roles

Buildings never name a block. They ask for a role (`P['wall']`), and
`roles.py` maps the roles to blocks, so to re-skin the whole style you edit
one table (or add a palette there and pass `roles.palette('<name>')` to the
builds). The table below is `verdigris`, the working palette. All of it is a
working choice, pending the palette decision.

The candidate mixes are compared in `palettes.py`. `palette_study/` shows
three mixes on a stand-in house. `warped_study/` shows the warped family on
this style's house, with `palettes.warped_palette(name)` giving a full role
table in this vocabulary.

| Role | Block | Used for |
|---|---|---|
| `wall` | calcite | main wall fields |
| `wall_smooth` | smooth quartz | upper storeys, round shafts, gables |
| `trim` | quartz bricks | bands, arch frames, eave courses, turret rings |
| `trim_stairs` / `trim_slab` | smooth quartz stairs / slab | arch heads, corbels, buttress caps / sills |
| `rib` | quartz pillar | corner ribs, buttresses, belfry posts, the turret's central pillar |
| `keystone` | chiseled quartz block | keystones, the rose window's heart, the altar, pinnacles |
| `base` / `base_stairs` / `base_slab` | polished diorite (stairs, slab) | plinths, door steps, the chancel step |
| `post` | stripped birch log | the shop's half-timbering |
| `wood` / `wood_stairs` / `wood_slab` / `fence` | birch planks, stairs, slab, fence | floors, balconies, brackets, stairs, pews, tables, rails |
| `door` / `trapdoor` | pale oak door / trapdoor | doors (the library has no birch door; pale oak is near in colour) |
| `roof` / `roof_stairs` / `roof_slab` | oxidized cut copper (stairs, slab) | roofs and spires (wax it to keep the green) |
| `eave` / `eave_stairs` / `eave_slab` | weathered cut copper (stairs, slab) | eaves and spire flares: a second, warmer green |
| `finial` | end rod | the needle on every spire and gable |
| `gold` | gold block | spire collars, the altar |
| `glass` | light blue stained glass pane | house, shop and turret windows (plain glass vanished against the white) |
| `glass_holy` / `glass_warm` | blue / yellow stained glass pane | chapel lancets / lancet heads and the rose window |
| `light`, `candle`, `chain` | lantern, candle, chain | lighting; chains hang the lanterns and the bell |
| `bush` / `bush_plain` / `moss` / `vine` / `leaves` | flowering azalea / azalea / moss block / vine / birch leaves | planters and greenery |
| furnishing roles | green bed, green and white carpet, bookshelf, chest, barrel, crafting table, smoker, flower pot, lectern, bell, cartography table, spruce hanging sign, ladder | interiors |
| `ground` / `path` | grass block / dirt path | the setting |

Why these, in the user's words: "Quartz is an option for white too. Nether
quartz isn't hard to get", "It needs to be a little easier to get though,
purpur would take a while. Definitely not just grey and purple though". So
there is no purpur and no grey with purple. Everything is easy to get in
survival: calcite from geodes, diorite, nether quartz, birch, copper (it turns
green by itself; wax it to keep it) and a little gold.

Smooth quartz (block, stairs, slab), chiseled quartz, vines and end rods were
added to `blockrender` for this style, in their own commit.

## Buildings

All four buildings are plain Python modules on the style kit
(`highneedle_kit.py`: wall faces, pointed arches, round windows, steep roofs,
spires, corbel rings, ribs, buttresses, vines, planters, picture and export
helpers). Each one renders a labelled front-left view, a back-right view, a
front elevation, plan cuts, cutaways and a section, and exports a
`.litematic`, `.nbt` and a browser viewer to `out/highneedle_<name>_3d/`.
The exports put the ground surface at Y 64, with the front facing north.
`compare.py` puts the four side by side at one scale.

| Module | Size | What it has |
|---|---|---|
| House (`house/`) | 7 x 9, walls to y 9, crest y 17; turret needle y 29 | Steep gable to the street with a round window; a pointed pale oak door under a glass transom; a birch balcony on stair brackets, reached through a 3-wide French window; a calcite ground storey, a quartz brick band and a smooth quartz upper storey; quartz pillar corner ribs; a round turret 5 across corbelled out from the upper floor at the back-left corner, with lancets and a flared needle spire. Inside: kitchen (smoker, crafting table, barrels), a table and chairs on a rug, a straight birch stair; upstairs a double bed, lectern, bookshelves and a seat in the turret nook, under the open gable. |
| Shop (`shop/`) | 11 x 9 (upper storey 11 x 10), ridge y 19 | Two 3-wide arched shop windows either side of a pointed door; a half-timbered upper storey of stripped birch and calcite jettied one block over the street on birch brackets; eaves to the street, with gables left and right (round windows, needles); a 7-wide cross gable over the middle with quartz brick verges and a tall lancet; a hanging sign, lanterns and goods on barrels under the jetty. Inside: a florist and herbalist (counters with potted flowers, azaleas for sale, barrels, chests and bookshelves, a lectern and crafting table), a ladder up to a living room (bed, table, chairs, candles). |
| Chapel (`chapel/`) | 9 x 15 nave plus a round apse 9 across, walls to y 8, crest y 18, needle y 30 | Three lancet bays a side (blue glass, yellow heads) between quartz pillar buttresses; a yellow rose window over a 3-wide pointed double door; front corner pinnacles; an open belfry of quartz pillar posts with a bell and a needle spire on the ridge; a half copper cone over the apse. Inside: birch pews either side of a green aisle, two lanterns on chains, a lectern, and a chancel arch up a diorite step into the apse, where the altar (chiseled quartz with gold, candles) stands. |
| Lookout turret (`turret/`) | 7 across, lookout 9 across, floor y 16, needle y 38 | A round shaft (calcite, then smooth quartz above a quartz brick band) with stair slits; a birch spiral stair, one step per cell and eight per turn (headroom 7), round a central quartz pillar; a lookout room corbelled out to 9 across with four open pointed arches, a bell hung under the spire, a map table, a chest and a lantern on the pillar top; a tall flared spire. |

## Decisions

- **Plain Python, not Mason.** Recent styles (palespire) are written in
  Mason, but the Highneedle look depends on shapes Mason has no words for
  yet: pointed arches made from stair notches, flared round needle spires,
  corbelled round turrets, a spiral stair round a pillar, a half cone over an
  apse, jetties and cross gables. The cloudreach concepts made the same
  choice for the same reason. The shared builders sit in the style's kit, so
  a later move to Mason can follow what the kit does.
- **Roles everywhere.** No scene or builder names a block; even the chains
  the lanterns and the bell hang from are a role.
- **Light blue window glass.** Plain glass panes vanished against the white
  walls in the renders.

## Open estimates

Every number at the top of each scene is an ESTIMATE: wall heights, storey
height (5), the roof pitch (one in, two up, with the kicked eave), spire
heights and curves, turret and apse diameters, and bay spacing. The palette
is a working choice. When the colour study picks the final mix, change
`roles.py` and re-render.
