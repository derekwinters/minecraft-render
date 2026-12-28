"""Ship options moored at the cliff dock's crane berth: renders.

    python -m blockrender scenes/greymantle/cliff-dock/ship_options.py [--current]

With --current (as the docs site renders it) only the chosen ship G1 is drawn:
its berth view, sail, rooms and plans. Without it the whole study is drawn:

    out/ship_options_<a..f, g1, g2>_berth.png   each option at the crane berth, from the water
    out/ship_options_compare.png                   A to D berth views side by side
    out/ship_options_compare_cefd.png              C, E, F and D side by side (E and F sit between C and D)
    out/ship_options_compare_g.png                 G1 and G2 (F's body, E's sails) with F and E for reference
    out/ship_options_g1_sail.png                   G1's pirate-flag sail face-on from the bow
    out/ship_options_g1_lower_room.png             G1's lower room (captain's cabin) with its roof cut off
    out/ship_options_g1_upper_room.png             G1's upper room (navigation room) with its roof cut off
    out/ship_options_g1_plan_lower.png             plan at the lower room and main deck level, decorated
    out/ship_options_g1_plan_upper.png             plan at the upper room, quarterdeck and forecastle roof
    out/ship_options_lineup.png                    side elevation of every option at one scale
    out/ship_options_lineup_plan.png               deck plans of every option at one scale

Ship dimensions are the named constants in ships.py, the dock's in dock.py.
The user gave no ship sizes: every ship number is an ESTIMATE (a proposal).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import dock as D                                  # noqa: E402
import ships as S                                 # noqa: E402
from blockrender import World, render, iso, ortho, L, Style   # noqa: E402

OUT = 'out'
LABEL_SIZE = 24          # ESTIMATE (view only): label font px
BERTH_CLIP_X = (-12, 24)          # ESTIMATE (view only): berth views show x -12..24
BERTH_CLIP_Y = (S.WS - 1, None)   # ESTIMATE (view only): only the top water row (hides the deep box)
BERTH_SCALE = 30         # ESTIMATE (view only): px per block in the berth views
BERTH_PITCH = 28         # ESTIMATE (view only): a little flatter than isometric, to show the sails
BERTH_CLIP_Z = (None, 9)          # ESTIMATE (view only): water to the boathouse's back wall
BERTH_YAW = 35           # ESTIMATE (view only): turn toward the water side
LINEUP_ROW_GAP = 3       # ESTIMATE (view only): elevation: empty rows between the stacked ships
LINEUP_ROW_Z = 12        # ESTIMATE (view only): plan: z pitch of the ships side by side
LINEUP_X_STERN = 0       # ESTIMATE (view only): every stern at x 0
LINEUP_PLAN_CUT = 7      # ESTIMATE (view only): plan cut height above the waterline (above the castle rails)
LINEUP_SCALE = 30        # ESTIMATE (view only): px per block in the lineup views
SHEET_W = 3200           # ESTIMATE (view only): width of the comparison sheet
SAIL_FACE_SCALE = 44     # ESTIMATE (view only): px per block in G1's sail face view
ROOM_SCALE = 64          # ESTIMATE (view only): px per block in G1's room cutaways
ROOM_CLIP_U = (1, 7)     # ESTIMATE (view only): room cutaways show u 1..7 (the stern wall at u 0 cut away)
ROOM_CLIP_V = -2         # ESTIMATE (view only): and v -2 up (the water-side wall at v -3 cut away)
ROOM_PITCH = 62          # ESTIMATE (view only): steep, to look down into the rooms
ROOM_YAW = 40            # ESTIMATE (view only)
PLAN_SCALE = 48          # ESTIMATE (view only): px per block in G1's decorated plans
SHIP_NAME = 'The ship, a caravel with a pirate-flag sail'   # G1, the chosen ship, in its titles
TILES = os.path.join(OUT, '_ship_options')   # unlabelled tiles of the comparison sheet
style = Style(label_size=LABEL_SIZE, label_gap=14, ao=0.30)
WS = S.WS


def summary(i):
    m = 'mast' if i['masts'] == 1 else 'masts'
    return (f"{i['length']} long x {i['beam']} beam, draught {i['draught']}, "
            f"{i['masts']} {m}, tallest {i['mast_h']} above deck")


def dock_labels(k):
    jib_y = D.TOP + D.STONE_ROWS + D.TIMBER_ROWS - 1     # the hoist arm row (as in dock.boathouse)
    out = [
        L(f'Hoist arm at x={D.HOIST_X} over the walkway', (D.HOIST_X + 0.5, jib_y + 0.5, D.HOOK_Z + 0.5), 'right'),
        L('Boathouse', (2, D.TOP + 4, D.BH_Z0), 'right'),
    ]
    if k == 'c':             # the longship's sail stands clear of the hook barrel and crates
        out.append(L('Hanging barrel and crates under the hook', (D.HOIST_X - 0.5, D.DECK_TOP + 0.5, -D.WALK_W + 1.5), 'right'))
    return out


def ship_labels(k, i):
    p = i['pts']
    g = [L(f'Gangway from the walkway (y={D.DECK_TOP}), in the rail gap under the hoist', p['gangway'], 'right')]
    if k == 'a':
        return g + [
            L('Single mast, gaff mainsail', p['sail'], 'left'),
            L('Jib to the bowsprit', p['jib'], 'left'),
            L(f'Bowsprit, {S.A_SPRIT} beyond the stem', p['sprit'], 'left'),
            L('Spruce hull, dark oak gunwale, oak deck', p['hull'], 'left'),
            L('Tiller post and stern lantern', p['stern'], 'right'),
            L('Barrels on deck', p['deck'], 'left'),
        ]
    if k == 'b':
        return g + [
            L('Red and white square sail', p['sail'], 'left'),
            L('Stern castle with a door to the deck', p['castle'], 'right'),
            L('Forecastle', p['fore'], 'left'),
            L('Cargo hatch and barrels', p['hatch'], 'left'),
            L('Dark oak hull, spruce strake', p['hull'], 'left'),
            L('Stern lantern', p['stern'], 'right'),
        ]
    if k == 'c':
        return g + [
            L('Striped square sail, wider than the hull', p['sail'], 'left'),
            L('Curled stem post (stern the same)', p['stem'], 'left'),
            L('Shields along both sides', p['shields'], 'left'),
            L("Rowers' sea chests", p['chests'], 'left'),
            L('Steering oar', p['oar'], 'right'),
        ]
    if k == 'e':
        wk, q, pp, fc = i['levels']
        return g + [
            L('One big square sail, 9 wide', p['sail'], 'left'),
            L(f'Quarterdeck, tier 2 (walk y={WS + pp}), lanterns', p['poop'], 'right'),
            L(f'Stern cabin, tier 1 (walk y={WS + q}), windows', p['cabin'], 'right'),
            L(f'Forecastle (walk y={WS + fc}) and stem post', p['fore'], 'left'),
            L(f'Main deck (walk y={WS + wk}), level with the walkway', p['deck'], 'left'),
            L('Shields along both sides', p['shields'], 'left'),
            L('Oar ports', p['ports'], 'left'),
        ]
    if k in ('f', 'g1', 'g2'):                           # the caravel body (F, and G1/G2 on it)
        wk, q, pp, fc = i['levels']
        xs = i['x_stern']
        if k == 'f':
            rig = [L('Lateen mainsail', p['lateen'], 'left'), L('Square foresail', p['fore'], 'left')]
        elif k == 'g1':
            rig = [L(f"One mast at x={xs - S.G1_MAST_U}: pirate-flag square sail, 9 x {len(S.G1_SAIL_PATTERN)} wool", p['sail'], 'left'),
                   L('Dark oak hull and castle posts', p['hull'], 'left'),
                   L('Deck: cargo barrels and chests, deck guns (anvils), lanterns', i['pts']['decor'], 'left')]
        else:
            rig = [L(f'Main mast x={xs - S.F_MAIN_U}: striped square sail, 7 wide', p['main'], 'left'),
                   L(f'Foremast x={xs - S.F_FORE_MU}: striped square sail, 7 wide', p['fore'], 'left')]
        return g + rig + [
            L(f'Poop deck, tier 2 (walk y={WS + pp}), lanterns', p['poop'], 'right'),
            L(f'Aft cabin, tier 1 (walk y={WS + q}), windows', p['cabin'], 'right'),
            L(f'Forecastle (walk y={WS + fc})', p['forecastle'], 'left'),
            L(f'Main deck (walk y={WS + wk})', p['deck'], 'left'),
            L('Hold ports above the waterline', p['ports'], 'left'),
            L(f'Bowsprit, {S.F_SPRIT} beyond the stem', p['sprit'], 'left'),
        ]
    return g + [
        L('Main mast: course and topsail', p['course'], 'left'),
        L('Foremast', p['fore'], 'left'),
        L('Mizzen with a fore-and-aft sail', p['mizzen'], 'right'),
        L('Stern castle, two tiers, lanterns', p['poop'], 'right'),
        L('Forecastle', p['forecastle'], 'left'),
        L(f'Bowsprit, {S.D_SPRIT} beyond the stem', p['sprit'], 'left'),
        L('Gun ports in the wale', p['gunports'], 'left'),
    ]


def berth(k):
    """The labelled berth view, and an unlabelled tile for the comparison sheet."""
    w, dinfo, i = S.berth_world(k)
    path = f'{OUT}/ship_options_{k}_berth.png'
    cam = iso('front-left', yaw=BERTH_YAW, pitch=BERTH_PITCH)
    clip = {'x': BERTH_CLIP_X, 'y': BERTH_CLIP_Y, 'z': BERTH_CLIP_Z}
    render(w, cam, path, style=style, scale=BERTH_SCALE, clip=clip,
           title=f"{SHIP_NAME if k == 'g1' else i['name']} at the crane berth",
           note=summary(i) + f'; water deepened to {S.SHIP_WATER_DEPTH} in this view (dock renders: 3)',
           labels=ship_labels(k, i) + dock_labels(k))
    tile = f'{TILES}/{k}.png'
    render(w, cam, tile, style=style, scale=BERTH_SCALE, clip=clip, title=i['name'], note=summary(i))
    return tile, i


def g1_sail_face():
    """G1's pirate-flag sail seen face-on from the bow (looking east), cut at the sail."""
    w, i = S.ship_world('g1')
    sail_x = S.X_STERNS['g1'] - S.G1_MAST_U - 1
    n = len(S.G1_SAIL_PATTERN)
    render(w, ortho('left'), f'{OUT}/ship_options_g1_sail.png', scale=SAIL_FACE_SCALE,
           clip={'x': (sail_x, None)}, style=style, ruler=True, grid=True,
           ruler_vfmt=lambda y: f'y{y}', ruler_vtitle='in-game Y',
           title=f"{SHIP_NAME}: the sail face from the bow (looking east)",
           note=(f'cut at x {sail_x}: the sail, then the ship aft of it; {2 * S.G1_SAIL_HW + 1} x {n} wool, '
                 f"{''.join(S.G1_SAIL_PATTERN).count('.')} black and {''.join(S.G1_SAIL_PATTERN).count('#')} white; "
                 'black banner at the masthead'),
           labels=[L('Skull', (sail_x + 0.5, S.WS + i['levels'][0] + S.G1_SAIL_BOTTOM + n - 4.5, -7.5), 'right'),
                   L('Crossbones', (sail_x + 0.5, S.WS + i['levels'][0] + S.G1_SAIL_BOTTOM + 3.5, -5.5), 'right'),
                   L('Black banner at the masthead (seen edge-on)', (sail_x + 1.5, S.WS + i['levels'][0] + S.G1_MAST_H - 0.5, S.DOCK_SIDE_Z - S.F_HB - 1 + 0.93), 'right'),   # banner cell v -1, cloth on its +z side
                   L(f"Dark oak hull, deck walk y={S.WS + i['levels'][0]}", (sail_x + 0.5, S.WS + 1.5, -11.5), 'right')])


