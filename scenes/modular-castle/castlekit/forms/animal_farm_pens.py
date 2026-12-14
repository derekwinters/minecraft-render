"""Animal farm form 'animal_farm_pens': option A of the animal pen plans in 3D,
a NEW DESIGN (proposal) for the 1 x 3 west plot of the v10 ward.

The layout is NOT repeated here: it is taken from the top-down plan
(animal_pen_plan_a.build(), whose Layout holds the fences, gates, airlock
vestibules, floors, troughs, feed spots, shade cells, coop cells, lanterns and
the service spot, from the named constants of animal_pen_common.py and
animal_pen_plan_a.py), so the plan and the 3D agree. This form only adds the
vertical design (numbers in styles/greymantle.json, forms.animal_farm).

Frame: the module's own: x 0..15 (world X from the plot's west edge), z 0..47
(north = the gate, to the south), y 0 = the walking level, the ground at y -1.
Everything stands in the usable box lx 2..13, lz 2..45; the 2-block border all
round stays clear (the ward lays its gravel lanes there) and the corner tower's
2 x 2 notch (lx 2..3, lz 44..45) stays empty.

From north to south: chicken pen (9 x 7, raised spruce coop, 12 chickens),
sheep pen (9 x 11, 29 sheep), ONE continuous cow pen (9 x 19, 32 cows, one
trough, no fence inside). Each pen has a double-gate airlock vestibule (2 x 1 in
its north-west corner by the 1-wide keeper spur): outer gate onto the spur, inner
gate in the vestibule's south wall, not in line with it. The 2-wide entry lane
under the main gate has a second 2-wide gate (3 x 2 vestibule) and the service
spot (3 x 2: trough, barrel, chest, composter, hay).

Fences: a cobblestone wall sill with an oak fence on top (2 blocks high), oak
fence gates (single, 1.5 high), lanterns on the fence posts, stone brick piers
at the main gate. Shade: oak log posts 3 high with an oak slab roof (pergolas).
Animals are entities: the stand-in blocks (cow, sheep, chicken) are drawn for
renders only; the exporters leave them out.
"""
import os
import sys

BUILD_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if BUILD_DIR not in sys.path:
    sys.path.insert(0, BUILD_DIR)

import animal_pen_common as C            # noqa: E402  (named plan constants)
import animal_pen_plan_a as A            # noqa: E402  (option A: pens, spur, counts)

KIND = 'animal_farm'
NAME = 'animal_farm_pens'

ANIMAL_NAMES = ('cow', 'sheep', 'chicken')
DIRS = ('+x', '-x', '+z', '-z')
MAIN_GATE_PIER = 'stone_bricks'


def footprint(m, p):
    return tuple(C.USABLE)


def plan():
    """The option A Layout (fences, gates, floors, pens, ...), as drawn in the plan."""
    return A.build()


def _face(x, z):
    return DIRS[(x * 7 + z * 13) % 4]


def build(c, m, p):
    lay = plan()
    ux0, ux1, uz0, uz1 = C.USABLE
    notch = set()
    for x in range(C.NOTCH[0], C.NOTCH[1] + 1):
        for z in range(C.NOTCH[2], C.NOTCH[3] + 1):
            notch.add((x, z))
    cells = {tuple(q) for q in m.get('tower_cells', ())}
    in_usable = {q for q in cells if ux0 <= q[0] <= ux1 and uz0 <= q[1] <= uz1}
    if cells and in_usable != notch:
        raise ValueError(f'the ward has a tower in the usable area at {sorted(in_usable)} but the '
                         f'plan leaves {sorted(notch)} empty')
    g = 0
    sill_h, fence_h = m['sill_h'], m['fence_h']
    info = dict(pens=[], gates=[], vest=[], troughs=[], feeds=[], pergolas=[], lanterns=[],
                piers=[], animals={}, fences=sorted(lay.fence - set(lay.gates)))
    # ---- ground (y -1): the plan's floors (grass in the pens, dirt path lanes, gravel service spot)
    for (x, z), layers in lay.cells.items():
        if 0 in layers and ux0 <= x <= ux1 and uz0 <= z <= uz1:      # the border lanes are the ward's
            c.put_block(x, g - 1, z, layers[0][0])
    # ---- fences: cobblestone sill + oak fence; gates single oak fence gates
    for x, z in lay.fence:
        if (x, z) in lay.gates:
            c.put_block(x, g, z, 'oak_fence_gate', axis=lay.gates[(x, z)])
            continue
        for k in range(sill_h):
            c.put_block(x, g + k, z, 'cobblestone_wall')
        for k in range(fence_h):
            c.put_block(x, g + sill_h + k, z, 'oak_fence')
    info['gates'] = [dict(cell=cell, axis=ax) for cell, ax in sorted(lay.gates.items())]
    for v in getattr(lay, 'vest', []):
        info['vest'].append(dict(v))
    # ---- lanterns on the fence posts
    top = g + sill_h + fence_h
    for x, z in sorted(set(lay.lanterns)):
        c.put_block(x, top, z, 'lantern')
        info['lanterns'].append((x, z))
    # ---- main gate piers (inside the usable box): stone bricks, lantern on top
    px = (C.GATE_X[0] - 1, C.GATE_X[1] + 1)
    for x in px:
        for k in range(m['gate_pier_h']):
            c.put_block(x, g + k, C.FENCE_N_Z, MAIN_GATE_PIER)
        c.put_block(x, g + m['gate_pier_h'], C.FENCE_N_Z, 'lantern')
        info['piers'].append((x, C.FENCE_N_Z))
    # ---- per pen
    for pen in lay.pens:
        x0, x1, z0, z1 = pen['box']
        key = pen['key']
        used = pen['used']
        info['pens'].append(dict(key=key, n=pen['n'], box=pen['box'], area=pen['area'], per=pen['per'],
                                 grass=pen['grass'], picks=list(pen['picks'])))
        for (x, z), what in sorted(used.items()):
            if what == 'trough':
                c.put_block(x, g, z, 'water_cauldron', level=3, fill='water')
                info['troughs'].append((key, x, z))
            elif what == 'feed':
                name = lay.cells[(x, z)][1][0]
                c.put_block(x, g, z, name)
                info['feeds'].append((key, x, z, name))
        _pergola(c, m, used, g, info, key)
        if key == 'chicken':
            info['coop'] = _coop(c, m, pen, lay, g)
        if m.get('animals', True):
            for x, z in pen['picks']:
                c.put_block(x, g, z, key, facing=_face(x, z))
            info['animals'][key] = list(pen['picks'])
    # ---- service spot beside the entry lane (3 x 2)
    for (x, z), name in C.SERVICE_ITEMS.items():
        if name == 'water_cauldron':
            c.put_block(x, g, z, name, level=3, fill='water')
        elif name == 'chest':
            c.put_block(x, g, z, name, facing='-x')
        else:
            c.put_block(x, g, z, name)
    info['service'] = dict(box=C.SERVICE, items=dict(C.SERVICE_ITEMS))
    info.update(footprint=footprint(m, p), at=(8.0, 0, 3.5), accents=[],
                plot_box=(0, 15, 0, 47), usable=C.USABLE, notch=C.NOTCH, spur_x=A.SPUR_X)
    return info


