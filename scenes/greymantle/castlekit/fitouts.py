"""Room fit-outs (furniture) for castlekit buildings: data tables and their check.

A fit-out is a table of pieces placed by parts.fit_out into a finished shell. It is
furniture only: it never touches walls, windows, doors, floors, the stair or its
rails; every piece names ROLES (styles/<name>.json), never blocks. A building spec
opts in with its `fit_out` measurement (the table's name below; null = none).

Coordinates are the shell's interior cells (ix, iz) from the front-left inside corner,
as the stair's; `rows` are rows above the walking level of the piece's floor (0 = on
the floor), `floor` is k (0 = ground, the last = the garret).

    Piece(floor, name, role, cells, rows, props, access, label, work, kind, src)

kind: 'block' (role at every cell x row), 'bed' (a cell is the foot, the head one step
toward props['facing']). access: the cells a player stands on to use or reach the piece
(each next to one of its cells); work marks pieces that must be reachable (containers,
beds, work blocks). src: USER (the user's approved plan / ROOMS.md) or ESTIMATE (a cell
chosen here to fit the shell).

TALL_SWITCHBACK: the ward's tall tower house (buildings/tall_tower_house.json) round its
2 x 5 switchback (stair cells ix 1..5, iz 6..7; rails (3..5, 5) below the garret, (3, 6),
(4, 5), (5, 5) in it). The user (Dec 2026) approved the plan: store, hall, their bedroom,
personal storage, garret bunks (INTERIORS.md, ROOMS.md). The ward shell has no chimney
breast inside, so each fireplace is a furniture piece: a campfire against the +x wall
under a stone-brick hood; the turrets have no closets (their insides are the tower's
solid corner columns), so the +18 corner nooks (0, 0), (5, 0) under the turret corbels
take a barrel each.
"""
from collections import deque, namedtuple

Piece = namedtuple('Piece', 'floor name role cells rows props access label work kind src')
Piece.__new__.__defaults__ = ((0,), None, (), None, False, 'block', 'USER')

# The hood: an upside-down stone-brick stair at floor + 2 over the campfire, its full side
# against the wall, floor + 3 left open under the slab (the floor stays 2 thick).
HOOD = dict(facing='+x', half='top')