def _g1_pt(u, h, v):
    """World point (cell centre) of a G1 ship-local cell at its berth position."""
    return (S.X_STERNS['g1'] - u + 0.5, WS + h + 0.5, S.DOCK_SIDE_Z - S.F_HB + v + 0.5)


def g1_rooms():
    """G1's decorated rooms: a cutaway of each room (roof and ceiling cut off) and a
    plan at each level, with the decoration labelled."""
    w, i = S.ship_world('g1')
    p = _g1_pt
    xs = S.X_STERNS['g1']
    lo, up = S.G1_LOWER_H, S.G1_UPPER_H
    xclip = (xs - ROOM_CLIP_U[1], xs - ROOM_CLIP_U[0])
    zclip = (S.DOCK_SIDE_Z - S.F_HB + ROOM_CLIP_V, None)
    cam = iso('front-right', yaw=ROOM_YAW, pitch=ROOM_PITCH)   # from the stern quarter, water side
    lower_labels = [
        L('Bunk (red bed) across the stern alcove, 1 deep x 3 wide', p(1, lo, 0.5), 'right'),
        L('Treasure chest', p(1, lo, -1), 'right'),
        L('Bookshelves, a lantern on the water-side one', p(2, lo + 1, -2), 'left'),
        L('Chart table (dark oak slabs) with candles', p(3, lo, -1), 'left'),
        L('Lantern hanging over the table', p(4, lo + 1, -1), 'left'),
        L('Two chairs (oak stairs)', p(4, lo, -2), 'left'),
        L("Lectern: the captain's log", p(5, lo, -2), 'left'),
        L('Barrels and a sea chest on the dock side', p(4, lo, 2), 'right'),
        L('Blue carpet runner from the door', p(4, lo - 0.4, 0), 'right'),
        L('Door to the main deck (kept clear)', p(6, lo, 0), 'right'),
    ]
    render(w, cam, f'{OUT}/ship_options_g1_lower_room.png', style=style, scale=ROOM_SCALE,
           clip={'x': xclip, 'y': (None, WS + lo + 1), 'z': zclip},
           title="The ship's lower room (captain's cabin), roof, stern and water-side walls cut away",
           note=(f'room u 2..5 (4 deep) x 5 wide plus the stern alcove (1 deep x 3 wide); '
                 f'floor walk y={WS + lo}, 2 high; decoration only, walls and doors unchanged'),
           labels=lower_labels)
    upper_labels = [
        L('Cartography table with a candle, under the stern windows', p(1, up, 0), 'right'),
        L('Chest (charts)', p(1, up, -1), 'left'),
        L('Barrel (rope and canvas)', p(1, up, 1), 'right'),
        L('Lectern', p(2, up, -1), 'left'),
        L('Barrels in the side cells, a lantern on one', p(2, up, 2), 'right'),
        L('Barrel', p(2, up, -2), 'left'),
        L('Door to the quarterdeck (kept clear)', p(3, up, 0), 'right'),
        L('Helm: fence post with an open trapdoor wheel', p(5, up + 1, 0), 'right'),
        L('Lower room below', p(4, lo, -2), 'left'),
    ]
    render(w, cam, f'{OUT}/ship_options_g1_upper_room.png', style=style, scale=ROOM_SCALE,
           clip={'x': xclip, 'y': (None, WS + up + 1), 'z': zclip},
           title='The ship\'s upper room (navigation room), roof, stern and water-side walls cut away',
           note=(f'room u 1..2 (2 deep) x 3 wide, plus one cell each side in the forward row; '
                 f'floor walk y={WS + up}, 2 high; decoration only'),
           labels=upper_labels)
    ruler = dict(ruler=True, grid=True, ruler_vfmt=lambda z: f'z{z}')
    render(w, ortho('top'), f'{OUT}/ship_options_g1_plan_lower.png', style=style, scale=PLAN_SCALE,
           clip={'y': (None, WS + lo + 1)}, **ruler,
           title='The ship: plan at the lower room and main deck (walk y=%d), decorated' % (WS + lo),
           note='bow to the left; cut above the lower room (castle floors, masts and sails left off)',
           labels=[L("Lower room: captain's cabin", p(3, lo, 1), 'right'),
                   L('Stern alcove: bunk and treasure chest', p(1, lo, -1), 'right'),
                   L('Cargo: barrels and chests', p(8, lo, -2), 'left'),
                   L('Deck guns (anvils)', p(16, lo, -2), 'left'),
                   L('Lanterns on the bulwark', p(18, lo + 1, -3), 'left'),
                   L('Gangway (kept clear)', p(14, lo, 3), 'right'),
                   L('Mast', p(S.G1_MAST_U, lo, 0), 'left'),
                   L('Forecastle store: two barrels', p(24, lo, 0), 'left'),
                   L('Powder and shot: barrel and chest', p(19, lo, 2), 'right')])
    render(w, ortho('top'), f'{OUT}/ship_options_g1_plan_upper.png', style=style, scale=PLAN_SCALE,
           clip={'y': (None, WS + up + 1)}, **ruler,
           title='The ship: plan at the upper room, quarterdeck and forecastle roof (walk y=%d)' % (WS + up),
           note='bow to the left; cut above the upper room; the main deck below shows through',
           labels=[L('Upper room: navigation room', p(1, up, 0), 'right'),
                   L('Helm on the quarterdeck', p(5, up, 0), 'right'),
                   L("Ship's bell on the forecastle roof", p(24, up, 0), 'left'),
                   L('Main deck below', p(10, lo, 0), 'left')])


