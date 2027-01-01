"""The word `roof:`: a roof on top of the box.

`roof: gable, oak` builds a gable roof of oak stairs and slabs. The styles
are `gable` (two slopes and a ridge), `hip` (all four sides slope), `shed`
(one slope, high at the back, or `high at the front`), `flat` (one layer of slabs) and `spire` (a
tall point on a square box, stepping in a block every two rows). The
first four follow one rule: rings, or rows from front to back, of stairs climbing
one block per block inward from a one-block overhang, the walls filled up
to meet them. On the same line `pitch` says how fast they climb: `pitch
normal` (the default, a block up for every block in, all stairs), `pitch
steep` (two up for every one, full blocks under the stairs) or `pitch low`
(a hip or gable only: half as fast, a ring of slabs a row over the walls,
then one of full blocks beside it, and so on up); the rise itself names them
too, `pitch 2`, `pitch 1` and `pitch 1/2`. A line without `pitch` takes the
theme's (theme.py), else normal. `parapet`
puts a low wall round a flat roof (`crenellated`: with merlons on it,
every other block; over a floor under the roof, the deck is that floor
and the parapet stands on the walls round it), `flush` leaves out the overhang (the
eaves and the gable ends in line with the walls), `ridge front to back`
turns a gable to face the front, `dark oak log gable posts` stands a post
up the middle of each gable end, `gable windows at the right` opens a small
window 2 tall either side of it, under the slope, `full ridge` caps a gable's ridge with full
blocks in place of slabs, `shed on the wing` gives a lower
wing a lean-to, `calcite cowl with a vane` tops a spire with an oast's
cowl, open on the right, and a vane on it, and `crow-stepped` carries a gable's end walls up through
the roof, a block above its slope, stepped (`gable walls up`: up to the
slope and no further, no steps, the roof's courses stopping inside them).
"""
import dataclasses
import difflib
import re
from dataclasses import dataclass

from ..palette import PALETTE, STAIRS_FOR
from .box import Box
from .plan import cells, inside, inward, ring as plan_ring, rim as plan_rim, shape_cells
from .reading import _block, _coping, _err, _merlons, _parapet_rows, _flag, _no_stray_not, _hint, _parts, _phrases, _stair_block
from .walls import SIDES

ROOF_STYLES = ('gable', 'hip', 'shed', 'flat', 'spire')
PITCHES = {'low': 'low', '1/2': 'low', 'normal': 'normal', '1': 'normal', 'steep': 'steep', '2': 'steep'}   # a
                          # pitch by its name or by its rise, blocks up for each block in
OLD_PITCH = {'steep': 'pitch steep', 'steeply pitched': 'pitch steep', 'low pitched': 'pitch low',
             'low-pitched': 'pitch low', 'half pitch': 'pitch low', 'half pitched': 'pitch low'}   # the words
                          # a roof's pitch once was, each with its new spelling, for the message
VALLEY = ('valley closed', 'closing the valley', 'the valley closed')   # a second building's roof filled in where the house's took its first ring
GABLE_WALLS = ('gable walls up', 'with the gable walls up', 'gable walls through')   # the end walls up to the slope, no steps
CROW = ('crow-stepped', 'crow stepped', 'with crow steps', 'crow steps', 'corbie-stepped', 'stepped gables',
        'with stepped gables')
EAVES_UP = ('eaves above the walls', 'eaves over the walls', 'eaves on the walls', 'eaves a row up',
            'eaves 1 up', 'eaves a block up')   # the eaves a row over the walls' top, not level with it
SOLID = ('solid', 'filled', 'filled in', 'solid inside')   # a roof or spire filled with its block, not hollow
CRENELLATED = ('crenellated', 'castellated', 'battlemented', 'with battlements', 'with crenellations')
FLUSH = ('flush', 'flush eaves', 'flush with the walls', 'no overhang', 'no eaves', 'without eaves')   # and its others
SIDE = r'(?:front|back|left|right|sides?)(?: side| wall)?'
SIDED = rf'(flush|(?:with an? |an? )?overhang(?:s|ing)?(?: only)?) (?:at|on|along|over) the ({SIDE}(?:\+{SIDE})*)(?: only)?'   # some sides
ROOF_SAME_AS = {'hipped': 'hip', 'lean-to': 'shed', 'lean to': 'shed', 'cone': 'spire', 'steeple': 'spire'}   # other names for a style


@dataclass
class Roof:
    style: str            # 'gable', 'hip', 'shed', 'flat' or 'spire'
    block: str | None     # a stairs block; None until the theme gives it, when the file names none
    ridge_y: int = 0      # y of the top roof layer (a shed's back edge), set when built
    ridge_along: str = '' # 'x' or 'z', set when built
    parapet: bool = False # a flat roof's edge: a ring of wall in place of the overhang
    pitch: str | None = None   # 'normal' (a block up for every one in), 'steep' (two, full blocks under the
                               # stairs) or 'low' (one for every two: slabs, then full blocks); None: as the theme says
    ridge: str = ''       # 'x' (side to side) or 'z' (front to back) when the file says; '' means the longer side
    full_ridge: bool = False   # a gable's ridge of full blocks, not slabs
    valley: bool = False  # 'valley closed': on a second building, its roof's blocks a shared wall's roof took, set a block in, full
    wing_shed: bool = False   # the wing gets a lean-to against the box's wall, not the box's style
    crenellated: bool = False   # merlons on the parapet, every other block
    flush: tuple = ()     # the sides with no overhang ('front', 'back', 'left', 'right'): eaves or gable ends in line with the walls
    spire: bool = False   # a flat roof: a spire standing on its deck, in the middle
    spire_block: str | None = None   # its stairs block; None until the theme gives it (its roof block)
    spire_wide: int = 0   # its width; 0: the deck less the parapet and a walk of one round it
    drum: int = 0         # rows of hollow wall the spire stands on, from the deck; 0: on the deck itself
    drum_thick: int = 1   # the drum's walls, blocks thick inward from its face
    belfry: tuple = ()    # (wide, tall) of an opening in the middle of each face of the drum; () none
    belfry_sill: str = '' # a slab of this block under each opening, in the drum's face; '' none
    belfry_head: str = '' # a block of this over each opening, in the drum's face; '' none
    drum_foot: str = ''   # a ring of this block round the drum's face in its lowest row; '' none
    drum_band: str = ''   # and in its top row; '' none
    drum_corners: str = ''   # the drum's four outer corners, every row, this block; '' none
    deck_roof: str = ''   # a flat roof: a 'hip' or 'gable' roof standing on its deck inside the parapet; '' none
    deck_roof_block: str | None = None   # its stairs block; None until the theme gives it (its roof block)
    deck_roof_top: int = 0   # y of its ridge, set when built
    pinnacles: str = ''   # a parapet's corners carried up a row over the merlons, capped with this block ('yes' the
                          # walls'), the terraces' too; '' none
    pinnacle_lanterns: bool = False   # a lantern on each pinnacle
    pinnacles_low: bool = False   # the pinnacles' block in the coping's row, not a row over the merlons
    ridge_beam: str = ''          # a block under an odd gable's ridge slabs, the length of the roof; '' none
    brazier: str = ''             # the parapet corner ('front left', ...) with a lit campfire on a hay bale
    topped: tuple = ()    # a spire's finial: blocks laid on its top, bottom up, each layer a block in
    cowl: str = ''        # an oast's cowl on a spire's top: a ring of this block open on the right, capped; '' none
    vane: bool = False    # a vane on the cowl: a fence post 2 high, a trapdoor blade at its top
    finial_top: int = 0   # y of the finial's last layer, set when built
    spire_top: int = 0    # y of the spire's point, set when built
    high: str = 'back'    # a shed's high side: 'back' or 'front'
    corbel: int = 0       # a flat roof's deck stepping out this many blocks all round on corbels; 0 none
    corbel_block: str = ''   # the corbels' and the deck edge's block; '' : the walls'
    crow: bool = False    # a gable's ends crow-stepped: the gable wall up through the roof, a block above it
    gable_walls: bool = False   # a gable's end walls up through the roof to its slope, no steps, no verge
    gable_post: str = ''  # a post of this block up the middle of each gable end, under the ridge; '' none
    gable_windows: tuple = ()   # the gable ends ('left', 'right'; 'front', 'back') with a small window either side of the middle
    crow_block: str = ''  # the steps' block, a coping on each; '' : the walls'
    coping: str = ''      # slabs on the parapet, on each merlon and between them: a block, 'yes' the walls', '' none
    parapet_rows: int = 1 # the parapet's rows of wall, under its merlons or coping
    merlons: int | None = None   # merlons on the site's even (0) or odd (1) blocks, even (2) or odd (3) squares; None: counted from each corner
    ring_rows: int = 2    # a spire's or cone's rows to each ring over the walls (its eave one row)
    stages: tuple = ()    # a spire in stages, from the bottom up: (rows, inset, chamfer) each, the inset
                          # how far in from the walls on every side (less than 0: out), the chamfer an
                          # octagon's corner cut (None: as its width says); () a spire of rings
    eaves_up: bool = False   # a sloping roof's eaves a row over the walls' top row, not level with it
    solid: bool = False   # a sloping roof or a spire filled with its block under its slopes, not hollow
    eave_corbels: str = ''   # a corbel of this block (its stairs, upside down) under each eave over a wall; '' none
    parapet_corbels: str = ''   # the parapet itself a block out on corbels in the walls' top row: their block,
                                # 'yes' the walls', '' none (`corbel` is the deck stepping out instead)


