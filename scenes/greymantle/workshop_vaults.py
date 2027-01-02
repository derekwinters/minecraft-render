"""Workshop + golem vault: 3 workshops x 2 layouts (U underground, S same level).

    python -m blockrender scenes/greymantle/workshop_vaults.py

Builder: workshop_vault_kit.py. Notes and dimensions: WORKSHOP_VAULTS.md.
U: the castle's golem cellar model "one room, 3 high with spacers"
(golem_house.u1_cellar, GOLEM_VARIANTS.md) under the workshop, which is its
drop room. S: one golem room behind the room wall (outer ring of double
chests, optional inner ring).

Writes out/workshop_vault_<variant>_<U|S>_<view>.png for variant in portal,
stone, ore:
    ext         exterior, front-left
    cut         cutaway through the furnace > hopper > copper chest chain,
                the iron door and into the golem room (U: the 3-high runs
                over the sunken strip)
    section     flat section through the hopper chain, with a ruler
    U only:
    plan_shop   plan of the workshop level (g)
    plan_vault  plan of the vault level (g-6) with every slot code + bay table
    S only:
    plan        plan of the one level with every slot code + slot table
plus out/workshop_vault_ore_U_plan_vault_outer_only.png (the same room with
the optional inner spine left out) and out/workshop_vault_compare.png (U vs S
for all three). Prints the hopper-chain, room and golem-isolation checks.
"""
import os
import sys
import textwrap

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import workshop_vault_kit as V            # noqa: E402
import golem_oneroom as GO                # noqa: E402  (the cellar plan overlay)
from storage_vault import fit_text, _hex  # noqa: E402
from vault_plan import ISLES              # noqa: E402
from blockrender import World, render, iso, ortho, L, Style   # noqa: E402
from blockrender.render import BG, INK, font           # noqa: E402

G = V.U_G                   # scene placement: workshop walking level = golem_house's g
OUT = 'out/workshop_vault'
STYLE = Style(label_size=22)
EXT_SCALE = 32              # px per block, exteriors
CUT_SCALE = 60              # px per block, cutaways
CUT_PITCH = 40              # cutaway camera pitch (degrees): steep enough to see into the room
CUT_YAW_U = 50              # U cutaway: from the back-right, a little toward the left wall
CUT_YAW_S = 62              # S cutaway: turned toward the inside face of the room wall
SECTION_SCALE = 64          # px per block, flat sections
PLAN_SCALE = 76             # px per block, plans (slot boxes sit on the chests)
PANEL_W = 1000              # compare sheet: panel width (px)
ORDER = ('portal', 'stone', 'ore')
ISLE = {I['n']: I for I in ISLES}
GH_SPINE_U0 = V.GH.U1_SPINE_U[0]   # left end of the inner spine (label)
OUTER_ONLY = ('ore', 'U')   # the one design whose plan is also drawn without the inner ring
LEAD_Z = .15                # plan leaders aim low in a block, clear of the box text
WALL_NAME = {'+b': 'door wall', '+a': 'left wall', '-b': 'far wall', '-a': 'right wall'}


def rel(y):
    d = y - G
    return 'g' if d == 0 else f'g{d:+d}'


def name_of(info):
    v = info['variant']
    lay = 'U: underground vault' if info['kind'] == 'U' else 'S: same level'
    return f'{v["title"]} + {v["vault"]}, {lay}'


def counts(R):
    o, i = R['outer'], R['inner']
    return f'outer ring {o} double chests, + inner ring {i} = {o + i}'


# ================================================================ overlay: slot codes on the chests
def dashed_rect(d, box, col, width=3, dash=12):
    x0, y0, x1, y1 = box
    for (ax, ay, bx, by) in ((x0, y0, x1, y0), (x1, y0, x1, y1), (x1, y1, x0, y1), (x0, y1, x0, y0)):
        n = max(1, int(max(abs(bx - ax), abs(by - ay)) / dash))
        for k in range(0, n, 2):
            t0, t1 = k / n, min(1, (k + 1) / n)
            d.line([(ax + (bx - ax) * t0, ay + (by - ay) * t0),
                    (ax + (bx - ax) * t1, ay + (by - ay) * t1)], fill=col, width=width)


def room_overlay(info, y_top):
    """Each double chest of the room gets a box on top of it (plan): slot
    code + short title (isle colour), 'Open' for the spare outer positions,
    dashed for the optional inner ring, which is also outlined as a whole."""
    R = info['vault']
    F = R['F']
    n = info['isle']
    col = _hex(ISLE[n]['color'])
    f_code = font(17)
    grey = (120, 118, 112, 255)

    def rect(cells, to_px, inset=3):
        pts = []
        for a, b in cells:
            for da in (0, 1):
                for db in (0, 1):
                    pts.append(to_px(F.pt(a + da, y_top + 1, b + db)))
        xs, ys = [q[0] for q in pts], [q[1] for q in pts]
        return min(xs) + inset, min(ys) + inset, max(xs) - inset, max(ys) - inset

    def draw(d, to_px, scale):
        for p in R['pairs'] + R['inner_pairs']:
            x0, y0, x1, y1 = rect(p['cells'], to_px)
            s = p['slot']
            if p['inner']:
                d.rounded_rectangle([x0, y0, x1, y1], 6, fill=(232, 236, 242, 215))
                dashed_rect(d, (x0, y0, x1, y1), (70, 90, 130, 255), width=2, dash=8)
                code, title, tc = 'inner', 'optional, open', (70, 90, 130, 255)
            elif s is None or s['title'] == 'Open':
                d.rounded_rectangle([x0, y0, x1, y1], 6, fill=(240, 238, 232, 215),
                                    outline=grey, width=2)
                code = s['code'] if s else 'open'
                title, tc = 'Open (future)' if s is None else 'Open', grey
            else:
                d.rounded_rectangle([x0, y0, x1, y1], 6, fill=(255, 255, 255, 225),
                                    outline=col + (255,), width=2)
                code, title, tc = s['code'], s['short'], (30, 30, 34, 255)
            d.text((x0 + 5, y0 + 3), code, font=f_code,
                   fill=(col + (255,) if n != 2 else (40, 40, 46, 255)) if
                   (s is not None and not p['inner'] and s['title'] != 'Open') else tc)
            fn, lines = fit_text(d, title, x1 - x0 - 8)
            for i, t in enumerate(lines[:4]):
                d.text((x0 + 5, y0 + 23 + 14 * i), t, font=fn, fill=tc)
        if R['island']:
            a0, a1, b0, b1 = R['island']
            cells = [(a, b) for a in range(a0, a1 + 1) for b in range(b0, b1 + 1)]
            x0, y0, x1, y1 = rect(cells, to_px, inset=-int(.35 * scale))
            dashed_rect(d, (x0, y0, x1, y1), (70, 90, 130, 255), width=4, dash=14)
    return draw


