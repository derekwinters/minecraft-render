"""Kitchen form 'kitchen_house_yard': a one-storey stone kitchen house with a
loft and a kitchen yard behind it (vision_modules.kitchen_house on
rooms.kitchen, moved to roles block for block).

Frame: the plot's own: x and z from the plot's -x / -z corner, y 0 = the
walking level. The house's corner sits at `offset`; the plot's border is
left free.

Shell: wall-role walls on a base course, a smooth-stone floor, one 2-thick
floor slab at the loft (planks on top), windows (front, left and back), a
door in the front and back walls at inside column `door_ix` (accent A
surrounds), a steep gable roof along x. The chimney breast stands on the +x
gable (inside the wall, up past the ridge, accent A cap), with one campfire
hearth. Inside: one automatic smoker (smoker, hoppers, chests), counters, a
serving table with a bench, barrels, hay, a composter, a sink; a ladder
through the loft slab up to a worker room (bed, chest, lantern) and a loft
store. Window sills are in accent B. The yard (herb beds with a hurdle, a
woodpile, chopping block, barrels, composter, rain cauldron) takes the
rows behind it, joined by a path from the back door.
"""
from .. import parts as P

KIND = 'kitchen'
NAME = 'kitchen_house_yard'


def _box(m):
    x0, z0 = m['offset']
    return x0, x0 + m['width'] - 1, z0, z0 + m['depth'] - 1


def footprint(m, p):
    x0, x1, z0, z1 = _box(m)
    return (x0, x1, z0, max(z1, max(z for _, z in m['yard']['herbs'] + m['yard']['logs'])))