# ------------------------------------------------------------------ reading
def read_roof(src, n, value):
    """'gable, oak' (either order; the block may be left out) -> a Roof. A
    shed may say which side is high ('shed, high at the back'), a flat roof
    may have a parapet ('flat, oak, parapet'), a sloping one a pitch ('pitch steep'),
    and a gable or hip may say which way its ridge runs ('ridge front to back')."""
    def style(p):
        p = ROOF_SAME_AS.get(p, p)
        if p not in ROOF_STYLES and difflib.get_close_matches(p, ROOF_STYLES, n=1, cutoff=0.75):
            _err(src, n, f"unknown roof style '{p}'.{_hint(p, ROOF_STYLES)}")
        return p if p in ROOF_STYLES else None
    value = _join_stage_lists(value)
    value = re.sub(rf'\b(at|on|along|over) the ({SIDE}) and (?:the )?({SIDE})\b', r'\1 the \2+\3', value)
    value = re.sub(rf'\b(at|on|along|over) the ([a-z+ ]+) and (?:the )?({SIDE})\b', r'\1 the \2+\3', value)
    pitch, value = read_pitch(src, n, value)
    coping, value = _coping(src, n, value)
    rows, value = _parapet_rows(src, n, value)
    parapet_corbels, value = parapet_on_corbels(src, n, value, 'parapet')
    solid, value = _flag(src, n, value, SOLID)
    if solid is False:
        _err(src, n, "a roof is hollow already: leave out 'not solid'")
    merlons, value = _merlons(src, n, value)
    eaves_up, value = _flag(src, n, value, EAVES_UP)
    eave_corbels, rest = '', []
    for p in _phrases(value):       # 'eaves on stone brick corbels': a corbel under each eave over a wall
        m = re.fullmatch(r'(?:the )?eaves on (?:an? )?(?:course of )?(.+?) corbels?(?: course)?', p)
        eave_corbels, rest = (_block(src, n, m[1]), rest) if m else (eave_corbels, rest + [p])
    value = ', '.join(rest)
    full_ridge, value = _flag(src, n, value, ('full ridge', 'ridge of full blocks', 'solid ridge'))
    ring_rows, rest = 0, []
    for p in _phrases(value):                           # '3 rows a ring': a spire's or cone's steps
        m = re.fullmatch(r'(\d+) rows? (?:a|each|per|to each|to a) (?:ring|step|stage)', p)
        if m and ring_rows:
            _err(src, n, f"'{p}': say the spire's rows a ring once")
        if m and not 1 <= int(m[1]) <= 4:
            _err(src, n, f"'{p}': a spire's ring is 1 to 4 rows")
        ring_rows, rest = (int(m[1]), rest) if m else (ring_rows, rest + [p])
    value = ', '.join(rest)
    stages, value = read_stages(src, n, value)
    pinnacles, pinnacle_lanterns, low, brazier, rest = '', False, False, '', []
    beam_m = [re.fullmatch(r'(?:a |with a )?(?:ridge beam of (.+)|(.+?) ridge beam)', p) for p in _phrases(value)]
    ridge_beam = next((_block(src, n, m[1] or m[2]) for m in beam_m if m), '')
    value = ', '.join(p for p, m in zip(_phrases(value), beam_m) if not m)
    for p in _phrases(value):                           # 'corner pinnacles of polished diorite with lanterns'
        if p in ('low pinnacles', 'pinnacles low', 'low'):
            low = True
            continue
        if b := re.fullmatch(r'(?:a |with a )?(?:signal )?brazier (?:at|on) the (front|back) (left|right)(?: corner)?', p):
            brazier = f'{b[1]} {b[2]}'
            continue
        m = re.fullmatch(r'(?:with )?(?:corner )?pinnacles?(?: at the corners)?(?: of (.+?))?( with (?:a )?lanterns?)?', p)
        if m and pinnacles:
            _err(src, n, f"'{p}': say the pinnacles once")
        if m:
            pinnacles, pinnacle_lanterns = (_block(src, n, m[1]) if m[1] else 'yes'), bool(m[2])
        else:
            rest.append(p)
    value = ', '.join(rest)
    topped, rest, cowl, vane = (), [], '', False
    for p in _phrases(value):                           # 'calcite cowl with a vane': an oast's
        if m := re.fullmatch(r'(?:an? )?(?:(.+?) cowl|cowl of (.+?))( with a (?:wind )?vane)?', p):
            cowl, vane = _block(src, n, m[1] or m[2]), bool(m[3])
            continue
        rest.append(p)
    value, rest = ', '.join(rest), []
    for p in _phrases(value):                           # 'topped with iron blocks then beacons'
        m = re.fullmatch(r'(?:with an? finial of|finial of|topped with|capped with|tipped with) (.+)', p)
        if m and topped:
            _err(src, n, f"'{p}': say what tops the spire once, its layers joined with 'then'")
        if m:
            topped = tuple(_block(src, n, b.strip()) for b in re.split(r'\bthen\b', m[1]))
        else:
            rest.append(p)
    value = ', '.join(rest)
    sided, rest = None, []
    for p in _phrases(value):
        m = re.fullmatch(SIDED, p)
        if m and sided is not None:
            _err(src, n, f"'{p}': say once which sides overhang, like 'roof: gable, flush at the sides'")
        if m:
            named = {s for w in m[2].split('+') for s in SIDES[re.sub(r' (side|wall)$', '', w)]}
            sided = tuple(s for s in ('front', 'back', 'left', 'right')
                          if (s in named) == m[1].startswith('flush'))
        else:
            rest.append(p)
    corbel, corbel_block, parts = 0, '', rest
    rest = []
    for p in parts:                 # 'corbelled 1 out', 'on deepslate brick corbels'
        m = re.fullmatch(r'corbell?ed(?: out)?(?: (\d+)(?: blocks?)?)?(?: out)?(?: all round)?(?: on (.+?)(?: corbels?)?)?', p)
        c = re.fullmatch(r'on (?:an? )?(.+?) corbels?(?: course)?', p)
        if m:
            corbel, corbel_block = int(m[1] or 1), m[2] or corbel_block
        elif c:
            corbel_block = c[1]
        else:
            rest.append(p)
    if corbel_block and not corbel:
        _err(src, n, "say how far the deck steps out on its corbels, like 'roof: flat, parapet, corbelled 1 out'")
    value = ', '.join(rest)
    wing_shed, value = _flag(src, n, value, ('shed on the wing', 'shed over the wing', 'lean-to on the wing'))
    on_deck, rest = {}, []
    flat_line = any(p in ('flat', 'flat roof') for p in _phrases(value))
    for p in _phrases(value):                           # 'hip of deepslate tiles': a roof on the deck
        m = flat_line and re.fullmatch(r'(?:an? |with an? )?(?:(.+?) )?(hip|hipped|gable)(?: roof)?(?: of (.+?))?(?: on the deck| inside(?: the parapet)?)?', p)
        if m and (m[1] or m[3] or re.search(r'on the deck|inside', p)):
            if on_deck:
                _err(src, n, f"'{p}': say the roof on the deck once")
            words = m[3] or m[1]
            on_deck = {'deck_roof': 'hip' if m[2].startswith('hip') else 'gable',
                       'deck_roof_block': words and roof_block(src, n, words) or None}
        else:
            rest.append(p)
    value = ', '.join(rest)
    deck = _deck_spire(src, n, value)
    if deck:
        value = deck.pop('rest')
    crenellated, value = _flag(src, n, value, CRENELLATED)
    parapet, value = _flag(src, n, value, ('parapet', 'with a parapet'))
    valley, value = _flag(src, n, value, VALLEY)
    crow_block, parts = '', []
    for p in _phrases(value):       # 'crow-stepped with polished diorite': the steps of that block
        m = re.fullmatch(rf"({'|'.join(CROW)}) (?:with|of|in|capped with) (.+)", p)
        crow_block, parts = (_block(src, n, m[2]), parts + [m[1]]) if m else (crow_block, parts + [p])
    crow, value = _flag(src, n, ', '.join(parts), CROW)
    gable_walls, value = _flag(src, n, value, GABLE_WALLS)
    gable_post, gable_windows, keep = '', (), []
    for p in _phrases(re.sub(r'\b(at|in) the (left|right|front|back) and (?:the )?(left|right|front|back)( gables?| ends?)?',
                             r'\1 the \2+\3\4', value)):
        if m := re.fullmatch(r'(?:with )?(?:an? )?(?:(.+?) gable posts?|gable posts? of (.+))', p):
            gable_post = _block(src, n, m[1] or m[2])
        elif m := re.fullmatch(r'(?:small )?gable windows? (?:at|in) (?:the )?([a-z+]+)(?: gables?| ends?)?', p):
            gable_windows = tuple(m[1].split('+'))
            if not set(gable_windows) <= {'left', 'right', 'front', 'back'}:
                _err(src, n, f"'{p}': say which gable ends, like 'gable windows at the right'")
        else:
            keep.append(p)
    value = ', '.join(keep)
    flush, value = _flag(src, n, value, FLUSH)
    if flush and sided is not None:
        _err(src, n, "'flush' is every side; for some, say which, like 'roof: gable, flush at the sides'")
    if sided is not None:
        flush = sided
        if not flush:
            _err(src, n, "a roof overhangs every side already: leave out 'overhang at ...'")
    _no_stray_not(src, n, value, ['parapet', 'crenellated', 'flush', 'shed on the wing', 'crow-stepped'])
    parts, high, ridge = [], None, ''
    for p in _phrases(value):
        m = re.fullmatch(r'(?:high|rising) (?:at|to) (?:the )?(front|back|left|right)', p)
        r = re.fullmatch(r'(?:the )?ridge (?:runs )?(?:from )?(front to back|back to front|side to side|'
                         r'left to right|right to left)', p.replace('-', ' '))
        if re.fullmatch(r'(?:with |an? )?(?:\d+(?: blocks?)? )?(?:overhang|overhanging|eaves?)(?: of \d+(?: blocks?)?)?', p):
            _err(src, n, f"'{p}': a roof overhangs the walls by one block already; for none, write it like "
                         f"'roof: gable, oak, flush', or for some sides, 'flush at the sides'")
        if not r and re.match(r'(the )?ridge\b', p):
            _err(src, n, "say which way the ridge runs: 'ridge front to back' or 'ridge side to side'")
        if m and m[1] not in ('back', 'front'):
            _err(src, n, "a shed roof is high at the back or the front so far: write 'high at the front'")
        high = high or (m and m[1])
        if r:
            ridge = 'z' if 'front' in r[1] else 'x'
        elif not m:
            parts.append(p)
    styles = [style(p) for p in parts if style(p)]
    if 'spire' in styles and len(styles) > 1:
        _err(src, n, "a spire is the whole roof: write 'roof: spire, deepslate tiles' on a square box, "
                     "or for a spire on the tower, 'tower: front left, 3 wide, 3 storeys, spire'")
    kind, block = _parts(src, n, ', '.join(parts), style, 'roof: gable, oak')
    if kind is None:
        _err(src, n, "which roof for the house? Write it like 'roof: gable, oak, shed on the wing'" if wing_shed
             else f"which roof? Roof styles: {', '.join(ROOF_STYLES)}.")
    if high and kind != 'shed':
        _err(src, n, f"only a shed roof has a high side; a {kind} roof is the same height all round")
    if parapet and kind != 'flat':
        _err(src, n, f"only a flat roof has a parapet; a {kind} roof sheds its rain over the eaves")
    if gable_walls and (crow or kind != 'gable'):
        _err(src, n, "only a gable, not crow-stepped, has end walls to carry up to its slope: write it like "
                     "'roof: gable, deepslate tiles, gable walls up'")
    if crow and kind != 'gable':
        _err(src, n, f"only a gable has ends to crow-step; a {kind} roof has none: write it like "
                     f"'roof: gable, deepslate tiles, crow-stepped'")
    if pitch == 'steep' and kind == 'flat':
        _err(src, n, "a flat roof doesn't slope: leave out 'pitch steep'")
    if pitch == 'steep' and kind == 'spire':
        _err(src, n, "a spire is steep already, two rows up for each block in: leave out 'pitch steep'")
    if crenellated and not parapet:
        _err(src, n, "the merlons stand on a parapet: write it like 'roof: flat, stone bricks, parapet, crenellated'"
             if kind in ('flat', None) else
             f"only a flat roof's parapet is crenellated; a {kind} roof has none")
    if parapet_corbels and corbel:
        _err(src, n, "the parapet stands on corbels in the walls' top row, or the deck steps out on them with "
                     "'corbelled 1 out': keep one")
    if parapet_corbels and kind != 'flat':
        _err(src, n, f"only a flat roof has a parapet; a {kind} roof sheds its rain over the eaves")
    if rows > 1 and not parapet:
        _err(src, n, "only a parapet has a height in rows: write it like 'roof: flat, stone bricks, parapet 2 tall'")
    if coping and not parapet:
        _err(src, n, "a coping caps a parapet: write it like 'roof: flat, stone bricks, parapet, crenellated, "
                     "polished diorite coping'")
    if flush and parapet:
        _err(src, n, "a parapet stands on the walls, so the roof has no overhang already: leave out 'flush'")
    if corbel and not parapet:
        _err(src, n, "the corbels carry the deck's parapet out: write it like 'roof: flat, stone bricks, parapet, "
                     "corbelled 1 out'")
    if corbel > 1:
        _err(src, n, "a deck steps out one block on its corbels so far: write 'corbelled 1 out'")
    if flush and kind == 'spire' and flush is not True:
        _err(src, n, "a spire springs from its own eave all round, or with 'flush' from the walls all round: "
                     "leave out the sides")
    if ridge and kind == 'spire':
        _err(src, n, "a spire has no ridge: it rises to a point")
    if ridge and kind in ('shed', 'flat'):
        _err(src, n, f"a {kind} roof has no ridge" + (": it is high at the back" if kind == 'shed' else '')
             + "; only a gable or hip roof says which way its ridge runs")
    if merlons is not None and not crenellated:
        _err(src, n, "which blocks the merlons stand on goes with merlons: write it like 'roof: flat, stone "
                     "bricks, parapet, crenellated, merlons on even blocks'")
    if eaves_up and kind in ('flat', 'spire'):
        _err(src, n, f"a {kind} roof has no eaves on the walls" + (": its slabs lie over the walls' top already"
             if kind == 'flat' else ": its eave hangs a row over the walls' top already"))
    if solid and kind == 'flat' and not deck:
        _err(src, n, "a flat roof is one layer: 'solid' fills a sloping roof or a spire, like 'roof: spire, "
                     "deepslate tiles, solid' or 'roof: flat, stone bricks, parapet, spire, drum 14 tall, solid'")
    if stages and kind != 'spire' and not deck:
        _err(src, n, "only a spire goes up in stages: write it like 'roof: spire, deepslate tiles, in stages of 3, "
                     "2 and 2 rows'")
    if stages and ring_rows:
        _err(src, n, "a spire in stages says each stage's rows: leave out the rows a ring")
    if stages and flush:
        _err(src, n, "a spire in stages has no eave of its own: its first stage stands on the walls, or say how "
                     "far out, like 'the first 1 out'")
    if (low or brazier) and not pinnacles:
        _err(src, n, "'low' and a brazier are the corner pinnacles': write it like 'roof: flat, stone bricks, "
                     "parapet, crenellated, corner pinnacles of polished diorite with lanterns, low, "
                     "a brazier at the front left'")
    if pinnacles and not crenellated:
        _err(src, n, "pinnacles stand on a crenellated parapet's corners: write it like 'roof: flat, stone bricks, "
                     "parapet, crenellated, corner pinnacles of polished diorite with lanterns'")
    if cowl and (kind != 'spire' or topped):
        _err(src, n, "a cowl tops a spire, in place of a finial: write it like 'roof: spire, deepslate tiles, calcite "
                     "cowl with a vane'")
    if topped and kind not in ('spire', 'hip') and not deck:
        _err(src, n, "a finial tops a spire or a hip roof's point: write it like 'roof: spire, deepslate tiles, topped with "
                     "polished diorite then amethyst block'")
    if ring_rows and kind != 'spire' and not deck:
        _err(src, n, "only a spire climbs in rings: write it like 'roof: spire, deepslate tiles, 3 rows a ring'")
    if on_deck and (kind != 'flat' or not parapet):
        _err(src, n, "a roof on the deck stands inside a flat roof's parapet: write it like 'roof: flat, stone "
                     "bricks, parapet, crenellated, hip of deepslate tiles'")
    if on_deck and deck:
        _err(src, n, "the deck holds a spire or a roof of its own: keep one")
    if deck and kind != 'flat':
        _err(src, n, "a spire stands on a flat roof's deck, or is the whole roof: write 'roof: flat, stone "
                     "bricks, parapet, spire of deepslate tiles', or 'roof: spire, deepslate tiles'")
    if pitch == 'low' and kind not in ('hip', 'gable'):
        _err(src, n, "'pitch low' is a hip or gable roof's, like 'roof: hip, oak, pitch low'")
    return Roof(kind, block and roof_block(src, n, block), parapet=bool(parapet), pitch=pitch, valley=bool(valley), ridge=ridge,
                wing_shed=bool(wing_shed), full_ridge=bool(full_ridge),
                flush=('front', 'back', 'left', 'right') if flush is True else flush or (), high=high or 'back',
                crenellated=bool(crenellated), corbel=corbel, crow=bool(crow), gable_walls=bool(gable_walls), crow_block=crow_block, coping=coping,
                parapet_rows=rows, parapet_corbels=parapet_corbels, eave_corbels=eave_corbels, solid=bool(solid), merlons=merlons, eaves_up=bool(eaves_up), ring_rows=ring_rows or 2, stages=stages, topped=topped, cowl=cowl, vane=vane, pinnacles=pinnacles,
                pinnacle_lanterns=pinnacle_lanterns, pinnacles_low=low, brazier=brazier, ridge_beam=ridge_beam,
                corbel_block=corbel_block and _block(src, n, corbel_block), gable_post=gable_post,
                gable_windows=gable_windows, **(deck or {}), **on_deck)


