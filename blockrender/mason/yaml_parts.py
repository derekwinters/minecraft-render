"""The parts of each Mason word's line, for the YAML form's structured
values.

A Mason line is a word and its parts, split by commas:

    windows: 2 per wall, glass panes, 2 tall, front at 3 and 8, arched

In the YAML form the same line may be a mapping of its parts, one key a
part, in the order the line says them:

    windows:
      per wall: 2
      block: glass panes
      tall: 2
      front: [3, 8]
      arched: yes

Each key is a part's own Mason words ('per wall', 'tall', 'belfry sills',
'topped with') and its value the rest of the part. PARTS lists, for each
word, its parts and how each is written on a Mason line: a template with
a slot for its value. A slot is

    {n}      a number                      'tall: 2'          <- '2 tall'
    {ns}     numbers: a YAML list          'front: [3, 8]'    <- 'front at 3 and 8'
    {t}      words                         'coping: polished diorite' <- 'polished diorite coping'
    {b}      a block                       'block: oak'       <- 'oak'
    {p}      a wall or corner              'wall: front and left'
    {then}   blocks bottom up: a list      'topped with: [iron blocks, beacons]'
    {each}   things in turn: a list        'goods: [barrels, hay]'    <- 'barrels and hay'
    {style}  a roof's style                'style: gable'
    {~re}    words matching a pattern

and `{name=kind}` names a slot, so a part with two values is a short
mapping: 'belfry: {wide: 2, tall: 8}' <- 'belfry openings 2 wide by 8
tall'. A template with no slot is a mark, 'yes' (and 'not arched' is
'arched: no'), or the value after its ' = ' ('foot: none' <- 'no foot').
A key whose name ends '[]' takes several parts in a row as a list
('crops: [wheat, carrots]'), and a group (path routes) takes a list of
mappings, each its own parts.

`phrases` turns a mapping's key and value back into the line's parts;
`split` turns a line into its parts, keys and values, for `to-yaml`, and
gives None when a line doesn't split back into the very same text (it is
then written as it is). Neither changes what a line means: the YAML form
is read as the Mason text it stands for.
"""
import re
from dataclasses import dataclass, field

from .reading import MasonError, _block
from .roof import ROOF_SAME_AS, ROOF_STYLES
from .doors import ARCHED
from .roof import CRENELLATED, CROW, VALLEY, SOLID
from .stairs import TO_ROOF, TURNING, WINDING
from .tower import CORBELLED, OUTSIDE, STANDING_OUT
from .walls import WEATHERED

YES, NO = ('yes', 'true'), ('no', 'false')

_SIDE = r'(?:front|back|left|right)'
_ONE = rf'(?:wing )?{_SIDE}(?: {_SIDE})?'
KINDS = {   # a slot's kind -> (its pattern, the words a list of it is joined with: '' for one value)
    'n': (r'\d+', ''),
    'ns': (r'\d+(?:(?:, | and )\d+)*(?!(?:, | and )\d+(?:, | and | at |$))', 'and'),   # not stopping mid-list
    't': (r'[^,]+?', ''),
    'b': (r'[^,]+?', ''),
    'p': (rf'(?:{_ONE}(?:(?:, | and ){_ONE})*(?: upstairs)?|every corner|both ends|each side|the front corners|middle)', ''),
    'then': (r'[^,]+?', 'then'),
    'each': (r'[^,]+?', 'each'),    # 'barrels and hay': no comma, the line's parts are split by them
    'style': ('(?:' + '|'.join(sorted((*ROOF_STYLES, *ROOF_SAME_AS), key=len, reverse=True)) + ')', ''),
}
_SLOT = re.compile(r'\{([^{}]*)\}')


def _is_block(words):
    try:
        _block('', 0, words)
        return True
    except MasonError:
        return False


def _and(items):
    """['3', '5', '8'] -> '3, 5 and 8'."""
    return ', '.join(items[:-1]) + ' and ' + items[-1] if len(items) > 1 else items[0]


def _join(items, joiner):
    return _and(items) if joiner == 'and' else ' and '.join(items) if joiner == 'each' else ' then '.join(items)


def _split(text, joiner):
    return re.split(r', | and ', text) if joiner == 'and' else text.split(' and ' if joiner == 'each' else ' then ')


@dataclass
class Alt:
    """One way a part is written: its template, compiled."""
    template: str
    fixed: str = ''                    # a template with no slot: the value it stands for
    slots: list = field(default_factory=list)   # (name or '', kind, pattern, joiner)
    pieces: list = field(default_factory=list)  # the template's words between its slots
    regex: re.Pattern = None

    def __post_init__(self):
        text = self.template
        if not _SLOT.search(text) and ' = ' in text:
            text, self.fixed = text.split(' = ')
        elif not _SLOT.search(text):
            self.fixed = self.fixed or 'yes'
        self.template = text
        out, last = '', 0
        for m in _SLOT.finditer(text):
            self.pieces.append(text[last:m.start()])
            out += re.escape(text[last:m.start()])
            name, _, kind = m[1].rpartition('=')
            if kind.startswith('~'):
                pattern, joiner = kind[1:], ''
            else:
                pattern, joiner = KINDS[kind]
            self.slots.append((name, kind, pattern, joiner))
            out += f'({pattern})'
            last = m.end()
        self.pieces.append(text[last:])
        self.regex = re.compile(out + re.escape(text[last:]) + r'(?=, |$)')

    def match(self, text, pos):
        """The part at `pos` of a line -> (where it ends, its value), or None."""
        m = self.regex.match(text, pos)
        if not m and not self.slots and self.fixed == 'yes' and text.startswith('not ', pos):
            m = self.regex.match(text, pos + 4)
            return (m.end(), 'no') if m else None
        if not m:
            return None
        values = []
        for (name, kind, pattern, joiner), got in zip(self.slots, m.groups()):
            if kind == 'b' and not _is_block(got):
                return None
            values.append(_split(got, joiner) if joiner else got)
        if not self.slots:
            return m.end(), self.fixed
        if self.slots[0][0]:
            return m.end(), {name: v for (name, *_), v in zip(self.slots, values)}
        return m.end(), values[0]

    def render(self, value):
        """A value -> the part's words, or None when the value isn't this
        way's: a mark takes yes or no, a slot of numbers a list, a named
        slot a mapping of its names."""
        if not self.slots:
            if value == self.fixed or self.fixed == 'yes' and value in YES:
                return self.template
            if self.fixed == 'yes' and value in NO:
                return 'not ' + self.template
            return None
        named = bool(self.slots[0][0])
        if named != isinstance(value, dict):
            return None
        values = [value.get(name) for name, *_ in self.slots] if named else [value]
        if named and set(value) != {name for name, *_ in self.slots}:
            return None
        out = self.pieces[0]
        for (name, kind, pattern, joiner), v, piece in zip(self.slots, values, self.pieces[1:]):
            if isinstance(v, list) != bool(joiner) or isinstance(v, list) and not v:
                return None
            out += (_join(v, joiner) if joiner else v) + piece
        got = self.match(out, 0)                       # read back as written: the slot's own words
        return out if got and got[0] == len(out) and got[1] == value else None


@dataclass
class Part:
    key: str
    alts: list
    many: bool = False                 # several parts in a row, a list
    group: list = None                 # a list of mappings, each of these parts
    starts: tuple = ()                 # the group's parts that start a new item

    def phrases(self, value):
        """A key's value -> the line's parts it stands for, or None."""
        if self.many:
            items = value if isinstance(value, list) else [value]
            got = [self.one(v) for v in items]
            return None if None in got else got
        got = self.one(value)
        return None if got is None else [got]

    def one(self, value):
        alts = sorted(self.alts, key=lambda a: bool(a.slots))   # a mark or fixed value first: 'none' isn't words
        return next((p for p in (a.render(value) for a in alts) if p is not None), None)


def P(key, *templates):
    many = key.endswith('[]')
    return Part(key.removesuffix('[]'), [Alt(t) for t in templates], many)


def G(key, parts, starts):
    return Part(key, [], group=parts, starts=starts)


def flag(words):
    """A mark the reader knows by these words: its key and template are the first."""
    return P(words[0], words[0])


WIDE, DEEP, TALL, THICK, LONG = P('wide', '{n} wide'), P('deep', '{n} deep'), P('tall', '{n} tall'), \
    P('thick', '{n} thick'), P('long', '{n} long')
LEFT, FRONT, BLOCK = P('left', '{n} from left'), P('front', '{n} from front'), P('block', '{b}')
COPING, MOVE = P('coping', '{t} coping'), P('move', '{t} of the middle')
CREN = P('crenellated', CRENELLATED[0], CRENELLATED[0] + ' {t}')
PARAPET = P('parapet', 'parapet', 'parapet {t}')
PITCH = P('pitch', 'pitch {~low|normal|steep}', 'pitch {~1/2|1|2}')   # a roof's by name or rise (roof.PITCHES); a patio's too

WINDOW_SIDES = {'front': 'at the front', 'back': 'at the back', 'left': 'on the left', 'right': 'on the right',
                'each side': 'on each side', 'each wall': ''}


