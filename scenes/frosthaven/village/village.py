"""Frosthaven village concept: the longhouse, dwellings, smithy and enchanting
house inside a ring palisade, its gate facing the water, drawn out east round
the farmstead (the farm, the granary and its store house, the animal pens), a
jetty with the longship below it.

    python -m blockrender scenes/frosthaven/village/village.py

    out/frosthaven_village_iso.png         the whole village from the water side (front-left)
    out/frosthaven_village_iso_back.png    from the landward side (back-right)
    out/frosthaven_village_plan.png        site plan from above, water at the bottom, every building labelled
    out/frosthaven_village_3d/...          Litematica, structure-block tiles and the 3D viewer

Every building is a Frosthaven module's Mason file, stamped here
(blockrender/mason/stamp.py): the longhouse, the dwellings (porch and annex
variants, the western two mirrored), the smithy, the enchanting house (at the
head of the village behind the longhouse, on the gate's axis, its lot's
front-right spruce left out), the farm, the granary and the animal pens (their
sites stamped whole in the farmstead ground east of the old ring, the farm and
the pens turned half round), the jetty with its longship,
and the palisade (the ring drawn out east) with its gate and watchtower
(palisade/palisade_ring.mason.yaml). This scene lays them out and dresses the
open ground between them (paths, the meeting place, trees, stores, the beach)
with the Norse builders (blockrender/mason/norse_kit.py). Its frame is the
builders': the yard row at y = 0, so each file goes in one row up. Front (-z)
is the water side. Every position and size here is an ESTIMATE (a layout
proposal; no site chosen yet).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
STYLE_DIR = os.path.dirname(HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(STYLE_DIR)))

from blockrender import World, render, iso, ortho, L, Style   # noqa: E402
from blockrender.mason import norse_kit as K                  # noqa: E402
from blockrender.mason.stamp import stamp, stamped            # noqa: E402

LONGHOUSE = os.path.join(STYLE_DIR, 'longhouse', 'longhouse.mason.yaml')
DWELLING = {v: os.path.join(STYLE_DIR, 'dwelling', f'dwelling_{v}.mason.yaml') for v in ('porch', 'annex')}
SMITHY = os.path.join(STYLE_DIR, 'smithy', 'smithy.mason.yaml')
JETTY = os.path.join(STYLE_DIR, 'jetty', 'jetty.mason.yaml')
RING = os.path.join(STYLE_DIR, 'palisade', 'palisade_ring.mason.yaml')
ENCHANTING = os.path.join(STYLE_DIR, 'enchanting_house', 'enchanting_house.mason.yaml')
FARM = os.path.join(STYLE_DIR, 'farm', 'farm.mason.yaml')
GRANARY = os.path.join(STYLE_DIR, 'granary', 'granary.mason.yaml')
PENS = os.path.join(STYLE_DIR, 'animal_pens', 'animal_pens.mason.yaml')

# ---------------------------------------------------------------- layout (all ESTIMATE)
RING_D = 81                      # ESTIMATE: palisade ring diameter, centred on the longhouse (said in palisade_ring.mason.yaml)
RING_EAST = 62                   # ESTIMATE: the ring drawn out this far east into a D, east wall x 102, corners
                                 #   rounded 12 (said in palisade_ring.mason.yaml): the farm, granary and pens inside
GATE_W = 4                       # ESTIMATE: as the palisade module (said in palisade_ring.mason.yaml)
LONGHOUSE_AT = (-14, -5)         # ESTIMATE: left gable x, front wall z (centre line z = 0)
DWELLINGS = [                    # ESTIMATE: (left gable x, front wall z, variant) of each dwelling
    (-33, -9, 'porch'),          # west, toward the gate: roof carried out over a porch (2 out from the hall's
                                 #   side lanes, so the porch stands clear of them; -31 before the enchanting house)
    (23, -9, 'porch'),           # east, toward the gate (21 before)
    (-28, 14, 'annex'),          # north-west, behind the longhouse: a store wing on the far gable
    (16, 14, 'annex'),           # north-east, behind the longhouse
]
ENCHANTING_AT = (-6, 22)         # ESTIMATE: hall's front-left corner (x, front wall z): the head of the village,
                                 # behind the longhouse on the gate's axis (door at x 0), its back to the woods
ENCHANTING_DROP = ((23, 29, 2, 8),)   # ESTIMATE: the lot's site cells (x0, x1, z0, z1) left out in the village:
                                 # its front-right spruce, which would stand in the store-wing dwelling's roof
SMITHY_AT = (16, -28)            # ESTIMATE: by the gate on the east, downwind of the houses
TOWER_AT = (-9, -37)             # ESTIMATE: watchtower posts' corner, just inside the gate on the west (said in palisade_ring.mason.yaml)
GROUND = 45                      # ESTIMATE: grass out to |x|, z <= 45 (west, north)
GROUND_EAST = 112                # ESTIMATE: and east to x 112, past the drawn-out palisade's east wall (x 102)
# The farmstead ground east of the old ring, inside the drawn-out palisade (all ESTIMATE, a layout
# proposal): a lane 2 wide runs east along z 3 and 4 from the hall's east side lane; south of it the
# farm and the animal pens, both turned half round so their gates open north onto the lane (the farm's
# barn and the pens' byre at their far, south, ends, toward each other's lean-tos); north of it the
# granary and its store house facing the lane across the fish-rack yard, opposite the farm's gate.
FARM_SITE = (36, -38)            # ESTIMATE: the farm's site corner (min x, min z), turned half round: fence
                                 #   x 38 to 62, z -37 to 2, gate x 48 to 50 on z 2
PENS_SITE = (62, -27)            # ESTIMATE: the pens' site corner, turned half round: fences x 66 to 96,
                                 #   z -24 to 2, entrance between the lantern poles at z 3, byre to the south
GRANARY_SITE = (38, 8)           # ESTIMATE: the granary's site corner, as drawn: yard z 8 to 17, granary
                                 #   x 46 to 56 from z 18 (steps x 43 to 45), store house x 64 to 76
FARM_LANE_Z = 4                  # ESTIMATE: the farmstead lane, 2 wide on z 3 and 4 (between the porch
                                 #   dwelling's woodpile and the store-wing dwelling's kitchen garden)
FARM_LANE_TO = 84                # ESTIMATE: it runs east to x 84, past the pens' entrance
GRANARY_PATHS = (42, 65)         # ESTIMATE: the x of the granary yard's two paths (3 wide), joined to the lane
FARM_LANTERNS = [(36, 5), (64, 1), (86, 5)]   # ESTIMATE: lantern posts along the farmstead lane
SHORE_Z = -46                    # ESTIMATE: beach line; water below it
WATER_TO = -78                   # ESTIMATE: water shown out to this z
TREES = [(-40, 30), (-34, 38), (-25, 41), (26, 45), (46, 45), (66, 45), (86, 45), (-42, 12), (107, 24),
         (-10, 44), (8, 44), (-41, -20), (107, -6), (107, -30)]   # ESTIMATE: spruces outside the palisade
                                 #   (the five east of the old ring, now inside it, moved out along its north
                                 #   wall and east end)
MEETING_AT = (12, -14)           # ESTIMATE: the open yard by the longhouse door: fire ring and bench stones
LABEL_SIZE = 26                  # view only
SC_ISO = 14                      # view only: px per block (whole village)
SC_PLAN = 17                     # view only
EXPORT_OFFSET = (0, 64, 0)       # ESTIMATE: placeholder world corner (no site chosen)
OUT = 'out'
STYLE = Style(label_size=LABEL_SIZE, ao=0.25)


def line(w, a, b, width, block='dirt_path', skip=()):
    """Lay a path from a to b (x, z), `width` wide, only on open yard cells
    and not on the (x, z) cells in `skip` (a stamped module's own yard)."""
    (x0, z0), (x1, z1) = a, b
    n = max(abs(x1 - x0), abs(z1 - z0), 1)
    half = width // 2
    for i in range(n + 1):
        x = round(x0 + (x1 - x0) * i / n)
        z = round(z0 + (z1 - z0) * i / n)
        for dx in range(-half, width - half):
            for dz in range(-half, width - half):
                if (x + dx, z + dz) not in skip:
                    lay(w, x + dx, z + dz, block)


def lay(w, x, z, block):
    b = w.get(x, 0, z)
    if b is not None and b.name in ('grass_block', 'coarse_dirt') and w.get(x, 1, z) is None:
        w.put(x, 0, z, block)


def shifted(h, dx, dz):
    """A builder's key points (a hall's, the ship's) moved by (dx, dz): its x
    keys and z keys, and its roof-top function."""
    out = {}
    for k, v in h.items():
        if callable(v):
            out[k] = (lambda f: lambda x, z: f(x - dx, z - dz))(v)
        elif isinstance(v, int) and k[0] in 'xz' or k in ('bow', 'stern', 'mid', 'door_x') and v is not None:
            out[k] = v + (dz if k[0] == 'z' else dx)
        else:
            out[k] = v
    return out


STAMPS = []                      # (file name, Stamp) of every module place() stamps, in order


def place(w, path, x, z, mirror=False, keep=None):
    """Stamp a Frosthaven module's Mason file with its hall's front-left corner
    (the words' corner) at (x, z), one row up (its footing course on the
    yard row); mirror=True mirrors it left-right about the hall; `keep`, given,
    says which of the site's blocks go in (stamp()'s). -> its
    Norse key points moved to the village's frame. What it put down goes
    on STAMPS (the tests check nothing stands in another's way)."""
    _, b = stamped(path)
    halls = b.norse['halls']
    ax = b.box.x0
    if mirror:                     # the hall keeps its columns: the site flips round it
        ax = b.site.width - (halls[0]['x1'] - halls[0]['x0'] + 1) - b.box.x0
    st = stamp(w, path, at=(x - ax, 1, z - b.box.z0), mirror=mirror, keep=keep)
    STAMPS.append((os.path.basename(path), st))
    info = dict(b.norse)
    info['halls'] = [shifted(h, x, z) for h in halls]
    for k in ('ship', 'gate', 'tower'):
        if k in info:
            info[k] = shifted(info[k], x, z)
    return info


def place_site(w, path, corner, turn=0):
    """Stamp a module's Mason file with its site's corner (least x and z,
    after turning `turn` quarter turns) at `corner`, one row up -> its Stamp
    (point() takes the file's own places to the village's)."""
    st = stamp(w, path, at=(corner[0], 1, corner[1]), turn=turn)
    STAMPS.append((os.path.basename(path), st))
    return st


def build():
    STAMPS.clear()
    w = World()
    # land, beach and water
    K.ground(w, -GROUND, GROUND_EAST, SHORE_Z + 2, GROUND)
    w.fill(-GROUND, 0, SHORE_Z, GROUND_EAST, 0, SHORE_Z + 1, 'sand')
    K.water(w, -GROUND, GROUND_EAST, WATER_TO, SHORE_Z - 1)

    # palisade ring with the gate on the water side, the watchtower inside it
    ring = place(w, RING, 0, 0)
    gate, zg = ring['gate'], ring['gate']['z']

    # buildings
    lh = place(w, LONGHOUSE, *LONGHOUSE_AT)['halls'][0]
    # doors toward the middle: the western dwellings are mirrored (door in the east gable)
    dw = []
    for x, z, v in DWELLINGS:
        d = place(w, DWELLING[v], x, z, mirror=x < 0)['halls'][0]
        d['door_gable_x'] = d['x1'] if x < 0 else d['x0']
        dw.append(d)
    sm = place(w, SMITHY, *SMITHY_AT)['halls'][0]
    ex, ez = ENCHANTING_AT
    eh = place(w, ENCHANTING, ex, ez, keep=lambda x, y, z: not any(
        x0 <= x <= x1 and z0 <= z <= z1 for x0, x1, z0, z1 in ENCHANTING_DROP))['halls'][0]
    jt = {'ship': place(w, JETTY, 0, SHORE_Z)['ship']}
    farm = place_site(w, FARM, FARM_SITE, turn=2)
    pens = place_site(w, PENS, PENS_SITE, turn=2)
    gran = place_site(w, GRANARY, GRANARY_SITE)
    tw = ring['tower']

    # paths: gate to the longhouse door and on round it, branches to each door
    door = (lh['door_x'], lh['z0'] - 1)
    line(w, (0, zg + 1), (0, -20), 4)
    line(w, (0, -20), (door[0], -12), 3)
    line(w, (door[0], -12), door, 3)
    line(w, (0, zg - 1), (0, SHORE_Z + 2), 4)                       # gate down to the jetty
    for x in range(-2, 2):
        w.put(x, 0, SHORE_Z + 1, 'spruce_planks'); w.put(x, 0, SHORE_Z, 'spruce_planks')
    yard_z = lh['z0'] - lh['eave'] - 2                 # the lane in front of the hall
    line(w, (lh['x0'] - 4, yard_z), (lh['x1'] + 4, yard_z), 2)
    line(w, (lh['x0'] - 4, yard_z), (lh['x0'] - 4, lh['zc'] + 10), 2)
    line(w, (lh['x1'] + 4, yard_z), (lh['x1'] + 4, lh['zc'] + 10), 2)
    line(w, (lh['x0'] - 4, lh['zc'] + 10), (lh['x1'] + 4, lh['zc'] + 10), 2)
    for d in dw:
        east = d['door_gable_x'] == d['x1']
        start = d['door_gable_x'] + (2 if east else -2)
        tx = lh['x0'] - 4 if east else lh['x1'] + 4          # the hall's side lane on the door's side
        if abs(start) < abs(tx):                             # a door inside the lane (behind the hall): straight down
            tx = d['door_gable_x'] + (4 if east else -3)     # to the back lane 3 and 4 out, clear of the chopping block
        line(w, (start, d['zc']), (tx, d['zc']), 2)
        line(w, (tx, d['zc']), (tx, max(min(d['zc'], lh['zc'] + 10), yard_z)), 2)
    line(w, (sm['x0'] - 3, sm['zc']), (0, sm['zc']), 2)
    # the farmstead lane east from the hall's east side lane, past the farm's and the pens' gates,
    # and the granary yard's two paths down to it
    own = {(x, z) for st in (farm, pens, gran) for (x, y, z) in st.world.blocks if y == 0}
    line(w, (lh['x1'] + 4, FARM_LANE_Z), (FARM_LANE_TO, FARM_LANE_Z), 2, skip=own)
    for x in GRANARY_PATHS:
        line(w, (x, FARM_LANE_Z), (x, GRANARY_SITE[1]), 3, skip=own)
    for x, z in FARM_LANTERNS:
        K.lantern_post(w, x, z)
    # on up the axis from the back lane to the enchanting house's porch path, edged in gravel
    back_z = lh['zc'] + 10
    porch_z = eh['z0'] + eh['porch']['zp'] - 1          # the porch's front step (zp: from the front wall)
    line(w, (eh['door_x'], back_z), (eh['door_x'], porch_z), 3)
    for z in range(back_z + 2, porch_z + 1):
        lay(w, eh['door_x'] - 2, z, 'gravel'); lay(w, eh['door_x'] + 2, z, 'gravel')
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
    return w, {'lh': lh, 'dw': dw, 'sm': sm, 'tw': tw, 'jt': jt, 'gate': gate, 'zg': zg, 'door': door, 'eh': eh,
               'farm': farm, 'pens': pens, 'gran': gran}


world, info = build()


def main():
    os.makedirs(OUT, exist_ok=True)
    w, i = world, info
    lh, dw, sm, jt, g, eh = i['lh'], i['dw'], i['sm'], i['jt'], i['gate'], i['eh']
    lantern = (eh['xm'] + 0.5, eh['top'](eh['xm'], eh['zc']) + 8, eh['zc'] + 0.5)   # the lantern's roof, over the table
    runes = (eh['x0'] + 17.5, 3, eh['z0'] + 4.5)                                   # the amethyst seeing stone
    zc, top = lh['zc'], lh['top']
    ship = jt['ship']
    tx, tz = TOWER_AT
    note = (f'Palisade ring {RING_D} across drawn out {RING_EAST} east, gate {GATE_W} wide toward the water; '
            f'longhouse 29 x 11, four dwellings 11 x 7 (two porch, two store-wing), smithy 9 x 7, enchanting house '
            f'13 x 9; farm fenced 25 x 40, granary 11 x 7 raised 3 with a 13 x 9 store house, animal pens 33 x 30; '
            f'jetty, 23-long longship. All positions and sizes ESTIMATE (layout proposal).')
    farm, pens, gran = i['farm'], i['pens'], i['gran']
    f_beds = farm.point(5.5, 1, -17)                  # the crossing between the four beds
    f_barn = farm.point(5.5, 8, 3.5)                  # the barn's ridge
    g_hall = gran.point(5.5, 11, 3.5)                 # the granary's ridge
    g_store = gran.point(24.5, 9, 4.5)                # the store house's ridge
    p_path = pens.point(4.5, 1, -9.5)                 # the walking path between the pens, at the airlocks
    p_pigs = pens.point(14.5, 1, -7.5)
    p_sheep = pens.point(-6.5, 1, -8.5)
    labels = [
        L('Longhouse: the chieftain\'s hall', (lh['xm'] + 0.5, top(lh['xm'], zc) + 1, zc + 0.5), 'right'),
        L('Dwelling with a porch', (dw[0]['xm'] + 0.5, dw[0]['top'](dw[0]['xm'], dw[0]['zc']) + 1, dw[0]['zc']), 'right'),
        L('Dwelling with a store wing', (dw[3]['xm'] + 0.5, dw[3]['top'](dw[3]['xm'], dw[3]['zc']) + 1, dw[3]['zc']), 'right'),
        L('Smithy', (sm['xm'] + 0.5, sm['top'](sm['xm'], sm['zc']) + 1, sm['zc']), 'left'),
        L('Enchanting house: the seer\'s lantern', lantern, 'right'),
        L('Palisade with fighting walk, drawn out east round the farmstead', (-28.5, 6, -28.5), 'right'),
        L('Farm: four watered crop beds', f_beds, 'left'),
        L('Granary raised on stilts', g_hall, 'left'),
        L('Store house with smoking hearth', g_store, 'left'),
        L('Animal pens: pigs and sheep', p_path, 'left'),
        L('Gate toward the water', (0, g['top'] + 2, i['zg']), 'left'),
        L('Watchtower', (tx + 2.5, 15, tz + 2.5), 'right'),
        L('Meeting place: fire ring and log seats', (MEETING_AT[0] + 0.5, 1.5, MEETING_AT[1] + 0.5), 'right'),
        L('Jetty', (0.5, 0.5, SHORE_Z - 6.5), 'right'),
        L('Fish racks on the beach', (-9.5, 2.5, SHORE_Z + 1), 'right'),
        L('Longship', (ship['mid'] + 1.5, ship['deck'] + 8, ship['zc']), 'left'),
    ]
    render(w, iso('front-left', yaw=35, pitch=40), f'{OUT}/frosthaven_village_iso.png', style=STYLE, scale=SC_ISO,
           title='Frosthaven village concept: from the water', note=note, labels=labels, refine=True)
    render(w, iso('back-right', yaw=35, pitch=40), f'{OUT}/frosthaven_village_iso_back.png', style=STYLE, scale=SC_ISO,
           title='Frosthaven village concept: from the landward side', note=note, refine=True, labels=[
               L('Longhouse: back slope and dragon finials', (lh['xb'] + 0.5, top(lh['xb'], zc) + 3.5, zc + 2.5), 'left'),
               L('Dwellings with store wings behind the hall', (dw[3]['xm'] + 0.5, dw[3]['top'](dw[3]['xm'], dw[3]['zc']) + 1, dw[3]['zc']), 'left'),
               L('Hay and wood stores', (5.5, 2, zc + 14.5), 'left'),
               L('Enchanting house: lantern over its enchanting table', lantern, 'left'),
               L('Rune stones round an amethyst seeing stone', runes, 'left'),
               L('Spruce woods outside the palisade', (TREES[3][0] + 0.5, 6, TREES[3][1] + 0.5), 'left'),
               L('Palisade: logs with sharpened tips', (-28.5, 6, 28.5), 'left'),
               L('Field barn', f_barn, 'right'),
               L('Granary on its stilts', g_hall, 'right'),
               L('Animal pens and feed byre', pens.point(4.5, 8, 3.5), 'right'),
           ])
    d = dw
    render(w, ortho('top'), f'{OUT}/frosthaven_village_plan.png', style=STYLE, scale=SC_PLAN, ruler=True, grid=False,
           ruler_every=5, title='Frosthaven village concept: site plan (water at the bottom)', note=note, refine=True,
           labels=[
               L('Longhouse (29 x 11)', (lh['xm'] + 4.5, 15, zc + 0.5), 'right'),
               L('Dwelling, porch', (d[0]['xm'] + 0.5, 15, d[0]['zc'] + 0.5), 'right'),
               L('Dwelling, store wing', (d[2]['xm'] + 0.5, 15, d[2]['zc'] + 0.5), 'right'),
               L('Dwelling, porch', (d[1]['xm'] + 0.5, 15, d[1]['zc'] + 0.5), 'right'),
               L('Dwelling, store wing', (d[3]['xm'] + 0.5, 15, d[3]['zc'] + 0.5), 'right'),
               L('Smithy', (sm['xm'] + 0.5, 15, sm['zc'] + 0.5), 'right'),
               L('Enchanting house (13 x 9)', (eh['xm'] + 0.5, 20, eh['zc'] + 4.5), 'right'),
               L('Rune stones', (runes[0], 20, runes[2]), 'right'),
               L('Watchtower', (tx + 2.5, 15, tz + 2.5), 'right'),
               L('Gate', (0, 15, i['zg'] + 0.5), 'right'),
               L('Meeting place', (MEETING_AT[0] + 0.5, 15, MEETING_AT[1] + 0.5), 'right'),
               L('Palisade: ring %d across, drawn out %d east' % (RING_D, RING_EAST), (-31.5, 15, 25.5), 'right'),
               L('Farm (fenced 25 x 40)', (f_beds[0], 20, f_beds[2]), 'left'),
               L('Field barn', (f_barn[0], 20, f_barn[2]), 'left'),
               L('Granary (11 x 7, raised 3)', (g_hall[0], 20, g_hall[2]), 'left'),
               L('Store house (13 x 9)', (g_store[0], 20, g_store[2]), 'left'),
               L('Pig pen', (p_pigs[0], 20, p_pigs[2]), 'left'),
               L('Sheep fold', (p_sheep[0], 20, p_sheep[2]), 'left'),
               L('Farmstead lane', (30.5, 15, FARM_LANE_Z), 'right'),
               L('Kitchen gardens', (d[1]['x1'] - 2.5, 15, d[1]['z0'] - 6.5), 'right'),
               L('Hay and wood stores', (5.5, 15, zc + 14.5), 'right'),
               L('Jetty', (0.5, 15, SHORE_Z - 6.5), 'right'),
               L('Fish racks', (-9.5, 15, SHORE_Z + 1.5), 'right'),
               L('Longship', (ship['mid'] + 4.5, 15, ship['zc'] + 0.5), 'left'),
               L('Beach', (-30.5, 15, SHORE_Z + 0.5), 'right'),
           ])
    from blockrender.export import export, Placement
    export(w, f'{OUT}/frosthaven_village_3d/frosthaven_village', formats=('litematic', 'nbt', 'html'),
           placement=Placement(offset=EXPORT_OFFSET), name='frosthaven_village',
           title='Frosthaven village concept', note='Layout proposal; all sizes estimates. Paste corner is a placeholder.')


if __name__ == '__main__':
    main()
