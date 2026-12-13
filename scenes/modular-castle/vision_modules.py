"""Modular castle vision v9/v10: the one-plot modules (build-specific builders).

Each builder draws one module in its own PLOT-LOCAL frame: x and z 0..15 is
the 16 x 16 plot, 2..13 the 12 x 12 usable area (USER: 2-block border on
every side), the module's front (door) on the -z side. vision.py copies the
blocks into the ward (place_plot). Every size is a PROPOSAL (ESTIMATE)
unless marked USER.

  workshop12   the workshop over vault U (blacksmith, 'ore'), redesigned to a
               12 x 12 building on the whole usable area; its 16 x 16 golem
               vault fills the plot underground; no garden, no well (USER)
  kitchen_house  rooms.kitchen (12 x 8, loft, worker room) as a kit house on
               one plot, with a kitchen yard behind; replaces the short tower
               house (USER)
  stable_paddock  compact 3-stall stable range (12 x 5) along the back edge
               of a two-plot module, the rest one open paddock the stalls open
               onto (USER: "3 or 4 stalls, so there is more open space for the
               horses", "the stables can be relatively small")
  fountain_plot  a separate fountain plot instead of the well (USER)
  open_plot    a staked, empty plot (USER: "leave a few plots open")
"""
import contextlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import kit as K                       # noqa: E402
import rooms as R                     # noqa: E402
import workshop_vault_kit as WV       # noqa: E402
from blockrender import World         # noqa: E402

PLOT = 16                   # USER
BORDER = 2                  # USER
U0, U1 = BORDER, PLOT - 1 - BORDER      # usable area, local 2..13


@contextlib.contextmanager
def patched(mod, **kv):
    """Set module constants for the duration of a build (the workshop-vaults
    kit reads its layout constants at call time)."""
    old = {k: getattr(mod, k) for k in kv}
    for k, v in kv.items():
        setattr(mod, k, v)
    try:
        yield
    finally:
        for k, v in old.items():
            setattr(mod, k, v)


# ================================================================ workshop, 12 x 12
W12 = dict(                 # ESTIMATE (v9): the U workshop on one plot's usable area
    U_BX=(U0, U1), U_BZ=(U0, U1),   # building walls x 2..13, z 2..13 (U: 1..14 x 2..15)
    U_BANK_X=4, U_FUEL_X=3,         # furnace bank 1 further in (the old fuel row is now wall)
    U_BANK_Z=(8, 9, 10, 11),        # 1 forward: the bay-1 deposit barrel takes z 12
    U_LEFT_WIN_Z=(4, 6), U_SIDE_WIN_Z=(5, 10), U_SHOP_WIN_X=(4, 11), U_TIE_X=(5, 10))
W12_DEPOSIT1 = (3, 12)      # ESTIMATE: bay 1's deposit barrel (U: x 2, z 13 = now the wall corner)
W12_STAIR_TURN = 7          # ESTIMATE: the vestibule stair runs along z 14 (under the back
                            # border) at g-3 to x 7, then turns up through z 13 into the room
W12_ANVIL_X = 12            # ESTIMATE: anvil row against the right wall (U: x 13)
W12_STAND = (12, 3)
W12_BARREL = (11, 3)
W12_CAULDRON = (6, 9)


