"""Färgargården, the whole dye ward, as 3D files: Litematica schematic, structure .nbt (in tiles),
a self-contained HTML viewer and a placement note, plus two check renders.

    python scenes/jarngard/ward_dye/export_ward_dye.py [OUT_DIR]

Writes OUT_DIR/ward_dye.litematic, ward_dye*.nbt, ward_dye_viewer.html and ward_dye_placement.txt
(default OUT_DIR out/ward_dye), and out/ward_dye_export_iso.png and out/ward_dye_export_vaults.png.
The build is ward_dye_kit.build() as the ward renders draw it (layout v5): the curtain with the
wall gate in its right side, the corner towers, the lanes, the dye garden, the sheep pens with
their locks, the Kiln house, the yard and the Dyehouse with their standard chunk vaults.

The ward has no confirmed site in Järngård (USER), so the files are in the ward's own design
frame, not mirrored: +X is design x (toward the gate side), +Z is design z (toward the pens),
moved so the front-left corner tower's outer corner (design x -5, z -5) is X 0, Z 0; Y is world
Y (walking level Y 93). That is the world's frame if the ward joins ward 1's east side; on its
west side the frame would have to be mirrored (README: orientation).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import ward_dye_kit as K                                    # noqa: E402
from blockrender import World, render, iso, Style           # noqa: E402
from blockrender.export import export, Placement            # noqa: E402
from castlekit import handed as H                           # noqa: E402  (the path set by the kit)
from castlekit.handed import L                              # noqa: E402  label points mirrored

NAME = 'ward_dye'
FORMATS = ('litematic', 'nbt', 'html')   # as the Dyehouse and Kiln house exports (no OBJ)
AUTHOR = 'modular-castle'
WALK_Y = 93                 # USER (Järngård): walking level Y 93
VAULT_DEPTH = 6             # CODE (standard vault): its hall walks at g-6, Y 87
CORNER = 'corner_fl'        # FILE: the front-left corner tower (design x and z low); its outer corner is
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
    gx = sorted({x for x, z in res['info']['gate']})
    gz = sorted({z for x, z in res['info']['gate']})
    return [
        '',
        'NO CONFIRMED SITE: which side of ward 1 Färgargården joins is not confirmed (USER), so X and Z',
        'below are the ward\'s own design frame, NOT MIRRORED: +X runs from the shared wall (design x 0',
        'side) to the gate side (x 48), +Z from the garden (front, z 0) to the pens (back, z 63).',
        f'X 0, Z 0 is the outer corner of the front-left corner tower (design x {cx}, z {cz}; the files add',
        f'{dx} to x and {dz} to z). Placed as is, +X is east and +Z south: that fits the ward on ward 1\'s',
        'EAST side (the gate facing east, the garden north). On ward 1\'s west side the build would have',
        'to be mirrored east-west, and these files do not do that.',
        f'Size {size[0]} x {size[1]} x {size[2]} (along X x height x along Z), {len(model.states)} blocks.',
        f'Paste corner (the box\'s minimum, Litematica origin): X {lo[0]}, Y {lo[1]}, Z {lo[2]}, counted from that corner.',
        f'Gate: a wall gate through the right (x 48) curtain, X {gx[0] + dx}..{gx[-1] + dx}, Z {gz[0] + dz}..{gz[-1] + dz} from that',
        'corner (design x 46..49, z 30..33), on the lane between the middle row and the pens.',
        'Shared wall: the left curtain (design x -2..1) and its two corner towers stand where ward 1\'s',
        'wall stands if the wards share it; leave them out of the paste there (the left curtain is plain).',
        f'Levels: walking level Y {WALK_Y} (the grass at Y {WALK_Y - 1}). The cellars are three standard chunk',
        'vaults on the middle row: one under the Kiln house (plot (0, 1)) and two side by side under the',
        f'yard and the Dyehouse (plots (1, 1) and (2, 1)), walking level Y {WALK_Y - VAULT_DEPTH}; their floor slab',
        f'is the lowest row of the build, Y {lo[1]}. Dig the three middle-row chunks out to that row first.',
        f'Place by hand (entities, not in the files): {hand}.',
    ]


def check_views(res, out='out'):
    """Two check renders of the exported build, world-true for the files as placed (the design
    frame mirrored in x for the view only, castlekit/handed.py): the whole ward, and its vault level."""
    w, g = res['world'], res['g']
    (dx, dz), (cx, cz) = frame(res)
    st = Style(label_size=LABEL_SIZE, label_gap=12, glow=0.3)
    rose = H.rose(res['wd'].rose())
    lo_z = min(p[2] for p in w.blocks)
    lo_y = min(p[1] for p in w.blocks)
    lo_x = min(p[0] for p in w.blocks)
    gate = res['info']['gate']
    corner = L(f'Reference corner: the front-left tower\'s outer corner, X 0, Z 0 (design x {cx}, z {cz})',
               (cx, g, cz), 'right')
    render(H.world(w), iso('front-left'), f'{out}/ward_dye_export_iso.png', scale=VIEW_SCALE, style=st,
           title='Färgargården as exported: the whole ward in one build (ward_dye.litematic), the frame as placed',
           note=(f'Everything in the files: curtain with its wall gate, corner towers, lanes, garden, pens, Kiln house, '
                 f'yard, Dyehouse and their vaults.\nPaste corner X {lo_x + dx}, Y {lo_y + WALK_Y - g}, Z {lo_z + dz} '
                 f'from the reference corner; walking level Y {WALK_Y}. Compass: placed as is (east of ward 1).'),
           compass=rose,
           labels=[corner,
                   L('Gate: wall gate in the right (x 48) side', (gate[-1][0] + 1, g + 2, gate[-1][1] + 0.5), 'left'),
                   L('Dyehouse', (39, g + 8, 24), 'left'),
                   L('Kiln house', (8, g + 6, 22), 'right'),
                   L('Sheep pens (16, two rows of 8)', (36, g, 52), 'left'),
                   L('Shared wall (plain): left out where ward 1\'s wall stands', (-2, g + 6, 40), 'right')])
    under = World()
    for p, b in w.blocks.items():
        if p[1] <= g - 3:
            under.blocks[p] = b
    render(H.world(under), iso('front-left', pitch=50), f'{out}/ward_dye_export_vaults.png', scale=VIEW_SCALE,
           style=st, compass=rose,
           title=f'Färgargården as exported: the vault level (everything above Y {WALK_Y - 3} taken off)',
           note=(f'The three standard chunk vaults in the files, all on the middle row: the Kiln house\'s, and the '
                 f'Dyehouse\'s two side by side under the yard and the house; the curtain and tower foundations stop '
                 f'at Y {WALK_Y - 1}.\nTheir floor slab, Y {lo_y + WALK_Y - g}, is the lowest row of the build.'),
           labels=[L('Dyehouse vault, plot (2, 1)', (40, g - 4, 24), 'left'),
                   L('Second Dyehouse vault, under the yard (1, 1)', (24, g - 4, 24), 'left'),
                   L('Joined hall under the lane', (31.5, g - 6, 20), 'left'),
                   L('Kiln house vault, plot (0, 1)', (8, g - 4, 24), 'right')])


def main(out='out/' + NAME):
    res = K.build()
    place = placement(res)
    res_files = export(res['world'], os.path.join(out, NAME), FORMATS, placement=place, name=NAME,
                       author=AUTHOR, title='Färgargården, the dye ward (whole ward)',
                       note=('Greymantle dye ward Färgargården, 3 x 4 plots (layout v5), the whole ward with the '
                             'Kiln house, the Dyehouse and their standard chunk vaults. No confirmed site: the design '
                             'frame unmirrored, X, Z from the front-left outer corner; the gate in the +X side; '
                             'walking level Y 93.'),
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
