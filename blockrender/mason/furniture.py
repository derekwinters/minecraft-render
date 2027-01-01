"""The words `furniture:` and `sign:`: what stands in a building's rooms,
and what hangs on its walls outside.

`furniture: oven, bricks, 0 from left, 2 from front` stands one thing in a
room, placed in the room's own coordinates, as ROOMS.md and INTERIORS.md
place a room's fit-out: `0 from left` from the inside face of the left
wall, `2 from front` from the inside face of the front wall, standing on
the ground storey's floor; `upstairs` (or `on storey 2`) on the floor of
the storey above (each storey counted from 1, the ground storey's 1),
`on the terrace over storey 1` on that storey's roof round the tier set
back over it, counted from that storey's room; `on the roof deck` on a
flat roof's deck, counted from inside its parapet; `in the loft` on the
floor under the roof, `in the cellar` on the
cellar's floor (counted from the inside of its walls), `in the front
right tower` in that tower's room on that storey (`tower: rooms on
storeys 2 and 3`, counted from the inside of its walls), and
`floor +1` that many rows over the floor (a thing on a counter). A building
says `furniture:` once for each thing, as a site says `stores:` (in YAML,
a list). What it stands:

    oven        a baker's oven 3 wide and 2 deep, 3 rows high, its mouth
                facing the room (`facing front`, the way out of its
                mouth): a lit fire in its mouth under an arch (an
                upside-down stair), a chamber behind it, a dome of
                stairs on top; of bricks, or the block named; `on
                polished andesite` makes its bottom row of that block
    counter     a row of planks (or the block named) `3 long` (along the
                front, left to right) or `3 deep` (front to back); of
                slabs, their top half; `topped with cake and candle` sets
                those on it in turn, a display
    bed         a bed 2 long, its head the way it faces (`facing back`,
                the default: the head against the back wall); `red bed`,
                `white bed`, or the block named
    lantern     a lantern hanging from whatever is over it (the floor
                above, the roof); `standing` stands it on the floor (or
                `floor +1`, on a counter)
    fed smoker  a smoker fed by hoppers, 1 wide and 3 deep from the front
                (`facing front`, the default): a chest in front the food
                drops into through a hopper under the smoker; a hopper
                into its top from a chest over it; behind, a hopper into
                its back from a chest on it, on a stand of stone bricks
                (`on cobblestone`); `fed furnace` the same round a furnace
    table       a row `3 deep` (or `long`) of the wood's slabs in their top
                half (oak; `dark oak table`); `benches` sets a bench of the
                wood's stairs along each long side, facing out; `topped
                with candle` sets the things on it, one a block from its
                first end
    barrel rack a row of barrels 2 high (`3 high`) under a shelf of the
                wood's slabs (spruce; `oak barrel rack`)
    hay rack    a row `5 long` (or `deep`) of hay between two fence posts
                2 high, a slab roof over it all on the posts; of spruce,
                or the wood named (`oak hay rack`)
    any block   a block by name, `barrels`, `chest`, `smoker`, `crafting
                table`: one, or a row `3 long` / `3 deep` (both, a patch:
                a floor's), a stack `2 high`; `facing front` turns its face (a chest's latch, a
                smoker's mouth) that way, `lit` lights a smoker, a
                furnace, a campfire or a candle; `hanging on a chain`
                hangs it (meat on a hook) on a chain up to whatever is over
                it, its own row `floor +1` or more (`over blue ice` sets
                that block under the hook); `in the floor` sets it in the
                floor's row in place of the floor (in the yard, `in the
                ground` in place of the ground: a path, a trough's base),
                and `on deepslate bricks` with it sets that block under it,
                the row below; `upside down` sets a stair or a slab in its
                top half (a corbel); `ends in
                the walls` carries a row on into the walls at both ends (a
                beam's); an `item frame` lies on the block under it, or hangs
                on the wall behind it `facing` the room, `holding axe` (a `flower pot`
                `holding allium` its plant; or
                `topped with item frame, holding axe`: on top of the row;
                `holding axe then bow then arrow`: a row's or a patch's frames
                in turn, along the row, the front row first, one thing for each);
                a `cauldron` `full of water` holds water to the brim; a `spruce
                wall sign` (`oak wall sign`) `facing` the room hangs flat on
                the wall behind it, as an item frame does

Every thing stands inside the room's walls, on a floor, in no other
thing, ladder or stair, and not on the block just inside a door or in
front of a hearth (a carpet, walked over, may lie there).

`sign: hanging, spruce, front, 6 from left` hangs a sign outside, on that
wall's face, the number counted from the wall's left corner (from the
front corner on a side wall), as a front window's: `hanging` is a
hanging sign of that wood under a fence bracket out of the wall; `banner`
a wall banner (`banner, red, front, 3 from left`), two rows tall. Both
hang under the ground storey's top row unless `at row 3` names the row
of the bracket (or the banner's top), counted from the floor (where
something is already there, a pentice, the sign hangs under it with no
bracket); `2 out`
reaches a hanging sign's bracket that far out from the wall. A hanging
sign's board stands across the wall, read from the sides; `facing front`
turns it to face the street.
"""
import re
from dataclasses import dataclass, field

from ..palette import PALETTE, STAIRS_FOR
from .plots import STORE_NAMES
from .tiers import thick_of
from .reading import _block, _err, _hint, _phrases

FURNITURE = 'furniture: oven, bricks, 0 from left, 2 from front'
SIGN = 'sign: hanging, spruce, front, 6 from left'
SPECIAL = ('oven', 'counter', 'bed', 'lantern', 'well', 'fed smoker', 'fed furnace', 'fed blast furnace', 'hay rack',
           'table', 'barrel rack', 'forge hood')
WOODEN = ('table', 'barrel rack', 'hay rack')   # things named by their wood: 'dark oak table', 'table, dark oak'
TABLE_WOOD, RACK_SHELF = 'oak', 'spruce'
RACK_WOOD = 'spruce'      # a hay rack's posts and roof, when the line names none   # things built of more than a block
THINGS = 'things: water cauldron, 1 from left, 9 from front, 2 deep'
WELL_BLOCK, WELL_WOOD, WELL_WATER = 'cobblestone', 'spruce', 3
WAYS = {'front': '-z', 'back': '+z', 'left': '-x', 'right': '+x', 'up': '+y'}
STEP = {'-z': (0, -1), '+z': (0, 1), '-x': (-1, 0), '+x': (1, 0)}
OVEN_BLOCK = 'bricks'
COUNTER_BLOCK = 'spruce_planks'
BED_BLOCK = 'red_bed'
BRACKET = 'spruce_fence'          # the arm a hanging sign hangs from
LIT = ('smoker', 'furnace', 'blast_furnace', 'campfire')
LOFT_ROWS = 3             # the rows a thing in the loft may stand, under the roof's slope
OUT_ROWS = 4              # the rows a thing on a terrace or the roof deck may stand, in the open
OVEN_WIDE, OVEN_DEEP, OVEN_HIGH = 3, 2, 3


