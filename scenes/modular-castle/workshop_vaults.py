"""Workshop + golem vault: 3 workshops x 2 layouts (U underground, S same level).

    python -m blockrender scenes/modular-castle/workshop_vaults.py

Builder: workshop_vault_kit.py. Notes and dimensions: WORKSHOP_VAULTS.md.
Each vault is ONE large golem room behind an iron door (outer ring of double
chests along every wall, optional inner ring in the middle).

Writes out/workshop_vault_<variant>_<U|S>_<view>.png for variant in portal,
stone, ore:
    ext         exterior, front-left
    cut         cutaway through the furnace > hopper > copper chest chain,
                the iron door and into the golem room
    section     flat section through the hopper chain, with a ruler
    U only:
    plan_shop   plan of the workshop level (g)
    plan_vault  plan of the vault level (g-6) with every slot code + slot table
    S only:
    plan        plan of the one level with every slot code + slot table
plus out/workshop_vault_ore_U_plan_vault_outer_only.png (the same room with
the optional inner ring left out) and out/workshop_vault_compare.png (U vs S
for all three). Prints the hopper-chain, room and golem-isolation checks.
"""
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import workshop_vault_kit as V            # noqa: E402
from storage_vault import fit_text, _hex  # noqa: E402
from vault_plan import ISLES              # noqa: E402
from blockrender import render, iso, ortho, L, Style   # noqa: E402
from blockrender.render import BG, INK, font           # noqa: E402

G = 10                      # scene placement only: workshop walking level
OUT = 'out/workshop_vault'
STYLE = Style(label_size=22)
EXT_SCALE = 32              # px per block, exteriors
CUT_SCALE = 60              # px per block, cutaways
CUT_PITCH = 40              # cutaway camera pitch (degrees): steep enough to see into the room
CUT_YAW_U = 32              # U cutaway: turned toward the inside face of the room wall
CUT_YAW_S = 62              # S cutaway: turned toward the inside face of the room wall
SECTION_SCALE = 64          # px per block, flat sections
PLAN_SCALE = 76             # px per block, plans (slot boxes sit on the chests)
PANEL_W = 1000              # compare sheet: panel width (px)
ORDER = ('portal', 'stone', 'ore')
ISLE = {I['n']: I for I in ISLES}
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
            L('Terrain cut away at x 0 to show the buried vault', (0, gl - 2.5, -2.5), 'left'),
            L('Vault perimeter wall (x 0 shown), 1 thick, all 4 sides, no openings',
              (0, gl + 2.0, 5.0), 'left'),
            L('Vault floor slab g-8, g-7 (whole 16 x 16)', (0, gl - 1.0, 5.0), 'left'),
            L('Ground slab g-2, g-1 = vault ceiling; cobblestone apron on top',
              (0, g - 1.5, 5.0), 'left'),
            L('Cut pad: terrace level at g over the whole cell', (3.5, g, -2.5), 'left'),
            L(f'Corner quoins (accent A: {a_name})', (x0, g + 2.5, z0), 'left'),
            L('Workshop door x 7-8 (the only way in: stair inside)', (8.0, g + 1.0, z0),
              'right'),
            L(f'Window under an accent-B lintel ({b_name})', (V.U_SHOP_WIN_X[0] + .5, g + 2.0, z0),
              'left'),
            L('Retaining wall of the cut pad, hillside 2 higher', (0.5, g + 1.0, V.PLOT + 3),
              'left'),
        ]
    else:
        x0, z0 = V.S_BX[0], V.S_BZ[0]
        labs += [
            L('Workshop door x 7-8 (the left plot\'s door slot)', (8.0, g + 1.0, z0),
              'left'),
            L(f'Corner quoins (accent A: {a_name})', (x0, g + 2.5, z0), 'left'),
            L('One golem room (right plot, x 20..29), behind the room wall', (25.5, g + 2.5, z0),
              'right'),
            L('Terrace (walk g), cobblestone apron', (3.5, g, 0.5), 'left'),
            L('Bank up to the next terrace behind', (-2.5, V.s_ground(g, -3, 19), 19.5), 'left'),
            L(f'Window under an accent-B lintel ({b_name})', (V.S_SHOP_WIN_X[0] + .5, g + 2.0, z0),
              'left'),
        ]
    labs.append(L('Steep slate gable (deepslate tiles), ridge along x',
                  (8.5 if kind == 'U' else 24.5, info['ridge'] - 4, 6.5), 'right'))
    if key == 'portal':
        labs += [L('Tall gable window, polished blackstone surround', r['gable'], 'left'),
                 L('Crying obsidian keystones', r['keystone'], 'left'),
                 L('Blackstone quoins on the workshop storey',
                   (V.U_BX[1] + 1 if kind == 'U' else V.S_BX[1] + 1, g + 1.5,
                    V.U_BZ[0] if kind == 'U' else V.S_BZ[0]), 'right')]
    elif key == 'stone':
        labs += [L('Stone-yard lean-to on the apron (slab roof on wall posts)', r['leanto'],
                   'right'),
                 L('Yard stonecutter', r['yard_cutter'], 'right'),
                 L('Block piles: cobble, stone, deepslate, andesite', r['piles'], 'right')]
    else:
        labs += [L('Chimney stack (cobblestone) over the smoke hood', r['chimney'], 'right')]
    render(w, iso('front-left'), f'{OUT}_{key}_{kind}_ext.png', labels=labs, style=STYLE,
           scale=EXT_SCALE, clip=clip,
           title=f'{name_of(info)}: exterior ({p["key"]} colourway)')


