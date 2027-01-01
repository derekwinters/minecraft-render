"""The Norse timber words (the Frosthaven style): a timber hall with an
upturned roof, and the village round it: its long fire, the yard's lantern
poles, woodpiles, drying racks and spruces, a log palisade with its gate and
a watchtower, a plank jetty over open water and a longship.

    norse hall: 29 long, 11 wide, walls 4 tall, eaves 2, overhang 1, bowed 1 over the end 5,
        sheer 1 and 2, posts every 4, side door at 10, porch, dragon finials
    norse hall 2: 5 long, 5 wide, walls 3 tall, from 11 1, eaves 1, overhang 0 and 1, ...
    long fire: at 14 5, 3 each way
    lantern pole: at 6 -6, 3 tall
    woodpile: from 30 to 30 at 8, 2 tall, logs along z
    drying rack: from -4 to -2 at 2, 2 tall, hung with leather
    spruce tree: at -40 30, 9 tall
    palisade: run from -15 to 15, gap for a 4 wide gate, buttresses every 6 from -13
    palisade: ring 81 across, centred at 45 45, gap for a 4 wide gate
    palisade: ring 81 across, centred at 0 0, extended 60 east, corners rounded 12, gap for a 4 wide gate
    palisade gate: 4 wide, 4 tall, at 0
    watchtower: corner 4 2, 5 square, deck on row 7
    open water: across -16 to 17, out -27 to -1, 3 deep
    plank jetty: across -1 to 1, out -15 to 1
    longship: stern at -11, centred on -20, 23 long, beam 7, oars to the front

In place of `box:`, any of `norse hall:`, `palisade:`, `plank jetty:` or
`longship:` makes the site a Norse one: the words build in the frame of the
file's `at:` (the main hall's front-left corner, at its widest; for a site
with no hall any corner the file chooses), x across the front, z into the
site, y up from the ground: the floor course y 0, the site's grass y -1,
where a hall's floor and the yard's paths lie (the site's grass is laid
first and the words build over it). `blocks:` lines come last, from the same
corner, for what no word says (benches, beds, stores, shields, crates, the
yard's trodden earth and paths).

`norse hall:` is a timber hall `29 long` (gable to gable, along x) and `11
wide` (long wall to long wall, at its middle; odd, so the ridge is one
block), `walls 4 tall` counting the footing course (y 0 to 3). Its long walls
are a timber frame: a cobble footing (a third of it mossy, seeded by `seed
N`), a sill beam, a post every 4 (`posts every 4`) and daub panels between
them, packed mud and mud bricks bay by bay (`no daub`: plain staves); the
gables are staves under a tie beam with a gable triangle over it, dark oak
posts at the corners. `bowed 1 over the end 5` steps each long wall in by 1
over the last 5 blocks (a bow-sided hall). The roof is 45 degrees of the
theme's roof stairs, `eaves 2` past the long walls and `overhang 1` (or `1
and 3`: left and right) past the gables, with a band of the theme's stairs
every fourth row (`no bands`), verges of them, a ridge cap of their slab, a
trapdoor fringe under the eaves and barge boards under the verges (`no
fascia`), and props under the eaves at every wall post when they reach 2
(`no props`). `sheer 1 and 2` lifts the ridge and the eaves 1 over the last 3
wall blocks and 2 over the gable overhang (an upturned hull). Doors: `gable
doors left and right` (or `left`, `right`, `none`) in a stripped frame under
a carved hood with a hatch vent above and a lantern under the overhang; `side
door at 10` in the front wall, the eave notched over it, or with `porch` a
gabled porch 3 deep on two posts with a carved lintel, benches and a horned
finial. `open left gable` leaves the left gable open under a lintel (a
workshop); `no smoke louvre` closes the ridge over the hearth (otherwise
lifted on fence posts); `no inner posts` leaves out the two rows of roof posts
and tie beams a hall 9 wide or more has; `dragon finials` (or `small`, `no`)
cross the bargeboards at each apex. `raised 3 on stilts` lifts the whole hall
3 rows (its floor on row 2, the footing course on row 3) onto dark oak stilts
on cobble pads, one under every corner and wall post, its props carried down
to the yard the same way (a granary kept off the damp; no porch, so the
file's `blocks:` lines lay the steps up to its door). A second hall (`norse hall 2:`) is a wing:
`from 11 1` puts its front-left corner there.

`long fire:` is a cobble-kerbed fire on a hall's centre line `at` its middle,
`3 each way`: campfires between slabs, a cauldron at the right end. `lantern
pole:` a fence post `3 tall` with a lantern on it; `woodpile:` split logs
`from x to x at z`, `2 tall`, `logs along x` or `z`; `drying rack:` two fence
posts and a stripped pole with things hung on it in frames (`hung with
leather`, any item); `spruce tree:` a conical spruce `7 tall` (or more).

`palisade:` is a log palisade on a straight `run from -15 to 15` (along x, on
row z 0, the inside behind it) or a `ring 81 across` `centred at` a place,
which `extended 60 east` draws out into a D: the ring's west half, then
straight runs along its north and south rows 60 past its east edge, closed by
a straight east end whose two corners are `corners rounded 12` (default 10).
The logs on a cobble footing, alternately 5 and 6 rows tall with a fence tip on
each taller one (`logs 5 tall`), a fighting walk of slabs on fence posts
inside on row 2 (`walk on row 2`), `gap for a 4 wide gate` open in the front
row at x 0 (the gate's middle), and raking `buttresses every 6 from -13` on
the field side, away from the gate. `palisade gate:` stands the gateway in the
gap, `4 wide, 4 tall, at 0`: dark oak posts, a carved lintel, a deep gabled
hood with horn finials, banners and two leaves swung open inward.
`watchtower:` four posts `5 square` from its `corner`, a deck `on row 7` with
a rail on knee braces, a hipped roof with a gilded finial, a ladder, a lantern
and a banner.

`open water:` is water `3 deep` over sand `across` x and `out` z (the site's
grass over it taken away: the surface one row below the yard); `plank jetty:`
a plank deck on log piles over it, flush with the yard (`deck on row -1`);
`longship:` a clinker-built ship afloat, its stern post at x `stern at -11`
and its keel line on z `centred on -20`, `23 long`, `beam 7`, with shields
along its gunwales, a dragon prow, a scrolled stern post, a steering oar, a
mast and sail, and `oars to the front` (`back`, `both`, `none`).
"""
import re
from dataclasses import dataclass