def room_table(info, height):
    """Slot table for the room: counts, then every slot in order round the
    room from the iron door (wall as seen from the door side)."""
    R = info['vault']
    n = info['isle']
    I = ISLE[n]
    col = _hex(I['color'])
    f_h, f_b, f_s = font(32), font(27), font(25, bold=False)
    width = 1300
    im = Image.new('RGB', (width, height), BG)
    d = ImageDraw.Draw(im)
    y = 10
    d.rounded_rectangle([0, y, width - 10, y + 48], 6, fill=col)
    d.text((10, y + 6), f"Store house {n}  {I['name']}: one golem room", font=f_h,
           fill=(255, 255, 255))
    y += 54
    A, B = R['size']
    o, i = R['outer'], R['inner_cap']
    inner_t = f'Inner ring (optional): {i} double chests, all open.' if R['island'] else \
        f'Inner ring (optional): left out here; room for {i} double chests.'
    for t in (f'Room {A} x {B} inside, {V.GOLEMS} copper golems, 2 copper input chests.',
              f'Outer ring: {o} double chests = {R["slots"]} slots + {o - R["slots"]} open.',
              inner_t,
              f'Total: {o} (outer only) or {o + i} (with the inner ring).'):
        d.text((4, y), t, font=f_b, fill=INK)
        y += 38
    y += 6
    d.text((4, y), 'Round the room from the iron door (walls as seen from the door side):',
           font=f_b, fill=(60, 60, 68))
    y += 40
    bay_name = {b['n']: b['name'] for b in I['bays']}
    last_bay, open_run = None, 0
    for p in R['pairs']:
        s = p['slot']
        if s is None:
            open_run += 1
            continue
        if open_run:
            d.text((36, y), f'{open_run} x Open (future), on the far side of the room', font=f_s,
                   fill=(120, 118, 112))
            y += 32
            open_run = 0
        bay = int(s['code'].split('.')[1])
        if bay != last_bay:
            d.text((18, y), f"Bay {n}.{bay}  {bay_name[bay]}", font=f_b, fill=(60, 60, 68))
            y += 36
            last_bay = bay
        fr = '' if s['frame'] == '—' else f"  [{s['frame']}]"
        d.text((36, y), s['code'], font=f_s, fill=col if n != 2 else INK)
        d.text((130, y), f"{s['title']}{fr}", font=f_s, fill=(40, 40, 46))
        d.text((width - 180, y), WALL_NAME[p['f']], font=f_s, fill=(110, 108, 104))
        y += 32
    if n == 2:
        y += 4
        d.text((36, y), '2.4.1 and 2.4.3 do not exist (old stair bay): 2 more open positions',
               font=f_s, fill=(120, 90, 50))
        y += 32
    assert y < height, 'table too tall'
    return im


def with_table(path, info):
    """Paste the room's slot table to the right of a plan."""
    im = Image.open(path).convert('RGB')
    tb = room_table(info, max(im.height - 40, 900))
    out = Image.new('RGB', (im.width + tb.width + 30, max(im.height, tb.height + 40)), BG)
    out.paste(im, (0, 0))
    out.paste(tb, (im.width + 10, 40))
    out.save(path)


# ================================================================ views
def ext(w, info):
    key, kind, g = info['key'], info['kind'], info['g']
    p, r = info['palette'], info['room']
    a_name, b_name = p['a']['name'], p['b']['name']
    labs = []
    clip = None
    if kind == 'U':
        gl = g - V.STOREY
        x0, z0 = V.U_BX[0], V.U_BZ[0]
        clip = {'x': (V.U_VAULT[0], V.PLOT + V.TER_SIDE)}
        labs += [
            L('Terrain cut away at x 0 to show the buried vault', (0, gl - 2.5, -2.5), 'right'),
            L('Vault perimeter wall (x 0 shown), 1 thick, all 4 sides, no openings',
              (0, gl + 2.0, 5.0), 'right'),
            L('Wall goes down to g-9 (the slab steps down under the 3-high chest runs)',
              (0, gl - 2.5, 5.0), 'right'),
            L('Ceiling slab g-2, g-1 = workshop floor; cobblestone apron on top',
              (0, g - 1.5, 5.0), 'right'),
            L('Cut pad: terrace level at g over the whole cell', (3.5, g, -2.5), 'right'),
            L(f'Corner quoins (accent A: {a_name})', (x0, g + 2.5, z0), 'right'),
            L('Workshop door x 7-8 (the only way in: stair inside)', (8.0, g + 1.0, z0),
              'left'),
            L(f'Window under an accent-B lintel ({b_name})', (V.U_SHOP_WIN_X[0] + .5, g + 2.0, z0),
              'right'),
            L('Retaining wall of the cut pad, hillside 2 higher', (0.5, g + 1.0, V.PLOT + 3),
              'right'),
        ]
    else:
        x0, z0 = V.S_BX[0], V.S_BZ[0]
        labs += [
            L('Workshop door x 7-8 (the left plot\'s door slot)', (8.0, g + 1.0, z0),
              'right'),
            L(f'Corner quoins (accent A: {a_name})', (x0, g + 2.5, z0), 'right'),
            L('One golem room (right plot, x 20..29), behind the room wall', (25.5, g + 2.5, z0),
              'left'),
            L('Terrace (walk g), cobblestone apron', (3.5, g, 0.5), 'right'),
            L('Bank up to the next terrace behind', (-2.5, V.s_ground(g, -3, 19), 19.5), 'right'),
            L(f'Window under an accent-B lintel ({b_name})', (V.S_SHOP_WIN_X[0] + .5, g + 2.0, z0),
              'right'),
        ]
    labs.append(L('Steep slate gable (deepslate tiles), ridge along x',
                  (8.5 if kind == 'U' else 24.5, info['ridge'] - 4, 6.5), 'left'))
    if key == 'portal':
        labs += [L('Tall gable window, polished blackstone surround', r['gable'], 'right'),
                 L('Crying obsidian keystones', r['keystone'], 'right'),
                 L('Blackstone quoins on the workshop storey',
                   (V.U_BX[1] + 1 if kind == 'U' else V.S_BX[1] + 1, g + 1.5,
                    V.U_BZ[0] if kind == 'U' else V.S_BZ[0]), 'left')]
    elif key == 'stone':
        labs += [L('Stone-yard lean-to on the apron (slab roof on wall posts)', r['leanto'],
                   'left'),
                 L('Yard stonecutter', r['yard_cutter'], 'left'),
                 L('Block piles: cobble, stone, deepslate, andesite', r['piles'], 'left')]
    else:
        labs += [L('Chimney stack (cobblestone) over the smoke hood', r['chimney'], 'left')]
    render(w, iso('front-left'), f'{OUT}_{key}_{kind}_ext.png', labels=labs, style=STYLE,
           scale=EXT_SCALE, clip=clip,
           title=f'{name_of(info)}: exterior ({p["key"]} colourway)')