def _window_sides():
    out = []
    for side, words in WINDOW_SIDES.items():
        listed = [f'{side} at {{ns}}', f'{side} at {{at=ns}} at rows {{rows=ns}}', f'{side} at {{at=ns}} at row {{row=n}}',
                  f'{side} at rows {{rows=ns}}', f'{side} at row {{row=n}}']
        out.append(P(side, *([f'{{~\\d+|none}} {words}'] if words else []), *listed))
        if words:
            out.append(P(f'{side} upstairs', f'{{~\\d+|none}} {words} upstairs', f'{side} at {{ns}} upstairs'))
    return out


DRUM_PARTS = ('belfry sills', 'belfry heads', 'drum corners', 'drum foot', 'drum band')
STEPS = [P('start', 'starting at {left=n} from left and {front=n} from front'), P('across', 'across {n} from front'),
         P('back', 'back {left=n} from left from {from=n} to {to=n} from front', 'back {n} from left'),
         P('then[]', r'{~(?:rising|falling) \d+|in a tunnel}', r'then {~\d+ to the [a-z ]+}')]

FURNITURE = [LEFT, FRONT, P('upstairs', 'upstairs'), P('storey', 'on storey {n}'), P('floor', 'floor +{n}'),
             P('facing', 'facing {~front|back|left|right}'), LONG, DEEP, P('high', '{n} high'),
             P('standing', 'standing'), P('lit', 'lit'), P('open', 'open'), P('upside down', 'upside down'),
             P('holding', 'holding {then}'), P('full of water', 'full of water'), P('topped with', 'topped with {each}'),
             P('times', '{n} times'), P('apart', '{n} apart'), P('going back', 'going back'),
             P('lying', 'lying {~front to back|left to right}'), P('water', 'water {n} deep'),
             P('roofed with', 'roofed with {b}'), P('on', 'on {b}'), P('loft', 'in the loft'), P('cellar', 'in the cellar'), P('thing', '{t}'), BLOCK]
