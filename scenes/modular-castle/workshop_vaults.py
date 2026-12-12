"""Workshop over vault: three variants on one shared builder.

    python -m blockrender scenes/modular-castle/workshop_vaults.py

Builder: workshop_vault_kit.py. Notes and dimensions: WORKSHOP_VAULTS.md.

Writes, for each variant (portal, stone, ore), out/workshop_vault_<variant>_:
    ext       exterior from the lower terrace (front-left)
    ext_back  exterior from the upper terrace (back-right)
    cut       cutaway through the furnace > hopper > copper chest chain and the stair
    section   flat section through the bank row (the hopper chain, with a ruler)
    plan_shop plan of the workshop level
    plan_vault plan of the vault level
and out/workshop_vault_compare.png (the three exteriors side by side).
Prints the hopper-chain, storage and stair checks.

Sources: USER = 16 x 16 plots, 2-thick floors. CATALOG = 6-row storeys, door
slots, 2-row inset on open faces, materials. Everything else is ESTIMATE.
"""
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import kit as K                           # noqa: E402
import workshop_vault_kit as V            # noqa: E402
from blockrender import render, iso, ortho, L, Style   # noqa: E402
from blockrender.render import BG, INK, font           # noqa: E402

G = 10                      # scene placement only: workshop walking level (vault at G - 6)
OUT = 'out/workshop_vault'
STYLE = Style(label_size=22)
PLAN_SCALE = 70             # px per block on the plans
SECTION_SCALE = 70          # px per block on the flat section
CUT_PITCH = 18              # cutaway camera pitch (degrees)
EXT_SCALE = 34              # px per block on the exteriors
CUT_SCALE = 52              # px per block on the cutaways
PANEL_W = 1100              # compare sheet: panel width (px)
ORDER = ('portal', 'stone', 'ore')


def rel(y):
    d = y - G
    return 'g' if d == 0 else f'g{d:+d}'


def accent_names(p):
    return p['a']['name'], p['b']['name']


# ================================================================ views
def ext(w, t, info, key):
    v, p = info['variant'], info['palette']
    g, gl = t.g, t.gl
    a_name, b_name = accent_names(p)
    labs = [
        L('Upper terrace, walking level g', (-2.5, g, V.PLOT + 3.5), 'left'),
        L('Banked earth: the bank between the terraces', (0.5, V.ground_h(t, 0, 5), 5.5), 'left'),
        L(f'Floor band on the 2-thick workshop slab (accent A: {a_name})',
          (t.x0 + .1, g - .5, t.z0 + 3.5), 'left'),
        L('Vault storey g-6 .. g-3, side banked in the hill', (t.x0, gl + 2.5, t.z0 + 1.5), 'left'),
        L('Lower terrace, walking level g-6', (-2.5, gl, -3.5), 'left'),
        L('Apron: the 2 inset rows (cobblestone)', (3.5, gl, 0.5), 'left'),
        L('Slate gable roof (deepslate tiles), ridge along x', (8.5, info['ridge'] - 3, 4.0), 'right'),
        L(f'Window lintels (accent B: {b_name})', (t.x0, g + 3.5, V.SIDE_WIN_Z[1] + .5), 'left'),
        L('Workshop storey g .. g+3', (t.x0, g + 1.5, V.SIDE_WIN_Z[0] + .5), 'left'),
        L('Vault ground door, slot x 7-8 (dark oak, accent A surround)',
          (8.0, gl + 1.0, t.z0), 'right'),
        L('Vault windows', (V.VAULT_WIN_X[1] + .5, gl + 1.5, t.z0), 'right'),
    ]
    render(w, iso('front-left'), f'{OUT}_{key}_ext.png', labels=labs, style=STYLE,
           scale=EXT_SCALE,
           title=f'{v["title"]}: from the lower terrace ({p["key"]} colourway)')