@dataclass
class Thing:
    """One `furniture:` line."""
    what: str                     # 'oven', 'counter', 'bed', 'lantern', or 'block'
    block: str
    left: int
    front: int
    storey: int = 0               # 0: the ground storey
    loft: bool = False            # in the loft, on the floor under the roof
    cellar: bool = False          # in the cellar, on its floor
    tower: str = ''               # in that tower's room ('front right'); '' the house's
    benches: bool = False         # a table's benches, a stair of its wood along each long side
    bench: str = ''               # the benches' wood ('dark oak benches'); '' the table's
    terrace: int = -1             # on the terrace over this storey (from 0), its floor the storey above's; -1 none
    deck: bool = False            # on the flat roof's deck, inside its parapet
    up: int = 0                   # rows over the floor
    facing: str = ''              # 'front', 'back', 'left', 'right'; '' for the thing's own
    long: int = 1
    deep: int = 1
    high: int = 1
    standing: bool = False        # a lantern on the floor, not hanging
    lit: bool = False
    open: bool = False            # a trapdoor (a door, a fence gate) standing open
    base: str = ''                # an oven's bottom row's block, beside its mouth; '' for its own
    topped: list = field(default_factory=list)
    times: int = 1                # the thing again and again along a row ('5 times, 8 apart')
    apart: int = 0                # from one to the next
    going: str = 'x'              # 'x': left to right; 'z': front to back ('going back')
    lying: str = ''               # a log's (a bell's) axis: 'x' left to right, 'z' front to back, 'y' upright
    on: str = ''                  # a block under it (a campfire on a hay bale; in the floor, the row below); '' none
    upside: bool = False          # a stair or a slab in its top half ('upside down': a corbel)
    chain: bool = False           # hanging on a chain from whatever is over it
    full: bool = False            # a cauldron full of water
    holding: str = ''             # what an item frame holds ('axe'); '' empty
    holdings: tuple = ()          # 'holding a then b then c': a row's (a patch's) frames in turn, its front row first
    time: int = 0                 # which of its `times` is being laid, while built
    over: str = ''                # a block set in the floor under it (blue ice under a hook); '' none
    through: bool = False         # a row's ends carried on into the walls (a beam's ends)
    from_up: int = 2              # a forge hood's lowest row, over the floor
    flue: list = field(default_factory=list)   # a forge hood's open columns in its back row, from its left end
    pots: list = field(default_factory=list)   # its lava pots in its back row, from its left end
    between: str = ''             # a rack's block between its posts ('armor_stand'); '' hay
    top: int = 0                  # a forge hood's top row, set when built
    water: int = WELL_WATER       # a well's water, rows deep
    wood: str = WELL_WOOD         # a well's posts and roof
    cells: list = field(default_factory=list)   # (x, y, z) of each block it put
    mouth: list = field(default_factory=list)   # an oven's fire, in its mouth


@dataclass
class Sign:
    """One `sign:` line."""
    kind: str                     # 'hanging' or 'banner'
    block: str
    wall: str
    at: int                       # from the wall's left (a side wall's front) corner
    row: int = -1                 # the bracket's (the banner's top) row from the floor; -1: the storey's top row
    facing: str = ''
    out: int = 1                  # a hanging sign's bracket: how many blocks it reaches out from the wall
    storey: int = 0               # on that storey's wall (from 0), counted from its own corner and floor
    cells: list = field(default_factory=list)


def _thing_block(src, n, p):
    """'barrels', 'red bed', 'crafting table' -> a palette name, or None."""
    name = STORE_NAMES.get(p)
    if name:
        return name
    try:
        return _block(src, n, p)
    except Exception:
        return None


