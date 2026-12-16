"""Portal-room overlay for the lava house form 'cauldron_hall' (an option, off by default).

It is switched on by a `portal` measurement (see the "portal_room" variant in
buildings/lava_house.json); without it the lava house is exactly as before. Own frame of the
form (door at z = body_z[0], y 0 = ground walking level, upper storey walks at y 6).

Where it goes, and why not on the ground floor: the smelting hall fills the ground back room
(furnace row z 10, output chain z 11 sunk in the floor layer y -1, stair along z 12), so the
only free ground cells are the working aisle z 9 and the side columns x 3 and x 12. The 4 x 5
frame (bottom row sunk in the floor slab, headroom y 0..2, approach cells on both sides) does
not fit there, and in the cauldron hall it would cut the 4-wide central aisle. The upper
storey's back room is free: the frame stands across it with its bottom row sunk in the upper
slab's top row (y 5), the portal walks at y 6, and everything is above the ground floor, so no
lava, cauldron, curb, furnace, hopper or stair cell changes.

The overlay only places blocks at y >= bottom_y (the upper slab's top row and above). It checks
itself (see `build`'s report): frame blocks, slab under the frame intact, headroom, both sides of
the frame reachable from the stair top, nothing that was reachable before is cut off, the stair
and the stairwell untouched.
"""
from collections import deque

NB4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


def _reach(t, m, upper, inner, start, head):
    """Walkable upper-storey cells reachable from `start` (own frame): the cell is open at
    y upper (and the one above) and has floor under it."""
    ix0, ix1, iz0, iz1 = inner

    def ok(x, z):
        return (ix0 <= x <= ix1 and iz0 <= z <= iz1 and t.get(x, upper, z) is None
                and t.get(x, upper + 1, z) is None and t.get(x, upper - 1, z) is not None)
    seen, todo = set(), deque([start])
    while todo:
        q = todo.popleft()
        if q in seen or not ok(*q):
            continue
        seen.add(q)
        todo.extend((q[0] + dx, q[1] + dz) for dx, dz in NB4)
    return seen


def build(t, m, upper, drow, inner, stair, well):
    """Place the portal room on canvas t. Returns dict(report=[...], ok=bool, cells=...)."""
    pm = m['portal']
    fx0, fx1 = pm['frame_x']
    fz = pm['frame_z']
    yb = pm['bottom_y']
    top = yb + pm['frame_h'] - 1
    start = (stair[-1][0] + 1, stair[-1][2])            # step-off from the top tread
    before = _reach(t, m, upper, inner, start, pm['headroom'])
    slab_under = [t.get(x, yb - 1, fz) is not None for x in range(fx0, fx1 + 1)]
    placed = {}                                          # (x, y, z) -> block id, for the report

    def put(x, y, z, name, **props):
        t.put_block(x, y, z, name, **props)
        placed[(x, y, z)] = name
    for x in range(fx0, fx1 + 1):                        # frame + portal, plane along x
        for y in range(yb, top + 1):
            edge = x in (fx0, fx1) or y in (yb, top)
            put(x, y, fz, 'obsidian' if edge else 'nether_portal', **({} if edge else dict(axis='x')))
    th = pm['threshold']
    for x in range(fx0, fx1 + 1):                        # approach and back exit: floor top row
        for z in (fz - 1, fz + 1):
            if t.get(x, upper, z) is None:               # not under a railing
                put(x, yb, z, th)
    bx, bz = pm['barrel']
    put(bx, yb, bz, 'hopper', facing=pm['hopper_facing'])    # drop-off: barrel on a sunk hopper
    put(bx, upper, bz, 'barrel')
    cx, cz = pm['chest']
    put(cx, yb, cz, 'chest', facing=pm['chest_facing'])      # collection chest, sunk, air above
    for z, name in zip(range(pm['work_z'][0], pm['work_z'][1] + 1), pm['work']):
        put(pm['work_x'], upper, z, name)
    for y in range(upper + 1, upper + pm['barrel_stack']):
        put(pm['work_x'], y, pm['work_z'][1], 'barrel')
    sx, sz = pm['stand']
    put(sx, upper, sz, 'armor_stand', facing='-z')

    after = _reach(t, m, upper, inner, start, pm['headroom'])
    out, ok = [], True
    names = lambda x, y, z: (t.get(x, y, z).name if t.get(x, y, z) else None)   # noqa: E731
    cells = [names(x, y, fz) for x in range(fx0, fx1 + 1) for y in range(yb, top + 1)]
    ob, pt = cells.count('obsidian'), cells.count('nether_portal')
    w, h = fx1 - fx0 + 1, top - yb + 1
    exp_pt = (w - 2) * (h - 2)
    frame_ok = (ob, pt) == (2 * w + 2 * h - 4, exp_pt) and all(slab_under)
    out.append(f'portal room: frame {w} x {h} at x {fx0}..{fx1}, z {fz}, y {yb}..{top}: obsidian {ob}, '
               f'portal blocks {pt}; bottom row sunk in the upper slab, slab y {yb - 1} under it intact: '
               f'{all(slab_under)}; top row under the roof deck (y {top} < {m["storeys"] * 6 - 2})')
    ok &= frame_ok and top < m['storeys'] * 6 - 2
    low = sorted(c for c in after if any(t.get(c[0], y, c[1]) is not None
                                         for y in range(upper, upper + pm['headroom'])))
    out.append(f'upper storey: {len(after)} walkable cells reachable from the stair top, '
               f'{len(low)} without y {upper}..{upper + pm["headroom"] - 1} clear {low[:4]}')
    ok &= not low
    approach = [(x, z) for x in range(fx0 + 1, fx1) for z in (fz - 1, fz + 1)]
    miss = [c for c in approach if c not in after]
    out.append(f'both sides of the portal reachable (approach cells {approach}): missing {miss}')
    ok &= not miss
    occupied = {(x, z) for (x, y, z) in placed if y >= upper}
    cut = sorted(c for c in before - after if c not in occupied)
    out.append(f'cells reachable before the overlay and cut off by it (not occupied by it): {len(cut)} {cut[:4]}')
    ok &= not cut
    key = {'smithing table': (pm['work_x'], pm['work_z'][0]), 'crafting table': (pm['work_x'], pm['work_z'][0] + 1),
           'barrels': (pm['work_x'], pm['work_z'][1]), 'drop-off barrel': (bx, bz), 'collection chest': (cx, cz),
           'armour stand': (sx, sz)}
    unreach = [k for k, (x, z) in key.items()
               if not any((x + dx, z + dz) in after for dx, dz in NB4)]
    out.append(f'work wall, drop-off, chest and armour stand each beside a reachable cell: missing {unreach}')
    ok &= not unreach
    stairs_cells = {(x, z) for x, _, z in stair} | set(well)
    hit = [p for p in placed if (p[0], p[2]) in stairs_cells]
    low_touch = [p for p in placed if p[1] < yb]
    out.append(f'overlay blocks {len(placed)}; on stair or stairwell cells: {len(hit)}; below y {yb} '
               f'(ground floor, lava, hall): {len(low_touch)}')
    ok &= not hit and not low_touch
    return dict(report=out, ok=ok, placed=placed, frame=(fx0, yb, fz, fx1, top), reach=after,
                approach=approach)
