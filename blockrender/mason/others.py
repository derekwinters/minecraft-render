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
import re

from ..palette import STAIRS_FOR
from .reading import _err, _hint, _phrases
from .site import Against
from .stairs import deck_hole
from .over import Over, stand_over

EXAMPLE = '{0} box: 4 wide, 3 deep, 3 tall'


def check_other(src, title, facts, groups):
    """The building called `title` has a box and says where it stands."""
    first = min(fact[0] for fact in facts.values())
    if 'box' not in facts and 'wall run' not in facts:
        near = _hint(title, [t for t in groups if t != title and 'box' in groups[t]])
        _err(src, first, f"there is no '{title} box:' line.{near} A building called {title} needs its box, "
                         f"like '{EXAMPLE.format(title)}'")
    if 'at' not in facts or facts['at'][1] is None:
        _err(src, facts.get('box', facts.get('wall run'))[0], f"say where the {title} stands on the site, like "
                                   f"'{title} at: 1 from left, 12 from front'")
    for word, what in (('cellar', 'a cellar'), ('foundation', 'a sunk floor')):
        if word in facts and (word != 'foundation' or facts[word][1].sunk):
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
    for t in names:                                     # a storey over the plan: after every building on the ground
        if is_over(groups[t]) and t in on.values():
            who = next(u for u, v in on.items() if v == t)
            _err(src, groups[who]['at'][0], f"the {who} stands against the {t}, which stands over other "
                                             f"buildings: stand it against a building on the ground")
    done = []
    while len(done) < len(names):
        ready = [t for t in names if t not in done and on.get(t, 'house') in done + ['house']]
        if not ready:
            t = next(t for t in names if t not in done)
            _err(src, groups[t]['at'][0], f"the {t} and the {on[t]} each stand against the other: "
                                          f"stand one of them somewhere else")
        done += ready[:1]
    over = [t for t in done if is_over(groups[t])]
    return [t for t in done if t not in over] + over


def is_over(facts):
    """A building standing over others ('upper at: over the house, back right', over.py)."""
    from .over import Over
    return 'at' in facts and isinstance(facts['at'][1], Over)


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
    if isinstance(b.at, Over):                          # over the plan: the roofs below stop round it (over.py)
        stand_over(src, n, house, others, title, b, title)
        return
    if b.on_roof:                                       # on the deck: its blocks win over the parapet's
        house.world.blocks.update(b.world.blocks)
        for c in deck_hole(house.box, house.stairs):    # its floor open over stairs up to the roof
            house.world.remove(*c)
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
        elif b.box.own_shared and (pos[0], pos[2]) in theirs and pos[1] >= 0:   # 'the shared wall its own'
            w.blocks[pos] = blk
    for x, y, z in b.door.cells if b.door else ():       # through a shared wall
        for k in (0, 1, 2) if b.door.head else (0, 1):  # its head over it too
            if (x, y + k, z) in b.world:
                w.blocks[(x, y + k, z)] = b.world.blocks[(x, y + k, z)]
            else:
                w.remove(x, y + k, z)
    if b.roof and b.roof.valley:                        # where the house's roof took its first ring: a block in
        full = {st: bl for bl, st in STAIRS_FOR.items()}.get(b.roof.block, b.roof.block)
        bx = b.box
        for (x, y, z), blk in b.world.items():
            if y <= bx.top or (x, z) not in theirs or w.blocks.get((x, y, z)) is blk:
                continue
            if blk.name not in (b.roof.block, full):
                continue
            dx = 1 if x == bx.x0 else -1 if x == bx.x1 else 0
            dz = 1 if z == bx.z0 else -1 if z == bx.z1 else 0
            if dx and not dz and (x + dx, y, z) not in w:
                w.put(x + dx, y, z, full)
            elif dz and not dx and (x, y, z + dz) not in w:
                w.put(x, y, z + dz, full)
    for _, t in b.furniture:                            # a beam's ends carried into a shared wall
        for c in t.cells if t.through else ():
            if c in b.world:
                w.blocks[c] = b.world.blocks[c]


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


