"""Lava house form 'cauldron_hall': the castle's lava supply on one 16 x 16 plot
(usable 12 x 12), built from the earlier design in lava_house.md / lava_house.py
and moved into the layered ward tooling (roles, style measurements, ward file).

Bedrock Edition infinite lava: a lava SOURCE sits on a solid block, pointed
dripstone hangs from that block's underside, and an empty cauldron under the
tip slowly fills with lava. The sources are never used up.

The house is drawn in its OWN frame (door in the z = body_z[0] wall, "front";
the stair and the heat vent at the back) and then turned by m['turn'] quarter
turns into the plot's frame, so the door can face the lane while the vent stack
stands on the curtain side. Everything below is in that own frame, y 0 = walking
level, x and z from the plot's -x / -z corner:

    ground floor (walks at y 0)   cauldron hall: 20 cauldrons in two 2-wide rows,
                                  5 long, front to back; the two 2 x 5 lava strips
                                  at y 3 straight over them in a polished-deepslate
                                  curb; free back room with the stair
    upper storey (walks at y 6)   gallery: a railed viewing hole (2 x 5, through
                                  both slab rows) over each lava strip
    per column (x, z), y 0..3     cauldron / ONE pointed dripstone (hanging) /
                                  dripstone-block root / lava SOURCE
    roof                          hipped deepslate-tile roof, 2-thick roof deck;
                                  a stone heat-vent stack over an iron-bar grate
                                  carries the ward's trapdoor chimney: a campfire
                                  on the cap row, one ring of open trapdoors round
                                  it (no visible fire), open sky above

SMELTING HALL (USER request): the ground back room z 9..12 holds one row of 2 blast
furnaces + 2 furnaces (z 10, y 0, facing the aisle) with hoppers: ore chest (y 2) ->
hopper (y 1) -> furnace; fuel chest (y 1) -> hopper (y 0, beside) -> furnace fuel slot;
furnace -> hopper (y -1, in the floor layer) -> hopper chain (z 11, y -1) -> ingot-out chest. Vanilla has no way to
feed lava straight in: lava BUCKETS in the fuel chests are the lava fuel (hopper -> fuel
slot). The earlier storage-vault furnace bank is a separate build.
Nothing flammable is within `fire_range` of any lava (checked, see `check`).
Ground floor: the house stands on the plot pad, so its floor is the stone-brick
layer at y -1 on the pad's cobblestone (y -2): two blocks, nothing below the pad.
"""
from collections import Counter, deque

from ..canvas import Canvas
from .. import parts as P
from . import lava_house_portal as PR

KIND = 'lava_house'
NAME = 'cauldron_hall'

NB4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
FLAMMABLE = ('planks', 'log', 'wool', 'hay', 'fence', 'leaves', 'barrel', 'banner',
             'oak', 'spruce', 'wheat', 'sunflower', 'campfire')


class _Turn(Canvas):
    """A canvas turned k quarter turns inside a 16 x 16 plot of `base`, so a form
    can draw in its own frame (door at its low-z side) and face any way."""

    def __init__(self, base, k, plot):
        super().__init__(base.world, (0, 0, 0), (k + base.rotate) % 4, base.R)
        self.base, self.k, self.plot = base, k % 4, plot

    def cell(self, x, z):
        """own-frame cell -> the base canvas's frame."""
        for _ in range(self.k):
            x, z = -1 - z, x
        n = self.plot
        return x + (n if self.k in (1, 2) else 0), z + (n if self.k in (2, 3) else 0)

    def pos(self, x, y, z):
        cx, cz = self.cell(x, z)
        return self.base.pos(cx, y, cz)

    def point(self, x, y, z):
        for _ in range(self.k):
            x, z = -z, x
        n = self.plot
        return self.base.point(x + (n if self.k in (1, 2) else 0), y,
                               z + (n if self.k in (2, 3) else 0))


def _dims(m):
    x0, x1 = m['body_x']
    z0, z1 = m['body_z']
    ux0, ux1 = m['usable']
    if min(x0, z0) < ux0 or max(x1, z1) > ux1:
        raise ValueError(f'lava house body x {x0}..{x1}, z {z0}..{z1} does not fit the usable '
                         f'area {ux0}..{ux1}')
    return x0, x1, z0, z1


