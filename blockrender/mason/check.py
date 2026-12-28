"""Checking a building file before it is built: every mistake at once.

`python -m blockrender.mason build` (and `to-yaml`) call `check_file` on
each file first. It reads the file the way the compiler does, but one key
(or line) at a time, so one mistake doesn't hide the next, and says each
one on a line of its own:

    house.mason.yaml:25:5: in the shed, 'walls:': there is no block called 'chese'. Did you mean 'chest'?

the file, the line and column, the building, the key, what is wrong, and
what is allowed or meant. The words, parts and styles it accepts are the
ones the readers use (words.py, yaml_parts.PARTS, yaml_form.FORMS,
roof.ROOF_STYLES); the
value of each key is read by its word's own reader, so a file that builds
passes the check unchanged. A YAML file that YAML itself can't read
(a tab, a bad indent) stops at that line, as nothing after it can be
read.

Beyond the readers it checks what only the whole file shows: a building
named twice, a key said twice under two names ('storeys' and 'stories'),
a building that stands against, over or opens into one that isn't in
the file, 'on the bridge' with no bridge, and a sidecar's `builds_on`
that names no file. A file that passes may still fail when it is built
(a building that doesn't fit its site): that is the compiler's to say.
"""
import difflib
import os
import re
from dataclasses import dataclass

from .reading import MasonError, _block, _phrases
from .roof import ROOF_SAME_AS, ROOF_STYLES
from .site import Against, ON_ROOF
from .over import Over
from .words import LINE_OF, PART_OF, REPEATS, SAME_AS, SHARED, WORDS, YAML_ENDINGS, _known, _named, add, lines
from . import yaml_form, yaml_parts
from .yaml_subset import Mapping, Scalar, Sequence, YamlError, load as load_yaml

BUILDINGS = yaml_form.BUILDINGS
_PREFIX = re.compile(r'^.*?:(\d+): ')
NUMBERS = {('box', 'wide'), ('box', 'deep'), ('box', 'tall'), ('door', 'wide'), ('storeys', 'count'),
           ('windows', 'per wall'), ('windows', 'tall'), ('windows', 'wide'),
           ('windows', 'per wall upstairs'), ('windows', 'tall upstairs'), ('windows', 'wide upstairs')}


@dataclass
class Problem:
    """One mistake: where it is (file, line, column or None), whose it is
    ('' for the top of the file, 'house', or a building's name), the key,
    and what is wrong."""
    src: str
    line: int
    col: int | None
    building: str | None
    key: str
    msg: str

    def __str__(self):
        at = f'{self.src}:{self.line}' + (f':{self.col}' if self.col else '')
        if self.building is None:
            whose = ''
        elif self.building == '':
            whose = 'at the top of the file'
        else:
            whose = f'in the {self.building}'
        where = ', '.join(p for p in (whose, f"'{self.key}:'" if self.key else '') if p)
        return f'{at}: {where}: {self.msg}' if where else f'{at}: {self.msg}'


class MasonErrors(MasonError):
    """Every mistake the check found, one a line."""
    def __init__(self, problems):
        self.problems = problems
        super().__init__('\n'.join(map(str, problems)))


def _strip(e):
    """A reader's MasonError -> (its line number or None, the message without 'file:line: ')."""
    text = str(e)
    m = _PREFIX.match(text)
    return (int(m[1]), text[m.end():]) if m else (None, text.split(': ', 1)[-1])


def _near(word, choices):
    got = difflib.get_close_matches(word, list(choices), n=1, cutoff=0.6)
    return f" Did you mean '{got[0]}'?" if got else ''


class _File:
    """The problems of one file, and its lines for columns."""
    def __init__(self, src, text):
        self.src, self.rows, self.problems = src, text.splitlines(), []

    def col(self, line, token):
        """The column (from 1) of `token` on `line`, or None."""
        if not token or not 0 < line <= len(self.rows):
            return None
        i = self.rows[line - 1].lower().find(token.lower())
        return i + 1 if i >= 0 else None

    def add(self, line, building, key, msg, token=None):
        self.problems.append(Problem(self.src, line, self.col(line, token or key), building, key, msg))


# ------------------------------------------------------------------ the words allowed
def building_words():
    return [w for w in WORDS if w not in SHARED and w not in LINE_OF]


def top_words():
    return [w for w in WORDS if w in SHARED] + [BUILDINGS]