DV = {'+x': (1, 0, 0), '-x': (-1, 0, 0), '+z': (0, 0, 1), '-z': (0, 0, -1), '-y': (0, -1, 0)}


def tidy(wc):
    """Drop item frames and hanging lanterns whose support was cut away."""
    for (x, y, z), b in list(wc.items()):
        if b.name == 'item_frame':
            d = DV.get(b.get('facing'), (0, -1, 0))            # no facing: on a lid
            if wc.get(x + d[0], y + d[1], z + d[2]) is None:
                wc.remove(x, y, z)
        elif b.name == 'lantern' and b.get('hanging') and wc.get(x, y + 1, z) is None:
            wc.remove(x, y, z)
    return wc


def _overlay(draw, *more):
    """An old (draw, to_px, scale) overlay as render's (canvas, to_px) one (and more after it)."""
    def go(canvas, to_px):
        for dr in (draw,) + more:
            dr(ImageDraw.Draw(canvas, 'RGBA'), to_px, PLAN_SCALE)
    return go


BAY_GOLD = (196, 140, 20, 255)


def bay_spots(w, info):
    """The copper column's golem bay -> [(rank, (x, z) plan spot, slot)]: each of its
    double chests numbered nearest first, a disc over its column (two chests of one
    column side by side over its two cells)."""
    R = info['vault']
    bay = R['copper_column']['bay']
    slots = {(tuple(c), s['level']): s for s in R['slot_list'] for c in s['cells']}
    cols = {}
    for i, p in enumerate(bay, 1):
        s = slots[((p[0], p[2]), p[1])]
        cols.setdefault(tuple(map(tuple, s['cells'])), []).append((i, p, s))
    out = []
    for cells, items in cols.items():
        items.sort(key=lambda t: t[1][1])
        if len(items) == 1:
            spots = [(sum(c[0] for c in cells) / 2 + .5, sum(c[1] for c in cells) / 2 + .5)]
        else:
            spots = [(c[0] + .5, c[1] + .5) for c in cells]
        out += [(i, xz, s) for (i, _, s), xz in zip(items, spots)]
    return sorted(out, key=lambda t: t[0])


def bay_overlay(w, info, y):
    """Numbered gold discs over the golem bay's chests (plan at row y)."""
    spots = bay_spots(w, info)
    f = font(20)
    more = info['vault']['copper_column']['golems'][1:]      # a busy vault's second golem (G1 is drawn)

    def draw(d, to_px, scale):
        for k, (gx, _, gz) in enumerate(more, 2):
            px, py = to_px((gx + .5, y, gz + .5))
            t = f'G{k}'
            tw = d.textlength(t, font=font(18))
            d.rounded_rectangle([px - tw / 2 - 6, py + 14, px + tw / 2 + 6, py + 40], 5,
                                fill=(201, 111, 58, 240), outline=(255, 255, 255, 255), width=2)
            d.text((px - tw / 2, py + 16), t, font=font(18), fill=(255, 255, 255, 255))
        r = 13
        for i, (x, z), _ in spots:
            cx, cy = to_px((x, y, z))
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=BAY_GOLD, outline=(255, 255, 255, 255), width=3)
            t = str(i)
            d.text((cx - d.textlength(t, font=f) / 2, cy - 11), t, font=f, fill=(255, 255, 255, 255))
    return draw


def cut_setup(w, info):
    """World, camera for the cutaway into the golem room.
    U: cut at x 13 and z 13 (through the hand-over hopper, the copper
    line's first hoppers and the iron door); everything from the ceiling
    slab up is taken off except the furnace bank and its slab (x 2..4,
    z 9..13) and the copper line's hoppers in the ceiling; seen from the back-right, into the room: the 3-high runs of
    the left and front walls over the sunken strip.
    S: cut at z 11 (through the bank's last furnace and copper chest A) and
    at x 28; the room's ceiling is off; seen from the back-right."""
    g = info['g']
    if info['kind'] == 'U':
        gl = g - V.STOREY
        wc = w.clipped(x=(V.U_VAULT[0], V.U_VAULT[1] - 2), z=(V.U_VAULT[0], V.U_VAULT[1] - 2),
                       y=(gl - 3, g + V.WALL_UP))
        for (x, y, z) in [p for p, _ in wc.items()]:
            b = wc.get(x, y, z)
            if y >= g - 2 and not (2 <= x <= 4 and 9 <= z <= 13) and not (
                    y == g - 2 and b is not None and b.name == 'hopper'):
                wc.remove(x, y, z)
        return tidy(wc), iso('back-right', yaw=CUT_YAW_U, pitch=CUT_PITCH)
    wc = w.clipped(x=(12, V.S_ROOM_X[1] - 1), z=(V.S_BZ[0], V.S_COPPER_Z['A']),
                   y=(g - 2, g + V.WALL_UP))
    return tidy(wc), iso('back-right', yaw=CUT_YAW_S, pitch=CUT_PITCH)


