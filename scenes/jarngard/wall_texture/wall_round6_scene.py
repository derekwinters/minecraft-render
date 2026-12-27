"""Ward 1 front wall, round 6: D8 carried onto the corner tower and the gatehouse (PROPOSAL, Dec 2026).

The user picked round 5's D8 (B1 with deepslate buttresses, lantern posts and rail) and
asked for the corner tower and the entrance to match it, and for the gatehouse to lose the
black roof behind its parapet: a flat stone brick deck instead, a second standing area.
3D only. The wall is D8 as round 5 drew it; the enchanting tower is unchanged.

What D8's language is, and how it carries over:
- verticals (the buttresses) are deepslate bricks, with B1's diorite long-and-short quoins
  over them (long, deepslate, short, deepslate, one row each);
- the top: a diorite corbel line, a stone parapet course, deepslate on top (D8's rail).
So on the corner tower and the gatehouse:
- each exposed corner becomes a deepslate pier with diorite long-and-short quoins (long:
  the corner and the block beside it on the front or back face; short: the corner and the
  block beside it on the side face), from over the foot to under the corbels;
- the diorite corbel rings and the stone parapet courses stay; the merlons on them turn
  deepslate bricks;
- the gatehouse's deepslate tile roof comes off: its stone brick deck (row 11, the top of
  the gate block) is left flat and open, inside the existing parapet and merlons.

    python -m blockrender scenes/jarngard/wall_texture/wall_round6_scene.py

    out/wall_round6_full.png         the whole front, round 5's camera and scale
    out/wall_round6_tower_close.png  the corner tower and two bays, closer
    out/wall_round6_gate_close.png   the gatehouse and the bay beside it, closer
    out/wall_round6_gate_deck.png    the gatehouse from behind and above: the new deck
    out/wall_round6_vs_d8.png        round 5's D8 beside round 6, one scale
"""
import copy
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import wall_texture_scene as R1                         # noqa: E402  crop
import wall_round2_scene as R2                          # noqa: E402  site, camera, style, tower
import wall_round3_scene as R3                          # noqa: E402  B1's pieces
import wall_round4_scene as R4                          # noqa: E402  deepslate cells, grid
import wall_round5_scene as R5                          # noqa: E402  D8, full and close views

from blockrender import render, iso, Style              # noqa: E402
from blockrender.world import World                     # noqa: E402
from castlekit import handed as H                       # noqa: E402

OUT = 'out'
NAME = 'wall_round6'
TILES = os.path.join(OUT, '_' + NAME)

# ---------------------------------------------------------------- the corner tower (PROPOSAL)
PIER = 'deepslate_bricks'   # PROPOSAL: the piers' block, as D8's buttresses
QUOIN = 'polished_diorite'  # B1: the quoins' block (accent A)
QUOIN_PATTERN = R3.B1_QUOIN_PATTERN   # B1: long, plain, short, plain; one row each
TOWER_PIER_ROWS = (R2.QUOIN_FROM, R2.TOWER_BODY - 2)   # CODE: over the base course to under the
#                                                        corbel ring (rows 1..11), as round 2's quoins

# ---------------------------------------------------------------- the gatehouse (COUNT from the castlekit module)
GATE_BOX = (56, 71, -5, 7)  # CODE: the gatehouse's cells, design x and z from the field face
GATE_TOWERS = ((58, 60), (67, 69))   # CODE: the two flanking towers' x, 3 x 3, z -3..-1
GATE_TOWER_Z = (-3, -1)
GATE_BLOCK_Z = (-1, 5)      # CODE: the gate block behind them, x 58..69
GATE_BLOCK_X = (58, 69)
GATE_DECK_ROW = 11          # CODE: the gate block's top row (stone bricks), under the old roof
GATE_PARAPET_ROW = 12       # CODE: the parapet course on the diorite corbel ring (row 11)
GATE_MERLON_ROW = 13
GATE_TOWER_TOP = 16         # CODE: the flanking towers' last wall row; corbels at 17
GATE_TOWER_MERLON_ROW = 19  # CODE: parapet course at 18, merlons at 19
ROOF = ('deepslate_tile_stairs', 'deepslate_tiles', 'deepslate_tile_slab')   # CODE: the roof's blocks