PARTS = {   # each word's parts, in the order they are tried: the closer fits first
    'box': [WIDE, DEEP, P('tall per storey', '{n} tall per storey'), P('tall upstairs', '{n} tall upstairs'),
            P('tall at the top', '{n} tall at the top'), P('tall', '{n} tall', '{ns} tall')],
    'foundation': [P('type', '{~raised|sunk}', 'type {t}'), P('height', '{n} high', '{n} deep'), P('steps', '{b} steps'),
                   P('set into ground', 'set into the ground'), BLOCK],
    'storeys': [P('count', '{n}'), P('set back', 'set back {t}'), P('front', '{n} at the front')],
    'walls': [P('foot', '{t} at the foot', 'no foot = none'),
              P('band[]', '{block=t} band at {at=t}', '{block=t} band {high=n} high at {at=t}',
                '{block=t} band under {under=t}'),
              P('posts', '{block=t} posts every {every=n}', '{block=t} posts every {every=n} {where=t}'),
              P('battens', '{block=t} battens every {every=n}'),
              P('upstairs', '{t} upstairs'), P('open', 'open', 'open {t}'), P('buttresses', 'buttresses {t}'),
              P('band below the set-backs', 'band below the set-backs'),
              P('beam', '{t} beam', 'no beam = none'), P('battered', 'battered', 'battered {t}'), THICK,
              P('braced', 'braced with {t}'), P('tie beams', 'tie beams'), P('boarded above', 'boarded above with {t}'),
              flag(WEATHERED), P('corbels', 'on {t} corbels'), P('panels', 'panels recessed {t}'),
              P('plate', '{t} plate'), P('plinth', 'with a plinth = yes'), P('mixed with', 'mixed with {t}'), BLOCK],
    'corners': [P('upstairs', '{t} upstairs'), flag(STANDING_OUT), P('every other row', 'every other row'),
                P('every other', 'every other {n} rows'), P('from the foot', 'from the foot'),
                P('quoins', 'quoins', 'quoins {t}'), P('over the bands', 'over the bands'),
                P('none on the set-back tiers', 'none on the set-back tiers'),
                P('block', '{b}', '{~[a-z ]+ on [a-z ]+}')],
    'floor': [THICK, P('under the roof', 'under the roof', '{t} under the roof'), P('upstairs', '{t} upstairs'),
              P('inside the walls', 'inside the walls'), P('under the walls', '{b} under the walls'),
              P('lines', 'lines of {t}'), P('terraces', '{t} on the terraces'), BLOCK],
    'door': [WIDE, MOVE, flag(ARCHED), P('jambs', '{t} jambs'), P('head', '{t} head'), P('threshold', '{t} threshold'),
             P('torches', 'torches either side', 'torches {t}'), P('wall', '{p}'), BLOCK],
    'windows': [P('per wall', '{n} per wall'), P('per wall upstairs', '{n} per wall upstairs'),
                P('tall upstairs', '{n} tall upstairs'), P('up upstairs', '{n} up upstairs'), TALL,
                *[P(f'wide {w}', f'{{n}} wide {w}') for w in ('at the front', 'at the back', 'on the left', 'on the right',
                                                             'on each side')], WIDE, P('up', '{n} up'), P('open', 'open'),
                flag(ARCHED), P('behind the stairs too', 'behind the stairs too'), *_window_sides(),
                P('between the columns', 'between the columns', 'between the columns at rows {rows=ns}'),
                P('tower slits', 'slits in the towers at rows {ns}', 'slits in the towers at row {n}'),
                P('towers', 'in the towers at rows {ns}'),
                *[P(k, f'{k} {{tall=n}} tall {{where=t}} at {{at=ns}} at rows {{rows=ns}}',
                    f'{k} {{where=t}} at {{at=ns}} at rows {{rows=ns}}', f'{k} {{where=t}} at {{at=ns}}',
                    f'{k} {{tall=n}} tall {{where=t}} at {{at=ns}}') for k in ('open slits', 'slits')],
                P('shutters', 'shutters {t}'), P('sills', 'sills {t}'), P('pentice', 'pentice of {t}'),
                P('lintel', 'lintel of {t}'), BLOCK],
    'roof': [P('style', '{style}'), P('full ridge', 'full ridge'), P('gable posts', '{t} gable posts'), P('gable windows', 'gable windows at the {t}'), P('ridge', 'ridge {t}'), P('crenellated parapet', 'crenellated parapet'),
             PARAPET, CREN, PITCH, flag(VALLEY), P('flush', 'flush', 'flush {t}'), P('eaves on corbels', 'eaves on {b} corbels'), flag(SOLID),
             P(CROW[0], CROW[0], CROW[0] + ' {t}'), P('gable walls up', 'gable walls up'), P('corbelled', 'corbelled {t}'), P('corbels', 'on {t} corbels'),
             COPING, P('eaves', 'eaves {t}'), P('overhang', 'no overhang = none', 'overhang {t}'),
             P('high at', 'high at {t}'), P('shed on the wing', 'shed on the wing'), THICK,
             P('spire', 'spire', 'spire of {t}'), P('hip', 'hip of {t}'), P('drum', 'drum {n} tall'),
             P('belfry', 'belfry openings {wide=n} wide by {tall=n} tall'), *[P(k, '{t} ' + k) for k in DRUM_PARTS],
             P('corner pinnacles', 'corner pinnacles of {t}'), P('low pinnacles', 'low pinnacles'),
             P('ridge beam', 'ridge beam of {t}'),
             P('brazier', 'a brazier at the {t}'),
             P('stages', 'in stages of {ns} rows', 'in {count=n} stages of {rows=n} rows'),
             P('rows a ring', '{~1} row a ring', '{n} rows a ring'), P('first', 'the first {t}'),
             P('stepping in', 'stepping in {n}'), P('chamfers', 'chamfers {ns}'), P('topped with', 'topped with {then}'),
             BLOCK],
    'paths': [WIDE, P('edges', '{t} edges'), P('lantern posts', '{block=t} lantern posts every {every=n}'),
              G('routes', STEPS, ('start', 'across', 'back')), BLOCK],
    'passage': [WIDE, TALL, flag(ARCHED), P('portcullis', 'portcullis'), P('voussoirs', '{t} voussoirs'),
                P('keystones', '{t} keystones'), P('springers', '{t} springers'), P('teeth', '{t} teeth'),
                P('torches', 'torches either side = both', 'torches either side in front = front'), MOVE,
                P('fence gates', '{block=t} fence gates {in=n} in'), P('torch inside', 'a torch inside {in=n} in on the {side=~left|right}'),
                P('ceiling up to the floor', 'ceiling up to the floor'),
                P('face cleared below the corbels', 'the field face cleared below the corbels'),
                P('slits over the jambs', 'slits {tall=n} tall over the jambs at row {row=n}'),
                P('banners', '{colour=t} banners over the passage at row {row=n}'),
                P('machicolations', 'machicolations on {corbels=t} corbels at row {row=n}'), P('side', '{~back|left|right}')],
    'windmill': [P('base', 'base {across=n} across with chamfers of {chamfers=n}'), P('base tall', '{n} tall'), P('raised', 'raised {n}'),
                 P('skirt', 'skirt of {t}'), P('tower', 'tower {across=n} across with chamfers of {chamfers=n}'),
                 P('stepping in', 'stepping in to {across=n} across at row {row=n} on a course'),
                 P('band', '{t} band'), P('curb', '{t} curb'), P('floors at rows', 'floors at rows {ns}'),
                 P('windows', 'windows {tall=n} tall on the four faces of each storey'),
                 P('base windows', 'base windows on the {p}'), P('doors', 'doors {p}'), P('lintels', '{t} lintels'),
                 P('steps', '{t} steps'), P('cap', 'cap {wide=n} wide {deep=n} deep {tall=n} tall'),
                 P('cap walls', '{t} cap walls'), P('cap posts', '{t} cap posts'), P('cap deck', '{t} cap deck'),
                 P('cap roof', '{t} cap roof'), P('cap panes', 'panes in its sides {n} from the front'),
                 P('chimney', '{block=t} chimney {at=t} of the axis rising {rising=n}')],
    'sails': [P('count', '{n}'), LONG, P('cloth', 'cloth {wide=n} wide from {from=n} out'),
              P('hub in front of the cap', 'hub {n} in front of the cap'), P('turning', 'turning {t}'),
              P('stocks', '{t} stocks'), P('sailcloth', '{t} cloth'), P('lattice', '{t} lattice'), P('hub', '{t} hub')],
    'machinery': [P('upright shaft', '{block=t} upright shaft from row {from=n}'),
                  P('spur wheel at row', 'spur wheel at row {n}'), P('wallower', 'wallower under the windshaft'),
                  P('gears', '{t} gears'), P('brake wheel', '{block=t} brake wheel {behind=n} behind the axis'),
                  P('millstones', 'millstones {t} of the axis under a hopper chute'),
                  P('sack hoist', 'sack hoist {t} of the axis'), P('ladders[]', 'ladder at {t}'), P('posts', '{t} posts')],
    'lava house': [WIDE, DEEP, P('storeys', '{count=n} storeys of {rows=n} rows'), P('slabs', 'slabs {n} thick'),
                   P('band', '{t} band at the upper floor'), P('upper floor', '{t} upper floor'),
                   P('eaves course', '{t} eaves course'), P('door', '{block=t} double door {tall=n} tall at {at=n}'),
                   P('transom', '{t} transom'), P('window jambs', '{t} window jambs'), P('lintel', '{t} lintel'),
                   P('jambs', '{t} jambs'), P('lanterns on brackets', 'lanterns on brackets at {at=ns} at row {row=n}'),
                   P('windows', '{block=t} windows {tall=n} tall from row {row=n}'),
                   P('ground windows', 'ground windows at {ns}'), P('upper side windows', 'upper side windows at {~\\d+ to \\d+(?: and \\d+ to \\d+)*}'),
                   P('upper end windows', 'upper end windows at {~\\d+ to \\d+(?: and \\d+ to \\d+)*}'), P('heads', '{t} heads'),
                   P('lanterns', 'lanterns at {~\\d+ \\d+(?: and \\d+ \\d+)*}'),
                   P('stair', '{treads=t} stair on a {core=t} core along the back from {from=n}'), flag(('hipped roof',))],
    'keep': [WIDE, P('tiers', '{count=n} tiers of {rows=n} rows'), P('set back', 'set back {n} a tier'),
             P('storeys', 'storeys of {rows=n} rows on floors {thick=n} thick'), P('storey floors', '{t} storey floors'),
             P('walls', 'walls {n} thick'), P('pilasters', 'pilasters {wide=n} wide with panels recessed {recessed=n}'),
             P('trim', '{t} trim'), P('edge', '{t} edge'), P('heads', '{t} heads'), P('quoins', 'quoins every {n} rows'),
             P('foot', 'foot {n} high'),
             P('arrow slits', 'arrow slits {tall=n} tall at {at=each} from rows {rows=each}'),
             P('gothic windows', 'gothic windows {wide=n} wide {tall=n} tall {up=n} up reaching {reaching=n}'),
             P('windows[]', 'windows at {at=each} in tier {tier=n}'),
             P('newel stairs', 'newel stairs of {block=t} on a {newel=t} newel in the '
                               '{corner=~back left|back right|front left|front right} corner'),
             P('stair railing', '{t} stair railing'), flag(('glazed openings',)),
             P('walk doors[]', '{door=t} walk door at {face=~left|right|front|back} {at=n} in tier {tier=n}')],
    'keep gate': [WIDE, P('towers', 'towers {wide=n} wide {tall=n} tall'), P('wall', 'wall {n} tall'),
                  P('tower slits at rows', 'tower slits at rows {each}'), P('passage', 'passage {wide=n} wide {tall=n} tall'),
                  P('keystones', '{t} keystones'), P('springers', '{t} springers'),
                  P('portcullis', '{block=t} portcullis {in=n} in'), P('doors in', 'doors {n} in'),
                  flag(('torches either side',)), P('paving', '{t} paving'),
                  P('path', '{block=t} {wide=n} wide to the front')],
    'beacon spire': [P('drum', 'drum {tall=n} tall {in=n} in'), P('belfry openings', 'belfry openings {tall=n} tall at {at=each}'),
                     P('rows a ring', '{n} rows a ring'), P('top', '{block=t} top {wide=n} wide'),
                     P('beacons', 'beacons {n} wide'),
                     P('stile', 'stile through the belfry openings at {at=each} on the {face=~front|back|left|right}')],
    'enchanting tower': [WIDE, P('chamfers', 'chamfers of {n}'), P('storeys', '{count=n} storeys of {rows=n} rows'),
                         P('floors', 'floors {n} thick'), P('trim', '{t} trim'),
                         P('checkered floors', '{first=t} and {second=t} checkered floors'),
                         P('enchanting room', 'enchanting room {tall=n} tall under a {ceiling=t} ceiling'),
                         P('quoins', 'quoins every {every=n} rows from row {from=n}'),
                         P('windows', 'windows {tall=n} tall from row {row=n}'), P('sills on storeys', 'sills on storeys {each}'),
                         P('door head', '{t} door head'),
                         P('lantern posts', '{block=t} lantern posts {out=n} either side of the door'),
                         P('between posts', '{t} between posts'), P('caps', '{t} caps')],
    'bell spire': [P('stages', 'stages of {then} rows'), P('chamfers', 'chamfers {then}'),
              P('eaves', 'eaves {n} out'), P('bell chamber', 'bell chamber in the lowest {n} stages'),
              P('bell', 'bell {up=n} up on a {beam=t} beam'), P('lucarnes', '{t} lucarnes'), P('finial', '{then} finial')],
    'enchanting room': [flag(('table in the middle',)), P('ring', 'bookshelves in a ring of {n}'),
                        P('bookshelves', '{n} bookshelves'), P('corners', '{block=t} corners with {cluster=t}'),
                        flag(('candles on the side and back shelves',)), P('inlay', '{t} inlay round the table')],
    'winding stair': [P('from', 'round the walls from {cells=n} {side=~right|left} of the middle at the back going {going=~right|left}'),
                      P('rail kept off', 'rail kept off {n} in from the door'), P('treads', '{t} treads'),
                      P('landings', '{t} landings'), P('rails upstairs', '{t} rails upstairs'), P('rails', '{t} rails')],
    'lava strips': [P('rows', 'rows {wide=n} wide at {at=ns}'), LONG, P('from', 'from {n}'), flag(('cauldrons half full',)),
                    P('curb', '{t} curb'), P('railed with', 'railed with {t}'),
                    P('posts', '{block=t} posts with stalagmites {tall=n} tall')],
    'vault workshop': [WIDE, DEEP, P('walls', 'walls {n} tall'), P('storey', 'storey {n}'),
                       P('door', 'door {wide=n} wide at {at=n}'), P('windows', 'windows {tall=n} tall from row {row=n}'),
                       P('front windows', 'front windows at {each}'), P('back windows', 'back windows at {each}'),
                       P('left windows', 'left windows at {each}'), P('right windows', 'right windows at {each}'),
                       P('tie beams', 'tie beams at {each}'), P('lanterns', 'lanterns at {each}'), P('eaves', 'eaves {n}'),
                       flag(('torches by the door',)), P('trim', '{t} trim'), P('lintels', '{t} lintels'),
                       P('door head', '{t} door head'), P('beams', '{t} beams'), P('floor', '{t} floor'),
                       P('rails', '{t} rails')],
    'furnace bank': [P('furnaces', '{count=n} furnaces at {at=n} from {from=n}'), P('fuel', 'fuel at {n}'),
                     P('hand-over', 'hand-over at {~\\d+ \\d+}'), P('deposit barrel', 'deposit barrel at {~\\d+ \\d+}')],
    'golem vault': [P('chests', 'chests {n} high'), flag(('with spacers',)),
                    P('band', 'band {n} up'), P('cornice', 'cornice {n} up'),
                    P('under the house', 'under the house from {from=~\\d+ \\d+} to {to=~\\d+ \\d+}'),
                    *[P(f'{s_} run', f'{s_} run {{from=n}} to {{to=n}} holding {{holding=each}}',
                        f'{s_} run {{from=n}} to {{to=n}}') for s_ in ('left', 'front', 'right', 'back')],
                    P('corner posts', 'corner posts at {each}'), P('end posts', 'end posts at {each}'),
                    P('steps', 'steps at {each}'), P('strip', 'strip {from=n} to {to=n}'),
                    P('spine', 'spine across {across=n} from front {from=n} to {to=n} {high=n} high'),
                    P('spine front holding', 'spine front holding {each}'),
                    P('spine back holding', 'spine back holding {each}'),
                    P('vestibule wall', 'vestibule wall {at=n} from front {from=n} to {to=n}'),
                    P('vestibule stair', 'vestibule stair {at=n} from front {from=n} to {to=n} turning at {turning=n}'),
                    P('iron door', 'iron door at {n}'), P('lanterns', 'lanterns at {each}'), P('walls', '{t} walls')],
    'cliff dock': [LONG, P('cliff', 'cliff {n} high'), DEEP, P('water', 'water {n} deep'), P('reach', '{n} reach'),
                   P('rough face', 'rough face {n}'), P('seed', 'seed {n}')],
    'cliff stair': [WIDE, P('head', 'head at {n}'), P('flights', '{count=n} flights of {treads=n}'),
                    P('landings', 'landings {n} long'), P('foot', 'foot {n} long'), P('clear', '{n} clear')],
    'dock walk': [WIDE, P('from', 'from {n}'), P('deck', '{t} deck'), P('piles', '{block=t} piles every {every=n}'),
                  P('rail', '{block=t} rail from {from=n} to {to=n}'), P('gap', 'gap {from=n} to {to=n}'),
                  P('lantern posts', 'lantern posts at {each}')],
    'dock slips': [P('count', '{n}'), WIDE, P('fingers', 'fingers {n} wide'), LONG, P('boats in', 'boats in {each}'),
                   P('boats', 'boats {n} long')],
    'boathouse': [WIDE, DEEP, P('at', 'at {x=n} {z=n}'), P('stone rows', '{n} stone rows'),
                  P('timber rows', '{n} timber rows'), P('door', 'door {n} back'),
                  P('loading bay', 'loading bay {from=n} to {to=n}')],
    'hoist': [P('at', 'at {n}'), P('hook', 'hook {n} out')],
    'lettering': [P('text', '{t}'), P('letters', '{t} letters'), P('panel', 'on a {t} panel')],
    'arch bridge': [LONG, WIDE, P('walk', 'walk {n} over the water'), P('abutments', 'abutments {n} long'),
                    P('paving', '{t} paving'), P('kerbs', '{t} kerbs')],
    'drawn arches': [P('count', '{n}'), WIDE, P('piers', 'on piers {n} thick'), P('faces', '{t} faces'),
                     P('keystones', '{t} keystones'), P('jambs', '{t} jamb stairs')],
    'cutwaters': [P('up', '{n} over the water'), P('caps', '{t} caps'), P('footings', '{t} footings')],
    'wall buttresses': [P('every', 'every {n}'), P('from', 'from {n}'), P('steps', '{n} steps'), P('base', '{t} base'),
                        P('caps', '{t} caps')],
    'bridge posts': [P('lanterns', 'lanterns every {n}'), P('blocks', 'blocks every {n}'), P('rail', '{t} rail')],
    'river banks': [P('deep', '{n} deep'), P('reach', '{n} reach'), P('banks', '{n} long'), P('bed', '{t} bed')],
    'path network': [WIDE, P('walk', 'walk {n} wide'), P('stage', '{~finished|markers|rough [^,]+?}'),
                     P('corner', 'corner at {x=~-?\\d+} {z=~-?\\d+}'), P('edges', '{t} edges'), flag(('weathered',)),
                     P('inlays', '{t} inlays'), P('centres', '{t} centres')],
    'walk mix': [P('chevron', 'chevron bands {n}'), P('dark', 'dark {then}'), P('light', 'light {then}'),
                 P('plain', 'plain {then}'), P('max run', 'at most {n} of a block in a row'),
                 P('max look run', 'at most {n} of a look in a row'), P('salt', 'salt {t}')],
    'path posts': [P('every', 'every {n}'), flag(('in pairs',)), P('apart', '{n} apart'), P('body', '{t} body'),
                   P('shaft', '{block=t} shaft {high=n} high')],
    'route': [P('through', 'through {then}')],
    'junction': [P('cross', 'cross at {~-?\\d+ -?\\d+}'), P('tee', 'tee at {~-?\\d+ -?\\d+}'),
                 P('branch', 'branch to the {~front|back|left|right}')],
    'landing': [P('from', 'from {~-?\\d+ -?\\d+}'), P('to', 'to {~-?\\d+ -?\\d+}'), P('posts', 'posts at {then}')],
    'mound': [P('left', 'left edge {~-?\\d+}'), P('right', 'right edge {~-?\\d+}'), P('front', 'front edge {~-?\\d+}'),
              P('back', 'back edge {~-?\\d+}'), P('high', '{n} high'), P('run', '1 up every {n}')],
    'river': [P('left', 'from x {~-?\\d+}'), WIDE, P('deep', '{n} deep'), P('surface', 'surface at {~-?\\d+}'),
              P('bed', '{t} bed')],
    'gate stub': [WIDE, P('left', 'from x {~-?\\d+}'), P('front', 'stairs from z {~-?\\d+}'), P('rise', '{n} high'),
                  P('gate', 'gate {n} high')],
    'ship': [LONG, P('beam', 'beam {n}'), P('draught', 'draught {n}'), P('deck', 'deck {n}'), P('gunwale', 'gunwale {n}'),
             P('bow', 'bow {n} long'), P('bow power', 'bow power {~[\\d.]+}'), P('bow rake', 'bow rake {n}'),
             P('stern', 'stern {n} long'), P('transom', 'transom {n} wide'), P('stern power', 'stern power {~[\\d.]+}'),
             P('stern rake', 'stern rake {n}'), P('bilge', 'bilge {then}'), P('hull', '{t} hull'),
             P('deck planks', '{t} deck'), P('wale', '{block=t} wale on row {row=~-?\\d+}'),
             P('stern at', 'stern at {x=~-?\\d+} {z=~-?\\d+}'), P('bow to', 'bow to the {~west|east}'),
             P('corner', 'corner at {x=~-?\\d+} {y=~-?\\d+} {z=~-?\\d+}')],
    'ship castle': [P('from', 'from {from=n} to {to=n}'), P('row', 'on row {~-?\\d+}'), P('rows', '{n} rows'),
                    P('walls', '{t} walls'), P('floor', '{t} floor'), P('rail', '{t} rail'), P('posts', '{t} posts'),
                    P('windows', 'windows at {then}')],
    'ship doors': [P('block', '{t}'), P('at', 'at {then}')],
    'hold ports': [P('block', '{t}'), P('at', 'at {then}'), P('row', 'on row {~-?\\d+}')],
    'bowsprit': [LONG, P('row', 'on row {~-?\\d+}'), P('block', '{t}')],
    'stern lanterns': [P('row', 'on row {~-?\\d+}'), P('across', 'at {n} across')],
    'rudder': [P('rows', 'rows {from=~-?\\d+} to {to=~-?\\d+}'), P('block', '{t}')],
    'gangway': [P('at', 'at {n}'), P('wood', '{t}')],
    'mast': [P('at', 'at {n}'), P('rows', 'rows {from=~-?\\d+} to {to=~-?\\d+}'), P('block', '{t}')],
    'pattern sail': [P('bottom', 'rows {n} up'), P('yard', '{t} yard'), P('inks[]', '{t}'), P('pattern', '{then}')],
    'pennant': [P('block', '{t}'), P('row', 'on row {~-?\\d+}'), P('side', 'on the {~water|dock} side')],
    'ship things': [P('things[]', '{t}')],
    'berth': [P('file', '{~[a-z0-9_./-]+\\.mason(?:\\.yaml)?}'), P('at', 'at {~-?\\d+ -?\\d+ -?\\d+}'), P('west', 'west to {~-?\\d+}'),
              P('deep', 'water {n} deep')],
    'vault house': [WIDE, DEEP, P('tall', 'walls {n} tall'), P('ridge', 'ridge {~front to back|left to right}'),
                    P('band row', 'band on row {n}'), P('loft row', 'loft on row {n}'),
                    P('corner', r'corner at {x=~-?\d+} {z=~-?\d+}'), P('level', r'walking level y {~-?\d+}'),
                    P('loft floor', '{t} loft floor'), P('loft slab', '{t} loft slab'), P('walls', '{t} walls'),
                    P('base', '{t} base'), P('band', '{t} band'), P('quoins', '{t} quoins'), P('roof', '{t} roof'),
                    P('floor', '{t} floor'), P('weathered', 'weathered {then}'), P('salt', r'salt {~\S+}')],
    'chunk vault': [P('corner', r'corner at {x=~-?\d+} {z=~-?\d+}'), P('turned', 'turned {t}'),
                    P('slots', r'slots {~\d+(?: \d+)*}', 'no slots = none'), P('hatch', 'hatch {t}'),
                    P('core', 'core {t}'), P('golems', r'golems at {~\d+(?: \d+)*}'),
                    P('own stair', r'own stair from {from=~-?\d+ -?\d+} to {to=~-?\d+ -?\d+}'),
                    P('stair top', r'stair top at row {~-?\d+}'), P('headroom', 'headroom {n}'),
                    P('landing', 'landing at {then}'),
                    P('door', r'door at {at=~-?\d+ -?\d+} facing {facing=~[+-][xz]}'),
                    P('arches', 'arches at {then}'), P('approach', r'approach at {~-?\d+ -?\d+}'),
                    P('solid', 'solid at {then}'), P('pillars', 'pillars at {then}'),
                    P('building floor', r'building floor from {from=~-?\d+ -?\d+} to {to=~-?\d+ -?\d+}'),
                    P('runs[]', r'run {~[A-Za-z]+ [+-][xz] from -?\d+ -?\d+ to -?\d+ -?\d+}'),
                    P('copper column', r'copper column {~[A-Za-z] ?\d+(?: .+)?}'),
                    P('bay holding', 'bay holding {then}'), P('overflow holding', 'overflow holding {then}'),
                    P('coppers[]', 'copper {t}')],
    'vault plot': [P('bare', 'bare'), P('stone fill', r'stone fill from row {from=~-?\d+} to {to=~-?\d+}')],
    'stamp': [P('file', r'{~[A-Za-z0-9_./-]+\.(?:mason(?:\.yaml)?|variant\.toml)}'),
              P('at', r'at {~-?\d+ -?\d+ -?\d+}'), P('mirrored', 'mirrored'), P('rows from', r'rows from {~-?\d+}')],
    'vault ground': [P('yard', r'{block=t} yard from {from=~-?\d+ -?\d+} to {to=~-?\d+ -?\d+}'), P('lanes', '{t} lanes'),
                     P('under the wall[]', r'under the wall from {~(?:[xz] )?-?\d+(?: -?\d+)?}',
                       r'under the wall {~to [xz] -?\d+}'),
                     P('sealed[]', r'sealed at {~[xz] -?\d+}'), P('seal', '{t} seal')],
    'house doors': [P('front', 'front {wide=n} wide at {at=n}'), P('left', 'left at {n}'), P('right', 'right at {n}'),
                    P('block', '{t}')],
    'house windows': [P('rows', '{tall=n} tall from row {row=n}'), P('front', 'front at {then}'),
                      P('back', 'back at {then}'), P('left', 'left at {then}'), P('right', 'right at {then}'),
                      P('block', '{t}')],
    'gable windows': [P('at', 'at {then}'), P('block', '{t}')],
    'storage stacks': [P('high', r'{high=n} high from row {row=~-?\d+}'), P('framed', 'framed'),
                       P('columns[]', r'{~[+-][xz] at -?\d+ -?\d+(?: then -?\d+ -?\d+)*}'),
                       P('posts', '{block=t} posts at {at=then}'), P('block', '{t}')],
    'house things': [P('things[]', '{t}')],
    'deposit feed': [P('vault', 'vault {n}'), P('slot', 'slot {n}'), P('column', r'column {~[A-Za-z] ?\d+}'),
                     P('barrel', r'barrel at {~-?\d+ -?\d+}'),
                     P('line', 'line {then}')],
    'path bridge': [P('file', '{~[a-z0-9_./-]+\\.mason(?:\\.yaml)?}'), P('at', 'at {~-?\\d+ -?\\d+ -?\\d+}')],
    'tower house': [WIDE, DEEP, P('storeys', '{count=n} storeys of {rows=n} rows'), P('floors', 'floors {n} thick'),
                    P('ground floor', '{under=t} under {top=t} ground floor'), P('floor', '{t} floors'),
                    P('quoins', '{block=t} quoins {rows=n} rows long and short'),
                    P('crown', '{corbels=t} corbels under a {block=t} crown {rows=n} rows'),
                    P('windows', 'windows {tall=n} tall from row {row=n}'), flag(('slits on the ground storey',)),
                    flag(('door at the front',)), P('lintel', '{t} lintel'), flag(('torches either side of the door',)),
                    P('banners', '{colour=t} banners {under the top=n} under the top'),
                    P('crow-stepped roof', 'crow-stepped roof {~front to back|left to right}'),
                    flag(('garret windows in the gables',))],
    'corner turrets': [P('where', '{~(?:front|back) (?:left|right)(?: and (?:front|back) (?:left|right))*}'), WIDE, TALL,
                       P('under the top', '{n} under the top'), P('finials', '{t} finials')],
    'chimney stack': [P('wall', '{~right|left} wall'), WIDE, P('caps', '{t} caps'),
                      P('campfire', 'campfire in {trapdoors=t} trapdoors'), flag(('hay under the fire',))],
    'switchback stair': [P('lanes', '{long=n} long at {at=~\\d+ and \\d+} from front from {left=n} from left'),
                         flag(('floor landing at the left end',)), P('treads', '{t} treads'), P('landings', '{t} landings'),
                         P('rails upstairs', '{t} rails upstairs'), P('rails', '{t} rails')],
    'hut': [WIDE, DEEP, P('walls', 'walls {n} tall'), P('door', 'door at {n}'),
            P('double door', 'double door on the {wall=~left|right} at {at=n}'),
            P('windows', 'windows {tall=n} tall from row {row=n}'), P('front windows', 'front windows at {each}'),
            P('back windows', 'back windows at {each}'), P('left windows', 'left windows at {each}'),
            P('right windows', 'right windows at {each}'), P('tie beams', 'tie beams at {each}'),
            P('lanterns', 'lanterns at {n}'), P('hearth', 'hearth at {n}'), P('stack capped with', 'stack capped with {t}'),
            P('chimney fire', 'chimney fire in {t} trapdoors', 'chimney fire in {block=t} trapdoors facing {facing=~front|back|left|right}'),
            P('roof', '{t} roof'), P('beams', '{t} beams'), P('floor', '{t} floor'), P('lintels', '{t} lintels'),
            P('frame', '{t} frame'), P('shutters', '{t} shutters'), P('flower pots by the door', '{t} flower pots by the door'),
            flag(('torches by the doors',)), P('path to the lane', '{t} to the lane')],
    'log yard': [P('side', '{~left|right}'), WIDE, P('from', 'from {~\\d+ to \\d+}'), P('roof', '{t} roof'),
                P('posts', '{block=t} posts {tall=n} tall at {at=each}'), P('ground', '{t}')],
    'log stacks': [P('at', 'at {~\\d+ \\d+}'), LONG, P('high', '{each} high'), P('woods', '{each}')],
    'hand cart': [P('at', 'at {~\\d+ \\d+}'), LONG, P('wheels', '{t} wheels'), P('load', '{t} load'), P('wood', '{t}')],
    'sawbuck': [P('at', 'at {~\\d+ \\d+}'), LONG, P('in front', '{t} in front'), P('behind', '{t} behind'),
                P('legs', '{t} legs')],
    'storage cellar': [DEEP, P('chests', 'chests {n} high'), flag(('with spacers',)), P('band', 'band {n} up'),
                       P('cornice', 'cornice {n} up'), P('stair', 'stair at {at=n} from {from=n} to {to=n}'),
                       P('railed at', 'railed at {each}'), P('vestibule', 'vestibule {each}'),
                       P('iron door', 'iron door at {~\\d+ \\d+}'), P('posts', 'posts at {each}'), P('strip', 'strip {each}'),
                       P('steps', 'steps at {each}'),
                       P('spine', 'spine at {at=n} from {from=n} to {to=n} {high=n} high sorted by copper chests {sorted by=~\\d+ and \\d+}',
                         'spine across {across=n} from {from=n} to {to=n} {high=n} high sorted by copper chests {sorted by=~\\d+ and \\d+}',
                         'spine at {at=n} from {from=n} to {to=n} {high=n} high',
                         'spine across {across=n} from {from=n} to {to=n} {high=n} high'),
                       P('spine right holding', 'spine right holding {each}'),
                       P('spine left holding', 'spine left holding {each}'),
                       P('spine front holding', 'spine front holding {each}'),
                       P('spine back holding', 'spine back holding {each}'),
                       P('lanterns', 'lanterns at {each}'),
                       P('tool chest', 'tool chest at {at=~\\d+ \\d+} facing {facing=~front|back|left|right} holding {holding=then}'),
                       flag(('lantern over the foot',)), P('walls', '{t} walls')],
    'chest run': [P('from', '{~\\d+ \\d+ to \\d+ \\d+}'), P('facing', 'facing {~front|back|left|right}'),
                  P('holding', 'holding {each}'), P('sorted by copper chest', 'sorted by copper chest {n}')],
    'copper chest': [P('at', 'at {~\\d+ \\d+}'), P('facing', 'facing {~front|back|left|right}'),
                     P('golem at', 'golem at {~\\d+ \\d+}')],
    'copper column': [P('at', 'at {~\\d+ \\d+ and \\d+ \\d+}'), P('facing', 'facing {~front|back|left|right}'),
                      P('fed at', 'fed at {~\\d+ \\d+}'), P('barrel at', 'barrel at {~-?\\d+ -?\\d+ -?\\d+}'),
                      P('barrel holding', 'barrel holding {t}'), P('line', 'line {then}'),
                      P('golems', '{n} golems')],
    'animal pens': [P('inside', 'inside {from left=~\\d+ to \\d+} from left and {from front=~\\d+ to \\d+} from front'),
                    P('corner kept clear', 'corner kept clear {from left=~\\d+ to \\d+} from left and {from front=~\\d+ to \\d+} from front'),
                    P('front fence', 'fence along the front at {n}'), P('right fence', 'fence along the right at {n}'),
                    P('gate', 'gate {wide=n} wide at {at=n} between piers {piers=n} high'),
                    P('entry lane', 'entry lane {~\\d+ to \\d+}'), P('airlock gate', 'airlock gate at {n}'),
                    P('keeper spur', 'keeper spur at {n}'), P('gravel lanes', 'gravel lanes on the {~(?:front|back|left|right)(?: and (?:front|back|left|right))?}')],
    'animal pen': [P('animals', '{~cows|sheep|chickens}'), WIDE, DEEP, P('at', 'at {~\\d+ \\d+}'),
                   P('count', '{n} animals'), flag(('shade',)), flag(('coop',))],
    'service spot': [WIDE, DEEP, P('at', 'at {~\\d+ \\d+}'), P('water cauldrons', 'water cauldrons at {each}'),
                     P('things[]', '{t}')],
    'smelting hall': [P('furnaces', '{kinds=then} from {from=n} at row {row=n}'), P('chain at row', 'chain at row {n}')],
    'heat vent': [WIDE, P('at', 'at {left=n} row {row=n}'), P('up to row', 'up to row {n}'),
                  P('campfire in', 'campfire in {t} trapdoors'), P('campfire facing', 'campfire facing {~front|back|left|right}')],
    'dripstone': [P('benches upstairs', 'benches at {~\\d+ \\d+(?: and \\d+ \\d+)*} upstairs'), P('benches', 'benches at {~\\d+ \\d+(?: and \\d+ \\d+)*}'),
                  P('stalagmites upstairs', 'stalagmites {tall=n} tall at {at=~\\d+ \\d+(?: and \\d+ \\d+)*} upstairs'),
                  P('stalagmites', 'stalagmites {tall=n} tall at {at=~\\d+ \\d+(?: and \\d+ \\d+)*}')],
    'headland': [WIDE, DEEP, P('cliff', 'cliff {n} high'), P('land', 'land {n} deep at the back'),
                 P('point', 'point {wide=n} wide {out=n} out at {left=n} from left with chamfers of {chamfers=n}'),
                 P('sea', 'sea {deep=n} deep on {bed=t}'), P('rock', '{blocks=then} at {at=ns} percent'),
                 P('faces recessed', 'faces recessed {n} percent'),
                 P('seed', 'seed {n}', 'seed {seed=n} placed at {at=~-?\\d+ -?\\d+ -?\\d+}'),
                 P('boulders[]', 'boulder at {left=n} {front=n} {high=n} high'),
                 P('trees[]', '{wood=t} tree at {left=n} {front=n}')],
    'lighthouse': [P('base', 'base rows {~[\\d ]+}'), P('rooms', 'rooms rows {~[\\d ]+}'),
                   P('skirt', 'skirt rows {~[\\d ]+}'), P('shaft', 'shaft rows {~[\\d ]+}'),
                   P('lantern', 'lantern rows {~[\\d ]+}'), P('cap', 'cap rows {then}'),
                   P('storeys', '{count=n} storeys of {rows=n} rows'), P('shaft tall', 'shaft {n} tall'),
                   P('plinth tall', 'plinth {n} tall'), P('lantern tall', 'lantern {n} tall'),
                   P('bands[]', '{block=t} band at row {row=n}', '{block=t} bands at rows {rows=ns}'),
                   P('door', 'door at the {~front|back|left|right}'),
                   P('watch windows', 'watch windows {wide=n} wide {tall=n} tall on storey {storey=n}'),
                   P('slits', 'slits {n} tall'), P('landings', '{t} slab landings'), P('treads', '{t} treads'),
                   P('newel', '{t} newel'), P('stair from', 'stair from the {~front left|front right|back left|back right} corner'),
                   P('lamps', '{count=n} {block=t}s on {on=t}'), P('sill', '{t} sill'), P('finial', '{t} finial'),
                   P('path', 'path {n} wide to the back'), P('store floor', '{t} store floor'),
                   P('room floor', '{t} room floor'), P('lantern floor', '{t} lantern floor')],
    'gothic tower': [WIDE, DEEP, P('pilasters', 'pilasters {n} wide'), P('panel set back', 'panel set back {n}'),
                     P('walls', 'walls {n} thick'), P('plinth', 'plinth {n} tall'),
                     P('plinth openings', 'plinth openings {tall=n} tall at {at=each}'),
                     P('ledge', '{block=t} ledge at row {row=n}'), P('inner arch springs', 'inner arch springs at row {n}'),
                     P('arch springs', 'arch springs at row {n}'), P('lancets', 'lancets at {at=each} rows {from=n} to {to=n}'),
                     P('quatrefoil', 'quatrefoil rows {widths=then} wide from row {row=n}'),
                     flag(('stairs in the quatrefoil corners',)),
                     P('corner slits', 'corner slits {tall=n} tall at {at=each} from rows {rows=each}'),
                     P('slits open to', 'slits open to the {t}'), P('belfry', 'belfry from row {from=n} {tall=n} tall'),
                     P('belfry slits', 'belfry slits at {at=each} rows {from=n} to {to=n}'), P('lit glass', '{t} lit glass'),
                     P('turrets', 'turrets {wide=n} wide {out=n} out up to row {top=n}'),
                     P('turret slits', 'turret slits rows {from=n} to {to=n}'), P('corbels', 'corbels {n} rows'),
                     P('eaves', 'eaves at row {n}'),
                     P('corner spires', 'corner spires of radii {radii=then} under {thin=n} wall rows'),
                     P('central storey', 'central storey {wide=n} wide {tall=n} tall'),
                     P('central merlons', 'central merlons at {each}'),
                     P('central windows', 'central windows {tall=n} tall at {at=each} from row {row=n}'),
                     P('central turrets', 'central turrets {wide=n} wide up to row {top=n}'),
                     P('central turret slits', 'central turret slits rows {from=n} to {to=n}'),
                     P('central spires', 'central spires of radii {radii=then} under {thin=n} wall rows'),
                     P('middle spire foot', 'middle spire foot rows {from=n} to {to=n}'),
                     P('middle spire body', 'middle spire body rows {from=n} to {to=n}'),
                     P('middle spire', 'middle spire of radii {radii=then} under {thin=n} wall rows'),
                     P('spire walls', '{t} spire walls'), P('finials', '{block=t} finials {tall=n} tall'),
                     P('floors', 'floors at rows {each}'), P('pier', 'pier {n} wide'), P('grass', 'grass {n} round')],
    'twin towers': [P('towers', 'towers from {t}'), P('apart', '{n} apart'), P('grass', 'grass {n} round')],
    'curtain wall': [P('set back', 'set back {n}'), THICK, P('corbels', 'corbels at row {n}'),
                     P('band', 'band rows {from=n} to {to=n}'), P('parapet', '{block=t} parapet at row {row=n}'),
                     P('merlons', 'merlons {n} tall'),
                     P('bays', 'bays {wide=n} wide every {every=n} from {from=n} recessed {deep=n}'),
                     P('bay rows', 'bay rows {from=n} to {to=n}'), P('bay heads', 'bay heads at row {row=n} narrowed {cut=n}'),
                     P('end inset', 'end inset rows {from=n} to {to=n}'), P('slits', 'slits rows {from=n} to {to=n}'),
                     P('bay sills', 'bay sills {out=each} out at rows {rows=each}'),
                     P('pier feet', 'pier feet {out=each} out at rows {rows=each}'), flag(('leaves along the foot',))],
    'low weathering': [P('seed', 'seed {n}'), P('swaps[]', '{share=n} percent of {from=t} to {to=t} up to row {row=n}')],
    'growth': [BLOCK, P('clumps[]', 'clump at {left=~-?\\d+} {front=~-?\\d+} {high=n} high')],
    "keeper's cottage": [LONG, DEEP, P('flat', 'on the {~left|right} flat'), P('stone rows', '{n} stone rows'),
                         P('door', 'door in the back at {n}'), P('windows', 'windows at {ns}'),
                         flag(('chimney in the far gable',)), P('floor', '{t} floor')],
    'portal hall': [WIDE, DEEP, P('walls tall', 'walls {n} tall'), P('plinth rows', 'plinth {n} rows'),
                    P('quoins', '{block=t} quoins every {rows=n} rows'), P('band', '{t} band'), P('overhang', 'overhang {n}'),
                    P('windows', 'windows {tall=n} tall from row {row=n} under {heads=t} heads'),
                    P('front windows', 'front windows at {ns}'), P('side windows', 'side windows at {ns}'),
                    P('gable windows from row', 'gable windows from row {n}'), P('door hood at row', 'door hood at row {n}'),
                    P('door surround', '{t} door surround'), flag(('torches beside the door',)),
                    P('beams', '{block=t} beams at {at=ns} with lanterns {in=n} in'), P('rail', '{t} rail')],
    'portal bay': [WIDE, DEEP, P('walls tall', 'walls {n} tall'), P('band', '{t} band'),
                   P('lancets', 'lancets {tall=n} tall from row {row=n} at {at=n}'),
                   P('rose windows', '{block=t} rose windows at row {row=n}'),
                   P('arch', 'arch {tall=n} tall on {springers=t} springers'),
                   P('side buttresses', 'side buttresses {tall=ns} tall at {at=n}'),
                   P('back buttresses', 'back buttresses {tall=n} tall at {at=ns}')],
    'portal': [WIDE, TALL, flag(('soul lanterns on the dais corners',)), P('corners', '{t} corners'),
               P('dais', '{t} dais'), P('key', '{t} key'), P('lantern on a chain at row', 'lantern on a chain at row {n}')],
    'storage vault': [DEEP, P('stair', 'stair at {left=n} {front=n} climbing to the {climbing=t}'),
                      P('headroom', 'headroom {n}'), P('wall beside the stair', 'wall beside the stair {n} thick'),
                      P('pillars at', 'pillars at {t}'), P('pillar caps', '{t} pillar caps'), P('foot', '{t} foot'),
                      P('floor', '{t} floor'), P('slab', '{t} slab'), BLOCK],
    'apron': [P('ends', '{t} ends'), P('path', '{block=t} path {wide=n} wide on to the lane'),
              P('lantern posts', '{block=t} lantern posts {tall=n} tall'), BLOCK],
    'display': [P('at', 'at {t}'), P('rows[]', 'row of {t}')],
    'gatehouse': [WIDE, DEEP, TALL, P('floors at', 'floors at {ns}'),
                  P('towers', 'towers {wide=n} wide {out=n} out {tall=n} tall'),
                  P('tower slits', 'tower slits {tall=n} tall at rows {rows=ns}'),
                  P('walk doors', 'walk doors {wide=n} wide at row {row=n} {from the front=n} from the front'),
                  P('windows', 'windows {tall=n} tall over the jambs at row {row=n}'),
                  P('banners', '{colour=t} banners over the passage at row {row=n}'),
                  P('railed', 'railed on {t} corbels'), P('machicolated', 'machicolated on {t} corbels'),
                  P('hip', 'hip of {t}'), P('rail', '{t} rail'), P('posts', '{t} posts'),
                  P('foundation', '{t} foundation')],
    'tower': [P('railed', 'railed on {t} corbels'), P('skirt', 'skirt of {t}'),
              P('band', '{t} band level with the corbels'), P('slits', 'slits {tall=n} tall at rows {rows=ns}'),
              P('sills', '{t} sills'), P('floors at', 'floors at {ns}'),
              P('ladder', 'ladder in the {corner=t} corner on the {wall=t} wall',
                'ladder in the {corner=t} corner on the {wall=t} wall from the {from=~first floor}'), P('door', 'door {t}'),
              P('lintel', '{t} lintel'), P('walk doors framed', 'walk doors framed in {t}'),
              P('banner', '{colour=t} banner on the field face at row {row=n}',
                '{colour=t} banner on the field face at row {row=n} {side=~left|right} of the middle',
                '{colour=t} banner on the {face=~front|back|left|right} face at row {row=n}',
                '{colour=t} banner on the {face=~front|back|left|right} face at row {row=n} {side=~left|right} of the middle'), P('foot', '{t} at the foot'),
              P('capped', 'lanterns under its corbels capped'), WIDE, P('storeys', '{n} storeys'), CREN, P(STANDING_OUT[0], STANDING_OUT[0], 'standing {n} out'),
              P('out at the front', '{n} out at the front'), TALL, P('spire', 'spire'), P('flush', 'flush {t}'),
              P(CORBELLED[0], CORBELLED[0], CORBELLED[0] + ' {t}'), COPING, flag(SOLID),
              P('battered', 'battered {t}'), flag(OUTSIDE), P('band at the top', 'band at the top'), P('banded through', 'banded through'),
              P('floors into the inside corner', 'floors into the inside corner'),
              P('rooms on storeys', 'rooms on storeys {t}', 'rooms on storey {t}'),
              P('stair tower', 'the {which=t} one a stair tower to storey {to=n}'),
              MOVE,
              flag(('solid below the first floor',)), P('band at the top of', '{t} band at the top'), P('merlons', 'merlons on {t}'),
              P('torch', 'torch in the {corner=t} corner on the {wall=t} wall at row {row=n}'), P('where', '{p}')],
    'patio': [DEEP, WIDE, P('storeys', '{n} storeys tall'), P('on the ground', 'on the ground'),
              P('roofed', 'roofed', 'roofed {t}'), P('bases and capitals', '{t} bases and capitals'),
              P('columns', '{t} columns'), P('cornice', 'cornice'), P('posts', '{n} posts'),
              P('railed', 'railed', 'railed with {t}'), PITCH, P('columns in', 'columns {n} in from the ends'),
              P('steps', 'steps all along the front', '{t} steps all along the front'),
              P('lanterns at the ends', 'lanterns at the ends'), P('wall', '{p}'), BLOCK],
    'chimney': [WIDE, P('campfire', 'campfire on top in {t} trapdoors'), P('campfire between the slabs', 'campfire between the slabs'),
                P('hearth of', 'hearth of {b}'), P('mantel', 'with a mantel'), P('foot', '{t} at the foot'),
                P('hearth', 'with a hearth = yes'), P('inside', 'inside'),
                P('through the foot', 'down through the foot = yes'), DEEP, P('from the eaves', 'from the eaves'),
                P('hollow', 'hollow'), P('above the ridge', '{n} above the ridge'),
                P('capped', 'capped', 'capped with {t}'), MOVE, P('where', '{p}'), BLOCK],
    'ground': [P('cliff', 'cliff {n} high'), P('back from the front', '{n} back from the front'),
               P('water', 'water {n} deep in front'), P('river', 'river {n} wide'), DEEP, P('banks', 'banks {n} high'),
               P('sloping', 'sloping'), P('dry', 'dry'), P('bed', '{t} bed')],
    'at': [LEFT, FRONT, P('against', 'against the {t}'), P('over', 'over the {t}'), P('on', 'on the {t}'),
           P('wall', '{p}')],
    'cellar': [TALL, P('under the whole site', 'under the whole site'),
               P('stairs down', 'stairs down', 'stairs down of {b}'), BLOCK],
    'partition': [LEFT, FRONT, P('door', 'door {t}', 'door'), P('doorway', 'doorway {t}'), P('no doorway', 'no doorway'),
                  P('upstairs', 'upstairs'), P('storey', 'on storey {n}'), P('every storey', 'on every storey'),
                  P('loft', 'in the loft'), P('span', '{t} from front', '{t} from left'),
                  P('vault door', 'vault door {t}'), P('entered from', 'entered from the {t}'), THICK,
                  P('floored beyond', 'floored beyond with {t}'), BLOCK],
    'stairs': [P(WINDING[0], WINDING[0], WINDING[0] + ' {t}'), flag(TURNING), P(TO_ROOF[1], TO_ROOF[1]),
               P('over the door', 'over the door'), P('climbing', 'climbing to the {t}'), P('over the stairs down', 'over the stairs down'), P('outside', 'outside {t}'),
               P('switching back', 'switching back'), P('from the left', '{n} from the left'), P('from storey', 'from storey {n}'),
               P('top step in the floor', 'top step in the floor'), P('railed', 'railed with {t}'), BLOCK],
    'yard': [P('gate posts', '{t} gate posts'), P('gate lintel', 'gate lintel of {t}'),
             P('gate lanterns', 'gate lanterns'), P('corner pinnacles', 'corner pinnacles of {t}'),
             P('lane', '{block=t} lane {wide=n} wide', '{block=t} lane {wide=n} wide along the {along=t}'), P('path', '{~[^,]*path(?: to the door)?}'), P('gate', 'gate', 'gate {t}'),
             P('fence', '{t} fence', '{block=t} fence along the {along=t}', '{block=t} fence to the {to=t}',
               'fence to the {to=t}'),
             P('walled', 'walled', 'walled along the {t}'), P('worn', 'worn with {t}'), P('in from the edge', '{n} in from the edge'),
             P('clear', '{wide=n} clear at the {along=t}'), LEFT, TALL,
             CREN, COPING, BLOCK],
    'wing': [WIDE, DEEP, P('storeys', '{n} storey', '{n} storeys'), TALL, P('wall', '{p}')],
    'wall run': [THICK, TALL, LONG, WIDE, DEEP],
    'walk': [P('railed', 'railed', 'railed with {t}'), CREN, P('corbelled', 'corbelled {t}'),
             P('merlons', 'merlons on {t} blocks'), COPING, PARAPET, P('rail on the parapet', 'rail on the parapet', '{t} rail on the parapet'),
             P('posts every', 'posts every {n}'), P('lantern posts every', 'lantern posts every {n}'),
             P('starting', 'starting {t}'), P('tiers', 'in {n} tiers'),
             P('second tier on', 'second tier on {~even|odd} blocks'), P('posts', '{t} posts')],
    'field face': [P('foundation', '{t} foundation'), P('plinth', 'plinth {n} high'),
                   P('plinth to the ends', 'plinth {n} high to the ends'),
                   P('plinth to the end', 'plinth {tall=n} high to the {end=~left|right} end'),
                   P('stair on the plinth', 'stair on the plinth', '{t} stair on the plinth'), P('band', '{t} band over the foot'),
                   P('buttresses', '{t} buttresses under the lantern posts'), P('quoins', '{t} quoins over the band'),
                   P('join', '{t} where the buttresses meet the corbels'),
                   P('slits', 'slits {n} tall in every bay over the band'),
                   P('slits at', 'slits {tall=n} tall at {at=ns} over the band'), P('slits deep', 'slits {n} deep'),
                   P('slit heads', '{t} slit heads')],
    'gap': [WIDE, MOVE],
    'dock': [LONG, WIDE, LEFT, P('railed', 'railed'), P('lantern posts every', 'lantern posts every {n}'),
             P('slips', '{count=n} slips {wide=n} wide, {long=n} long', '{count=n} slips {wide=n} wide'), BLOCK],
    'bridge': [LONG, WIDE, P('high', '{n} high')],
    'piers': [P('count', '{n}'), THICK, P('apart', '{n} apart'), P('wider', '{n} wider'), P('cutwaters', 'cutwaters'),
              P('caps', '{t} caps'), P('set into the bed', 'set into the bed')],
    'ends': [P('wider', '{n} wider'), P('caps', '{t} caps'), P('steps', 'steps')],
    'stringers': [BLOCK],
    'arches': [P('count', '{n}'), WIDE, P('smooth', 'smooth'), P('on piers', 'on piers {n} thick'), BLOCK],
    'balcony': [P('on posts', 'on posts'), P('wall', '{p}'), BLOCK],
    'frontispiece': [WIDE, TALL, P('out', 'flush = flush', '{n} out'), MOVE, P('tower band', '{t} tower band'),
                     P('band', '{t} band'), PARAPET, CREN, COPING, P('towers', 'towers {wide=n} wide by {tall=n} tall'),
                     P('slits', 'slits {tall=n} tall in the towers at rows {rows=ns}',
                       'slits in the towers at rows {rows=ns}'),
                     P('passage', 'passage {wide=n} wide by {tall=n} tall'), flag(ARCHED),
                     P('portcullis', 'portcullis', 'portcullis lowered = lowered'), P('arch ring', '{t} arch ring'),
                     P('keystones', '{t} keystones'), P('springers', '{t} springers'), P('doors', 'doors {n} in')],
    'fountain': [WIDE, DEEP, LEFT, FRONT, COPING, P('floor', '{t} floor'), BLOCK],
    'stores': [WIDE, DEEP, LEFT, FRONT, P('stacked', 'stacked {n} high'), P('rows', 'rows {each}'), P('goods', '{t}', '{each}')],
    'lantern posts': [P('left', 'at {ns} from left'), P('front', 'at {ns} from front'), P('high', '{n} high'), BLOCK],
    'stakes': [P('square', '{from=n} to {to=n}'), P('posts', '{block=t} posts {high=n} high'), P('marks', '{t} marks')],
    'plots': [WIDE, DEEP, LEFT, FRONT, P('path every', 'a path every {n} plots'),
              P('cane water', 'water both sides of the cane'), P('crops[]', '{t}')],
    'pens': [WIDE, P('deep', '{n} deep', '{ns} deep'), LEFT, FRONT, P('gates', 'gates on the {t}')],
    'flowers': [LEFT, FRONT, WIDE, DEEP, P('each', '{n} each'), P('kinds[]', '{t}')],
    'trees': [LEFT, FRONT, P('seed', 'seed {n}'), P('kind', '{t}')],
    'trim': [P('sills only', 'sills only'), P('lintels only', 'lintels only'), P('walls', 'at the {t}'), P('over the door head', 'over the door head'), BLOCK],
    'furniture': FURNITURE,
    'things': FURNITURE,
    'sign': [P('kind', '{~hanging|banner}'), P('wall', '{~front|back|left|right}'), LEFT, FRONT,
             P('row', 'at row {n}'), P('facing', 'facing {~front|back|left|right}'), P('block', '{t}')],
}

