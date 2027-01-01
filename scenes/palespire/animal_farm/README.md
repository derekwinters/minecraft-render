# Palespire animal farm

A small village livestock farm for the Palespire town round the castle
towers, written in Mason (`animal_farm.mason.yaml`). The user asked for an
animal farm without naming the animals, so this is a proposed mix: **cows,
pigs, sheep and chickens**, the four a village farm keeps for milk, meat,
wool and eggs. Every size is a proposal (ESTIMATE) except the storey height
and the roof pitch, carried over from the tower hall (USER).

```
python -m blockrender.mason build scenes/palespire/animal_farm/animal_farm.mason.yaml
```

| File | What it holds |
|---|---|
| `animal_farm.mason.yaml` | the farm: the barn in the `house` words (box, storeys, corners, doors, windows, roof, corbelled tower), the stalls, loft, pens, coop and animals as `blocks:` lines, every size named at the top with its source |
| `animal_farm.mason.toml` | the sidecar: the six pictures (cuts and labels) and the 3D files' folder and placement |

Places in the file are counted from the barn's front-left corner (x across
the front, z into the barn, the pens at negative z in front of it), y 0 the
walking level of the barn and the pens, the grass y -1. The sidecar's labels
are in the site's frame: the barn's corner plus its `at:` (10, 20).

## Layout

The site is 31 x 30. The barn stands at the back; a 3-wide dirt path runs
from the street to the barn doors between four fenced pens, two a side,
each with a fence gate onto the path.

| Part | Where (site frame) | Size | What is in it |
|---|---|---|---|
| Byre-barn | x 10-20, z 20-28 | 11 x 9, 2 storeys, ridge y 14 | four cow stalls, the aisle and the ladder below, the hay loft above |
| Cow pen (front left) | ring x 1-12, z 1-9 | 10 x 7 inside | 4 cows, a hay rack of two bales, a water trough of two cauldrons, a trodden patch by the gate |
| Pig pen (front right) | ring x 18-29, z 1-9 | 10 x 7 inside | 4 pigs on coarse dirt, a mud wallow, a swill composter, a trough |
| Sheep pen (back left) | ring x 1-12, z 9-17 | 10 x 7 inside | 5 sheep (one black) on grass, which they eat to grow their wool back, a trough |
| Chicken run (back right) | ring x 18-29, z 9-17 | 10 x 7 inside | 6 chickens, the coop, a grain composter and a drinker |
| Path | x 14-16, z 0-19 | 3 wide | dirt path between coarse dirt edges, a lantern post either side of the way in |

The pens in front and behind share their middle fence row (z 9). Fences are
single spruce fences, one block high (no farm animal jumps a fence or a
gate), each ring closed at every corner. Troughs and feed stand a block in
from the fence, so nothing can jump out off them. A lantern stands on every
pen corner post.

## The barn

It reads as Palespire by its shape, not its blocks (style README, "What makes
it Palespire"): a tall, narrow stone gable (11 wide, ridge y 14) with 2 x 2
stone brick corner pilasters, pointed openings and a 3 x 3 turret corbelled
out of the front-right corner, its deepslate brick spire at y 17, above the
ridge. A greymantle barn or stable would be lower and broader.

- **Byre (ground floor).** A 3-wide aisle runs from a pair of pointed spruce
  barn doors to the back wall. On each side two stalls, each 2 x 3 inside
  behind a spruce fence with a gate onto the aisle and a fence between them,
  with a hay rack (a hay bale) and a water trough (a cauldron) against the
  side wall. Three cows are stalled, one stall is free. Four lanterns hang
  from the loft floor; every cell a player stands on is lit to 8 or more.
- **Hay loft (storey 2).** Hay bales stacked along both side walls, two high
  and a third row in the middle of each stack, the middle kept clear from the
  hay door to the ladder; a lantern on the loft floor.
- **Way up.** A ladder up the back wall at the aisle's end (x 14), beside the
  back window, through a hole in the loft floor.
- **Hay door.** A pointed pair of doors over the barn doors, opening onto a
  ledge of the loft floor, with a spruce hoist beam out of the gable over it
  and a bale hanging on a chain.
- **Windows.** Two pointed windows a storey in each side wall and one in the
  back, 2 wide and 3 tall. In the loft they are open holes, as the style's
  windows are. In the byre they hold iron bars: a window starts one block up
  from the floor, a step a cow can take, so an open one would let the cows
  out.

Feed barrels (wheat, carrots and potatoes, seeds) and a composter stand
either side of the barn doors, a block off the path.

## The coop

A 5 x 3 hen house in the chicken run (x 24-28, z 11-13): a stone brick foot
course, spruce plank walls on stripped spruce corner posts, a pointed
deepslate brick roof with its ridge along x (slab ridge at y 5), spruce gable
ends, and a deepslate brick wall and chain on the middle of the ridge, a small
spire finial as on the barn's turret. Two hay bales inside for nests, the
hens' door in the middle of its front with a slab step.

## Placement

No site is given yet. In the placement file the barn's front-left corner (its
front wall's left end, not the pilaster) is at X 0, Z 0, the walking level at
Y 64 (ESTIMATE), the barn's floor course and the pens' ground at Y 63; the
front faces north and the path runs north to the street. The plain grass is
left out of the 3D files (`ground = false`); the path, coarse dirt and mud
stand at Y 63 in its place. Read `palespire_animal_farm_placement.txt` for the
paste corner. The files are a Litematica `.litematic`, a structure-block
`.nbt`, a Bedrock `.mcstructure` and `_bedrock.mcpack`, and a viewer page.
The animals are not in the files: lead or tempt them in, or use spawn eggs.

## Decisions and open points

- **The animals.** Cows, pigs, sheep and chickens is a proposal; a pen can be
  swapped (horses, goats) by changing its animals and fittings.
- **Written with the house words.** The barn is a Mason `house` box with
  two storeys and a corbelled tower; the stalls, loft, ladder, pens and coop
  are `blocks:` lines. Mason's `stalls:` and `animal pen:` words belong to
  greymantle buildings and their blocks (oak fences, brick piers), so they are
  not used here.
- **No stair to the loft.** Mason's straight stair up the back wall would run
  through the stalls, so the loft has a ladder instead.
- **No airlocks.** Each pen has a single gate onto the path, not the
  two-gate airlock of the greymantle and Frosthaven pens, to keep the farm
  small; one can be added off the path if animals slip out in play.
- **Stepped spire.** The turret's spire is square and stepped, as on the
  cottage and the family house: Mason builds a spire on a box tower that way.
- **Sizes.** Every size is an ESTIMATE except the storey height and the roof
  pitch (USER, from the tower hall). The ground level Y 64 is an ESTIMATE until
  a site is chosen.
- **Tested** by `tests/test_palespire_animal_farm.py`: each pen and stall is
  closed and holds its animals, no byre window is an open hole, the ladder
  reaches the loft, the byre and loft are lit to 8 or more, and every block is
  a Bedrock block.