from ..world import World, disc, ring
from . import norse_kit as K
from .reading import _err

MAIN = ('norse hall', 'palisade', 'plank jetty', 'longship')   # any of these makes a Norse site
WORDS = ('theme', 'site', 'swap', 'at', 'norse hall', 'long fire', 'lantern pole', 'woodpile', 'drying rack',
         'spruce tree', 'palisade', 'palisade gate', 'watchtower', 'open water', 'plank jetty', 'longship',
         'blocks')
REPEATED = ('norse hall', 'long fire', 'lantern pole', 'woodpile', 'drying rack', 'spruce tree', 'plank jetty',
            'open water')
N = r'(-?\d+)'

HALL = 'norse hall: 29 long, 11 wide, walls 4 tall, eaves 2, side door at 10, porch, dragon finials'
FIRE = 'long fire: at 14 5, 3 each way'
POLE = 'lantern pole: at 6 -6, 3 tall'
PILE = 'woodpile: from 30 to 30 at 8, 2 tall, logs along z'
RACK = 'drying rack: from -4 to -2 at 2, 2 tall, hung with leather'
TREE = 'spruce tree: at -40 30, 9 tall'
PALISADE = 'palisade: run from -15 to 15, gap for a 4 wide gate'
GATE = 'palisade gate: 4 wide, 4 tall, at 0'
TOWER = 'watchtower: corner 4 2, 5 square, deck on row 7'
WATER = 'open water: across -16 to 17, out -27 to -1, 3 deep'
JETTY = 'plank jetty: across -1 to 1, out -15 to 1'
SHIP = 'longship: stern at -11, centred on -20, 23 long, beam 7, oars to the front'