def workshop12(key='ore'):
    """The U workshop (key 'ore': blacksmith over the ore vault; 'stone':
    stonemason over the stone vault) as a 12 x 12 building
    at local 2..13 over the 16 x 16 golem vault (golem_house's cellar via
    workshop_vault_kit, unchanged). Changes from U: walls 1 in on every side,
    furnace bank at x 4 (fuel x 3), z 8..11, its output line run on to the
    bay-1 hopper column; bay 1's deposit barrel at (3, 12); the vestibule
    stair (z 14, under the back border) no longer comes up in the border:
    it runs along z 14 at g-3 to x 7 and turns up through z 13 under the
    back wall into the room at (7, 11). Returns (world, info) at WV.U_G."""
    v = WV.VARIANTS[key]
    p = K.PALETTES[v['colourway']]
    n = WV.ISLE_OF[key]
    g = WV.U_G
    w = World()
    with patched(WV, **W12):
        vault = WV.u_cellar(w, n, v['button'], WV.U_INNER)
        c1 = next(cl for cl in vault['cells'] if cl['bay'] == 1)
        top = c1['col'][0]                                  # (2, g-1, 13)
        dx, dz = W12_DEPOSIT1
        c1['deposit'] = (dx, g, dz)
        c1['deposit_frame'] = (dx, g + 1, dz)
        col_top = w.get(*top)
        ridge = WV.u_shell(w, g, p, key, vault['P'])         # walls over the old barrel
        w.put(*top, col_top.name, **col_top.props)           # the column top under the
                                                             # wall corner stays a hopper
        chain = WV.u_chain(w, g, v['furnace'], vault, key)
        WV.u_lights(w, g)
    # the bank's output line runs on: x 4, z 12 (+z) -> z 13 (-x) -> hand-over (3, 13)
    bx = W12['U_BANK_X']
    w.put(bx, g - 1, W12['U_BANK_Z'][-1] + 1, 'hopper', facing='+z')
    w.put(bx, g - 1, top[2], 'hopper', facing='-x')
    # bay 1's deposit barrel inside the room, on a hopper into the hand-over
    w.put(dx, g - 1, dz, 'hopper', facing='+z')
    w.put(dx, g, dz, 'barrel')
    w.put(dx, g + 1, dz, 'item_frame', wall='-y')
    stair = _w12_stair(w, g, vault)
    if key not in ROOMS12:
        raise ValueError(f'no 12 x 12 fit-out for workshop {key!r}; have {sorted(ROOMS12)}')
    room = ROOMS12[key](w, g, ridge)
    K.weather(w)
    return w, dict(key=key, kind='U12', g=g, vault_y=g - WV.STOREY, ridge=ridge, vault=vault,
                   stair=stair, chain=chain, room=room, palette=p, variant=v, isle=n,
                   box=(U0, U1, U0, U1), door=(8.0, g + 1, U0))


def _w12_stair(w, g, vault):
    """Re-route the cellar's vestibule stair (golem_house: treads x 2..6 along
    z 14 from g-5 up to a landing at (7, 14) at g, i.e. in the back border).
    Kept: the treads at x 2..4 (walking g-5..g-3). Then a corridor at g-3
    along z 14 to x 7 (head g-2, the border's ground above stays whole),
    a tread at (7, 13) (walking g-2, under the back wall) and one at (7, 12)
    in the floor slab (walking g-1), landing (7, 11) at g in the room."""
    t = W12_STAIR_TURN
    v = 14
    body = 'deepslate_tiles'
    for x in range(2, t + 1):                    # close the old opening in the border
        w.put(x, g - 1, v, 'stone_bricks')
    for x in (2, 3):
        for y in range(g + {2: -3, 3: -2}[x], g - 1):
            w.put(x, y, v, 'stone_bricks')
    for x in range(5, t + 1):                    # corridor at g-3 (floor g-4)
        w.fill(x, g - 6, v, x, g - 4, v, body)
        w.clear(x, g - 3, v, x, g - 2, v)
    w.remove(4, g - 3, v)
    w.remove(4, g - 2, v)
    for x in range(2, t):                        # seal the vestibule from the room above
        for y in (g - 4, g - 3):                 # its inner wall (z 13), where open
            b = w.get(x, y, 13)
            if b is None:
                w.put(x, y, 13, body)
    w.put(t, g - 3, 13, K.TRIM_STAIRS, facing='-z')
    w.clear(t, g - 2, 13, t, g - 1, 13)
    w.put(t, g - 2, 12, K.TRIM_STAIRS, facing='-z')
    w.clear(t, g - 1, 12, t, g, 12)
    rail = []
    for x in (t - 1, t + 1):                     # rail either side of the opening
        w.put(x, g, 12, 'spruce_fence')
        rail.append((x, g, 12))
    treads = [(2, g - 6, v), (3, g - 5, v), (4, g - 4, v)] + \
        [(x, g - 4, v) for x in range(5, t + 1)] + [(t, g - 3, 13), (t, g - 2, 12)]
    opening = [(x, v) for x in range(4, t + 1)] + [(t, 13), (t, 12)]
    return dict(treads=treads, landing=(t, g, 11), rail=rail, opening=opening)


