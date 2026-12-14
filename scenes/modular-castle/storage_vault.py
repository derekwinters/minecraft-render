"""Storage vault for the modular castle: the old vault's layout, reused 1:1.

The layout (8 isles x 4 bays x up to 4 slots, slot codes, titles, frame
items, stair bays, isle colours and accent stairs) comes from the user's old
layout sheet (SHEET), transcribed in vault_plan.py. The sheet has no block
sizes, so every dimension below is an ESTIMATE unless marked USER/CATALOG.
The stone options live in vault_palettes.py; STORAGE_VAULT.md explains it all.

    python -m blockrender scenes/modular-castle/storage_vault.py

Writes out/storage_vault_<view>.png:
    A_cut, B_cut, C_cut   cutaway (everything above the cornice row removed)
    compare               A / B / C side by side
    plan_sheet            plan with every slot code, plus the slot table
    section_side          side section through isles 3 and 7 (chest stacking, levels, stair)
    section_front         section through the hall, looking at the back-row entrances
    furnace_bank          section through the rooftop forge and its hopper drop
"""
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from vault_plan import ISLES                          # noqa: E402
from vault_palettes import OPTIONS, ACCENT_BLOCKS     # noqa: E402
from furnace_bank import furnace_bank, drop           # noqa: E402
from blockrender import World, render, iso, ortho, L, Style  # noqa: E402
from blockrender.render import BG, INK, font          # noqa: E402
from blockrender.palette import stairs_for            # noqa: E402

# ---------------------------------------------------------------- grid / storey
MOD = 16                 # USER: modules sit on 16x16 plots
PLOTS_X = 2              # ESTIMATE: 2 plots across (x); 4 isles fit (see below)
PLOTS_Z = 3              # ESTIMATE: 3 plots deep (z); 2 rows of 19 + hall + walls don't fit 32
MARGIN = 2               # CATALOG (connections 1): wall inset 2 rows for apron / retaining wall
SLAB = 2                 # USER: every floor is 2 blocks thick
CLEAR = 4                # CATALOG (AGREED): 4 clear rows per storey
STOREY = SLAB + CLEAR    # CATALOG: 6
G = 2                    # scene placement: walking level of the vault floor
WALL = 1                 # ESTIMATE: outer wall thickness (the hill backfills it)

# ---------------------------------------------------------------- slots and isles
SLOT_LEN = 2             # ESTIMATE (brief): one slot = one Bedrock double chest, 2 wide
SLOT_STACK = 2           # ESTIMATE (brief): stacked 2 high -> 2 double chests per slot
SLOTS_PER_WALL = 2       # SHEET: per bay, sec 1+3 on the left wall, 2+4 on the right
BAYS = 4                 # SHEET: 4 bays (sections) per isle
DIVIDER = 1              # ESTIMATE: 1-block frame pilaster between bays
CHEST_D = 1              # chest column depth (a chest is 1 block)
AISLE = 3                # ESTIMATE (brief): 3-wide aisle between the two chest walls
PARTITION = 2            # ESTIMATE: 2-thick wall between neighbouring isles (fills 32 exactly)
HALL = 4                 # ESTIMATE: hall width; what the 3-plot depth leaves (brief: 3-5)
BAND_UP = 2              # ESTIMATE: frame band with the item frames at floor + 2. Over a chest
#                          column the band is RECESSED: it runs in the wall behind the chests
#                          and the cell over the top chest stays air (RULE, Java and Bedrock:
#                          a chest does not open with a solid block on top)
CORNICE_UP = 3           # ESTIMATE: trim course at floor + 3 (the last clear row)
BACK_ROW = [8, 7, 6, 5]  # SHEET: isles left -> right, far side of the hall
FRONT_ROW = [4, 3, 2, 1]  # SHEET: isles left -> right, near side of the hall
DOOR_Z = (23, 24)        # CATALOG (connections 7): door slot at local 7-8 of the middle segment
LANTERN_D = (4, 14)      # ESTIMATE: hanging lanterns over these aisle depths (bay dividers)

# ---------------------------------------------------------------- rooftop forge (furnace bank)
FORGE = True             # ESTIMATE (brief): furnace bank next to the storage; the hall has no
#                          free wall for it, so it stands on the walk-on roof (see the .md)
FORGE_GROUPS = (('blast_furnace', 4, '+'), ('furnace', 4, '+'))  # ESTIMATE (brief): 4 + 4,
#                          one shared output line running +x
FORGE_X = 27             # ESTIMATE: furnace row along the right (hill-side) parapet, x 27;
#                          fuel row behind it at x 28; furnaces face -x (you stand at x <= 26)
FORGE_Z0 = 30            # ESTIMATE: first furnace (blast group) at z 30; the 8 run -z to z 23
COLLECT_Z = 22           # ESTIMATE: hopper drop + collection chest in the hall corner at
#                          x 28, at the mouth of isle 1 (Ores, Copper & Redstone)

