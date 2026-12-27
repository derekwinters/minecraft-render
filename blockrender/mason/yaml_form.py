"""Mason's YAML form: a list of buildings, read into the same facts as
Mason lines.

    site: 1x1 chunks
    yard: grass, dirt path to the door
    buildings:
      - name: house
        box: {wide: 7, deep: 5, tall: 4}
        roof: {style: gable, block: oak}
      - name: shed
        box: 3 wide, 2 deep, 3 tall
        at: back left

A file named '*.mason.yaml' (or '.mason.yml') is read this way. The
words said once for the whole site (`site:`, `theme:`, `ground:`, `yard:`
and the yard's parts) may go at the top; `buildings:` is the list. The
entry with no `name:` (or `name: house`) is the house; each other entry is
a second building, as the lines that start with its name are in Mason.
Each key is a Mason word, and its value the text after the word's colon,
so every word works as it does on a Mason line. A few words also take a
short mapping (FORMS), turned into that same text. A word said more than
once (a second set of towers) takes a list. `swap:` also takes a mapping
of each block to what it becomes, or a list of swaps.

`parse_yaml` gives what `words.parse` gives, each key read by its word's
reader with the key's line number; `to_yaml` writes a Mason file's YAML
form. yaml_subset.py reads the YAML itself.
"""
import os
import re
import textwrap

from .reading import _err, _hint
from .theme import LOOKS
from .words import LINE_OF, PART_OF, REPEATS, SHARED, WORDS, _known, add, parse
from .yaml_subset import Mapping, Scalar, Sequence, YamlError, load

BUILDINGS = 'buildings'


# ------------------------------------------------------------------ the short mappings
def _flags(src, n, said, flags):
    """`arched: yes` -> 'arched'; `weathered: no` -> 'not weathered'."""
    out = []
    for flag in flags:
        if flag in said:
            v, line = said.pop(flag)
            if v in ('yes', 'true'):
                out.append(flag)
            elif v in ('no', 'false'):
                out.append('not ' + flag)
            else:
                _err(src, line, f"'{flag}:' is yes or no, not '{v}'")
    return out


def _box(src, n, said):
    # {wide: 7, deep: 5, tall: 4} -> '7 wide, 5 deep, 4 tall'
    return [f'{said.pop(k)[0]} {k}' for k in ('wide', 'deep', 'tall') if k in said]


def _at(src, n, said):
    # {left: 2, front: 3} -> '2 from left, 3 from front'; {corner: back right};
    # {against: house, wall: back right} -> 'against the house, back right'; {over: house, wall: back right}
    for how in ('against', 'over'):                    # {over: house, wall: back right} -> 'over the house, back right'
        if how in said:
            who = said.pop(how)[0]
            return [f'{how} the {who.removeprefix("the ")}'] + ([said.pop('wall')[0]] if 'wall' in said else [])
    if 'corner' in said:
        return [said.pop('corner')[0]]
    return [f'{said.pop(k)[0]} from {k}' for k in ('left', 'front') if k in said]


def _door(src, n, said):
    # {wall: front, block: oak, wide: 2, move: 1 left, arched: yes} -> 'front, oak, 2 wide, 1 left of the middle, arched'
    out = [said.pop(k)[0] for k in ('wall', 'block') if k in said]
    out += [f"{said.pop('wide')[0]} wide"] if 'wide' in said else []
    out += [f"{said.pop('move')[0]} of the middle"] if 'move' in said else []
    return out + _flags(src, n, said, ('arched',))


SIDES = {'front': 'at the front', 'back': 'at the back', 'left': 'on the left', 'right': 'on the right',
         'each side': 'on each side'}
WINDOW_KEYS = ('per wall', 'tall', 'wide', 'up', 'block', 'arched', *SIDES, *(f'{k} rows' for k in SIDES),
               'between the columns', 'towers', 'slits')
LISTS = (*SIDES, *(f'{k} rows' for k in SIDES), 'towers')   # the keys that may take a [ ] of numbers
DRUM_PARTS = ('belfry sills', 'belfry heads', 'drum corners', 'drum foot', 'drum band')   # the roof's: 'X belfry sills'
ROOF_LISTS = ('stages', 'stepping in', 'chamfers', 'topped with')           # the roof's


