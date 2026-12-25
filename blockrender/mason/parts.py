"""Parts and styles: the controlled escape hatch from Mason to Python.

A STYLE folder (`scenes/<style>/`) may hold a `mason_parts.py` with a
`setup(style)` function. It gives Mason:

  * the style's ROLE TABLE: `style.role_table = fn(colourway, overrides) -> {role: block}`
  * the style's WEATHERING: `style.weatherer = fn(world, seed)`; it must be a
    pure function of each block's position and the seed (no random state), so
    a build compiles to the same blocks every run; and its table
    `style.weathered = {weathered block: base block}` (e.g. cracked and mossy
    stone bricks -> stone bricks), so the look-around statements (frame,
    shutters, path, `only on`) count a weathered block as its base block and
    `weather:` may go anywhere relative to them
  * DEFAULT ROLES: `style.defaults = {statement: {option: role}}`, added to the
    language's own (compiler.DEFAULTS) for the roles a line leaves out, e.g.
    `{'walls': {'base course': 'base', 'footing': 'base'}}` so that
    `walls: height 5` gets a base course and a footing in this style
  * PARTS: `style.add(Part(...))`, named pieces whose geometry is genuinely
    algorithmic (a storage cellar, a chimney fire) and stays in Python
  * WALL RECIPES: `style.add_recipe(Recipe(...))` (blockrender/mason/walls.py),
    named wall constructions a room uses as `walls: <recipe>, height N`: the
    recipe textures every wall cell by its role (footing, base course, field,
    bands, top course, corners, posts, partition posts, corbels, lintels)
  * `style.weathers_by_position = True` when its weathering hashes each
    block's position: then a file that weathers must say which in-game Y its
    y 0 is (`game y: N`, or `game y: none` for the file's own positions), and
    `check` warns when it does not

A part declares the option words it takes, so a .mason line that calls it is
checked like any other line (unknown words are errors with a did-you-mean).
Without a `mason_parts.py` the style is "plain": roles come only from the
file's own `roles:` table, there is no weathering and no parts.
"""
import importlib.util
import os

from .syntax import MasonError


class Part:
    """A named part.

    name     the words used after `part:` ('storage cellar')
    fn       fn(ctx, opts, node) -> optional info dict; draws on ctx.world
             (ctx.canvas(...) gives the style's own drawing helper, if any)
    keys     {option word(s): type} (see compiler.OPTION_TYPES)
    plan     True when the part takes a `plan:` child (legend + grid)
    doc      one line for `python -m blockrender.mason parts`
    """

    def __init__(self, name, fn, keys=None, plan=False, doc='', required=()):
        self.name, self.fn, self.keys, self.plan, self.doc = name, fn, dict(keys or {}), plan, doc
        self.required = tuple(required)


class Style:
    """What a style folder gives Mason (filled in by its mason_parts.setup)."""

    def __init__(self, name, folder=None):
        self.name, self.folder = name, folder
        self.role_table = None             # fn(colourway, overrides) -> {role: block}
        self.weatherer = None              # fn(world, seed)
        self.weathered = {}                # {weathered block: base block}, from its table
        self.canvas = None                 # fn(world, resolve) -> the style's drawing helper
        self.default_seed = None
        self.defaults = {}                 # {statement: {option: role}} (see compiler.DEFAULTS)
        self.parts = {}
        self.recipes = {}                  # {name: walls.Recipe}
        self.weathers_by_position = False  # True: a weathering file should give "game y:"

    def add_recipe(self, recipe):
        if recipe.name in self.recipes:
            raise ValueError(f'style {self.name}: wall recipe {recipe.name!r} registered twice')
        self.recipes[recipe.name] = recipe

    def add(self, part):
        if part.name in self.parts:
            raise ValueError(f'style {self.name}: part {part.name!r} registered twice')
        self.parts[part.name] = part

    def roles(self, colourway=None, overrides=None):
        if self.role_table is None:
            return dict(overrides or {})
        return dict(self.role_table(colourway, overrides or {}))


def find_style_folder(name, start):
    """scenes/<name>/ looking up from `start` (the .mason file's folder), then
    beside this package (the repo root)."""
    here = os.path.abspath(start)
    while True:
        cand = os.path.join(here, 'scenes', name)
        if os.path.isdir(cand):
            return cand
        if os.path.basename(here) == name and os.path.basename(os.path.dirname(here)) == 'scenes':
            return here
        up = os.path.dirname(here)
        if up == here:
            break
        here = up
    repo = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    cand = os.path.join(repo, 'scenes', name)
    return cand if os.path.isdir(cand) else None


_CACHE = {}


def load_style(name, start, node=None):
    """The Style for `name` (cached per folder)."""
    if name in (None, 'plain'):
        return Style('plain')
    folder = find_style_folder(name, start)
    if folder is None:
        msg = f'no style folder scenes/{name}/ found (or write "style: plain")'
        raise node.error(msg) if node is not None else MasonError(msg)
    if folder in _CACHE:
        return _CACHE[folder]
    st = Style(name, folder)
    path = os.path.join(folder, 'mason_parts.py')
    if os.path.exists(path):
        spec = importlib.util.spec_from_file_location(f'mason_parts_{name.replace("-", "_")}', path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        if not hasattr(mod, 'setup'):
            raise MasonError(f'{path}: mason_parts.py needs a setup(style) function')
        mod.setup(st)
    _CACHE[folder] = st
    return st
