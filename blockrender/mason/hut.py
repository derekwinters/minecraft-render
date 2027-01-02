"""The hut words: a timber-framed hut with a gable, its lean-to and the
things of a woodcutter's yard.

    hut: 9 wide, 9 deep, walls 5 tall, door at 9, double door on the left at 9,
        windows 2 tall from row 2, front windows at 7 and 11, right windows at 8,
        tie beams at 7 and 9 and 11, lanterns at 9, hearth at 9, stack capped with polished diorite,
        chimney fire in pale oak trapdoors facing back, dark oak roof, dark oak log beams,
        spruce floor, stripped spruce log lintels, stripped spruce log frame,
        spruce trapdoor shutters, red tulip flower pots by the door, torches by the doors,
        dirt path to the lane
    log yard: left, 3 wide, from 2 to 13, dark oak roof, dark oak log posts 3 tall at 2 and 12, coarse dirt
    log stacks: cherry and dark oak and oak, at 2 5, 2 long, 3 and 2 and 3 high
    hand cart: at 2 2, 3 long
    sawbuck: at 5 2, 3 long, stripped spruce log in front, oak log behind

Every place is counted from the site's front-left corner, x from the left
and z from the front. In place of `box:`, `hut:` stands a hut `9 wide, 9
deep` from its `at:` corner: a course of the walls line's foot on the
ground row and under it, the walls' block on it for `walls 5 tall` (rows 1
to 5); a 45-degree gable of the `roof`'s planks and stairs along x, flush
with the walls, its ridge on the middle row, the gable ends of the walls'
block; a floor of the `floor` block. The theme's door in the front wall
`at 9`, a pair `on the left at 9` (that row and the next), a lintel of
the `lintels` block over each door, a torch either side outside (`torches
by the doors`). Panes `2 tall from row 2` in each wall at the places named
(x on the front and back, z on the sides), an open trapdoor of the
`shutters` block flat on the wall either side, where the wall beside the
pane is plain wall with nothing in front of it. Tie `beams` across the
walls' top row at each x named, a lantern hung under each `at` that z. The
`hearth` in the back wall's inner row at that x: a campfire between cheeks
of the walls' block 3 rows high under a mantel, its stack up to the ridge
row, `capped with` that block, a lit campfire on the cap in a ring of open
trapdoors (`chimney fire`). The `frame`: posts of that log at the four
corners and a plate round the walls' top row. A potted plant either side of
the front door (`flower pots by the door`), and a path of that block from
the door to the lane.

`log yard:` a lean-to roof of the `roof`'s stairs along that side of the hut,
`3 wide`, falling a row a block from the walls' top row, `from 2 to 13`
(front to back), on `posts` of that block at its outer edge, the ground
under it `coarse dirt`. `log stacks:` a stack of each wood's logs lying
left to right, one row each from `at` toward the back, `2 long`, each its
own height. `hand cart:` a cart 2 wide and `3 long` from `at`: a bed of
the wood's slabs on fence wheels at its corners, fence rails round its
right side and its left side's ends, a log lying front to back in the
middle of its left side. `sawbuck:` fence legs at the ends of two rows
`3 long`, a log lying along each.
"""
import re
from dataclasses import dataclass, field

from .keep import _read
from .reading import _block, _err

HUT = 'hut: 9 wide, 9 deep, walls 5 tall, door at 9, dark oak roof'
LEAN = 'log yard: left, 3 wide, from 2 to 13, dark oak roof, dark oak log posts 3 tall at 2 and 12, coarse dirt'
STACKS = 'log stacks: cherry and dark oak and oak, at 2 5, 2 long, 3 and 2 and 3 high'
CART = 'hand cart: at 2 2, 3 long'
SAWBUCK = 'sawbuck: at 5 2, 3 long, stripped spruce log in front, oak log behind'
WORDS = ('theme', 'site', 'yard', 'at', 'walls', 'hut', 'log yard', 'log stacks', 'hand cart', 'sawbuck',
         'storage cellar', 'chest run', 'copper chest', 'copper column', 'furniture')
