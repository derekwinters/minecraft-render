"""Lava house renders from the layered tooling (style + buildings/lava_house.json +
ward file + castlekit parts): isometric views from the ward and field sides, the
west elevation, the ground and upper plans, an interior cutaway, a section along a
cauldron row, a cross-section through both rows, and the plot in the ward beside the
stonemason and the curtain.

    python -m blockrender scenes/greymantle/lava_house_spec.py

    out/lava_house_iso_ward.png        from the ward side (west): door, lane, roof
    out/lava_house_iso_field.png       from the field side (east): heat-vent stack, back wall
    out/lava_house_elevation.png       west elevation (door side) with world rulers
    out/lava_house_plan_ground.png     ground floor plan: cauldron rows, lava strips, curb, stair
    out/lava_house_plan_upper.png      upper storey plan: viewing holes, railings, stairwell
    out/lava_house_cutaway.png         interior: roof and the near walls off
    out/lava_house_section.png         section along the north cauldron row
    out/lava_house_cross.png           cross-section through both rows (lava, curb, aisles)
    out/lava_house_hall_cutaway.png    smelting hall close-up: furnaces, hoppers, chests
    out/lava_house_hall_plan.png       smelting hall plan (ground, chests and hoppers)
    out/lava_house_hall_elevation.png  smelting hall seen from the aisle: ore / fuel / output stacks
    out/lava_house_stack.png           close-up of the trapdoor-ring chimney on the vent stack
    out/lava_house_context.png         the plot in the ward beside the stonemason and the curtain

Every number comes from the data files; the constants here only say what to show.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

from blockrender import render, iso, ortho, L, Style   # noqa: E402
from castlekit import Ward                             # noqa: E402
import lava_house_export as A                          # noqa: E402

OUT = 'out'
LABEL_SIZE = 28             # ESTIMATE (view only): label font px
ISO_SCALE = 44              # ESTIMATE (view only): px per block, isometric views
CUT_SCALE = 58              # ESTIMATE (view only): px per block, cutaway / plan / section
ELEV_SCALE = 62             # ESTIMATE (view only): px per block, elevation
SMELT_SCALE = 90           # ESTIMATE (view only): px per block, smelting hall close-ups
STACK_SCALE = 90            # ESTIMATE (view only): px per block, the chimney close-up
CONTEXT_SCALE = 30          # ESTIMATE (view only): px per block, context view
YAW = 55                    # ESTIMATE (view only): camera turned toward the side faces
NEIGHBOUR = 'stonemason'    # ward file: the plot across the north lane, (3, 0) (USER, Dec 2026: the stonemason moved
                            # into the front-east corner in front of the lava house; it was across the west lane, (2, 1))
NEIGHBOUR_NAME = 'Stonemason'
CONTEXT_YAW_N = 70          # ESTIMATE (view only): context view from the west when the neighbour is north
CUT_PITCH = 30              # ESTIMATE (view only): cutaway camera pitch, degrees


def main():
    os.makedirs(OUT, exist_ok=True)
    wd = Ward(A.WARD)
    st = Style(label_size=LABEL_SIZE, label_gap=14)
    rose = wd.rose()
    gx, _, gz, _ = wd.module_box(A.BID)
    g = wd.g
    Y = lambda y: y + wd.dy()                       # noqa: E731  world Y of a design y
    w, mine, ctx, info, b = A.build(wd)
    f = info['local']
    P = lambda x, y, z: (gx + x, g + y, gz + z)      # noqa: E731  module frame -> ward frame
    acc = {t: (b.roles.text(t)[0].upper() + b.roles.text(t)[1:], pt, side) for t, pt, side in info['accents']}
    lab = lambda key, side=None: L(*(lambda t, pt, s: (t, pt, side or s))(*acc[key]))   # noqa: E731
    key = lambda start: [k for k in acc if k.startswith(start)][0]                       # noqa: E731
    alone = A.sub(w, mine)
    title = 'Lava house'
    note = (f'{wd.summary()}; plot {tuple(wd.placements[A.BID]["plots"][0])} = chunk '
            f'{wd.xz(gx, gz)[0] // 16}, {wd.xz(gx, gz)[1] // 16}, {len(mine)} blocks with the pad layer; '
            f'style {wd.style.name}')
    bx0, bx1, bz0, bz1 = f['box']
    ix0, ix1, iz0, iz1 = f['interior']
    upper, top = f['upper'], f['top']
    (rn, rs) = sorted(f['rows'], key=lambda r: r[2])        # north row, south row (ward z)
    vx, vz = f['vent'][0]
    fx, fy, fz = f['fire']
    # ---- ward side (west): the iron door onto the lane
    render(alone, iso('back-left', yaw=YAW), f'{OUT}/lava_house_iso_ward.png',
           labels=[lab(key('Iron double door'), 'left'),
                   lab(key('Lanterns'), 'left'),
                   lab(key('{A} band'), 'left'),
                   lab(key('Upper windows'), 'left'),
                   lab(key('Hipped'), 'right'),
                   lab(key('Heat-vent'), 'right'),
                   L(f'Walls to Y {Y(g + top)}, ridge Y {Y(g + f["ridge"])}, walking level Y '
                     f'{wd.world()["walk_y"]}', P(bx0, 9.5, bz0 + 3.5), 'left'),
                   L('Gravel lane in the plot border', P(bx0 - 1.5, 0, bz0 + 4.5), 'left')],
           title=f'{title}: ward side (door onto the lane)', note=note, scale=ISO_SCALE, style=st,
           compass=rose)
    # ---- field side (east, curtain left out)
    render(alone, iso('front-right', yaw=YAW), f'{OUT}/lava_house_iso_field.png',
           labels=[L('Heat-vent stack: trapdoor-ring chimney', P(vx + 0.5, f['stack_top'] + 0.6, vz + 0.5), 'right'),
                   lab(key('Hipped'), 'right'),
                   L('Back wall, against the curtain (curtain left out)', P(bx1 + 1.0, 3.5, (bz0 + bz1) / 2 + 0.5), 'right'),
                   L('Cobblestone base course', P(bx1 + 1.0, 0.5, bz0 + 3.5), 'right'),
                   L('Eaves course, deepslate bricks', P(bx1 + 1.0, top + 0.5, bz0 + 2.5), 'right'),
                   L('Gravel lane', P(bx0 + 3.0, 0, bz0 - 1.0), 'left')],
           title=f'{title}: field side (curtain left out)', note=note, scale=ISO_SCALE, style=st,
           compass=rose)
    # ---- west elevation
    render(alone, ortho('left'), f'{OUT}/lava_house_elevation.png',
           labels=[lab(key('Iron double door'), 'left'),
                   lab(key('Lanterns'), 'right'),
                   lab(key('Hipped'), 'right'),
                   L('Heat-vent stack behind the ridge', P(vx + 0.5, f['stack_top'] - 0.5, vz + 0.5), 'right'),
                   L(f'Diorite band, upper slab Y {Y(g + 4)}..{Y(g + 5)}', P(bx0, 4.5, bz0 + 9.5), 'left'),
                   L(f'Upper windows Y {Y(g + upper + 1)}..{Y(g + upper + 2)}', P(bx0, upper + 1.5, bz0 + 6.0), 'left')],
           title=f'{title}: west elevation (door side)', note=note, scale=ELEV_SCALE, style=st,
           compass=rose, ruler=True, ruler_hmap=lambda z: wd.xz(0, z)[1],
           ruler_vmap=lambda y: y + wd.dy(),
           ruler_hfmt=lambda v: str(wd.xz(0, v)[1]) if wd.xz(0, v)[1] % 5 == 0 else '',
           ruler_htitle='Z (world)', ruler_vtitle='Y (world)')
    # ---- plans
    ly = f['upper'] - 3                                          # lava row y 3
    render(alone, ortho('top'), f'{OUT}/lava_house_plan_ground.png',
           clip={'y': (None, g + ly)},
           labels=[L('Door, 4-wide central aisle', P(bx0 + 0.5, 0.5, (bz0 + bz1) / 2 + 0.5), 'left'),
                   L('North row: 10 cauldrons under 10 lava sources', P(rn[0] + 2.5, 3.5, rn[2] + 1.0), 'right'),
                   L('South row: 10 cauldrons under 10 lava sources', P(rs[0] + 2.5, 3.5, rs[2] + 1.0), 'left'),
                   L('Curb, polished deepslate (28)', P(rn[0] + 0.5, 3.5, rn[3] + 1.5), 'right'),
                   L('Stair along the back wall', P(ix1 + 0.5, 1.5, 8.5), 'left'),
                   L('Smelting hall in the back room (close-ups below)', P(ix1 - 1.0, 0.0, (bz0 + bz1) / 2 + 0.5), 'right'),
                   L('Lava strips are 2 x 5, 20 sources', P(rn[0] + 4.5, 3.5, rn[2] + 0.5), 'right')],
           title=f'{title}: ground floor plan (upper slab and roof off)', note=note,
           scale=CUT_SCALE, style=st, compass=rose)
    render(alone, ortho('top'), f'{OUT}/lava_house_plan_upper.png',
           clip={'y': (None, g + upper + 1)},
           labels=[L('Viewing hole over the north lava strip, railed', P(rn[0] + 2.5, upper, rn[2] + 1.0), 'right'),
                   L('Viewing hole over the south lava strip, railed', P(rs[0] + 2.5, upper, rs[2] + 1.0), 'left'),
                   L('Walkway between the holes', P(rn[0] + 2.5, upper, (rn[3] + rs[2]) / 2 + 0.5), 'left'),
                   L('Dripstone corner posts with stalagmites', P(rn[0] + 0.5, upper + 1.5, rn[2] - 0.5), 'right'),
                   L('Stairwell, railed', P(ix1 + 0.5, upper, 8.5), 'left'),
                   L('Free room upstairs', P(ix1 - 1.0, upper, (bz0 + bz1) / 2 + 0.5), 'right')],
           title=f'{title}: upper storey plan (roof off)', note=note,
           scale=CUT_SCALE, style=st, compass=rose)
    # ---- interior cutaway: roof, west wall and the south side wall off
    render(alone, iso('back-left', yaw=45, pitch=CUT_PITCH), f'{OUT}/lava_house_cutaway.png',
           clip={'y': (None, g + upper + 3), 'x': (gx + bx0 + 1, None), 'z': (None, gz + bz1 - 1)},
           labels=[L('Viewing hole, railed (slab y 4..5 open)', P(rn[0] + 3.5, upper, rn[2] + 1.0), 'right'),
                   L('Lava source, 2 x 5 strip (y 3)', P(rs[0] + 0.2, 3.5, rs[2] + 1.0), 'right'),
                   L('Dripstone block root (y 2)', P(rs[0] + 0.2, 2.5, rs[2] + 1.0), 'right'),
                   L('Pointed dripstone, one per column (y 1)', P(rs[0] + 0.2, 1.5, rs[2] + 1.0), 'right'),
                   L('Cauldron right under the tip (y 0)', P(rs[0] + 0.2, 0.5, rs[2] + 1.0), 'right'),
                   L('Curb, polished deepslate', P(rs[0] + 1.5, 3.5, rs[3] + 1.5), 'right'),
                   L('Central aisle, 4 wide', P(rn[0] + 3.5, 0.0, (rn[3] + rs[2]) / 2 + 0.5), 'left'),
                   L('Stair along the back wall', P(ix1 + 0.5, 2.5, 8.5), 'left'),
                   L('Smelting hall in the back room', P(ix1 - 1.0, 0.2, (bz0 + bz1) / 2 + 0.5), 'left'),
                   L('Stairwell, railed', P(ix1 + 0.5, upper + 0.6, 8.5), 'left')],
           title=f'{title}: interior cutaway', note=note + ' (roof, west wall and south wall off)',
           scale=CUT_SCALE, style=st, compass=rose)
    # ---- smelting hall (USER request): close-up cutaway, plan and elevation from the aisle
    h = f['hall']
    hx0, hx1, hz0, hz1 = h['box']
    hall_clip = {'x': (gx + hx0, gx + hx1 + 1), 'z': (gz + hz0, None)}
    hall_clip = {'x': (gx + hx0, None), 'z': (gz + hz0, gz + hz1)}
    fr = h['furnaces']
    hall_labels = [L('Blast furnaces and furnaces, fronts to the aisle', P(*fr[1]), 'left'),
                   L('Ore-in chest over a down hopper (y 2 / 1)', P(*h['ore'][2]), 'right'),
                   L('Fuel chest (lava buckets) over a side hopper', P(*h['fuel'][1]), 'right'),
                   L('Output hoppers under the furnaces (floor layer)', P(fr[3][0], fr[3][1] - 1.0, fr[3][2]), 'left'),
                   L('Output chain to the ingot-out chest', P(*h['chain']), 'right'),
                   L('Ingot-out chest', P(*h['out']), 'right'),
                   L('Aisle in front of the furnaces', P(*h['stand']), 'left')]
    render(alone, iso('back-left', yaw=45, pitch=CUT_PITCH), f'{OUT}/lava_house_hall_cutaway.png',
           clip={'y': (None, g + 3), **hall_clip}, labels=hall_labels,
           title=f'{title}: smelting hall, close-up (upper floor, roof and the west wall off)',
           note=note, scale=SMELT_SCALE, style=st, compass=rose)
    render(alone, ortho('top'), f'{OUT}/lava_house_hall_plan.png',
           clip={'y': (None, g), **hall_clip},
           labels=[L('Furnace row: 2 blast furnaces + 2 furnaces (y 0)', P(*fr[1]), 'left'),
                   L('Fuel hoppers beside the furnaces, pointing in (chests above cut off)', P(h['fuel'][2][0], 0.5, h['fuel'][2][2]), 'right'),
                   L('Ore hoppers and chests sit over the furnaces (cut off here)', P(fr[3][0], 0.9, fr[3][2]), 'left'),
                   L('Output hopper chain (floor layer), pointing east', P(*h['chain']), 'right'),
                   L('Ingot-out chest', P(*h['out']), 'right'),
                   L('Standing cell in front of the ingot-out chest', P(*h['stand']), 'left')],
           title=f'{title}: smelting hall plan (cut at the furnace row, y 0)',
           note=note, scale=SMELT_SCALE, style=st, compass=rose)
    render(alone, ortho('left'), f'{OUT}/lava_house_hall_elevation.png',
           clip={'y': (None, g + 3), 'x': (gx + hx0 + 1, None)},
           labels=[L('Ore-in chest', P(*h['ore'][0]), 'left'),
                   L('Ore hopper, pointing down into the furnace', P(h['ore'][1][0], h['ore'][1][1] - 1.0, h['ore'][1][2]), 'right'),
                   L('Blast furnace', P(*fr[0]), 'left'),
                   L('Furnace', P(*fr[1]), 'right'),
                   L('Fuel chest, lava buckets', P(*h['fuel'][0]), 'right'),
                   L('Fuel hopper pointing into the furnace side', P(h['fuel'][0][0], h['fuel'][0][1] - 1.0, h['fuel'][0][2]), 'left'),
                   L('Output hopper in the floor layer', P(fr[2][0], fr[2][1] - 1.0, fr[2][2]), 'left')],
           title=f'{title}: smelting hall seen from the aisle',
           note=note, scale=SMELT_SCALE, style=st, compass=rose)
    # ---- section along the north row (looking from the north, row cell z at rn[2] + 1)
    zc = rn[2] + 1
    render(alone, ortho('front'), f'{OUT}/lava_house_section.png',
           clip={'z': (gz + zc, None)}, ruler=True,
           ruler_hmap=lambda x: wd.xz(x, 0)[0], ruler_vmap=lambda y: y + wd.dy(),
           ruler_hfmt=lambda v: str(wd.xz(v, 0)[0]) if wd.xz(v, 0)[0] % 5 == 0 else '',
           ruler_htitle='X (world)', ruler_vtitle='Y (world)',
           labels=[L(f'Lava source Y {Y(g + 3)} (5 in the row)', P(rn[0] + 1.5, 3.6, zc + 0.5), 'right'),
                   L(f'Dripstone block root Y {Y(g + 2)}', P(rn[0] + 2.5, 2.5, zc + 0.5), 'right'),
                   L(f'Pointed dripstone Y {Y(g + 1)}, one per column', P(rn[0] + 3.5, 1.5, zc + 0.5), 'right'),
                   L(f'Cauldron Y {Y(g)} (fills from the drip)', P(rn[0] + 4.5, 0.5, zc + 0.5), 'right'),
                   L('Viewing hole, slab open', P(rn[0] + 2.5, 5.0, zc + 0.5), 'right'),
                   L('Curb at the strip end', P(rn[0] + 6.0, 3.5, zc + 0.5), 'left'),
                   L('Front wall (door wall) closes the strips', P(bx0 + 0.5, 3.5, zc + 0.5), 'left'),
                   L('Roof deck, 2 thick', P(rn[0] + 3.0, top - 0.5, zc + 0.5), 'left'),
                   L('Heat-vent grate in the deck, stack above', P(vx + 0.5, top - 1.0, vz + 0.5), 'right'),
                   ],
           title=f'{title}: section along the north cauldron row (Z {wd.xz(0, gz + zc)[1]}), looking south',
           note=note, scale=CUT_SCALE, style=st, compass=rose)
    # ---- cross-section through both rows (cut at module x of the middle of the rows)
    xc = rn[0] + 2
    render(alone, ortho('left'), f'{OUT}/lava_house_cross.png',
           clip={'x': (gx + xc, None)}, ruler=True, grid=True,
           ruler_hmap=lambda z: wd.xz(0, z)[1], ruler_vmap=lambda y: y + wd.dy(),
           ruler_hfmt=lambda v: str(wd.xz(0, v)[1]) if wd.xz(0, v)[1] % 5 == 0 else '',
           ruler_htitle='Z (world)', ruler_vtitle='Y (world)',
           labels=[L(f'Lava, both strips Y {Y(g + 3)}', P(xc + 0.5, 3.6, rs[2] + 0.5), 'left'),
                   L('Dripstone roots, pointed dripstone, cauldrons', P(xc + 0.5, 1.5, rs[2] + 0.5), 'left'),
                   L('Viewing hole over the north strip', P(xc + 0.5, 5.0, rn[2] + 1.0), 'right'),
                   L('Railing round the holes (y 6)', P(xc + 0.5, 6.6, rn[3] + 0.5), 'right'),
                   L('Walkway between the holes', P(xc + 0.5, 6.0, (rn[3] + rs[2]) / 2 + 0.5), 'right'),
                   L('Viewing hole over the south strip', P(xc + 0.5, 5.0, rs[2] + 1.0), 'left'),
                   L('Curb (polished deepslate), 3 clear rows under it', P(xc + 0.5, 3.4, rs[3] + 1.0), 'left'),
                   L('Central aisle, 4 wide', P(xc + 0.5, 0.2, (rn[3] + rs[2]) / 2 + 0.5), 'right'),
                   L('Roof deck, 2 thick', P(xc + 0.5, top - 0.5, rs[2] + 0.5), 'left'),
                   L('Upper slab, 2 thick (y 4..5)', P(xc + 0.5, 4.5, rn[3] + 1.5), 'right')],
           title=f'{title}: cross-section through both rows (X {wd.xz(gx + xc, 0)[0]}), looking east',
           note=note, scale=CUT_SCALE, style=st, compass=rose)
    # ---- the chimney: trapdoor ring round a hidden campfire on the vent stack
    render(alone, iso('front-right', yaw=YAW), f'{OUT}/lava_house_stack.png',
           clip={'y': (g + top - 1, None)},
           labels=[L('Campfire inside the ring: flame hidden from the sides', P(vx + 0.5, fy + 0.4, vz + 0.5), 'right'),
                   L('One ring of open pale-oak trapdoors', P(vx - 0.1, fy + 0.5, vz + 0.5), 'left'),
                   L('Stone heat-vent stack, 2 x 1', P(vx + 0.5, fy - 2.5, vz + 0.5), 'right'),
                   L('Hipped deepslate-tile roof', P(bx1 - 4.0, top + 3.0, bz0 + 4.0), 'left')],
           title=f'{title}: vent stack with the ward chimney (trapdoor ring)', note=note,
           scale=STACK_SCALE, style=st, compass=rose)
    # ---- context in the ward: the neighbour across the lane, the curtain, the lava house
    nb = NEIGHBOUR
    w2, own2, _, _ = wd.build(ids=A.RING_IDS + [nb, A.BID], pads=True, curtain=True)
    tx0, tx1, tz0, tz1 = wd.module_box(nb)
    cx0, cz0 = min(tx0, gx), min(tz0, gz)                   # both plots' corner
    pads = {p for p in own2.get('pads', ()) if p[1] == g - 1 and cx0 <= p[0] <= gx + 15
            and cz0 - 1 <= p[2] <= gz + 15}
    ring = set(own2['curtain']) | set().union(*(own2.get(k, set()) for k in A.RING_IDS))
    near = {p for p in ring if cx0 - 2 <= p[0] <= gx + 21 and cz0 - 8 <= p[2] <= gz + 22}
    north = tz0 < gz                                        # the neighbour in front (north), else west
    lane = (gx - 0.5, g, gz - 0.5) if north else (gx, g, gz + 15.0)   # the lanes' crossing west of the gap
    ctxw = A.sub(w2, {p for p in own2[nb] if p[1] >= g - 1} | set(own2[A.BID]) | pads | near)
    ntop = max(p[1] for p in own2[nb] if tx0 + 2 <= p[0] <= tx1 - 2 and tz0 + 2 <= p[2] <= tz1 - 2)
    here, there = plot_text(wd, A.BID), plot_text(wd, nb)
    render(ctxw, iso('back-left', yaw=CONTEXT_YAW_N if north else 12), f'{OUT}/lava_house_context.png',
           labels=[L(f'Lava house ({here})', P(7.5, f['ridge'], 7.5), 'left'),
                   L(f'{NEIGHBOUR_NAME} ({there})', (tx0 + 8, ntop - 1.0, tz0 + 8), 'right'),
                   L('Curtain wall, right-hand run', (gx + 16.5, g + 7.0, gz - 1.0) if north else (gx + 15.5, g + 7.0, gz + 3.0), 'left'),
                   L(f'Lane between the {NEIGHBOUR_NAME.lower()} and the lava house', lane, 'right')],
           title=f'{title}: beside the {NEIGHBOUR_NAME.lower()} and the curtain wall', note=note,
           scale=CONTEXT_SCALE, style=st, compass=rose)


def plot_text(wd, bid):
    """'plot 3, 1 = chunk 168, -13' from the ward file."""
    i, j = wd.placements[bid]['plots'][0]
    x0, _, z0, _ = wd.module_box(bid)
    X, Z = wd.xz(x0, z0)
    return f'plot {i}, {j} = chunk {X // 16}, {Z // 16}'


if __name__ == '__main__':
    main()
