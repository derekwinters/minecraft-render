"""Forms: interchangeable designs for one building type behind a common contract.

A form is a module in this folder that defines

    KIND = 'gate'                      building type it serves
    NAME = 'twin_tower_gatehouse'      its name in style and building files
    def footprint(m, p) -> (x0, x1, z0, z1)        local, before building
    def build(c, m, p) -> info dict                 draws on Canvas c

m is the merged measurement dict (style form defaults <- building spec),
p the style's Proportions. Forms are found automatically: a new form is a new
file here, nothing else changes. A building picks its form in its spec
("form"), or takes the style's default for its type.

CONTRACTS (what every form of a type must honour, so forms swap freely)

  gate  in:   m['opening_width'], m['opening_height'] (None = p.clear),
              m['width'] (along the wall), and the wall connection from the
              style: p.wall_thick, p.walk_rows, p.wall_walk.
        frame: local x 0..width-1 along the wall, z 0 = the curtain's field
              face, y 0 = the walking level (passage floor surface).
        out:  info['footprint']  (x0, x1, z0, z1) incl. projections; the
                                 curtain is not built there
              info['passage']    (x0, x1, z0, z1) the clear gate passage
              info['opening']    (width, height)
              info['passage_depth']
              info['wall_ends']  (x_left, x_right): the curtain stops just
                                 outside these columns, walk rows continue
              info['walk']       the wall-walk level the form connects to
              info['at'], info['accents']  label anchor and accent labels
                                 ([(text with {A}/{B}, (x, y, z), side)])
"""
import importlib
import pkgutil

_REG = None


def registry():
    global _REG
    if _REG is None:
        _REG = {}
        for mod in pkgutil.iter_modules(__path__):
            m = importlib.import_module(f'{__name__}.{mod.name}')
            if hasattr(m, 'KIND') and hasattr(m, 'NAME'):
                _REG[(m.KIND, m.NAME)] = m
    return _REG


def get(kind, name):
    try:
        return registry()[(kind, name)]
    except KeyError:
        have = sorted(n for k, n in registry() if k == kind)
        raise KeyError(f'no {kind} form {name!r}; have: {", ".join(have)}') from None


def available(kind=None):
    return sorted((k, n) for k, n in registry() if kind in (None, k))


REQUIRED = {
    'stable': ('footprint', 'at', 'accents'),
    'farmhouse': ('footprint', 'top', 'ridge', 'door', 'at', 'accents'),
    'armory': ('footprint', 'at', 'accents', 'box', 'interior', 'lava_pots'),
    'workshop': ('footprint', 'at', 'accents'),
    'kitchen': ('footprint', 'top', 'ridge', 'door', 'at', 'accents'),
    'plaza': ('footprint', 'at', 'accents'),
    'open_plot': ('footprint', 'at', 'accents'),
    'animal_farm': ('footprint', 'at', 'accents'),
    'lava_house': ('footprint', 'at', 'accents', 'box', 'interior', 'columns', 'vent'),
    'court': ('footprint', 'at', 'accents'),
    'tower': ('footprint', 'top', 'ridge', 'door', 'table', 'at', 'accents'),
    'hall': ('footprint', 'top', 'ridge', 'door', 'at', 'accents'),
    'tower_house': ('footprint', 'top', 'ridge', 'door', 'at', 'accents'),
    'curtain': ('footprint', 'walk', 'at', 'accents'),
    'corner_tower': ('footprint', 'top', 'walk', 'at', 'accents'),
    'wall_tower': ('footprint', 'top', 'walk', 'at', 'accents'),
    'gate': ('footprint', 'passage', 'opening', 'passage_depth', 'wall_ends', 'walk', 'at',
             'accents'),
}


def check_contract(kind, info):
    missing = [k for k in REQUIRED.get(kind, ()) if k not in info]
    if missing:
        raise ValueError(f'{kind} form broke its contract: missing {missing}')
    return info