DV = {'+x': (1, 0, 0), '-x': (-1, 0, 0), '+z': (0, 0, 1), '-z': (0, 0, -1)}


def tidy(wc):
    """Drop item frames and hanging lanterns whose support was cut away."""
    for (x, y, z), b in list(wc.items()):
        if b.name == 'item_frame':
            d = DV[b.get('facing')]
            if wc.get(x + d[0], y, z + d[2]) is None:
                wc.remove(x, y, z)
        elif b.name == 'lantern' and b.get('hanging') and wc.get(x, y + 1, z) is None:
            wc.remove(x, y, z)
    return wc


def cut_setup(w, info):
    """World, camera for the cutaway into the golem room.
    U: cut at x 5 (through chute A) and z 13; the ground slab and the
    workshop over the room (z 6..13) are taken off; seen from the back-left,
    so the inside of the room wall (door, copper chest B, buttons) shows.
    S: cut at z 11 (through the bank's last furnace and copper chest A) and
    at x 28; the room's ceiling is off; seen from the back-right."""
    g = info['g']
    if info['kind'] == 'U':
        gl = g - V.STOREY
        wc = w.clipped(x=(V.U_COPPER_X['A'], V.U_VAULT[1]), z=(0, V.U_ROOM_Z[1] - 1),
                       y=(gl - 2, g + V.WALL_UP))
        for (x, y, z) in [p for p, _ in wc.items()]:
            if z > V.U_ROOM_Z[0] and y >= gl + V.CLEAR:
                wc.remove(x, y, z)
        return tidy(wc), iso('back-left', yaw=CUT_YAW_U, pitch=CUT_PITCH)
    wc = w.clipped(x=(12, V.S_ROOM_X[1] - 1), z=(V.S_BZ[0], V.S_COPPER_Z['A']),
                   y=(g - 2, g + V.WALL_UP))
    return tidy(wc), iso('back-right', yaw=CUT_YAW_S, pitch=CUT_PITCH)