def _unknown(word, top, yaml=True, noun=None):
    """The message for a key Mason doesn't know, with the nearest word
    (or other name for one) and the words allowed where it is."""
    allowed = top_words() if top else building_words()
    names = {**{w: w for w in allowed}, **{k: v for k, v in SAME_AS.items() if v in allowed}}
    if not yaml:
        names = {**{w: w for w in WORDS}, **{k: v for k, v in SAME_AS.items()}}
        allowed = list(WORDS)
    got = difflib.get_close_matches(word, list(names), n=1, cutoff=0.6)
    hint = f" Did you mean '{got[0]}'?" if got else ''
    if top and not got:
        near = difflib.get_close_matches(word, building_words(), n=1, cutoff=0.6)
        if near:
            hint = f" Did you mean '{near[0]}'? It goes on a building, in the '{BUILDINGS}:' list."
    what = ('Keys at the top: ' if top else "A building's keys: ") if yaml else 'Words Mason knows: '
    if noun == 'word':
        what = "A building's words: "
    return f"unknown {noun or ('key' if yaml else 'word')} '{word}'.{hint} {what}{', '.join(allowed)}"


# ------------------------------------------------------------------ the YAML form
def _yaml_key(f, facts, k, v, building, top):
    """Check one key of a building (or the top of the file) and read it into `facts`."""
    name = '' if building in ('', 'house') else building
    whose = '' if top else (building or 'house')
    written = yaml_form._key_text(k)
    word = _known(written)
    if word not in WORDS and word not in PART_OF:
        who, w = _named(written)
        if who and w in WORDS:
            f.add(k.line, whose, written,
                  f"'{written}:' is how a Mason line names the {who}'s {w}; in the YAML form the key goes "
                  f"in the building's entry without its name: write '{w}:'"
                  + ('' if who == (building or 'house') else f", in the entry '- name: {who}'"))
        else:
            f.add(k.line, whose, written, _unknown(written, top))
        return
    before = len(f.problems)
    mapped = LINE_OF.get(word, word)
    if isinstance(v, Mapping) and (mapped in yaml_form.FORMS or yaml_parts.PARTS.get(mapped)):
        new = yaml_parts.keys(mapped)
        parts = list(dict.fromkeys([*new, *(yaml_form.FORMS[mapped][1] if mapped in yaml_form.FORMS else ())]))
        for pk, pv in v.items:
            part = yaml_form._key_text(pk)
            if (meant := yaml_parts.alias(mapped, part, parts)):   # 'width:' is 'wide:'
                part = pk.text = meant
            group = yaml_parts.part(mapped, part)
            if part == 'label':                        # any line's caption (yaml_form.mapping_text)
                continue
            if part not in parts:
                f.add(pk.line, whose, written, f"'{part}' is not a part of the {mapped} mapping."
                      f"{_near(part, parts)} Its parts: {', '.join(new or parts)}", token=pk.text)
            elif group is not None and group.group and isinstance(pv, Sequence):
                inner = [q.key for q in group.group]
                for item in pv.items:
                    for ik, _ in item.items if isinstance(item, Mapping) else ():
                        sub = yaml_form._key_text(ik)
                        if sub not in inner:
                            f.add(ik.line, whose, written, f"'{sub}' is not a part of the {mapped} "
                                  f"{part.removesuffix('s')} mapping.{_near(sub, inner)} "
                                  f"Its parts: {', '.join(inner)}", token=ik.text)
            elif (word, part) in NUMBERS and isinstance(pv, Scalar) and not re.fullmatch(r'\d+', pv.text.strip()):
                f.add(pk.line, whose, written, f"'{part}:' is a number of blocks, like '{part}: 7', "
                      f"not '{pv.text.strip()}'", token=pk.text)
            elif (word, part) in NUMBERS and isinstance(pv, Scalar) and int(pv.text) < 1:
                f.add(pk.line, whose, written, f"'{part}:' is at least 1, not '{pv.text.strip()}'", token=pk.text)
            elif word == 'roof' and part == 'style' and isinstance(pv, Scalar):
                style = pv.text.strip().lower()
                if ROOF_SAME_AS.get(style, style) not in ROOF_STYLES:
                    f.add(pk.line, whose, written, _style(style), token=pv.text)
        if len(f.problems) > before:
            return                                     # said already: the reader would only say it again
    one = {'': {}}
    try:
        yaml_form._building(f.src, one, Mapping(k.line, [(k, v)]), name, top)
    except MasonError as e:
        line, msg = _strip(e)
        if word == 'roof':
            msg = _roof_hint(f.src, line or k.line, v, msg)
        if word in yaml_form.FORMS and msg.endswith('mapping is one value'):   # a list where the reader takes none
            msg += f", not a list: write it like '{written}: {yaml_form.FORMS[word][2]}'"
        f.add(line or k.line, whose, written, msg)
        return
    mine = facts.setdefault(name, {})
    for key, fact in one.get(name, {}).items():
        if key in mine and not any(key == r or key.startswith(r + ' ') for r in REPEATS):
            f.add(k.line, whose, written, f"'{written}' says again what line {mine[key][0]} says "
                                          f"('{mine[key][3].removeprefix(name + ' ')}'): keep one")
        else:
            while key in mine:                         # a second set of towers
                key += ' 2'
            mine[key] = fact


