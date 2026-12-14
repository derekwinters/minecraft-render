"""Keeper's house renders from the layered tooling (style + buildings/animal_farm.json +
ward file + castlekit parts): isometric from the door side and from the yard side, plan,
interior cutaway, a section along the house, the yard, and the plot in the ward.

    python -m blockrender scenes/modular-castle/farmhouse_spec.py

    out/farmhouse_iso_front.png    door side (north, toward the armory and gate court)
    out/farmhouse_iso_yard.png     yard side: back door, fence, crop bed, pens space beyond
    out/farmhouse_plan.png         plan of the house and yard, roof off
    out/farmhouse_cutaway.png      interior: keeper's room, store, kitchen corner, loft (roof, front wall off)
    out/farmhouse_section.png      section along the house through the aisle (x), looking west
    out/farmhouse_context.png      the whole 16 x 48 module with the curtain beside it

Every number comes from the data files; the constants here only say what to show.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

from blockrender import render, iso, ortho, L, Style   # noqa: E402
from castlekit import Ward                             # noqa: E402
import farmhouse_export as A                           # noqa: E402

OUT = 'out'
LABEL_SIZE = 28             # ESTIMATE (view only): label font px
ISO_SCALE = 44              # ESTIMATE (view only): px per block, isometric views
CUT_SCALE = 62              # ESTIMATE (view only): px per block, cutaway / plan / section
CONTEXT_SCALE = 26          # ESTIMATE (view only): px per block, context view
YAW = 35                    # ESTIMATE (view only): turn toward the front face
HOUSE_CLIP_PAD = 1          # ESTIMATE (view only): blocks of yard shown past the house in house views


def main():
    os.makedirs(OUT, exist_ok=True)
    wd = Ward(A.WARD)
    st = Style(label_size=LABEL_SIZE, label_gap=14)
    rose = wd.rose()
    gx, _, gz, _ = wd.module_box(A.BID)
    g = wd.g
    w, mine, ctx, info, b = A.build(wd)
    lines, fails = A.check_crops(wd, w)
    print('\n'.join(lines))
    if fails:
        sys.exit(f'FAILED {fails}')
    m = b.m
    f = info['local']
    P = lambda x, y, z: (gx + x, g + y, gz + z)      # noqa: E731  module frame -> ward frame
    IX = lambda ix: m['offset'][0] + 1 + ix          # noqa: E731  inside column -> module x
    IZ = lambda iz: m['offset'][1] + 1 + iz          # noqa: E731
    alone = A.sub(w, mine)
    title = "Keeper's house on the animal farm"
    note = (f'{wd.summary()}; plots {[tuple(q) for q in wd.placements[A.BID]["plots"]]}, '
            f'{len(mine)} blocks with the pad layer; style {wd.style.name}')
    bx0, bx1, bz0, bz1 = f['box']
    yx0, yx1, yz0, yz1 = f['yard']
    cb = f['crops']
    top = f['top']
    p_clear = g + wd.style.p.clear                   # top clear row of the ground storey
    # ---- door side
    render(alone, iso('front-left', yaw=YAW), f'{OUT}/farmhouse_iso_front.png',
           clip={'z': (None, gz + yz0 + 1)},
           labels=[L('Dark oak door, accent surrounds', P(f['door'][0], 1.0, bz0), 'left'),
                   L('Steep deepslate-tile gable roof', P(bx0 + 4.5, f['ridge'] - 0.5, bz0 + 2.0), 'left'),
                   L('Big chimney on the east gable (campfire, smoke only)', P(*f['chimney']), 'right'),
                   L('Stone-brick walls on a cobblestone base', P(7.5, 1.5, bz0), 'left'),
                   L('Windows at floor + 1..2, sills in accent B', P(IX(8) + 0.5, 1.0, bz0), 'right')],
           title=f'{title}: door side (north, toward the gate court)', note=note, scale=ISO_SCALE,
           style=st, compass=rose)
    # ---- yard side
    render(alone, iso('back-right', yaw=YAW), f'{OUT}/farmhouse_iso_yard.png',
           clip={'z': (None, gz + yz1 + 3)},
           labels=[L('Back door onto the yard, path to the gate', P(f['back_door'][0], 1.0, bz1 + 0.5), 'left'),
                   L('Crop bed: 8 each of wheat, carrots, potatoes, beetroot', P(cb['rows']['wheat'] + 0.5, 1.0, cb['z'][0] + 3.5), 'left'),
                   L('Water channel (all farmland within 4)', P(cb['water_x'] + 0.5, 0.0, cb['z'][0] + 6.5), 'left'),
                   L('Water trough, composters, feed hay and barrel', P(11.5, 1.0, 13.5), 'right'),
                   L('Fence and gate to the pens, lantern posts', P(f['gate'][0] + 0.5, 1.5, yz1 + 0.5), 'right'),
                   L('Steep slate gable, chimney on the east gable', P(bx0 + 5.5, f['ridge'] - 0.5, bz1 - 1.5), 'right')],
           title=f'{title}: yard side (the pens would continue beyond the gate)', note=note,
           scale=ISO_SCALE, style=st, compass=rose)
    # ---- plan, roof off
    render(alone, ortho('top'), f'{OUT}/farmhouse_plan.png',
           clip={'y': (None, p_clear - 1), 'z': (None, gz + yz1 + 1)},
           labels=[L("Keeper's room: bed, chest, lantern", P(IX(0) + 0.5, 1.0, IZ(4) + 0.5), 'left'),
                   L('Feed store: hay, barrels, composter', P(IX(5) + 0.5, 1.0, IZ(4) + 0.5), 'left'),
                   L('Aisle: front door to back door', P(IX(6) + 0.5, 0.0, IZ(2) + 0.5), 'left'),
                   L('Furnace, smoker, barrel on the back wall', P(IX(8) + 0.5, 1.0, IZ(5) + 0.5), 'right'),
                   L('Hearth in the chimney breast', P(IX(9) + 0.5, 1.0, IZ(m['hearth_iz']) + 0.5), 'right'),
                   L('Serving table', P(IX(7) + 0.5, 1.0, IZ(1) + 0.5), 'right'),
                   L('Ladder to the loft', P(IX(m['ladder'][0]) + 0.15, 1.0, IZ(m['ladder'][1]) + 0.5), 'left'),
                   L('Crop bed 4 x 8, water channel', P(cb['water_x'] + 0.5, 0.0, cb['z'][0] + 2.5), 'left'),
                   L('Trough and composters', P(11.5, 1.0, 12.5), 'right'),
                   L('Fence gate', P(f['gate'][0] + 0.5, 1.0, yz1 + 0.5), 'right')],
           title=f'{title}: plan (ground storey, loft floor and roof off), front (door) at the bottom', note=note, scale=CUT_SCALE,
           style=st, compass=rose)
    # ---- interior cutaway: ground storey, front and west walls off, seen from the front-left
    render(alone, iso('front-left', yaw=YAW), f'{OUT}/farmhouse_cutaway.png',
           clip={'z': (gz + bz0 + 1, gz + bz1), 'x': (gx + bx0 + 1, gx + bx1), 'y': (None, p_clear - 1)},
           labels=[L("Keeper's room: bed, chest, hanging lantern", P(IX(0) + 0.5, 1.0, IZ(4) + 0.5), 'left'),
                   L('Partition with a door', P(IX(m['keeper']['partition_ix']) + 0.5, 1.5, IZ(3) + 0.5), 'left'),
                   L('Ladder to the hay loft', P(IX(m['ladder'][0]) + 0.15, 2.0, IZ(m['ladder'][1]) + 0.5), 'left'),
                   L('Feed store: hay and barrels', P(IX(5) + 0.5, 1.5, IZ(4) + 0.5), 'left'),
                   L('Furnace and smoker on the back wall', P(IX(7) + 1.0, 1.0, IZ(5) + 0.5), 'right'),
                   L('Hearth in the chimney breast', P(IX(9) + 0.5, 1.0, IZ(m['hearth_iz']) + 0.5), 'right'),
                   L('Serving table', P(IX(7) + 0.5, 1.0, IZ(1) + 0.5), 'right')],
           title=f'{title}: interior cutaway of the ground storey (front and west walls off)', note=note,
           scale=CUT_SCALE, style=st, compass=rose)
    # ---- section along the house, looking west, through the aisle
    sx = IX(m['door_ix'])
    render(alone, ortho('left'), f'{OUT}/farmhouse_section.png',
           clip={'x': (gx + sx + 1, gx + bx1), 'z': (None, gz + yz1 + 1)},
           labels=[L('Front door (north)', P(sx + 1.5, 2.5, bz0), 'right'),
                   L('Serving table', P(sx + 1.5, 1.2, IZ(1) + 0.5), 'right'),
                   L('Hay loft: bales and barrels', P(sx + 1.5, f['loft'] + 0.6, IZ(1) + 0.5), 'right'),
                   L('Back door onto the yard', P(sx + 1.5, 2.5, bz1), 'left'),
                   L('Kitchen corner: furnace, smoker on the back wall', P(sx + 1.5, 1.2, IZ(5) + 0.5), 'left'),
                   L('Loft floor, 2 thick', P(sx + 1.5, f['loft'] - 1, IZ(4) + 0.5), 'left'),
                   L('Fence gate and lantern post', P(f['gate'][0] + 0.5, 2.5, yz1 + 0.5), 'left')],
           title=f'{title}: section through the east half, looking west', note=note,
           scale=CUT_SCALE, style=st, compass=rose)
    # ---- the whole module in the ward
    render(A.sub(w, mine | ctx), iso('back-right', yaw=YAW), f'{OUT}/farmhouse_context.png',
           labels=[L("Keeper's house at the gate end", P(7.5, f['ridge'], 6.0), 'right'),
                   L('Keeper\'s yard: crops, trough, fence', P(7.5, 1.0, 15.5), 'right'),
                   L('Open pen space: z 21..45, 12 wide, left free', P(8.0, 0.0, 33.0), 'right'),
                   L('Curtain wall, west run', (gx - 3.5, g + 3.5, gz + 20), 'left')],
           title=f'{title}: the 16 x 48 module with the curtain', note=note, scale=CONTEXT_SCALE,
           style=st, compass=rose)


if __name__ == '__main__':
    main()
