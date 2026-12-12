"""Workshop + golem vault: 3 workshops x 2 layouts (U underground, S same level).

    python -m blockrender scenes/modular-castle/workshop_vaults.py

Builder: workshop_vault_kit.py. Notes and dimensions: WORKSHOP_VAULTS.md.

Writes out/workshop_vault_<variant>_<U|S>_<view>.png for variant in portal,
stone, ore:
    ext         exterior, front-left
    cut         cutaway through the furnace > hopper > copper chest chain and
                the iron doors
    section     flat section through the hopper chain, with a ruler
    U only:
    cut_vault   the vault storey with the workshop removed (cells from above)
    plan_shop   plan of the workshop level (g)
    plan_vault  plan of the vault level (g-6) with every slot code + slot table
    S only:
    plan        plan of the one level with every slot code + slot table
and out/workshop_vault_compare.png (U vs S for all three).
Prints the hopper-chain, cell and golem-isolation checks.
"""
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import storage_quarter as SQ              # noqa: E402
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
CUT_PITCH = 28              # cutaway camera pitch (degrees)
SECTION_SCALE = 64          # px per block, flat sections
PLAN_SCALE = 70             # px per block, plans
PANEL_W = 1000              # compare sheet: panel width (px)
ORDER = ('portal', 'stone', 'ore')
ISLE = {I['n']: I for I in ISLES}


def rel(y):
    d = y - G
    return 'g' if d == 0 else f'g{d:+d}'


def name_of(info):
    v = info['variant']
    lay = 'U: underground vault' if info['kind'] == 'U' else 'S: same level'
    return f'{v["title"]} + {v["vault"]}, {lay}'


def cell_label(c, n):
    return f'cell {c["name"]} ({c["codes"]}: {", ".join(b["name"] for b in c["bays"])})'


# ================================================================ overlay: slot codes in the cells
def slot_overlay(info, y_top):
    """Draw each slot's code and short title in the aisle next to its chest
    column (as on the storage quarter's building sheets)."""
    n = info['isle']
    col = _hex(ISLE[n]['color'])
    f_code = font(19)

    def draw(d, to_px, scale):
        for c in info['cells']:
            F = c['F']
            for s in c['slots']:
                u, vs = s['u'], s['vs']
                a0 = u + 1 if s['left'] else u - 1.5
                p = [to_px(F.pt(uu, y_top + 1, vv)) for uu in (a0, a0 + 1.5)
                     for vv in (min(vs), max(vs) + 1)]
                xs, ys = [q[0] for q in p], [q[1] for q in p]
                x0p, y0p, x1p, y1p = min(xs) + 3, min(ys) + 3, max(xs) - 3, max(ys) - 3
                openy = s['title'] == 'Open'
                d.rounded_rectangle([x0p, y0p, x1p, y1p], 6,
                                    fill=(255, 255, 255, 215) if not openy else (240, 238, 232, 200),
                                    outline=col + (255,), width=2)
                d.text((x0p + 6, y0p + 4), s['code'], font=f_code,
                       fill=col + (255,) if n != 2 else (40, 40, 46, 255))
                fn, lines = fit_text(d, s['short'], x1p - x0p - 10)
                for i, t in enumerate(lines[:3]):
                    d.text((x0p + 6, y0p + 28 + 17 * i), t, font=fn,
                           fill=(30, 30, 34, 255) if not openy else (110, 108, 104, 255))
    return draw


def with_table(path, n):
    """Paste the storage quarter's slot table for house n to the right of a plan."""
    im = Image.open(path).convert('RGB')
    tb = SQ.house_table(n, max(im.height - 40, 900))
    out = Image.new('RGB', (im.width + tb.width + 30, max(im.height, tb.height + 40)), BG)
    out.paste(im, (0, 0))
    out.paste(tb, (im.width + 10, 40))
    out.save(path)


