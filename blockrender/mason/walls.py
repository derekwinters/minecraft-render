"""The words `walls:`, `corners:` and `floor:`: what the box is made of.

`walls: stone bricks` is the block of the walls (stone bricks if left
out). On the same line, a block marked `at the foot` is the bottom row of
the ground storey's walls (a base course; `no foot` keeps a theme's off), a block marked `upstairs` is
the walls of every storey above the ground one, and `weathered` mixes
cracked and mossy blocks into the walls round the house's edge
(`not weathered` keeps a theme's weathering off); `mixed with stone,
andesite and stone bricks` lays the walls as rubble, each block by a fixed
pattern one of the walls' block and those, each as often. A block marked `band at
the upper floor` is one row of it round the walls, level with the floor
between the ground storey and the one above (`band under the upper floor`:
the ground storey's top row, just under it; `band at every floor`: at each
floor between storeys and the floor under the roof, round towers standing
from the ground too; `1 high`: that many rows; `band below the set-backs`:
at a set-back floor, round the tier under it, not the one set back). A block marked `posts every
3` stands a post of it every 3 blocks along each wall from its corner, the
walls' full height (`upstairs`: on the walls upstairs only; `in the open
front`: in those walls only; `from the right`: counted from the right
corner, or `from the back` along the sides), a timber frame or board-and-batten
(`battens` is the same); in an open wall the beam is then the posts'. `corners: oak logs` is a post of that block at each corner;
a block marked `upstairs` is the posts of every storey above the ground
one; `standing out` makes each post a 2 x 2 pilaster, a block proud of
both walls. `floor: oak planks` is the block of every floor; `slatted` lays the floors
between storeys of the wood's trapdoors and slabs, row by row (a drying floor);
`cobblestone under the walls` lays the floor's row under the walls of it; `ceiling
over the walls` lays one of the floors' block between storeys inside the walls
in the row over their top, under the roof; `inside the walls` lays
the ground floor between the walls only, the walls standing on the ground. Left out, each comes from the theme
(theme.py); a theme that leaves out the corners or the floor makes the
corners and the ground floor the walls' block and the floors between
storeys oak planks.
"""
import dataclasses
import re
import zlib

from ..palette import CRACKED_FOR, PALETTE, STAIRS_FOR
from .plan import cells, inward, rim, ring as plan_ring
from .reading import OUT, _block, _err, _flag, _no_stray_not, _phrases

UPPER_FLOOR_BLOCK = 'oak_planks'   # the floors between storeys
BATTER = (r'(?:with )?(?:an? )?(?:battered|sloped)(?: (?:foot|base|plinth))?(?: (\d+)(?: blocks?| rows?)? (?:high|tall))?'
          r'(?: (?:foot|base|plinth))?|(?:an? )?batter(?: (\d+)(?: blocks?| rows?)? (?:high|tall))?')   # 'battered 3 high'
BATTER_ROWS = 2           # a batter's rows when the line gives none: a full row, then the stair on it
WEATHERED = ('weathered', 'worn')  # the mark, and its other name
PANELS = (r'(?:(?:the )?(?:wall )?panels? (?:are )?(?:recessed|set back|sunk)(?: (\d+))?(?: blocks?)?|'
          r'(?:the )?recessed panels?(?: (\d+)(?: blocks?)? deep)?)'
          r'(?: between (?:the )?(?:corner )?pilasters(?: (\d+)(?: blocks?)? wide)?)?')   # 'panels recessed 1 between pilasters 3 wide'
STANDING_OUT = ('standing out', 'stand out', 'sticking out', 'proud', 'as pilasters', 'pilasters')   # the mark, other names


# ------------------------------------------------------------------ reading
def _aged(block):
    """A block's (cracked, mossy) kinds, each None when the game has none."""
    return CRACKED_FOR.get(block), PALETTE.get('mossy_' + block) and 'mossy_' + block


SIDES = {'front': ('front',), 'back': ('back',), 'left': ('left',), 'right': ('right',),
         'sides': ('left', 'right'), 'side': ('left', 'right'), 'each side': ('left', 'right'),
         'both sides': ('left', 'right')}
OPEN = r'(?:open|none|no walls?|open[- ]sided)(?: (?:at|on|along) the (.+?)| (?:at|on) (each side|both sides))?(?:,? on posts)?'


def _open(src, n, value):
    """Take 'open' (or 'open at the front and back', 'none', 'open, on
    posts') out of a walls line -> (the open walls: () for none, the four
    for 'open'; the rest)."""
    value = re.sub(r'\b(at|on) the (front|back|left|right|sides?) and (?:the )?(front|back|left|right|sides?)\b',
                   r'\1 the \2+\3', value)                    # 'open at the front and back': one part
    found, rest = (), []
    for p in _phrases(value):
        m = re.fullmatch(OPEN, p)
        if not m and p != 'on posts':
            rest.append(p)
            continue
        where = (m and (m[1] or m[2]) or '').replace(' wall', '').replace(' side', ' side')
        sides = [SIDES.get(w.removeprefix('the ').strip()) for w in where.split('+')] if where else [tuple(OUT)]
        if None in sides:
            _err(src, n, f"'{p}': say which walls are open, like 'walls: open at the front' or 'walls: open' "
                         f"for all four")
        found += tuple(w for ws in sides for w in ws if w not in found)
    return tuple(w for w in OUT if w in found), ', '.join(rest)


