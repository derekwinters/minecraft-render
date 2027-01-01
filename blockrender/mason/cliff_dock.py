"""The word `cliff dock:`: a dock at the foot of a cliff over the sea, a
building of its own kind, with its `cliff stair:`, `dock walk:`,
`dock slips:`, `boathouse:`, `hoist:`, `trees:` and `lettering:` lines.

    cliff dock: 58 long, cliff 7 high, 13 deep, water 3 deep, 16 reach, rough face 12, seed 7
    cliff stair: 2 wide, head at 17, 3 flights of 2, landings 2 long, foot 2 long, 3 clear
    dock walk: 3 wide, from 6, spruce planks deck, spruce log piles every 3,
               spruce fence rail from 7 to 28, gap 12 to 14, lantern posts at 6 and 18 and 28
    dock slips: 4, 3 wide, fingers 2 wide, 9 long, boats in 1 and 3, boats 5 long
    boathouse: 9 wide, 7 deep, at 6 18, 3 stone rows, 2 timber rows, door 3 back, loading bay 3 to 5
    hoist: at 7, hook 3 out
    lettering: JÄRNGÅRD, polished blackstone letters, on a stone panel

The site's x runs along the cliff face, z into the cliff, y 0 the
clifftop's walking level. The water fills the site's front `16 reach`
deep, `water 3 deep` over a gravel bed; the cliff `7 high` over the water
stands behind it, `13 deep`, its face of stone, andesite and cobblestone
by a fixed pattern (`seed 7`), `rough face 12` of every hundred face
blocks set a block back, under 2 rows of dirt and a grass top. The cliff
runs `58 long` from the site's left.

`cliff stair`: a stair `2 wide` cut down the face, its first tread
`head at 17` (the site's x), `3 flights of 2` treads going right with
`landings 2 long` between, the face's row left as a parapet of the theme's
wall rail; at its foot a tunnel `2 long` onto the deck, `3 clear` rows
over it under the rock, a lantern hung in each column; lantern gateposts
(a foot block, a wall block, a band block, a lantern) either side of the
head, a lantern on the parapet over each landing.

`dock walk`: a walkway `3 wide` along the cliff's foot on the water, its
deck of `spruce planks` `from 6` to the last finger, `spruce log piles`
under its outer edge `every 3`, a `spruce fence rail` on that edge `from 7
to 28` but a `gap 12 to 14` under the hoist's hook, `lantern posts` (two
fence posts and a lantern) on the rail `at` those x.

`dock slips`: `4` slips `3 wide` between finger piers `2 wide` running `9
long` out from the walkway, the first a block past the stair's foot, piles
under each finger, mooring posts at their tips and halfway, a lantern on
alternate tips; `boats in 1 and 3`: a hull of oak slabs and stairs `5 long`
with a fence mast and a lantern in those slips.

`boathouse`: on the clifftop, `9 wide` and `7 deep` from `at 6 18`, its
floor of the theme's timber planks: a foot course and stone rows (`3 stone
rows` in all) with timber corner posts, `2 timber rows` of planks between
posts (panes at 2 and 6 along the front and back, 2 in from each end in the
left gable), the theme's door in the right wall `door 3 back` with lantern
posts 2 either side; a `loading bay 3 to 5` (from its left) open in the
front wall 3 rows high, timber jambs, paving at its sill; a low gable of the
theme's roof along x a block out all round over a tie beam and a hanging
lantern; chests and barrels inside; paving between it and the stair head.

`hoist`: a timber post against the boathouse's front `at 7` (from its
left), an arm over the edge to the hook `3 out` from the face, a chain
down to a barrel over the walkway, two barrels stacked under it.

`trees`: the clifftop's oaks (the yard word's trees, standing on the
clifftop).

`lettering`: the word in 4-high block capitals of the `letters` block, umlaut
dots and the ring above, inlaid flush in a flat panel of the `panel` block
over the clear face right of the stair's foot, from the deck up to the
clifftop's top row, the word in its middle.

Places are the site's; the dock is one per site so far."""
import re
import zlib
from dataclasses import dataclass, field

from ..world import site_ground
from .reading import _block, _err, _phrases