# ================================================================ views
def ext(w, info):
    key, kind, g = info['key'], info['kind'], info['g']
    v, p, r = info['variant'], info['palette'], info['room']
    a_name, b_name = p['a']['name'], p['b']['name']
    labs = []
    if kind == 'U':
        gl = g - V.STOREY
        x0, z0 = V.U_BX[0], V.U_BZ[0]
        labs += [
            L('Upper terrace (walk g): workshop door at the back', (-2.5, g, V.PLOT + 2.5), 'left'),
            L('Bank between the terraces: vault buried at the sides and back',
              (-0.5, V.u_ground(g, -1, 9), 9.5), 'left'),
            L(f'Floor band on the workshop slab (accent A: {a_name})', (x0, g - .5, z0 + 4.5),
              'left'),
            L('Vault storey g-6 .. g-3: vestibule + 2 golem cells', (x0, gl + 2.5, z0 + 1.5),
              'left'),
            L('Lower terrace (walk g-6), cobblestone apron', (2.5, gl, 0.5), 'left'),
            L('Vault door from the lower terrace (vestibule, x 7-8)', (8.0, gl + 1.0, z0),
              'right'),
            L(f'Window lintels (accent B: {b_name})', (V.U_VAULT_WIN_X[1] + .5, gl + 3.5, z0),
              'right'),
        ]
    else:
        x0, z0 = V.S_BX[0], V.S_BZ[0]
        labs += [
            L('Workshop (left plot): door x 7-8, slot of the left plot', (8.0, g + 1.0, z0),
              'left'),
            L(f'Corner quoins (accent A: {a_name})', (x0, g + 2.5, z0), 'left'),
            L('Golem cells A and B (right plot), behind the cell wall', (25.5, g + 2.5, z0),
              'right'),
            L('Terrace (walk g), cobblestone apron', (3.5, g, 0.5), 'left'),
            L('Bank up to the next terrace behind', (-2.5, V.s_ground(g, -3, 19), 19.5), 'left'),
            L(f'Window lintels (accent B: {b_name})', (V.S_SHOP_WIN_X[2] + .5, g + 3.5, z0),
              'right'),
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
           scale=EXT_SCALE,
           title=f'{name_of(info)}: exterior ({p["key"]} colourway)')