def cut_u_labels(info):
    """Labels for the U cutaway."""
    g = info['g']
    gl = g - V.STOREY
    f = info['variant']['furnace'].replace('_', ' ')
    R = info['vault']
    u1 = R['u1']
    cl = {c['bay']: c for c in R['cells']}
    n = info['isle']
    left = next(r for r in u1['runs'] if r['bay'] == 1)
    front = next(r for r in u1['runs'] if r['bay'] == 2)
    hx, hy, hz = info['chain']['handover']
    x, zb = V.U_BANK_X, V.U_BANK_Z
    cc, gol = cl[1]['cu'], cl[1]['golem']
    ng = len(R['copper_column']['golems'])
    labs = [
        L('Input barrel (raw items) on a hopper DOWN', (x + .5, g + 2.5, zb[1] + .5), 'left'),
        L(f'{f.capitalize()} bank (4) along the left wall, lit, fronts +x',
          (x + 1, g + .5, zb[2] + .5), 'left'),
        L('Fuel barrel on a side hopper into the back', (V.U_FUEL_X + .5, g + 1.5, zb[0]),
          'left'),
        L('Output hoppers in the floor slab (g-1), running +z', (x + 1, g - .5, zb[3] + .5),
          'left'),
        L(f'Hand-over hopper (g-1) pointing -x into bay {n}.1\'s column', (hx + 1, hy + .5,
                                                                             hz + .5), 'left'),
        L(f'Deposit barrel {n}.1 over the line\'s first hopper (frame on the lid)',
          (cl[1]['deposit'][0] + .5, g + .5, 14), 'left'),
        L('Copper line in the ceiling slab (g-2), z 13 -> 10, then down the ring',
          (2.5, g - 2, 11.5), 'left'),
        L('The one copper chest: the foot of bay 1\'s back column, fed from behind',
          (cc[0] + .5, cc[1] + .5, cc[2] + .5), 'left'),
        L(f'Its {ng} copper golems (a busy vault), on the strip inside the iron door' if ng > 1 else
          'Its copper golem, on the strip inside the iron door',
          (gol[0] + .5, gol[1] + 1.0, gol[2] + .5), 'left'),
        L('Iron door from the stair vestibule (+ a button on each side)',
          (R['door']['door'][0] + .5, gl + 1.0, 14), 'left'),
        L(f'Bay {n}.1 = left wall: double chests 3 high (g-7, g-6, g-5)',
          (2.0, gl + .5, left['cols'][1][0][1] + 1.0), 'right'),
        L('Sunken strip (walk g-7): the golem reaches the bottom 2 chests',
          (2.5, gl - 1, 7.0), 'right'),
        L('Spacer pillar (full block, not a stair)',
          (2.0, gl + 1.5, left['spacers'][0][1] + .5), 'right'),
        L('Corner L-pillar: no chest in a corner', (2.0, gl + 2.5, 2.5), 'right'),
        L(f'Bay {n}.2 = front wall, 3 columns x 3', (front['cols'][1][0][0] + 1.0, gl + 1.5,
                                                     2.0), 'right'),
        L('Item frames on the band g-4, 2 per column', (front['cols'][2][0][0] + .5,
                                                         gl + 2.5, 1.5), 'right'),
        L('Stair down into the strip at each end', (2.5, gl - .5, 11.5), 'left'),
    ]
    if R['inner']:
        labs.append(L(f'Optional inner spine: {R["inner"]} double chests, 2 high',
                      (8.0, gl + 2.0, 7.5), 'right'))
    if info['key'] == 'portal':
        px, _, pz = info['chain']['portal_drop']
        labs.append(L('Portal drop-off barrel -> the bank line -> the copper chest', (px + .5, g + .5, pz + 1),
                      'left'))
    return labs


def cut(w, info):
    key, kind, g = info['key'], info['kind'], info['g']
    v = info['variant']
    R = info['vault']
    f = v['furnace'].replace('_', ' ')
    labs = []
    if kind == 'U':
        labs = cut_u_labels(info)
        title = 'cutaway through the hopper chain, the iron door and the golem room'
        note = ('Cut at z 13 (through the hand-over hopper, the copper line\'s first hoppers '
                'and the iron door) and at x 13; the workshop is taken off above the ceiling slab, '
                'except the furnace bank on its slab.\nSeen from the back-right. The stair '
                'vestibule (z 14) is behind the cut.')
    else:
        cB = R['copper']['B']
        GA = R['golems'][0]
        fr = next(p['frame_at'] for p in R['pairs'] if 'frame_at' in p and
                  p['frame_at'][2] <= 11)
        x, xw = V.S_BANK_X + .5, V.S_ROOMWALL_X + .5
        zc = V.S_COPPER_Z['A'] + 1.0
        labs += [
            L('Input barrel g+3 on a hopper DOWN', (x, g + 3.5, zc), 'auto'),
            L(f'{f.capitalize()} at g+1 (last of the bank of 4), lit', (x, g + 1.5, zc), 'auto'),
            L('Output hopper at g, points +x through the wall', (x, g + .5, zc), 'auto'),
            L('Copper chest A, in the room wall', (xw, g + .5, zc), 'auto'),
            L('Fuel hopper in the wall, into the furnace back', (xw, g + 1.5, zc), 'auto'),
            L('Fuel line in the wall (g+2)', (xw, g + 2.5, zc), 'auto'),
            L('Copper chest B (fed by drop-off B)', (cB[0] + 1.0, g + .5, cB[2] + .5), 'auto'),
            L('Iron door (inside face)', (V.S_ROOMWALL_X + 1.0, g + 1.0, V.S_DOOR_Z + .5),
              'right'),
            L('Button inside', (R['b_in'][0] + .3, g + 1.5, R['b_in'][2] + .5), 'auto'),
            L('Outer ring: double chests, 2 barrels on each, frame band g+2',
              (24.0, g + .5, 4.0), 'auto'),
            L('Item frame (slot item) on the band', (fr[0] + .5, fr[1] + .5, fr[2] + .5),
              'auto'),
            L(f'Optional inner ring: {R["inner"]} double chests back to back',
              (25.0, g + 3.0, 8.5), 'auto'),
            L(f'Copper golems ({V.GOLEMS} drawn)', (GA[0] + .5, g + 1.2, GA[2] + .5), 'auto'),
        ]
        title = 'cutaway through the hopper chain (z 11), the room wall and the golem room'
        note = ('Cut at z 11 (through furnace > output hopper > copper chest A), at x 28 (the far '
                'ring is cut away) and above g+3 (the room\'s ceiling slab). Seen from the '
                'back-right; the workshop is behind the room wall.')
    wc, cam = cut_setup(w, info)
    render(wc, cam, f'{OUT}_{key}_{kind}_cut.png', labels=labs, style=STYLE, scale=CUT_SCALE,
           title=f'{name_of(info)}: {title}', note=note)


def section(w, info):
    key, kind, g = info['key'], info['kind'], info['g']
    f = info['variant']['furnace'].replace('_', ' ')
    R = info['vault']
    if kind == 'U':
        return section_u(w, info)
    else:
        z = V.S_COPPER_Z['A']
        x, xw = V.S_BANK_X + .5, V.S_ROOMWALL_X + .5
        labs = [
            L('Input barrel g+3', (x, g + 3.5, z), 'right'),
            L('Hopper DOWN g+2 (input, into the top)', (x, g + 2.5, z), 'right'),
            L(f'{f.capitalize()} g+1 (front to the workshop)', (x, g + 1.5, z), 'right'),
            L('Output hopper g: pulls from the furnace, points +x through the wall',
              (x, g + .5, z), 'right'),
            L('Copper chest A at g, in the room wall: the golems empty it', (xw, g + .75, z),
              'left'),
            L('Fuel side hopper g+1 (in the wall), points -x into the furnace back',
              (xw, g + 1.75, z), 'left'),
            L('Fuel line g+2 (in the wall), fed from the fuel barrel at z 7', (xw, g + 2.75, z),
              'left'),
            L('Far wall of the outer ring: double chest, 2 barrels on it, frame band g+2',
              (29.5, g + 1.5, z), 'left'),
            L('Room ceiling slab g+4, g+5', (25.5, g + 4.5, z), 'left'),
        ]
        cam, clip = ortho('front'), {'z': (z, z), 'x': (V.S_BANK_X - 4, V.S_BX[1]),
                                     'y': (g - 2, g + 6)}
        title = f'section through the furnace at z {z}, seen from the front'
    render(w, cam, f'{OUT}_{key}_{kind}_section.png', clip=clip, ruler=True, grid=True,
           labels=labs, style=STYLE, scale=SECTION_SCALE, ruler_vfmt=rel,
           ruler_vtitle='height (g = workshop floor)', title=f'{name_of(info)}: {title}')


