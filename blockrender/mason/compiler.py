"""Compile a Mason file to a blockrender World, deterministically.

Order: statements run top to bottom (children of a room in their written
order, at the room's place in the file), and a later statement paints over an
earlier one. A named set of LOOK-AROUND statements (LOOK_AROUND below) also
read what is already there and place only where it fits; for those checks a
weathered block counts as the block it was weathered from (the style's
weathering table), so `weather:` may go before or after them.

Nothing is random: the only variation is the style's weathering, which is a
hash of each block's position and the seed. The blocks depend on the .mason
file, the style (roles, defaults, weathering), the style's parts code and the
language version (`mason: 1`).
"""
import hashlib
import os
import re

from ..palette import PALETTE
from ..world import World, Block
from . import expr as E
from .parts import load_style
from .space import Box, Frame, OPP, VEC, SELECTORS, select, grid_map, right_of
from .syntax import MasonError, Node, Quoted, parse, suggest
from .walls import WallSpec

# ------------------------------------------------------------------ vocabulary
HEADER = ('mason', 'title', 'name', 'style', 'colourway', 'plot', 'front', 'compass', 'seed',
          'game y', 'dimensions', 'roles', 'views')
STATEMENTS = ('place', 'fill', 'clear', 'ground', 'part', 'label', 'weather')
ROOM_STATEMENTS = ('walls', 'floor', 'ceiling', 'partition', 'roof', 'door', 'window', 'beams',
                   'frame', 'shutters', 'pots', 'path', 'place', 'fill', 'clear', 'part', 'label')
# room lines that take indented lines below them: {statement: the lines they take}
CHILDREN = {'part': ('plan',), 'partition': ('door',)}
SOURCES = ('user', 'screenshot', 'estimate', 'proposal', 'agreed', 'house-style', 'style',
           'derived')
# block properties a placement may set, and how their value is read
PROPS = {'facing': 'dir3', 'wall': 'dir3', 'axis': ('x', 'y', 'z'),
         'half': ('bottom', 'top', 'lower', 'upper'), 'hinge': ('left', 'right'),
         'open': 'bool', 'lit': 'bool', 'hanging': 'bool', 'powered': 'bool',
         'waterlogged': 'bool', 'level': 'int', 'count': 'int', 'item': 'word',
         'fill': 'word', 'plant': 'block', 'part': ('head', 'foot'), 'shape': 'word',
         'type': 'word', 'face': ('floor', 'wall', 'ceiling')}
CELL_KINDS = ('leave', 'air', 'lantern post')
# what a plan's legend means when it does not say (a legend may still define these)
LEGEND_DEFAULTS = {'.': 'leave'}
# the roles a primitive uses when the line leaves them out: {statement: {option: role}},
# '' is the line's first phrase (`walls: height 5` = `walls: wall, height 5`). A style
# adds to these with style.defaults (greymantle: walls get a base course and footing).
DEFAULTS = {
    'walls': {'': 'wall'},
    'floor': {'': 'floor'},
    'ceiling': {'': 'ceiling'},
    'beams': {'': 'timber'},
    'shutters': {'': 'shutter'},
    'pots': {'': 'flower_pot_plant'},
    'path': {'': 'path'},
    'frame': {'posts': 'frame_post', 'plate': 'frame_plate'},
}
KINDS = ('room', 'area')
# the language versions this compiler reads (`mason: 1` at the top of a file)
VERSIONS = (1,)
VERSION = 1
# the statements that read what is already there and place only where it fits:
# {statement: what it looks at}. Every other statement paints regardless. For these
# checks a weathered block counts as its base block (style.weathered).
LOOK_AROUND = {
    'frame': "turns only the room's plain wall blocks into posts and plate",
    'shutters': "needs the room's wall block beside the glass (not the only block between "
                "two windows) and free cells in front",
    'pots': 'needs an empty cell beside the door, with a block under it',
    'path': 'needs a block under each step (the "over" block, if given) and an empty cell '
            'above it',
    'place': 'with "only on <block>" or "only empty": only cells holding that block, or '
             'empty cells',
    'fill': 'with "only on <block>" or "only empty": only cells holding that block, or '
            'empty cells',
    'weather': "weathers only the style's weathering block among the blocks built so far",
}
# "plan shop: s", "plan cart bay level 1: l", then optional "+ up 1" offsets
PLAN_REF = re.compile(r'^plan\s+(?P<name>.+?)(?:\s+level\s+(?P<level>\S+))?\s*:\s*(?P<ch>\S)'
                      r'(?P<rest>.*)$')
# words that say y: the layer under the plot's walking level, or a room's floor layer
GROUND_Y = -1
LEVEL_WORDS = {'ground': 'flag', 'floor': 'flag'}
# where a place / fill / clear line puts its cells: at named places (joined by "and"),
# x / y / z, ground / floor, or by a room's wall (on / in, along, up)
WHERE = {'x': 'items', 'y': 'items', 'z': 'items', 'at': 'anchors', 'on': 'text', 'in': 'text',
         'along': 'items', 'up': 'items', **LEVEL_WORDS}


class Space:
    def __init__(self, name, kind, box, node):
        self.name, self.kind, self.box, self.node = name, kind, box, node
        self.walls = None            # wall block
        self.floor_y = None          # the floor layer, when a floor: line moved it
        self.wall_y0 = 0             # first wall row above the base course
        self.wall_top = None
        self.windows = []            # [(face, [(x, y, z)])]
        self.roof_box = None         # the box round the blocks its roof: line laid
        self.doors = []              # [(face, [(x, z)], y)]
        self.spec = None             # walls.WallSpec when its walls: line names a recipe
        self.below = None            # the room it stands on (room ...: above <room>)
        self.jetty = {}              # {direction: blocks} it juts out over the room below
        self.partitions = set()      # (x, y, z) cells its partition: lines built
        self.partition_doors = []    # [(face, [(x, z)], y)] doors in its partitions


class Step:
    """What one statement did (for `explain`)."""

    def __init__(self, node, text):
        self.node, self.text = node, text
        self.placed = self.overwrote = self.removed = self.unchanged = 0
        self.standing = 0
        self.looks = None            # what a look-around line looked at (LOOK_AROUND)
        self.skipped = {}            # {reason: cells} a look-around line left alone


class Result:
    def __init__(self):
        self.world = World()
        self.labels = []             # [(text, point, side, view keys or None, node)]
        self.game_y = 0              # the in-game Y of y 0 (the file's `game y:` line)
        self.views = []              # [(spec words, node)]
        self.view_names = {}         # {'hero': 'iso front-left yaw 30'}
        self.plans = {}              # {place or part name: [Plan]} for "at plan <name>: <ch>"
        self.warnings = []           # [(node, message)]: printed by check, never fatal
        self.steps = []
        self.title = None
        self.name = None
        self.style = None
        self.frame = None
        self.spaces = {}
        self.dims = {}
        self.sources = {}
        self.variant = None
        self.path = None
        self.version = None          # the file's `mason:` version

    def canonical(self):
        """One line per block, sorted by position: 'x y z block key=value;...'"""
        lines = []
        for (x, y, z), b in sorted(self.world.blocks.items()):
            props = ';'.join(f'{k}={b.props[k]}' for k in sorted(b.props))
            lines.append(f'{x} {y} {z} {b.name} {props}'.rstrip())
        return '\n'.join(lines) + '\n'

    def hash(self):
        return hashlib.sha256(self.canonical().encode()).hexdigest()


def _bool(words, node, key):
    if not words:
        return True
    w = ' '.join(words).lower()
    if w in ('yes', 'true', 'on'):
        return True
    if w in ('no', 'false', 'off'):
        return False
    raise node.error(f'{key}: say yes or no, not "{w}"')


