"""Warm exterior trim for the farmhouse (style only, no layout).

Called once from farmhouse_export.build() after the ward has drawn and
weathered the farmhouse, so the renders (farmhouse_spec.py) and the exports
both get it. It only re-materials blocks that are already there (timber frame,
chimney masonry) and adds small decorations in cells that are still empty
(window shutters, potted flowers by the front door). It never moves a wall,
opening or functional block, so it follows whatever layout the form draws.

Every block it uses is a role of the building (buildings/farmhouse.json
`roles`): frame_post, frame_plate, chimney_masonry, chimney_cap, shutter,
flower_pot_plant. A role left out switches that piece off.

Frame: the plot's own (the form's), through a Canvas with the placement's
origin and turn, so it works wherever the ward puts the plot.
"""
from castlekit import Canvas

SIDE = {'+x': (1, 0), '-x': (-1, 0), '+z': (0, 1), '-z': (0, -1)}
BACK = {'+x': '-x', '-x': '+x', '+z': '-z', '-z': '+z'}


def _role(b, name):
    return b.roles.map.get(name)


def _name(c, x, y, z):
    blk = c.get(x, y, z)
    return blk.name if blk is not None else None


def timber_frame(c, box, y0, y1, wall, post, plate, touched):
    """Corner posts (vertical logs) from y0 to y1 and a wall plate (logs along
    the run) round the rim at y1, replacing only `wall` blocks."""
    x0, x1, z0, z1 = box

    def swap(x, y, z, name, **kw):
        if _name(c, x, y, z) == wall:
            c.put_block(x, y, z, name, **kw)
            touched.add(c.pos(x, y, z))

    if plate:
        for x in range(x0, x1 + 1):
            for z in (z0, z1):
                swap(x, y1, z, plate, axis='x')
        for z in range(z0 + 1, z1):
            for x in (x0, x1):
                swap(x, y1, z, plate, axis='z')
    if post:
        for x in (x0, x1):
            for z in (z0, z1):
                for y in range(y0, y1 + 1):
                    swap(x, y, z, post)


def shutters(c, windows, out, along, block, wall_blocks, touched):
    """Open trapdoors flat against the wall on both sides of each window.
    windows: [(x, y, z)] glass cells in the wall; out: the outward side of the
    wall; along: 'x' or 'z', the wall's run. A shutter goes in the empty cell in
    front of the wall cell beside the glass, only where that wall cell is plain
    wall (not another window, door or post) and not the only cell between two
    windows."""
    ox, oz = SIDE[out]
    for x, y, z in windows:
        for d in (-1, 1):
            wx, wz = (x + d, z) if along == 'x' else (x, z + d)
            if _name(c, wx, y, wz) not in wall_blocks:
                continue
            nxt = _name(c, *((wx + d, y, wz) if along == 'x' else (wx, y, wz + d)))
            if nxt is not None and nxt.startswith('glass'):
                continue
            cx, cz = wx + ox, wz + oz
            if c.get(cx, y, cz) is None:
                c.put_block(cx, y, cz, block, open=True, facing=BACK[out], half='bottom')
                touched.add(c.pos(cx, y, cz))


def flower_pots(c, cells, plant, touched):
    """A potted flower in each empty cell that has a block under it."""
    for x, y, z in cells:
        if c.get(x, y, z) is None and c.get(x, y - 1, z) is not None:
            c.put_block(x, y, z, 'flower_pot', plant=plant)
            touched.add(c.pos(x, y, z))


def chimney(c, cols, y0, y1, keep_roles, masonry, cap, b, touched):
    """Re-face the chimney breast and stack (columns `cols`, rows y0..y1) in
    `masonry`: every block there that one of `keep_roles` drew becomes masonry,
    its slabs become `cap` slabs. The fire, its trapdoors and the hearth stay."""
    names = {b.roles(r) for r in keep_roles}
    slabs = {b.roles(r) for r in keep_roles if r.endswith('_slab')}
    for x, z in cols:
        for y in range(y0, y1 + 1):
            blk = c.get(x, y, z)
            if blk is None or blk.name not in names:
                continue
            if blk.name in slabs:
                if cap:
                    c.put_block(x, y, z, cap, **blk.props)
                    touched.add(c.pos(x, y, z))
            else:
                c.put_block(x, y, z, masonry)
                touched.add(c.pos(x, y, z))


def farmhouse(w, info, b):
    """Decorate the farmhouse drawn into `w` (info: the ward's build info for
    it, with the form's own info under 'local'; b: the Building). Returns the
    world positions it changed or added."""
    c = Canvas(w, info['origin'], info['rotate'], b.roles)
    f = info['local']
    m = b.m
    g = f['g']
    x0, x1, z0, z1 = f['box']
    wall = b.roles('wall')
    touched = set()
    timber_frame(c, (x0, x1, z0, z1), g + 1, f['top'], wall,
                 _role(b, 'frame_post'), _role(b, 'frame_plate'), touched)
    masonry = _role(b, 'chimney_masonry')
    if masonry:
        cols = [(x, z0 + 1 + iz) for iz in m['chimney_iz'] for x in (x0, x0 + 1)]
        chimney(c, cols, g - 1, f['cap'], ('wall', 'band', 'accent_a', 'accent_a_slab', 'trim_slab'),
                masonry, _role(b, 'chimney_cap'), b, touched)
    shut = _role(b, 'shutter')
    if shut:
        keep = {wall}
        wu = b.style.p.win_up                         # glass starts this far above a floor
        up, up1 = g + wu, f['f1'] + wu                # ground and upper-floor windows
        X = lambda i: x0 + 1 + i                      # noqa: E731
        Z = lambda i: z0 + 1 + i                      # noqa: E731
        wins = m['windows']
        rows = lambda y: (y, y + 1)                   # noqa: E731  2 rows of glass
        shutters(c, [(X(i), y, z0) for i in wins['ground_front'] for y in rows(up)],
                 '-z', 'x', shut, keep, touched)
        shutters(c, [(X(i), y, z1) for i in wins.get('ground_back', ()) for y in rows(up)],
                 '+z', 'x', shut, keep, touched)
        shutters(c, [(X(i), y, z0) for i in wins['front'] for y in rows(up1)],
                 '-z', 'x', shut, keep, touched)
        shutters(c, [(X(i), y, z1) for i in wins['back'] for y in rows(up1)],
                 '+z', 'x', shut, keep, touched)
        shutters(c, [(x0, y, Z(i)) for i in wins['left'] for y in rows(up1)],
                 '-x', 'z', shut, keep, touched)
        shutters(c, [(x1, y, Z(i)) for i in wins['right'] for y in rows(up1)],
                 '+x', 'z', shut, keep, touched)
    plant = _role(b, 'flower_pot_plant')
    if plant:
        dx = int(f['door'][0])
        flower_pots(c, [(dx - 2, g, z0 - 1), (dx + 2, g, z0 - 1)], plant, touched)
    return touched