EXAMPLE = 'cliff dock: 58 long, cliff 7 high, 13 deep, water 3 deep, 16 reach'
WORDS = ('theme', 'site', 'at', 'cliff dock', 'cliff stair', 'dock walk', 'dock slips', 'boathouse', 'hoist',
         'trees', 'lettering', 'walls')
WATER_Y = 63            # the dock's own frame: the water's surface, where its rock pattern is drawn


@dataclass
class Cliff:
    long: int = 0
    high: int = 7
    deep: int = 13
    water: int = 3
    reach: int = 16
    rough: int = 12
    seed: int = 7


@dataclass
class Stair:
    wide: int = 2
    head: int = 0
    flights: int = 3
    treads: int = 2
    landing: int = 2
    foot: int = 2
    clear: int = 3


@dataclass
class Walk:
    wide: int = 3
    start: int = 0
    deck: str = 'spruce_planks'
    pile: str = 'spruce_log'
    every: int = 3
    rail: str = 'spruce_fence'
    rail_from: int = 0
    rail_to: int = 0
    gap: tuple = ()
    lanterns: tuple = ()


@dataclass
class Slips:
    count: int = 4
    wide: int = 3
    finger: int = 2
    long: int = 9
    boats: tuple = ()
    boat_long: int = 5


@dataclass
class House:
    wide: int = 9
    deep: int = 7
    x: int = 0
    z: int = 0
    stone: int = 3
    timber: int = 2
    door: int = 3
    bay: tuple = (3, 5)


@dataclass
class Hoist:
    at: int = 7
    hook: int = 3


@dataclass
class Lettering:
    text: str = ''
    block: str = 'polished_blackstone'
    panel: str = 'stone'
    cells: list = field(default_factory=list)


def _read(src, n, value, word, table, example):
    for p in _phrases(value):
        for pattern, act in table:
            if g := re.fullmatch(pattern, p):
                act(g)
                break
        else:
            _err(src, n, f"'{p}' is not part of {word}: write it like '{example}'")


def read_cliff_dock(src, n, value):
    t = Cliff()
    put = lambda **kw: t.__dict__.update(kw)           # noqa: E731
    _read(src, n, value, 'a cliff dock', [
        (r'(\d+) long', lambda g: put(long=int(g[1]))),
        (r'cliff (\d+) high', lambda g: put(high=int(g[1]))),
        (r'(\d+) deep', lambda g: put(deep=int(g[1]))),
        (r'water (\d+) deep', lambda g: put(water=int(g[1]))),
        (r'(\d+) reach', lambda g: put(reach=int(g[1]))),
        (r'rough face (\d+)', lambda g: put(rough=int(g[1]))),
        (r'seed (\d+)', lambda g: put(seed=int(g[1]))),
    ], EXAMPLE)
    if not t.long:
        _err(src, n, f"say how long the cliff runs, like '{EXAMPLE}'")
    if t.high < 4:
        _err(src, n, 'a cliff dock\'s cliff is 4 high or more: a stair, its parapet and the soil over the rock')
    return t


def read_cliff_stair(src, n, value):
    s = Stair()
    put = lambda **kw: s.__dict__.update(kw)           # noqa: E731
    ex = 'cliff stair: 2 wide, head at 17, 3 flights of 2, landings 2 long, foot 2 long, 3 clear'
    _read(src, n, value, 'the cliff stair', [
        (r'(\d+) wide', lambda g: put(wide=int(g[1]))),
        (r'head at (\d+)', lambda g: put(head=int(g[1]))),
        (r'(\d+) flights of (\d+)', lambda g: put(flights=int(g[1]), treads=int(g[2]))),
        (r'landings (\d+) long', lambda g: put(landing=int(g[1]))),
        (r'foot (\d+) long', lambda g: put(foot=int(g[1]))),
        (r'(\d+) clear', lambda g: put(clear=int(g[1]))),
    ], ex)
    if not s.head:
        _err(src, n, f"say where the stair's head is, like '{ex}'")
    return s


