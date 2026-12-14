"""Design 1 (the dormer cottage) in colour and texture options (PROPOSALS; USER: "I like
design 1. Can you show it in a few color/texture options?").

Same massing, footprint, grass ring and yard as exterior_studies.design1 (1.5 storeys,
8 x 6 house + 8 x 2 full-width front porch, two gabled dormers on the shed porch roof, on
the single 16 x 16 farmhouse plot); only the materials change. Each option is a palette in
exterior_studies.D1_PALETTE's keys. Exterior only: a hollow shell, no rooms.

    python -m blockrender scenes/modular-castle/farmhouse_ranch/cottage_palettes.py   (all)
    python scenes/modular-castle/farmhouse_ranch/cottage_palettes.py [base a b c d] [--no-export]

In out/:

    cottage_<opt>_iso_front.png        front (north) and the west side
    cottage_<opt>_iso_rear.png         back (south) and the east side
    cottage_<opt>_elevation_front.png  north elevation with world rulers
    cottage_palettes_front.png         every option side by side, same camera and scale
    cottage_palettes_rear.png          the same from the back
    cottage_3d/<opt>/farmhouse_cottage_<opt>_viewer.html   3D viewer (layer slider)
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
CAP_LINES_H = 140            # ESTIMATE (layout only, px): room for three caption lines per tile
AUTHOR = 'modular-castle'


def P(**changes):
    """A palette: the baseline D1_PALETTE with these materials changed."""
    p = dict(S.D1_PALETTE)
    p.update(changes)
    return p


# Each option: (name, palette, three caption lines: walls / roof and porch / accents).
OPTIONS = {
    # PROPOSAL (baseline, design 1 as shown): spruce board-and-batten, dark-oak roof
    'base': ('Original: spruce and dark oak', P(), [
        'Walls: spruce boards, stripped-spruce battens and trim',
        'Roof: dark oak; porch: birch deck, birch fence posts, oak rails',
        'Mud-brick plinth; oak shutters, dark-oak door']),
    # PROPOSAL A: the classic white farmhouse, in pale oak (USER: "Pale oak would be better
    # for the white farmhouse")
    'a': ('A: White farmhouse', P(
        walls='pale_oak_planks', battens='stripped_pale_oak_log',
        trim='stripped_pale_oak_log', plinth='bricks',
        roof=('dark_oak_stairs', 'dark_oak_planks', 'dark_oak_slab'),
        porch_roof='dark_oak_stairs', porch_deck='spruce_planks', posts='pale_oak_fence',
        railings='pale_oak_fence', steps='spruce_stairs', shutters='oxidized_copper_trapdoor',
        door='dark_oak_door', window_frame='pale_oak_slab', chimney='bricks'), [
        'Walls: pale oak boards, stripped pale-oak battens and trim',
        'Roof: dark oak; porch: spruce deck, pale oak fence posts and rails',
        'Red-brick plinth and chimney; green shutters, dark door']),
    # PROPOSAL B: a red barn-style cottage with white trim
    'b': ('B: Red barn', P(
        walls='red_terracotta', battens='mangrove_planks', trim='stripped_birch_log',
        plinth='mud_bricks', roof=('dark_oak_stairs', 'dark_oak_planks', 'dark_oak_slab'),
        porch_roof='dark_oak_stairs', porch_deck='spruce_planks', posts='birch_fence',
        railings='birch_fence', steps='spruce_stairs', shutters='pale_oak_trapdoor',
        door='pale_oak_door', window_frame='birch_slab', chimney='bricks'), [
        'Walls: red terracotta, darker mangrove battens, white birch trim',
        'Roof: dark oak; porch: spruce deck, birch fence posts and rails',
        'Mud-brick plinth; white (pale-oak) shutters and door']),
    # PROPOSAL C: warm honey oak with a red mangrove roof and spruce trim
    'c': ('C: Honey oak', P(
        walls='oak_planks', battens='stripped_oak_log', trim='stripped_spruce_log',
        plinth='packed_mud',
        roof=('mangrove_stairs', 'mangrove_planks', 'mangrove_slab'),
        porch_roof='mangrove_stairs', porch_deck='spruce_planks', posts='spruce_fence',
        railings='spruce_fence', steps='spruce_stairs', shutters='spruce_trapdoor',
        door='spruce_door', window_frame='spruce_slab', chimney='bricks'), [
        'Walls: oak boards, stripped-oak battens, stripped-spruce trim',
        'Roof: mangrove (red); porch: spruce deck, spruce fence posts and rails',
        'Packed-mud plinth; spruce shutters and door']),
    # PROPOSAL D: a soft-colour cottage, dusty blue with cream trim
    'd': ('D: Dusty blue cottage', P(
        walls='light_blue_terracotta', battens='light_blue_terracotta',
        trim='stripped_birch_log', plinth='bricks',
        roof=('spruce_stairs', 'spruce_planks', 'spruce_slab'),
        porch_roof='spruce_stairs', porch_deck='birch_planks', posts='birch_fence',
        railings='birch_fence', steps='oak_stairs', shutters='pale_oak_trapdoor',
        door='oak_door', window_frame='birch_slab', chimney='bricks'), [
        'Walls: light-blue terracotta, cream birch trim and girt',
        'Roof: spruce; porch: birch deck, birch fence posts and rails',
        'Red-brick plinth and chimney; cream shutters, oak door']),
}


def builder(key):
    name, pal, cap = OPTIONS[key]
    return lambda c: S.design1(c, pal, title=f'Dormer cottage, {name}', materials=cap[0])


def setup(key, wd=None):
    w, wd, c, info, mine = X.assemble(builder(key), wd)
    return X.sub(w, mine), wd, info, mine


def labels(key, info, Q, Y):
    """(front, rear, elevation) labels. Q(x, z, y) = plot cell centre (plot frame)."""
    name, pal, cap = OPTIONS[key]
    t = info['tops']
    hx, hz = info['chimney']
    st = info['stack_top']
    dx, dz = info['door']
    walls, roof, acc = cap
    front = [
        L(walls, Q(3.05, 7, 3.0), 'left'),
        L(f'{roof.split(";")[0]}, ridge Y {Y(info["ridge"])}', Q(4, 9, t[(4, 9)] + 0.6),
          'left'),
        L('Two gabled dormers on the porch roof', Q(6, 6, S.D1_DORMER_WIN_Y + 1), 'left'),
        L('Trim: corner posts and the girt at the upper floor', Q(4, 10.5, S.D1_GIRT_Y + 0.5),
          'left'),
        L(f'Plinth: {pal["plinth"].replace("_", " ")}', Q(3.05, 11, 0.4), 'left'),
        L('Porch: ' + roof.split('porch: ')[1], Q(6, 4, 1.6), 'right'),
        L(f'Shutters: {pal["shutters"].replace("_", " ")}', Q(4, 5.4, 2.5), 'right'),
        L(f'Door: {pal["door"].replace("_", " ")}', Q(dx, dz - 0.4, 2.0), 'right'),
        L(f'Chimney: {pal["chimney"]}', Q(hx, hz, st - 1.5), 'right'),
        L(f'Same yard: path, {pal["railings"].replace("_", " ")} picket, flowers', Q(7.5, 2, 0.3),
          'right'),
    ]
    rear = [
        L('Back door and ground-floor windows', Q(8, 11.4, 2.0), 'left'),
        L(walls, Q(11.55, 10, 4.0), 'left'),
        L(f'Roof: {pal["roof"][0].replace("_stairs", "").replace("_", " ")}, one block past the gables',
          Q(6, 10, t[(6, 10)] + 0.6), 'right'),
        L(f'Chimney: {pal["chimney"]}', Q(hx, hz, st - 0.5), 'left'),
        L(f'Window sills: {pal["window_frame"].replace("_", " ")}', Q(10, 12, 1.75), 'right'),
    ]
    elev = [L('Dormer windows', Q(10, 5, S.D1_DORMER_WIN_Y + 0.5), 'right'),
            L('Porch roof eave', Q(4, 4, S.D1_PORCH_EAVE + 0.5), 'left'),
            L('Picket fence along the lane', Q(3, 2, 0.5), 'left')]
    return front, rear, elev


def views(key):
    alone, wd, info, mine = setup(key)
    g = wd.g
    gx, _, gz, _ = wd.module_box('farmhouse')
    wk = wd.world()
    st = Style(label_size=LABEL_SIZE, label_gap=14)
    title = info['title']
    stem = f'{OUT}/cottage_{key}'

    def Q(x, z, y):
        return (gx + x + 0.5, g + y, gz + z + 0.5)

    def Y(y):
        return y + wk['walk_y']

    front, rear, elev = labels(key, info, Q, Y)
    note = (f'Colour option (PROPOSAL) of exterior design 1, farmhouse plot (single 16 x 16, chunk '
            f'{tuple(wk["chunk"])}), ground Y {wk["walk_y"]}, front faces {wk["facing"]}; '
            f'house 8 x 6 + front porch 8 x 2, 1.5 storeys; {info["n"]} blocks')
    kw = dict(note=note, style=st, compass=wd.rose())
    render(alone, iso('front-left', yaw=YAW), f'{stem}_iso_front.png', labels=front,
           title=f'{title}: front (north) and the west side', scale=ISO_SCALE, **kw)
    render(alone, iso('back-right', yaw=YAW), f'{stem}_iso_rear.png', labels=rear,
           title=f'{title}: back (south) and the east side', scale=ISO_SCALE, **kw)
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


def export_viewer(key, out=os.path.join(OUT, 'cottage_3d')):
    alone, wd, info, mine = setup(key)
    wk = wd.world()
    stem = f'farmhouse_cottage_{key}'
    d = os.path.join(out, key)
    os.makedirs(d, exist_ok=True)
    note = (f'{info["title"]} (exterior colour option, PROPOSAL; hollow shell, no interior), '
            f'farmhouse plot at chunk {wk["chunk"][0]}, {wk["chunk"][1]}, ground Y '
            f'{wk["walk_y"]}, front facing {wk["facing"]}.')
    res = export(alone, os.path.join(d, stem), ('html',), placement=wd.placement(), name=stem,
                 author=AUTHOR, title=info['title'], note=note, quiet=True)
    m = res['model']
    print(f'{info["title"]}: {len(m.states)} blocks ({len(mine)} in the world) -> {d}'
          + (f'; NOT EXPORTED {dict(m.unmapped)}' if m.unmapped else ''))
    return res


def compare(keys=None):
    import ranch_compare as RC
    RC.CAP_H = CAP_LINES_H
    t = f'{OUT}/_cottage_tiles'
    os.makedirs(t, exist_ok=True)
    keys = keys or list(OPTIONS)
    worlds = {k: setup(k)[0] for k in keys}
    for view, label, cam in (('front', 'Front (north) and west side, same camera and scale',
                              iso('front-left', yaw=YAW)),
                             ('rear', 'Back (south) and east side, same camera and scale',
                              iso('back-right', yaw=YAW))):
        tiles = [(OPTIONS[k][0], OPTIONS[k][2],
                  RC.tile(dict(world=worlds[k]), cam, f'{t}/{k}_{view}.png', TILE_SCALE))
                 for k in keys]
        RC.sheet([(label, tiles)],
                 'Dormer cottage (design 1): colour and texture options, same house, plot and yard',
                 f'{OUT}/cottage_palettes_{view}.png')


def main(argv=None):
    args = argv if argv is not None else sys.argv[1:]
    keys = [a for a in args if a in OPTIONS] or list(OPTIONS)
    os.makedirs(OUT, exist_ok=True)
    for k in keys:
        views(k)
        if '--no-export' not in args:
            export_viewer(k)
    if not [a for a in args if a in OPTIONS]:
        compare()


if __name__ == '__main__':
    main()
