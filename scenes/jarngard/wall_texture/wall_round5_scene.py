"""Ward 1 front wall, round 5: full renders of D1, D8 and D9 (PROPOSAL, Dec 2026).

From round 4 the user liked D1 (the rail in deepslate) and asked to try D7 (deepslate
buttresses and lantern posts) with the rail as in D4 or the whole top as in D3, and to see
full renders of them. 3D only. Everything is round 4's (wall_round4_scene.py): B1 under the
deepslate, the cell sets, the deepslate swap table, the camera and the lighting.

    python -m blockrender scenes/jarngard/wall_texture/wall_round5_scene.py

    out/wall_round5_d1_full.png     D1: the rail in deepslate (round 4's D1)
    out/wall_round5_d8_full.png     D8: D7's buttresses and posts plus D4's rail; parapet stone
    out/wall_round5_d9_full.png     D9: D7's buttresses plus everything above the diorite (D3)
    out/wall_round5_d1_close.png    the corner tower end and two bays, closer (one per variant)
    out/wall_round5_d8_close.png
    out/wall_round5_d9_close.png
    out/wall_round5_compare.png     D1, D8 and D9 side by side, one scale
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import wall_texture_scene as R1                         # noqa: E402  crop
import wall_round2_scene as R2                          # noqa: E402  site, camera, style, note
import wall_round4_scene as R4                          # noqa: E402  variants, cell sets, grid

from blockrender import render, iso, Style              # noqa: E402
from castlekit import handed as H                       # noqa: E402

OUT = 'out'
NAME = 'wall_round5'
TILES = os.path.join(OUT, '_' + NAME)

FULL_SCALE = 44             # ESTIMATE (view only): px per block, the full renders (round 4: 30)
CLOSE_SCALE = 72            # ESTIMATE (view only): px per block, the tower-end close views
CLOSE_X = (R2.TOWER_BOX[0] - 1, R2.BAY_X[1])   # DERIVED: the corner tower and the two bays next
#                                                to it with their buttresses: x 19..45
CLOSE_Z = R2.TOWER_BOX[3] + 1   # DERIVED: keep the whole tower, cut the ward behind it
TILE_SCALE = R2.TILE_SCALE  # round 2 to 4's tile scale for the compare sheet

VARIANTS = [
    ('d1', R4.variant(R4.rail), 'D1: rail',
     'D1 (round 4): the wall rail in deepslate brick wall; posts, parapet and all else as B1.'),
    ('d8', R4.variant(R4.buttresses, R4.posts, R4.rail), 'D8: buttresses, posts and rail',
     'D8: each buttress, its lantern post and the rail in deepslate; the parapet course stays '
     'stone; diorite quoins kept.'),
    ('d9', R4.variant(R4.buttresses, R4.parapet, R4.rail, R4.posts),
     'D9: buttresses and all above the diorite',
     'D9: each buttress and everything above the diorite corbels (parapet course, rail, posts) '
     'in deepslate; diorite quoins kept.'),
]


def cam():
    return iso('front-left', yaw=R2.YAW, pitch=R2.PITCH)


def full(s, w, key, short, long):
    path = f'{OUT}/{NAME}_{key}_full.png'
    render(H.world(R2.assemble(s, w)), cam(), path, title=f'Round 5, {short}',
           note=R2.note(s, 'PROPOSAL: B1 with ' + long), style=Style(**R2.STYLE),
           scale=FULL_SCALE)
    print('wrote', path)


def close(s, w, key, short):
    path = f'{OUT}/{NAME}_{key}_close.png'
    x0, x1 = CLOSE_X
    shown = R1.crop(R2.assemble(s, w), lambda x, y, z: x0 <= x <= x1 and z <= CLOSE_Z)
    render(H.world(shown), cam(), path, title=f'Round 5, {short}: the corner tower and two bays',
           note=f'World X {s.X(x0)}..{s.X(x1)}; the main views\' low angle, closer.',
           style=Style(**R2.STYLE), scale=CLOSE_SCALE)
    print('wrote', path)


def tile(s, w, key):
    os.makedirs(TILES, exist_ok=True)
    path = os.path.join(TILES, f'{key}.png')
    render(H.world(R2.assemble(s, w)), cam(), path, style=Style(**R2.STYLE), scale=TILE_SCALE)
    return path


def main():
    os.makedirs(OUT, exist_ok=True)
    s = R2.Site()
    tiles = []
    for key, fn, short, long in VARIANTS:
        w = fn(s)
        full(s, w, key, short, long)
        close(s, w, key, short)
        tiles.append((tile(s, w, key), short))
    R4.grid(tiles, f'{OUT}/{NAME}_compare.png', 'Ward 1 front wall, round 5: D1, D8 and D9',
            'Deepslate on B1, one camera and scale; diorite and all else as B1.', cols=3)
    return 0


if __name__ == '__main__':
    main()
