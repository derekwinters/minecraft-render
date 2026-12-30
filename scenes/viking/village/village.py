"""Viking village concept: the longhouse, dwellings and smithy inside a ring
palisade, its gate facing the water, a jetty with the longship below it.

    python -m blockrender scenes/viking/village/village.py

    out/viking_village_iso.png         the whole village from the water side (front-left)
    out/viking_village_iso_back.png    from the landward side (back-right)
    out/viking_village_plan.png        site plan from above, water at the bottom, every building labelled
    out/viking_village_3d/...          Litematica, structure-block tiles and the 3D viewer

Every building is a viking module, placed by its own place() function; this
scene only lays them out. Front (-z) is the water side. Every position and
size here is an ESTIMATE (a layout proposal; no site chosen yet).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
STYLE_DIR = os.path.dirname(HERE)
for sub in ('', 'longhouse', 'dwelling', 'smithy', 'jetty'):
    sys.path.insert(0, os.path.join(STYLE_DIR, sub))

import viking_kit as K                                        # noqa: E402
import longhouse as LH                                        # noqa: E402
import dwelling as DW                                         # noqa: E402
import smithy as SM                                           # noqa: E402
import jetty as JT                                            # noqa: E402
from blockrender import World, render, iso, ortho, L, Style   # noqa: E402
from blockrender.world import disc, ring                      # noqa: E402

# ---------------------------------------------------------------- layout (all ESTIMATE)
RING_D = 81                      # ESTIMATE: palisade ring diameter, centred on the longhouse
GATE_W = 4                       # ESTIMATE: as the palisade module
LONGHOUSE_AT = (-14, -5)         # ESTIMATE: left gable x, front wall z (centre line z = 0)
DWELLINGS = [                    # ESTIMATE: (left gable x, front wall z, variant) of each dwelling
    (-31, -9, 'porch'),          # west, toward the gate: roof carried out over a porch
    (21, -9, 'porch'),           # east, toward the gate
    (-28, 14, 'annex'),          # north-west, behind the longhouse: a store wing on the far gable
    (16, 14, 'annex'),           # north-east, behind the longhouse
]
SMITHY_AT = (16, -28)            # ESTIMATE: by the gate on the east, downwind of the houses
TOWER_AT = (-9, -37)             # ESTIMATE: watchtower posts' corner, just inside the gate on the west
GROUND = 45                      # ESTIMATE: grass out to |x|, z <= 45
SHORE_Z = -46                    # ESTIMATE: beach line; water below it
WATER_TO = -78                   # ESTIMATE: water shown out to this z
TREES = [(-40, 30), (-34, 38), (-25, 41), (36, 33), (41, 24), (30, 40), (-42, 12), (43, 6),
         (-10, 44), (8, 44), (-41, -20), (42, -24)]     # ESTIMATE: spruces outside the ring
MEETING_AT = (12, -14)           # ESTIMATE: the open yard by the longhouse door: fire ring and bench stones
LABEL_SIZE = 26                  # view only
SC_ISO = 14                      # view only: px per block (whole village)
SC_PLAN = 17                     # view only
EXPORT_OFFSET = (0, 64, 0)       # ESTIMATE: placeholder world corner (no site chosen)
OUT = 'out'
STYLE = Style(label_size=LABEL_SIZE, ao=0.25)


def line(w, a, b, width, block='dirt_path'):
    """Lay a path from a to b (x, z), `width` wide, only on open yard cells."""
    (x0, z0), (x1, z1) = a, b
    n = max(abs(x1 - x0), abs(z1 - z0), 1)
    half = width // 2
    for i in range(n + 1):
        x = round(x0 + (x1 - x0) * i / n)
        z = round(z0 + (z1 - z0) * i / n)
        for dx in range(-half, width - half):
            for dz in range(-half, width - half):
                lay(w, x + dx, z + dz, block)


def lay(w, x, z, block):
    b = w.get(x, 0, z)
    if b is not None and b.name in ('grass_block', 'coarse_dirt') and w.get(x, 1, z) is None:
        w.put(x, 0, z, block)


def build():
    w = World()
    # land, beach and water
    K.ground(w, -GROUND, GROUND, SHORE_Z + 2, GROUND)
    w.fill(-GROUND, 0, SHORE_Z, GROUND, 0, SHORE_Z + 1, 'sand')
    JT.water(w, -GROUND, GROUND, WATER_TO, SHORE_Z - 1)

    # palisade ring with the gate on the water side
    area = set(disc(RING_D, 0, 0))
    wall = set(ring(list(area)))
    zg = min(z for (x, z) in wall if x == 0)
    gaps = [(x, zg) for x in range(-(GATE_W // 2) - 1, -(GATE_W // 2) + GATE_W + 1)]
    inside = lambda x, z: (x, z) in area and (x, z) not in wall      # noqa: E731
    K.palisade(w, sorted(wall), inside, gaps=gaps)
    gate = K.gate(w, 0, zg, width=GATE_W, height=4)

    # buildings
    lh = LH.place(w, *LONGHOUSE_AT, ground=False)
    # doors toward the middle: the western dwellings are built mirrored (door in the east gable)
    dw = [DW.place(w, x, z, seed=i, ground=False, mirror=x < 0, variant=v)
          for i, (x, z, v) in enumerate(DWELLINGS)]
    sm = SM.place(w, *SMITHY_AT, ground=False)
    tw = K.watchtower(w, *TOWER_AT, size=5, deck=8)
    jt = JT.place(w, xc=0, zs=SHORE_Z, with_shore=False)

    # paths: gate to the longhouse door and on round it, branches to each door
    door = (lh['door_x'], lh['z0'] - 1)
    line(w, (0, zg + 1), (0, -20), 4)
    line(w, (0, -20), (door[0], -12), 3)
    line(w, (door[0], -12), door, 3)
    line(w, (0, zg - 1), (0, SHORE_Z + 2), 4)                       # gate down to the jetty
    for x in range(-2, 2):
        w.put(x, 0, SHORE_Z + 1, 'spruce_planks'); w.put(x, 0, SHORE_Z, 'spruce_planks')
    yard_z = lh['zc'] - LH.WIDTH // 2 - LH.EAVE - 2                 # the lane in front of the hall
    line(w, (lh['x0'] - 4, yard_z), (lh['x1'] + 4, yard_z), 2)
    line(w, (lh['x0'] - 4, yard_z), (lh['x0'] - 4, lh['zc'] + 10), 2)
    line(w, (lh['x1'] + 4, yard_z), (lh['x1'] + 4, lh['zc'] + 10), 2)
    line(w, (lh['x0'] - 4, lh['zc'] + 10), (lh['x1'] + 4, lh['zc'] + 10), 2)
    for d in dw:
        east = d['door_gable_x'] == d['x1']
        start = d['door_gable_x'] + (2 if east else -2)
        tx = lh['x0'] - 4 if east else lh['x1'] + 4
        line(w, (start, d['zc']), (tx, d['zc']), 2)
        line(w, (tx, d['zc']), (tx, max(min(d['zc'], lh['zc'] + 10), yard_z)), 2)
    line(w, (sm['x0'] - 3, sm['zc']), (0, sm['zc']), 2)
    # gravel edging along the main path, gate to the hall
    for z in range(zg + 1, -19):
        lay(w, -3, z, 'gravel'); lay(w, 2, z, 'gravel')

    # the meeting place: a fire ring with log seats and lanterns
    mx, mz = MEETING_AT
    for dx in range(-3, 4):
        for dz in range(-3, 4):
            if dx * dx + dz * dz <= 10:
                w.put(mx + dx, 0, mz + dz, 'coarse_dirt')
    w.put(mx, 0, mz, 'cobblestone'); w.put(mx, 1, mz, 'campfire')
    for dx, dz in ((-2, 0), (2, 0), (0, -2), (0, 2)):
        w.put(mx + dx, 1, mz + dz, 'stripped_spruce_log', axis='x' if dz else 'z')
    K.lantern_post(w, mx - 3, mz - 3); K.lantern_post(w, mx + 3, mz + 3)
    # lanterns along the main path
    for z in (zg + 4, zg + 12):
        K.lantern_post(w, -3, z); K.lantern_post(w, 2, z)
    # trees outside the ring, a hay and wood store inside
    for i, (x, z) in enumerate(TREES):
        K.spruce_tree(w, x, z, h=7 if i % 2 else 9)
    for x in range(-6, -2):
        w.put(x, 1, lh['zc'] + 14, 'hay_block')
    K.woodpile(w, 3, 7, lh['zc'] + 14, h=2, axis='x')
    # the shore: fish racks on the beach either side of the landing, crates at the jetty foot
    for xr in (-12, 6):
        K.drying_rack(w, xr, xr + 4, SHORE_Z + 1, hang='food')
    K.crates(w, [(3, SHORE_Z + 3, 2), (4, SHORE_Z + 3, 1), (-5, SHORE_Z + 3, 1)])
    # ladders up to the fighting walk either side of the gate
    for lx in (-12, 7):
        zl = min(z for (x, z) in wall if x == lx) + 1
        for y in range(1, K.PAL_WALK_Y + 1):
            if w.get(lx, y, zl + 1) is None:
                w.put(lx, y, zl + 1, 'ladder', wall='-z')
    return w, {'lh': lh, 'dw': dw, 'sm': sm, 'tw': tw, 'jt': jt, 'gate': gate, 'zg': zg, 'door': door}


world, info = build()


def main():
    os.makedirs(OUT, exist_ok=True)
    w, i = world, info
    lh, dw, sm, jt, g = i['lh'], i['dw'], i['sm'], i['jt'], i['gate']
    zc, top = lh['zc'], lh['top']
    ship = jt['ship']
    tx, tz = TOWER_AT
    note = (f'Palisade ring {RING_D} across, gate {GATE_W} wide toward the water; longhouse {LH.LENGTH} x {LH.WIDTH}, '
            f'four dwellings {DW.LENGTH} x {DW.WIDTH} (two with porches, two with store wings), smithy {SM.LENGTH} x {SM.WIDTH}, jetty and a '
            f'{JT.SHIP_LEN}-long longship. All positions and sizes ESTIMATE (layout proposal).')
    labels = [
        L('Longhouse: the chieftain\'s hall', (lh['xm'] + 0.5, top(lh['xm'], zc) + 1, zc + 0.5), 'left'),
        L('Dwelling with a porch', (dw[0]['xm'] + 0.5, dw[0]['top'](dw[0]['xm'], dw[0]['zc']) + 1, dw[0]['zc']), 'left'),
        L('Dwelling with a store wing', (dw[3]['xm'] + 0.5, dw[3]['top'](dw[3]['xm'], dw[3]['zc']) + 1, dw[3]['zc']), 'right'),
        L('Smithy', (sm['xm'] + 0.5, sm['top'](sm['xm'], sm['zc']) + 1, sm['zc']), 'right'),
        L('Ring palisade with fighting walk', (-28.5, 6, -28.5), 'left'),
        L('Gate toward the water', (0, g['top'] + 2, i['zg']), 'right'),
        L('Watchtower', (tx + 2.5, 15, tz + 2.5), 'left'),
        L('Meeting place: fire ring and log seats', (MEETING_AT[0] + 0.5, 1.5, MEETING_AT[1] + 0.5), 'right'),
        L('Jetty', (0.5, 0.5, SHORE_Z - 6.5), 'left'),
        L('Fish racks on the beach', (-9.5, 2.5, SHORE_Z + 1), 'left'),
        L('Longship', (ship['mid'] + 1.5, ship['deck'] + 8, ship['zc']), 'right'),
    ]
    render(w, iso('front-left', yaw=35, pitch=40), f'{OUT}/viking_village_iso.png', style=STYLE, scale=SC_ISO,
           title='Viking village concept: from the water', note=note, labels=labels, refine=True)
    render(w, iso('back-right', yaw=35, pitch=40), f'{OUT}/viking_village_iso_back.png', style=STYLE, scale=SC_ISO,
           title='Viking village concept: from the landward side', note=note, refine=True, labels=[
               L('Longhouse: back slope and dragon finials', (lh['xb'] + 0.5, top(lh['xb'], zc) + 3.5, zc + 2.5), 'right'),
               L('Dwellings with store wings behind the hall', (dw[3]['xm'] + 0.5, dw[3]['top'](dw[3]['xm'], dw[3]['zc']) + 1, dw[3]['zc']), 'right'),
               L('Hay and wood stores', (5.5, 2, zc + 14.5), 'left'),
               L('Spruce woods outside the ring', (TREES[3][0] + 0.5, 6, TREES[3][1] + 0.5), 'right'),
               L('Palisade: logs with sharpened tips', (28.5, 6, 28.5), 'left'),
           ])
    d = dw
    render(w, ortho('top'), f'{OUT}/viking_village_plan.png', style=STYLE, scale=SC_PLAN, ruler=True, grid=False,
           ruler_every=5, title='Viking village concept: site plan (water at the bottom)', note=note, refine=True,
           labels=[
               L('Longhouse (29 x 11)', (lh['xm'] + 4.5, 15, zc + 0.5), 'right'),
               L('Dwelling, porch', (d[0]['xm'] + 0.5, 15, d[0]['zc'] + 0.5), 'left'),
               L('Dwelling, store wing', (d[2]['xm'] + 0.5, 15, d[2]['zc'] + 0.5), 'left'),
               L('Dwelling, porch', (d[1]['xm'] + 0.5, 15, d[1]['zc'] + 0.5), 'right'),
               L('Dwelling, store wing', (d[3]['xm'] + 0.5, 15, d[3]['zc'] + 0.5), 'right'),
               L('Smithy', (sm['xm'] + 0.5, 15, sm['zc'] + 0.5), 'right'),
               L('Watchtower', (tx + 2.5, 15, tz + 2.5), 'left'),
               L('Gate', (0, 15, i['zg'] + 0.5), 'left'),
               L('Meeting place', (MEETING_AT[0] + 0.5, 15, MEETING_AT[1] + 0.5), 'right'),
               L('Palisade ring (%d across)' % RING_D, (-31.5, 15, 25.5), 'left'),
               L('Kitchen gardens', (d[1]['x1'] - 2.5, 15, d[1]['z0'] - 6.5), 'right'),
               L('Hay and wood stores', (5.5, 15, zc + 14.5), 'right'),
               L('Jetty', (0.5, 15, SHORE_Z - 6.5), 'left'),
               L('Fish racks', (-9.5, 15, SHORE_Z + 1.5), 'left'),
               L('Longship', (ship['mid'] + 4.5, 15, ship['zc'] + 0.5), 'right'),
               L('Beach', (-30.5, 15, SHORE_Z + 0.5), 'left'),
           ])
    from blockrender.export import export, Placement
    export(w, f'{OUT}/viking_village_3d/viking_village', formats=('litematic', 'nbt', 'html'),
           placement=Placement(offset=EXPORT_OFFSET), name='viking_village',
           title='Viking village concept', note='Layout proposal; all sizes estimates. Paste corner is a placeholder.')


if __name__ == '__main__':
    main()