def read_furniture(src, n, value):
    """'oven, bricks, 0 from left, 2 from front' -> Thing."""
    what, block, at, got, topped, last = '', None, {}, {}, None, ''
    for p in _phrases(value):
        if m := re.fullmatch(r'(\d+)(?: blocks?)? from (?:the )?(left|front)(?: wall)?', p):
            if m[2] in at:
                _err(src, n, f"'{p}': say how far from the {m[2]} once, like '{FURNITURE}'")
            at[m[2]] = int(m[1])
        elif p == 'upstairs':
            got['storey'] = 1
        elif p in ('in the loft', 'loft', 'under the roof'):
            got['loft'] = True
        elif m := re.fullmatch(r'in the ((?:front|back) (?:left|right)) tower(?:\'s room)?', p):
            got['tower'] = m[1]
        elif p in ('in the cellar', 'cellar', 'downstairs in the cellar'):
            got['cellar'] = True
        elif p in ('benches', 'with benches', 'benches either side', 'with benches either side'):
            got['benches'] = True
        elif m := re.fullmatch(r'(?:with )?(?:(.+?) benches|benches of (.+?))(?: either side)?', p):
            got['benches'], got['bench'] = True, '_'.join((m[1] or m[2]).split())
        elif m := re.fullmatch(r'on (?:the )?terrace over (?:the )?storey (\d+)', p):
            if int(m[1]) < 1:
                _err(src, n, f"'{p}': storeys are counted from 1, the ground storey")
            got['terrace'] = int(m[1]) - 1
        elif p in ('on the roof deck', 'on the deck', 'on the roof'):
            got['deck'] = True
        elif m := re.fullmatch(r'on (?:the )?storey (\d+)', p):
            if int(m[1]) < 1:
                _err(src, n, f"'{p}': storeys are counted from 1, the ground storey")
            got['storey'] = int(m[1]) - 1
        elif m := re.fullmatch(r'floor \+ ?(\d+)', p):
            got['up'] = int(m[1])
        elif m := re.fullmatch(r'(?:facing|its head to(?: the)?|head to(?: the)?) (front|back|left|right|up)', p):
            got['facing'] = m[1]
        elif m := re.fullmatch(r'(\d+)(?: blocks?)? (long|deep|high)', p):
            got[m[2]] = int(m[1])
        elif p in ('standing', 'on the floor'):
            got['standing'] = True
        elif p == 'hanging':
            got['standing'] = False
        elif p in ('hanging on a chain', 'hanging on chain', 'hanging on chains', 'on a chain', 'on chains'):
            got['chain'] = True
        elif p in ('in the floor', 'set in the floor', 'floor -1', 'in the ground', 'set in the ground'):
            got['up'] = -1
        elif p in ('ends in the walls', 'its ends in the walls', 'into the walls', 'through the walls'):
            got['through'] = True
        elif m := re.fullmatch(r'from (\d+) up', p):
            got['from_up'] = int(m[1])
        elif m := re.fullmatch(r'(flue|lava pots?) at (\d+)', p):   # 'flue at 3 and 4': the rest follow
            last = 'flue' if m[1] == 'flue' else 'pots'
            got[last] = [int(m[2])]
        elif re.fullmatch(r'\d+', p) and last:
            got[last].append(int(p))
        elif (m := re.fullmatch(r'of (.+?)s?', p)) and 'rack' in value:   # 'hay rack, ..., of armor stands'
            got['between'] = _block(src, n, m[1])
        elif m := re.fullmatch(r'over (.+)', p):
            got['over'] = _block(src, n, m[1])
        elif m := re.fullmatch(r'holding (?:an? )?(.+)', p):
            items = ['_'.join(re.sub(r'^an? ', '', i.strip()).split()) for i in m[1].split(' then ')]
            if 'flower pot' in value and 'item frame' not in value:
                got['holding'] = items[0]               # a pot's plant
                continue
            for item in items:
                if item != 'map' and 'item:' + item not in PALETTE['item_frame'].tex:
                    have = sorted(['map'] + [k[5:] for k in PALETTE['item_frame'].tex if k.startswith('item:')])
                    _err(src, n, f"'{p}': an item frame holds one of "
                                 f"{', '.join(h.replace('_', ' ') for h in have)}{_hint(item, have)}")
            got['holding'] = items[0]
            if len(items) > 1:
                got['holdings'] = tuple(items)
        elif p in ('upside down', 'upside-down', 'top half', 'in the top half'):
            got['upside'] = True
        elif p == 'lit':
            got['lit'] = True
        elif p == 'open':
            got['open'] = True
        elif p in ('full of water', 'filled with water'):
            got['full'] = True
        elif m := re.fullmatch(r'water (\d+)(?: blocks?)? deep', p):
            got['water'] = int(m[1])
        elif m := re.fullmatch(r'roofed with (.+)', p):
            got['wood'] = _block(src, n, m[1]).removesuffix('_planks')
        elif m := re.fullmatch(r'(\d+) times', p):
            got['times'] = int(m[1])
        elif m := re.fullmatch(r'(\d+)(?: blocks?)? apart', p):
            got['apart'] = int(m[1])
        elif p in ('going back', 'front to back', 'going left to right'):
            got['going'] = 'z' if p != 'going left to right' else 'x'
        elif m := re.fullmatch(r'lying (front to back|left to right)|(upright|on end)', p):
            got['lying'] = {'front to back': 'z', 'left to right': 'x'}.get(m[1], 'y')
        elif m := re.fullmatch(r'on (?:a base of )?(.+)', p):
            got['base'] = _block(src, n, m[1])
        elif m := re.fullmatch(r'topped with (.+)', p):
            topped = [_thing_block(src, n, m[1]) or _block(src, n, m[1])]
        elif topped is not None:                        # 'topped with cake and candle': the rest in turn
            topped.append(_thing_block(src, n, p) or _block(src, n, p))
        elif not what and p in SPECIAL:
            what = p
        elif not what and (m := re.fullmatch(r'(.+) (hay rack|table|barrel rack)', p)) and _thing_block(src, n, p) is None:
            what, block = m[2], _block(src, n, m[1]).removesuffix('_planks')
        elif not what and (m := re.fullmatch(r'(.+) (oven|counter|bed)', p)) and _thing_block(src, n, m[1]):
            what, block = m[2], _thing_block(src, n, m[1] + (' bed' if m[2] == 'bed' else ''))   # 'red bed', 'brick oven'
        elif not what and _thing_block(src, n, p):
            what, block = 'block', _thing_block(src, n, p)
        elif what and block is None:
            block = _block(src, n, p)
        else:
            _err(src, n, f"'{p}': what is it? Say the thing first, then its block and where, like '{FURNITURE}'. "
                         f"Things: {', '.join(SPECIAL)}, or a block by name, like 'barrels' or 'chest'."
                         f"{_hint(p, list(SPECIAL))}")
    if not what:
        _err(src, n, f"say what stands there, like '{FURNITURE}'")
    if what == 'block' and PALETTE[block].shape == 'bed':   # 'red bed': a bed
        what = 'bed'
    if what == 'block' and block in ('lantern', 'soul_lantern'):
        what = 'lantern'
    if len(at) < 2:
        _err(src, n, f"say where it stands in the room, from the left wall and from the front wall, like "
                     f"'{FURNITURE}'")
    if what in ('table', 'barrel rack'):                # its wood: 'table, dark oak' or 'dark oak table'
        block = (block or (TABLE_WOOD if what == 'table' else RACK_SHELF)).removesuffix('_planks')
        if f'{block}_slab' not in PALETTE or (what == 'table' and f'{block}_stairs' not in PALETTE):
            _err(src, n, f"a {what} is of a wood, its slabs{' and stairs' if what == 'table' else ''}: like "
                         f"'{what}, spruce, 2 from left, 3 from front, 3 deep'")
        if what == 'barrel rack' and got.get('high', 2) < 1:
            _err(src, n, "a barrel rack is a block high or more")
    if got.get('benches') and what != 'table':
        _err(src, n, "'benches' go either side of a table: say 'table' first")
    if what == 'hay rack':                              # its wood: 'hay rack, oak' or 'oak hay rack'
        block = (block or RACK_WOOD).removesuffix('_planks')
        if f'{block}_fence' not in PALETTE or f'{block}_slab' not in PALETTE:
            _err(src, n, f"a hay rack is of a wood, its fence posts and slab roof: like 'hay rack, spruce, "
                         f"2 from left, 3 from front, 5 long'")
        if got.get('long', 1) < 3 and got.get('deep', 1) < 3:
            _err(src, n, "a hay rack is 3 long or more, a post at each end: say how long, like '5 long'")
    if what.startswith('fed '):                         # 'fed smoker': its block the cooker
        what, block = 'fed', '_'.join(what.split()[1:])
        if got.get('base'):
            got['on'] = got.pop('base')
        if {'long', 'deep', 'high', 'times'} & set(got):
            _err(src, n, "a fed smoker is its own size, 1 wide and 3 deep: say each on a line of its own")
    if got.get('base') and what not in ('oven', 'fed'):
        if what != 'block' or got.get('long', 1) * got.get('deep', 1) * got.get('high', 1) > 1:
            _err(src, n, "'on ...' stands an oven, or one block, on a base of that block: say 'floor +1' to set a "
                         "thing higher")
        got['on'] = got.pop('base')
    if got.get('times', 1) > 1 and got.get('apart', 0) < 1:
        _err(src, n, "say how far apart the things in a row are, like 'lantern, 3 from left, 1 from front, "
                     "5 times, 8 apart'")
    if got.get('apart') and got.get('times', 1) < 2:
        _err(src, n, "'apart' spaces a thing said more than once: say how many times, like '5 times, 8 apart'")
    if ('water' in got or 'wood' in got) and what != 'well':
        _err(src, n, "'water 3 deep' and 'roofed with ...' are a well's: say 'well' first")
    if what == 'well' and ({'long', 'deep', 'high', 'times'} & set(got)):
        _err(src, n, "a well is its own size, 3 x 3: say each on a line of its own")
    if what == 'barrel rack':
        got.setdefault('high', 2)
    if got.get('cellar') and (got.get('storey') or got.get('loft')):
        _err(src, n, "'in the cellar' is under the ground storey: leave out 'upstairs' and 'in the loft'")
    if what in ('oven', 'bed') and ({'long', 'deep', 'high'} & set(got)):
        _err(src, n, f"an {what} is its own size" if what == 'oven' else "a bed is its own size, 2 long")
    if topped is not None and what not in ('counter', 'block', 'table'):
        _err(src, n, "'topped with' sets things on a counter or a row of blocks")
    if what == 'lantern' and ({'long', 'deep', 'high'} & set(got)):
        _err(src, n, "a lantern is one block: say each on a line of its own")
    if got.get('through') and (what != 'block' or got.get('long', 1) * got.get('deep', 1) < 2):
        _err(src, n, "'ends in the walls' carries a row on into the walls: say how long, like '3 long'")
    if what == 'forge hood':
        if got.get('long', 1) < 2 or got.get('deep', 1) < 2:
            _err(src, n, "a forge hood is a row of masonry 2 deep or more over the hearth: say how long and how "
                         "deep, like 'forge hood, 0 from left, 5 from front, 8 long, 2 deep'")
        for k in got.get('flue', []) + got.get('pots', []):
            if not 0 <= k < got['long']:
                _err(src, n, f"the hood is {got['long']} long: its flue and lava pots are 0 to {got['long'] - 1} "
                             f"from its left end")
    elif got.get('flue') or got.get('pots') or 'from_up' in got:
        _err(src, n, "'from 2 up', 'flue at' and 'lava pots at' are a forge hood's: say 'forge hood' first")
    if got.get('between') and what != 'hay rack':
        _err(src, n, "'of armor stands' says what stands in a rack between its posts: say 'hay rack' first")
    if got.get('chain') and (what != 'block' or got.get('on') or topped is not None):
        _err(src, n, "'hanging on a chain' hangs one block, or a row of them, from whatever is over it")
    if got.get('holding') and block not in ('item_frame', 'flower_pot') and 'item_frame' not in (topped or []):
        _err(src, n, "'holding' is what an item frame (or a flower pot) holds: say 'item frame', or 'topped with "
                     "item frame'")
    frames = got.get('long', 1) * got.get('deep', 1) * got.get('times', 1)
    if got.get('holdings') and len(got['holdings']) != frames:
        _err(src, n, f"'holding ... then ...' names {len(got['holdings'])} things for {frames} frames: one for "
                     "each, along the row, the front row first, time after time")
    if got.get('up') == -1 and (what != 'block' or got.get('high', 1) > 1):
        _err(src, n, "'in the floor' sets one block, or a row, in the floor's row in place of the floor")
    if got.get('long', 1) > 1 and got.get('deep', 1) > 1 and what not in ('forge hood', 'table', 'block'):
        _err(src, n, "a row runs one way: say '3 long' (left to right) or '3 deep' (front to back); a block or a "
                     "table may be both, a patch")
    if what == 'bed' and block and PALETTE[block].shape != 'bed':
        _err(src, n, f"'{block.replace('_', ' ')}' is not a bed: say 'red bed', 'white bed' or 'green bed'")
    block = block or {'oven': OVEN_BLOCK, 'counter': COUNTER_BLOCK, 'bed': BED_BLOCK, 'lantern': 'lantern',
                      'well': WELL_BLOCK, 'forge hood': ''}.get(what)
    return Thing(what, block, at['left'], at['front'], topped=topped or [], **got)