def cut(w, info):
    key, kind, g = info['key'], info['kind'], info['g']
    v = info['variant']
    R = info['vault']
    f = v['furnace'].replace('_', ' ')
    cA, cB = R['copper']['A'], R['copper']['B']
    GA, GB = R['golems'][0], R['golems'][-1]
    fr = next(p['frame_at'] for p in R['pairs'] if 'frame_at' in p and
              (kind == 'U' and p['frame_at'][0] > 8 or kind == 'S' and p['frame_at'][2] <= 11))
    labs = []
    if kind == 'U':
        gl = g - V.STOREY
        x5 = V.U_COPPER_X['A']
        R_, L_ = 'right', 'left'
        labs += [
            L('Input barrel (raw items) on a hopper DOWN', (x5, g + 2.5, 4.5), R_),
            L(f'{f.capitalize()} (x 5, last of the bank of 4), lit', (x5, g + .5, 4.5), R_),
            L('Fuel hopper into its back, fuel barrel on it', (x5, g + 1.5, 5.5), R_),
            L('Hopper line in the ground slab (g-1), x 2..4 -> x 5 DOWN', (x5, g - .5, 4.5), R_),
            L('Chute A: hoppers DOWN through the slab and the room wall', (x5, gl + 2.5, 4.5),
              R_),
            L('Copper chest A (in the room wall; filled from the vestibule)',
              (x5, gl + .5, 4.5), R_),
            L('Drop-off barrel A (hopper -x into the line)', (6.5, g + .5, 5.0), L_),
            L('Drop-off barrel B over chute B', (8.5, g + .5, 5.0), L_),
            L('Chute B in the room wall', (cB[0] + .5, gl + 2.5, 5.0), L_),
            L('Copper chest B: the golems empty it from inside', (cB[0] + .5, gl + .5, 5.0), L_),
            L('Iron door (inside face)', (V.U_DOOR_X + .5, gl + 1.0, 5.0), R_),
            L('Button inside (the outside one is on the same block)',
              (R['b_in'][0] + .5, gl + 1.5, 5.2), R_),
            L(f'Copper golems ({V.GOLEMS} drawn)', (GA[0] + .5, gl + 1.2, GA[2] + .5), R_),
            L(f'Optional inner ring: {R["inner"]} double chests back to back',
              (7.0, gl + 3.0, 10.0), R_),
            L('Outer ring: double chests, 2 barrels on each, frame band g-4',
              (14.0, gl + .5, 8.0), L_),
            L('Item frame (slot item) on the band', (fr[0] + .5, fr[1] + .5, fr[2] + .5), L_),
            L('Perimeter wall x 15', (15.5, gl - .5, 12.0), L_),
        ]
        title = 'cutaway through the hopper chain (x 5), the room wall and the golem room'
        note = ('Cut at x 5 (through furnace > chute A > copper chest A) and at z 13 (the back '
                'ring is cut away); the ground slab and the workshop over the room are taken off. '
                'Seen from the back-left. Vestibule and stair are behind the room wall.')
    else:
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
              'left'),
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
        gl = g - V.STOREY
        z = V.U_ROOMWALL_Z
        xa, xb = V.U_COPPER_X['A'] + .5, V.U_COPPER_X['B'] + .5
        labs = [
            L('Input barrel g+2', (3.5, g + 2.5, z), 'left'),
            L('Hopper DOWN g+1 (input)', (3.5, g + 1.5, z), 'left'),
            L(f'{f.capitalize()} at g', (2.5, g + .5, z), 'left'),
            L('Hopper line g-1, pointing +x', (3.5, g - .5, z), 'left'),
            L('Chute A: hoppers DOWN, g-2 .. g-5 (in the slab and the room wall)',
              (xa, gl + 2.5, z), 'left'),
            L('Copper chest A at g-6', (xa, gl + .5, z), 'left'),
            L('Button block: a stone button on each face (g-5)', (R['b_in'][0] + .5, gl + 1.5, z),
              'left'),
            L('Drop-off barrel A, hopper -x into the line', (6.5, g + .8, z), 'right'),
            L('Drop-off barrel B, hopper DOWN', (xb, g + .6, z), 'right'),
            L('Stair rail (spruce fence)', (9.5, g + .3, z), 'right'),
            L('Chute B: 5 hoppers DOWN', (xb, gl + 3.5, z), 'right'),
            L('Copper chest B at g-6', (xb, gl + .5, z), 'right'),
            L('Iron door into the golem room (g-6, g-5)', (V.U_DOOR_X + .5, gl + 1.0, z), 'right'),
            L('Perimeter wall x 0', (0.5, gl + 2.5, z), 'left'),
            L('Perimeter wall x 15', (15.5, gl + 2.5, z), 'right'),
            L('Floor slab g-8, g-7', (14.5, gl - 1.5, z), 'right'),
            L('Room wall z 4, x 1..14', (12.5, gl + 3.3, z), 'right'),
        ]
        cam, clip = ortho('front'), {'z': (z, z), 'x': V.U_VAULT,
                                     'y': (gl - 2, g + V.WALL_UP + 1)}
        title = 'section through the room wall (z 4), seen from the front'
    else:
        z = V.S_COPPER_Z['A']
        x, xw = V.S_BANK_X + .5, V.S_ROOMWALL_X + .5
        labs = [
            L('Input barrel g+3', (x, g + 3.5, z), 'left'),
            L('Hopper DOWN g+2 (input, into the top)', (x, g + 2.5, z), 'left'),
            L(f'{f.capitalize()} g+1 (front to the workshop)', (x, g + 1.5, z), 'left'),
            L('Output hopper g: pulls from the furnace, points +x through the wall',
              (x, g + .5, z), 'left'),
            L('Copper chest A at g, in the room wall: the golems empty it', (xw, g + .75, z),
              'right'),
            L('Fuel side hopper g+1 (in the wall), points -x into the furnace back',
              (xw, g + 1.75, z), 'right'),
            L('Fuel line g+2 (in the wall), fed from the fuel barrel at z 7', (xw, g + 2.75, z),
              'right'),
            L('Far wall of the outer ring: double chest, 2 barrels on it, frame band g+2',
              (29.5, g + 1.5, z), 'right'),
            L('Room ceiling slab g+4, g+5', (25.5, g + 4.5, z), 'right'),
        ]
        cam, clip = ortho('front'), {'z': (z, z), 'x': (V.S_BANK_X - 4, V.S_BX[1]),
                                     'y': (g - 2, g + 6)}
        title = f'section through the furnace at z {z}, seen from the front'
    render(w, cam, f'{OUT}_{key}_{kind}_section.png', clip=clip, ruler=True, grid=True,
           labels=labs, style=STYLE, scale=SECTION_SCALE, ruler_vfmt=rel,
           ruler_vtitle='height (g = workshop floor)', title=f'{name_of(info)}: {title}')