def read_pitch(src, n, value, example='roof: gable, oak, pitch steep', old=OLD_PITCH, word='roof', off='pitch normal'):
    """Take 'pitch steep' (or 'pitch 2', its rise) out of a line -> ('low',
    'normal', 'steep' or None when the line doesn't say; the rest). A word
    the pitch once was ('steep', 'not steep', 'low pitched': `old`, each
    with its new spelling; 'not ...' one the default, `off`) stops with the
    new one; so do degrees."""
    got, rest = None, []
    for p in _phrases(value):
        q = p.removeprefix('not ')
        was = max((w for w in old if q == w or q.startswith(w + ' ') and not re.match(r'pitch(?:ed)?\b', q[len(w) + 1:])),
                  key=len, default='')                  # 'steep gable', not 'steep pitch'
        if was:
            new = off if p.startswith('not ') else old[was]
            _err(src, n, f"'{p if q == was else p[:len(p) - len(q)] + was}' is now '{new}', like "
                         f"'{example.rsplit(', pitch ', 1)[0]}, {new}'")
        m = re.fullmatch(r'(?:at |with |an? )?(?:(.+?) )?pitch(?:ed)?(?: (?:of |at )?(.+))?', p)
        if not m or (m[1] and m[2]):
            rest.append(p)
            continue
        said = (m[2] or m[1] or '').strip()
        if re.fullmatch(r'\d+(?:\.\d+)?\s*(?:°|degrees?|deg)?', said) and said not in PITCHES:
            _err(src, n, f"'{p}': a pitch is low, normal or steep, or its rise, 1/2, 1 or 2 blocks up for "
                         f"each block in, not degrees: write it like '{example}'")
        if said not in PITCHES:
            _err(src, n, f"'{p}': a {word}'s pitch is low, normal or steep (or its rise: 1/2, 1 or 2), like "
                         f"'{example}'.{_hint(said, PITCHES)}")
        if got is not None:
            _err(src, n, f"'{p}': say the {word}'s pitch once")
        got = PITCHES[said]
    return got, value if got is None else ', '.join(rest)   # a line with no pitch as it was, its 'and's kept