def _blacksmith12(w, g, ridge):
    """workshop_vault_kit.blacksmith for the 12 x 12 room: anvil, smithing
    table, grindstone, crafting table along the right wall (x 12), quench
    cauldron, armour stand, barrel; smoke hood over the blast furnaces and
    the 2 x 2 chimney stack through the roof."""
    rx, zs = W12_ANVIL_X, (8, 9, 10, 11)
    bank_x, fuel_x, bank_z = W12['U_BANK_X'], W12['U_FUEL_X'], W12['U_BANK_Z']
    w.put(rx, g, zs[0], 'anvil', axis='z')
    w.put(rx, g, zs[1], 'smithing_table')
    w.put(rx, g, zs[2], 'grindstone', axis='z')
    w.put(rx, g, zs[3], 'crafting_table')
    w.put(W12_CAULDRON[0], g, W12_CAULDRON[1], 'cauldron', level=3, fill='water')
    w.put(W12_STAND[0], g, W12_STAND[1], 'armor_stand', facing='-x')
    w.put(W12_BARREL[0], g, W12_BARREL[1], 'barrel')
    hy = g + WV.WALL_UP
    hood = [(bank_x + 1, z) for z in bank_z]
    for x, z in hood:
        w.put(x, hy, z, WV.STAIRS_TRIM, facing='-x', half='top')
    for x in (fuel_x, bank_x):
        for z in bank_z:
            w.put(x, hy, z, K.BASE)
    stack = [(x, z) for x in (fuel_x, bank_x) for z in bank_z[1:3]]
    for x, z in stack:
        for y in range(hy + 1, ridge + WV.CHIMNEY + 1):
            w.put(x, y, z, K.BASE)
        w.put(x, ridge + WV.CHIMNEY + 1, z, K.TRIM_WALL)
    return dict(anvil=(rx + .5, g + .9, zs[0] + .5), craft=(rx + .5, g + 1, zs[3] + .5),
                quench=(W12_CAULDRON[0] + .5, g + .9, W12_CAULDRON[1] + .5),
                hood=(hood[1][0] + .5, hy + .5, hood[1][1] + .5),
                chimney=(fuel_x + 1.0, ridge + WV.CHIMNEY, bank_z[1] + 1.0),
                bank=(bank_x + .5, g + 1, bank_z[1] + .5))


W12_MASON_X = 12            # ESTIMATE: stonecutter row against the right wall (U: x 13)
W12_MASON_BENCH = [(8, 8), (9, 8)]      # ESTIMATE: as U, a 2-long work bench (top slabs)
W12_MASON_STOCK = [(11, 3), (12, 3)]    # ESTIMATE: stock barrels by the door (U: x 12-13, z 14,
                                        # now outside the back wall)


def _stonemason12(w, g, ridge):
    """workshop_vault_kit.stonemason for the 12 x 12 room: stonecutter,
    crafting table, stonecutter and a 2-high stock barrel along the right
    wall (x 12), a work bench and stock barrels by the door. The U layout's
    stone-yard lean-to stood on the front apron, which is the lane in the
    ward (put_module trims it), so it is left out."""
    rx, zs = W12_MASON_X, (8, 9, 10, 11)
    cells = [(rx, g, z) for z in zs] + [(rx, g + 1, zs[3])] + \
        [(x, g, z) for x, z in W12_MASON_BENCH + W12_MASON_STOCK]
    taken = [c for c in cells if w.get(*c) is not None]
    assert not taken, f'stonemason fit-out over existing blocks {taken}'
    w.put(rx, g, zs[0], 'stonecutter', axis='z')
    w.put(rx, g, zs[1], 'crafting_table')
    w.put(rx, g, zs[2], 'stonecutter', axis='z')
    w.put(rx, g, zs[3], 'barrel')
    w.put(rx, g + 1, zs[3], 'barrel')
    for x, z in W12_MASON_BENCH:
        w.put(x, g, z, K.TRIM_SLAB, half='top')
    for x, z in W12_MASON_STOCK:
        w.put(x, g, z, 'barrel')
    b, s = W12_MASON_BENCH[0], W12_MASON_STOCK[0]
    return dict(cutter=(rx + .5, g + .8, zs[0] + .5), craft=(rx + .5, g + 1, zs[1] + .5),
                cutter2=(rx + .5, g + .8, zs[2] + .5), stock_r=(rx + .5, g + 2, zs[3] + .5),
                bench=(b[0] + 1, g + 1, b[1] + .5), stock=(s[0] + 1, g + 1, s[1] + .5),
                stonecutters=2)


ROOMS12 = {'ore': _blacksmith12, 'stone': _stonemason12}