def read_dock_walk(src, n, value):
    k = Walk()
    put = lambda **kw: k.__dict__.update(kw)           # noqa: E731
    ex = ('dock walk: 3 wide, from 6, spruce planks deck, spruce log piles every 3, '
          'spruce fence rail from 7 to 28, gap 12 to 14, lantern posts at 6 and 18 and 28')
    _read(src, n, value, 'the dock walk', [
        (r'(\d+) wide', lambda g: put(wide=int(g[1]))),
        (r'from (\d+)', lambda g: put(start=int(g[1]))),
        (r'(.+?) deck', lambda g: put(deck=_block(src, n, g[1]))),
        (r'(.+?) piles every (\d+)', lambda g: put(pile=_block(src, n, g[1]), every=int(g[2]))),
        (r'(.+?) rail from (\d+) to (\d+)', lambda g: put(rail=_block(src, n, g[1]), rail_from=int(g[2]),
                                                          rail_to=int(g[3]))),
        (r'gap (\d+) to (\d+)', lambda g: put(gap=(int(g[1]), int(g[2])))),
        (r'lantern posts at (\d+)', lambda g: put(lanterns=(int(g[1]),))),
        (r'(\d+)', lambda g: put(lanterns=k.lanterns + (int(g[1]),)) if k.lanterns else _err(src, n, ex)),
    ], ex)
    return k


def read_dock_slips(src, n, value):
    s = Slips()
    put = lambda **kw: s.__dict__.update(kw)           # noqa: E731
    ex = 'dock slips: 4, 3 wide, fingers 2 wide, 9 long, boats in 1 and 3, boats 5 long'
    _read(src, n, value, 'the dock slips', [
        (r'(\d+)', lambda g: put(boats=s.boats + (int(g[1]),)) if s.boats else put(count=int(g[1]))),
        (r'(\d+) wide', lambda g: put(wide=int(g[1]))),
        (r'fingers (\d+) wide', lambda g: put(finger=int(g[1]))),
        (r'(\d+) long', lambda g: put(long=int(g[1]))),
        (r'boats in (\d+)', lambda g: put(boats=(int(g[1]),))),
        (r'boats (\d+) long', lambda g: put(boat_long=int(g[1]))),
    ], ex)
    if any(not 1 <= b <= s.count for b in s.boats):
        _err(src, n, f'the boats are in slips 1 to {s.count}, counted from the left')
    return s


def read_boathouse(src, n, value):
    h = House()
    put = lambda **kw: h.__dict__.update(kw)           # noqa: E731
    ex = 'boathouse: 9 wide, 7 deep, at 6 18, 3 stone rows, 2 timber rows, door 3 back, loading bay 3 to 5'
    _read(src, n, value, 'the boathouse', [
        (r'(\d+) wide', lambda g: put(wide=int(g[1]))),
        (r'(\d+) deep', lambda g: put(deep=int(g[1]))),
        (r'at (\d+) (\d+)', lambda g: put(x=int(g[1]), z=int(g[2]))),
        (r'(\d+) stone rows', lambda g: put(stone=int(g[1]))),
        (r'(\d+) timber rows', lambda g: put(timber=int(g[1]))),
        (r'door (\d+) back', lambda g: put(door=int(g[1]))),
        (r'loading bay (\d+) to (\d+)', lambda g: put(bay=(int(g[1]), int(g[2])))),
    ], ex)
    if h.wide < 9 or h.deep < 5:
        _err(src, n, 'a boathouse is 9 wide and 5 deep or more so far: its windows stand at 2 and 6')
    return h


def read_hoist(src, n, value):
    h = Hoist()
    put = lambda **kw: h.__dict__.update(kw)           # noqa: E731
    _read(src, n, value, 'the hoist', [
        (r'at (\d+)', lambda g: put(at=int(g[1]))),
        (r'hook (\d+) out', lambda g: put(hook=int(g[1]))),
    ], 'hoist: at 7, hook 3 out')
    return h


