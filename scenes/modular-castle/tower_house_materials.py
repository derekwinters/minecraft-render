"""Tower-house cluster (concept 6): wall material study.

Same layout, hill and camera as concept6_tower_house_cluster.py; only the
tower-house wall materials change, to cut or remove polished diorite.
Roofs (deepslate tiles), yard walls, plinths and cut pads are unchanged.

    A. All diorite      - baseline, polished diorite throughout
    B. Diorite crown    - stone bricks (cracked / mossy mix) for the lower
                          ~2/3 of each tower; diorite for the upper storeys,
                          gables and turrets (a limewashed upper part)
    C. Andesite body    - polished andesite with some plain andesite;
                          stone-brick quoins and window surrounds
    D. Tuff body        - tuff bricks, polished tuff turrets and window
                          sills / lintels; calcite quoins

Every variant is a PROPOSAL; the mix ratios and the crown height are
ESTIMATE. Block counts exclude terrain (stone, dirt, grass, paths, trees).

    python -m blockrender scenes/modular-castle/tower_house_materials.py

Writes out/tower_house_materials_<variant>_iso.png (one per variant),
out/tower_house_materials_compare.png and out/tower_house_materials.md.
"""
import os
import random
import sys
import zlib
from collections import Counter

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import castle_site as S                      # noqa: E402
import concept6_tower_house_cluster as C6    # noqa: E402
from blockrender import render, iso, L       # noqa: E402
from blockrender.render import BG, INK, font  # noqa: E402

# ---------------------------------------------------------------- variant knobs (ESTIMATE)
CROWN_FRAC = 2 / 3          # ESTIMATE: B: stone below this fraction of the wall height
STONE_MIX = (('stone_bricks', 0.70), ('cracked_stone_bricks', 0.18),
             ('mossy_stone_bricks', 0.12))          # ESTIMATE: B lower-wall mix
ANDESITE_MIX = (('polished_andesite', 0.75), ('andesite', 0.25))  # ESTIMATE: C body mix
TURRET = C6.TURRET          # corner turret size (from concept 6)
LABEL_CELL = (1, 1)         # tower the material labels point at (front-left)

# ---------------------------------------------------------------- sheet layout
TILE_W = 1100               # px per tile image
TILE_SCALE = 10             # px per block for the tile renders
TITLE_H = 112               # tile title + subtitle band
GAP = 28
MARGIN = 40
HEADER = 'Tower-house cluster: wall material options'
TERRAIN = {'stone', 'dirt', 'grass_block', 'dirt_path', 'oak_leaves', 'oak_log'}
OUT = 'out'


# ---------------------------------------------------------------- painting helpers
def _pick(mix, pos, salt):
    r = random.Random(zlib.crc32(f'{pos}{salt}'.encode())).random()
    acc = 0.0
    for name, f in mix:
        acc += f
        if r < acc:
            return name
    return mix[-1][0]


def _zones(w, t):
    """{pos: zone} for every wall-material block of tower t.
    zone: 'turret' (the three corbelled corner turrets), 'gable' (above the
    wall head) or 'body' (main walls)."""
    x0, x1, z0, z1, top = t['x0'], t['x1'], t['z0'], t['z1'], t['top']
    feet = [(x0 - 1, z0 - 1), (x1 - 1, z0 - 1), (x0 - 1, z1 - 1)]   # as in concept 6
    out = {}
    for x in range(x0 - 2, x1 + 3):
        for z in range(z0 - 2, z1 + 3):
            for y in range(t['g'], t['ridge_y'] + 4):
                b = w.get(x, y, z)
                if b is None or b.name != t['wall']:
                    continue
                turret = top - 3 <= y <= top + 2 and any(
                    fx <= x < fx + TURRET and fz <= z < fz + TURRET for fx, fz in feet)
                out[(x, y, z)] = 'turret' if turret else 'gable' if y > top else 'body'
    return out


def _quoins(w, t, body, trim):
    """Alternating quoin stones at the four tower corners, above the base course."""
    for i, x in enumerate((t['x0'], t['x1'])):
        for j, z in enumerate((t['z0'], t['z1'])):
            dx, dz = (1 if i == 0 else -1), (1 if j == 0 else -1)
            for y in range(t['g'] + 2, t['top'] + 1):
                for p in [(x, y, z), (x + dx, y, z) if y % 2 else (x, y, z + dz)]:
                    if p in body:
                        w.put(*p, trim)


