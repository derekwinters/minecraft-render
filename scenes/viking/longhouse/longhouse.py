"""Viking longhouse: the chieftain's hall, centrepiece of the viking village concept.

    python -m blockrender scenes/viking/longhouse/longhouse.py

    out/viking_longhouse_iso_front.png    from the front-left: the long side, the side door, the sweep of the roof
    out/viking_longhouse_iso_rear.png     from the back-right: the far gable and the back slope
    out/viking_longhouse_front.png        front elevation with block rulers
    out/viking_longhouse_cutaway.png      roof lifted off (cut above the wall tops): hearth, benches, posts, high seat
    out/viking_longhouse_plan.png         plan cut at row 2: posts, hearth, benches, beds, stores
    out/viking_longhouse_3d/...           Litematica, structure-block files and the 3D viewer

A design concept: every dimension is an ESTIMATE (no build exists yet).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

import viking_kit as K                                    # noqa: E402
from blockrender import World, render, iso, ortho, L, Style   # noqa: E402

# ---------------------------------------------------------------- dimensions
LENGTH = 29          # ESTIMATE: gable wall to gable wall, along x
WIDTH = 11           # ESTIMATE: long wall to long wall at the middle (odd: one-block ridge)
BOW = 1              # ESTIMATE: each long wall steps in 1 over the last BOW_LEN blocks (bow-sided hall)
BOW_LEN = 5          # ESTIMATE
WALL_TOP = 4         # ESTIMATE: top row of the long walls (sill at y=1, walls y=2..4)
EAVE = 2             # ESTIMATE: eave reach past the long walls; eaves at y=3, 2 above the yard
SHEER = (1, 2)       # ESTIMATE: ridge lift over the last 3 wall blocks and over the gable overhang
SIDE_DOOR_X = 10     # ESTIMATE: the front side door, from the left gable
HEARTH_HALF = 3      # ESTIMATE: long fire 7 long on the centre line
YARD = 4             # ESTIMATE: trodden yard round the hall
EXPORT_OFFSET = (0, 64, 0)   # ESTIMATE: placeholder world corner for the 3D files (no site yet)

X0, Z0 = 0, EAVE     # left gable wall, front wall at its widest; the front eave lands on z = 0
LABEL_SIZE = 24      # view only
SC_ISO = 30          # view only: px per block in the 3D views
SC_ELEV = 34         # view only: px per block in the elevation
OUT = 'out'
STYLE = Style(label_size=LABEL_SIZE, ao=0.30)
STYLE_SKY = Style(label_size=LABEL_SIZE, ao=0.30)


def furnish(w, h):
    zc, xm, x0, x1 = h['zc'], h['xm'], h['x0'], h['x1']
    hw = h['hw']
    K.long_hearth(w, xm, zc, HEARTH_HALF)
    # wall benches in the wide middle of the hall, backs to the walls
    for x in range(x0 + BOW_LEN, x1 - BOW_LEN + 1):
        for s, f in ((-1, '-z'), (1, '+z')):
            z = zc + s * (hw(x) - 1)
            if x == h['door_x'] or (s > 0 and abs(x - xm) <= 1):
                continue
            if w.get(x, 1, z) is None:
                w.put(x, 1, z, 'dark_oak_stairs', facing=f)
    # the high seat on the back wall, facing the fire
    zb = zc + hw(xm) - 1
    w.put(xm, 1, zb, 'dark_oak_stairs', facing='+z')
    w.put(xm - 1, 1, zb, 'dark_oak_planks'); w.put(xm + 1, 1, zb, 'dark_oak_planks')
    w.put(xm - 1, 2, zb, 'lantern'); w.put(xm + 1, 2, zb, 'lantern')
    w.put(xm, 1, zb - 1, 'red_carpet')
    for x in (xm - 2, xm + 2):
        w.put(x, 3, zc + hw(xm) - 1, 'red_banner', wall='+z')
    # sleeping end (left): beds along both walls, a loom
    for z, f in ((zc - 2, '-z'), (zc + 2, '+z')):
        for x in (x0 + 1, x0 + 3):
            w.bed(x, 1, z - (1 if f == '-z' else -1) * 0, 'red_bed' if x == x0 + 1 else 'white_bed', facing=f)
    w.put(x0 + 2, 1, zc - 3, 'chest', facing='+z')
    w.put(x0 + 2, 1, zc + 3, 'loom', facing='-z')
    # store end (right): barrels, chests, hay
    for z in (zc - 3, zc - 2, zc + 2, zc + 3):
        w.put(x1 - 1, 1, z, 'barrel')
    w.put(x1 - 2, 1, zc - 3, 'barrel'); w.put(x1 - 2, 2, zc - 3, 'barrel')
    w.put(x1 - 2, 1, zc + 3, 'chest', facing='-z')
    w.put(x1 - 3, 1, zc + 3, 'hay_block')
    # hanging lanterns between posts
    for x in (x0 + 6, x1 - 6):
        w.put(x, h['top'](x, zc) - 2, zc, 'lantern', hanging=True)


def yard(w, h, ground=True):
    x0, x1, zc = h['x0'], h['x1'], h['zc']
    reach = WIDTH // 2 + EAVE + YARD
    if ground:
        K.ground(w, x0 - 1 - YARD, x1 + 1 + YARD, zc - reach, zc + reach)
    # trodden earth under the eaves and at the doors
    for x in range(x0 - 2, x1 + 3):
        for z in range(zc - reach, zc + reach + 1):
            if w.get(x, 0, z) and w.get(x, 0, z).name == 'grass_block':
                if abs(z - zc) <= WIDTH // 2 + EAVE or x in (x0 - 1, x1 + 1):
                    w.put(x, 0, z, 'coarse_dirt')
    for z in range(zc - reach, h['z0'] - 1):
        for dx in (-1, 0, 1):
            w.put(h['door_x'] + dx, 0, z, 'dirt_path')
    for x in list(range(x0 - 1 - YARD, x0 - 1)) + list(range(x1 + 2, x1 + 2 + YARD)):
        for dz in (-1, 0, 1):
            w.put(x, 0, zc + dz, 'dirt_path')
    K.woodpile(w, x1 + 2, x1 + 2, zc + 3, h=2, axis='z')
    w.put(x1 + 2, 1, zc - 3, 'chopping_block')
    K.lantern_post(w, h['door_x'] - 2, h['z0'] - EAVE - 2)
    K.lantern_post(w, h['door_x'] + 2, h['z0'] - EAVE - 2)


def place(w, x0=X0, z0=Z0, with_yard=True, ground=True):
    """Build the longhouse into `w` with its left gable wall at x0 and its front
    wall (at the widest) at z0; returns the hall's key points."""
    kw = dict(wall_top=WALL_TOP, eave=EAVE, bow=BOW, bow_len=BOW_LEN, sheer=SHEER,
              side_door=x0 + SIDE_DOOR_X - X0)
    if with_yard:
        h = K.hall(World(), x0, z0, LENGTH, WIDTH, **kw)  # key points only, for the yard
        yard(w, h, ground)                                 # ground first; the hall builds over it
    h = K.hall(w, x0, z0, LENGTH, WIDTH, **kw)
    furnish(w, h)
    return h