def check_workshop12(w, info):
    """workshop_vault_kit.check_u on the 12 x 12 layout (chains, room,
    isolation, stair headroom, sealed vault, ceiling openings) plus: every
    block above the floor inside local 2..13. Returns (lines, bad)."""
    with patched(WV, **W12):
        lines, bad = WV.check_u(w, info)
    g = info['g']
    out = [p for p in w.blocks if p[1] >= g and not (U0 - 1 <= p[0] <= U1 + 1 and
                                                     U0 - 1 <= p[2] <= U1 + 1)]
    lines.append(f'  building inside the usable area (eaves 1 past it): '
                 f'{"OK" if not out else "FAIL " + str(out[:4])}')
    if out:
        bad.append('footprint')
    return lines, bad


# ================================================================ kitchen house
KITCHEN_CW = 'dark'         # ESTIMATE: kitchen-house colourway (beside the light tall tower)
KITCHEN_YARD = dict(        # ESTIMATE: the yard behind (local z 11..13, the kitchen is z 2..9)
    herbs=[(x, z) for x in range(3, 7) for z in (12, 13)],
    logs=[(10, 13), (11, 13), (12, 13), (12, 12)],
    block=(10, 11), barrels=[(13, 13), (13, 12)], compost=(13, 11), cauldron=(9, 13))


def kitchen_house(cw=KITCHEN_CW):
    """rooms.kitchen (function-rooms thread: 12 x 8, one storey + loft with
    the worker room, smoker bank, hearth under the big chimney on the +x
    gable) on its plot at local x 2..13, z 2..9, door -z. Its own garden
    (local z 11..15, partly in the border) is left out; a kitchen yard
    takes local z 10..13 instead (herb beds, woodpile, chopping block,
    barrels, composter, rain cauldron). Kitchen-house accents (a style of
    its own): A on the door surround and the chimney cap, B on the window
    sills. Returns (world, info) at g 0."""
    p = K.PALETTES[cw]
    a, b = p['a'], p['b']
    src = World()
    t, items, info = R.kitchen(src, 0, 0, 0)
    w = World()
    for pos, blk in src.items():
        if pos[2] > t.z1:                     # its garden and the path to it
            continue
        w.put(*pos, blk.name, **blk.props)
    g = 0
    dx = t.X(R.KITCHEN_DOOR)
    for z, f in ((t.z0, '-z'), (t.z1, '+z')):           # door surrounds (A)
        for x in (dx - 1, dx + 1):
            for y in (g, g + 1, g + 2):
                w.put(x, y, z, a['full'])
        w.put(dx, g + 2, z, a['full'])
    wins = []
    for (x, y, z), blk in list(w.items()):               # window sills (B)
        if blk.name == K.GLASS and y == g + 1 and (x in (t.x0, t.x1) or z in (t.z0, t.z1)):
            w.put(x, g, z, b['full'])
            wins.append((x, z))
    ys = [y for (x, y, z), blk in w.items() if blk.name == K.TRIM_SLAB and x == t.x1]
    cap = max(ys)
    for (x, y, z), blk in list(w.items()):               # chimney cap (A)
        if y == cap and blk.name == K.TRIM_SLAB:
            w.put(x, y, z, a['slab'])
            w.put(x, y - 1, z, a['full'])
    yd = KITCHEN_YARD
    for x, z in yd['herbs']:
        w.put(x, g - 1, z, 'farmland')
        w.put(x, g, z, 'carrots' if x % 2 else 'beetroots')
    for x in range(2, 8):                                # low hurdle round the herb beds,
        if x != 4:                                       # gap at x 4
            w.put(x, g, 11, 'oak_fence')
    for x in (2, 7):
        for z in (12, 13):
            w.put(x, g, z, 'oak_fence')
    for x, z in yd['logs']:
        w.put(x, g, z, 'log_pile')
    w.put(*yd['block'][:1], g, yd['block'][1], 'chopping_block')
    for x, z in yd['barrels']:
        w.put(x, g, z, 'barrel')
    w.put(*yd['compost'][:1], g, yd['compost'][1], 'composter', level=3, fill='compost')
    w.put(yd['cauldron'][0], g, yd['cauldron'][1], 'cauldron', level=3, fill='water')
    w.put(dx, g - 1, t.z1 + 1, 'dirt_path')                # back-door path to the yard
    w.put(dx, g - 1, t.z1 + 2, 'dirt_path')
    K.weather(w)
    ridge = max(y for (x, y, z) in w.blocks)
    return w, dict(info, frame=t, items=items, g=g, ridge=ridge, palette=p, cw=cw,
                   box=(t.x0, t.x1, t.z0, t.z1), door=(dx + 0.5, g + 1, t.z0),
                   back_door=(dx + 0.5, g + 1, t.z1 + 1), windows=wins,
                   chimney=(t.x1 + 0.5, cap, t.Z(2) + 1.0),
                   yard=dict(herbs=(4.5, g + 0.5, 12.5), logs=(11.5, g + 0.5, 13.5)))


