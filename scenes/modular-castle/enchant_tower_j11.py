"""Enchanting bell tower, option J shrunk to an 11 x 11 octagon (v9 vision).

Derek's plot rule (USER): every building sits inside one plot's 12 x 12
usable area or takes two whole plots. J is a 13 x 13 octagon, 1 wider than
a usable area, so the v9 vision uses this 11 x 11 version on ONE plot:

  * octagon 11 x 11, chamfer 3 (J: 13 x 13, chamfer 3): 9 x 9 inside,
  * the door's diorite-wall lantern posts 1 in front of the door face, so
    octagon + posts = 11 wide x 12 deep: the whole 12 x 12 usable area,
  * J's look and materials unchanged: stone brick body, diorite vertex
    quoins every other step, string courses, window sills, the diorite /
    purple-glass level 4 (enchanting room), E's spire with the bell chamber
    (the spire's last 1-wide stage becomes a 1 x 1 needle under the finial),
  * the enchanting room still fits: table + 5 x 5 shelf ring (15 shelves,
    checked with the game rule) and the ladder outside the ring (x 8, z 11,
    the cell in front of it, x 8, z 10, kept clear),
  * the three lower rooms are refurnished for the 9 x 9 floor (J's
    furniture is laid out for 11 x 11 inside and does not fit).

The enchant-tower thread's files are not changed: this module loads them
with the tower width set to 11 (load()). Every size is a PROPOSAL (ESTIMATE).

    python -m blockrender scenes/modular-castle/enchant_tower_j11.py
writes out/enchant_tower_j11_iso.png and out/enchant_tower_j11_cut.png.
"""
import importlib
import os
import sys
import types

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from blockrender import L, render, iso      # noqa: E402

TOWER = 11                  # ESTIMATE (v9): octagon 11 x 11 (J: 13) so it fits one plot
SPIRE_TOP_STAGE = (5, 0, 3)  # ESTIMATE: J's last spire stage (5, 1, 3) is empty at 11 wide;
                            # a 1 x 1 needle of 3 rows instead, so the finial sits on it
CHAIN = ('enchant_tower', 'enchant_tower_f', 'enchant_tower_g', 'enchant_tower_h',
         'enchant_tower_i', 'enchant_tower_j')
OUT = 'out'


def load(width=TOWER):
    """The enchant-tower thread's modules (A, F, G, H, I, J) loaded fresh with
    the octagon width set to `width`. Returns a namespace with ET, F, G, H, I,
    J. sys.modules is restored afterwards, so the 13-wide originals are not
    disturbed."""
    saved = {n: sys.modules.pop(n) for n in CHAIN if n in sys.modules}
    try:
        path = os.path.join(HERE, 'enchant_tower.py')
        src = open(path).read()
        assert 'TOWER = 13 ' in src and '(5, 1, 3))' in src
        src = src.replace('TOWER = 13 ', f'TOWER = {width} ')
        if width < 13:
            src = src.replace('(5, 1, 3))', f'{SPIRE_TOP_STAGE})')
        et = types.ModuleType('enchant_tower')
        et.__file__ = path
        sys.modules['enchant_tower'] = et
        exec(compile(src, path, 'exec'), et.__dict__)
        mods = {'ET': et}
        for n, k in zip(CHAIN[1:], ('F', 'G', 'H', 'I', 'J')):
            mods[k] = importlib.import_module(n)
        return types.SimpleNamespace(**mods)
    finally:
        for n in CHAIN:
            sys.modules.pop(n, None)
        sys.modules.update(saved)


M = load()
ET, F, H, I, J = M.ET, M.F, M.H, M.I, M.J
XM, ZM, X0, X1, Z0, Z1 = ET.XM, ET.ZM, ET.X0, ET.X1, ET.Z0, ET.Z1
LADDER, ACCESS = ET.LADDER, M.H.ACCESS
walk_y, floor_y = ET.walk_y, ET.floor_y
EY, TOP, TABLE = F.EY, F.TOP, F.TABLE
CAM = J.CAM