def section_u(w, info):
    """Flat section along the left wall, seen from +x: the furnace bank (x 3)
    over bay 1's 3-high run (x 1) and its sunken strip (x 2), the hand-over
    hopper, the copper line along the ceiling (x 2, z 13 -> 10), the copper
    chest at the foot of the run's back column (x 1, z 9..10) and the
    vestibule stair."""
    key, g = info['key'], info['g']
    gl = g - V.STOREY
    f = info['variant']['furnace'].replace('_', ' ')
    R = info['vault']
    n = info['isle']
    u1 = R['u1']
    left = next(r for r in u1['runs'] if r['bay'] == 1)
    treads = set(R['stair'])
    keep3 = {'furnace', 'blast_furnace', 'hopper', 'barrel', 'item_frame'}
    sw = World()
    for (x, y, z), b in w.items():
        if not (1 <= x <= 3 and gl - 3 <= y <= g + V.WALL_UP and 0 <= z <= 15):
            continue
        if x == 3 and not ((b.name in keep3 and y >= g - 1) or (x, y, z) in treads):
            continue
        sw.blocks[(x, y, z)] = b
    X3, X2 = 4.0, 3.0                       # +x faces of the x 3 and x 2 blocks
    zb = V.U_BANK_Z
    labs = [
        L('Input barrel g+2 (raw items)', (X3, g + 2.5, zb[0] + .5), 'right'),
        L('Hopper DOWN g+1 into the furnace top', (X3, g + 1.5, zb[0] + .5), 'right'),
        L(f'{f.capitalize()} at g, front +x (toward you); fuel hopper + barrel behind it',
          (X3, g + .5, zb[1] + .5), 'right'),
        L('Output hoppers g-1 (top row of the floor slab), pointing +z', (X3, g - .5, zb[2] + .5),
          'right'),
        L('Ceiling slab g-2, g-1 = the workshop floor', (X2, g - 1.5, 6.5), 'right'),
        L('Frame band g-4: item frames of the g-6 / g-5 chests', (2.0, gl + 2.5, 4.0), 'right'),
        L(f'Bay {n}.1 run (left wall): double chests 3 high, g-7 / g-6 / g-5',
          (2.0, gl + .5, left['cols'][0][0][1] + 1.0), 'right'),
        L('Spacer pillar between columns (full block)', (2.0, gl + .5,
                                                          left['spacers'][0][1] + .5), 'right'),
        L('Corner pillar', (2.0, gl + 1.5, 2.5), 'right'),
        L('Sunken strip: floor g-8, walk g-7 (golem reaches the bottom 2 chests)',
          (X2, gl - 1.5, 6.5), 'right'),
        L('Slab stepped down to g-9, g-8 under the strip and the chests', (X2, gl - 2.5, 5.5),
          'right'),
        L('Perimeter wall z 0, down to g-9', (X2, gl + 1.5, .5), 'right'),
        L('Hand-over hopper g-1, pointing -x into the column top', (X3, g - .5, 13.5), 'left'),
        L(f'Deposit barrel {n}.1 (frame on the lid)', (X2, g + .5, 13.5), 'left'),
        L('Copper line: down at z 13, along the ceiling slab g-2 to z 10, then x 1, x 0',
          (X2, g - 1.5, 11.5), 'left'),
        L('Down the ring (x 0, z 10) behind the column, into the chest\'s back',
          (2.0, gl + 2.5, 10.5), 'left'),
        L('The one copper chest, g-7: the foot of the back column (x 1, z 9..10)',
          (2.0, gl - .5, 9.5), 'left'),
        L('Stair down into the strip (2, 11)', (X2, gl - .5, 11.5), 'left'),
        L('Vestibule stair: treads x 2..6 along z 14, g-6 .. g-2', (X3, gl + 1.5, 14.5),
          'left'),
        L('Main floor slab g-8, g-7 (door landing)', (X2, gl - .5, 12.5), 'left'),
    ]
    render(sw, ortho('right'), f'{OUT}_{key}_U_section.png', ruler=True, grid=True,
           labels=labs, style=STYLE, scale=SECTION_SCALE, ruler_vfmt=rel,
           ruler_vtitle='height (g = workshop floor)',
           title=f'{name_of(info)}: section along the left wall (x 1..3), seen from +x',
           note='x 3: the furnace bank and its hopper line only; x 2: fuel row, slab, strip, '
                'the copper line along the ceiling; x 1: the 3-high chest run and the one copper '
                'chest at its back column\'s foot (fed from behind, down the ring at x 0).')