# ---------------------------------------------------------------- render
CUT_UP = 1                # cutaway keeps rows up to floor + 1 (the top chest) ...
CUT_PITCH = 42            # ... seen a little steeper than iso, to look into the aisles
CUT_SCALE = 24            # px per block on the cutaways
FORGE_PITCH = 28          # forge close-up: a low view, to see the hopper lines in section ...
FORGE_YAW = 62            # ... turned toward the furnace fronts (-x)
FORGE_SCALE = 56          # px per block on the forge close-up
PLAN_TOP = G + 1          # plan cut just above the top chest
PLAN_SCALE = 60           # px per block on the plan sheet
STYLE = Style(label_size=24, glow=0.35)
SECTION_SCALE = 44        # px per block on the sections
TILE_W = 1500             # compare sheet: px per option tile
COMPARE_SCALE = 30        # px per block for the compare tiles
OUT = 'out/storage_vault'

# ---------------------------------------------------------------- derived (do not edit)
ISLE_W = CHEST_D + AISLE + CHEST_D                         # 5
BAY_LEN = SLOTS_PER_WALL * SLOT_LEN                         # 4
ROW_D = BAYS * BAY_LEN + (BAYS - 1) * DIVIDER               # 19
X0 = 0
X1 = X0 + PLOTS_X * MOD - 1                                 # 31
Z0 = 0
Z1 = Z0 + PLOTS_Z * MOD - 1                                 # 47
WX0, WX1 = X0 + MARGIN, X1 - MARGIN                         # outer walls x
WZ0, WZ1 = Z0 + MARGIN, Z1 - MARGIN                         # outer walls z
IN_X0, IN_X1 = WX0 + WALL, WX1 - WALL                       # interior
FRONT_Z1 = WZ0 + WALL + ROW_D - 1                           # front row: z WZ0+1 .. FRONT_Z1
HALL_Z0, HALL_Z1 = FRONT_Z1 + 1, FRONT_Z1 + HALL
BACK_Z0 = HALL_Z1 + 1
assert IN_X1 - IN_X0 + 1 == 4 * ISLE_W + 3 * PARTITION, 'isles do not fill the width'
assert BACK_Z0 + ROW_D - 1 == WZ1 - WALL, 'rows + hall do not fill the depth'
assert DOOR_Z[0] >= HALL_Z0 and DOOR_Z[1] <= HALL_Z1, 'door slot outside the hall'
ROOF = G + CLEAR          # roof slab rows ROOF, ROOF+1; walk-on surface at G + STOREY
ISLE = {I['n']: I for I in ISLES}


def isle_x(k):
    """x of the left chest column of the k-th isle from the left (0..3)."""
    return IN_X0 + k * (ISLE_W + PARTITION)


def isle_pos(n):
    """(x_left_chest, x_right_chest, row) for isle n."""
    if n in BACK_ROW:
        k, row = BACK_ROW.index(n), 'back'
    else:
        k, row = FRONT_ROW.index(n), 'front'
    x = isle_x(k)
    return x, x + ISLE_W - 1, row


def zd(row, d):
    """z of the cell d blocks in from the hall (d = 0 is at the entrance)."""
    return BACK_Z0 + d if row == 'back' else FRONT_Z1 - d


def bay_d0(b):
    return (b - 1) * (BAY_LEN + DIVIDER)


def slot_cells(n, slot):
    """Chest column x and the SLOT_LEN z cells of a slot, nearest-hall first.
    sec 1/2 sit nearer the entrance, 3/4 further in (SHEET). L = the sheet's
    left column (plan-left, lower x) in both rows: see STORAGE_VAULT.md."""
    xl, xr, row = isle_pos(n)
    b = int(slot['code'].split('.')[1])
    p = 0 if slot['sec'] in (1, 2) else 1
    d0 = bay_d0(b) + p * SLOT_LEN
    x = xl if slot['side'] == 'L' else xr
    return x, [zd(row, d0 + i) for i in range(SLOT_LEN)]


def stair_bays():
    """Bays with 2 slots: the stair takes the missing wall (SHEET roomView)."""
    out = []
    for I in ISLES:
        for bay in I['bays']:
            if len(bay['slots']) == 2:
                has_l = any(s['side'] == 'L' for s in bay['slots'])
                xl, xr, row = isle_pos(I['n'])
                x = xr if has_l else xl
                d0 = bay_d0(bay['n'])
                out.append((f"{I['n']}.{bay['n']}", x, [zd(row, d0 + i) for i in range(BAY_LEN)]))
    return out


# ---------------------------------------------------------------- builder
def ring(w, y, mat):
    """One course of the outer wall."""
    w.fill(WX0, y, WZ0, WX1, y, WZ0, mat)
    w.fill(WX0, y, WZ1, WX1, y, WZ1, mat)
    w.fill(WX0, y, WZ0, WX0, y, WZ1, mat)
    w.fill(WX1, y, WZ0, WX1, y, WZ1, mat)


