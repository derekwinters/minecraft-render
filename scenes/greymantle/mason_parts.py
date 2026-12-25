"""Greymantle for Mason (blockrender/mason): roles, weathering and parts.

`.mason` files that say `style: greymantle` get from here:

  * the ROLE TABLE: styles/greymantle.json's roles, its colourway accents
    (`colourway: light` -> accent_a = polished diorite, ...) and the file's own
    `roles:` overrides, through castlekit's Roles (the same resolver the
    Python forms use);
  * the DEFAULT ROLES a line may leave out: walls get a base course and a
    footing of the `base` role (`walls: height 5`), on top of the language's
    own defaults (walls `wall`, beams `timber`, path `path`, ...);
  * the WEATHERING: the style's mix (stone bricks -> cracked / mossy) picked by
    a hash of each block's position and the seed (default: the style's salt,
    "kit", so a Mason build weathers exactly like a castlekit form), and the
    same table read backwards (cracked / mossy -> stone bricks) so the
    look-around statements see a weathered brick as plain wall;
  * three WALL RECIPES (blockrender/mason/walls.py), so a room writes
    `walls: <recipe>, height N` and every wall cell is textured by its role:

      stone            the stone storey: cobblestone footing and plinth, stone-brick
                       field (it weathers), the colourway's accent band as the top
                       course, a chiseled lintel over each door
      timber frame     timber and plaster: dark-oak sill beams under the wall, posts at
                       the corners and wherever a partition meets the wall, a plate
                       round the top, calcite plaster between; corbels under the posts
                       of a jettied wall; a king post in a gable end of this recipe
      framed           the `wall` role (planks, stone) on a cobblestone footing and
                       base course, the warm-trim posts at the corners and a plate on
                       top (frame_post, frame_plate), a lintel over each door

    and DEFAULT ROLES for them that a file's `roles:` may override (plaster,
    frame, corbel, frame_post, frame_plate, ceiling, partition);
  * five PARTS, for the pieces whose geometry is genuinely algorithmic (the
    first four are thin wrappers over castlekit/parts.py):

      cellar shell     the storage cellar's ring, slabs and dig (storage_cellar_shell)
      storage cellar   the one storage room, drawn from a plan grid (storage_cellar)
      cellar stair     the straight cellar flight, solid under every tread (cellar_stair)
      chimney fire     the style's campfire and trapdoor housing on a stack (chimney_fire)
      scissor stair    an up flight over a cellar flight in one 1-wide strip, both
                       from one landing cell (the tavern's; tavern_kit.stairs)
"""
import os
import random
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

from castlekit import Canvas                         # noqa: E402
from castlekit import parts as P                     # noqa: E402
from castlekit.style import Style as CastleStyle     # noqa: E402
from blockrender.mason.parts import Part             # noqa: E402
from blockrender.mason.walls import Recipe           # noqa: E402
from blockrender.mason.space import OPP, VEC         # noqa: E402

STYLE = 'greymantle'
DEFAULTS = {
    'walls': {'base course': 'base', 'footing': 'base'},
}
# roles the wall recipes use that the style table (styles/greymantle.json) does not
# have; a file's roles: overrides them (HOUSE STYLE: the tavern's timber frame and the
# warm trim of the castlekit forms)
RECIPE_ROLES = {
    'plaster': 'calcite', 'frame': 'dark_oak_log', 'corbel': 'dark_oak_stairs',
    'frame_post': 'stripped_spruce_log', 'frame_plate': 'stripped_spruce_log',
    'ceiling': 'spruce_planks', 'partition': 'calcite',
}
RECIPES = (
    Recipe('stone', field='wall', footing='base', base='base', top='accent_a',
           door_lintel='feature',
           doc='stone storey: cobblestone footing and plinth, stone bricks, accent band on top'),
    Recipe('timber frame', field='plaster', footing='frame', top='frame', posts='frame',
           partition_posts=True, laid_along=('footing', 'top'), corbels='corbel',
           gable_post='frame',
           doc='timber and plaster: sill, corner and partition posts, plate, jetty corbels'),
    Recipe('framed', field='wall', footing='base', base='base', top='frame_plate',
           posts='frame_post', laid_along=('top',), door_lintel='feature',
           doc='the wall role on a cobblestone base, warm-trim corner posts and plate'),
)
INTO = VEC
DIRN = {v: k for k, v in VEC.items()}