def ext_back(w, t, info, key):
    v, p = info['variant'], info['palette']
    g = t.g
    labs = [
        L('Workshop door from the upper terrace, slot x 7-8', (8.0, g + 1.0, t.z1 + 1), 'left'),
        L('Upper terrace path (gravel), plot rows z 14-15', (4.5, g, 14.5), 'right'),
        L('Earth banked up to g along the back and the back corners: vault buried', (17.5, g, 11.5), 'left'),
        L('Bank down to the lower terrace along the side', (17.5, V.ground_h(t, 17, 4), 4.5),
          'left'),
    ]
    render(w, iso('back-right'), f'{OUT}_{key}_ext_back.png', labels=labs, style=STYLE,
           scale=EXT_SCALE,
           title=f'{v["title"]}: from the upper terrace')


def chain_labels(t, info, key, section=False):
    """Labels for the hopper chain (shared by the cutaway and the section)."""
    g, gl = t.g, t.gl
    z = t.Z(V.BANK_IZ) + (0.0 if section else 0.05)
    x = lambda ix: t.X(ix) + .5                            # noqa: E731
    f = info['variant']['furnace'].replace('_', ' ')
    labs = [
        L('Input barrel (raw items)', (x(7), g + 2.5, z), 'right'),
        L('Hopper pointing DOWN into the furnace top = input', (x(7), g + 1.4, z), 'right'),
        L(f'{f.capitalize()} bank (4), lit', (x(8), g + .5, z), 'right'),
        L('Hopper line in the floor slab: each pulls from the furnace above, '
          'passes along +x', (x(7), g - .5, z), 'right'),
        L('Chute: 4 hoppers DOWN through the slab and the vault', (x(9), g - 3.5, z), 'right'),
        L('Vault COPPER CHEST = golem input', (x(9), gl + .45, z), 'right'),
        L('Drop-off copper chest: feeds the same hopper line', (x(5), g + .4, z), 'left'),
    ]
    return labs


def cut(w, t, info, key):
    v = info['variant']
    g, gl = t.g, t.gl
    labs = chain_labels(t, info, key)
    r = info['room']
    labs += [
        L('Stair, 5 treads, climbs to the back (landing at the back door)',
          (t.X(0) + .2, gl + 3.0, t.Z(6) + .5), 'left'),
        L('Door at the stair foot keeps the golem in the vault', (t.X(0), gl + 1.0, t.Z(3) + .5),
          'left'),
        L('Workshop floor: 2-thick slab g-2, g-1', (t.X(1) + .5, g - 1.0, t.Z(2)), 'left'),
        L('Copper golem (1)', t.c(V.GOLEM_AT[0], gl, V.GOLEM_AT[1], .8), 'left'),
        L('10 double chests: 4 on the back wall x 2 high, + 1 x 2 on the right wall',
          (t.X(9) + .05, gl + 1.5, t.Z(V.SIDE_CHEST_IZ[0]) + 1.0), 'left'),
    ]
    if key == 'portal':
        labs += [L('Nether portal: 4 x 5 obsidian frame, bottom row in the floor slab (g-1), '
                   'top at g+3', r['frame'], 'left')]
    elif key == 'stone':
        labs += [L('Stone cutting bench', r['bench'], 'left')]
    else:
        labs += [L('Quench cauldron', r['quench'], 'left')]
    clip = {'x': (t.x0 + 1, t.x1 + 3), 'z': (t.Z(V.BANK_IZ), t.z1 + 4),
            'y': (gl - 2, g + V.WALL_TOP_UP)}
    render(w, iso('front-left', pitch=CUT_PITCH), f'{OUT}_{key}_cut.png', clip=clip,
           labels=labs, style=STYLE, scale=CUT_SCALE,
           title=f'{v["title"]}: cutaway through the hopper chain and the stair',
           note='Cut at the furnace row (iz 2) and inside the left wall; roof removed above g+3.')