def footprint(m, p):
    x0, x1, z0, z1 = _dims(m)
    return _Turn(Canvas(None, roles=None), m['turn'], m['plot']).box(x0, x1, z0, z1)


def build(c, m, p):
    x0, x1, z0, z1 = _dims(m)
    t = _Turn(c, m['turn'], m['plot'])
    g = 0
    S = p.storey                                        # 6: storey height
    upper = g + S * (m['storeys'] - 1)                  # upper storey walks here (y 6)
    top = g + S * m['storeys'] - 1                      # top wall row (y 11)
    deck = (top - 1, top)                               # roof deck rows (y 10..11), 2 thick (USER)
    ix0, ix1, iz0, iz1 = x0 + 1, x1 - 1, z0 + 1, z1 - 1
    cy, dy, ry, ly = m['cauldron_y'], m['drip_y'], m['root_y'], m['lava_y']
    rows = [tuple(r) for r in m['rows_x']]
    rz0, rz1 = m['row_z']
    hole_y = tuple(m['hole_y'])
    aisle_c = tuple(m['aisle_c'])
    hole_back = rz1 + 1                                 # curb / railing across the strips' back ends
    drow = (upper - p.slab, upper - 1)                  # upper slab rows y 4..5

    # ---- shell: walls y 0..11, floor, 2-thick upper slab, 2-thick roof deck
    for x, z in P.perimeter(x0, x1, z0, z1):
        t.put(x, g - 1, z, 'base')
        t.fill(x, g, z, x, top, z, 'wall')
    t.fill(ix0, g - 1, iz0, ix1, g - 1, iz1, 'floor')            # on the pad's cobblestone (y -2)
    for y in drow:                                                # upper slab, 2 thick (USER)
        t.fill(ix0, y, iz0, ix1, y, iz1, 'wall')
    for y in deck:                                                # roof deck, 2 thick (USER)
        t.fill(ix0, y, iz0, ix1, y, iz1, 'wall')
    for x in range(ix0, ix1 + 1):                                 # upper floor finish: dripstone block
        for z in range(iz0, iz1 + 1):
            t.put_block(x, drow[1], z, 'dripstone_block')
    # ---- accents (style "lava house") and base course
    P.band(t, x0, x1, z0, z1, g, 'base')
    for y in drow:                                                # A: 2-row band at the upper slab
        P.band(t, x0, x1, z0, z1, y, 'accent_a')
    P.band(t, x0, x1, z0, z1, top, 'accent_b')                    # B: eaves course
    # ---- lava columns: cauldron, ONE pointed dripstone, root block, source
    columns = []
    a, b, mod, lt = m['fill_rule']
    for rx0, rx1 in rows:
        for x in range(rx0, rx1 + 1):
            for z in range(rz0, rz1 + 1):
                if (a * x + b * z) % mod < lt:
                    t.put_block(x, cy, z, 'lava_cauldron', level=3, fill='fill')
                else:
                    t.put_block(x, cy, z, 'cauldron')
                t.put_block(x, dy, z, 'pointed_dripstone', direction='down')
                t.put_block(x, ry, z, 'dripstone_block')
                t.put_block(x, ly, z, 'lava')
                for y in hole_y:                                  # viewing hole through the upper slab
                    t.remove(x, y, z)
                columns.append((x, z))
    # ---- curb: 1-block ring round each lava strip at y 3 (front ends: the front wall)
    curb = []
    for rx0, rx1 in rows:
        for x in range(rx0 - 1, rx1 + 2):
            for z in range(rz0, hole_back + 1):
                if rx0 <= x <= rx1 and z <= rz1:
                    continue
                t.put_block(x, ly, z, m['curb'])
                curb.append((x, z))
    # ---- stair along the back wall: 1 wide, climbing +x
    sz, sx0 = iz1, m['stair_x0']
    stair = []
    for k in range(S):
        x = sx0 + k
        for y in range(g, k):                                     # solid dripstone core under the tread
            t.put_block(x, y, sz, 'dripstone_block')
        t.put(x, k, sz, 'trim_stairs', facing='+x')
        stair.append((x, k, sz))
        for y in (k + 1, k + 2):                                  # 2 clear rows of headroom
            if y in drow and t.get(x, y, sz) is not None:
                t.remove(x, y, sz)
    for k in range(S):                                            # 2-thick or open, never a shelf
        x = sx0 + k
        have = [y for y in drow if t.get(x, y, sz) is not None]
        if len(have) == 1 and t.get(x, have[0], sz).name != t.R('trim_stairs'):
            t.remove(x, have[0], sz)
    well = [(sx0 + k, sz) for k in range(S) if t.get(sx0 + k, drow[1], sz) is None]
    # ---- upper-storey railings (stone-brick wall, y 6) and dripstone corner posts
    posts = [(ix0, rz0), (ix1, rz0), (ix0, hole_back), (ix1, hole_back)]
    rails = set()
    for x in (aisle_c[0], aisle_c[1], ix0, ix1):
        for z in range(rz0, hole_back + 1):
            rails.add((x, z))
    for x in list(range(ix0, aisle_c[0] + 1)) + list(range(aisle_c[1], ix1 + 1)):
        rails.add((x, hole_back))
    top_tread = (stair[-1][0], stair[-1][2])
    for hx, hz in well:                                           # rail every floor cell beside the well
        for dx, dz in NB4:
            q = (hx + dx, hz + dz)
            if (q not in well and q != top_tread and ix0 <= q[0] <= ix1 and iz0 <= q[1] <= iz1
                    and t.get(q[0], drow[1], q[1]) is not None):
                rails.add(q)
    rails -= set(posts)
    for x, z in rails:
        t.put(x, upper, z, 'rail')
    for x, z in posts:
        t.put_block(x, upper, z, 'dripstone_block')
        for k in range(m['corner_stalag_h']):
            t.put_block(x, upper + 1 + k, z, 'pointed_dripstone', direction='up')
    # ---- back-room dripstone dressing and lanterns
    for floor, bench, stal in ((g, m['bench_ground'], m['stalag_ground']),
                               (upper, m['bench_upper'], m['stalag_upper'])):
        for x, z in bench:
            t.put_block(x, floor, z, 'dripstone_block')
        for x, z, h in stal:
            for k in range(h):
                t.put_block(x, floor + k, z, 'pointed_dripstone', direction='up')
    for x, y, z in list(map(tuple, m['lanterns_ground'])) + list(map(tuple, m['lanterns_upper'])):
        t.put(x, y, z, 'lantern', hanging=True)
    # ---- smelting hall in the ground back room (see the module docstring)
    hall = _hall(t, m, g)
    # ---- optional portal-room overlay (upper storey back room; off unless m['portal'])
    portal = None
    if m.get('portal'):
        portal = PR.build(t, m, upper, drow, (ix0, ix1, iz0, iz1), stair, well)
    # ---- front door: iron double door, iron-bar transom, chiseled lintel, B jambs
    dxs = tuple(m['door_x'])
    for y in range(m['door_h']):
        t.put(dxs[0] - 1, y, z0, 'accent_b')
        t.put(dxs[1] + 1, y, z0, 'accent_b')
    for x in dxs:
        t.remove(x, g, z0)
        t.remove(x, g + 1, z0)
        t.put(x, m['door_h'] - 1, z0, 'bars')
        t.put(x, m['door_h'], z0, 'feature')
    t.door(dxs[0], g, z0, 'door', facing='-z', hinge='left')
    t.door(dxs[1], g, z0, 'door', facing='-z', hinge='right')
    # lanterns either side of the door on brackets (upside-down stairs) over the lane:
    # the lane is the ward's, so nothing stands there below y = overhead
    for x in m['door_lamps']:
        t.put(x, m['lamp_bracket_y'], z0 - 1, 'trim_stairs', facing='+z', half='top')
        t.put(x, m['lamp_bracket_y'] - 1, z0 - 1, 'lantern', hanging=True)
    # ---- windows: iron bars everywhere (lava glow shows through)
    wy = [g + p.win_up + k for k in range(p.win_h)]               # ground y 1..2
    uy = [upper + p.win_up + k for k in range(p.win_h)]           # upper y 7..8
    for xs in (x0, x1):
        for z in m['ground_win_z']:
            for y in wy:
                t.put(xs, y, z, 'bars', axis='z')
        for wz0, wz1 in m['up_win_side']:
            for z in range(wz0, wz1 + 1):
                for y in uy:
                    t.put(xs, y, z, 'bars', axis='z')
                t.put(xs, uy[-1] + 1, z, 'feature')
            for y in uy:                                           # A: jambs
                t.put(xs, y, wz0 - 1, 'accent_a')
                t.put(xs, y, wz1 + 1, 'accent_a')
    fb0, fb1 = m['up_win_fb']
    for zs in (z0, z1):
        for x in range(fb0, fb1 + 1):
            for y in uy:
                t.put(x, y, zs, 'bars')
            t.put(x, uy[-1] + 1, zs, 'feature')
        for y in uy:
            t.put(fb0 - 1, y, zs, 'accent_a')
            t.put(fb1 + 1, y, zs, 'accent_a')
    # ---- hipped roof, then the heat vent: grate in the deck, stack over it
    roof_top = P.hip_roof(t, x0, x1, z0, z1, top + 1, overhang=m['roof_overhang'])
    vx0, vx1 = m['vent_x']
    vz = m['vent_z']
    y_top = m['vent_top']
    for x in (vx0, vx1):
        t.put(x, deck[0], vz, 'bars')                              # ceiling grate over the vent
        t.fill(x, deck[1], vz, x, y_top, vz, 'wall')               # stack masonry
    t.put(vx1, y_top + 1, vz, 'wall')                              # the second cell's cap: solid
    t.put(vx0, y_top + 1, vz, 'trim_slab')                         # the first cell's cap (the fire takes its place)
    opts = P.chimney_opts(p, m)                                    # campfire faces as the ward's other
    opts['facing'] = [d for d in ('+x', '-x', '+z', '-z')           # chimneys do: undo the turn
                      if t.dir(d) == opts.get('facing', '-z')][0]
    fire = P.chimney_fire(t, vx0, vz, y_top + 1, opts)
    # ---- self-checks
    report, ok = check(t, m, dict(columns=columns, curb=curb, stair=stair, well=well,
                                  rails=rails, drow=drow, upper=upper, hole_y=hole_y, g=g, hall=hall,
                                  inner=(ix0, ix1, iz0, iz1)))
    if portal:
        report = report + portal['report']
        ok &= portal['ok']
    if not ok:
        raise ValueError('lava house checks failed:\n  ' + '\n  '.join(report))
    T = lambda x, y, z: t.point(x, y, z)                           # noqa: E731  own frame -> base frame
    cell = lambda x, z: t.cell(x, z)                               # noqa: E731
    mid = (x0 + x1 + 1) / 2
    xr = rows[1][0]
    return dict(
        footprint=footprint(m, p), g=g, upper=upper, top=top, ridge=roof_top,
        box=t.box(x0, x1, z0, z1), interior=t.box(ix0, ix1, iz0, iz1),
        columns=[cell(x, z) for x, z in columns], curb=[cell(x, z) for x, z in curb],
        hole=[cell(x, z) for x, z in well], rows=[t.box(r0, r1, rz0, rz1) for r0, r1 in rows],
        door=(cell(dxs[0], z0), cell(dxs[1], z0)), vent=[cell(x, vz) for x in (vx0, vx1)],
        fire=None if fire is None else (cell(fire[0], fire[2])[0], fire[1], cell(fire[0], fire[2])[1]),
        stack_top=y_top + 1, turn=m['turn'], checks=report,
        portal=None if not portal else _portal_info(portal, m, upper, T, cell),
        hall=dict(box=t.box(m['smelt_x0'] - 1, m['smelt_out_chest'][0], m['smelt_row_z'] - 1, iz1),
                  furnaces=[T(u['x'] + .5, hall['fy'] + .5, hall['rz'] + .5) for u in hall['units']],
                  ore=[T(u['x'] + .5, hall['fy'] + 2.5, hall['rz'] + .5) for u in hall['units']],
                  fuel=[T(u['x'] + 1.5, hall['fy'] + 1.5, hall['rz'] + .5) for u in hall['units']],
                  chain=T(hall['x0'] + 3.0, hall['fy'] - 0.5, hall['cz'] + .5),
                  out=T(hall['out'][0] + .5, hall['out'][1] + .5, hall['out'][2] + .5),
                  stand=T(hall['out'][0] + .5, 0, hall['rz'] + .5),
                  hoppers=hall['hoppers'], chests=hall['chests'], blocks=hall['blocks']),
        at=T(mid, g + 3.0, z0),
        accents=[
            ('Iron double door, iron-bar transom, chiseled lintel', T(dxs[1], g + 1.2, z0), 'right'),
            ('Lanterns on brackets beside the door', T(m['door_lamps'][1] + .5, 4.4, z0 - 1), 'left'),
            ('{A} band at the upper slab, y 4..5', T(x0 + 3.0, upper - 1.0, z0), 'right'),
            ('Upper windows: iron bars, {A} jambs', T(m['up_win_fb'][0] + 1.0, uy[0] + 0.8, z0), 'right'),
            ('Ground windows: iron bars', T(x0, wy[0] + 0.8, m['ground_win_z'][0] + .5), 'right'),
            ('{B} eaves course, y 11', T(x1 - 1.5, top + 0.5, z0), 'left'),
            ('Hipped deepslate-tile roof', T(x0 + 3.5, top + 2.0, z0 + 3.5), 'left'),
            ('Heat-vent stack: trapdoor-ring chimney', T(vx0 + 0.5, y_top + 1.4, vz + 0.5), 'left'),
            ('Cobblestone base course', T(x0 + 2.5, g + 0.5, z1), 'right'),
            ('Lava strip (y 3) in a polished-deepslate curb', T(xr + 1.0, ly + 1.0, rz0 + 2.5), 'left'),
            ('Viewing hole and railing', T(aisle_c[1] + .5, upper + 1.0, rz0 + 1.5), 'right'),
            ('Cauldron rows: 2 x 10', T(xr + 1.0, cy + 0.5, rz0 + 2.5), 'right'),
            ('Stair along the back wall', T(sx0 + 2.5, 2.5, sz + 0.5), 'right'),
            ('Smelting hall: furnaces and blast furnaces on hoppers', T(hall['x0'] + 3.0, hall['fy'] + 0.5, hall['rz'] + .5), 'right')],
        extra=dict(vent_cap=(vx0, y_top + 1, vz), stalag=m['stalag_ground']))