# ---------------------------------------------------------------- lower rooms (ESTIMATE)
# Inner floor (9 x 9 octagon): x 4-8 at z 3 and 11, x 3-9 at z 4 and 10, x 2-10 at
# z 5-9. Door x 6, z 2; ladder x 8, z 11 (on the back wall), its access x 8, z 10.
ROOM_NAMES = ('Level 1: entrance + lodging', 'Level 2: alchemy room', 'Level 3: scriptorium')
LANTERN = (XM, ZM)                          # one hanging lantern per room, centre
# level 1: entrance hall + lodging
RUG = [(x, z) for x in range(5, 8) for z in range(6, 9)]
RUG_BORDER = [(x, z) for x in range(4, 9) for z in range(5, 10) if (x, z) not in RUG]
BED_HEAD, BED_FOOT, BED_FACING = (2, 7), (3, 7), '-x'
BED_BARREL, BED_CHEST = (2, 6), (2, 8)
CRAFT, DESK, CHAIR = (10, 6), (10, 8), (9, 8)
L1_BARRELS = [(10, 5), (10, 9)]
# level 2: potion room
COUNTER = [(10, 5), (10, 6), (10, 8), (10, 9)]       # right wall either side of the window
BREW = [(10, 5), (10, 9)]
CAULDRON = (9, 10)
WART = [(4, 11), (5, 11), (6, 11)]                   # soul-sand planter, back wall
POTION_CHESTS = [(2, 6), (2, 8)]                     # left wall, potion bottles on top
L2_BARRELS = [(3, 4), (3, 10)]
# level 3: study
L3_SHELVES = [(4, 11), (5, 11), (6, 11), (7, 11)]    # back wall, 2 high
LECTERN = (2, 7)
CARTO, DESK3, CHAIR3 = (10, 6), (10, 8), (9, 8)
L3_CHESTS = [(2, 5), (2, 9)]


def _at(c, y):
    return c[0], y, c[1]


def rooms(w):
    """The three lower rooms, refurnished for the 9 x 9 floor."""
    g0, g1, g2 = walk_y(0), walk_y(1), walk_y(2)
    for g in (g0, g1, g2):
        w.put(LANTERN[0], g + ET.HEADROOM - 1, LANTERN[1], 'lantern', hanging=True)
    # level 1
    for c in RUG_BORDER:
        w.put(*_at(c, g0), 'blue_carpet')
    for c in RUG:
        w.put(*_at(c, g0), 'red_carpet')
    w.put(*_at(BED_HEAD, g0), 'bed', facing=BED_FACING, part='head')
    w.put(*_at(BED_FOOT, g0), 'bed', facing=BED_FACING)
    w.put(*_at(BED_BARREL, g0), 'barrel')
    w.put(BED_BARREL[0], g0 + 1, BED_BARREL[1], 'candle')
    w.put(*_at(BED_CHEST, g0), 'chest', facing='+x')
    w.put(*_at(CRAFT, g0), 'crafting_table')
    w.put(*_at(DESK, g0), 'dark_oak_slab', half='top')
    w.put(DESK[0], g0 + 1, DESK[1], 'candle')
    w.put(*_at(CHAIR, g0), 'spruce_stairs', facing='-x')
    for c in L1_BARRELS:
        w.put(*_at(c, g0), 'barrel')
    # level 2
    for c in COUNTER:
        w.put(*_at(c, g1), 'dark_oak_slab', half='top')
    for c in BREW:
        w.put(c[0], g1 + 1, c[1], 'brewing_stand')
    w.put(*_at(CAULDRON, g1), 'cauldron', level=3, fill='water')
    for c in WART:
        w.put(*_at(c, g1), 'soul_sand')
        w.put(c[0], g1 + 1, c[1], 'nether_wart')
    for c in POTION_CHESTS:
        w.put(*_at(c, g1), 'chest', facing='+x')
        w.put(c[0], g1 + 1, c[1], 'potion_bottles')
    for c in L2_BARRELS:
        w.put(*_at(c, g1), 'barrel')
    # level 3
    for c in L3_SHELVES:
        w.put(*_at(c, g2), 'bookshelf')
        w.put(c[0], g2 + 1, c[1], 'bookshelf')
    w.put(*_at(LECTERN, g2), 'lectern', facing='+x')
    w.put(*_at(CARTO, g2), 'cartography_table')
    w.put(*_at(DESK3, g2), 'dark_oak_slab', half='top')
    w.put(DESK3[0], g2 + 1, DESK3[1], 'candle')
    w.put(*_at(CHAIR3, g2), 'spruce_stairs', facing='-x')
    for c in L3_CHESTS:
        w.put(*_at(c, g2), 'chest', facing='+x')


def build():
    """J's facade, roof and enchanting room on the 11 x 11 octagon, with the
    refurnished lower rooms. Returns (world, info)."""
    w, info = F.build(roof=M.G.roof, facade=J.facade, rooms=rooms)
    info['option'] = 'J11'
    check(w)
    return w, info