def read_walls(src, n, value):
    """'stone bricks, cobblestone at the foot, spruce upstairs, weathered,
    polished diorite band at the upper floor' (any order; each may be left
    out) -> (the walls' block, the bottom row's, the block above the ground
    storey, each None when not said; whether weathered: True, False for 'not
    weathered', None when not said; the band: (its block, 'at' or 'under'
    the upper floor) or None; the posts: (their block, every how many,
    upstairs only) or None)."""
    opened, value = _open(src, n, value)
    extra, rest = {}, []
    value = re.sub(r'\bmixed with ((?:[a-z ]+?(?:, | and ))*[a-z ]+?)(?=,|$)',
                   lambda m: 'mixed with ' + '+'.join(re.split(r', | and ', m[1])), value)
    for p in _phrases(value):                           # rubble: the walls' block mixed with others
        if m := re.fullmatch(r'mixed with (.+)', p):
            extra['mixed'] = tuple(_block(src, n, b) for b in m[1].split('+'))
            continue
        if m := re.fullmatch(r'(?:mixed )?pattern (\d+)', p):
            extra['mix_seed'] = int(m[1])
            continue
        if re.fullmatch(r'(?:the )?(?:top )?band (?:over|round|across) the corners', p):
            extra['crown_corners'] = True
            continue
        if re.fullmatch(r'(?:own(?:ing)? the shared wall|the shared wall (?:its|their) own)', p):
            extra['own_shared'] = True
            continue
        if re.fullmatch(r'(?:the )?band below (?:the |each )?set-?backs?', p):
            extra['band_below'] = True
            continue
        rest.append(p)
    value, rest, mixed, seed = ', '.join(rest), [], extra.pop('mixed', ()), extra.pop('mix_seed', None)
    over_corners, own_shared = extra.pop('crown_corners', False), extra.pop('own_shared', False)
    band_below = extra.pop('band_below', False)
    if seed is not None and not mixed:
        _err(src, n, "a pattern picks how the mixed blocks fall: write it like 'walls: cobblestone, mixed with "
                     "stone and andesite, pattern 93'")
    for p in _phrases(value):                           # an open wall's braces and tie beams
        if m := re.fullmatch(r'braced(?: with (.+))?|(?:with )?(?:(.+?) )?braces', p):
            extra['braces'] = _block(src, n, m[1] or m[2]) if (m[1] or m[2]) else 'yes'
        elif re.fullmatch(r'(?:with )?tie ?beams?(?: over the posts)?', p):
            extra['ties'] = True
        elif m := re.fullmatch(r'boarded (?:above|upstairs)(?: with (.+))?', p):   # the upper storeys' open walls boarded
            extra['boarded'] = _block(src, n, m[1]) if m[1] else 'yes'
        else:
            rest.append(p)
    value = ', '.join(rest)
    if extra and not opened:
        _err(src, n, "braces, tie beams and boards above go with open walls, on their posts: write it like "
                     "'walls: open, dark oak log beam, spruce log posts every 4, braced with spruce, tie beams'")
    if mixed:
        extra['mixed'] = mixed
        extra['mix_seed'] = seed or 0
    if over_corners:
        extra['crown_corners'] = True
    if own_shared:
        extra['own_shared'] = True
    if band_below:
        extra['band_below'] = True
    if not opened:                                      # 'stripped spruce log plate': a wall plate, the band at the top
        value = ', '.join(re.sub(r'^(?:an? |the )?(?:wall )?(?:(.+?) (?:wall )?plates?|plates? of (.+?))$',
                                 lambda m: f'{m[1] or m[2]} band at the top', p) for p in _phrases(value))
    parts = _phrases(value)
    beamless = [p for p in parts if re.fullmatch(r'(?:with )?no (?:beams?|plates?)|without (?:a )?(?:beams?|plates?)', p)]
    if beamless and not opened:
        _err(src, n, f"'{beamless[0]}': the beam runs along the top of an open wall: write it like "
                     f"'walls: open, no beam'")
    value = ', '.join(p for p in parts if p not in beamless)
    beam = None
    for p in _phrases(value):                           # 'dark oak log beam': the beam of its own block
        if m := re.fullmatch(r'(?:an? |the )?(?:(.+?) (?:beams?|plates?)|(?:beams?|plates?) of (.+?))', p):
            if not opened:
                _err(src, n, f"'{p}': the beam runs along the top of an open wall: write it like "
                             f"'walls: open, dark oak log beam'")
            if beamless:
                _err(src, n, f"'{p}': the line says 'no beam' too: keep one")
            beam = _block(src, n, m[1] or m[2])
    value = ', '.join(p for p in _phrases(value) if not re.fullmatch(r'(?:an? |the )?(?:.+? (?:beams?|plates?)|(?:beams?|plates?) of .+)', p))
    weathered, value = _flag(src, n, value, WEATHERED)
    _no_stray_not(src, n, value, ['weathered'])
    post = r'(?:posts?|battens?|studs?)'
    marks = {'posts': rf'(?:an? )?(?:(.+?) {post}|{post} of (.+?))( upstairs)? every (\d+)(?: blocks?)?( upstairs)?'
                      rf'(?: (?:in|at|on|along) (?:the )?(?:open )?([a-z+]+?)(?: walls?| sides?)?)?',
             'band': r'(?:an? )?(?:(.+?) band|band of (.+?))(?: (\d+)(?: blocks?| rows?)? (?:high|tall))? (at the top of|at|under|below) '
                     r'(?:the (?:upper|upstairs|first) floor|(every|each) floor( between (?:the )?storeys)?)',
             'setback band': r'(?:an? )?(.+?) bands? (?:at|on|round) (?:every|each) set-?backs?(,? (?:with|on) (?:an? |its )?plinth)?',
             'crown': r'(?:an? )?(?:(.+?) band|band of (.+?))(?: (\d+)(?: blocks?| rows?)? (?:high|tall))? at the '
                      r'(?:top|head|eaves)(?: of the walls)?(?:,? on (?:an? )?(?:(.+?) )?(corbels?)(?: course)?)?',
             'corbels': r'on (?:an? )?(?:(.+?) )?corbels?(?: course)?',
             'buttresses': r'(?:with )?(?:(.+?) )?buttress(?:es|ed)?(?: every (\d+)(?: blocks?)?)?',
             'batter': BATTER,
             'thick': r'(\d+)(?: blocks?)? thick',
             'panels': PANELS,
             'foot': r'no (foot|base course)|(.+?)(?: (\d+)(?: blocks?| rows?)? (?:high|tall))? at the (?:foot|bottom|base)'
                     r'(?: (\d+)(?: blocks?| rows?)? (?:high|tall))?',
             'upstairs': r'upstairs (.+)|(.+) upstairs', 'walls': r'(.+)'}
    got = {}
    for p in _phrases(value):
        start = re.search(r',? (?:counted |measured )?from the (left|right|front|back)(?: corners?)?\b', p)
        if start:                                       # 'posts every 3 from the right': counted from there
            if not re.search(rf'\b{post}\b', p) or start[1] in ('left', 'front'):
                _err(src, n, f"'{p}': posts are counted from the left or front corner; 'from the right' (or "
                             f"'from the back') counts them from the other, like 'oak log posts every 3 from the right'")
            p = p[:start.start()] + p[start.end():]
        if re.search(r'\b(set back|setback|recessed|panels?)\b', p) and not re.fullmatch(PANELS, p):
            _err(src, n, f"'{p}': Mason stands the corners out of the walls rather than setting the walls "
                         f"back: write 'corners: stone bricks, standing out'")
        if re.fullmatch(r'(?:with |on )(?:an? |its )?plinth(?: row)?', p):   # the set-back band's last block on the walk
            got['plinth'] = True
            continue
        kind, m = next((k, m) for k, pat in marks.items() if (m := re.fullmatch(pat, p)))
        if kind != 'posts' and re.search(r'\b(posts?|battens?|studs?|timber[ -]fram(e|ed|ing)|half[ -]timber(ed)?)\b', p):
            _err(src, n, f"'{p}': say the posts' block and how far apart, like 'walls: calcite, dark oak posts "
                         f"every 3' (or 'every 3 upstairs')")
        if kind == 'setback band':                       # 'polished diorite then deepslate brick band at every set-back'
            if 'band' in got:
                _err(src, n, f"'{p}' is extra: a house has one band so far")
            blocks = [_block(src, n, b.strip()) for b in re.split(r' then ', re.sub(r'\bbrick\b(?= |$)', 'bricks', m[1]))]
            got['band'] = (blocks[0], 'setback', True, len(blocks))
            got['band more'] = (tuple(blocks[1:]), bool(m[2]))
            continue

            continue
        if kind not in ('band', 'posts', 'crown') and re.search(r'\b(band|girt|string course|belt course|stripe)\b', p):
            _err(src, n, f"'{p}': say the band's block and where it runs, like 'walls: stone bricks, "
                         f"polished diorite band at the upper floor' (or 'under the upper floor')")
        if kind == 'posts':
            if 'posts' in got or not int(m[4]) > 1:
                _err(src, n, f"'{p}': " + ("say the posts once, like 'walls: calcite, dark oak posts every 3'"
                                           if 'posts' in got else "posts stand at least 2 apart, with wall between"))
            at = [SIDES.get(w) for w in (m[6] or '').split('+') if w]
            if None in at:
                _err(src, n, f"'{p}': say which walls the posts stand in, like 'oak log posts every 3 "
                             f"in the open front' (or 'at the front and back'), or leave the place out for every wall")
            got['posts'] = (_block(src, n, m[1] or m[2]), int(m[4]), bool(m[3] or m[5]),
                            tuple(w for w in OUT if any(w in ws for ws in at)), start[1] if start else '')
            continue
        if kind == 'buttresses':                        # 'buttresses every 8', stepped, along the walls
            if 'buttresses' in got or not m[2] or int(m[2]) < 2:
                _err(src, n, f"'{p}': " + ("say the buttresses once" if 'buttresses' in got else
                                           "say how far apart, at least 2, like 'walls: stone bricks, buttresses every 8'"))
            got['buttresses'] = (_block(src, n, m[1]) if m[1] else '', int(m[2]))
            continue
        if kind == 'batter':                            # 'battered', 'battered 3 high': a sloped foot a block out
            if 'batter' in got:
                _err(src, n, f"'{p}' is extra: say the batter once, like 'walls: stone bricks, battered'")
            got['batter'] = battered_rows(src, n, p, m)
            continue
        if kind in ('crown', 'corbels'):              # the band at the top of the walls, on its corbels
            if kind in got:
                _err(src, n, f"'{p}' is extra: the walls have one band at the top, on one course of corbels")
            if kind == 'crown' and not int(m[3] or 1):
                _err(src, n, f"'{p}': a band is at least 1 high, like 'polished diorite band 2 high at the top'")
            if kind == 'crown':
                got['crown'] = (_block(src, n, m[1] or m[2]), int(m[3] or 1),
                                m[5] and (_block(src, n, m[4]) if m[4] else True))
            else:
                got['corbels'] = _block(src, n, m[1]) if m[1] else True
            continue
        if kind == 'band':
            if 'band' in got:
                _err(src, n, f"'{p}' is extra: a house has one band so far")
            if m[3] and not int(m[3]):
                _err(src, n, f"'{p}': a band is at least 1 high, like 'deepslate brick band 1 high at every floor'")
            got['band'] = (_block(src, n, m[1] or m[2]), {'at': 'at', 'at the top of': 'top'}.get(m[4], 'under'),
                           'between' if m[6] else bool(m[5]), int(m[3] or 0))
            continue
        if kind == 'panels':                            # 'panels recessed 1 between pilasters 3 wide'
            if 'panels' in got:
                _err(src, n, f"'{p}' is extra: say the panels once")
            if not m[3]:
                _err(src, n, f"'{p}': say how wide the pilasters at the corners are, like 'panels recessed 1 "
                             f"between pilasters 3 wide', or stand the corners out of the walls instead: write "
                             f"'corners: stone bricks, standing out'")
            deep, wide = int(m[1] or m[2] or 1), int(m[3])
            if not deep or not wide:
                _err(src, n, f"'{p}': a panel is recessed at least 1, between pilasters at least 1 wide")
            got['panels'] = (deep, wide)
            continue
        if kind == 'thick':                             # '3 thick': the walls this many blocks thick, inward
            if 'thick' in got or not int(m[1]):
                _err(src, n, f"'{p}': " + ("say once how thick the walls are" if 'thick' in got else
                                           "walls are at least 1 thick, like 'walls: stone bricks, 3 thick'"))
            got['thick'] = int(m[1])
            continue
        if kind in got:
            _err(src, n, f"'{p}' is extra: write it like "
                         f"'walls: stone bricks, cobblestone at the foot, spruce upstairs'")
        if kind == 'foot' and (m[3] or m[4]):           # 'cobblestone 2 high at the foot': a base course of rows
            if m[3] and m[4]:
                _err(src, n, f"'{p}': say how high the foot is once")
            if not 1 <= int(m[3] or m[4]) <= 4:
                _err(src, n, f"'{p}': a foot is 1 to 4 rows high, like 'cobblestone 2 high at the foot'")
            got['foot rows'] = int(m[3] or m[4])
        got[kind] = '' if p.startswith('no ') else m[1] or m[2]
    if got.get('plinth') and 'band more' not in got:
        _err(src, n, "a plinth goes with a band at every set-back, like 'walls: stone bricks, polished diorite then "
                     "deepslate brick band at every set-back, with a plinth'")
    foot = '' if got.get('foot') == '' else _block(src, n, got.get('foot'))   # 'no foot': '', over a theme's
    crown = got.get('crown')
    if 'corbels' in got and not crown:
        _err(src, n, "the corbels carry a band at the top of the walls: write it like 'walls: stone bricks, "
                     "polished diorite band 2 high at the top, on deepslate brick corbels'")
    if crown and 'corbels' in got:
        if crown[2]:
            _err(src, n, "the corbels are said twice: keep one")
        crown = crown[:2] + (got['corbels'],)
    return (_block(src, n, got.get('walls')), foot, _block(src, n, got.get('upstairs')), weathered, got.get('band'),
            got.get('posts'), opened, not beamless, beam, crown, got.get('buttresses'), got.get('batter'),
            got.get('thick'), got.get('panels'), got.get('foot rows'),
            got.get('band more') and (got['band more'][0], got['band more'][1] or bool(got.get('plinth'))), extra)