def build(opt):
    P = OPTIONS[opt]
    w = World()
    info = {'chests': 0, 'frames': 0, 'slots': 0, 'gates': set()}

    # site: earth in the margins, banked up to the roof on the back and right
    # (the hill side), an apron at floor level on the front and left
    for x in range(X0, X1 + 1):
        for z in range(Z0, Z1 + 1):
            inside = WX0 <= x <= WX1 and WZ0 <= z <= WZ1
            if inside:
                continue
            hill = x > WX1 or z > WZ1
            top = ROOF + 1 if hill else G - 1
            w.fill(x, G - SLAB, z, x, top - 1, z, 'dirt')
            w.put(x, top, z, 'grass_block')
    for z in range(DOOR_Z[0], DOOR_Z[1] + 1):           # path to the door
        for x in range(X0, WX0):
            w.put(x, G - 1, z, 'dirt_path')

    # shell: walls G-2 .. roof, a 1-row parapet on top; 2-block floor and roof slabs
    for y in range(G - SLAB, ROOF + 2):
        ring(w, y, P['wall_base'] if y == G else P['wall'])
    ring(w, ROOF + 2, 'stone_brick_wall')
    w.fill(IN_X0, G - 2, WZ0 + 1, IN_X1, G - 2, WZ1 - 1, P['slab'])
    w.fill(IN_X0, G - 1, WZ0 + 1, IN_X1, G - 1, WZ1 - 1, P['floor'])
    w.fill(IN_X0, ROOF, WZ0 + 1, IN_X1, ROOF + 1, WZ1 - 1, P['slab'])

    # hall floor: border rows and a dashed inlay down the middle
    w.fill(IN_X0, G - 1, HALL_Z0, IN_X1, G - 1, HALL_Z0, P['floor_line'])
    w.fill(IN_X0, G - 1, HALL_Z1, IN_X1, G - 1, HALL_Z1, P['floor_line'])
    for x in range(IN_X0 + 1, IN_X1, 4):
        w.fill(x, G - 1, HALL_Z0 + 1, min(x + 1, IN_X1 - 1), G - 1, HALL_Z1 - 1, P['inlay'])

    # partitions between isles (2 thick), full height, frame-coloured jambs at the hall
    for k in range(3):
        px0 = isle_x(k) + ISLE_W
        for row, (z0, z1) in (('front', (WZ0 + 1, FRONT_Z1)), ('back', (BACK_Z0, WZ1 - 1))):
            for y in range(G, ROOF):
                mat = P['wall_base'] if y == G else P['wall']
                w.fill(px0, y, z0, px0 + PARTITION - 1, y, z1, mat)
            jz = zd(row, 0)
            w.fill(px0, G, jz, px0 + PARTITION - 1, ROOF - 1, jz, P['frame'])
            info['gates'] |= {(x, y, jz) for x in range(px0, px0 + PARTITION)
                              for y in range(G, ROOF)}

    # isles
    stairs = stair_bays()
    stair_cells = {(x, z) for _, x, zs in stairs for z in zs}
    for n in BACK_ROW + FRONT_ROW:
        I = ISLE[n]
        xl, xr, row = isle_pos(n)
        acc = ACCENT_BLOCKS[n - 1]
        for x, face in ((xl, '+x'), (xr, '-x')):
            for d in range(ROW_D):
                z = zd(row, d)
                if (x, z) in stair_cells:
                    continue
                divider = d % (BAY_LEN + DIVIDER) == BAY_LEN
                if divider:
                    w.fill(x, G, z, x, G + BAND_UP, z, P['frame'])
                else:
                    # recessed band: frame material in the wall face behind the chests,
                    # air over the top chest so it still opens
                    w.put(x - 1 if x == xl else x + 1, G + BAND_UP, z, P['frame'])
                w.put(x, G + CORNICE_UP, z, P['trim'])
        # bay lines across the aisle
        for d in range(BAY_LEN, ROW_D, BAY_LEN + DIVIDER):
            w.fill(xl + 1, G - 1, zd(row, d), xr - 1, G - 1, zd(row, d), P['floor_line'])
        # accent lintel: the isle's accent stairs, upside down, over the entrance
        into = '+z' if row == 'back' else '-z'
        for x in range(xl + 1, xr):
            w.put(x, G + CORNICE_UP, zd(row, 0), acc, facing=into, half='top')
            info['gates'].add((x, G + CORNICE_UP, zd(row, 0)))
        # slots: chests (double chest x SLOT_STACK) + one item frame on the band
        for bay in I['bays']:
            for s in bay['slots']:
                x, zs = slot_cells(n, s)
                face = '+x' if x == xl else '-x'
                for z in zs:
                    for y in range(G, G + SLOT_STACK):
                        w.put(x, y, z, 'chest', facing=face)
                        info['chests'] += 1
                info['slots'] += 1
                if s['frame'] != '—':        # on the recessed band, over the top chest
                    w.put(x, G + BAND_UP, zs[0], 'item_frame', open=True,
                          facing='-x' if x == xl else '+x')
                    info['frames'] += 1
        # hanging lanterns down the aisle
        for d in LANTERN_D:
            w.put(xl + 2, G + CORNICE_UP, zd(row, d), 'lantern', hanging=True)

    # hall lanterns, one at each isle entrance pair
    for k in range(4):
        x = isle_x(k) + 2
        for z in (HALL_Z0 + 1, HALL_Z1 - 1):
            if (z == HALL_Z0 + 1) == (k % 2 == 0):
                w.put(x, G + CORNICE_UP, z, 'lantern', hanging=True)

    info['stair'] = build_stair(w, P, stairs)
    st = info['stair']
    info['gates'] |= {(x, y, z) for x in range(st['x0'], st['x1'] + 1) for y in range(G, ROOF)
                      for z in range(st['z0'], st['z0'] + 2) if (x, y, z) in w.blocks}

    # entrance: 2-wide door at the left end of the hall, trim surround
    for z in range(DOOR_Z[0] - 1, DOOR_Z[1] + 2):
        w.fill(WX0, G, z, WX0, G + 2, z, P['trim'])
    w.clear(WX0, G, DOOR_Z[0], WX0, G + 1, DOOR_Z[1])
    w.door(WX0, G, DOOR_Z[0], 'dark_oak_door', facing='-x', hinge='right')
    w.door(WX0, G, DOOR_Z[1], 'dark_oak_door', facing='-x', hinge='left')
    for z in (DOOR_Z[0] - 1, DOOR_Z[1] + 1):
        w.put(WX0 - 1, G + 1, z, 'torch', wall='+x')
    # drop-off barrels at the right end of the hall (proposal)
    for z in DOOR_Z:
        w.put(IN_X1, G, z, 'barrel')
        w.put(IN_X1, G + 1, z, 'barrel')
    info['stairs'] = stairs
    if FORGE:
        info['forge'] = build_forge(w)
        info['gates'] |= info['forge']['cells']
    return w, info


