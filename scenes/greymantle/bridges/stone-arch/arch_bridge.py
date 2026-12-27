"""Stone arch bridge: concept renders of the arch and parapet variants.

    python -m blockrender scenes/greymantle/bridges/stone-arch/arch_bridge.py

    Chosen design (the user): pointed arches, fence parapet (the arch_kit defaults)
    out/arch_bridge_chosen_site.png            short span, long span, stepped long span together
    out/arch_bridge_long_pointed_iso.png       long span, flat deck
    out/arch_bridge_long_pointed_upstream.png  the same from upstream: the cutwaters
    out/arch_bridge_long_pointed_stepped_iso.png  long span, stepped deck
    out/arch_bridge_short_pointed_iso.png      short span
    out/arch_bridge_short_stepped_iso.png      short span, stepped deck
    out/arch_bridge_short_land.png             short span over land

    Comparisons and variants
    out/arch_bridge_lineup.png                 the four arch styles side by side (short spans)
    out/arch_bridge_elevations.png             the four long spans, front elevations, one sheet
    out/arch_bridge_parapets.png               close-up: fence, posts and solid parapets
    out/arch_bridge_long_segmental_iso.png     variant: long span, segmental arches, posts parapet

Every dimension is a named constant in arch_kit.py (COUNT / ESTIMATE tags there).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import arch_kit as K                                           # noqa: E402
from blockrender import World, render, iso, ortho, L, Style    # noqa: E402

OUT = 'out'
P = 'arch_bridge'
LABEL_SIZE = 26          # ESTIMATE (view only): label font px
ISO_YAW = 24             # ESTIMATE (view only): turn the iso toward the front face
ISO_PITCH = 28           # ESTIMATE (view only): a little flatter than isometric, to see under the deck
SC_SHORT = 40            # ESTIMATE (view only): px per block, short span views
SC_LONG = 28             # ESTIMATE (view only): px per block, long span views
SC_LINEUP = 26           # ESTIMATE (view only): px per block, lineup
SC_SHEET = 22            # ESTIMATE (view only): px per block, elevation sheet
SC_SITE = 20            # ESTIMATE (view only): px per block, chosen-design site
SITE_ROW_GAP = 16       # ESTIMATE (view only): empty rows between the bridges of the chosen-design site
SITE_PITCH = 34          # ESTIMATE (view only): steeper, to separate the three rows of the site
SC_PARAPET = 40          # ESTIMATE (view only): px per block, parapet close-up
PARAPET_DZ = 9           # ESTIMATE (view only): rows between the three decks of the parapet close-up
SHEET_DY = 20            # ESTIMATE (view only): rows between the bridges of the elevation sheet
LINEUP_ROW_GAP = 12      # ESTIMATE (view only): empty rows between the front and back pairs of the lineup
LINEUP_GAP = 0           # ESTIMATE (view only): columns between the bridges of the lineup
style = Style(label_size=LABEL_SIZE, label_gap=14, ao=0.30, glow=0.40)
W = K.DECK_W

ARCH_NAME = {'round': 'round (semicircular)', 'segmental': 'segmental',
             'pointed': 'pointed (gothic)', 'lintel': 'flat lintel'}
PARAPET_NAME = {'fence': 'stone-brick wall railing between posts',
                'posts': 'low capped posts with gaps', 'solid': 'plain low wall, diorite coping'}


def mid(r):
    return (r[0] + r[1]) / 2 + 0.5


def sub(info, w):
    n = len(info['bays'])
    piers = f'{len(info["piers"])} piers {K.PIER_T} thick' if info['piers'] else 'shore abutments only'
    ops = ', '.join(str(o) for o in info['openings'])
    deck = (f'stepped deck, crown +{info["crown"]} (walking y={info["walk0"] + info["crown"]})'
            if info['stepped'] else f'flat deck, walking level y={info["walk0"]}')
    ground = f'dry floor y={K.FLOOR_TOP + 1}' if info['dry'] else f'water surface y={K.WATER_SURFACE}'
    return (f'{len(w.blocks)} blocks with terrain; {info["arch"]} arch{"es" if n > 1 else ""} '
            f'({ops} clear), {piers}, {info["span"]} clear, {info["length"]} long; '
            f'{info["parapet"]} parapet; deck {W} wide (walk {K.WALK_W}); {deck}; {ground}; '
            'all dimensions ESTIMATE')


def crown_pt(info, k, z=0):
    """Keystone (crown ring block) of opening k on face z."""
    b0, b1 = info['bays'][k]
    n = b1 - b0 + 1
    x = b0 + (n - 1) // 2
    y = info['springs'][k] + info['profiles'][k][x - b0]
    return (x + 0.5 if n % 2 else x + 1.0, y + 0.5, z)


def parapet_pt(info, x, z=0):
    return (x + 0.5, info['walk'][x] + 0.6, z)


def lantern_pt(info, x=None):
    x = info['xa'] if x is None else x
    return (x + 0.5, info['walk'][x] + K.END_POST_H + 0.4, 0.5)


def parapet_label(info, x, side):
    return L(f'Parapet: {PARAPET_NAME[info["parapet"]]}', parapet_pt(info, x), side)


def arch_label(info, k, side):
    a = info['arch']
    n = info['openings'][k]
    if a == 'lintel':
        return L(f'Smooth-stone lintel, {n} clear', (mid(info['bays'][k]), info['walk'][info['bays'][k][0]] - 0.5, 0), side)
    ring = 'diorite ring, deepslate-brick hood' if a == 'segmental' else 'diorite ring'
    return L(f'{ARCH_NAME[a].capitalize()} arch, {n} clear, rise {info["rises"][k]}; {ring}',
             crown_pt(info, k), side)


def long_labels(info):
    bays, piers = info['bays'], info['piers']
    k = len(bays) // 2
    p0 = piers[0]
    lab = [
        L('Bank-end post: cobble, brick wall, diorite, lantern', lantern_pt(info), 'left'),
        parapet_label(info, bays[0][0] + 1, 'left'),
        L(f'Pier {K.PIER_T} thick, weathered stone bricks', (mid(p0), K.FOOTING_TOP + 1.5, 0), 'left'),
        L('Cobblestone footing 1 proud, cobble-stair ledge', (p0[0] - 0.5, K.FOOTING_TOP + 0.6, 0.5), 'left'),
        arch_label(info, k, 'right'),
        L('Cornice: upside-down stone-brick stairs', (bays[-1][0] + 1.5, info['walk'][bays[-1][0]] - 0.5, -1), 'right'),
        L('Walk: stone-brick paving, polished andesite kerbs',
          (bays[-1][0] + (4.5 if info['stepped'] else 2.5), info['walk'][bays[-1][0]], 1.5), 'right'),
    ]
    if info['arch'] in ('round', 'pointed') and len(set(info['springs'])) > 1 and not info['stepped']:
        lab.append(L(f'Narrower arch springs higher (y={info["springs"][0]}), same crown',
                     (bays[-1][1] + 0.8, info['springs'][-1] + 0.5, 0), 'right'))
    if info['stepped']:
        s0 = info['steps'][0]
        sp = piers[-1][1]                    # the right-hand pier's step (mirrored)
        lab += [
            L('Slab step over the abutment: stone-brick and andesite slabs', (s0 + 0.5, info['walk'][s0] + 0.5, 1.5), 'left'),
            L(f'Slab step over each pier; crown +{info["crown"]}, every arch rises with its bay',
              (sp + 0.5, info['walk'][sp] + 0.5, 0.5), 'right'),
        ]
    return lab


def shifted(dst, src, dx, dy, dz):
    for (x, y, z), b in src.blocks.items():
        dst.blocks[(x + dx, y + dy, z + dz)] = b


def sh(pt, dx=0, dy=0, dz=0):
    return (pt[0] + dx, pt[1] + dy, pt[2] + dz)


def main():
    os.makedirs(OUT, exist_ok=True)
    fl = iso('front-left', yaw=ISO_YAW, pitch=ISO_PITCH)

    # --- lineup: the four arch styles as short spans, fence parapet; 2 x 2, lower decks in front
    site, lab = World(), []
    grid = (('lintel', 0, 0), ('segmental', 1, 0), ('round', 0, 1), ('pointed', 1, 1))
    built = {a: K.build(K.short(a), arch=a, parapet='fence') for a, _, _ in grid}
    col_w = max(i['box'][1] - i['box'][0] + 1 for _, i in built.values())
    row_d = max(i['box'][3] - i['box'][2] + 1 for _, i in built.values())
    for a, col, row in grid:
        w, info = built[a]
        dx = col * (col_w + LINEUP_GAP) - info['box'][0]
        dz = row * (row_d + LINEUP_ROW_GAP)
        shifted(site, w, dx, 0, dz)
        b0, b1 = info['bays'][0]
        n = b1 - b0 + 1
        if a == 'lintel':
            pt, txt = (mid((b0, b1)) + dx, info['walk0'] - 0.5, dz), f'Flat lintel: {n} clear, deck {info["deck_h"]} above water'
        else:
            pt = sh(crown_pt(info, 0), dx, 0, dz)
            txt = f'{ARCH_NAME[a].capitalize()}: {n} clear, rise {info["rises"][0]}, deck {info["deck_h"]} above water'
        lab.append(L(txt, pt, 'left' if col == 0 else 'right'))
    render(site, fl, f'{OUT}/{P}_lineup.png', style=style, scale=SC_LINEUP,
           title='Stone arch bridge: the four arch styles (short spans, fence parapet)',
           note=('Each on its own bank height: the deck sits 1 to 2 courses above its crown, so taller '
                 'arches stand higher; ward castle palette; all dimensions ESTIMATE'),
           labels=lab)

    # --- elevation sheet: the four long spans --------------------------------------
    sheet, lab, ref = World(), [], None
    for k, a in enumerate(('round', 'segmental', 'pointed', 'lintel')):
        w, info = K.build(K.long(a), arch=a, parapet='fence')
        cx = (info['span'] - 1) / 2
        dx = -round(cx)
        dy = -k * SHEET_DY
        shifted(sheet, w, dx, dy, 0)
        ops = ', '.join(str(o) for o in info['openings'])
        txt = (f'{ARCH_NAME[a].capitalize()}: {ops} clear on {len(info["piers"])} piers, '
               f'{info["span"]} clear, walk y={info["walk0"]}')
        kk = len(info['bays']) // 2
        if a == 'lintel':
            pt = (mid(info['bays'][kk]) + dx, info['walk0'] - 0.5 + dy, -1)
        else:
            pt = sh(crown_pt(info, kk, -1), dx, dy)
        lab.append(L(txt, pt, 'right'))
    render(sheet, ortho('front'), f'{OUT}/{P}_elevations.png', style=style, scale=SC_SHEET,
           clip={'z': (-1, None)},
           title='Long spans, front elevations (banks and water cut 1 block in front)',
           note=('Top to bottom: round, segmental, pointed, lintel; all with the fence parapet; '
                 'the stacking gap is a drawing gap only; all dimensions ESTIMATE'),
           labels=lab)

    # --- parapet close-up: the round short span three times, terrain trimmed off
    pw, lab = World(), []
    for k, pp in enumerate(K.PARAPETS):
        w, info = K.build(K.short('round'), arch='round', parapet=pp)
        dz = k * PARAPET_DZ
        for (x, y, z), b in w.blocks.items():
            if -1 <= z <= W and info['xa'] - 1 <= x <= info['xb'] + 1:
                pw.blocks[(x, y, z + dz)] = b
        b0 = info['bays'][0][0]
        if pp == 'fence':
            lab.append(L('Fence: stone-brick wall rail between posts', sh(parapet_pt(info, b0 + 1), 0, -0.3, dz), 'left'))
            lab.append(L(f'Fence post every {K.FENCE_POST_EVERY} and over piers: stone brick, diorite slab',
                         sh(parapet_pt(info, info['xa'] + 2 * K.FENCE_POST_EVERY), 0, 0.6, dz), 'right'))
            lab.append(L('Bank-end post with lantern', sh(lantern_pt(info), 0, 0, dz), 'left'))
        elif pp == 'posts':
            lab.append(L('Posts: stone brick + diorite slab every 3, 2-wide gaps',
                         sh(parapet_pt(info, info['xa'] + 2 * K.POSTS_EVERY), 0, 0.6, dz), 'right'))
        else:
            lab.append(L('Solid: stone-brick wall 1 high, diorite slab coping',
                         sh(parapet_pt(info, b0 + 4), 0, 0.6, dz), 'right'))
    yw = K.WATER_SURFACE + K.ARCH_STYLES['round']['deck_h']
    render(pw, iso('front-left', yaw=ISO_YAW, pitch=34), f'{OUT}/{P}_parapets.png', style=style,
           scale=SC_PARAPET, clip={'y': (yw - 3, None)},
           title='Parapet options: fence (front), posts, solid (back), on the round short span',
           note=('Bridge cut 3 rows below the walk, banks left off; no merlons: the crenellated '
                 'parapet stays the ward bridge\'s look; all dimensions ESTIMATE'),
           labels=lab)

    # --- the chosen design: pointed arches, fence parapet --------------------------------
    # Front to back: the short span, the long span (flat deck), the stepped long span.
    site, lab = World(), []
    parts = [(K.build(K.short()), 'short'), (K.build(K.long()), 'long'),
             (K.build(K.long(), stepped=True), 'stepped')]
    cx = max(i['box'][1] for (_, i), _ in parts) / 2
    dz = 0
    for (w, info), kind in parts:
        dx = round(cx - (info['box'][0] + info['box'][1]) / 2)
        z0 = dz - info['box'][2]
        shifted(site, w, dx, 0, z0)
        k = len(info['bays']) // 2
        ops = ', '.join(str(o) for o in info['openings'])
        if kind == 'short':
            lab += [
                L(f'Short span: one pointed arch, {ops} clear, on shore abutments',
                  sh(crown_pt(info, 0), dx, 0, z0), 'right'),
            ]
        elif kind == 'long':
            b0 = info['bays'][0][0]
            lab += [
                L('Bank-end post with lantern', sh(lantern_pt(info), dx, 0, z0), 'left'),
                L('Fence parapet: stone-brick wall railing between posts',
                  sh(parapet_pt(info, b0 + 1), dx, 0, z0), 'left'),
                L(f'Long span, flat deck: pointed arches {ops} clear on {len(info["piers"])} piers',
                  sh(crown_pt(info, k), dx, 0, z0), 'right'),
            ]
        else:
            s0 = info['steps'][0]
            lab += [
                L('Slab steps over the abutment and piers', sh((s0 + 0.5, info['walk'][s0] + 0.5, 1.5), dx, 0, z0), 'left'),
                L(f'Long span, stepped deck: crown +{info["crown"]}, every arch rises with its bay',
                  sh(crown_pt(info, k), dx, 0, z0), 'right'),
            ]
        dz = z0 + info['box'][3] + 1 + SITE_ROW_GAP
    render(site, iso('front-left', yaw=ISO_YAW, pitch=SITE_PITCH), f'{OUT}/{P}_chosen_site.png', style=style, scale=SC_SITE,
           title='Chosen design: pointed (gothic) arches, fence parapet',
           note=('Front to back: short span, long span with a flat deck, long span with a stepped '
                 'deck (every slope in slabs); ward castle palette; the gaps between them are a '
                 'drawing gap only; all dimensions ESTIMATE'),
           labels=lab)

    # --- long span: pointed arches, fence parapet (the chosen design) ----------------------
    w, info = K.build(K.long())
    s = sub(info, w)
    render(w, fl, f'{OUT}/{P}_long_pointed_iso.png', style=style, scale=SC_LONG,
           title='Long span: pointed arches, fence parapet (chosen design)', note=s, labels=long_labels(info))
    piers = info['piers']
    tip = W + 1
    render(w, iso('back-right', yaw=ISO_YAW, pitch=ISO_PITCH), f'{OUT}/{P}_long_pointed_upstream.png',
           style=style, scale=SC_LONG, title='Long span, pointed arches, from upstream: the cutwaters', note=s,
           labels=[
               L(f'Cutwater nose, deepslate-brick stair caps, top y={K.CUTWATER_TOP + 1}',
                 (mid(piers[2]) - 0.5, K.CUTWATER_TOP + 1.5, W + 0.5), 'left'),
               L('Footing follows the nose, cobble-stair ledge',
                 (mid(piers[3]) - 0.5, K.FOOTING_TOP + 0.6, tip + 1.5), 'left'),
               L('Upstream face: the same arches and railing', crown_pt(info, 2, W), 'right'),
               L('Wingwall and abutment into the bank', (info['xa'] + 1.5, info['walk0'] - 2.5, W), 'right'),
           ])

    # --- long span: pointed arches, fence, stepped deck ------------------------------------
    w, info = K.build(K.long(), stepped=True)
    render(w, fl, f'{OUT}/{P}_long_pointed_stepped_iso.png', style=style, scale=SC_LONG,
           title='Long span: pointed arches, fence parapet, stepped deck', note=sub(info, w),
           labels=long_labels(info))

    # --- variant: long span, segmental arches, posts parapet -------------------------------
    w, info = K.build(K.long('segmental'), arch='segmental', parapet='posts')
    render(w, fl, f'{OUT}/{P}_long_segmental_iso.png', style=style, scale=SC_LONG,
           title='Variant: long span, segmental arches, posts parapet', note=sub(info, w),
           labels=long_labels(info))

    # --- short spans ------------------------------------------------------------------
    w, info = K.build(K.short())
    b0, b1 = info['bays'][0]
    render(w, fl, f'{OUT}/{P}_short_pointed_iso.png', style=style, scale=SC_SHORT,
           title='Short span: one pointed arch on shore abutments, fence parapet (chosen design)',
           note=sub(info, w),
           labels=[
               L('Bank-end post: cobble, brick wall, diorite, lantern', lantern_pt(info), 'left'),
               parapet_label(info, b0 + 1, 'left'),
               L('Cobblestone foot where the wall meets the bank', (-2.5, K.WATER_SURFACE + 1.5, 0), 'left'),
               arch_label(info, 0, 'right'),
               L('Deepslate-brick springer', (b1 + 0.5, info['springs'][0] + 0.5, 0), 'right'),
               L('Abutment and wingwall, weathered stone bricks', (b1 + 3.5, info['walk0'] - 2.5, 0), 'right'),
           ])

    w, info = K.build(K.short(), stepped=True)
    st = info['steps']
    render(w, fl, f'{OUT}/{P}_short_stepped_iso.png', style=style, scale=SC_SHORT,
           title='Short span, stepped deck: pointed arch, fence parapet', note=sub(info, w),
           labels=[
               L('Bank-end post at bank level', lantern_pt(info), 'left'),
               L(f'Two slab steps up on the abutment, crown +{info["crown"]}', (st[0] + 0.5, info['walk'][st[0]] + 0.5, 1.5), 'left'),
               arch_label(info, 0, 'right'),
               L('Parapet steps with the deck', parapet_pt(info, st[-1]), 'right'),
               L('Slab steps down to the bank (half a block each)', (st[-1] + 0.5, info['walk'][st[-1]] + 0.5, 1.5), 'right'),
           ])

    w, info = K.build(K.short(), dry=True)
    b0, b1 = info['bays'][0]
    render(w, fl, f'{OUT}/{P}_short_land.png', style=style, scale=SC_SHORT,
           title='Short span over land: pointed arch, fence parapet', note=sub(info, w),
           labels=[
               L('Bank-end post with lantern', lantern_pt(info), 'left'),
               parapet_label(info, b0, 'left'),
               L('Deepslate-brick springer', (b0 + 0.5, info['springs'][0] + 0.5, 0), 'left'),
               arch_label(info, 0, 'right'),
               L(f'Lane under the bridge, {K.ROAD_W} wide', (mid((b0, b1)), K.FLOOR_TOP + 1, -4), 'left'),
               L('Dry hollow at the old water level', (b1 + 0.5, K.FLOOR_TOP + 1, -5), 'right'),
           ])

if __name__ == '__main__':
    main()
