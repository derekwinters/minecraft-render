"""The word `patio:` (or `deck:`): a deck across the front (or a side) of the box.

`patio: front, 3 deep, oak` lays a deck as wide as the box, level with its
floor, 3 blocks out from the front wall (3 deep if left out; the block
from the theme). On a raised box it stands on the plinth's block; on a sunk box it is
dug out; the front steps go down (or up) from its edge. `roofed` adds a
lean-to roof over it, of the deck's wood or `roofed with dark oak`, its
front edge on a fence post at each outer corner (`4 posts`: and one either
side of the front steps). `railed` puts a fence round its edge, open at
the front steps; the posts and the railing are one fence, of the deck's
wood or `railed with oak`. `patio: left` (or `right`) lays it along that
side wall instead, the whole depth of the box, its roof falling away
from the wall and its posts at its outer corners. Its roof climbs a block
for every two, stairs and slabs in turn (`pitch low`, the default);
`pitch normal` makes it climb a block for every one, all stairs (a
patio's lean-to has no steep pitch). At the front, `3 wide` makes it
a porch that wide in the middle of the wall, at the front door;
`roofed flat` a flat roof level with the floor over it (`2 storeys
tall`: over the second storey), and `polished diorite columns` posts of
that block; `on the ground` lays the deck at the ground's level, the
front step up to the door on it: together, a portico; `stone brick steps
all along the front` sets a step on every cell of its front row but the
columns', the rows behind them a porch level with the floor, of the
floor's block (`columns 1 in from the ends` stands its two columns in
from its ends; `lanterns at the ends` hangs one under the roof at each
end of its front).
"""
import dataclasses
import re
from dataclasses import dataclass, field

from ..palette import STAIRS_FOR
from .geometry import _fence, _lean_to, _pair, _posts
from .reading import OUT, _block, _err, _flag, _no_stray_not, _number, _parts, _phrases, _place
from .roof import read_pitch, roof_block
from .walls import band_floors, band_rows

PATIO_OLD_PITCH = {'steep': 'pitch normal', 'steeply roofed': 'pitch normal', 'steep roof': 'pitch normal'}   # what
                              # the patio's roof once said, and its new spelling: its old steep was all stairs
PATIO_DEPTH = 3               # a patio's depth (and a balcony's on posts) when the file gives none


SIDES = ('front', 'left', 'right')   # where a patio can go


@dataclass
class Patio:
    """A deck across the whole front of the box (or along a side wall),
    level with its floor."""
    depth: int            # blocks out from the front wall
    block: str | None     # None until the theme gives it
    roofed: bool = False  # a lean-to roof over it, on posts
    roof_block: str = ''  # its roof's stairs block; '' means the deck's wood
    railed: bool = False  # a fence round its edge, open at the front steps
    fence_block: str = '' # the posts' and railing's fence; '' means the deck's wood
    post_count: int = 2   # 2: the outer corners; 4: and either side of the front steps
    z0: int = 0           # its front edge, set when built
    roof_y: tuple = ()    # (low, high): y of its roof's front and back rows, set when built
    posts: list = field(default_factory=list)   # (x, z) of each post, set when built
    rails: list = field(default_factory=list)   # (x, y, z) of each block of railing, set when built
    side: str = 'front'   # the wall it is against: 'front', 'left' or 'right'
    pitch: str = 'low'    # its roof: 'low', a block up for every two, stairs and slabs; 'normal', for every one, all stairs
    wide: int = 0         # along the wall, in its middle at the door; 0: the whole wall
    flat: bool = False    # its roof flat, level with the floor over it: a beam of the roof's block, slabs on it
    tall: int = 0         # the storeys its roof stands over (a giant order); 0: the ground storey
    post_block: str = ''  # its posts full blocks of this, columns; '' : the fence
    ground: bool = False  # the deck on the ground, not at the floor: the front steps up from it to the door
    x0: int = 0           # at the front: its left and right ends, set when laid out
    x1: int = 0
    base_block: str = ''  # each column's lowest block of this, its base; '' : the column's own
    capital_block: str = ''   # each column's top block of this, its capital; '' : the column's own
    cornice: str = ''     # a flat roof's front edge in stairs of this block, a cornice; '' none
    inset: int = 0        # its two posts this far in from its ends ('columns 1 in from the ends'); 0 at the ends
    steps: str = ''       # on the ground: a step of this block's stairs on every cell of its front row but the posts'
    end_lanterns: bool = False   # a lantern hanging under its roof at each end of its front edge

    fence = property(lambda self: self.fence_block or _fence(self.block))
    post = property(lambda self: self.post_block or self.fence)   # what each post of its roof is