def _and(nums):
    """['3', '5', '8'] -> '3, 5 and 8'."""
    return ', '.join(nums[:-1]) + ' and ' + nums[-1] if len(nums) > 1 else nums[0]


def _windows(src, n, said):
    # {per wall: 2, tall: 2, wide: 1, block: glass panes, arched: yes}; {front: [3, 8], back: 2, tall: 2};
    # {front rows: [1, 9], between the columns: yes}; {towers: [15, 21], slits: yes}; 'tall upstairs: 1' ...
    out = []
    for up in ('', ' upstairs'):
        mark = up
        out += [f"{said.pop('per wall' + up)[0]} per wall{mark}"] if 'per wall' + up in said else []
        out += [f'{said.pop(k + up)[0]} {k}{mark}' for k in ('tall', 'wide', 'up') if k + up in said]
        for k, words in SIDES.items():
            spots = said.pop(k + up)[0] if k + up in said else None
            rows = said.pop(f'{k} rows' + up)[0] if f'{k} rows' + up in said else None
            cols = k == 'front' and not up and 'between the columns' in said and \
                _flags(src, n, said, ('between the columns',)) == ['between the columns']
            if isinstance(rows, str):
                rows = [rows]
            if rows and up:
                _err(src, n, f"'{k} rows upstairs:' — windows at rows are at those rows on every storey: "
                             f"leave out 'upstairs'")
            at_rows = f' at rows {_and(rows)}' if rows else ''
            if cols and spots is not None:
                _err(src, n, "'front:' and 'between the columns:' both place the front's windows: keep one")
            if cols:
                out.append(f'between the columns{at_rows}')
            elif isinstance(spots, list):
                out.append(f'{k} at {_and(spots)}{at_rows}{mark}')
            elif spots is not None:
                out.append(f'{spots} {words}{mark}' + (f', {k} at rows {_and(rows)}' if rows else ''))
            elif rows:
                out.append(f'{k}{at_rows}')
    if 'between the columns' in said:                  # 'no': nothing between them
        _flags(src, n, said, ('between the columns',))
    if 'towers' in said:
        rows = said.pop('towers')[0]
        slits = _flags(src, n, said, ('slits',)) == ['slits'] if 'slits' in said else False
        out.append(f"{'slits ' if slits else ''}in the towers at rows {_and(rows if isinstance(rows, list) else [rows])}")
    out += said.pop('slits at')[0] if 'slits at' in said else []
    out += [said.pop('block')[0]] if 'block' in said else []
    return out + _flags(src, n, said, ('arched',))


SLIT_SIDES = {'front': 'in the front', 'back': 'in the back', 'left': 'on the left', 'right': 'on the right',
              'each side': 'on each side', 'all round': 'all round'}
SLIT_KEYS = (*SLIT_SIDES, 'rows', 'tall', 'open')
SLIT_EXAMPLE = 'slits: {front: [4, 8, 15, 19], rows: [6, 12, 18], tall: 3, open: yes}'