def section(w, t, info, key):
    v = info['variant']
    g, gl = t.g, t.gl
    zc = t.Z(V.BANK_IZ)
    labs = chain_labels(t, info, key, section=True)
    if key == 'portal':
        labs.append(L('Nether portal (frame bottom in the slab)', (t.X(2) + 1.0, g + 1.5, zc),
                      'left'))
    labs.append(L('Vault floor: walk at g-6 = lower terrace (blocks at g-7)', (t.X(2) + .5, gl - .5, zc), 'left'))
    labs.append(L('Workshop floor: walk at g = upper terrace (slab g-2, g-1)', (t.X(0) + .5, g - .5, zc), 'left'))
    render(w, ortho('front'), f'{OUT}_{key}_section.png',
           clip={'z': (zc, zc), 'y': (gl - 2, g + V.WALL_TOP_UP + 1),
                 'x': (t.x0, t.x1)},
           ruler=True, grid=True, labels=labs, style=STYLE, scale=SECTION_SCALE,
           ruler_vfmt=rel, ruler_vtitle='height (g = workshop floor)',
           title=f'{v["title"]}: section through the bank row, seen from the front')


def plan_shop(w, t, info, key):
    v = info['variant']
    g = t.g
    r = info['room']
    c = t.c
    f = v['furnace'].replace('_', ' ')
    labs = [
        L(f'{f.capitalize()} bank (4), input barrels on top', c(7, g + 2, V.BANK_IZ, .5), 'right'),
        L('Fuel barrels on hoppers into the furnace backs', c(8, g + 1, V.FUEL_IZ, .5), 'right'),
        L('Drop-off copper chest (on the hopper line)', c(V.DROP_IX, g, V.BANK_IZ, .5), 'left'),
        L('Front aisle: work the input barrels from here', c(5, g, 0, 0), 'left'),
        L('Stair down to the vault (opening railed)', c(0, g - 1, 7, .5), 'left'),
        L('Stair landing', c(0, g, 9, 0), 'left'),
        L('Door from the upper terrace (x 7-8)', (8.0, g, t.z1 + .5), 'right'),
    ]
    if key == 'portal':
        labs += [L('Nether portal (obsidian 4 x 5)', c(2, g + 2, V.BANK_IZ, .5), 'left'),
                 L('Polished blackstone thresholds', r['threshold'], 'left'),
                 L('Smithing table (netherite upgrades)', r['smith'], 'right'),
                 L('Crafting table, barrels', c(9, g, 7.5, .9), 'right'),
                 L('Armour stand', r['stand'], 'left'),
                 L('Blackstone bench', r['bench'], 'right')]
    elif key == 'stone':
        labs += [L('Stonecutter', r['cutter'], 'right'),
                 L('Crafting table', r['craft'], 'right'),
                 L('Stonecutter ', r['cutter2'], 'right'),
                 L('Cutting bench (stone-brick slabs)', r['bench'], 'left'),
                 L('Stock barrels (manual)', r['stock'], 'left'),
                 L('Passage to the front aisle', c(1.5, g, V.BANK_IZ, 0), 'left')]
    else:
        labs += [L('Anvil', r['anvil'], 'right'),
                 L('Smithing table', r['smith'], 'right'),
                 L('Grindstone', r['grind'], 'right'),
                 L('Crafting table', r['craft'], 'right'),
                 L('Quench cauldron (water)', r['quench'], 'left'),
                 L('Armour stand', r['stand'], 'left'),
                 L('Passage to the front aisle', c(1.5, g, V.BANK_IZ, 0), 'left')]
    render(w, ortho('top'), f'{OUT}_{key}_plan_shop.png',
           clip={'x': (t.x0 - 1, t.x1 + 1), 'z': (t.z0 - 1, t.z1 + 1), 'y': (g - 1, g + 2)},
           ruler=True, grid=True, labels=labs, style=STYLE, scale=PLAN_SCALE,
           title=f'{v["title"]}: workshop level g (cut at g+2, front at the bottom)',
           note=v['smelt'])