# ------------------------------------------------------------------ the words' parts
@dataclass
class Hall:
    length: int = 0
    width: int = 0
    tall: int = 4                     # rows from the footing course up: the walls' top row is tall - 1
    eaves: int = 2
    overhang: tuple = (1, 1)
    bow: int = 0
    bow_len: int = 5
    sheer: tuple = (1, 2)
    posts: int = 4
    inner_posts: bool = True
    open_gable: bool = False
    gable_doors: tuple = (True, True)
    side_door: int = None
    porch: bool = False
    louvre: bool = True
    finials: str = 'dragon'
    daub: bool = True
    props: bool = True
    fascia: bool = True
    bands: bool = True
    seed: int = 0
    raised: int = 0                   # rows the hall stands on stilts above the yard (0: on the ground)
    at: tuple = (0, 0)


@dataclass
class Fire:
    at: tuple = (0, 0)
    half: int = 3


@dataclass
class Pole:
    at: tuple = (0, 0)
    tall: int = 3


@dataclass
class Pile:
    x: tuple = (0, 0)
    z: int = 0
    tall: int = 2
    axis: str = 'z'


@dataclass
class Rack:
    x: tuple = (0, 0)
    z: int = 0
    tall: int = 2
    hang: str = 'leather'


@dataclass
class Tree:
    at: tuple = (0, 0)
    tall: int = 7


@dataclass
class Palisade:
    run: tuple = None                 # (x0, x1) on row z 0
    across: int = None                # a ring's diameter
    east: int = 0                     # a ring drawn out this far past its east edge (a D)
    corners: int = 10                 # the D's east corners' radius
    centre: tuple = (0, 0)
    gate: int = None                  # the gate's width: its gap in the front row at x 0
    tall: int = K.PAL_HEIGHT
    walk: int = K.PAL_WALK_Y - 1      # Mason's row
    buttresses: tuple = None          # (every, from)
    seed: int = 0


@dataclass
class Gate:
    wide: int = 4
    tall: int = 4
    at: int = 0


@dataclass
class Tower:
    corner: tuple = (0, 0)
    size: int = 5
    deck: int = 7                     # Mason's row


@dataclass
class Water:
    x: tuple = (0, 0)
    z: tuple = (0, 0)
    deep: int = 3


@dataclass
class Jetty:
    x: tuple = (0, 0)
    z: tuple = (0, 0)
    deck: int = -1                    # Mason's row


@dataclass
class Ship:
    stern: int = 0
    centre: int = 0
    length: int = 23
    beam: int = 7
    oars: tuple = (-1, 1)
    mast: bool = True
    shields: bool = True


def _read(src, n, value, word, table, example):
    """Each comma-separated part of `value` by the first pattern of `table` it matches."""
    for p in (p.strip() for p in value.split(',') if p.strip()):
        for pattern, act in table:
            if g := re.fullmatch(pattern, p):
                act(g)
                break
        else:
            _err(src, n, f"'{p}' is not part of {word}: write it like '{example}'")


def _two(g, a=1):
    return int(g[a]), int(g[a + 1])


def _setter(k):
    return lambda **kw: k.__dict__.update(kw)