def cut(w, info):
    key, kind, g = info['key'], info['kind'], info['g']
    v = info['variant']
    A, B = info['cells']
    f = v['furnace'].replace('_', ' ')
    labs = []
    if kind == 'U':
        gl = g - V.STOREY
        z = V.U_BANK_Z + .02
        x = lambda xx: xx + .5                                  # noqa: E731
        labs += [
            L('Input barrel (raw items) on a hopper pointing DOWN = input', (x(3), g + 2.5, z),
              'left'),
            L(f'{f.capitalize()} bank (4), lit; fuel hoppers + barrels behind',
              (x(2), g + .5, z), 'left'),
            L('Hopper line in the slab (g-1): +x to the chute', (x(3), g - .5, z), 'left'),
            L('Chute A: 4 hoppers DOWN in the cell wall', (x(5), gl + 2.5, z), 'left'),
            L(f'Copper chest A = golem input, {cell_label(A, info["isle"])}',
              (x(5), gl + .45, z), 'left'),
            L('Iron door, cell A (buttons on both sides)', (3.5, gl + 1.2, z), 'left'),
            L('Drop-off barrel A on the line (hopper -x)', (x(V.U_DROP_A_X), g + .6, z), 'right'),
            L('Drop-off barrel B over its own chute', (x(V.U_DROP_B_X), g + .6, z), 'right'),
            L('Chute B: hoppers DOWN through the slab and the wall', (x(10), gl + 2.5, z),
              'right'),
            L(f'Copper chest B, {cell_label(B, info["isle"])}', (x(10), gl + .45, z), 'right'),
            L('Iron door, cell B', (12.5, gl + 1.2, z), 'right'),
            L('Workshop floor: 2-thick slab (g-2, g-1)', (V.U_BX[1] - 1.0, g - 1.0, z), 'right'),
        ]
        clip = {'x': (V.U_BX[0] - 1, V.U_BX[1] + 1), 'z': (V.U_BANK_Z, V.U_BZ[1] + 2),
                'y': (gl - 2, g + V.WALL_UP)}
        note = ('Cut at the cell wall (z 5) and above g+3. The cells are behind the wall; see '
                'cut_vault and plan_vault. The outer buttons hang on the cut-away vestibule side.')
    else:
        x19, x20 = V.S_BANK_X + .02, V.S_CELLWALL_X
        labs += [
            L('Input barrels g+3 on hoppers DOWN (g+2)', (x19, g + 3.5, 9.5), 'left'),
            L(f'{f.capitalize()}s at g+1, lit, facing the workshop', (x19, g + 1.5, 8.5), 'left'),
            L('Output hoppers at g: the line runs +z to z 11', (x19, g + .4, 9.5), 'left'),
            L('Fuel barrel + feed hopper -> fuel line in the cell wall', (x19, g + 3.5, 7.5),
              'left'),
            L('Drop-off barrel B -> hopper +x -> copper chest B', (x19, g + 1.5, 6.5), 'left'),
            L('Iron door, cell B + button', (x20, g + 1.2, 4.5), 'left'),
            L('Drop-off barrel A -> hopper -z into the line', (x19, g + 1.5, 12.5), 'right'),
            L('Iron door, cell A + button', (x20, g + 1.2, 13.5), 'right'),
            L(f'{cell_label(A, info["isle"])}', (24.5, g + 1.5, 14.0), 'right'),
            L(f'{cell_label(B, info["isle"])}', (27.5, g + 1.5, 4.0), 'right'),
            L('Copper golem (one per cell)', (A['golem_at'][0] + .5, g + 1.2,
                                              A['golem_at'][2] + .5), 'right'),
        ]
        clip = {'x': (V.S_BANK_X, V.S_BX[1] + 1), 'z': (V.S_BZ[0] + 1, V.S_BZ[1] + 1),
                'y': (g - 2, g + V.WALL_UP)}
        note = ('Cut in front of the furnace bank (x 19), at the front wall and above g+3 '
                '(the cells\' ceiling slab is removed).')
    render(w, iso('front-left', pitch=CUT_PITCH), f'{OUT}_{key}_{kind}_cut.png', clip=clip,
           labels=labs, style=STYLE, scale=CUT_SCALE,
           title=f'{name_of(info)}: cutaway through the hopper chain and the iron doors',
           note=note)


def cut_vault(w, info):
    key, g = info['key'], info['g']
    gl = g - V.STOREY
    A, B = info['cells']
    labs = [
        L('Stair up to the workshop: 5 treads along the front row, climbing -x',
          (10.5, gl + 2.5, V.U_STAIR_Z + .5), 'right'),
        L('Vestibule (2 deep): fill the copper chests by hand here', (6.5, gl, 4.5), 'left'),
        L('Copper chest A + item frame', (A['copper'][0] + .5, gl + .9, A['copper'][2]), 'left'),
        L('Button outside cell A', (A['b_out'][0] + .5, gl + 1.5, A['b_out'][2] + .9), 'left'),
        L('Iron door A', (A['door'][0] + .5, gl + 1.5, A['door'][2]), 'left'),
        L(cell_label(A, info['isle']), (3.0, gl + 1.5, 12.0), 'left'),
        L('Golem A', (A['golem_at'][0] + .5, gl + 1, A['golem_at'][2] + .5), 'left'),
        L('Partition, 2 thick', (8.0, gl + 3.9, 11.5), 'right'),
        L('Copper chest B (chute above)', (B['copper'][0] + .5, gl + .9, B['copper'][2]),
          'right'),
        L('Iron door B + buttons', (B['door'][0] + .5, gl + 1.5, B['door'][2]), 'right'),
        L(cell_label(B, info['isle']), (12.0, gl + 1.5, 12.0), 'right'),
        L('Slot: double chest (golem target) + 2 barrels + item frame on the band',
          (13.0, gl + 2.5, 8.5), 'right'),
    ]
    render(w, iso('front-left', pitch=42), f'{OUT}_{key}_U_cut_vault.png',
           clip={'x': (V.U_BX[0] - 1, V.U_BX[1] + 1), 'z': (V.U_BZ[0] + 1, V.U_BZ[1] + 1),
                 'y': (gl - 2, gl + V.WALL_UP)},
           labels=labs, style=STYLE, scale=CUT_SCALE,
           title=f'{name_of(info)}: the vault storey (g-6), workshop removed',
           note='Store house layout of the storage quarter: vestibule, cell wall with the copper '
                'input chests, cells A and B (5 x 9) behind iron doors.')


