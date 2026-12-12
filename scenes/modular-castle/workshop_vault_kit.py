"""Workshop over vault: one 16 x 16 plot built into the hill, two storeys.

    lower terrace (g - 6)        upper terrace (g)
          |                            |
          v    +------ slate roof -----+
               | workshop  g .. g+3    |  <- entered from the upper terrace (back door)
               |== slab g-2, g-1 ======|  <- 2-thick floor; the hopper line runs in it
     door ---> | vault  g-6 .. g-3     |  <- banked with earth at the back and sides
    ===========+=======================+

Shared builder for workshop_vaults.py (three variants: portal room over a
nether vault, stonemason over a stone vault, blacksmith over an ore vault).
Notes, dimensions and sources: WORKSHOP_VAULTS.md.

Coordinates: the plot's front-left corner is (0, 0); x 0..15 across the
downhill front, z 0..15 into the hill. Inside the building, (ix, iz) count
from the first interior block: ix 0..9, iz 0..9, x = 3 + ix, z = 3 + iz.

Sources: USER = stated by the user, CATALOG = catalog.md / the connection
rules, ESTIMATE = a proposal of this module.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import kit as K                    # noqa: E402
from blockrender import World      # noqa: E402

# ---------------------------------------------------------------- plot and levels
PLOT = 16                   # USER: plots are 16 x 16
SLAB = K.SLAB               # USER: floors are 2 blocks thick
CLEAR = K.CLEAR             # CATALOG: 4 clear rows per storey
STOREY = K.STOREY           # CATALOG: 6 rows floor to floor; terraces step by whole storeys
INSET = 2                   # CATALOG (connections 1): a face on open, sloping ground is inset 2 rows
BACK_ROWS = 2               # ESTIMATE: plot rows z 14..15 behind the building = upper-terrace path
FOOT = (INSET, PLOT - BACK_ROWS - 1)   # building x 2..13 and z 2..13: 12 x 12 (ESTIMATE)
DOOR_X = (7, 8)             # CATALOG (connections 4): door slots at local 7-8 of a plot edge
WALL_TOP_UP = CLEAR - 1     # workshop walls end at g + 3; roof from g + 4 (ESTIMATE)
ROOF_EAVES = 1              # ESTIMATE: slate eaves 1 out over the front and back walls

# ---------------------------------------------------------------- terrain (scene only, ESTIMATE)
TER_SIDE = 4                # earth shown beyond the plot at the sides
TER_FRONT = 5               # lower terrace shown in front of the plot
TER_BACK = 5                # upper terrace shown behind the plot
TER_DEPTH = 1               # earth below the lower terrace's floor slab (cosmetic)

# ---------------------------------------------------------------- inside (ix, iz), all ESTIMATE
IW = FOOT[1] - FOOT[0] - 1  # 10 interior columns (ix 0..9)
ID = IW                     # 10 interior rows (iz 0..9)
DOOR_IX = (DOOR_X[0] - FOOT[0] - 1, DOOR_X[1] - FOOT[0] - 1)   # = (4, 5)
BANK_IZ = 2                 # furnace bank row; front aisle iz 0..1 works the input barrels
BANK_IX = (6, 7, 8, 9)      # 4 furnaces (stone / blast) at ix 6..9
DROP_IX = 5                 # workshop drop-off copper chest, on the hopper line
CHUTE_IX = 9                # the line ends here and drops into the vault
FUEL_IZ = BANK_IZ + 1       # fuel hoppers into the furnace backs, fuel barrels on them
STAIR_IX = 0                # straight stair up the left wall, climbing toward the back
STAIR_FOOT_IZ = 3           # vault side: door at the foot (keeps the golem downstairs)
STAIR_TREADS = STOREY - 1   # 5 treads (iz 4..8), the 6th rise is the workshop floor (landing iz 9)
PARTITION_IX = 1            # stairwell wall in the vault
BACK_CHEST_IZ = ID - 1      # vault back wall chests (iz 9), ix 2..9: 4 double chests
BACK_CHEST_IX = ((2, 3), (4, 5), (6, 7), (8, 9))
SIDE_CHEST_IZ = (6, 7)      # vault right wall (ix 9): 1 double chest
CHEST_ROWS = 2              # double chests stacked 2 high (brief: fine)
COPPER_AT = (CHUTE_IX, BANK_IZ)   # vault copper chest, right under the chute
GOLEM_AT = (5, 5)
OVERFLOW_AT = ((0, 0), (1, 0))    # vault barrels (manual overflow; golems ignore barrels)

# windows (local x for front/back, local z for the sides), rows floor+1..+2 (CATALOG)
VAULT_WIN_X = (4, 11)
SHOP_WIN_X = (4, 6, 9, 11)
SIDE_WIN_Z = (6, 9)
BACK_WIN_X = (4, 11)

STAIRS_TRIM = K.TRIM_STAIRS


class Frame:
    """Interior frame of the building (ix, iz) -> world (x, z)."""

    def __init__(self, g):
        self.g = g
        self.gl = g - STOREY                    # vault walking level = lower terrace
        self.x0, self.x1 = FOOT
        self.z0, self.z1 = FOOT

    def X(self, ix):
        return self.x0 + 1 + ix

    def Z(self, iz):
        return self.z0 + 1 + iz

    def at(self, ix, y, iz):
        return (self.X(ix), y, self.Z(iz))

    def c(self, ix, y, iz, dy=0.5):
        """Centre of cell (ix, iz) at height y + dy (a label point)."""
        return (self.X(ix) + .5, y + dy, self.Z(iz) + .5)


def P(w, t, ix, y, iz, name, **kw):
    w.put(t.X(ix), y, t.Z(iz), name, **kw)


# ================================================================ terrain
def ground_h(t, x, z):
    """Natural surface (walking level) at column (x, z): the lower terrace in
    front (z <= 1), the upper terrace behind (z >= 14), a steady bank between."""
    if z < FOOT[0]:
        return t.gl
    if z > FOOT[1]:
        return t.g
    f = (z - FOOT[0] + 0.5) / (FOOT[1] - FOOT[0] + 1)
    return t.gl + int(round(STOREY * f))


def terrain(w, t):
    base = t.gl - SLAB - TER_DEPTH
    for x in range(-TER_SIDE, PLOT + TER_SIDE):
        for z in range(-TER_FRONT, PLOT + TER_BACK):
            inside = FOOT[0] <= x <= FOOT[1] and FOOT[0] <= z <= FOOT[1]
            if inside:
                w.fill(x, base, z, x, t.gl - SLAB - 1, z, 'dirt')
                continue
            h = ground_h(t, x, z)
            w.fill(x, base, z, x, h - 2, z, 'dirt')
            w.put(x, h - 1, z, 'grass_block')
    # front apron (the 2 inset rows) and a path down the lower terrace
    for x in range(FOOT[0], FOOT[1] + 1):
        for z in range(0, FOOT[0]):
            w.put(x, t.gl - 1, z, K.BASE)
    for x in DOOR_X:
        for z in range(-TER_FRONT, 0):
            w.put(x, t.gl - 1, z, 'dirt_path')
    # upper terrace: path along the back of the plot and out to the back door
    for x in range(0, PLOT):
        for z in range(FOOT[1] + 1, PLOT):
            w.put(x, t.g - 1, z, 'gravel')
    for x in DOOR_X:
        for z in range(PLOT, PLOT + TER_BACK):
            w.put(x, t.g - 1, z, 'dirt_path')


# ================================================================ shell
def shell(w, t, p):
    """Walls, slabs, doors, windows, accents and the slate roof."""
    a, b = p['a'], p['b']
    x0, x1, z0, z1, g, gl = t.x0, t.x1, t.z0, t.z1, t.g, t.gl
    top = g + WALL_TOP_UP
    # vault floor slab and the footprint under the walls
    w.fill(x0, gl - SLAB, z0, x1, gl - 1, z1, K.BODY)
    w.fill(x0 + 1, gl - 1, z0 + 1, x1 - 1, gl - 1, z1 - 1, 'smooth_stone')
    w.hollow(x0, gl, z0, x1, top, z1, K.BODY)
    w.clear(x0 + 1, gl, z0 + 1, x1 - 1, top, z1 - 1)
    for y in K.slab_rows(gl, 1):                       # the 2-thick workshop floor
        w.fill(x0 + 1, y, z0 + 1, x1 - 1, y, z1 - 1,
               'spruce_planks' if y == g - 1 else K.BODY)
    K.band(w, x0, x1, z0, z1, gl, K.BASE)             # cobble base course (vault ground row)
    # slate gable roof, ridge along x (gables on the side walls); tie beams inside
    # (built before the openings: its eaves row fills the side walls' top row)
    ridge = K.steep_gable(w, x0, x1, z0, z1, top + 1, 'x', K.BODY, eaves=ROOF_EAVES)
    for ix in (2, 7):
        for iz in range(ID):
            P(w, t, ix, top + 1, iz, 'dark_oak_log', axis='z')
    # accent A: floor band on the slab rows (CATALOG connections 2: diorite 2 rows,
    # deepslate brick 1 row = the upper floor row)
    rows = K.slab_rows(gl, 1) if a['full'] == 'polished_diorite' else [g - 1]
    for y in rows:
        K.band(w, x0, x1, z0, z1, y, a['full'])
    # doors: vault ground door (front, lower terrace), workshop door (back, upper terrace)
    for z, y, f in ((z0, gl, '-z'), (z1, g, '+z')):
        for x in DOOR_X:
            w.remove(x, y, z)
            w.remove(x, y + 1, z)
        w.door(DOOR_X[0], y, z, K.DOOR, facing=f, hinge='left')
        w.door(DOOR_X[1], y, z, K.DOOR, facing=f, hinge='right')
        for x in DOOR_X:
            w.put(x, y + 2, z, K.FEATURE)                 # chiseled lintel (CATALOG)
        for x in (DOOR_X[0] - 1, DOOR_X[1] + 1):          # accent A surround: jambs ...
            for yy in range(y, y + 3):
                w.put(x, yy, z, a['full'])
        for x in range(DOOR_X[0] - 1, DOOR_X[1] + 2):     # ... and head
            w.put(x, y + 3, z, a['full'])
        dz = -1 if f == '-z' else 1
        for x in (DOOR_X[0] - 2, DOOR_X[1] + 2):          # torches either side
            w.put(x, y + 2, z + dz, 'torch', wall=('+z' if f == '-z' else '-z'))
    # windows, 2 rows at floor + 1, lintel (accent B) at floor + 3
    wins = [(x, z0, gl, 'x') for x in VAULT_WIN_X] + \
           [(x, z0, g, 'x') for x in SHOP_WIN_X] + \
           [(x, z1, g, 'x') for x in BACK_WIN_X] + \
           [(xx, z, g, 'z') for xx in (x0, x1) for z in SIDE_WIN_Z]
    for x, z, f, ax in wins:
        for yy in (f + K.WIN_UP, f + K.WIN_UP + 1):
            w.put(x, yy, z, K.GLASS, axis=ax)
        w.put(x, f + K.LINTEL_UP, z, b['full'])
    return ridge


# ================================================================ stair
def stair(w, t):
    """Straight stair in the left column: foot door at iz 3 (vault), treads
    iz 4..8, landing iz 9 on the workshop floor. Returns the tread list."""
    gl, g = t.gl, t.g
    ix = STAIR_IX
    iz0 = STAIR_FOOT_IZ + 1
    treads = []
    for j in range(STAIR_TREADS):
        y = gl + j                                   # stair block; walking surface y + 1
        iz = iz0 + j
        for yy in range(gl, y):
            P(w, t, ix, yy, iz, K.BODY)
        P(w, t, ix, y, iz, STAIRS_TRIM, facing='+z')
        for yy in (y + 1, y + 2):                    # 2 clear rows over every tread
            if yy < g:
                w.remove(*t.at(ix, yy, iz))
        treads.append((iz, y + 1))
    # stairwell: partition wall, solid corner under the landing, door at the foot
    for iz in range(STAIR_FOOT_IZ, ID):
        for y in range(gl, g - SLAB):
            P(w, t, PARTITION_IX, y, iz, K.BODY)
    for y in range(gl, g - SLAB):
        P(w, t, ix, y, ID - 1, K.BODY)
    for y in range(gl + 2, g - SLAB):
        P(w, t, ix, y, STAIR_FOOT_IZ, K.BODY)
    w.door(t.X(ix), gl, t.Z(STAIR_FOOT_IZ), K.DOOR, facing='-z', hinge='left')
    # rails round the opening on the workshop floor
    opening = [iz for iz, s in treads if w.get(*t.at(ix, g - 1, iz)) is None
               or w.get(*t.at(ix, g - 1, iz)).name == STAIRS_TRIM]
    for iz in opening:
        P(w, t, ix + 1, g, iz, 'spruce_fence')
    P(w, t, ix, g, min(opening) - 1, 'spruce_fence')
    return dict(treads=treads, opening=opening, landing=(ix, ID - 1))


# ================================================================ storage system (same in all three)
def storage(w, t, chests, furnace='furnace'):
    """Vault: 1 copper chest under the hopper chute, 10 double chests (4 on the
    back wall + 1 on the right wall, 2 high), 1 copper golem, overflow barrels.
    Workshop: the furnace bank and the hopper line that drops into the vault.
    `chests`: 10 material names, in the order of chest_slots()."""
    gl, g = t.gl, t.g
    for slot, name in zip(chest_slots(t), chests):
        for x, y, z, f in slot['blocks']:
            w.put(x, y, z, 'chest', facing=f)
    cx, cz = COPPER_AT
    P(w, t, cx, gl, cz, 'copper_chest', facing='-x')
    for y in range(gl + 1, g - 1):                  # chute: vault ceiling rows + lower slab row
        P(w, t, cx, y, cz, 'hopper', facing='down')
    P(w, t, GOLEM_AT[0], gl, GOLEM_AT[1], 'copper_golem', facing='-z')
    for ix, iz in OVERFLOW_AT:
        for y in (gl, gl + 1):
            P(w, t, ix, y, iz, 'barrel')
    # workshop: hopper line in the top slab row, under the drop-off and the furnaces
    for ix in range(DROP_IX, CHUTE_IX + 1):
        P(w, t, ix, g - 1, BANK_IZ, 'hopper', facing='down' if ix == CHUTE_IX else '+x')
    P(w, t, DROP_IX, g, BANK_IZ, 'copper_chest', facing='-z')
    for ix in BANK_IX:
        P(w, t, ix, g, BANK_IZ, furnace, facing='-z', lit=True)
        P(w, t, ix, g + 1, BANK_IZ, 'hopper', facing='down')     # input: into the top
        P(w, t, ix, g + 2, BANK_IZ, 'barrel')                    # input barrel
        P(w, t, ix, g, FUEL_IZ, 'hopper', facing='-z')           # fuel: into the back
        P(w, t, ix, g + 1, FUEL_IZ, 'barrel')                    # fuel barrel
    # lights
    for ix, iz in ((3, 5), (7, 5)):
        P(w, t, ix, g - SLAB - 1, iz, 'lantern', hanging=True)
    for ix, iz in ((2, 5), (7, 6)):
        P(w, t, ix, g + WALL_TOP_UP, iz, 'lantern', hanging=True)


def chest_slots(t):
    """The 10 double-chest slots: back wall left to right (lower, upper), then
    the right wall (lower, upper). Each: blocks [(x, y, z, facing)], label
    point, short code."""
    out = []
    for n, (a, b) in enumerate(BACK_CHEST_IX):
        for r in range(CHEST_ROWS):
            y = t.gl + r
            out.append(dict(code=f'B{n + 1}{"lu"[r]}',
                            blocks=[(t.X(ix), y, t.Z(BACK_CHEST_IZ), '-z') for ix in (a, b)],
                            at=(t.X(a) + 1.0, y + .5, t.Z(BACK_CHEST_IZ) + .1)))
    for r in range(CHEST_ROWS):
        y = t.gl + r
        out.append(dict(code=f'R1{"lu"[r]}',
                        blocks=[(t.X(CHUTE_IX), y, t.Z(iz), '-x') for iz in SIDE_CHEST_IZ],
                        at=(t.X(CHUTE_IX) + .1, y + .5, t.Z(SIDE_CHEST_IZ[0]) + 1.0)))
    return out


# ================================================================ the three workshops
def portal_room(w, t):
    """Nether portal (4 x 5 obsidian frame, bottom row in the floor slab) in the
    bank row, blackstone threshold strips, netherite smithing corner."""
    g = t.g
    px = (1, 4)                                     # frame columns ix 1 and 4
    for ix in range(px[0], px[1] + 1):
        for y in range(g - 1, g + CLEAR):
            edge = ix in px or y in (g - 1, g + CLEAR - 1)
            P(w, t, ix, y, BANK_IZ, 'obsidian' if edge else 'nether_portal', axis='x')
    for ix in range(px[0], px[1] + 1):              # polished blackstone thresholds
        for iz in (BANK_IZ - 1, BANK_IZ + 1):
            P(w, t, ix, g - 1, iz, 'polished_blackstone_bricks')
    P(w, t, 9, g, 6, 'smithing_table')
    P(w, t, 9, g, 7, 'crafting_table')
    P(w, t, 9, g, 8, 'barrel')
    P(w, t, 9, g + 1, 8, 'barrel')
    P(w, t, 2, g, 8, 'armor_stand', facing='+x')
    for ix in (2, 3):                               # blackstone bench by the back wall
        P(w, t, ix + 4, g, 8, 'polished_blackstone_stairs', facing='+z')
    return dict(portal=t.c(2, g + 1, BANK_IZ, .5), frame=(t.X(1) + .5, g + 2.5, t.Z(BANK_IZ)),
                smith=t.c(9, g, 6, .9), bench=t.c(7, g, 8, .5), stand=t.c(2, g + 1, 8, .3),
                threshold=t.c(3, g - 1, BANK_IZ + 1, 1.0))


def stonemason(w, t):
    """Two stonecutters, a crafting table and stock barrels on the right wall;
    a cutting bench of stone-brick slabs."""
    g = t.g
    P(w, t, 9, g, 5, 'stonecutter', axis='z')
    P(w, t, 9, g, 6, 'crafting_table')
    P(w, t, 9, g, 7, 'stonecutter', axis='z')
    P(w, t, 9, g, 8, 'barrel')
    P(w, t, 9, g + 1, 8, 'barrel')
    for ix in (3, 4):                               # stone bench across the room
        P(w, t, ix, g, 6, K.TRIM_SLAB, half='top')
    P(w, t, 2, g, 8, 'barrel')
    P(w, t, 3, g, 8, 'barrel')
    return dict(cutter=t.c(9, g, 5, .8), cutter2=t.c(9, g, 7, .8), craft=t.c(9, g, 6, 1.0),
                bench=t.c(3, g, 6, 1.0), stock=t.c(2, g, 8, 1.0))


def blacksmith(w, t):
    """Anvil, smithing table, grindstone, crafting table, a quench cauldron
    and an armour stand."""
    g = t.g
    P(w, t, 9, g, 5, 'anvil', axis='z')
    P(w, t, 9, g, 6, 'smithing_table')
    P(w, t, 9, g, 7, 'grindstone', axis='z')
    P(w, t, 9, g, 8, 'crafting_table')
    P(w, t, 3, g, 6, 'cauldron', level=3, fill='water')
    P(w, t, 2, g, 8, 'armor_stand', facing='+x')
    P(w, t, 3, g, 8, 'barrel')
    return dict(anvil=t.c(9, g, 5, .9), smith=t.c(9, g, 6, 1.0), grind=t.c(9, g, 7, .9),
                craft=t.c(9, g, 8, 1.0), quench=t.c(3, g, 6, .9), stand=t.c(2, g + 1, 8, .3))


# ================================================================ variants
VARIANTS = {
    'portal': dict(
        title='Portal room over the nether vault', colourway='dark', furnace='furnace',
        room=portal_room,
        smelt='4 furnaces: ancient debris > netherite scrap, nether gold / quartz ore, '
              'netherrack > nether brick, basalt > smooth basalt',
        chests=['netherrack + nether bricks', 'blackstone family (+ gilded)',
                'basalt + smooth basalt', 'soul sand + soul soil',
                'nether quartz (+ quartz blocks)', 'glowstone (dust + blocks)',
                'magma blocks + magma cream', 'nether wart (+ wart blocks, shroomlight)',
                'crimson + warped stems and planks',
                'ancient debris, netherite scrap / ingots, gold nuggets']),
    'stone': dict(
        title='Stonemason over the stone vault', colourway='light', furnace='furnace',
        room=stonemason,
        smelt='4 furnaces: 2 cobble > stone, 2 stone > smooth stone '
              '(also cobbled deepslate > deepslate, clay > bricks)',
        chests=['cobblestone', 'stone', 'smooth stone', 'deepslate + cobbled deepslate',
                'granite (+ polished)', 'diorite (+ polished)', 'andesite (+ polished)',
                'tuff (+ polished, bricks)', 'calcite', 'bricks (+ clay)']),
    'ore': dict(
        title='Blacksmith over the ore vault', colourway='dark', furnace='blast_furnace',
        room=blacksmith,
        smelt='4 blast furnaces: raw iron / gold / copper > ingots (twice the furnace speed)',
        chests=['raw iron (+ blocks)', 'iron ingots (+ blocks, nuggets)', 'raw gold (+ blocks)',
                'gold ingots (+ blocks, nuggets)', 'raw copper (+ blocks)',
                'copper ingots (+ blocks)', 'coal + charcoal', 'diamonds + emeralds',
                'redstone', 'lapis lazuli']),
}


def build(key, g):
    """Build one variant on its plot. Returns (world, frame, info)."""
    v = VARIANTS[key]
    p = K.PALETTES[v['colourway']]
    w = World()
    t = Frame(g)
    terrain(w, t)
    ridge = shell(w, t, p)
    st = stair(w, t)
    storage(w, t, v['chests'], v['furnace'])
    room = v['room'](w, t)
    K.weather(w)
    return w, t, dict(ridge=ridge, stair=st, room=room, palette=p, variant=v)


# ================================================================ checks
DIRV = {'down': (0, -1, 0), '+x': (1, 0, 0), '-x': (-1, 0, 0), '+z': (0, 0, 1), '-z': (0, 0, -1)}


def _follow(w, start):
    """From a hopper, follow the item path to the first container that is not
    a hopper. Returns (hops, block, pos)."""
    pos, hops = start, 0
    for _ in range(32):
        b = w.get(*pos)
        if b is None or b.name != 'hopper':
            return hops, b, pos
        d = DIRV[b.get('facing', 'down')]
        pos = (pos[0] + d[0], pos[1] + d[1], pos[2] + d[2])
        hops += 1
    return hops, None, pos


def check(w, t, info):
    """Hopper chain, storage counts and stair headroom. Returns (lines, bad)."""
    g, gl = t.g, t.gl
    lines, bad = [], []
    copper = t.at(*(COPPER_AT[0], gl, COPPER_AT[1]))
    sources = [('drop-off', t.at(DROP_IX, g, BANK_IZ))] + \
              [(f'furnace ix {ix}', t.at(ix, g, BANK_IZ)) for ix in BANK_IX]
    for name, s in sources:
        under = (s[0], s[1] - 1, s[2])
        hops, b, pos = _follow(w, under)
        ok = b is not None and b.name == 'copper_chest' and pos == copper
        extra = ''
        if name.startswith('furnace'):
            inp = w.get(s[0], s[1] + 1, s[2])
            top = w.get(s[0], s[1] + 2, s[2])
            fuel = w.get(s[0], s[1], s[2] + 1)
            fuel_top = w.get(s[0], s[1] + 1, s[2] + 1)
            ok_in = inp and inp.name == 'hopper' and inp.get('facing') == 'down' and \
                top and top.name == 'barrel'
            ok_fuel = fuel and fuel.name == 'hopper' and fuel.get('facing') == '-z' and \
                fuel_top and fuel_top.name == 'barrel'
            extra = f', input {"OK" if ok_in else "FAIL"}, fuel {"OK" if ok_fuel else "FAIL"}'
            ok = ok and ok_in and ok_fuel
        lines.append(f'  {name}: {hops} hoppers to the vault copper chest '
                     f'{"OK" if ok else "FAIL"}{extra}')
        if not ok:
            bad.append(name)
    vault = [(p, b) for p, b in w.items()
             if t.x0 < p[0] < t.x1 and t.z0 < p[2] < t.z1 and gl <= p[1] < g - SLAB]
    shop = [(p, b) for p, b in w.items()
            if t.x0 < p[0] < t.x1 and t.z0 < p[2] < t.z1 and g <= p[1]]
    n_chest = sum(1 for _, b in vault if b.name == 'chest')
    n_copper = sum(1 for _, b in vault if b.name == 'copper_chest')
    n_golem = sum(1 for _, b in vault if b.name == 'copper_golem')
    n_shop_chest = sum(1 for _, b in shop if b.name == 'chest')
    ys = [p[1] for p, b in vault if b.name in ('chest', 'copper_chest')]
    xs = [p[0] for p, b in vault if b.name in ('chest', 'copper_chest')]
    zs = [p[2] for p, b in vault if b.name in ('chest', 'copper_chest')]
    span = max(max(xs) - min(xs), max(zs) - min(zs))
    ok = n_chest % 2 == 0 and n_chest // 2 <= 10 and n_copper == 1 and n_golem == 1 and \
        n_shop_chest == 0 and span <= 32 and max(ys) - gl < 8
    lines.append(f'  vault: {n_chest // 2} double chests, {n_copper} copper chest, {n_golem} golem, '
                 f'chest span {span + 1} blocks, rows {min(ys) - gl}..{max(ys) - gl} above the floor; '
                 f'plain chests in the workshop: {n_shop_chest}  {"OK" if ok else "FAIL"}')
    if not ok:
        bad.append('storage')
    hb = []
    for iz, s in info['stair']['treads']:
        for y in (s, s + 1):
            if w.get(*t.at(STAIR_IX, y, iz)) is not None:
                hb.append((iz, y))
    lines.append(f'  stair: treads {info["stair"]["treads"]}, headroom '
                 f'{"OK" if not hb else "BLOCKED " + str(hb)}')
    if hb:
        bad.append('stair')
    return lines, bad