def read_hall(src, n, value):
    k = Hall()
    put = _setter(k)
    doors = {'left and right': (True, True), 'left': (True, False), 'right': (False, True), 'none': (False, False)}
    _read(src, n, value, 'a norse hall', [
        (r'(\d+) long', lambda g: put(length=int(g[1]))),
        (r'(\d+) wide', lambda g: put(width=int(g[1]))),
        (r'walls (\d+) tall', lambda g: put(tall=int(g[1]))),
        (r'eaves (\d+)', lambda g: put(eaves=int(g[1]))),
        (r'overhang (\d+)(?: and (\d+))?', lambda g: put(overhang=(int(g[1]), int(g[2] or g[1])))),
        (r'bowed (\d+) over the end (\d+)', lambda g: put(bow=int(g[1]), bow_len=int(g[2]))),
        (r'sheer (\d+) and (\d+)', lambda g: put(sheer=_two(g))),
        (r'posts every (\d+)', lambda g: put(posts=int(g[1]))),
        (r'side door at (\d+)', lambda g: put(side_door=int(g[1]))),
        (r'porch', lambda g: put(porch=True)),
        (r'gable doors (left and right|left|right|none)', lambda g: put(gable_doors=doors[g[1]])),
        (r'(dragon|small|no) finials', lambda g: put(finials=None if g[1] == 'no' else g[1])),
        (r'open left gable', lambda g: put(open_gable=True)),
        (r'no inner posts', lambda g: put(inner_posts=False)),
        (r'no smoke louvre', lambda g: put(louvre=False)),
        (r'no daub', lambda g: put(daub=False)),
        (r'no props', lambda g: put(props=False)),
        (r'no fascia', lambda g: put(fascia=False)),
        (r'no bands', lambda g: put(bands=False)),
        (r'seed (\d+)', lambda g: put(seed=int(g[1]))),
        (r'raised (\d+) on stilts', lambda g: put(raised=int(g[1]))),
        (rf'from {N} {N}', lambda g: put(at=_two(g))),
    ], HALL)
    if not k.length or not k.width:
        _err(src, n, f"say how long and how wide the hall is, like '{HALL}'")
    if k.width % 2 == 0:
        _err(src, n, 'a norse hall is an odd number of blocks wide, so its ridge is one block')
    if k.porch and k.side_door is None:
        _err(src, n, "a porch stands over the side door: say where it is, like 'side door at 10, porch'")
    if k.raised and k.porch:
        _err(src, n, "a hall raised on stilts has no porch (its posts would stand in the air): "
                     "lay steps up to its door in the file's blocks: lines")
    if k.raised == 1:
        _err(src, n, "a hall raised 1 would stand on its own floor: say 'raised 2 on stilts' or more")
    return k


def read_fire(src, n, value):
    k = Fire()
    put = _setter(k)
    _read(src, n, value, 'a long fire', [
        (rf'at {N} {N}', lambda g: put(at=_two(g))),
        (r'(\d+) each way', lambda g: put(half=int(g[1]))),
    ], FIRE)
    return k


def read_pole(src, n, value):
    k = Pole()
    put = _setter(k)
    _read(src, n, value, 'a lantern pole', [
        (rf'at {N} {N}', lambda g: put(at=_two(g))),
        (r'(\d+) tall', lambda g: put(tall=int(g[1]))),
    ], POLE)
    return k


def read_pile(src, n, value):
    k = Pile()
    put = _setter(k)
    _read(src, n, value, 'a woodpile', [
        (rf'from {N} to {N} at {N}', lambda g: put(x=_two(g), z=int(g[3]))),
        (r'(\d+) tall', lambda g: put(tall=int(g[1]))),
        (r'logs along (x|z)', lambda g: put(axis=g[1])),
    ], PILE)
    return k


def read_rack(src, n, value):
    k = Rack()
    put = _setter(k)
    _read(src, n, value, 'a drying rack', [
        (rf'from {N} to {N} at {N}', lambda g: put(x=_two(g), z=int(g[3]))),
        (r'(\d+) tall', lambda g: put(tall=int(g[1]))),
        (r'hung with ([a-z_ ]+)', lambda g: put(hang=g[1].replace(' ', '_'))),
    ], RACK)
    return k