def battered_rows(src, n, p, m):
    """'battered 3 high' (matched by BATTER) -> its rows, the stair on top among them."""
    rows = int(m[1] or m[2] or BATTER_ROWS)
    if rows < 1:
        _err(src, n, f"'{p}': a batter is at least 1 high, its stair alone, like 'battered 1 high'")
    return rows


QUOINS = r'(?:long-short|long-and-short)(?: quoins?)?|quoins?|quoined'   # stones at the corners, long and short
ALTERNATE = r'(?:(?:quoins? )?(?:on )?every other (?:(\d+) )?(?:rows?|courses?)|(?:in )?alternate (?:rows|courses))'
ABOVE_FOOT = r'(?:counted |courses )?(?:from|above) the (?:foot|base course)'   # quoins counted from the row over the foot   # the corner block a row in two
QUOIN_ROWS = 2            # rows in a course of long and short quoins when the line gives none


def read_corners(src, n, value):
    """'stone bricks, dark oak logs upstairs, standing out' (each may be
    left out) -> (the posts' block, the posts' block above the ground
    storey, each None when not said; whether they stand out as 2 x 2
    pilasters; the pier's block; quoins: None, or ('long and short', rows
    in a course) or ('every other row', 1), the block then set in the
    walls' corners in place of a post)."""
    value = re.sub(r'\blong and short\b', 'long-short', value)   # one part, not two
    out, value = _flag(src, n, value, STANDING_OUT)
    over_bands, value = _flag(src, n, value, ('over the bands', 'through the bands', 'in the bands too'))
    _no_stray_not(src, n, value, ['standing out'])
    parts, got, quoins, rows, above, skip = [], {}, None, None, False, ()
    for p in _phrases(value):
        if re.fullmatch(ABOVE_FOOT, p):
            above = True
            continue
        if m := re.fullmatch(r'(?:but )?none (?:at|in) the ((?:front|back) (?:left|right))(?: corner)?', p):
            skip += (m[1],)
            continue
        if re.fullmatch(r'(?:but )?none (?:on|in|at) the set-?back tiers?', p):   # the tiers stepped in: plain corners
            skip += (SETBACK_TIERS,)
            continue
        if m := re.fullmatch(rf'(?:(.+?) )?(?:{QUOINS})(?: (\d+)(?: blocks?| rows?)? (?:high|tall))?', p):
            if quoins == 'long and short':
                _err(src, n, f"'{p}': say the quoins once, like 'corners: polished diorite, quoins 3 high'")
            quoins = quoins or 'long and short'
            rows = int(m[2]) if m[2] else rows
            block = re.sub(r'(^| )long-short$', '', m[1] or '')   # 'long and short quoins'
            if block:
                parts.append(block)
            continue
        if m := re.fullmatch(rf'(?:(.+?) )?{ALTERNATE}', p):
            if quoins == 'every other row':
                _err(src, n, f"'{p}' is said twice")
            quoins = 'every other row'
            rows = int(m[2]) if m[2] else rows                # 'every other 2 rows': 2 on, 2 off
            block = re.sub(r'(^| )quoins?$', '', m[1] or '')   # 'quoins every other row'
            if block:
                parts.append(block)
            continue
        if m := re.fullmatch(r'(\d+)(?: blocks?| rows?)? (?:high|tall)', p):
            if rows is not None:
                _err(src, n, f"'{p}': say once how high each course of quoins is, like 'quoins 3 high'")
            rows = int(m[1])
            continue
        m = re.fullmatch(r'(.+?) on (?:an? )?(?:piers? of |plinths? of )?(.+?)(?: piers?| plinths?| pier blocks?)?', p)
        if m and not re.search(r'\b(stor(e?y|ies|eys)|floors?|ground|top|upstairs)\b', m[2]):   # 'spruce logs on stone bricks'
            if 'pier' in got or m[1].endswith('upstairs'):
                _err(src, n, f"'{p}': the posts stand on one pier each, at the ground, like "
                             f"'corners: spruce logs on stone bricks'")
            got['pier'], p = m[2], m[1]
        if m := re.fullmatch(r'(\d+)(\s+blocks?)?\s+(wide|thick|square)', p):
            if m[1] != '2' or not out:
                _err(src, n, f"'{p}': a corner post is one block, or 2 x 2 when it stands out of the walls: "
                             f"write it like 'corners: stone bricks, standing out'")
        elif re.search(r'\b(only|downstairs|below|ground (storey|story|floor))\b', p):
            _err(src, n, f"'{p}': the block with no mark is the ground storey's posts, so say both, like "
                         f"'corners: stone bricks, oak logs upstairs'")
        elif re.search(r'\b(upper|second|first|top) (storey|story|floor)|\babove\b', p):
            _err(src, n, f"'{p}': the posts of the storeys above the ground one are marked 'upstairs', like "
                         f"'corners: stone bricks, oak logs upstairs'")
        elif m := re.fullmatch(r'upstairs (.+)|(.+) upstairs', p):
            if 'upstairs' in got:
                _err(src, n, f"'{p}' is extra: write it like 'corners: stone bricks, dark oak logs upstairs'")
            got['upstairs'] = m[1] or m[2]
        else:
            parts.append(p)
    if got.get('pier') and out:
        _err(src, n, "corners standing out are pilasters from the ground: leave out the pier or 'standing out'")
    if rows is not None and quoins is None:
        _err(src, n, "a height is for a course of quoins: write it like 'corners: polished diorite, quoins 3 high'")
    if above and not quoins:
        _err(src, n, "'from the foot' counts the quoins' courses: write it like 'corners: polished diorite, "
                     "quoins 3 high, from the foot'")
    if quoins and (out or got.get('pier') or got.get('upstairs')):
        _err(src, n, "quoins are stones set in the walls' corners: leave out "
                     f"{'standing out' if out else 'the pier' if got.get('pier') else 'the block upstairs'}")
    if rows is not None and not rows:
        _err(src, n, "a course of quoins is a row high at least")
    if skip and not quoins:
        _err(src, n, "'none at the back right' leaves the quoins out of a corner: write it like 'corners: polished "
                     "andesite, quoins, none at the back right'")
    if over_bands and not quoins:
        _err(src, n, "'over the bands' sets the quoins in the bands' rows too: write it like 'corners: polished "
                     "andesite, every other row, over the bands'")
    q = (quoins, (rows or 1) if quoins == 'every other row' else rows or QUOIN_ROWS, above, skip,
         bool(over_bands)) if quoins else None
    return (_block(src, n, ', '.join(parts) or None), _block(src, n, got.get('upstairs')), bool(out),
            _block(src, n, got.get('pier')), q)


UNDER_ROOF = r'(?:(.+?) )?(?:under|below|beneath) the roof'   # a floor over the top storey


CEILING = ('ceiling at the plate', 'a ceiling at the plate', 'ceiled at the plate', 'with a ceiling')


def build_footing(w, box):
    """`cobblestone under the walls`: the ground floor's row under the walls
    of that block, where it is the floor (or open); what stands there, as a
    fire's hay bale, stays. `grass block under the walls` in the ground's
    row is the site's own ground left there: the site's (world.site_ground)."""
    from ..world import site_ground
    from contextlib import nullcontext
    from .site import EARTH, GROUND
    ground = box.base == 0 and box.footing in (GROUND, EARTH)
    for x, z, _ in rim(box.storey_box(0)):
        got = w.get(x, box.base - 1, z)
        if got is None or got.name == box.floor:
            with site_ground() if ground else nullcontext():
                w.put(x, box.base - 1, z, box.footing)