def build_forge(w):
    """Rooftop forge: 4 blast furnaces + 4 furnaces on the walk-on roof along the
    hill-side parapet, output line in the top row of the roof slab, then a
    hopper drop through the roof slab into a collection chest in the hall
    corner at isle 1."""
    y = G + STOREY                                     # furnaces stand on the roof surface
    bank = furnace_bank(w, (FORGE_X, y, FORGE_Z0), along='-z', back='+x', groups=FORGE_GROUPS)
    out = bank['outlets'][-1]                          # one past the last furnace, in the slab
    assert out == (FORGE_X, y - 1, COLLECT_Z), out
    assert HALL_Z0 <= COLLECT_Z <= HALL_Z1 and FORGE_X + 1 == IN_X1
    w.put(*out, 'hopper', facing='+x')                 # hand over to the drop column at x 28
    col = [out] + drop(w, (IN_X1, y - 1, COLLECT_Z), G)  # hoppers y-1 .. G+1, pointing down
    w.put(IN_X1, G, COLLECT_Z, 'chest', facing='-x')
    lamps = [(FORGE_X, y, FORGE_Z0 + 1), (FORGE_X, y, COLLECT_Z - 1)]
    for p in lamps:                                    # lanterns at the ends of the bank
        w.put(*p, 'lantern')
    cells = bank['cells'] | set(col) | {(IN_X1, G, COLLECT_Z)} | set(lamps)
    return dict(bank=bank, drop=col, chest=(IN_X1, G, COLLECT_Z), cells=cells,
                hoppers=bank['hoppers'] + len(col), y=y)


def build_stair(w, P, stairs):
    """The two stair bays sit side by side across a partition (2.4 and 3.4,
    SHEET). Together with that partition they make one 4x4 stair well against
    the front wall: a flight along the front wall rising +x, a last step
    turning +z, out through the roof slab onto the walk-on roof (G + STOREY).
    The rest of the well is an open landing reached from both isles."""
    xs = sorted({x for _, x, _ in stairs})
    zs = sorted({z for _, _, zz in stairs for z in zz})
    x0, x1, z0, z1 = xs[0], xs[-1], zs[0], zs[-1]
    assert x1 - x0 == 3 and z1 - z0 == 3, 'stair bays are not side by side'
    w.clear(x0, G, z0, x1, ROOF - 1, z1)                 # open the well (incl. partition)
    path = [(x0 + i, z0) for i in range(4)] + [(x1, z0 + 1)]   # 5 treads
    for x, z in path[2:]:                                # roof opening over the top treads
        w.clear(x, ROOF, z, x, ROOF + 1, z)
    for i, (x, z) in enumerate(path):
        facing = '+x' if i < 4 else '+z'
        for y in range(G, G + i):
            w.put(x, y, z, P['frame'])
        w.put(x, G + i, z, stairs_for(P['frame']), facing=facing)
    # rail round the opening on the roof; the way out is +z from the last tread
    for x, z in [(x0 + 1, z0), (x0 + 2, z0 + 1), (x1 + 1, z0), (x1 + 1, z0 + 1)]:
        if not any((x, z) == p for p in path[2:]):
            w.put(x, ROOF + 2, z, 'stone_brick_wall')
    return dict(x0=x0, x1=x1, z0=z0, z1=z1, path=path)


# ---------------------------------------------------------------- views
def gate_cut(w, info):
    """Cutaway world: everything above the top chest (G + CUT_UP) removed,
    except the isle gateways (frame jambs + accent lintel), so the chest walls
    show and each isle keeps its colour-coded entrance."""
    out = World()
    out.blocks = {p: b for p, b in w.blocks.items()
                  if p[1] <= G + CUT_UP or p in info['gates']}
    return out


def isle_label_point(n, y=None):
    xl, xr, row = isle_pos(n)
    return ((xl + xr + 1) / 2, G + CORNICE_UP + 1 if y is None else y, zd(row, 0) + 0.5)


