"""The copper column: a vault's one copper chest at the foot of one of its
chest columns, fed from behind (the greymantle vault rule, as the standard
chunk vault's `copper column`).

    copper column: at 1 9 and 1 10, facing right, fed at 1 10, barrel at 3 0 12,
        line 2 -1 13 then 2 -2 13 then 2 -2 10 then 0 -2 10

Every place is counted from the site's front-left corner, x from the left
and z from the front, y from the walking level. `at` names the chest
column's two cells and `facing` the way its chests face (into the room).
A double copper chest takes the column's bottom row (the sunk row over a
strip, else the walk), the chests over it stay; its copper golem waits in
front of the fed cell, on the walk before the column. Its hopper column
replaces the wall cell straight behind the fed cell (`fed at`, the first
cell when not said: the ring, a vestibule wall or a spine's core), from
the top of its `line` down to the chest's row, the last hopper feeding
sideways into the chest's back. The `line` is its corners, joined by
straight runs that never climb, from under the deposit barrel to the top
of that wall cell; with no line the column starts straight under the
barrel. `barrel at` sets the deposit barrel, a frame on its lid. `2 golems`
sets a second copper golem at the same copper chest, in front of its other
cell, for a busy vault (a lot of turnaround, as the stonemason's) whose
chest would otherwise stand full; every other vault has one. The same
parts on a vault's `sorting:` line, after the word `column`, set one there.
"""
import re
from dataclasses import dataclass

from .chunk_vault import GOLEM_CHECKS, expand
from .keep import _read
from .reading import _err

COLUMN = ('copper column: at 1 9 and 1 10, facing right, fed at 1 10, barrel at 3 0 12, '
          'line 2 -1 13 then 2 -2 13 then 2 -2 10 then 0 -2 10')
FACE = {'front': '-z', 'back': '+z', 'left': '-x', 'right': '+x'}
INTO = {'+x': (1, 0), '-x': (-1, 0), '+z': (0, 1), '-z': (0, -1)}
BACK = {'+x': '-x', '-x': '+x', '+z': '-z', '-z': '+z'}
DIR3 = {(1, 0, 0): '+x', (-1, 0, 0): '-x', (0, 0, 1): '+z', (0, 0, -1): '-z', (0, -1, 0): '-y'}
P3 = r'(-?\d+) (-?\d+) (-?\d+)'


@dataclass
class CopperColumn:
    cells: tuple                  # the chest column's two cells (x, z)
    facing: str                   # its chests' facing, into the room
    fed: tuple = None             # the cell whose back its hoppers come in at (the first when None)
    barrel: tuple = None          # the deposit barrel (x, y, z)
    line: tuple = ()              # the line's corners (x, y, z), ending on the wall cell behind
    item: str = None              # the barrel lid's frame item
    golems: int = 1               # copper golems at the chest: 2 for a busy vault


def read_copper_column(src, n, value, example=COLUMN):
    got = {}
    _read(src, n, value, 'a copper column', [
        (r'(?:column )?at (\d+) (\d+) and (\d+) (\d+)', lambda g: got.update(
            cells=((int(g[1]), int(g[2])), (int(g[3]), int(g[4]))))),
        (r'facing (front|back|left|right)', lambda g: got.update(facing=FACE[g[1]])),
        (r'fed at (\d+) (\d+)', lambda g: got.update(fed=(int(g[1]), int(g[2])))),
        (r'barrel at ' + P3, lambda g: got.update(barrel=(int(g[1]), int(g[2]), int(g[3])))),
        (r'barrel holding (.+)', lambda g: got.update(item='_'.join(g[1].split()))),
        (r'line (.+)', lambda g: got.update(line=_line(src, n, g[1], example))),
        (r'(\d+) golems?', lambda g: got.update(golems=int(g[1]))),
    ], example)
    if got.get('golems', 1) not in (1, 2):
        _err(src, n, f"a copper column has 1 golem, or 2 for a busy vault, like '{example}, 2 golems'")
    if 'cells' not in got or 'facing' not in got:
        _err(src, n, f"say the chest column's two cells and which way it faces, like '{example}'")
    a, b = got['cells']
    if abs(a[0] - b[0]) + abs(a[1] - b[1]) != 1:
        _err(src, n, f"a copper column's two cells are side by side, like '{example}'")
    if got.get('fed') and got['fed'] not in got['cells']:
        _err(src, n, f"'fed at' is one of the column's two cells, like '{example}'")
    if not got.get('line') and not got.get('barrel'):
        _err(src, n, f"say its deposit barrel, or the line that feeds it, like '{example}'")
    return CopperColumn(got['cells'], got['facing'], got.get('fed'), got.get('barrel'),
                        tuple(got.get('line', ())), got.get('item'), got.get('golems', 1))