def line_floor(w, box, more=()):
    """`polished diorite lines every 4`: the ground floor's cells (its own
    block's, inside the walls, on a patio in front, and `more`: (x, z) of a
    tower's inside corner) where the count across plus the count back from
    the site's front-left corner is a whole number of times 4, of that
    block: diagonal lines; `the other way`: the count across less the count
    back. Not under a tower's doorway."""
    block, every, other = (box.floor_lines + (False,))[:3]
    y = box.base - 1
    for (x, yy, z), got in list(w.items()):
        if yy == y and got.name == box.floor and ((x - z) if other else (x + z)) % every == 0 \
                and (x, z) not in box.unlined:          # a tower's doorway: its sill the plain floor
            w.put(x, y, z, block)


def build_slats(w, box):
    """Slatted floors between storeys: inside the walls, the rows front to
    back in turn a wood's trapdoors and its slabs, both in their top half,
    the first row trapdoors; holes (a stair's) stay open."""
    trap, slab = box.upper_floor.replace('_planks', '_trapdoor'), box.upper_floor.replace('_planks', '_slab')
    for s in range(1, box.storeys):
        y, b = box.storey_base(s) - 1, box.storey_box(s - 1)
        for x in range(b.x0 + 1, b.x1):
            for z in range(b.z0 + 1, b.z1):
                got = w.get(x, y, z)
                if got is not None and got.name == box.upper_floor:
                    w.put(x, y, z, trap if (z - b.z0 - 1) % 2 == 0 else slab, half='top')


def build_ceiling(w, box):
    """`ceiling at the plate`: the top storey's top row inside its walls of the
    floors' block between storeys, under the roof, over any partition;
    `ceiling over the walls`: the row over the walls' top, under the roof."""
    s = box.storeys - 1
    b = box.storey_box(s)
    y = box.storey_base(s) + box.height_of(s) - (0 if box.ceiling == 'over' else 1)
    t = box.wall_thick
    for x in range(b.x0 + t, b.x1 - t + 1):
        for z in range(b.z0 + t, b.z1 - t + 1):
            if box.ceiling != 'over' or w.get(x, y, z) is None:
                w.put(x, y, z, box.upper_floor)
    return y


def read_floor(src, n, value):
    """'smooth stone, spruce upstairs, 2 thick, stone bricks under the roof'
    (each may be left out) -> (the floors' block, the block of the floors
    between storeys, each None when not said; how many rows thick the floors
    above the ground are, 1 if not said; the floor under the roof: its block,
    '' for the floors' own, None for none). A number alone is most likely
    meant as storeys."""
    if re.fullmatch(r'\d+', value):
        _err(src, n, f"'floor:' is what the floors are made of; for how many storeys, "
                     f"write 'storeys: {value}'")
    got, thick, lid, inside, ceiling = {}, None, None, False, False
    slatted = False
    for p in _phrases(value):
        if p in ('slatted', 'slatted upstairs', 'of slats', 'in slats'):
            slatted = True
            continue
        if p in ('inside the walls', 'the walls on the ground', 'between the walls'):
            inside = True
            continue
        if p in CEILING:
            ceiling = True
            continue
        if m := re.fullmatch(r'(.+?) under the walls', p):
            got['footing'] = m[1]
            continue
        if m := re.fullmatch(r'(?:with )?(.+?) lines every (\d+)( the other way)?|lines of (.+?) every (\d+)( the other way)?', p):
            m = (None, m[1] or m[4], m[2] or m[5], bool(m[3] or m[6]))   # diagonal lines across the ground floor
            if int(m[2]) < 2:
                _err(src, n, f"'{p}': lines every 2 blocks or more, like 'polished diorite lines every 4'")
            got['lines'] = (m[1], int(m[2]), m[3])
            continue
        if p in ('ceiling over the walls', 'ceiling on the walls', 'ceiling under the roof'):
            ceiling = 'over'
            continue
        if m := re.fullmatch(r'(.+?) on the terraces|terraces (?:of|paved with) (.+)', p):
            got['terraces'] = m[1] or m[2]                # the terraces of storeys set back paved with it
            continue
        if m := re.fullmatch(r'(\d+)(?: blocks?| rows?)? thick', p):
            if thick or not int(m[1]):
                _err(src, n, f"'{p}': say once how thick the floors are, like 'floor: stone bricks, 2 thick'")
            thick = int(m[1])
            continue
        if m := re.fullmatch(UNDER_ROOF, p):
            if lid is not None:
                _err(src, n, f"'{p}' is extra: there is one floor under the roof")
            lid = m[1] or ''
            continue
        m = re.fullmatch(r'upstairs (.+)|(.+) upstairs', p)
        kind = 'upstairs' if m else 'floor'
        if kind in got:
            _err(src, n, f"'{p}' is extra: write it like 'floor: smooth stone, spruce upstairs'")
        got[kind] = (m[1] or m[2]) if m else p
    return (_block(src, n, got.get('floor')), _block(src, n, got.get('upstairs')), thick or 1,
            lid and _block(src, n, lid), inside, ceiling, slatted, _block(src, n, got.get('footing')) or '',
            (_block(src, n, got['lines'][0]),) + got['lines'][1:] if 'lines' in got else (),
            _block(src, n, got.get('terraces')) or '')


# ------------------------------------------------------------------ laying out
def dress_box(box, got, theme, fail):
    """Give the box its walls', floors' and corners' blocks and whether they
    are weathered: each the file's, else the theme's. Walls upstairs written
    in the file need an upstairs, and walls the file calls weathered a block
    with cracked or mossy kinds (the theme's weathering takes where it can)."""
    said = got.get('walls', (None,) * 6 + ((), True, None, None, None, None))
    box.walls, box.foot, box.upstairs = (t or '' if s is None else s for s, t in zip(said, theme['walls']))
    box.weathered = bool(theme.get('weathered')) if said[3] is None else said[3]
    floor, themed = got.get('floor', (None, None, 1, None)), theme.get('floor', (None, None))
    box.floor = floor[0] or themed[0] or box.walls      # part by part, as the walls
    box.upper_floor = floor[1] or themed[1] or floor[0] or themed[0] or UPPER_FLOOR_BLOCK
    box.thick, box.lid = floor[2], floor[3] if floor[3] is None else floor[3] or box.upper_floor
    box.floor_inside = len(floor) > 4 and floor[4]
    box.ceiling = len(floor) > 5 and floor[5]
    box.slatted = len(floor) > 6 and floor[6]
    box.footing = floor[7] if len(floor) > 7 else ''
    box.floor_lines = floor[8] if len(floor) > 8 else ()
    box.terrace_floor = floor[9] if len(floor) > 9 else ''
    if box.terrace_floor and not box.setback:
        fail('floor', "terraces are the floors round storeys set back: add a set-back, like 'storeys: 3, set back 2'")
    if box.slatted and (box.storeys < 2 or not (box.upper_floor.endswith('_planks') and
                                               box.upper_floor.replace('_planks', '_trapdoor') in PALETTE)):
        fail('floor', "slatted floors are the floors between storeys, of a wood's trapdoors and slabs: write it "
                      "like 'floor: smooth stone, spruce upstairs, slatted' with 'storeys: 2'")
    if box.ceiling and box.lid:
        fail('floor', "the floor under the roof is the top storey's ceiling already: keep one")
    box.lid = box.lid or ''
    if box.thick > 1 and box.storeys < 2 and not box.lid:
        fail('floor', f"there is no floor above the ground one to make {box.thick} thick: add 'storeys: 2', "
                      f"or a floor under the roof, like 'floor: stone bricks, {box.thick} thick, under the roof'")
    if box.lid and box.upper:
        fail('floor', "a half storey is the room under the roof: leave out the floor under the roof, or "
                      "the half storey")
    corners, box.upper_corners, box.corners_out, box.pier, q = got.get('corners', (None, None, False, None, None))
    box.pier = box.pier or ''
    box.corners = corners or theme.get('corners') or box.walls
    if q:                                               # stones in the walls' corners, not posts
        if box.corners in (box.walls, box.upstairs):
            fail('corners', "the quoins are the walls' block: name another, like 'corners: polished diorite, quoins'")
        box.quoins, (box.quoin_way, box.quoin_rows, above, box.quoin_skip, box.quoin_over_bands), box.corners = \
            box.corners, q, box.walls
        box.quoin_above = above
    box.upper_corners = box.upper_corners or ''
    box.band, box.band_at, box.band_every, box.band_high = said[4] or ('', '', False, 0)
    box.posts, box.posts_every, box.posts_up, box.posts_at, box.posts_from = said[5] or ('', 0, False, (), '')
    box.open, box.beam, box.beam_block = said[6], said[7], said[8] or ''
    extra = said[16] if len(said) > 16 and said[16] else {}
    box.braces, box.ties = extra.get('braces', ''), extra.get('ties', False)
    box.mixed, box.mix_seed = extra.get('mixed', ()), extra.get('mix_seed', 0)
    box.crown_corners, box.own_shared = extra.get('crown_corners', False), extra.get('own_shared', False)
    if box.crown_corners and not said[9]:
        fail('walls', "'band over the corners' carries the band at the top over the corner posts: say the band, "
                      "like 'walls: ..., deepslate bricks band at the top, band over the corners'")
    box.boarded = extra.get('boarded', '')
    box.band_below = extra.get('band_below', False)
    if box.band_below and not (said[4] and said[4][1] == 'at' and box.setback):
        fail('walls', "'band below the set-backs' rings the tier under each set-back floor with the band at every "
                      "floor: say the band, like 'deepslate brick band 1 high at every floor', and set storeys back")
    if (box.braces or box.ties) and not box.beam:
        fail('walls', "braces and tie beams stand under and on the beam: leave out 'no beam'")
    box.crown, box.crown_high, box.corbels = said[9] or ('', 0, '')
    box.corbels = box.walls if box.corbels is True else box.corbels or ''
    box.buttresses, box.buttress_every = said[10] or ('', 0)
    box.buttresses = box.buttresses or (box.walls if box.buttress_every else '')
    box.batter = said[11] or 0
    box.wall_thick = (said[12] if len(said) > 12 else None) or 1
    box.panels, box.pilasters = (said[13] if len(said) > 13 else None) or (0, 0)
    box.foot_rows = (said[14] if len(said) > 14 else None) or 1
    box.band_more, box.band_plinth = (said[15] if len(said) > 15 else None) or ((), False)
    if box.band_at == 'setback' and not box.setback and not box.setback_sides:
        fail('walls', "there is no set-back for the band: add one, like 'storeys: 4, set back 2 every 2 storeys'")
    if box.foot_rows > 1 and not box.foot:
        fail('walls', "there is no foot to make taller: name its block, like 'walls: stone bricks, cobblestone 2 high "
                      "at the foot'")
    if box.foot_rows > 1 and box.open:
        fail('walls', "open walls stand on their posts: leave out how high the foot is")
    if box.foot_rows >= box.height_of(0):
        fail('walls', f"a foot {box.foot_rows} high fills the ground storey's walls: make it lower")
    if len(box.open) == 4:                              # open all round: no foot, on the ground
        box.foot = '' if said[1] is None else box.foot
        box.floor = '' if floor[0] is None else box.floor
    if box.posts_up and box.storeys < 2:
        fail('walls', "there is no upstairs for the posts: add 'storeys: 2', or leave out 'upstairs'")
    for word, up in (('walls', said[2] or said[4] and not said[4][2]), ('floor', floor[1]), ('corners', box.upper_corners)):
        if up and box.storeys < 2:
            fail(word, "there is no upstairs: add 'storeys: 2'" if not said[4] or said[2] or said[4][2] else
                 "there is no upper floor for the band: add 'storeys: 2'")
    if box.band_every and box.storeys < 2 and not box.lid:
        fail('walls', "there is no floor for the band: add 'storeys: 2', or a floor under the roof")
    if box.band_at in ('at', 'top') and box.upstairs:
        fail('walls', "at the upper floor the walls are the beam under the walls upstairs: put the band "
                      "'under the upper floor'")
    blocks = (box.walls, box.foot, box.upstairs)
    if said[3] and not any(any(_aged(b)) for b in blocks if b):
        can = [k for k in PALETTE if any(_aged(k))]
        fail('walls', f"{' and '.join(b for b in blocks if b).replace('_', ' ')} can't weather: "
                      f"only {', '.join(can).replace('_', ' ')} have cracked or mossy kinds")


