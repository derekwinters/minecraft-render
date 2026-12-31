"""Mason's reference, as data: for each word, what the language reference
says it means, how it is written in the YAML form, its keys, the other
names it goes by and the ladder steps that add it.

    python -m blockrender.mason reference [word ...] [--json]

Everything comes from what Mason and its docs already say; nothing is
written here by hand:

    summary   the word's 'Means' cell in the Words table of
              docs/tools/mason.md (Markdown: `code` and links as written);
              the word's reader's docstring when the table has no row
    example   the first example in that row that Mason reads as the word,
              as the YAML form writes it (yaml_form.to_yaml), with the
              Mason line it came from; the row's own YAML when no Mason
              line in it reads
    scope     'site' for a key of the whole file, 'building' for a key of
              a building entry (where to_yaml puts it)
    keys      the word's YAML mapping (yaml_parts.PARTS): each key with
              the kind of value it takes, its choices when they are a
              fixed set of words, a sample value and the Mason words it
              stands for; a group (a list of mappings) with its own keys
    aliases   the other names Mason reads as the word (words.SAME_AS)
    see       the reference sections the row links to ('How a roof is
              built'), by their anchors in docs/tools/mason.md
    steps     the steps of the Mason ladder (scenes/examples/mason) whose
              file has the word and the step it builds on (its first
              note: 'the step 38 house with ...') does not
    group     what the word is for (GROUPS), from the module of Mason's
              that reads it (roof.py: 'roof'; ship.py: 'structures'),
              through MODULE_GROUP, the one table here written by hand;
              a module it doesn't name is 'other'. The top-level 'groups'
              lists each group's words in the Words table's order, and
              its 'sets': the words one module reads, together (a ship's
              mast and sails with the ship)

`reference()` gives it all as one dict; the live editor (docs/mason/
editor.md) reads it as JSON. Leaving a field out (None or empty) means no
source says it: there are no per-key descriptions, value ranges or
'needs' rules here because nothing in Mason states them as data.
"""
import glob
import os
import re

from .words import LINE_OF, REPEATS, SAME_AS, SHARED, WORDS, _known, _named, lines
from .yaml_form import parse_yaml, to_yaml
from .to_mason import to_mason
from .yaml_parts import PARTS, _sample
from .reading import MasonError
from .roof import ROOF_STYLES

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DOC = 'docs/tools/mason.md'
WORDS_HEADING = '## Words'
WORDS_ANCHOR = 'words'
LADDER = 'scenes/examples/mason'
ROW = re.compile(r'^\| (`[^|]*?) \| (.*) \| (.*) \|$')
CODE = re.compile(r'`([^`]+)`')
SEE = re.compile(r'\[([^\]]+)\]\(#([a-z0-9-]+)\)')
STEP_FILE = re.compile(r'^step(\d+[a-z]?)_')
STEP_NOTE = re.compile(r'^(?:Step (\d+[a-z]?)|Refinement after step (\d+[a-z]?)): (.*)$', re.S)
QUOTED_LINE = re.compile(r"'([a-z][a-z' -]*?):")
BUILDS_ON = re.compile(r'\bthe step (\d+[a-z]?) ')
WORD_ALTS = re.compile(r"^[a-z][a-z' -]*$")
KIND_NAMES = {'n': 'number', 'ns': 'numbers', 't': 'words', 'b': 'block', 'p': 'place', 'then': 'blocks',
              'each': 'list', 'style': 'style'}
STEP_ENDINGS = ('.mason.yaml', '.mason.yml', '.mason')   # a step's file: YAML, or Mason lines
TO_YAML_NOTE = re.compile(r'^# Written from .*\n')

