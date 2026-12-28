"""An upper storey over part of the plan: `at: over the house, back right`.

    room box: 5 wide, 3 deep, 4 tall
    room at: against the house, back right
    room open to: house
    upper box: 5 wide, 7 deep, 4 tall
    upper at: over the house, back right
    upper windows: 1 per wall

A second building may stand over others: over the building it names and
every building that opens into it, or it into (`open to:`), one plan. It
is a rectangle of that plan, its box: `back right` puts its back right
corner on the plan's back right corner, a wall alone (`back`) in that
edge's middle, nothing more in the plan's middle. Every cell of it must be
over the plan, and every building under it as tall, so it stands level:
its floor is where the next storey's floor would be on the buildings under
it, its walls are built as any building's, over the walls below where its
edge is on the plan's edge.

The roofs under it stop round it: every block over its rectangle above the
walls below is taken out (a block further where its edge is on the plan's
edge, the eaves there), so what is left of a roof below runs into its
walls; a building wholly under it loses its roof, eaves and all. The floor's edge over a wall below is that wall's block. A window
that would open onto a roof below is wall. A ladder climbs to it from the
floor below, against a wall it shares with the plan's edge, through a hole
in its floor; with more than one storey of its own, its own ladder goes on
up from there.
"""
import re
from dataclasses import dataclass, field

from .reading import OUT, _err, _phrases
from .stairs import LADDER_BLOCK

EXAMPLE = 'upper at: over the house, back right'


@dataclass
class Over:
    """'over the house, back right': over the plan of `who` and every
    building joined to it, its `wall` edge on the plan's (and `end`, which
    end of it), or '' for the middle. `under` is filled in with the names
    of the buildings of that plan before it is laid out."""
    who: str
    wall: str = ''
    end: str = ''
    under: tuple = ()
    rect: tuple = ()          # (x0, x1, z0, z1), when laid out
    floor_y: int = 0          # the lowest row of its floor: the row over the walls below
    ladder: list = field(default_factory=list)   # (x, y, z) of the ladder up to it


def read_over(src, n, value):
    """'over the house, back right' -> Over('house', 'back', 'right')."""
    first, *rest = _phrases(value)
    who = re.sub(r"^over\b\s*(?:the\s+)?|'s?$", '', first).strip()
    if not who or who in OUT:
        _err(src, n, f"say which building it stands over, then which corner, like '{EXAMPLE.split(': ', 1)[1]}'")
    words = [w for p in rest for w in p.replace('-', ' ').split()
             if w not in ('the', 'wall', 'side', 'end', 'at', 'its', 'of', 'corner', 'edge')]
    if len(words) > 2 or any(w not in OUT for w in words) or len(words) == 2 and \
            (words[0] in ('front', 'back')) == (words[1] in ('front', 'back')):
        _err(src, n, f"say which corner of the {who}'s plan it stands at, like 'over the {who}, back right', "
                     f"or an edge alone for its middle ('over the {who}, back')")
    if len(words) == 2 and words[0] in ('left', 'right'):
        words = words[::-1]                             # 'right back' is the back right corner
    return Over(who, *(words + ['', ''])[:2])


# ------------------------------------------------------------------ laying out
def joined(who, facts, groups):
    """The buildings of one plan with `who`: it and every building that
    opens into it or that it opens into, and theirs in turn."""
    opens = {}
    for title, mine in [('house', facts)] + [(t, g) for t, g in groups.items() if t]:
        for other in (mine['open to'][1] if 'open to' in mine else ()):
            opens.setdefault(title, set()).add(other)
            opens.setdefault(other, set()).add(title)
    done, todo = [], [who]
    while todo:
        t = todo.pop(0)
        if t not in done:
            done.append(t)
            todo += sorted(opens.get(t, ()))
    return tuple(done)


def cells(b):
    k = b.box.storey_box(0)
    return {(x, z) for x in range(k.x0, k.x1 + 1) for z in range(k.z0, k.z1 + 1)}