def read_tree(src, n, value):
    k = Tree()
    put = _setter(k)
    _read(src, n, value, 'a spruce tree', [
        (rf'at {N} {N}', lambda g: put(at=_two(g))),
        (r'(\d+) tall', lambda g: put(tall=int(g[1]))),
    ], TREE)
    return k


def read_palisade(src, n, value):
    k = Palisade()
    put = _setter(k)
    _read(src, n, value, 'a palisade', [
        (rf'run from {N} to {N}', lambda g: put(run=_two(g))),
        (r'ring (\d+) across', lambda g: put(across=int(g[1]))),
        (rf'centred at {N} {N}', lambda g: put(centre=_two(g))),
        (r'extended (\d+) east', lambda g: put(east=int(g[1]))),
        (r'corners rounded (\d+)', lambda g: put(corners=int(g[1]))),
        (r'gap for a (\d+) wide gate', lambda g: put(gate=int(g[1]))),
        (r'logs (\d+) tall', lambda g: put(tall=int(g[1]))),
        (rf'walk on row {N}', lambda g: put(walk=int(g[1]))),
        (rf'buttresses every (\d+) from {N}', lambda g: put(buttresses=_two(g))),
        (r'seed (\d+)', lambda g: put(seed=int(g[1]))),
    ], PALISADE)
    if (k.run is None) == (k.across is None):
        _err(src, n, "a palisade is a straight 'run from -15 to 15' or a 'ring 81 across'")
    if k.east and k.run:
        _err(src, n, "only a ring is 'extended 60 east': a run is as long as its 'from' and 'to' say")
    if k.across and 2 * k.corners > k.across:
        _err(src, n, f"corners rounded {k.corners} won't fit a ring {k.across} across: at most {k.across // 2}")
    return k


def read_gate(src, n, value):
    k = Gate()
    put = _setter(k)
    _read(src, n, value, 'a palisade gate', [
        (r'(\d+) wide', lambda g: put(wide=int(g[1]))),
        (r'(\d+) tall', lambda g: put(tall=int(g[1]))),
        (rf'at {N}', lambda g: put(at=int(g[1]))),
    ], GATE)
    return k


def read_tower(src, n, value):
    k = Tower()
    put = _setter(k)
    _read(src, n, value, 'a watchtower', [
        (rf'corner {N} {N}', lambda g: put(corner=_two(g))),
        (r'(\d+) square', lambda g: put(size=int(g[1]))),
        (rf'deck on row {N}', lambda g: put(deck=int(g[1]))),
    ], TOWER)
    return k


def read_water(src, n, value):
    k = Water()
    put = _setter(k)
    _read(src, n, value, 'open water', [
        (rf'across {N} to {N}', lambda g: put(x=_two(g))),
        (rf'out {N} to {N}', lambda g: put(z=_two(g))),
        (r'(\d+) deep', lambda g: put(deep=int(g[1]))),
    ], WATER)
    return k


def read_jetty(src, n, value):
    k = Jetty()
    put = _setter(k)
    _read(src, n, value, 'a plank jetty', [
        (rf'across {N} to {N}', lambda g: put(x=_two(g))),
        (rf'out {N} to {N}', lambda g: put(z=_two(g))),
        (rf'deck on row {N}', lambda g: put(deck=int(g[1]))),
    ], JETTY)
    return k


def read_ship(src, n, value):
    k = Ship()
    put = _setter(k)
    sides = {'front': (-1,), 'back': (1,), 'both': (-1, 1), 'none': ()}
    _read(src, n, value, 'a longship', [
        (rf'stern at {N}', lambda g: put(stern=int(g[1]))),
        (rf'centred on {N}', lambda g: put(centre=int(g[1]))),
        (r'(\d+) long', lambda g: put(length=int(g[1]))),
        (r'beam (\d+)', lambda g: put(beam=int(g[1]))),
        (r'oars to the (front|back|both|none)|oars (both|none)', lambda g: put(oars=sides[g[1] or g[2]])),
        (r'no mast', lambda g: put(mast=False)),
        (r'no shields', lambda g: put(shields=False)),
    ], SHIP)
    return k


