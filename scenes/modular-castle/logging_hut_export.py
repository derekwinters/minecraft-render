"""The logging hut and lumber store as 3D files: Litematica, structure .nbt,
self-contained HTML viewer (phone friendly), OBJ and a placement note, like the
armory's and the stable's sets.

    python scenes/modular-castle/logging_hut_export.py [OUT_DIR]

Writes OUT_DIR/logging_hut.{litematic,nbt,obj,mtl}, logging_hut_viewer.html and
logging_hut_placement.txt (default OUT_DIR out/logging_hut_3d). The files hold
the hut with its basement (floor Y 87, slab down to Y 85, so the paste corner
is at Y 85), its yards and the module's pad layer (gravel lanes in the 2-block
border at Y 92). The module sits at SITE_CHUNK of logging_hut_site.py
(a PLACEHOLDER: every ward plot is taken); change that constant, or just paste at
the corner you choose, the files are plain blocks.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import logging_hut_site as S                      # noqa: E402
from blockrender.export import export             # noqa: E402

FORMATS = ('litematic', 'nbt', 'html', 'obj')
AUTHOR = 'modular-castle'


def main(out='out/logging_hut_3d'):
    w, info, b, own = S.build()
    X0, Z0 = S.SITE_CHUNK[0] * 16, S.SITE_CHUNK[1] * 16
    title = 'Logging hut and lumber store'
    note = (f'{title}: form {b.form_name} in style {S.STYLE}. 16 x 16 plot module (usable 12 x 12) '
            f'at chunk {S.SITE_CHUNK} (placeholder site), walking level Y {S.WALK_Y}, pad top Y '
            f'{S.WALK_Y - 1}. Door side +Z (south); hut body x 2..10, z 2..10 of the module.')
    res = export(w, os.path.join(out, 'logging_hut'), FORMATS, placement=S.placement(),
                 name='logging_hut', author=AUTHOR, title=title, note=note, quiet=True)
    m = res['model']
    print(f'{len(m.states)} blocks, paste corner {m.min}, box {m.min}..{m.max}'
          + (f'; NOT EXPORTED {dict(m.unmapped)}' if m.unmapped else ''))
    return res


if __name__ == '__main__':
    main(*(sys.argv[1:2]))