def build(c, m, p):
    W, D = m['width'], m['depth']
    x0, x1, z0, z1 = _box(m)
    g = 0
    H = p.storey * m['storeys']
    top = g + H - 1
    IW, ID = W - 2, D - 2

    def X(ix):
        return x0 + 1 + ix

    def Z(iz):
        return z0 + 1 + iz

    def pb(ix, y, iz, block, **kw):             # literal block at an inside cell
        c.put_block(X(ix), y, Z(iz), block, **kw)

    def pr(ix, y, iz, role, **kw):              # role block at an inside cell
        c.put(X(ix), y, Z(iz), role, **kw)

    def lantern(ix, iz):
        pr(ix, g + p.clear - 1, iz, 'lantern', hanging=True)

    # ---- shell: walls (the top row is open inside), floor, loft slab, base course
    c.hollow(x0, g, z0, x1, top, z1, 'wall')
    c.clear(x0 + 1, g, z0 + 1, x1 - 1, top, z1 - 1)
    c.fill(x0 + 1, g - 1, z0 + 1, x1 - 1, g - 1, z1 - 1, 'paving')
    rows = p.slab_rows(1)
    for y in rows:
        c.fill(x0 + 1, y, z0 + 1, x1 - 1, y, z1 - 1,
               'timber_planks' if y == rows[-1] else 'floor')
    P.band(c, x0, x1, z0, z1, g, 'base')
    wins = [('front', i) for i in m['windows']['front']] + \
           [('left', i) for i in m['windows']['left']] + \
           [('back', i) for i in m['windows']['back']]
    sills = []
    for face, i in wins:
        x, z = {'front': (X(i), z0), 'back': (X(i), z1), 'left': (x0, Z(i)),
                'right': (x1, Z(i))}[face]
        P.window(c, x, g + p.win_up, z, h=p.win_h, axis='z' if face in ('left', 'right') else 'x')
        sills.append((x, z))
    dx = X(m['door_ix'])
    for z, f in ((z0, '-z'), (z1, '+z')):
        c.door(dx, g, z, 'door', facing=f)
        c.put(dx, g + 2, z, 'feature')
    ridge = P.steep_gable(c, x0, x1, z0, z1, top + 1, 'x', 'wall')
    # ---- big chimney on the +x gable: breast inside, the gable wall up past the ridge
    hz = m['hearth_iz']
    cz = m['chimney_iz']
    for iz in cz:
        for y in range(g - 1, ridge + 2):
            pr(IW - 1, y, iz, 'wall')
            c.put(x1, y, Z(iz), 'wall')
        c.put(x1, ridge + 2, Z(iz), 'trim_slab')
        pr(IW - 1, ridge + 2, iz, 'trim_slab')
    for y in (g, g + 1):                                     # 1-wide fireplace in the breast
        c.remove(X(IW - 1), y, Z(hz))
    pb(IW - 1, g, hz, 'campfire')                            # one cooking fire
    # ---- kitchen room
    b = m['bank_iz']
    s = m['smoker_ix']
    pb(s, g + 1, b, 'smoker', facing='-z', lit=True)         # automatic smoker column
    pb(s, g + 2, b, 'hopper', facing='down')                 # input hopper on top
    pb(s, g + 3, b, 'chest', facing='-z')                    # raw-food chest on it
    pb(s, g, b, 'hopper', facing='-z')                       # output hopper under the smoker
    pb(s, g, b - 1, 'chest', facing='-z')                    # output chest in front
    pb(s, g + 1, b + 1, 'hopper', facing='-z')               # fuel hopper into the back
    pb(s, g + 2, b + 1, 'chest', facing='+z')                # fuel chest on it
    pr(s, g, b + 1, 'wall')                                  # plinth under the fuel hopper
    for ix in (s - 1, s + 1):                                # prep counter either side
        pr(ix, g, b, 'timber_slab', half='top')
    pb(0, g, 0, 'cauldron', level=3, fill='water')           # sink, then a run of counter
    for iz in (1, 2, 3, 4):
        pr(0, g, iz, 'timber_slab', half='top')
    for iz in (1, 2, 3, 4):                                  # long serving table with a bench
        pr(6, g, iz, 'timber_slab', half='top')
        pr(7, g, iz, 'bench', facing='+x')
    pb(6, g + 1, 2, 'cake')
    pb(6, g + 1, 3, 'candle', lit=True)
    pb(9, g, 0, 'composter', level=3, fill='compost')
    for ix, iz in ((9, 4), (9, 5)):                          # food barrels
        pb(ix, g, iz, 'barrel')
    pr(8, g, 5, 'hay')
    lantern(3, 1)
    lantern(8, 2)
    # ---- loft: ladder up the left wall through a hole in the slab
    loft = g + p.floor_level(1)
    lx, lz = 0, ID - 1
    for y in range(g, loft):
        pr(lx, y, lz, 'ladder', wall='-x')
    for y in rows:
        c.remove(X(lx), y, Z(lz))
    pr(lx, loft - 1, lz, 'ladder', wall='-x')
    pr(lx, loft - 2, lz, 'ladder', wall='-x')
    wk = m['worker']
    P.worker_room(c, X(0), Z(0), loft, [tuple(q) for q in wk['walls']], tuple(wk['door']), '+z',
                  tuple(wk['bed']), '-z', tuple(wk['chest']), '+x', tuple(wk['light']), False,
                  clear=p.clear)
    for ix in range(4, 8):                                   # loft store beyond it
        pr(ix, loft, 0, 'hay')
    for ix in range(5, 10):
        pb(ix, loft, ID - 1, 'barrel')
    pb(9, loft, ID - 2, 'barrel')
    pr(5, loft, 1, 'hay')
    # ---- accents: door surrounds (A), window sills (B), chimney cap (A)
    for z in (z0, z1):
        for x in (dx - 1, dx + 1):
            for y in (g, g + 1, g + 2):
                c.put(x, y, z, 'accent_a')
        c.put(dx, g + 2, z, 'accent_a')
    for x, z in sills:
        c.put(x, g, z, 'accent_b')
    cap = ridge + 2
    for iz in cz:
        for x in (x1, X(IW - 1)):
            c.put(x, cap, Z(iz), 'accent_a_slab')
            c.put(x, cap - 1, Z(iz), 'accent_a')
    P.chimney_fire(c, x1, Z(cz[0]), cap, P.chimney_opts(p, m))
    # ---- the kitchen yard behind
    yd = m['yard']
    for x, z in yd['herbs']:
        c.put_block(x, g - 1, z, 'farmland')
        c.put_block(x, g, z, 'carrots' if x % 2 else 'beetroots')
    hx0, hx1 = yd['hurdle_x']
    for x in range(hx0, hx1 + 1):                            # low hurdle round the herb beds
        if x != yd['hurdle_gap']:
            c.put(x, g, yd['hurdle_z'], 'fence')
    for x in (hx0, hx1):
        for z in yd['hurdle_sides']:
            c.put(x, g, z, 'fence')
    for x, z in yd['logs']:
        c.put_block(x, g, z, 'log_pile')
    c.put_block(yd['block'][0], g, yd['block'][1], 'chopping_block')
    for x, z in yd['barrels']:
        c.put_block(x, g, z, 'barrel')
    c.put_block(yd['compost'][0], g, yd['compost'][1], 'composter', level=3, fill='compost')
    c.put_block(yd['cauldron'][0], g, yd['cauldron'][1], 'cauldron', level=3, fill='water')
    c.put(dx, g - 1, z1 + 1, 'path')                         # back-door path to the yard
    c.put(dx, g - 1, z1 + 2, 'path')
    return dict(
        footprint=footprint(m, p), g=g, top=top, ridge=ridge, loft=loft, box=(x0, x1, z0, z1),
        door=(dx + 0.5, g + 1, z0), back_door=(dx + 0.5, g + 1, z1 + 1),
        chimney=(x1 + 0.5, cap, Z(2) + 1.0), windows=sills,
        at=(x0 + W / 2, g + 3.5, z0),
        accents=[('Door surrounds, chimney cap ({A})', (dx - 1 + 0.5, g + 1.5, z0), 'left'),
                 ('Window sills ({B})', (X(m['windows']['front'][0]) + 0.5, g + 0.5, z0), 'left'),
                 ('Big chimney on the gable', (x1 + 0.5, cap, Z(2) + 1.0), 'right'),
                 ('Back door onto the yard', (dx + 0.5, g + 1.0, z1 + 1), 'right'),
                 ('Herb beds and woodpile', (yd['herbs'][0][0] + 0.5, g + 0.5, 12.5), 'right')])