def check_corners_out(site, box, wing, fail):
    """Corners standing out need a block of the site round the box, and
    a box with no wing or jetty (so far)."""
    if not box.corners_out:
        return
    if box.upper_corners:
        fail('corners', "corners standing out are one post from the ground to the eaves: leave out "
                        "'standing out' or the block upstairs")
    if wing or box.jetty:
        fail('corners', f"corners can't stand out on a house with a {'wing' if wing else 'jetty'} so far: "
                        f"leave out 'standing out' or the {'wing' if wing else 'jetty'}")
    if box.x0 < 1 or box.z0 < 1 or box.x1 + 1 >= site.width or box.z1 + 1 >= site.depth:
        fail('corners', 'there is no room on the site for the corners standing out: move the box with at:')


# ------------------------------------------------------------------ building
def post_cells(box, b):
    """Where the posts stand in box b's walls -> {wall: [(x, z)]}: one every
    so many blocks from its left or front corner (or the right or back one),
    between the corners, in the walls the line names (or every wall)."""
    at = box.posts_at or OUT
    sx = (lambda x: b.x1 - x) if box.posts_from == 'right' else (lambda x: x - b.x0)   # counted from
    sz = (lambda z: b.z1 - z) if box.posts_from == 'back' else (lambda z: z - b.z0)
    cells = {side: [(x, z) for x in range(b.x0 + 1, b.x1) if sx(x) % box.posts_every == 0]
             for z, side in ((b.z0, 'front'), (b.z1, 'back')) if side in at}
    cells.update({side: [(x, z) for z in range(b.z0 + 1, b.z1) if sz(z) % box.posts_every == 0]
                  for x, side in ((b.x0, 'left'), (b.x1, 'right')) if side in at})
    return cells


def build_posts(w, box, wing):
    """The posts: in each outside wall (the wing's too), up the walls' full
    height (upstairs only: from the floor above the ground storey). They
    take the place of the walls' blocks only (not the foot, a window, a
    door or a beam); in an open wall see open_walls."""
    walls = (box.walls, box.upstairs) if not box.posts_up else (box.upstairs or box.walls,)
    first = 1 if box.posts_up else 0
    for b, storeys in [(box.storey_box(i), [i]) for i in range(first, box.storeys)] + \
            ([(wing.box, range(first, wing.box.storeys))] if wing else []):
        for i in storeys:
            ys = range(box.storey_base(i), box.storey_base(i) + box.height_of(i))
            for x, z in [c for cs in post_cells(box, b).values() for c in cs]:
                for y in ys:
                    blk = w.get(x, y, z)
                    if blk and blk.name in walls:
                        w.put(x, y, z, box.posts)


def check_open(box, door, got, fail):
    """An open wall has no door, and nothing else so far that a wall carries."""
    if not box.open:
        return
    shut = [p for p in (door.places + door.up if door else []) if p in box.open]
    if shut:
        fail('door', f"the {shut[0]} wall is open: it needs no door. Leave '{shut[0]}' out, or close the wall")
    for word, what in (('wing', 'a wing'), ('jetty', 'a jetty'), ('balcony', 'a balcony'), ('tower', 'a tower'),
                       ('chimney', 'a chimney'), ('cellar', 'a cellar'), ('dormers', 'dormers'), ('trim', 'trim')):
        if word in got:
            fail('walls', f"an open building can't have {what} so far: leave out one or the other")
    if box.corners_out or box.band or box.upstairs or box.crown:
        fail('walls', "an open wall is posts and a beam: leave out the band, the walls upstairs or the "
                      "corners standing out")
    if len(box.open) == 4 and box.foot and 'walls' in got and got['walls'][1]:
        fail('walls', "an open building has no walls to stand a foot under: leave out 'at the foot'")


def open_walls(w, box):
    """Each open wall: nothing between its corners, but posts along it, and
    in each storey's top row a beam of the corners' block, the plate the
    roof stands on."""
    for i in range(box.storeys):
        b = box.storey_box(i)
        y0, top = box.storey_base(i), box.storey_base(i) + box.height_of(i) - 1
        y0 = min(y0, max(box.base, 0)) if i == 0 else y0   # a sunk box's open wall: from the grass
        runs = {'front': [(x, b.z0, 'x') for x in range(b.x0 + 1, b.x1)],
                'back': [(x, b.z1, 'x') for x in range(b.x0 + 1, b.x1)],
                'left': [(b.x0, z, 'z') for z in range(b.z0 + 1, b.z1)],
                'right': [(b.x1, z, 'z') for z in range(b.z0 + 1, b.z1)]}
        for side in box.open:
            timber = box.posts and side in (box.posts_at or OUT) and not (box.posts_up and not i)
            for x, z, axis in runs[side]:
                for y in range(y0, top):
                    got = w.get(x, y, z)
                    if got and got.name != box.posts:
                        w.remove(x, y, z)
                if box.beam:
                    w.put(x, top, z, box.beam_block or (box.posts if timber else box.corners_of(i)), axis=axis)
                elif (got := w.get(x, top, z)) and got.name != box.posts:   # 'no beam': open to the roof
                    w.remove(x, top, z)
        for x, z in [(x, z) for x in (b.x0, b.x1) for z in (b.z0, b.z1)] if box.beam and box.beam_block else ():
            front = 'front' in box.open and z == b.z0 or 'back' in box.open and z == b.z1
            if front or 'left' in box.open and x == b.x0 or 'right' in box.open and x == b.x1:
                w.put(x, top, z, box.beam_block, axis='x' if front else 'z')   # a beam of its own: over the posts
    if box.posts and not box.posts_up:                  # a post in an open wall: from the ground to the plate
        beams = {box.storey_base(i) + box.height_of(i) - 1 for i in range(box.storeys)}
        b = box.storey_box(0)
        for side, cells in post_cells(box, b).items():
            for x, z in cells if side in box.open else ():
                for y in range(box.base, box.top):
                    if y not in beams:
                        w.put(x, y, z, box.posts)
    if box.braces or box.ties:
        brace_and_tie(w, box)
    if box.boarded:
        board_above(w, box)


