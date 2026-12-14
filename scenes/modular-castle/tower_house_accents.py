"""Tower-house cluster (concept 6): wall material study, round 2.

Stone body with accents. Round 1 (tower_house_materials.py) compared all
diorite, a diorite crown, andesite and tuff. The user wants mostly stone
(they will have far more stone than diorite), with diorite or other bricks
only as accents. Same layout, hill and camera as concept 6; deepslate-tile
roofs, yard walls, plinths and cut pads are unchanged.

Every tower body below is stone bricks with a cracked / mossy mix (the round-1
B mix); turrets are stone bricks unless noted.

    B2. Diorite crown, refined - stone below a projecting stone-brick string
        course three rows under the wall head; diorite above it (the top
        storey band and the turrets above that line), diorite gable copings
    E.  Diorite quoins  - alternating long/short polished-diorite quoins at
        the tower corners, diorite window lintels
    F.  Diorite bands   - one-block diorite string course every second floor
        (at sill height), diorite turrets
    G.  Brick accents   - red brick quoins and window lintels, a two-course
        brick band at the wall head (also round the turrets)
    H.  Deepslate accents - deepslate-brick quoins and gable copings, polished
        deepslate window lintels, a deepslate-brick corbel ring
        (turret corbels plus a course between them); no diorite

Every variant is a PROPOSAL; all accent sizes and spacings are ESTIMATE.
Hidden roof decks (under the slate) are stone bricks in every round-2
variant. Block counts exclude terrain (stone, dirt, grass, paths, trees),
as in round 1.

    python -m blockrender scenes/modular-castle/tower_house_accents.py

Writes out/tower_house_accents_<variant>_iso.png (one per variant),
out/tower_house_accents_<variant>_closeup.png (best two variants),
out/tower_house_accents_compare.png and out/tower_house_accents.md.
"""
import os
import sys
from collections import Counter

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import castle_site as S                      # noqa: E402
import concept6_tower_house_cluster as C6    # noqa: E402
import tower_house_materials as R1           # noqa: E402  round-1 helpers
from blockrender import render, iso, L       # noqa: E402
from blockrender.render import BG, INK, font  # noqa: E402

# ---------------------------------------------------------------- variant knobs (all ESTIMATE)
STONE_MIX = R1.STONE_MIX    # ESTIMATE: 70% stone bricks, 18% cracked, 12% mossy
CORBEL_DY = -4              # turret corbel line, relative to the wall head (concept 6)
CROWN_ROWS = 3              # ESTIMATE: B2 diorite rows at the wall head (top-2..top);
                            #   the string course sits just below, at top-3
QUOIN_LONG = 1              # ESTIMATE: E/G/H quoin long arm (blocks beside the corner)
QUOIN_SHORT = 0             # ESTIMATE: quoin short arm (so each face reads 2 / 1 wide)
QUOIN_ROWS = 2              # ESTIMATE: rows per quoin stone before long/short swap
WINDOW_TRIM = 'lintel'      # ESTIMATE: E/G/H window trim: 'lintel' or 'sill+lintel'
                            #   (sill+lintel on the paired windows read as a zigzag)
BAND_FIRST = 4              # ESTIMATE: F first diorite course at floor + 4 (sill of
BAND_EVERY = 8              #   the first window row), then every 8 rows (two floors)
BRICK_BAND_ROWS = 2         # ESTIMATE: G brick band rows at the wall head
CLOSEUP_SCALE = 30          # px per block for the single-tower close-ups
CLOSEUPS = ('b2', 'e')      # the two variants shown close up
LABEL_CELL = R1.LABEL_CELL  # tower the labels point at (front-left)

# ---------------------------------------------------------------- sheet layout
TILE_W = 1000               # px per tile image
TILE_SCALE = 10
TITLE_H = 112
GAP = 28
MARGIN = 40
COLS = 3
HEADER = 'Tower-house cluster: stone body with accents'
DIORITE = ('polished_diorite', 'polished_diorite_stairs', 'polished_diorite_slab')
OUT = 'out'