def _slit_map(src, node):
    """The windows' `slits:` as a mapping (or a list of them), its own
    lines under the key: {front: [4, 8, 15, 19], rows: [6, 12, 18], tall:
    3, open: yes} -> ['open slits 3 tall in the front at 4, 8, 15 and 19 at
    rows 6, 12 and 18'], a part for each wall."""
    out = []
    for m in node.items if isinstance(node, Sequence) else [node]:
        if not isinstance(m, Mapping):
            _err(src, node.line, f"each of the slits is a mapping under 'slits:', like '{SLIT_EXAMPLE}'")
        said = {}
        for k, v in m.items:
            name = _key_text(k)
            if name not in SLIT_KEYS:
                _err(src, k.line, f"'{name}' is not a part of the slits mapping.{_hint(name, SLIT_KEYS)} "
                                  f"Its parts: {', '.join(SLIT_KEYS)}")
            if isinstance(v, Sequence) and name not in ('tall', 'open') and v.items and \
                    all(isinstance(i, Scalar) for i in v.items):
                said[name] = ([i.text.strip().lower() for i in v.items], k.line)
            elif isinstance(v, Scalar) and v.text.strip():
                said[name] = (v.text.strip().lower(), k.line)
            else:
                _err(src, k.line, f"'{name}:' in the slits mapping is " +
                     ('one value' if name in ('tall', 'open') else "a list of blocks or rows, like 'front: [4, 8]'"))
        rows = said.pop('rows', (None,))[0]
        if not rows:
            _err(src, m.line, f"the slits need their rows, like '{SLIT_EXAMPLE}'")
        tall = f" {said.pop('tall')[0]} tall" if 'tall' in said else ''
        opened = 'open ' if _flags(src, m.line, said, ('open',)) == ['open'] else ''
        walls = [k for k in SLIT_SIDES if k in said]
        if not walls:
            _err(src, m.line, f"the slits need a wall and where along it, like '{SLIT_EXAMPLE}'")
        for k in walls:
            at = said.pop(k)[0]
            out.append(f"{opened}slits{tall} {SLIT_SIDES[k]} at {_and(at if isinstance(at, list) else [at])} "
                       f"at rows {_and(rows if isinstance(rows, list) else [rows])}")
    return out


def _roof(src, n, said):
    # {style: gable, block: oak, ridge: front to back, steep: yes}; {style: spire, stages: [3, 2, 2],
    # first: 1 out, stepping in: 1, chamfers: [3, 2, 1]}; stages as a list of {rows: 3, in: 1, chamfer: 2}
    out = [said.pop(k)[0] for k in ('style', 'block') if k in said]
    out += [f"ridge {said.pop('ridge')[0]}"] if 'ridge' in said else []
    out += _flags(src, n, said, ('parapet', 'crenellated', 'steep', 'flush', 'solid'))
    # a spire on a flat roof's deck and its drum: {spire: deepslate tiles, drum: 14, drum thick: 2,
    # belfry: 2 wide by 8 tall, belfry sills: polished diorite, drum corners: deepslate bricks, ...}
    out += [f"spire of {said.pop('spire')[0]}"] if 'spire' in said else []
    out += [f"drum {said.pop('drum')[0].removesuffix(' tall')} tall"] if 'drum' in said else []
    out += [f"drum {said.pop('drum thick')[0]} thick"] if 'drum thick' in said else []
    out += [f"belfry openings {said.pop('belfry')[0]}"] if 'belfry' in said else []
    out += [f'{said.pop(k)[0]} {k}' for k in DRUM_PARTS if k in said]
    if 'stages' in said:
        stages, line = said.pop('stages')
        if stages and isinstance(stages, list) and isinstance(stages[0], tuple):   # each stage a mapping
            stages = _stage_maps(src, stages, said)
        out.append(f"in stages of {_and(stages if isinstance(stages, list) else [stages])} rows")
    for k, words in (('first', 'the first {}'), ('stepping in', 'stepping in {}'), ('chamfers', 'chamfers {}')):
        if k in said:
            v = said.pop(k)[0]
            out.append(words.format(_and(v) if isinstance(v, list) else v))
    if 'topped with' in said:                          # [polished diorite, amethyst block]: layers bottom up
        v = said.pop('topped with')[0]
        out.append('topped with ' + (' then '.join(v) if isinstance(v, list) else v))
    return out


def _stage_maps(src, stages, said):
    """[{rows: 1, out: 1, chamfer: 4}, {rows: 2}, {rows: 3, in: 2}] -> the
    rows of each, and into `said` the first's 'first' (its in or out from
    the walls), the others' 'stepping in' (1 when not said) and every
    stage's 'chamfers' (all or none)."""
    rows, steps, chamfers = [], [], []
    for i, (st, line) in enumerate(stages):
        for k in st:
            if k not in ('rows', 'in', 'out', 'chamfer'):
                _err(src, line, f"'{k}' is not a part of a stage.{_hint(k, ('rows', 'in', 'out', 'chamfer'))} "
                                f"Its parts: rows, in, out, chamfer")
        if 'rows' not in st:
            _err(src, line, "each stage says its rows, like '- {rows: 3, in: 1}'")
        if 'in' in st and 'out' in st:
            _err(src, line, "a stage steps in or out: keep one")
        if 'out' in st and i:
            _err(src, line, "only the first stage stands out from the walls; each after it steps in")
        rows.append(st['rows'])
        if i == 0 and ('in' in st or 'out' in st):
            said['first'] = (f"{st.get('in') or st['out']} {'in' if 'in' in st else 'out'}", line)
        elif i:
            steps.append(st.get('in', '1'))
        if 'chamfer' in st:
            chamfers.append(st['chamfer'])
    if chamfers and len(chamfers) != len(rows):
        _err(src, stages[0][1], "give every stage a chamfer, or none")
    if any(s != '1' for s in steps):
        said['stepping in'] = (steps, stages[0][1])
    if chamfers:
        said['chamfers'] = (chamfers, stages[0][1])
    return rows


