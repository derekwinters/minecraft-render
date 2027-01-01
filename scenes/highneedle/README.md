# Highneedle

Highneedle is the style of the sky city Lothras (the city itself is a separate
piece of work). It came out of the Needlecrown city concept: a slender city
with tall, pointed spires, rings and balconies. The user described the feel
as "elvish or even Zelda like". These four small buildings flesh out the
architecture at the scale of one house before the big city is redone. Each
one is a real build you could make in survival, with a furnished interior.

Every size is a proposal (ESTIMATE): the user gave no dimensions. The
materials are the **Nightstone Moon** palette, which the user picked from the
palette studies ("Nightstone Moon", USER; see *Palette roles*).

## What makes it Highneedle

- **Tall and narrow.** Gables face the street and are steep: each roof
  course steps in one block and up two. Above the eaves, the first course
  rises only one, so every roof flares out a little at its foot (a bell-cast
  eave).
- **Needle spires.** Round cones of warped planks narrow to a one-block stem,
  with a ring of warped stairs flaring out at the foot. Each spire is finished
  with a gold collar, one more warped block and a white end rod. Every gable
  end also carries a needle.
- **Pointed arches everywhere.** Upside-down smooth quartz stairs point the
  head of each opening, quartz bricks frame the jambs and a chiseled polished
  blackstone keystone sits over the point. Gables have round windows (a plus shape with
  rounded corners).
- **Moon over night stone.** In the user's words: "variety in textures and
  colors but keep a solid theme". A blackstone plinth and ground storeys of
  polished blackstone bricks carry white quartz above: smooth quartz covers
  the upper storeys, gables and round shafts, quartz bricks make the bands
  and frames, and fluted quartz pillars form the corner ribs and buttresses.
- **Corbelled rings.** Turrets and lookouts stand out on stepped,
  upside-down stair corbels.
- **Warped wood** (teal-green planks, stairs and stems) for every roof and
  spire, balconies, brackets, jetties, half-timbering, floors, furniture and
  doors. **Cyan glass**, soul lanterns, and **gold** only on spire collars and
  the chapel altar.
- **Greenery**: vines under the window sills, flowering azaleas on moss
  planters by the doors, and potted flowers inside.

## Palette roles

Buildings never name a block. They ask for a role (`P['wall']`), and
`roles.py` maps the roles to blocks, so to re-skin the whole style you edit
one table (or add a palette there and pass `roles.palette('<name>')` to the
builds). The style's palette is `nightstone_moon` (`roles.DEFAULT`), chosen by
the user from the warped family; the table below is that palette. `verdigris`,
the working palette the buildings were first drawn in, stays in `roles.py` as a
named palette (`roles.palette('verdigris')`). The city Lothras takes its blocks
from the same table, so changing `DEFAULT` recolours the buildings and the city.

The candidate mixes are compared in `palettes.py`. `palette_study/` shows
three mixes on a stand-in house. `warped_study/` shows the warped family on
this style's house, with `palettes.warped_palette(name)` giving a full role
table in this vocabulary.

`house_sets.py` holds the style's house material sets and roof shapes; the city
Lothras builds every house from it (approved: "Highneedle yes", USER).
`house_materials/` previews them: it started as a preview of varied materials for the Lothras houses
(the user: "make it so every single house isn't exactly the same", USER). It
builds the city's house shape (citykit's `house` and `hip_roof`, copied so the
style does not import from its city) in eight internally consistent material
sets: today's two (smooth quartz or quartz brick walls, warped roof) and six
proposals in nearby shades (calcite, polished diorite, quartz bricks with
warped stem corners, a blackstone brick and quartz two-tone, calcite under
oxidized copper, a dark blackstone brick accent; roofs of warped, dark
prismarine, deepslate tile or oxidized copper). It renders a lineup, a
15-house ward block in a weighted mix and the same block in today's
materials. The sets name their blocks directly rather than through `roles.py`,
since comparing blocks is their point.