def section(w, info):
    key, kind, g = info['key'], info['kind'], info['g']
    f = info['variant']['furnace'].replace('_', ' ')
    if kind == 'U':
        gl = g - V.STOREY
        z = V.U_BANK_Z
        labs = [
            L('Input barrel g+2', (3.5, g + 2.5, z), 'left'),
            L('Hopper DOWN g+1 (input)', (3.5, g + 1.5, z), 'left'),
            L(f'{f.capitalize()} at g', (2.5, g + .5, z), 'left'),
            L('Hopper line g-1, pointing +x', (3.5, g - .5, z), 'left'),
            L('Chute A: hoppers DOWN, g-2 .. g-5 (in the slab and the cell wall)',
              (5.5, gl + 2.5, z), 'left'),
            L('Copper chest A at g-6', (5.5, gl + .5, z), 'left'),
            L('Iron door A (g-6, g-5)', (3.5, gl + 1.0, z), 'left'),
            L('Drop-off barrel A, hopper -x into the line', (6.5, g + .5, z), 'right'),
            L('Drop-off barrel B, hopper DOWN', (10.5, g + .5, z), 'right'),
            L('Chute B: 5 hoppers DOWN', (10.5, gl + 3.5, z), 'right'),
            L('Copper chest B at g-6', (10.5, gl + .5, z), 'right'),
            L('Iron door B', (12.5, gl + 1.0, z), 'right'),
        ]
        cam, clip = ortho('front'), {'z': (z, z), 'x': (V.U_BX[0], V.U_BX[1]),
                                     'y': (gl - 2, g + V.WALL_UP + 1)}
        title = 'section through the cell wall (z 5), seen from the front'
    else:
        z = 11
        x19, x20 = V.S_BANK_X + .5, V.S_CELLWALL_X + .5
        labs = [
            L('Input barrel g+3', (x19, g + 3.5, z), 'left'),
            L('Hopper DOWN g+2 (input, into the top)', (x19, g + 2.5, z), 'left'),
            L(f'{f.capitalize()} g+1 (front to the workshop)', (x19, g + 1.5, z), 'left'),
            L('Output hopper g: pulls from the furnace, points +x through the wall',
              (x19, g + .5, z), 'left'),
            L('Copper chest A at g, in the cell wall: the golem empties it', (x20, g + .5, z),
              'right'),
            L('Fuel side hopper g+1 (in the wall), points -x into the furnace back',
              (x20, g + 1.5, z), 'right'),
            L('Fuel line g+2 (in the wall), fed from the fuel barrel at z 7', (x20, g + 2.5, z),
              'right'),
            L('Cell A aisle (golem side)', (24.5, g + .5, z), 'right'),
            L('Cell ceiling slab g+4, g+5', (25.5, g + 4.5, z), 'right'),
            L('Item frames on the band (g+2), slot items', (23.5, g + 2.5, z), 'right'),
        ]
        cam, clip = ortho('front'), {'z': (z, z), 'x': (V.S_BANK_X - 4, V.S_BX[1]),
                                     'y': (g - 2, g + 6)}
        title = 'section through the furnace at z 11, seen from the front'
    render(w, cam, f'{OUT}_{key}_{kind}_section.png', clip=clip, ruler=True, grid=True,
           labels=labs, style=STYLE, scale=SECTION_SCALE, ruler_vfmt=rel,
           ruler_vtitle='height (g = workshop floor)', title=f'{name_of(info)}: {title}')


