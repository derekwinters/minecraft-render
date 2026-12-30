"""Viking smithy: an open-fronted forge shed.

    python -m blockrender scenes/viking/smithy/smithy.py

    out/viking_smithy_iso_front.png    from the front-left: the open gable, chimney, apron
    out/viking_smithy_cutaway.png      roof and front wall taken off: forge, bellows, anvil, quench pot, tool rack
    out/viking_smithy_iso_rear.png     from the back-right: the lean-to log store and charcoal stack
    out/viking_smithy_plan.png         plan cut at row 2

The hall builder (viking_kit.hall) with the left gable left open under a
stripped-log lintel and no doors. Every dimension is an ESTIMATE.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

import viking_kit as K                                        # noqa: E402
from blockrender import World, render, iso, ortho, L, Style   # noqa: E402

# ---------------------------------------------------------------- dimensions
LENGTH = 9           # ESTIMATE: gable to gable, along x
WIDTH = 7            # ESTIMATE: long wall to long wall
WALL_TOP = 4         # ESTIMATE: walls to y=4, so the open gable is 3 high under its lintel; ridge y=8
EAVE = 1             # ESTIMATE: shorter eave than the houses (eaves at y=4)
SHEER = (1, 1)       # ESTIMATE
POST_STEP = 4        # ESTIMATE: wall posts every 4
LEAN_TO = 2          # ESTIMATE: the back slope carried 2 further out and down over a log store
X0, Z0 = 0, 3        # left (open) gable, front wall
LABEL_SIZE = 24      # view only
SC_ISO = 44          # view only: px per block
OUT = 'out'
STYLE = Style(label_size=LABEL_SIZE, ao=0.30)


def place(w, x0=X0, z0=Z0, with_yard=True, seed=3, ground=True):
    """Build the smithy into `w`: open left gable at x0, front wall at z0."""
    x1 = x0 + LENGTH - 1
    zc = z0 + WIDTH // 2
    if with_yard:
        if ground:
            K.ground(w, x0 - 4, x1 + 3, z0 - 3, z0 + WIDTH + 2 + LEAN_TO)
        for x in range(x0 - 3, x1 + 3):
            for z in range(z0 - 1, z0 + WIDTH + 1 + LEAN_TO):
                w.put(x, 0, z, 'gravel' if x < x0 else 'coarse_dirt')
    h = K.hall(w, x0, z0, LENGTH, WIDTH, wall_top=WALL_TOP, eave=EAVE, sheer=SHEER,
               post_step=POST_STEP, open_gable=True, gable_doors=(False, False), inner_posts=False,
               finials='small', smoke_hole=False, seed=seed)
    xf = x1 - 1                          # the row in front of the back gable
    # forge: a cobble hearth against the back gable, a lava pot and a fire, a stone chimney
    for z in (zc - 1, zc, zc + 1):
        w.put(xf, 1, z, 'cobblestone')
    w.put(xf - 1, 1, zc - 1, 'cobblestone'); w.put(xf - 1, 1, zc, 'cobblestone')
    w.put(xf, 2, zc - 1, 'lava_cauldron')
    w.put(xf, 2, zc, 'campfire')
    w.put(xf - 1, 2, zc - 1, 'cobblestone_slab'); w.put(xf - 1, 2, zc, 'cobblestone_slab')
    for y in range(2, h['top'](xf, zc + 1) + 2):
        w.put(xf, y, zc + 1, 'cobblestone')
    w.put(xf, h['top'](xf, zc + 1) + 2, zc + 1, 'cobblestone_wall')
    # bellows beside the hearth: a barrel on its side under a hinged board
    w.put(xf, 1, zc - 2, 'barrel', axis='z')
    w.put(xf, 2, zc - 2, 'spruce_trapdoor', half='bottom', facing='-x')
    # tool rack: axe, sword, saw and bar stock in frames on the back wall
    for x, item in ((x0 + 2, 'axe'), (x0 + 3, 'sword'), (x0 + 4, 'saw'), (x0 + 5, 'iron_ingot')):
        w.put(x, 3, zc + 2, 'item_frame', wall='+z', item=item)
    # tools
    w.put(x0 + 4, 1, zc, 'anvil', axis='x')
    w.put(x0 + 4, 1, zc - 2, 'water_cauldron')
    w.put(x0 + 2, 1, zc + 2, 'smithing_table')
    w.put(x0 + 3, 1, zc + 2, 'grindstone', axis='x')
    w.put(x0 + 5, 1, zc + 2, 'barrel')
    w.put(x0 + 6, 1, zc + 2, 'chest', facing='-z')
    w.put(x0 + 3, h['top'](x0 + 3, zc) - 2, zc, 'lantern', hanging=True)
    # lean-to: the back slope runs on down LEAN_TO rows over posts, a log and charcoal store under it
    zb = h['z0'] + WIDTH - 1
    y_eave = WALL_TOP - EAVE + 1
    for x in range(x0, x1 + 1):
        w.remove(x, y_eave - 1, zb + EAVE)                 # the fascia board gives way to the lean-to
        for k in range(1, LEAN_TO + 1):
            w.put(x, y_eave - k, zb + EAVE + k, K.PALETTE['roof_band' if k == LEAN_TO else 'roof'],
                  facing='-z')
    zl = zb + EAVE + LEAN_TO
    for x in (x0, x0 + 4, x1):
        for y in range(1, y_eave - LEAN_TO):
            w.put(x, y, zl, K.PALETTE['frame'])
        w.put(x, 0, zl, K.PALETTE['footing'])
    K.woodpile(w, x0 + 1, x0 + 3, zb + 1, h=2, axis='x')
    K.woodpile(w, x0 + 1, x0 + 3, zb + 2, h=1, axis='x')
    for x in range(x0 + 5, x1):
        w.put(x, 1, zb + 1, 'blackstone' if x % 2 else 'polished_blackstone')
    w.put(x0 + 6, 1, zb + 2, 'barrel')
    if with_yard:
        # charcoal and log stack behind the right gable, a quench trough out front
        K.woodpile(w, x1 + 2, x1 + 2, zc - 1, h=2, axis='z')
        K.woodpile(w, x1 + 2, x1 + 2, zc + 1, h=2, axis='z')
        w.put(x1 + 2, 1, zc, 'blackstone')          # charcoal heap
        K.lantern_post(w, x0 - 2, z0 - 1)
        # the apron: finished work waiting by the open gable, a shield hung on the front wall
        K.crates(w, [(x0 - 2, z0 + WIDTH - 1, 2), (x0 - 3, z0 + WIDTH - 1, 1), (x0 - 2, z0 + WIDTH - 2, 1)])
        K.weapon_rack(w, x0 - 2, z0 + 1, facing='+x')
        K.shield(w, x0 + 2, 3, z0 - 1, wall='+z')
        K.shield(w, x0 + 6, 3, z0 - 1, wall='+z')
    return h


def build():
    w = World()
    return w, place(w)


world, info = build()


def main():
    os.makedirs(OUT, exist_ok=True)
    w, h = world, info
    x0, x1, zc = h['x0'], h['x1'], h['zc']
    top = h['top']
    xf = x1 - 1
    note = (f'{LENGTH} x {WIDTH}, the left gable open under a lintel, ridge y={h["ridge"]}. '
            'All sizes ESTIMATE (design concept).')
    render(w, iso('front-left', yaw=50), f'{OUT}/viking_smithy_iso_front.png', style=STYLE, scale=SC_ISO,
           title='Viking smithy: from the front-left', note=note, refine=True, labels=[
               L('Open gable under a stripped-log lintel', (x0, WALL_TOP + 0.5, zc - 1.5), 'left'),
               L('Stone chimney through the roof', (xf + 0.5, top(xf, zc + 1) + 2.5, zc + 1.5), 'right'),
               L('Gravel apron: weapon rack, barrels and chests', (x0 - 2.5, 1, zc - 0.5), 'left'),
               L('Shields hung on the front wall', (x0 + 6.5, 3.5, h['z0']), 'right'),
               L('Crossed horn finials', (h['xa'] + 0.5, top(h['xa'], zc) + 2.5, zc - 1.5), 'left'),
               L('Daub panels between stripped-log posts', (x0 + 6.5, 2.5, h['z0']), 'right'),
           ])
    open_w = World()
    for (x, y, z), b in w.items():
        if y >= WALL_TOP - EAVE + 1 and b.name.endswith(('_stairs', '_slab')):
            continue
        if y > WALL_TOP + 2 or (y > WALL_TOP and b.name != 'cobblestone'):
            continue
        if z <= h['z0'] and 0 < y:       # front wall cut away too
            continue
        open_w.blocks[(x, y, z)] = b
    render(open_w, iso('front-left', yaw=40, pitch=45), f'{OUT}/viking_smithy_cutaway.png', style=STYLE,
           scale=SC_ISO, title='Viking smithy: cutaway, roof and front wall taken off', note=note, refine=True, labels=[
               L('Forge: cobble hearth, lava pot, fire', (xf + 0.5, 2.5, zc + 0.5), 'right'),
               L('Stone chimney', (xf + 0.5, WALL_TOP + 1.5, zc + 1.5), 'right'),
               L('Anvil', (x0 + 4.5, 1.5, zc + 0.5), 'left'),
               L('Quench pot', (x0 + 4.5, 1.5, zc - 1.5), 'left'),
               L('Smithing table and grindstone', (x0 + 3, 1.5, zc + 2.5), 'left'),
               L('Barrel and chest', (x0 + 5.5, 1.5, zc + 2.5), 'right'),
               L('Bellows: barrel and hinged board', (xf + 0.5, 1.5, zc - 1.5), 'right'),
               L('Tool rack: axe, sword, saw, bar stock', (x0 + 3.5, 3.5, zc + 3), 'left'),
           ])
    render(w, iso('back-right', yaw=40), f'{OUT}/viking_smithy_iso_rear.png', style=STYLE, scale=SC_ISO,
           title='Viking smithy: from the back-right', note=note, refine=True, labels=[
               L('Log and charcoal stack', (x1 + 2.5, 2, zc + 1.5), 'left'),
               L('Lean-to on dark oak posts over logs and charcoal', (x0 + 4.5, 1.5, h['z0'] + WIDTH + EAVE + LEAN_TO + 0.5), 'right'),
               L('Back slope carried 2 further down over the lean-to', (x0 + 2.5, WALL_TOP - EAVE + 0.6, h['z0'] + WIDTH + EAVE + 0.5), 'right'),
               L('Chimney', (xf + 0.5, top(xf, zc + 1) + 2.5, zc + 1.5), 'right'),
           ])
    render(w, ortho('top'), f'{OUT}/viking_smithy_plan.png', style=STYLE, ruler=True, grid=True,
           clip={'y': (None, 2)}, title='Viking smithy: plan cut at row 2 (open gable on the left)', note=note,
           labels=[
               L('Forge and chimney', (xf + 0.5, 2, zc + 0.5), 'right'),
               L('Anvil', (x0 + 4.5, 2, zc + 0.5), 'left'),
               L('Smithing table, grindstone', (x0 + 2.5, 2, zc + 2.5), 'left'),
               L('Open gable', (x0 + 0.5, 2, zc - 1.5), 'left'),
               L('Bellows', (xf + 0.5, 2, zc - 1.5), 'right'),
               L('Lean-to store: logs, charcoal', (x0 + 5.5, 2, h['z0'] + WIDTH + 0.5), 'right'),
           ])


if __name__ == '__main__':
    main()
