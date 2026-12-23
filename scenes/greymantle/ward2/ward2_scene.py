"""Logging ward 2 (PROPOSAL): renders. The builders and every design constant are in
ward2_kit.py; the constants here only say what to show.

    python -m blockrender scenes/greymantle/ward2/ward2_scene.py

    out/ward2_plan.png        top view: ward 2 with ward 1's west column (north at the bottom,
                              east on the left, as ward 1's plan)
    out/ward2_iso_front.png   ward 2 from the front-west (north-west), labelled
    out/ward2_iso_back.png    ward 2 from the back (south-west)
    out/ward2_grove.png       close-up: the dark oak grove (lanterns, marker post, fence, walk)
    out/ward2_light_post.png  detail: one light post on its coarse-dirt edging
    out/ward2_gate.png        mini gate B in ward 1's west curtain, from ward 2
    out/ward2_context.png     ward 2 beside the whole of ward 1 (from the north-west)

Every view is drawn world-true (castlekit/handed.py: the design frame mirrored in x).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import ward2_kit as K                                  # noqa: E402  (sets the import paths)
from blockrender import World, render, iso, ortho, Style   # noqa: E402
from castlekit import handed as H                      # noqa: E402
from castlekit.handed import L                         # noqa: E402

OUT = os.environ.get('OUT', 'out')
LABEL_SIZE = 26             # ESTIMATE (view only): label font px
PLAN_SCALE = 18             # ESTIMATE (view only): px per block, plan
ISO_SCALE = 16              # ESTIMATE (view only): px per block, ward 2 iso views
CLOSE_SCALE = 44            # ESTIMATE (view only): px per block, grove close-up
POST_SCALE = 110            # ESTIMATE (view only): px per block, light-post detail
GATE_SCALE = 40             # ESTIMATE (view only): px per block, mini gate close-up
CONTEXT_SCALE = 11          # ESTIMATE (view only): px per block, context view
POST_YAW = 22               # ESTIMATE (view only): turn toward the front so the lantern shows
GATE_YAW = 70               # ESTIMATE (view only): look at the gate's west face from ward 2
GATE_SLICE = 5              # view only: blocks shown either side of the gate lane (groves cut)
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
        return f'{ij}: logging hut (the hut module, turned to face the gate lane)'
    big = K.FK.SPECIES[sp]['big']
    return f'{ij}: {name(sp)} grove' + (' (2 x 2 trees)' if big else '')


def main():
    os.makedirs(OUT, exist_ok=True)
    res = K.build()
    w, w2, wd = res['world'], res['w2'], res['wd']
    rep = K.light_report(res)
    g = w2.g
    st = Style(label_size=LABEL_SIZE, label_gap=12)
    rose = H.rose(wd.rose())
    tw = H.world(w)
    gx0, gx1, gz0, gz1 = w2.grid_box
    rx0, rx1, rz0, rz1 = w2.ring
    east = wd.grid_box[0] + WEST_COL - 1
    lo_light = min(r['min_ground'] for r in rep.values())
    lo_sap = min(r['min_sapling'] for r in rep.values() if r.get('min_sapling') is not None)
    note = (f'PROPOSAL. Ward 2 = 3 x 4 plots, world X {gx0 + 2616}..{gx1 + 2616}, Z {gz0 - 248}..'
            f'{gz1 - 248}, walking level Y 93; lowest block light on any plot ground {lo_light} '
            f'(mobs need 0), lowest at a sapling {lo_sap} (needs 9); cellars not shown')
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
        L('Mini gate B: ward 1 lane -> ward 2 lane', gate_pt, 'left'),
        L('Ward 1: stable (plots (0, 0) + (1, 0))', (wd.grid_box[0] + 8, g, wd.grid_box[2] + 8), 'left'),
        L('Ward 1: animal pens (column 0)', (wd.grid_box[0] + 8, g, wd.grid_box[2] + 40), 'left'),
        L('Light post at every lane crossing', res['posts'][4], 'right'),
        L('Dirt-path lanes, 4 wide', (gx0 + 16, g, gz0 + 47), 'right'),
    ]
    render(tw, ortho('top'), f'{OUT}/ward2_plan.png', labels=plan,
           clip=H.clip({'x': (None, east)}),
           title='Logging ward 2 (proposal): top view, north at the bottom, east on the left',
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
        L('New west curtain (buttressed, as ward 1)', (rx0 + 1, g + 8, gz0 + 20), 'right'),
        L('Seam tower mid-way on the west side', tower_top(res['own2'], 'seam_left'), 'right'),
        L('New corner tower (NW)', tower_top(res['own2'], 'corner_fl'), 'right'),
        L('Birch grove (1, 0)', top_pt((1, 0), 0.8), 'left'),
        L('Cherry grove (2, 0)', top_pt((2, 0), 0.8), 'left'),
        L('Logging hut (1, 1): door on the gate lane', hut['roof'], 'right'),
        L('Poplar grove (2, 1): red, orange, yellow', top_pt((2, 1), 0.8), 'left'),
        L(f'Empty plot (1, 2): {K.EMPTY_NOTE}', c((1, 2), 0.3), 'left'),
        L('Dark oak grove (2, 2)', top_pt((2, 2), 0.8), 'left'),
        L('Jungle grove (2, 3): giant 2 x 2', top_pt((2, 3), 0.9), 'left'),
        L('Mini gate B in ward 1\'s west curtain', gt['deck'], 'left'),
    ]
    render(tw, iso('front-right'), f'{OUT}/ward2_iso_front.png', labels=front,
           clip=H.clip({'x': (None, east), 'y': (g - 2, None)}),
           title='Logging ward 2 (proposal) from the north-west', note=note,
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
    render(tw, iso('back-right'), f'{OUT}/ward2_iso_back.png', labels=back,
           clip=H.clip({'x': (None, east), 'y': (g - 2, None)}),
           title='Logging ward 2 (proposal) from the south-west', note=note,
           scale=ISO_SCALE, style=st, compass=rose)

    # -------------------------------------------------- (d) grove close-up
    gi = gv[GROVE]
    x0, x1, z0, z1 = w2.plot_box(*GROVE)
    r = rep[GROVE]
    lamp = max(gi['lamps'], key=lambda q: q[2])
    post = [q for q in res['posts'] if x0 <= q[0] <= x1 and z0 <= q[2] <= z1 + 2]
    close = [
        L(f'Species marker post: {name(gi["sp"]).lower()} logs + lantern', gi['marker'], 'right'),
        L('Gate on the lane (spruce fence gate)', gi['gate'], 'right'),
        L('Walk: 1-wide dirt path, leaves kept 3 clear', gi['walk'], 'right'),
        L('Low fence on the usable edge', gi['fence'], 'left'),
        L(f'Low lanterns: every sapling at light {r["min_sapling"]}+ (needs 9)', lamp, 'left'),
        L('2 x 2 sapling square (four saplings)', gi['sapling'], 'left'),
        L('Felled: 2 x 2 stump, break and replant', gi['stump'], 'left'),
        L('Grown 2 x 2 trunk (canopy cut away)', (gi['grown'][0] + .5, g + 2, gi['grown'][2] + .5), 'left'),
        L('Dirt-path lane, 4 wide', (x0 + 6, g, z1 + 0.5), 'right'),
    ]
    if post:
        close.append(L('Light post at the lane crossing', post[0], 'right'))
    render(tw, iso('back-right'), f'{OUT}/ward2_grove.png', labels=close,
           clip=H.clip({'x': (x0 - 2, x1 - 2), 'z': (z0 - 2, z1 + 2), 'y': (g - 2, g + GROVE_CUT)}),
           title=f'Logging ward 2: the {name(gi["sp"]).lower()} grove, plot {GROVE}, '
                 f'canopy cut off {GROVE_CUT + 1} above the ground (from the south-west)',
           note=f'PROPOSAL; lowest ground block light on the plot {r["min_ground"]} (mobs spawn only at 0)',
           scale=CLOSE_SCALE, style=st, compass=rose)

    # -------------------------------------------------- (e) light post detail
    pw = World()
    for x in range(-3, 5):
        for z in range(-3, 5):
            lane = x < 0 or z < 0
            pw.put(x, -1, z, K.PATH if lane else 'grass_block')
            pw.put(x, -2, z, 'dirt')
    for x in range(2, 5):
        pw.put(x, 0, 0, K.FENCE)
    pw.put(1, -1, 1, 'grass_block')
    for z in range(1, 5):
        pw.put(0, 0, z, K.FENCE)
    lp = K.light_post(pw, 0, 0, 0, (1, 0))
    det = [
        L('Lantern hangs under the arm (light 15: keeps ground 14 steps away above 0)', (lp[0] + .5, lp[1] + .4, lp[2]), 'left'),
        L('Spruce fence arm and cap', (lp[0] + .5, K.POST_H + .5, lp[2] + .5), 'left'),
        L(f'Stripped spruce log post, {K.POST_H} tall', (.5, 1.2, 0), 'right'),
        L('Coarse-dirt edging under the post and the lantern', (1.5, 0, 0), 'right'),
        L('Dirt-path lane', (-2, -0.2, -2), 'right'),
        L('Grove fence: the post is its corner', (3.5, 0.6, .5), 'left'),
    ]
    render(H.world(pw), iso('front-right', yaw=POST_YAW), f'{OUT}/ward2_light_post.png', labels=det,
           title='Logging ward 2: light post at a lane crossing',
           note='One at every lane crossing and lane end (16); the arm runs along the fence line, '
                'so the lanes stay clear', scale=POST_SCALE, style=st)

    # -------------------------------------------------- (f) mini gate close-up
    gxa, gxb, gza, gzb = gp
    gate = [
        L('Mini gate B: 8 x 4 gate tower in the curtain band', gt['deck'], 'right'),
        L('Arch 4 wide x 4 high on the ward 2 face', gt['arch_out'], 'right'),
        L('Ward 2 lane (dirt path) in front of the hut door', (gxa - 6, g, gza + 2), 'right'),
        L('Machicolation over the passage', gt['mach'], 'left'),
        L('Walk carries on through the gate room', gt['walk_door'], 'left'),
    ]
    trees = {log for log in (sp['log'] for sp in K.FK.SPECIES.values())} | K.FK.SOFT | {
        'mangrove_roots', 'mangrove_propagule'} | {sp['sapling'] for sp in K.FK.SPECIES.values()}
    gw = World()
    gw.blocks = {q: b for q, b in w.blocks.items()
                 if not (b.name in trees and gx0 <= q[0] <= gx1 and gz0 <= q[2] <= gz1)}
    render(H.world(gw), iso('front-right', yaw=GATE_YAW), f'{OUT}/ward2_gate.png', labels=gate,
           clip=H.clip({'x': (gxa - 14, gxb + 8), 'z': (gza - GATE_SLICE, gzb + GATE_SLICE),
                        'y': (g - 2, None)}),
           title='Logging ward 2: mini gate B through ward 1\'s west curtain, seen from ward 2 (a slice along the lane, trees left out)',
           note=f'PROPOSAL; passage world X {gxa + 2616}..{gxb + 2616}, Z {gza - 248}..{gzb - 248}, '
                f'mini_gate_kit form B mirrored onto the west curtain, seam {K.GATE_SEAM}',
           scale=GATE_SCALE, style=st, compass=rose)

    # -------------------------------------------------- (g) context with ward 1
    ctx = [
        L('Logging ward 2 (proposal): 3 x 4 plots', top_pt((0, 1), 0.9), 'right'),
        L('Ward 2\'s new NW corner tower', tower_top(res['own2'], 'corner_fl'), 'right'),
        L('Mini gate B (ward 1\'s west curtain, first seam)', gt['deck'], 'right'),
        L('Ward 1 (as built, unchanged)', (wd.grid_box[0] + 40, g + 8, wd.grid_box[2] + 30), 'left'),
        L('Ward 1 gatehouse', res['infos1']['gatehouse']['at'], 'left'),
        L('Ward 1\'s west curtain: now the wall between the wards', (wd.ring[0] + 2, g + 8, wd.grid_box[2] + 6), 'right'),
    ]
    render(tw, iso('front-right'), f'{OUT}/ward2_context.png', labels=ctx, clip=under,
           title='Logging ward 2 beside ward 1 (from the north-west)', note=note,
           scale=CONTEXT_SCALE, style=st, compass=rose)

    for ij, r in sorted(rep.items()):
        print(f'plot {ij} {r["sp"]:13s} ground min light {r["min_ground"]:2d} over {r["cells"]} cells'
              + (f', sapling min {r["min_sapling"]}' if r.get('min_sapling') is not None else ''))


if __name__ == '__main__':
    main()