# ================================================================ stable + paddock
# The module is two plots in a column: local z 0..15 = the front plot, z 16..31 =
# the back plot; one module, so the borders between them (z 14..17) are usable:
# usable x 2..13, z 2..29 (12 x 28). v10 (USER: "for the stable I want more open
# space. the stables can be relatively small."): a compact stable range along the
# back edge, the rest one open paddock that the stalls open straight onto.
ST_X0, ST_X1 = U0, U1       # ESTIMATE: range 12 long (x 2..13), the module's full width
ST_Z0, ST_Z1 = 25, 29       # ESTIMATE: 5 deep (front post row z 25, back wall z 29 on the
                            # back plot's last usable row); world z 49..53
ST_W = ST_X1 - ST_X0 + 1    # 12
ST_D = ST_Z1 - ST_Z0 + 1    # 5
ST_STALLS = 3               # USER: "3 or 4 stalls", "relatively small" -> 3
ST_STALL_X = ((5, 6), (8, 9), (11, 12))   # ESTIMATE: stalls 2 wide x 3 deep clear (z 26..28),
                                          # the Minecraft horse stall (a horse is 1.4 wide)
ST_DIVIDERS = (7, 10)       # spruce fence dividers between the stalls
ST_TACK_X = 3               # tack bay 1 x 3 at the west end, ladder to the loft inside the door
ST_PARTITION_X = 4          # plank partition between the tack bay and stall 1
ST_LOFT_Y = 3               # loft floor blocks at g+3: 3 clear in the stalls (horse 1.6 tall)
ST_EAVE_Z = ST_Z0 - 1       # front eave 1 out over the stall gates (inside the usable area)
PADDOCK = dict(             # ESTIMATE, module-local
    z0=4,                   # front fence row; z 2..3 stay clear: the path from the corner
                            # tower's ground door to the lane runs there
    z1=ST_Z0 - 1,           # open right up to the stall gates
    gate_z=(9, 10),         # 2-wide gate in the west fence, onto the lane
    trough=[(13, 14), (13, 15), (13, 16)],      # cauldron trough against the curtain side
    rack=(5, 7, 5),         # hay rack x0..x1 at z 5 (on the front fence), posts at x0-1, x1+1
    trees=[(6, 17, 3), (10, 9, 5)],             # (x, z, seed) oaks for shade
    horses=[(4, 13, '+z'), (9, 21, '-x'), (11, 15, '+x')],
    stall_horses=(0, 2),    # stalls with a horse in
    worn=11)                # coarse dirt every n-th cell (grazed ground)