def read_lettering(src, n, value):
    parts = _phrases(value)
    ex = 'lettering: JÄRNGÅRD, polished blackstone letters, on a stone panel'
    if not parts:
        _err(src, n, f"say the word, like '{ex}'")
    t = Lettering(text=parts[0].upper())
    for ch in t.text:
        if ch not in GLYPHS and ch not in ACCENTS:
            _err(src, n, f"'{ch}' has no letter shape yet: the letters are {''.join(GLYPHS)}{''.join(ACCENTS)}")
    for p in parts[1:]:
        if g := re.fullmatch(r'on an? (.+?) panel', p):
            t.panel = _block(src, n, g[1])
        elif g := re.fullmatch(r'(.+?) letters', p):
            t.block = _block(src, n, g[1])
        else:
            _err(src, n, f"'{p}' is not part of the lettering: write it like '{ex}'")
    return t


# ---------------------------------------------------------------- block letters
CAP_H = 4          # cap height in blocks
ACCENT_H = 2       # a gap row and the mark row over the caps
GAP = 1            # empty columns between letters
GLYPHS = {
    'J': ('..X', '..X', 'X.X', 'XXX'),
    'A': ('.X.', 'X.X', 'XXX', 'X.X'),
    'R': ('XX.', 'X.X', 'XX.', 'X.X'),
    'N': ('X..X', 'XX.X', 'X.XX', 'X..X'),
    'G': ('XXX', 'X..', 'X.X', 'XXX'),
    'D': ('XX.', 'X.X', 'X.X', 'XX.'),
}
ACCENTS = {'Ä': ('A', ('X.X', '...')), 'Å': ('A', ('.X.', 'X.X'))}   # the ring closes on the A's apex


def _glyph(ch):
    if ch in ACCENTS:
        base, mark = ACCENTS[ch]
        return GLYPHS[base], mark
    return GLYPHS[ch], None


def word_width(text):
    return sum(len(_glyph(ch)[0][0]) for ch in text) + GAP * (len(text) - 1)


def letter_cells(text, x0, y0):
    """(x, y) of every block of `text`, its caps' bottom row on y0."""
    x = x0
    for ch in text:
        rows, mark = _glyph(ch)
        for r, row in enumerate(rows):
            yield from ((x + i, y0 + CAP_H - 1 - r) for i, c in enumerate(row) if c == 'X')
        for r, row in enumerate(mark or ()):
            yield from ((x + i, y0 + CAP_H + ACCENT_H - 1 - r) for i, c in enumerate(row) if c == 'X')
        x += len(rows[0]) + GAP