def plan_shop(w, info):
    key, g = info['key'], info['g']
    v, r = info['variant'], info['room']
    R = info['vault']
    n = info['isle']
    f = v['furnace'].replace('_', ' ')
    cl = {c['bay']: c for c in R['cells']}
    bay_name = {b['n']: b['name'] for b in ISLE[n]['bays']}
    c = lambda x, z, y=g: (x + .5, y, z + .5)                   # noqa: E731
    hx, hy, hz = info['chain']['handover']
    labs = [
        L(f'{f.capitalize()} bank (4), fronts +x -> the copper chest', c(V.U_BANK_X, 10, g + 1), 'right'),
        L('Fuel row: side hoppers into the backs, fuel barrels on them',
          c(V.U_FUEL_X, 11, g + 1), 'right'),
        L('Under the floor (g-1): output line +z, hand-over -x into the copper line',
          c(hx, hz, g), 'right'),
        L(f'Deposit barrel {n}.1: the one drop-off, over the copper line', c(*cl[1]['deposit'][::2], g + 1),
          'right'),
        L('Stair down to the vestibule and the iron door (railed)', (4.5, g - 2, 14.5), 'right'),
        L('Landing (top of the stair)', (7.5, g - 1, 14.5), 'right'),
        L('Front door (x 7-8)', (7.5, g, V.U_BZ[0] + .5), 'right'),
        L('No plain or copper chests up here: barrels only', c(9, 5), 'left'),
    ]
    if key == 'portal':
        px, _, pz = info['chain']['portal_drop']
        labs += [L('Nether portal: 4 x 5 obsidian, bottom row in the floor slab', r['portal'],
                   'left'),
                 L('Portal drop-off barrel -> the bank line -> the copper chest', c(px, pz, g + 1), 'right'),
                 L('Polished blackstone thresholds', r['threshold'], 'left'),
                 L('Smithing table (netherite)', r['smith'], 'left'),
                 L('Crafting table', r['craft'], 'left'),
                 L('Barrels', r['barrels'], 'left'),
                 L('Armour stand', r['stand'], 'left'),
                 L('Blackstone bench', r['bench'], 'left')]
    elif key == 'stone':
        labs += [L('Stonecutter', r['cutter'], 'left'), L('Crafting table', r['craft'], 'left'),
                 L('Stonecutter ', r['cutter2'], 'left'),
                 L('Stock barrels', r['stock_r'], 'left'),
                 L('Cutting bench (stone-brick slabs)', r['bench'], 'left'),
                 L('Stock barrels (manual)', r['stock'], 'left')]
    else:
        labs += [L('Anvil', r['anvil'], 'left'), L('Smithing table', r['smith'], 'left'),
                 L('Grindstone', r['grind'], 'left'), L('Crafting table', r['craft'], 'left'),
                 L('Quench cauldron', r['quench'], 'left'), L('Armour stand', r['stand'], 'left'),
                 L('Smoke hood at g+3 over the bank (above this cut), chimney above',
                   (r['hood'][0], g + 1, r['hood'][2]), 'right')]
    render(w, ortho('top'), f'{OUT}_{key}_U_plan_shop.png',
           clip={'x': (V.U_VAULT[0] - 1, V.U_VAULT[1] + 1),
                 'z': (V.U_VAULT[0] - 1, V.U_VAULT[1] + 1), 'y': (g - V.STOREY, g + 1)},
           ruler=True, grid=True, labels=labs, style=STYLE, scale=PLAN_SCALE,
           title=f'{name_of(info)}: workshop level g = the drop room (cut at g+1, front at the '
                 'bottom)',
           note=f'{v["u_bank"]}.\nOne copper chest per vault: the bank and deposit barrel {n}.1 '
                'feed one hopper line (g-1, then along the ceiling slab g-2 and down the ring) into '
                'the copper chest at the foot of bay 1\'s back column in the cellar.')


def low(F, a, y, b):
    """Plan point in room cell (a, b), low in z (clear of the box text)."""
    if F.kind == 'U':
        return F.pt(a + .5, y, b + LEAD_Z)
    return F.pt(a + 1 - LEAD_Z, y, b + .5)


