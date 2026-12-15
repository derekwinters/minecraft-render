"""Warm exterior trim for the logging hut (style only, no layout).

Called once from logging_hut_site.build() after the form is drawn and the
style's weathering is applied, so renders and exports both get it. It only
re-materials wall blocks that are already there (timber frame) and adds small
decorations in cells that are still empty (window shutters, potted flowers by
the door); it never moves a wall, opening or functional block, so it follows
whatever layout the form draws.

Every block it uses is a role of the building (buildings/logging_hut.json
`roles`): frame_post, frame_plate, shutter, flower_pot_plant, front_path. A role
left out switches that piece off.

Frame: the module's (the same as the form's canvas, origin 0).
"""

SIDE = {'+x': (1, 0), '-x': (-1, 0), '+z': (0, 1), '-z': (0, -1)}


def _role(b, name):
    return b.roles.map.get(name)


def timber_frame(w, box, y0, y1, wall, post, plate):
    """Corner posts (vertical logs) from y0 to y1 and a wall plate (logs along
    the run) round the rim at y1, replacing only `wall` blocks."""
    x0, x1, z0, z1 = box

    def swap(x, y, z, name, **kw):
        b = w.get(x, y, z)
        if b is not None and b.name == wall:
            w.put(x, y, z, name, **kw)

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


def shutters(w, windows, out, along, block, wall_blocks):
    """Open trapdoors flat against the wall on both sides of each window.
    windows: [(x, y, z)] glass cells in the wall; out: the outward side of the
    wall ('+z' ...); along: 'x' or 'z', the wall's run. A shutter goes in the
    empty cell in front of the wall cell beside the glass, and only where that
    wall cell is plain wall (not another window, door or post) and not the
    only cell between two windows. A side is skipped whole when any cell of
    the shutter's height is already taken (a door torch)."""
    ox, oz = SIDE[out]
    back = {'+x': '-x', '-x': '+x', '+z': '-z', '-z': '+z'}[out]
    heights = {}
    for x, y, z in windows:
        heights.setdefault((x, z), []).append(y)
    for x, y, z in windows:
        for d in (-1, 1):
            wx, wz = (x + d, z) if along == 'x' else (x, z + d)
            beside = w.get(wx, y, wz)
            if beside is None or beside.name not in wall_blocks:
                continue
            nxt = w.get(*((wx + d, y, wz) if along == 'x' else (wx, y, wz + d)))
            if nxt is not None and nxt.name.startswith('glass'):
                continue                       # one wall cell between two windows: no shared shutter
            cx, cz = wx + ox, wz + oz
            if any(w.get(cx, yy, cz) is not None and w.get(cx, yy, cz).name != block
                   for yy in heights[(x, z)]):
                continue                       # a torch etc. in front: no half-height shutter
            w.put(cx, y, cz, block, open=True, facing=back, half='bottom')


def flower_pots(w, cells, plant):
    """A potted flower in each empty cell that has a block under it."""
    for x, y, z in cells:
        if w.get(x, y, z) is None and w.get(x, y - 1, z) is not None:
            w.put(x, y, z, 'flower_pot', plant=plant)


def logging_hut(w, info, b):
    """Decorate the logging hut drawn into `w` (info: the form's build info,
    b: the Building)."""
    m = b.m
    g = info['g']
    x0, x1, z0, z1 = info['box']
    wt = info['wall_top']
    wall = b.roles('wall')
    timber_frame(w, (x0, x1, z0, z1), g + 1, wt, wall,
                 _role(b, 'frame_post'), _role(b, 'frame_plate'))
    shut = _role(b, 'shutter')
    if shut:
        keep = {wall}
        shutters(w, [(x, y, z1) for x in m['front_windows'] for y in (g + 2, g + 3)],
                 '+z', 'x', shut, keep)
        shutters(w, [(x0, y, z) for z in m['side_windows'] for y in (g + 2, g + 3)],
                 '-x', 'z', shut, keep)
    plant = _role(b, 'flower_pot_plant')
    if plant:
        fx = info['front_door']
        flower_pots(w, [(fx - 1, g, z1 + 1), (fx + 1, g, z1 + 1)], plant)
    path = _role(b, 'front_path')
    if path:
        front_path(w, info['front_door'], g - 1, z1 + 1, m['usable'][1], b.roles('paving'), path)


def front_path(w, x, y, z0, z1, ground, block):
    """A 1-wide walk from the front door (z0) out to the plot's lane (z1, the
    last usable row), replacing only open ground (`ground` blocks with
    nothing standing on them)."""
    for z in range(z0, z1 + 1):
        b = w.get(x, y, z)
        if b is not None and b.name == ground and w.get(x, y + 1, z) is None:
            w.put(x, y, z, block)