def _pergola(c, m, used, g, info, key):
    cells = sorted(q for q, what in used.items() if what == 'shade')
    if not cells:
        return
    xs, zs = [q[0] for q in cells], [q[1] for q in cells]
    x0, x1, z0, z1 = min(xs), max(xs), min(zs), max(zs)
    ph, ry = m['pergola']['post_h'], g + m['pergola']['roof_y']
    for x in (x0, x1):
        for z in (z0, z1):
            for k in range(ph):
                c.put_block(x, g + k, z, 'oak_log')
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            c.put_block(x, ry, z, 'oak_slab', half='bottom')
    info['pergolas'].append(dict(pen=key, box=(x0, x1, z0, z1), roof_y=ry))


def _coop(c, m, pen, lay, g):
    """Raised spruce hen house (3 x 3) on four oak log stilts, slab ramp to a pop hole,
    two nest-box hoppers feeding an egg chest on its north side, perches, seed feeder."""
    used = pen['used']
    cw = m['coop']
    stilts = sorted(q for q, w in used.items() if w == 'stilt')
    xs, zs = [q[0] for q in stilts], [q[1] for q in stilts]
    x0, x1, z0, z1 = min(xs), max(xs), min(zs), max(zs)
    fy, wt, ry = g + cw['floor_y'], g + cw['wall_top'], g + cw['roof_y']
    zm = (z0 + z1) // 2
    for x, z in stilts:                                   # four stilts under the corners
        for y in range(g, fy):
            c.put_block(x, y, z, 'oak_log')
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            edge = x in (x0, x1) or z in (z0, z1)
            hole = (x, z) == (x1, zm)                      # pop hole on the ramp (east) side
            if hole or not edge:                           # slab floor in the hole cell and the middle
                c.put_block(x, fy, z, 'spruce_slab', half='bottom')
            else:
                for y in range(fy, wt + 1):
                    c.put_block(x, y, z, 'spruce_planks')
            if hole:
                c.put_block(x, wt, z, 'spruce_planks')     # lintel over the pop hole
    # gable roof along x: stairs on the long edges, planks under a ridge slab
    for x in range(x0, x1 + 1):
        c.put_block(x, ry, z0, 'spruce_stairs', facing='+z')
        c.put_block(x, ry, z1, 'spruce_stairs', facing='-z')
        c.put_block(x, ry, zm, 'spruce_planks')
        c.put_block(x, ry + 1, zm, 'spruce_slab', half='bottom')
    # ramp: top slab then bottom slab, two blocks wide, in front of the pop hole
    rz = [z1 - 1, z1]                                      # the plan's slab step cells (x1 + 1, z1 - 1 .. z1)
    rx = x1 + 1
    for z in rz:
        c.put_block(rx, g, z, 'spruce_slab', half='top')
        c.put_block(rx + 1, g, z, 'spruce_slab', half='bottom')
    # nest boxes: hopper, egg chest, hopper
    nest = sorted((q for q, w in used.items() if w in ('nest', 'egg chest')), key=lambda q: q[0])
    for i, (x, z) in enumerate(nest):
        if used[(x, z)] == 'egg chest':
            c.put_block(x, g, z, 'chest', facing='-z')
        else:
            c.put_block(x, g, z, 'hopper', facing='+x' if i == 0 else '-x')
    perches = sorted(q for q, w in used.items() if w == 'perch')
    for x, z in perches:
        c.put_block(x, g, z, 'spruce_fence')
    feeders = []
    for q, w in sorted(used.items()):
        if w == 'feed' and lay.cells[q][1][0] in ('composter', 'barrel'):
            c.put_block(q[0], g, q[1], lay.cells[q][1][0])
            feeders.append(q)
    dust = sorted(q for q, w in used.items() if w == 'dust' and lay.cells[q][0][0] in ('gravel', 'coarse_dirt'))
    return dict(box=(x0, x1, z0, z1), stilts=stilts, ramp=[(rx, z) for z in rz] + [(rx + 1, z) for z in rz],
                nest=nest, perches=perches, feeders=feeders, dust=dust, pop_hole=(x1, zm), roof_y=ry)
