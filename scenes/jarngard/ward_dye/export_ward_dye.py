"""Färgargården, the whole dye ward, as 3D files: Litematica schematic, structure .nbt (in tiles),
a self-contained HTML viewer and a placement note, plus two check renders.

    python scenes/jarngard/ward_dye/export_ward_dye.py [OUT_DIR]

Writes OUT_DIR/ward_dye.litematic, ward_dye*.nbt, ward_dye_viewer.html and ward_dye_placement.txt
(default OUT_DIR out/ward_dye), and out/ward_dye_export_iso.png and out/ward_dye_export_vaults.png.
The build is ward_dye_kit.build() as the ward renders draw it: the curtain, the corner towers
and the gatehouse, the lanes, the dye garden, the sheep pens with their locks, the Dyehouse
and the Kiln house with their standard chunk vaults.

The ward has no site in Järngård yet (USER), so the files are in the ward's own design frame,
moved so the front-left (north-west) corner tower's outer corner is X 0, Z 0. The gate faces
north (-Z), as in ward 1; Y is world Y (walking level Y 93).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import ward_dye_kit as K                                    # noqa: E402
from blockrender import World, render, iso, L, Style        # noqa: E402
from blockrender.export import export, Placement            # noqa: E402

NAME = 'ward_dye'
FORMATS = ('litematic', 'nbt', 'html')   # as the Dyehouse and Kiln house exports (no OBJ)
AUTHOR = 'modular-castle'
WALK_Y = 93                 # USER (Järngård): walking level Y 93
VAULT_DEPTH = 6             # CODE (standard vault): its hall walks at g-6, Y 87
CORNER = 'corner_fl'        # FILE: the front-left (north-west) corner tower; its outer corner is
#                             the reference point for the paste corner (no site chosen, USER)
VIEW_SCALE = 14             # ESTIMATE (view only): px per block in the check renders
LABEL_SIZE = 24             # ESTIMATE (view only)


def frame(res):
    """(dx, dz) moving the design frame so the front-left tower's outer corner is (0, 0), and
    that corner in the design frame."""
    cells = res['own'][CORNER]
    x0, z0 = min(p[0] for p in cells), min(p[2] for p in cells)
    return (-x0, -z0), (x0, z0)


def placement(res):
    (dx, dz), _ = frame(res)
    return Placement(offset=(dx, WALK_Y - res['g'], dz))


def note_lines(res, model, unmapped):
    g, dy = res['g'], WALK_Y - res['g']
    (dx, dz), (cx, cz) = frame(res)
    lo, hi = model.min, model.max
    size = tuple(b - a + 1 for a, b in zip(lo, hi))
    by, sheep = {}, 0
    for k, n in unmapped.items():
        k = k.split(' ')[0]
        if k.endswith('sheep'):
            sheep += n
        else:
            by[k] = n
    hand = [f'{n} {k.replace("_", " ")}s' for k, n in sorted(by.items())]
    if sheep:
        hand.append(f'{sheep} sheep ({sheep // 16} of each of the 16 colours, one colour per pen)')
    hand = ', '.join(hand)
    return [
        '',
        'NO WORLD SITE YET: Färgargården has no place in Järngård (USER), so X and Z below count from',
        f'the ward\'s front-left (north-west) outer corner: the outer corner of the front-left corner',
        f'tower, X 0, Z 0. The gate faces north (-Z), as in ward 1; +X is east, +Z south into the ward.',
        f'In the ward\'s design frame that corner is x {cx}, z {cz} (the files add {dx} to x and {dz} to z).',
        f'Size {size[0]} x {size[1]} x {size[2]} (east-west x height x north-south), {len(model.states)} blocks.',
        f'Paste corner (the box\'s minimum, Litematica origin): X {lo[0]}, Y {lo[1]}, Z {lo[2]}, counted from'
        f' that corner{" (the gatehouse stands " + str(-lo[2]) + (" block" if lo[2] == -1 else " blocks") + " out in front of the corner towers)" if lo[2] < 0 else ""}.',
        f'Levels: walking level Y {WALK_Y} (the grass at Y {WALK_Y - 1}). The cellars are three standard chunk',
        'vaults on the east column: two under the Dyehouse and its yard (plots (2, 1) and (2, 2)) and one',
        f'under the Kiln house (plot (2, 3)), walking level Y {WALK_Y - VAULT_DEPTH}; their floor slab is the lowest row',
        f'of the build, Y {lo[1]}.',
        'Dig those three chunks out to that row before pasting.',
        f'Place by hand (entities, not in the files): {hand}.',
    ]


def check_views(res, out='out'):
    """Two check renders of the exported build: the whole ward, and its vault level."""
    w, g = res['world'], res['g']
    (dx, dz), (cx, cz) = frame(res)
    st = Style(label_size=LABEL_SIZE, label_gap=12, glow=0.3)
    lo_z = min(p[2] for p in w.blocks)
    lo_y = min(p[1] for p in w.blocks)
    lo_x = min(p[0] for p in w.blocks)
    corner = L(f'Reference corner: the front-left tower\'s outer corner, X 0, Z 0 (design x {cx}, z {cz})',
               (cx, g, cz), 'left')
    render(w, iso('front-right'), f'{out}/ward_dye_export_iso.png', scale=VIEW_SCALE, style=st,
           title='Färgargården as exported: the whole ward in one build (ward_dye.litematic)',
           note=(f'Everything in the files: curtain, corner towers, gatehouse, lanes, garden, pens, Dyehouse, '
                 f'Kiln house and their vaults. Gate to the north.\nPaste corner X {lo_x + dx}, '
                 f'Y {lo_y + WALK_Y - g}, Z {lo_z + dz} from the reference corner; walking level Y {WALK_Y}.'),
           labels=[corner,
                   L('Gatehouse (faces north)', (24, g + 8, lo_z), 'left'),
                   L('Dyehouse', (39, g + 8, 24), 'right'),
                   L('Kiln house', (39, g + 6, 54), 'right'),
                   L('Sheep pens (16, two rows of 8)', (6, g, 30), 'left')])
    under = World()
    for p, b in w.blocks.items():
        if p[1] <= g - 3:
            under.blocks[p] = b
    render(under, iso('front-right', pitch=50), f'{out}/ward_dye_export_vaults.png', scale=VIEW_SCALE, style=st,
           title=f'Färgargården as exported: the vault level (everything above Y {WALK_Y - 3} taken off)',
           note=(f'The three standard chunk vaults in the files: two under the Dyehouse and its yard, one under '
                 f'the Kiln house; the curtain and tower foundations stop at Y {WALK_Y - 1}.\n'
                 f'Their floor slab, Y {lo_y + WALK_Y - g}, is the lowest row of the build.'),
           labels=[L('Dyehouse vault, plot (2, 1)', (40, g - 4, 24), 'right'),
                   L('Second Dyehouse vault, under the yard (2, 2)', (40, g - 4, 40), 'right'),
                   L('Kiln house vault, plot (2, 3)', (40, g - 4, 56), 'right')])


def main(out='out/' + NAME):
    res = K.build()
    place = placement(res)
    res_files = export(res['world'], os.path.join(out, NAME), FORMATS, placement=place, name=NAME,
                       author=AUTHOR, title='Färgargården, the dye ward (whole ward)',
                       note=('Greymantle dye ward Färgargården, 3 x 4 plots, the whole ward with the Dyehouse, '
                             'the Kiln house and their standard chunk vaults. No site yet: X, Z from the '
                             'front-left (north-west) outer corner; gate to the north; walking level Y 93.'),
                       quiet=True)
    m = res_files['model']
    txt = os.path.join(out, NAME + '_placement.txt')
    with open(txt, encoding='utf-8') as f:
        lines = f.read().split('\n')
    lines[1:1] = note_lines(res, m, dict(m.unmapped))
    with open(txt, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))
    check_views(res)
    print(f'{len(res["world"].blocks)} world blocks, {len(m.states)} exported, paste corner {m.min}, '
          f'box {m.min}..{m.max}' + (f'; NOT EXPORTED {dict(m.unmapped)}' if m.unmapped else ''))
    return res_files


if __name__ == '__main__':
    main(*sys.argv[1:2])