# ---------------------------------------------------------------- building
def build(w, t, s, k, sl, h, ho, trees, lt, roles):
    """Lay the dock into `w` in its own frame (x from the boathouse's left
    wall, z 0 the cliff face, the water's surface y WATER_Y) -> its places."""
    R = roles
    ws = WATER_Y
    top = ws + t.high
    seabed = ws - t.water - 1
    deck_top = ws + 1
    x0c, x1c = -h.x, t.long - 1 - h.x             # the cliff's ends
    head = s.head - h.x
    foot_x = head + s.flights * s.treads + (s.flights - 1) * s.landing
    slips_x0 = foot_x + s.foot + 1
    pitch = sl.finger + sl.wide
    walk_x0 = k.start - h.x
    walk_x1 = slips_x0 + sl.count * pitch + sl.finger - 1
    wd = k.wide

    def hsh(*a, salt=''):
        return (zlib.crc32(f'{a}{salt}{t.seed}'.encode()) % 10000) / 10000.0

    def put(x, y, z, block, **props):
        w.put(x, y, z, block, **props)

    def remove(x, y, z):
        w.blocks.pop((x, y, z), None)

    stairs, landings = [], []
    x, y = head, top - 1
    for run in range(s.flights):
        for _ in range(s.treads):
            stairs.append((x, y))
            x += 1
            y -= 1
        if run < s.flights - 1:
            for _ in range(s.landing):
                landings.append((x, y))
                x += 1
    if y != ws:
        raise ValueError(f'the stair comes down {top - 1 - y} rows, the cliff is {t.high - 1} over the deck: '
                         f'make its flights and treads fit')
    slips = [(slips_x0 + sl.finger + i * pitch, slips_x0 + sl.finger + i * pitch + sl.wide - 1)
             for i in range(sl.count)]
    fingers = [(slips_x0 + i * pitch, slips_x0 + i * pitch + sl.finger - 1) for i in range(sl.count + 1)]
    pl, pr = head, foot_x + s.foot - 1

    with site_ground():
        # the cliff, the water and the bed
        for x in range(x0c, x1c + 1):
            for z in range(0, t.deep):
                for y in range(seabed, top):
                    if y == top - 1:
                        put(x, y, z, 'grass_block')
                    elif y >= top - 2:
                        put(x, y, z, 'dirt')
                    else:
                        r = hsh(x, y, z)
                        put(x, y, z, 'stone' if r < .66 else 'andesite' if r < .86 else 'cobblestone')
            for z in range(-t.reach, 0):
                put(x, seabed, z, 'gravel')
                for y in range(seabed + 1, ws):
                    put(x, y, z, 'water')
        for x in range(x0c, x1c + 1):
            if pl - 1 <= x <= pr + 1:
                continue
            for y in range(ws + 1, top - 3):
                if hsh(x, y, 0, salt='face') < t.rough / 100:
                    remove(x, y, 0)
                    put(x, y, 1, 'andesite' if hsh(x, y, 1, salt='b') < .5 else 'cobblestone')

    # the stair cut down the face
    parapets = []
    for (x, y), step in [(c, True) for c in stairs] + [(c, False) for c in landings]:
        for z in range(1, 1 + s.wide):
            for yy in range(y, top):
                remove(x, yy, z)
            if step:
                put(x, y, z, R['stairs'], facing='-x', half='bottom')
            else:
                put(x, y, z, R['floor'])
        for yy in range(y + 1, top):
            remove(x, yy, 0)
        parapets.append((x, y + 1))
    for x, y in parapets:
        put(x, y, 0, R['rail'])
    for x in range(foot_x, foot_x + s.foot):
        for z in range(0, 1 + s.wide):
            remove(x, ws, z)
            put(x, ws, z, k.deck)
            for yy in range(ws + 1, ws + 1 + s.clear):
                remove(x, yy, z)
    for x in range(foot_x, foot_x + s.foot):
        put(x, ws + s.clear, 1, 'lantern', hanging=True)
    for z in (0, 1 + s.wide):
        x = head - 1
        put(x, top, z, R['foot'])
        put(x, top + 1, z, R['wall'])
        put(x, top + 2, z, R['accent'])
        put(x, top + 3, z, 'lantern')
    for x, y in landings[::s.landing]:
        put(x, y + 2, 0, 'lantern')

    # the walkway, fingers, piles, rail, posts and boats
    for x in range(walk_x0, walk_x1 + 1):
        for z in range(-wd, 0):
            put(x, ws, z, k.deck)
    for fx0, fx1 in fingers:
        for x in range(fx0, fx1 + 1):
            for z in range(-wd - sl.long, -wd):
                put(x, ws, z, k.deck)

    def pile(x, z):
        for y in range(seabed + 1, ws):
            put(x, y, z, k.pile)
    for x in range(walk_x0, walk_x1 + 1, k.every):
        pile(x, -wd)
    for fx0, fx1 in fingers:
        for z in range(-wd - 1, -wd - sl.long - 1, -k.every):
            pile(fx0, z)
            pile(fx1, z)
        pile(fx0, -wd - sl.long)
        pile(fx1, -wd - sl.long)
    gap = tuple(v - h.x for v in k.gap)
    for x in range(k.rail_from - h.x, k.rail_to - h.x + 1):
        if gap and gap[0] <= x <= gap[1]:
            continue
        put(x, deck_top, -wd, k.rail)
    for x in (v - h.x for v in k.lanterns):
        put(x, deck_top, -wd, k.rail)
        put(x, deck_top + 1, -wd, k.rail)
        put(x, deck_top + 2, -wd, 'lantern')
    tip = -wd - sl.long
    mid = -wd - sl.long // 2 - 1
    for i, (fx0, fx1) in enumerate(fingers):
        for xx in (fx0, fx1):
            put(xx, deck_top, tip, k.rail)
            put(xx, deck_top + 1, tip, k.rail)
        put(fx1 if i % 2 else fx0, deck_top + 2, tip, 'lantern')
        put(fx0, deck_top, mid, k.rail)
        put(fx1, deck_top, mid, k.rail)
    for i in sl.boats:
        sx0, sx1 = slips[i - 1]
        bx = (sx0 + sx1) // 2
        z_stern = -wd - 2
        z_bow = z_stern - sl.boat_long + 1
        for z in range(z_bow, z_stern + 1):
            if z == z_bow:
                put(bx, ws, z, 'oak_stairs', facing='-z', half='bottom')
            elif z == z_stern:
                put(bx, ws, z, 'oak_stairs', facing='+z', half='bottom')
            else:
                put(bx, ws, z, 'oak_slab', half='bottom')
        zm = (z_bow + z_stern) // 2
        put(bx, ws + 1, zm, 'oak_fence')
        put(bx, ws + 2, zm, 'oak_fence')
        put(bx, ws + 3, zm, 'lantern')
    hx = ho.at
    put(hx, deck_top, -wd + 1, 'barrel')
    put(hx - 1, deck_top, -wd + 1, 'barrel')
    put(hx - 1, deck_top + 1, -wd + 1, 'barrel')

    # the clifftop: paving, trees, the boathouse
    bx1, bz0, bz1 = h.wide - 1, h.z - t.reach, h.z - t.reach + h.deep - 1
    for x in range(bx1 + 1, head - 1):
        for z in range(1, bz1):
            put(x, top - 1, z, R['paving'])
    for z in range(1, 1 + s.wide + 1):
        put(head - 1, top - 1, z, R['paving'])
    for tr in trees:
        _tree(w, tr.x - h.x, top, tr.z - t.reach, tr.seed)
    walls = _boathouse(w, h, ho, top, deck_top, bz0, bz1, s, k, R)

    if lt and lt.text:                                 # the word on the face right of the stair's foot
        wx0, wx1 = foot_x + s.foot, x1c
        py0, py1 = deck_top, top - 1
        width = word_width(lt.text)
        if py1 - py0 + 1 < CAP_H + ACCENT_H:
            raise ValueError(f'the cliff is too low for the lettering: {CAP_H + ACCENT_H} rows over the deck')
        lx0 = wx0 + (wx1 - wx0 + 1 - width) // 2
        if lx0 - wx0 < 1 or wx1 - (lx0 + width - 1) < 1:
            raise ValueError(f'the word is {width} wide: the clear face right of the stair is {wx1 - wx0 + 1}; '
                             f'run the cliff longer')
        for x in range(wx0, wx1 + 1):
            for y in range(py0, py1 + 1):
                put(x, y, 0, lt.panel)
        for x, y in letter_cells(lt.text, lx0, py0):
            put(x, y, 0, lt.block)
            lt.cells.append((x, y))
        lt.panel_x, lt.word_x = (wx0, wx1), (lx0, lx0 + width - 1)

    return dict(stairs=stairs, landings=landings, slips=slips, fingers=fingers, parapets=parapets,
                foot_x=foot_x, walk=(walk_x0, walk_x1), top=top, walls=walls)