def _weather(ck):
    cfg = ck.weathering

    def weather(world, seed):
        """castlekit Style.weather with the seed as the hash salt."""
        if not cfg:
            return
        base = ck.data['roles'][cfg['role']]
        mix = [tuple(m) for m in cfg['mix']]
        salt = cfg.get('salt', '') if seed is None else seed
        for pos, b in sorted(world.items()):
            if b.name == base:
                r = random.Random(zlib.crc32(f'{pos}{salt}'.encode())).random()
                acc, pick = 0.0, mix[-1][0]
                for name, f in mix:
                    acc += f
                    if r < acc:
                        pick = name
                        break
                world.put(*pos, pick, **b.props)
    return weather


# ------------------------------------------------------------------ parts
def cellar_shell(ctx, o, plan):
    ring = o.get('at') or ctx.c.plot.box
    C = -o['depth']
    low = C - 1 if o.get('sunken strip') else C
    P.storage_cellar_shell(ctx.canvas(), (ring.x0, ring.x1, ring.z0, ring.z1), C,
                           dig=bool(o.get('dig')), low=low)


def cellar_stair(ctx, o, plan):
    if ('x' in o) == ('z' in o):
        raise ctx.error('cellar stair: give the flight\'s line as x N (a flight along z) '
                        'or z N (along x)')
    s = o['x'] if 'x' in o else o['z']
    f = o['climbing']
    if ('x' in o) != (f in ('+z', '-z')):
        raise ctx.error('cellar stair: a flight on an x line climbs north/south (+z/-z), '
                        'on a z line east/west (+x/-x)')
    P.cellar_stair(ctx.canvas(), s, o['from'], o['depth'], f,
                   step=o.get('step', 'vault_stairs'), fill=o.get('fill', 'vault_wall'),
                   headroom=o.get('headroom', 3))


def chimney_fire(ctx, o, plan):
    opts = P.chimney_opts(ctx.c.style.castle.p, {})
    if 'housing' in o:
        opts['housing'] = o['housing']
    if 'fire' in o:
        opts['fire'] = o['fire']
    if 'hay' in o:
        opts['signal_hay'] = o['hay']
    P.chimney_fire(ctx.canvas(), o['x'], o['z'], o['top'], opts)


def scissor_stair(ctx, o, plan):
    """The tavern's scissor stair (tavern/tavern_kit.py, stairs()): in one
    1-wide strip, an UP flight of `up` treads (block y 0 .. up-1) climbing
    toward the landing cell and, under it, a CELLAR flight of `down` treads
    (block y -2 down) going away from the same landing; both climb `climbing`.
    Reads the ground-floor row (y -1) under the strip, after carving
    `headroom` clear rows over every tread: under the up flight's low end the
    `stringer` stays only where that floor stays, and the `railing` goes on
    `railing side` of the cellar flight only where the floor was opened."""
    f = o['climbing']
    along_x = f in ('+x', '-x')
    if ('x' in o) == ('z' in o) or ('z' in o) != along_x:
        raise ctx.error('scissor stair: a flight climbing left/right (along x) takes "z N" '
                        '(its strip), one climbing front/back takes "x N"')
    s = o['z'] if along_x else o['x']
    da = VEC[f][0] if along_x else VEC[f][1]
    land, n_up, n_down, head = o['landing'], o['up'], o['down'], o.get('headroom', 3)

    def cell(a, y):
        return (a, y, s) if along_x else (s, y, a)

    up = [cell(land - da * (n_up - k), k) for k in range(n_up)]
    down = [cell(land - da * (1 + k), -2 - k) for k in range(n_down)]
    bottom = -2 - (n_down - 1)                      # the cellar's walking level
    keep = {(x, y + dy, z) for x, y, z in up + down for dy in range(1, head + 1)}
    c = ctx.canvas()
    for x, y, z in up:
        c.put_block(x, y, z, o['step'], facing=f, half='bottom')
        for yy in range(0, y):                      # closed under its low end
            if (x, yy, z) not in keep and c.get(x, -1, z) is not None:
                c.put_block(x, yy, z, o['stringer'])
    for x, y, z in down:
        c.put_block(x, y, z, o['cellar step'], facing=f, half='bottom')
        for yy in range(bottom, y):
            c.put_block(x, yy, z, o['fill'])
    for p in sorted(keep):
        c.remove(*p)
    for x, y, z in up:                              # stringers only where the floor stays
        if c.get(x, -1, z) is None:
            for yy in range(0, y):
                c.remove(x, yy, z)
    rx, rz = VEC[o['railing side']]
    for x, y, z in down:                            # the railing beside the opened floor
        if c.get(x, -1, z) is None:
            c.put_block(x + rx, 0, z + rz, o['railing'])


