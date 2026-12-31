"""Lothras: the chapel, in the hall under the turret ring.

The cherry garden's chapels were 4 x 4 (2 x 2 inside): no room for an altar and pews. The garden ring is only
about 5 blocks deep inside its walk, too shallow for a nave with pews either side of a 2-wide aisle, so the
garden's chapels give way to one chapel in the closed round hall under the turret ring (33 across inside its
terrace wall, 10 high), entered from the garden through three warped doors. The garden keeps its cherry trees.

Inside: an altar of chiseled blackstone with a gold block in the middle (gold only on spire collars and the altar,
as in the style), candles on it, lecterns and flower pots either side; rows of pews (warped stairs, their backs to
the door) either side of a centre aisle 3 wide carpeted in cyan, side aisles 2 wide or more along the curved wall;
the terrace wall's glass arcades turned blue and yellow. Light: candles on the altar and the pew ends, lanterns on
chains, sea lanterns set into the ceiling (the turret ring's floor, as the city sets them into its hall floors).
Every size is an ESTIMATE.
"""
from __future__ import annotations

import math

import citykit as K
import lothras_interiors as I

PAL = I.PAL
ALTAR_AT = 13            # the altar stands 13 from the axis, opposite the door
AISLE = 1                # the centre aisle: 1 either side of the axis (3 wide)
PEW_ROWS = range(-9, 10, 2)   # pew rows (along the axis toward the altar), a free row between each
PEW_REACH = 12.5         # pews stop this far from the axis: side aisles 2 wide or more inside the wall
HOLY = (PAL['glass_holy'].replace('_pane', ''), PAL['glass_warm'].replace('_pane', ''))   # blue, yellow glass


def prepare(w, a):
    """Before the door pass: the chapel's record (its door is found with the others) and its holy glass."""
    cx, cz = a['cx'], a['cz']
    fy, _, _ = a['tiers'][2]
    nfy, nr, _ = a['tiers'][3]
    for x, z in K.perimeter(K.disc(cx, cz, nr)):
        for y in range(fy, nfy - 1):
            b = w.get(x, y, z)
            if b is not None and b.name == 'cyan_stained_glass':
                w.put(x, y, z, HOLY[(y - fy) % 3 == 1])
    a['buildings'].append(dict(kind='chapel', fy=fy, box=None, round=(cx, cz, nr), h=nfy - fy - 1,
                               prefer=('+z', '+x', '-x')))


def build(w, a, idx):
    cx, cz = a['cx'], a['cz']
    b = next(b for b in a['buildings'] if b['kind'] == 'chapel')
    fy = b['fy']
    nfy, nr, _ = a['tiers'][3]
    ceil = nfy - 1
    ux, uz = I.DIR[b['facing']]
    tx, tz = -uz, ux
    dx_, dy_, dz_ = b['door']
    for s in (-1, 1):                          # the great door: three leaves
        x, z = dx_ + tx * s, dz_ + tz * s
        if w.get(x, fy, z) is not None and w.get(x, fy - 1, z) is not None:
            w.door(x, fy, z, PAL['door'], facing=b['facing'], hinge='left' if s < 0 else 'right')
    cells = I.round_cells(w, cx, cz, nr, fy)
    box = ((cx - nr, fy - 1, cz - nr), (cx + nr, ceil, cz + nr))
    plan = I.Plan(w, 'chapel', fy, cells, b['inside'], box, wide=True, name='the chapel')
    plan.index = idx
    I.keep_entry(plan, b)

    def at(al, ac):                            # al toward the altar (away from the door), ac across
        return (cx - ux * al + tx * ac, cz - uz * al + tz * ac)
    # altar
    for ac in (-1, 0, 1):
        x, z = at(ALTAR_AT, ac)
        w.put(x, fy, z, PAL['gold'] if ac == 0 else PAL['keystone'])
        w.put(x, fy + 1, z, PAL['candle'], candles=4 if ac == 0 else 3)
        plan.occupy([(x, z)])
        plan.lights.append((x, fy + 1, z, PAL['candle']))
    for ac in (-3, 3):
        x, z = at(ALTAR_AT - 1, ac)
        w.put(x, fy, z, PAL['lectern'], facing=I.name_of((ux, uz)))
        plan.occupy([(x, z)])
        x, z = at(ALTAR_AT, ac)
        w.put(x, fy, z, PAL['pot'], plant='azure_bluet')
        plan.occupy([(x, z)])
    plan.use('altar', at(ALTAR_AT - 1, 0))
    plan.use('lectern', at(ALTAR_AT - 2, 3))
    # pews, their backs to the door
    ends = []
    for al in PEW_ROWS:
        row = []
        for ac in list(range(-8, -AISLE)) + list(range(AISLE + 1, 9)):
            x, z = at(al, ac)
            if (x, z) in cells and math.hypot(x - cx, z - cz) <= PEW_REACH:
                w.put(x, fy, z, PAL['wood_stairs'], facing=b['facing'])
                plan.occupy([(x, z)])
                row.append(ac)
        for ac in (-AISLE - 1, AISLE + 1):
            if ac in row:
                ends.append(at(al, ac))
    plan.use('pews', at(0, 0))
    for al in range(-15, ALTAR_AT - 1):                         # cyan carpet down the centre aisle
        for ac in range(-AISLE, AISLE + 1):
            x, z = at(al, ac)
            if (x, z) in cells and (x, z) not in plan.taken[fy]:
                w.put(x, fy, z, 'cyan_carpet')
                plan.keep[fy].add((x, z))
    plan.rooms['nave'] = (at(0, 0)[0], fy, at(0, 0)[1])
    ax_, az_ = at(ALTAR_AT, 0)
    plan.labels += [('Altar: chiseled blackstone and gold, candles', (ax_ + 0.5, fy + 1.5, az_ + 0.5)),
                    ('Pews either side of a centre aisle 3 wide', (at(-1, 4)[0] + 0.5, fy + 0.5, at(-1, 4)[1] + 0.5)),
                    ('Blue and yellow glass in the wall arcades', _glass(w, cx, cz, nr, fy, nfy))]
    cands = [I.candidate((x, fy + 1, z), PAL['candle'], 9, 0, {'candles': 3}, what='candles on the pew ends')
             for x, z in ends]
    for x, z in sorted(cells - plan.taken[fy]):
        if (x + z) % 2 == 0:
            cands.append(I.hanging(plan, x, z, ceil, pref=0, drop=5))
            cands.append(I.candidate((x, ceil, z), 'sea_lantern', 15, 1, replace=True,
                                     what='sea lantern set into the ceiling'))
    I.light_up(plan, cands)
    yield plan, b


def _glass(w, cx, cz, nr, fy, nfy):
    """A holy glass block on the -x,-z side: the far wall in the back-right cutaway."""
    best = None
    for x, z in sorted(K.perimeter(K.disc(cx, cz, nr))):
        for y in range(fy, nfy - 1):
            b = w.get(x, y, z)
            if b is not None and b.name in HOLY and (best is None or x + z < best[0] + best[2]):
                best = (x, y, z)
    if best is None:
        return (cx + 0.5, fy + 2, cz + 0.5)
    return (best[0] + 0.5, best[1] + 0.5, best[2] + 0.5)