# ---------------------------------------------------------------- pictures (view only)
CLOSE_SCALE = R5.CLOSE_SCALE
GATE_CLOSE_X = (46, 72)     # DERIVED (view only): the bay west of the gatehouse and the gatehouse
GATE_CLOSE_Z = 8            # DERIVED (view only): the gatehouse's back, not the enchanting tower
DECK_YAW, DECK_PITCH = 30, 34   # ESTIMATE (view only): from behind and above, so the deck shows
DECK_SCALE = 56             # ESTIMATE (view only)
DECK_X = (48, 72)           # DERIVED (view only)
TILE_SCALE = R2.TILE_SCALE


def stoneish(b):
    return b is not None and b.name in R4.DEEP


def pier(w, corner, along_x, along_z, rows, y0, phase=None):
    """A deepslate pier at corner (x, z) with diorite long-and-short quoins: on a 'long' row
    the corner and the block along_x of it, on a 'short' row the corner and the block
    along_z of it; plain rows deepslate. Only stone-brick blocks are touched. `phase`: the
    row the pattern is counted from (rows[0] if None), so piers on one tower line up."""
    x, z = corner
    phase = rows[0] if phase is None else phase
    for row in range(rows[0], rows[1] + 1):
        y = y0 + row
        kind = QUOIN_PATTERN[(row - phase) % len(QUOIN_PATTERN)]
        if not stoneish(w.get(x, y, z)) and not (w.get(x, y, z) and w.get(x, y, z).name == QUOIN):
            continue
        if kind == 'stone':
            w.put(x, y, z, PIER)
            continue
        w.put(x, y, z, QUOIN)
        nx, nz = (x + along_x, z) if kind == 'long' else (x, z + along_z)
        if stoneish(w.get(nx, y, nz)):
            w.put(nx, y, nz, QUOIN)


def corner_tower(s, c):
    """D8's language on the corner tower: deepslate corner piers with B1's quoins, round 2's
    band and slits, the machicolated head with its merlons in deepslate."""
    x0, x1, z0, z1 = R2.TOWER_BOX
    for x, z in ((x0, z0), (x1, z0), (x0, z1), (x1, z1)):
        pier(c.world, (x, z), 1 if x == x0 else -1, 1 if z == z0 else -1, TOWER_PIER_ROWS, s.g)
    R2.tower_bands(s, c, R2.TOWER_BANDS[:1])
    R2.tower_slits(s, c)
    R2.machicolated_head(s, c)
    top = s.Y(R2.TOWER_BODY)
    R4.deepen(c.world, [p for p in c.world.blocks if x0 - 1 <= p[0] <= x1 + 1
                        and z0 - 1 <= p[2] <= z1 + 1 and p[1] > top])   # merlons; parapet course stays


def wall_and_tower(s):
    """D8's wall with the matching corner tower (B1 otherwise)."""
    w, c = R3.start(s)
    R3.buttress_quoins(s, c)
    R2.base_course(s, c)
    R3.slits(s, c, R3.B1_SLITS_PER_BAY)
    corner_tower(s, c)
    for part in (R4.buttresses, R4.posts, R4.rail):
        R4.deepen(w, part(s, w))
    return w


def gatehouse(s):
    """A copy of the site whose gatehouse matches D8: no roof, a flat deck, deepslate corner
    piers with quoins, deepslate merlons over stone parapet courses."""
    s6 = copy.copy(s)
    ctx = World()
    ctx.blocks = dict(s.context.blocks)
    gx0, gx1, gz0, gz1 = GATE_BOX
    rz, g = s.rz0, s.g
    gate = [p for p in ctx.blocks if gx0 <= p[0] <= gx1 and rz + gz0 <= p[2] <= rz + gz1]
    for p in gate:                                       # the roof off
        if ctx.blocks[p].name in ROOF:
            del ctx.blocks[p]
    bx0, bx1 = GATE_BLOCK_X
    for x in range(bx0, bx1 + 1):                        # the deck: flat stone bricks, whole
        for z in range(rz + GATE_BLOCK_Z[0], rz + GATE_BLOCK_Z[1] + 1):
            if ctx.get(x, g + GATE_DECK_ROW, z) is None:
                ctx.put(x, g + GATE_DECK_ROW, z, 'stone_bricks')
    tz0, tz1 = GATE_TOWER_Z
    for tx0, tx1 in GATE_TOWERS:                         # the flanking towers' front corners
        for x in (tx0, tx1):
            pier(ctx, (x, rz + tz0), 1 if x == tx0 else -1, 1, (1, GATE_TOWER_TOP), g)
            pier(ctx, (x, rz + tz1), 1 if x == tx0 else -1, -1,      # back corners, over the deck
                 (GATE_MERLON_ROW, GATE_TOWER_TOP), g, phase=1)
    for x in (bx0, bx1):                                 # the gate block's back corners
        pier(ctx, (x, rz + GATE_BLOCK_Z[1]), 1 if x == bx0 else -1, -1, (1, GATE_DECK_ROW - 1), g)
    towers = {(x, z) for a, b in GATE_TOWERS for x in range(a, b + 1)
              for z in range(rz + tz0, rz + tz1 + 1)}
    R4.deepen(ctx, [p for p in gate if p[1] == g + GATE_MERLON_ROW and (p[0], p[2]) not in towers])
    R4.deepen(ctx, [p for p in gate if p[1] >= g + GATE_TOWER_MERLON_ROW])
    s6.context = ctx
    return s6