def _style(style):
    return (f"'{style}' is not a roof style.{_near(style, list(ROOF_STYLES) + list(ROOF_SAME_AS))} "
            f"Roof styles: {', '.join(ROOF_STYLES)} (or {', '.join(ROOF_SAME_AS)})")


def _roof_hint(src, n, v, msg):
    """A roof line its reader refused: when none of its parts is a style
    and the first is no block, say that part is not a style."""
    text = yaml_form._value(src, 'roof', v, 'roof')[1] if isinstance(v, (Mapping, Scalar)) else ''
    parts = _phrases(text)
    if not parts or any(ROOF_SAME_AS.get(p, p) in ROOF_STYLES for p in parts):
        return msg
    try:
        _block(src, n, parts[0])
    except MasonError:
        return _style(parts[0])
    return msg


def _entry_at(rows, line):
    """The building whose entry holds `line`, by the nearest '- name:' above
    it (or a '- ' entry with none: the house); None outside the list."""
    for r in reversed(rows[:line - 1]):
        m = re.match(r'\s*-\s+name:\s*(.+?)\s*(?:#.*)?$', r)
        if m:
            name = m[1].strip('\'"').lower().removeprefix('the ')
            return 'house' if name in ('', 'house') else name
        if re.match(rf'{BUILDINGS}\s*:', r):
            return None
    return None


def check_yaml(text, src):
    """Every mistake in Mason's YAML form -> [Problem]."""
    f = _File(src, text)
    try:
        root = load_yaml(text)
    except YamlError as e:
        quoted = re.match(r"'([^']+)'", e.msg)
        f.add(e.line, _entry_at(f.rows, e.line), '', e.msg,
              token='\t' if 'tab' in e.msg else quoted[1] if quoted else None)
        return f.problems
    if root is None:
        f.add(1, None, '', f"the file is empty: write the site at the top and a '{BUILDINGS}:' list, like "
                           f"'site: 1x1 chunks', then '{BUILDINGS}:' and '  - name: house' with its "
                           f"'box: {{wide: 7, deep: 5, tall: 4}}'")
        return f.problems
    if not isinstance(root, Mapping):
        f.add(root.line, None, '', f"the file is keys, like 'site: 1x1 chunks', and a '{BUILDINGS}:' list")
        return f.problems
    facts, lines_of = {'': {}}, {}
    for k, v in root.items:
        if yaml_form._key_text(k) != BUILDINGS:
            _yaml_key(f, facts, k, v, '', True)
    key, entries = next(((k, v) for k, v in root.items if yaml_form._key_text(k) == BUILDINGS), (None, None))
    if entries is not None and not isinstance(entries, Sequence):
        f.add(key.line, '', BUILDINGS, "is a list: each building on lines under it, starting '- name: ...'")
        entries = None
    house = None
    for entry in entries.items if entries else []:
        if not isinstance(entry, Mapping):
            f.add(entry.line, None, BUILDINGS, "each building is keys, like '- name: shed' then "
                                               "'box: 3 wide, 2 deep, 3 tall'")
            continue
        named = next((v for k, v in entry.items if yaml_form._key_text(k) == 'name'), None)
        if named is not None and not isinstance(named, Scalar):
            f.add(named.line, None, 'name', "is one name, like 'name: shed'")
            continue
        name = ' '.join(named.text.lower().split()).removeprefix('the ') if named is not None else ''
        if named is not None and not name:
            f.add(named.line, None, 'name', "needs a name, like 'name: shed', or leave it out for the house")
        name = '' if name == 'house' else name
        building = name or 'house'
        if building in lines_of:
            f.add(named.line if named is not None else entry.line, None, 'name',
                  f"two buildings called '{building}': the other is on line {lines_of[building]}"
                  + ('' if name else "; give this one a name, like 'name: shed'"), token=named and named.text)
            building = f'{building} (line {entry.line})'
        elif name and _known(name) in WORDS:
            f.add(named.line, None, 'name', f"'{name}' is a Mason word: call the building something else",
                  token=named.text)
        lines_of.setdefault(building, entry.line)
        house = house or (None if name else entry.line)
        for k, v in entry.items:
            if yaml_form._key_text(k) != 'name':
                _yaml_key(f, facts, k, v, building, False)
    if entries and entries.items and house is None:
        f.add(key.line, '', BUILDINGS, "one building is the house: leave its 'name:' out, or write 'name: house'")
    _links(f, facts)
    return f.problems