def plan_shop(w, info):
    key, g = info['key'], info['g']
    v, r = info['variant'], info['room']
    f = v['furnace'].replace('_', ' ')
    c = lambda x, z, y=g: (x + .5, y, z + .5)                   # noqa: E731
    labs = [
        L(f'{f.capitalize()} bank (4) -> copper chest A below', c(3.5, 5, g + 1), 'left'),
        L('Fuel hoppers into the furnace backs, fuel barrels on them', c(3, 6, g + 1), 'left'),
        L('Drop-off barrel A -> copper chest A', c(V.U_DROP_A_X, 5), 'right'),
        L('Drop-off barrel B -> copper chest B', c(V.U_DROP_B_X, 5), 'right'),
        L('Stair down to the vestibule (opening railed)', c(8.5, 3, g - 1), 'right'),
        L('Landing (top of the stair)', c(7, 3, g - 1), 'left'),
        L('Door from the upper terrace (x 7-8)', (8.0, g, V.U_BZ[1] + .5), 'right'),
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
           clip={'x': (V.U_BX[0] - 1, V.U_BX[1] + 1), 'z': (V.U_BZ[0] - 1, V.U_BZ[1] + 1),
                 'y': (g - 1, g)},
           ruler=True, grid=True, labels=labs, style=STYLE, scale=PLAN_SCALE,
           title=f'{name_of(info)}: workshop level g (cut at g, front at the bottom)',
           note=f'{v["bank"]}.\nDrop-off A: {v["drop_a"]}. Drop-off B: {v["drop_b"]}.')


def cell_labels(info, y, side_a='left', side_b='right'):
    A, B = info['cells']
    out = []
    for c, side in ((A, side_a), (B, side_b)):
        x, _, z = c['copper']
        out.append(L(f'Copper input chest {c["name"]} ({c["codes"]})', (x + .5, y, z + .5), side))
        x, _, z = c['door']
        out.append(L(f'Iron door {c["name"]}', (x + .5, y, z + .5), side))
        for k, t in (('b_out', 'outside'), ('b_in', 'inside')):
            x, yy, z = c[k]
            out.append(L(f'Button {t} cell {c["name"]} (g{yy - G:+d})', (x + .5, y, z + .5), side))
        x, _, z = c['golem_at']
        out.append(L(f'Copper golem {c["name"]} (walks the aisle, under the boxes)',
                     (x + .5, y, z + .5), side))
    return out


def plan_vault(w, info):
    key, g = info['key'], info['g']
    gl = g - V.STOREY
    labs = cell_labels(info, gl)
    labs += [
        L('Stair foot (x 12), climbing -x to the workshop', (12.5, gl, 3.5), 'right'),
        L('Vault door to the lower terrace (x 7-8)', (8.0, gl, V.U_BZ[0] + .5), 'left'),
        L('Vestibule', (6.5, gl, 4.5), 'left'),
    ]
    if info['cells'][1]['stair_barrels']:
        u, vv = info['cells'][1]['stair_barrels'][0]
        labs.append(L('Old stair bay 2.4: free wall = barrels', (u + .5, gl, vv + 2.0), 'right'))
    p = f'{OUT}_{key}_U_plan_vault.png'
    render(w, ortho('top'), p,
           clip={'x': (V.U_BX[0] - 1, V.U_BX[1] + 1), 'z': (V.U_BZ[0] - 1, V.U_BZ[1] + 1),
                 'y': (gl - 1, gl)},
           ruler=True, grid=True, labels=labs, style=STYLE, scale=PLAN_SCALE,
           overlay=slot_overlay(info, gl),
           title=f'{name_of(info)}: vault level g-6 (front at the bottom)',
           note=f'Replaces store house {info["isle"]} of the storage quarter: same slots, codes '
                'and frame items. Boxes = slot code + title, beside its double chest.')
    with_table(p, info['isle'])