def plan_shop(w, info):
    key, g = info['key'], info['g']
    v, r = info['variant'], info['room']
    f = v['furnace'].replace('_', ' ')
    zb = V.U_BANK_Z
    c = lambda x, z, y=g: (x + .5, y, z + .5)                   # noqa: E731
    labs = [
        L(f'{f.capitalize()} bank (4) -> copper chest A below', c(3.5, zb, g + 1), 'left'),
        L('Fuel hoppers into the furnace backs, fuel barrels on them', c(3, zb + 1, g + 1),
          'left'),
        L('Drop-off barrel A -> copper chest A', (V.U_DROP_A_X + .5, g, zb + .8), 'right'),
        L('Drop-off barrel B -> copper chest B', c(V.U_DROP_B_X, zb), 'right'),
        L('Stair down to the vault (opening x 9-10, railed)', (10.0, g - 1, 3.8), 'right'),
        L('Landing (top of the stair), inside the door', (8.5, g - 1, 3.2), 'right'),
        L('Front door (x 7-8)', (7.5, g, V.U_BZ[0] + .5), 'left'),
        L('No plain or copper chests up here: barrels only', c(8, 9), 'right'),
    ]
    if key == 'portal':
        labs += [L('Nether portal: 4 x 5 obsidian, bottom row in the floor slab', r['portal'],
                   'left'),
                 L('Polished blackstone thresholds', r['threshold'], 'left'),
                 L('Smithing table (netherite)', r['smith'], 'right'),
                 L('Crafting table', r['craft'], 'right'),
                 L('Barrels', r['barrels'], 'right'),
                 L('Armour stand', r['stand'], 'left'),
                 L('Blackstone bench', r['bench'], 'right')]
    elif key == 'stone':
        labs += [L('Stonecutter', r['cutter'], 'right'), L('Crafting table', r['craft'], 'right'),
                 L('Stonecutter ', r['cutter2'], 'right'),
                 L('Stock barrels', r['stock_r'], 'right'),
                 L('Cutting bench (stone-brick slabs)', r['bench'], 'left'),
                 L('Stock barrels (manual)', r['stock'], 'left')]
    else:
        labs += [L('Anvil', r['anvil'], 'right'), L('Smithing table', r['smith'], 'right'),
                 L('Grindstone', r['grind'], 'right'), L('Crafting table', r['craft'], 'right'),
                 L('Quench cauldron', r['quench'], 'left'), L('Armour stand', r['stand'], 'left'),
                 L('Smoke hood over the bank (g+3), chimney above', r['hood'], 'left')]
    render(w, ortho('top'), f'{OUT}_{key}_U_plan_shop.png',
           clip={'x': (V.U_VAULT[0] - 1, V.U_VAULT[1] + 1),
                 'z': (V.U_VAULT[0] - 1, V.U_VAULT[1] + 1), 'y': (g - 1, g)},
           ruler=True, grid=True, labels=labs, style=STYLE, scale=PLAN_SCALE,
           title=f'{name_of(info)}: workshop level g (cut at g, front at the bottom)',
           note=f'{v["bank"]}.\nDrop-off A: {v["drop_a"]}. Drop-off B: {v["drop_b"]}.')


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