# Keys a person writing YAML from scratch guesses, each -> the keys it may
# stand for, the first the word has: a place is `wall` on a door, a patio
# or a wing but `where` on a tower or a chimney. Only for a key the word
# doesn't have itself (a bridge's `high` stays its own).
ALIASES = {'width': ('wide',), 'depth': ('deep',), 'height': ('tall',), 'high': ('tall',),
           'side': ('wall', 'where'), 'place': ('wall', 'where'), 'corner': ('where', 'wall'),
           'where': ('wall',), 'wall': ('where',), 'material': ('block',), 'blocks': ('block',),
           'what': ('thing', 'kind'), 'item': ('thing',), 'kind': ('type',),
           'set into the ground': ('set into ground',), 'into ground': ('set into ground',)}


def alias(word, key, have=None):
    """The key of the word's mapping a guessed key stands for, or None."""
    have = keys(word) if have is None else have
    if key in have:
        return None
    return next((k for k in ALIASES.get(key, ()) if k in have), None)


def part(word, key):
    return next((p for p in PARTS.get(word, ()) if p.key == key), None)


def keys(word):
    """The keys of a word's mapping, as PARTS names them."""
    return [p.key for p in PARTS.get(word, ())]


# ------------------------------------------------------------------ a line -> its parts
def split(word, text):
    """A line's text -> [(key, value)] in the line's order, a value a
    string, a list or a mapping (a group's value a list of [(key, value)]);
    None when a part fits no key, a key is said twice, or the parts don't
    give back the very same text."""
    parts = PARTS.get(word)
    if not parts:
        return None
    out, pos, group = [], 0, None              # group: the open group's (Part, its items)
    while pos < len(text):
        got = None
        if group:                              # a part of the open group's item, or the start of another
            for p in group[0].group:
                if m := _first(p, text, pos):
                    item = group[1][-1]
                    if p.key in group[0].starts or any(k == p.key for k, _ in item) and not (
                            p.many and item[-1][0] == p.key):
                        if p.key not in group[0].starts:
                            return None
                        group[1].append([])
                        item = group[1][-1]
                    _put(item, p, m[1])
                    got = m
                    break
        if not got:
            group = None
            for p in parts:
                if p.group:
                    starts = [s for s in p.group if s.key in p.starts]
                    m = next((m for s in starts if (m := _first(s, text, pos))), None)
                    if m:
                        if any(k == p.key for k, _ in out):
                            return None
                        s = next(s for s in starts if _first(s, text, pos))
                        group = (p, [[]])
                        _put(group[1][0], s, m[1])
                        out.append((p.key, group[1]))
                        got = m
                        break
                    continue
                if (m := _first(p, text, pos)) and (not any(k == p.key for k, _ in out) or
                                                     p.many and out[-1][0] == p.key):
                    _put(out, p, m[1])
                    got = m
                    break
        if not got:
            return None
        pos = got[0] + 2 if got[0] < len(text) else got[0]
    return out if text_of(word, out) == text else None