# ---------------------------------------------------------------- painting helpers
def _base(w, t):
    """Repaint every wall block of tower t in the stone mix (hidden roof deck
    in plain stone bricks). Returns (zones, body, coping)."""
    zones = R1._zones(w, t)
    x0, x1, z0, z1, top = t['x0'], t['x1'], t['z0'], t['z1'], t['top']
    for (x, y, z), zone in zones.items():
        deck = y == top and x0 < x < x1 and z0 < z < z1
        w.put(x, y, z, 'stone_bricks' if deck else R1._pick(STONE_MIX, (x, y, z), 'r2'))
    body = {p for p, zn in zones.items() if zn == 'body'}
    coping = {(x, y, z) for (x, y, z), zn in zones.items()
              if zn == 'gable' and (x, y + 1, z) not in zones}
    return zones, body, coping


def _perimeter(t, x, z):
    return x in (t['x0'], t['x1']) or z in (t['z0'], t['z1'])


def _course(w, t, y, mat):
    """Projecting upside-down stair course one block out of the main walls at
    height y; cells already taken (turret corbels) are left alone."""
    x0, x1, z0, z1 = t['x0'], t['x1'], t['z0'], t['z1']
    cells = [(x, z0 - 1, '+z') for x in range(x0 - 1, x1 + 2)] + \
            [(x, z1 + 1, '-z') for x in range(x0 - 1, x1 + 2)] + \
            [(x0 - 1, z, '+x') for z in range(z0, z1 + 1)] + \
            [(x1 + 1, z, '-x') for z in range(z0, z1 + 1)]
    for x, z, f in cells:
        if w.get(x, y, z) is None:
            w.put(x, y, z, mat, facing=f, half='top')


def _restair(w, t, y, old, new):
    """Swap the turret corbel stairs at height y to another stair block."""
    for x in range(t['x0'] - 2, t['x1'] + 3):
        for z in range(t['z0'] - 2, t['z1'] + 3):
            b = w.get(x, y, z)
            if b is not None and b.name == old:
                w.put(x, y, z, new, **b.props)