def _walls(src, n, said):
    # {block: stone bricks, foot: cobblestone, foot rows: 2, upstairs: spruce, weathered: yes, thick: 3,
    #  pilasters: 3, recessed: 1}
    out = [said.pop('block')[0]] if 'block' in said else []
    if 'foot' in said:
        rows = f" {said.pop('foot rows')[0]} high" if 'foot rows' in said else ''
        out += [f"{said.pop('foot')[0]}{rows} at the foot"]
    out += [f"{said.pop('thick')[0]} thick"] if 'thick' in said else []
    if 'pilasters' in said or 'recessed' in said:     # the panels between the corner pilasters
        deep = said.pop('recessed')[0] if 'recessed' in said else '1'
        out += [f"panels recessed {deep}" + (f" between pilasters {said.pop('pilasters')[0]} wide"
                                             if 'pilasters' in said else '')]
    out += [f"{said.pop('upstairs')[0]} upstairs"] if 'upstairs' in said else []
    if 'set-back bands' in said:                       # [polished diorite, deepslate bricks]: bottom up
        v = said.pop('set-back bands')[0]
        out.append(f"{' then '.join(v) if isinstance(v, list) else v} band at every set-back")
        if 'plinth' in said and _flags(src, n, said, ('plinth',)) == ['plinth']:
            out.append('with a plinth')
    return out + _flags(src, n, said, ('weathered',))


def _frontispiece(src, n, said):
    # {wide: 12, tall: 14, out: flush, band: deepslate bricks, parapet: yes, crenellated: yes, coping: polished
    #  diorite, towers: 3 wide by 20 tall, tower band: polished diorite, slits: [6, 12], slits tall: 3,
    #  passage: 4 wide by 5 tall, arched: yes, portcullis: lowered, arch ring: polished diorite,
    #  keystones: chiseled stone bricks, springers: deepslate bricks, doors: 3 in}
    out = [f"{said.pop(k)[0]} {k}" for k in ('wide', 'tall') if k in said]
    if 'out' in said:
        v = said.pop('out')[0]
        out.append('flush' if v in ('flush', '0') else f'{v.removesuffix(" out")} out')
    out += [f"{said.pop('move')[0]} of the middle"] if 'move' in said else []
    out += [f"{said.pop('band')[0]} band"] if 'band' in said else []
    out += _flags(src, n, said, ('parapet', 'crenellated'))
    out += [f"{said.pop('coping')[0]} coping"] if 'coping' in said else []
    out += [f"towers {said.pop('towers')[0]}"] if 'towers' in said else []
    out += [f"{said.pop('tower band')[0]} tower band"] if 'tower band' in said else []
    if 'slits' in said:
        rows = said.pop('slits')[0]
        tall = f" {said.pop('slits tall')[0]} tall" if 'slits tall' in said else ''
        out.append(f"slits{tall} in the towers at rows {_and(rows if isinstance(rows, list) else [rows])}")
    out += [f"passage {said.pop('passage')[0]}"] if 'passage' in said else []
    out += _flags(src, n, said, ('arched',))
    if 'portcullis' in said:
        v, line = said.pop('portcullis')
        if v in ('yes', 'true', 'raised'):
            out.append('portcullis')
        elif v in ('lowered', 'down', 'closed'):
            out.append('portcullis lowered')
        elif v not in ('no', 'false'):
            _err(src, line, f"'portcullis:' is yes, lowered or no, not '{v}'")
    out += [f'{said.pop(k)[0]} {w}' for k, w in (('arch ring', 'arch ring'), ('keystones', 'keystones'),
                                                  ('springers', 'springers')) if k in said]
    out += [f"doors {said.pop('doors')[0].removesuffix(' in')} in"] if 'doors' in said else []
    return out


