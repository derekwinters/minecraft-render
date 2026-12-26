"""A second building on the site: lines that start with its name.

    box: 7 wide, 7 deep, 4 tall
    smokehouse box: 5 wide, 7 deep, 7 tall
    smokehouse at: 8 from left, 3 from front
    smokehouse roof: hip

Every line whose word has a name in front ('smokehouse roof:') is the
building of that name; the lines with no name are the house. Each
building is built as a house is, from its own lines, in the file's theme;
the site, the theme and the yard are said once, for all of them. A second
building needs a box and an `at:` (`at: right of the house` stands it
against that wall, sharing it; `at: on the roof` stands it on the
house's flat roof, in the middle of the deck), and stands beside the house: two
buildings may share a wall (the house's stays, with a door either one
puts in it and no window), no more. The house's eaves stop at the
other's walls; above them, and in the shared wall, the house's blocks
win.
"""
from .reading import _err, _hint
from .site import Against

EXAMPLE = '{0} box: 4 wide, 3 deep, 3 tall'


def check_other(src, title, facts, groups):
    """The building called `title` has a box and says where it stands."""
    first = min(fact[0] for fact in facts.values())
    if 'box' not in facts:
        near = _hint(title, [t for t in groups if t != title and 'box' in groups[t]])
        _err(src, first, f"there is no '{title} box:' line.{near} A building called {title} needs its box, "
                         f"like '{EXAMPLE.format(title)}'")
    if 'at' not in facts or facts['at'][1] is None:
        _err(src, facts['box'][0], f"say where the {title} stands on the site, like "
                                   f"'{title} at: 1 from left, 12 from front'")
    for word, what in (('cellar', 'a cellar'), ('sunk', 'a sunk floor')):
        if word in facts:
            _err(src, facts[word][0], f"a second building can't have {what} so far: give it to the house")


def in_order(src, groups):
    """The second buildings' names, each after the one it stands against
    ('lean-to at: against the shed, right' comes after the shed)."""
    names = [t for t in groups if t]
    on = {t: groups[t]['at'][1].who for t in names
          if 'at' in groups[t] and isinstance(groups[t]['at'][1], Against) and groups[t]['at'][1].who != 'house'}
    for t, who in on.items():
        n = groups[t]['at'][0]
        if who == t:
            _err(src, n, f"the {t} can't stand against itself: name the house or another building")
        if who not in groups:
            near = _hint(who, ['house'] + names)
            _err(src, n, f"there is no building called '{who}' to stand against.{near}")
    done = []
    while len(done) < len(names):
        ready = [t for t in names if t not in done and on.get(t, 'house') in done + ['house']]
        if not ready:
            t = next(t for t in names if t not in done)
            _err(src, groups[t]['at'][0], f"the {t} and the {on[t]} each stand against the other: "
                                          f"stand one of them somewhere else")
        done += ready[:1]
    return done


def check_on_roof(house, box, fail):
    """A building 'on the roof' stands on the house's flat roof, inside its
    edge, with nothing else on the deck."""
    r, top = house.roof, house.box.storey_box(house.box.storeys - 1)
    if not r or r.style != 'flat':
        fail('at', "it stands on a flat roof's deck: give the house 'roof: flat'"
             + (f", not {r.style}" if r else ''))
    if r.spire:
        fail('at', "the deck has a spire on it already: leave out the spire, or stand this building on the ground")
    if box.width > top.width or box.depth > top.depth:
        fail('box', f"it stands on the house's deck, {top.width} x {top.depth}: make it no bigger")


def footprint(b):
    """The (x0, x1, z0, z1) of each box a building stands on: its box, its
    wing and a tower outside."""
    boxes = [b.box.storey_box(0)] + ([b.wing.box] if b.wing else []) + \
            ([b.tower.box] if b.tower and b.tower.outside else [])
    return [(k.x0, k.x1, k.z0, k.z1) for k in boxes]


def stand_beside(src, house, others, title, facts, ground):
    """Stand the building called `title` on the house's site: it may share
    a wall with the house or another building, no more. Its blocks go where
    nothing but the site's ground (`ground`) is; its doors go through a
    wall it shares."""
    b, n = others[title], facts['at'][0]
    if b.on_roof:                                       # on the deck: its blocks win over the parapet's
        house.world.blocks.update(b.world.blocks)
        return
    for who, other in [('house', house)] + [(t, o) for t, o in others.items() if t != title]:
        for x0, x1, z0, z1 in footprint(b):
            for a0, a1, c0, c1 in footprint(other):
                across, back = min(x1, a1) - max(x0, a0) + 1, min(z1, c1) - max(z0, c0) + 1
                if across > 0 and back > 0 and min(across, back) > 1:
                    _err(src, n, f"the {title} runs into the {who}: two buildings may share a wall, "
                                 f"no more; move it with '{title} at:'")
    w = house.world
    built = [house] + [o for t, o in others.items() if t != title and not o.on_roof]   # stood before it
    for o in built:
        shut(o, footprint(b), w)
    mine = {(x, z) for x0, x1, z0, z1 in footprint(b) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)}
    theirs = {(x, z) for o in built for x0, x1, z0, z1 in footprint(o)
              for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)}
    for x, y, z in [p for p in w.blocks if (p[0], p[2]) in mine - theirs and 0 <= p[1] <= b.box.top]:
        w.remove(x, y, z)                               # the house's eaves stop at its walls
    for pos, blk in b.world.items():
        if pos not in w or w.blocks[pos] is ground.get(pos):
            w.blocks[pos] = blk
    for x, y, z in b.door.cells if b.door else ():       # through a shared wall
        for k in (0, 1):
            if (x, y + k, z) in b.world:
                w.blocks[(x, y + k, z)] = b.world.blocks[(x, y + k, z)]
            else:
                w.remove(x, y + k, z)


def shut(house, boxes, world):
    """No window of a building (`house`) opens onto another: where a wall is
    shared (the strip its box shares with one of `boxes`), its windows
    there are its walls, in the site's `world`."""
    x, win = house.box, house.windows
    if not win:
        return
    strip = {(px, pz) for x0, x1, z0, z1 in footprint(house) for a0, a1, c0, c1 in boxes
             for px in range(max(x0, a0), min(x1, a1) + 1) for pz in range(max(z0, c0), min(z1, c1) + 1)}
    for wx, wy, wz in win.cells:
        i = int(x.storeys > 1 and wy >= x.storey_base(1))   # the window's storey
        for y in range(wy, wy + win.of(i, 'tall')):
            got = world.get(wx, y, wz)
            if (wx, wz) in strip and (got is None or got.name == win.block):
                world.put(wx, y, wz, x.walls_of(i))