def plan_vault(w, t, info, key):
    v = info['variant']
    gl = t.gl
    c = t.c
    labs = []
    slots = V.chest_slots(t)
    for i in range(0, len(slots), 2):
        lo, up = slots[i], slots[i + 1]
        (x, _, z, _), (x2, _, z2, _) = lo['blocks']
        pt = ((x + x2) / 2 + .5, gl + 2, (z + z2) / 2 + .5)
        side = 'left' if i < 6 else 'right'
        labs.append(L(f'Chests {i + 1}-{i + 2}: {v["chests"][i]} (lower) / '
                      f'{v["chests"][i + 1]} (upper)', pt, side))
    labs += [
        L('COPPER CHEST (golem input) under the hopper chute', c(V.COPPER_AT[0], gl + 2,
                                                                V.COPPER_AT[1], 0), 'right'),
        L('Copper golem', c(V.GOLEM_AT[0], gl + 1, V.GOLEM_AT[1], 0), 'right'),
        L('Ground door to the lower terrace (x 7-8)', (8.0, gl, t.z0 + .5), 'right'),
        L('Stair up to the workshop (first treads; solid under the rest)', c(0, gl + 1, 4, 0), 'left'),
        L('Door at the stair foot', c(0, gl + 1, 3, 0), 'left'),
        L('Overflow barrels (manual, golem ignores)', c(0.5, gl + 2, 0, 0), 'left'),
    ]
    render(w, ortho('top'), f'{OUT}_{key}_plan_vault.png',
           clip={'x': (t.x0 - 1, t.x1 + 1), 'z': (t.z0 - 1, t.z1 + 1), 'y': (gl - 1, gl + 1)},
           ruler=True, grid=True, labels=labs, style=STYLE, scale=PLAN_SCALE,
           title=f'{v["title"]}: vault level g-6 (cut at g-5, front at the bottom)',
           note='Chests 1-8 on the back wall (left to right, lower then upper); 9-10 on the '
                'right wall. 10 double chests + 1 copper chest + 1 golem.')


def compare(builds):
    """Three columns (variants) x two rows (exterior, cutaway), unlabelled."""
    rows = []
    for view in ('ext', 'cut'):
        row = []
        for key, w, t, info in builds:
            tmp = f'{OUT}_tmp_{key}_{view}.png'
            if view == 'ext':
                render(w, iso('front-left'), tmp, style=STYLE, scale=EXT_SCALE)
            else:
                render(w, iso('front-left', pitch=CUT_PITCH), tmp, style=STYLE, scale=CUT_SCALE,
                       clip={'x': (t.x0 + 1, t.x1 + 3), 'z': (t.Z(V.BANK_IZ), t.z1 + 4),
                             'y': (t.gl - 2, t.g + V.WALL_TOP_UP)})
            im = Image.open(tmp).convert('RGB')
            os.remove(tmp)
            f = PANEL_W / im.width
            cap = f'{info["variant"]["title"]} ({info["palette"]["key"]})' if view == 'ext' \
                else 'cutaway: furnaces > hopper line > chute > copper chest'
            row.append((im.resize((PANEL_W, int(im.height * f)), Image.LANCZOS), cap))
        rows.append(row)
    gap, cap_h, head = 30, 50, 90
    W = 3 * PANEL_W + 4 * gap
    H = head + sum(cap_h + max(im.height for im, _ in r) + gap for r in rows) + gap
    out = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(out)
    d.text((gap, gap), 'Workshop over vault: the three variants (top: from the lower terrace; '
           'bottom: cutaways)', font=font(40), fill=INK)
    y = head
    for r in rows:
        x = gap
        for im, cap in r:
            d.text((x + 6, y), cap, font=font(28), fill=INK)
            out.paste(im, (x, y + cap_h))
            x += PANEL_W + gap
        y += cap_h + max(im.height for im, _ in r) + gap
    p = f'{OUT}_compare.png'
    out.save(p)
    print(f'wrote {p}  {W}x{H}')


def main():
    lines, bad, exts = [], [], []
    for key in ORDER:
        w, t, info = V.build(key, G)
        ln, b = V.check(w, t, info)
        lines += [f'{info["variant"]["title"]} ({info["palette"]["key"]}):'] + ln
        bad += [f'{key}: {x}' for x in b]
        ext(w, t, info, key)
        ext_back(w, t, info, key)
        cut(w, t, info, key)
        section(w, t, info, key)
        plan_shop(w, t, info, key)
        plan_vault(w, t, info, key)
        exts.append((key, w, t, info))
    compare(exts)
    lines.append('RESULT: ' + ('PASS' if not bad else f'FAIL {bad}'))
    print('\n'.join(lines))
    if bad:
        raise SystemExit('workshop-vault checks failed')


if __name__ == '__main__':
    main()