def _storeys(src, n, said):
    # {count: 6, set back: 2 every 2 storeys} -> '6, set back 2 every 2 storeys'
    out = [said.pop('count')[0]] if 'count' in said else []
    return out + ([f"set back {said.pop('set back')[0]}"] if 'set back' in said else [])


def _trees(src, n, said):
    # {kind: oak, left: 6, front: 17, seed: 3} -> 'oak, 6 from left, 17 from front, seed 3'
    out = [said.pop('kind')[0]] if 'kind' in said else []
    out += [f'{said.pop(k)[0]} from {k}' for k in ('left', 'front') if k in said]
    return out + ([f"seed {said.pop('seed')[0]}"] if 'seed' in said else [])


FORMS = {   # the words that take a short mapping, its keys, and an example
    'box': (_box, ('wide', 'deep', 'tall'), '{wide: 7, deep: 5, tall: 4}'),
    'at': (_at, ('left', 'front', 'corner', 'against', 'over', 'wall'), '{left: 2, front: 3}'),
    'door': (_door, ('wall', 'block', 'wide', 'move', 'arched'), '{wall: front, block: oak}'),
    'windows': (_windows, (*WINDOW_KEYS, *(f'{k} upstairs' for k in WINDOW_KEYS if k not in
                           ('block', 'arched', 'towers', 'slits', 'between the columns'))),
                '{per wall: 2, tall: 2}'),
    'roof': (_roof, ('style', 'block', 'ridge', 'parapet', 'crenellated', 'steep', 'flush', 'solid', 'stages', 'first',
                     'stepping in', 'chamfers', 'topped with', 'spire', 'drum', 'drum thick', 'belfry', *DRUM_PARTS),
             '{style: gable, block: oak}'),
    'walls': (_walls, ('block', 'foot', 'foot rows', 'upstairs', 'weathered', 'thick', 'pilasters', 'recessed',
                       'set-back bands', 'plinth'),
              '{block: stone bricks, foot: cobblestone}'),
    'storeys': (_storeys, ('count', 'set back'), '{count: 2}'),
    'frontispiece': (_frontispiece, ('wide', 'tall', 'out', 'move', 'band', 'parapet', 'crenellated', 'coping', 'towers',
                                     'tower band', 'slits', 'slits tall', 'passage', 'arched', 'portcullis',
                                     'arch ring', 'keystones', 'springers', 'doors'),
                     '{wide: 12, tall: 14, out: 1}'),
    'trees': (_trees, ('kind', 'left', 'front', 'seed'), '{kind: oak, left: 6, front: 17, seed: 3}'),
}


def _key_text(key):
    """'per_wall' and 'Per Wall' -> 'per wall'."""
    return ' '.join(key.text.replace('_', ' ').lower().split())


