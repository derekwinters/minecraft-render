"""The farmhouse (buildings/farmhouse.json, form farmhouse_keeper) as 3D files in the
world's coordinates: Litematica, structure .nbt, HTML viewer, OBJ and a placement
note, like the other plot buildings (module_export.py), plus a README.

    python scenes/greymantle/farmhouse_export.py [OUT_DIR] [--chunk CX CZ]

Writes, in OUT_DIR (default out/farmhouse_3d/):

    farmhouse.*          the building + its plot pad layer (grass, gravel lanes), exactly
                         one chunk (16 x 16) in plan
    README.md            paste corner, footprint, materials, the basement store, stairs, what to place by hand

The plot is wards/farmhouse_plot.json (one standalone 16 x 16 plot module; NOT in
ward 1, whose layout is final; no world site set). Its mapping is chunk-aligned
(ground Y 93, door side facing north) and by default in the MODULE FRAME (chunk 0, 0:
X and Z count from the plot's north-west corner). To give it a world site, pass
--chunk CX CZ (or set the chunk in the plot file): the model is the same, only the paste
corner moves.
"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

from blockrender import World                    # noqa: E402
from blockrender.export import export            # noqa: E402
from castlekit import Ward                       # noqa: E402

WARD = 'farmhouse_plot'
BID = 'farmhouse'
FORMATS = ('litematic', 'nbt', 'html', 'obj')
AUTHOR = 'modular-castle'
WALK_Y = 93                 # USER: "y93 is my current ground level" (pad at Y 92)


def frame_note(path, y):
    """Say at the top of the placement note that X and Z are the module frame."""
    with open(path) as f:
        lines = f.read().split('\n')
    lines[1:1] = ['', 'MODULE FRAME, NOT A WORLD SITE: this building is a standalone 16 x 16 plot',
                  'module; it is not in ward 1 and has no world site set. X and Z below count from',
                  'the plot\'s north-west corner; Y is world Y (ground Y 93, pad Y 92). In the world:',
                  f'  paste corner = plot corner X, pad Y - {WALK_Y - 1 - y} (Y {y}), plot corner Z.']
    with open(path, 'w') as f:
        f.write('\n'.join(lines))


def sub(w, pos):
    out = World()
    out.blocks = {p: w.blocks[p] for p in pos}
    return out


def build(wd):
    """(world, mine, info, building): the farmhouse plus its plot's pad layer
    (`mine`), in the plot's design frame."""
    w, own, infos, blds = wd.build(ids=[BID], pads=True)
    x0, x1, z0, z1 = wd.module_box(BID)
    g = wd.g
    mine = set(own[BID]) | {p for p in own.get('pads', ()) if p[1] == g - 1 and
                            x0 <= p[0] <= x1 and z0 <= p[2] <= z1}
    return w, mine, infos[BID], blds[BID]


def with_chunk(chunk):
    """The farmhouse ward with its world chunk set (default: the file's own)."""
    wd = Ward(WARD)
    if chunk:
        wd.data['world']['chunk'] = list(chunk)
    return wd


def chests(info):
    """[(cell title, [(ix, iz, facing, item)])] from the form's info."""
    return [(c['title'], c['chests']) for c in info['cells']]


LABELS = {
    'wheat': 'wheat', 'carrot': 'carrots', 'potato': 'potatoes', 'beetroot': 'beetroots, pumpkins, melons',
    'wheat_seeds': 'wheat seeds', 'beetroot_seeds': 'beetroot seeds', 'pumpkin_seeds': 'pumpkin and melon seeds',
    'egg': 'eggs', 'feather': 'feathers', 'leather': 'leather', 'wool_white': 'wool (all colours)',
    'raw_meat': 'raw beef, pork, mutton', 'raw_chicken': 'raw chicken and rabbit',
    'paper': 'spare: catches any new item', 'bone_meal': 'bone meal',
    'shears': 'shears',
    'pickaxe': 'pickaxe', 'axe': 'axe', 'shovel': 'shovel', 'hoe': 'hoe'}


MODULE_NOTE = '''
  X and Z count from the plot's **north-west corner**, so in the world:
  **paste corner = plot corner X, pad Y - 7 (Y 85 with the pad at Y 92), plot corner Z**.
  Every X and Z in this README is from that corner too. No world site is set; to give it one,
  re-export with `farmhouse_export.py --chunk CX CZ` (paste corner 16 x CX, 85, 16 x CZ).'''


FRAME = ' (module frame: add the plot corner X and Z for a world site)'


