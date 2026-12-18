"""All four banks as 3D files: Litematica schematic, structure .nbt, a
self-contained HTML viewer (layer slider) and a placement note each.

    python scenes/greymantle/bank/export_bank.py [OUT_DIR]

Writes OUT_DIR/bank_small/bank_small.litematic, .nbt, _viewer.html,
_placement.txt and the same for bank_large, bank_tower and bank_courtyard
(default OUT_DIR out/bank). The files hold the whole site (small and tower:
one plot, 16 x 16; large: two plots, 32 x 16; courtyard: four plots,
32 x 32): the building and the pad layer (grass on the usable area, the
gravel lane in the 2-block border).

No site is chosen yet, so the files are in the PLOT FRAME, as the apothecary's:
X and Z count from the (west) plot's north-west corner, the doors face north
(-Z), and Y is world Y (walking level Y 93, pad Y 92; the small, large and
courtyard banks stand on a podium Y 93 with the ground floor Y 94, the tower
bank's hall is at Y 93, level with the lane). The lowest blocks are the pad and the plinth at Y 92,
so the paste corner is the plot corner X, Y 92, plot corner Z. Villagers,
item frames and armour stands are entities: place them by hand.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import bank_small_kit as S                           # noqa: E402
import bank_large_kit as K                           # noqa: E402
import bank_tower_kit as T                           # noqa: E402
import bank_courtyard_kit as D                       # noqa: E402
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
    tw = (f'Greymantle tower bank on ONE {T.PLOT} x {T.PLOT} plot: everything above grade on the usable 12 x 12 '
          f'(x, z {T.USABLE[0]}..{T.USABLE[1]}). A slim 7 x 7 vault tower (x {T.TOWER[0]}..{T.TOWER[1]}, z '
          f'{T.TOWER[2]}..{T.TOWER[3]}) to a crenellated crown at Y {T.ROOF}, its 5 x 5 stair turret to Y '
          f'{T.TURRET_TOP} (merlons to Y {T.TURRET_TOP + 2}), and a low crenellated banking-hall wing in front. '
          f'Hall (Y {T.F0}, no podium): trading desk with two villager tellers, display cases; tower ground floor: '
          f'counting room; floor 1 (Y {T.F1}) storage; floor 2 (Y {T.F2}) shulker and block store; floor 3 '
          f'(Y {T.F3}) guard room and archive; floor 4 (Y {T.F4}): the vault behind a redstone-locked iron door '
          f'(lever on the pier at x {T.TOWER[0]}, z {T.VAULT_PIER_Z}, turret side). A newel stair in the turret '
          'serves every floor; a ladder climbs from the vault to the roof. PLOT FRAME: X, Z from the plot\'s '
          'north-west corner, door to the north. Design proposal: sizes are estimates except the plot rules.')
    cy = (f'Greymantle courtyard bank on FOUR {D.PLOT} x {D.PLOT} plots, two by two ({D.SITE_X} x {D.SITE_Z}): '
          f'everything above grade on the usable 28 x 28 (x, z {D.USABLE_X[0]}..{D.USABLE_X[1]}). A fortified '
          f'quadrangle: four ranges round a 12 x 12 courtyard, 7 x 7 corner towers to Y {D.CORNER_TOP}, a gate '
          f'with a portcullis between two gate towers, and the vault tower at the back-centre to a crenellated '
          f'crown at Y {D.VT_ROOF} with its stair turret to Y {D.TURRET_TOP}. Ground floor (Y {D.F0}): banking '
          f'hall (west range) with four villager tellers and display cases, guard room, porter\'s lodge, storage; '
          f'first floor (Y {D.F1}): counting room over the gate, storage; vault tower floors {D.F1} (shulker '
          f'store), {D.F2} (guard room and armoury), {D.F3} (metal store), {D.F4}: the vault behind a '
          f'redstone-locked iron door (lever on the pier at x {D.TOWER_DOOR[0]}, z {D.VAULT_PIER_Z}, turret side). '
          'PLOT FRAME: X, Z from the north-west plot\'s north-west corner, gate to the north. '
          'Design proposal: sizes are estimates except the plot rules.')
    return sm, lg, tw, cy


def main(out='out/bank'):
    sm, lg, tw, cy = notes()
    res = {}
    for kit, note, title, plots in ((S, sm, 'Bank (small)', 'the plot'),
                                    (K, lg, 'Bank (large)', 'the west plot of the two'),
                                    (T, tw, 'Bank (tower)', 'the plot'),
                                    (D, cy, 'Bank (courtyard)', 'the north-west plot of the four')):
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