def mapping_text(src, word, node, written):
    """A short mapping -> the text of its Mason line ('7 wide, 5 deep, 4 tall')."""
    if word not in FORMS:
        _err(src, node.line, f"write '{written}:' as the text of its Mason line, like '{written}: ...'; "
                             f"the {{ }} form is for {', '.join(FORMS)} only")
    read, keys, example = FORMS[word]
    said = {}
    for k, v in node.items:
        name = _key_text(k)
        if name not in keys:
            _err(src, k.line, f"'{name}' is not a part of the {word} mapping.{_hint(name, keys)} "
                              f"Its parts: {', '.join(keys)}")
        many = (word == 'windows' and name.removesuffix(' upstairs') in LISTS or
                word == 'roof' and name in ROOF_LISTS or word == 'walls' and name == 'set-back bands' or
                word == 'frontispiece' and name == 'slits')
        if word == 'windows' and name == 'slits' and isinstance(v, (Mapping, Sequence)):
            said['slits at'] = (_slit_map(src, v), k.line)   # a wall's slits of their own
            continue
        if isinstance(v, Sequence) and many and v.items and all(isinstance(i, Scalar) for i in v.items):
            said[name] = ([i.text.strip().lower() for i in v.items], k.line)
            continue
        if (isinstance(v, Sequence) and word == 'roof' and name == 'stages' and v.items
                and all(isinstance(i, Mapping) and all(isinstance(x, Scalar) for _, x in i.items) for i in v.items)):
            said[name] = ([({_key_text(a): x.text.strip().lower() for a, x in i.items}, i.line) for i in v.items],
                          k.line)
            continue
        if not isinstance(v, Scalar):
            _err(src, k.line, f"'{name}:' in the {word} mapping is one value" +
                 (", or a list of rows, like 'stages: [3, 2, 2]', or of stages, each like '- {rows: 3, in: 1}'"
                  if word == 'roof' and many else
                  ", or a list of blocks or rows, like 'front: [3, 8]'" if many else ''))
        said[name] = (v.text.strip().lower(), k.line)
    if not said:
        _err(src, node.line, f"'{written}:' needs something in its mapping, like '{written}: {example}'")
    out = read(src, node.line, said)
    if said:                                           # a part that can't stand alone ('wall' with no 'against')
        k = next(iter(said))
        _err(src, said[k][1], f"'{k}:' in the {word} mapping doesn't go with what else it says")
    return ', '.join(out)


# ------------------------------------------------------------------ reading
def _swaps(src, node, written):
    """`swap: {white concrete: pale oak, oak: spruce}` or `swap: [white
    concrete with pale oak]` -> 'white concrete with pale oak, oak with spruce'."""
    if isinstance(node, Mapping):
        out = []
        for k, v in node.items:
            if not isinstance(v, Scalar) or not v.text.strip():
                _err(src, k.line, f"'{_key_text(k)}:' in the {written} mapping is the one block it becomes, "
                                  f"like '{written}: {{white concrete: pale oak}}'")
            out.append(f'{_key_text(k)} with {v.text.strip().lower()}')
        return node.line, ', '.join(out)
    if not node.items or not all(isinstance(i, Scalar) for i in node.items):
        _err(src, node.line, f"'{written}:' is a list of swaps, each like 'white concrete with pale oak', or a "
                             f"mapping, like '{written}: {{white concrete: pale oak}}'")
    return node.line, ', '.join(i.text.strip().lower() for i in node.items)


def _value(src, word, node, written):
    """A key's value -> (line number, the text of its Mason line)."""
    if word == 'swap' and isinstance(node, (Mapping, Sequence)):
        return _swaps(src, node, written)
    if isinstance(node, Mapping):
        return node.line, mapping_text(src, word, node, written)
    if isinstance(node, Sequence):
        _err(src, node.line, f"'{written}:' takes one value: a list is for a word said more than once, "
                             f"like a second set of towers ({', '.join(REPEATS)})")
    return node.line, node.text.strip().lower()


def _building(src, facts, node, name, top=False):
    """One mapping of keys -> facts[name], each key read as a Mason line."""
    for k, v in node.items:
        written = _key_text(k)
        if top and written == BUILDINGS or not top and written == 'name':
            continue
        word = _known(written)
        if word in PART_OF:
            _err(src, k.line, PART_OF[word])
        if word not in WORDS:
            _err(src, k.line, f"unknown word '{written}'.{_hint(word, list(WORDS) + [BUILDINGS])} "
                              f"Words Mason knows: {', '.join(WORDS)}")
        if top and word not in SHARED:
            _err(src, k.line, f"'{written}:' belongs to a building: put it on an entry in the "
                              f"'{BUILDINGS}:' list")
        if name and word in SHARED:
            _err(src, k.line, f"{SHARED[word]}: write '{written}:' once, at the top of the file, "
                              f"not on the {name}")
        items = v.items if isinstance(v, Sequence) and word in REPEATS else [v]
        if isinstance(v, Sequence) and not items:
            _err(src, k.line, f"'{written}:' has an empty list")
        for item in items:
            n, text = _value(src, word, item, written)
            n = k.line if item is v else n             # the key's line, or each list item's
            if not text:
                _err(src, n, f"'{written}:' needs a value" + (", or 'yes' for the theme's block"
                                                              if word in LOOKS else ''))
            add(facts, src, n, word, text, f'{name} {written}' if name else written, name)