CELLAR_KINDS = {
    'wall': {}, 'floor': {}, 'stair': {}, 'leave': {},
    'stair foot': {'button': 'dir', 'lantern above': 'flag'},
    'iron door': {},
    'chest run': {'bay': 'text', 'facing': 'dir', 'woods': 'words'},
    'pillar': {}, 'strip': {}, 'step': {'climbing': 'dir'},
    'spine wall': {'high': 'int'},
    'spine chests': {'bay': 'text', 'facing': 'dir'},
    'copper chest': {'bay': 'text', 'facing': 'dir'},
    'copper golem': {'bay': 'text'},
    'lantern': {},
    'tool chest': {'facing': 'dir', 'frames': 'words'},
}


def _line(cells, ctx, node, what):
    """Cells of a straight, unbroken run, in increasing order."""
    cells = sorted(cells)
    xs, zs = {c[0] for c in cells}, {c[1] for c in cells}
    if len(xs) > 1 and len(zs) > 1:
        raise ctx.error(f'{what}: its cells are not in one straight line', node)
    for a, b in zip(cells, cells[1:]):
        if abs(a[0] - b[0]) + abs(a[1] - b[1]) != 1:
            raise ctx.error(f'{what}: its cells have a gap between {a} and {b}', node)
    return cells


def storage_cellar(ctx, o, plan):
    """The storage room from a plan grid at the cellar floor (see LEGEND in
    docs/tools/mason.md, "storage cellar")."""
    from blockrender.mason.syntax import suggest
    C = -o['depth']
    plan.level = C                    # labels may say "at plan storage cellar: D"
    kinds = {}
    for ch, e in plan.legend.items():
        ph = e.phrases()
        k = ' '.join(ph[0]).lower()
        if k not in CELLAR_KINDS:
            raise ctx.error(f'storage cellar legend: unknown "{k}"{suggest(k, CELLAR_KINDS)}; '
                            f'one of: {", ".join(CELLAR_KINDS)}', e)
        kinds[ch] = (k, ctx.opts(ph[1:], CELLAR_KINDS[k], e), e)
    by = {}
    for ch, (k, _, _) in kinds.items():
        by.setdefault(k, []).append(ch)

    def cells_of(kind):
        return [q for ch in by.get(kind, ()) for q in plan.where(ch)]

    def one(kind):
        cs = cells_of(kind)
        if len(cs) != 1:
            raise ctx.error(f'storage cellar: the grid needs exactly one {kind} cell, has {len(cs)}',
                            plan.node)
        ch = by[kind][0]
        return cs[0], kinds[ch][1]

    b = plan.box
    r0x, r1x, r0z, r1z = b.x0, b.x1, b.z0, b.z1
    for x, z, ch in plan.cells:
        on_ring = x in (r0x, r1x) or z in (r0z, r1z)
        if on_ring and kinds[ch][0] != 'wall':
            raise ctx.error(f'storage cellar: cell ({x}, {z}) "{ch}": the outer ring must be '
                            f'all wall', plan.node)
    solid = [q for q in cells_of('wall') + cells_of('iron door')      # the door is cut in a wall
             if not (q[0] in (r0x, r1x) or q[1] in (r0z, r1z))]
    inside = {(x, z) for x in range(r0x + 1, r1x) for z in range(r0z + 1, r1z)}
    room = inside - set(solid)
    band_cells = [q for q in solid if any((q[0] + a, q[1] + c) in room for a, c in INTO.values())]
    runs, first = [], {}
    for ch in by.get('chest run', ()):
        _, ro, e = kinds[ch]
        cells = _line(plan.where(ch), ctx, e, f'chest run "{ch}"')
        f = ro['facing']
        woods = [None if w == 'spare' else w for w in ro.get('woods', [])]
        runs.append(dict(bay=ro['bay'], id=ch, cells=cells, face=f, wall=OPP[f], into=INTO[f],
                         woods=woods,
                         col_items=[(f'{k}_log', f'{k}_planks', f'stripped_{k}_log') if k else
                                    (None, None, None) for k in woods]))
        for k in woods:
            if k:
                first.setdefault(ro['bay'], f'{k}_log')
    spines = []
    if by.get('spine wall'):
        ch = by['spine wall'][0]
        _, so, e = kinds[ch]
        mid = _line(plan.where(ch), ctx, e, 'spine wall')
        along = 'z' if len({q[0] for q in mid}) == 1 else 'x'
        u = [q[1] if along == 'z' else q[0] for q in mid]
        vm = mid[0][0] if along == 'z' else mid[0][1]
        sides, bays = [], []
        for sc in by.get('spine chests', ()):
            _, co, ce = kinds[sc]
            cs = plan.where(sc)
            v = {q[0] if along == 'z' else q[1] for q in cs}
            if len(v) != 1:
                raise ctx.error('spine chests: one straight line beside the spine wall', ce)
            sides.append((v.pop(), co['facing'], OPP[co['facing']]))
            bays.append(co['bay'])
        spines.append(dict(along=along, span=(min(u), max(u)), mid=vm, high=so.get('high', 2),
                           sides=sides, bays=bays))
    golems = {}
    for ch in by.get('copper golem', ()):
        _, go, e = kinds[ch]
        cs = plan.where(ch)
        if len(cs) != 1:
            raise ctx.error(f'copper golem "{ch}": one cell, not {len(cs)}', e)
        golems[go['bay']] = cs[0]
    coppers = {}
    for ch in by.get('copper chest', ()):
        _, co, e = kinds[ch]
        cs = plan.where(ch)
        if len(cs) != 1:
            raise ctx.error(f'copper chest "{ch}": one cell, not {len(cs)}', e)
        bay = co['bay']
        if bay not in golems:
            raise ctx.error(f'copper chest bay {bay} has no copper golem in the legend', e)
        coppers[bay] = dict(at=cs[0], facing=co['facing'], golem=golems[bay],
                            golem_facing=co['facing'], drop=True, barrel=True,
                            barrel_item=first.get(bay))
    (dx, dz), _ = one('iron door')
    (fx, fz), fo = one('stair foot')
    side = (dx - fx, dz - fz)
    if side not in DIRN:
        raise ctx.error('storage cellar: the iron door must be next to the stair foot', plan.node)
    face_out = OPP[DIRN[side]]
    band = C + o.get('band', 2)
    steps = []
    for ch in by.get('step', ()):
        for q in plan.where(ch):
            steps.append((q, kinds[ch][1]['climbing']))
    S = dict(
        ring=(r0x, r1x, r0z, r1z), chest_high=o.get('chests high', 3), spacer=bool(o.get('spacers')),
        band_up=o.get('band', 2), cornice_up=o.get('cornice', 3), solid=solid,
        band_cells=band_cells, treads=[], door=(dx, dz, face_out, 'left'),
        buttons=[((dx + side[0], band, dz + side[1]), face_out),
                 ((fx, band, fz), fo.get('button', OPP[DIRN[side]]))],
        runs=runs, pillars=cells_of('pillar'), strip=set(cells_of('strip') + cells_of('step')),
        step_stairs=steps, spines=spines, coppers=coppers, lanterns=cells_of('lantern'),
        frames=o.get('frames', 'labelled'))
    c = ctx.canvas()
    out = P.storage_cellar(c, S, C)
    for ch in by.get('tool chest', ()):
        _, to, e = kinds[ch]
        for tx, tz in plan.where(ch):
            tf = to['facing']
            c.put_block(tx, C, tz, 'chest', facing=tf)
            for y, item in zip((out['band'], out['cornice']), to.get('frames', [])):
                c.put_block(tx, y, tz, 'item_frame', wall=OPP[tf], item=item)
    if fo.get('lantern above'):
        c.put(fx, out['cornice'], fz, 'lantern', hanging=True)


