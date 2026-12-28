"""Ward 1 front wall, round 7: round 6 with the tower tops finished like the wall (PROPOSAL, Dec 2026).

The user asked to try "fences on the top of the towers": the wall's rail (D8's deepslate
brick wall on the parapet) in place of the merlons. Round 7 is round 6 as revised (plain
stone tower corners, the flat deck behind the gate, D8's wall) with one change: on the
corner tower, both gatehouse flanking towers and the gate block's parapet round the deck,
the deepslate merlons give way to a continuous deepslate brick wall rail. It sits on the
stone parapet course over the diorite corbels, as on the wall: corbels, then the parapet
course one row up, then the rail one row above that.

Corner posts: a deepslate brick block in the rail at each corner of each top, as the
wall's posts in its rail (a full block where the rail turns). No lanterns: three tops with
four lanterns each crowd the small gatehouse towers, and the wall's lanterns already mark
the run.

    python -m blockrender scenes/jarngard/wall_texture/wall_round7_scene.py

    out/wall_round7_full.png          the whole front, round 6's camera and scale
    out/wall_round7_tower_close.png   the corner tower and two bays, closer
    out/wall_round7_gate_close.png    the gatehouse and the bay beside it, closer
    out/wall_round7_gate_deck.png     the gatehouse from behind and above: the deck and its rail
    out/wall_round7_vs_round6.png     round 6 beside round 7, one scale
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import wall_round2_scene as R2                          # noqa: E402  site, camera, style, note
import wall_round4_scene as R4                          # noqa: E402  grid
import wall_round5_scene as R5                          # noqa: E402  camera, scales
import wall_round6_scene as R6                          # noqa: E402  round 6's builders and views

from blockrender import render, iso, Style              # noqa: E402
from castlekit import handed as H                       # noqa: E402
from castlekit import parts as P                        # noqa: E402

OUT = 'out'
NAME = 'wall_round7'
TILES = os.path.join(OUT, '_' + NAME)

RAIL = 'deepslate_brick_wall'   # D8: the wall's rail
POST = 'deepslate_bricks'       # D8: the wall's posts in the rail are full blocks (deepslate in D8)
CORNER_POSTS = True             # PROPOSAL: a post where the rail turns, at each corner of each top
CORNER_LANTERNS = True          # USER, Dec 2026: the tower corners are tall light posts like the wall
POST_ROWS = 2                   # CODE (D8, wallrail posts): two rail blocks over the post, then the lantern

# The rail's row on each top: the merlon row of round 6, two above the corbels, as on the wall
# (corbels row 6, parapet course 7, rail 8).
TOWER_RAIL_ROW = R2.TOWER_BODY + 1      # CODE: corner tower corbels at row 12, parapet 13, rail 14
GATE_RAIL_ROW = R6.GATE_MERLON_ROW      # CODE: gate block corbels 11, parapet 12, rail 13
GATE_TOWER_RAIL_ROW = R6.GATE_TOWER_MERLON_ROW   # CODE: flanking towers' corbels 17, parapet 18, rail 19
POST_FOOT = True                # USER, Dec 2026 (marked-up round 7): "make these corner blocks deepslate
#                                 too": the parapet course block under each corner lantern post, so the
#                                 post runs down to the diorite corbels as the wall's posts do
SWAP_PILLAR_BLOCKS = True       # USER, Dec 2026 (marked-up round 7): "swap these blocks on the pillars"
CORBEL_ROW = R2.WALK - 1        # CODE: the diorite corbel line under the parapet (row 6)
TOP_QUOIN_ROW = 4               # CODE (B1_QUOIN_PATTERN from row 2): the buttress's top quoin, a short one
GATE_RING = (57, 70, -2, 6)     # CODE: the gate block's parapet ring, design x and z from the field face


def rail_ring(w, x0, x1, z0, z1, y, skip=(), no_lamp=()):
    """A rail of RAIL round the rectangle's edge at row y, a POST at each corner carrying
    POST_ROWS of RAIL and a lantern (as the wall's lantern posts); cells in skip (x, z) are
    left as they are (a tower standing through the ring); corners in no_lamp keep a plain
    post block (a lantern post there would stand against a tower)."""
    corners = {(x0, z0), (x0, z1), (x1, z0), (x1, z1)}
    for x, z in P.perimeter(x0, x1, z0, z1):
        if (x, z) in skip:
            continue
        w.put(x, y, z, POST if CORNER_POSTS and (x, z) in corners else RAIL)
        if CORNER_LANTERNS and (x, z) in corners and (x, z) not in no_lamp:
            below = w.get(x, y - 1, z)
            if POST_FOOT and below is not None and below.name in R4.DEEP:
                w.put(x, y - 1, z, R4.DEEP[below.name], **below.props)
            for k in range(1, POST_ROWS + 1):
                w.put(x, y + k, z, RAIL)
            w.put(x, y + POST_ROWS + 1, z, 'lantern')


def swap_pillars(s, w):
    """On every buttress, swap the front block at the corbel line (deepslate) with the top
    quoin two rows below (diorite), so the diorite line runs across each pillar."""
    d = s.rz0 - 1
    for x in s.buttresses:
        a, b = (x, s.Y(CORBEL_ROW), d), (x, s.Y(TOP_QUOIN_ROW), d)
        ba, bb = w.get(*a), w.get(*b)
        if ba is not None and bb is not None:
            w.blocks[a], w.blocks[b] = bb, ba


def tops(s6, w):
    """The rails in place of round 6's merlons."""
    x0, x1, z0, z1 = R2.TOWER_BOX
    rail_ring(w, x0 - 1, x1 + 1, z0 - 1, z1 + 1, s6.Y(TOWER_RAIL_ROW))
    rz, ctx = s6.rz0, s6.context
    tz0, tz1 = R6.GATE_TOWER_Z
    towers = {(x, z) for a, b in R6.GATE_TOWERS for x in range(a, b + 1)
              for z in range(rz + tz0, rz + tz1 + 1)}
    gx0, gx1, gz0, gz1 = GATE_RING
    front = {(gx0, rz + gz0), (gx1, rz + gz0)}            # against the gatehouse towers, under their corbels
    rail_ring(ctx, gx0, gx1, rz + gz0, rz + gz1, s6.Y(GATE_RAIL_ROW), skip=towers, no_lamp=front)
    for a, b in R6.GATE_TOWERS:
        rail_ring(ctx, a - 1, b + 1, rz + tz0 - 1, rz + tz1 + 1, s6.Y(GATE_TOWER_RAIL_ROW))


def main():
    os.makedirs(OUT, exist_ok=True)
    s = R2.Site()
    s6 = R6.gatehouse(s)
    w6 = R6.wall_and_tower(s6)
    s7 = R6.gatehouse(s)
    w7 = R6.wall_and_tower(s7)
    tops(s7, w7)
    if SWAP_PILLAR_BLOCKS:
        swap_pillars(s7, w7)
    long = ('round 6 with the tower tops finished like the wall: a deepslate brick wall rail on a '
            'stone parapet course over diorite corbels, lantern posts at the corners as on the wall.')
    path = f'{OUT}/{NAME}_full.png'
    render(H.world(R2.assemble(s7, w7)), R5.cam(), path,
           title='Round 7: the tower tops railed like the wall', note=R2.note(s7, 'PROPOSAL: ' + long),
           style=Style(**R2.STYLE), scale=R5.FULL_SCALE)
    print('wrote', path)
    x0, x1 = R5.CLOSE_X
    R6.crop_view(s7, w7, f'{OUT}/{NAME}_tower_close.png', 'Round 7: the corner tower and two bays',
                 f'World X {s.X(x0)}..{s.X(x1)}; the main views\' low angle, closer.',
                 lambda x, y, z: x0 <= x <= x1 and z <= R5.CLOSE_Z, R5.cam(), R6.CLOSE_SCALE)
    gx0, gx1 = R6.GATE_CLOSE_X
    R6.crop_view(s7, w7, f'{OUT}/{NAME}_gate_close.png', 'Round 7: the gatehouse and the bay beside it',
                 f'World X {s.X(gx0)}..{s.X(gx1)}; the main views\' low angle, closer.',
                 lambda x, y, z: gx0 <= x <= gx1 and z <= s.rz0 + R6.GATE_CLOSE_Z, R5.cam(),
                 R6.CLOSE_SCALE)
    dx0, dx1 = R6.DECK_X
    R6.crop_view(s7, w7, f'{OUT}/{NAME}_gate_deck.png',
                 'Round 7: the gatehouse deck, from behind and above',
                 'The flat stone brick deck behind the gate, railed like the wall walk.',
                 lambda x, y, z: dx0 <= x <= dx1 and z <= s.rz0 + R6.GATE_CLOSE_Z,
                 iso('back-left', yaw=R6.DECK_YAW, pitch=R6.DECK_PITCH), R6.DECK_SCALE)
    os.makedirs(TILES, exist_ok=True)
    tiles = []
    for key, ss, ww, cap in (('r6', s6, w6, 'Round 6: merlons'), ('r7', s7, w7, 'Round 7: rails')):
        p = os.path.join(TILES, f'{key}.png')
        render(H.world(R2.assemble(ss, ww)), R5.cam(), p, style=Style(**R2.STYLE),
               scale=R6.TILE_SCALE)
        tiles.append((p, cap))
    R4.grid(tiles, f'{OUT}/{NAME}_vs_round6.png', 'Ward 1 front wall: round 6 and round 7',
            'One camera and scale; round 7 rails the tower tops like the wall.', cols=2)
    return 0


if __name__ == '__main__':
    main()
