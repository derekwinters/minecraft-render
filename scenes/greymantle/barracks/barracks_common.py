"""Barracks: shared helpers (plot rules, role palette, the kit-room door, box
helpers, the walk check and the stair checks).

Style-specific code for the barracks module only; nothing in castlekit
changes. Copied and trimmed from the terrace bank concept's bank_common.py
(the stepped-terrace massing this module re-purposes), so the barracks does
not depend on the bank folder.

The barracks is in the greymantle style's LIGHT colourway (accent_a polished
diorite: the portal; accent_b deepslate bricks: the base and the bands) with
a military treatment: crenellated parapets, arrow slits, red garrison
banners, and an iron-banded deepslate kit room on top.

Every number is a named constant with a source tag (USER / COUNT / ESTIMATE).
"""
import os
import sys
from collections import deque

HERE = os.path.dirname(os.path.abspath(__file__))
CASTLE = os.path.dirname(HERE)                          # scenes/greymantle
sys.path.insert(0, CASTLE)
sys.path.insert(0, os.path.dirname(os.path.dirname(CASTLE)))

from castlekit import Style                            # noqa: E402

# ---------------------------------------------------------------- plot rules (shared)
PLOT = 16               # USER: one plot is 16 x 16 (one chunk); the Realm runs a 4-chunk simulation distance
BORDER = 2              # USER: the 2-block lane border round every plot (gravel lane on the pad)
GROUND = 93             # USER: walking level Y 93 on the plot pad (grass / gravel Y 92), as every plot module
PODIUM = 1              # carried from terrace concept (ESTIMATE): ground floor walking level Y 94, a step up from the lane
HEADROOM = 3            # carried from terrace concept (ESTIMATE): clear rows over every stair tread
LIGHTS_MAX = 16         # ESTIMATE: cap on light sources (lanterns, candles, the hearth fires): the glow stays subtle

COLOURWAY = 'light'     # carried from terrace concept (ESTIMATE): accent_a polished diorite, accent_b deepslate bricks
ROLE_OVERRIDES = {      # ESTIMATE: the barracks' own roles on top of the greymantle roles
    'plinth': 'deepslate_bricks', 'plinth_stairs': 'deepslate_brick_stairs',
    'quoin': 'polished_andesite', 'step': 'stone_brick_stairs',
    'hall_floor': 'polished_andesite', 'hall_line': 'polished_diorite',
    'table': 'spruce_slab', 'bench': 'dark_oak_stairs', 'chair': 'spruce_stairs', 'shelf': 'bookshelf',
    'chest': 'chest', 'barrel': 'barrel', 'lectern': 'lectern', 'post': 'stone_brick_wall',
    'grindstone': 'grindstone', 'anvil': 'anvil', 'smoker': 'smoker', 'cauldron': 'cauldron',
    'crafting': 'crafting_table', 'fletching': 'fletching_table', 'hay': 'hay_block',
    'stand': 'armor_stand', 'frame_item': 'item_frame',
    'bed': 'red_bed', 'bed_nco': 'blue_bed',
    'banner': 'red_banner', 'banner_b': 'blue_banner',
    'hearth': 'deepslate_bricks', 'hearthstone': 'polished_deepslate', 'fire': 'campfire',
    'hood': 'deepslate_brick_stairs', 'flue_cap': 'deepslate_brick_slab',
    'door': 'dark_oak_door', 'kit_door': 'iron_door', 'kit_pier': 'iron_block', 'lever': 'lever',
    'button': 'stone_button', 'lantern': 'lantern', 'candle': 'candle', 'ladder': 'ladder',
    'pad': 'grass_block', 'lane': 'gravel',
}


def roles():
    return Style('greymantle').roles(COLOURWAY, overrides=ROLE_OVERRIDES)


def style():
    return Style('greymantle')


# ---------------------------------------------------------------- helpers
def frame(c, x, y, z, wall, item):
    """An item frame on the `wall` side of cell (x, y, z) showing `item`."""
    c.put(x, y, z, 'frame_item', wall=wall, item=item)


