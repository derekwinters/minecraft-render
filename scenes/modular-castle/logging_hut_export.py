"""The logging hut and lumber store as 3D files: Litematica, structure .nbt,
self-contained HTML viewer (phone friendly), OBJ and a placement note, like the
armory's and the stable's sets.

    python scenes/modular-castle/logging_hut_export.py [OUT_DIR]

Writes OUT_DIR/logging_hut.{litematic,nbt,obj,mtl}, logging_hut_viewer.html and
logging_hut_placement.txt (default OUT_DIR out/logging_hut_3d). The files hold
the hut with its basement (floor Y 87, the sunken strip's slab down to Y 84, so
the paste corner is at Y 84), its yards and the module's pad layer (gravel lanes in the 2-block
border at Y 92). The hut is a standalone 16 x 16 plot module, not in ward 1, with
no world site set, so the files are in the MODULE FRAME: X and Z count from the
plot's north-west corner, Y is world Y (ground Y 93). Paste corner = plot corner X,
pad Y - 8 (Y 84 with the pad at Y 92), plot corner Z (PLOT_CORNER in
logging_hut_site.py sets a world corner).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import logging_hut_site as S                      # noqa: E402
from blockrender.export import export             # noqa: E402

FORMATS = ('litematic', 'nbt', 'html', 'obj')
AUTHOR = 'modular-castle'


def frame_note(path, y):
    """Say at the top of the placement note that X and Z are the module frame."""
    with open(path) as f:
        lines = f.read().split('\n')
    lines[1:1] = ['', 'MODULE FRAME, NOT A WORLD SITE: this building is a standalone 16 x 16 plot',
                  'module; it is not in ward 1 and has no world site set. X and Z below count from',
                  'the plot\'s north-west corner; Y is world Y (ground Y 93, pad Y 92). In the world:',
                  f'  paste corner = plot corner X, pad Y - {S.WALK_Y - 1 - y} (Y {y}), plot corner Z.']
    with open(path, 'w') as f:
        f.write('\n'.join(lines))


def main(out='out/logging_hut_3d'):
    w, info, b, own = S.build()
    title = 'Logging hut and lumber store'
    note = (f'{title}: form {b.form_name} in style {S.STYLE}. 16 x 16 plot module (usable 12 x 12) '
            f'(standalone; not in ward 1; no world site set). MODULE FRAME: X, Z from the plot\'s '
            f'north-west corner, so paste at plot corner X, Y {S.WALK_Y + info["cellar"]["low"] - 2}, plot corner Z. '
            f'Walking level Y {S.WALK_Y}, pad top Y '
            f'{S.WALK_Y - 1}. Door side +Z (south); hut body x 2..10, z 2..10 of the module.')
    res = export(w, os.path.join(out, 'logging_hut'), FORMATS, placement=S.placement(),
                 name='logging_hut', author=AUTHOR, title=title, note=note, quiet=True)
    m = res['model']
    if tuple(S.PLOT_CORNER) == (0, 0):
        frame_note(os.path.join(out, 'logging_hut_placement.txt'), m.min[1])
    print(f'{len(m.states)} blocks, paste corner {m.min}, box {m.min}..{m.max}'
          + (f'; NOT EXPORTED {dict(m.unmapped)}' if m.unmapped else ''))
    return res


if __name__ == '__main__':
    main(*(sys.argv[1:2]))