# ------------------------------------------------------------------ reading
def read_patio(src, n, value):
    """'front, 3 deep, oak, roofed with dark oak, 4 posts, railed' (any
    order; each part may be left out) -> a Patio."""
    example, said, parts = 'patio: front, 2 deep, birch, roofed with dark oak, 4 posts, railed', {}, []
    wide, tall, flat, post_block = 0, 0, False, ''
    caps, cornice = {}, None                            # 'chiseled stone brick bases and capitals', 'cornice'
    inset, steps, end_lanterns, rest = 0, '', False, []
    for p in _phrases(value):
        if m := re.fullmatch(r'(?:posts|columns|pillars) (\d+) in from (?:the |its )?ends', p):
            inset = int(m[1])
        elif m := re.fullmatch(r'(?:(.+?) )?steps all along(?: the front)?|steps all along(?: the front)? of (.+)', p):
            steps = _block(src, n, m[1] or m[2]) if m[1] or m[2] else 'yes'
        elif re.fullmatch(r'(?:with )?(?:hanging )?lanterns (?:under it )?at (?:the |its )?ends', p):
            end_lanterns = True
        else:
            rest.append(p)
    for p in rest:
        cap = re.fullmatch(r'(?:on |with )?(?:(.+?) )?(bases?|capitals?)(?: of (.+))?', p)
        if cap and not re.search(r'\b(posts?|columns?|pillars?)\b', p):
            kind = 'base' if cap[2].startswith('base') else 'capital'
            if kind in caps:
                _err(src, n, f"'{p}': say the columns' {kind}s once, like 'patio: ..., polished diorite columns, "
                             f"chiseled stone brick bases and capitals'")
            caps[kind] = cap[1] or cap[3] or ''
            continue
        cor = re.fullmatch(r'(?:with )?(?:an? )?(?:(.+?) )?cornice(?: of (.+))?', p)
        if cor:
            if cornice is not None:
                _err(src, n, f"'{p}': there is one cornice")
            cornice = cor[1] or cor[2] or ''
            continue
        r = re.fullmatch(r'(roofed|covered) flat( with .+)?|flat[ -]roofed( with .+)?|(?:with )?a flat roof|flat', p)
        if r and p == 'flat':                           # the mark alone, beside 'roofed with ...'
            flat = True
            continue
        if r:                                           # 'roofed flat with stone bricks': flat, and the rest
            flat, p = True, 'roofed' + (r[2] or r[3] or '')
        size = re.fullmatch(r'(\d+)(?: blocks?)? wide', p)
        high = re.fullmatch(r'(\d+) (?:storeys?|stories|story) (?:tall|high)', p)
        many = re.fullmatch(r'(?:on |a colonnade of )?(\d+) (?!posts?$|columns?$|pillars?$)(.+?) (?:posts|columns|pillars)', p)
        if many:                                        # '6 polished diorite columns': how many, and their block
            said['posts'], p = int(many[1]), f'{many[2]} columns'
        col = re.fullmatch(r'(?:on )?(?:(?!\d)(.+?) (?:posts|columns|pillars)|(?:posts|columns|pillars) of (.+))', p)
        if size or high or col:
            if size:
                wide = int(size[1])
            if high:
                tall = int(high[1])
            if col:
                post_block = _block(src, n, col[1] or col[2])
            continue
        m = re.fullmatch(r'(not )?(roofed|covered|railed|fenced) with (.+)', p)
        posts = re.fullmatch(r'(\d+) (?:posts?|columns?|pillars?)', p)
        if m and m[1]:
            _err(src, n, f"'{p}': write 'not {m[2]}' alone, or the block alone")
        if m:
            said['roof' if m[2] in ('roofed', 'covered') else 'fence'] = m[3]
        if posts:
            said['posts'] = int(posts[1])
        if re.fullmatch(r'(an? )?(railings?|rails?|fence|fenced in)', p):
            _err(src, n, f"for a fence round the deck, write 'railed' (or 'railed with oak'), like '{example}'")
        if re.fullmatch(r'(an? )?(porch |patio )?roof', p):
            _err(src, n, f"for a roof over the deck, write 'roofed' (or 'roofed with dark oak'), like '{example}'")
        parts += [] if posts else [m[2] if m else p]
    roofed, value = _flag(src, n, ', '.join(parts), ('roofed', 'covered', 'with a roof'))
    railed, value = _flag(src, n, value, ('railed', 'fenced', 'with a railing', 'with railings'))
    pitch, value = read_pitch(src, n, value, 'patio: left, 3 deep, roofed, pitch normal', PATIO_OLD_PITCH, 'patio',
                              'pitch low')
    ground, value = _flag(src, n, value, ('on the ground', 'at ground level', 'at grade', 'level with the ground'))
    _no_stray_not(src, n, value, ['roofed', 'railed', 'on the ground'])
    if pitch == 'steep':
        _err(src, n, "a patio's lean-to climbs a block for every one at most: write 'pitch normal' (all stairs), "
                     "or leave it out for 'pitch low' (stairs and slabs), like 'patio: left, 3 deep, roofed, pitch normal'")
    if pitch and flat:
        _err(src, n, f"a flat roof doesn't slope: leave out 'pitch {pitch}'")
    if pitch and not roofed:
        _err(src, n, f"'pitch {pitch}' is for the patio's roof: add 'roofed', like 'patio: left, 3 deep, roofed, "
                     f"pitch normal'")
    parts = [_place(p, OUT) for p in _phrases(value)]
    sides = [p for p in parts if p in OUT]
    if 'back' in sides or len(sides) > 1:
        _err(src, n, "a patio goes at the front or at one side so far: write 'patio: front', "
                     "'patio: left' or 'patio: right'")
    depth, block = _parts(src, n, ', '.join(p for p in parts if p not in OUT),
                          _number(r'(\d+)(\s+blocks?)?(\s+(?:deep|out))?'), example)
    if (tall or flat or post_block) and not roofed:
        _err(src, n, "the posts, a flat roof and its storeys are the patio's roof's: add 'roofed', like "
                     "'patio: front, 1 deep, 4 wide, roofed flat with stone bricks, polished diorite columns'")
    if (wide or tall) and sides and sides[0] != 'front':
        _err(src, n, f"a patio at a side runs the box's whole depth so far: leave out "
                     f"'{wide and f'{wide} wide' or f'{tall} storeys tall'}'")
    if wide == 1:
        _err(src, n, "a patio is at least 2 wide: its posts stand at its ends")
    if said.get('posts', 2) < 2 or said.get('posts', 2) not in (2, 4) and (sides and sides[0] != 'front'):
        _err(src, n, "a patio's roof stands on 2 posts (its outer corners), 4 (and either side of the "
                     f"front steps) or, at the front, a row of any other number: write it like '{example}'")
    if 'posts' in said and not roofed:
        _err(src, n, "the posts hold up the patio's roof: add 'roofed'")
    if caps and not post_block:
        _err(src, n, "bases and capitals are a column's: make the posts full blocks, like 'patio: ..., polished "
                     "diorite columns, chiseled stone brick bases and capitals'")
    if caps and not any(caps.values()):
        _err(src, n, "which block are the bases and capitals? Name it, like 'chiseled stone brick bases and capitals'")
    if cornice is not None and not flat:
        _err(src, n, "a cornice runs along a flat roof's front edge: write 'roofed flat with stone bricks, cornice'")
    if (inset or end_lanterns) and not roofed:
        _err(src, n, "where the posts stand and the lanterns under the roof are the patio's roof's: add 'roofed'")
    if inset and said.get('posts', 2) != 2:
        _err(src, n, "'columns 1 in from the ends' stands the two posts in from the corners: leave out the count")
    if steps and not ground:
        _err(src, n, "steps all along the front go on a patio on the ground: add 'on the ground'")
    one = next((b for b in caps.values() if b), '')     # 'X bases and capitals': both of X
    caps = {k: _block(src, n, b or one) for k, b in caps.items()}
    fence = said.get('fence') and _block(src, n, said['fence'])
    return Patio(depth or PATIO_DEPTH, _block(src, n, block), bool(roofed),
                 said.get('roof') and roof_block(src, n, said['roof']) or '', bool(railed),
                 fence and (fence if fence.endswith('_fence') else _fence(fence)) or '', said.get('posts', 2),
                 side=sides[0] if sides else 'front', pitch=pitch or 'low', wide=wide, flat=flat, tall=tall,
                 post_block=post_block, ground=bool(ground), base_block=caps.get('base', ''),
                 capital_block=caps.get('capital', ''),
                 cornice='' if cornice is None else (cornice and _block(src, n, cornice)) or 'yes',
                 inset=inset, steps=steps, end_lanterns=end_lanterns)