def _portal_info(pr, m, upper, T, cell):
    """Plot-frame points of the portal overlay for views and labels."""
    pm = m['portal']
    fx0, yb, fz, fx1, top = pr['frame']
    return dict(
        frame=(fx0, yb, fz, fx1, top), blocks=len(pr['placed']), checks=pr['report'],
        centre=T((fx0 + fx1 + 1) / 2, yb + 3.0, fz + .5),
        bottom=T((fx0 + fx1 + 1) / 2, yb + .5, fz + .5),
        top=T((fx0 + fx1 + 1) / 2, top + .5, fz + .5),
        column=T(fx0 + .5, yb + 2.5, fz + .5),
        approach=T((fx0 + fx1 + 1) / 2, upper, fz - .5), back=T((fx0 + fx1 + 1) / 2, upper, fz + 1.5),
        corridor=T(fx1 + 1.5, upper, fz + .5),
        work=T(pm['work_x'] + .5, upper + 1.0, (pm['work_z'][0] + pm['work_z'][1]) / 2 + .5),
        smith=T(pm['work_x'] + .5, upper + 1.0, pm['work_z'][0] + .5),
        craft=T(pm['work_x'] + .5, upper + 1.0, pm['work_z'][0] + 1.5),
        barrels=T(pm['work_x'] + .5, upper + 1.5, pm['work_z'][1] + .5),
        drop_barrel=T(pm['barrel'][0] + .5, upper + 1.0, pm['barrel'][1] + .5),
        drop_hopper=T(pm['barrel'][0] + .5, upper - .5, pm['barrel'][1] + .5),
        chest=T(pm['chest'][0] + .5, upper - .5, pm['chest'][1] + .5),
        stand=T(pm['stand'][0] + .5, upper + 1.0, pm['stand'][1] + .5),
        slab=T(pm['frame_x'][0] + .5, yb - .5, pm['frame_z'] + .5),
        cells=dict(approach=[cell(x, pm['frame_z'] - 1) for x in range(pm['frame_x'][0] + 1, pm['frame_x'][1])],
                   exit=[cell(x, pm['frame_z'] + 1) for x in range(pm['frame_x'][0] + 1, pm['frame_x'][1])],
                   corridor=cell(pm['frame_x'][1] + 1, pm['frame_z']),
                   work=[cell(pm['work_x'], z) for z in range(pm['work_z'][0], pm['work_z'][1] + 1)],
                   barrel=cell(*pm['barrel']), chest=cell(*pm['chest']), stand=cell(*pm['stand']),
                   frame=[cell(x, pm['frame_z']) for x in range(pm['frame_x'][0], pm['frame_x'][1] + 1)]))