def crop_view(s, w, path, title, note, keep, cam, scale):
    shown = R1.crop(R2.assemble(s, w), keep)
    render(H.world(shown), cam, path, title=title, note=note, style=Style(**R2.STYLE), scale=scale)
    print('wrote', path)


def tile(s, w, key):
    os.makedirs(TILES, exist_ok=True)
    path = os.path.join(TILES, f'{key}.png')
    render(H.world(R2.assemble(s, w)), R5.cam(), path, style=Style(**R2.STYLE), scale=TILE_SCALE)
    return path


def main():
    os.makedirs(OUT, exist_ok=True)
    s = R2.Site()
    d8 = R5.VARIANTS[1][1](s)
    s6 = gatehouse(s)
    w = wall_and_tower(s6)
    long = ('D8\'s wall; the corner tower and the gatehouse to match: deepslate corner piers with '
            'diorite long-and-short quoins, deepslate merlons; the gatehouse roof off, a flat deck.')
    render(H.world(R2.assemble(s6, w)), R5.cam(), f'{OUT}/{NAME}_full.png',
           title='Round 6: D8 with the corner tower and the gatehouse to match',
           note=R2.note(s6, 'PROPOSAL: ' + long), style=Style(**R2.STYLE), scale=R5.FULL_SCALE)
    print('wrote', f'{OUT}/{NAME}_full.png')
    x0, x1 = R5.CLOSE_X
    crop_view(s6, w, f'{OUT}/{NAME}_tower_close.png', 'Round 6: the corner tower and two bays',
              f'World X {s.X(x0)}..{s.X(x1)}; the main views\' low angle, closer.',
              lambda x, y, z: x0 <= x <= x1 and z <= R5.CLOSE_Z, R5.cam(), CLOSE_SCALE)
    gx0, gx1 = GATE_CLOSE_X
    crop_view(s6, w, f'{OUT}/{NAME}_gate_close.png', 'Round 6: the gatehouse and the bay beside it',
              f'World X {s.X(gx0)}..{s.X(gx1)}; the main views\' low angle, closer.',
              lambda x, y, z: gx0 <= x <= gx1 and z <= s.rz0 + GATE_CLOSE_Z, R5.cam(), CLOSE_SCALE)
    dx0, dx1 = DECK_X
    crop_view(s6, w, f'{OUT}/{NAME}_gate_deck.png',
              'Round 6: the gatehouse deck, from behind and above',
              'The deepslate tile roof is off: the gate block\'s flat stone brick deck inside the '
              'parapet, a second standing area.',
              lambda x, y, z: dx0 <= x <= dx1 and z <= s.rz0 + GATE_CLOSE_Z,
              iso('back-left', yaw=DECK_YAW, pitch=DECK_PITCH), DECK_SCALE)
    R4.grid([(tile(s, d8, 'd8'), 'Round 5: D8'), (tile(s6, w, 'r6'), 'Round 6')],
            f'{OUT}/{NAME}_vs_d8.png', 'Ward 1 front wall: round 5 D8 and round 6',
            'One camera and scale; round 6 carries D8 onto the corner tower and the gatehouse.',
            cols=2)
    return 0


if __name__ == '__main__':
    main()
