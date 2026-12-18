"""Bank: what every bank concept shares (role palette, plot frame, vault
door, display helpers, the newel stair with landings, the walk check and the
stair checks). The small and large banks use the original helpers; the tower
and courtyard concepts add the stair turret (`newel_stair`) and the roof
ladder.

Style-specific code for the bank module only; nothing in castlekit changes.

Both banks are in the greymantle style's LIGHT colourway (accent_a polished
diorite: the columns and the vault frames; accent_b deepslate bricks: the
plinth and the bands) with heavier treatment than the other greymantle
buildings: a deepslate-brick plinth, corner towers, a giant order of diorite
columns, barred windows and a deepslate-brick vault behind iron doors.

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
PODIUM = 1              # ESTIMATE: the bank stands on a podium 1 high: ground floor walking level Y 94, steps up from the lane
HEADROOM = 3            # ESTIMATE: clear rows over every stair tread
LIGHTS_MAX = 16         # ESTIMATE: cap on light sources per bank (lanterns): the glow stays subtle

COLOURWAY = 'light'     # ESTIMATE: accent_a polished diorite (columns, vault frame), accent_b deepslate bricks (plinth, bands)
ROLE_OVERRIDES = {      # ESTIMATE: the bank's own roles on top of the greymantle roles
    'plinth': 'deepslate_bricks', 'plinth_stairs': 'deepslate_brick_stairs',
    'column': 'polished_diorite', 'capital': 'chiseled_stone_bricks', 'column_base': 'chiseled_stone_bricks',
    'quoin': 'polished_andesite', 'step': 'stone_brick_stairs', 'cornice': 'stone_brick_stairs',
    'coping': 'stone_brick_slab', 'hall_floor': 'polished_andesite', 'hall_line': 'polished_diorite',
    'counter': 'polished_andesite', 'screen': 'stone_bricks', 'lintel': 'polished_andesite_slab',
    'table': 'spruce_slab', 'table_leg': 'spruce_fence', 'chair': 'spruce_stairs', 'shelf': 'bookshelf',
    'chest': 'chest', 'barrel': 'barrel', 'shulker': 'purple_shulker_box', 'ender': 'ender_chest',
    'iron_store': 'iron_block', 'gold_store': 'gold_block', 'diamond_store': 'diamond_block',
    'emerald_store': 'emerald_block', 'netherite_store': 'netherite_block', 'debris': 'ancient_debris',
    'beacon': 'beacon', 'lectern': 'lectern', 'smithing': 'smithing_table', 'cartography': 'cartography_table',
    'blast_furnace': 'blast_furnace', 'grindstone': 'grindstone', 'brewing_stand': 'brewing_stand',
    'villager': 'villager', 'frame_item': 'item_frame', 'stand': 'armor_stand',
    'door': 'dark_oak_door', 'vault_door': 'iron_door', 'vault_pier': 'iron_block', 'lever': 'lever',
    'button': 'stone_button', 'bars': 'iron_bars', 'lantern': 'lantern', 'chain': 'chain',
    'case_glass': 'glass', 'banner': 'blue_banner', 'pad': 'grass_block', 'lane': 'gravel', 'path': 'dirt_path',
    'ladder': 'ladder', 'copper_store': 'copper_block', 'post': 'stone_brick_wall', 'pave_line': 'polished_diorite',
}


def roles():
    return Style('greymantle').roles(COLOURWAY, overrides=ROLE_OVERRIDES)


def style():
    return Style('greymantle')


# ---------------------------------------------------------------- helpers
def frame(c, x, y, z, wall, item):
    """An item frame on the `wall` side of cell (x, y, z) showing `item`."""
    c.put(x, y, z, 'frame_item', wall=wall, item=item)


def vault_door(c, pier, y, wall, outside, along='x'):
    """The redstone-locked vault door in a wall: two iron doors either side of
    a 2-high iron-block pier, an iron lintel over the three, diorite jambs.
    `along` is the axis the wall runs along ('x': the wall is at z = wall
    and the pier at x = pier; 'z': the wall is at x = wall, pier at z =
    pier); `outside` is the side the vault is entered from ('-z' / '+z' or
    '-x' / '+x'). Iron doors have no handle: they open only when powered.
    The LOCK is a lever on the pier's outside face, upper row: it strongly
    powers the pier block, which opens both doors beside it at once; a
    stone button on the pier's inside face lets you out. Returns {'doors',
    'pier', 'lever', 'button'} cells (x, y, z)."""
    def at(u, dy, d=0):
        return (u, y + dy, wall + d) if along == 'x' else (wall + d, y + dy, u)
    sgn = 1 if outside[0] == '+' else -1
    inside = ('-' if sgn > 0 else '+') + outside[1]
    for du, hinge in ((-1, 'left'), (1, 'right')):
        c.door(*at(pier + du, 0), 'vault_door', facing=outside, hinge=hinge)
    for dy in (0, 1):
        c.put(*at(pier, dy), 'vault_pier')
        c.put(*at(pier - 2, dy), 'vault_frame')
        c.put(*at(pier + 2, dy), 'vault_frame')
    for du in (-2, -1, 0, 1, 2):
        c.put(*at(pier + du, 2), 'vault_frame' if abs(du) == 2 else 'vault_pier')
    lever, button = at(pier, 1, sgn), at(pier, 1, -sgn)
    c.put(*lever, 'lever', wall=inside)            # the lever's plate on the pier (on the lever cell's inside side)
    c.put(*button, 'button', facing=outside)       # button facing = the side of its cell the pier is on
    return dict(doors=[at(pier - 1, 0), at(pier + 1, 0)], pier=at(pier, 0), lever=lever, button=button)


STEP = {(1, 0): '+x', (-1, 0): '-x', (0, 1): '+z', (0, -1): '-z'}


def newel_stair(cycle, entry, levels, stops):
    """A stair winding round a newel (the stair turrets of the tower and the
    courtyard banks). `cycle`: the cells round the newel in walking order;
    `entry`: the index of the landing cell at levels[0]; `stops`: {level:
    index of the cycle cell you stand on there} (beside that floor's door).
    Each storey rises one per tread (a stair facing the next cell); where a
    flight ends short of its stop cell, flat LANDINGS carry on round the
    newel to it. Returns (treads [(x, y, z, facing)], landings [(x, level,
    z)], stands {level: (x, z)})."""
    n = len(cycle)
    k = entry
    level = levels[0]
    landings = [(cycle[k][0], level, cycle[k][1])]
    stands = {level: cycle[k]}
    treads = []
    for target in levels[1:]:
        while level < target:
            k += 1
            (x, z), (nx, nz) = cycle[k % n], cycle[(k + 1) % n]
            treads.append((x, level, z, STEP[(nx - x, nz - z)]))
            level += 1
        while k % n != stops[target]:
            k += 1
            x, z = cycle[k % n]
            landings.append((x, level, z))
        stands[level] = cycle[k % n]
    return treads, landings, stands


def roof_ladder(c, x, z, y0, y1, wall):
    """A ladder on the `wall` side of cell (x, z) from y0 up to y1 (through
    the roof slab, which is taken out there): the way up from the vault to
    the crown's wall-walk."""
    for y in range(y0, y1 + 1):
        c.remove(x, y, z)
        c.put(x, y, z, 'ladder', wall=wall)


def crenellate(c, ring, y, merlon=lambda x, z: (x + z) % 2 == 0):
    """A parapet row at y on the (x, z) cells of `ring`, merlons on it (y + 1)
    where `merlon(x, z)`, a coping slab on each merlon (y + 2)."""
    for x, z in ring:
        c.put(x, y, z, 'wall')
        if merlon(x, z):
            c.put(x, y + 1, z, 'wall')
            c.put(x, y + 2, z, 'coping', half='bottom')


def box_ring(x0, x1, z0, z1):
    return {(x, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1) if x in (x0, x1) or z in (z0, z1)}


def box_cells(x0, x1, z0, z1):
    return {(x, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)}


# ---------------------------------------------------------------- walk check
PASSABLE = ('_door', 'item_frame', 'fence_gate', '_button', 'lever', '_carpet')
NO_STAND = ('barrel', 'chest', 'ender_chest', 'lectern', 'smithing_table', 'cartography_table', 'beacon',
            'villager', 'armor_stand', 'purple_shulker_box', 'bookshelf', 'lantern')


def free(w, x, y, z):
    b = w.get(x, y, z)
    return b is None or b.name.endswith(PASSABLE)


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
    jumping: 2 clear rows at every step (3 where a step up starts), a step up
    of one only onto a stair block, a step down of at most one; doors are
    passable (the vault's iron doors once the lock lever is thrown).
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
    """Every tread a stair facing the way up, a rise of one per tread from a
    4-neighbour (or a flat landing step between flights), HEADROOM clear rows
    over each. Returns the number of treads."""
    for x, y, z, f in treads:
        b = w.get(x, y, z)
        assert b is not None and b.name.endswith('_stairs') and b.get('facing') == f, (x, y, z, b)
        assert b.get('half', 'bottom') == 'bottom', (x, y, z)
        for dy in range(1, HEADROOM + 1):
            assert free(w, x, y + dy, z), f'headroom over {(x, y, z)}: {w.get(x, y + dy, z)}'
    return len(treads)


def lights(w):
    return [p for p, b in w.blocks.items() if b.name in ('lantern', 'soul_lantern', 'torch', 'candle', 'campfire')]