# ------------------------------------------------------------------ laying out
def check_side_patio(site, box, patio, got, fail):
    """A patio at a side: on a box on the ground, with room on the site
    beside it, and nothing else against that wall so far."""
    if patio.side == 'front':
        return
    out = box.x0 - patio.depth if patio.side == 'left' else box.x1 + patio.depth
    if not 0 <= out < site.width:
        fail('patio', f"there is no room on the site for the patio on the {patio.side}: move the box with at:")
    for word, what in (('foundation', f"a {got['foundation'].type} box" if 'foundation' in got else ''),
                       ('balcony', 'a balcony'), ('jetty', 'a jetty')):
        if word in got:
            fail('patio', f"a patio at a side can't go with {what} so far: put it at the front")
    wing, tower, ch = got.get('wing'), got.get('tower'), got.get('chimney')
    if wing and wing.side == patio.side:
        fail('patio', f"the wing is on the {patio.side}: put the patio on the other side")
    if tower and tower.outside and patio.side in tower.place:
        fail('patio', f"the tower stands on the {patio.side}: put the patio on the other side")
    if ch and not ch.inside and patio.side in ch.place:
        fail('patio', f"the chimney is on the {patio.side}: put the patio on the other side")


def side_gap(box, spots, door, patio):
    """Where a side patio's railing is open: in line with the door in that
    wall, or at the middle of its outer edge -> [z]."""
    if patio.side in spots:
        return [z for _, z in _pair(patio.side, *spots[patio.side][1:3], door.wide)]
    return [(box.z0 + box.z1) // 2]


def side_cells(box, patio):
    """A side patio's columns, from its outer edge to the wall -> [[(x, z)]]."""
    step = -1 if patio.side == 'left' else 1
    wall = box.x0 if patio.side == 'left' else box.x1
    return [[(wall + step * k, z) for z in range(box.z0, box.z1 + 1)] for k in range(patio.depth, 0, -1)]


# ------------------------------------------------------------------ building
def build_deck(w, box, patio, plinth, sunk, front):
    """The deck, from the front wall out to `front`, level with the floor:
    dug out on a sunk box, solid underneath on a raised one."""
    patio.z0, y = (front, box.base - 1) if not patio.ground else (box.z0 - patio.depth, -1)
    if patio.side != 'front':                       # along a side wall, on the ground
        for x, z in (c for col in side_cells(box, patio) for c in col):
            w.put(x, y, z, patio.block)
        return
    if sunk:                                        # dug out
        w.clear(box.x0, box.base, patio.z0, box.x1, -1, box.z0 - 1)
    if plinth and plinth.height > 1 and not patio.ground:   # solid under the deck
        w.fill(box.x0, 0, patio.z0, box.x1, y - 1, box.z0 - 1, plinth.block)
    w.fill(box.x0, y, patio.z0, box.x1, y, box.z0 - 1, patio.block)


def build_railing(w, box, patio, gap):
    """A fence along the deck's front edge and down both sides to the wall,
    one block up from the deck, open at the front steps (`gap`: their x).
    At a side: along its outer edge and both ends to the wall, open at
    the middle of its outer edge (`gap`: that z)."""
    z0, y = patio.z0, deck_top(box, patio)
    if patio.side != 'front':
        cols = side_cells(box, patio)
        cells = [c for c in cols[0] if c[1] not in gap] + [c for col in cols[1:] for c in (col[0], col[-1])]
        for x, z in cells:
            w.put(x, y, z, patio.fence)
            patio.rails.append((x, y, z))
        return
    cells = [(x, z0) for x in range(box.x0, box.x1 + 1) if x not in gap] + \
        [(x, z) for x in (box.x0, box.x1) for z in range(z0 + 1, box.z0)]
    for x, z in cells:
        w.put(x, y, z, patio.fence)
        patio.rails.append((x, y, z))


def deck_top(box, patio):
    """The row over the deck, where its posts and railing start: the floor's
    walking level, or on the ground the grass's."""
    return 0 if patio.ground else box.base


def lay_out_front_patio(box, patio, xs, fail):
    """A patio at the front: across the whole wall, or as wide as it says
    in the wall's middle at the front door (`xs`: the front steps' x) ->
    the box it spans (the box's, as narrow as the patio)."""
    if not patio.wide:
        patio.x0, patio.x1 = box.x0, box.x1
        return box
    if patio.wide > box.width:
        fail('patio', f'the patio is wider than the box ({box.width}): make it narrower')
    x0 = (min(xs) + max(xs) + 1 - patio.wide) // 2
    x0 = min(max(x0, box.x0), box.x1 - patio.wide + 1)    # kept in front of the wall
    if not (x0 <= min(xs) and max(xs) <= x0 + patio.wide - 1):
        fail('patio', f'the patio is narrower than the front door: make it {max(xs) - min(xs) + 1} wide or more')
    patio.x0, patio.x1 = x0, x0 + patio.wide - 1
    if patio.roofed and {patio.x0, patio.x1} & set(xs):
        fail('patio', f"the posts at the patio's ends would stand on the front steps: make it "
                      f"{max(xs) - min(xs) + 3} wide or more")
    return dataclasses.replace(box, x0=x0, width=patio.wide)


def check_patio_storeys(box, patio, fail):
    """A patio's roof over as many storeys as the box has, at most."""
    if patio.tall > box.storeys:
        fail('patio', f"the patio's roof stands over {patio.tall} storeys, but the box has {box.storeys}: "
                      f"make it {box.storeys} or fewer")


def roof_storey(box, patio):
    """The storey over the patio's roof (counted from 0), the box's storeys if none."""
    return patio.tall or 1


def build_flat_patio_roof(src, n, w, box, patio):
    """A flat roof over the patio: a beam of the roof's block over the
    whole patio, level with the floor over the storeys it stands by (as
    thick), or the walls' top row under the roof; slabs of it on top, and
    a post (or column) at each outer corner up to it."""
    k = roof_storey(box, patio)
    rows = range(box.storey_base(k) - box.thick, box.storey_base(k)) if k < box.storeys or box.lid else \
        range(box.top, box.top + 1)
    stairs = patio.roof_block or STAIRS_FOR.get(patio.block, 'oak_stairs')
    full = {st: b for b, st in STAIRS_FOR.items()}.get(stairs, stairs)
    band = {y for i in band_floors(box) for y in band_rows(box, i)} if box.band else set()
    edge = STAIRS_FOR.get(patio.cornice, patio.cornice + '_stairs') if patio.cornice not in ('', 'yes') else stairs
    for x in range(box.x0, box.x1 + 1):
        for z in range(patio.z0, box.z0):
            w.fill(x, rows[0], z, x, rows[-1], z, full)
            for y in band & set(rows):                  # the walls' band carried along it, level with it
                w.put(x, y, z, box.band)
            if patio.cornice and z == patio.z0:         # the front edge a cornice: stairs, their backs to the wall
                w.put(x, rows[-1] + 1, z, edge, facing='+z', half='bottom')
            else:
                w.put(x, rows[-1] + 1, z, stairs.replace('_stairs', '_slab'))
    patio.roof_y = (rows[0], rows[-1] + 1)
    return rows[0]


def patio_post_xs(patio, gap):
    """The x of each post (or column) along a front patio's edge, left to
    right, as roof_and_posts stands them (`gap`: the front steps' x)."""
    x0, x1 = patio.x0, patio.x1
    if patio.post_count not in (2, 4):                  # a colonnade: evenly along the front edge
        n_, step = patio.post_count, (x1 - x0 + 1) // patio.post_count
        first = x0 + (x1 - x0 + 1 - (n_ - 1) * step - 1) // 2
        return [first + k * step for k in range(n_)]
    return sorted({x0, x1} | ({min(gap) - 1, max(gap) + 1} if patio.post_count == 4 else set()))


def build_patio_roof(src, n, w, box, patio, gap, floor=''):
    """The patio's roof and posts (see roof_and_posts), then each column's
    base and capital: its lowest and top blocks of their own blocks."""
    low = roof_and_posts(src, n, w, box, patio, gap)
    for x, z in patio.posts if patio.base_block or patio.capital_block else ():
        if patio.base_block:
            w.put(x, deck_top(box, patio), z, patio.base_block)
        if patio.capital_block:
            w.put(x, low - 1, z, patio.capital_block)
    if patio.end_lanterns and patio.side == 'front':   # hanging under the roof at each end of the front edge
        for x in (box.x0, box.x1):
            if w.get(x, low - 1, patio.z0) is None:
                w.put(x, low - 1, patio.z0, 'lantern', hanging=True)
    if patio.steps and patio.side == 'front':          # a step on every cell of the front row but the posts'
        block = patio.steps if patio.steps != 'yes' else patio.block
        stairs = STAIRS_FOR.get(block, block + '_stairs')
        posts = set(patio.posts)
        for x in range(box.x0, box.x1 + 1):
            if (x, patio.z0) not in posts:
                w.put(x, deck_top(box, patio), patio.z0, stairs, facing='+z', half='bottom')
            for z in range(patio.z0 + 1, box.z0):        # behind them a porch, level with the floor, of its block
                w.put(x, deck_top(box, patio), z, floor)


def roof_and_posts(src, n, w, box, patio, gap):
    """A lean-to roof over the whole patio, of the patio's wood (or its own
    block): rows of stairs and slabs in turn, climbing one block for every
    two towards the house, the top row against the front wall at the eaves
    (one storey), at the floor of a half storey, or just under the upper
    windows. Its front edge stands on a post at each outer corner, from
    the deck up, and with 4 posts one either side of the front steps (`gap`:
    their x)."""
    k = roof_storey(box, patio)
    if patio.flat:
        low = build_flat_patio_roof(src, n, w, box, patio)
        high = None
    else:
        high = box.top if box.storeys == k else box.storey_base(k) - bool(box.upper)
        low = high - (patio.depth - 1 if patio.pitch == 'normal' else patio.depth // 2)
    foot = deck_top(box, patio)                        # the posts' lowest block
    if low - foot < 2:
        _err(src, n, f'the roof over the patio would be {low - foot} block(s) above the deck at '
                     f'its edge; it needs 2: make the patio less deep')
    stairs = patio.roof_block or STAIRS_FOR.get(patio.block, 'oak_stairs')
    if high is not None:
        patio.roof_y = (low, high)
    if patio.side != 'front':                           # falling away from a side wall
        cols = side_cells(box, patio)
        _lean_to(w, cols, high, stairs, '+x' if patio.side == 'left' else '-x', patio.pitch == 'normal')
        out = cols[0][0][0]
        corners = [(out, box.z0), (out, box.z1)]
        if patio.post_count == 4:                       # either side of the gap in the outer edge
            corners[1:1] = [(out, min(gap) - 1), (out, max(gap) + 1)]
        for x, z in corners:
            w.fill(x, foot, z, x, low - 1, z, patio.post)
        patio.posts = corners
        return low
    if high is not None:
        rows = [[(x, patio.z0 + k) for x in range(box.x0, box.x1 + 1)] for k in range(patio.depth)]
        _lean_to(w, rows, high, stairs, '+z', patio.pitch == 'normal')
    if patio.post_count not in (2, 4):                  # a colonnade: evenly along the front edge
        n_, step = patio.post_count, box.width // patio.post_count
        if step < 2:
            _err(src, n, f"{n_} posts don't fit along the patio's {box.width} blocks with room between: "
                         f"use fewer, or make it wider")
        x0 = box.x0 + (box.width - (n_ - 1) * step - 1) // 2
        patio.posts = [(x0 + k * step, patio.z0) for k in range(n_)]
        for x, z in patio.posts:
            w.fill(x, foot, z, x, low - 1, z, patio.post)
        return low
    if patio.inset:                                     # two posts, in from the ends
        patio.posts = [(box.x0 + patio.inset, patio.z0), (box.x1 - patio.inset, patio.z0)]
        for x, z in patio.posts:
            w.fill(x, foot, z, x, low - 1, z, patio.post)
        return low
    patio.posts = _posts(w, box, patio.z0, foot, low - 1, patio.post)
    if patio.post_count == 4:                           # either side of the front steps
        for x in (min(gap) - 1, max(gap) + 1):
            if not box.x0 < x < box.x1:
                _err(src, n, "the front steps are too near a corner for posts beside them: write '2 posts'")
            w.fill(x, foot, patio.z0, x, low - 1, patio.z0, patio.post)
            patio.posts.insert(-1, (x, patio.z0))
    return low