def board_above(w, box):
    """`boarded above with spruce planks`: over the ground storey's beam,
    each upper storey's open walls boarded from its floor to its top, the
    block named ('yes': the posts' wood as planks) in every cell between the
    corners but the posts'."""
    wood = box.boarded
    if wood == 'yes':
        base = re.sub(r'^stripped_', '', box.posts or box.corners_of(0)).removesuffix('_log').removesuffix('_wood')
        wood = base + '_planks'
    for i in range(1, box.storeys):
        b = box.storey_box(i)
        posts = post_cells(box, b) if box.posts else {}
        y0 = box.storey_base(i - 1) + box.height_of(i - 1)   # over the beam below: its floor's row too
        top = box.storey_base(i) + box.height_of(i) - 1
        runs = {'front': [(x, b.z0) for x in range(b.x0 + 1, b.x1)], 'back': [(x, b.z1) for x in range(b.x0 + 1, b.x1)],
                'left': [(b.x0, z) for z in range(b.z0 + 1, b.z1)], 'right': [(b.x1, z) for z in range(b.z0 + 1, b.z1)]}
        for side in box.open:
            for x, z in runs[side]:
                if (x, z) not in set(posts.get(side, ())):
                    w.fill(x, y0, z, x, top, z, wood)


def brace_and_tie(w, box):
    """On the top storey's open walls: `braces`, an upside-down stair of that
    wood (the posts' for 'yes') either side of each post and inside each
    corner, in the row under the beam, its back to the post; `ties`, a beam
    of the beam's block across the building over each pair of posts facing
    each other along its long sides, a row over the beam."""
    i = box.storeys - 1
    b, top = box.storey_box(i), box.storey_base(i) + box.height_of(i) - 1
    timber = box.posts or box.corners_of(i)
    posts = post_cells(box, b) if box.posts else {}
    if box.braces:
        wood = (box.posts if box.braces == 'yes' else box.braces)
        wood = re.sub(r'^stripped_', '', wood).removesuffix('_log').removesuffix('_planks').removesuffix('_wood')
        stairs = STAIRS_FOR.get(wood + '_planks', wood + '_stairs')
        along = {'front': ((1, 0), b.z0), 'back': ((1, 0), b.z1), 'left': ((0, 1), b.x0), 'right': ((0, 1), b.x1)}
        for side in box.open:
            (dx, dz), _ = along[side]
            line = [(x, b.z0 if side == 'front' else b.z1) for x in range(b.x0, b.x1 + 1)] if dx else \
                   [(b.x0 if side == 'left' else b.x1, z) for z in range(b.z0, b.z1 + 1)]
            stand = {c for c in line if c in set(posts.get(side, ())) or c in
                     {(b.x0, b.z0), (b.x1, b.z0), (b.x0, b.z1), (b.x1, b.z1)}}
            for x, z in stand:
                for k, facing in ((-1, ('+x' if dx else '+z')), (1, ('-x' if dx else '-z'))):
                    cx, cz = x + k * dx, z + k * dz
                    if (cx, cz) in set(line) and (cx, cz) not in stand and w.get(cx, top - 1, cz) is None:
                        w.put(cx, top - 1, cz, stairs, facing=facing, half='top')
    if box.ties:                                        # across the short way, over each inner pair of posts
        beam = box.beam_block or timber
        if b.width >= b.depth:
            fronts = {x for x, _ in posts.get('front', ())} & {x for x, _ in posts.get('back', ())}
            for x in sorted(fronts):
                if b.x0 < x < b.x1:
                    w.fill(x, top + 1, b.z0 + 1, x, top + 1, b.z1 - 1, beam, axis='z')
        else:
            sides = {z for _, z in posts.get('left', ())} & {z for _, z in posts.get('right', ())}
            for z in sorted(sides):
                if b.z0 < z < b.z1:
                    w.fill(b.x0 + 1, top + 1, z, b.x1 - 1, top + 1, z, beam, axis='x')


def open_gables(w, box, roof):
    """Above an open wall, no wall under the roof: the gable or the shed's
    high side open too, and the posts at its ends carried up to the roof.
    Along a shed's high side, open, the beam goes up under the roof's edge,
    the plate it stands on."""
    b, top = box.storey_box(box.storeys - 1), box.top
    plane = {'front': lambda x, z: z == b.z0, 'back': lambda x, z: z == b.z1,
             'left': lambda x, z: x == b.x0, 'right': lambda x, z: x == b.x1}
    walls = {box.walls, box.upstairs, box.foot} - {''}
    for (x, y, z), blk in list(w.items()):
        if y > top and blk.name in walls and any(plane[s](x, z) for s in box.open):
            w.remove(x, y, z)
    for x in (b.x0, b.x1):                              # each post at an open wall's end, up to the roof
        for z in (b.z0, b.z1):
            if any(plane[s](x, z) for s in box.open):
                y = top + 1
                while w.get(x, y, z) is None and y <= top + max(b.width, b.depth):
                    y += 1
                if w.get(x, y, z) is not None:
                    w.fill(x, top + 1, z, x, y - 1, z, box.corners_of(box.storeys - 1)) if y > top + 1 else None
    if box.beam and roof.style == 'shed' and roof.high in box.open:   # the plate under the high edge
        z = b.z1 if roof.high == 'back' else b.z0
        for x in range(b.x0 + 1, b.x1):
            y = top + 1
            while w.get(x, y, z) is None and y <= top + b.depth:
                y += 1
            if y > top + 1 and w.get(x, y, z) is not None:
                w.put(x, y - 1, z, w.get(x, top, z).name, axis='x')
                post = box.posts and (w.get(x, top - 1, z) or w.get(x, top, z)).name == box.posts
                for yy in range(top, y - 1):            # a post stands on up to it; else open under it
                    w.put(x, yy, z, box.posts) if post else w.remove(x, yy, z)


def build_band(w, box, wing, rings=None):
    """The band: its block round the walls (the wing's too, when it has an
    upper floor), level with the floor between the ground storey and the
    one above (as many rows as the floor is thick, or as `2 high` says) or
    in the row under it; `at every floor`, at each floor between storeys
    and the floor under the roof. It takes the place of the walls' blocks
    only: windows, doors, trim, corner posts of another block stay.
    `rings`: other boxes it runs round at the same rows (towers from the
    ground), each up to its top."""
    at = box.band_at in ('at', 'top')
    floors = band_floors(box)
    if rings is None:
        rings = [(box.storey_box(i if at and not (box.band_below and i < box.storeys) else i - 1), band_rows(box, i))
                 for i in floors]
        rings += [(wing.box, band_rows(box, floors[0]))] if wing and wing.box.storeys > 1 else []
    else:
        rings = [(b, [y for i in floors for y in band_rows(box, i) if y <= b.top]) for b in rings]
    for b, rows in rings:
        for x, y, z, axis in [(x, y, z, axis) for y in rows for x, z, axis in rim(b)]:
            blk = w.get(x, y, z)
            if blk and blk.name in (box.walls, box.foot, box.upstairs, box.posts):
                w.put(x, y, z, box.band, axis=axis)


def setback_floors(box):
    """The floors at each set-back, by the storey above each (the
    storeys' count for the floor under the roof, when there is one)."""
    edge = lambda i: (lambda b: (b.x0, b.x1, b.z0, b.z1))(box.storey_box(i))   # noqa: E731
    return [i for i in range(1, box.storeys) if edge(i) != edge(i - 1)] + ([box.storeys] if box.lid else [])


def build_setback_bands(w, box):
    """Bands at every set-back: round the face of the tier under each
    set-back floor (and the floor under the roof), in the floor's rows,
    its blocks bottom up a row each, the last for any rows more; `with a
    plinth`, the last block again round the tier above in its lowest row.
    After the walls are thickened, so it stays in the face. It takes the
    place of the walls' blocks only."""
    blocks = (box.band,) + tuple(box.band_more)
    walls = {box.walls, box.foot, box.upstairs, box.posts} - {''}
    for i in setback_floors(box):
        floor = box.storey_base(i) - box.thick
        rows = [(box.storey_box(i - 1), floor + k, blocks[min(k, len(blocks) - 1)]) for k in range(box.thick)]
        if box.band_plinth and i < box.storeys:
            rows.append((box.storey_box(i), box.storey_base(i), blocks[-1]))
        for b, y, block in rows:
            for x, z, axis in rim(b):
                blk = w.get(x, y, z)
                if blk and blk.name in walls:
                    w.put(x, y, z, block, axis=axis)