def readme(wd, b, model, info, stem, chunk):
    wk = wd.world()
    f = info['local']
    cx, cz = chunk
    mn, mx = model.min, model.max
    size = ' x '.join(str(mx[i] - mn[i] + 1) for i in (0, 1, 2))
    mats = sorted(model.materials().items(), key=lambda kv: -kv[1])
    rows = '\n'.join(f'| {k.replace("minecraft:", "")} | {v:,} |' for k, v in mats)
    x0, x1, z0, z1 = f['box']
    X = lambda x: wd.xz(x, 0)[0]                    # noqa: E731
    Z = lambda z: wd.xz(0, z)[1]                    # noqa: E731
    cell_rows = []
    for c in info['cells']:
        for ix, iz, face, item in c['chests']:
            cell_rows.append(f'| {c["title"]} | X {X(x0 + 1 + ix)}, Z {Z(z0 + 1 + iz)} | {LABELS[item]} |')
    cell_table = '\n'.join(cell_rows)
    n_frames = sum(v for k, v in model.unmapped.items() if k.startswith('item_frame'))
    n_golems = sum(v for k, v in model.unmapped.items() if k.startswith('copper_golem'))
    sm = b.m['basement']['store']
    SL = dict(LABELS, potato='seed potatoes')
    store_rows = '\n'.join(
        [f'| Seed chest | X {X(x0 + 1 + ix)}, Z {Z(z0 + 1 + iz)} | {SL[item]} |'
         for ix, iz, _f, item in sm['chests']] +
        [f'| Seed barrel | X {X(x0 + 1 + ix)}, Z {Z(z0 + 1 + iz)} | {SL[item]} |'
         for ix, iz, item in sm['barrels']] +
        [f'| Tool chest | X {X(x0 + 1 + sm["tool_chest"][0])}, Z {Z(z0 + 1 + sm["tool_chest"][1])} | '
         f'{SL[sm["tool_chest"][3]]}, buckets, spare tools |'] +
        [f'| Tool rack (2 frames) | X {X(x0 + 1 + ix)}, Z {Z(z0 + 1 + iz)} | {lo}, {hi} |'
         for ix, iz, _w, (lo, hi) in sm['racks']])
    feed_rows = '\n'.join(f'| Feed barrel | X {X(x0 + 1 + ix)}, Z {Z(z0 + 1 + iz)} | {LABELS[item]} |'
                           for ix, iz, item in b.m['basement']['feed']['barrels'])
    B = f['basement']
    down, up = f['down'], f['up']
    stair_x = X(down[0][0])
    stair_z = f'Z {Z(down[-1][2])}..{Z(down[0][2])}'
    return f'''# Farmhouse: the keeper's house and the farm store (3D files)

A NEW DESIGN (proposal) in the greymantle ward style: one standalone plot, exactly one chunk,
for everything that comes off the farms. **All the storage is in the basement** (like the
stonemason's vault), reached by **stairs, no ladders**; the ground floor is the living space
(kitchen, hearth, dining table), the bedrooms are upstairs. Front (door) side faces north, like
every plot building.

## Footprint and where it goes

- **Plot: 16 x 16 = one chunk**, ground layer included (grass, with the 2-block gravel lane
  border). **The house fills the 12 x 12 usable area** inside the border: X {X(x0)}..{X(x1)},
  Z {Z(z0)}..{Z(z1)}. A basement, two storeys and a closed roof space,
  ridge at Y {wk["walk_y"] + f["ridge"] - 1}, ground floor walking level Y {wk["walk_y"]}, ground layer
  Y {wk["walk_y"] - 1}, **basement floor (walking level) Y {wk["walk_y"] + B}**, its floor slab down to
  Y {wk["walk_y"] + B - 2}: dig the 12 x 12 under the house {-(B - 2)} blocks below the ground layer.
- Model box: {size} (east-west x up x north-south); {len(model.states):,} blocks.
- **Standalone 16 x 16 plot module. The farmhouse is not in ward 1** (its layout is
  final, Dec 2026), and **no world site is set**.
- **Paste corner (minimum X, Y, Z): X {mn[0]}, Y {mn[1]}, Z {mn[2]}**{' in the MODULE FRAME' if (cx, cz) == (0, 0) else f' = chunk **{cx}, {cz}**'}
  (box X {mn[0]}..{mx[0]}, Z {mn[2]}..{mx[2]}).{MODULE_NOTE if (cx, cz) == (0, 0) else ''}

Minecraft directions: +X east, -Z north, +Z south. The files show the build as it looks in the game.

| File | What it is |
|------|------------|
| `{stem}_viewer.html` | 3D model you can turn around in any web browser (works on a phone). Start here. |
| `{stem}.litematic` | Litematica schematic |
| `{stem}.nbt` | Vanilla structure-block file |
| `{stem}.obj` / `.mtl` | Plain 3D model for Blender and other 3D programs |
| `{stem}_placement.txt` | The numbers, written by the exporter |

## What is inside

**Basement** (10 x 10 inside, 4 rows clear, walks at Y {wk["walk_y"] + B}; deepslate-brick walls,
polished deepslate floor, as the stonemason's vault): **all the storage**.

- **Two sorting cells** at the front (see below): crops and seeds in the west cell, animal products
  in the east cell. Each has a copper input chest in the partition, an iron door with a button on
  each side, one copper golem and 7 labelled chests.
- **The hall** behind them: the **seed and tool store** on the back wall (seed chests and barrels
  with item-frame labels, a tool chest, **tool racks**: item frames stacked on the wall), the
  **compost bay** (two composters, each fed by a surplus barrel through a hopper, both emptying
  into one **bone meal chest**) and the **feed store** (barrels of wheat and bone meal with lid
  frames, hay).

**Stairs, no ladders:** a 1-wide stair hall along the east wall (X {stair_x}, {stair_z}), closed
from the rooms by a partition. The **cellar stair** (polished diorite stairs, as the stonemason's
vault) starts by the farm door and runs down toward the back; the **stair to the upper floor**
(stone-brick stairs) starts at the back of the room and runs up over it toward the front. Both:
6 steps, 1 wide, at least 3 clear rows above every step.

**Ground floor** (living and working, no storage): the **farm kitchen and hearth** (fireplace in
the chimney breast with a rug and two chairs; sink, crafting table, smoker, furnace and a counter
on the front wall), a **dining table** with benches, the farm ledger on a lectern and bookshelves,
a window seat under the new back window, the entry with a boot bench, everyday tools on pegs and
the farmer's kit on an armour stand by the **farm door** (east wall).

**Upper floor** (sleeping): the **keeper's room** (red bed, lectern, loom, bookshelves) in the west
half and the **guest room** with **two more beds** (blue) in the east half, a door between:
**three beds**. The roof space over it is closed (no loft store any more).

Roof: deepslate-tile low gable along X with a 2-wide ridge. Chimney on the west gable with the style's
campfire smoke (trapdoor housing). Walls: weathered stone bricks on a cobblestone base, polished
andesite floor bands, diorite door surrounds, deepslate-brick window sills.

## The sorter: copper golems and labelled chests (no redstone)

The ward already uses this rule set for its store houses (`GOLEM_VARIANTS.md`,
`STORAGE_QUARTER.md`): items go into a **copper chest**, a **copper golem** carries them to the
plain chest that **already holds that item** (an empty chest if none does). It needs only blocks you
can craft in survival: copper chests, chests, a copper block and a carved pumpkin for each golem,
item frames for the labels.

- **How to use it:** go down to the basement hall, open the hall-side copper chest of the right cell (the item frame over it shows
  paper), put in whatever you carry, walk on. The golem inside the cell files it. Crops and seeds go
  in the west cell's chest, eggs, wool, leather, feathers and meat in the east cell's. The cells are
  closed (iron door, no window) so a golem cannot wander off or mix the two sets; a 2-thick wall
  keeps them apart. The keeper's iron door opens with the stone buttons on either side (golems
  press copper buttons only, so these do not let them out).
- **Seeding the chests:** put one stack of each item in its chest once, so the golem finds a chest
  that already holds it. The item frame above each chest shows what it holds. The spare chest in each
  cell stays empty to catch anything new. Items it cannot place stay in the copper chest.
- **Design limits it follows** (RESEARCH, from `golem_house.md`; check them in your game version):
  at most about 8 target chests and one copper chest per cell, one level, walled; nothing solid on
  top of a chest (glass, air, hoppers and item frames are fine); chests, not barrels (golems ignore
  barrels).
- **No golems?** Same layout works by hand: the labelled chests are an ordinary sorted array.
  Feeding from a farm: a hopper line that ends in a hopper pointing into a copper chest's side
  (not modelled; it would come in through the basement's east or front wall).

| Cell | Chest at | Holds |
|---|---|---|
{cell_table}

## Seed and tool store, and the feed store (basement hall)

| What | At | Holds / shows |
|---|---|---|
{store_rows}
{feed_rows}

## Composters and bone meal

Composter column (basement hall, back wall, x2): barrel -> hopper -> composter -> hopper -> bone meal chest.
Drop spare seeds, crops, leaves, saplings into the barrel; the hopper feeds the composter; when it
is full it gives bone meal downward, and the side hopper delivers it to the chest between the two.
The two barrels are plain barrels, so golems leave them alone.

## Kitchen corner

Crafting table, smoker, furnace, water cauldron and a counter along the front wall; the fireplace
(campfire) is in the chimney breast, with a rug and two chairs. Smoker and furnace are fed by hand.

## Not in the files (place by hand)

- **Copper golems ({n_golems})**: entities. Build each from a copper block with a carved pumpkin on top,
  inside the cell at the spot marked in the plan (the cell's middle).
- **Item frames ({n_frames})**: entities, listed in the placement note. Hang them where the model shows them
  and put the item in: one frame per chest, per barrel lid, over each copper chest, and two per tool rack
  (pickaxe, shovel, axe, hoe, shears are the items), two tool pegs by the boot bench.
- **Armour stand (1)**: the farmer's kit by the farm door. Entities in the list: golems, item frames and
  the armour stand.
- The two **cauldrons** export as water cauldrons; the **composters** at level 3 (fill to 8 by use).

## 1. The browser viewer (no install)

Open `{stem}_viewer.html` in Chrome, Edge, Firefox or Safari (phones and tablets too). It works offline.
Drag to turn, right-drag or Shift-drag to slide, scroll or pinch to zoom; the layer slider shows the
build up to a Y.

## 2. Litematica (Fabric mod)

1. Copy `{stem}.litematic` into `.minecraft/schematics/`.
2. **M** > **Load Schematics**, pick `{stem}`, **Load Schematic**.
3. **Schematic Placements** > the placement > **Configure**, origin **X {mn[0]}, Y {mn[1]}, Z {mn[2]}**{FRAME if (cx, cz) == (0, 0) else ''}.
   Rotation none, mirror none.
4. Use the render layer mode to build layer by layer, or paste in creative.

## 3. Structure block (vanilla, needs cheats / creative)

1. Copy `{stem}.nbt` to `<world>/generated/minecraft/structures/{stem}.nbt`.
2. `/give @s minecraft:structure_block`, place it OUTSIDE the box, for example at
   **X {mn[0] - 2}, Y {mn[1]}, Z {mn[2]}**{FRAME if (cx, cz) == (0, 0) else ''}.
3. Right-click it, mode **Load**, name `minecraft:{stem}`, **Relative Position 2, 0, 0**. Rotation none,
   mirror none.
4. **Load** once to see the outline, again to place it. Break the structure block afterwards.

Java data version 3953 (1.21); newer 1.21.x versions read the files fine. Copper chests need
1.21.9 or later (the copper golem needs it too); on an older game use plain chests and sort by hand.

## Materials (including the ground layer)

| block | count |
|---|---|
{rows}

## Source

Form `castlekit/forms/farmhouse_keeper.py` (KIND `farmhouse`), spec `buildings/farmhouse.json`, style
entry `forms.farmhouse` in `styles/greymantle.json` (every measurement has its source there), plot
`wards/farmhouse_plot.json`. Sizes of the footprint, storeys and plot are from the brief (USER); storage
in the basement, stairs not ladders, a decorative and functional main level are USER decisions (Dec 2026);
the basement depth, stair position and the interior layout are a PROPOSAL (ESTIMATE).
'''


