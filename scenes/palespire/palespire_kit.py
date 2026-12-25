"""Palespire kit: shape helpers shared by every palespire module.

The round single-peak cone spires, stepped pointed openings and rectangle
rings that make a build read as Palespire (see the style README, "What makes
it Palespire"). The castle (castle/castle.py) and the store (store/store.py)
both build from these; nothing here belongs to greymantle or imports from it.

Coordinates (repo rules): x left -> right across the front, y up, z into the
build. Ranges are inclusive.
"""
import roles

OPP = {'-z': '+z', '+z': '-z', '-x': '+x', '+x': '-x'}


def ring(cx0, cx1, cz0, cz1):
    """Cells on the edge of the rectangle, each with the outward direction."""
    out = []
    for x in range(cx0, cx1 + 1):
        for z in range(cz0, cz1 + 1):
            if x in (cx0, cx1) or z in (cz0, cz1):
                if z == cz0:
                    f = '-z'
                elif z == cz1:
                    f = '+z'
                elif x == cx0:
                    f = '-x'
                else:
                    f = '+x'
                out.append((x, z, f))
    return out


STEP = {'+x': (1, 0), '-x': (-1, 0), '+z': (0, 1), '-z': (0, -1)}


def disc(r):
    """(dx, dz) offsets within distance r of the axis cell (r = 0: the axis)."""
    n = int(r)
    return {(dx, dz) for dx in range(-n, n + 1) for dz in range(-n, n + 1)
            if dx * dx + dz * dz <= r * r + 1e-9}


def disc_row(r):
    """One round spire row: [(dx, dz, kind, props)] with kind 'block' or
    'stairs'. An edge cell open on one side, or on three (an arm tip), is a
    stair with its tall back toward the axis; one open on two adjacent sides
    is an outer-corner stair, its remaining quarter toward the axis; the rest
    (and a 1-cell or 1-wide row) are full blocks."""
    cells = disc(r)
    out = []
    for dx, dz in sorted(cells):
        open_ = [d for d, (sx, sz) in STEP.items() if (dx + sx, dz + sz) not in cells]
        if len(open_) == 1:
            out.append((dx, dz, 'stairs', {'facing': OPP[open_[0]]}))
        elif len(open_) == 3:
            shut = next(d for d in STEP if d not in open_)
            out.append((dx, dz, 'stairs', {'facing': shut}))
        elif len(open_) == 2 and open_[0] != OPP[open_[1]]:
            # face the axis along the longer offset; the corner turns along the other
            a, b = sorted(open_, key=lambda d: -abs(dx if d in ('+x', '-x') else dz))
            out.append((dx, dz, 'stairs', {'facing': OPP[a], 'corner': ('outer', OPP[b])}))
        else:
            out.append((dx, dz, 'block', {}))
    return out


def spire(w, cx, cz, y, radii, P, thin=0, finial_h=0):
    """Round spire on the axis (cx, cz) from height y: one row per radius in
    `radii` (see disc_row; an edge cell that the next row covers is a full
    block, so the outline only ever steps in), then `thin` rows of wall blocks and `finial_h`
    rows of the finial. Blocks already there (a neighbouring turret, the
    eaves) are kept. Returns the tip y."""
    for i, r in enumerate(radii):
        above = disc(radii[i + 1]) if i + 1 < len(radii) else set()
        for dx, dz, kind, props in disc_row(r):
            x, z = cx + dx, cz + dz
            if (x, y, z) in w:
                continue
            if kind == 'stairs' and (dx, dz) not in above:
                w.put(x, y, z, P['roof_stairs'], half='bottom', **props)
            else:
                w.put(x, y, z, P['roof'])
        y += 1
    for k in range(thin):
        w.put(cx, y + k, cz, P['roof_wall'])
    y += thin
    for k in range(finial_h):
        w.put(cx, y + k, cz, P['finial'])
    return y + finial_h - 1


def pointed(u0, u1, y0, spring):
    """(u, y) cells of a pointed opening: straight from y0 to spring, then
    stepping in 1 a row on both sides up to a 1-wide apex (odd width)."""
    cells = [(u, y) for u in range(u0, u1 + 1) for y in range(y0, spring + 1)]
    k = 1
    while u0 + k <= u1 - k:
        cells += [(u, spring + k) for u in range(u0 + k, u1 - k + 1)]
        k += 1
    return cells


def weather(w, name, seed, keep=None):
    """Seeded weathering from roles.WEATHERING: swap a share of one block for
    another, low down only where the palette says so. keep(x, y, z), if given,
    must also be true for a block to weather (e.g. outside walls only)."""
    for i, (old, new, share, ymax) in enumerate(roles.WEATHERING.get(name, [])):
        w.replace(old, new, share, seed=seed + i,
                  where=(lambda x, y, z, ymax=ymax: (ymax is None or y <= ymax)
                         and (keep is None or keep(x, y, z))))