def build_crown(w, box, wing):
    """The band at the top: its block in the walls' top rows (the wing's
    too), in place of the walls' blocks only, as the band; with corbels, a
    ring of upside-down stairs of their block a block out of the walls, in
    the row under it (as the greymantle castle's `parts.course`), where
    nothing else stands."""
    walls = (box.walls, box.foot, box.upstairs, box.posts) + ((box.corners,) if box.crown_corners else ())
    for b in [box.storey_box(box.storeys - 1)] + ([wing.box] if wing else []):
        for y in range(b.top - box.crown_high + 1, b.top + 1):
            for x, z, axis in rim(b):
                if (blk := w.get(x, y, z)) and blk.name in walls:
                    w.put(x, y, z, box.crown, axis=axis)
    if box.corbels:
        b = box.storey_box(box.storeys - 1)
        stairs = STAIRS_FOR.get(box.corbels, box.corbels + '_stairs')
        y = b.top - box.crown_high
        ring = [(x, b.z0 - 1, '+z') for x in range(b.x0 - 1, b.x1 + 2)] + \
               [(x, b.z1 + 1, '-z') for x in range(b.x0 - 1, b.x1 + 2)] + \
               [(b.x0 - 1, z, '+x') for z in range(b.z0, b.z1 + 1)] + [(b.x1 + 1, z, '-x') for z in range(b.z0, b.z1 + 1)]
        if b.shape:                                     # round the plan, a block out
            big = cells(b, 1)
            ring = [(x, z, inward(b, x, z)) for x, z in sorted(big - cells(b)) if (x, z) in plan_ring(big)]
        for x, z, facing in ring:
            if w.get(x, y, z) is None:
                w.put(x, y, z, stairs, facing=facing, half='top') if stairs in PALETTE else w.put(x, y, z, box.corbels)


def band_floors(box):
    """The floors the band runs at, by the storey each is under (the
    storeys' count for the floor under the roof): the upper floor, or at
    every floor all of them."""
    if not box.band_every:
        return [1]
    return list(range(1, box.storeys)) + ([box.storeys] if box.lid and box.band_every != 'between' else [])


def band_rows(box, i=None):
    """The rows of the band at floor i (the upper floor if not said): level
    with that floor (from its lowest row, as many as the floor is thick or
    the band high), or the rows under it. Left out, i is the band's last
    floor."""
    i = band_floors(box)[-1] if i is None else i
    floor = box.storey_base(i) - box.thick
    high = box.band_high or (box.thick if box.band_at == 'at' else 1)
    if box.band_at == 'top':                          # the floor's top rows, under the storey's own
        return range(box.storey_base(i) - min(high, box.thick), box.storey_base(i))
    return range(floor, floor + high) if box.band_at == 'at' else range(floor - high, floor)


def build_pilasters(w, box, skip=''):
    """At each corner a 2 x 2 pilaster of the corners' block: the corner
    post and the three blocks outside it, from the ground (or a sunk box's
    floor) to the top of the walls, its foot row the foot's block. None at
    the `skip` corner ('front left'), where a tower outside stands."""
    y0 = min(box.base, 0)
    yf = max(box.base, 0) if box.foot else None         # the band round the lowest row that shows
    for x, dx in ((box.x0, -1), (box.x1, 1)):
        for z, dz in ((box.z0, -1), (box.z1, 1)):
            if skip == f"{'front' if dz < 0 else 'back'} {'left' if dx < 0 else 'right'}":
                continue
            w.fill(min(x, x + dx), y0, min(z, z + dz), max(x, x + dx), box.top, max(z, z + dz), box.corners)
            if yf is not None:
                w.fill(min(x, x + dx), yf, min(z, z + dz), max(x, x + dx), yf, max(z, z + dz), box.foot)


def inner(b, k):
    """Box b k blocks in on every side: the room inside walls k + 1 thick."""
    return dataclasses.replace(b, x0=b.x0 + k, z0=b.z0 + k, width=b.width - 2 * k, depth=b.depth - 2 * k)


def check_thick(box, got, wing, fail):
    """Walls more than 1 thick: room inside them, and none of what stands
    against their inside face so far."""
    t = box.wall_thick
    if t < 2:
        return
    smallest = min(min(box.storey_box(i).width, box.storey_box(i).depth) for i in range(box.storeys))
    if smallest - 2 * t < 1:
        fail('walls', f"walls {t} thick leave no room inside: make them thinner, or the box bigger")
    for word, why in (('plan', 'a plan'), ('wing', 'a wing'), ('jetty', 'a jetty'), ('stairs', 'stairs')):
        if got.get(word):
            fail('walls', f"walls more than 1 thick go round a square box with no {word} so far: leave out "
                          f"{why} or the thickness")
    if box.open:
        fail('walls', "open walls are posts: leave out the thickness")
    if got.get('chimney') and got['chimney'].inside:
        fail('walls', "walls more than 1 thick and a chimney inside don't go together so far: leave one out")


def thicken(w, box):
    """Walls more than 1 thick: behind each block of the walls (the walls',
    the foot's, a band's, posts', quoins'), its block again in every row
    inward to the thickness, where nothing else stands but a floor's edge;
    behind a window, a door or a passage the opening runs on through.
    Each storey's walls (a tier set back has its own), from the floor under
    it to its top."""
    t = box.wall_thick
    floors = {box.floor, box.upper_floor, box.lid} - {''}   # a floor's edge inside the walls is wall
    walls = {box.walls, box.upstairs, box.foot, box.band, box.corners, box.upper_corners, box.quoins, box.crown,
             box.posts} - {''}
    for i in range(box.storeys):
        b = box.storey_box(i)
        low = box.base if i == 0 else box.storey_base(i) - box.thick
        high = box.storey_base(i) + box.height_of(i) - 1 if i < box.storeys - 1 else box.top
        for k in range(1, t):
            ring = inner(b, k)
            for x in range(ring.x0, ring.x1 + 1):
                for z in range(ring.z0, ring.z1 + 1):
                    if ring.x0 < x < ring.x1 and ring.z0 < z < ring.z1:
                        continue
                    sx = b.x0 if x == ring.x0 else b.x1 if x == ring.x1 else x   # the face block it is behind
                    sz = b.z0 if z == ring.z0 else b.z1 if z == ring.z1 else z
                    if sx != x and sz != z:             # an inner corner: behind the side wall's face, not the post
                        sz = z
                    for y in range(low, high + 1):
                        face = w.get(sx, y, sz)
                        here = w.get(x, y, z)
                        if face and face.name in walls and (here is None or here.name in floors):
                            w.put(x, y, z, face.name, **face.props)


def check_panels(box, got, wing, fail):
    """Panels recessed between the corner pilasters: walls thick enough to
    keep a wall behind them, round a square box with nothing standing
    against its faces."""
    if not box.panels:
        return
    if box.panels >= box.wall_thick:
        fail('walls', f"panels recessed {box.panels} leave no wall behind them: make the walls thicker, like "
                      f"'walls: stone bricks, {box.panels + 2} thick, panels recessed {box.panels} between pilasters "
                      f"{box.pilasters} wide'")
    if box.corners_out:
        fail('walls', "the pilasters are the walls' own corners left proud of the panels: leave out the corners "
                      "'standing out'")
    tower = got.get('tower')
    for word, why in (('jetty', box.jetty), ('buttresses', box.buttresses), ('batter', box.batter),
                      ('tower', tower and (tower.out or tower.outside)), ('passage', got.get('passage'))):
        if why:
            fail('walls', f"recessed panels go between a plain box's corners so far: leave out the {word}")
    for i in range(box.storeys):
        b = box.storey_box(i)
        if min(b.width, b.depth) <= 2 * box.pilasters:
            fail('walls', f"pilasters {box.pilasters} wide at each corner leave no panel on a wall "
                          f"{min(b.width, b.depth)} long: make them narrower")


def panel_tiers(box):
    """Each tier of the walls (storeys with the same walls; set back, each
    tier its own) -> [(its box, lowest panel row, highest)]: from above its
    lowest row (on the ground, above the foot) to its top storey's last row
    of wall, under the floor over it; through the floors between."""
    out, i = [], 0
    while i < box.storeys:
        b, j = box.storey_box(i), i
        key = (b.x0, b.x1, b.z0, b.z1)
        while j + 1 < box.storeys and (lambda c: (c.x0, c.x1, c.z0, c.z1))(box.storey_box(j + 1)) == key:
            j += 1
        low = box.base + (box.foot_rows if box.foot else 1) if i == 0 else box.storey_base(i) + 1
        high = box.storey_base(j) + box.height_of(j) - 1
        out.append((b, low, high))
        i = j + 1
    return out


def panel_columns(b, wide):
    """A tier's box b -> [(x, z, (dx, dz))]: each column of its faces
    between pilasters `wide` at each corner, (dx, dz) the way in."""
    out = []
    for x in range(b.x0 + wide, b.x1 - wide + 1):
        out += [(x, b.z0, (0, 1)), (x, b.z1, (0, -1))]
    for z in range(b.z0 + wide, b.z1 - wide + 1):
        out += [(b.x0, z, (1, 0)), (b.x1, z, (-1, 0))]
    return out


