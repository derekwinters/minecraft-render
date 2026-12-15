"""Renders, comparison sheets and 3D viewers of the four farmhouse EXTERIOR studies
(exterior_studies.py; PROPOSALS, exterior only):

    python -m blockrender scenes/modular-castle/farmhouse_ranch/exterior_views.py      (everything)
    python scenes/modular-castle/farmhouse_ranch/exterior_views.py [1 2 3 4] [--no-export]

In out/:

    exterior_d<N>_iso_front.png        front (north) and the west side
    exterior_d<N>_iso_rear.png         back (south) and the east side
    exterior_d<N>_elevation_front.png  north elevation with world rulers
    exterior_compare_front.png         all four (and the current farmhouse) from the front,
                                       same camera and scale
    exterior_compare_rear.png          the same from the back
    exterior_3d/design_<N>/farmhouse_exterior_d<N>_viewer.html   3D viewer (layer slider)
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import exterior_kit as X                                 # noqa: E402
import exterior_studies as S                             # noqa: E402
from blockrender import render, iso, ortho, L, Style    # noqa: E402
from blockrender.export import export                   # noqa: E402

OUT = 'out'
LABEL_SIZE = 28              # ESTIMATE (view only): label font px
ISO_SCALE = 56               # ESTIMATE (view only): px per block, isometric views
ELEV_SCALE = 76              # ESTIMATE (view only): px per block, elevation
TILE_SCALE = 34              # ESTIMATE (view only): px per block, every comparison tile
YAW = 35                     # ESTIMATE (view only): turn toward the front face
AUTHOR = 'modular-castle'


def setup(key, wd=None):
    w, wd, c, info, mine = X.assemble(S.DESIGNS[key], wd)
    return X.sub(w, mine), wd, info, mine, w


def labels(key, info, Q, Y):
    """(front, rear, elevation) labels of one design. Q(x, z, y) = plot cell centre."""
    F = X.FLOOR
    M = info['M']
    t = info['tops']
    ridge = info['ridge']
    hx, hz = info['chimney']
    st = info['stack_top']
    dx, dz = info['door']
    ring = L(f'Grass ring, at least {X.GRASS_RING} blocks, inside the 2-block lane border',
             Q(2, 12, -0.5), 'left')
    if key == 1:
        front = [
            L('Two gabled dormers light the half storey', Q(6, 6, S.D1_DORMER_WIN_Y + 1), 'left'),
            L(f'Dark-oak shingle roof, ridge Y {Y(ridge)}', Q(4, 9, t[(4, 9)] + 0.6), 'left'),
            L('Spruce board-and-batten walls (stripped-spruce battens)', Q(4, 8, 3.0), 'left'),
            L('Stripped-spruce girt at the upper floor', Q(4, 10.5, S.D1_GIRT_Y + 0.5), 'left'),
            L('Mud-brick plinth, one step up', Q(4, 11, 0.5), 'left'),
            L('Full-width front porch, 2 deep: birch deck, oak fence posts', Q(6, 4.5, 1.2), 'right'),
            L('Shed porch roof, lanterns, two rockers', Q(9, 4, S.D1_PORCH_EAVE + 0.6), 'right'),
            L('Dark-oak door, oak shutters', Q(dx, dz - 0.4, 2.0), 'right'),
            L('Brick chimney', Q(hx, hz, st - 1.5), 'right'),
            L('Path, picket fence, flowers and bushes', Q(7.5, 2, 0.3), 'right'),
        ]
        rear = [
            L('Back door and ground-floor windows', Q(8, 11.4, 2.0), 'left'),
            L('Gable-end windows: ground floor and half storey', Q(11.4, 8.5, 7.0), 'right'),
            L('Roof runs one block past the gables', Q(12, 12, t[(12, 12)] + 0.5), 'right'),
            L('Chimney with a hidden campfire (smoke only)', Q(hx, hz, st - 0.5), 'left'),
            L('Bushes and flowers in the grass ring', Q(12, 12, 0.5), 'right'),
        ]
        elev = [L('Dormer windows', Q(9, 6, S.D1_DORMER_WIN_Y + 1), 'right'),
                L('Porch roof eave', Q(4, 4, S.D1_PORCH_EAVE + 0.5), 'left'),
                L('Picket fence along the lane', Q(3, 2, 0.5), 'left')]
    elif key == 2:
        front = [
            L('Main block gable to the road, two storeys', Q(6, 5, S.D2_WALL_TOP + 1.5), 'left'),
            L(f'Spruce shingle roof (not brick), ridge Y {Y(ridge)}', Q(4, 9, t[(4, 9)] + 0.6), 'left'),
            L('Red brick walls, corners and plinth', Q(4, 9, 3.0), 'left'),
            L('Calcite lintels, brick sills, dark-oak shutters', Q(3.55, 10, S.D2_BAND_Y + 3.5), 'left'),
            L('Portico: birch posts, spruce gable roof', Q(7, 3, 3.0), 'right'),
            L('One-storey side wing (kitchen)', Q(10, 7, 3.0), 'right'),
            L('Brick chimney on the ridge', Q(hx, hz, st - 1.5), 'right'),
            L('Path, picket fence, flower beds', Q(6, 2, 0.3), 'right'),
        ]
        rear = [
            L('Side wing: gable roof, door and step on the east end', Q(12, 10, 2.0), 'right'),
            L('Upper windows over the wing roof', Q(8.4, 10, S.D2_BAND_Y + 2.0), 'left'),
            L('Back windows on both floors', Q(5, 11.4, 3.0), 'left'),
            L('Attic and roof overhang at the back gable', Q(6, 12, S.D2_WALL_TOP + 2.0), 'left'),
            L('Chimney with a hidden campfire (smoke only)', Q(hx, hz, st - 0.5), 'right'),
        ]
        elev = [L('Attic light in the gable', Q(6, 5, S.D2_WALL_TOP + 1.5), 'right'),
                L('Portico', Q(5, 3, S.D2_PORTICO_ROOF_Y + 0.5), 'left'),
                L('Side wing (one storey)', Q(11, 7, 3.0), 'right')]
    elif key == 3:
        rz = S.D3_RIDGE_Z
        front = [
            L('Two full storeys at the front', Q(11, 6, 7.0), 'right'),
            L(f'Mangrove roof, ridge Y {Y(ridge)}', Q(10, 7, t[(10, 7)] + 0.6), 'right'),
            L('Saltbox: long back slope down to one storey', Q(6, 10, t[(6, 10)] + 0.6), 'left'),
            L('White walls, stripped-spruce corners and girt', Q(6, 7.5, 6.5), 'left'),
            L('Wraparound porch round the north-west corner', Q(4, 6, 1.2), 'left'),
            L('Hipped porch roof, spruce posts and rails', Q(4, 4, S.D3_PORCH_EAVE + 0.4), 'left'),
            L('Central brick chimney (2 wide)', Q(8.5, rz, st - 1.5), 'right'),
            L('Front door, steps and path', Q(9, 3, 0.5), 'right'),
            L('Flowering bush and flower beds', Q(3, 4, 0.5), 'left'),
        ]
        rear = [
            L('Lean-to back: one storey under the long slope', Q(9, 11.4, 3.0), 'left'),
            L('Back eave low over the garden', Q(8, 12, t[(8, 12)] + 0.5), 'left'),
            L('East side shows the saltbox profile', Q(11.4, 8, 6.5), 'right'),
            L('Green (oxidised copper) shutters', Q(12, 6, 2.5), 'left'),
            L('Chimney with a hidden campfire (smoke only)', Q(9, rz, st - 0.5), 'right'),
            L('Low spruce fence along the back of the yard', Q(10, 13, 0.5), 'right'),
        ]
        elev = [L('Short front slope: the ridge is one block behind the front wall',
                  Q(11, 5, t[(11, 5)] + 0.5), 'right'),
                L('Wraparound porch, hipped corner', Q(4, 4, S.D3_PORCH_EAVE + 0.5), 'left')]
    else:
        front = [
            L('Front-gabled wing crosses the main block (T)', Q(6, 3.55, 8.5), 'left'),
            L(f'Acacia roof, both ridges at Y {Y(ridge)}', Q(4, 9, t[(4, 9)] + 0.6), 'left'),
            L('Oak plank upper storey, dark-oak studs and beam', Q(5, 4, 7.5), 'left'),
            L('Mud-brick ground storey on a packed-mud plinth', Q(5, 4, 2.0), 'left'),
            L('Tall stair window, gable light over it', Q(7, 3.55, 7.5), 'right'),
            L('Side porch: door in the wing, shed roof, steps east', Q(11, 5, 2.0), 'right'),
            L('Spruce shutters, mud-brick sills', Q(8, 3.6, 3.0), 'right'),
            L('Mud-brick chimney', Q(hx, hz, st - 1.5), 'right'),
            L('Flower bed across the wing front', Q(5, 3, 0.4), 'left'),
            L('Path from the lane to the porch steps', Q(12, 3, 0.1), 'right'),
        ]
        rear = [
            L('Main block: side gables, two storeys', Q(10.4, 9, 7.5), 'right'),
            L('Back windows on both floors', Q(7, 11.4, 3.0), 'left'),
            L('Front wing roof beyond, crossing the main ridge', Q(7, 4, t[(7, 4)] + 0.6), 'left'),
            L('Chimney with a hidden campfire (smoke only)', Q(hx, hz, st - 0.5), 'right'),
            L('Fence and bushes in the grass ring', Q(12.5, 7, 0.5), 'right'),
        ]
        elev = [L('Front wing gable', Q(7, 4, S.D4_WALL_TOP + 2.5), 'left'),
                L('Side porch', Q(11, 4, S.D4_PORCH_EAVE + 0.5), 'right'),
                L('Timber upper storey on mud brick', Q(5, 4, S.D4_BEAM_Y + 0.5), 'left')]
    front.append(ring)
    return front, rear, elev


def caption(info):
    bw, bd = info['body']
    fp = f'house {bw} x {bd}'
    if info.get('body_note'):
        fp += f' ({info["body_note"]})'
    return [f'{fp} + {info["porch"]}; {info["storeys"]}', info['materials']]


def views(key):
    alone, wd, info, mine, w = setup(key)
    g = wd.g
    gx, _, gz, _ = wd.module_box('farmhouse')
    wk = wd.world()
    st = Style(label_size=LABEL_SIZE, label_gap=14)
    title = info['title']
    stem = f'{OUT}/exterior_d{key}'

    def Q(x, z, y):
        return (gx + x + 0.5, g + y, gz + z + 0.5)

    def Y(y):                                            # plot row y -> world Y
        return y + wk['walk_y']

    front, rear, elev = labels(key, info, Q, Y)
    note = (f'Exterior study (PROPOSAL), farmhouse plot (single 16 x 16, chunk '
            f'{tuple(wk["chunk"])}), ground Y {wk["walk_y"]}, front faces {wk["facing"]}; '
            f'{caption(info)[0]}; {info["n"]} blocks')
    kw = dict(note=note, style=st, compass=wd.rose())
    render(alone, iso('front-left', yaw=YAW), f'{stem}_iso_front.png', labels=front,
           title=f'{title}: front (north) and the west side', scale=ISO_SCALE, **kw)
    render(alone, iso('back-right', yaw=YAW), f'{stem}_iso_rear.png', labels=rear,
           title=f'{title}: back (south) and the east side', scale=ISO_SCALE, **kw)
    ex0, ex1, ez0, ez1 = info['extent']
    rx, rz = min((k for k, v in info['tops'].items() if v == info['ridge']),
                 key=lambda k: (k[1], -k[0]))
    dx, dz = info['door']
    elev = [L(f'Ridge Y {Y(info["ridge"])}', Q(rx, rz, info['ridge'] + 0.5), 'right'),
            L(f'Ground floor Y {Y(X.FLOOR)}, one step above the yard (Y {Y(0)})',
              Q(dx, dz, X.FLOOR + 0.1), 'right')] + elev
    render(alone, ortho('front'), f'{stem}_elevation_front.png', labels=elev,
           title=f'{title}: north elevation', scale=ELEV_SCALE, ruler=True,
           ruler_hmap=lambda x: wd.xz(x, 0)[0], ruler_vmap=lambda y: y + wd.dy(),
           ruler_hfmt=lambda v: str(wd.xz(v, 0)[0]) if wd.xz(v, 0)[0] % 5 == 0 else '',
           ruler_htitle='X (world)', ruler_vtitle='Y (world)', **kw)
    return info


def export_viewer(key, out=os.path.join(OUT, 'exterior_3d')):
    alone, wd, info, mine, w = setup(key)
    wk = wd.world()
    stem = f'farmhouse_exterior_d{key}'
    d = os.path.join(out, f'design_{key}')
    os.makedirs(d, exist_ok=True)
    note = (f'{info["title"]} (exterior study, PROPOSAL; hollow shell, no interior), farmhouse '
            f'plot at chunk {wk["chunk"][0]}, {wk["chunk"][1]}, ground Y {wk["walk_y"]}, '
            f'front facing {wk["facing"]}.')
    res = export(alone, os.path.join(d, stem), ('html',), placement=wd.placement(), name=stem,
                 author=AUTHOR, title=info['title'], note=note, quiet=True)
    m = res['model']
    print(f'{info["title"]}: {len(m.states)} blocks ({len(mine)} in the world) -> {d}'
          + (f'; NOT EXPORTED {dict(m.unmapped)}' if m.unmapped else ''))
    return res


def compare():
    import ranch_compare as RC
    t = f'{OUT}/_exterior_tiles'
    os.makedirs(t, exist_ok=True)
    items = []
    try:
        cur = RC.current()
        items.append(('cur', 'current (12x12)', ['12 x 12 house, two storeys + basement (PR 21)',
                                                  'Stone bricks, cobblestone, deepslate roof'],
                      cur['world']))
    except Exception as e:                               # the reference column is optional
        print('current farmhouse not drawn:', e)
    for k in S.DESIGNS:
        alone, wd, info, mine, w = setup(k)
        items.append((k, info['title'], caption(info), alone))
    rows = []
    for view, label, cam in (('front', 'Front (north) and west side, same camera and scale',
                              iso('front-left', yaw=YAW)),
                             ('rear', 'Back (south) and east side, same camera and scale',
                              iso('back-right', yaw=YAW))):
        tiles = []
        for k, title, cap, world in items:
            p = f'{t}/{k}_{view}.png'
            tiles.append((title, cap, RC.tile(dict(world=world), cam, p, TILE_SCALE)))
        RC.sheet([(label, tiles)],
                 'Farmhouse exterior studies: four modified two-storey designs on one plot '
                 '(grass ring of 2+ all round)',
                 f'{OUT}/exterior_compare_{view}.png')
        rows.append(tiles)


def main(argv=None):
    args = argv if argv is not None else sys.argv[1:]
    keys = [int(a) for a in args if a.isdigit()] or list(S.DESIGNS)
    os.makedirs(OUT, exist_ok=True)
    for k in keys:
        views(k)
        if '--no-export' not in args:
            export_viewer(k)
    if not [a for a in args if a.isdigit()]:
        compare()


if __name__ == '__main__':
    main()