def cut(opt):
    w, info = build(opt)
    st = info['stair']
    top = G + CUT_UP + 1
    labels = [
        L('Entrance: 2-wide door at the hall end', (WX0 + .5, G + 1, DOOR_Z[1] + .5), 'left'),
        L(f'Central hall, {HALL} wide', (IN_X0 + 10.5, G, HALL_Z0 + 1.5), 'left'),
        L('Isle 8  Travel, Utility & Decor (purple)', isle_label_point(8), 'left'),
        L('Isle 4  Earth, Sand & Plants (sulfur yellow)', isle_label_point(4), 'left'),
        L('Chest walls: double chests, 2 high', (isle_x(0) + 4, top, zd('front', 8) + .5), 'left'),
        L('Stair bays 3.4 + 2.4: stair up to the roof', (st['x0'] + 1.5, G + 2, st['z0'] + .5),
          'left'),
        L('Bay divider', (isle_x(3) + .5, top, zd('back', 9) + .5), 'right'),
        L('Isle 5  Farming & Ocean (prismarine lintel)', isle_label_point(5), 'right'),
        L('Isle 1  Ores, Copper & Redstone (copper lintel)', isle_label_point(1), 'right'),
        L('Drop-off barrels', (IN_X1 + .5, top, DOOR_Z[1] + .5), 'right'),
    ]
    if FORGE:
        fg = info['forge']
        b0, b1 = fg['bank']['groups']
        labels += [
            L('Rooftop forge: 4 blast furnaces + 4 furnaces (roof cut away)',
              (FORGE_X, fg['y'] + 1, FORGE_Z0 - 2), 'right'),
            L('Hopper drop into the collection chest at isle 1',
              (IN_X1 + .5, G + 4.5, COLLECT_Z + .5), 'right'),
        ]
    p = f'{OUT}_{opt}_cut.png'
    cw = gate_cut(w, info)
    render(cw, iso('front-left', pitch=CUT_PITCH), p, labels=labels, style=STYLE,
           scale=CUT_SCALE,
           title=f'Storage vault, option {OPTIONS[opt]["name"]}: cut above the chests '
                 f'(isle gateways kept)',
           note=f'{OPTIONS[opt]["blurb"]}. 2 x 3 plots (32 x 48), 8 isles, '
                f'{info["slots"]} slots, {info["chests"]} chest blocks.')
    return cw, w, info


def forge_closeup():
    """Section through the rooftop forge and the hopper drop (x >= FORGE_X,
    z >= COLLECT_Z): the output line is cut open in the roof slab."""
    w, info = build('A')
    fg = info['forge']
    bk = fg['bank']
    b, f = bk['groups']
    y = fg['y']
    c = lambda p, dx=.5, dy=.5, dz=.5: (p[0] + dx, p[1] + dy, p[2] + dz)   # noqa: E731
    labels = [
        L('Input chest: ores and raw metal (blast furnaces)', c(b['input'], dy=.9), 'left'),
        L('Input line: hoppers pointing along the row', c(b['line'][0], dx=0), 'left'),
        L('Down hoppers: feed each furnace from the top', c(b['down'][0], dx=0), 'left'),
        L('4 blast furnaces (ores -> ingots)', c(bk['at'](1), dx=0), 'left'),
        L('Input chest: sand, cobble, logs, food... (furnaces)', c(f['input'], dy=.9), 'left'),
        L('4 furnaces', c(bk['at'](6), dx=0, dy=.3), 'right'),
        L('Output hoppers in the roof slab, one line to the drop',
          c(b['output'][0], dx=0, dy=.6), 'left'),
        L('Hand-over hopper (points +x)', c(fg['drop'][0], dz=0), 'left'),
        L('Hopper drop through the roof slab and down the hall corner',
          c(fg['drop'][3], dz=0), 'left'),
        L('Collection chest in the hall, at the mouth of isle 1', c(fg['chest'], dx=0, dy=.4),
          'left'),
        L('Fuel chest (coal or charcoal blocks)', c(bk['fuel']['chest'], dy=.9), 'right'),
        L('Fuel line behind the furnaces', c(bk['fuel']['line'][1], dx=1), 'right'),
        L('Side hoppers: fuel into the back of each furnace', c(bk['fuel']['side'][1], dx=1),
          'right'),
        L('Walk-on roof (g+6) on a 2-thick roof slab', (FORGE_X + .5, y, FORGE_Z0 + 3.5), 'right'),
        L('Hall (4 wide), drop-off barrels', (IN_X1 + .5, G + 1.5, DOOR_Z[1] + .5), 'right'),
    ]
    render(w, iso('front-left', yaw=FORGE_YAW, pitch=FORGE_PITCH), f'{OUT}_furnace_bank.png',
           clip={'x': (FORGE_X, None), 'z': (COLLECT_Z, FORGE_Z0 + 4)}, labels=labels,
           style=STYLE, scale=FORGE_SCALE,
           title='Storage vault: rooftop forge, section through the hopper lines',
           note=f'{bk["kinds"]["blast_furnace"]} blast furnaces + {bk["kinds"]["furnace"]} furnaces, '
                f'{fg["hoppers"]} hoppers ({bk["hoppers"]} in the bank, {len(fg["drop"])} in the drop), '
                '2 input chests, 1 fuel chest, 1 collection chest.\n'
                'Section at x 27 (the furnace row) and z 22 (the hall corner). '
                'Everything the 8 furnaces make ends in the one collection chest.')