def lay_out(house, others, box, over, fail):
    """Where the box over the plan stands -> (x0, z0) of its front-left
    corner; checks it is over the plan, on buildings as tall."""
    every = {'house': house, **others}
    for t in over.under:
        if t not in every:
            fail('at', f"there is no building called '{t}' to stand over" if t == over.who else
                 f"it stands over the {over.who} and the {t}, which opens into it: say the {t}'s lines "
                 f"before this building's")
        o = every[t]
        if o.bridge or o.box.shape or o.wing or getattr(o.at, 'under', None):
            fail('at', f"it stands over a square box so far: the {t} has "
                       f"{'a bridge' if o.bridge else 'a plan' if o.box.shape else 'a wing' if o.wing else 'a storey over it'}")
    plan = set().union(*(cells(every[t]) for t in over.under))
    xs, zs = [x for x, _ in plan], [z for _, z in plan]
    px0, px1, pz0, pz1 = min(xs), max(xs), min(zs), max(zs)
    if box.width > px1 - px0 + 1 or box.depth > pz1 - pz0 + 1:
        fail('box', f"it stands over the plan of the {' and the '.join(over.under)}, {px1 - px0 + 1} wide and "
                    f"{pz1 - pz0 + 1} deep: make it no bigger")
    edges = {over.wall, over.end}
    x0 = px0 if 'left' in edges else px1 - box.width + 1 if 'right' in edges else px0 + (px1 - px0 + 1 - box.width) // 2
    z0 = pz0 if 'front' in edges else pz1 - box.depth + 1 if 'back' in edges else pz0 + (pz1 - pz0 + 1 - box.depth) // 2
    rect = (x0, x0 + box.width - 1, z0, z0 + box.depth - 1)
    mine = {(x, z) for x in range(rect[0], rect[1] + 1) for z in range(rect[2], rect[3] + 1)}
    if mine - plan:
        x, z = min(mine - plan)
        fail('at', f"it would stand over nothing at x = {x}, z = {z}: every block of it stands over the "
                   f"{' and the '.join(over.under)}; make it smaller or stand it at another corner")
    unders = [t for t in over.under if cells(every[t]) & mine]
    tops = {t: every[t].box.storey_base(every[t].box.storeys) for t in unders}
    if len(set(tops.values())) > 1:
        fail('at', 'the buildings under it must be as tall, so it stands level: ' +
             ', '.join(f"the {t}'s next floor is at y = {y - every[t].box.thick}" for t, y in tops.items()))
    for t in unders:
        o = every[t]
        if o.roof and o.roof.style == 'flat':
            fail('at', f"the {t} has a flat roof: stand it on the deck ('at: on the roof') so far")
        if o.roof and o.roof.style == 'spire':
            fail('at', f"the {t}'s roof is a spire: it can't stand over it")
        if o.chimney and set(o.chimney.cells) & grown(rect, plan):
            fail('at', f"the {t}'s chimney stands where it would: move the chimney, or this building")
        if o.tower:
            fail('at', f"it stands over a box with no tower so far: the {t} has one")
    over.rect = rect
    over.floor_y = tops[unders[0]] - every[unders[0]].box.thick   # the row over the walls below
    return x0, z0, tops[unders[0]]


def grown(rect, plan, by=1):
    """The rectangle's cells, a block further out where its edge is on the
    plan's edge (the eaves there)."""
    x0, x1, z0, z1 = rect
    side = lambda cs: all(c not in plan for c in cs)   # noqa: E731
    x0 -= by * side([(x0 - 1, z) for z in range(z0, z1 + 1)])
    x1 += by * side([(x1 + 1, z) for z in range(z0, z1 + 1)])
    z0 -= by * side([(x, z0 - 1) for x in range(x0, x1 + 1)])
    z1 += by * side([(x, z1 + 1) for x in range(x0, x1 + 1)])
    return {(x, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)}