def _quoins(w, t, body, trim):
    """Long/short quoins: each row, the corner block plus QUOIN_LONG blocks
    along one face and QUOIN_SHORT along the other, swapping every QUOIN_ROWS."""
    for i, x in enumerate((t['x0'], t['x1'])):
        for j, z in enumerate((t['z0'], t['z1'])):
            dx, dz = (1 if i == 0 else -1), (1 if j == 0 else -1)
            for y in range(t['g'] + 2, t['top'] + 1):
                k = ((y - t['g'] - 2) // QUOIN_ROWS) % 2
                ax, az = (QUOIN_LONG, QUOIN_SHORT) if k == 0 else (QUOIN_SHORT, QUOIN_LONG)
                pts = [(x, y, z)] + [(x + dx * n, y, z) for n in range(1, ax + 1)] + \
                      [(x, y, z + dz * n) for n in range(1, az + 1)]
                for p in pts:
                    if p in body:
                        w.put(*p, trim)


def _window_trim(w, t, body, trim):
    """Lintel over every tower window (plus sill if WINDOW_TRIM says so)."""
    if WINDOW_TRIM == 'sill+lintel':
        R1._surrounds(w, t, body, trim, sides=False)
        return
    for (x, y, z) in body:
        b = w.get(x, y - 1, z)
        if b is not None and b.name == 'glass_pane':
            w.put(x, y, z, trim)


def _put_all(w, pts, mat):
    for p in pts:
        w.put(*p, mat)


# ---------------------------------------------------------------- variants
def paint_b2(w, t):
    zones, body, coping = _base(w, t)
    top = t['top']
    lo = top - CROWN_ROWS + 1
    _put_all(w, [(x, y, z) for (x, y, z) in body
                 if lo <= y <= top and _perimeter(t, x, z)], 'polished_diorite')
    _put_all(w, [p for p, zn in zones.items() if zn == 'turret' and p[1] >= lo],
             'polished_diorite')
    _put_all(w, coping, 'polished_diorite')
    _course(w, t, lo - 1, 'stone_brick_stairs')


def paint_e(w, t):
    _, body, _ = _base(w, t)
    _quoins(w, t, body, 'polished_diorite')
    _window_trim(w, t, body, 'polished_diorite')


def paint_f(w, t):
    zones, body, _ = _base(w, t)
    g, top = t['g'], t['top']
    rows = [y for y in range(g + BAND_FIRST, top + CORBEL_DY + 1, BAND_EVERY)]
    _put_all(w, [(x, y, z) for (x, y, z) in body
                 if y in rows and _perimeter(t, x, z)], 'polished_diorite')
    _put_all(w, [p for p, zn in zones.items() if zn == 'turret'], 'polished_diorite')


def paint_g(w, t):
    zones, body, coping = _base(w, t)
    top = t['top']
    _quoins(w, t, body, 'bricks')
    _window_trim(w, t, body, 'bricks')
    band = range(top - BRICK_BAND_ROWS + 1, top + 1)
    _put_all(w, [(x, y, z) for (x, y, z), zn in zones.items() if y in band and
                 (zn == 'turret' or (zn == 'body' and _perimeter(t, x, z)))], 'bricks')


def paint_h(w, t):
    _, body, coping = _base(w, t)
    top = t['top']
    _quoins(w, t, body, 'deepslate_bricks')
    _window_trim(w, t, body, 'polished_deepslate')
    _put_all(w, coping, 'deepslate_bricks')
    _restair(w, t, top + CORBEL_DY, 'stone_brick_stairs', 'deepslate_brick_stairs')
    _course(w, t, top + CORBEL_DY, 'deepslate_brick_stairs')


def _labels(key):
    x0, _, z0, _ = S.cell(*LABEL_CELL)
    g, h = C6.TOWERS[LABEL_CELL][:2]
    tx, tz = x0 + 4, z0 + 3                    # tower corner, as in concept 6
    top = g + h - 1
    turret_pt = (tx + 0.5, top + 0.5, tz - 1)  # front face of the front-left turret
    low = (tx + 5.5, g + 4.5, tz)              # lower front wall
    crown = (tx + 4.5, top - 1.5, tz)          # wall head between the turrets
    course = (tx + 4.5, top + CORBEL_DY + 0.7, tz - 1)  # projecting course (H)
    course_b2 = (tx + 4.5, top - CROWN_ROWS + 0.7, tz - 1)  # B2 course
    corner = (tx, g + 6.5, tz)                 # front-left corner arris
    sill = (tx + 3.5, g + 10.5, tz)            # lintel over the mid window
    coping = (tx + 4, top + 7.5, tz)           # front gable, near the top
    band = (tx + 6.5, g + 4.5, tz)             # F's lower diorite course
    return {
        'b2': [L('Stone bricks + cracked / mossy', low, 'right'),
               L('Stone-brick string course', course_b2, 'right'),
               L('Diorite top storey band', crown, 'right'),
               L('Diorite turrets', turret_pt, 'left'),
               L('Diorite gable copings', coping, 'left')],
        'e': [L('Stone bricks + cracked / mossy', low, 'right'),
              L('Diorite long/short quoins', corner, 'left'),
              L('Diorite window lintels', sill, 'right'),
              L('Stone-brick turrets and gables', turret_pt, 'left')],
        'f': [L('Diorite string course every 2nd floor', band, 'right'),
              L('Stone bricks + cracked / mossy', (tx + 5.5, g + 8.5, tz), 'right'),
              L('Diorite turrets', turret_pt, 'left')],
        'g': [L('Stone bricks + cracked / mossy', low, 'right'),
              L('Brick quoins', corner, 'left'),
              L('Brick window lintels', sill, 'right'),
              L('Brick band at the wall head', crown, 'right'),
              L('Stone-brick turrets', (tx + 0.5, top + 2.5, tz - 1), 'left')],
        'h': [L('Stone bricks + cracked / mossy', low, 'right'),
              L('Deepslate-brick quoins', corner, 'left'),
              L('Polished deepslate lintels', sill, 'right'),
              L('Deepslate-brick corbel ring', course, 'right'),
              L('Deepslate-brick gable copings', coping, 'left')],
    }[key]


# (key, title, paint, one-line description for the markdown)
VARIANTS = [
    ('b2', 'B2. Diorite crown, refined', paint_b2,
     f'stone below a projecting stone-brick string course; diorite for the top '
     f'{CROWN_ROWS} rows of wall, the turrets above that line and the gable copings.'),
    ('e', 'E. Diorite quoins', paint_e,
     f'alternating polished-diorite quoins ({QUOIN_ROWS}-row stones, {QUOIN_LONG + 1} '
     f'then {QUOIN_SHORT + 1} wide on each face), diorite window lintels; turrets and '
     f'gables stone.'),
    ('f', 'F. Diorite bands + turrets', paint_f,
     f'one-block diorite course every {BAND_EVERY} rows (two floors) at sill height, '
     f'diorite corbelled turrets.'),
    ('g', 'G. Brick accents', paint_g,
     f'red brick quoins and window lintels, a {BRICK_BAND_ROWS}-course brick band at the '
     f'wall head and round the turrets; no diorite.'),
    ('h', 'H. Deepslate accents', paint_h,
     'deepslate-brick quoins and gable copings, polished deepslate window lintels, '
     'deepslate-brick corbel ring (turret corbels plus a course between); no diorite.'),
]
REFERENCE = ('b1', 'B. Diorite crown (round 1)', R1.paint_b)


def count(w):
    return R1.count(w)


def n_diorite(c):
    return sum(c[n] for n in DIORITE)


def fmt(n):
    return f'{n:,}'


def accent_note(c):
    d = n_diorite(c)
    if d:
        return f'{fmt(d)} diorite'
    for n in ('bricks', 'deepslate_bricks'):
        if c[n]:
            extra = c['polished_deepslate'] + c['deepslate_brick_stairs'] \
                if n == 'deepslate_bricks' else 0
            label = 'brick' if n == 'bricks' else 'deepslate'
            return f'0 diorite, {fmt(c[n] + extra)} {label}'
    return '0 diorite'


def closeup(world, key, name):
    """One tower (the labelled front-left one) cut out at a larger scale."""
    x0, x1, z0, z1 = S.cell(*LABEL_CELL)
    g = C6.TOWERS[LABEL_CELL][0]
    clip = {'x': (x0 + 1, x0 + 14), 'z': (z0 - 1, z0 + 14), 'y': (g - 3, None)}
    path = f'{OUT}/tower_house_accents_{key}_closeup.png'
    render(world, iso(**S.CAMERA), path, labels=_labels(key), scale=CLOSEUP_SCALE,
           clip=clip, title=f'{name}: one tower close up')
    print('wrote', path)


def main():
    os.makedirs(f'{OUT}/_tiles', exist_ok=True)
    results = []
    for key, name, paint, _ in VARIANTS:
        world = C6.build(palette={'paint': paint})
        c = count(world)
        results.append((key, name, world, c))
        path = f'{OUT}/tower_house_accents_{key}_iso.png'
        render(world, iso(**S.CAMERA), path, labels=_labels(key), scale=S.SCALE,
               title=f'Tower-house cluster, variant {name}: {accent_note(c)}')
        print('wrote', path)
        if key in CLOSEUPS:
            closeup(world, key, name)
    rkey, rname, rpaint = REFERENCE
    ref_world = C6.build(palette={'paint': rpaint})
    ref = (rkey, rname, ref_world, count(ref_world))

    # ---- table (stdout + markdown)
    allr = results + [ref]
    names = sorted({n for *_, c in allr for n in c},
                   key=lambda n: -max(c[n] for *_, c in allr))
    head = '| Block | ' + ' | '.join(name for _, name, _, _ in allr) + ' |'
    rows = [head, '|---|' + '---:|' * len(allr)]
    for n in names:
        rows.append(f'| {n} | ' + ' | '.join(fmt(c[n]) if c[n] else '-' for *_, c in allr)
                    + ' |')
    rows.append('| **Total placed** | ' + ' | '.join(f'**{fmt(sum(c.values()))}**'
                                                     for *_, c in allr) + ' |')
    table = '\n'.join(rows)
    print(table)
    summary = ['| Variant | Diorite | Accent blocks | Stone-family share |',
               '|---|---:|---|---:|']
    stoneish = ('stone_bricks', 'cracked_stone_bricks', 'mossy_stone_bricks', 'cobblestone',
                'stone_brick_stairs', 'stone_brick_slab', 'chiseled_stone_bricks',
                'smooth_stone', 'cobblestone_stairs', 'cobblestone_slab')
    for key, name, _, c in allr:
        tot = sum(c.values())
        walls = tot - c['deepslate_tiles'] - c['deepslate_tile_stairs']
        st = sum(c[n] for n in stoneish)
        acc = accent_note(c)
        summary.append(f'| {name} | {fmt(n_diorite(c))} | {acc} | '
                       f'{100 * st / walls:.0f}% |')
    md = ['# Tower-house cluster: stone body with accents (round 2)', '',
          'Block counts for the four-tower cluster (concept 6), whole build: towers, '
          'roofs, yard walls, plinths, steps and plot markers. Terrain (stone, dirt, '
          'grass, paths, trees) is excluded, as in round 1. Every round-2 body is stone '
          'bricks with ~18% cracked and ~12% mossy (about 7% of plain stone bricks are '
          'then swapped for cobblestone as weathering). Hidden roof decks under the '
          'slate are stone bricks in round 2 (round 1 B counted them as diorite in the '
          'crown). All accent sizes are estimates / proposals.', '']
    md += [f'- **{name}**: {desc}' for _, name, _, desc in VARIANTS]
    md += [f'- **{rname}** (reference): stone bricks for the lower 2/3, diorite above, '
           'plus gables and turrets.', '',
           '"Stone-family share" = stone bricks (all kinds), cobblestone, stone-brick '
           'stairs and slabs as a share of all placed blocks except the slate roofs.', '',
           '\n'.join(summary), '', '## All blocks', '', table, '']
    with open(f'{OUT}/tower_house_accents.md', 'w') as f:
        f.write('\n'.join(md))
    print(f'wrote {OUT}/tower_house_accents.md')
    print('\n'.join(summary))

    # ---- comparison sheet (3 x 2)
    tiles = []
    for key, name, world, c in allr:
        tmp = f'{OUT}/_tiles/tower_house_accents_{key}.png'
        render(world, iso(**S.CAMERA), tmp, scale=TILE_SCALE)
        im = Image.open(tmp).convert('RGB')
        h = round(im.height * TILE_W / im.width)
        title = f'{name}: {accent_note(c)}'
        sub = ', '.join(f'{n.replace("_", " ")} {fmt(k)}' for n, k in c.most_common(4))
        tiles.append((im.resize((TILE_W, h), Image.LANCZOS), title, sub))
    rows_n = (len(tiles) + COLS - 1) // COLS
    tile_h = max(t.height for t, *_ in tiles) + TITLE_H
    head_h = 80
    W = 2 * MARGIN + COLS * TILE_W + (COLS - 1) * GAP
    H = 2 * MARGIN + head_h + rows_n * tile_h + (rows_n - 1) * GAP
    sheet = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(sheet)
    d.text((MARGIN, MARGIN), HEADER, font=font(44), fill=INK)
    for i, (im, title, sub) in enumerate(tiles):
        r, cc = divmod(i, COLS)
        x = MARGIN + cc * (TILE_W + GAP)
        y = MARGIN + head_h + r * (tile_h + GAP)
        d.rounded_rectangle((x - 6, y - 6, x + TILE_W + 6, y + tile_h + 6), 14,
                            fill=BG, outline=(200, 196, 188), width=2)
        d.text((x + 14, y + 10), title, font=font(34), fill=INK)
        d.text((x + 14, y + 60), sub, font=font(21, bold=False), fill=(90, 88, 84))
        sheet.paste(im, (x, y + tile_h - im.height))
    sheet.save(f'{OUT}/tower_house_accents_compare.png')
    print(f'wrote {OUT}/tower_house_accents_compare.png  {W}x{H}')


if __name__ == '__main__':
    main()