def compare(worlds):
    """Unlabelled tiles at one fixed scale, so the options compare 1:1."""
    tiles = []
    os.makedirs('out/_tiles', exist_ok=True)
    for cw, opt in worlds:
        p = f'out/_tiles/storage_vault_{opt}.png'
        render(cw, iso('front-left', pitch=CUT_PITCH), p, scale=COMPARE_SCALE, style=STYLE)
        im = Image.open(p).convert('RGB')
        h = round(im.height * TILE_W / im.width)
        tiles.append((im.resize((TILE_W, h), Image.LANCZOS), OPTIONS[opt]))
    gap, m, head, cap = 28, 40, 80, 110
    W = 2 * m + 3 * TILE_W + 2 * gap
    H = 2 * m + head + cap + max(t.height for t, _ in tiles)
    out = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(out)
    d.text((m, m), 'Storage vault: three stone options, same layout', font=font(46), fill=INK)
    for i, (im, o) in enumerate(tiles):
        x = m + i * (TILE_W + gap)
        y = m + head
        d.rounded_rectangle((x - 6, y - 6, x + TILE_W + 6, y + cap + im.height + 6), 14,
                            fill=BG, outline=(200, 196, 188), width=2)
        d.text((x + 14, y + 8), o['name'], font=font(40), fill=INK)
        d.text((x + 14, y + 60), o['blurb'], font=font(26, bold=False), fill=(70, 70, 78))
        out.paste(im, (x, y + cap))
    p = f'{OUT}_compare.png'
    out.save(p)
    print(f'wrote {p}  {W}x{H}')