TALL_SWITCHBACK = [
    # ---- ground floor (+0): store; front door (2..3, -1), stair foot (2, 7)
    Piece(0, 'cask_rack', 'cask', [(5, 0), (5, 1)], (0, 1), dict(axis='x'),
          [(4, 0), (4, 1)], 'Cask rack: barrels on their side, 2 high', True, src='ESTIMATE'),
    Piece(0, 'barrels', 'cask', [(0, 0), (0, 1)], (0,), None, [(1, 0), (1, 1)],
          'Upright barrels', True, src='ESTIMATE'),
    Piece(0, 'chests', 'chest', [(0, 3), (0, 4)], (0,), dict(facing='+x'), [(1, 3), (1, 4)],
          'Double chest', True, src='ESTIMATE'),
    Piece(0, 'hay', 'hay', [(5, 3), (5, 4)], (0,), None, (), 'Hay bales', src='ESTIMATE'),
    Piece(0, 'hay_top', 'hay', [(5, 3)], (1,), src='ESTIMATE'),
    Piece(0, 'lantern', 'lantern', [(2, 3)], (3,), dict(hanging=True), src='ESTIMATE'),
    # ---- storey 1 (+6): hall
    Piece(1, 'table', 'table_top', [(2, 1), (2, 2), (2, 3)], (0,), dict(half='top'), (),
          'Long table (spruce slabs)', src='ESTIMATE'),
    Piece(1, 'bench_w', 'bench', [(1, 1), (1, 2), (1, 3)], (0,), dict(facing='-x'), (),
          'Benches either side', src='ESTIMATE'),
    Piece(1, 'bench_e', 'bench', [(3, 1), (3, 2), (3, 3)], (0,), dict(facing='+x'),
          src='ESTIMATE'),
    Piece(1, 'lords_seat', 'seat', [(2, 0)], (0,), dict(facing='-z'), [(1, 0), (3, 0)],
          "Lord's seat at the head of the table", src='ESTIMATE'),
    Piece(1, 'table_candles', 'candle', [(2, 1), (2, 3)], (1,), dict(lit=True), (),
          'Candles on the table', src='ESTIMATE'),
    Piece(1, 'runner', 'rug', [(4, 0), (4, 1), (4, 2), (4, 3), (4, 4)], (0,), None, (),
          'Red runner', src='ESTIMATE'),
    Piece(1, 'sideboard_barrel', 'cask', [(5, 0)], (0,), None, [(4, 0)], None, True,
          src='ESTIMATE'),
    Piece(1, 'sideboard_candle', 'candle', [(5, 0)], (1,), dict(lit=True), src='ESTIMATE'),
    Piece(1, 'sideboard_chest', 'chest', [(5, 1)], (0,), dict(facing='-x'), [(4, 1)],
          'Sideboard: chest + barrel, candle', True, src='ESTIMATE'),
    Piece(1, 'fire', 'hearth_fire', [(5, 3), (5, 4)], (0,), dict(lit=True), [(4, 3), (4, 4)],
          'Fireplace: 2 campfires under a stone-brick hood', src='ESTIMATE'),
    Piece(1, 'hood', 'trim_stairs', [(5, 3), (5, 4)], (2,), HOOD, src='ESTIMATE'),
    Piece(1, 'lanterns', 'lantern', [(2, 2), (4, 2)], (3,), dict(hanging=True), (),
          'Lanterns', src='ESTIMATE'),
    # ---- storey 2 (+12): the owner's bedroom (ROOMS.md)
    Piece(2, 'bed', 'bed', [(1, 3)], (0,), dict(facing='-x'), [(1, 2), (1, 4), (2, 3)],
          'Red bed (sleeping sets the respawn point)', True, 'bed'),
    Piece(2, 'night_stands', 'cask', [(0, 2), (0, 4)], (0,), None, [(1, 2), (1, 4)],
          'Night stands (barrels) + candles', True),
    Piece(2, 'stand_candles', 'candle', [(0, 2), (0, 4)], (1,), dict(lit=True)),
    Piece(2, 'banner', 'banner', [(0, 3)], (3,), dict(wall='-x'), (), 'Red banner over the bed'),
    Piece(2, 'clothes_chest', 'chest', [(0, 5)], (0,), dict(facing='+x'), [(1, 5)],
          'Clothes chest', True),
    Piece(2, 'rug', 'rug', [(2, 2), (3, 2), (2, 3), (3, 3), (2, 4), (3, 4)], (0,), None, (),
          'Rug (red carpet)'),
    Piece(2, 'desk', 'desk', [(2, 0), (3, 0)], (0,), dict(half='top'), [(2, 1)],
          'Writing desk + candle'),
    Piece(2, 'desk_candle', 'candle', [(2, 0)], (1,), dict(lit=True)),
    Piece(2, 'chair', 'seat', [(3, 1)], (0,), dict(facing='+z'), (), 'Chair'),
    Piece(2, 'lectern', 'lectern', [(4, 0)], (0,), None, [(4, 1)], 'Lectern (journal)', True),
    Piece(2, 'blanket_barrel', 'cask', [(5, 1)], (0,), None, [(4, 1)], 'Blanket barrel', True,
          src='ESTIMATE'),
    Piece(2, 'fire', 'hearth_fire', [(5, 0)], (0,), dict(lit=True), (),
          'Fireplace: campfire under a stone-brick hood', src='ESTIMATE'),
    Piece(2, 'hood', 'trim_stairs', [(5, 0)], (2,), HOOD, src='ESTIMATE'),
    Piece(2, 'wardrobe', 'wardrobe', [(5, 3), (5, 4)], (0, 1), None, (),
          'Wardrobe, moved to the east wall: planks + open trapdoors', src='USER'),
    Piece(2, 'wardrobe_doors', 'wardrobe_door', [(4, 3), (4, 4)], (0, 1),
          dict(open=True, facing='+x'), src='USER'),
    Piece(2, 'lantern', 'lantern', [(2, 3)], (3,), dict(hanging=True)),
    # ---- storey 3 (+18): personal storage / wardrobe (ROOMS.md)
    Piece(3, 'chests_w', 'chest', [(0, 3), (0, 4)], (0, 1), dict(facing='+x'), [(1, 3), (1, 4)],
          'Double chest, 2 high, item-frame labels', True),
    Piece(3, 'frame_food', 'item_frame', [(0, 3)], (2,), dict(wall='-x', item='food')),
    Piece(3, 'frame_sword', 'item_frame', [(0, 4)], (2,), dict(wall='-x', item='sword')),
    Piece(3, 'chests_front', 'chest', [(2, 0), (3, 0)], (0, 1), dict(facing='+z'),
          [(2, 1), (3, 1)], 'Double chest, 2 high (moved to the north wall), labels', True,
          src='USER'),
    Piece(3, 'frame_arrow', 'item_frame', [(2, 0)], (2,), dict(wall='-z', item='arrow'),
          src='USER'),
    Piece(3, 'frame_paper', 'item_frame', [(3, 0)], (2,), dict(wall='-z', item='paper'),
          src='USER'),
    Piece(3, 'window_barrels', 'cask', [(0, 2), (0, 5)], (0,), None, [(1, 2), (1, 5)],
          'Barrels under the windows', True),
    Piece(3, 'crafting_table', 'crafting_table', [(1, 0)], (0,), None, [(1, 1)],
          'Crafting table', True),
    Piece(3, 'shulkers', 'shulker_box', [(5, 1), (5, 2)], (0,), None, [(4, 1), (4, 2)],
          'Shulker-box shelf (air above for the lids)', True),
    Piece(3, 'barrel_row', 'cask', [(5, 3), (5, 4)], (0, 1), dict(facing='-x'),
          [(4, 3), (4, 4)], 'Barrel row, 2 high (moved to the east wall), labels', True,
          src='ESTIMATE'),
    Piece(3, 'frame_iron', 'item_frame', [(5, 3)], (2,), dict(wall='+x', item='iron_ingot'),
          src='ESTIMATE'),
    Piece(3, 'frame_leather', 'item_frame', [(5, 4)], (2,), dict(wall='+x', item='leather'),
          src='ESTIMATE'),
    Piece(3, 'ender_chest', 'ender_chest', [(2, 4)], (0,), dict(facing='-z'), [(2, 3), (1, 4)],
          'Ender chest', True),
    Piece(3, 'nook_barrels', 'cask', [(0, 0), (5, 0)], (0,), None, [(0, 1), (4, 0)],
          'Corner nooks under the turret corbels: a barrel each', True, src='ESTIMATE'),
    Piece(3, 'lantern', 'lantern', [(2, 2)], (3,), dict(hanging=True), src='ESTIMATE'),
    # ---- garret (+24): bunks, hay, chests, lantern under the ridge
    Piece(4, 'bunk_1', 'bunk', [(1, 1)], (0,), dict(facing='-x'), [(2, 1)], None, True, 'bed',
          'ESTIMATE'),
    Piece(4, 'bunk_2', 'bunk', [(1, 2)], (0,), dict(facing='-x'), [(2, 2)],
          'Bunks, heads to the west eave (3 beds)', True, 'bed', 'ESTIMATE'),
    Piece(4, 'bunk_3', 'bunk', [(1, 3)], (0,), dict(facing='-x'), [(2, 3)], None, True, 'bed',
          'ESTIMATE'),
    Piece(4, 'hay', 'hay', [(5, 1), (5, 2)], (0,), None, (), 'Hay bales', src='ESTIMATE'),
    Piece(4, 'hay_top', 'hay', [(5, 1)], (1,), src='ESTIMATE'),
    Piece(4, 'chests', 'chest', [(1, 0), (3, 0)], (0,), dict(facing='+z'), [(2, 0), (3, 1)],
          'Chests', True, src='ESTIMATE'),
    Piece(4, 'lantern', 'lantern', [(2, 3)], (5,), dict(hanging=True), (),
          'Lantern under the ridge', src='ESTIMATE'),     # garret +5: the row under the ridge
]

