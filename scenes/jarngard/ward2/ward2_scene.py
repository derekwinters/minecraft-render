"""The logging ward (PROPOSAL, first drawn as ward 2; not yet placed): renders. The builders and every design constant are in
ward2_kit.py; the constants here only say what to show.

    python -m blockrender scenes/jarngard/ward2/ward2_scene.py

    out/ward2_plan.png        top view: ward 2 with ward 1's west column (north at the bottom,
                              east on the left, as ward 1's plan)
    out/ward2_iso_front.png   ward 2 from the front-west (north-west), labelled
    out/ward2_iso_back.png    ward 2 from the back (south-west)
    out/ward2_grove.png       close-up: the dark oak grove (plot fence, openings, fence-post
                              lanterns, flush shroomlights, cross walk)
    out/ward2_fence.png       detail: a plot fence corner and opening beside the 2-wide path
    out/ward2_gate.png        mini gate B in ward 1's west curtain, from ward 2
    out/ward2_context.png     ward 2 beside the whole of ward 1 (from the north-west)

Every view is drawn world-true: the design frame is the world's (+x east, +z south), as the
library draws it (seen from the north, east is on the left).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import ward2_kit as K                                  # noqa: E402  (sets the import paths)
from blockrender import World, render, iso, ortho, L, Style   # noqa: E402

OUT = os.environ.get('OUT', 'out')
LABEL_SIZE = 26             # ESTIMATE (view only): label font px
PLAN_SCALE = 18             # ESTIMATE (view only): px per block, plan
ISO_SCALE = 16              # ESTIMATE (view only): px per block, ward 2 iso views
CLOSE_SCALE = 44            # ESTIMATE (view only): px per block, grove close-up
FENCE_SCALE = 52            # ESTIMATE (view only): px per block, fence detail
GATE_SCALE = 40             # ESTIMATE (view only): px per block, mini gate close-up
CONTEXT_SCALE = 11          # ESTIMATE (view only): px per block, context view
FENCE_PLOT = (1, 2)         # view only: the fence detail shows the empty plot's north-west corner
FENCE_SPAN = 11             # view only: local cells shown past the corner (the opening included);
                            # 2 cells shown before it: the path and the next plot's fence
FENCE_CUT = 2               # view only: the fence detail keeps rows g .. g + 2
GATE_YAW = 70               # ESTIMATE (view only): look at the gate's west face from ward 2
GATE_SLICE = 5              # view only: blocks shown either side of the gate path (groves cut)
WEST_COL = 16               # view only: ward 1 columns shown beside ward 2 (its column 0)
GROVE_CUT = 3               # view only: the close-up keeps rows g .. g + 3 (canopy cut away)
GROVE = (2, 2)              # view only: the close-up grove (dark oak)
NAMES = {'hut': 'Logging hut', 'empty': 'Empty plot'}


def name(sp):
    return NAMES.get(sp) or K.FK.SPECIES[sp]['name']


def plot_text(ij, sp):
    if sp == 'empty':
        return f'{ij}: empty, {K.EMPTY_NOTE}'
    if sp == 'hut':
        return f'{ij}: logging hut (the hut module, turned to face the gate path)'
    big = K.FK.SPECIES[sp]['big']
    return f'{ij}: {name(sp)} grove' + (' (2 x 2 trees)' if big else '')


def main():
    os.makedirs(OUT, exist_ok=True)
    res = K.build()
    w, w2, wd = res['world'], res['w2'], res['wd']
    rep = K.light_report(res)
    g = w2.g
    st = Style(label_size=LABEL_SIZE, label_gap=12)
    rose = wd.rose()
    tw = w
    gx0, gx1, gz0, gz1 = w2.grid_box
    rx0, rx1, rz0, rz1 = w2.ring
    east = wd.grid_box[0] + WEST_COL - 1
    lo_light = min(r['min_ground'] for r in rep.values())
    lo_sap = min(r['min_sapling'] for r in rep.values() if r.get('min_sapling') is not None)
    note = (f'PROPOSAL, not yet placed. Logging ward = 3 x 4 plots, world X {gx0 + 2616}..{gx1 + 2616}, Z {gz0 - 248}..'
            f'{gz1 - 248}, walking level Y 93; plot lights only on the fences (+ flush shroomlights '
            f'in the groves); lowest block light on any plot ground {lo_light} (mobs need 0), '
            f'lowest at a sapling {lo_sap} (needs 9); cellars not shown')
    under = {'y': (g - 2, None)}
    gp = K.gate_passage(wd, res['gate'])
    gate_pt = ((gp[0] + gp[1] + 1) / 2, g + 0.2, (gp[2] + gp[3] + 1) / 2)
    gt = res['gate']['pts']
    hut = res['hut']
    gv = res['groves']

    def c(ij, y=0.0):
        x0, x1, z0, z1 = w2.plot_box(*ij)
        return ((x0 + x1 + 1) / 2, g + y, (z0 + z1 + 1) / 2)

    # -------------------------------------------------- (a) plan
    plan = []
    for ij, sp in sorted(K.LAYOUT.items(), key=lambda t: (t[0][1], t[0][0])):
        side = 'left' if ij[0] == 2 else 'right'
        plan.append(L(plot_text(ij, sp), c(ij), side))
    plan += [
        L('Mini gate B: ward 1 lane -> logging ward path', gate_pt, 'left'),
        L('Ward 1: stable (plots (0, 0) + (1, 0))', (wd.grid_box[0] + 8, g, wd.grid_box[2] + 8), 'left'),
        L('Ward 1: animal pens (column 0)', (wd.grid_box[0] + 8, g, wd.grid_box[2] + 40), 'left'),
        L('Dirt paths between the plots, 2 wide', (gx0 + 16, g, gz0 + 44.5), 'right'),
        L('Plot fence: the middle 4 of each side open', gv[(1, 2)]['opening'], 'right'),
        L('Lanterns on the fence posts (corners, opening ends)', gv[(1, 2)]['lantern'], 'right'),
    ]
    render(tw, ortho('top'), f'{OUT}/ward2_plan.png', labels=plan,
           clip={'x': (None, east)},
           title='Logging ward (proposal, not yet placed; first drawn as ward 2): top view, north at the bottom, east on the left',
           note=note, scale=PLAN_SCALE, style=st, compass=rose)

    # -------------------------------------------------- (b) iso from the front-west
    def top_pt(ij, frac=None):
        """The top of the plot's tallest crown (leaves), nearest the plot's centre."""
        x0, x1, z0, z1 = w2.plot_box(*ij)
        cx, _, cz = c(ij)
        lv = [q for q, b in w.blocks.items() if x0 + 2 <= q[0] <= x1 - 2 and z0 + 2 <= q[2] <= z1 - 2
              and b.name in K.FK.SOFT]
        y = max(q[1] for q in lv)
        q = min((q for q in lv if q[1] == y), key=lambda q: abs(q[0] + .5 - cx) + abs(q[2] + .5 - cz))
        return (q[0] + .5, y + 1, q[2] + .5)

    def tower_top(own, key):
        pts = own[key]
        xs, zs = [q[0] for q in pts], [q[2] for q in pts]
        return ((min(xs) + max(xs) + 1) / 2, max(q[1] for q in pts) + 1, (min(zs) + max(zs) + 1) / 2)

    front = [
        L('Oak grove (0, 0), behind the front curtain', top_pt((0, 0)), 'right'),
        L('Acacia grove (0, 1): flat canopies', top_pt((0, 1), 0.9), 'right'),
        L('Mangrove grove (0, 2): prop roots on mud', top_pt((0, 2), 0.6), 'right'),
        L('Pale oak grove (0, 3) on pale moss', top_pt((0, 3), 0.8), 'right'),
        L('Giant spruce (1, 3) on podzol', top_pt((1, 3), 0.9), 'right'),
        L('New west curtain (wall rail + buttresses, as ward 1)', (rx0 + 1, g + 8, gz0 + 20), 'right'),
        L('Seam tower mid-way on the west side', tower_top(res['own2'], 'seam_left'), 'right'),
        L('New corner tower (NW)', tower_top(res['own2'], 'corner_fl'), 'right'),
        L('Birch grove (1, 0)', top_pt((1, 0), 0.8), 'left'),
        L('Cherry grove (2, 0)', top_pt((2, 0), 0.8), 'left'),
        L('Logging hut (1, 1): door on the gate path', hut['roof'], 'right'),
        L('Poplar grove (2, 1): red, orange, yellow', top_pt((2, 1), 0.8), 'left'),
        L(f'Empty plot (1, 2): {K.EMPTY_NOTE}', c((1, 2), 0.3), 'left'),
        L('Dark oak grove (2, 2)', top_pt((2, 2), 0.8), 'left'),
        L('Jungle grove (2, 3): giant 2 x 2', top_pt((2, 3), 0.9), 'left'),
        L('Mini gate B in ward 1\'s west curtain', gt['deck'], 'left'),
    ]
    render(tw, iso('front-left'), f'{OUT}/ward2_iso_front.png', labels=front,
           clip={'x': (None, east), 'y': (g - 2, None)},
           title='Logging ward (proposal, not yet placed; first drawn as ward 2) from the north-west', note=note,
           scale=ISO_SCALE, style=st, compass=rose)

    # -------------------------------------------------- (c) iso from the back (south-west)
    back = [
        L('Logging hut (1, 1)', hut['roof'], 'left'),
        L('Pale oak (0, 3)', top_pt((0, 3), 0.8), 'left'),
        L('Mangrove (0, 2)', top_pt((0, 2), 0.7), 'left'),
        L('Acacia (0, 1)', top_pt((0, 1), 0.9), 'left'),
        L('Oak (0, 0)', top_pt((0, 0), 0.8), 'left'),
        L('Ward 1\'s west curtain + seam tower: the shared wall', tower_top(res['own1'], 'seam_left'), 'right'),
        L('Dark oak (2, 2)', top_pt((2, 2), 0.9), 'right'),
        L('Giant spruce (1, 3)', top_pt((1, 3), 0.9), 'right'),
        L('Jungle (2, 3): giant 2 x 2 trunks', (gv[(2, 3)]['grown'][0] + .5, g + 7, gv[(2, 3)]['grown'][2] + .5), 'right'),
        L('Empty plot (1, 2), fenced and lit', c((1, 2), 0.3), 'right'),
    ]
    render(tw, iso('back-left'), f'{OUT}/ward2_iso_back.png', labels=back,
           clip={'x': (None, east), 'y': (g - 2, None)},
           title='Logging ward (proposal, not yet placed; first drawn as ward 2) from the south-west', note=note,
           scale=ISO_SCALE, style=st, compass=rose)

    # -------------------------------------------------- (d) grove close-up
    gi = gv[GROVE]
    x0, x1, z0, z1 = w2.plot_box(*GROVE)
    r = rep[GROVE]
    lamp = max(gi['lamps'], key=lambda q: (q[2], -q[0]))
    flush = max(gi['flush_pts'], key=lambda q: (q[2], q[0]))     # the one not behind a trunk
    wk = K.PLANTING[gi['sp']]['walk']
    opening = [q for q in gi['plan']['openings'] if q[1] == max(o[1] for o in gi['plan']['openings'])]
    op = opening[len(opening) // 2]
    close = [
        L('Walk: 1-wide dirt-path cross joining the openings', (x0 + wk + .5, g, z0 + K.USABLE[1] + .5), 'right'),
        L('Opening: the middle 4 of the side, no gate', (x0 + op[0] + .5, g + .1, z0 + op[1] + .5), 'right'),
        L('Plot fence (one ring, just inside the path)', gi['fence'], 'left'),
        L('Lantern on a fence post (corner or opening end)', lamp, 'left'),
        L(f'Shroomlight set flush in the ground ({len(gi["flush"])}, one beside each square): '
          f'every sapling at light {r["min_sapling"]}+', flush, 'left'),
        L('2 x 2 sapling square (four saplings)', gi['sapling'], 'left'),
        L('Felled: 2 x 2 stump, break and replant', gi['stump'], 'left'),
        L('Grown 2 x 2 trunk (canopy cut away)', (gi['grown'][0] + .5, g + 2, gi['grown'][2] + .5), 'left'),
        L('Dirt path between the plots, 2 wide', (x0 + 3.5, g, z1 + 1), 'right'),
    ]
    render(tw, iso('back-left'), f'{OUT}/ward2_grove.png', labels=close,
           clip={'x': (x0 - 2, x1 - 2), 'z': (z0 - 2, z1 + 2), 'y': (g - 2, g + GROVE_CUT)},
           title=f'Logging ward (proposal): the {name(gi["sp"]).lower()} grove, plot {GROVE}, '
                 f'canopy cut off {GROVE_CUT + 1} above the ground (from the south-west)',
           note=f'PROPOSAL; lowest ground block light on the plot {r["min_ground"]} (mobs spawn only at 0)',
           scale=CLOSE_SCALE, style=st, compass=rose)

    # -------------------------------------------------- (e) fence detail
    fi = gv[FENCE_PLOT]
    fx0, _, fz0, _ = w2.plot_box(*FENCE_PLOT)
    fp = fi['plan']

    def lp(q, y=1.4):
        return (fx0 + q[0] + .5, g + y, fz0 + q[1] + .5)
    corner = (K.FENCE_RING[0], K.FENCE_RING[0])
    end = (K.OPENING[0] - 1, K.FENCE_RING[0])
    mid = (K.OPENING[0] - 3, K.FENCE_RING[0])
    det = [
        L('Lantern on the corner post', lp(corner), 'right'),
        L('Lantern on the post at each end of an opening', lp(end), 'right'),
        L(f'Opening: the middle {K.OPENING[1] - K.OPENING[0] + 1} of the side, open (no gate), dirt path',
          lp((K.OPENING[0] + 1.5, K.FENCE_RING[0]), 0.05), 'right'),
        L('Plot fence (spruce), one ring just inside the path', lp(mid, 0.6), 'right'),
        L(f'Dirt path between the plots, {K.PATH_W} wide (1 from each plot)',
          (fx0 + 7.5, g, fz0), 'left'),
        L('The next plot\'s fence: the same ring', (fx0 + 4.5, g + 0.6, fz0 - 1.5), 'left'),
    ]
    assert corner in fp['lanterns'] and end in fp['lanterns'], 'fence detail: lanterns moved'
    render(tw, iso('front-left'), f'{OUT}/ward2_fence.png', labels=det,
           clip={'x': (fx0 - 2, fx0 + FENCE_SPAN), 'z': (fz0 - 2, fz0 + FENCE_SPAN),
                        'y': (g - 2, g + FENCE_CUT)},
           title=f'Logging ward (proposal): a plot fence corner and opening (empty plot {FENCE_PLOT}, '
                 'north-west corner, from the north-west)',
           note='Every plot: one fence ring at local 1 / 14, openings at local 6..9 on all four sides; '
                'lanterns only on the fence posts; left out where a curtain, tower or the mini gate stands',
           scale=FENCE_SCALE, style=st, compass=rose)

    # -------------------------------------------------- (f) mini gate close-up
    gxa, gxb, gza, gzb = gp
    gate = [
        L('Mini gate B: 8 x 4 gate tower in the curtain band', gt['deck'], 'right'),
        L('Arch 4 wide x 4 high on the logging ward face', gt['arch_out'], 'right'),
        L('The logging ward\'s 2-wide dirt path; the apron stays clear of fences', (gxa - 6, g, gza + 2), 'right'),
        L('Machicolation over the passage', gt['mach'], 'left'),
        L('Walk carries on through the gate room', gt['walk_door'], 'left'),
    ]
    trees = {log for log in (sp['log'] for sp in K.FK.SPECIES.values())} | K.FK.SOFT | {
        'mangrove_roots', 'mangrove_propagule'} | {sp['sapling'] for sp in K.FK.SPECIES.values()}
    gw = World()
    gw.blocks = {q: b for q, b in w.blocks.items()
                 if not (b.name in trees and gx0 <= q[0] <= gx1 and gz0 <= q[2] <= gz1)}
    render(gw, iso('front-left', yaw=GATE_YAW), f'{OUT}/ward2_gate.png', labels=gate,
           clip={'x': (gxa - 14, gxb + 8), 'z': (gza - GATE_SLICE, gzb + GATE_SLICE),
                        'y': (g - 2, None)},
           title='Logging ward (proposal): mini gate B through ward 1\'s west curtain, seen from the logging ward (a slice along the path, trees left out)',
           note=f'PROPOSAL; passage world X {gxa + 2616}..{gxb + 2616}, Z {gza - 248}..{gzb - 248}, '
                f'mini gate B (mini_gate_b.mason.yaml) in the west curtain, seam {K.GATE_SEAM}',
           scale=GATE_SCALE, style=st, compass=rose)

    # -------------------------------------------------- (g) context with ward 1
    ctx = [
        L('Logging ward (proposal): 3 x 4 plots', top_pt((0, 1), 0.9), 'right'),
        L('The logging ward\'s new NW corner tower', tower_top(res['own2'], 'corner_fl'), 'right'),
        L('Mini gate B (ward 1\'s west curtain, first seam)', gt['deck'], 'right'),
        L('Ward 1 (as built, unchanged)', (wd.grid_box[0] + 40, g + 8, wd.grid_box[2] + 30), 'left'),
        L('Ward 1 gatehouse', res['infos1']['gatehouse']['at'], 'left'),
        L('Ward 1\'s west curtain: now the wall between the wards', (wd.ring[0] + 2, g + 8, wd.grid_box[2] + 6), 'right'),
    ]
    render(tw, iso('front-left'), f'{OUT}/ward2_context.png', labels=ctx, clip=under,
           title='Logging ward (proposal) beside ward 1 (from the north-west)', note=note,
           scale=CONTEXT_SCALE, style=st, compass=rose)

    for ij, r in sorted(rep.items()):
        print(f'plot {ij} {r["sp"]:13s} ground min light {r["min_ground"]:2d} over {r["cells"]} cells'
              + (f', sapling min {r["min_sapling"]}' if r.get('min_sapling') is not None else ''))


if __name__ == '__main__':
    main()