def kit_door(c, pier, y, wall, outside, along='x'):
    """The lever-locked kit-room door in a wall: two iron doors either side of
    a 2-high iron-block pier, an iron lintel over the three, deepslate
    jambs. `along` is the axis the wall runs along ('x': the wall is at
    z = wall and the pier at x = pier; 'z': the wall is at x = wall, pier at
    z = pier); `outside` is the side the room is entered from. Iron doors
    have no handle: they open only when powered. The LOCK is a lever on the
    pier's outside face, upper row: it strongly powers the pier block, which
    opens both doors at once; a stone button on the pier's inside face lets
    you out. Returns {'doors', 'pier', 'lever', 'button'} cells (x, y, z)."""
    def at(u, dy, d=0):
        return (u, y + dy, wall + d) if along == 'x' else (wall + d, y + dy, u)
    sgn = 1 if outside[0] == '+' else -1
    inside = ('-' if sgn > 0 else '+') + outside[1]
    for du, hinge in ((-1, 'left'), (1, 'right')):
        c.door(*at(pier + du, 0), 'kit_door', facing=outside, hinge=hinge)
    for dy in (0, 1):
        c.put(*at(pier, dy), 'kit_pier')
        c.put(*at(pier - 2, dy), 'vault_frame')
        c.put(*at(pier + 2, dy), 'vault_frame')
    for du in (-2, -1, 0, 1, 2):
        c.put(*at(pier + du, 2), 'vault_frame' if abs(du) == 2 else 'kit_pier')
    lever, button = at(pier, 1, sgn), at(pier, 1, -sgn)
    c.put(*lever, 'lever', wall=inside)            # the lever's plate on the pier (on the lever cell's inside side)
    c.put(*button, 'button', facing=outside)       # button facing = the side of its cell the pier is on
    return dict(doors=[at(pier - 1, 0), at(pier + 1, 0)], pier=at(pier, 0), lever=lever, button=button)


STEP = {(1, 0): '+x', (-1, 0): '-x', (0, 1): '+z', (0, -1): '-z'}


def box_ring(x0, x1, z0, z1):
    return {(x, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1) if x in (x0, x1) or z in (z0, z1)}


def box_cells(x0, x1, z0, z1):
    return {(x, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)}


# ---------------------------------------------------------------- walk check
PASSABLE = ('_door', 'item_frame', 'fence_gate', '_button', 'lever', '_carpet', '_banner')
NO_STAND = ('barrel', 'chest', 'lectern', 'armor_stand', 'bookshelf', 'lantern', 'grindstone', 'anvil',
            'campfire', 'cauldron', 'smoker', 'candle')


def free(w, x, y, z):
    b = w.get(x, y, z)
    return b is None or b.name.endswith(PASSABLE)


def floor_ok(b):
    """Can a player stand on top of block b (a full surface at the top of its cell)?"""
    if b is None or b.name.endswith(PASSABLE) or b.name in NO_STAND:
        return False
    if b.name.endswith(('_fence', '_wall', 'lantern', '_sign', '_bed', '_pane', 'iron_bars', 'chain', 'ladder')):
        return False
    if b.name.endswith(('_slab', '_trapdoor')):
        return b.get('half') == 'top' and not b.get('open')
    return True


def walk(w, start, inside):
    """Every position (x, level, z) a player reaches from `start` without
    jumping: 2 clear rows at every step (3 where a step up starts), a step up
    of one only onto a stair block, a step down of at most one; doors are
    passable (the kit room's iron doors once the lock lever is thrown).
    `inside(x, z)` bounds the search. Returns {position: previous}."""
    def ok(x, L, z):
        return inside(x, z) and floor_ok(w.get(x, L - 1, z)) and free(w, x, L, z) and free(w, x, L + 1, z)

    assert ok(*start), f'cannot stand at the start {start}'
    prev = {start: None}
    q = deque([start])
    while q:
        x, L, z = q.popleft()
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, nz = x + dx, z + dz
            for nL in (L, L + 1, L - 1):
                if nL == L + 1:
                    b = w.get(nx, L, nz)
                    if b is None or not b.name.endswith('_stairs') or not free(w, x, L + 2, z):
                        continue
                if nL == L - 1 and not free(w, nx, L + 1, nz):
                    continue
                n = (nx, nL, nz)
                if n not in prev and ok(*n):
                    prev[n] = (x, L, z)
                    q.append(n)
    return prev


def route(prev, cells, level):
    """Route [(x, level, z)] from the start to the first reached cell of
    `cells` at `level`, or AssertionError."""
    goal = next((p for p in prev if p[1] == level and (p[0], p[2]) in cells), None)
    assert goal is not None, f'no route to {sorted(cells)[:3]}.. at level {level}'
    out, g = [], goal
    while g:
        out.append(g)
        g = prev[g]
    return out[::-1]


def beside(cells):
    """Cells 4-adjacent to a set of (x, z) cells, outside it."""
    cells = set(cells)
    return {(x + dx, z + dz) for x, z in cells for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1))} - cells


def check_treads(w, treads):
    """Every tread a stair facing the way up, HEADROOM clear rows over each.
    Returns the number of treads."""
    for x, y, z, f in treads:
        b = w.get(x, y, z)
        assert b is not None and b.name.endswith('_stairs') and b.get('facing') == f, (x, y, z, b)
        assert b.get('half', 'bottom') == 'bottom', (x, y, z)
        for dy in range(1, HEADROOM + 1):
            assert free(w, x, y + dy, z), f'headroom over {(x, y, z)}: {w.get(x, y + dy, z)}'
    return len(treads)


def lights(w):
    return [p for p, b in w.blocks.items() if b.name in ('lantern', 'soul_lantern', 'torch', 'candle', 'campfire')]
