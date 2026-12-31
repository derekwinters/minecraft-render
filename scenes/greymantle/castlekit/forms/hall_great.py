"""Hall form 'great_hall' (kit.great_hall): one double-height storey with
its accents as horizontal BANDS and WINDOW SURROUNDS.

length x depth walls `storeys` storeys of the style high, open to the roof;
a base course, an accent (A) sill course at y 1 and eaves course at the wall
head; tall windows (win_y.., win_h rows) with A surrounds front and back at
the `windows` offsets; plain buttresses (buttress_h rows, a trim stair cap)
front and back at the `buttresses` offsets; a double door with a lintel and
torches in the `door` gable ('+x' or '-x'); a steep roof along x with eaves
and verges; gable windows with A surrounds at both ends; two chimney stacks
by the back wall (one at the +x end, one over the fire at chimney_x), each
with the style's chimney fire (a lit campfire in the flue) when it is on.

Frame: the plot's own, y 0 = the walking level; the hall's corner at
`offset`."""
from .. import parts as P

KIND = 'hall'
NAME = 'great_hall'


def _box(m):
    x0, z0 = m['offset']
    return x0, x0 + m['length'] - 1, z0, z0 + m['depth'] - 1


def footprint(m, p):
    x0, x1, z0, z1 = _box(m)
    return (x0 - 1, x1 + 1, z0 - 1, z1 + 1)


def build(c, m, p):
    x0, x1, z0, z1 = _box(m)
    g = 0
    top = g + m['storeys'] * p.storey - 1
    P.shell(c, x0, x1, z0, z1, g, top, 'wall')
    c.clear(x0 + 1, top, z0 + 1, x1 - 1, top, z1 - 1)        # no cap: open to the roof
    P.band(c, x0, x1, z0, z1, g, 'base')
    P.band(c, x0, x1, z0, z1, g + 1, 'accent_a')              # sill course
    P.band(c, x0, x1, z0, z1, top, 'accent_a')                # eaves course
    wh = m['win_h']
    wy0, wy1 = g + m['win_y'], g + m['win_y'] + wh            # glass rows, head at wy1
    for dx in m['windows']:
        x = x0 + dx
        for zf in (z0, z1):
            P.window(c, x, wy0, zf, h=wh)
            for y in range(wy0, wy1):
                c.put(x - 1, y, zf, 'accent_a')
                c.put(x + 1, y, zf, 'accent_a')
            for xx in (x - 1, x, x + 1):
                c.put(xx, wy1, zf, 'accent_a')
    bh = m['buttress_h']
    for dx in m['buttresses']:                                # plain buttresses
        x = x0 + dx
        for zb, f in ((z0 - 1, '+z'), (z1 + 1, '-z')):
            c.fill(x, g, zb, x, g + bh - 1, zb, 'wall')
            c.put(x, g, zb, 'base')
            c.put(x, g + bh, zb, 'trim_stairs', facing=f)
    door = m['door']
    zm = (z0 + z1) // 2
    xd, sx = (x1, 1) if door == '+x' else (x0, -1)
    P.door_pair(c, xd, g, zm, 'z', door, ('right', 'left') if sx > 0 else ('left', 'right'))
    tw = '-x' if sx > 0 else '+x'
    P.torch(c, xd + sx, g + 2, zm - 1, tw)
    P.torch(c, xd + sx, g + 2, zm + 2, tw)
    ridge = P.steep_gable(c, x0, x1, z0, z1, top + 1, 'x', 'wall', eaves=1, verge=1)
    P.band(c, x0, x1, z0, z1, top, 'accent_a')          # the roof's eaves row filled the gables
    for xg in (x0, x1):                                  # gable windows with surrounds
        for z in (zm, zm + 1):
            P.window(c, xg, top + 2, z, h=3, axis='z')
        for y in range(top + 2, top + 5):
            c.put(xg, y, zm - 1, 'accent_a')
            c.put(xg, y, zm + 2, 'accent_a')
        for z in range(zm - 1, zm + 3):
            c.put(xg, top + 5, z, 'accent_a')
    ch = P.chimney_opts(p, m)
    fires = [P.chimney_stack(c, [(xs, z1 - 1)], top + 1, ridge + 1, ch)   # chimney stacks
             for xs in (x1 - 3, x0 + m['chimney_x'])]
    w0 = m['windows'][0]
    return dict(
        footprint=footprint(m, p), at=(x0 + 4.5, top, z0), top=top, ridge=ridge,
        box=(x0, x1, z0, z1), door=(xd, zm), fires=[f for f in fires if f],
        accents=[('Sill band ({A})', (x0 + 11.5, g + 1.5, z0), 'left'),
                 ('Eaves band ({A})', (x0, top + 0.5, z0 + 2.5), 'right'),
                 ('Window surrounds ({A})', (x0 + w0 + 1.5, g + 5.5, z0), 'right'),
                 ('Stone buttresses', (x0 + 4.5, g + 4.5, z0 - 1), 'right'),
                 ('Steep slate roof', (x0 + 6, ridge - 3, z0 + 2), 'right')])