FACE = {'front': '-z', 'back': '+z', 'left': '-x', 'right': '+x'}
SIDE = {'+x': (1, 0), '-x': (-1, 0), '+z': (0, 1), '-z': (0, -1)}
BACK = {'+x': '-x', '-x': '+x', '+z': '-z', '-z': '+z'}
NUMS = r'(\d+(?:(?:, | and )\d+)*)'


def _ints(s):
    return [int(v) for v in re.findall(r'\d+', s)]


@dataclass
class Hut:
    wide: int = 9
    deep: int = 9
    tall: int = 5
    door: int = None
    pair: tuple = None                  # (side, z): a double door in that side wall
    win_tall: int = 2
    win_up: int = 2
    windows: dict = field(default_factory=dict)
    ties: tuple = ()
    lantern_z: int = None
    hearth: int = None
    cap: str = 'polished_diorite'
    fire: str = None                    # the chimney fire's trapdoors' block
    fire_facing: str = '-z'
    roof: str = 'dark_oak_planks'
    beam: str = 'dark_oak_log'
    floor: str = 'spruce_planks'
    lintel: str = 'stripped_spruce_log'
    frame: str = None
    shutters: str = None
    pots: str = None
    torches: bool = False
    path: str = None


@dataclass
class LeanTo:
    side: str = 'left'
    wide: int = 3
    span: tuple = (0, 0)
    roof: str = 'dark_oak_planks'
    post: str = 'dark_oak_log'
    post_tall: int = 3
    posts: tuple = ()
    ground: str = 'coarse_dirt'


@dataclass
class LogStacks:
    woods: list
    at: tuple
    long: int = 2
    high: list = field(default_factory=list)


@dataclass
class HandCart:
    at: tuple
    long: int = 3
    wood: str = 'spruce'
    wheels: str = 'oak_fence'
    load: str = 'oak_log'


@dataclass
class Sawbuck:
    at: tuple
    long: int = 3
    front: str = 'stripped_spruce_log'
    behind: str = 'oak_log'
    legs: str = 'oak_fence'


def _roof(b):
    """'dark oak' or 'dark oak planks' -> the planks."""
    return b if b.endswith('_planks') else b + '_planks' if not b.endswith(('_tiles', '_bricks')) else b


def read_hut(src, n, value):
    k = Hut()
    b = lambda s: _block(src, n, s)                     # noqa: E731
    put = lambda **kw: k.__dict__.update(kw)           # noqa: E731
    _read(src, n, value, 'a hut', [
        (r'(\d+) wide', lambda g: put(wide=int(g[1]))),
        (r'(\d+) deep', lambda g: put(deep=int(g[1]))),
        (r'walls (\d+) tall', lambda g: put(tall=int(g[1]))),
        (r'door at (\d+)', lambda g: put(door=int(g[1]))),
        (r'double door on the (left|right) at (\d+)', lambda g: put(pair=(g[1], int(g[2])))),
        (r'windows (\d+) tall from row (\d+)', lambda g: put(win_tall=int(g[1]), win_up=int(g[2]))),
        (r'(front|back|left|right) windows at ' + NUMS, lambda g: k.windows.update({g[1]: _ints(g[2])})),
        (r'tie beams at ' + NUMS, lambda g: put(ties=tuple(_ints(g[1])))),
        (r'lanterns at (\d+)', lambda g: put(lantern_z=int(g[1]))),
        (r'hearth at (\d+)', lambda g: put(hearth=int(g[1]))),
        (r'stack capped with (.+)', lambda g: put(cap=b(g[1]))),
        (r'chimney fire in (.+?) trapdoors(?: facing (front|back|left|right))?',
         lambda g: put(fire=b(g[1]).removesuffix('_planks') + '_trapdoor', fire_facing=FACE[g[2] or 'front'])),
        (r'(.+?) roof', lambda g: put(roof=_roof(b(g[1])))),
        (r'(.+?) beams', lambda g: put(beam=b(g[1]))),
        (r'(.+?) floor', lambda g: put(floor=b(g[1]))),
        (r'(.+?) lintels', lambda g: put(lintel=b(g[1]))),
        (r'(.+?) frame', lambda g: put(frame=b(g[1]))),
        (r'(.+?) shutters', lambda g: put(shutters=b(g[1]))),
        (r'(.+?) flower pots by the door', lambda g: put(pots=b(g[1]))),
        (r'torches by the doors', lambda g: put(torches=True)),
        (r'(.+?) to the lane', lambda g: put(path=b(g[1]))),             # the path's block
    ], HUT)
    if k.door is None:
        _err(src, n, f"say where the hut's door is, like '{HUT}'")
    return k