def _held(t, i, j, wide):
    """What the frame i along and j back in a row (a patch) holds: 'holding a then b' gives
    them in turn along the row, the front row first (the thing said `times`: each time's
    frames after the last's); one thing alone, every frame."""
    return t.holdings[t.time * len(t.holdings) // max(t.times, 1) + j * wide + i] if t.holdings else t.holding


def read_sign(src, n, value):
    """'hanging, spruce, front, 6 from left' -> Sign."""
    kind, block, wall, at, row, facing, reach, storey = '', None, '', None, -1, '', 1, 0
    for p in _phrases(value):
        if m := re.fullmatch(r'(\d+)(?: blocks?)? out(?: from the wall)?', p):
            reach = int(m[1])
            continue
        if m := re.fullmatch(r'on (?:the )?storey (\d+)', p):
            storey = int(m[1]) - 1
            if storey < 0:
                _err(src, n, f"'{p}': storeys are counted from 1, the ground storey")
            continue
        if p in ('hanging', 'hanging sign', 'banner', 'wall banner'):
            kind = p.split()[-1] if p != 'hanging sign' else 'hanging'
            kind = 'hanging' if kind in ('hanging', 'sign') else 'banner'
        elif m := re.fullmatch(r'(?:on )?(?:the )?(front|back|left|right)(?: wall)?', p):
            wall = m[1]
        elif m := re.fullmatch(r'(?:at )?(\d+)(?: blocks?)? from (?:the )?(?:left|front)(?: corner)?', p):
            at = int(m[1])
        elif m := re.fullmatch(r'at row (\d+)', p):
            row = int(m[1])
        elif m := re.fullmatch(r'facing (front|back|left|right)', p):
            facing = m[1]
        elif block is None:
            block = p
        else:
            _err(src, n, f"'{p}': say the kind, its block, the wall and where along it, like '{SIGN}' or "
                         f"'sign: banner, red, front, 3 from left'")
    if not kind:
        _err(src, n, f"say which sign: 'hanging' (a hanging sign) or 'banner', like '{SIGN}'")
    if not wall or at is None:
        _err(src, n, f"say the wall it hangs on and where along it, like '{SIGN}'")
    if kind == 'banner' and facing:
        _err(src, n, "a banner hangs flat on its wall: leave out 'facing'")
    name = f"{'_'.join((block or ('spruce' if kind == 'hanging' else 'red')).split())}_" \
           f"{'hanging_sign' if kind == 'hanging' else 'banner'}"
    name = name.replace('_planks_', '_')
    if name not in PALETTE:
        have = sorted(k.rsplit('_', 2 if kind == 'hanging' else 1)[0] for k in PALETTE
                      if k.endswith('_hanging_sign' if kind == 'hanging' else '_banner'))
        _err(src, n, f"there is no {'hanging sign of' if kind == 'hanging' else 'banner in'} '{block}' so far: "
                     f"{', '.join(have)}.{_hint(block or '', have)}")
    if reach < 1 or (reach > 1 and kind != 'hanging'):
        _err(src, n, "'2 out' reaches a hanging sign's bracket out from the wall: a banner hangs flat on it")
    return Sign(kind, name, wall, at, row, facing, reach, storey=storey)


# ------------------------------------------------------------------ building
def room(box, storey):
    """(x0, x1, z0, z1, floor y, rows) of storey `storey`'s room inside its walls."""
    sb, t = box.storey_box(storey), thick_of(box, storey)
    return sb.x0 + t, sb.x1 - t, sb.z0 + t, sb.z1 - t, box.storey_base(storey), box.height_of(storey)


def _oven_cells(x0, z0, way, block, base=''):
    """{(dx, y, dz): (name, props)} of an oven with its front-left cell at
    (x0, z0) (in the room; left is -x, as seen from inside looking out the front) and its mouth facing `way`."""
    stairs = STAIRS_FOR.get(block, block if PALETTE[block].shape == 'stairs' else None)
    out = {}
    W, D = OVEN_WIDE, OVEN_DEEP
    if way == '-z':                                   # u across the mouth, left to right as you face it; v in from it
        at, du, dv = (lambda u, v: (x0 + u, z0 + v)), '+x', '+z'
    elif way == '+z':
        at, du, dv = (lambda u, v: (x0 + W - 1 - u, z0 + D - 1 - v)), '-x', '-z'
    elif way == '-x':
        at, du, dv = (lambda u, v: (x0 + v, z0 + W - 1 - u)), '-z', '+x'
    else:
        at, du, dv = (lambda u, v: (x0 + D - 1 - v, z0 + u)), '+z', '-x'
    back = {'+x': '-x', '-x': '+x', '+z': '-z', '-z': '+z'}
    for u in range(W):
        for v in range(D):
            x, z = at(u, v)
            mid = u == W // 2
            if mid and v == 0:                        # the fire in the mouth, an upside-down stair over it: its arch
                out[(x, 0, z)] = ('campfire', {'lit': True})
                out[(x, 1, z)] = (stairs, {'facing': dv, 'half': 'top'}) if stairs else (block, {})
            elif mid:                                 # the oven's chamber behind the mouth
                out[(x, 0, z)] = None
                out[(x, 1, z)] = (block, {})
            else:
                out[(x, 0, z)] = (base or block, {})
                out[(x, 1, z)] = (block, {})
            if not stairs:                            # the dome: stairs rising to the middle, or the block
                out[(x, 2, z)] = (block, {})
            elif u == 0:
                out[(x, 2, z)] = (stairs, {'facing': du})
            elif u == W - 1:
                out[(x, 2, z)] = (stairs, {'facing': back[du]})
            elif v == 0:
                out[(x, 2, z)] = (stairs, {'facing': dv})
            else:
                out[(x, 2, z)] = (block, {})
    return out


def _well_cells(x0, y, z0, t):
    """A well 3 x 3 from (x0, z0): a head of its block from under the water
    up to the ground's row, the water in its middle `t.water` deep under an
    open mouth, a post of fence either side, a small gable roof of stairs,
    planks and a slab over them, a chain hanging from it."""
    wood = t.wood
    out, cx, cz = {}, x0 + 1, z0 + 1
    for x in range(x0, x0 + 3):
        for z in range(z0, z0 + 3):
            for yy in range(y - t.water - 1, y + 1):
                out[(x, yy, z)] = (t.block, {})
    out[(cx, y, cz)] = None
    for yy in range(y - t.water, y):
        out[(cx, yy, cz)] = ('water', {})
    for x in (x0, x0 + 2):
        out[(x, y + 1, cz)] = out[(x, y + 2, cz)] = (wood + '_fence', {})
    for x in range(x0, x0 + 3):
        out[(x, y + 3, z0)] = (wood + '_stairs', {'facing': '+z'})
        out[(x, y + 3, cz)] = (wood + '_planks', {})
        out[(x, y + 3, z0 + 2)] = (wood + '_stairs', {'facing': '-z'})
        out[(x, y + 4, cz)] = (wood + '_slab', {'half': 'bottom'})
    out[(cx, y + 2, cz)] = ('chain', {})
    return out


def footprint(t):
    """(wide along x, deep along z) of a thing on the floor."""
    if t.what == 'well':
        return 3, 3
    if t.what == 'oven':
        return (OVEN_DEEP, OVEN_WIDE) if t.facing in ('left', 'right') else (OVEN_WIDE, OVEN_DEEP)
    if t.what == 'bed':
        return (2, 1) if t.facing in ('left', 'right') else (1, 2)
    if t.what == 'fed':
        return (FED_DEEP, 1) if t.facing in ('left', 'right') else (1, FED_DEEP)
    return t.long, t.deep



FED_DEEP, FED_HIGH, FED_STAND = 3, 4, 'stone_bricks'


def _fed_cells(x, y, z, t, way):
    """A smoker (or furnace) fed by hoppers, 3 deep from the front: in front
    a chest the cooked food drops into through a hopper under the cooker; over
    the cooker a hopper from a chest on top (the food in); behind it a hopper
    into its back from a chest over that (the fuel), on a stand of stone
    bricks (or the block it is `on`)."""
    back = {'-z': '+z', '+z': '-z', '-x': '+x', '+x': '-x'}[way]
    bx, bz = STEP[back]
    fx, fz = {'-z': (x, z), '+z': (x, z + FED_DEEP - 1), '-x': (x, z), '+x': (x + FED_DEEP - 1, z)}[way]
    mx, mz, rx, rz = fx + bx, fz + bz, fx + 2 * bx, fz + 2 * bz
    return {(fx, y, fz): ('chest', {'facing': way}), (mx, y, mz): ('hopper', {'facing': way}),
            (mx, y + 1, mz): (t.block, {'facing': way, 'lit': True}), (mx, y + 2, mz): ('hopper', {'facing': 'down'}),
            (mx, y + 3, mz): ('chest', {'facing': way}), (rx, y, rz): (t.on or FED_STAND, {}),
            (rx, y + 1, rz): ('hopper', {'facing': way}), (rx, y + 2, rz): ('chest', {'facing': back})}


TORCHES = ('torch', 'soul_torch', 'redstone_torch')   # on a wall: 'facing front' hangs it on the wall behind


def thing_cells(w, t, x, y, z, key, fail):
    """{(x, y, z): (name, props) or None} of one Thing `t`, its front-left
    cell at (x, z), standing at row y of the World `w`."""
    wide, deep = footprint(t)
    put = {}
    way = WAYS.get(t.facing)
    if t.what == 'oven':
        put = _oven_cells(x, z, way or '-z', t.block, t.base)
        return {(px, y + py, pz): v for (px, py, pz), v in put.items()}
    if t.what == 'bed':
        way = way or '+z'
        dx, dz = STEP[way]
        fx, fz = (x + wide - 1, z + deep - 1) if dx < 0 or dz < 0 else (x, z)   # the foot, behind the head
        if dx > 0 or dz > 0:
            fx, fz = x, z
        return {(fx, y, fz): (t.block, {'facing': way, 'part': 'foot'}),
                (fx + dx, y, fz + dz): (t.block, {'facing': way, 'part': 'head'})}
    if t.what == 'well':
        return _well_cells(x, y, z, t)
    if t.what == 'fed':
        return _fed_cells(x, y, z, t, way or '-z')
    if t.what == 'hay rack':                          # a post at each end, hay between, a slab roof over
        cells = [(x + i, z) for i in range(wide)] if wide > 1 else [(x, z + j) for j in range(deep)]
        out = {}
        for k, (px, pz) in enumerate(cells):
            end = k in (0, len(cells) - 1)
            out[(px, y, pz)] = (f'{t.block}_fence', {}) if end else \
                (t.between, {'facing': way} if way else {}) if t.between else ('hay_block', {})
            if end:
                out[(px, y + 1, pz)] = (f'{t.block}_fence', {})
            out[(px, y + 2, pz)] = (f'{t.block}_slab', {})
        return out
    if t.what == 'forge hood':                        # masonry from its lowest row to the walls' top, a lip of stairs
        out = {}
        stairs = STAIRS_FOR.get(t.block, t.block.removesuffix('s') + '_stairs')
        back = z + t.deep - 1
        for i in range(t.long):
            for j in range(t.deep):
                for yy in range(y + t.from_up, t.top + 1):
                    out[(x + i, yy, z + j)] = (t.block, {})
            out[(x + i, y + t.from_up, z)] = (stairs, {'facing': '+z', 'half': 'top'})   # its corbelled lip
        for i in t.flue:                              # the flue open over the fire
            for yy in range(y + t.from_up, t.top + 1):
                out.pop((x + i, yy, back), None)
        for i in t.pots:                              # a lava pot: lava sealed in the hood drips into a cauldron
            root = y + t.from_up
            out[(x + i, y, back)] = ('lava_cauldron', {'level': 3, 'fill': 'fill'})
            out[(x + i, root - 1, back)] = ('pointed_dripstone', {'direction': 'down'})
            out[(x + i, root, back)] = ('dripstone_block', {})
            out[(x + i, root + 1, back)] = ('lava', {})
        return out
    if t.what == 'table':                             # slabs in the top half, a bench of its stairs each side
        out = {}
        cells = [(x + i, z + j) for i in range(wide) for j in range(deep)]
        for k, (px, pz) in enumerate(cells):
            out[(px, y, pz)] = (f'{t.block}_slab', {'half': 'top'})
            if k < len(t.topped):                     # the things on it, one a block from its first end
                top = t.topped[k]
                out[(px, y + 1, pz)] = (top, {'wall': '-y', **({'item': _held(t, px - x, pz - z, wide)}
                                                                if t.holding else {})}
                                        if top == 'item_frame' else {})
            if t.benches:
                sides = (((0, -1), '-z'), ((0, 1), '+z')) if wide > deep else (((-1, 0), '-x'), ((1, 0), '+x'))
                for (sx, sz), f in sides:
                    out[(px + sx, y, pz + sz)] = (f'{t.bench or t.block}_stairs', {'facing': f})
        return out
    if t.what == 'barrel rack':                       # barrels stacked, a shelf of the wood's slab on top
        out = {}
        for i in range(wide):
            for j in range(deep):
                for r in range(t.high):
                    out[(x + i, y + r, z + j)] = ('barrel', {'facing': '+y'})
                out[(x + i, y + t.high, z + j)] = (f'{t.block}_slab', {'half': 'bottom'})
        return out
    if t.what == 'lantern':
        hang = not t.standing and t.up == 0
        ly = y
        if hang:                                      # under whatever is over it (over a stack there: a hive's)
            free = next((yy for yy in range(y, y + 64) if w.get(x, yy, z) is None), y)
            over = next((yy for yy in range(free, free + 64) if w.get(x, yy, z) is not None), None)
            if over is None or over - 1 < free:
                fail(key, "there is nothing over it to hang from: say 'standing'")
            ly = over - 1
        return {(x, ly, z): (t.block, {'hanging': True} if hang else {})}
    props = {}
    shape = PALETTE[t.block].shape
    if way and shape in ('torch', 'item_frame', 'banner', 'wall_sign'):   # on the wall behind it, facing out
        props['wall'] = {'-z': '+z', '+z': '-z', '-x': '+x', '+x': '-x'}[way]
    elif shape == 'item_frame':                       # lying on the block under it
        props['wall'] = '-y'
    elif way:
        props['facing'] = way
    if t.lying:
        props['axis'] = t.lying
    if t.upside:
        if shape not in ('stairs', 'slab'):
            fail(key, f"'upside down' turns a stair or a slab over, not {t.block.replace('_', ' ')}")
        props['half'] = 'top'
    if t.holding and shape == 'item_frame':
        props['item'] = t.holding
    if t.holding and t.block == 'flower_pot':        # a potted plant
        props['plant'] = t.holding
    if t.what == 'counter' and shape == 'slab':       # a counter of slabs: its top half, at counter height
        props['half'] = 'top'
    if t.over and not t.chain:                        # set in the floor's row under it
        for i in range(wide):
            for j in range(deep):
                put[(x + i, y - 1, z + j)] = (t.over, {})
    if t.full:
        if t.block != 'cauldron':
            fail(key, f"'full of water' fills a cauldron, not {t.block.replace('_', ' ')}")
        props.update(level=3, fill='water')
    if t.open:
        if not t.block.endswith(('_trapdoor', '_door', '_fence_gate')):
            fail(key, f"'open' opens a trapdoor, a door or a fence gate, not {t.block.replace('_', ' ')}")
        props['open'] = True
    if t.lit:
        if t.block not in LIT and not t.block.endswith('candle'):
            fail(key, f"'lit' lights a smoker, a furnace, a campfire or a candle, not {t.block.replace('_', ' ')}")
        props['lit'] = True
    tall = 'upper' in PALETTE[t.block].tex and shape == 'cross'   # a lilac, a peony: two halves
    low = y + (1 if t.on and t.up >= 0 else 0)        # in the floor, its base under it in the row below
    k = 0
    for i in range(wide):
        for j in range(deep):
            if t.on:
                put[(x + i, low - 1, z + j)] = (t.on, {})
            for r in range(t.high):
                put[(x + i, low + r, z + j)] = (t.block, dict(props, half='lower') if tall else
                                                dict(props, item=_held(t, i, j, wide)) if t.holdings and
                                                shape == 'item_frame' else dict(props))
                if tall:
                    put[(x + i, low + r + 1, z + j)] = (t.block, dict(props, half='upper'))
            if t.topped:
                top = t.topped[k % len(t.topped)]
                put[(x + i, low + t.high, z + j)] = (top, {'wall': '-y', **({'item': _held(t, i, j, wide)}
                                                                           if t.holding else {})}
                                                     if top == 'item_frame' else {})
                k += 1
            if t.chain:                               # a chain up from it to whatever is over it
                over = next((yy for yy in range(low + t.high, low + t.high + 64) if w.get(x + i, yy, z + j)
                             is not None), None)
                if over is None or over == low + t.high:
                    fail(key, "there is nothing over it for its chain to hang from, a row or more above: "
                              "say 'floor +1' to lower it, or leave out the chain")
                for yy in range(low + t.high, over):
                    put[(x + i, yy, z + j)] = ('chain', {})
                if t.over:                            # set in the floor under it
                    floor = next((yy for yy in range(low - 1, low - 64, -1) if w.get(x + i, yy, z + j) is not None),
                                 None)
                    if floor is None:
                        fail(key, "there is no floor under it to set the block in")
                    put[(x + i, floor, z + j)] = (t.over, {})
    return put


def build_furniture(w, box, things, keep_clear, fail):
    """Stand each Thing ((key, Thing) pairs) in its room. `keep_clear`:
    [(what, (x, z))] of the blocks on the ground storey's floor that stay
    open (just inside each door, in front of a hearth); `fail(key, msg)`
    stops with a message."""
    clear = {xz: what for what, xz in keep_clear}
    for key, t in things:
        if t.what == 'well':
            fail(key, "a well stands in the yard: say it on a 'things:' line")
        if t.loft and not box.lid:
            fail(key, "there is no loft: add a floor under the roof, like 'floor: 2 thick, under the roof'")
        if t.storey >= box.storeys and not t.loft:
            fail(key, f"the building has {box.storeys} storey{'s' if box.storeys > 1 else ''}: "
                      f"{'leave out upstairs' if t.storey == 1 else 'say a lower storey'}")
        x0, x1, z0, z1, y0, rows = room(box, t.storey)
        if t.cellar:                                  # on the cellar's floor, under the ground floor
            if not box.cellar or box.cellar_whole:
                fail(key, "there is no cellar under the building: add one, like 'cellar: 4 tall'")
            x0, x1, z0, z1 = box.x0 + 1, box.x1 - 1, box.z0 + 1, box.z1 - 1
            y0, rows = box.cellar_floor + 1, box.cellar
        if t.tower:                                   # in a tower's room, on that storey
            if (t.tower, t.storey) not in box.tower_rooms:
                fail(key, f"the {t.tower} tower has no room on storey {t.storey + 1}: give it one, like "
                          f"'tower: ..., rooms on storeys 2 and 3'")
            x0, x1, z0, z1 = box.tower_rooms[(t.tower, t.storey)]
        if t.terrace >= 0:                            # on the terrace over that storey: its room, the floor above's level
            if not box.setback or t.terrace + 1 >= box.storeys:
                fail(key, f"there is no terrace over storey {t.terrace + 1}: it needs storeys set back over it")
            x0, x1, z0, z1, _, _ = room(box, t.terrace)
            y0, rows = box.storey_base(t.terrace + 1), OUT_ROWS
        if t.deck:                                    # on the flat roof's deck, inside its parapet
            top = box.storey_box(box.storeys - 1)
            x0, x1, z0, z1, y0, rows = top.x0 + 1, top.x1 - 1, top.z0 + 1, top.z1 - 1, box.top + 1, OUT_ROWS
        if t.loft:                                    # on the floor under the roof, up into the roof
            x0, x1, z0, z1, _, _ = room(box, box.storeys - 1)
            y0, rows = box.storey_base(box.storeys), LOFT_ROWS
        elif t.storey == box.storeys - 1 and not box.lid:   # the top storey: up into the roof over it
            rows += LOFT_ROWS
        wide, deep = footprint(t)
        x, z, y = x0 + t.left, z0 + t.front, y0 + t.up
        inside = (x1 - x0 + 1, z1 - z0 + 1)
        if x + wide - 1 > x1 or z + deep - 1 > z1:
            fail(key, f"it doesn't fit in the room ({inside[0]} wide, {inside[1]} deep inside its walls"
                      f"{', upstairs' if t.storey else ''}): it is {wide} x {deep}, {t.left} from left and "
                      f"{t.front} from front")
        t.top = box.storey_base(t.storey) + box.height_of(t.storey) - 1   # a forge hood's top: the walls'
        if t.what == 'forge hood':
            t.block = t.block or box.walls
        high = 0 if t.what == 'forge hood' else 1 if t.chain or t.up < 0 else OVEN_HIGH if t.what == 'oven' else FED_HIGH if t.what == 'fed' else 3 if t.what == 'hay rack' else \
            t.high + 1 if t.what == 'barrel rack' else t.high + bool(t.topped) + bool(t.on)
        if t.up + high > rows:
            fail(key, f"it is too tall for the room: {rows} rows under the ceiling")
        put = {}
        for i in range(t.times):                      # '5 times, 8 apart': the thing again along its row
            dx, dz = (i * t.apart, 0) if t.going == 'x' else (0, i * t.apart)
            if x + dx + wide - 1 > x1 or z + dz + deep - 1 > z1:
                fail(key, f"number {i + 1} of the {t.times} doesn't fit in the room ({inside[0]} wide, {inside[1]} deep "
                          f"inside its walls): say fewer times, or closer apart")
            t.time = i
            put.update(thing_cells(w, t, x + dx, y, z + dz, key, fail))
        for (px, py, pz), v in sorted(put.items()):
            have = w.get(px, py, pz)
            if have is not None and not ((t.up < 0 or t.over) and py < y0):
                fail(key, f"there is already {have.name.replace('_', ' ')} at x = {px}, y = {py}, z = {pz}: "
                          f"move it")
            if t.storey == 0 and not t.loft and not t.cellar and t.terrace < 0 and not t.deck and py == y0 and (px, pz) in clear and not (v and v[0].endswith('_carpet')):
                fail(key, f"it stands on the block {_what(clear[(px, pz)])} (x = {px}, z = {pz}), which stays "
                          f"clear: move it")
            if t.what != 'lantern' and py == y0 and w.get(px, py - 1, pz) is None and t.up == 0 and \
                    (px, py - 1, pz) not in put:
                fail(key, f"there is no floor under it at x = {px}, z = {pz}: is it over the ladder's hole?")
        t.mouth = [c for c, v in put.items() if v and v[0] == 'campfire']
        for (px, py, pz), v in sorted(put.items()):
            if v is not None:
                w.put(px, py, pz, v[0], **v[1])
                t.cells.append((px, py, pz))
        if t.through:                                 # each row's ends on into the walls
            for i in range(t.times):
                dx, dz = (i * t.apart, 0) if t.going == 'x' else (0, i * t.apart)
                ax, az = (1, 0) if wide > 1 else (0, 1)
                first, n_ = (x + dx, z + dz), max(wide, deep)
                v = put[(first[0], y, first[1])] if (first[0], y, first[1]) in put else \
                    next(iter(put.values()))
                for ex, ez in ((first[0] - ax, first[1] - az), (first[0] + ax * n_, first[1] + az * n_)):
                    if w.get(ex, y, ez) is None:
                        fail(key, f"there is no wall at x = {ex}, z = {ez} for its end to go into")
                    w.put(ex, y, ez, v[0], **v[1])
                    t.cells.append((ex, y, ez))
        for (px, py, pz) in sorted(put):
            if put[(px, py, pz)] is None:
                t.cells.append((px, py, pz))          # the oven's mouth: open, but the oven's
    return things


def _what(name):
    """'front door' -> 'just inside the front door'."""
    return f'in front of the {name}' if name == 'hearth' else f'just inside the {name}'


def check_above_ladder(ladder, things, fail):
    """Nothing on the block over the ladder's top: the way off it."""
    if not ladder:
        return
    top = max(ladder, key=lambda c: c[1])
    off = (top[0], top[1] + 1, top[2])
    for key, t in things:
        if off in t.cells:
            fail(key, f"it stands where the ladder comes up (x = {off[0]}, z = {off[2]}): move it")


def build_signs(w, box, signs, fail):
    """Hang each Sign ((key, Sign) pairs) on its wall's face, outside."""
    out = {'front': (0, -1), 'back': (0, 1), 'left': (-1, 0), 'right': (1, 0)}
    whole = box
    for key, s in signs:
        if s.storey >= whole.storeys:
            fail(key, f"there is no storey {s.storey + 1}")
        box = whole.storey_box(s.storey)                # its storey's walls (a tier set back: its own)
        box.base = whole.storey_base(s.storey)
        dx, dz = out[s.wall]
        if s.wall in ('front', 'back'):
            x, z = box.x0 + s.at, (box.z0 - 1 if s.wall == 'front' else box.z1 + 1)
            if s.at > box.width - 1:
                fail(key, f"the {s.wall} wall is {box.width} long: say at most {box.width - 1} from the left")
        else:
            x, z = (box.x0 - 1 if s.wall == 'left' else box.x1 + 1), box.z0 + s.at
            if s.at > box.depth - 1:
                fail(key, f"the {s.wall} wall is {box.depth} deep: say at most {box.depth - 1} from the front")
        rows = whole.height_of(s.storey)
        row = rows - 1 if s.row < 0 else s.row
        if row >= rows or row < (1 if s.kind == 'hanging' else 1):
            fail(key, f"the {'ground storey' if not s.storey else f'storey {s.storey + 1}'}'s walls are {rows} rows: "
                      f"say a row from 1 to {rows - 1}")
        y = box.base + row
        wall_face = (x - dx, y, z - dz)
        arm = [(x + k * dx, y, z + k * dz) for k in range(s.out)]   # the bracket, from the wall out
        x, z = arm[-1][0], arm[-1][2]
        if w.get(*wall_face) is None:
            fail(key, f"there is no wall behind it at x = {wall_face[0]}, y = {y}, z = {wall_face[2]}")
        if s.kind == 'hanging' and w.get(*arm[-1]) is not None and w.get(x, y - 1, z) is None:
            w.put(x, y - 1, z, s.block, facing=WAYS[s.facing] if s.facing else    # under a pentice: no bracket
                  {'front': '-x', 'back': '+x', 'left': '-z', 'right': '+z'}[s.wall])
            s.cells = [(x, y - 1, z)]
            continue
        cells = arm + [(x, y - 1, z)]
        for c in cells:
            if w.get(*c) is not None:
                fail(key, f"there is already {w.get(*c).name.replace('_', ' ')} at x = {c[0]}, y = {c[1]}, "
                          f"z = {c[2]}: move it")
        into = {'front': '+z', 'back': '-z', 'left': '+x', 'right': '-x'}[s.wall]   # toward the wall
        if s.kind == 'banner':
            w.put(x, y, z, s.block, wall=into)
            s.cells = [(x, y, z), (x, y - 1, z)]
        else:
            across = {'front': '-x', 'back': '+x', 'left': '-z', 'right': '+z'}[s.wall]
            face = WAYS[s.facing] if s.facing else across
            for c in arm:
                w.put(*c, BRACKET)
            w.put(x, y - 1, z, s.block, facing=face)
            s.cells = arm + [(x, y - 1, z)]
    return signs


def build_things(w, site, things, level, fail):
    """Stand each Thing ((key, Thing) pairs) of a 'things:' line in the
    yard, at the site's own x (from its left edge) and z (from its front),
    on the ground where it is (`level(site, x, z)`, its walking row): in
    no building, fence or other thing, on the site. A well digs its head
    into the ground under it."""
    for key, t in things:
        if t.storey:
            fail(key, "a thing in the yard stands on the ground: leave out the storey, or say 'floor +1'")
        if t.up < -1:
            fail(key, "a thing in the yard stands on the ground, or in it ('in the ground')")
        wide, deep = footprint(t)
        put = {}
        for i in range(t.times):
            dx, dz = (i * t.apart, 0) if t.going == 'x' else (0, i * t.apart)
            x, z = t.left + dx, t.front + dz
            if x < 0 or z < 0 or x + wide > site.width or z + deep > site.depth:
                fail(key, f"it runs off the site ({site.width} x {site.depth}) at x = {x}, z = {z}: move it")
            put.update(thing_cells(w, t, x, level(site, x, z) + t.up, z, key, fail))
        for (px, py, pz), v in sorted(put.items()):
            have = w.get(px, py, pz)
            if have is not None and py >= level(site, px, pz):
                fail(key, f"there is already {have.name.replace('_', ' ')} at x = {px}, y = {py}, z = {pz}: "
                          f"move it")
        t.mouth = []
        for (px, py, pz), v in sorted(put.items()):
            if v is None:
                w.remove(px, py, pz)
            else:
                w.put(px, py, pz, v[0], **v[1])
            t.cells.append((px, py, pz))
    return things