def recess_panels(w, box):
    """Panels recessed between the corner pilasters: in each tier, every
    column of each face between them, from above the tier's lowest row to
    its top storey's last row of wall, set back `panels` blocks, a window,
    a door or trim in it moved back with it (a door whole, from its foot).
    -> the (x, z) of the panels' new face."""
    d = box.panels
    walls = {box.walls, box.upstairs, box.foot, box.band, box.corners, box.upper_corners, box.quoins, box.crown,
             box.posts} - {''}
    faces = set()
    for t, (b, low, high) in enumerate(panel_tiers(box)):
        for x, z, (dx, dz) in panel_columns(b, box.pilasters):
            rows = list(range(low, high + 1))
            rows = [y for y in range(box.base if t == 0 else low, low)
                    if (blk := w.get(x, y, z)) is not None and blk.name.endswith('_door')] + rows
            for y in rows:
                face = w.get(x, y, z)
                if face is not None and face.name not in walls:
                    w.put(x + dx * d, y, z + dz * d, face.name, **face.props)
                for k in range(d):
                    w.remove(x + dx * k, y, z + dz * k)
            faces.add((x + dx * d, z + dz * d))
    return faces


SETBACK_TIERS = 'set-back tiers'   # `none on the set-back tiers`: no quoins in a stepped-in tier's corners


def quoin_columns(box, towers=(), turrets=(), not_tiers=False):
    """Where quoins go -> [(x, z, dx, dz, low, high)]: each corner of each
    storey's walls (a tier set back has its own), of each tower but a
    turret, (dx, dz) the way along its two walls inward, its rows low to
    high; under a turret hung off a corner, the box's corner stops under
    its corbels; `not_tiers`: none in a tier set back."""
    out = []
    for i in range(box.storeys):
        b = box.storey_box(i)
        if not_tiers and (b.x0, b.x1, b.z0, b.z1) != (box.x0, box.x1, box.z0, box.z1):
            continue
        low = box.base if i == 0 else box.storey_base(i) - box.thick
        high = box.storey_base(i) + box.height_of(i) - 1 if i < box.storeys - 1 else box.top
        out += [(x, z, dx, dz, low, high) for x, dx in ((b.x0, 1), (b.x1, -1)) for z, dz in ((b.z0, 1), (b.z1, -1))]
    for tb in turrets:                                  # the corner in the turret's middle: up to under its corbels
        out = [(x, z, dx, dz, low, min(high, tb.base - 2) if tb.x0 < x < tb.x1 and tb.z0 < z < tb.z1 else high)
               for x, z, dx, dz, low, high in out]
    for tb in towers:                                   # a corner inside a tower standing out is the tower's
        out = [c for c in out if not (tb.x0 < c[0] < tb.x1 and tb.z0 < c[1] < tb.z1)]
    for tb in towers:
        out += [(x, z, dx, dz, tb.base, tb.top) for x, dx in ((tb.x0, 1), (tb.x1, -1))
                for z, dz in ((tb.z0, 1), (tb.z1, -1))]
    return out


def quoin_start(box):
    """The row the quoins' courses are counted from: the walls' lowest, or
    with 'from the foot' the row over the foot."""
    return box.base + (box.foot_rows if box.quoin_above and box.foot else 0)


def build_quoins(w, box, towers=(), turrets=()):
    """Quoins in the walls' corners, of the corners' block, in courses of
    so many rows counted from the walls' lowest row (level all round):
    long and short, the corner stone and the one beside it along the
    front or back wall in one course, along the side wall in the next;
    every other row, the corner stone alone in every other row. They take
    the place of the walls' blocks only (not the foot, a band, a window or
    a door)."""
    walls = {box.walls, box.upstairs} - {''}
    banded = {y for i in band_floors(box) for y in band_rows(box, i)} if box.quoin_over_bands and box.band else set()
    b0 = box.storey_box(0)
    skip = {(b0.x0 if 'left' in c else b0.x1, b0.z0 if 'front' in c else b0.z1) for c in box.quoin_skip
            if c != SETBACK_TIERS}
    tiers = SETBACK_TIERS in box.quoin_skip
    for x, z, dx, dz, low, high in quoin_columns(box, towers, turrets, tiers):
        if (x, z) in skip:                              # 'none at the back right'
            continue
        for y in range(max(low, quoin_start(box)) if box.quoin_above else low, high + 1):
            k = (y - quoin_start(box)) // box.quoin_rows
            if box.quoin_way == 'every other row':
                cells = [(x, z)] if k % 2 == 0 else []
            else:
                cells = [(x, z), (x + dx, z) if k % 2 == 0 else (x, z + dz)]
            for cx, cz in cells:
                blk = w.get(cx, y, cz)
                if blk and (blk.name in walls or y in banded and blk.name == box.band):   # 'over the bands'
                    w.put(cx, y, cz, box.quoins)


def _weather(block, x, y, z):
    """The block at (x, y, z) of weathered walls: by a fixed pattern (the
    same every time), about 18 in 100 cracked and 12 mossy, where the
    block has those kinds."""
    n = (x * 374761393 + y * 668265263 + z * 1274126177) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    cracked, mossy = _aged(block)
    k = (n ^ (n >> 16)) % 100
    return (cracked if k < 18 else mossy if k < 30 else None) or block


def buttress(w, x, z, out, rows, block, foot='', base=0):
    """One stepped buttress against the wall at its column (x, z), `out`
    the way out (dx, dz): a block out from the foot to the row under the
    walls' top, a stair on it; 2 out for its lowest third (2 rows at
    least), a stair on that; its lowest row of the foot's block."""
    dx, dz = out
    stairs = STAIRS_FOR.get(block, block + '_stairs')
    facing = {(0, -1): '+z', (0, 1): '-z', (-1, 0): '+x', (1, 0): '-x'}[out]
    for k, high in ((1, rows), (2, max(2, rows // 3))):
        bx, bz = x + dx * k, z + dz * k
        if w.get(bx, base, bz) is not None and w.get(bx, base, bz).name not in (block, foot):
            return
        w.fill(bx, base, bz, bx, base + high - 2, bz, block)
        w.put(bx, base + high - 1, bz, stairs if stairs in PALETTE else block,
              **({'facing': facing} if stairs in PALETTE else {}))
        if foot:
            w.put(bx, base, bz, foot)


def build_buttresses(w, box, keep_out=lambda x, z: False):
    """Buttresses along each wall of the box, every so many blocks from
    its left (or front) corner, in a wall column with nothing in it but
    wall (no door or window) and nothing outside it."""
    walls = {box.walls, box.foot, box.upstairs} - {''}
    every, rows = box.buttress_every, box.top - box.base   # its cap under the eaves
    for name, (dx, dz) in OUT.items():
        along = range(box.x0 + every, box.x1, every) if dz else range(box.z0 + every, box.z1, every)
        for a in along:
            x, z = (a, box.z0 if dz < 0 else box.z1) if dz else (box.x0 if dx < 0 else box.x1, a)
            col = [w.get(x, y, z) for y in range(box.base, box.top + 1)]
            if keep_out(x, z) or any(b is None or b.name not in walls and not b.name.startswith(('cracked_', 'mossy_'))
                                     for b in col):
                continue
            if any(w.get(x + dx, y, z + dz) is not None for y in range(box.base, box.top + 1)):
                continue
            buttress(w, x, z, (dx, dz), rows, box.buttresses, box.foot, box.base)


def weather(w, x, y, z, block):
    """Put `block`'s weathered kind for (x, y, z) there (_weather), and
    note on the World that it was `block`, weathered: a swap (swap.py)
    weathers the new block there in its place, as if it had been built."""
    w.put(x, y, z, _weather(block, x, y, z))
    put = w.blocks[(x, y, z)]
    w.__dict__.setdefault('aged', {})[id(put)] = (put, block, (x, y, z))


def mix_walls(w, box, wing):
    """Rubble: each of the walls' blocks round the house's edge (not the
    foot, the corners, a band or the walls upstairs) swapped by a fixed
    pattern for one of the walls' block and the blocks it is mixed with,
    each as often (a block said twice twice as often); `pattern 93` picks
    another fixed pattern: a block's kind is chosen from the checksum of its
    x, its y plus 93, and its z."""
    kinds = (box.walls,) + tuple(box.mixed)
    rims = [box.storey_box(i) for i in range(box.storeys)] + ([wing.box] if wing else [])
    edge = {(x, z) for b in rims for x, z, _ in rim(b)}
    for (x, y, z), blk in list(w.items()):
        if (x, z) in edge and blk.name == box.walls and y >= box.base + (box.foot_rows if box.foot else 0):
            n = zlib.crc32(repr((x, y + box.mix_seed, z)).encode()) % 100
            w.put(x, y, z, kinds[n % len(kinds)])


def weather_walls(w, box, wing, more=()):
    """Swap some of the walls' blocks round the house's edge (every storey's,
    and the wing's, and `more`: (x, z) of a yard's wall) for their cracked
    and mossy kinds."""
    rims = [box.storey_box(i) for i in range(box.storeys)] + ([wing.box] if wing else [])
    edge = {(x, z) for b in rims for x, z, _ in rim(b)} | set(more)
    for (x, y, z), blk in list(w.items()):
        if (x, z) in edge and blk.name in (box.walls, box.foot, box.upstairs):
            weather(w, x, y, z, blk.name)