def stable_paddock():
    """Compact stable range (12 x 5, 3 stalls) along the back edge of a two-plot
    module + one open fenced paddock (12 x 21 inside the fence line) in front
    of it. The range: stone-brick end walls and back wall on a cobblestone base
    course, an open timber front (spruce log posts and lintel) where each stall
    opens onto the paddock through two fence gates (the half-doors), a low slate
    gable along x with the front eave over the gates, a hay loft over the stalls
    (floor at g+3) with a hay door in the west gable onto the lane. Inside: 3
    stalls 2 x 3 clear (fence dividers, hay bale + water cauldron at the back),
    a 1-wide tack bay at the west end (door, ladder to the loft, armour stand,
    chest). The paddock: fence on the front and west (the curtain closes the
    east), 2-wide gate onto the lane, cauldron trough, covered hay rack, two
    shade oaks. Free-standing: nothing is joined to the curtain. Returns
    (world, info) at g 0."""
    import farm_kit as F
    w = World()
    g = 0
    x0, x1, z0, z1 = ST_X0, ST_X1, ST_Z0, ST_Z1
    loft = g + ST_LOFT_Y
    # ---- shell: end walls + back wall (stone brick, cobble base course) up to g+4
    for x in range(x0, x1 + 1):
        w.put(x, g, z1, K.BASE)
        w.fill(x, g + 1, z1, x, g + 4, z1, K.BODY)
    for x in (x0, x1):
        for z in range(z0, z1):
            w.put(x, g, z, K.BASE)
            w.fill(x, g + 1, z, x, g + 4, z, K.BODY)
    w.fill(x0 + 1, g - 1, z0, x1 - 1, g - 1, z1 - 1, 'smooth_stone')
    for sx0, sx1 in ST_STALL_X:                           # stall floors: bedding
        w.fill(sx0, g - 1, z0 + 1, sx1, g - 1, z1 - 1, 'coarse_dirt')
    # ---- open timber front (z0): posts, gates, lintel, plank loft front
    for x in (ST_PARTITION_X,) + ST_DIVIDERS:
        w.fill(x, g, z0, x, g + 2, z0, 'spruce_log')
    for sx0, sx1 in ST_STALL_X:
        for x in (sx0, sx1):
            w.put(x, g, z0, 'spruce_fence_gate', facing='-z')
    w.door(ST_TACK_X, g, z0, K.DOOR, facing='-z', hinge='left')
    w.fill(x0 + 1, g + 2, z0, x1 - 1, g + 2, z0, 'spruce_log', axis='x')
    for x in (ST_PARTITION_X,) + ST_DIVIDERS:
        w.put(x, g + 2, z0, 'spruce_log')
    w.fill(x0 + 1, g + 3, z0, x1 - 1, g + 4, z0, 'spruce_planks')
    for x in (ST_PARTITION_X,) + ST_DIVIDERS:
        w.fill(x, g + 3, z0, x, g + 4, z0, 'spruce_log')
    # ---- inside
    w.fill(ST_PARTITION_X, g, z0 + 1, ST_PARTITION_X, g + 2, z1 - 1, 'spruce_planks')
    for x in ST_DIVIDERS:
        for z in range(z0 + 1, z1):
            w.put(x, g, z, 'spruce_fence')
    stalls = []
    for k, (sx0, sx1) in enumerate(ST_STALL_X):
        w.put(sx0, g, z1 - 1, 'hay_block')
        w.put(sx1, g, z1 - 1, 'cauldron', level=3, fill='water')
        w.put(sx0, g + 1, z1, K.GLASS, axis='x')         # small window per stall
        w.put(sx1, g + 2, z0 + 1, 'lantern', hanging=True)
        stalls.append((sx0, sx1))
    for k in PADDOCK['stall_horses']:
        w.put(ST_STALL_X[k][0], g, z0 + 1, 'horse', facing='-z')
    tx = ST_TACK_X                                        # tack bay
    for y in range(g, loft + 1):
        w.put(tx, y, z0 + 1, 'ladder', wall='-x')
    w.put(tx, g, z0 + 2, 'armor_stand', facing='-z')
    w.put(tx, g, z1 - 1, 'chest', facing='-z')
    w.put(tx, g + 1, z1 - 1, 'barrel')
    w.put(tx, g + 2, z0 + 2, 'lantern', hanging=True)
    # ---- loft (floor at g+3, ladder hole at the tack bay), hay stacked at the back
    for x in range(x0 + 1, x1):
        for z in range(z0 + 1, z1):
            if (x, z) != (tx, z0 + 1):
                w.put(x, loft, z, 'spruce_planks')
    for x in range(x0 + 2, x1):
        w.put(x, loft + 1, z1 - 1, 'hay_block')
        if x % 3 == 0:
            w.put(x, loft + 2, z1 - 1, 'hay_block')
        if x % 4 == 1:
            w.put(x, loft + 1, z1 - 2, 'hay_block')
    # ---- roof: low slate gable along x, ridge at z 27; front eave over the gates,
    #      back eave flush with the back wall (nothing over the lane)
    rows = [(ST_EAVE_Z, g + 4, '+z'), (z0, g + 5, '+z'), (z0 + 1, g + 6, '+z'),
            (z0 + 2, g + 7, None), (z0 + 3, g + 6, '-z'), (z1, g + 5, '-z')]
    for z, y, f in rows:
        for x in range(x0, x1 + 1):
            if f is None:
                w.put(x, y, z, K.SLATE)
            else:
                w.put(x, y, z, K.ROOF, facing=f)
    for x in (x0, x1):                                    # stone gable triangles
        for z, y, f in rows:
            if z0 <= z <= z1:
                for yy in range(g + 5, y):
                    w.put(x, yy, z, K.BODY)
    ridge = g + 8
    hz = z0 + 2                                           # hay door in the west gable
    w.clear(x0, loft + 1, hz, x0, loft + 2, hz)
    w.put(x0, loft + 1, hz, 'spruce_fence_gate', facing='-x')
    w.put(x0, loft + 3, hz, K.FEATURE)
    # ---- the paddock
    pd = PADDOCK
    pz0, pz1 = pd['z0'], pd['z1']
    gates = set(pd['gate_z'])
    for z in range(pz0, pz1 + 1):                         # west fence, gate onto the lane
        if z in gates:
            w.put(x0, g, z, 'oak_fence_gate', facing='+x')
        else:
            w.put(x0, g, z, 'oak_fence')
    for x in range(x0 + 1, x1 + 1):                       # front fence (x 13: the curtain
        w.put(x, g, pz0, 'oak_fence')                     # closes the east side)
    for z in (min(gates) - 1, max(gates) + 1):
        w.put(x0, g + 1, z, 'lantern')
    w.put(x0, g + 1, pz0, 'lantern')
    for x in range(x0 + 1, x1 + 1):                       # grazed ground, worn by the gates
        for z in range(pz0 + 1, pz1 + 1):
            if z >= pz1 - 1 or (x * 7 + z * 3) % pd['worn'] == 0:
                w.put(x, g - 1, z, 'coarse_dirt')
    for x, z in pd['trough']:
        w.put(x, g, z, 'cauldron', level=3, fill='water')
        w.put(x - 1, g - 1, z, 'coarse_dirt')
    rx0, rx1, rz = pd['rack']                             # covered hay rack
    for x in (rx0 - 1, rx1 + 1):
        w.fill(x, g, rz, x, g + 1, rz, 'spruce_fence')
    w.fill(rx0, g, rz, rx1, g, rz, 'hay_block')
    w.fill(rx0 - 1, g + 2, rz, rx1 + 1, g + 2, rz, 'spruce_slab')
    for tx_, tz_, seed in pd['trees']:
        F.grow(w, tx_, g, tz_, 'oak', seed=seed)
    for x, z, f in pd['horses']:
        w.put(x, g, z, 'horse', facing=f)
    K.weather(w)
    free = [(x, z) for x in range(x0 + 1, x1 + 1) for z in range(pz0 + 1, pz1 + 1)
            if (x, g, z) not in w or w.get(x, g, z).name == 'horse']
    return w, dict(g=g, ridge=ridge, loft=loft, box=(x0, x1, z0, z1),
                   stalls=stalls, n_stalls=len(stalls), ladder=(tx, z0 + 1),
                   door=(ST_STALL_X[1][0] + 1.0, g + 0.8, z0),
                   stall=(ST_STALL_X[2][0] + 1.0, g + 0.6, z0 + 2.0),
                   tack=(tx + 0.5, g + 1.2, z0),
                   loft_pt=(x0 + 6.0, g + 4.0, z0),
                   hay_door=(x0, loft + 1.5, hz + 0.5),
                   back=(x0 + 6.0, g + 2.5, z1 + 1),
                   roof=(x0 + 8.0, g + 6.5, z0 + 1.0),
                   fence=(x0, x1, pz0, pz1),
                   paddock=(x0 + 1, x1, pz0 + 1, pz1), paddock_free=len(free),
                   trough=(pd['trough'][1][0] + 0.5, g + 1, pd['trough'][1][1] + 0.5),
                   rack=((rx0 + rx1) / 2 + 0.5, g + 1, rz + 0.5),
                   tree=(pd['trees'][0][0] + 0.5, g + 5.0, pd['trees'][0][1] + 0.5),
                   gate=(x0 + 0.5, g + 0.5, pd['gate_z'][0] + 1.0),
                   shelter=(pd['trees'][0][0] + 0.5, g + 5.0, pd['trees'][0][1] + 0.5))