# What each word is for, by the module that reads it (the live editor lists
# the words in these groups). A module not named here goes in 'other'.
GROUPS = (
    ('site', 'The site and the file'),
    ('box', 'Box, plan and storeys'),
    ('walls', 'Walls'),
    ('roof', 'Roofs'),
    ('openings', 'Doors and windows'),
    ('chimneys', 'Chimneys and towers'),
    ('outside', 'Outside: patio, yard, paths'),
    ('inside', 'Inside: stairs, rooms, furniture'),
    ('structures', 'Other buildings and structures'),
    ('other', 'Other'),
)
MODULE_GROUP = {
    'site': 'site', 'theme': 'site', 'swap': 'site', 'ground': 'site', 'headland': 'site',
    'box': 'box', 'plan': 'box', 'raised_and_sunk': 'box', 'reading': 'box', 'cellar': 'box', 'wing': 'box',
    'tiers': 'box', 'jetty': 'box',
    'walls': 'walls', 'trim': 'walls', 'skirt': 'walls', 'frontispiece': 'walls',
    'roof': 'roof', 'dormers': 'roof',
    'doors': 'openings', 'windows': 'openings', 'balcony': 'openings',
    'chimney': 'chimneys', 'tower': 'chimneys',
    'patio': 'outside', 'yard': 'outside', 'plots': 'outside', 'animal_pens': 'outside', 'path_network': 'outside',
    'stalls': 'outside',
    'furniture': 'inside', 'stairs': 'inside', 'flights': 'inside', 'hearth': 'inside', 'partition': 'inside',
    'arch_bridge': 'structures', 'bridge': 'structures', 'cliff_dock': 'structures', 'dock': 'structures',
    'enchanting_tower': 'structures', 'gatehouse': 'structures', 'gothic_tower': 'structures', 'hut': 'structures',
    'keep': 'structures', 'lava_house': 'structures', 'lighthouse': 'structures', 'mill': 'structures',
    'norse': 'structures', 'portal_hall': 'structures', 'ship': 'structures', 'tower_house': 'structures',
    'vault': 'structures', 'vault_house': 'structures', 'vault_workshop': 'structures', 'wallrun': 'structures',
    'workshop_hall': 'structures', 'rampart': 'structures', 'passage': 'structures', 'storage_cellar': 'structures',
    'others': 'structures',
}


def group_of(reader):
    """The group (GROUPS) of the word a reader reads, by the reader's module."""
    return MODULE_GROUP.get((getattr(reader, '__module__', '') or '').rsplit('.', 1)[-1], 'other')


# ------------------------------------------------------------------ the Words table
def words_table(text):
    """{word: (example cell, means cell)} from the Words table, each row's
    words (`chest walls` is 'chest wall') as Mason knows them."""
    rows, inside = {}, False
    for line in text.splitlines():
        if line.startswith('#'):
            inside = line.strip() == WORDS_HEADING
            continue
        m = inside and ROW.match(line)
        if m:
            for w in CODE.findall(m[1]):
                rows.setdefault(_known(w), (m[2], m[3]))
    return rows


def _reads(word, code):
    """`code` is a Mason line of `word` that Mason reads."""
    head, colon, _ = code.partition(':')
    if not colon or _named(head.strip().lower())[1] != word:
        return False
    try:
        to_yaml(code + '\n', 'example')        # reads the line with the word's own reader first
    except (MasonError, ValueError, KeyError, IndexError):
        return False
    return True


def yaml_example(code):
    """A Mason line -> (its YAML form, 'site' or 'building'): what to_yaml
    writes for it, the building's entry taken off."""
    out = TO_YAML_NOTE.sub('', to_yaml(code + '\n', 'example'))
    rows = out.rstrip('\n').split('\n')
    if rows[0] == 'buildings:':
        body = [r for r in rows[1:] if not r.lstrip().startswith('- name:')]
        return '\n'.join(r[4:] for r in body), 'building'
    return '\n'.join(rows), 'site'


def example_of(word, cell):
    """{'yaml', 'mason', 'scope'} for a word from its row's example cell, or None."""
    codes = CODE.findall(cell)
    mason = next((c for c in codes if _reads(word, c)), None)
    if mason:
        y, scope = yaml_example(mason)
        return {'yaml': y, 'mason': mason, 'scope': scope}
    yamls = re.findall(r'YAML `([^`]+)`', cell)
    for y in yamls:
        for scope, text in (('site', y), ('building', 'buildings:\n  - name: house\n    ' + y)):
            try:
                parse_yaml(text + '\n', 'example')
            except MasonError:
                continue
            return {'yaml': y, 'mason': None, 'scope': scope}
    return None