def _line(src, n, text, example):
    pts = []
    for p in text.split(' then '):
        if not (m := re.fullmatch(P3, p.strip())):
            _err(src, n, f"say the line's corners as 'x y z then x y z', like '{example}'")
        pts.append((int(m[1]), int(m[2]), int(m[3])))
    return pts


def column(cells, facing, fed=None, barrel=None, line=(), item=None, golems=1):
    """A CopperColumn from Python (a scene's kit), as the words give it."""
    return CopperColumn(tuple(map(tuple, cells)), facing, tuple(fed) if fed else None,
                        tuple(barrel) if barrel else None, tuple(map(tuple, line)), item, golems)


def fit(w, cc, low, golem_y=None):
    """`low` is the chest row, or a tuple of rows to try, lowest first: the
    first one with a chest in the column's first cell."""
    if isinstance(low, (tuple, list)):
        x, z = cc.cells[0]
        low = next((y for y in low if (b := w.get(x, y, z)) is not None and b.name == 'chest'), low[-1])
    return _fit(w, cc, low, golem_y)


def _fit(w, cc, low, golem_y=None):
    """Fit the copper column `cc` in World `w` once its vault is laid: the
    copper chest in the column's bottom row `low` (its front frames there
    taken down), the hopper column in the wall behind its fed cell from the
    line's top down to `low`, the last hopper into the chest's back, the
    golem in front of the fed cell (at `golem_y`, `low` when None; a second
    in front of the other cell with `golems` 2), the barrel and its frame ->
    info (chest cells, back cell, chain, golem, golems, barrel). Raises ValueError when the line does not end on the top of
    the wall cell behind. `w` is a World, or any canvas with put_block (a
    literal block), get and remove in the vault's frame."""
    from ..world import World
    put = w.put if isinstance(w, World) else getattr(w, 'put_block', None) or w.put   # World.put_block takes a Block
    v = INTO[cc.facing]
    fed = cc.fed or cc.cells[0]
    back = (fed[0] - v[0], fed[1] - v[1])
    for x, z in cc.cells:
        put(x, low, z, 'copper_chest', facing=cc.facing)
        f = w.get(x + v[0], low, z + v[1])
        if f is not None and f.name == 'item_frame':
            w.remove(x + v[0], low, z + v[1])
    if cc.line:
        line = expand(list(cc.line))
    else:
        bx, by, bz = cc.barrel
        line = [(bx, by - 1, bz)]
    top = line[-1]
    if (top[0], top[2]) != back or top[1] <= low:
        raise ValueError(f'the copper column at {fed[0]} {fed[1]}: its line ends at {" ".join(map(str, top))}, '
                         f'not on the wall cell behind it at {back[0]} {back[1]}')
    chain = list(line) + [(back[0], y, back[1]) for y in range(top[1] - 1, low - 1, -1)]
    for i, p in enumerate(chain):
        if i + 1 < len(chain):
            q = chain[i + 1]
            f = DIR3.get((q[0] - p[0], q[1] - p[1], q[2] - p[2]), '-y')
        else:
            f = cc.facing
        put(*p, 'hopper', facing=f)
    gy = low if golem_y is None else golem_y
    golem = (fed[0] + v[0], gy, fed[1] + v[1])
    golems = [golem]
    if cc.golems == 2:                                      # a busy vault's second golem
        x, z = next(q for q in cc.cells if q != fed)
        golems.append((x + v[0], gy, z + v[1]))
    for g in golems:
        put(*g, 'copper_golem', facing=BACK[cc.facing])
    if cc.barrel:
        put(*cc.barrel, 'barrel')
        bx, by, bz = cc.barrel
        put(bx, by + 1, bz, 'item_frame', wall='-y', **({'item': cc.item} if cc.item else {}))
    return dict(cells=[(x, low, z) for x, z in cc.cells], face=cc.facing, back=back, chain=chain,
                golem=golem, golems=golems, barrel=cc.barrel, fed=fed)


# Blocks a golem walks through (and the golem itself); everything else is solid.
OPEN = ('button', 'carpet', 'torch', 'sign', 'banner', 'item_frame', 'copper_golem', 'pressure_plate',
        'rail', 'redstone_wire', 'lantern', 'flower_pot', 'vine', 'cobweb')
REACH_UP, REACH_DOWN = 1, 2                 # a golem uses a chest at most 1 row above its feet, 2 below
SEARCH = (32, 8)                            # its 65 x 17 x 65 search box: half-widths across and up


def _open(b):
    return b is None or (b.name != 'iron_door' and 'trapdoor' not in b.name and any(k in b.name for k in OPEN))