def _hall(t, m, g):
    """Smelting hall, own frame. Returns the cells for checks and labels."""
    x0, rz, cz, fy = m['smelt_x0'], m['smelt_row_z'], m['smelt_chain_z'], m['smelt_furnace_y']
    kinds = m['smelt_kinds']
    units, hoppers, chests = [], 0, 0
    for i, kind in enumerate(kinds):
        x = x0 + 2 * i
        t.put_block(x, fy, rz, kind, facing='-z')                  # furnace, front to the aisle
        t.put_block(x, fy + 1, rz, 'hopper', facing='down')        # ore hopper -> input slot
        t.put_block(x, fy + 2, rz, 'chest', facing='-z')           # ore-in chest
        t.put_block(x + 1, fy, rz, 'hopper', facing='-x')          # side hopper -> fuel slot
        t.put_block(x + 1, fy + 1, rz, 'chest', facing='-z')       # fuel chest (lava buckets)
        t.put_block(x, fy - 1, rz, 'hopper', facing='+z')          # output hopper under the furnace
        hoppers += 3
        chests += 2
        units.append(dict(x=x, kind=kind))
    last = x0 + 2 * len(kinds) - 1
    for x in range(x0, last + 1):                                  # output chain, +x
        t.put_block(x, fy - 1, cz, 'hopper', facing='+x')
        hoppers += 1
    ox, oy, oz = m['smelt_out_chest']
    t.put_block(ox, oy, oz, 'chest', facing='-z')                  # ingot-out chest
    chests += 1
    return dict(units=units, x0=x0, last=last, rz=rz, cz=cz, fy=fy, out=(ox, oy, oz),
                hoppers=hoppers, chests=chests, blocks=len(kinds) + hoppers + chests)


