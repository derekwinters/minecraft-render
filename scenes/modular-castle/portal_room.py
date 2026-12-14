"""Nether portal room in the lava house (plot (3, 2), chunk 168, -12): checks and renders.

The room is the `portal_room` variant of buildings/lava_house.json (overlay
castlekit/forms/lava_house_portal.py): the real ward-style lava house with its smelting hall,
plus a 4 x 5 portal, drop-off barrel, smithing / crafting wall and armour stand in the UPPER
storey's back room. Every dimension is a measurement in the spec variant (with its source);
this file holds view settings only.

    python -m blockrender scenes/modular-castle/portal_room.py

    out/portal_room_iso_ward.png      exterior from the ward side (unchanged by the room)
    out/portal_room_cutaway.png       upper storey back room, roof and near walls off
    out/portal_room_plan_upper.png    upper storey plan (roof off)
    out/portal_room_plan_ground.png   ground floor plan: the smelting hall fills the back room
    out/portal_room_section_ns.png    section along the portal plane (cut through the frame)
    out/portal_room_section_ew.png    section across the portal: sunk row, ground floor below
    out/portal_room_wall.png          close-up: work wall and drop-off
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

from blockrender import render, iso, ortho, L, Style   # noqa: E402
from castlekit import Ward                             # noqa: E402
import portal_room_export as E                         # noqa: E402

OUT = 'out'
LABEL_SIZE = 26             # ESTIMATE (view only): label font px
ISO_SCALE = 44              # ESTIMATE (view only): px per block, exterior
CUT_SCALE = 70              # ESTIMATE (view only): px per block, cutaway
PLAN_SCALE = 62             # ESTIMATE (view only): px per block, plans
SEC_SCALE = 62              # ESTIMATE (view only): px per block, sections
CLOSE_SCALE = 100           # ESTIMATE (view only): px per block, close-up
YAW = 55                    # ESTIMATE (view only)
CUT_PITCH = 32              # ESTIMATE (view only)


def main():
    os.makedirs(OUT, exist_ok=True)
    wd = Ward(E.WARD)
    st = Style(label_size=LABEL_SIZE, label_gap=14)
    rose = wd.rose()
    gx, _, gz, _ = wd.module_box(E.BID)
    g = wd.g
    Y = lambda y: y + wd.dy()                                  # noqa: E731
    P = lambda x, y, z: (gx + x, g + y, gz + z)                # noqa: E731  plot frame -> ward frame
    w, mine, ctx, info, b = E.build(wd)
    alone = E.A.sub(w, mine)
    f, pr = info['local'], info['portal']
    print('\n'.join(info['checks']))
    wl = f['hole']
    well = (sum(c[0] for c in wl) / len(wl) + .5, sum(c[1] for c in wl) / len(wl) + .5)   # stairwell centre

    bx0, bx1, bz0, bz1 = f['box']
    ix0, ix1, iz0, iz1 = f['interior']
    upper, top = f['upper'], f['top']
    fx0, yb, fz, fx1, ftop = pr['frame']
    fc = pr['cells']['frame']
    pfx, pfz = fc[0][0], sorted(c[1] for c in fc)             # plot-frame: frame plane x, z range
    note = (f'{wd.summary()}; plot {tuple(wd.placements[E.BID]["plots"][0])}, variant portal_room, '
            f'{pr["blocks"]} blocks added or replaced (all at Y {Y(g + 5)} and above)')
    title = 'Lava house with the Nether portal room'
    # ---- exterior (unchanged, ward side)
    render(alone, iso('back-left', yaw=YAW), f'{OUT}/portal_room_iso_ward.png',
           labels=[L('Iron double door onto the lane', P(bx0, 1.2, (bz0 + bz1) / 2 + 0.5), 'left'),
                   L('Heat-vent stack, trapdoor-ring chimney', P(*f['vent'][0], ) if False else
                     P(f['vent'][0][0] + .5, f['stack_top'] + .6, f['vent'][0][1] + .5), 'right'),
                   L('Exterior is the plain lava house, nothing added', P(bx0 + 4.0, top + 0.5, bz0), 'right')],
           title=f'{title}: exterior from the ward side (unchanged)', note=note, scale=ISO_SCALE,
           style=st, compass=rose)
    # ---- cutaway of the upper storey: roof deck and the near walls off
    cl = {'y': (None, g + upper + 4), 'x': (gx + bx0 + 1, None), 'z': (None, gz + bz1 - 1)}
    render(alone, iso('back-left', yaw=45, pitch=CUT_PITCH), f'{OUT}/portal_room_cutaway.png',
           clip={'y': (None, g + top - 2), 'x': (gx + bx0 + 1, None), 'z': (None, gz + bz1 - 1)},
           labels=[L('Obsidian frame 4 x 5, bottom row sunk in the upper slab', P(*pr['column']), 'left'),
                   L('Nether portal 2 x 3 (lit), glows softly', P(*pr['centre']), 'right'),
                   L('Approach: blackstone threshold', P(*pr['approach']), 'left'),
                   L('Back exit: blackstone threshold', P(*pr['back']), 'right'),
                   L('Corridor round the frame joins both sides', P(*pr['corridor']), 'right'),
                   L('Drop-off barrel on a sunk hopper, chest beside it', P(*pr['drop_barrel']), 'left'),
                   L('Smithing table, crafting table, stacked barrels', P(*pr['work']), 'left'),
                   L('Viewing hole over the lava, railed (unchanged)', P(f['rows'][0][0] + 1.0, upper, f['rows'][0][2] + 1.5), 'right'),
                   L('Stairwell, railed (unchanged)', P(well[0], upper + 0.6, well[1]), 'left')],
           title=f'{title}: upper storey back room, roof deck and near walls off', note=note,
           scale=CUT_SCALE, style=st, compass=rose)
    # ---- upper plan
    render(alone, ortho('top'), f'{OUT}/portal_room_plan_upper.png', clip={'y': (None, g + top - 2)},
           labels=[L('Portal frame (top row y 9), inner portal below', P(*pr['top']), 'right'),
                   L('Approach threshold', P(*pr['approach']), 'left'),
                   L('Back exit threshold', P(*pr['back']), 'right'),
                   L('Corridor round the frame', P(*pr['corridor']), 'right'),
                   L('Drop-off barrel and chest', P(*pr['drop_barrel']), 'left'),
                   L('Work wall: smithing, crafting, barrels', P(*pr['work']), 'left'),
                   L('Armour stand', P(*pr['stand']), 'right'),
                   L('Stairwell, railed (unchanged)', P(well[0], upper, well[1]), 'left'),
                   L('Viewing holes over the lava (unchanged)', P(f['rows'][0][0] + 2.5, upper, f['rows'][0][2] + 1.0), 'right')],
           title=f'{title}: upper storey plan (roof off)', note=note, scale=PLAN_SCALE, style=st,
           compass=rose)
    # ---- ground plan: why the portal is not here
    h = f['hall']
    render(alone, ortho('top'), f'{OUT}/portal_room_plan_ground.png', clip={'y': (None, g + 3)},
           labels=[L('Smelting hall: 4 furnaces, hoppers, chests fill the back room', P(*h['furnaces'][1]), 'left'),
                   L('Working aisle, 1 wide: no room for a 4 x 5 frame and approach cells', P(*h['stand']), 'right'),
                   L('Ingot-out chest and its aisle cell', P(*h['out']), 'right'),
                   L('Cauldron hall: 20 cauldrons under the lava strips', P(f['rows'][0][0] + 2.5, 0.0, f['rows'][0][2] + 1.5), 'right'),
                   L('Central aisle, 4 wide, stays open: no frame here', P(f['rows'][0][0] + 2.5, 0.0, (f['rows'][0][3] + f['rows'][1][2]) / 2 + 0.5), 'left')],
           title=f'{title}: ground floor plan, unchanged (cut at y 3)', note=note, scale=PLAN_SCALE,
           style=st, compass=rose)
    # ---- section along the portal plane (cut through the frame, looking toward +x of the plot frame)
    xc = pfx
    render(alone, ortho('left'), f'{OUT}/portal_room_section_ns.png', clip={'x': (gx + xc, None)},
           ruler=True, grid=True,
           ruler_hmap=lambda z: wd.xz(0, z)[1], ruler_vmap=lambda y: y + wd.dy(),
           ruler_hfmt=lambda v: str(wd.xz(0, v)[1]) if wd.xz(0, v)[1] % 5 == 0 else '',
           ruler_htitle='Z (world)', ruler_vtitle='Y (world)',
           labels=[L(f'Frame top row Y {Y(g + ftop)}, under the roof deck', P(*pr['top']), 'right'),
                   L('Inner portal 2 x 3, Y 99..101', P(*pr['centre']), 'left'),
                   L(f'Frame bottom row Y {Y(g + yb)}, sunk in the slab', P(*pr['bottom']), 'right'),
                   L(f'Upper slab lower row Y {Y(g + yb - 1)} kept: ground ceiling unchanged', P(*pr['slab']), 'left'),
                   L('Corridor beside the frame', P(*pr['corridor']), 'left'),
                   L('Ground floor below: lava strip, curb, hall unchanged', P(pfx + 0.5, 1.5, f['rows'][0][2] + 1.5), 'right'),
                   L('Roof deck, 2 thick', P(pfx + 0.5, top - 0.5, pfz[1] + 0.5), 'right')],
           title=f'{title}: section at X {wd.xz(gx + xc, 0)[0]} through the frame, looking east', note=note,
           scale=SEC_SCALE, style=st, compass=rose)
    # ---- section across the portal (cut at the first inner cell's z)
    zc = pfz[1] - 1
    render(alone, ortho('front'), f'{OUT}/portal_room_section_ew.png', clip={'z': (gz + zc, None)},
           ruler=True, grid=True,
           ruler_hmap=lambda x: wd.xz(x, 0)[0], ruler_vmap=lambda y: y + wd.dy(),
           ruler_hfmt=lambda v: str(wd.xz(v, 0)[0]) if wd.xz(v, 0)[0] % 5 == 0 else '',
           ruler_htitle='X (world)', ruler_vtitle='Y (world)',
           labels=[L('Frame column, y 5..9', P(pfx + 0.5, upper + 2.0, zc + 0.5), 'right'),
                   L('Approach side (blackstone threshold in the floor top row)', P(pfx - 0.5, upper - 0.5, zc + 0.5), 'left'),
                   L('Back exit side', P(pfx + 1.5, upper - 0.5, zc + 0.5), 'right'),
                   L('Sunk bottom row y 5, slab y 4 beneath', P(pfx + 0.5, 4.5, zc + 0.5), 'left'),
                   L('Smelting hall below (ore chest, hopper, furnace), unchanged', P(h['furnaces'][1][0], 1.5, zc + 0.5), 'right'),
                   L('Roof deck', P(pfx + 0.5, top - 0.5, zc + 0.5), 'left')],
           title=f'{title}: section across the portal at Z {wd.xz(0, gz + zc)[1]}, looking south',
           note=note, scale=SEC_SCALE, style=st, compass=rose)
    # ---- close-up: work wall and drop-off
    render(alone, iso('back-left', yaw=45, pitch=CUT_PITCH), f'{OUT}/portal_room_wall.png',
           clip={'y': (None, g + top - 2), 'x': (gx + bx0 + 1, None), 'z': (None, gz + bz1 - 1)},
           labels=[L('Smithing table', P(*pr['smith']), 'left'),
                   L('Crafting table', P(*pr['craft']), 'left'),
                   L('Two stacked barrels', P(*pr['barrels']), 'left'),
                   L('Drop-off barrel on a hopper sunk in the floor', P(*pr['drop_barrel']), 'right'),
                   L('Portal frame', P(*pr['column']), 'right')],
           title=f'{title}: work wall and drop-off', note=note, scale=CLOSE_SCALE, style=st,
           compass=rose)


if __name__ == '__main__':
    main()