class Compiler:
    def __init__(self, path=None, text=None, variant=None):
        self.path = path
        self.file = os.path.relpath(path) if path else '<mason>'
        if text is None:
            with open(path) as f:
                text = f.read()
        self.text = text
        self.variant = variant
        self.r = Result()
        self.r.path = path
        self.r.variant = variant
        self.dims = self.r.dims
        self.frame = Frame()
        self.roles = {}
        self.defaults = {}
        self.style = None
        self.seed = None
        self.game_y = 0              # the in-game Y of y 0 (`game y:`), for the weathering hash
        self.plot = None
        self.border = 0
        self.cur_room = None         # the room the statement being run is under
        self._track = None           # cells put() writes, while a roof records its box
        self._skip = None            # {reason: cells} while a look-around line runs
        self.weathered = {}          # {weathered block: its base block} (the style's)
        self.errors = []             # [(file, line, message)]: every meaning error
        self.failed = set()          # what a failed line would have defined (see guard)
        self.game_y_given = False    # the file has a game y: line (none counts)
        self.no_weather = set()      # cells a recipe with weathers=False laid

    # ------------------------------------------------------------ entry
    def run(self):
        """Compile. Every meaning error is collected (a failing line is skipped and the
        next one runs); errors that only follow from an earlier failure are dropped.
        Raises one MasonError listing them all, sorted by line."""
        nodes = parse(self.text, self.file)
        try:
            body = self.header(nodes)
        except MasonError as e:                  # the header is needed by every line
            self.note(e, None)
            body = None
        if body is None:
            self.raise_errors()
        for n in body:
            self.guard(n, lambda n=n: self.statement(n, None), None)
        have = [' '.join(w) for w, _ in self.r.views]
        names = self.r.view_names
        labels = []
        for t, pt, side, views, node in self.r.labels:
            keys = []
            try:
                for v in views or ():
                    k = names.get(v, v)
                    if k not in have:
                        known = list(names) + [h for h in have if h not in names.values()]
                        raise self.needs(node, f'label "{t}": no view "{v}"'
                                               f'{suggest(v, known + have)}; the views are: '
                                               f'{", ".join(known) or "none"}', 'views')
                    keys.append(k)
            except MasonError as e:
                self.note(e, None)
                continue
            labels.append((t, pt, side, keys if views is not None else None, node))
        self.r.labels = labels
        from .views import cutaway_room            # views imports the renderer: load late
        for words, node in self.r.views:
            try:
                cutaway_room(self.r, words, node)
            except MasonError as e:
                self.note(e, None)
        self.raise_errors()
        owner = {}
        for st in self.r.steps:
            for p in st._touched:
                owner[p] = st
        for p, st in owner.items():
            if p in self.r.world.blocks:
                st.standing += 1
        return self.r

    # ------------------------------------------------------------ errors
    @staticmethod
    def needs(node, msg, *keys):
        """An error that may only follow from an earlier failed line: it is dropped
        when any of `keys` (a place, a DIMENSION, 'plan <name>', 'room <name>',
        'views') is in self.failed."""
        e = node.error(msg) if node is not None else MasonError(msg)
        e.needs = keys
        return e

    def note(self, e, room):
        """Record a MasonError from one line, unless it follows from an earlier one."""
        if self.failed & set(getattr(e, 'needs', ()) or ()):
            return
        self.errors.extend(e.problems)
        if room is not None:
            self.failed.add(f'room {room.name}')

    def raise_errors(self):
        if self.errors:
            probs = sorted(set(self.errors), key=lambda p: (p[1] or 0, p[2]))
            raise MasonError(probs[0][2], probs[0][0], probs[0][1], probs)

    # ------------------------------------------------------------ look-around
    def plain(self, name):
        """A block as the look-around statements see it: a weathered block (cracked
        or mossy, from the style's weathering table) counts as its base block."""
        return self.weathered.get(name, name)

    def counts_as(self, name, want):
        """True when a block `name` is `want`, or was weathered from it."""
        return name == want or self.plain(name) == want

    def looks(self, statement):
        """Mark the running line as a look-around line (for explain)."""
        if self._skip is not None:
            self._looks = LOOK_AROUND[statement]

    def skip(self, reason):
        """A look-around line left a cell alone, and why (for explain)."""
        if self._skip is not None:
            self._skip[reason] = self._skip.get(reason, 0) + 1

    def guard(self, n, fn, room):
        """Run one line; on a meaning error, note it and mark what the line would
        have defined as failed, so later lines that need it stay quiet."""
        try:
            fn()
        except MasonError as e:
            self.note(e, room)
            w = n.head.split()
            if w and w[0] in KINDS:                       # room hut: / area yard:
                self.failed.add(' '.join(w[1:]))
            elif w and w[0] == 'plan':                    # plan hut level 0:
                k = w.index('level') if 'level' in w else len(w)
                self.failed.add('plan ' + ' '.join(w[1:k]))
            elif n.head == 'part' and n.value:
                self.failed.add('plan ' + n.value.split(',')[0].strip().lower())

    # ------------------------------------------------------------ header
    def header(self, nodes):
        seen, body = {}, []
        variants = {}
        for n in nodes:
            h = n.head
            if h.startswith('variant '):
                variants[h[8:].strip()] = n
                continue
            if h == 'build':
                raise n.error(f'the title line is "title:", e.g. "title: {n.value or "Market stall"}"')
            if h in HEADER:
                if h in seen:
                    raise n.error(f'"{h}" is given twice (first on line {seen[h].line})')
                seen[h] = n
                continue
            body.append(n)
        g = lambda k: seen.get(k)                                   # noqa: E731
        self.version_line(g('mason'), nodes)
        self.r.title = g('title').value if g('title') else None
        stem = os.path.splitext(os.path.basename(self.path or 'build.mason'))[0]
        self.r.name = g('name').value if g('name') else stem
        if g('front'):
            f = g('front').value.strip()
            if f not in VEC:
                raise g('front').error(f'front: one of +x, -x, +z, -z, not "{f}"')
            self.frame = Frame(f)
        if g('compass'):
            n = g('compass')
            w = n.value.split()
            if len(w) != 2 or w[0] != 'north' or w[1] not in VEC:
                raise n.error('compass: write it as "north -z" (which way north points)')
            self.frame = Frame(self.frame.front, w[1])
        self.r.frame = self.frame
        if g('dimensions'):
            for d in g('dimensions').children:
                try:
                    self.dimension(d)
                except MasonError as e:
                    self.note(e, None)
                    self.failed.add(d.head)
        if g('plot'):
            self.plot_line(g('plot'))
        self.game_y_given = g('game y') is not None
        if g('game y') and g('game y').value.strip().lower() != 'none':
            self.game_y = E.number(g('game y').value.strip(), self.dims, g('game y'))
        self.r.game_y = self.game_y
        # style, colourway, roles (+ variant)
        sname = g('style').value.strip() if g('style') else 'plain'
        self.style = load_style(sname, os.path.dirname(os.path.abspath(self.path or '.')),
                                g('style'))
        self.r.style = self.style
        self.weathered = dict(getattr(self.style, 'weathered', None) or {})
        self.defaults = {k: dict(v) for k, v in DEFAULTS.items()}
        for k, v in (getattr(self.style, 'defaults', None) or {}).items():
            self.defaults.setdefault(k, {}).update(v)
        colourway = g('colourway').value.strip() if g('colourway') else None
        overrides = {}
        if g('roles'):
            overrides.update(self.role_lines(g('roles')))
        if self.variant is not None:
            if self.variant not in variants:
                raise MasonError(f'no variant "{self.variant}"{suggest(self.variant, variants)}; '
                                 f'have: {", ".join(variants) or "none"}', self.file)
            for c in variants[self.variant].children:
                if c.head == 'roles':
                    overrides.update(self.role_lines(c))
                elif c.head == 'colourway':
                    colourway = c.value.strip()
                else:
                    raise c.error(f'a variant holds roles: and colourway:, not "{c.head}"'
                                  f'{suggest(c.head, ("roles", "colourway"))}')
        for v, n in variants.items():
            for c in n.children:
                if c.head not in ('roles', 'colourway'):
                    raise c.error(f'a variant holds roles: and colourway:, not "{c.head}"'
                                  f'{suggest(c.head, ("roles", "colourway"))}')
                if c.head == 'roles':
                    self.role_lines(c)
        try:
            self.roles = self.style.roles(colourway, overrides)
        except KeyError as e:
            raise (g('colourway') or g('style') or MasonError).error(str(e)) if (
                g('colourway') or g('style')) else MasonError(str(e))
        self.variants = list(variants)
        self.seed = g('seed').value.strip() if g('seed') else self.style.default_seed
        if g('views'):
            try:
                self.views_line(g('views'))
            except MasonError as e:
                self.note(e, None)
                self.failed.add('views')
        return body

    def version_line(self, n, nodes):
        """`mason: 1`: the language version the file is written in. Missing, the
        file is read as version 1, with a warning."""
        if n is None:
            first = nodes[0] if nodes else Node('', '', 1, self.file, 0)
            self.r.warnings.append((first, f'no "mason: {VERSION}" line; reading the file as '
                                           f'Mason {VERSION} (add "mason: {VERSION}" at the top)'))
            self.r.version = VERSION
            return
        v = n.value.strip()
        if not v.isdigit() or int(v) not in VERSIONS:
            raise n.error(f'mason: {v or "?"}: this compiler reads Mason '
                          f'{", ".join(map(str, VERSIONS))} (write "mason: {VERSION}")')
        self.r.version = int(v)

    def dimension(self, d):
        if not E.NAME.match(d.head):
            raise d.error(f'dimension names are UPPER_CASE words, like HUT_WIDTH, not "{d.head}"')
        if d.head in self.dims:
            raise d.error(f'dimension {d.head} is given twice')
        ph = d.phrases()
        if len(ph) < 2:
            raise d.error(f'{d.head}: add where the number comes from, e.g. '
                          f'"{d.head}: {d.value or 5}, estimate" ({", ".join(SOURCES)})')
        self.dims[d.head] = E.number(' '.join(ph[0]), self.dims, d)
        src = ph[1][0].lower().rstrip(':')
        if src not in SOURCES:
            raise d.error(f'{d.head}: source "{ph[1][0]}" is not one of {", ".join(SOURCES)}'
                          f'{suggest(src, SOURCES)}')
        self.r.sources[d.head] = ', '.join(' '.join(p) for p in ph[1:])

    def role_lines(self, n):
        out = {}
        for c in n.children:
            v = c.value.strip()
            if not v or len(v.split()) != 1:
                raise c.error(f'role {c.head}: give one block id, e.g. "{c.head}: stone_bricks"')
            if v not in PALETTE:
                raise c.error(f'role {c.head}: unknown block "{v}"{suggest(v, PALETTE)}')
            out[c.head] = v
        return out

    def plot_line(self, n):
        ph = n.phrases()
        w = ph[0]
        if len(w) != 3 or w[1] != 'by':
            raise n.error(f'plot: write the size as "16 by 16" (width by depth)'
                          + (', not with "x"' if len(w) == 3 and w[1] == 'x' else ''))
        wx, wz = E.number(w[0], self.dims, n), E.number(w[2], self.dims, n)
        opts = self.opts(ph[1:], {'border': 'int'}, n)
        self.border = opts.get('border', 0)
        self.plot = Space('plot', 'plot', Box(0, wx - 1, 0, 0, 0, wz - 1), n)
        self.r.spaces['plot'] = self.plot

    VIEW_KINDS = ('iso', 'plan', 'cutaway', 'front', 'back', 'left', 'right', 'section')

    def views_line(self, n):
        """`views: hero = iso front-left yaw 30, plan level 0, ...`: each picture,
        optionally named (`name = view`) so labels can say `on hero`."""
        names = self.r.view_names
        for ph in n.phrases():
            name = None
            if '=' in ph:
                k = ph.index('=')
                name, ph = ' '.join(ph[:k]).lower(), ph[k + 1:]
                if not name or not ph:
                    raise n.error('name a view as "hero = iso front-left" (a name, =, the view)')
                if name.split()[0] in self.VIEW_KINDS:
                    raise n.error(f'view name "{name}" starts with a view word; pick another, '
                                  f'e.g. "hero"')
                if name in names:
                    raise n.error(f'view name "{name}" is given twice')
            if ph[0] not in self.VIEW_KINDS:
                raise n.error(f'unknown view "{" ".join(ph)}"{suggest(ph[0], self.VIEW_KINDS)}')
            key = ' '.join(ph)
            if any(' '.join(w) == key for w, _ in self.r.views):
                raise n.error(f'view "{key}" is listed twice')
            self.r.views.append((ph, n))
            if name:
                names[name] = key

    # ------------------------------------------------------------ words
    def block(self, word, node):
        """A role or block word -> block id."""
        if word in self.roles:
            return self.roles[word]
        if word in PALETTE:
            return word
        raise node.error(f'unknown block or role "{word}"'
                         f'{suggest(word, list(dict.fromkeys([*self.roles, *PALETTE])))}')

    def opts(self, phrases, schema, node, props=False):
        """Read `key value` phrases. Returns {key: value} (and {prop: value} under
        '_props' when props=True). Multi-word keys match first."""
        out, pr = {}, {}
        keys = sorted(schema, key=lambda k: -len(k.split()))
        for ph in phrases:
            low = [w.lower() for w in ph]
            hit = None
            for k in keys:
                kw = k.split()
                if low[:len(kw)] == kw:
                    hit = k
                    break
            if hit is None:
                if props and low[0] in PROPS:
                    pr[low[0]] = self.prop(low[0], ph[1:], node)
                    continue
                choices = list(schema) + (list(PROPS) if props else [])
                raise node.error(f'unknown word "{ph[0]}" in "{" ".join(ph)}"'
                                 f'{suggest(low[0], choices)}; this line takes: '
                                 f'{", ".join(choices) or "nothing more"}')
            if hit in out:
                raise node.error(f'"{hit}" is given twice')
            out[hit] = self.value(schema[hit], ph[len(hit.split()):], node, hit)
        if props:
            out['_props'] = pr
        return out

    def value(self, typ, words, node, key):
        text = ' '.join(words)
        if isinstance(typ, tuple):
            w = text.lower()
            if w not in typ:
                raise node.error(f'{key}: one of {", ".join(typ)}, not "{text}"{suggest(w, typ)}')
            return w
        if typ == 'flag':
            if words:
                raise node.error(f'"{key}" takes no value (found "{text}")')
            return True
        if not words and typ != 'bool':
            raise node.error(f'"{key}" needs a value')
        if typ == 'int':
            return E.number(text, self.dims, node)
        if typ == 'span':
            return E.span(text, self.dims, node)
        if typ == 'items':
            return E.items(text, self.dims, node)
        if typ == 'list':
            return E.values(text, self.dims, node)
        if typ == 'dir':
            if len(words) != 1:
                raise node.error(f'{key}: one direction word, not "{text}"')
            return self.frame.dir(words[0], node, flat=True)
        if typ == 'dir3':
            if len(words) != 1:
                raise node.error(f'{key}: one direction word, not "{text}"')
            return self.frame.dir(words[0], node)
        if typ == 'word':
            if len(words) != 1:
                raise node.error(f'{key}: one word, not "{text}"')
            return words[0]
        if typ == 'words':
            return list(words)
        if typ == 'text':
            return text
        if typ == 'bool':
            return _bool(words, node, key)
        if typ == 'block':
            if len(words) != 1:
                raise node.error(f'{key}: one block or role, not "{text}"')
            return self.block(words[0], node)
        if typ == 'block?':                        # a block or role, or "none" for nothing
            if len(words) != 1:
                raise node.error(f'{key}: one block or role (or none), not "{text}"')
            return None if words[0].lower() == 'none' else self.block(words[0], node)
        if typ == 'blocks':
            return [self.block(w, node) for w in words if w != 'and']
        if typ == 'anchor':
            return self.anchor(text, node)
        if typ == 'anchors':                        # 'awning.front-left and awning.front-right'
            return [self.anchor(t, node) for t in re.split(r'\s+and\s+', text.strip())]
        if typ == 'axislist':                       # 'x 4 and 6 and 8'
            if words[0].lower() not in ('x', 'z'):
                raise node.error(f'{key}: start with x or z, e.g. "{key} x 4 and 6"')
            return words[0].lower(), E.values(' '.join(words[1:]), self.dims, node)
        raise AssertionError(typ)

    def prop(self, key, words, node):
        typ = PROPS[key]
        v = self.value(typ, words, node, key)
        return v

    def anchor(self, text, node):
        """A named position -> Box:
            hut, hut.inside.back + up 2     a place and its parts, moved
            front door, left window         a room's door or windows on that wall
            plan shop: s                    the cells a plan drew with s (also
                                            "plan cart bay level 1: l")"""
        m = PLAN_REF.match(text.strip())
        if m:
            box, rest = self.plan_anchor(m, node), m.group('rest')
            parts = [''] + [p.strip() for p in rest.split(' + ')[1:]] if rest.strip() else ['']
            if rest.strip() and not rest.strip().startswith('+'):
                raise node.error(f'at plan ...: "{rest.strip()}": one character after the colon, '
                                 f'then offsets like "+ up 1"')
        else:
            parts = [p.strip() for p in text.split(' + ')]
            box = self.place_anchor(parts[0], node)
        sp = getattr(box, 'space', None)
        for off in parts[1:]:
            w = off.split()
            if len(w) < 2:
                raise node.error(f'"+ {off}": write an offset as "+ up 2" or "+ left 1"')
            d = self.frame.dir(w[0], node)
            box = box.shift(d, E.number(' '.join(w[1:]), self.dims, node))
        box.space = sp
        return box

    def place_anchor(self, base, node):
        segs = base.split('.')
        name = segs[0].strip()
        sp = self.r.spaces.get(name)
        if sp is None:
            w = name.split()
            if len(w) == 2 and w[1] in ('door', 'window', 'windows') and len(segs) == 1:
                return self.opening_anchor(w[0], w[1].rstrip('s'), node)
            raise self.needs(node, f'unknown place "{name}"{suggest(name, self.r.spaces)}; '
                             f'have: {", ".join(self.r.spaces) or "none (declare a room or area)"}'
                             f'; a door or windows are named by their wall: "front door"', name)
        box = sp.box
        for s in segs[1:]:
            s = s.strip()
            low = s.lower()
            if s == 'usable' and sp.kind == 'plot':
                box = box.inset(self.border)
                continue
            if low not in SELECTORS:
                raise node.error(f'unknown part "{s}" of {name}{suggest(s, SELECTORS)}')
            if low == 'floor':                     # the floor layer, like the word "floor"
                if sp.kind != 'room':
                    raise node.error(f'{name}.floor: {name} is not a room, so it has no floor; '
                                     f'say "ground" for the ground layer')
                if box is sp.box:
                    box = box.inset(1)
                fy = self.floor_layer(sp)
                box = box.replace(y0=fy, y1=fy)
            elif low == 'roof':
                if sp.roof_box is None:
                    raise self.needs(node, f'{name}.roof: {name} has no roof yet (a roof: line '
                                           f'above this one)', f'room {name}')
                box = sp.roof_box
            else:
                box = select(box, s, self.frame, node)
        box.space = sp
        return box

    def opening_anchor(self, wall, kind, node):
        """'front door' / 'left window': the room's door (or windows) on that wall,
        in the room the line is under, else the one room that has it."""
        d = self.frame.dir(wall, node, flat=True)
        rooms = [self.cur_room] if self.cur_room is not None else \
            [sp for sp in self.r.spaces.values() if sp.kind == 'room']
        hits = []
        for sp in rooms:
            if kind == 'door':
                ds = [q for q in sp.doors if q[0] == d]
                if len(ds) > 1:
                    raise node.error(f'{sp.name} has {len(ds)} doors on its {wall} wall; '
                                     f'point at one with x / z instead')
                if ds:
                    _, cells, y = ds[0]
                    hits.append((sp, [(x, yy, z) for x, z in cells for yy in (y, y + 1)]))
            else:
                cells = [c for f, cs in sp.windows if f == d for c in cs]
                if cells:
                    hits.append((sp, cells))
        if not hits:
            who = (f'{rooms[0].name} has no' if len(rooms) == 1 else 'no room has a')
            raise self.needs(node, f'{who} {kind} on its {wall} wall (yet: doors and windows '
                                   f'must come before the line that names them)',
                             *(f'room {sp.name}' for sp in rooms))
        if len(hits) > 1:
            raise node.error(f'"{wall} {kind}": rooms {", ".join(h[0].name for h in hits)} all '
                             f'have one; write the line under one of them (on <room>:)')
        sp, cells = hits[0]
        xs, ys, zs = zip(*cells)
        box = Box(min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))
        box.space = sp
        return box

    def plan_anchor(self, m, node):
        """'plan shop: s' -> the box round every cell the plan drew with s."""
        name, ch = ' '.join(m.group('name').split()), m.group('ch')
        plans = self.r.plans.get(name)
        if not plans:
            raise self.needs(node, f'at plan {name}: no plan of "{name}" above this line'
                             f'{suggest(name, self.r.plans)}; plans so far: '
                             f'{", ".join(self.r.plans) or "none"}', f'plan {name}')
        if m.group('level') is not None:
            lv = E.number(m.group('level'), self.dims, node)
            plans = [p for p in plans if p.level == lv]
            if not plans:
                raise self.needs(node, f'at plan {name}: no plan of {name} at level {lv}',
                                 f'plan {name}')
        cells = []
        for p in plans:
            if p.level is None:
                raise node.error(f'at plan {name}: that plan has no level to point at')
            cells += [(x, p.level, z) for x, z in p.where(ch)]
        if not cells:
            used = sorted({c for p in plans for _, _, c in p.cells})
            raise node.error(f'at plan {name}: "{ch}" is not drawn in it; its grid uses: '
                             f'{" ".join(used)}')
        xs, ys, zs = zip(*cells)
        box = Box(min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))
        box.space = self.r.spaces.get(name)
        return box

    # ------------------------------------------------------------ positions
    def level_y(self, o, node, room):
        """The y that `ground` or `floor` names, or None when neither is given."""
        said = [k for k in LEVEL_WORDS if o.get(k)]
        if not said:
            return None
        if len(said) > 1 or 'y' in o:
            raise node.error(f'give one of y, ground or floor, not {" and ".join(said + (["y"] if "y" in o else []))}')
        if said[0] == 'ground':
            return GROUND_Y
        sp = getattr(o.get('at'), 'space', None) or room
        if sp is None or sp.kind != 'room':
            raise node.error('floor: which room? write the line under the room (or on <room>:), '
                             'or with "at <room>"; outside a room say "ground"')
        return self.floor_layer(sp)

    @staticmethod
    def floor_layer(sp):
        return sp.floor_y if sp.floor_y is not None else sp.box.y0 - 1

    def cells(self, o, node, default_y=0, room=None):
        """Cells from at / x / y / z (each a list of ranges; lists multiply), with
        `ground` or `floor` for y."""
        box = o.get('at')
        if isinstance(box, list):                  # at A and B: each place's cells in turn
            return [c for b in box for c in self.cells({**o, 'at': b}, node, default_y, room)]
        axes = {}
        ly = self.level_y(o, node, room)
        if ly is not None:
            axes['y'] = [ly]
        for a in ('x', 'y', 'z'):
            if a in axes:
                continue
            if a in o:
                axes[a] = [v for lo, hi in o[a] for v in range(min(lo, hi), max(lo, hi) + 1)]
            elif box is not None:
                lo, hi = getattr(box, a + '0'), getattr(box, a + '1')
                axes[a] = list(range(lo, hi + 1))
            elif a == 'y':
                axes[a] = [default_y]
            else:
                raise node.error(f'say where: give {a} (or "at" a named place)')
        return [(x, y, z) for x in axes['x'] for y in axes['y'] for z in axes['z']]

    # ------------------------------------------------------------ execution
    def statement(self, n, room):
        self.cur_room = room
        h = n.head
        words = h.split()
        if words[0] == 'plan' and len(words) >= 2:
            return self.step(n, lambda: self.plan(n))
        if words[0] == 'on' and len(words) >= 2:
            name = ' '.join(words[1:])
            sp = self.r.spaces.get(name)
            if sp is None:
                raise self.needs(n, f'on {name}: unknown place{suggest(name, self.r.spaces)}',
                                 name)
            if n.value:
                raise n.error(f'"on {name}:" takes no value; put its lines below it')
            for c in n.children:
                self.guard(c, lambda c=c: self.statement(c, sp), sp)
            return
        if words[0] in KINDS and len(words) >= 2:
            if room is not None:
                raise n.error(f'"{words[0]} {" ".join(words[1:])}" belongs at the top level, '
                              f'not inside {room.name}')
            return self.declare(n, words[0], ' '.join(words[1:]))
        allowed = ROOM_STATEMENTS if room is not None else STATEMENTS
        if h in allowed:
            if n.children and h not in CHILDREN:
                raise n.error(f'"{h}" takes no indented lines below it')
            if not n.value and h in self.defaults:
                raise n.error(f'"{h}:" with nothing after the colon looks like a heading whose '
                              f'indented lines are missing; write "{h}: default" for the '
                              f'defaults, or name what you want')
            fn = getattr(self, 'st_' + h)
            if h == 'label':
                return fn(n, room)
            return self.step(n, lambda: fn(n, room))
        first = n.value.split(',')[0].strip().lower() if n.value else ''
        if first in KINDS:
            rest = n.value.split(',', 1)[1].strip() if ',' in n.value else 'x 2..10, z 2..10'
            raise n.error(f'write the kind first, then the name: "{first} {h}: {rest}"')
        choices = list(allowed) + (['plan <place> level N', 'on <place>', 'room <name>',
                                    'area <name>'] if room is None else ['plan'])
        if h in HEADER or h.startswith('variant'):
            raise n.error(f'"{h}" belongs at the top level, not inside {room.name}')
        if room is not None and h in STATEMENTS + HEADER:
            raise n.error(f'"{h}" cannot go inside a room')
        raise n.error(f'unknown statement "{h}"{suggest(h, list(allowed) + list(HEADER))}; '
                      f'one of: {", ".join(choices)}')

    def step(self, n, fn):
        w = self.r.world.blocks
        before = dict(w)
        self._skip, self._looks = {}, None
        try:
            fn()
        finally:
            skipped, looks, self._skip, self._looks = self._skip, self._looks, None, None
        st = Step(n, f'{n.head}: {n.value}'.rstrip(': '))
        st.looks, st.skipped = looks, skipped
        touched = []
        for p, b in w.items():
            old = before.get(p)
            if old is None:
                st.placed += 1
                touched.append(p)
            elif old is not b and (old.name != b.name or old.props != b.props):
                st.placed += 1
                st.overwrote += 1
                touched.append(p)
        for p in before:
            if p not in w:
                st.removed += 1
                touched.append(p)
        st._touched = touched
        self.r.steps.append(st)

    def declare(self, n, kind, name):
        if name in self.r.spaces:
            raise n.error(f'"{name}" is already used (line {self.r.spaces[name].node.line})')
        o = self.opts(n.phrases(), {'x': 'span', 'z': 'span', 'y': 'span', 'at': 'anchor',
                                    'on': 'text', 'in': 'text', 'along': 'items',
                                    'up': 'items', 'above': 'text', 'jetty': 'words'}, n)
        below, jetty = None, {}
        if 'jetty' in o and 'above' not in o:
            raise n.error(f'{name}: a jetty juts out over the room below; write '
                          f'"above <room>, jetty front 1"')
        if 'above' in o:
            below, jetty = self.above(o, n, kind, name)
        if below is not None:
            b = below.box
            box = Box(*o.get('x', (b.x0, b.x1)), below.wall_top + 2, below.wall_top + 2,
                      *o.get('z', (b.z0, b.z1)))
            for d, k in jetty.items():                 # the jettied walls move out
                edge = {'+x': 'x1', '-x': 'x0', '+z': 'z1', '-z': 'z0'}[d]
                box = box.replace(**{edge: getattr(box, edge) + (k if d[0] == '+' else -k)})
        elif 'on' in o or 'in' in o:
            xs, ys, zs = zip(*self.wall_cells(o, n)[0])
            box = Box(min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))
        elif 'at' in o:
            b = o['at']
            r = {a: o.get(a, (getattr(b, a + '0'), getattr(b, a + '1'))) for a in 'xyz'}
            box = Box(*r['x'], *r['y'], *r['z'])
        else:
            for a in ('x', 'z'):
                if a not in o:
                    raise n.error(f'{name}: give its {a} range, e.g. "{a} 2..10"')
            box = Box(*o['x'], *o.get('y', (0, 0)), *o['z'])
        sp = Space(name, kind, box, n)
        sp.below, sp.jetty = below, jetty
        self.r.spaces[name] = sp
        for c in n.children:
            if kind == 'area' and c.head in ('walls', 'floor', 'ceiling', 'partition', 'door',
                                             'window', 'beams', 'frame', 'shutters', 'pots',
                                             'path'):
                self.note(c.error(f'"{c.head}" needs a room; {name} is an area'), sp)
                continue
            self.guard(c, lambda c=c: self.statement(c, sp), sp)

    def above(self, o, n, kind, name):
        """`above <room>, jetty front 1 and left 1`: the room below, and {direction:
        blocks} for each wall that juts out over it. The new room stands on the
        floor layer just over the room below's top row: its walking level is
        that room's top + 2."""
        if kind != 'room':
            raise n.error(f'{name}: "above" stacks a room on a room; {name} is an area')
        if 'y' in o:
            raise n.error(f'{name}: "above" gives its y (the room below\'s top + 2); leave out y')
        other = o['above'].strip()
        below = self.r.spaces.get(other)
        if below is None or below.kind != 'room':
            raise self.needs(n, f'{name}: above "{other}": no room of that name above this line'
                                f'{suggest(other, self.r.spaces)}', other, f'room {other}')
        if below.wall_top is None:
            raise self.needs(n, f'{name}: above {other}: {other} has no walls: line yet, so it '
                                f'has no top to stand on', f'room {other}')
        jetty = {}
        words = o.get('jetty') or []
        for part in ' '.join(words).split(' and ') if words else ():
            w = part.split()
            if len(w) != 2:
                raise n.error(f'jetty: write a wall and how far it juts, e.g. "jetty front 1" '
                              f'or "jetty front 1 and left 1", not "{part}"')
            d = self.frame.dir(w[0], n, flat=True)
            if d in jetty:
                raise n.error(f'jetty: the {w[0]} wall is given twice')
            jetty[d] = E.number(w[1], self.dims, n)
        return below, jetty

    # ---------------------------------------------------------- statements
    def put(self, x, y, z, block, props=None):
        self.r.world.blocks[(x, y, z)] = Block(block, dict(props or {}))
        if self._track is not None:
            self._track.append((x, y, z))

    def st_place(self, n, room):
        ph = n.phrases()
        if not ph:
            raise n.error('place: what? e.g. "place: lantern, x 3, z 4"')
        kind = ph[0]
        o = self.opts(ph[1:], {**WHERE, 'only on': 'block', 'only empty': 'flag',
                               'height': 'int', 'post': 'block', 'light': 'block'},
                      n, props=True)
        cells, wall = self.where_cells(o, n, room)
        if (wall and 'wall' not in o['_props'] and 'facing' not in o['_props']
                and ' '.join(kind).lower() != 'lantern post'):
            o['_props']['wall'] = wall
        self.place_kind(kind, o['_props'], cells, n, o)

    def where_cells(self, o, n, room):
        """Cells from a place/fill/clear line: on / in a wall, or at / x / y / z.
        Returns (cells, the wall property for `on`, else None)."""
        if 'on' in o or 'in' in o:
            return self.wall_cells(o, n)
        for k in ('along', 'up'):
            if k in o:
                raise n.error(f'"{k}" counts along a wall: add "on <room>.inside.<side>" '
                              f'(inside), "on <room>.<side>" (outside) or "in <room>.<side>" '
                              f'(in the wall itself)')
        return self.cells(o, n, room=room), None

    def wall_columns(self, sp, d):
        """The (x, z) columns of room sp's wall on side d, corner to corner, in
        counting order. One rule, the same inside and outside: the front and back
        walls count from their LEFT end (the house's left, as seen from outside
        facing its front), the left and right walls from their FRONT end. Index 0
        is the corner, 1 the first block past it."""
        f = self.frame
        key = VEC[f.right] if d in (f.front, OPP[f.front]) else VEC[OPP[f.front]]
        return sorted({(x, z) for x, _, z in sp.box.face(d).cells()},
                      key=lambda c: c[0] * key[0] + c[1] * key[1])

    def along(self, sp, d, a, n, lo=1, what='in'):
        """Wall column `along a` of room sp's d wall, checked against lo..len-1-lo."""
        cols = self.wall_columns(sp, d)
        hi = len(cols) - 1 - (1 if lo else 0)
        if not lo <= a <= hi:
            side = {'inside': 'the inside of ', 'outside': 'the outside of '}.get(what, '')
            corner = f' (0 and {len(cols) - 1} are its corners)' if lo else ''
            raise n.error(f'along {a}: {side}{sp.name}\'s {self.frame.name(d)} wall is along '
                          f'{lo}..{hi}{corner}')
        return cols[a]

    def wall_cells(self, o, n):
        """`on hut.inside.left, along 1..2, up 2`: cells by a room's wall.
        `on <room>.inside.<side>` is the row just inside that wall, `on
        <room>.<side>` the row just outside it, `in <room>.<side>` the wall
        itself. `along` counts the wall's blocks from 0 at a corner (see
        wall_columns: front and back walls from the left, sides from the front),
        so along N is the same wall block inside and out; `up` counts from the
        room's walking level. Returns (cells, the direction of the wall from the
        cells for `on`, the block's `wall` property; None for `in`)."""
        bad = [k for k in ('x', 'y', 'z', 'at', 'ground', 'floor') if o.get(k)]
        if 'on' in o and 'in' in o:
            bad.append('both on and in')
        key = 'on' if 'on' in o else 'in'
        if bad:
            raise n.error(f'"{key}" places by a wall; give along and up, not {", ".join(bad)}')
        text = o[key].strip()
        segs = [t.strip() for t in text.split('.')]
        sp = self.r.spaces.get(segs[0])
        if sp is None or sp.kind != 'room':
            raise self.needs(n, f'{key} {text}: "{segs[0]}" is not a room'
                                f'{suggest(segs[0], self.r.spaces)}; write "on <room>.inside.<side>",'
                                f' "on <room>.<side>" or "in <room>.<side>"', segs[0])
        rest = [t.lower() for t in segs[1:]]
        inside = rest[:1] == ['inside']
        if key == 'in' and inside:
            raise n.error(f'in {text}: "in" is the wall itself; for the row inside the room '
                          f'write "on {text}"')
        if len(rest) != (2 if inside else 1):
            raise n.error(f'{key} {text}: name one wall, e.g. "on {sp.name}.inside.back" '
                          f'(inside), "on {sp.name}.back" (outside) or "in {sp.name}.back" '
                          f'(in the wall)')
        d = self.frame.dir(rest[-1], n, flat=True)
        if 'along' not in o or 'up' not in o:
            raise n.error(f'{key} {text}: give "along N" (counted from a corner, 0: front and '
                          f'back walls from the left end, side walls from the front end) and '
                          f'"up N" (above the walking level)')
        if inside:
            shift, wall, lo, what = OPP[d], d, 1, 'inside'
        elif key == 'on':
            shift, wall, lo, what = d, OPP[d], 0, 'outside'
        else:
            shift, wall, lo, what = None, None, 0, 'in'
        cells = []
        for a0, a1 in o['along']:
            for a in range(min(a0, a1), max(a0, a1) + 1):
                x, z = self.along(sp, d, a, n, lo, what)
                if shift:
                    x, z = x + VEC[shift][0], z + VEC[shift][1]
                for ulo, uhi in o['up']:
                    for u in range(min(ulo, uhi), max(ulo, uhi) + 1):
                        cells.append((x, sp.box.y0 + u, z))
        return cells, wall

    st_fill = st_place

    def place_kind(self, kind, props, cells, n, o):
        k = ' '.join(kind).lower()
        h = o.get('height', 1)
        if k == 'air':
            for x, y, z in cells:
                for dy in range(h):
                    self.r.world.blocks.pop((x, y + dy, z), None)
            return
        if k == 'leave':
            return
        if k == 'lantern post':
            if props:
                raise n.error(f'lantern post: takes "post", "light" and "height", not '
                              f'{", ".join(sorted(props))}')
            post = o.get('post') or self.block('fence', n)
            light = o.get('light') or self.block('lantern', n)
            top = h if 'height' in o else 2
            for x, y, z in cells:
                for dy in range(top):
                    self.put(x, y + dy, z, post)
                self.put(x, y + top, z, light)
            return
        for opt in ('post', 'light'):
            if opt in o:
                raise n.error(f'"{opt}" goes with lantern post only, not "{" ".join(kind)}"')
        if len(kind) != 1:
            raise n.error(f'"{" ".join(kind)}": one block or role (or one of: '
                          f'{", ".join(CELL_KINDS)})')
        b = self.block(kind[0], n)
        only, empty = o.get('only on'), o.get('only empty')
        if only is not None or empty:
            self.looks(n.head if n.head in LOOK_AROUND else 'place')
        w = self.r.world.blocks
        for x, y, z in cells:
            for dy in range(h):
                p = (x, y + dy, z)
                cur = w.get(p)
                if only is not None and (cur is None or not self.counts_as(cur.name, only)):
                    self.skip(f'not {only}')
                    continue
                if empty and cur is not None:
                    self.skip('not empty')
                    continue
                self.put(*p, b, props)

    def st_clear(self, n, room):
        o = self.opts(n.phrases(), WHERE, n)
        for p in self.where_cells(o, n, room)[0]:
            self.r.world.blocks.pop(p, None)

    def st_ground(self, n, room):
        if self.plot is None:
            raise n.error('ground: needs a "plot:" line first')
        ph = n.phrases()
        top = self.block(ph[0][0], n) if len(ph[0]) == 1 else None
        if top is None:
            raise n.error('ground: name one block or role first, e.g. "ground: pad, border lane"')
        o = self.opts(ph[1:], {'border': 'block', 'y': 'int'}, n)
        y = o.get('y', -1)
        b, bd = self.plot.box, self.border
        for x in range(b.x0, b.x1 + 1):
            for z in range(b.z0, b.z1 + 1):
                edge = not (b.x0 + bd <= x <= b.x1 - bd and b.z0 + bd <= z <= b.z1 - bd)
                self.put(x, y, z, o['border'] if edge and 'border' in o else top)

    def st_label(self, n, room):
        ph = n.phrases()
        if not ph:
            raise n.error('label: give the text first, e.g. "label: Front door, at hut.front"')
        quoted = [w for w in ph[0] if isinstance(w, Quoted)]
        if quoted and len(ph[0]) > 1:
            raise n.error('label: put the whole text in the quotes, then a comma')
        if any(isinstance(w, Quoted) for p in ph[1:] for w in p):
            raise n.error('label: only the text (the first thing on the line) may be quoted')
        text = str(quoted[0]) if quoted else ' '.join(ph[0])
        schema = {'at': 'anchor', 'x': 'items', 'y': 'items', 'z': 'items',
                  'side': ('left', 'right', 'auto'), 'on': 'text', **LEVEL_WORDS}
        if not quoted and len(ph) > 1 and ph[1][0].lower() not in {k.split()[0] for k in schema}:
            more = ' '.join(ph[1])
            raise n.error(f'label: "{more}" is not one of {", ".join(schema)}'
                          f'{suggest(ph[1][0].lower(), schema)}; if it is part of the text, '
                          f'put text with commas in quotes: label: "{text}, {more}", ...')
        o = self.opts(ph[1:], schema, n)
        lit = [' '.join(p) for p in ph[1:] if p[0].lower() in ('x', 'y', 'z')
               and any(c.isdigit() for c in ' '.join(p[1:]))
               and not any(E.NAME.match(w) for w in p[1:])]
        if lit:
            self.r.warnings.append((n, f'label "{text}" points at bare numbers ({", ".join(lit)}); '
                                       f'they drift when a dimension changes: point at a name '
                                       f'(at <place>, at front door, at plan <place>: <symbol>) '
                                       f'or use dimensions'))
        cells = self.cells(o, n, room=room)
        xs, ys, zs = zip(*cells)
        pt = ((min(xs) + max(xs) + 1) / 2, (min(ys) + max(ys) + 1) / 2,
              (min(zs) + max(zs) + 1) / 2)
        views = None
        if 'on' in o:
            views = [v.strip() for v in o['on'].split(' and ')]
        self.r.labels.append((text, pt, o.get('side', 'auto'), views, n))

    def st_weather(self, n, room):
        o = self.opts(n.phrases(), {'from y': 'int', 'from ground': 'flag', 'all': 'flag'}, n)
        if self.style.weatherer is None:
            raise n.error(f'style {self.style.name} has no weathering')
        if 'from y' in o and o.get('from ground'):
            raise n.error('weather: from y N or from ground, not both')
        self.looks('weather')
        if getattr(self.style, 'weathers_by_position', False) and not self.game_y_given:
            self.r.warnings.append((n, f'style {self.style.name} weathers each block by its '
                                       f'position, so the pattern depends on where y 0 is in the '
                                       f'game: add "game y: N" (the in-game Y of y 0) at the top, '
                                       f'or "game y: none" to weather by this file\'s own '
                                       f'positions'))
        w = self.r.world
        lo = GROUND_Y if o.get('from ground') else o.get('from y')
        gy = self.game_y                     # weather by the in-game position (`game y:`)
        sub = World()
        sub.blocks = {(x, y + gy, z): b for (x, y, z), b in w.blocks.items()
                      if (lo is None or y >= lo) and (x, y, z) not in self.no_weather}
        self.style.weatherer(sub, self.seed)
        w.blocks.update({(x, y - gy, z): b for (x, y, z), b in sub.blocks.items()})

    def st_part(self, n, room):
        ph = n.phrases()
        if not ph:
            raise n.error('part: which part? e.g. "part: chimney fire, x 6, z 3, top 11"')
        name = ' '.join(ph[0]).lower()
        part = self.style.parts.get(name)
        if part is None:
            raise n.error(f'style {self.style.name} has no part "{name}"'
                          f'{suggest(name, self.style.parts)}; have: '
                          f'{", ".join(sorted(self.style.parts)) or "none"}')
        o = self.opts(ph[1:], part.keys, n)
        for k in part.required:
            if k not in o:
                raise n.error(f'part {name}: needs "{k}"')
        plan = None
        for c in n.children:
            if c.head == 'plan' and part.plan:
                box = o.get('at', self.plot.box if self.plot else None)
                plan = self.read_plan(c, box)
            else:
                raise c.error(f'part {name} takes no "{c.head}" line'
                              f'{" (only plan:)" if part.plan else ""}')
        if part.plan and plan is None:
            raise n.error(f'part {name} needs a plan: (legend: and grid:) below it')
        ctx = PartContext(self, n, room)
        part.fn(ctx, o, plan)
        if plan is not None:                 # "at plan <part>: <ch>"; the part sets plan.level
            self.r.plans.setdefault(name, []).append(plan)

    # ---------------------------------------------------------- plans
    def read_plan(self, n, box):
        """legend: + grid: children -> Plan."""
        legend, grid = {}, None
        for c in n.children:
            if c.head == 'legend':
                for e in self.legend_entries(c):
                    if len(e.head) != 1:
                        raise e.error(f'a legend key is one character, not "{e.head}"')
                    if e.head in legend:
                        raise e.error(f'legend key "{e.head}" is given twice')
                    if not e.value:
                        raise e.error(f'legend "{e.head}": say what it is, e.g. "{e.head}: leave"')
                    legend[e.head] = e
            elif c.head == 'grid':
                grid = c
            else:
                raise c.error(f'a plan holds legend: and grid:, not "{c.head}"'
                              f'{suggest(c.head, ("legend", "grid"))}')
        if grid is None:
            raise n.error('plan needs a grid: (the rows, seen from above, front at the bottom)')
        defaults = set()
        for ch, meaning in LEGEND_DEFAULTS.items():
            if ch not in legend and any(ch in t for _, t in grid.grid):
                legend[ch] = Node(ch, meaning, grid.line, grid.file, grid.indent)
                defaults.add(ch)
        if box is None:
            raise n.error('plan needs a place (a plot, room or area)')
        rows, cols, cell = grid_map(box, self.frame)
        if len(grid.grid) != rows:
            raise grid.error(f'the grid has {len(grid.grid)} rows; {rows} expected '
                             f'(the place is {box}, front at the bottom)')
        out, used = [], set()
        for r, (ln, text) in enumerate(grid.grid):
            if len(text) != cols:
                raise MasonError(f'row {r + 1} has {len(text)} characters; {cols} expected',
                                 self.file, ln)
            for c, ch in enumerate(text):
                if ch == ' ':
                    raise MasonError(f'row {r + 1}, column {c + 1}: a space; use "." for '
                                     f'"leave as it is" (the default meaning of ".")',
                                     self.file, ln)
                if ch not in legend:
                    raise MasonError(f'row {r + 1}, column {c + 1}: "{ch}" is not in the legend',
                                     self.file, ln)
                used.add(ch)
                x, z = cell(r, c)
                out.append((x, z, ch))
        unused = [k for k in legend if k not in used and k not in defaults]
        if unused:
            raise legend[unused[0]].error(f'legend "{unused[0]}" is never used in the grid')
        return Plan(out, legend, box, n)

    @staticmethod
    def legend_entries(legend):
        """The entries of a legend, in order. A heading line with indented entries
        under it (`bay back run:`) groups them: its words are added to each entry
        as one more phrase, so `bay back run:` + `N: chest run, facing front` reads
        `N: chest run, facing front, bay back run`."""
        for e in legend.children:
            if not e.children:
                yield e
                continue
            if len(e.head) == 1:
                raise e.error(f'legend "{e.head}": a one-character key takes no indented '
                              f'lines (a heading of several words groups entries)')
            if e.value:
                raise e.error(f'legend heading "{e.head}:" takes no value; it is added to '
                              f'each entry indented under it')
            for c in e.children:
                if c.children:
                    raise c.error('legend headings do not nest')
                yield Node(c.head, f'{c.value}, {e.head}' if c.value else '', c.line, c.file,
                           c.indent)
        return

    def plan(self, n):
        words = n.head.split()
        if 'level' not in words:
            raise n.error('write "plan <place> level <y>:", e.g. "plan hut level 0:"')
        k = words.index('level')
        name = ' '.join(words[1:k])
        sp = self.r.spaces.get(name)
        if sp is None:
            raise self.needs(n, f'plan: unknown place "{name}"{suggest(name, self.r.spaces)}',
                             name)
        y = E.number(' '.join(words[k + 1:]), self.dims, n)
        p = self.read_plan(n, sp.box)
        p.level = y
        self.r.plans.setdefault(name, []).append(p)
        cache = {}
        for x, z, ch in p.cells:
            e = p.legend[ch]
            if ch not in cache:
                ph = e.phrases()
                o = self.opts(ph[1:], {'height': 'int', 'post': 'block', 'light': 'block'},
                              e, props=True)
                cache[ch] = (ph[0], o)
            kind, o = cache[ch]
            if ' '.join(kind).lower().startswith('part '):
                pn = ' '.join(kind[1:]).lower()
                raise e.error(f'parts in a legend are not supported yet ({pn}); use a part: line')
            self.place_kind(kind, dict(o['_props']), [(x, y, z)], e, o)

    # ---------------------------------------------------------- room statements
    def lead(self, n, schema, first=True):
        """A primitive's (block, options), with the roles the line leaves out taken
        from the defaults (DEFAULTS and the style's). The first phrase is the block
        unless it starts with one of the line's option words; an option given as
        "none" is dropped."""
        stmt = n.head
        d = self.defaults.get(stmt, {})
        ph = n.phrases()
        if ph and [str(w).lower() for w in ph[0]] == ['default']:
            ph = ph[1:]                            # "default": the defaults for what is left out
        block = None
        keys = [k.split() for k in schema]
        if first and ph and not any([w.lower() for w in ph[0][:len(k)]] == k for k in keys):
            if len(ph[0]) != 1:
                raise n.error(f'{stmt}: "{" ".join(ph[0])}": name one block or role first, or '
                              f'leave it out for the default ({d.get("", "none")})')
            block, ph = self.block(ph[0][0], n), ph[1:]
        elif first:
            block = self.default_role(n, '', d.get(''))
        o = self.opts(ph, schema, n)
        for k, role in d.items():
            if k and k not in o:
                o[k] = self.default_role(n, k, role)
        return block, {k: v for k, v in o.items() if v is not None}

    def default_role(self, n, key, role):
        what = f'"{key} <block>"' if key else 'the block first'
        if role is None:
            raise n.error(f'{n.head}: name {what}; there is no default')
        if role not in self.roles and role not in PALETTE:
            raise n.error(f'{n.head}: the default role "{role}"{" for " + key if key else ""} '
                          f'is not defined; add it under roles:, or write {what}'
                          + (f' (or "{key} none")' if key else ''))
        return self.block(role, n)

    def _room(self, n, room):
        if room is None or room.kind != 'room':
            raise n.error(f'"{n.head}" goes inside a room')
        return room

    RECIPE_KEYS = {'height': 'int', 'base course': 'block?', 'footing': 'block?', 'top': 'block?',
                   'field': 'block', 'posts at': 'axislist', 'posts every': 'int'}

    def recipe_of(self, n):
        """The style's wall recipe a walls / partition / gable ends line names
        first, or None (then the first word is a block or role)."""
        ph = n.phrases()
        if not ph:
            return None
        return self.style.recipes.get(' '.join(ph[0]).lower())

    def st_walls(self, n, room):
        sp = self._room(n, room)
        recipe = self.recipe_of(n)
        if recipe is not None:
            return self.recipe_walls(n, sp, recipe)
        role, o = self.lead(n, {'height': 'int', 'base course': 'block?', 'footing': 'block?'})
        if 'height' not in o:
            raise n.error('walls: give the height, e.g. "walls: height 5"')
        H = o['height']
        b = sp.box
        rim = b.perimeter()
        if 'footing' in o:
            for x, z in rim:
                self.put(x, b.y0 - 1, z, o['footing'])
        y0 = b.y0
        for x, z in rim:
            if 'base course' in o:
                self.put(x, y0, z, o['base course'])
            for y in range(y0 + (1 if 'base course' in o else 0), y0 + H + 1):
                self.put(x, y, z, role)
        sp.walls, sp.wall_top = role, y0 + H
        sp.wall_y0 = y0 + (1 if 'base course' in o else 0)
        sp.box = b.replace(y1=y0 + H)

    def recipe_walls(self, n, sp, recipe):
        """`walls: <recipe>, height N`: every wall cell textured by its role in the
        wall (walls.py). The line may override the recipe's rows (base course,
        footing, top: a block or none), its field, and add posts (posts at x .. /
        z .., posts every N)."""
        o = self.opts(n.phrases()[1:], self.RECIPE_KEYS, n)
        if 'height' not in o:
            raise n.error(f'walls: {recipe.name}: give the height, e.g. '
                          f'"walls: {recipe.name}, height 4"')
        blocks = {}
        for part, role in recipe.roles().items():
            try:
                blocks[part] = self.block(role, n)
            except MasonError:
                raise n.error(f'walls: recipe "{recipe.name}" lays {part.replace("_", " ")} '
                              f'"{role}", which is not a role or block here; add it under '
                              f'roles:') from None
        for key, part in (('base course', 'base'), ('footing', 'footing'), ('top', 'top'),
                          ('field', 'field')):
            if key in o:
                blocks[part] = o[key]
        if ('posts at' in o or 'posts every' in o) and not blocks.get('posts'):
            raise n.error(f'walls: recipe "{recipe.name}" has no posts to put "at" or "every"')
        b = sp.box
        H = o['height']
        rim = b.perimeter()
        corners = {(x, z) for x in (b.x0, b.x1) for z in (b.z0, b.z1)}
        posts = set()
        every = o.get('posts every', recipe.post_every)
        if every:
            for d in VEC:
                cols = self.wall_columns(sp, d)
                posts |= {c for i, c in enumerate(cols) if i % every == 0}
        if 'posts at' in o:
            axis, vals = o['posts at']
            for x, z in rim:
                if axis == 'x' and z in (b.z0, b.z1) and x in vals:
                    posts.add((x, z))
                elif axis == 'z' and x in (b.x0, b.x1) and z in vals:
                    posts.add((x, z))
        spec = WallSpec(recipe, blocks, b.y0, H, posts)

        def props(part, x, z):
            if not spec.laid(part):
                return None
            return {'axis': 'x' if z in (b.z0, b.z1) else 'z'}

        y0 = b.y0
        for x, z in rim:
            if blocks.get('footing'):
                self.put(x, y0 - 1, z, blocks['footing'], props('footing', x, z))
            for y in range(y0, y0 + H + 1):
                part, block = spec.cell(y, (x, z), (x, z) in corners)
                self.put(x, y, z, block, props(part, x, z))
                if not recipe.weathers:
                    self.no_weather.add((x, y, z))
        for d in sp.jetty:
            for c in self.wall_columns(sp, d):
                if c in corners or c in posts:
                    self.corbel(sp, spec, d, c)
        sp.spec = spec
        sp.walls, sp.wall_top = blocks['field'], y0 + H
        sp.wall_y0 = y0 + (1 if blocks.get('base') else 0)
        sp.box = b.replace(y1=y0 + H)

    def corbel(self, sp, spec, d, col):
        """An upside-down stair under the footing of a jettied wall, facing in."""
        if spec.get('corbels'):
            self.put(col[0], spec.y0 - 2, col[1], spec.get('corbels'),
                     {'facing': OPP[d], 'half': 'top'})

    def st_ceiling(self, n, room):
        """`ceiling: <block>`: the room's inside at its top row (the walls' top
        course, e.g. a wall plate), or at "y N"."""
        sp = self._room(n, room)
        role, o = self.lead(n, {'y': 'int'})
        y = o.get('y', sp.wall_top)
        if y is None:
            raise self.needs(n, 'ceiling: put walls first (it goes at their top row), or give '
                                '"y N"', f'room {sp.name}')
        i = sp.box.inset(1)
        for x in range(i.x0, i.x1 + 1):
            for z in range(i.z0, i.z1 + 1):
                self.put(x, y, z, role)

    def st_partition(self, n, room):
        """`partition: <block or recipe>, x 6 and 9, z 4..9, height 4`: an inside
        wall across the room at each x (running along z) or each z (along x),
        wall to wall unless the other axis gives its span. Cells on the room's
        outer walls or on an earlier partition are the junctions and are left as
        they are; rows from the walking level up to under the walls' top row
        unless "height N". Where a partition meets an outer wall whose recipe has
        partition posts, that wall column becomes a post (and, on a jettied wall,
        gets a corbel). Its indented door: lines put doors in it."""
        sp = self._room(n, room)
        if sp.wall_top is None:
            raise self.needs(n, 'partition: put the room\'s walls first', f'room {sp.name}')
        recipe = self.recipe_of(n)
        ph = n.phrases()
        if recipe is not None:
            block, ph = self.block(recipe.field, n), ph[1:]
        elif ph and ph[0][0].lower() not in ('x', 'z', 'height'):
            if len(ph[0]) != 1:
                raise n.error(f'partition: "{" ".join(ph[0])}": one block, role or wall recipe')
            block, ph = self.block(ph[0][0], n), ph[1:]
        else:
            block = self.block('partition', n) if 'partition' in self.roles else sp.walls
        o = self.opts(ph, {'x': 'items', 'z': 'items', 'height': 'int'}, n)
        if 'x' not in o and 'z' not in o:
            raise n.error('partition: say where: "x N" (a wall running front to back) or '
                          '"z N" (running left to right)')
        b = sp.box
        if 'x' in o and 'z' in o:
            xs, zs = o['x'], o['z']
            single_x = all(lo == hi for lo, hi in xs)
            single_z = all(lo == hi for lo, hi in zs)
            if single_x == single_z:
                raise n.error('partition: give one axis as single positions (x 6 and 9) and the '
                              'other as its span (z 4..9)')
            runs_along = 'z' if single_x else 'x'
        else:
            runs_along = 'z' if 'x' in o else 'x'
        at_axis = 'x' if runs_along == 'z' else 'z'
        at = [v for lo, hi in o[at_axis] for v in range(min(lo, hi), max(lo, hi) + 1)]
        if runs_along in o:
            span = [v for lo, hi in o[runs_along] for v in range(min(lo, hi), max(lo, hi) + 1)]
        else:
            span = list(range(getattr(b, runs_along + '0'), getattr(b, runs_along + '1') + 1))
        lo_at, hi_at = getattr(b, at_axis + '0'), getattr(b, at_axis + '1')
        for v in at:
            if not lo_at < v < hi_at:
                raise n.error(f'partition: {at_axis} {v} is not inside {sp.name} '
                              f'({at_axis} {lo_at + 1}..{hi_at - 1})')
        top = o.get('height', sp.wall_top - b.y0)
        rim = set(b.perimeter())
        for v in at:
            run = []
            for u in span:
                x, z = (v, u) if at_axis == 'x' else (u, v)
                if (x, z) in rim or (x, b.y0, z) in sp.partitions:
                    continue
                run.append((x, z))
                for y in range(b.y0, b.y0 + top):
                    self.put(x, y, z, block)
                    sp.partitions.add((x, y, z))
            if run:
                self.partition_ends(sp, run, runs_along)
        for c in n.children:
            if c.head != 'door':
                raise c.error(f'a partition takes door: lines below it, not "{c.head}"'
                              f'{suggest(c.head, ("door",))}')
            if len(at) != 1:
                raise c.error('door: put doors under a partition at one position (one x or z)')
            self.guard(c, lambda c=c: self.st_door(c, sp, wall=(runs_along, at[0])), sp)

    def partition_ends(self, sp, run, runs_along):
        """Posts (and corbels, on a jettied wall) where a partition run meets an
        outer wall whose recipe asks for partition posts."""
        spec = sp.spec
        if spec is None or not spec.recipe.partition_posts or not spec.get('posts'):
            return
        b = sp.box
        rim = set(b.perimeter())
        a = 0 if runs_along == 'x' else 1
        run = sorted(run, key=lambda c: c[a])
        for end, step in ((run[0], -1), (run[-1], 1)):
            col = list(end)
            col[a] += step
            col = tuple(col)
            if col not in rim:
                continue
            spec.post_cols.add(col)
            for y in spec.post_rows():
                self.put(col[0], y, col[1], spec.get('posts'))
            d = ({b.x0: '-x', b.x1: '+x'}.get(col[0]) if runs_along == 'x'
                 else {b.z0: '-z', b.z1: '+z'}.get(col[1]))
            if d in sp.jetty:
                self.corbel(sp, spec, d, col)

    def st_floor(self, n, room):
        sp = self._room(n, room)
        role, o = self.lead(n, {'top': 'int'})
        y = o.get('top', sp.box.y0) - 1
        sp.floor_y = y
        i = sp.box.inset(1)
        for x in range(i.x0, i.x1 + 1):
            for z in range(i.z0, i.z1 + 1):
                self.put(x, y, z, role)

    def st_roof(self, n, room):
        self._track = []
        try:
            self._roof(n, room)
            if self._track:
                xs, ys, zs = zip(*self._track)
                room.roof_box = Box(min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))
        finally:
            self._track = None

    def _roof(self, n, room):
        sp = room
        ph = n.phrases()
        kind = ' '.join(ph[0]).lower()
        kinds = ('gable', 'lean-to', 'flat', 'hip')
        if kind not in kinds:
            raise n.error(f'roof: one of {", ".join(kinds)}, not "{kind}"{suggest(kind, kinds)}')
        o = self.opts(ph[1:], {'ridge along': ('x', 'z'), 'overhang': 'int', 'top': 'int',
                               'overhang eaves': 'int', 'eaves': 'int', 'overhang verges': 'int',
                               'verges': 'int', 'falls': 'dir', 'stairs': 'block', 'cap': 'block',
                               'gable ends': 'words'}, n)
        for k in ('eaves', 'verges'):            # "overhang eaves 1" = "eaves 1"
            if f'overhang {k}' in o:
                if k in o:
                    raise n.error(f'roof: "{k}" is given twice')
                o[k] = o.pop(f'overhang {k}')
        top = o.get('top', sp.wall_top)
        if top is None:
            raise self.needs(n, 'roof: give "top N" (the row it sits on) or put walls first',
                             f'room {sp.name}')
        stairs = o.get('stairs') or self.block('roof_stairs', n)
        cap = o.get('cap') or self.block('roof', n)
        b = sp.box
        ov = o.get('overhang', 0)
        ov_eaves, ov_verges = o.get('eaves', ov), o.get('verges', ov)
        if kind != 'gable' and 'verges' in o:
            raise n.error(f'roof: only a gable has verges; a {kind} roof takes "overhang N"')
        if kind in ('flat', 'hip'):
            ov = ov_eaves
        if kind == 'gable':
            along = o.get('ridge along') or ('x' if b.x1 - b.x0 >= b.z1 - b.z0 else 'z')
            ends = ' '.join(o.get('gable ends', ['walls'])).lower()
            post = None
            if ends in self.style.recipes:            # gable ends timber frame
                rec = self.style.recipes[ends]
                end_block = self.block(rec.field, n)
                post = self.block(rec.gable_post, n) if rec.gable_post else None
            elif len(ends.split()) != 1:
                raise n.error(f'roof: gable ends "{ends}": a block, a role, walls, none or one of '
                              f'the style\'s wall recipes ({", ".join(self.style.recipes) or "none"})')
            else:
                end_block = None if ends == 'none' else (sp.walls if ends == 'walls'
                                                         else self.block(ends, n))
            if ends == 'walls' and sp.walls is None:
                raise self.needs(n, 'roof: "gable ends walls" needs walls first (or gable ends '
                                    'none)', f'room {sp.name}')
            # rows across the ridge
            if along == 'x':
                a0, a1, s0, s1 = b.x0, b.x1, b.z0, b.z1
            else:
                a0, a1, s0, s1 = b.z0, b.z1, b.x0, b.x1
            lo_f, hi_f = ('+z', '-z') if along == 'x' else ('+x', '-x')
            rows = []
            for s in range(s0 - ov_eaves, s1 + ov_eaves + 1):
                d, e = s - s0, s1 - s
                f = lo_f if d < e else hi_f if e < d else None
                rows.append((s, top + 1 + min(d, e), f))
            for s, y, f in rows:
                for a in range(a0 - ov_verges, a1 + ov_verges + 1):
                    x, z = (a, s) if along == 'x' else (s, a)
                    if f is None:
                        self.put(x, y, z, cap)
                    else:
                        self.put(x, y, z, stairs, {'facing': f})
            if end_block:
                for a in (a0, a1):
                    for s, y, f in rows:
                        if s0 <= s <= s1:
                            for yy in range(top + 1, y):
                                x, z = (a, s) if along == 'x' else (s, a)
                                if post and f is None:       # the post on the ridge row
                                    self.put(x, yy, z, post, {'axis': 'y'})
                                else:
                                    self.put(x, yy, z, end_block)
        elif kind == 'lean-to':
            if 'falls' not in o:
                raise n.error('roof: lean-to needs "falls <direction>" (the low side)')
            f = o['falls']
            dx, dz = VEC[f]
            up = OPP[f]
            if dx:
                xs = range(b.x0, b.x1 + 1) if dx > 0 else range(b.x1, b.x0 - 1, -1)
                for k, x in enumerate(xs):
                    for z in range(b.z0, b.z1 + 1):
                        self.put(x, top - k, z, stairs, {'facing': up})
            else:
                zs = range(b.z0, b.z1 + 1) if dz > 0 else range(b.z1, b.z0 - 1, -1)
                for k, z in enumerate(zs):
                    for x in range(b.x0, b.x1 + 1):
                        self.put(x, top - k, z, stairs, {'facing': up})
        elif kind == 'flat':
            for x in range(b.x0 - ov, b.x1 + ov + 1):
                for z in range(b.z0 - ov, b.z1 + ov + 1):
                    self.put(x, top + 1, z, cap)
        else:                                           # hip: rings stepping in
            x0, x1, z0, z1 = b.x0 - ov, b.x1 + ov, b.z0 - ov, b.z1 + ov
            y = top + 1
            while x0 <= x1 and z0 <= z1:
                if x1 - x0 < 2 or z1 - z0 < 2:
                    for x in range(x0, x1 + 1):
                        for z in range(z0, z1 + 1):
                            self.put(x, y, z, cap)
                    break
                for x in range(x0, x1 + 1):
                    for z in range(z0, z1 + 1):
                        if x in (x0, x1) or z in (z0, z1):
                            f = ('+z' if z == z0 else '-z' if z == z1 else
                                 '+x' if x == x0 else '-x')
                            self.put(x, y, z, stairs, {'facing': f})
                x0, x1, z0, z1, y = x0 + 1, x1 - 1, z0 + 1, z1 - 1, y + 1

    def _face(self, sp, word, n):
        d = self.frame.dir(word, n, flat=True)
        return d, sp.box.face(d)

    def st_door(self, n, room, wall=None):
        """`door: front, at 7` in a room's wall; under a partition: line (wall =
        (the axis the partition runs along, its position)) a door in that
        partition, the first word saying which way it faces. `at` may list
        several positions (one door each). A wall built from a recipe gives its
        door lintel and jambs unless the line names a lintel (or "lintel none")."""
        sp = self._room(n, room)
        ph = n.phrases()
        if not ph:
            raise n.error('door: which wall? e.g. "door: front, centre"')
        d = self.frame.dir(ph[0][0], n, flat=True)
        b = sp.box
        if wall is None:
            face = b.face(d)
        else:
            runs_along, pos = wall
            if (d in ('+z', '-z')) != (runs_along == 'x'):
                raise n.error(f'door: a door in a partition faces across it; this partition runs '
                              f'along {runs_along}, so the door faces '
                              f'{" or ".join(self.frame.name(k) for k in VEC if (k in ("+z", "-z")) == (runs_along == "x"))}')
            face = b.replace(z0=pos, z1=pos) if runs_along == 'x' else b.replace(x0=pos, x1=pos)
        o = self.opts(ph[1:], {'at': 'list', 'along': 'int', 'centre': 'flag', 'double': 'flag',
                               'hinge': ('left', 'right'), 'lintel': 'block?',
                               'torches both sides': 'flag', 'material': 'block', 'y': 'int'}, n)
        wide = 2 if o.get('double') else 1
        along_x = d in ('+z', '-z')
        lo, hi = (face.x0, face.x1) if along_x else (face.z0, face.z1)
        if sum(k in o for k in ('at', 'along', 'centre')) > 1:
            raise n.error('door: one of "along N", "at N" or "centre"')
        if 'along' in o:                           # the door's first block, counted from a corner
            if wall is not None:
                raise n.error('door: "along" counts an outer wall from its corner; in a '
                              'partition say "at N"')
            last = len(self.wall_columns(sp, d)) - 2
            if wide == 2 and o['along'] == last:
                raise n.error(f'door: double, along {last}: a double door takes along {last} and '
                              f'{last + 1}, but {sp.name}\'s {ph[0][0]} wall is along 1..{last} '
                              f'(0 and {last + 1} are its corners)')
            ends = [self.along(sp, d, a, n) for a in (o['along'], o['along'] + wide - 1)]
            ats = [min(c[0] if along_x else c[1] for c in ends)]
        elif 'at' in o:
            ats = o['at']
        elif o.get('centre'):
            ats = [(lo + hi + 1 - wide) // 2]
        else:
            raise n.error('door: say where along the wall: "along N", "at N" or "centre"')
        spec = sp.spec if wall is None else None
        lintel = o['lintel'] if 'lintel' in o else (spec.get('door_lintel') if spec else None)
        jambs = spec.get('jambs') if spec else None
        for at in ats:
            if at <= lo or at + wide - 1 >= hi:
                raise n.error(f'door at {at}: must be inside the wall ({lo + 1}..{hi - 1}), '
                              f'not on a corner')
            y = o.get('y', b.y0)
            cells = [((a, face.z0) if along_x else (face.x0, a)) for a in range(at, at + wide)]
            mat = o.get('material') or self.block('door', n)
            hinges = [o.get('hinge', 'left')] if wide == 1 else ['left', 'right']
            for cx, cz in cells:
                for yy in (y, y + 1):
                    self.r.world.blocks.pop((cx, yy, cz), None)
            for (cx, cz), h in zip(cells, hinges):
                for half, dy in (('lower', 0), ('upper', 1)):
                    self.put(cx, y + dy, cz, mat, {'facing': d, 'hinge': h, 'open': False,
                                                   'half': half})
            if lintel:
                for cx, cz in cells:
                    self.put(cx, y + 2, cz, lintel)
            if jambs:
                for a in (at - 1, at + wide):
                    jx, jz = (a, face.z0) if along_x else (face.x0, a)
                    for yy in (y, y + 1):
                        self.put(jx, yy, jz, jambs)
            if o.get('torches both sides'):
                ox, oz = VEC[d]
                t = self.block('torch', n)
                for a in (at - 1, at + wide):
                    tx, tz = (a, face.z0) if along_x else (face.x0, a)
                    self.put(tx + ox, y + 2, tz + oz, t, {'wall': OPP[d]})
            (sp.doors if wall is None else sp.partition_doors).append((d, cells, y))

    def st_window(self, n, room):
        """`window: front, at 4 and 10, wide 2, up 1..2`: glass in a wall. `at` /
        `along` list the columns (`wide N` makes each one N columns from there);
        `y` gives absolute rows, `up` rows over the room's walking level. A wall
        built from a recipe adds its window lintel, sill and jambs."""
        sp = self._room(n, room)
        ph = n.phrases()
        d, face = self._face(sp, ph[0][0], n)
        o = self.opts(ph[1:], {'at': 'list', 'along': 'list', 'y': 'span', 'up': 'span',
                               'wide': 'int', 'glass': 'block'}, n)
        along_x = d in ('+z', '-z')
        if 'along' in o:
            if 'at' in o:
                raise n.error('window: "along" or "at", not both')
            o['at'] = [c[0] if along_x else c[1]
                       for c in (self.along(sp, d, a, n) for a in o['along'])]
        if 'y' in o and 'up' in o:
            raise n.error('window: "y" (absolute rows) or "up" (over the walking level), not both')
        if 'up' in o:
            o['y'] = (sp.box.y0 + o['up'][0], sp.box.y0 + o['up'][1])
        for k in ('at', 'y'):
            if k not in o:
                raise n.error(f'window: needs "{k}"' + (' (or "along")' if k == 'at' else
                                                        ' (or "up")'))
        if o.get('wide', 1) < 1:
            raise n.error('window: "wide" is at least 1')
        cols = list(dict.fromkeys(a + k for a in o['at'] for k in range(o.get('wide', 1))))
        g = o.get('glass') or self.block('glass', n)
        cells = []
        y0, y1 = o['y']
        for a in cols:
            for y in range(y0, y1 + 1):
                x, z = (a, face.z0) if along_x else (face.x0, a)
                self.put(x, y, z, g, {'axis': 'x' if along_x else 'z'})
                cells.append((x, y, z))
        spec = sp.spec
        if spec is not None:
            col = set(cols)
            for a in cols:
                x, z = (a, face.z0) if along_x else (face.x0, a)
                if spec.get('window_lintel'):
                    self.put(x, y1 + 1, z, spec.get('window_lintel'))
                if spec.get('window_sill'):
                    self.put(x, y0 - 1, z, spec.get('window_sill'))
                for side in (a - 1, a + 1):
                    if spec.get('jambs') and side not in col:
                        jx, jz = (side, face.z0) if along_x else (face.x0, side)
                        for y in range(y0, y1 + 1):
                            self.put(jx, y, jz, spec.get('jambs'))
        sp.windows.append((d, cells))

    def st_beams(self, n, room):
        sp = self._room(n, room)
        role, o = self.lead(n, {'at': 'axislist', 'y': 'int', 'hanging lanterns': 'flag'})
        if 'at' not in o:
            raise n.error('beams: say where, e.g. "at x 4 and 6 and 8"')
        axis, vals = o['at']
        y = o.get('y', sp.wall_top)
        i = sp.box.inset(1)
        lantern = self.block('lantern', n)
        for v in vals:
            if axis == 'x':
                for z in range(i.z0, i.z1 + 1):
                    self.put(v, y, z, role, {'axis': 'z'})
                if o.get('hanging lanterns'):
                    self.put(v, y - 1, (sp.box.z0 + sp.box.z1) // 2, lantern, {'hanging': True})
            else:
                for x in range(i.x0, i.x1 + 1):
                    self.put(x, y, v, role, {'axis': 'x'})
                if o.get('hanging lanterns'):
                    self.put((sp.box.x0 + sp.box.x1) // 2, y - 1, v, lantern, {'hanging': True})

    def st_frame(self, n, room):
        """Timber frame: a plate round the wall top and posts at the corners,
        replacing only plain wall blocks."""
        sp = self._room(n, room)
        _, o = self.lead(n, {'posts': 'block?', 'plate': 'block?'}, first=False)
        if sp.walls is None:
            raise self.needs(n, 'frame: needs walls first', f'room {sp.name}')
        w, wall = self.r.world, sp.walls
        b = sp.box
        y0, y1 = sp.wall_y0, sp.wall_top

        self.looks('frame')

        def swap(x, y, z, name, props=None):
            cur = w.get(x, y, z)
            if cur is not None and self.counts_as(cur.name, wall):
                self.put(x, y, z, name, props)
            else:
                self.skip('not plain wall')

        if 'plate' in o:
            for x in range(b.x0, b.x1 + 1):
                for z in (b.z0, b.z1):
                    swap(x, y1, z, o['plate'], {'axis': 'x'})
            for z in range(b.z0 + 1, b.z1):
                for x in (b.x0, b.x1):
                    swap(x, y1, z, o['plate'], {'axis': 'z'})
        if 'posts' in o:
            for x in (b.x0, b.x1):
                for z in (b.z0, b.z1):
                    for y in range(y0, y1 + 1):
                        swap(x, y, z, o['posts'])

    def st_shutters(self, n, room):
        """Open trapdoors flat against the wall beside each window of the room,
        where the wall beside the glass is plain wall, it is not the only cell
        between two windows, and the cells in front are free."""
        sp = self._room(n, room)
        block, _ = self.lead(n, {})
        self.looks('shutters')
        w = self.r.world
        keep = {sp.walls}
        for out, windows in sp.windows:
            ox, oz = VEC[out]
            back = OPP[out]
            along_x = out in ('+z', '-z')
            heights = {}
            for x, y, z in windows:
                heights.setdefault((x, z), []).append(y)
            for x, y, z in windows:
                for d in (-1, 1):
                    wx, wz = (x + d, z) if along_x else (x, z + d)
                    beside = w.get(wx, y, wz)
                    if beside is None or not any(self.counts_as(beside.name, k) for k in keep):
                        self.skip('beside the glass is not wall')
                        continue
                    nxt = w.get(*((wx + d, y, wz) if along_x else (wx, y, wz + d)))
                    if nxt is not None and nxt.name.startswith('glass'):
                        self.skip('the only block between two windows')
                        continue
                    cx, cz = wx + ox, wz + oz
                    if any(w.get(cx, yy, cz) is not None and w.get(cx, yy, cz).name != block
                           for yy in heights[(x, z)]):
                        self.skip('the cell in front is taken')
                        continue
                    self.put(cx, y, cz, block, {'open': True, 'facing': back, 'half': 'bottom'})

    def _door(self, sp, words, n):
        """'front door' -> (face, cells, y) of the room's one door on that face."""
        if len(words) != 2 or words[1] != 'door':
            raise n.error('name a door by its wall, e.g. "front door" or "east door"')
        d = self.frame.dir(words[0], n, flat=True)
        ds = [q for q in sp.doors if q[0] == d]
        if len(ds) != 1:
            raise self.needs(n, f'{sp.name} has {len(ds)} doors on its {words[0]} wall; '
                                f'expected 1', f'room {sp.name}')
        return ds[0]

    def st_pots(self, n, room):
        sp = self._room(n, room)
        plant, o = self.lead(n, {'beside': 'words'})
        d, cells, y = self._door(sp, o.get('beside', []), n)
        ox, oz = VEC[d]
        along_x = d in ('+z', '-z')
        (ax, az), (bx, bz) = cells[0], cells[-1]
        ends = [(ax - 1, az), (bx + 1, bz)] if along_x else [(ax, az - 1), (bx, bz + 1)]
        self.looks('pots')
        w = self.r.world
        for x, z in ends:
            x, z = x + ox, z + oz
            if w.get(x, y, z) is not None:
                self.skip('the cell is taken')
            elif w.get(x, y - 1, z) is None:
                self.skip('nothing under it')
            else:
                self.put(x, y, z, 'flower_pot', {'plant': plant})

    def st_path(self, n, room):
        sp = self._room(n, room)
        block, o = self.lead(n, {'from': 'words', 'to': 'anchor', 'over': 'block'})
        d, cells, y = self._door(sp, o.get('from', []), n)
        if 'to' not in o:
            raise n.error('path: say where it ends, e.g. "to plot.usable.front"')
        ox, oz = VEC[d]
        x, z = cells[0]
        to = o['to']
        end = (to.x1 if ox > 0 else to.x0) if ox else (to.z1 if oz > 0 else to.z0)
        self.looks('path')
        w = self.r.world
        k = 1
        while True:
            cx, cz = x + ox * k, z + oz * k
            cur = cx if ox else cz
            if (ox or oz) > 0 and cur > end or (ox or oz) < 0 and cur < end:
                break
            b = w.get(cx, y - 1, cz)
            if b is None:
                self.skip('nothing under it')
            elif 'over' in o and not self.counts_as(b.name, o['over']):
                self.skip(f'not over {o["over"]}')
            elif w.get(cx, y, cz) is not None:
                self.skip('the cell above is taken')
            else:
                self.put(cx, y - 1, cz, block)
            k += 1


class Plan:
    """A read plan grid: cells [(x, z, char)] in grid order, legend {char: Node}."""

    def __init__(self, cells, legend, box, node):
        self.cells, self.legend, self.box, self.node = cells, legend, box, node
        self.level = None            # the y it draws at (a part's plan: set by the part)

    def where(self, ch):
        return [(x, z) for x, z, c in self.cells if c == ch]


class PartContext:
    """What a part sees."""

    def __init__(self, comp, node, room):
        self.c, self.node, self.room = comp, node, room
        self.world = comp.r.world
        self.frame = comp.frame
        self.dims = comp.dims
        self.roles = comp.roles
        self.style = comp.style

    def block(self, word, node=None):
        return self.c.block(word, node or self.node)

    def error(self, msg, node=None):
        return (node or self.node).error(msg)

    def opts(self, phrases, schema, node):
        return self.c.opts(phrases, schema, node)

    def dir(self, word, node=None):
        return self.frame.dir(word, node or self.node, flat=True)

    def canvas(self):
        if self.style.canvas is None:
            raise self.error(f'style {self.style.name} has no canvas for parts')
        return self.style.canvas(self.world, lambda role: self.c.block(role, self.node))


def compile_file(path, variant=None):
    return Compiler(path, variant=variant).run()


def compile_text(text, path=None, variant=None):
    return Compiler(path, text=text, variant=variant).run()