def _surrounds(w, t, body, trim, sides=True):
    """Trim the wall blocks around every window pane in the tower walls:
    sill and lintel, plus the two jambs if `sides`."""
    for x in range(t['x0'], t['x1'] + 1):
        for z in range(t['z0'], t['z1'] + 1):
            for y in range(t['g'], t['top'] + 1):
                b = w.get(x, y, z)
                if b is None or b.name != 'glass_pane':
                    continue
                along_x = z in (t['z0'], t['z1'])
                side = [(x - 1, y, z), (x + 1, y, z)] if along_x else \
                       [(x, y, z - 1), (x, y, z + 1)]
                for p in (side if sides else []) + [(x, y - 1, z), (x, y + 1, z)]:
                    if p in body:
                        w.put(*p, trim)


def paint_b(w, t):
    crown = t['g'] + round(t['h'] * CROWN_FRAC)
    for pos, zone in _zones(w, t).items():
        if zone == 'body' and pos[1] < crown:
            w.put(*pos, _pick(STONE_MIX, pos, 'b'))


def paint_c(w, t):
    zones = _zones(w, t)
    for pos, zone in zones.items():
        w.put(*pos, _pick(ANDESITE_MIX, pos, 'c') if zone == 'body' else 'polished_andesite')
    body = {p for p, zn in zones.items() if zn == 'body'}
    _quoins(w, t, body, 'stone_bricks')
    _surrounds(w, t, body, 'stone_bricks')


def paint_d(w, t):
    zones = _zones(w, t)
    for pos, zone in zones.items():
        w.put(*pos, 'polished_tuff' if zone == 'turret' else 'tuff_bricks')
    body = {p for p, zn in zones.items() if zn == 'body'}
    _quoins(w, t, body, 'calcite')
    _surrounds(w, t, body, 'polished_tuff', sides=False)


# Variant: (key, tile title prefix, palette override for C6.build, labels)
def _labels(key):
    x0, _, z0, _ = S.cell(*LABEL_CELL)
    g, h = C6.TOWERS[LABEL_CELL][:2]
    tx, tz = x0 + 4, z0 + 3                    # tower corner, as in concept 6
    top = g + h - 1
    turret_pt = (tx + 0.5, top + 0.5, tz - 1)  # front face of the front-left turret
    low = (tx + 5.5, g + 4.5, tz)              # lower front wall
    high = (tx + 4.5, top - 4.5, tz)           # upper front wall, between turrets
    corner = (tx, g + 7.5, tz)                 # front-left corner arris
    sill = (tx + 3.5, g + 8.5, tz)             # block under the mid window
    gable = (tx + 4, top + 4.5, tz)            # front crow-stepped gable
    roof = (tx + 1.5, top + 2.5, tz + 5)       # left roof slope
    return {
        'a': [L('Polished diorite walls', low, 'right'),
              L('Diorite turrets and gables', turret_pt, 'left'),
              L('Deepslate tile roofs (all variants)', roof, 'left')],
        'b': [L('Stone bricks + cracked / mossy (lower 2/3)', low, 'right'),
              L('Polished diorite upper storeys', high, 'right'),
              L('Diorite turrets and gables', turret_pt, 'left')],
        'c': [L('Polished andesite + andesite walls', low, 'right'),
              L('Stone-brick quoins', corner, 'left'),
              L('Stone-brick window surrounds', sill, 'right'),
              L('Polished andesite gables, turrets', gable, 'left')],
        'd': [L('Tuff brick walls and gables', low, 'right'),
              L('Calcite quoins', corner, 'left'),
              L('Polished tuff sills and lintels', sill, 'right'),
              L('Polished tuff turrets', turret_pt, 'left')],
    }[key]


VARIANTS = [
    ('a', 'A. All diorite', None),
    ('b', 'B. Diorite crown', {'paint': paint_b}),
    ('c', 'C. Andesite body', {'paint': paint_c}),
    ('d', 'D. Tuff body', {'paint': paint_d}),
]


def count(w):
    return Counter(b.name for _, b in w.items() if b.name not in TERRAIN)


def fmt(n):
    return f'{n:,}'