WORD_READERS = {'norse hall': read_hall, 'long fire': read_fire, 'lantern pole': read_pole, 'woodpile': read_pile,
                'drying rack': read_rack, 'spruce tree': read_tree, 'palisade': read_palisade,
                'palisade gate': read_gate, 'watchtower': read_tower, 'open water': read_water,
                'plank jetty': read_jetty, 'longship': read_ship}


def parts():
    """The words' parts for the YAML form (yaml_parts.PARTS)."""
    from .yaml_parts import LONG, P, TALL, WIDE
    I = r'-?\d+'                                           # noqa: E741
    return {
        'norse hall': [LONG, WIDE, P('walls', 'walls {n} tall'), P('from', f'from {{~{I} {I}}}'),
                       P('eaves', 'eaves {n}'), P('overhang', 'overhang {~\\d+(?: and \\d+)?}'),
                       P('bowed', 'bowed {by=n} over the end {end=n}'), P('sheer', 'sheer {~\\d+ and \\d+}'),
                       P('posts', 'posts every {n}'), P('side door', 'side door at {n}'), P('porch', 'porch'),
                       P('gable doors', 'gable doors {~left and right|left|right|none}'),
                       P('finials', '{~dragon|small|no} finials'), P('open left gable', 'open left gable'),
                       P('inner posts', 'no inner posts = no'), P('smoke louvre', 'no smoke louvre = no'),
                       P('daub', 'no daub = no'), P('props', 'no props = no'), P('fascia', 'no fascia = no'),
                       P('bands', 'no bands = no'), P('seed', 'seed {n}'),
                       P('raised', 'raised {n} on stilts')],
        'long fire': [P('at', f'at {{~{I} {I}}}'), P('each way', '{n} each way')],
        'lantern pole': [P('at', f'at {{~{I} {I}}}'), TALL],
        'woodpile': [P('from', f'from {{from=~{I}}} to {{to=~{I}}} at {{at=~{I}}}'), TALL,
                     P('logs along', 'logs along {~x|z}')],
        'drying rack': [P('from', f'from {{from=~{I}}} to {{to=~{I}}} at {{at=~{I}}}'), TALL,
                        P('hung with', 'hung with {t}')],
        'spruce tree': [P('at', f'at {{~{I} {I}}}'), TALL],
        'palisade': [P('run', f'run from {{from=~{I}}} to {{to=~{I}}}'), P('ring', 'ring {n} across'),
                     P('centred at', f'centred at {{~{I} {I}}}'), P('extended', 'extended {n} east'),
                     P('corners rounded', 'corners rounded {n}'), P('gate gap', 'gap for a {n} wide gate'),
                     P('logs', 'logs {n} tall'), P('walk', f'walk on row {{~{I}}}'),
                     P('buttresses', f'buttresses every {{every=n}} from {{from=~{I}}}'), P('seed', 'seed {n}')],
        'palisade gate': [WIDE, TALL, P('at', f'at {{~{I}}}')],
        'watchtower': [P('corner', f'corner {{~{I} {I}}}'), P('square', '{n} square'),
                       P('deck', f'deck on row {{~{I}}}')],
        'open water': [P('across', f'across {{~{I} to {I}}}'), P('out', f'out {{~{I} to {I}}}'),
                       P('deep', '{n} deep')],
        'plank jetty': [P('across', f'across {{~{I} to {I}}}'), P('out', f'out {{~{I} to {I}}}'),
                        P('deck', f'deck on row {{~{I}}}')],
        'longship': [P('stern at', f'stern at {{~{I}}}'), P('centred on', f'centred on {{~{I}}}'), LONG,
                     P('beam', 'beam {n}'), P('oars', 'oars to the {~front|back|both|none}'),
                     P('mast', 'no mast = no'), P('shields', 'no shields = no')],
    }