def export_all(out, chunk=None, quiet=True):
    chunk = tuple(chunk) if chunk else None
    wd = with_chunk(chunk)
    chunk = tuple(wd.world()['chunk'])
    w, mine, info, b = build(wd)
    pl = wd.placement()
    wk = wd.world()
    title = 'Farmhouse'
    site = ('MODULE FRAME (standalone plot module; not in ward 1; no world site set): X, Z from the '
            'plot\'s north-west corner, paste at plot corner X, Y 85, plot corner Z'
            if chunk == (0, 0) else f'chunk {chunk[0]}, {chunk[1]}')
    note = (f'{title}: {b.form_name} in style {wd.style.name}, standalone plot, {site}, walking level Y {wk["walk_y"]}, ground layer Y '
            f'{wk["walk_y"] - 1}, door facing {wk["facing"]}.')
    stem = 'farmhouse'
    os.makedirs(out, exist_ok=True)
    res = export(sub(w, mine), os.path.join(out, stem), FORMATS, placement=pl, name=stem,
                 author=AUTHOR, title=title, note=note, quiet=quiet)
    if chunk == (0, 0):
        frame_note(os.path.join(out, f'{stem}_placement.txt'), res['model'].min[1])
    with open(os.path.join(out, 'README.md'), 'w') as f:
        f.write(readme(wd, b, res['model'], info, stem, chunk))
    return res, info, b, wd


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('out', nargs='?', default=os.path.join('out', 'farmhouse_3d'))
    ap.add_argument('--chunk', nargs=2, type=int, metavar=('CX', 'CZ'))
    a = ap.parse_args(argv)
    res, info, b, wd = export_all(a.out, a.chunk)
    m = res['model']
    print(wd.summary())
    print(f'{len(m.states)} blocks, paste corner {m.min}, box {m.min}..{m.max}'
          + (f'; NOT EXPORTED {dict(m.unmapped)}' if m.unmapped else ''))
    return 0


if __name__ == '__main__':
    sys.exit(main())
