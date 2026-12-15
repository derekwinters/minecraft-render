"""Farmhouse renders from the layered tooling (style + buildings/farmhouse.json + the
standalone plot file wards/farmhouse_plot.json + castlekit parts):

    python -m blockrender scenes/modular-castle/farmhouse_spec.py

    out/farmhouse_iso_door.png            door side (north) and the west gable: door, chimney, roof
    out/farmhouse_iso_farm.png            back and east side: the farm door, back windows, rear wall
    out/farmhouse_elevation_front.png     north elevation with rulers (X from the plot corner, world Y) (basement below grade)
    out/farmhouse_plan_basement.png       basement plan: sorter cells, seed and tool store, compost, feed
    out/farmhouse_plan_ground.png         ground floor plan: kitchen and hearth, table, stair hall
    out/farmhouse_plan_upper.png          upper floor plan: three beds
    out/farmhouse_cutaway_basement.png    basement cutaway (everything above it off)
    out/farmhouse_cutaway.png             ground floor cutaway (walls cut 2 high)
    out/farmhouse_section_stairs.png      section down the stair hall: cellar stair and the upper stair over it
    out/farmhouse_section_sorter.png      basement: the partition from the hall (copper input chests, iron doors)
    out/farmhouse_section_cells.png       basement: the cells' front-wall chests, seen from the hall side
    out/farmhouse_section_hall.png        basement: the hall's back wall (seed and tool store, compost bay)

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
    f1, cap, B = f['f1'], f['cap'], f['basement']
    m = b.m
    bm = m['basement']
    gm = m['ground']
    PI = bm['partition_iz']                       # the basement partition row (cells in front of it)
    SX = m['stairs']['ix']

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
    note = (f'standalone 16 x 16 plot module (not in ward 1; no world site set), X and Z from the plot '
            f'corner, walking level Y {wk["walk_y"]}; {len(mine)} blocks with '
            f'the ground layer; style {wd.style.name}. Storage in the basement, stairs not ladders (USER); '
            f'layout PROPOSAL')
    acc = {t: (t, pt, side) for t, pt, side in info['accents']}

    nm = lambda r: b.roles(r).replace('_', ' ')   # noqa: E731
    walls = (f'{nm("wall")} in a {nm("frame_post")} frame on a {nm("base")} base' if 'frame_post' in b.roles.map
             else f'{nm("wall")} on a {nm("base")} base')

    def lab(key, side=None):
        t, pt, s = acc[key]
        return L(b.roles.text(t), pt, side or s)

    Y = lambda y: y + wd.dy()                     # noqa: E731  world Y of a design y
    WB = wk['walk_y'] + B                         # basement walking level, world Y
    kw = dict(note=note, style=st, compass=rose)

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
                   L(f'Basement under the house, floor Y {WB} (below the ground layer)',
                     P(x0 + 0.5, B + 1.0, z0), 'left'),
                   L('Ground layer: 16 x 16 plot, 2-block gravel lane border',
                     P(0.5, -0.5, 6.0), 'left')],
           title=f'{title}: door side (north) and west gable', scale=ISO_SCALE, **kw)
    # ---- farm side
    render(alone, iso('back-right', yaw=YAW), f'{OUT}/farmhouse_iso_farm.png',
           labels=[lab('Farm door (east wall)', 'left'),
                   L('Loft window in the east gable', P(x1 + 1.0, f['loft'] + 2.0, Z(4) + 1.0), 'left'),
                   L('Back wall: living-room windows on the ground floor',
                     P(X(m['windows']['ground_back'][1]) + 0.5, 2.0, z1 + 1.0), 'right'),
                   L('Upper-floor windows (guest room, keeper\'s room)', P(x0 + 4.5, 8.5, z1 + 1.0), 'right'),
                   L('Chimney (west gable)', P(X(0) + 0.5, cap, Z(1) + 0.5), 'right'),
                   L(f'{nm("roof_stairs").replace(" stairs", "").capitalize()} roof', P((x0 + x1) / 2, f['top'] + 5.0, z1 - 1.0), 'right'),
                   L('Basement walls (deepslate bricks), below grade', P(x1 + 1.0, B + 1.0, z1 - 1.0), 'left')],
           title=f'{title}: east side and rear', scale=ISO_SCALE, **kw)
    # ---- front elevation
    render(alone, ortho('front'), f'{OUT}/farmhouse_elevation_front.png',
           labels=[lab('Front door ({A} surrounds)', 'left'),
                   L('Ground-floor windows: the kitchen run', P(X(1) + 0.5, 2.0, z0), 'left'),
                   L('Upper-floor windows: keeper\'s room and guest room', P(X(2) + 0.5, f1 + 2.0, z0), 'left'),
                   L(f'{nm("band").capitalize()} floor band', P(x0 + 1.0, 5.0, z0), 'left'),
                   L(f'Roof ridge Y {Y(g + f["ridge"] - 1)}', P(x0 + 5.0, f['ridge'] - 0.5, z0), 'right'),
                   L('Chimney stack', P(X(0) + 0.5, cap - 0.5, Z(1) + 0.5), 'right'),
                   L(f'Wall head Y {Y(g + f["top"] + 1)}', P(x1 + 0.5, f['top'] + 0.5, z0), 'right'),
                   L(f'Basement (below grade), floor Y {WB}', P(x1 + 0.5, B + 1.5, z0), 'right')],
           title=f'{title}: north elevation (door side)', scale=ELEV_SCALE, ruler=True,
           ruler_hmap=lambda x: wd.xz(x, 0)[0], ruler_vmap=lambda y: y + wd.dy(),
           ruler_hfmt=lambda v: str(wd.xz(v, 0)[0]) if wd.xz(v, 0)[0] % 5 == 0 else '',
           ruler_htitle='X (from the plot corner; no world site set)', ruler_vtitle='Y (world)', **kw)
    # ---- plans
    st_ = bm['store']
    render(alone, ortho('top'), f'{OUT}/farmhouse_plan_basement.png', clip={'y': (None, g + B + CUT_Y)},
           labels=[L('Cellar stair: up to the ground floor by the farm door', C(SX, 7, B + 1.5), 'right'),
                   L('Foot of the stair (landing)', C(SX, 9, B), 'right'),
                   L('Copper input chest, crops cell (glass over it)', C(cw['copper'], PI, B + 0.5), 'left'),
                   L('Copper input chest, animal cell', C(ca['copper'], PI, B + 0.5), 'right'),
                   L('Iron door and buttons, crops cell', C(cw['door'], PI, B + 0.5), 'left'),
                   L('Iron door and buttons, animal cell', C(ca['door'], PI, B + 0.5), 'right'),
                   L('Copper golem, crops cell', C(*cw['golem'], B + 0.5), 'left'),
                   L('Copper golem, animal cell', C(*ca['golem'], B + 0.5), 'right'),
                   L('Crops: wheat, carrots, potatoes, beets and gourds', C(1.5, 0, B + 0.5), 'left'),
                   L('Seeds: wheat, beetroot, pumpkin and melon', C(0, 2, B + 0.5), 'left'),
                   L('Eggs, feathers, leather, wool', C(7.5, 0, B + 0.5), 'right'),
                   L('Meat (and a spare chest)', C(9, 1.5, B + 0.5), 'right'),
                   L('2-thick wall between the cells', C(4.5, 3, B + 0.5), 'right'),
                   L('Seed chests and barrels (frames label them)', C(1.5, 9, B + 0.5), 'left'),
                   L('Tool chest and tool racks (frames on the wall)', C(4, 9, B + 0.5), 'left'),
                   L('Compost bay: 2 composters into the bone meal chest', C(6, 9, B + 0.5), 'right'),
                   L('Feed store: wheat and bone meal barrels', C(4.5, 7, B + 0.5), 'right'),
                   L('Hay', C(0, 8, B + 0.5), 'left')],
           title=f'{title}: basement plan, all the storage (floor Y {WB}, walls cut 2 high)',
           scale=CUT_SCALE, **kw)
    render(alone, ortho('top'), f'{OUT}/farmhouse_plan_ground.png', clip={'y': (None, g + CUT_Y)},
           labels=[L('Front door', P(X(m['door_ix']) + 0.5, 0.5, z0), 'left'),
                   L('Kitchen run: sink, crafting table, smoker, furnace, counter', C(2, 0), 'left'),
                   L('Hearth: fireplace in the chimney breast, rug, two chairs', C(0, 1), 'left'),
                   L('Dining table with benches', C(3, 5), 'left'),
                   L('Lectern (farm ledger) and bookshelves', C(0, 6.5), 'left'),
                   L('Window seat under the back window', C(4.5, 9), 'left'),
                   L('Entry: boot bench, tool pegs', C(6.5, 0), 'right'),
                   L("Farmer's kit (armour stand)", C(9, 0), 'right'),
                   L('Farm door, east wall', P(x1, 0.5, Z(m['farm_door_iz']) + 0.5), 'right'),
                   L('Down to the basement (cellar stair starts here)', C(SX, 3, -0.5), 'right'),
                   L('Stair hall: the stair up runs over the cellar stair', C(SX, 6, 2.0), 'right'),
                   L('Up to the upper floor (stair starts here)', C(SX, 8, 0.5), 'right'),
                   L('Stair-hall partition', C(SX - 1, 5, 1.0), 'right')],
           title=f'{title}: ground floor plan, living space (walls cut 2 high)', scale=CUT_SCALE, **kw)
    u = m['upper']
    render(alone, ortho('top'), f'{OUT}/farmhouse_plan_upper.png', clip={'y': (None, g + f1 + 3)},
           labels=[L('Keeper\'s bed (red, head against the back wall)', C(1, 8, f1 + 0.5), 'left'),
                   L('Lectern (ledger) and loom', C(2.5, 0, f1 + 0.5), 'left'),
                   L('Bookshelves', C(0, 5, f1 + 0.5), 'left'),
                   L('Door between the keeper\'s room and the guest room', C(5, 2, f1 + 0.5), 'right'),
                   L('Guest beds two and three (blue)', C(6.5, 8, f1 + 0.5), 'right'),
                   L('Top of the stair from the ground floor', C(SX, 3, f1 - 0.5), 'right'),
                   L('Stairwell (rail where the floor stops)', C(SX, 5, f1 - 0.5), 'right'),
                   L('Chimney breast (fireplace below)', C(0, 1.5, f1 + 0.5), 'left')],
           title=f'{title}: upper floor plan, three beds (roof and ceiling off)', scale=CUT_SCALE, **kw)
    # ---- cutaways
    render(alone, iso('front-left', yaw=YAW), f'{OUT}/farmhouse_cutaway_basement.png',
           clip={'y': (None, g + B + 2), 'z': (gz + Z(0), None), 'x': (gx + X(0), None)},
           labels=[L('Copper input chest (crops cell), glass over it', C(cw['copper'], PI, B + 0.5), 'right'),
                   L('Iron door with buttons, crops cell', C(cw['door'], PI, B + 1.0), 'right'),
                   L('Crop chests on the front wall', C(1.5, 0, B + 0.5), 'left'),
                   L('Seed chests on the west wall', C(0, 2, B + 0.5), 'left'),
                   L('Copper golem files each item into its chest', C(*cw['golem'], B + 0.8), 'left'),
                   L('Animal products cell', C(7, 1, B + 0.5), 'right'),
                   L('Cellar stair (polished diorite stairs, as the vault)', C(SX, 6, B + 2.5), 'right'),
                   L('Compost bay and bone meal chest', C(6, 9, B + 1.5), 'right'),
                   L('Seed and tool store: labelled chests, tool racks (back wall)', C(1, 9, B + 2.5), 'left'),
                   L('Feed store: hay and labelled barrels', C(0, 8, B + 1.8), 'left')],
           title=f'{title}: basement cutaway (above Y {WB + 2}, the front and west walls off)', scale=ISO_SCALE + 14, **kw)
    render(alone, iso('front-left', yaw=YAW), f'{OUT}/farmhouse_cutaway.png',
           clip={'y': (g - 1, g + CUT_Y), 'z': (gz + Z(0), None), 'x': (gx + X(0), None)},
           labels=[L('Hearth: fireplace, rug, two chairs', C(1, 1.5, 0.5), 'left'),
                   L('Kitchen run on the front wall', C(2, 0, 0.5), 'left'),
                   L('Dining table, benches, candles and a cake', C(3, 5, 0.6), 'left'),
                   L('Lectern and bookshelves', C(0, 6.5, 0.8), 'left'),
                   L('Window seat', C(4.5, 9, 0.5), 'left'),
                   L('Boot bench and tool pegs by the entry', C(6.5, 0, 0.5), 'right'),
                   L('Stair down to the basement', C(SX, 3.5, -0.3), 'right'),
                   L('Stair up (first steps)', C(SX, 8, 0.5), 'right'),
                   L('Stair-hall partition', C(SX - 1, 6, 1.0), 'right')],
           title=f'{title}: ground floor cutaway (walls cut 2 high, front and west walls off): living space, no storage',
           scale=ISO_SCALE + 14, **kw)
    # ---- section down the stair hall, looking from the west
    ex = X(SX)
    down, up = f['down'], f['up']
    render(alone, ortho('left'), f'{OUT}/farmhouse_section_stairs.png',
           clip={'x': (ex, ex), 'y': (None, g + f1 + 4)},
           labels=[L(f'Cellar stair: 6 steps, Y {WB} to {wk["walk_y"]}', P(down[2][0] + 0.5, down[2][1] + 0.5, down[2][2] + 0.5), 'left'),
                   L('Basement landing (foot of the stair)', C(SX, 9, B + 0.3), 'left'),
                   L('Top of the cellar stair, by the farm door', P(down[-1][0] + 0.5, 0.3, down[-1][2] - 0.5), 'right'),
                   L(f'Stair up: 6 steps to the upper floor, Y {f1 + wk["walk_y"]}', P(up[2][0] + 0.5, up[2][1] + 0.5, up[2][2] + 0.5), 'right'),
                   L('Foot of the stair up (back of the room)', C(SX, 9, 0.3), 'left'),
                   L('Upper landing', P(up[-1][0] + 0.5, f1 + 0.3, up[-1][2] - 0.5), 'right'),
                   L('3 clear rows over every step', P(down[1][0] + 0.5, down[1][1] + 2.5, down[1][2] + 0.5), 'left'),
                   L('Ground floor slab (2 thick)', C(SX, 1, -1.0), 'right'),
                   L('Animal cell chests beside the stair (basement)', C(SX, 1, B + 0.5), 'right')],
           title=f'{title}: section down the stair hall (X {wd.xz(ex, 0)[0]}), seen from the west',
           scale=CUT_SCALE, **kw)
    # ---- basement sections
    pz = Z(PI)
    render(alone, ortho('back'), f'{OUT}/farmhouse_section_sorter.png',
           clip={'y': (g + B - 2, g + B + 3), 'z': (None, pz + 1)},
           labels=[L('Copper input chest, crops cell', C(cw['copper'], PI, B + 0.5), 'right'),
                   L('Glass over the chest, frame over the glass', C(cw['copper'], PI + 1, B + 2.0), 'right'),
                   L('Iron door, crops cell (buttons both sides)', C(cw['door'], PI, B + 1.0), 'right'),
                   L('2-thick wall between the cells', C(4.5, PI, B + 2.0), 'left'),
                   L('Iron door, animal cell', C(ca['door'], PI, B + 1.0), 'left'),
                   L('Copper input chest, animal cell', C(ca['copper'], PI, B + 0.5), 'left'),
                   L('Feed barrels (bone meal) at the partition', C(4.5, 7, B + 0.5), 'left'),
                   L('Stair flight (solid under the steps)', C(SX, 6, B + 2.0), 'left')],
           title=f'{title}: basement, the partition seen from the hall (Z {wd.xz(0, pz)[1]})',
           scale=CUT_SCALE + 14, **kw)
    render(alone, ortho('back'), f'{OUT}/farmhouse_section_cells.png',
           clip={'y': (g + B - 2, g + B + 3), 'z': (None, Z(0))},
           labels=[L('Wheat', C(0, 0, B + 0.5), 'right'), L('Carrots', C(1, 0, B + 0.5), 'right'),
                   L('Potatoes', C(2, 0, B + 0.5), 'right'),
                   L('Beetroots, pumpkins, melons', C(3, 0, B + 0.5), 'right'),
                   L('Eggs', C(6, 0, B + 0.5), 'left'), L('Feathers', C(7, 0, B + 0.5), 'left'),
                   L('Leather', C(8, 0, B + 0.5), 'left'), L('Wool', C(9, 0, B + 0.5), 'left'),
                   L('Item frame over each chest shows its item', C(2, 0, B + 1.5), 'right')],
           title=f'{title}: basement, the cells\' front-wall chests seen from inside',
           scale=CUT_SCALE + 14, **kw)
    hz = Z(9)
    render(alone, ortho('front'), f'{OUT}/farmhouse_section_hall.png',
           clip={'z': (hz, None), 'y': (g + B - 2, g + B + 4)},
           labels=[L('Seed barrel: pumpkin and melon seeds', C(0, 9, B + 0.5), 'left'),
                   L('Seed chests: wheat, beetroot seeds', C(1.5, 9, B + 0.5), 'left'),
                   L('Seed barrel: seed potatoes', C(3, 9, B + 0.5), 'left'),
                   L('Tool chest (shears, buckets)', C(4, 9, B + 0.5), 'left'),
                   L('Tool racks: item frames on the wall', C(1.5, 9, B + 2.5), 'left'),
                   L('Surplus barrel', C(5, 9, B + 3.5), 'right'),
                   L('Hopper into the composter', C(5, 9, B + 2.5), 'right'),
                   L('Composter', C(5, 9, B + 1.5), 'right'),
                   L('Hoppers under both point into the bone meal chest', C(6, 9, B + 0.5), 'right'),
                   L('Foot of the cellar stair', C(SX, 9, B + 0.5), 'right')],
           title=f'{title}: basement hall, back wall (seed and tool store, compost bay)',
           scale=CUT_SCALE + 14, **kw)


if __name__ == '__main__':
    main()