def build():
    w = World()
    return w, place(w)


world, info = build()


def roofless(w):
    """A copy with the roof skin (every stair and slab above the benches) taken off."""
    out = World()
    for (x, y, z), b in w.items():
        if y >= WALL_TOP - EAVE + 1 and b.name.endswith(('_stairs', '_slab')):
            continue
        out.blocks[(x, y, z)] = b
    return out


def labels_front(h):
    zc, x0, x1, xm = h['zc'], h['x0'], h['x1'], h['xm']
    top = h['top']
    zf = zc - WIDTH // 2
    return [
        L('Dragon-head finials on crossed bargeboards', (h['xa'] + 0.5, top(h['xa'], zc) + 3.5, zc - 2.5), 'left'),
        L('Ridge sweeps up 2 toward each gable (upturned hull)', (x0 + 1.5, top(x0 + 1, zc) + 1, zc), 'left'),
        L('Gable door under a hatch vent, lantern on a chain', (x0, 2, zc - 0.5), 'left'),
        L('Smoke hole over the long fire', (xm + 0.5, top(xm, zc) + 1, zc + 0.5), 'right'),
        L('Spruce shingle roof, dark oak verges and ridge cap', (x1 - 8.5, top(x1 - 8, zc - 4) + 1, zc - 3.5), 'right'),
        L('Side door, eave notched under a spruce hood', (h['door_x'] + 0.5, 2.5, zf), 'left'),
        L('Bow-sided wall: 1 narrower at each end', (x1 - 1.5, 3, zc - (WIDTH // 2 - BOW)), 'right'),
        L('Cobble sill with moss', (x1 - 0.5, 1.5, zc - (WIDTH // 2 - BOW)), 'right'),
    ]


def main():
    os.makedirs(OUT, exist_ok=True)
    w, h = world, info
    zc, x0, x1, xm = h['zc'], h['x0'], h['x1'], h['xm']
    top = h['top']
    note = (f'{LENGTH} x {WIDTH} walls (bow-sided, {WIDTH - 2 * BOW} at the gables), walls to y={WALL_TOP}, '
            f'ridge y={h["ridge"]} rising to y={h["ridge"] + SHEER[1]} at the gables, eaves y={WALL_TOP - EAVE + 1}. '
            'All sizes ESTIMATE (design concept).')
    render(w, iso('front-left', yaw=30), f'{OUT}/viking_longhouse_iso_front.png', style=STYLE, scale=SC_ISO,
           title='Viking longhouse: from the front-left', note=note, labels=labels_front(h), refine=True)
    render(w, iso('back-right', yaw=35), f'{OUT}/viking_longhouse_iso_rear.png', style=STYLE, scale=SC_ISO,
           title='Viking longhouse: from the back-right', note=note, labels=[
               L('Gable door with a stripped-log frame', (x1 + 1, 2, zc + 0.5), 'right'),
               L('Woodpile and chopping block', (x1 + 2.5, 1.5, zc + 3.5), 'right'),
               L('Back slope runs unbroken, gable to gable', (xm + 0.5, top(xm, zc + 3) + 1, zc + 3.5), 'left'),
               L('Dragon-head finials', (h['xb'] + 0.5, top(h['xb'], zc) + 3.5, zc + 2.5), 'right'),
           ], refine=True)
    render(w, ortho('front'), f'{OUT}/viking_longhouse_front.png', style=STYLE, scale=SC_ELEV, ruler=True, grid=True,
           title='Viking longhouse: front elevation', note=note, labels=[
               L('Ridge y=%d, %d at the gables' % (h['ridge'], h['ridge'] + SHEER[1]), (xm + 3.5, top(xm + 3, zc) + 1, 0), 'right'),
               L('Eave line sweeps up toward the gables', (x1 - 1.5, top(x1 - 1, zc - 6) + 0.5, 0), 'right'),
               L('Finials: horns and dragon heads', (h['xa'] + 0.5, top(h['xa'], zc) + 3.5, 0), 'left'),
               L('Side door under the hood', (h['door_x'] + 0.5, 1.5, 0), 'left'),
           ])
    cut = {'y': (None, WALL_TOP)}
    render(w, ortho('left'), f'{OUT}/viking_longhouse_gable.png', style=STYLE, scale=SC_ELEV, ruler=True, grid=True,
           title='Viking longhouse: gable end (left) elevation', note=note, labels=[
               L('Crossed bargeboards end in carved dragon heads', (h['xa'], top(h['xa'], zc) + 3.5, zc + 2.5), 'left'),
               L('Red-painted tongues', (h['xa'], top(h['xa'], zc) + 2.5, zc - 2.5), 'right'),
               L('Dark oak verge', (h['xa'], top(h['xa'], zc + 3) + 0.5, zc + 3.5), 'left'),
               L('Hatch vent', (x0, WALL_TOP + 2.5, zc + 0.5), 'right'),
               L('Gable door in a stripped-log frame', (x0, 1.5, zc + 0.5), 'right'),
               L('Eaves sweep down to 2 above the yard', (x0, top(x0 + 6, zc - 6) + 0.5, zc - 6.5), 'right'),
           ])
    zf = zc - WIDTH // 2
    inner = [
        L('Long fire: campfires in a cobble kerb, cauldron', (xm - 1.5, 1.5, zc + 0.5), 'left'),
        L('Roof posts in two rows, every 4', (x0 + 8.5, WALL_TOP, zc - 2.5), 'left'),
        L('Wall benches', (xm - 4.5, 1.5, zc + WIDTH // 2 - 0.5), 'right'),
        L('High seat with banners and lanterns', (xm + 0.5, 1.5, zc + WIDTH // 2 - 0.5), 'right'),
        L('Sleeping end: beds, chest, loom', (x0 + 2.5, 1.5, zc + 2.5), 'left'),
        L('Store end: barrels, chests, hay', (x1 - 1.5, 2, zc - 2.5), 'right'),
        L('Packed-mud daub between stripped-log posts', (x0 + 6.5, 3, zf), 'left'),
    ]
    open_w = roofless(w)
    render(open_w, iso('front-left', yaw=35, pitch=45), f'{OUT}/viking_longhouse_cutaway.png', style=STYLE, scale=SC_ISO,
           clip=cut, title='Viking longhouse: cutaway above the wall tops', note=note, labels=inner, refine=True)
    render(w, ortho('top'), f'{OUT}/viking_longhouse_plan.png', style=STYLE, ruler=True, grid=True,
           clip={'y': (None, 2)}, title='Viking longhouse: plan cut at row 2 (front at the bottom)', note=note,
           labels=[
               L('Long fire', (xm + 0.5, 2, zc + 0.5), 'right'),
               L('Roof post', (x0 + 8.5, 2, zc - 2.5), 'left'),
               L('Wall bench', (xm - 3.5, 2, zf + 1.5), 'left'),
               L('High seat', (xm + 0.5, 2, zc + WIDTH // 2 - 0.5), 'right'),
               L('Beds', (x0 + 1.5, 2, zc + 2.5), 'left'),
               L('Stores', (x1 - 1.5, 2, zc - 2.5), 'right'),
               L('Side door', (h['door_x'] + 0.5, 2, zf + 0.5), 'left'),
               L('Gable doors', (x1 + 0.5, 2, zc + 0.5), 'right'),
           ])
    from blockrender.export import export, Placement
    export(w, f'{OUT}/viking_longhouse_3d/viking_longhouse', formats=('litematic', 'nbt', 'html'),
           placement=Placement(offset=EXPORT_OFFSET), name='viking_longhouse',
           title='Viking longhouse', note='Design concept; all sizes estimates. Paste corner is a placeholder.')


if __name__ == '__main__':
    main()