def plan_s(w, info):
    key, g = info['key'], info['g']
    v, r = info['variant'], info['room']
    f = v['furnace'].replace('_', ' ')
    labs = cell_labels(info, g + 1, 'right', 'right')
    labs += [
        L(f'{f.capitalize()} bank (4) at g+1 -> copper chest A', (V.S_BANK_X + .5, g + 2, 9.5),
          'left'),
        L('Drop-off barrel A -> copper chest A', (V.S_BANK_X + .5, g + 2, 12.5), 'left'),
        L('Drop-off barrel B -> copper chest B', (V.S_BANK_X + .5, g + 2, 6.5), 'left'),
        L('Fuel barrel (g+3) -> fuel line in the cell wall', (V.S_BANK_X + .5, g + 2, 7.5),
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
    if info['cells'][1]['stair_barrels']:
        u, vv = info['cells'][1]['stair_barrels'][0]
        F = info['cells'][1]['F']
        labs.append(L('Old stair bay 2.4: free wall = barrels', F.pt(u + .5, g + 1, vv + 2.0),
                      'right'))
    p = f'{OUT}_{key}_S_plan.png'
    render(w, ortho('top'), p,
           clip={'x': (V.S_BX[0] - 1, V.S_BX[1] + 1), 'z': (V.S_BZ[0] - 2, V.S_BZ[1] + 1),
                 'y': (g - 1, g + 1)},
           ruler=True, grid=True, labels=labs, style=STYLE, scale=PLAN_SCALE,
           overlay=slot_overlay(info, g + 1),
           title=f'{name_of(info)}: plan at g (cut at g+1, front at the bottom)',
           note=f'Replaces store house {info["isle"]} of the storage quarter: cells turned 90 '
                'degrees, entered from the workshop through iron doors.\n'
                f'{v["bank"]}.\nDrop-off A: {v["drop_a"]}. Drop-off B: {v["drop_b"]}.')
    with_table(p, info['isle'])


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
                g = info['g']
                tmp = f'{OUT}_tmp_{key}_{kind}_{view}.png'
                if view == 'ext':
                    render(w, iso('front-left'), tmp, style=STYLE, scale=EXT_SCALE)
                elif kind == 'U':
                    render(w, iso('front-left', pitch=CUT_PITCH), tmp, style=STYLE,
                           scale=CUT_SCALE,
                           clip={'x': (V.U_BX[0] - 1, V.U_BX[1] + 1),
                                 'z': (V.U_BANK_Z, V.U_BZ[1] + 2),
                                 'y': (g - V.STOREY - 2, g + V.WALL_UP)})
                else:
                    render(w, iso('front-left', pitch=CUT_PITCH), tmp, style=STYLE,
                           scale=CUT_SCALE,
                           clip={'x': (V.S_BANK_X, V.S_BX[1] + 1),
                                 'z': (V.S_BZ[0] + 1, V.S_BZ[1] + 1), 'y': (g - 2, g + V.WALL_UP)})
                im = Image.open(tmp).convert('RGB')
                os.remove(tmp)
                f = PANEL_W / im.width
                v = info['variant']
                cap = f'{kind}  {v["title"]} + {v["vault"]}' if view == 'ext' else \
                    f'{kind}  cutaway: furnaces > hoppers > copper chests, iron doors'
                row.append((im.resize((PANEL_W, int(im.height * f)), Image.LANCZOS), cap))
            rows.append(row)
    gap, cap_h, head = 30, 46, 140
    Wd = 3 * PANEL_W + 4 * gap
    H = head + sum(cap_h + max(im.height for im, _ in r) + gap for r in rows) + gap
    out = Image.new('RGB', (Wd, H), BG)
    d = ImageDraw.Draw(out)
    d.text((gap, gap), 'Workshop + golem vault: U (vault underground, one plot) vs S (same '
           'level, two plots side by side)', font=font(40), fill=INK)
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
                cut_vault(w, info)
                plan_shop(w, info)
                plan_vault(w, info)
            else:
                plan_s(w, info)
    if not only:
        compare(builds)
    lines.append('RESULT: ' + ('PASS' if not bad else f'FAIL {bad}'))
    print('\n'.join(lines))
    if bad:
        raise SystemExit('workshop-vault checks failed')


if __name__ == '__main__':
    main()