def room_labels(info, y, side_a, side_b):
    """Labels for the room's fittings in a plan."""
    R = info['vault']
    F = R['F']
    out = []
    for k, side in (('A', side_a), ('B', side_b)):
        x, _, z = R['copper'][k]
        what = 'furnace bank + drop-off A, bays 1 + 2' if k == 'A' else 'drop-off B, bays 3 + 4'
        out.append(L(f'Copper input chest {k} in the room wall ({what})', (x + .5, y, z + LEAD_Z),
                     side))
    x, _, z = R['door']
    out.append(L('Iron door into the golem room', (x + .5, y, z + LEAD_Z), side_a))
    x, yy, z = R['b_out']
    out.append(L(f'Stone button outside ({rel(yy)})', (x + .5, y, z + LEAD_Z), side_a))
    x, yy, z = R['b_in']
    out.append(L(f'Stone button inside ({rel(yy)}), same wall block', (x + .5, y, z + LEAD_Z),
                 side_a))
    for i, (x, _, z) in enumerate(R['golems']):
        out.append(L(f'Copper golem {i + 1} of {len(R["golems"])}', (x + .5, y, z + LEAD_Z),
                     side_b if i else side_a))
    open_pairs = [p for p in R['pairs'] if p['slot'] is None]
    if open_pairs:
        p = open_pairs[len(open_pairs) // 2]
        a, b = p['cells'][0]
        out.append(L(f'{len(open_pairs)} spare outer positions: Open (future)',
                     low(F, a, y, b), side_b))
    if R['singles']:
        (a, b), _ = R['singles'][0]
        out.append(L('Barrel stack (single block left in the ring)', low(F, a, y, b),
                     side_b))
    if R['island']:
        a0, a1, b0, b1 = R['island']
        out.append(L(f'OPTIONAL inner ring (dashed): {R["inner"]} double chests back to back, '
                     f'{V.RING_AISLE}-wide aisle all round', F.pt(a1 + .9, y, b1 + .5), side_b))
    return out


def u_table(info):
    """Bay table for the U cellar: per bay its wall, copper chest, golem,
    what feeds it, and its chests column by column (top chest first)."""
    R = info['vault']
    n = info['isle']
    I = ISLE[n]
    v = info['variant']
    col = _hex(I['color'])
    f_h, f_b, f_s = font(30), font(24), font(22, bold=False)
    width, lh = 1320, 28
    wall = {1: 'left wall', 2: 'front wall', 3: 'right wall', 4: 'back wall'}
    rows = []
    outer = R['slots'] - R['inner']
    rows.append(('b', f'{outer} double chests round the walls (11 columns x 3) + {R["inner"]} '
                      f'in the optional inner spine = {R["slots"]}.'))
    for t in textwrap.wrap('1 copper chest H1 (the foot of bay 1\'s back column, fed from behind), '
                           f'{len(R["copper_column"]["golems"])} golems G1, G2 (a busy vault: 2 golems, one '
                           'copper chest), 1 iron door, 1 deposit barrel.', 100):
        rows.append(('b', t))
    spots = bay_spots(None, info)
    for t in textwrap.wrap(f'The golems prefer the {len(spots)} double chests they walk to first, in the two '
                           'rows a vault starts with (the third row is a later expansion):', 100):
        rows.append(('b', t))
    for t in textwrap.wrap(', '.join(f'{i} {s_["short"]}' for i, _, s_ in spots) +
                           '. After 10 misses a golem wanders and tries the rest: sorted slowly, or by hand.', 100):
        rows.append(('b', t))
    for t in textwrap.wrap(f'Bank: {v["u_bank"]}.', 100):
        rows.append(('b', t))
    for cl in R['cells']:
        b = cl['bay']
        rows.append(('gap', ''))
        rows.append(('h', f'Bay {n}.{b}  {cl["title"]}: {wall[b]}'
                          + (', H1 + golems G1, G2' if b == 1 else '') + f', {cl["targets"]} double chests'))
        feed = v['u_deposits'][b]
        for t in textwrap.wrap(f'Holds: {feed}', 96):
            rows.append(('f', t))
        for c_ in cl['columns']:
            for y in sorted(c_['chests'], reverse=True):
                s_ = c_['chests'][y]
                who = 'golem' if s_.get('sort') == 'golem' else 'copper' if s_['short'] == 'Copper chest' \
                    else 'later'
                rows.append(('s', (s_['code'], f'{s_["title"]}  [{who}]', rel(y), s_['kind'])))
    if R['inner']:
        rows.append(('gap', ''))
        rows.append(('h', f'Inner spine: {R["inner"]} double chests, 2 high'))
        for s_ in [q for q in R['slot_list'] if q.get('ring') == 'inner']:
            who = 'golem' if s_.get('sort') == 'golem' else 'later'
            rows.append(('s', (s_['code'], f'{s_["title"]}  [{who}]', rel(s_['level']), 'sheet')))
    height = 70 + sum(lh + (8 if k == 'h' else 0) if k != 'gap' else 10 for k, _ in rows) + 20
    im = Image.new('RGB', (width, height), BG)
    d = ImageDraw.Draw(im)
    y = 10
    d.rounded_rectangle([0, y, width - 10, y + 46], 6, fill=col)
    d.text((10, y + 6), f"Store house {n}  {I['name']}: one golem room",
           font=f_h, fill=(255, 255, 255))
    y += 58
    for k, t in rows:
        if k == 'gap':
            y += 10
            continue
        if k == 'b':
            d.text((4, y), t, font=f_s, fill=INK)
        elif k == 'h':
            y += 8
            d.text((4, y), t, font=f_b, fill=(60, 60, 68))
        elif k == 'f':
            d.text((24, y), t, font=f_s, fill=(90, 80, 60))
        else:
            code, title, lvl, kind = t
            ink = (40, 40, 46) if kind == 'sheet' else (120, 118, 112)
            d.text((36, y), code, font=f_s, fill=col if n != 2 else INK)
            d.text((130, y), lvl, font=f_s, fill=(110, 108, 104))
            d.text((200, y), title, font=f_s, fill=ink)
        y += lh
    return im


def with_table_im(path, tb):
    im = Image.open(path).convert('RGB')
    out = Image.new('RGB', (im.width + tb.width + 30, max(im.height, tb.height + 40)), BG)
    out.paste(im, (0, 0))
    out.paste(tb, (im.width + 10, 40))
    out.save(path)


def plan_vault(w, info, suffix=''):
    """Cellar plan at g-6 with the golem_oneroom overlay (column boxes with
    codes top chest first, bay bars, the copper chest H and golem G, sunken strip, step tags)
    and the bay table."""
    key, g = info['key'], info['g']
    gl = g - V.STOREY
    R = info['vault']
    n = info['isle']
    u1 = R['u1']
    c1 = R['cells'][0]
    treads = set(R['stair'])
    pw = World()
    pw.blocks = {p: b for p, b in w.blocks.items() if gl - 3 <= p[1] <= gl or p in treads}
    Rv = lambda pref: GO.free_v(R, 14, pref)                    # noqa: E731
    Lv = lambda pref: GO.free_v(R, 1, pref)                     # noqa: E731
    top = lambda p, dx=.5: (p[0] + dx, p[1] + 1, p[2] + .5)      # noqa: E731
    right = next(r for r in u1['runs'] if r['bay'] == 3)
    labs = [
        L('Vestibule stair from the workshop (tags = step tops)',
          (R['stair'][1][0] + .5, R['stair'][1][1] + 1, R['stair'][1][2] + .88), 'right'),
        L('Iron door + buttons: the only way in', top(R['door']['door']), 'right'),
        L('H1: the one copper chest, fed from behind (hoppers down the ring, x 0)',
          top(c1['cu'], .6), 'right'),
        L(f'Bay {n}.1 = left wall (H1 and golems G1, G2 at its back column)', (.5, gl + 1, Lv(5.6)), 'right'),
        L('Corner L-pillar: no chest in or round a corner', (1.5, gl + 1, 1.5), 'right'),
        L(f'Bay {n}.2 = front wall', (3.2, gl + 1, Lv(3.2)), 'right'),
        L('Stair down into the strip at each end', (2.85, gl, 11.5), 'right'),
        L(f'Bay {n}.4 = back wall', (10.5, gl + 1, Rv(12.6)), 'left'),
        L(f'Bay {n}.3 = right wall', (13.9, gl + 1, Rv(6.6)), 'left'),
        L('Spacer pillar between columns (full block)',
          (right['spacers'][1][0] + .5, gl + 1, right['spacers'][1][1] + .5), 'left'),
        L('Sunken strip, 1 row down (walk g-7), in front of every run',
          (13.5, gl - 1, Rv(2.4)), 'left'),
        L('Perimeter wall, rows 0 and 15, down to g-9: no openings', (15.5, gl + 1, Rv(8.2)),
          'left'),
    ]
    if R['inner']:
        labs.append(L(f'Inner spine (if needed): {R["inner"]} double chests, 2 high',
                      (GH_SPINE_U0 + .05, gl + 1, Lv(8.5)), 'right'))
    p = f'{OUT}_{key}_U_plan_vault{suffix}.png'
    outer = R['slots'] - R['inner']
    render(pw, ortho('top'), p, clip={'x': (V.U_VAULT[0] - 1, V.U_VAULT[1] + 1),
                                      'z': (V.U_VAULT[0] - 1, V.U_VAULT[1] + 1)},
           labels=labs, style=STYLE, scale=PLAN_SCALE,
           overlay=_overlay(GO.plan_overlay(dict(R, cells=R['cells'][:1]), R['inner'] > 0),
                            bay_overlay(w, info, gl + 1)),
           title=f'{name_of(info)}: cellar level g-6, one golem room, 3 high with spacers '
                 '(front at the bottom)',
           note=f'The castle\'s golem cellar model (GOLEM_VARIANTS.md, "Model one room") for '
                f'store house {n}: {outer} double chests round the walls'
                + (f' + {R["inner"]} in the inner spine' if R['inner'] else
                   ' (inner spine left out)') + '.\nEach box is one column of double chests, '
                'codes top chest first (g-5, g-6, g-7); coloured bar = bay; blue = sunken strip; '
                'H1 = the one copper chest (fed from behind), G1, G2 = its 2 golems (a busy vault); gold discs 1..10 = the '
                'golem bay, nearest first, in the two starting rows (g-6, g-7; g-5 is a later expansion).')
    with_table_im(p, u_table(info))


def plan_s(w, info):
    key, g = info['key'], info['g']
    v, r = info['variant'], info['room']
    R = info['vault']
    f = v['furnace'].replace('_', ' ')
    labs = room_labels(info, g + 1, 'left', 'left')
    labs += [
        L(f'{f.capitalize()} bank (4) at g+1 -> copper chest A', (V.S_BANK_X + .5, g + 2, 9.5),
          'right'),
        L('Drop-off barrel A -> copper chest A', (V.S_BANK_X + .5, g + 2, 12.5), 'right'),
        L('Drop-off barrel B -> copper chest B', (V.S_BANK_X + .5, g + 2, 6.5), 'right'),
        L('Fuel barrel (g+3) -> fuel line in the room wall', (V.S_BANK_X + .5, g + 2, 7.5),
          'right'),
        L('Front door (x 7-8)', (8.0, g + 1, V.S_BZ[0] + .5), 'right'),
    ]
    if key == 'portal':
        labs += [L('Nether portal, bottom row in the floor slab', r['portal'], 'right'),
                 L('Smithing / crafting / barrels', r['smith'], 'right'),
                 L('Tall gable window', r['gable'], 'right')]
    elif key == 'stone':
        labs += [L('Stonecutters + crafting table', r['craft'], 'right'),
                 L('Cutting bench', r['bench'], 'right'),
                 L('Stone-yard lean-to outside', r['leanto'], 'right')]
    else:
        labs += [L('Anvil, smithing table, grindstone, crafting table', r['smith'], 'right'),
                 L('Quench cauldron', r['quench'], 'right'),
                 L('Smoke hood + chimney over the bank', r['hood'], 'right')]
    p = f'{OUT}_{key}_S_plan.png'
    A, B = R['size']
    render(w, ortho('top'), p,
           clip={'x': (V.S_BX[0] - 1, V.S_BX[1] + 1), 'z': (V.S_BZ[0] - 2, V.S_BZ[1] + 1),
                 'y': (g - 1, g + 1)},
           ruler=True, grid=True, labels=labs, style=STYLE, scale=PLAN_SCALE,
           overlay=_overlay(room_overlay(info, g + 1)),
           title=f'{name_of(info)}: plan at g, golem room {B} x {A} (cut at g+1, front at the '
                 'bottom)',
           note=f'Replaces store house {info["isle"]} of the storage quarter: one golem room '
                f'behind an iron door. {counts(R)}.\n'
                f'{v["bank"]}.\nDrop-off A: {v["drop_a"]}. Drop-off B: {v["drop_b"]}.')
    with_table(p, info)


# ================================================================ compare sheet
def compare(builds):
    """Columns: the three workshops. Rows: U exterior, U cutaway, S exterior,
    S cutaway (unlabelled)."""
    rows = []
    for kind in ('U', 'S'):
        for view in ('ext', 'cut'):
            row = []
            for key in ORDER:
                w, info = builds[(key, kind)]
                tmp = f'{OUT}_tmp_{key}_{kind}_{view}.png'
                if view == 'ext':
                    render(w, iso('front-left'), tmp, style=STYLE, scale=EXT_SCALE,
                           clip={'x': (0, V.PLOT + V.TER_SIDE)} if kind == 'U' else None)
                else:
                    wc, cam = cut_setup(w, info)
                    render(wc, cam, tmp, style=STYLE, scale=CUT_SCALE)
                im = Image.open(tmp).convert('RGB')
                os.remove(tmp)
                f = PANEL_W / im.width
                v = info['variant']
                cap = f'{kind}  {v["title"]} + {v["vault"]}' if view == 'ext' else \
                    (f'{kind}  cutaway: bank > copper line > copper chest, iron door, 3-high runs'
                     if kind == 'U' else f'{kind}  cutaway: hopper chain, iron door, golem room')
                row.append((im.resize((PANEL_W, int(im.height * f)), Image.LANCZOS), cap))
            rows.append(row)
    gap, cap_h, head = 30, 46, 140
    Wd = 3 * PANEL_W + 4 * gap
    H = head + sum(cap_h + max(im.height for im, _ in r) + gap for r in rows) + gap
    out = Image.new('RGB', (Wd, H), BG)
    d = ImageDraw.Draw(out)
    d.text((gap, gap), 'Workshop + golem room: U (the castle golem cellar, one room, chests 3 high '
           'with spacers, one plot) vs S (same level, two plots)', font=font(40), fill=INK)
    d.text((gap, gap + 52), 'Rows: U exterior, U cutaway, S exterior, S cutaway. Columns: portal '
           'room / store house 7, stonemason / house 2, blacksmith / house 1.',
           font=font(26, False), fill=(70, 70, 78))
    y = head
    for r in rows:
        x = gap
        for im, cap in r:
            d.text((x + 6, y), cap, font=font(26), fill=INK)
            out.paste(im, (x, y + cap_h))
            x += PANEL_W + gap
        y += cap_h + max(im.height for im, _ in r) + gap
    p = f'{OUT}_compare.png'
    out.save(p)
    print(f'wrote {p}  {Wd}x{H}')


def main():
    only = os.environ.get('WV_ONLY')        # e.g. WV_ONLY=ore_U for a quick single render
    lines, bad, builds = [], [], {}
    for key in ORDER:
        for kind in ('U', 'S'):
            w, info = V.build(key, kind, G)
            ln, b = V.check(w, info)
            lines += [f'{name_of(info)} ({info["palette"]["key"]}):'] + ln
            bad += [f'{key} {kind}: {x}' for x in b]
            builds[(key, kind)] = (w, info)
            if only and only != f'{key}_{kind}':
                continue
            ext(w, info)
            cut(w, info)
            section(w, info)
            if kind == 'U':
                plan_shop(w, info)
                plan_vault(w, info)
            else:
                plan_s(w, info)
            if (key, kind) == OUTER_ONLY:
                w2, info2 = V.build(key, kind, G, inner=False)
                ln2, b2 = V.check(w2, info2)
                lines += ['  inner spine left out:'] + [x for x in ln2 if 'golem room' in x]
                bad += [f'{key} {kind} outer only: {x}' for x in b2]
                plan_vault(w2, info2, suffix='_outer_only')
    if not only:
        compare(builds)
    lines.append('RESULT: ' + ('PASS' if not bad else f'FAIL {bad}'))
    print('\n'.join(lines))
    if bad:
        raise SystemExit('workshop-vault checks failed')


if __name__ == '__main__':
    main()