def golem_walk(w, golem):
    """The cells a copper golem can walk to from `golem` -> {cell: steps}:
    breadth first over cells with room for it (the cell and the one over it
    open, a solid block under it), a step up of 1 with headroom or down of
    up to 2; a shut iron door is a wall; inside its search box."""
    blocks = w.blocks
    gx, gy, gz = golem
    hw, hh = SEARCH

    def stand(p):
        x, y, z = p
        return (_open(blocks.get(p)) and _open(blocks.get((x, y + 1, z)))
                and not _open(blocks.get((x, y - 1, z))))
    dist = {tuple(golem): 0}
    todo = [tuple(golem)]
    for p in todo:
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            for dy in (0, 1, -1, -2):
                q = (p[0] + dx, p[1] + dy, p[2] + dz)
                if q in dist or abs(q[0] - gx) > hw or abs(q[2] - gz) > hw or abs(q[1] - gy) > hh:
                    continue
                if not stand(q):
                    continue
                if dy == 1 and not _open(blocks.get((p[0], p[1] + 2, p[2]))):
                    continue                                    # no headroom for the jump
                if dy < 0 and not all(_open(blocks.get((q[0], p[1] - k, q[2]))) for k in range(-dy)):
                    continue
                dist[q] = dist[p] + 1
                todo.append(q)
                break
    return dist


def _doubles(w, names):
    """Every chest of `names` -> {cell: its double chest's cells}: a chest
    pairs with the one beside it, across its facing, that faces the same way."""
    blocks = w.blocks
    cells = sorted(p for p, b in blocks.items() if b.name in names)
    side = {'+x': ((0, 1), (0, -1)), '-x': ((0, 1), (0, -1)), '+z': ((1, 0), (-1, 0)), '-z': ((1, 0), (-1, 0))}
    mate = {}
    for p in cells:
        if p in mate:
            continue
        f = blocks[p].props.get('facing')
        for dx, dz in side.get(f, ((1, 0), (-1, 0), (0, 1), (0, -1))):
            q = (p[0] + dx, p[1], p[2] + dz)
            if q in blocks and q not in mate and blocks[q].name in names and blocks[q].props.get('facing') == f:
                mate[p] = mate[q] = (p, q)
                break
        else:
            mate[p] = (p,)
    return mate


def golem_chests(w, golem, names=('chest',)):
    """Every double chest of `names` and how a golem at `golem` reaches it
    -> (usable, out of reach): usable [(steps, cell)] nearest first, the
    steps it walks to a cell beside the chest (not across a corner) whose
    chest is at most 1 row above its feet and 2 below, the cell the nearer
    of the pair; out of reach [cell]: the rest (a column's top row over a
    sunk strip, with the golem in the strip)."""
    dist = golem_walk(w, golem)
    pairs = {}
    for cell, pair in _doubles(w, names).items():
        pairs.setdefault(pair, None)
    used, far = [], []
    for pair in pairs:
        best = None
        for (x, y, z) in pair:
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                for sy in range(y - REACH_UP, y + REACH_DOWN + 1):
                    d = dist.get((x + dx, sy, z + dz))
                    if d is not None:
                        key = (d, sum((a - b) ** 2 for a, b in zip((x, y, z), golem)), (x, y, z))
                        best = key if best is None or key < best else best
        (used.append(best) if best else far.append(min(pair)))
    used.sort()
    return [(d, c) for d, _, c in used], sorted(far)


def later_row(w, cell, rows=2, names=('chest',)):
    """True when the chest at `cell` stands over `rows` chests (or copper
    chests) in its column: a third row, the later expansion over the two
    rows a vault starts with."""
    x, y, z = cell
    under = set(names) | {'copper_chest'}
    return all((b := w.blocks.get((x, y - k, z))) is not None and b.name in under for k in range(1, rows + 1))


def golem_bay(w, golem, n=GOLEM_CHECKS, names=('chest',), rows=2):
    """The `n` double chests a golem at `golem` prefers -> [(x, y, z) of
    each double chest's nearer cell], nearest first: the ones it walks to
    soonest (steps, then straight-line distance), among those it can use
    (golem_chests: a chest at most 1 row over its feet, so not the top row
    of a column over a sunk strip) and in the `rows` rows a vault starts
    with (later_row: a third row is a later expansion; None counts it). It
    deposits in a chest that already holds the item or is empty; after 10
    misses it wanders and tries others, so a farther chest still gets
    sorted, only slower. These hold the main goods, each labelled, none
    empty; the rest are later or further, sorted slowly or by hand.

    The standard chunk vault has its own twin, chunk_vault.golem_bay, with
    the same rule (the GOLEM_CHECKS nearest by walking distance, lower two
    rows only): it works on the chunk vault's layout before any block is
    laid, in its bays and column numbers, for `bay holding`; this one works
    on the built World of any vault (storage cellar, golem vault, chest
    spine), whose chests are not in that layout. Ties here go by
    straight-line distance, there by bay and column."""
    got = golem_chests(w, golem, names)[0]
    return [c for _, c in got if rows is None or not later_row(w, c, rows, names)][:n]