def _tree(w, x, y, z, seed):
    """A broadleaf oak (castlekit's parts.tree, its leaves' pattern in the dock's frame)."""
    hgt = 4 + (seed * 2654435761 >> 7) % 3
    for yy in range(y, y + hgt):
        w.put(x, yy, z, 'oak_log')
    for dy in range(hgt - 3, hgt + 1):
        r = 2 if dy < hgt - 1 else 1
        yy = y + dy
        for xx in range(x - r, x + r + 1):
            for zz in range(z - r, z + r + 1):
                if abs(xx - x) == r and abs(zz - z) == r and r > 0:
                    if r == 1 or (xx * 7 + zz * 13 + yy + seed) % 3:
                        continue
                if w.get(xx, yy, zz) is None:
                    w.put(xx, yy, zz, 'oak_leaves')


def _rim(x0, x1, z0, z1):
    return [(x, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1) if x in (x0, x1) or z in (z0, z1)]


def _boathouse(w, h, ho, top, deck_top, z0, z1, s, k, R):
    """Stone base, timber frame, a low gable roof, the hoist over the edge."""
    put = w.put
    x0, x1 = 0, h.wide - 1
    y0, sr, tr = top, h.stone, h.timber
    zm = (z0 + z1) // 2
    timber, planks = R['timber'], R['planks']
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            put(x, top - 1, z, planks)
    for x, z in _rim(x0, x1, z0, z1):
        put(x, y0, z, R['foot'])
        for r in range(1, sr):
            put(x, y0 + r, z, R['wall'])
    posts_x = (x0, (x0 + x1) // 2, x1)
    for x, z in _rim(x0, x1, z0, z1):
        for r in range(sr, sr + tr):
            post = x in posts_x if z in (z0, z1) else z in (z0, z1)
            put(x, y0 + r, z, timber if post else planks)
    for x in (2, 6):
        for z in (z0, z1):
            put(x, y0 + sr, z, R['glass'])
    for z in (z0 + 2, z1 - 2):
        put(x0, y0 + sr, z, R['glass'])
    for x, z in ((x0, z0), (x1, z0), (x0, z1), (x1, z1)):
        for r in range(sr):
            put(x, y0 + r, z, timber)
    door_z = z0 + h.door
    for yy in (y0, y0 + 1):
        w.blocks.pop((x1, yy, door_z), None)
    for half, dy in (('lower', 0), ('upper', 1)):
        put(x1, y0 + dy, door_z, R['door'], facing='+x', hinge='left', open=False, half=half)
    put(x1, y0 + 2, door_z, R['feature'])
    bx0, bx1 = h.bay
    for x in range(bx0, bx1 + 1):
        for yy in range(y0, y0 + 3):
            w.blocks.pop((x, yy, z0), None)
    for r in range(3):
        put(bx0 - 1, y0 + r, z0, timber)
        put(bx1 + 1, y0 + r, z0, timber)
    for x in range(bx0, bx1 + 1):
        put(x, y0 + sr, z0, timber)
        put(x, y0, z0 - 1, R['paving'])
    wall_top = y0 + sr + tr - 1
    ry = wall_top + 1
    yr = ry + (z1 - z0) // 2 + 1
    rows = []
    for z in range(z0 - 1, z1 + 2):
        f = '+z' if z < zm else '-z' if z > zm else None
        rows.append((z, yr - abs(z - zm), f))
    for z, y, f in rows:
        for x in range(x0 - 1, x1 + 2):
            if f is None:
                put(x, y, z, R['roof'])
            else:
                put(x, y, z, R['roof_stairs'], facing=f)
    for x in (x0, x1):
        for z, y, _ in rows:
            if z0 <= z <= z1:
                for yy in range(ry, y):
                    put(x, yy, z, planks)
    for z in range(z0 + 1, z1):
        put((x0 + x1) // 2, wall_top, z, timber, axis='z')
    put((x0 + x1) // 2, wall_top - 1, zm, 'lantern', hanging=True)
    put(x0 + 1, y0, z1 - 1, 'chest', facing='-z')
    put(x0 + 2, y0, z1 - 1, 'chest', facing='-z')
    for x in (x0 + 5, x0 + 6, x0 + 7):
        put(x, y0, z1 - 1, 'barrel')
    put(x0 + 1, y0, zm, 'barrel')
    put(x0 + 1, y0 + 1, zm, 'barrel')
    for z in (door_z - 2, door_z + 2):
        put(x1 + 1, y0, z, k.rail)
        put(x1 + 1, y0 + 1, z, k.rail)
        put(x1 + 1, y0 + 2, z, 'lantern')
    hx, hook = ho.at, -ho.hook
    for yy in range(y0, wall_top + 1):
        put(hx, yy, z0 - 1, timber)
    for z in range(z0 - 1, hook - 2, -1):
        put(hx, wall_top, z, timber, axis='z')
    put(hx, wall_top - 1, z0 - 2, R['plank_stairs'], facing='+z', half='top')
    for yy in range(deck_top + 3, wall_top):
        put(hx, yy, hook, 'chain')
    put(hx, deck_top + 2, hook, 'barrel')
    put(hx - 1, wall_top - 1, z0 - 1, timber, axis='x')
    put(hx + 1, wall_top - 1, z0 - 1, timber, axis='x')
    return dict(box=(x0, x1, z0, z1), door_z=door_z, wall_top=wall_top, ridge=yr, zm=zm)