# Cells kept free on each floor (interior cells): the way off the stair landing, and on
# the ground floor the door's two cells and the cells inside them (USER plan: nothing on
# the walk path off each landing).
TALL_SWITCHBACK_FREE = {
    0: [(1, 5), (0, 6), (0, 7), (2, 0), (3, 0), (2, 1), (3, 1)],
    1: [(1, 5), (0, 6), (0, 7)],
    2: [(1, 5), (0, 6), (0, 7)],
    3: [(1, 5), (0, 6)],        # (0, 7): a 1-high nook under the bl turret's corbel, left empty
    4: [(1, 6), (1, 5)],
}

FITOUTS = {'tall_switchback': (TALL_SWITCHBACK, TALL_SWITCHBACK_FREE)}


def table(name):
    try:
        return FITOUTS[name]
    except KeyError:
        raise KeyError(f'no fit-out {name!r}: one of {sorted(FITOUTS)}') from None


# ---------------------------------------------------------------- check
NB4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
SMALL = {'candle'}                       # may stand in front of a window (does not cover it)


def _passable(b):
    """A player walks through it (air, carpet, candle, frame, banner, a hanging lantern,
    an open trapdoor at the cell's edge)."""
    if b is None:
        return True
    n = b.name
    if n.endswith('_carpet') or n in ('candle', 'item_frame') or n.endswith('_banner'):
        return True
    if n == 'lantern':
        return bool(b.props.get('hanging'))
    return n.endswith('_trapdoor') and bool(b.props.get('open'))