# ================================================================ fountain plot
FOUNTAIN_CW = 'light'       # ESTIMATE: diorite accents (between the light gatehouse and the
                            # light tall tower house)
BASIN = (5, 10)             # ESTIMATE: basin 6 x 6, corners cut (local 5..10)
PEDESTAL = (7, 8)           # 2 x 2 pedestal, 3 high, upper bowl 4 x 4 on top
PAVE = 'stone_bricks'
PAVE_BAND = 'polished_andesite'
BENCHES = [((2, z), '-x') for z in range(6, 10)] + [((13, z), '+x') for z in range(6, 10)] + \
    [((x, 13), '+z') for x in range(6, 10)]
PLANTERS = [(2, 2), (12, 2), (2, 12), (12, 12)]     # 2 x 2 raised flower beds, corners
FOUNTAIN_POSTS = [(2, 4), (13, 4), (2, 11), (13, 11)]
FLOWERS = ['poppy', 'dandelion', 'cornflower', 'allium']


def fountain_plot(cw=FOUNTAIN_CW):
    """Fountain plot: the usable area paved (stone brick, an andesite band
    round the basin), a stone-brick basin 6 x 6 with cut corners and an
    accent coping, water; a 2 x 2 pedestal with an upper bowl (accent rim,
    water); stair benches on 3 sides facing the fountain (the 4th, the
    front, is the route in from the gate court); lantern posts; raised
    flower beds in the corners. Returns (world, info) at g 0."""
    a = K.PALETTES[cw]['a']
    w = World()
    g = 0
    b0, b1 = BASIN
    for x in range(U0, U1 + 1):
        for z in range(U0, U1 + 1):
            band = (b0 - 1 <= x <= b1 + 1 and b0 - 1 <= z <= b1 + 1)
            w.put(x, g - 1, z, PAVE_BAND if band else PAVE)

    def corner(x, z):
        return x in (b0, b1) and z in (b0, b1)
    for x in range(b0, b1 + 1):
        for z in range(b0, b1 + 1):
            if corner(x, z):
                w.put(x, g, z, K.BODY)
                w.put(x, g + 1, z, a['slab'])
                continue
            if x in (b0, b1) or z in (b0, b1):
                w.put(x, g, z, K.BODY)
                w.put(x, g + 1, z, a['slab'])
            else:
                w.put(x, g - 1, z, 'stone')
                w.put(x, g, z, 'water')
    p0, p1 = PEDESTAL
    for x in (p0, p1):
        for z in (p0, p1):
            w.fill(x, g, z, x, g + 1, z, K.BODY)
            w.put(x, g + 2, z, K.FEATURE)
            w.put(x, g + 3, z, 'water')
    for x in range(p0 - 1, p1 + 2):
        for z in range(p0 - 1, p1 + 2):
            if not (p0 <= x <= p1 and p0 <= z <= p1):
                w.put(x, g + 3, z, a['slab'])
    for (x, z), f in BENCHES:
        w.put(x, g, z, 'spruce_stairs', facing=f)
    for i, (x, z) in enumerate(PLANTERS):
        for dx in (0, 1):
            for dz in (0, 1):
                w.put(x + dx, g, z + dz, 'grass_block')
                w.put(x + dx, g + 1, z + dz, FLOWERS[(i + dx + 2 * dz) % 4])
    for x, z in FOUNTAIN_POSTS:
        K.lantern_post(w, x, g, z)
    return w, dict(g=g, cw=cw, basin=((b0 + b1) / 2 + 0.5, g + 1, (b0 + b1) / 2 + 0.5),
                   bowl=(p1 + 0.5, g + 3.5, p0 - 1), rim=(b0 + 1.5, g + 1.5, b0),
                   bench=(2.5, g + 0.5, 7.5), planter=(3.0, g + 1.5, 3.0),
                   post=(13.5, g + 2.5, 4.5), box=(U0, U1, U0, U1))


# ================================================================ open plot
OPEN_STAKE_H = 2            # cosmetic: corner stakes (oak fence) this high


def open_plot(skip=()):
    """An open plot: grass on the usable area (the pad), a dashed dirt-path
    outline along its edge and a fence stake at each usable corner (corners
    in `skip`, e.g. a corner tower's notch, left out). Returns (world, info)."""
    w = World()
    g = 0
    for x in range(U0, U1 + 1):
        for z in range(U0, U1 + 1):
            edge = x in (U0, U1) or z in (U0, U1)
            if edge and (x + z) % 2 == 0 and (x, z) not in skip:
                w.put(x, g - 1, z, 'dirt_path')
    stakes = []
    for x in (U0, U1):
        for z in (U0, U1):
            if (x, z) in skip:
                continue
            w.fill(x, g, z, x, g + OPEN_STAKE_H - 1, z, 'oak_fence')
            stakes.append((x, z))
    return w, dict(g=g, stakes=stakes, centre=(8.0, g, 8.0))