# ------------------------------------------------------------------ opening into another
def read_open_to(src, n, value):
    """'house', 'the house and the shed' -> ('house', 'shed'): the buildings
    this one opens into, through the wall it shares with each."""
    names = tuple(re.sub(r"^the\s+|'s?$", '', p).strip() for p in _phrases(value))
    if not all(names):
        _err(src, n, "say which building it opens into, like 'room open to: house'")
    return names


def open_between(src, house, facts, others, groups):
    """'room open to: house': take out the wall the two share, storey by
    storey, so they are one room (house.openings)."""
    every = {'house': house, **others}
    done = set()
    for title, mine in [('', facts)] + [(t, groups[t]) for t in others]:
        if 'open to' not in mine:
            continue
        n, names = mine['open to'][0], mine['open to'][1]
        me = title or 'house'
        for who in names:
            if who == me:
                _err(src, n, f"the {me} can't open into itself: name the building it stands against")
            if who not in every:
                _err(src, n, f"there is no building called '{who}' to open into.{_hint(who, list(every))}")
            if frozenset((me, who)) not in done:
                done.add(frozenset((me, who)))
                open_wall(src, n, house, every[me], every[who], me, who)


def open_wall(src, n, house, a, b, me, who):
    """Take out the wall `a` (called `me`) shares with `b` (`who`): every
    block of it but the two buildings' corner posts, any post along it, a
    floor or the top row of a storey (a lintel the width of the opening),
    and a block a ladder hangs on; on each storey the two have at one
    level -> house.openings gets (me, who, the wall's (x, z), [(low, high)
    rows of each storey's opening])."""
    p, q = a.box.storey_box(0), b.box.storey_box(0)
    x0, x1, z0, z1 = max(p.x0, q.x0), min(p.x1, q.x1), max(p.z0, q.z0), min(p.z1, q.z1)
    if x0 > x1 or z0 > z1 or (x1 - x0) == (z1 - z0):
        _err(src, n, f"the {me} and the {who} share no wall to open: stand the {me} against it, like "
                     f"'{me} at: against the {who}, back right'" if me != 'house' else
                     f"the house and the {who} share no wall to open: stand the {who} against it, like "
                     f"'{who} at: against the house, back right'")
    corners = {(k.x0, k.z0) for k in (p, q)} | {(k.x0, k.z1) for k in (p, q)} | \
              {(k.x1, k.z0) for k in (p, q)} | {(k.x1, k.z1) for k in (p, q)}
    wall = [(x, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1) if (x, z) not in corners]
    if not wall:
        _err(src, n, f"the wall the {me} and the {who} share is only their corner posts: nothing to open")
    if p.base != q.base:
        _err(src, n, f"the {me}'s floor (y = {p.base - 1}) and the {who}'s (y = {q.base - 1}) must be level to "
                     f"open into each other: raise one with 'foundation: {{type: raised, height: 1}}'")
    for o, name in ((a, me), (b, who)):
        ch = o.chimney
        if ch and (set(ch.cells) & set(wall) or ch.fire and (ch.fire[0], ch.fire[2]) in wall):
            _err(src, n, f"the {name}'s chimney stands in the wall between the {me} and the {who}: move it, "
                         f"or leave the wall")
    posts = {o.box.posts for o in (a, b)} - {''}
    ladders = {(x, y, z) for o in (a, b) for x, y, z in o.ladder}
    w, rows = house.world, []
    for i in range(min(a.box.storeys, b.box.storeys)):
        low = a.box.storey_base(i)
        if low != b.box.storey_base(i):                 # the storeys above at other levels: walls
            break
        high = low + min(a.box.height_of(i), b.box.height_of(i)) - 2   # the top row a lintel
        rows.append((low, high))
        for x, z in wall:
            for y in range(low, high + 1):
                got = w.get(x, y, z)
                hung = any((x + dx, y, z + dz) in ladders for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                if got is not None and got.name not in posts and not hung:
                    w.remove(x, y, z)
    house.openings.append((me, who, wall, rows))
