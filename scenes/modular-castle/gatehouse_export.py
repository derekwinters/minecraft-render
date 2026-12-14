"""Gatehouse (v2) as 3D files in Derek's world coordinates: Litematica
schematic, vanilla structure .nbt, interactive HTML viewer and OBJ.

    python scenes/modular-castle/gatehouse_export.py [OUT_DIR]

Two exports, both from gatehouse_guide.build() (nothing re-implemented):
  gatehouse.*               foundation pad + gatehouse only
  gatehouse_with_curtain.*  the same plus the curtain stubs either side
World mapping from gatehouse_world.py (GATEHOUSE_WALK_Y / GATEHOUSE_FACING).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
os.environ.setdefault('GATEHOUSE_WALK_Y', '93')   # USER: "y93 is my current ground level"

import gatehouse_guide as GG                     # noqa: E402
import gatehouse_world as GW                     # noqa: E402
from blockrender import World                    # noqa: E402
from blockrender.export import export, Placement  # noqa: E402

OUT = sys.argv[1] if len(sys.argv) > 1 else 'out/gatehouse_3d'
FORMATS = ('litematic', 'nbt', 'html', 'obj')
AUTHOR = 'modular-castle'


def placement():
    """blockrender Placement equal to gatehouse_world's design -> world map."""
    pl = Placement(rotate=GW.QUARTER)
    x0, z0 = 60, 20                                   # any design cell
    X, Z = GW.xz(x0, z0)
    px, _, pz = pl.pos(x0, 0, z0)
    pl = Placement(offset=(X - px, GW.DY, Z - pz), rotate=GW.QUARTER)
    return pl


def main():
    w, gate, cur, info, ground = GG.build()
    pl = placement()
    for (x, y, z) in w.blocks:                        # the two maps must agree everywhere
        X, Y, Z = pl.pos(x, y, z)
        assert (X, Z) == GW.xz(x, z) and Y == GW.Y(y), (x, y, z)
    alone = World()
    alone.blocks = {p: w.blocks[p] for p in gate}
    note = (f'Modular castle gatehouse v2, {GW.summary()}. Walking level Y {GW.WALK_Y}, '
            f'foundation pad top Y {GW.WALK_Y - 1}.')
    r1 = export(alone, os.path.join(OUT, 'gatehouse'), FORMATS, placement=pl,
                name='gatehouse', author=AUTHOR, title='Gatehouse (v2)', note=note)
    r2 = export(w, os.path.join(OUT, 'gatehouse_with_curtain'), FORMATS, placement=pl,
                name='gatehouse_with_curtain', author=AUTHOR,
                title='Gatehouse (v2) with curtain stubs', note=note + ' Curtain stubs for context.')
    return r1, r2


if __name__ == '__main__':
    main()