# ------------------------------------------------------------------ building
def stand_over(src, n, house, others, title, b, title_of):
    """Stand the building `b` over the plan: the roofs below taken out over
    it, its blocks in, the floor's edge, its windows onto a roof shut, and
    the ladder up to it."""
    over, w = b.at, house.world
    every = {'house': house, **others}
    plan = set().union(*(cells(every[t]) for t in over.under))
    x0, x1, z0, z1 = over.rect
    mine = {(x, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)}
    unders = [every[t] for t in over.under if cells(every[t]) & mine]
    low = over.floor_y                                  # the row over the walls below
    cut = grown(over.rect, plan)
    for x, y, z in [p for p in w.blocks if (p[0], p[2]) in cut and (p[1] >= low or
                                                                    p[1] >= low - 1 and (p[0], p[2]) not in plan)]:
        w.remove(x, y, z)                               # the roofs below stop round it, their eaves too
    for o in unders:                                    # a building wholly under it: its roof gone, eaves and all
        if o is not house and cells(o) <= mine:
            for (x, y, z), blk in o.world.items():
                if (y > o.box.top or (x, z) not in cells(o)) and w.blocks.get((x, y, z)) is blk:
                    w.remove(x, y, z)
    w.blocks.update(b.world.blocks)
    rim = {(x, z) for x, z in mine if x in (x0, x1) or z in (z0, z1)}
    for x, z in rim:                                    # the floor's edge over a wall below: that wall's block
        if any((x + dx, z + dz) not in plan for dx, dz in OUT.values()):
            o = next(o for o in unders if (x, z) in cells(o))
            i = o.box.storeys - 1
            below = w.get(x, o.box.top, z)
            keep = below.name if below and below.name in {o.box.walls_of(i), o.box.corners_of(i), o.box.crown} else \
                o.box.walls_of(i)
            for y in range(low, b.box.base):
                w.put(x, y, z, keep)
    for y in range(low, b.box.base - 1):                # a thicker floor below: its rows inside
        for x, z in mine - rim:
            w.put(x, y, z, b.box.floor or b.box.walls)
    shut_onto_roofs(w, b)
    over.ladder = ladder_up(src, n, w, b, unders, plan, title_of)
    b.ladder = over.ladder + b.ladder


def shut_onto_roofs(w, b):
    """A window of `b` with a block right outside it (a roof below) is wall."""
    x, win = b.box, b.windows
    if not win:
        return
    for c in list(win.cells):
        wx, wy, wz = c
        dx, dz = (-1 if wx == x.x0 else 1 if wx == x.x1 else 0), (-1 if wz == x.z0 else 1 if wz == x.z1 else 0)
        i = int(x.storeys > 1 and wy >= x.storey_base(1))
        rows = range(wy, wy + win.of(i, 'tall'))
        if any(w.get(wx + dx, y, wz + dz) for y in rows):
            for y in rows:
                w.put(wx, y, wz, x.walls_of(i))
            win.cells.remove(c)


SIDES = (('back', (0, 1), '+z'), ('left', (-1, 0), '-x'), ('right', (1, 0), '+x'), ('front', (0, -1), '-z'))


def ladder_up(src, n, w, b, unders, plan, title_of):
    """A ladder from the floor below up through its floor, against a wall it
    shares with the plan's edge (its back first), in a room below, clear of
    windows and doors -> the ladder's (x, y, z)."""
    x0, x1, z0, z1 = b.at.rect
    for side, (dx, dz), facing in SIDES:
        wall = {'back': z1, 'front': z0, 'left': x0, 'right': x1}[side]
        along = range(x0 + 1, x1) if dz else range(z0 + 1, z1)
        for a in along:
            wx, wz = (a, wall) if dz else (wall, a)
            if (wx + dx, wz + dz) in plan:              # not on the plan's edge: no wall below
                continue
            lx, lz = wx - dx, wz - dz                   # the ladder, in front of the wall
            o = next((o for o in unders if o.box.x0 < lx < o.box.x1 and o.box.z0 < lz < o.box.z1), None)
            if o is None:
                continue
            bottom = o.box.storey_base(o.box.storeys - 1)
            rows = range(bottom, b.box.base)
            if any(not w.get(wx, y, wz) or w.get(wx, y, wz).name not in
                   {o.box.walls_of(o.box.storeys - 1), o.box.foot, o.box.corners_of(o.box.storeys - 1),
                    o.box.band, o.box.crown, b.box.walls} for y in rows):
                continue                                # a window, a door or nothing behind it
            if any(w.get(lx, y, lz) for y in range(bottom, b.at.floor_y)):
                continue                                # something in the room there
            if any(w.get(lx + ex, bottom + k, lz + ez) and w.get(lx + ex, bottom + k, lz + ez).name.endswith('_door')
                   for ex, ez in OUT.values() for k in (0, 1)):
                continue                                # in front of a door
            out = []
            for y in rows:
                w.put(lx, y, lz, LADDER_BLOCK, wall=facing)
                out.append((lx, y, lz))
            return out
    _err(src, n, f"there is no wall for a ladder up to the {title_of}: give it an edge on the edge of the "
                 f"plan below, over a room, with a wall clear of windows and doors")