# ------------------------------------------------------------------ keys
def _choices(pattern):
    """A slot's pattern that is a set of words ('(?:front|back)') -> them, else None."""
    p = pattern
    if p.startswith('(?:') and p.endswith(')'):
        p = p[3:-1]
    alts = p.split('|')
    return alts if len(alts) > 1 and all(WORD_ALTS.match(a) for a in alts) else None


def _alt(alt):
    """One way a key is written -> (kind, choices or None, sample value, Mason words)."""
    if not alt.slots:
        return ('yes/no', None) if alt.fixed == 'yes' else ('fixed', [alt.fixed])
    if len(alt.slots) > 1 or alt.slots[0][0]:
        return 'mapping', None
    _, kind, pattern, _ = alt.slots[0]
    if kind == 'style':
        return 'choice', list(ROOF_STYLES)
    if kind.startswith('~'):
        got = _choices(pattern)
        return ('choice', got) if got else ('words', None)
    return KIND_NAMES.get(kind, 'words'), None


def key_entry(part):
    """{'key', 'kinds', 'choices', 'list', 'samples', 'mason'} for one key (yaml_parts.Part)."""
    if part.group:
        return {'key': part.key, 'kinds': ['group'], 'keys': [key_entry(p) for p in part.group]}
    kinds, choices = [], []
    for a in part.alts:
        kind, got = _alt(a)
        if kind not in kinds:
            kinds.append(kind)
        for c in got or ():
            if c not in choices:
                choices.append(c)
    if 'yes/no' in kinds:
        choices = ['yes', 'no'] + [c for c in choices if c not in ('yes', 'no')]
    out = {'key': part.key, 'kinds': kinds, 'samples': [_sample(a) for a in part.alts],
           'mason': [a.template for a in part.alts]}
    if choices:
        out['choices'] = choices
    if part.many:
        out['list'] = True
    return out


# ------------------------------------------------------------------ the ladder
def _first_note(text):
    """The file's first note, its lines joined: 'Step 7: the step 6 house with ...'."""
    out = []
    for line in text.splitlines():
        if not line.startswith('#'):
            break
        out.append(line[1:].strip())
    return ' '.join(out)


def _yaml_first(path):
    """Sort key: a step's YAML file before a .mason of the same name."""
    return (path.removesuffix('.yaml').removesuffix('.yml'), path.endswith('.mason'))


def ladder(root=REPO):
    """[{'step', 'file', 'stem', 'what', 'builds_on', 'words'}] for each step of
    the Mason ladder, in step order; 'what' is its first note after 'Step N: '."""
    out, seen = [], set()
    for path in sorted(glob.glob(os.path.join(root, LADDER, 'step*.mason*')), key=_yaml_first):
        name = os.path.basename(path)
        m = STEP_FILE.match(name)
        ending = next((e for e in STEP_ENDINGS if name.endswith(e)), None)
        if not m or not ending or name[:-len(ending)] in seen:
            continue                                  # a .mason beside its YAML twin: the step once
        seen.add(name[:-len(ending)])
        with open(path, encoding='utf-8') as f:
            text = f.read()
        note = STEP_NOTE.match(_first_note(text))
        what = note[3] if note else ''
        on = BUILDS_ON.search(what)
        on = on[1] if on else note[2] if note else None
        try:                                          # a YAML step's words: those of its Mason lines
            said = text if ending == '.mason' else to_mason(text, name)
            used = sorted({LINE_OF.get(w, w) for _, w, *_ in lines(said, name)})
        except MasonError:
            used = []
        number = note[1] if note and note[1] else m[1].lstrip('0') or '0'
        quoted = [LINE_OF.get(_known(q), _known(q)) for q in QUOTED_LINE.findall(what)]
        out.append({'step': number, 'file': f'{LADDER}/{name}', 'stem': name[:-len(ending)], 'what': what,
                    'builds_on': on, 'words': used, 'says': [q for q in dict.fromkeys(quoted) if q in used]})
    key = lambda s: (int(re.match(r'\d+', s['step'])[0]), s['step'])
    return sorted(out, key=key)