def parse_yaml(text, src='<text>'):
    """Read Mason's YAML form into what `words.parse` gives: {building's
    name: {word: (line number, value, value as written, word as written)}},
    '' the house."""
    try:
        root = load(text)
    except YamlError as e:
        _err(src, e.line, e.msg)
    facts = {'': {}}
    if root is None:
        return facts
    if not isinstance(root, Mapping):
        _err(src, root.line, f"the file is keys, like 'site: 1x1 chunks', and a '{BUILDINGS}:' list")
    _building(src, facts, root, '', top=True)
    key, entries = next(((k, v) for k, v in root.items if _key_text(k) == BUILDINGS), (None, None))
    if entries is None:
        return facts
    if not isinstance(entries, Sequence):
        _err(src, key.line, f"'{BUILDINGS}:' is a list: each building on lines under it, starting '- '")
    names, house = {}, None
    for entry in entries.items:
        if not isinstance(entry, Mapping):
            _err(src, entry.line, "each building is keys, like '- name: shed' then 'box: 3 wide, 2 deep, 3 tall'")
        named = next((v for k, v in entry.items if _key_text(k) == 'name'), None)
        if named is not None and not isinstance(named, Scalar):
            _err(src, named.line, "'name:' is one name, like 'name: shed'")
        name = ' '.join(named.text.lower().split()).removeprefix('the ') if named is not None else ''
        if named is not None and not name:
            _err(src, named.line, "'name:' needs a name, like 'name: shed', or leave it out for the house")
        if name == 'house':
            name = ''
        if not name:
            if house is not None:
                _err(src, entry.line, f"two houses: the entry on line {house} is the house already; "
                                      f"give this one a name, like 'name: shed'")
            house = entry.line
        elif name in names:
            _err(src, entry.line, f"two buildings called '{name}': the other is on line {names[name]}")
        elif _known(name) in WORDS:
            _err(src, named.line, f"'{name}' is a Mason word: call the building something else")
        else:
            names[name] = entry.line
        _building(src, facts, entry, name)
    if entries.items and house is None:
        _err(src, key.line, "one building is the house: leave its 'name:' out, or write 'name: house'")
    return facts


# ------------------------------------------------------------------ writing
_SPECIAL = set('-?:,[]{}#&*!|>\'"%@`')


def _yaml_scalar(text):
    """Text as a YAML value: plain when it reads back the same, else quoted."""
    plain = (text and text[0] not in _SPECIAL and text == text.strip() and ': ' not in text
             and ' #' not in text and not text.endswith(':'))
    return text if plain else '"' + text.replace('\\', '\\\\').replace('"', '\\"') + '"'


def _swap_map(said):
    """'white concrete with pale oak, oak with spruce' -> '{white concrete:
    pale oak, oak: spruce}', the swap's YAML mapping; '' when a part
    doesn't read back plain."""
    pairs = [re.fullmatch(r'(.+?)\s+with\s+(.+)', p) for p in re.split(r',|\band\b', said) if p.strip()]
    if not pairs or not all(pairs) or any(set(x) & _SPECIAL for m in pairs for x in (m[1].strip(), m[2].strip())):
        return ''
    return '{' + ', '.join(f'{m[1].strip()}: {m[2].strip()}' for m in pairs) + '}'


_BOX = re.compile(r'(\d+) wide, (\d+) deep, (\d+) tall')
_AT = re.compile(r'(\d+) from left, (\d+) from front')
_AGAINST = re.compile(r'(against|over) the ([a-z][a-z ]*?)(?:, ([a-z][a-z ]*))?')


