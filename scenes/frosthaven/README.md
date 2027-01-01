# Frosthaven

*Frosthaven* (first called *viking*) is a Norse viking-age timber look for a lakeside or fjord village:
spruce and dark oak, timber-framed walls (a stripped spruce sill beam and posts
with panels of packed mud and mud brick between them) on a mossy cobblestone
footing, and steep spruce-shingle roofs banded with dark oak that come down
almost to the yard, a dark oak trapdoor fringe under the eaves and dark oak
props carrying them. The roofs carry an upturned-hull line: the
ridge and the eaves lift toward both gables, and the gables end in crossed
bargeboards with carved dragon heads. Doors sit under carved hoods; the yards
are dressed with shields on the walls, weapon racks, barrels, firewood, drying
racks and planters. Red (terracotta, red nether brick stairs, banners, wool) and gold are accents only:
the finial tongues, painted lintel ends, the longship's prow and shields, the
watchtower's finial. Light comes from lanterns and campfires, kept subtle.

This is a **first design concept** (Dec 2026). No build exists yet, so every
size is an ESTIMATE and every layout a proposal; correct any number in the
building's Mason file (each word's line, or a `blocks:` line).

## Written in Mason

Every building is a Mason file (`<module>/<module>.mason.yaml`) in the
`frosthaven` theme, with a sidecar (`.mason.toml`) naming its views, labels and 3D
files:

```
python -m blockrender.mason build scenes/frosthaven/longhouse/longhouse.mason.yaml
python -m blockrender scenes/frosthaven/village/village.py
python -m blockrender.tools render --style frosthaven
```

**The theme** (`frosthaven.theme`): spruce plank walls on a cobblestone foot, dark
oak log corners (the frame and props), stripped spruce log trim (the sill
beam and posts), a spruce floor and roof, dark oak stairs (the verges and
shingle bands), a spruce door, a cobblestone chimney. The Norse words read
their roles from it (`norse_kit.roles_from`): a theme with other woods gives
the same buildings in them.

**The Norse words** (`blockrender/mason/norse.py`, builders in
`norse_kit.py`; docs/tools/mason.md):

- `norse hall:` the timber hall every building is made from: `long`, `wide`,
  `walls N tall`, `eaves`, `overhang` past the gables, `bowed B over the end
  L`, `sheer` (the ridge's lift toward the gables), `posts every`, a
  `side door` (with `porch`), `gable doors`, `open left gable` (workshops),
  `raised N on stilts` (the granary),
  `dragon`/`small`/`no finials`, and `no` for the inner posts, smoke louvre,
  daub, props, fascia or bands. Said twice (a list), the second hall is a wing
  (the dwelling's store wing).
- `long fire:` the longhouse's hearth.
- `palisade:` a straight `run from A to B` or a `ring N across`, with a gap
  for its `palisade gate:`, the fighting walk and buttresses; `watchtower:`.
- `open water:`, `plank jetty:`, `longship:` the landing.
- `woodpile:`, `lantern pole:`, `drying rack:`, `spruce tree:` yard dressing.

Places count from the hall's front-left corner (the file's `at:`), y 0 the
footing course. What no word says (the furniture, the yard's paths and
gardens, the smithy's forge and lean-to, the outpost's shaft, gallery and cart
shed, the enchanting house's lantern and bookshelf ring, the farm's beds and channels, the granary's steps and bins, the animal pens' fences, gates and lean-tos, the porch's posts) is in each file's
`blocks:` lines, grouped under comments. Each file builds block for block the
design the Python builders made before the switch
(tests/test_mason_frosthaven.py); the mining outpost, the enchanting house, the farm,
the granary and the animal pens came later and were written in Mason from the start.

## Modules and renders

- **Longhouse** (`longhouse/longhouse.mason.yaml`): the chieftain's hall, the
  centrepiece.
- **Dwelling** (`dwelling/dwelling.mason.yaml`): the standard family house;
  its porch and store-wing variants are shape variants, files of their own
  (`dwelling_porch.mason.yaml`, `dwelling_annex.mason.yaml`).
- **Smithy** (`smithy/smithy.mason.yaml`): an open-gabled forge shed with a
  lean-to store.
- **Mining outpost** (`mining_outpost/mining_outpost.mason.yaml`): a compact
  timber head house over a laddered mine shaft, its roof carried on one bay
  as an open cart shed with rails, minecarts and stores.
- **Enchanting house** (`enchanting_house/enchanting_house.mason.yaml`): a
  seer's house with a timber lantern rising through the ridge over the
  enchanting table and its ring of 15 bookshelves; rune stones in the yard.
  The village stamps it at its head, behind the longhouse.
- **Farm** (`farm/farm.mason.yaml`): a fenced farmstead plot of four crop
  beds, each watered by a channel and lit by lanterns in it so the crops
  grow at night, paths between them, a scarecrow and a field barn with a
  porch. The village stands it inside the drawn-out palisade, east of the
  smithy.
- **Granary and food store** (`granary/granary.mason.yaml`): a timber
  granary raised on stilts (`raised 3 on stilts`) with steps up to its door
  and a clear aisle between its bins, beside a store house of barrels and
  chests round a smoking hearth. In the village across the farmstead lane
  from the farm.
- **Animal pens** (`animal_pens/animal_pens.mason.yaml`): a pig pen and a
  sheep fold either side of a lantern-lit walking path, each entered through
  a 3 x 3 airlock between two fence gates (the sheep's doubles as the
  shearing stall), each with a lean-to shelter, a trough and hay; a small
  feed byre at the path's head. In the village beside the farm.
- **Palisade, gate and watchtower** (`palisade/palisade.mason.yaml`): one
  straight run; `palisade_ring.mason.yaml` is the village's palisade, a
  ring 81 across drawn out 62 east into a D (`extended 62 east`) round the
  farmstead (no pictures of its own).
- **Jetty and longship** (`jetty/jetty.mason.yaml`).
- **Village concept** (`village/village.py`, a whole-style render): the
  modules' Mason files stamped inside the palisade by the water
  (`blockrender/mason/stamp.py`), the western dwellings mirrored, the
  enchanting house at the head of the village behind the hall, the farm,
  granary and animal pens in the farmstead ground east of the old ring, the ground
  between them dressed with the Norse builders; an iso from each side, a
  labelled site plan, and a 3D viewer and schematic of the whole village.

## Open questions for the next round

- Every size (hall length and width, roof pitch, palisade height, ring size).
- Roof finish: spruce shingles now; a turf roof would need a moss or grass
  stair the palette does not have yet.
- Whether the village sits by water at all, and which side faces it.
- Shields and hides in item frames, the weapon racks (armour stands) and
  sheep are entities: the 3D exports leave them out and list them in the
  placement note. Woodpiles and firewood are vanilla logs laid on their sides
  (spruce, an oak log here and there) and chopping blocks an upright stripped
  oak log, so the 3D files carry them.