def check_fit_out(w, fit, stair):
    """Lines of the furniture check on World w (ward frame) for the form result's
    `fit_out` (fit) and `stair`; the last line is 'RESULT: PASS' or 'RESULT: FAIL'.
    Checks: no piece on a stair cell (any row of the storey: treads, half-landings,
    landings and the headroom over them), so nothing in a floor opening either; the
    free cells (way off the landing, door) empty; nothing but a candle in front of a
    window or slit at its rows; every access cell next to its piece, and every working
    piece reachable on foot from the floor's landing."""
    floors = stair['floors']
    cyc = {c for c, _, _ in stair['path']}
    interior = stair['interior']
    errs, out = [], []
    by_floor = {}
    for pc in fit['pieces']:
        by_floor.setdefault(pc['floor'], []).append(pc)
    xs = [x for x, _ in interior]
    zs = [z for _, z in interior]
    x0, x1, z0, z1 = min(xs) - 1, max(xs) + 1, min(zs) - 1, max(zs) + 1   # the walls
    for k, F in enumerate(floors):
        pcs = by_floor.get(k, [])
        land = [c for c, s, kd in stair['path'] if kd == f'land{k}']
        top = floors[k + 1] if k + 1 < len(floors) else float('inf')
        flight = {c for c, s, kd in stair['path']                   # this storey's flight
                  if F <= s < top and not kd.startswith('land')}
        for pc in pcs:
            on = [c for c in pc['cells'] if c in cyc]
            if on:
                errs.append(f'{pc["name"]} (floor {k}) on stair cells {on}')
        busy = {c for pc in pcs for c in pc['cells']}
        free = [c for c in fit['free'].get(k, []) if c in busy]
        if free:
            errs.append(f'floor {k}: furniture on the walk path {free}')
        # windows: a wall cell open (glass or air) at a row with furniture in front of it
        for pc in pcs:
            for (x, z) in pc['cells']:
                for y in pc['ys']:
                    b = w.blocks.get((x, y, z))
                    if b is None or b.name in SMALL:
                        continue
                    for dx, dz in NB4:
                        wx, wz = x + dx, z + dz
                        if not (wx in (x0, x1) or wz in (z0, z1)) or (wx, wz) in interior:
                            continue
                        wb = w.blocks.get((wx, y, wz))
                        if wb is None or wb.name.endswith('glass_pane') or wb.name == 'glass':
                            errs.append(f'{pc["name"]} (floor {k}) covers a window at '
                                        f'{(wx, y, wz)}')

        def walkable(c):
            return (c in interior and w.blocks.get((c[0], F - 1, c[1])) is not None and
                    _passable(w.blocks.get((c[0], F, c[1]))) and
                    _passable(w.blocks.get((c[0], F + 1, c[1]))))
        seen, q = set(), deque(land)
        while q:
            c = q.popleft()
            if c in seen or not walkable(c) or c in flight:
                continue
            seen.add(c)
            q.extend((c[0] + dx, c[1] + dz) for dx, dz in NB4)
        miss = [c for c in fit['free'].get(k, []) if c not in seen]
        if miss:
            errs.append(f'floor {k}: free cells not reached {miss}')
        nwork = 0
        for pc in pcs:
            for a in pc['access']:
                if not any((a[0] + dx, a[1] + dz) in pc['cells'] for dx, dz in NB4):
                    errs.append(f'{pc["name"]}: access cell {a} not next to it')
            if pc['work']:
                nwork += 1
                if not any(a in seen for a in pc['access']):
                    errs.append(f'{pc["name"]} (floor {k}) not reachable from the landing')
        out.append(f'floor {k} (walk y {F}): {len(pcs)} pieces, {nwork} working, '
                   f'{len(seen)} cells reached from the landing {land}')
    out += [f'  FAIL: {e}' for e in errs]
    out.append('RESULT: ' + ('FAIL' if errs else 'PASS'))
    return out