# ------------------------------------------------------------------ building
def _every(got, word):
    return [got[k] for k in got if k == word or re.fullmatch(rf'{word} \d+', k)]


def front_row(cells, x):
    """The palisade's front (least z) cell on column x."""
    return min(z for (cx, z) in cells if cx == x)


def extension(across, centre, east, corners):
    """The cells a ring `across` wide centred at `centre` gains drawn out
    `east` past its east edge: every cell east of the centre between the
    ring's north and south edges (each within `across` / 2 of the centre's
    row, as disc() counts), out to `east` past the ring's east edge, its two
    far corners rounded to `corners`."""
    r = across / 2
    cx, cz = centre
    x0 = -int(-(cx - 0.5) // 1)                         # the first column whose middle is east of the centre
    zs = [z for x, z in disc(across, cx, cz) if x == x0]
    z0, z1 = min(zs), max(zs)                           # the ring's rows there: the runs go on along them
    xe = cx + r + east                                  # the east end's edge
    k = corners
    out = set()
    for x in range(x0, int(xe) + 1):
        for z in range(z0, z1 + 1):
            px, pz = x + 0.5, z + 0.5
            if px > xe:
                continue
            if px > xe - k and (pz < z0 + k or pz > z1 + 1 - k):    # a far corner: inside its quarter circle
                oz = z0 + k if pz < z0 + k else z1 + 1 - k
                if (px - (xe - k)) ** 2 + (pz - oz) ** 2 > k * k:
                    continue
            out.add((x, z))
    return out


def build(w, got):
    """Every Norse word of `got` into `w`, in the builders' frame (the
    ground at y 0) -> {word: what its builder returned}."""
    info = {'halls': [], 'water': []}
    for k in _every(got, 'norse hall'):
        x0, z0 = k.at
        into = World() if k.raised else w
        info['halls'].append(K.hall(
            into, x0, z0, k.length, k.width, wall_top=k.tall, eave=k.eaves, gable_oh=k.overhang, bow=k.bow,
            bow_len=k.bow_len, sheer=k.sheer, post_step=k.posts, inner_posts=k.inner_posts,
            open_gable=k.open_gable, gable_doors=k.gable_doors,
            side_door=None if k.side_door is None else x0 + k.side_door, porch=k.porch, smoke_hole=k.louvre,
            finials=k.finials, infill=k.daub, ext_posts=k.props, fascia=k.fascia, bands=k.bands, seed=k.seed))
        info['halls'][-1]['raised'] = k.raised
        if k.raised:
            info['halls'][-1]['stilts'] = K.on_stilts(w, into, k.raised)
    for k in _every(got, 'long fire'):
        K.long_hearth(w, k.at[0], k.at[1], k.half)
    if 'palisade' in got:
        p = got['palisade']
        if p.run:
            cells = [(x, 0) for x in range(p.run[0], p.run[1] + 1)]
            inside = lambda x, z: z > 0                  # noqa: E731
        else:
            area = set(disc(p.across, *p.centre))
            if p.east:
                area |= extension(p.across, p.centre, p.east, p.corners)
            cells = sorted(ring(list(area)))
            edge = set(cells)
            inside = lambda x, z: (x, z) in area and (x, z) not in edge   # noqa: E731
        gaps = []
        if p.gate:
            xg = p.centre[0] if p.across else 0          # the gate's middle: the ring's, or the run's x 0
            zg = front_row(cells, xg)
            gaps = [(xg + x, zg) for x in range(-(p.gate // 2) - 1, -(p.gate // 2) + p.gate + 1)]
        info['palisade'] = {'cells': cells, 'walk': K.palisade(w, cells, inside, height=p.tall, walk_y=p.walk + 1,
                                                                gaps=gaps, seed=p.seed)}
        if p.buttresses:
            every, start = p.buttresses
            xs = [x for x in range(start, (p.run or (0, 0))[1] - 1, every) if abs(x) > p.gate // 2 + 2] \
                if p.run else []
            for x in xs:
                K.buttress(w, x, 0)
            info['buttresses'] = xs
    if 'palisade gate' in got:
        g = got['palisade gate']
        cells = info.get('palisade', {}).get('cells')
        z = front_row(cells, g.at) if cells else 0
        info['gate'] = K.gate(w, g.at, z, width=g.wide, height=g.tall)
        info['gate']['z'] = z
    if 'watchtower' in got:
        t = got['watchtower']
        info['tower'] = K.watchtower(w, *t.corner, size=t.size, deck=t.deck + 1)
    for k in _every(got, 'open water'):
        K.water(w, *k.x, *k.z, depth=k.deep)
        info['water'].append(k)
    for k in _every(got, 'plank jetty'):
        K.jetty(w, *k.x, *k.z, deck_y=k.deck + 1)
    if 'longship' in got:
        s = got['longship']
        info['ship'] = K.longship(w, s.stern, s.centre, length=s.length, beam=s.beam, oars=s.oars,
                                  mast=s.mast, shields=s.shields)
        info['ship'].update(xs=s.stern, zc=s.centre)
    for k in _every(got, 'woodpile'):
        K.woodpile(w, *k.x, k.z, h=k.tall, axis=k.axis)
    for k in _every(got, 'lantern pole'):
        K.lantern_post(w, *k.at, h=k.tall)
    for k in _every(got, 'drying rack'):
        K.drying_rack(w, *k.x, k.z, h=k.tall, hang=k.hang)
    for k in _every(got, 'spruce tree'):
        K.spruce_tree(w, *k.at, h=k.tall)
    return info


def compile_norse(src, facts, got, line, theme, themed, name, site, title, fail):
    """The compiler's hook (compiler._house): build the Norse words in the
    frame of the file's `at:` and lay them on the site's grass -> (its Build,
    no ground of the site's)."""
    from .box import Box
    from .compiler import Build, captions_of
    from .site import lay_ground
    for word in got:
        if re.sub(r' \d+$', '', word) not in WORDS:
            fail(word, f"a Norse site has no {word} so far: it has {', '.join(WORDS[4:])}")
    if title:
        fail(next(w_ for w_ in MAIN if w_ in got), 'a Norse site is the file\'s one building so far')
    at = got.get('at')
    if at is not None and not isinstance(at, tuple):
        fail('at', "say where the words' corner is on the site, like 'at: 5 from left, 6 from front'")
    at = at or (0, 0)
    K.use(K.roles_from(theme))
    local = World()
    info = build(local, got)
    w = World()
    box = Box(site.width, site.depth, 1)
    box.x0, box.z0 = at
    box.walls, box.foot = K.P['wall'], K.P['footing']
    lay_ground(w, site, box, 0)
    for k in info['water']:                            # the surface is a row below the yard: no grass over it
        for x in range(min(k.x), max(k.x) + 1):
            for z in range(min(k.z), max(k.z) + 1):
                w.remove(x + at[0], -1, z + at[1])
    for (x, y, z), blk in local.items():
        sx, sz = x + at[0], z + at[1]
        if not (0 <= sx < site.width and 0 <= sz < site.depth):
            fail(next(w_ for w_ in MAIN if w_ in got),
                 f'the build runs off the site there ({sx} from left, {sz} from front; '
                 f'the site is {site.width} x {site.depth}): make the site bigger or move its at')
        w.blocks[(sx, y - 1, sz)] = blk
    b = Build(src, site, box, w, said={word: fact[2] for word, fact in facts.items()},
              words={word: fact[3] for word, fact in facts.items()}, captions=captions_of(facts), theme=name,
              themed=themed, title=title, at=at)
    b.norse = info
    return b, {}