def _weathered(ck):
    """{weathered block: base block} from the style's weathering table, e.g.
    cracked_stone_bricks -> stone_bricks: the look-around statements count a
    weathered block as the block it came from."""
    cfg = ck.weathering
    if not cfg:
        return {}
    base = ck.data['roles'][cfg['role']]
    return {name: base for name, _ in cfg['mix'] if name != base}


def setup(style):
    ck = CastleStyle(STYLE)
    style.castle = ck
    style.role_table = lambda colourway, overrides: {
        **RECIPE_ROLES, **ck.roles(colourway, overrides).map, **overrides}
    style.weatherer = _weather(ck)
    style.weathered = _weathered(ck)
    style.default_seed = (ck.weathering or {}).get('salt')
    style.weathers_by_position = True       # the weathering hashes each block's position
    for recipe in RECIPES:
        style.add_recipe(recipe)
    style.defaults = DEFAULTS
    style.canvas = lambda world, resolve: Canvas(world, (0, 0, 0), 0, resolve)
    style.add(Part('cellar shell', cellar_shell, required=('depth',),
                   keys={'at': 'anchor', 'depth': 'int', 'dig': 'flag', 'sunken strip': 'flag'},
                   doc='the storage cellar ring, its two slabs and the dig under the plot'))
    style.add(Part('storage cellar', storage_cellar, plan=True, required=('depth',),
                   keys={'at': 'anchor', 'depth': 'int', 'chests high': 'int', 'spacers': 'flag',
                         'band': 'int', 'cornice': 'int', 'frames': ('labelled', 'open')},
                   doc='the one storage room (chest runs, spine, copper golems) from a plan grid'))
    style.add(Part('cellar stair', cellar_stair, required=('from', 'depth', 'climbing'),
                   keys={'x': 'int', 'z': 'int', 'from': 'int', 'depth': 'int', 'climbing': 'dir',
                         'step': 'block', 'fill': 'block', 'headroom': 'int'},
                   doc='a straight cellar flight, 1 wide, solid under every tread'))
    style.add(Part('chimney fire', chimney_fire, required=('x', 'z', 'top'),
                   keys={'x': 'int', 'z': 'int', 'top': 'int',
                         'housing': ('trapdoor', 'wide', 'none'), 'fire': 'bool', 'hay': 'bool'},
                   doc="the style's lit campfire and its housing on a chimney's top row"))
    style.add(Part('scissor stair', scissor_stair,
                   required=('landing', 'up', 'down', 'climbing', 'step', 'cellar step',
                             'stringer', 'fill', 'railing', 'railing side'),
                   keys={'x': 'int', 'z': 'int', 'landing': 'int', 'up': 'int', 'down': 'int',
                         'climbing': 'dir', 'step': 'block', 'cellar step': 'block',
                         'stringer': 'block', 'fill': 'block', 'railing': 'block',
                         'railing side': 'dir', 'headroom': 'int'},
                   doc='an up flight over a cellar flight in one 1-wide strip, from one landing'))