def parapet_on_corbels(src, n, value, part):
    """'parapet on polished diorite corbels' (`part` the word carried:
    'parapet', or a tower's 'crenellated') -> (the corbels' block, 'yes'
    for the walls', '' when not said; the line with `part` alone in its
    place)."""
    got, out = '', []
    words = CRENELLATED if part == 'crenellated' else ('parapet', 'a parapet', 'with a parapet')
    for p in _phrases(value):
        m = re.fullmatch(rf"({'|'.join(words)}) on (?:an? )?(?:course of )?(?:(.+?) )?corbels?(?: course)?", p)
        if m:
            if got:
                _err(src, n, f"'{p}': say the corbels once")
            got, p = (_block(src, n, m[2]) if m[2] else 'yes'), part
        out.append(p)
    return got, ', '.join(out) if got else value


LIST = r'\d+(?:\s*(?:,\s*and|,|\band\b)\s*\d+)*'
STAGES = r'(?:in )?(?:(\d+) )?stages,? of ([0-9+]+) rows?(?: each)?'   # 'in stages of 3+2+2 rows', 'in 4 stages of 3 rows'
FIRST = r'(?:with )?the first(?: stage)? (\d+)(?: blocks?)? (in|out)'      # 'the first 1 out'
STEPPING = r'(?:each )?stepping in ([0-9+]+)(?: blocks?)?'                # 'stepping in 1+2+1', 'stepping in 2'
CHAMFERS = r'(?:with )?chamfer(?:s|ed)? (?:of )?([0-9+]+)'                # 'chamfers 4+3+3+2'


def _join_stage_lists(value):
    """'in stages of 3, 2 and 2 rows' -> 'in stages of 3+2+2 rows' (and the
    lists after 'stepping in' and 'chamfers'): a list kept as one part of
    the line, its commas and 'and' its own."""
    return re.sub(rf'\b(stages,? of|stepping in|chamfer(?:s|ed)?(?: of)?)\s+({LIST})(?=\s*(?:rows?\b|blocks?\b|,|$))',
                  lambda m: f"{m[1]} {'+'.join(re.findall(r'[0-9]+', m[2]))}", value)


def read_stages(src, n, value):
    """A spire in stages: 'in stages of 3, 2 and 2 rows' (each stage a block
    in from the one under it, the first on the walls), 'in 4 stages of 3
    rows', 'the first 1 out' (or '2 in'), 'stepping in 1, 2' (each stage
    after the first, or one number for all) and 'chamfers 4, 3 and 2' (an
    octagon's, one a stage) -> ((rows, inset, chamfer) a stage, or () when
    the line has none; the line's other parts)."""
    got, rest = {}, []
    for p in _phrases(value):
        for key, pat in (('rows', STAGES), ('first', FIRST), ('step', STEPPING), ('chamfers', CHAMFERS)):
            m = re.fullmatch(pat, p)
            if m:
                if key in got:
                    _err(src, n, f"'{p}': say the spire's {'stages' if key == 'rows' else key} once")
                got[key] = m
                break
        else:
            rest.append(p)
    value = ', '.join(rest)
    if not got:
        return (), value
    if 'rows' not in got:
        _err(src, n, "say the spire's stages and their rows, like 'roof: spire, deepslate tiles, in stages of 3, 2 "
                     "and 2 rows'")
    many, rows = got['rows'][1], [int(r) for r in got['rows'][2].split('+')]
    if many:                                            # 'in 4 stages of 3 rows'
        if len(rows) > 1:
            _err(src, n, f"'{got['rows'][0]}': give the rows of each stage, or a number of stages of the same rows")
        rows = rows * int(many)
    if not rows or not all(1 <= r <= 12 for r in rows):
        _err(src, n, "a stage is 1 to 12 rows, like 'in stages of 3, 2 and 2 rows'")
    first = 0
    if 'first' in got:
        first = int(got['first'][1]) * (-1 if got['first'][2] == 'out' else 1)
        if first < -2:
            _err(src, n, "a spire's first stage stands at most 2 out from the walls")
    steps = [int(s) for s in got['step'][1].split('+')] if 'step' in got else [1]
    if len(steps) == 1:
        steps = steps * (len(rows) - 1)
    if len(steps) != len(rows) - 1:
        _err(src, n, f"say how far in each stage after the first steps, {len(rows) - 1} numbers, or one for all, "
                     f"like 'stepping in 1'")
    chamfers = [None] * len(rows)
    if 'chamfers' in got:
        chamfers = [int(c) for c in got['chamfers'][1].split('+')]
        if len(chamfers) != len(rows):
            _err(src, n, f"say a chamfer for each of the {len(rows)} stages, like 'chamfers {', '.join(['3'] * len(rows))}'")
    insets = [first]
    for s in steps:
        insets.append(insets[-1] + s)
    return tuple(zip(rows, insets, chamfers)), value


def _deck_spire(src, n, value):
    """A spire on a flat roof's deck, and the drum under it: 'spire of
    deepslate tiles', '12 wide spire', 'drum 14 tall' -> {spire, spire_block,
    spire_wide, drum, rest: the line's other parts}, or None when the line
    has no flat roof or no spire on it."""
    value = re.sub(r'\s+on (?:an? )?((?:\d+[- ](?:tall|high) )?drum\b)', r', \1', value)   # 'spire on a drum 4 tall'
    parts = _phrases(value)
    flat = any(p in ('flat', 'flat roof') for p in parts)
    got, rest = {}, []
    for p in parts:
        m = re.fullmatch(r'(?:an? |with an? )?(?:(\d+)[- ]wide )?(?:(.+?) )?(?:spire|cone|steeple)'
                         r'(?: of (.+?))?(?: (\d+) wide)?', p)
        d = re.fullmatch(r'(?:on |with )?(?:an? )?(?:(\d+)[- ](?:tall|high) )?drum(?: (\d+) (?:tall|high))?', p)
        t = re.fullmatch(r'(?:the )?(?:drum )?(\d+)(?: blocks?)? thick(?: drum)?', p)
        b = re.fullmatch(r'(?:with )?(?:a )?belfry(?: openings?)?(?: (\d+) wide(?: (?:by|and|x) (\d+) (?:tall|high))?)?', p)
        part = re.fullmatch(r'(?:the )?(belfry sills?|belfry heads?|belfry lintels?|drum foot|drum band|drum corners?)'
                            r' (?:of|in) (.+)|(?:an? )?(.+?) (belfry sills?|belfry heads?|belfry lintels?|drum foot|'
                            r'drum band|drum corners?)', p)
        if b:
            if not (b[1] and b[2]):
                _err(src, n, f"'{p}': say how wide and tall each opening is, like 'belfry openings 2 wide by 8 tall'")
            got['belfry'] = (int(b[1]), int(b[2]))
            continue
        if part:
            which = (part[1] or part[4]).removesuffix('s').replace('lintel', 'head').replace(' ', '_')
            got[which if which.startswith('belfry') else {'drum_corner': 'drum_corners'}.get(which, which)] = \
                _block(src, n, part[2] or part[3])
            continue
        if m and (flat or m[2] or m[3]) and 'spire' not in got:
            words = m[2] or m[3]
            got.update(spire=True, spire_block=words and roof_block(src, n, words) or None,
                       spire_wide=int(m[1] or m[4] or 0))
        elif d:
            if not (d[1] or d[2]):
                _err(src, n, "say how tall the drum is, like 'drum 14 tall'")
            got['drum'] = int(d[1] or d[2])
        elif t:
            got['drum_thick'] = int(t[1])
        else:
            rest.append(p)
    if 'drum_thick' in got and 'drum' not in got:
        _err(src, n, "only a drum is a number of blocks thick on the roof line: write it like 'spire, drum 14 tall, 2 thick'")
    if not 1 <= got.get('drum_thick', 1) <= 3:
        _err(src, n, "a drum's walls are 1 to 3 blocks thick")
    if any(k in got for k in ('belfry', 'belfry_sill', 'belfry_head', 'drum_foot', 'drum_band', 'drum_corners')) \
            and 'drum' not in got:
        _err(src, n, "the belfry openings and the drum's rings are in a drum: add one, like 'spire, drum 14 tall, "
                     "belfry openings 2 wide by 8 tall'")
    if ('belfry_sill' in got or 'belfry_head' in got) and 'belfry' not in got:
        _err(src, n, "the sills and heads go with belfry openings: add them, like 'belfry openings 2 wide by 8 tall'")
    if 'drum' in got and 'spire' not in got:
        _err(src, n, "the drum carries a spire: add one, like 'roof: flat, stone bricks, parapet, spire, drum 14 tall'")
    return {**got, 'rest': ', '.join(rest)} if got else None


def roof_block(src, n, block):
    """A roof's block in plain words ('oak', 'deepslate tiles') -> its stairs
    block; the game must have slabs of it too."""
    stairs = _stair_block(src, n, block)
    if stairs.replace('_stairs', '_slab') not in PALETTE:     # every style needs both
        both = [k[:-7] for k in PALETTE if k.endswith('_stairs') and k[:-7] + '_slab' in PALETTE]
        same = [k for k in both if k.startswith(stairs[:-7] + '_')]   # 'stone' -> 'stone brick'
        _err(src, n, f"there are no slabs of '{block}': a roof is made of stairs and slabs."
                     f"{_hint(stairs[:-7], same or both).replace('_', ' ')}")
    return stairs


