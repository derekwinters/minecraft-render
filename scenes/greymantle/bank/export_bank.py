"""All four banks as 3D files: Litematica schematic, structure .nbt, a
self-contained HTML viewer (layer slider) and a placement note each.

    python scenes/greymantle/bank/export_bank.py [OUT_DIR]

Writes OUT_DIR/bank_small/bank_small.litematic, .nbt, _viewer.html,
_placement.txt and the same for bank_large, bank_rotunda and bank_terrace
(default OUT_DIR out/bank). The files hold the whole site (small and
rotunda: one plot, 16 x 16; large and terrace: two plots side by side,
32 x 16): the building and the pad layer (grass on the usable area, the
gravel lane in the 2-block border).

No site is chosen yet, so the files are in the PLOT FRAME, as the apothecary's:
X and Z count from the (west) plot's north-west corner, the doors face north
(-Z), and Y is world Y (walking level Y 93, pad Y 92; every bank's ground
floor is Y 94, a step up from the lane). The lowest blocks are the pad and the plinth at Y 92,
so the paste corner is the plot corner X, Y 92, plot corner Z. Villagers,
item frames and armour stands are entities: place them by hand.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import bank_small_kit as S                           # noqa: E402
import bank_large_kit as K                           # noqa: E402
import bank_rotunda_kit as R                         # noqa: E402
import bank_terrace_kit as T                         # noqa: E402
from blockrender.export import export, Placement     # noqa: E402

PLOT_CORNER = (0, 0)    # ESTIMATE: world X, Z of the (west) plot's north-west corner; (0, 0) = plot frame
FORMATS = ('litematic', 'nbt', 'html')
AUTHOR = 'modular-castle'


def frame_note(path, y, plots, kit):
    """Say at the top of the placement note that X and Z are the plot frame."""
    with open(path) as f:
        lines = f.read().split('\n')
    lines[1:1] = ['', f'PLOT FRAME, NOT A WORLD SITE: no site is chosen for the bank yet. X and Z below count',
                  f'from the north-west corner of {plots}; the doors face north (-Z). Y is world Y (walking',
                  f'level Y {kit.GROUND} on the pad, the bank\'s ground floor Y {kit.F0}'
                  + (' on its podium' if kit.F0 > kit.GROUND else ', level with the lane') + '). In the world:',
                  f'  paste corner = plot corner X, Y {y}, plot corner Z.',
                  'Villagers, item frames and armour stands are entities: place them by hand.']
    with open(path, 'w') as f:
        f.write('\n'.join(lines))


def notes():
    sm = (f'Greymantle small bank on ONE {S.PLOT} x {S.PLOT} plot: everything above grade on the usable 12 x 12 '
          f'(x, z {S.USABLE[0]}..{S.USABLE[1]}) inside the {S.BORDER}-block gravel lane. A 10 x 10 stone body '
          f'(x {S.X0}..{S.X1}, z {S.Z0}..{S.Z1}) on a deepslate-brick podium, 3 x 3 corner towers to Y '
          f'{S.TOWER_TOP + 2}, two diorite columns at the front. Ground floor (Y {S.F0}): banking hall, trading desk '
          f'with two villager tellers, display cases; first floor (Y {S.F1}): storage and counting room; top floor '
          f'(Y {S.F2}): the vault behind a redstone-locked iron door (lever on the pier at x {S.VAULT_PIER_X}, '
          f'z {S.VAULT_WALL_Z + 1}). PLOT FRAME: X, Z from the plot\'s north-west corner, door to the north. '
          'Design proposal: sizes are estimates except the plot rules.')
    lg = (f'Greymantle large bank on TWO {K.PLOT} x {K.PLOT} plots side by side ({K.SITE_X} x {K.SITE_Z}): '
          f'everything above grade on the usable 28 x 12 (x {K.USABLE_X[0]}..{K.USABLE_X[1]}, z '
          f'{K.USABLE_Z[0]}..{K.USABLE_Z[1]}). A long stone block with 5 x 5 corner towers to Y {K.TOWER_TOP + 2}, '
          f'a six-column colonnade and an attic over the middle. Ground floor (Y {K.F0}): banking hall, trading desk '
          f'with six villager tellers, display cases; spiral stair in the back-west tower; first floor (Y {K.F1}): '
          f'counting room and storage; vault floor (Y {K.F2}): the vault behind a 2-thick wall and a '
          f'redstone-locked iron door (lever on the pier at x {K.VAULT_WALL_X[0]}, z {K.VAULT_PIER_Z}); attic '
          f'(Y {K.F3}): the strongroom. PLOT FRAME: X, Z from the west plot\'s north-west corner, doors to the north. '
          'Design proposal: sizes are estimates except the plot rules.')
    ro = (f'Greymantle rotunda bank on ONE {R.PLOT} x {R.PLOT} plot: everything above grade on the usable 12 x 12 '
          f'(x, z {R.USABLE[0]}..{R.USABLE[1]}). A round building with no towers: a deepslate plinth storey '
          f'{R.D_PLINTH} across, a sloped weathering and diorite string course, a drum {R.D_DRUM} across, a '
          f'corbelled upper drum {R.D_UPPER} across with blind slits, and a stepped deepslate-tile dome to Y {R.TOP}. '
          f'A 2 x 2 pier in the middle carries every floor. Round hall (Y {R.F0}): a circular counter round the pier '
          f'with four villager tellers, display cases in the ring; ring floor (Y {R.F1}): counting room and storage; '
          f'upper drum (Y {R.F2}): the vault behind a redstone-locked iron door (lever on the pier at x '
          f'{R.VAULT_WALL_X}, z {R.VAULT_PIER_Z}, antechamber side). Two curved flights climb round the inside of the '
          'wall. PLOT FRAME: X, Z from the plot\'s north-west corner, door to the north. '
          'Design proposal: sizes are estimates except the plot rules.')
    te = (f'Greymantle terrace bank on TWO {T.PLOT} x {T.PLOT} plots side by side ({T.SITE_X} x {T.SITE_Z}): '
          f'everything above grade on the usable 28 x 12 (x {T.USABLE_X[0]}..{T.USABLE_X[1]}, z '
          f'{T.USABLE_Z[0]}..{T.USABLE_Z[1]}). A stepped pyramid with no towers: a battered deepslate base, tier 1 '
          f'(26 x 10, the trading hall, Y {T.F0}) with terrace 1 at each end (Y {T.F1}), tier 2 (18 x 9, counting '
          f'room and storage, Y {T.F1}) with terrace 2 (Y {T.F2}), and on top the iron-banded deepslate strongbox '
          f'(12 x 8, lid to Y {T.LID_TOP}): the vault (Y {T.F2}) behind a redstone-locked iron door (lever on the '
          f'pier at x {T.VAULT_WALL_X}, z {T.VAULT_PIER_Z}, antechamber side). Four villager tellers at the long '
          'counter, display cases along the front; external stairs climb from terrace 1 to terrace 2. PLOT FRAME: '
          'X, Z from the west plot\'s north-west corner, door to the north. '
          'Design proposal: sizes are estimates except the plot rules.')
    return sm, lg, ro, te


def main(out='out/bank'):
    sm, lg, ro, te = notes()
    res = {}
    for kit, note, title, plots in ((S, sm, 'Bank (small)', 'the plot'),
                                    (K, lg, 'Bank (large)', 'the west plot of the two'),
                                    (R, ro, 'Bank (rotunda)', 'the plot'),
                                    (T, te, 'Bank (terrace)', 'the west plot of the two')):
        w, _ = kit.build()
        d = os.path.join(out, kit.NAME)
        r = export(w, os.path.join(d, kit.NAME), FORMATS,
                   placement=Placement(offset=(PLOT_CORNER[0], 0, PLOT_CORNER[1])),
                   name=kit.NAME, author=AUTHOR, title=title, note=note, quiet=True)
        m = r['model']
        if tuple(PLOT_CORNER) == (0, 0):
            frame_note(os.path.join(d, f'{kit.NAME}_placement.txt'), m.min[1], plots, kit)
        print(f'{kit.NAME}: {len(w)} world blocks, {len(m.states)} exported, paste corner {m.min}, '
              f'box {m.min}..{m.max}' + (f'; NOT EXPORTED {dict(m.unmapped)}' if m.unmapped else ''))
        res[kit.NAME] = r
    return res


if __name__ == '__main__':
    main(*(sys.argv[1:2]))