def steps_adding(steps):
    """{word: [step number]}: the steps whose file has the word and whose
    'builds on' step's file does not; a step that builds on none adds the
    words its note quotes ('a patio at a side ('patio: left, ...')'), or
    all its words when it quotes none (step 1)."""
    by_step = {s['step']: set(s['words']) for s in steps}
    out = {}
    for s in steps:
        if s['builds_on'] in by_step:
            new = [w for w in s['words'] if w not in by_step[s['builds_on']]]
        else:
            new = s.get('says') or s['words']
        for w in new:
            out.setdefault(w, []).append(s['step'])
    return out


# ------------------------------------------------------------------ all of it
def reference(root=REPO):
    """{'doc', 'words_anchor', 'words': {word: entry}, 'steps': {number: step}}; see the module's note."""
    with open(os.path.join(root, DOC), encoding='utf-8') as f:
        table = words_table(f.read())
    steps = ladder(root)
    adding = steps_adding(steps)
    aliases = {}
    for other, word in SAME_AS.items():
        aliases.setdefault(word, []).append(other)
    out, modules = {}, {}
    for word, reader in WORDS.items():
        row = table.get(word)
        entry = {'word': word}
        if row:
            entry['summary'], entry['source'] = row[1], 'words table'
            entry['see'] = [{'title': t, 'anchor': a} for t, a in SEE.findall(row[1])]
            got = example_of(word, row[0])
            if got:
                entry['example'] = got
        else:
            doc = (getattr(reader, '__doc__', None) or '').strip()
            if doc and getattr(reader, '__name__', '') != '<lambda>':
                entry['summary'], entry['source'] = ' '.join(doc.split()), 'docstring'
        entry['scope'] = (entry.get('example') or {}).get('scope') or ('site' if word in SHARED else 'building')
        entry['keys'] = [key_entry(p) for p in PARTS.get(word, ())]
        if aliases.get(word):
            entry['aliases'] = sorted(aliases[word])
        if word in LINE_OF:
            entry['line_of'] = LINE_OF[word]
        if word in REPEATS:
            entry['repeats'] = True
        if word in SHARED:
            entry['shared'] = SHARED[word]
        if adding.get(word):
            entry['steps'] = adding[word]
        entry['group'] = group_of(reader)
        modules[word] = getattr(reader, '__module__', '') or ''
        out[word] = entry
    order = {w: i for i, w in enumerate(table)}
    groups = []
    for g, title in GROUPS:
        words = sorted((w for w in out if out[w]['group'] == g), key=lambda w: (order.get(w, len(order)), w))
        sets = {}
        for w in words:
            sets.setdefault(modules[w], []).append(w)
        groups.append({'id': g, 'title': title, 'words': words, 'sets': list(sets.values())})
    return {'doc': DOC, 'words_anchor': WORDS_ANCHOR, 'words': out, 'groups': [g for g in groups if g['words']],
            'steps': {s['step']: {k: s[k] for k in ('file', 'stem', 'what', 'builds_on')} for s in steps}}


def describe(entry):
    """A word's entry as a few lines of text, for `reference` without --json."""
    rows = [f"{entry['word']}:"]
    if entry.get('summary'):
        rows.append('  ' + entry['summary'])
    ex = entry.get('example')
    if ex:
        rows.append('  YAML:  ' + ex['yaml'].replace('\n', '\n         '))
    for k in entry.get('keys', ()):
        kinds = '/'.join(k['kinds'])
        rows.append(f"  {k['key']}: {kinds}" + (f" ({', '.join(k['choices'])})" if k.get('choices') else ''))
    if entry.get('aliases'):
        rows.append('  also read as: ' + ', '.join(entry['aliases']))
    if entry.get('steps'):
        rows.append('  added in ladder steps: ' + ', '.join(entry['steps']))
    return '\n'.join(rows)