# ------------------------------------------------------------------ building
def _roof_on(w, box, roof, keep_out=lambda x, z: False, along_x=None):
    """Any roof style, by one rule: rings (or, for a shed or flat roof,
    rows from front to back) of stairs that climb one block per block
    inward, from a one-block overhang (none with a parapet, whose edge row
    is the walls' block; none when flush, the rows over the walls as high
    as with one). Over a floor under the roof (`box.lid`), a flat roof's
    deck is that floor's top row, with only the parapet over the walls. A shed climbs one block for every two, stairs
    and slabs in turn; a flat roof doesn't climb and is all slabs; an odd
    gable or hip span gets slabs on the ridge. Wherever a row passes over
    a wall, the wall is filled up to it. Nothing goes in a column where
    keep_out(x, z), and along_x=True runs the ridge along x whatever the
    box's shape (a wing's roof runs out from the box and stops at it)."""
    if along_x is None:                                 # as the file says, else along the longer side
        along_x = roof.style in ('shed', 'flat') or roof.ridge == 'x' or not roof.ridge and box.width >= box.depth
    roof.ridge_along = 'x' if along_x else 'z'
    # u runs along the ridge, v across it (from the low front side up).
    u0, u1 = (box.x0, box.x1) if along_x else (box.z0, box.z1)
    v0, v1 = (box.z0, box.z1) if along_x else (box.x0, box.x1)
    up, down, right, left = ('+z', '-z', '+x', '-x') if along_x else ('+x', '-x', '+z', '-z')
    hip, shed, flat = roof.style == 'hip', roof.style == 'shed', roof.style == 'flat'
    turned = shed and roof.high == 'front'              # high at the front: the rows from the back up
    if turned:
        up, down = down, up
    one_way = shed or flat                              # rows from front to back, no ridge
    cap = roof.block.replace('_stairs', '_slab')        # on the ridge, a flat roof, a shed's half rows
    if roof.full_ridge and not one_way:                 # 'full ridge': its ridge of full blocks
        cap = {v: k for k, v in STAIRS_FOR.items()}.get(roof.block, cap)

    def past(x, z):                                     # outside a flush side's wall
        f = roof.flush
        return ('left' in f and x < box.x0 or 'right' in f and x > box.x1 or
                'front' in f and z < box.z0 or 'back' in f and z > box.z1)

    def at(u, y, v):
        v = v0 + v1 - v if turned else v
        return (u, y, v) if along_x else (v, y, u)

    steps = {}                                          # (u, v): the crow step's y, a block over the gable
    tops = {}                                           # (x, z): the roof's top row there, for a solid roof
    lidded = flat and bool(box.lid)                     # the deck is the floor under the roof: only the parapet

    def put(u, y, v, name, **props):
        x, _, z = at(u, y, v)
        if keep_out(x, z) or past(x, z) or (roof.crow or roof.gable_walls) and not u0 <= u <= u1:   # no verge
            return
        on_wall = (u in (u0, u1) and v0 <= v <= v1) or (v in (v0, v1) and u0 <= u <= u1)
        if lidded and not (roof.parapet and on_wall):
            return
        gable = (roof.crow or roof.gable_walls) and u in (u0, u1) and v0 <= v <= v1
        if roof.parapet and on_wall or gable:           # the walls go on up one block
            name, props = box.walls_of(box.storeys - 1), {}
        if gable and roof.crow:
            steps[(u, v)] = max(steps.get((u, v), y), y)
        w.put(*at(u, y, v), name, **props)
        tops[(x, z)] = max(tops.get((x, z), y), y)
        if on_wall:
            for yy in range(box.top + 1, y):            # the wall under it, filled up round a window
                if not w.get(*at(u, yy, v)):
                    w.put(*at(u, yy, v), box.walls_of(box.storeys - 1))

    eave = not roof.parapet                             # the overhang, but on the sides flush
    ulo, uhi, vlo, vhi, k = u0 - eave, u1 + eave, v0 - eave, v1 + eave, 0
    full = {s: b for b, s in STAIRS_FOR.items()}.get(roof.block, roof.block)   # under a steep roof's stairs
    low = roof.pitch == 'low'

    def rise(k):                                        # row k's height: a shed climbs half as fast,
        if roof.pitch == 'low':                         # a low roof: half as fast, from a row over the walls
            return k // 2 + 1
        return (k * (1 + (roof.pitch == 'steep')) + shed) // (1 + shed)   # a steep roof twice as fast

    while vlo <= vhi and ulo <= uhi:
        lift = roof.eaves_up and not flat               # the eaves a row over the walls' top
        y = box.top + (1 if flat else rise(k)) + lift
        under = range(box.top + 1 + rise(max(k - 1, 0)) + (lift if k else 0), y)   # filled with full blocks, up from the row below
        row = [(u, vlo, None if flat or rise(k) == rise(k + 1) else up) for u in range(ulo, uhi + 1)]   # level: slabs
        if vlo == vhi and not one_way:                  # the ridge: a slab
            row = [(u, vlo, None) for u in range(ulo, uhi + 1)]
        elif not one_way:
            row += [(u, vhi, down) for u in range(ulo, uhi + 1)]
        if hip and vlo < vhi:                           # the sloping ends
            row += [(u, v, f) for u, f in ((ulo, right), (uhi, left)) for v in range(vlo + 1, vhi)]
        if low:                                         # slabs on a level ring, full blocks where the next climbs
            row = [(u, v, None if rise(k) == rise(k + 1) or vlo == vhi and not roof.full_ridge else 'full')
                   for u, v, _ in row]
        for u, v, facing in row:
            if facing == 'full':
                put(u, y, v, full)
                continue
            put(u, y, v, cap if not low or vlo == vhi else roof.block.replace('_stairs', '_slab'),
                **({'half': 'bottom'} if low else {})) if facing is None else \
                put(u, y, v, roof.block, facing=facing)
            for yy in under:
                put(u, yy, v, full)
        roof.ridge_y = box.top if lidded else y         # with a floor under the roof, its top row is the deck
        vlo, vhi, k = vlo + 1, vhi - (not one_way), k + 1
        ulo, uhi = ulo + hip, uhi - hip
    for (u, v), y in steps.items():                     # each step a block above the gable
        w.put(*at(u, y + 1, v), roof.crow_block or box.walls_of(box.storeys - 1))
    if roof.solid and not flat:
        fill_solid(w, tops, box.top + 1, full)


def corbel_eaves(w, box, roof):
    """`eaves on stone brick corbels`: under each eave stair standing just
    outside a wall along the ridge (or every wall, a hip), an upside-down
    stair of the corbels' block stepping up to the wall."""
    stairs = STAIRS_FOR.get(roof.eave_corbels, roof.eave_corbels + '_stairs')
    sides = {'front': (0, -1), 'back': (0, 1), 'left': (-1, 0), 'right': (1, 0)}
    eaves = ('front', 'back') if roof.ridge_along == 'x' else ('left', 'right')
    for side, (dx, dz) in sides.items():
        if side in roof.flush or roof.style == 'gable' and side not in eaves:
            continue
        cells = [(x, box.z0 if dz < 0 else box.z1) for x in range(box.x0, box.x1 + 1)] if dz else \
                [(box.x0 if dx < 0 else box.x1, z) for z in range(box.z0, box.z1 + 1)]
        facing = {(0, -1): '+z', (0, 1): '-z', (-1, 0): '+x', (1, 0): '-x'}[(dx, dz)]
        for x, z in cells:
            ox, oz = x + dx, z + dz
            for y in (box.top, box.top + 1):
                got = w.get(ox, y, oz)
                if got is not None and got.name == roof.block and w.get(ox, y - 1, oz) is None:
                    w.put(ox, y - 1, oz, stairs if stairs in PALETTE else roof.eave_corbels,
                          **({'facing': facing, 'half': 'top'} if stairs in PALETTE else {}))
                    break


def dress_gables(w, box, roof, wall):
    """A gable end's post up its middle under the ridge (`dark oak log gable
    posts`), and a small window either side of it, 2 tall, under the slope
    (`gable windows at the right`)."""
    along_x = roof.ridge_along == 'x'
    v0, v1 = (box.z0, box.z1) if along_x else (box.x0, box.x1)
    mid = (v0 + v1) // 2
    ends = {'left': box.x0, 'right': box.x1} if along_x else {'front': box.z0, 'back': box.z1}

    def at(u, y, v):
        return (u, y, v) if along_x else (v, y, u)
    for side, u in ends.items():
        if roof.gable_post:
            for y in range(box.top + 1, roof.ridge_y):
                have = w.get(*at(u, y, mid))
                if have is not None and have.name == wall:
                    w.put(*at(u, y, mid), roof.gable_post, axis='y')
        if side in roof.gable_windows:
            top = roof.ridge_y - 1                      # the roof over the cells beside the middle
            for v in (mid - 1, mid + 1):
                for y in (top - 2, top - 1):
                    have = w.get(*at(u, y, v))
                    if have is not None and have.name == wall:
                        w.put(*at(u, y, v), 'glass_pane', axis='z' if along_x else 'x')


def fill_solid(w, tops, y0, block):
    """A solid roof: in each column (x, z) of `tops` ({(x, z): the roof's
    top row there}), every empty cell from y0 up to under that row filled
    with `block` (the roof's full block), so no attic is left inside."""
    for (x, z), top in sorted(tops.items()):
        for y in range(y0, top):
            if not w.get(x, y, z):
                w.put(x, y, z, block)