def read_log_yard(src, n, value):
    k = LeanTo()
    b = lambda s: _block(src, n, s)                     # noqa: E731
    put = lambda **kw: k.__dict__.update(kw)           # noqa: E731
    _read(src, n, value, 'a log yard', [
        (r'(left|right)', lambda g: put(side=g[1])),
        (r'(\d+) wide', lambda g: put(wide=int(g[1]))),
        (r'from (\d+) to (\d+)', lambda g: put(span=(int(g[1]), int(g[2])))),
        (r'(.+?) roof', lambda g: put(roof=_roof(b(g[1])))),
        (r'(.+?) posts (\d+) tall at ' + NUMS, lambda g: put(post=b(g[1]), post_tall=int(g[2]),
                                                           posts=tuple(_ints(g[3])))),
        (r'(.+)', lambda g: put(ground=b(g[1]))),
    ], LEAN)
    return k


def read_log_stacks(src, n, value):
    got = {}
    _read(src, n, value, 'log stacks', [
        (r'at (\d+) (\d+)', lambda g: got.update(at=(int(g[1]), int(g[2])))),
        (r'(\d+) long', lambda g: got.update(long=int(g[1]))),
        (r'(\d+(?: and \d+)*) high', lambda g: got.update(high=_ints(g[1]))),
        (r'([a-z ]+)', lambda g: got.update(woods=['_'.join(w.split()) for w in g[1].split(' and ')])),
    ], STACKS)
    if 'at' not in got or 'woods' not in got:
        _err(src, n, f"say the woods and where the first stack stands, like '{STACKS}'")
    for wd in got['woods']:
        _block(src, n, wd.replace('_', ' ') + ' log')
    high = got.get('high', [3] * len(got['woods']))
    if len(high) != len(got['woods']):
        _err(src, n, f"a height for each stack: {len(got['woods'])} woods, {len(high)} heights")
    return LogStacks(got['woods'], got['at'], got.get('long', 2), high)


def read_hand_cart(src, n, value):
    got = {}
    b = lambda s: _block(src, n, s)                     # noqa: E731
    _read(src, n, value, 'a hand cart', [
        (r'at (\d+) (\d+)', lambda g: got.update(at=(int(g[1]), int(g[2])))),
        (r'(\d+) long', lambda g: got.update(long=int(g[1]))),
        (r'(.+?) wheels', lambda g: got.update(wheels=b(g[1]))),
        (r'(.+?) load', lambda g: got.update(load=b(g[1]))),
        (r'(.+)', lambda g: got.update(wood=b(g[1]).removesuffix('_planks'))),
    ], CART)
    if 'at' not in got:
        _err(src, n, f"say where the cart stands, like '{CART}'")
    if got.get('long', 3) < 3:
        _err(src, n, 'a hand cart is 3 long or more: wheels at its ends, its load between')
    return HandCart(**got)