def _check_hall(t, m, d, seen, name):
    """Smelting hall: furnace placement, fuel / ore / output paths, chest access."""
    h = d['hall']
    rz, cz, fy, ox = h['rz'], h['cz'], h['fy'], h['out']
    reach = m['smelt_reach']
    ok, out = True, []

    def blk(x, y, z):
        return t.get(x, y, z)

    def is_(x, y, z, nm, facing=None):
        b = blk(x, y, z)
        return b is not None and b.name == nm and (facing is None or b.get('facing') == facing)
    bad = []
    for u in h['units']:
        x = u['x']
        if not is_(x, fy, rz, u['kind'], t.dir('-z')) or not ((x, rz - 1) in seen):
            bad.append(('furnace', x))
        if not is_(x, fy - 1, rz, 'hopper', t.dir('+z')) or not is_(x, fy - 1, cz, 'hopper', t.dir('+x')):
            bad.append(('output', x))
        if not is_(x, fy + 1, rz, 'hopper', 'down') or not is_(x, fy + 2, rz, 'chest', t.dir('-z')):
            bad.append(('ore', x))
        if not is_(x + 1, fy, rz, 'hopper', t.dir('-x')) or not is_(x + 1, fy + 1, rz, 'chest', t.dir('-z')):
            bad.append(('fuel', x))
        if blk(x + 1, fy - 1, rz) is None or blk(x + 1, fy - 1, rz).name == 'hopper':
            bad.append(('leak', x))             # a hopper under the fuel hopper would drain the fuel
    out.append(f'smelting hall: {len(h["units"])} furnaces ({sum(u["kind"] == "blast_furnace" for u in h["units"])} blast), '
               f'each facing the aisle with a clear walkable cell in front; ore chest -> down hopper -> furnace, '
               f'fuel chest -> side hopper -> fuel slot, output hopper -> chain; bad {bad}')
    ok &= not bad and len(h['units']) >= 1
    chain = [x for x in range(h['x0'], h['last'] + 1) if is_(x, fy - 1, cz, 'hopper', t.dir('+x'))]
    end = is_(*h['out'], 'chest', t.dir('-z')) and h['out'] == (h['last'] + 1, fy - 1, cz)
    nothing_above = all(blk(x, fy, cz) is None for x in range(h['x0'], h['last'] + 1))
    out.append(f'output chain: {len(chain)} hoppers x {h["x0"]}..{h["last"]} all pointing along the row into the '
               f'ingot-out chest {h["out"]}: {end}; nothing above the chain to leak into it: {nothing_above}')
    ok &= len(chain) == h['last'] - h['x0'] + 1 and end and nothing_above
    chests = [(u['x'], fy + 2, rz) for u in h['units']] + [(u['x'] + 1, fy + 1, rz) for u in h['units']] + [h['out']]
    inaccessible = []
    for cx, cy, cz_ in chests:
        stand = (cx, cz_ - 1)                       # chest faces -z: the cell in front
        eye = (cx + .5, 1.62, cz_ - .5)
        dist = ((eye[0] - cx - .5) ** 2 + (eye[1] - cy - .5) ** 2 + (eye[2] - cz_ - .5) ** 2) ** .5
        front_air = blk(cx, cy + 1, cz_) is None        # a chest opens only with air above it
        if stand not in seen or dist > reach or not front_air:
            inaccessible.append((cx, cy, cz_))
    merged = [(a, b) for a in chests for b in chests if a < b and a[1] == b[1] and a[2] == b[2]
              and abs(a[0] - b[0]) == 1]
    out.append(f'chests: {len(chests)} (ore-in {len(h["units"])}, fuel {len(h["units"])}, ingot-out 1) all with a '
               f'reachable standing cell in front, air above (so it opens) and within {reach} blocks: inaccessible '
               f'{inaccessible}; neighbouring chests that would merge into doubles: {len(merged)}')
    ok &= not inaccessible and not merged
    return out, ok


