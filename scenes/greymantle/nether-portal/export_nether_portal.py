"""The Nether portal hall as 3D files: Litematica schematic, structure .nbt,
a self-contained HTML viewer (layer slider) and a placement note.

    python scenes/greymantle/nether-portal/export_nether_portal.py [OUT_DIR]

Writes OUT_DIR/nether_portal.litematic, nether_portal.nbt,
nether_portal_viewer.html and nether_portal_placement.txt (default OUT_DIR
out/nether_portal_3d). The files hold the hall, the vault under it and the
plot's ground (grass, the andesite door path, the dirt path on the outer
ring), without the render's strip of the neighbours' ground outside the plot.

No site is chosen yet, so the files are in the PLOT FRAME, as the watch
tower's: X and Z count from the plot's north-west corner, the door faces
north (-Z), and Y is world Y with the main floor's walking level at the
ward's Y 93 (pad Y 92). The vault takes the whole 16 x 16 plot and goes down
to its slab at Y 85, so dig the whole plot out to Y 85 (or paste over open
ground) before pasting.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import nether_portal_kit as K                         # noqa: E402
from blockrender.export import export, Placement      # noqa: E402

WALK_Y = 93             # ESTIMATE: world Y of the main floor's walking level (the ward's pad Y 92 + 1);
                        # no site chosen yet
PLOT_CORNER = (0, 0)    # ESTIMATE: world X, Z of the plot's north-west corner; (0, 0) = plot frame
FORMATS = ('litematic', 'nbt', 'html')
AUTHOR = 'modular-castle'


def frame_note(path, y):
    """Say at the top of the placement note that X and Z are the plot frame."""
    with open(path) as f:
        lines = f.read().split('\n')
    lines[1:1] = ['', 'PLOT FRAME, NOT A WORLD SITE: no site is chosen for the portal hall yet. X and Z',
                  'below count from the 16 x 16 plot\'s north-west corner; the door faces north (-Z).',
                  f'Y is world Y (main floor walking level Y {WALK_Y}, pad Y {WALK_Y - 1}; vault walking',
                  f'level Y {WALK_Y + K.VB}). The vault is below ground under the whole plot: dig the',
                  f'whole {K.PLOT} x {K.PLOT} plot out to Y {y} first. In the world:',
                  f'  paste corner = plot corner X, Y {y}, plot corner Z.']
    with open(path, 'w') as f:
        f.write('\n'.join(lines))


def main(out='out/nether_portal_3d'):
    w, _ = K.build(context=False)
    title = 'Nether portal hall'
    note = (f'{title}: a cross-gabled greymantle stone hall on one {K.PLOT} x {K.PLOT} plot whose taller '
            f'portal bay houses a working Nether portal ({K.PORTAL_IN_W} x {K.PORTAL_IN_H} inside a '
            f'{K.FRAME_W} x {K.FRAME_H} obsidian frame, on a one-step blackstone dais under a pointed '
            f'blackstone arch) on its main floor, and below it, under the whole plot, a '
            f'{K.VX1 - K.VX0 - 1} x {K.VZ1 - K.VZ0 - 1} storage vault for Nether materials reached by a '
            f'{K.STAIR_TREADS}-tread stair. PLOT FRAME: X, Z from the plot\'s north-west corner, door to '
            f'the north. Main floor Y {WALK_Y}, vault floor Y {WALK_Y + K.VB}. '
            'Design proposal: every size is an estimate.')
    res = export(w, os.path.join(out, 'nether_portal'), FORMATS,
                 placement=Placement(offset=(PLOT_CORNER[0], WALK_Y, PLOT_CORNER[1])),
                 name='nether_portal', author=AUTHOR, title=title, note=note, quiet=True)
    m = res['model']
    if tuple(PLOT_CORNER) == (0, 0):
        frame_note(os.path.join(out, 'nether_portal_placement.txt'), m.min[1])
    print(f'{len(w)} world blocks, {len(m.states)} exported, paste corner {m.min}, box {m.min}..{m.max}'
          + (f'; NOT EXPORTED {dict(m.unmapped)}' if m.unmapped else ''))
    return res


if __name__ == '__main__':
    main(*(sys.argv[1:2]))