def _first(p, text, pos):
    return next((m for a in p.alts if (m := a.match(text, pos))), None)


def _put(out, p, value):
    if p.many and out and out[-1][0] == p.key:
        out[-1] = (p.key, out[-1][1] + [value])
    else:
        out.append((p.key, [value] if p.many else value))


def text_of(word, pairs, parts=None):
    """[(key, value)] -> the line's text, or None when a value isn't its key's."""
    out = []
    for key, value in pairs:
        p = next((p for p in (parts or PARTS.get(word, ())) if p.key == key), None)
        if p is None:
            return None
        if p.group:
            for item in value:
                got = text_of(word, item, p.group)
                if got is None:
                    return None
                out.append(got)
            continue
        got = p.phrases(value)
        if got is None:
            return None
        out += got
    return WORDING.get(word, str)(', '.join(out)) if parts is None else ', '.join(out)


# ------------------------------------------------------------------ examples, for messages
SAMPLE = {'n': '2', 'ns': '[3, 8]', 'b': 'stone bricks', 'p': 'front', 'then': '[iron blocks, beacons]', 'each': '[barrels, hay]',
          'style': 'gable'}


def _sample(alt):
    """One way of writing a part, as its YAML value: '2', '[3, 8]', 'yes',
    '{wide: 2, tall: 2}'."""
    if not alt.slots:
        return alt.fixed
    got = [SAMPLE.get(kind, '...') for _, kind, *_ in alt.slots]
    if alt.slots[0][0]:
        return '{' + ', '.join(f'{name}: {v}' for (name, *_), v in zip(alt.slots, got)) + '}'
    return got[0]


def example(word, key=None, parts=None):
    """How a word's mapping, or one of its keys, is written: for a message."""
    parts = parts or PARTS.get(word, ())
    if key is None:
        return '{' + ', '.join(f'{p.key}: {_sample(p.alts[0])}' for p in parts[:2] if p.alts) + '}'
    p = next((p for p in parts if p.key == key), None)
    if p is None:
        return ''
    if p.group:
        return '{' + ', '.join(f'{q.key}: {_sample(q.alts[0])}' for q in p.group[:1]) + '}'
    return ' or '.join(f"'{key}: {'yes or no' if a.fixed == 'yes' else _sample(a)}' (on a Mason line, "
                       f"'{a.template}')" for a in p.alts)


from .foundation import worded as _foundation_worded   # noqa: E402
WORDING = {'foundation': _foundation_worded}   # a word's line text, once its parts are joined


from .workshop_hall import parts as _workshop_hall_parts   # noqa: E402  (the workshop hall words, workshop_hall.py)
PARTS.update(_workshop_hall_parts())


from .norse import parts as _norse_parts   # noqa: E402  (the Norse words, norse.py)
PARTS.update(_norse_parts())