def check(t, m, d):
    """Mechanics, access and fire-safety checks (lava_house.py check); returns
    (report lines, ok). All in the form's own frame."""
    g, upper, drow, hole_y = d['g'], d['upper'], d['drow'], d['hole_y']
    ix0, ix1, iz0, iz1 = d['inner']
    cy, dy, ry, ly = m['cauldron_y'], m['drip_y'], m['root_y'], m['lava_y']
    cols, curb, stair, well = d['columns'], d['curb'], d['stair'], d['well']
    out, ok = [], True

    def name(x, y, z):
        bl = t.get(x, y, z)
        return bl.name if bl else None

    bad = []
    for x, z in cols:
        drips = [y for y in range(cy + 1, ly) if name(x, y, z) == 'pointed_dripstone']
        good = (name(x, ly, z) == 'lava' and ly == ry + 1 and name(x, ry, z) == 'dripstone_block'
                and drips == [dy] and dy == ry - 1
                and name(x, cy, z) in ('cauldron', 'lava_cauldron')
                and 1 <= dy - cy <= m['drip_reach'])
        if not good:
            bad.append((x, z))
    out.append(f'columns: {len(cols)}, bad {bad}; cauldron y {cy} / dripstone y {dy} / root y {ry} / '
               f'lava y {ly}; tip -> cauldron {dy - cy} block(s) (limit {m["drip_reach"]})')
    ok &= len(cols) == 20 and not bad
    leaks = []
    for x, z in cols:
        below = t.get(x, ly - 1, z)
        sides = [name(x + dx, ly, z + dz) for dx, dz in NB4]
        if below is None or below.name == 'lava' or any(n is None for n in sides):
            leaks.append((x, z))
    out.append(f'lava sources with an open side or bottom: {len(leaks)} {leaks[:5]}; curb cells '
               f'{len(curb)}')
    ok &= not leaks

    def walk0(x, z):
        return ix0 <= x <= ix1 and iz0 <= z <= iz1 and name(x, g, z) is None and name(x, g + 1, z) is None
    seen, todo = set(), deque([(m['door_x'][0], iz0)])
    while todo:
        q = todo.popleft()
        if q in seen or not walk0(*q):
            continue
        seen.add(q)
        todo.extend((q[0] + dx, q[1] + dz) for dx, dz in NB4)
    lonely = [(x, z) for x, z in cols if not any((x + dx, z + dz) in seen for dx, dz in NB4)]
    under = [(x, z) for x, z in curb if any(name(x, y, z) is not None for y in range(g, ly))]
    out.append(f'ground: {len(seen)} walkable cells reachable from the door; cauldrons not touching a '
               f'reachable aisle: {len(lonely)}; curb cells without clear y {g}..{ly - 1} under them: '
               f'{len(under)}')
    ok &= not lonely and not under

    def walk6(x, z):
        return (ix0 <= x <= ix1 and iz0 <= z <= iz1 and name(x, upper, z) is None
                and name(x, upper + 1, z) is None and name(x, upper - 1, z) is not None)
    sx, _, sz = stair[-1]
    seen6, todo = set(), deque([(sx + 1, sz)])
    while todo:
        q = todo.popleft()
        if q in seen6 or not walk6(*q):
            continue
        seen6.add(q)
        todo.extend((q[0] + dx, q[1] + dz) for dx, dz in NB4)
    cset = set(cols)
    open_hole = [q for q in cset if any(name(q[0], y, q[1]) is not None for y in list(hole_y) + [upper])]
    unrailed = [(x, z) for x, z in cset for dx, dz in NB4
                if (x + dx, z + dz) not in cset and name(x + dx, upper, z + dz) is None]
    hot = [q for q in seen6 if any((q[0] + dx, q[1] + dz) in cset for dx, dz in NB4)]
    out.append(f'upper: {len(seen6)} walkable cells reachable from the stair top; viewing-hole cells '
               f'not open: {len(open_hole)}; hole edges without a railing: {len(unrailed)}; walkable '
               f'cells beside a hole: {len(hot)}')
    ok &= not open_hole and not unrailed and not hot
    gap = min(max(abs(h[0] - x), abs(h[1] - z)) - 1 for h in well for x, z in cols)
    stair_cells = {(x, z) for x, _, z in stair}
    open_edge = [q for q in seen6 if q not in stair_cells and
                 any((q[0] + dx, q[1] + dz) in well for dx, dz in NB4)]
    fx, _, fz = stair[0]
    out.append(f'stairwell: solid cells to the nearest hole / lava column {gap} (need >= '
               f'{m["well_gap"]}); walkable cells beside the opening without a railing '
               f'{len(open_edge)}; stair foot reachable: {(fx - 1, fz) in seen}')
    ok &= gap >= m['well_gap'] and not open_edge and (fx - 1, fz) in seen
    lava = [p for p, bl in t.world.blocks.items() if bl.name in ('lava', 'lava_cauldron')]
    flam = [(p, bl.name) for p, bl in t.world.blocks.items()
            if any(f in bl.name for f in FLAMMABLE) and
            any(max(abs(p[i] - q[i]) for i in range(3)) <= m['fire_range'] for q in lava)]
    out.append(f'flammable within {m["fire_range"]} of lava: {len(flam)} {flam[:3]}')
    ok &= not flam
    h_out, h_ok = _check_hall(t, m, d, seen, name)
    return out + h_out, ok and h_ok


def counts(world):
    """Block counts of a World (upper door halves not counted twice)."""
    c = Counter()
    for _, bl in world.items():
        if bl.name.endswith('_door') and bl.get('half') == 'upper':
            continue
        c[bl.name] += 1
    return c
