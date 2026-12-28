"""Layer 4 in code: a loaded style (styles/<name>.json) and its role resolver.

Parts and forms never name a block. They ask for a ROLE ('wall', 'base',
'trim_stairs', 'accent_a_stairs', 'roof', ...) and the Roles object turns it
into a block id from the style, the building's colourway and any per-building
role overrides.
"""
import contextlib
import random
import zlib

from . import specs

ACCENT_KEYS = ('full', 'stairs', 'slab')


class Roles:
    """role name -> block id for one building (style + colourway + overrides)."""

    def __init__(self, style, colourway=None, overrides=None):
        self.style = style
        self.colourway = colourway or style.data['default_colourway']
        cw = style.data['colourways'][self.colourway]
        self.map = dict(style.data['roles'])
        self.accent = {}
        for slot, fam in cw.items():                 # accent_a -> 'diorite' family
            f = style.data['accent_families'][fam]
            self.accent[slot] = f
            self.map[slot] = f['full']
            for k in ACCENT_KEYS[1:]:
                self.map[f'{slot}_{k}'] = f[k]
        self.map.update(overrides or {})

    def __call__(self, role):
        try:
            return self.map[role]
        except KeyError:
            raise KeyError(f'style {self.style.name!r} has no role {role!r}') from None

    def short(self, slot):
        """Short accent name for labels ('diorite')."""
        return self.accent[slot]['short']

    def text(self, t):
        """Fill {A} / {B} in a label with the accent names."""
        return t.format(A=self.short('accent_a'), B=self.short('accent_b'))


class Proportions:
    """The style's shared vertical and wall standard, with the derived values."""

    def __init__(self, d):
        self.d = dict(d)
        self.slab = d['floor_slab']
        self.clear = d['storey_clear']
        self.storey = self.slab + self.clear
        self.win_up = d['window_up']
        self.win_h = d['window_h']
        self.wall_thick = d['wall_thick']
        self.walk_rows = tuple(d['walk_rows'])
        self.rail_row = d['rail_row']
        self.walk_storeys = d['walk_storeys']
        self.wall_walk = self.walk_storeys * self.storey
        self.walk_door_h = d['walk_door_h']
        self.batter_every = d['batter_every']

    def floor_level(self, k):
        """Walking level of storey k, relative to the ground floor (0). The
        walk storey's floor is at the wall walk, so where a ring is built
        with its walk off the storey grid (Ward.ring_p: a curtain's
        "wall_walk") the towers' and gate's floors there meet the walk."""
        if k == self.walk_storeys and self.wall_walk != self.walk_storeys * self.storey:
            return self.wall_walk
        return self.storey * k

    def slab_rows(self, k):
        f = self.floor_level(k)
        return list(range(f - self.slab, f))


_OVERRIDES = []


@contextlib.contextmanager
def overrides(**over):
    """Inside the `with` block every Style loaded gets `over` deep-merged
    into its data, e.g. overrides(chimney={'fire': False}): check_identity
    compares with the old builders, which have no chimney fires."""
    _OVERRIDES.append(over)
    try:
        yield
    finally:
        _OVERRIDES.pop()


class Style:
    def __init__(self, name):
        self.data, self.raw, self.path = specs.load(specs.STYLE_DIR, name)
        for over in _OVERRIDES:
            self.data = specs.merge(self.data, over)
        self.name = name
        self.p = Proportions(self.data['proportions'])
        self.p.chimney = dict(self.data.get('chimney', {}))   # parts.chimney_opts
        self.weathering = self.data.get('weathering')
        self.terrain = set(self.data.get('terrain', {}).get('blocks', ()))

    def roles(self, colourway=None, overrides=None):
        return Roles(self, colourway, overrides)

    def form_name(self, kind, override=None):
        return override or self.data['forms'][kind]['default']

    def form_defaults(self, kind, form):
        f = self.data['forms'][kind]
        if form not in f.get('options', {}):
            raise KeyError(f'style {self.name!r} has no {kind} form {form!r}; '
                           f'options: {", ".join(f.get("options", {}))}')
        return dict(f['options'][form])

    # ------------------------------------------------------------ weathering
    def weather(self, world):
        """Mix the style's base wall block with its weathered variants by a
        fixed hash of each block's position in the ward's design frame
        (stable between runs and independent of where the ward sits in the
        Minecraft world)."""
        wcfg = self.weathering
        if not wcfg:
            return
        base = self.data['roles'][wcfg['role']]
        mix = [tuple(m) for m in wcfg['mix']]
        salt = wcfg.get('salt', '')
        for pos, b in list(world.items()):
            if b.name == base:
                world.put(*pos, _pick(mix, pos, salt), **b.props)


def _pick(mix, pos, salt=''):
    r = random.Random(zlib.crc32(f'{pos}{salt}'.encode())).random()
    acc = 0.0
    for name, f in mix:
        acc += f
        if r < acc:
            return name
    return mix[-1][0]
