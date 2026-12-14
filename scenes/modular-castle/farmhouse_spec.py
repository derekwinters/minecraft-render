"""Farmhouse renders from the layered tooling (style + buildings/farmhouse.json + the
standalone plot file wards/farmhouse_plot.json + castlekit parts):

    python -m blockrender scenes/modular-castle/farmhouse_spec.py

    out/farmhouse_iso_door.png         door side (north) and the west gable: door, chimney, roof
    out/farmhouse_iso_farm.png         back and east side: the farm door, loft window, rear wall
    out/farmhouse_elevation_front.png  north elevation with world rulers
    out/farmhouse_plan_ground.png      ground floor plan (upper floors off)
    out/farmhouse_plan_upper.png       upper floor plan (roof and ceiling off)
    out/farmhouse_plan_loft.png        loft plan (roof above the loft floor mostly off)
    out/farmhouse_cutaway.png          ground floor cut low: sorter cells, kitchen, compost bay, seed and tool store
    out/farmhouse_section_sorter.png   section along the partition: copper input chests, iron doors
    out/farmhouse_section_cells.png    section through the back row of target chests
    out/farmhouse_section_hall.png     section along the front wall: kitchen corner, compost columns
    out/farmhouse_section_east.png     section down the east column: ladder, tool chest, meat chests, loft feed barrels

Every dimension comes from the data files (style forms.farmhouse, buildings/farmhouse.json,
wards/farmhouse_plot.json); the constants here only say what to show.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

from blockrender import render, iso, ortho, L, Style   # noqa: E402
import farmhouse_export as A                           # noqa: E402

OUT = 'out'
LABEL_SIZE = 28             # ESTIMATE (view only): label font px
ISO_SCALE = 46              # ESTIMATE (view only): px per block, isometric views
CUT_SCALE = 70              # ESTIMATE (view only): px per block, cutaway / plan / section
ELEV_SCALE = 72             # ESTIMATE (view only): px per block, elevation
YAW = 35                    # ESTIMATE (view only): turn toward the front face
CUT_Y = 1                   # ESTIMATE (view only): the cutaway keeps walls up to g + 1 (2 high)


def main():
    os.makedirs(OUT, exist_ok=True)
    wd = A.with_chunk(None)
    w, mine, info, b = A.build(wd)
    alone = A.sub(w, mine)
    f = info['local']
    g = wd.g
    gx, _, gz, _ = wd.module_box(A.BID)
    wk = wd.world()
    rose = wd.rose()
    st = Style(label_size=LABEL_SIZE, label_gap=14)
    x0, x1, z0, z1 = f['box']
    f1, loft, cap = f['f1'], f['loft'], f['cap']
    m = b.m
    PI = m['partition_iz']                        # the partition row (hall = rows 0..PI-1)

    def P(x, y, z):                               # plot frame (local) -> design frame
        return (gx + x, g + y, gz + z)

    def X(ix):
        return x0 + 1 + ix

    def Z(iz):
        return z0 + 1 + iz

    def C(ix, iz, y=0.5):                         # centre of inside cell, local y above the floor
        return P(X(ix) + 0.5, y, Z(iz) + 0.5)

    cells = {c['id']: c for c in f['cells']}
    cw, ca = cells['crops'], cells['animal']
    title = 'Farmhouse'
    note = (f'{wd.summary()}; standalone plot, chunk {tuple(wk["chunk"])}; {len(mine)} blocks with '
            f'the ground layer; style {wd.style.name}. Proposal: interior layout is ESTIMATE')
    acc = {t: (t, pt, side) for t, pt, side in info['accents']}

    nm = lambda r: b.roles(r).replace('_', ' ')   # noqa: E731
    walls = (f'{nm("wall")} in a {nm("frame_post")} frame on a {nm("base")} base' if 'frame_post' in b.roles.map
             else f'{nm("wall")} on a {nm("base")} base')

    def lab(key, side=None):
        t, pt, s = acc[key]
        return L(b.roles.text(t), pt, side or s)

    Y = lambda y: y + wd.dy()                     # noqa: E731  world Y of a design y

    # ---- door side
    render(alone, iso('front-left', yaw=YAW), f'{OUT}/farmhouse_iso_door.png',
           labels=[lab('Front door ({A} surrounds)', 'left'),
                   lab('Low gable roof, 2-wide ridge', 'right'),
                   lab('Chimney on the west gable', 'right'),
                   lab('Window sills ({B})', 'left'),
                   L(f'Walls: {walls}, to Y {Y(g + f["top"])}',
                     P(x0 + 0.5, 8.0, z0 + 0.5), 'left'),
                   L(f'Floor bands: {nm("band")} between the storeys',
                     P(x0 + 2.0, 5.0, z0), 'left'),
                   L(f'Ridge Y {Y(g + f["ridge"] - 1)}, ground floor Y {wk["walk_y"]}',
                     P(x0 + 6.0, f['ridge'] - 0.5, (z0 + z1) / 2 + 0.5), 'right'),
                   L('Ground layer: 16 x 16 plot, 2-block gravel lane border',
                     P(0.5, -0.5, 6.0), 'left')],
           title=f'{title}: door side (north) and west gable', note=note, scale=ISO_SCALE,
           style=st, compass=rose)
    # ---- farm side
    render(alone, iso('back-right', yaw=YAW), f'{OUT}/farmhouse_iso_farm.png',
           labels=[lab('Farm door (east wall)', 'left'),
                   L('Loft window in the east gable', P(x1 + 1.0, f['loft'] + 2.0, Z(4) + 1.0), 'left'),
                   L('Back wall: no openings behind the golem cells at ground level',
                     P((x0 + x1) / 2 + 0.5, 3.0, z1 + 1.0), 'right'),
                   L('Upper-floor windows (guest room, keeper\'s room)', P(x0 + 4.5, 8.5, z1 + 1.0), 'right'),
                   L('Chimney (west gable)', P(X(0) + 0.5, cap, Z(1) + 0.5), 'right'),
                   L(f'{nm("roof_stairs").replace(" stairs", "").capitalize()} roof', P((x0 + x1) / 2, f['top'] + 5.0, z1 - 1.0), 'right')],
           title=f'{title}: east side and rear', note=note, scale=ISO_SCALE, style=st, compass=rose)
    # ---- front elevation
    render(alone, ortho('front'), f'{OUT}/farmhouse_elevation_front.png',
           labels=[lab('Front door ({A} surrounds)', 'left'),
                   L('Ground-floor windows over the crafting table and furnace',
                     P(X(1) + 0.5, 2.0, z0), 'left'),
                   L('Upper-floor windows: keeper\'s room and guest room', P(X(2) + 0.5, f1 + 2.0, z0), 'left'),
                   L(f'{nm("band").capitalize()} floor band', P(x0 + 1.0, 5.0, z0), 'left'),
                   L(f'Roof ridge Y {Y(g + f["ridge"] - 1)}', P(x0 + 5.0, f['ridge'] - 0.5, z0), 'right'),
                   L('Chimney stack', P(X(0) + 0.5, cap - 0.5, Z(1) + 0.5), 'right'),
                   L(f'Wall head Y {Y(g + f["top"] + 1)}', P(x1 + 0.5, f['top'] + 0.5, z0), 'right')],
           title=f'{title}: north elevation (door side)', note=note, scale=ELEV_SCALE, style=st,
           compass=rose, ruler=True, ruler_hmap=lambda x: wd.xz(x, 0)[0],
           ruler_vmap=lambda y: y + wd.dy(),
           ruler_hfmt=lambda v: str(wd.xz(v, 0)[0]) if wd.xz(v, 0)[0] % 5 == 0 else '',
           ruler_htitle='X (world)', ruler_vtitle='Y (world)')
    # ---- plans
    render(alone, ortho('top'), f'{OUT}/farmhouse_plan_ground.png', clip={'y': (None, g + CUT_Y)},
           labels=[L('Front door', P(X(5) + 0.5, 0.5, z0), 'left'),
                   L('Kitchen corner: cauldron, crafting table, smoker, furnace, barrel',
                     C(2, 0), 'left'),
                   L('Fireplace in the chimney breast', C(0, 1), 'left'),
                   L('Composters (surplus barrels above, cut off here)', C(6, 0), 'right'),
                   L('Bone meal chest (hoppers feed it from both sides)', C(7, 0), 'right'),
                   L('Farm door, east wall', P(x1, 0.5, Z(1) + 0.5), 'right'),
                   L('Ladder to the upper floor and loft', C(9, 2), 'right'),
                   L('Copper input chest, crops cell (glass over it)', C(cw['copper'], PI), 'left'),
                   L('Copper input chest, animal cell', C(ca['copper'], PI), 'right'),
                   L('Iron door and button, crops cell', C(3, PI), 'left'),
                   L('Iron door and button, animal cell', C(6, PI), 'right'),
                   L('Copper golem, crops cell', C(*cw['golem']), 'left'),
                   L('Copper golem, animal cell', C(*ca['golem']), 'right'),
                   L('Crops: wheat, carrots, potatoes, beets and gourds', C(1.5, 9), 'left'),
                   L('Seeds: wheat, beetroot, pumpkin and melon', C(0, 7), 'left'),
                   L('Eggs, feathers, leather, wool', C(7.5, 9), 'right'),
                   L('Meat: red meat, poultry, and a spare', C(9, 7), 'right'),
                   L('2-thick wall between the cells', C(4.5, 6), 'right'),
                   L('Seed chests: wheat seeds, beetroot seeds (frames above)', C(4, 3), 'left'),
                   L('Tool racks: item frames on the wall above the seed chests', C(5, 3, 2.5), 'right'),
                   L('Seed and tool barrels (lids labelled)', C(0, 3), 'left'),
                   L('Tool chest (shears) and rack, east wall', C(9, 0), 'right')],
           title=f'{title}: ground floor plan (walls cut 2 high, upper floors and roof off)', note=note,
           scale=CUT_SCALE, style=st, compass=rose)
    render(alone, ortho('top'), f'{OUT}/farmhouse_plan_upper.png', clip={'y': (None, g + f1 + 3)},
           labels=[L('Keeper\'s bed (red, head against the back wall)', C(1, 8, f1 + 0.5), 'left'),
                   L('Keeper\'s chest beside the bed', C(2, 9, f1 + 0.5), 'left'),
                   L('Lectern (ledger) and loom', C(2.5, 0, f1 + 0.5), 'left'),
                   L('Bookshelves', C(0, 5, f1 + 0.5), 'left'),
                   L('Door between the keeper\'s room and the guest room', C(5, 2, f1 + 0.5), 'right'),
                   L('Guest beds two and three (blue)', C(6, 8, f1 + 0.5), 'right'),
                   L('Chest between the guest beds', C(7, 9, f1 + 0.5), 'right'),
                   L('Ladder shaft (continues to the loft)', C(9, 2, f1 + 0.5), 'right'),
                   L('Chimney breast (fireplace below)', C(0, 1.5, f1 + 0.5), 'left')],
           title=f'{title}: upper floor plan, three beds (roof and ceiling off)', note=note,
           scale=CUT_SCALE, style=st, compass=rose)
    render(alone, ortho('top'), f'{OUT}/farmhouse_plan_loft.png', clip={'y': (None, g + loft + 1)},
           labels=[L('Hay for the animals (up to 2 high, under the roof)', C(2, 5, loft + 0.5), 'left'),
                   L('Hay, 1 high', C(6.5, 3.5, loft + 0.5), 'right'),
                   L('Feed store: barrels of bone meal, wheat, carrots (lid frames)', C(8, 6, loft + 0.5), 'right'),
                   L('Ladder up through the ceiling slab', C(9, 2, loft + 0.5), 'right'),
                   L('Gable window (east)', P(x1, loft + 1.0, Z(4) + 1.0), 'right'),
                   L('Chimney breast', C(0, 1.5, loft + 0.5), 'left')],
           title=f'{title}: loft plan (roof rows above the loft floor mostly off)', note=note,
           scale=CUT_SCALE, style=st, compass=rose)
    # ---- ground floor cutaway: walls cut to g + 1 so every chest shows
    render(alone, iso('front-left', yaw=YAW), f'{OUT}/farmhouse_cutaway.png',
           clip={'y': (None, g + CUT_Y)},
           labels=[L('Copper input chest (crops cell), glass window over it', C(1, PI, 0.5), 'left'),
                   L('Iron door with buttons, crops cell', C(3, PI, 1.0), 'left'),
                   L('Crop chests: wheat, carrots, potatoes, beets and gourds', C(1.5, 9, 0.5), 'left'),
                   L('Seed chests: wheat, beetroot, pumpkin and melon', C(0, 7, 0.5), 'left'),
                   L('Copper golem files the input into the chest that already holds the item',
                     C(*cw['golem'], 0.8), 'left'),
                   L('Copper input chest (animal cell)', C(8, PI, 0.5), 'right'),
                   L('Egg, feather, leather and wool chests', C(7.5, 9, 0.5), 'right'),
                   L('Meat chests and a spare', C(9, 7, 0.5), 'right'),
                   L('Copper golem, animal cell', C(*ca['golem'], 0.8), 'right'),
                   L('Composters (surplus barrels above, cut)', C(6, 0, 1.0), 'right'),
                   L('Bone meal chest', C(7, 0, 0.5), 'right'),
                   L('Kitchen corner (sink, crafting table, smoker, furnace)', C(2, 0, 0.5), 'left'),
                   L('Ladder shaft', C(9, 2, 0.5), 'right'),
                   L('Seed store: chests and barrels, frames label the seeds', C(4.5, 3, 0.5), 'left'),
                   L('Tool chest with shears frame (racks above are cut off)', C(9, 0, 0.5), 'right')],
           title=f'{title}: ground floor cutaway (walls cut 2 high)', note=note, scale=ISO_SCALE + 14,
           style=st, compass=rose)
    # ---- section along the partition (copper chests, glass, iron doors), looking from the hall
    pz = Z(m['partition_iz'])
    render(alone, ortho('front'), f'{OUT}/farmhouse_section_sorter.png',
           clip={'y': (None, g + 3), 'z': (pz - 1, pz)},
           labels=[L('Copper input chest, crops cell', C(1, PI, 0.5), 'left'),
                   L('Glass over the chest, item frame over the glass', C(1, PI, 1.5), 'left'),
                   L('Iron door, crops cell', C(3, PI, 1.0), 'left'),
                   L('2-thick wall between the cells', C(4.5, PI, 1.5), 'right'),
                   L('Iron door, animal cell', C(6, PI, 1.0), 'right'),
                   L('Copper input chest, animal cell', C(8, PI, 0.5), 'right'),
                   L('Partition wall: a copper golem cannot leave', C(9, PI, 2.5), 'right'),
                   L('Seed chests with frames, tool racks above (hall side)', C(4.5, PI, 3.0), 'left')],
           title=f'{title}: section along the partition wall (Z {wd.xz(0, pz)[1]})',
           note=note, scale=CUT_SCALE + 14, style=st, compass=rose, ruler=True,
           ruler_hmap=lambda x: wd.xz(x, 0)[0], ruler_vmap=lambda y: y + wd.dy(),
           ruler_hfmt=lambda v: str(wd.xz(v, 0)[0]) if wd.xz(v, 0)[0] % 2 == 0 else '',
           ruler_htitle='X (world)', ruler_vtitle='Y (world)')
    # ---- section through the back row of target chests
    bz = Z(9)
    render(alone, ortho('front'), f'{OUT}/farmhouse_section_cells.png',
           clip={'y': (None, g + 3), 'z': (bz, bz)},
           labels=[L('Wheat', C(0, 9, 0.5), 'left'),
                   L('Carrots', C(1, 9, 0.5), 'left'),
                   L('Potatoes', C(2, 9, 0.5), 'left'),
                   L('Beetroots, pumpkins, melons', C(3, 9, 0.5), 'left'),
                   L('Eggs', C(6, 9, 0.5), 'right'),
                   L('Feathers', C(7, 9, 0.5), 'right'),
                   L('Leather', C(8, 9, 0.5), 'right'),
                   L('Wool', C(9, 9, 0.5), 'right'),
                   L('Item frame over each chest shows its item', C(2, 9, 1.5), 'left')],
           title=f'{title}: section through the back row of target chests',
           note=note, scale=CUT_SCALE + 14, style=st, compass=rose)
    # ---- section along the front wall row: kitchen corner and compost columns
    hz = Z(0)
    render(alone, ortho('front'), f'{OUT}/farmhouse_section_hall.png',
           clip={'z': (hz, hz), 'y': (None, g + 3)},
           labels=[L('Water cauldron (sink)', C(0, 0, 0.5), 'left'),
                   L('Crafting table', C(1, 0, 0.5), 'left'),
                   L('Smoker', C(2, 0, 0.5), 'left'),
                   L('Furnace', C(3, 0, 0.5), 'left'),
                   L('Barrel', C(4, 0, 0.5), 'left'),
                   L('Surplus barrel', C(6, 0, 3.5), 'right'),
                   L('Hopper, barrel into composter', C(6, 0, 2.5), 'right'),
                   L('Composter', C(6, 0, 1.5), 'right'),
                   L('Hopper under it, points into the chest', C(6, 0, 0.5), 'right'),
                   L('Bone meal chest (both hoppers point into it)', C(7, 0, 0.5), 'right'),
                   L('Second composter column', C(8, 0, 1.5), 'right')],
           title=f'{title}: section along the front row (kitchen corner and compost bay)',
           note=note, scale=CUT_SCALE + 14, style=st, compass=rose)
    # ---- section down the east column, looking from the west
    ex = X(9)
    render(alone, ortho('left'), f'{OUT}/farmhouse_section_east.png',
           clip={'x': (ex, ex)},
           labels=[L('Ladder shaft: ground floor, upper floor, loft', C(9, 2, 4.0), 'left'),
                   L('Meat chests with item frames (east wall)', C(9, 7, 0.5), 'left'),
                   L('Tool chest and seed barrel with frames (east wall)', C(9, 3, 0.5), 'left'),
                   L('Floor slab, 2 thick', C(9, 5, 4.5), 'left'),
                   L('Ceiling slab / loft floor', C(9, 5, f1 + 4.5 + 0.5), 'left'),
                   L('Roof ridge over the loft', P(x1 + 0.5, f['ridge'] - 0.5, (z0 + z1) / 2 + 1.0), 'left')],
           title=f'{title}: section down the east column (X {wd.xz(ex, 0)[0]}), seen from the west',
           note=note, scale=CUT_SCALE - 14, style=st, compass=rose)


if __name__ == '__main__':
    main()