def build_roof(w, box, roof, keep_out=lambda x, z: False):
    """The roof on the box's top storey (a jettied one's, as far out as it
    sticks; a corbelled deck's, a block further all round), none where
    keep_out(x, z) (over a cross wing)."""
    top = box.storey_box(box.storeys - 1)
    if top.shape:                                       # round or an octagon (plan.py)
        _roof_on_plan(w, box, top, roof)
        ring = [(x, z) for x, z, _ in plan_rim(top)]
        raise_parapet(w, ring, top.top + 1, roof.parapet_rows, box.walls_of(box.storeys - 1))
        if roof.crenellated:
            crenellate(w, top, top.top + 1 + roof.parapet_rows, box.walls_of(box.storeys - 1), parity=roof.merlons)
        if roof.coping:
            cope(w, ring, top.top + 1, coping_slab(roof.coping, box.walls_of(box.storeys - 1)), roof.parapet_rows + 1)
        return
    deck = corbel_out(w, top, roof, box.walls_of(box.storeys - 1)) if roof.corbel else \
        corbel_course(w, top, roof.parapet_corbels, box.walls_of(box.storeys - 1), keep_out) if roof.parapet_corbels else top
    if roof.style == 'spire' and roof.stages:          # over a floor under the roof, from its top row
        _stages_on(w, deck, roof, deck.top + (0 if box.lid else 1))
    elif roof.style == 'spire':
        _spire_on(w, deck, roof)
    else:
        _roof_on(w, deck, roof, keep_out)
    if roof.style == 'gable' and (roof.gable_post or roof.gable_windows):
        dress_gables(w, deck, roof, box.walls_of(box.storeys - 1))
    if roof.eave_corbels:                              # under the eaves, along the walls under them
        corbel_eaves(w, deck, roof)
    if roof.style == 'spire':
        top_with(w, roof, spire_top_cells(w, deck.x0, deck.x1, deck.z0, deck.z1, roof.ridge_y), roof.ridge_y)
    elif roof.style == 'gable' and roof.ridge_beam:    # under the ridge's slabs, where nothing is
        y = roof.ridge_y
        for (x, yy, z), blk in list(w.items()):
            if yy == y and blk.name.endswith('_slab') and w.get(x, y - 1, z) is None and \
                    deck.x0 - 2 <= x <= deck.x1 + 2 and deck.z0 - 2 <= z <= deck.z1 + 2:
                w.put(x, y - 1, z, roof.ridge_beam)
    elif roof.style == 'hip' and roof.topped:          # a pyramid's point: its top a full block, the finial on it
        y = max(yy for (x, yy, z), _ in w.items() if deck.x0 - 1 <= x <= deck.x1 + 1 and deck.z0 - 1 <= z <= deck.z1 + 1)
        cells = spire_top_cells(w, deck.x0, deck.x1, deck.z0, deck.z1, y)
        full = roof.block.replace('_stairs', '').replace('_slab', '')
        full = full + 's' if full + 's' in PALETTE and full not in PALETTE else full
        for x, z in cells:
            w.put(x, y, z, full if full in PALETTE else roof.block)
        top_with(w, roof, cells, y)
    ring = [c for c in rim(deck) if not keep_out(*c)]
    if roof.parapet:
        raise_parapet(w, ring, deck.top + 1, roof.parapet_rows, box.walls_of(box.storeys - 1))
    if roof.crenellated:
        crenellate(w, deck, deck.top + 1 + roof.parapet_rows, box.walls_of(box.storeys - 1), keep_out,
                   roof.merlons)                         # on the parapet
    if roof.coping:
        cope(w, ring, deck.top + 1, coping_slab(roof.coping, box.walls_of(box.storeys - 1)), roof.parapet_rows + 1)
    if roof.pinnacles:
        pinnacle(w, deck, deck.top + 1, roof, box.walls_of(box.storeys - 1), keep_out)
    if roof.spire:
        build_deck_spire(w, top, roof, box.walls_of(box.storeys - 1))


def corbel_out(w, top, roof, walls):
    """A deck stepping out a block all round: a ring of its block outside
    the walls' top row (the deck's edge), on a course of upside-down stairs
    of it under that, as the greymantle castle's `parts.course` -> the box
    the parapet stands round."""
    block = roof.corbel_block or walls
    stairs = STAIRS_FOR.get(block, block if block.endswith('_stairs') else block + '_stairs')
    big = dataclasses.replace(top, x0=top.x0 - 1, z0=top.z0 - 1, width=top.width + 2, depth=top.depth + 2)
    for x in range(big.x0, big.x1 + 1):
        for z in range(big.z0, big.z1 + 1):
            if x in (big.x0, big.x1) or z in (big.z0, big.z1):
                w.put(x, top.top, z, block)
                if stairs in PALETTE:
                    facing = '+z' if z == big.z0 else '-z' if z == big.z1 else '+x' if x == big.x0 else '-x'
                    w.put(x, top.top - 1, z, stairs, facing=facing, half='top')
    return big


def corbel_course(w, top, corbels, walls, keep_out=lambda x, z: False):
    """A parapet standing a block out on corbels: a course of upside-down
    stairs of `corbels` ('yes': the walls') a block outside the walls' top
    row, facing in, as the greymantle castle's `parts.machicolation`,
    none where something stands already or keep_out(x, z) -> the box the
    parapet stands round, a block bigger all round."""
    block = walls if corbels == 'yes' else corbels
    stairs = STAIRS_FOR.get(block, block if block.endswith('_stairs') else block + '_stairs')
    big = dataclasses.replace(top, x0=top.x0 - 1, z0=top.z0 - 1, width=top.width + 2, depth=top.depth + 2)
    for x, z in rim(big):
        if keep_out(x, z) or w.get(x, top.top, z):
            continue
        facing = '+z' if z == big.z0 else '-z' if z == big.z1 else '+x' if x == big.x0 else '-x'
        w.put(x, top.top, z, *((stairs,) if stairs in PALETTE else (block,)),
              **({'facing': facing, 'half': 'top'} if stairs in PALETTE else {}))
    return big


def deck_spire_square(top, roof):
    """Where a spire on a flat roof's deck stands -> (x0, z0, width): in the
    middle of the top storey, as wide as the line says or the deck less the
    parapet and a walk of one round it."""
    d = roof.spire_wide or min(top.width, top.depth) - 4
    return top.x0 + (top.width - d) // 2, top.z0 + (top.depth - d) // 2, d


def check_deck_spire(top, roof, fail):
    """A spire on a deck stands inside the parapet (or the deck's edge), and is 2 wide or more."""
    room = min(top.width, top.depth) - 2
    if roof.spire and not 2 <= deck_spire_square(top, roof)[2] <= room:
        fail('roof', f"the spire stands on the deck, inside its edge: make it 2 to {room} wide"
             if room >= 2 else "the deck is too small for a spire: make the box wider")
    if roof.spire and roof.stages:
        x0, z0, d = deck_spire_square(top, roof)
        check_stages(Box(d, d, 1, x0=x0, z0=z0), roof.stages, fail)
    if roof.belfry:
        wide, tall = roof.belfry
        d = deck_spire_square(top, roof)[2]
        if not 1 <= wide <= d - 4:
            fail('roof', f"the belfry openings stand clear of the drum's corners: make them 1 to {d - 4} wide")
        if tall + 3 + bool(roof.belfry_head) > roof.drum:
            fail('roof', f"the belfry openings, 2 rows over the drum's foot, fit under its top row: make them at most "
                         f"{roof.drum - 3 - bool(roof.belfry_head)} tall")
    if roof.spire and roof.drum and 2 * roof.drum_thick >= deck_spire_square(top, roof)[2] - 1:
        fail('roof', f"the drum's walls leave no room inside it: make them thinner than "
                     f"{(deck_spire_square(top, roof)[2] - 1) // 2} blocks")


def build_deck_spire(w, top, roof, walls):
    """A spire on the deck: on a drum of hollow wall, a block thick (or `drum_thick`), `drum`
    rows from the deck (the deck under it solid), or on the deck itself;
    a spire of any width, even ones ending in a top of 2 x 2."""
    x0, z0, d = deck_spire_square(top, roof)
    y = roof.ridge_y                                    # the deck's slabs
    if roof.drum:                                       # its walls drum_thick blocks in from its face
        t = roof.drum_thick
        ring = [(x, z) for x in range(x0, x0 + d) for z in range(z0, z0 + d)
                if min(x - x0, x0 + d - 1 - x, z - z0, z0 + d - 1 - z) < t]
        for x, z in ring:
            w.fill(x, y, z, x, y + roof.drum, z, walls)
        dress_drum(w, x0, z0, d, y + 1, y + roof.drum, roof)
        y += roof.drum
    deck, roof.ridge_y = roof.ridge_y, 0
    on = Roof('spire', roof.spire_block, solid=roof.solid, ring_rows=roof.ring_rows, stages=roof.stages,
              topped=roof.topped)
    under = Box(d, d, 1, x0=x0, z0=z0, base=y)          # its top row y: the spire starts above it
    _stages_on(w, under, on, under.top + 1) if on.stages else _spire_on(w, under, on)
    top_with(w, on, spire_top_cells(w, x0, x0 + d - 1, z0, z0 + d - 1, on.ridge_y), on.ridge_y)
    roof.finial_top = on.finial_top
    roof.ridge_y, roof.spire_top = deck, on.ridge_y