def _short_map(word, said):
    """'7 wide, 5 deep, 4 tall' -> '{wide: 7, deep: 5, tall: 4}', '2 from
    left, 3 from front' -> '{left: 2, front: 3}', 'against the house, back
    right' -> '{against: house, wall: back right}': a box's or a place's
    mapping (FORMS), or '' when the value is said another way."""
    if word == 'box' and (m := _BOX.fullmatch(said)):
        return f'{{wide: {m[1]}, deep: {m[2]}, tall: {m[3]}}}'
    if word == 'at' and (m := _AT.fullmatch(said)):
        return f'{{left: {m[1]}, front: {m[2]}}}'
    if word == 'at' and (m := _AGAINST.fullmatch(said)) and not set(said) & _SPECIAL - {','}:
        return f'{{{m[1]}: {m[2]}' + (f', wall: {m[3]}' if m[3] else '') + '}'
    return ''


WRITTEN = 'by `python -m blockrender.mason to-yaml`'   # on the twins it writes: --check holds them to it
NOTE_AT, WIDE = 38, 110   # the column a line's note starts at; past this width it goes over its key


def _noted(row, note, indent=''):
    """A YAML line, indented, with the Mason line's note after it at
    NOTE_AT, or on a line of its own over it when the two are too long."""
    row = indent + row
    if not note:
        return [row]
    if len(row) + len(note) + 5 > WIDE:
        lead = indent.replace('- ', '  ') + '# '
        return [lead + part for part in textwrap.wrap(note, WIDE - len(lead), break_on_hyphens=False)] + [row]
    return [f'{row:<{NOTE_AT - 2}}   # {note}' if len(row) > NOTE_AT - 3 else f'{row:<{NOTE_AT - 1}}# {note}']


def to_yaml(text, src='<text>'):
    """A Mason file's YAML form: the same words and values, the shared ones
    at the top, each building an entry in `buildings:` (the house first),
    in the order the file names them, a blank line between. The note at
    the top of the file is kept, then a line naming the file it was written
    from; a note after a line goes after its key, and a note on lines of
    its own goes over the key that follows it (or at the end)."""
    facts = parse(text, src)
    source = text.splitlines()
    notes, first = [], len(source)
    for i, line in enumerate(source):
        if line.strip() and not line.lstrip().startswith('#'):
            first = i
            break
        notes.append(line.rstrip())
    while notes and not notes[-1].strip():
        notes.pop()
    if src.lower().endswith('.mason'):
        notes.append(f'# Written from {os.path.basename(src)} {WRITTEN}.')
    over, pending = {}, []                            # line number -> the note lines over it
    for n, line in enumerate(source[first:], first + 1):
        if line.lstrip().startswith('#'):
            pending.append(line.strip())
        elif line.strip():
            over[n], pending = pending, []
    tail = pending

    def note(n):
        return source[n - 1].split('#', 1)[1].strip() if '#' in source[n - 1] else ''

    top, entries = [], []
    for name, mine in facts.items():
        keys = {}                                     # the word as written -> its (line, value)s, in order
        for key, (n, _, said, written) in sorted(mine.items(), key=lambda kv: kv[1][0]):
            bare = written[len(name) + 1:] if name else written
            keys.setdefault(bare, []).append((n, said))
        rows = []
        for bare, values in keys.items():
            into = top if not name and _known(bare) in SHARED else rows
            n, said = values[0]
            for v_n, _ in values:
                into += [(c, '') for c in over.get(v_n, [])]
            word = _known(bare)
            if word == 'swap' and len(values) == 1 and _swap_map(said):
                into.append((f'{bare}: {_swap_map(said)}', note(n)))
            elif len(values) > 1:
                into.append((f'{bare}:', ''))
                into += [(f'  - {_yaml_scalar(v)}', note(v_n)) for v_n, v in values]
            else:
                into.append((f'{bare}: {_short_map(LINE_OF.get(word, word), said) or _yaml_scalar(said)}', note(n)))
        if rows or name:
            entries.append([(f'name: {_yaml_scalar(name or "house")}', '')] + rows)
    out = notes + [x for row in top for x in _noted(*row)]
    if entries:
        out += ['', f'{BUILDINGS}:'] if top else [f'{BUILDINGS}:']
        for i, rows in enumerate(entries):
            out += [''] if i else []
            out += [x for j, row in enumerate(rows) for x in _noted(*row, '  - ' if j == 0 else '    ')]
    if tail:
        out += ([''] if entries else []) + tail
    return '\n'.join(out) + '\n'