def check(w):
    """Ladder intact through every floor, its access cell and the door cell
    clear on every level, no level-4 materials lower down inside, 15 valid
    shelves, the ladder outside the shelf ring, every piece of furniture on
    an inner cell."""
    lx, lz = LADDER
    for y in range(walk_y(0), EY + 1):
        assert w.get(lx, y, lz).name == 'ladder', f'ladder broken at y {y}'
    for k in range(ET.ENCH + 1):
        for dy in (0, 1):
            assert w.get(ACCESS[0], walk_y(k) + dy, ACCESS[1]) is None, \
                f'ladder access blocked on level {k + 1}'
    for dy in (0, 1):
        assert w.get(XM, walk_y(0) + dy, Z0 + 1) is None, 'door cell blocked'
    tx, _, tz = TABLE
    r = ET.SHELF_RING
    assert max(abs(lx - tx), abs(lz - tz)) > r, 'ladder inside the shelf ring'
    banned = {ET.AMETHYST, ET.CLUSTER, ET.PGLASS, ET.PPANE}
    for (x, y, z), b in w.items():
        if (x, z) not in ET.INNER and ET.GROUND <= y < floor_y(ET.ENCH) + 1:
            assert b.name not in banned, f'{b.name} below level 4 at {(x, y, z)}'
    furniture = RUG + RUG_BORDER + [BED_HEAD, BED_FOOT, BED_BARREL, BED_CHEST, CRAFT, DESK,
                                    CHAIR, CAULDRON, LECTERN, CARTO, DESK3, CHAIR3] + \
        L1_BARRELS + COUNTER + WART + POTION_CHESTS + L2_BARRELS + L3_SHELVES + L3_CHESTS
    off = [c for c in furniture if c not in ET.INNER]
    assert not off, f'furniture outside the floor {off}'
    assert ET.check_enchanting(w, TABLE) == ET.SHELVES


def iso_labels(info):
    return [lab for lab in J.iso_labels(info)
            if not lab.text.startswith('Cobblestone plinth')] + \
        [L(f'Octagon {TOWER} x {TOWER} (J: 13 x 13), chamfer {ET.CHAMFER}',
           (X1 - 1.5, walk_y(1) + 1, Z0 + 1.5), 'right')]


def cut_labels(info):
    tx, ty, tz = TABLE
    g0, g1, g2 = walk_y(0), walk_y(1), walk_y(2)
    st = ROOM_NAMES
    return [
        L('Level 4: enchanting room (5 rows headroom)', (X0 + 1.5, EY + 3.5, ZM + 1), 'left'),
        L('Floor: 2 thick', (X0 + 1.5, floor_y(3) + 1, ZM), 'left'),
        L(f'{st[2]}: lectern, desk, shelves', (X0 + 2.5, g2, ZM + 1), 'left'),
        L(f'{st[1]}: brewing stands, cauldron, nether wart', (X0 + 2.5, g1, ZM + 1), 'left'),
        L(f'{st[0]}: rug, bed, desk', (X0 + 2.5, g0, ZM + 1), 'left'),
        L('Ground floor: 2 thick', (X0 + 1.5, floor_y(0) + 1, ZM), 'left'),
        L('Purple glass blocks, full height', (XM - 1.5, EY + 3, Z1), 'right'),
        L('Enchanting table, 15 bookshelves (5 x 5 ring)', (tx + 0.5, ty + 0.8, tz + 0.5),
          'right'),
        L(f'Ladder x {LADDER[0]} z {LADDER[1]}, all floors, outside the shelf ring',
          (LADDER[0] + 0.5, g2 + 1.5, LADDER[1] + 0.9), 'right'),
        L('Bookshelves (back wall)', (5.5, g2 + 1.5, L3_SHELVES[0][1] + 0.5), 'right'),
        L('Nether wart in soul sand (back wall)', (5.5, g1 + 1.3, WART[0][1] + 0.5), 'right'),
    ]


def main():
    os.makedirs(OUT, exist_ok=True)
    w, info = build()
    render(w, CAM, f'{OUT}/enchant_tower_j11_iso.png', labels=iso_labels(info),
           scale=J.ISO_SCALE, title=f'Enchanting tower J, {TOWER} x {TOWER} octagon (one plot)')
    render(w, iso('front-left', yaw=ET.CUT_YAW, pitch=ET.CUT_PITCH),
           f'{OUT}/enchant_tower_j11_cut.png', labels=cut_labels(info), scale=J.CUT_SCALE,
           clip={'x': (X0 - 1, X1 + 1), 'z': (ZM, Z1 + 1), 'y': (walk_y(0) - 3, J.TOP)},
           title=f'Enchanting tower J, {TOWER} x {TOWER}: cutaway')


if __name__ == '__main__':
    main()