def dress_drum(w, x0, z0, d, y0, y1, roof):
    """A drum's corners, rings and belfry openings, its rows y0..y1 on the
    square d wide at (x0, z0): the corner columns, then the ring round its
    face in its lowest row and in its top row; then in the middle of each
    face an opening (wide, tall) from 2 rows over its foot, through the
    drum's thickness, a slab sill under it and a head block over it."""
    x1, z1 = x0 + d - 1, z0 + d - 1
    rim = [(x, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1) if x in (x0, x1) or z in (z0, z1)]
    if roof.drum_corners:
        for x in (x0, x1):
            for z in (z0, z1):
                w.fill(x, y0, z, x, y1, z, roof.drum_corners)
    for y, block in ((y0, roof.drum_foot), (y1, roof.drum_band)):
        if block:
            w.put_cells(rim, y, block)
    if not roof.belfry:
        return
    wide, tall = roof.belfry
    a = (d - 1) // 2 - (wide - 1) // 2                 # the opening's first column along each face
    sill = coping_slab(roof.belfry_sill, roof.belfry_sill) if roof.belfry_sill else ''
    for i in range(a, a + wide):
        for fx, fz, dx, dz in ((x0 + i, z0, 0, 1), (x1 - i, z1, 0, -1), (x0, z1 - i, 1, 0), (x1, z0 + i, -1, 0)):
            for k in range(roof.drum_thick):
                for y in range(y0 + 2, y0 + 2 + tall):
                    w.remove(fx + dx * k, y, fz + dz * k)
            if sill:
                w.put(fx, y0 + 1, fz, sill, **({'half': 'bottom'} if sill.endswith('_slab') else {}))
            if roof.belfry_head:
                w.put(fx, y0 + 2 + tall, fz, roof.belfry_head)


def deck_roof_area(w, top, roof):
    """Where a roof on the deck stands -> a box of the top storey's shape:
    the largest rectangle of the deck inside the parapet (the box itself
    when the parapet stands out on corbels) with nothing standing on it in
    the row over the deck, a tower's top or a stair head."""
    inset = 0 if roof.parapet_corbels else 1
    x0, x1, z0, z1, y = top.x0 + inset, top.x1 - inset, top.z0 + inset, top.z1 - inset, roof.ridge_y + 1
    free = [[not w.get(x, y, z) for x in range(x0, x1 + 1)] for z in range(z0, z1 + 1)]
    best = None
    for a in range(len(free)):                          # rows a..b, columns c..d, all free
        cols = [True] * len(free[0])
        for b in range(a, len(free)):
            cols = [c and f for c, f in zip(cols, free[b])]
            run = 0
            for d, ok in enumerate(cols + [False]):
                if ok:
                    run += 1
                    continue
                if run and (best is None or run * (b - a + 1) > best[0]):
                    best = (run * (b - a + 1), x0 + d - run, z0 + a, run, b - a + 1)
                run = 0
    if best is None:
        return None
    _, x, z, wide, deep = best
    return dataclasses.replace(top, x0=x, z0=z, width=wide, depth=deep)


def build_deck_roof(w, top, roof, fail):
    """A hip or gable roof on the deck, inside its parapet, flush and at
    the normal pitch: its first ring on the deck's row over its edge, as a roof on a
    box whose walls stop at the deck (see deck_roof_area)."""
    area = deck_roof_area(w, top, roof)
    if area is None or min(area.width, area.depth) < 2:
        fail('roof', "the deck has no room inside the parapet for a roof: leave it out")
    lid = dataclasses.replace(area, rows=1, base=roof.ridge_y)   # its top row the deck's
    on = Roof(roof.deck_roof, roof.deck_roof_block, pitch='normal', flush=('front', 'back', 'left', 'right'),
              solid=roof.solid)
    _roof_on(w, lid, on)
    roof.deck_roof_top = on.ridge_y


def rim(box):
    """The (x, z) of a square box's outer ring."""
    return [(x, z) for x in range(box.x0, box.x1 + 1) for z in range(box.z0, box.z1 + 1)
            if x in (box.x0, box.x1) or z in (box.z0, box.z1)]


def coping_slab(coping, walls):
    """A coping's slab: of the block said ('yes': the walls'), or the block itself when the game has no slab of it."""
    block = walls if coping == 'yes' else coping
    slab = STAIRS_FOR.get(block, '').replace('_stairs', '_slab')
    return slab if slab in PALETTE else block


def raise_parapet(w, ring, y, rows, block):
    """A parapet more than a row tall: on each column of its ring with its
    first row at y, `rows` rows of `block` in all."""
    for x, z in ring:
        if rows > 1 and w.get(x, y, z):
            w.fill(x, y + 1, z, x, y + rows - 1, z, block)


def cope(w, ring, y, slab, high=2):
    """A coping: on each column of a parapet's ring standing at row y, a
    slab on its top block, as many as `high` rows up (a merlon's, or the
    parapet's between them), as the greymantle castle's `parts.parapet`
    and `cap_merlons`. A column with nothing at y (a gap between merlons
    standing on a tower's rim) gets none."""
    for x, z in ring:
        if not w.get(x, y, z):
            continue
        top = y
        while top < y + high - 1 and w.get(x, top + 1, z):
            top += 1
        w.put(x, top + 1, z, slab, **({'half': 'bottom'} if slab.endswith('_slab') else {}))


def crenellate(w, box, y, block, keep_out=lambda x, z: False, parity=None):
    """Merlons on a parapet's ring at y: each corner, then every other block
    counted from the nearer corner of its wall, so every wall reads the same
    from either end (an even wall has a merlon or a gap 2 wide in its middle),
    as the greymantle castle's `parts.crenellate`. Round a plan, every
    other block of its ring, a merlon in the middle of each flat face."""
    if box.shape:
        mid = box.x0 + box.width // 2 + box.z0
        for x, z, _ in plan_rim(box):
            if (x + z - mid) % 2 == 0 and not keep_out(x, z):
                w.put(x, y, z, block)
        return
    for x in range(box.x0, box.x1 + 1):
        for z in range(box.z0, box.z1 + 1):
            if keep_out(x, z) or not (x in (box.x0, box.x1) or z in (box.z0, box.z1)):
                continue
            if parity in (2, 3):                        # on the site's even (odd) squares, and every corner
                d = 0 if x in (box.x0, box.x1) and z in (box.z0, box.z1) else x + z - parity
            elif parity is not None:                    # on the site's even (or odd) blocks along each wall
                d = (x if z in (box.z0, box.z1) else z) - parity
            else:
                d = min(x - box.x0, box.x1 - x) if z in (box.z0, box.z1) else min(z - box.z0, box.z1 - z)
            if d % 2 == 0:
                w.put(x, y, z, block)


def pinnacle(w, box, y, roof, walls, keep_out=lambda x, z: False):
    """A pinnacle on each corner of a parapet's ring round box, its first
    row y: the corner's wall carried up a row over the merlon, a block of
    roof.pinnacles on it (the walls' for 'yes'), and a lantern on that when
    roof.pinnacle_lanterns, as the greymantle keep's `parapet_ring`;
    `low` (roof.pinnacles_low) sets that block in the coping's row, the
    wall the merlon's height; the brazier's corner (roof.brazier) a hay
    bale there and a lit campfire on it, a signal fire."""
    top = y + roof.parapet_rows + (0 if roof.pinnacles_low else 1)   # the corner's last row of wall
    corners = {'front left': (box.x0, box.z0), 'front right': (box.x1, box.z0), 'back left': (box.x0, box.z1),
               'back right': (box.x1, box.z1)}
    for place, (x, z) in corners.items():
        if keep_out(x, z):
            continue
        w.fill(x, y, z, x, top, z, walls)
        if place == roof.brazier:
            w.put(x, top + 1, z, 'hay_block')
            w.put(x, top + 2, z, 'campfire', lit=True, facing='-z')
            continue
        w.put(x, top + 1, z, walls if roof.pinnacles == 'yes' else roof.pinnacles)
        if roof.pinnacle_lanterns:
            w.put(x, top + 2, z, 'lantern')


def check_spire(box, wing, fail, word='roof', what='box', stages=()):
    """A spire stands on a square of odd width (so it ends in a point; in
    stages, any width its stages fit), on a box with no wing so far."""
    if stages:
        check_stages(box, stages, fail, word)
    if box.width != box.depth:
        fail(word, f'a spire stands on a square: make the {what} as wide as it is deep '
                   f'({box.width} wide, {box.depth} deep)')
    if box.width % 2 == 0 and not stages:
        fail(word, f'a spire ends in a point over an odd width: make the {what} {box.width - 1} or '
                   f'{box.width + 1} wide')
    if wing:
        fail(word, "a spire can't cover a wing so far: put the spire on a tower, like "
                   "'tower: front left, 3 wide, 3 storeys, spire'")


def _roof_on_plan(w, box, b, roof):
    """A roof on a top storey b with a plan: a flat roof's slabs over the
    plan a block out all round (over the walls only, when flush), or with a
    parapet, the walls' block a row up round the ring and slabs inside it
    (over a floor under the roof, that floor is the deck: only the
    parapet); or a cone (see _cone_on)."""
    if roof.style == 'spire':                          # in stages over a floor under the roof, from its top row
        _stages_on(w, b, roof, b.top + (0 if box.lid else 1)) if roof.stages else _cone_on(w, b, roof)
        top_with(w, roof, spire_top_cells(w, b.x0, b.x1, b.z0, b.z1, roof.ridge_y), roof.ridge_y)
        if roof.cowl:
            build_cowl(w, roof, spire_top_cells(w, b.x0, b.x1, b.z0, b.z1, roof.ridge_y), roof.ridge_y)
        return
    y, walls = b.top + 1, box.walls_of(box.storeys - 1)
    ring = {(x, z) for x, z, _ in plan_rim(b)}
    if roof.parapet:
        w.put_cells(sorted(ring), y, walls)
        if not box.lid:
            w.put_cells(sorted(inside(b)), y, roof.block.replace('_stairs', '_slab'))
    elif not box.lid:
        w.put_cells(sorted(cells(b, 0 if roof.flush else 1)), y, roof.block.replace('_stairs', '_slab'))
    roof.ridge_along = 'x'
    roof.ridge_y = b.top if box.lid else y


