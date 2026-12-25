"""Wall recipes: a style's named wall constructions, textured by an algorithm.

A RECIPE says how a style builds a wall: which block each cell of the wall
gets, from the cell's ROLE in the wall. A style registers its recipes in its
`mason_parts.py` (`style.add_recipe(Recipe(...))`), and a room then writes
`walls: <recipe>, height N` instead of a block and hand-placed trim:

    walls: stone, height 4
    walls: timber frame, height 4, posts at x 6 and 9

Every cell of the wall ring (the room's perimeter, from the walking level y0
up to the top row y0 + height) is classified, first match wins:

    top          the top row (a wall plate, a band course at the top)
    base         the bottom row (a plinth or base course)
    corner       the four corner columns, between base and top
    post         a post column: every `post_every` blocks from the corner,
                 at the walls line's `posts at x ... / z ...`, and (with
                 `partition_posts`) where a `partition:` line meets the wall
    band         a band course at a row counted from y0 (`bands={2: role}`)
    field        everything else

and the row UNDER the wall (y0 - 1) is the `footing` (under a ground storey
a foundation course, under a jettied storey its sill beams). Rows listed in
`laid_along` (any of footing, base, top) are laid as logs along the wall
(axis x on the walls that run along x, corners included, axis z on the
others). On a storey that juts out over the room below (`room ...: above
<room>, jetty front 1`), `corbels` go under every post and corner of the
jettied walls, upside-down stairs facing into the build.

Openings: a `door:` in the wall gets the recipe's `door_lintel` over it unless
the line names its own lintel (or `lintel none`); a `window:` gets
`window_lintel` above and `window_sill` below its glass, and both get `jambs`
up their sides, when the recipe has them. `roof: gable, gable ends <recipe>`
fills the gable ends with the recipe's field and stands a `gable_post` (a
log, axis y) on the ridge row.

`weathers=False` keeps the style's weathering (`weather:`) off every block the
recipe lays; by default a recipe's blocks weather like any other.

Blocks are given as ROLE words (or block ids), resolved through the file's
role table when a walls line uses the recipe, so a colourway or a file's own
`roles:` still changes them.
"""

ROW_NAMES = ('footing', 'base', 'top')


class Recipe:
    """A named wall construction (see the module docstring)."""

    def __init__(self, name, field, footing=None, base=None, top=None, bands=None,
                 corners=None, posts=None, post_every=None, partition_posts=False,
                 laid_along=(), corbels=None, door_lintel=None, window_lintel=None,
                 window_sill=None, jambs=None, gable_post=None, weathers=True, doc=''):
        self.name, self.field = name, field
        self.footing, self.base, self.top = footing, base, top
        self.bands = dict(bands or {})
        self.posts = posts
        self.corners = corners if corners is not None else posts
        self.post_every = post_every
        self.partition_posts = partition_posts
        bad = [r for r in laid_along if r not in ROW_NAMES]
        if bad:
            raise ValueError(f'recipe {name}: laid_along takes {", ".join(ROW_NAMES)}, not {bad}')
        self.laid_along = tuple(laid_along)
        self.corbels = corbels
        self.door_lintel, self.window_lintel = door_lintel, window_lintel
        self.window_sill, self.jambs = window_sill, jambs
        self.gable_post = gable_post
        self.weathers = weathers
        self.doc = doc
        if (post_every or partition_posts) and posts is None:
            raise ValueError(f'recipe {name}: post_every / partition_posts need a posts role')

    def roles(self):
        """{part of the wall: role word} for every part this recipe lays."""
        out = {'field': self.field}
        for k in ('footing', 'base', 'top', 'corners', 'posts', 'corbels', 'door_lintel',
                  'window_lintel', 'window_sill', 'jambs', 'gable_post'):
            v = getattr(self, k)
            if v is not None:
                out[k] = v
        for row, v in self.bands.items():
            out[f'band {row}'] = v
        return out

    def describe(self):
        """One line per part, for `python -m blockrender.mason recipes` and the docs."""
        parts = [f'field {self.field}']
        if self.footing:
            parts.append(f'footing {self.footing}')
        if self.base:
            parts.append(f'base course {self.base}')
        for row, v in sorted(self.bands.items()):
            parts.append(f'band {v} at row {row}')
        if self.top:
            parts.append(f'top {self.top}')
        if self.corners:
            parts.append(f'corners {self.corners}')
        if self.posts:
            how = []
            if self.post_every:
                how.append(f'every {self.post_every}')
            if self.partition_posts:
                how.append('at partitions')
            parts.append(f'posts {self.posts}' + (f' ({", ".join(how)})' if how else ''))
        if self.laid_along:
            parts.append(f'{"/".join(self.laid_along)} laid along the wall')
        if self.corbels:
            parts.append(f'corbels {self.corbels} under jettied posts')
        for k in ('door_lintel', 'window_lintel', 'window_sill', 'jambs', 'gable_post'):
            if getattr(self, k):
                parts.append(f'{k.replace("_", " ")} {getattr(self, k)}')
        if not self.weathers:
            parts.append('never weathered')
        return ', '.join(parts)


class WallSpec:
    """A recipe resolved for one room: block ids, the post columns, the rows."""

    def __init__(self, recipe, blocks, y0, height, post_cols):
        self.recipe = recipe
        self.b = blocks                   # {part: block id or None}
        self.y0, self.top = y0, y0 + height
        self.post_cols = set(post_cols)   # (x, z) wall columns that are posts

    def get(self, part):
        return self.b.get(part)

    def post_rows(self):
        """The rows a post fills: above the base course, below the top course."""
        lo = self.y0 + (1 if self.b.get('base') else 0)
        hi = self.top - (1 if self.b.get('top') else 0)
        return range(lo, hi + 1)

    def cell(self, y, col, corner):
        """(part, block) for the wall cell at row y in column col."""
        b = self.b
        if y == self.top and b.get('top'):
            return 'top', b['top']
        if y == self.y0 and b.get('base'):
            return 'base', b['base']
        if corner and b.get('corners'):
            return 'corners', b['corners']
        if col in self.post_cols and b.get('posts'):
            return 'posts', b['posts']
        band = b.get(f'band {y - self.y0}')
        if band:
            return f'band {y - self.y0}', band
        return 'field', b['field']

    def laid(self, part):
        return part in self.recipe.laid_along
