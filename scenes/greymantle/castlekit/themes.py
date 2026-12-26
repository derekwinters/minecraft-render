"""Mason themes as castlekit looks: a .theme file read into role overrides.

A Mason theme (blockrender/mason/themes/<name>.theme, docs/tools/mason.md
"Themes") says what each part of a house is made of. castlekit builds by
role, so `look(name)` reads the theme with Mason's own reader (read only)
and maps its parts back to castlekit roles:

    walls          -> wall (and its weathering mix, see below)
    raised         -> base (the plinth; the walls' `at the foot` block if no raised)
    corners        -> accent_a: quoins and turret band (its stairs and slab
                      from the block's family, else trim's)
    trim           -> accent_b: corbels
    roof           -> roof_stairs, and roof (its full block)
    floor          -> floor (the `upstairs` block if the theme has one)
    door           -> door
    stairs, patio, balcony, windows, chimney: no castlekit role here (the
    tower's stack is its wall block)

What a theme cannot hold stays with the caller as `extras`, castlekit roles
by name (feature, fence, banner, chimney_trapdoor, ...) plus `mix`, the
wall's weathering mix as [[block, share], ...] (default: the wall alone).

`swaps` changes blocks after the theme, e.g. {'white_concrete':
'pale_oak_planks'}: each named block and its family (stairs, slab, fence,
gate, door, trapdoor, wall) where both have one (swap_map).
"""
import os

from blockrender.mason.theme import find_theme, load_theme
from blockrender.palette import PALETTE, STAIRS_FOR

FAMILY = ('stairs', 'slab', 'fence', 'fence_gate', 'door', 'trapdoor', 'wall')


def _shape(name, shape):
    return name if name in PALETTE and PALETTE[name].shape == shape else None


def _stem(block):
    """'stripped_dark_oak_log' -> 'dark_oak', 'end_stone_bricks' -> 'end_stone_brick'."""
    s = block.removeprefix('stripped_')
    for suffix in ('_planks', '_log', '_wood', '_block', '_pillar', '_stem', '_hyphae'):
        s = s.removesuffix(suffix)
    return s[:-1] if s.endswith('bricks') or s.endswith('tiles') else s


def family(block):
    """A full block's family -> {'full': block, 'stairs': ..., 'slab': ...,
    'fence': ..., 'fence_gate', 'door', 'trapdoor', 'wall'}, each None when
    the palette has none."""
    stem = _stem(block)
    stairs = (STAIRS_FOR.get(block) if _shape(STAIRS_FOR.get(block, ''), 'stairs') else None) \
        or _shape(block + '_stairs', 'stairs') or _shape(stem + '_stairs', 'stairs')
    slab = stairs and stairs[:-len('_stairs')] + '_slab'
    f = {'full': block, 'stairs': stairs, 'slab': slab if slab in PALETTE else None}
    for kind in FAMILY[2:]:
        name = f'{stem}_{kind}'
        f[kind] = name if name in PALETTE else None
    return f


def full_of(stairs):
    """A stairs block's full block: 'spruce_stairs' -> 'spruce_planks'."""
    stem = stairs[:-len('_stairs')]
    for guess in (stem, stem + 's', stem + '_planks', stem + '_block'):
        if guess in PALETTE and PALETTE[guess].shape == 'full':
            return guess
    for full, s in STAIRS_FOR.items():
        if s == stairs:
            return full
    raise KeyError(f'no full block for {stairs!r}')


def swap_map(swaps):
    """{'white_concrete': 'pale_oak_planks'} -> every block to change: each
    full block and the members of its family that both blocks have."""
    out = {}
    for old, new in (swaps or {}).items():
        for name in (old, new):
            if name not in PALETTE:
                raise KeyError(f'swap: there is no block {name!r}')
        out[old] = new
        a, b = family(old), family(new)
        out.update({a[k]: b[k] for k in FAMILY if a[k] and b[k]})
    return out


def theme_path(name, folder=None):
    """The .theme file Mason would use for `theme: <name>` in `folder`."""
    return find_theme('<castlekit>', 0, name, folder)


def theme_blocks(name, swaps=None, folder=None):
    """{part: block} from a theme, swaps applied, with 'weathered' and
    'steep' -> True/False. walls -> (walls, foot, upstairs), floor -> (floor,
    upstairs) as Mason reads them."""
    m = swap_map(swaps)
    got = load_theme(theme_path(name, folder))
    out = {}
    for part, (value, _) in got.items():
        if isinstance(value, tuple):
            out[part] = tuple(m.get(v, v) for v in value)
        else:
            out[part] = m.get(value, value) if isinstance(value, str) else value
    return out


def look(name, extras=None, swaps=None, folder=None):
    """castlekit.style.overrides kwargs for theme `name` (see the module
    doc): roles, the two accent families (colourway 'light') and the
    wall's weathering mix."""
    t = theme_blocks(name, swaps, folder)
    m = swap_map(swaps)
    extras = dict(extras or {})
    mix = extras.pop('mix', None)
    wall, foot, _ = t['walls']
    floor = t.get('floor', (None, None))
    roles = dict(wall=wall, base=t.get('raised') or foot, roof_stairs=t['roof'],
                 roof=full_of(t['roof']), floor=floor[1] or floor[0], door=t['door'])
    roles = {k: v for k, v in roles.items() if v}
    roles.update({k: m.get(v, v) for k, v in extras.items()})
    b = family(t['trim'])
    a = family(t['corners'])
    if not (a['stairs'] and a['slab']):               # gold, concrete, terracotta: trim's
        a.update(stairs=b['stairs'], slab=b['slab'])
    fams = {f'style_{k}': {'full': f['full'], 'stairs': f['stairs'], 'slab': f['slab'],
                           'name': f['full'].replace('_', ' '), 'short': f['full'].replace('_', ' ')}
            for k, f in (('a', a), ('b', b))}
    mix = [[m.get(blk, blk), share] for blk, share in mix] if mix else [[wall, 1.0]]
    return dict(roles=roles, accent_families=fams,
                colourways={'light': {'accent_a': 'style_a', 'accent_b': 'style_b'}},
                weathering={'mix': mix})


def library_themes():
    """The names of the themes in blockrender/mason/themes."""
    import blockrender.mason.theme as mt
    folder = os.path.join(mt.HERE, 'themes')
    return sorted(f[:-6] for f in os.listdir(folder) if f.endswith('.theme'))