def plan_vault(w, info, suffix=''):
    key, g = info['key'], info['g']
    gl = g - V.STOREY
    R = info['vault']
    labs = room_labels(info, gl, 'left', 'right')
    labs += [
        L('Stair foot (x 13, step on from x 14), climbing -x to the workshop',
          (13.5, gl, 3.5), 'right'),
        L('Vestibule z 1..3: fill the copper chests from here', (2.5, gl, 2.0), 'left'),
        L('Perimeter wall, rows 0 and 15: no openings', (0.5, gl, 10.5), 'left'),
    ]
    p = f'{OUT}_{key}_U_plan_vault{suffix}.png'
    A, B = R['size']
    ring = 'outer ring only (the inner ring left out)' if not R['island'] else counts(R)
    render(w, ortho('top'), p,
           clip={'x': (V.U_VAULT[0] - 1, V.U_VAULT[1] + 1),
                 'z': (V.U_VAULT[0] - 1, V.U_VAULT[1] + 1), 'y': (gl - 1, gl)},
           ruler=True, grid=True, labels=labs, style=STYLE, scale=PLAN_SCALE,
           overlay=room_overlay(info, gl),
           title=f'{name_of(info)}: vault level g-6, one golem room {A} x {B} (front at the bottom)',
           note=f'Replaces store house {info["isle"]} of the storage quarter: same slot codes, '
                f'titles and frame items, now round one room. {ring}.\n'
                'Boxes sit on the double chests: slot code + title; grey = Open; dashed = the '
                'optional inner ring.')
    with_table(p, info)


def plan_s(w, info):
    key, g = info['key'], info['g']
    v, r = info['variant'], info['room']
    R = info['vault']
    f = v['furnace'].replace('_', ' ')
    labs = room_labels(info, g + 1, 'right', 'right')
    labs += [
        L(f'{f.capitalize()} bank (4) at g+1 -> copper chest A', (V.S_BANK_X + .5, g + 2, 9.5),
          'left'),
        L('Drop-off barrel A -> copper chest A', (V.S_BANK_X + .5, g + 2, 12.5), 'left'),
        L('Drop-off barrel B -> copper chest B', (V.S_BANK_X + .5, g + 2, 6.5), 'left'),
        L('Fuel barrel (g+3) -> fuel line in the room wall', (V.S_BANK_X + .5, g + 2, 7.5),
          'left'),
        L('Front door (x 7-8)', (8.0, g + 1, V.S_BZ[0] + .5), 'left'),
    ]
    if key == 'portal':
        labs += [L('Nether portal, bottom row in the floor slab', r['portal'], 'left'),
                 L('Smithing / crafting / barrels', r['smith'], 'left'),
                 L('Tall gable window', r['gable'], 'left')]
    elif key == 'stone':
        labs += [L('Stonecutters + crafting table', r['craft'], 'left'),
                 L('Cutting bench', r['bench'], 'left'),
                 L('Stone-yard lean-to outside', r['leanto'], 'left')]
    else:
        labs += [L('Anvil, smithing table, grindstone, crafting table', r['smith'], 'left'),
                 L('Quench cauldron', r['quench'], 'left'),
                 L('Smoke hood + chimney over the bank', r['hood'], 'left')]
    p = f'{OUT}_{key}_S_plan.png'
    A, B = R['size']
    render(w, ortho('top'), p,
           clip={'x': (V.S_BX[0] - 1, V.S_BX[1] + 1), 'z': (V.S_BZ[0] - 2, V.S_BZ[1] + 1),
                 'y': (g - 1, g + 1)},
           ruler=True, grid=True, labels=labs, style=STYLE, scale=PLAN_SCALE,
           overlay=room_overlay(info, g + 1),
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
                    f'{kind}  cutaway: hopper chain, iron door, golem room'
                row.append((im.resize((PANEL_W, int(im.height * f)), Image.LANCZOS), cap))
            rows.append(row)
    gap, cap_h, head = 30, 46, 140
    Wd = 3 * PANEL_W + 4 * gap
    H = head + sum(cap_h + max(im.height for im, _ in r) + gap for r in rows) + gap
    out = Image.new('RGB', (Wd, H), BG)
    d = ImageDraw.Draw(out)
    d.text((gap, gap), 'Workshop + one big golem room: U (sealed 16 x 16 vault underground, one '
           'plot) vs S (same level, two plots side by side)', font=font(40), fill=INK)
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
                lines += ['  outer ring only:'] + ln2[6:8]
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