def _cone_on(w, b, roof):
    """A spire over a plan, a cone: as a square spire (see _spire_on), its
    rings the plan's shape, each a block smaller all round: an eave a block
    out (none when flush), then over the walls two rows a ring, a full block
    under a stair facing in, to a point one block wide (on an even width,
    2 x 2)."""
    full = {s: k for k, s in STAIRS_FOR.items()}.get(roof.block, roof.block)
    tip = roof.block.replace('_stairs', '_wall')
    grow, y = (0 if roof.flush else 1), b.top + 1
    roof.ridge_along = 'x'
    y0 = y
    while True:
        here = cells(b, grow)
        if b.width + 2 * grow <= 2 or not cells(b, grow - 1):   # the point
            for x, z in sorted(here):
                w.put(x, y, z, full)
                w.put(x, y + 1, z, tip if tip in PALETTE else full)
            roof.ridge_y = y + 1
            if roof.solid:                              # filled under its rings, down to the walls' top
                fill_solid(w, {c: _column_top(w, c, y0, y + 1) for c in cells(b, 0)}, y0, full)
            return
        rows = 1 if grow > 0 else roof.ring_rows        # the eave, then two rows a ring (or as said)
        nxt = cells(b, grow - 1)
        for x, z in sorted(here - nxt):                 # this ring: what the next one leaves
            for yy in range(y, y + rows - 1):
                w.put(x, yy, z, full)
            w.put(x, y + rows - 1, z, roof.block, facing=inward(b, x, z))
        for x, z in sorted(nxt - cells(b, grow - 2)):   # backed by the next ring's blocks, no gap on a slant
            for yy in range(y, y + rows):
                w.put(x, yy, z, full)
        roof.ridge_y = y + rows - 1
        grow, y = grow - 1, y + rows


def _spire_on(w, box, roof):
    """A spire: square rings stepping in a block at a time, from an eave of
    stairs one block out all round (one row; none when flush), then over the walls two rows
    a ring, a full block of the roof's block under a stair facing in, to a
    point one block wide: a full block under the block's wall, if the game
    has one (deepslate tile wall), else another full block."""
    full = {s: b for b, s in STAIRS_FOR.items()}.get(roof.block, roof.block)
    tip = roof.block.replace('_stairs', '_wall')
    e = 0 if roof.flush else 1                          # flush: no eave, from the walls
    lo, hi, y, dz = box.x0 - e, box.x1 + e, box.top + 1, box.z0 - box.x0   # x across; z = x + dz
    roof.ridge_along = 'x'
    y0 = y
    while lo <= hi:
        rows = 1 if lo < box.x0 else roof.ring_rows     # the eave, then two rows a ring (or as said)
        for u in range(lo, hi + 1):
            for v in range(lo, hi + 1):
                if lo not in (u, v) and hi not in (u, v):
                    continue                            # inside the ring: hollow
                for yy in range(y, y + rows - 1):
                    w.put(u, yy, v + dz, full)
                if hi - lo <= 1:                        # the point (on an even width, 2 x 2)
                    w.put(u, y + rows - 1, v + dz, tip if tip in PALETTE else full)
                else:
                    w.put(u, y + rows - 1, v + dz, roof.block,
                          facing='+z' if v == lo else '-z' if v == hi else '+x' if u == lo else '-x')
        roof.ridge_y = y + rows - 1
        lo, hi, y = lo + 1, hi - 1, y + rows
    if roof.solid:                                      # filled under its rings, down to the walls' top
        square = [(x, z) for x in range(box.x0, box.x1 + 1) for z in range(box.z0, box.z1 + 1)]
        fill_solid(w, {c: _column_top(w, c, y0, roof.ridge_y + 1) for c in square}, y0, full)


def stage_cells(b, stage):
    """The cells (x, z) of a spire's stage over box b: b's plan pulled in by
    the stage's inset on every side (out, when less than 0), an octagon's
    corners cut by its chamfer."""
    _, k, chamfer = stage
    return shape_cells(b.shape, b.x0 + k, b.z0 + k, b.width - 2 * k, b.depth - 2 * k, chamfer)


def check_stages(b, stages, fail, word='roof'):
    """Each stage of a spire in stages is a block wide or more, and a chamfer
    is an octagon's, less than half its stage's width."""
    for i, (rows, k, chamfer) in enumerate(stages, 1):
        wide = min(b.width, b.depth) - 2 * k
        if wide < 1:
            fail(word, f"the spire's stage {i} would be {wide} wide: on {min(b.width, b.depth)} wide walls, "
                       f"fewer stages or less stepping in")
        if chamfer is not None and b.shape != 'octagon':
            fail(word, "only an octagon's stages have chamfers: leave them out, or say 'plan: octagon'")
        if chamfer is not None and not 0 <= 2 * chamfer < max(wide, 1):
            fail(word, f"the spire's stage {i} is {wide} wide: its chamfer is 0 to {max(wide - 1, 0) // 2}")


def _stages_on(w, b, roof, y):
    """A spire in stages over box b, from row y, as the greymantle Python
    builds the ward keep's and the enchanting tower's: each stage its plan's
    shape pulled in by its inset (an octagon cut by its chamfer), as many
    rows as it says, full blocks of the roof's block from its edge in to
    the next stage's ring, so each stage stands on the one under it (the
    last stage all over), its edge in its top row stairs facing in, but on
    a stage of 5 cells or fewer, full blocks. No point is added: the last
    stage is the top. Under a cowl (an oast's cone) it is a shell instead:
    each row its stage's cells, less those inside the ring of the row
    above, full blocks where the row above stands and stairs facing in
    where it steps in; the last row all full blocks, a ring under the
    cowl."""
    full = {s: k for k, s in STAIRS_FOR.items()}.get(roof.block, roof.block)
    roof.ridge_along = 'x'
    y0, cols = y, set()
    shapes = [stage_cells(b, st) for st in roof.stages] + [set()]
    if roof.cowl and not roof.solid:                    # an oast's cone under its cowl: a shell, row by row
        rows = [(i, here) for i, ((n, _, _), here) in enumerate(zip(roof.stages, shapes)) for _ in range(n)]
        for r, (i, here) in enumerate(rows):
            above = rows[r + 1][1] if r + 1 < len(rows) else here   # the last row: under the cowl, as wide
            k = roof.stages[i][1]
            sb = dataclasses.replace(b, x0=b.x0 + k, z0=b.z0 + k, width=b.width - 2 * k, depth=b.depth - 2 * k)
            for x, z in sorted(here - (above - plan_ring(above))):
                if (x, z) in above:
                    w.put(x, y, z, full)
                else:                                   # facing in; the sides first where both are as far
                    dx, dz = x + 0.5 - (sb.x0 + sb.width / 2), z + 0.5 - (sb.z0 + sb.depth / 2)
                    way = ('+x' if dx < 0 else '-x') if abs(dx) * sb.depth >= abs(dz) * sb.width else inward(sb, x, z)
                    w.put(x, y, z, roof.block, facing=way)
            roof.ridge_y = y
            y += 1
        return
    for i, (rows, k, _) in enumerate(roof.stages):
        here, nxt = shapes[i], shapes[i + 1]
        edge, hole = plan_ring(here), nxt - plan_ring(nxt)   # left hollow: inside the next stage's ring
        sb = dataclasses.replace(b, x0=b.x0 + k, z0=b.z0 + k, width=b.width - 2 * k, depth=b.depth - 2 * k)
        cols |= here
        for r in range(rows):
            top = r == rows - 1
            for x, z in sorted(here - hole):
                if top and (x, z) in edge and len(here) > 5:
                    w.put(x, y, z, roof.block, facing=inward(sb, x, z))
                else:
                    w.put(x, y, z, full)
            roof.ridge_y = y
            y += 1
    if roof.solid:                                      # filled under its stages, down to its first row
        fill_solid(w, {c: _column_top(w, c, y0, roof.ridge_y) for c in cols}, y0, full)


def top_with(w, roof, cells, y):
    """A finial: on the spire's top cells (x, z) in row y, its layers
    (roof.topped) one a row, bottom up, each a block in on every side from
    the one under it while it is wider than 2, else as wide."""
    if not roof.topped or not cells:
        return
    xs, zs = [c[0] for c in cells], [c[1] for c in cells]
    x0, x1, z0, z1 = min(xs), max(xs), min(zs), max(zs)
    for block in roof.topped:
        if x1 - x0 >= 2 and z1 - z0 >= 2:
            x0, x1, z0, z1 = x0 + 1, x1 - 1, z0 + 1, z1 - 1
        y += 1
        w.fill(x0, y, z0, x1, y, z1, block)
    roof.finial_top = y


def build_cowl(w, roof, cells, y):
    """An oast's cowl over a spire's top cells (row y): a ring of its block
    a row up round their middle, open in the middle and on the right (the
    vent), a cap of it over all; with a vane, a spruce fence post 2 high on
    the middle of the cap and an open spruce trapdoor at its top on the
    right, the blade."""
    xs, zs = [c[0] for c in cells], [c[1] for c in cells]
    x0, x1, z0, z1 = min(xs), max(xs), min(zs), max(zs)
    mx, mz = (x0 + x1) // 2, (z0 + z1) // 2
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if (x, z) not in ((mx, mz), (x1, mz)):
                w.put(x, y + 1, z, roof.cowl)
            w.put(x, y + 2, z, roof.cowl)
    roof.finial_top = y + 2
    if roof.vane:
        for k in (3, 4):
            w.put(mx, y + k, mz, 'spruce_fence')
        w.put(mx + 1, y + 4, mz, 'spruce_trapdoor', open=True, facing='-x')
        roof.finial_top = y + 4


def spire_top_cells(w, x0, x1, z0, z1, y):
    """The cells holding a block in row y over x0..x1, z0..z1: a spire's top."""
    return [(x, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1) if w.get(x, y, z)]


def _column_top(w, c, y0, y1):
    """The highest row from y0 to y1 holding a block in column c = (x, z); y0 when none."""
    return max((y for y in range(y0, y1 + 1) if w.get(c[0], y, c[1])), default=y0)