def main():
    os.makedirs(f'{OUT}/_tiles', exist_ok=True)
    results = []
    for key, name, pal in VARIANTS:
        world = C6.build(palette=pal)
        c = count(world)
        results.append((key, name, world, c))
        path = f'{OUT}/tower_house_materials_{key}_iso.png'
        render(world, iso(**S.CAMERA), path, labels=_labels(key), scale=S.SCALE,
               title=f'Tower-house cluster, variant {name}: {fmt(c["polished_diorite"])} diorite')
        print('wrote', path)

    # ---- table (stdout + markdown)
    names = sorted({n for *_, c in results for n in c},
                   key=lambda n: -max(c[n] for *_, c in results))
    head = '| Block | ' + ' | '.join(name for _, name, _, _ in results) + ' |'
    rows = [head, '|---|' + '---:|' * len(results)]
    for n in names:
        rows.append(f'| {n} | ' + ' | '.join(fmt(c[n]) if c[n] else '-' for *_, c in results)
                    + ' |')
    rows.append('| **Total placed** | ' + ' | '.join(f'**{fmt(sum(c.values()))}**'
                                                     for *_, c in results) + ' |')
    table = '\n'.join(rows)
    print(table)
    md = ['# Tower-house cluster: wall material options', '',
          'Block counts for the four-tower cluster (concept 6), whole build: towers, '
          'roofs, yard walls, plinths, steps and plot markers. Terrain (stone, dirt, '
          'grass, paths, trees) is excluded. Only the tower wall materials differ '
          'between variants; mix ratios are estimates.', '',
          '- **A. All diorite**: polished diorite walls, gables and turrets (baseline).',
          '- **B. Diorite crown**: stone bricks with ~18% cracked and ~12% mossy for the '
          'lower 2/3 of each tower; polished diorite above, plus gables and turrets.',
          '- **C. Andesite body**: polished andesite with ~25% plain andesite; '
          'stone-brick quoins and window surrounds; no diorite.',
          '- **D. Tuff body**: tuff bricks, polished tuff turrets and window sills / '
          'lintels; calcite quoins; no diorite.', '',
          'The stone-brick rows include the yard walls and base courses shared by all '
          'variants; about 7% of stone bricks are swapped for cobblestone as weathering.',
          '', table, '']
    with open(f'{OUT}/tower_house_materials.md', 'w') as f:
        f.write('\n'.join(md))
    print(f'wrote {OUT}/tower_house_materials.md')

    # ---- comparison sheet
    tiles = []
    for key, name, world, c in results:
        tmp = f'{OUT}/_tiles/tower_house_materials_{key}.png'
        render(world, iso(**S.CAMERA), tmp, scale=TILE_SCALE)
        im = Image.open(tmp).convert('RGB')
        h = round(im.height * TILE_W / im.width)
        title = f'{name}: {fmt(c["polished_diorite"])} diorite'
        sub = ', '.join(f'{n.replace("_", " ")} {fmt(k)}' for n, k in c.most_common(4))
        tiles.append((im.resize((TILE_W, h), Image.LANCZOS), title, sub))
    cols = 2
    rows_n = (len(tiles) + cols - 1) // cols
    tile_h = max(t.height for t, *_ in tiles) + TITLE_H
    head_h = 80
    W = 2 * MARGIN + cols * TILE_W + (cols - 1) * GAP
    H = 2 * MARGIN + head_h + rows_n * tile_h + (rows_n - 1) * GAP
    sheet = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(sheet)
    d.text((MARGIN, MARGIN), HEADER, font=font(44), fill=INK)
    for i, (im, title, sub) in enumerate(tiles):
        r, cc = divmod(i, cols)
        x = MARGIN + cc * (TILE_W + GAP)
        y = MARGIN + head_h + r * (tile_h + GAP)
        d.rounded_rectangle((x - 6, y - 6, x + TILE_W + 6, y + tile_h + 6), 14,
                            fill=BG, outline=(200, 196, 188), width=2)
        d.text((x + 14, y + 10), title, font=font(38), fill=INK)
        d.text((x + 14, y + 60), sub, font=font(24, bold=False), fill=(90, 88, 84))
        sheet.paste(im, (x, y + tile_h - im.height))
    sheet.save(f'{OUT}/tower_house_materials_compare.png')
    print(f'wrote {OUT}/tower_house_materials_compare.png  {W}x{H}')


if __name__ == '__main__':
    main()