The same scene also previews roof shapes ("Should we add different roof
styles?", then "I do still want most to be the hip/round style maybe just
different heights", USER), each house taking its roof blocks from its
material set, so shape and material vary independently. The hip family keeps
today's shape and changes only how far each course rises: today's low hip
(one up per course), a mid hip (one up, then two up), a steep hip (two up),
a rounded hip (two up at the eaves, then one up over the top) and a mid hip
with a 3 x 3 corner turret under a needle spire. The accents use the kit's
`steep_roof`: a steep front gable, a steep side gable, a side gable with a
dormer gable over the door (lots 8 wide only) and a flat roof with a parapet
and a roof garden (small lots only). Gable ends are filled in the house's
wall block. The ward block keeps 11 of its 15 houses in the hip family. A
round cone over the whole house and a flared "bell" hip were tried and
dropped (the cone's stairs scattered over a square plan; the bell read as
the mid hip).

| Role | Block | Used for |
|---|---|---|
| `wall` | polished blackstone bricks | ground storeys, the chapel's lower walls, the turret below its first band |
| `wall_smooth` | smooth quartz | upper storeys, round shafts, gables, the shop's half-timber infill, the chapel above y 4 |
| `trim` | quartz bricks | bands, arch frames, eave courses, turret rings |
| `trim_stairs` / `trim_slab` | smooth quartz stairs / slab | arch heads, corbels, buttress caps / sills |
| `rib` | quartz pillar | corner ribs, buttresses, belfry posts, the turret's central pillar |
| `keystone` | chiseled polished blackstone | keystones, the rose window's heart, the altar, pinnacles |
| `base` / `base_stairs` / `base_slab` | blackstone (stairs, slab) | plinths, door steps, the chancel step |
| `post` | warped stem | the shop's half-timbering |
| `wood` / `wood_stairs` / `wood_slab` / `fence` | warped planks, stairs, slab, fence | floors, balconies, brackets, stairs, pews, tables, rails |
| `door` / `trapdoor` | warped door / trapdoor | doors |
| `roof` / `roof_stairs` / `roof_slab` | warped planks (stairs, slab) | roofs and spires |
| `eave` / `eave_stairs` / `eave_slab` | warped planks (stairs, slab) | eaves and spire flares |
| `finial` | end rod | the needle on every spire and gable |
| `gold` | gold block | spire collars, the altar |
| `glass` | cyan stained glass pane | house, shop and turret windows |
| `glass_holy` / `glass_warm` | blue / yellow stained glass pane | chapel lancets / lancet heads and the rose window |
| `light`, `candle`, `chain` | soul lantern, candle, chain | lighting; chains hang the lanterns and the bell |
| `bush` / `bush_plain` / `moss` / `vine` / `leaves` | flowering azalea / azalea / moss block / vine / birch leaves | planters and greenery |
| furnishing roles | green bed, green and white carpet, bookshelf, chest, barrel, crafting table, smoker, flower pot, lectern, bell, cartography table, spruce hanging sign, ladder | interiors |
| `ground` / `path` | grass block / dirt path | the setting |

Why these, in the user's words: "Quartz is an option for white too. Nether
quartz isn't hard to get", "It needs to be a little easier to get though,
purpur would take a while. Definitely not just grey and purple though". So
there is no purpur and no grey with purple. Everything is easy to get in
survival: blackstone from basalt deltas and bastions, nether quartz, warped
stems from warped forests, cyan glass and a little gold. Nothing weathers.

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
| House (`house/`) | 7 x 9, walls to y 9, crest y 17; turret needle y 29 | Steep gable to the street with a round window; a pointed warped door under a glass transom; a warped balcony on stair brackets, reached through a 3-wide French window; a polished blackstone brick ground storey, a quartz brick band and a smooth quartz upper storey; quartz pillar corner ribs; a round turret 5 across corbelled out from the upper floor at the back-left corner, with lancets and a flared needle spire. Inside: kitchen (smoker, crafting table, barrels), a table and chairs on a rug, a straight warped stair; upstairs a double bed, lectern, bookshelves and a seat in the turret nook, under the open gable. |
| Shop (`shop/`) | 11 x 9 (upper storey 11 x 10), ridge y 19 | Two 3-wide arched shop windows either side of a pointed door; a half-timbered upper storey of warped stems and smooth quartz jettied one block over the street on warped brackets; eaves to the street, with gables left and right (round windows, needles); a 7-wide cross gable over the middle with quartz brick verges and a tall lancet; a hanging sign, lanterns and goods on barrels under the jetty. Inside: a florist and herbalist (counters with potted flowers, azaleas for sale, barrels, chests and bookshelves, a lectern and crafting table), a ladder up to a living room (bed, table, chairs, candles). |
| Chapel (`chapel/`) | 9 x 15 nave plus a round apse 9 across, walls to y 8, crest y 18, needle y 30 | Polished blackstone brick walls to y 4 and smooth quartz above; three lancet bays a side (blue glass, yellow heads) between quartz pillar buttresses; a yellow rose window over a 3-wide pointed double door; front corner pinnacles; an open belfry of quartz pillar posts with a bell and a needle spire on the ridge; a half warped cone over the apse. Inside: warped pews either side of a green aisle, two lanterns on chains, a lectern, and a chancel arch up a blackstone step into the apse, where the altar (chiseled polished blackstone with gold, candles) stands. |
| Lookout turret (`turret/`) | 7 across, lookout 9 across, floor y 16, needle y 38 | A round shaft (polished blackstone bricks, then smooth quartz above a quartz brick band) with stair slits; a warped spiral stair, one step per cell and eight per turn (headroom 7), round a central quartz pillar; a lookout room corbelled out to 9 across with four open pointed arches, a bell hung under the spire, a map table, a chest and a lantern on the pillar top; a tall flared spire. |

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
