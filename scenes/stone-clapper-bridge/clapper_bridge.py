"""Stone clapper bridge: concept renders (short and long span, flat and stepped deck).

    python -m blockrender scenes/stone-clapper-bridge/clapper_bridge.py

    out/clapper_bridge_site.png                all four bridges: flat in front, stepped behind
    out/clapper_bridge_short_iso.png           short span over water, flat deck, from downstream
    out/clapper_bridge_short_front.png         short span, front elevation (in-game Y)
    out/clapper_bridge_short_stepped_iso.png   short span, stepped deck
    out/clapper_bridge_short_land.png          short span over a dry hollow with a lane
    out/clapper_bridge_long_iso.png            long span over water, flat deck, from downstream
    out/clapper_bridge_long_upstream.png       long span from upstream: the cutwaters
    out/clapper_bridge_long_front.png          long span, front elevation (in-game Y)
    out/clapper_bridge_long_plan.png           long span, plan from above
    out/clapper_bridge_long_stepped_iso.png    long span, stepped deck
    out/clapper_bridge_long_stepped_front.png  long span, stepped deck, front elevation

Every dimension is a named constant in clapper_kit.py (COUNT / ESTIMATE tags there).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import clapper_kit as K                                        # noqa: E402
from blockrender import World, render, iso, ortho, L, Style    # noqa: E402

OUT = 'out'
P = 'clapper_bridge'
LABEL_SIZE = 26          # ESTIMATE (view only): label font px
ISO_YAW = 24             # ESTIMATE (view only): turn the iso toward the front face
ISO_PITCH = 28           # ESTIMATE (view only): a little flatter than isometric, to see under the deck
SC_SHORT, SC_SHORT_FRONT = 40, 48         # ESTIMATE (view only): px per block, short span views
SC_LONG, SC_LONG_FRONT, SC_PLAN = 30, 36, 30   # ESTIMATE (view only): px per block, long span views
SC_SITE = 20             # ESTIMATE (view only): px per block, all four bridges
SITE_GAP_Z = 0           # ESTIMATE (view only): extra rows between the flat and stepped rows of the site
style = Style(label_size=LABEL_SIZE, label_gap=14, ao=0.30, glow=0.40)

D, Wd = K.DECK_Y, K.DECK_W
yfmt = lambda y: f'y{y}'                                       # design y == in-game y  # noqa: E731


def sub(info, w):
    n = len(info['bays'])
    piers = f'{len(info["piers"])} piers {K.PIER_T} thick' if info['piers'] else 'no piers'
    deck = (f'stepped deck, crown +{info["crown"]} (walking y={K.WALK_Y + info["crown"]})'
            if info['stepped'] else f'flat deck, walking level y={K.WALK_Y}')
    ground = f'dry floor y={K.FLOOR_TOP + 1}' if info['dry'] else f'water surface y={K.WATER_SURFACE}'
    return (f'{len(w.blocks)} blocks with terrain; {info["span"]} clear between abutments, '
            f'{n} bay{"s" if n > 1 else ""} of {info["openings"][0]}, {piers}; '
            f'deck {Wd} wide (walk {K.WALK_W}), {info["length"]} long; {deck}; '
            f'{ground}; all dimensions ESTIMATE')


def mid(r):
    return (r[0] + r[1]) / 2 + 0.5


def short_labels(info, front=False, land=False):
    xa, xb = info['xa'], info['xb']
    b0, b1 = info['bays'][0]
    c = info['crown']
    lab = [
        L('End post with lantern (stone brick, brick wall)', (xa + 0.5, D + c * 0 + 3.5, 0.5), 'left'),
        L('Low kerb: stone-brick slabs', (xa + 2.5, D + 1.3, 0.5) if not front else (xa + 2.5, D + 1.3, 0), 'left'),
        L('Abutment: battered rubble (cobble, mossy bricks, andesite)', (-2.5, D - 1.5, -1), 'left'),
        L('Batter ledge: footing 1 proud, sloped cobble stairs', (0.5, K.FOOTING_TOP + 1.3, -0.5), 'left'),
        L(f'Lintel: one smooth-stone slab, {b1 - b0 + 3} long ({b1 - b0 + 1} clear)',
          (mid((b0, b1)), D + c + 0.5, 0), 'right'),
        L('Bearing stones (stone bricks) over the abutment', (b1 + 2.5, D + (0.5 if front else 1), 0), 'right'),
    ]
    if land:
        lab.append(L(f'Lane under the bridge, {K.ROAD_W} wide', (mid((b0, b1)), K.FLOOR_TOP + 1, -4), 'right'))
        lab.append(L('Dry hollow at the old water level', (b0 + 0.5, K.FLOOR_TOP + 1, -4.5), 'right'))
    elif front:
        lab.append(L(f'Water surface y={K.WATER_SURFACE}', (mid((b0, b1)), K.WATER_SURFACE, -1), 'right'))
    else:
        lab.append(L('Bank slopes 1:1 to the water', (xb + 2.5, D - 1, -5), 'right'))
    return lab


def long_labels(info, front=False):
    xa, xb = info['xa'], info['xb']
    bays, piers = info['bays'], info['piers']
    p1 = piers[1]
    b2 = bays[2]
    lab = [
        L('End post with lantern', (xa + 0.5, D + 3.5, 0.5), 'left'),
        L('Low kerb: stone-brick slabs', (xa + 2.5, D + 1.3, 0), 'left'),
        L(f'Pier, {K.PIER_T} thick: rubble, stone-brick bearing course', (piers[0][0] + 0.5, D - 1.5, 0), 'left'),
        L('Footing 1 proud of the pier (batter), cobble-stair ledge',
          (piers[0][0] - 0.5, K.FOOTING_TOP + 0.7, 0.5), 'left'),
        L('Stone post over each pier', (mid(p1), D + 1.5, 0), 'right'),
        L(f'Lintels: smooth-stone slabs, {K.LONG_OPENING} clear each',
          (mid(b2), D + 0.5, 0), 'right'),
    ]
    if not front:                       # (the elevation's note and ruler carry this)
        lab.append(L(f'{len(bays)} bays, {info["span"]} clear, flat deck', (mid(bays[3]), D + 1.3, 0), 'right'))
    if front:
        lab.append(L(f'Water surface y={K.WATER_SURFACE}, bed y={K.BED}',
                     (mid(bays[4]), K.WATER_SURFACE - 1, -1), 'right'))
    else:
        lab.append(L('Bank slopes 1:1, approach path', (xb + 3.5, D, 2.5), 'right'))
    return lab


def stepped_labels(info, front=False):
    xa, xb = info['xa'], info['xb']
    bays, piers, c = info['bays'], info['piers'], info['crown']
    lev = info['lev']
    lab = [L('End post with lantern, at bank level', (xa + 0.5, D + 3.5, 0.5), 'left')]
    if piers:
        s0 = info['stairs'][0]
        sp = piers[0][0]
        crown_bay = bays[len(bays) // 2]
        lab += [
            L('Step onto the bridge over the abutment (stairs)', (s0 + 0.5, D + lev[s0] + 1.5, 0.5), 'left'),
            L('Each step sits over a pier: stair on its bank-side cell',
              (sp + 0.5, D + lev[sp] + 1.5, 0.5), 'left'),
            L(f'Crown bay +{c}: walking y={K.WALK_Y + c}, {K.DECK_HEIGHT + c} open rows under it',
              (mid(crown_bay), D + c + 0.5, 0), 'right'),
            L('Piers rise with the deck; footings and cutwaters unchanged',
              (piers[2][0] + 0.5, D + lev[piers[2][0]] - 2.5, 0), 'right'),
            L('Every lintel lies flat; kerb steps with the deck', (mid(bays[3]), D + lev[bays[3][0]] + 0.5, 0), 'right'),
        ]
    else:
        b0, b1 = info['bays'][0]
        st = info['stairs']
        lab += [
            L(f'Two steps up on the abutment (stairs), crown +{c}', (st[0] + 0.5, D + lev[st[0]] + 1.5, 0.5), 'left'),
            L(f'Lintel at the crown, walking y={K.WALK_Y + c}', (mid((b0, b1)), D + c + 0.5, 0), 'right'),
            L('Abutment built up under the steps', (b1 + 2.5, D + 0.5, 0), 'right'),
            L('Steps down to the bank', (st[-1] + 0.5, D + lev[st[-1]] + 1.5, 0.5), 'right'),
        ]
    if front:
        lab.append(L(f'Water surface y={K.WATER_SURFACE}', (mid(bays[-1]), K.WATER_SURFACE, -1), 'right'))
    return lab


def shifted(dst, src, dx, dz):
    for (x, y, z), b in src.blocks.items():
        dst.blocks[(x + dx, y, z + dz)] = b


def main():
    os.makedirs(OUT, exist_ok=True)
    fl = iso('front-left', yaw=ISO_YAW, pitch=ISO_PITCH)

    # --- short span, flat deck, over water -------------------------------------
    w, info = K.build(K.SHORT)
    s = sub(info, w)
    render(w, fl, f'{OUT}/{P}_short_iso.png', style=style, scale=SC_SHORT,
           title='Stone clapper bridge, short span: one lintel on shore abutments', note=s,
           labels=short_labels(info))
    render(w, ortho('front'), f'{OUT}/{P}_short_front.png', style=style, scale=SC_SHORT_FRONT,
           ruler=True, grid=True, ruler_vfmt=yfmt, ruler_vtitle='in-game Y', clip={'z': (-1, None)},
           title='Short span: front elevation (banks and water cut 1 block in front)', note=s,
           labels=short_labels(info, front=True))

    # --- short span, stepped deck -------------------------------------------
    w, info = K.build(K.SHORT, stepped=True)
    render(w, fl, f'{OUT}/{P}_short_stepped_iso.png', style=style, scale=SC_SHORT,
           title='Short span, stepped deck: two steps up on each abutment', note=sub(info, w),
           labels=stepped_labels(info))

    # --- short span over land ----------------------------------------------
    w, info = K.build(K.SHORT, dry=True)
    render(w, fl, f'{OUT}/{P}_short_land.png', style=style, scale=SC_SHORT,
           title='Short span over land: the same bridge across a dry hollow', note=sub(info, w),
           labels=short_labels(info, land=True))

    # --- long span, flat deck --------------------------------------------------
    w, info = K.build(K.LONG)
    s = sub(info, w)
    render(w, fl, f'{OUT}/{P}_long_iso.png', style=style, scale=SC_LONG,
           title=f'Stone clapper bridge, long span: {len(info["bays"])} lintel bays on rubble piers',
           note=s, labels=long_labels(info))
    render(w, ortho('front'), f'{OUT}/{P}_long_front.png', style=style, scale=SC_LONG_FRONT,
           ruler=True, grid=True, ruler_vfmt=yfmt, ruler_vtitle='in-game Y', clip={'z': (-1, None)},
           title='Long span: front elevation (banks and water cut 1 block in front)', note=s,
           labels=long_labels(info, front=True))
    piers, bays = info['piers'], info['bays']
    tip = Wd - 1 + K.BUTTRESS + K.PIER_T // 2 + 1 + K.BATTER   # footing tip z
    render(w, iso('back-right', yaw=ISO_YAW, pitch=ISO_PITCH), f'{OUT}/{P}_long_upstream.png',
           style=style, scale=SC_LONG,
           title='Long span from upstream: pointed cutwaters on the piers', note=s,
           labels=[
               L(f'Cutwater: 2-row nose on the pier, top y={K.CUTWATER_TOP}',
                 (mid(piers[3]) - 0.5, K.CUTWATER_TOP + 0.5, Wd + K.BUTTRESS + 0.5), 'left'),
               L('Sloped cobble-stair caps down to the tip',
                 (mid(piers[2]) - 0.5, K.CUTWATER_TOP + 0.5, Wd + K.BUTTRESS + 1.5), 'left'),
               L('Upstream face: kerb and stone posts', (mid(piers[1]), D + 1.5, Wd), 'right'),
               L('Battered footing follows the nose (tip 3 out)',
                 (mid(piers[1]) - 0.5, K.FOOTING_TOP + 1, tip + 0.5), 'right'),
               L('Mossy wet courses at the waterline', (piers[0][0] + 0.5, K.FOOTING_TOP + 0.5, Wd + 1.0), 'right'),
           ])
    render(w, ortho('top'), f'{OUT}/{P}_long_plan.png', style=style, scale=SC_PLAN, ruler=True,
           grid=True, ruler_vfmt=lambda z: f'z{z}', clip={'z': (-5, Wd + 6)},
           title='Long span: plan from above (downstream at the bottom, upstream at the top)', note=s,
           labels=[
               L(f'Walk {K.WALK_W} wide between slab kerbs', (info['xa'] + 2.5, D + 1, 3.5), 'left'),
               L('Smooth-stone lintel, one per bay', (mid(bays[0]), D + 1, 2.5), 'left'),
               L('End posts with lanterns', (info['xa'] + 0.5, D + 4, Wd - 0.5), 'left'),
               L('Stone-brick bearing stones over the pier', (piers[0][0] + 1.5, D + 1, 1.5), 'left'),
               L('Upstream cutwater, footing tip 3 out', (mid(piers[2]) - 0.5, K.FOOTING_TOP + 1, tip + 0.5), 'right'),
               L('Downstream end: square, battered', (mid(piers[3]) - 0.5, K.FOOTING_TOP + 2, -0.5), 'right'),
               L('Bank slope and approach path', (info['xb'] + 2.5, D + 1, 2.5), 'right'),
           ])

    # --- long span, stepped deck -------------------------------------------------
    w, info = K.build(K.LONG, stepped=True)
    s = sub(info, w)
    render(w, fl, f'{OUT}/{P}_long_stepped_iso.png', style=style, scale=SC_LONG,
           title='Long span, stepped deck: one block up at each support to a raised crown',
           note=s, labels=stepped_labels(info))
    render(w, ortho('front'), f'{OUT}/{P}_long_stepped_front.png', style=style, scale=SC_LONG_FRONT,
           ruler=True, grid=True, ruler_vfmt=yfmt, ruler_vtitle='in-game Y', clip={'z': (-1, None)},
           title='Long span, stepped deck: front elevation', note=s,
           labels=stepped_labels(info, front=True))

    # --- site: all four, flat in front, stepped behind ------------------------------
    site = World()
    ws, si = K.build(K.SHORT)
    wl, li = K.build(K.LONG)
    off_x = si['box'][1] - li['box'][0] + 1          # the long span's banks start where the short's end
    off_z = si['box'][3] - si['box'][2] + 1 + SITE_GAP_Z
    shifted(site, ws, 0, 0)
    shifted(site, wl, off_x, 0)
    ws2, si2 = K.build(K.SHORT, stepped=True)
    wl2, li2 = K.build(K.LONG, stepped=True)
    shifted(site, ws2, 0, off_z)
    shifted(site, wl2, off_x, off_z)
    sx = mid(si['bays'][0])
    lx = off_x + mid(li['bays'][2])
    render(site, fl, f'{OUT}/{P}_site.png', style=style, scale=SC_SITE,
           title='Stone clapper bridges: short and long span, flat deck (front) and stepped deck (behind)',
           note=(f'Short: {si["span"]} clear on shore abutments; long: {li["span"]} clear on '
                 f'{len(li["piers"])} piers; stepped crowns +{si2["crown"]} and +{li2["crown"]}; '
                 'all dimensions ESTIMATE'),
           labels=[
               L(f'Short span, flat: one lintel, {si["span"]} clear', (sx, D + 1, 0), 'left'),
               L(f'Short span, stepped: crown +{si2["crown"]}', (sx, D + si2['crown'] + 1, off_z + 0.5), 'left'),
               L(f'Long span, flat: {len(li["bays"])} bays on {len(li["piers"])} piers',
                 (lx, D + 1, 0), 'right'),
               L(f'Long span, stepped: crown +{li2["crown"]}', (lx, D + li2['crown'] + 1, off_z + 0.5), 'right'),
           ])


if __name__ == '__main__':
    main()