def read_sawbuck(src, n, value):
    got = {}
    b = lambda s: _block(src, n, s)                     # noqa: E731
    _read(src, n, value, 'a sawbuck', [
        (r'at (\d+) (\d+)', lambda g: got.update(at=(int(g[1]), int(g[2])))),
        (r'(\d+) long', lambda g: got.update(long=int(g[1]))),
        (r'(.+?) in front', lambda g: got.update(front=b(g[1]))),
        (r'(.+?) behind', lambda g: got.update(behind=b(g[1]))),
        (r'(.+?) legs', lambda g: got.update(legs=b(g[1]))),
    ], SAWBUCK)
    if 'at' not in got:
        _err(src, n, f"say where the sawbuck stands, like '{SAWBUCK}'")
    return Sawbuck(**got)


def build(w, box, k, roles, site_w, site_d, lane, lean=None, stacks=None, cart=None, sawbuck=None,
          cellar=None):
    """Lay the hut, its lean-to, yard things and the cellar under it in `w`
    (the site's ground laid already) -> its cells, for labels and checks.
    `cellar`: (dig-and-stair, room) from storage_cellar.build, or None."""
    R = roles
    x0, x1, z0, z1 = box.x0, box.x1, box.z0, box.z1
    H = k.tall
    put = lambda x, y, z, role, **p: w.put(x, y, z, R.get(role, role), **p)   # noqa: E731
    for x in range(x0, x1 + 1):                                     # the foot under the walls, the floor inside
        for z in range(z0, z1 + 1):
            edge = x in (x0, x1) or z in (z0, z1)
            put(x, -1, z, 'base' if edge else 'floor')
    if lean:                                                        # the ground under the lean-to
        lx = range(x0 - lean.wide, x0) if lean.side == 'left' else range(x1 + 1, x1 + 1 + lean.wide)
        for x in lx:
            for z in range(min(lean.span), max(lean.span) + 1):
                put(x, -1, z, lean.ground)
    for x in range(x0, x1 + 1):                                     # the walls on their foot course
        for z in range(z0, z1 + 1):
            if x in (x0, x1) or z in (z0, z1):
                put(x, 0, z, 'base')
                for y in range(1, H + 1):
                    put(x, y, z, 'wall')
    zr = (z0 + z1) // 2                                             # the gable along x, its ends
    yr = H + 1 + (zr - z0)
    rows = []
    for z in range(z0, z1 + 1):
        f = '+z' if z < zr else '-z' if z > zr else None
        rows.append((z, yr - abs(z - zr), f))
    for z, y, f in rows:
        for x in range(x0, x1 + 1):
            if f is None:
                put(x, y, z, 'roof')
            else:
                put(x, y, z, 'roof_stairs', facing=f)
    for x in (x0, x1):
        for z, y, _ in rows:
            for yy in range(H + 1, y):
                put(x, yy, z, 'wall')
    fx = k.door                                                     # the front door
    w.remove(fx, 0, z0)
    w.remove(fx, 1, z0)
    for half, dy in (('lower', 0), ('upper', 1)):
        put(fx, dy, z0, 'door', facing='-z', hinge='left', open=False, half=half)
    put(fx, -1, z0, 'base')
    put(fx, 2, z0, 'lintel')
    if k.torches:
        for x in (fx - 1, fx + 1):
            put(x, 2, z0 - 1, 'torch', wall='+z')
    pair = None
    if k.pair:                                                      # the double door in a side wall
        side, pz = k.pair
        px, out = (x0, '-x') if side == 'left' else (x1, '+x')
        cells = [(px, pz), (px, pz + 1)]
        for x, z in cells:
            w.remove(x, 0, z)
            w.remove(x, 1, z)
        hinges = ('right', 'left') if out == '-x' else ('left', 'right')
        for (x, z), hg in zip(cells, hinges):
            for half, dy in (('lower', 0), ('upper', 1)):
                put(x, dy, z, 'door', facing=out, hinge=hg, open=False, half=half)
        for x, z in cells:
            put(x, 2, z, 'lintel')
        for x, z in cells:
            put(x, -1, z, 'base')
        if k.torches:
            ox = px - 1 if out == '-x' else px + 1
            for z in (pz - 1, pz + 2):
                put(ox, 2, z, 'torch', wall=BACK[out])
        pair = cells
    wins = [(x, z0, 'x', '-z') for x in k.windows.get('front', ())] + \
           [(x, z1, 'x', '+z') for x in k.windows.get('back', ())] + \
           [(x0, z, 'z', '-x') for z in k.windows.get('left', ())] + \
           [(x1, z, 'z', '+x') for z in k.windows.get('right', ())]
    for x, z, ax, _ in wins:                                        # panes
        for y in range(k.win_up, k.win_up + k.win_tall):
            put(x, y, z, 'glass', axis=ax)
    for x in k.ties:                                                # tie beams, a lantern under each
        for z in range(z0 + 1, z1):
            put(x, H, z, 'beam', axis='z')
        if k.lantern_z is not None:
            put(x, H - 1, k.lantern_z, 'lantern', hanging=True)
    treads = cellar[0]() if cellar else []
    hearth = None
    if k.hearth is not None:                                        # the hearth in the back wall, its stack
        hx, zb = k.hearth, z1 - 1
        for x in (hx - 1, hx + 1):
            for y in range(0, 3):
                put(x, y, zb, 'wall')
        put(hx, 2, zb, 'wall')
        w.put(hx, 0, zb, 'campfire')
        for y in range(3, yr + 1):
            put(hx, y, zb, 'wall')
        put(hx, yr, zb, k.cap)
        if k.fire:                                                  # a lit campfire on the cap, trapdoors round it
            w.put(hx, yr + 1, zb, 'campfire', lit=True, facing=k.fire_facing)
            for dx, dz in SIDE.values():
                if w.get(hx + dx, yr + 1, zb + dz) is None:
                    w.put(hx + dx, yr + 1, zb + dz, k.fire, facing=next(f for f, v in SIDE.items()
                                                                       if v == (-dx, -dz)),
                          half='bottom', open=True)
        hearth = (hx, 0, zb)
    room = cellar[1]() if cellar else None
    posts = []
    if lean:                                                        # the lean-to's roof falling outward, its posts
        sgn = -1 if lean.side == 'left' else 1
        edge = x0 - 1 if lean.side == 'left' else x1 + 1
        stairs = lean.roof.removesuffix('_planks') + '_stairs'
        for i in range(lean.wide):
            x = edge + sgn * i
            for z in range(min(lean.span), max(lean.span) + 1):
                w.put(x, H - i, z, stairs, facing='+x' if sgn < 0 else '-x')
        ox = edge + sgn * (lean.wide - 1)
        for z in lean.posts:
            for y in range(lean.post_tall):
                w.put(ox, y, z, lean.post)
            posts.append((ox, z))
    if stacks:                                                      # the log stacks, a row each
        sx, sz = stacks.at
        for i, (wd, hh) in enumerate(zip(stacks.woods, stacks.high)):
            for x in range(sx, sx + stacks.long):
                for y in range(hh):
                    w.put(x, y, sz + i, f'{wd}_log', axis='x')
    if cart:                                                        # the hand cart
        cx, cz = cart.at
        zs = range(cz, cz + cart.long)
        for x in (cx, cx + 1):
            for z in zs:
                w.put(x, 1, z, f'{cart.wood}_slab', half='bottom')
        for x in (cx, cx + 1):
            for z in (cz, cz + cart.long - 1):
                w.put(x, 0, z, cart.wheels)
        for z in zs:
            w.put(cx + 1, 2, z, f'{cart.wood}_fence')
            if z in (cz, cz + cart.long - 1):
                w.put(cx, 2, z, f'{cart.wood}_fence')
            else:
                w.put(cx, 2, z, cart.load, axis='z')
                w.put(cx, 1, z, cart.load, axis='z')
    if sawbuck:                                                     # legs at the ends of two rows, a log on each
        bx, bz = sawbuck.at
        for x in (bx, bx + sawbuck.long - 1):
            for z in (bz, bz + 1):
                w.put(x, 0, z, sawbuck.legs)
        for x in range(bx, bx + sawbuck.long):
            w.put(x, 1, bz, sawbuck.front, axis='x')
            w.put(x, 1, bz + 1, sawbuck.behind, axis='x')
    wall = R['wall']                                                # the frame: a plate round the top, corner posts
    if k.frame:
        for x in range(x0, x1 + 1):
            for z in (z0, z1):
                if _is(w, x, H, z, wall):
                    w.put(x, H, z, k.frame, axis='x')
        for z in range(z0 + 1, z1):
            for x in (x0, x1):
                if _is(w, x, H, z, wall):
                    w.put(x, H, z, k.frame, axis='z')
        for x in (x0, x1):
            for z in (z0, z1):
                for y in range(1, H + 1):
                    if _is(w, x, y, z, wall):
                        w.put(x, y, z, k.frame)
    if k.shutters:                                                  # open trapdoors either side of each pane
        for out, along, cells in (('-z', 'x', [(x, z0) for x in k.windows.get('front', ())]),
                                  ('+z', 'x', [(x, z1) for x in k.windows.get('back', ())]),
                                  ('-x', 'z', [(x0, z) for z in k.windows.get('left', ())]),
                                  ('+x', 'z', [(x1, z) for z in k.windows.get('right', ())])):
            _shutters(w, [(x, y, z) for x, z in cells for y in range(k.win_up, k.win_up + k.win_tall)],
                      out, along, k.shutters, {wall})
    if k.pots:                                                      # a potted plant either side of the door
        for x in (fx - 1, fx + 1):
            if w.get(x, 0, z0 - 1) is None and w.get(x, -1, z0 - 1) is not None:
                w.put(x, 0, z0 - 1, 'flower_pot', plant=k.pots)
    path = []
    if k.path:                                                      # the path from the door to the lane
        ground = R.get('ground', 'grass_block')
        for z in range(z0 - 1, lane - 1, -1):
            b_ = w.get(fx, -1, z)
            if b_ is not None and b_.name == ground and w.get(fx, 0, z) is None:
                w.put(fx, -1, z, k.path)
                path.append((fx, z))
    return dict(box=(x0, x1, z0, z1), ridge=yr, ridge_z=zr, wall_top=H, door=(fx, 0, z0), pair=pair,
                hearth=hearth, treads=treads, cellar=room, posts=posts, path=path)


def _is(w, x, y, z, name):
    b = w.get(x, y, z)
    return b is not None and b.name == name


def _shutters(w, panes, out, along, block, plain):
    """An open trapdoor flat on the wall either side of each pane, in front
    of the wall beside it, where that is plain wall and not the one block
    between two panes, and nothing else stands in front of it."""
    ox, oz = SIDE[out]
    heights = {}
    for x, y, z in panes:
        heights.setdefault((x, z), []).append(y)
    for x, y, z in panes:
        for d in (-1, 1):
            wx, wz = (x + d, z) if along == 'x' else (x, z + d)
            beside = w.get(wx, y, wz)
            if beside is None or beside.name not in plain:
                continue
            nxt = w.get(*((wx + d, y, wz) if along == 'x' else (wx, y, wz + d)))
            if nxt is not None and nxt.name.startswith('glass'):
                continue
            cx, cz = wx + ox, wz + oz
            if any(w.get(cx, yy, cz) is not None and w.get(cx, yy, cz).name != block for yy in heights[(x, z)]):
                continue
            w.put(cx, y, cz, block, open=True, facing=BACK[out], half='bottom')