def _hex(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


def fit_text(d, text, width, sizes=(14, 13, 12, 11)):
    """Word-wrap text to a pixel width, shrinking the font until every word fits."""
    for size in sizes:
        f = font(size, bold=False)
        lines, cur = [], ''
        for word in text.split():
            trial = (cur + ' ' + word).strip()
            if d.textlength(trial, font=f) <= width:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        lines.append(cur)
        lines = [ln for ln in lines if ln]
        if all(d.textlength(ln, font=f) <= width for ln in lines):
            return f, lines
    return f, lines


def plan_overlay(stairs_info):
    f_code, f_isle = font(19), font(19)

    def draw(d, to_px, scale):
        # isle outlines in the isle colour + badges in the hall
        for n in BACK_ROW + FRONT_ROW:
            I = ISLE[n]
            col = _hex(I['color'])
            xl, xr, row = isle_pos(n)
            za, zb = sorted((zd(row, 0), zd(row, ROW_D - 1)))
            a = to_px((xl, PLAN_TOP + 1, zb + 1))
            b = to_px((xr + 1, PLAN_TOP + 1, za))
            d.rectangle([a, b], outline=col + (255,), width=5)
            # badge in the hall row next to the isle
            zc = HALL_Z1 - 0.5 if row == 'back' else HALL_Z0 + 0.5
            cx, cy = to_px(((xl + xr + 1) / 2, PLAN_TOP + 1, zc))
            title = f"{n}  {I['name']}"
            bw = d.textlength(title, font=f_isle) + 20
            bh = 34
            d.rounded_rectangle([cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2], 8,
                                fill=col + (240,), outline=(255, 255, 255, 255), width=2)
            d.text((cx - bw / 2 + 10, cy - bh / 2 + 6), title, font=f_isle,
                   fill=(255, 255, 255, 255))
            # slot codes in the aisle, next to their chests
            for bay in I['bays']:
                for s in bay['slots']:
                    x, zs = slot_cells(n, s)
                    left = x == xl
                    ax0 = x + 1 if left else x - 1.5
                    ax1 = ax0 + 1.5
                    zlo, zhi = min(zs), max(zs) + 1
                    p0 = to_px((ax0, PLAN_TOP + 1, zhi))
                    p1 = to_px((ax1, PLAN_TOP + 1, zlo))
                    x0p, y0p = p0[0] + 3, p0[1] + 3
                    x1p, y1p = p1[0] - 3, p1[1] - 3
                    openy = s['title'] == 'Open'
                    fill = (255, 255, 255, 215) if not openy else (240, 238, 232, 200)
                    d.rounded_rectangle([x0p, y0p, x1p, y1p], 6, fill=fill,
                                        outline=col + (255,), width=2)
                    d.text((x0p + 6, y0p + 4), s['code'], font=f_code, fill=col + (255,)
                           if n != 2 else (40, 40, 46, 255))
                    fn, lines = fit_text(d, s['short'], x1p - x0p - 10)
                    for i, t in enumerate(lines[:3]):
                        d.text((x0p + 6, y0p + 28 + 17 * i), t, font=fn,
                               fill=(30, 30, 34, 255) if not openy else (110, 108, 104, 255))
        # stair well
        st = stairs_info
        a = to_px((st['x0'] + 0.2, PLAN_TOP + 1, st['z1'] + 0.8))
        txt = ['STAIR UP', 'to the roof', '(bays 3.4 + 2.4)']
        for i, t in enumerate(txt):
            d.text((a[0] + 4, a[1] + 4 + 22 * i), t, font=font(18), fill=(255, 255, 255, 255),
                   stroke_width=3, stroke_fill=(30, 30, 34, 255))
    return draw


def table_panel(width):
    """Every slot: code, title and frame item, grouped by isle and bay."""
    f_h, f_b, f_s = font(30), font(23), font(21, bold=False)
    lines = []
    for I in ISLES:
        lines.append(('isle', I))
        for bay in I['bays']:
            lines.append(('bay', I, bay))
            for s in bay['slots']:
                lines.append(('slot', I, s))
            if len(bay['slots']) == 2:
                lines.append(('stair', I, bay))
    row_h = {'isle': 52, 'bay': 33, 'slot': 27, 'stair': 27}
    col_n = 2
    total = sum(row_h[l[0]] for l in lines)
    per_col = total / col_n
    cols, cur, acc = [[]], 0, 0
    for l in lines:
        if acc > per_col and l[0] == 'isle' and len(cols) < col_n:
            cols.append([])
            acc = 0
        cols[-1].append(l)
        acc += row_h[l[0]]
    H = int(max(sum(row_h[l[0]] for l in c) for c in cols)) + 120
    im = Image.new('RGB', (width, H), BG)
    d = ImageDraw.Draw(im)
    d.text((10, 10), 'Slot table (SHEET): code, title, item in the frame', font=font(36), fill=INK)
    d.text((10, 58), 'L = sheet-left wall (sec 1, 3), R = sheet-right wall (sec 2, 4); '
           'sec 1/2 nearer the hall, 3/4 further in.', font=f_s, fill=(70, 70, 78))
    cw = (width - 20) // col_n
    for ci, c in enumerate(cols):
        x, y = 10 + ci * cw, 100
        for l in c:
            if l[0] == 'isle':
                I = l[1]
                col = _hex(I['color'])
                d.rounded_rectangle([x, y + 4, x + cw - 20, y + 44], 6, fill=col)
                d.text((x + 10, y + 8), f"Isle {I['n']}  {I['name']}", font=f_h, fill=(255, 255, 255))
            elif l[0] == 'bay':
                d.text((x + 6, y + 4), f"Bay {l[1]['n']}.{l[2]['n']}  {l[2]['name']}", font=f_b,
                       fill=INK)
            elif l[0] == 'slot':
                s = l[2]
                fr = '' if s['frame'] == '—' else f"  [{s['frame']}]"
                d.text((x + 24, y + 2), f"{s['code']} {s['side']}", font=f_s, fill=_hex(l[1]['color'])
                       if l[1]['n'] != 2 else INK)
                d.text((x + 122, y + 2), f"{s['title']}{fr}", font=f_s, fill=(40, 40, 46))
            else:
                d.text((x + 24, y + 2), f"{l[1]['n']}.{l[2]['n']} stair (in place of 2 slots)",
                       font=f_s, fill=(120, 90, 50))
            y += row_h[l[0]]
    return im


def plan_sheet():
    w, info = build('A')
    st = info['stair']
    labels = [
        L('Entrance (door slot at local 7-8 of the middle plot)', (WX0 + 0.5, PLAN_TOP, DOOR_Z[1] + 0.5),
          'left'),
        L(f'Central hall, {HALL} wide', (IN_X0 + 1.5, PLAN_TOP - 1, HALL_Z0 + 2), 'left'),
        L('Back row: isles 8 7 6 5', (WX0 + 0.5, PLAN_TOP, BACK_Z0 + 12), 'left'),
        L('Front row: isles 4 3 2 1', (WX0 + 0.5, PLAN_TOP, FRONT_Z1 - 12), 'left'),
        L('Stair well: stair bays 3.4 + 2.4 + the partition', (st['x1'] + 0.5, PLAN_TOP,
                                                                st['z0'] + 0.5), 'right'),
        L('Drop-off barrels', (IN_X1 + 0.5, PLAN_TOP, DOOR_Z[0] + 0.5), 'right'),
    ]
    if FORGE:
        labels += [
            L(f'Rooftop forge on the roof above x {FORGE_X}-{FORGE_X + 1}, z {COLLECT_Z + 1}-'
              f'{FORGE_Z0}: 4 blast furnaces + 4 furnaces', (FORGE_X + 1, PLAN_TOP, FORGE_Z0 - 1),
              'right'),
            L('Hopper drop from the forge + collection chest', (IN_X1 + 0.88, PLAN_TOP,
                                                               COLLECT_Z + 0.1), 'right'),
        ]
    labels += [
        L('Bay divider (frame pilaster)', (isle_x(3) + 4.5, PLAN_TOP, zd('back', 4) + 0.5), 'right'),
        L('Front of the castle (downhill)', (X1 - 4, G - 1, Z0 + 0.5), 'right'),
        L('Hill side: earth up to the roof', (X1 - 0.5, ROOF + 1, Z1 - 6), 'right'),
    ]
    p = f'{OUT}_plan.png'
    render(w, ortho('top'), p, clip={'y': (None, PLAN_TOP)}, labels=labels, style=STYLE,
           scale=PLAN_SCALE, overlay=plan_overlay(st),
           title='Storage vault plan (option A), cut above the chests: every slot code',
           note='Front of the castle at the bottom. Back row as on the sheet; front row mirrored about the '
                'hall so every entrance faces the hall (bay 1 next to the hall).\n'
                'Sheet-left (L) slots stay on the plan-left wall in both rows. One slot = 2 double chests '
                '(2 wide x 2 high); air above the top chest, item frame on the recessed band behind it.')
    plan = Image.open(p).convert('RGB')
    table = table_panel(1800)
    gap = 30
    W = plan.width + table.width + gap
    H = max(plan.height, table.height)
    out = Image.new('RGB', (W, H), BG)
    out.paste(plan, (0, 0))
    out.paste(table, (plan.width + gap, (H - table.height) // 2))
    q = f'{OUT}_plan_sheet.png'
    out.save(q)
    os.remove(p)
    print(f'wrote {q}  {W}x{H}')


def sections():
    w, info = build('A')
    st = info['stair']
    xc = isle_x(1) + 3          # through isle 3's / 7's aisle: look at their right chest wall
    fmt = dict(ruler=True, grid=True, style=STYLE, scale=SECTION_SCALE,
               ruler_vfmt=lambda y: f'g{y - G:+d}' if y != G else 'g',
               ruler_vtitle='rows above the vault floor g')
    zf = lambda d: zd('front', d) + 0.5   # noqa: E731
    labels = [
        L('Roof parapet: walk-on roof at g+6 (upper terrace)', (xc + 1, ROOF + 2.5, WZ1 + .5), 'left'),
        L('Roof slab, 2 thick (g+4, g+5)', (xc + 1, ROOF + 1, BACK_Z0 + 8), 'left'),
        L('Cornice / trim (g+3)', (xc + 1, G + 3.5, BACK_Z0 + 6.5), 'left'),
        L('Air over the top chest (g+2); item frame on the recessed band', (xc + 1, G + 2.5,
                                                                          BACK_Z0 + 2.5), 'left'),
        L('Upper double chest (g+1)', (xc + 1, G + 1.5, BACK_Z0 + 2.5), 'left'),
        L('Lower double chest (g)', (xc + 1, G + 0.5, BACK_Z0 + 2.5), 'left'),
        L('Floor slab, 2 thick (g-2, g-1)', (xc + 1, G - 1, BACK_Z0 + 8), 'left'),
        L(f'Hall ({HALL} wide)', (xc + 1, G + 0.5, HALL_Z0 + 2), 'right'),
        L('Bay divider pilaster', (xc + 1, G + 1, zf(4)), 'right'),
        L('Accent lintel over the isle entrance', (xc + 1, G + 3.5, zf(0)), 'right'),
        L('Stair up through the roof slab (bays 3.4 + 2.4)', (st['x0'] + 2.5, G + 2.6, st['z0'] + .5),
          'right'),
        L('Hill backfill', (xc + 1, ROOF, Z1 - 0.5), 'left'),
    ]
    if FORGE:
        labels.append(L('Rooftop forge (behind the cut, at x 27-28): see furnace_bank',
                        (FORGE_X + .5, G + STOREY + 1.5, FORGE_Z0 - 3), 'right'))
    render(w, ortho('left'), f'{OUT}_section_side.png', clip={'x': (xc, None)}, labels=labels,
           title='Side section through isles 3 (front row) and 7 (back row), looking at their '
                 'right-hand chest walls', **fmt)

    zc = HALL_Z1             # cut on the back border row of the hall (behind the hall lanterns)
    labels = []
    for n in BACK_ROW:
        I = ISLE[n]
        xl, xr, _ = isle_pos(n)
        labels.append(L(f"Isle {n}: {I['accent']}", ((xl + xr + 1) / 2, G + 3.5, BACK_Z0),
                        'left' if n in (8, 7, 6) else 'right'))
    labels += [L('Partition, 2 thick (frame-material jamb)', (isle_x(2) + ISLE_W + 1, G + 1.5, BACK_Z0),
                 'right'),
               L('Chest wall seen end-on', (isle_x(0) + .5, G + 1, BACK_Z0), 'left'),
               L('Walk-on roof (g+6)', (IN_X1 - 6, ROOF + 2, BACK_Z0), 'right')]
    if FORGE:
        labels.append(L('Rooftop forge, seen end-on (input chests on top)',
                        (FORGE_X + .5, G + STOREY + 3.5, BACK_Z0), 'right'))
    render(w, ortho('front'), f'{OUT}_section_front.png', clip={'z': (zc, None)}, labels=labels,
           title='Section through the hall, looking at the back-row isle entrances (accent lintels)',
           **fmt)


def main():
    paths = []
    for opt in OPTIONS:
        cw, w, info = cut(opt)
        paths.append((cw, opt))
    print(f"slots {info['slots']}, chest blocks {info['chests']}, item frames {info['frames']}, "
          f"stairs {[s[0] for s in info['stairs']]}")
    compare(paths)
    plan_sheet()
    sections()
    if FORGE:
        forge_closeup()


if __name__ == '__main__':
    main()
