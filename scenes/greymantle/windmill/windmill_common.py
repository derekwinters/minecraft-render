"""Windmill: shared helpers (plot rules, role palette, octagon helpers, the
walk check with ladders, the light count).

Style-specific code for the windmill module only; nothing in castlekit
changes. The walk check follows the barracks module's (barracks_common.py)
with one addition: a player can climb a ladder column and step off its top
onto the floor beside it.

The windmill is in the greymantle style's LIGHT colourway: a slender tower
with a cobblestone ground storey, a grey stone-brick body, a
polished-andesite band, a dark-oak curb and cap under a deepslate-tile roof;
beside it a low cobblestone and stone-brick granary under deepslate tiles.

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
PLOT = 16               # USER: one plot is 16 x 16 (one chunk), as every ward module
BORDER = 2              # USER: the 2-block lane border round every plot (gravel lane on the pad)
GROUND = 93             # USER: walking level Y 93 on the plot pad (grass / gravel Y 92), as every plot module
PODIUM = 1              # ESTIMATE: the ground floor walks at Y 94, a step up from the lane (as the barracks)
SLAB = 2                # USER (style): floors are 2 blocks thick
CLEAR = 4               # USER (style, agreed): 4 clear rows per storey (storey = 6)
LANE_CLEAR = 4          # ESTIMATE: nothing over the lane below GROUND + 4 (the sails sweep over it higher up)
LIGHTS_MAX = 6          # ESTIMATE: cap on light sources (lanterns): the glow stays subtle

COLOURWAY = 'light'     # ESTIMATE: the style's light colourway (accent_a diorite, accent_b deepslate bricks)
ROLE_OVERRIDES = {      # ESTIMATE: the windmill's own roles on top of the greymantle roles
    'step': 'cobblestone_stairs', 'course': 'stone_brick_stairs',
    'curb': 'dark_oak_planks', 'cap_wall': 'dark_oak_planks', 'cap_floor': 'spruce_planks',
    'cap_post': 'dark_oak_log', 'roof_slab': 'deepslate_tile_slab',
    'shaft': 'dark_oak_log', 'hub': 'dark_oak_log', 'stock': 'spruce_log',
    'lattice': 'spruce_fence', 'cloth': 'white_wool',
    'wheel': 'spruce_planks', 'spoke': 'spruce_fence', 'gear': 'spruce_trapdoor',
    'bed_stone': 'smooth_stone', 'runner_stone': 'smooth_stone_slab', 'hopper': 'hopper',
    'grindstone': 'grindstone', 'chain': 'chain', 'post': 'dark_oak_log',
    'chest': 'chest', 'barrel': 'barrel', 'hay': 'hay_block', 'lantern': 'lantern',
    'pad': 'grass_block', 'lane': 'gravel', 'granary_floor': 'spruce_planks',
}


def roles():
    return Style('greymantle').roles(COLOURWAY, overrides=ROLE_OVERRIDES)


def style():
    return Style('greymantle')


# ---------------------------------------------------------------- octagons
def octagon(xc, zc, r, chamfer):
    """Cells (x, z) of an octagon round the column (xc, zc): |dx|, |dz| <= r
    and |dx| + |dz| <= r + chamfer (straight sides 2 * chamfer + 1 long)."""
    return {(xc + dx, zc + dz) for dx in range(-r, r + 1) for dz in range(-r, r + 1)
            if abs(dx) + abs(dz) <= r + chamfer}


def oct_ring(xc, zc, r, chamfer):
    """The wall ring of the octagon of radius r: its cells outside the
    octagon of radius r - 1 (closed: no diagonal gaps into the inside)."""
    return octagon(xc, zc, r, chamfer) - octagon(xc, zc, r - 1, chamfer)


def inward(xc, zc, x, z):
    """Facing of a sloped-course stair on a ring cell: its tall back toward
    the inside, along the cell's larger offset from the axis."""
    dx, dz = x - xc, z - zc
    if abs(dx) >= abs(dz):
        return '+x' if dx < 0 else '-x'
    return '+z' if dz < 0 else '-z'


def beside(cells):
    """Cells 4-adjacent to a set of (x, z) cells, outside it."""
    cells = set(cells)
    return {(x + dx, z + dz) for x, z in cells for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1))} - cells


# ---------------------------------------------------------------- walk check
PASSABLE = ('_door', 'item_frame', 'fence_gate', '_button', 'lever', '_carpet', '_banner', 'ladder')
NO_STAND = ('barrel', 'chest', 'lectern', 'lantern', 'grindstone', 'hopper', 'chain', 'cauldron')


def free(w, x, y, z):
    b = w.get(x, y, z)
    return b is None or b.name.endswith(PASSABLE)


def is_ladder(w, x, y, z):
    b = w.get(x, y, z)
    return b is not None and b.name == 'ladder'


def floor_ok(b):
    """Can a player stand on top of block b (a full surface at the top of its cell)?"""
    if b is None or b.name.endswith(PASSABLE) or b.name in NO_STAND:
        return False
    if b.name.endswith(('_fence', '_wall', 'lantern', '_sign', '_bed', '_pane', 'iron_bars', 'chain')):
        return False
    if b.name.endswith(('_slab', '_trapdoor')):
        return b.get('half') == 'top' and not b.get('open')
    return True


def walk(w, start, inside):
    """Every position (x, level, z) a player reaches from `start` without
    jumping: 2 clear rows at every position, a step up of one only onto a
    stair block (or off the top of a ladder), a step down of at most one, up
    and down ladder columns; doors are passable. `inside(x, z)` bounds the
    search. Returns {position: previous}."""
    def ok(x, L, z):
        if not (inside(x, z) and free(w, x, L, z) and free(w, x, L + 1, z)):
            return False
        return is_ladder(w, x, L, z) or floor_ok(w.get(x, L - 1, z))

    assert ok(*start), f'cannot stand at the start {start}'
    prev = {start: None}
    q = deque([start])
    while q:
        x, L, z = q.popleft()
        climbing = is_ladder(w, x, L, z)
        nxt = []
        if climbing and is_ladder(w, x, L + 1, z):
            nxt.append((x, L + 1, z))
        if is_ladder(w, x, L - 1, z):
            nxt.append((x, L - 1, z))
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, nz = x + dx, z + dz
            for nL in (L, L + 1, L - 1):
                if nL == L + 1 and not climbing:
                    b = w.get(nx, L, nz)
                    if b is None or not b.name.endswith('_stairs') or not free(w, x, L + 2, z):
                        continue
                if nL == L + 1 and climbing and not free(w, x, L + 2, z):
                    continue
                if nL == L - 1 and not free(w, nx, L + 1, nz):
                    continue
                nxt.append((nx, nL, nz))
        for n in nxt:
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


def lights(w):
    return [p for p, b in w.blocks.items() if b.name in ('lantern', 'soul_lantern', 'torch', 'candle', 'campfire')]