# ------------------------------------------------------------------ both forms
def _links(f, facts):
    """Buildings that name a building the file doesn't have."""
    names = ['house'] + [t for t in facts if t and ' (line ' not in t]
    for t, mine in facts.items():
        whose = t or 'house'
        at = mine.get('at')
        if at:
            n, got, said, written = at[:4]
            who = got.who if isinstance(got, (Against, Over)) else None
            how = 'stand against' if isinstance(got, Against) else 'stand over'
            if who and who not in names:
                f.add(n, whose, 'at', f"there is no building called '{who}' to {how}.{_near(who, names)} "
                                      f"Buildings in this file: {', '.join(names)}", token=who)
            if got == 'roof' and 'bridge' in said and 'bridge' not in facts.get('', {}):
                f.add(n, whose, 'at', "'on the bridge' stands on the house's bridge deck, but the house has no "
                                      "'bridge:' key: give the house a bridge, or say where it stands on the "
                                      "site, like 'at: back left'", token='bridge')
        if 'open to' in mine:
            n, got, said, written = mine["open to"][:4]
            for who in got:
                if who not in names:
                    f.add(n, whose, 'open to', f"there is no building called '{who}' to open into."
                                               f"{_near(who, names)} Buildings in this file: {', '.join(names)}",
                          token=who)


# ------------------------------------------------------------------ the line form
def check_lines(text, src):
    """Every mistake in Mason lines that a line shows on its own, and the
    buildings named that aren't in the file -> [Problem]."""
    f = _File(src, text)
    facts = {'': {}}
    said = False
    for n, row in enumerate(text.splitlines(), 1):
        line = row.split('#', 1)[0].strip().lower()
        if not line:
            continue
        said = True
        written = line.partition(':')[0].strip()
        name, word = _named(written)
        if ':' in line and word not in WORDS and word not in PART_OF:
            who, _, last = written.rpartition(' ')
            if who and difflib.get_close_matches(last, WORDS, n=1, cutoff=0.6):   # 'shed windwos:'
                f.add(n, who.removeprefix('the '), last, _unknown(last, False, noun='word'), token=last)
            else:
                f.add(n, None, written, _unknown(word, False, yaml=False))
            continue
        try:
            for n_, word, value, written, name in lines('\n' * (n - 1) + row, src):
                add(facts, src, n_, word, value, written, name)
        except MasonError as e:
            ln, msg = _strip(e)
            if word == 'roof':
                msg = _roof_hint(src, n, Scalar(line.partition(':')[2].strip(), n), msg)
            f.add(ln or n, (name or 'house') if name else None, written.removeprefix(name + ' ') if name else word,
                  msg, token=written)
    if not said:
        f.add(1, None, '', "the file is empty: it needs a 'box:' line, like 'box: 7 wide, 5 deep, 4 tall'")
    _links(f, facts)
    return f.problems


# ------------------------------------------------------------------ a file and its sidecars
def _read(path):
    with open(path, encoding='utf-8') as fh:
        return fh.read()


def check_settings(path):
    """A sidecar's `builds_on` that names no file -> [Problem]."""
    from .load import settings
    try:
        s = settings(path, {})
    except MasonError as e:
        return [Problem(_shown(path), 1, None, None, '', _strip(e)[1])]
    if s.builds_on and not os.path.isfile(s.builds_on):
        side = next((p for p in reversed(s.sidecars) if 'builds_on' in _read(p)),
                    s.sidecars[-1] if s.sidecars else path)
        n = next((i for i, r in enumerate(_read(side).splitlines(), 1)
                  if r.strip().startswith('builds_on')), 1)
        return [Problem(_shown(side), n, None, None, '',
                        f"builds_on names '{os.path.basename(s.builds_on)}', and there is no such file in "
                        f"{_shown(os.path.dirname(s.builds_on)) or '.'}: name the Mason file this one adds to, "
                        f"or take the key out")]
    return []


def check_text(text, src):
    """Every mistake in a building file's text -> [Problem]; `src` (its
    name) says which form it is in."""
    return check_yaml(text, src) if src.lower().endswith(YAML_ENDINGS) else check_lines(text, src)


def _shown(path):
    """A path as a message shows it: from here when it is under here, else whole."""
    rel = os.path.relpath(path)
    return os.path.abspath(path) if rel.startswith('..') else rel


def check_file(path):
    """Every mistake in a building file and its sidecars -> [Problem]."""
    src = _shown(path)
    if path.endswith('.variant.toml'):                # a variant: its building checked, then built with its swaps
        from .variant import compile_variant, read
        try:
            problems = check_file(read(path)['of'])
            if not problems:
                compile_variant(path)
        except MasonError as e:
            return [Problem(src, 1, None, None, '', _strip(e)[1])]
        return problems + check_settings(path)
    problems = check_text(_read(path), src)
    return problems + check_settings(path)