def sheet(paths, out, cols, title):
    from PIL import Image, ImageDraw
    from blockrender.render import font
    ims = [Image.open(p).convert('RGB') for p in paths]
    w = max(i.width for i in ims)
    h = max(i.height for i in ims)
    rows = (len(ims) + cols - 1) // cols
    head = 90
    sh = Image.new('RGB', (cols * w, head + rows * h), (236, 233, 226))
    d = ImageDraw.Draw(sh)
    d.text((30, 24), title, fill=(30, 30, 30), font=font(44))
    for n, im in enumerate(ims):
        sh.paste(im, ((n % cols) * w + (w - im.width) // 2, head + (n // cols) * h))
    if sh.width > SHEET_W:
        sh = sh.resize((SHEET_W, round(sh.height * SHEET_W / sh.width)), Image.LANCZOS)
    sh.save(out)
    print(f'wrote {out}  {sh.width}x{sh.height}')


def _row_world(axis):
    """Every ship option, sterns lined up at x = LINEUP_X_STERN, bows west, stacked
    one above the other (axis 'y', for the elevation) or side by side in z
    (axis 'z', for the plan). Returns (world, {key: (info, waterline y, zc)})."""
    w = World()
    out = {}
    ws = 0
    for n, k in enumerate(reversed(S.OPTIONS)):          # D at the bottom / front
        probe = World()
        S.place(probe, k, LINEUP_X_STERN, 0, ws=0)
        (_, lo, _), (_, hi, _) = probe.bounds()
        if axis == 'y':
            ws += -lo if n == 0 else -lo + LINEUP_ROW_GAP
        zc = 0 if axis == 'y' else -n * LINEUP_ROW_Z
        _, i = S.place(w, k, LINEUP_X_STERN, zc, ws=ws if axis == 'y' else WS)
        out[k] = (i, ws if axis == 'y' else WS, zc)
        if axis == 'y':
            out[k] += (lo, hi)
            ws += hi + 1
    return w, out


def lineup():
    """Side elevation and deck plans of every ship option at one scale, without water."""
    w, rows = _row_world('y')
    x0 = LINEUP_X_STERN - S.D_LEN - S.D_SPRIT - 2
    guides, labels = [], []
    for n, (k, (i, ws, zc, lo, hi)) in enumerate(rows.items()):
        guides.append(((x0, ws, 0.5), (LINEUP_X_STERN + 3, ws, 0.5)))
        side = 'left' if n % 2 else 'right'
        labels.append(L(f"{i['name']}: {summary(i)}", (i['x_bow'] + 0.5, ws + 1.5, 0.5), side))
    i, ws = rows['d'][:2]
    labels.append(L(f'Waterline (dashed); Option D keel {S.D_DRAUGHT} below it', (LINEUP_X_STERN - 12.5, ws - S.D_DRAUGHT + 0.5, 0.5), 'right'))
    note = ('Bows to the left, sterns lined up. Lengths stem to stern (bowsprits extra); '
            'ruler: blocks above each ship\'s own waterline. Square sails are seen edge-on.')
    render(w, ortho('front'), f'{OUT}/ship_options_lineup.png', scale=LINEUP_SCALE, ruler=True, grid=True,
           ruler_vfmt=lambda y: next((f'{y - r[1]}' for r in rows.values() if r[1] + r[3] <= y <= r[1] + r[4]), ''),
           ruler_vtitle='above waterline', style=style, guides=guides,
           title='Ship options A to G2 at one scale: side elevation', note=note, labels=labels)
    w, rows = _row_world('z')
    labels = []
    for k, (i, ws, zc) in rows.items():
        labels.append(L(f"{i['name']}: {i['length']} long x {i['beam']} beam",
                        (i['x_bow'] + 0.5, WS + 1, zc + 0.5), 'left'))
    render(w, ortho('top'), f'{OUT}/ship_options_lineup_plan.png', scale=LINEUP_SCALE, ruler=True, grid=True,
           ruler_vfmt=lambda z: f'z{z}', style=style, clip={'y': (None, WS + LINEUP_PLAN_CUT)},
           title=f'Ship options A to G2 at one scale: deck plans (cut {LINEUP_PLAN_CUT} above the waterline)',
           note='Bows to the left, sterns lined up; masts and sails above the cut are left off.',
           labels=labels)


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    if '--current' in args:          # the chosen ship only (the docs site)
        os.makedirs(TILES, exist_ok=True)
        berth('g1')
        g1_sail_face()
        g1_rooms()
        return
    os.makedirs(TILES, exist_ok=True)
    tiles = {k: berth(k)[0] for k in S.OPTIONS}
    g1_sail_face()
    g1_rooms()
    sheet([tiles[k] for k in 'abcd'], f'{OUT}/ship_options_compare.png', 2,
          'Ship options at the cliff dock crane berth: A cutter, B cog, C longship, D carrack')
    sheet([tiles[k] for k in 'cefd'], f'{OUT}/ship_options_compare_cefd.png', 2,
          'Between the longship and the carrack: C longship, E war galley, F caravel, D carrack')
    sheet([tiles[k] for k in ('g1', 'g2', 'f', 'e')], f'{OUT}/ship_options_compare_g.png', 2,
          "F's body with E's sail: G1 one square sail, G2 two square sails, with F and E for reference")
    lineup()


if __name__ == '__main__':
    main()
