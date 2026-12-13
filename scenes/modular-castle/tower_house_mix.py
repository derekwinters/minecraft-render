"""Tower-house cluster (concept 6): wall material study, round 3 (mixes).

The user asked to "mix them up a bit" from round 2 (tower_house_accents.py),
combining E (diorite quoins + lintels), F (diorite bands + turrets),
H (deepslate-brick accents) and B2 (refined diorite crown). Same layout, hill
and camera as concept 6; deepslate-tile roofs, yard walls, plinths and cut
pads are unchanged. Every tower body is the round-2 stone-brick mix (stone
bricks with cracked / mossy, a little cobblestone).

    M1. Per-tower mix - each tower keeps one round-2 scheme, as if the cluster
        grew over time: tall crown tower B2, front-left E, front-right H,
        back-left F. Same body stone and roofs tie them together.
    M2. Quoins + crown (E + B2) - diorite quoins rise from the base course to
        a projecting stone-brick string course; diorite crown (top rows of
        wall) above it; diorite turrets. No lintels or gable copings.
    M3. Quoins + deepslate ring (E + H) - diorite quoins and lintels,
        deepslate-brick corbel ring under the crown (turret corbels plus a
        course between them), deepslate-brick base course (hidden behind the
        yard walls in these views, so not labelled); stone turrets.
    M4. Deepslate courses + diorite crown (F + H + B2) - flush deepslate-brick
        string course every second floor, a projecting deepslate-brick
        course and corbels under the turrets, diorite turrets, a diorite
        wall-head course and diorite gable copings.
    M5. Quoins + bands (E + F + H) - diorite quoins, flush deepslate-brick
        band every second floor (quoins run through the bands), diorite
        turrets.

Every variant is a PROPOSAL; all accent sizes and spacings are ESTIMATE.
Block counts exclude terrain (stone, dirt, grass, paths, trees), as in
rounds 1 and 2.

    python -m blockrender scenes/modular-castle/tower_house_mix.py

Writes out/tower_house_mix_<variant>_iso.png (one per variant),
out/tower_house_mix_<variant>_closeup.png (best two), out/tower_house_mix_m1_cluster.png
(closer view of the whole M1 cluster), out/tower_house_mix_compare.png and
out/tower_house_mix.md.
"""
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import castle_site as S                      # noqa: E402
import concept6_tower_house_cluster as C6    # noqa: E402
import tower_house_accents as R2             # noqa: E402  round-2 helpers
from blockrender import render, iso, L       # noqa: E402
from blockrender.render import BG, INK, font  # noqa: E402

# ---------------------------------------------------------------- variant knobs (all ESTIMATE)
CORBEL_DY = R2.CORBEL_DY    # turret corbel line, relative to the wall head (concept 6)
CROWN_ROWS = R2.CROWN_ROWS  # ESTIMATE: diorite crown rows at the wall head (M2, as B2)
BAND_FIRST = R2.BAND_FIRST  # ESTIMATE: first band at floor + 4 (sill of first window row)
BAND_EVERY = R2.BAND_EVERY  # ESTIMATE: then every 8 rows (two floors)
BASE_ROWS = 2               # ESTIMATE: M3 deepslate base course rows (as concept 6's base)
M1_SCHEMES = {              # ESTIMATE: M1 scheme per tower cell
    (2, 2): 'b2',           #   tallest, on the crown: the diorite crown
    (1, 1): 'e',            #   front-left, nearest the path: diorite quoins
    (2, 1): 'h',            #   front-right: deepslate accents
    (1, 2): 'f',            #   back-left: diorite bands + turrets
}
CLOSEUP_SCALE = R2.CLOSEUP_SCALE  # px per block for the single-tower close-ups
CLUSTER_SCALE = 22          # px per block for the M1 cluster view
CLOSEUPS = ('m4', 'm5')     # the two mixes shown close up
LABEL_CELL = R2.LABEL_CELL  # tower the labels point at (front-left)

# ---------------------------------------------------------------- sheet layout
TILE_W = 1000
TILE_SCALE = 10
TITLE_H = 112
GAP = 28
MARGIN = 40
COLS = 3
HEADER = 'Tower-house cluster: mixed accents'
DIORITE = R2.DIORITE
DEEPSLATE = ('deepslate_bricks', 'deepslate_brick_stairs', 'deepslate_brick_slab',
             'polished_deepslate')
ACCENTS = DIORITE + DEEPSLATE
OUT = 'out'

_put_all, _perimeter, _course, _restair = R2._put_all, R2._perimeter, R2._course, R2._restair


# ---------------------------------------------------------------- painting helpers
def _turrets(zones, lo=None):
    return [p for p, zn in zones.items() if zn == 'turret' and (lo is None or p[1] >= lo)]


def _bands(w, t, body, mat):
    """Flush one-block course every BAND_EVERY rows at sill height."""
    rows = range(t['g'] + BAND_FIRST, t['top'] + CORBEL_DY + 1, BAND_EVERY)
    _put_all(w, [(x, y, z) for (x, y, z) in body if y in rows and _perimeter(t, x, z)], mat)


def _quoins_to(w, t, body, trim, ymax):
    """Round-2 long/short quoins, only up to row ymax."""
    _ = {p for p in body if p[1] <= ymax}
    R2._quoins(w, t, _, trim)


def _base_course(w, t, mat):
    """Base course rows on all four faces (concept 6 has it on two)."""
    for y in range(t['g'], t['g'] + BASE_ROWS):
        for x in range(t['x0'], t['x1'] + 1):
            for z in range(t['z0'], t['z1'] + 1):
                b = w.get(x, y, z)
                if _perimeter(t, x, z) and b is not None and 'door' not in b.name:
                    w.put(x, y, z, mat)


# ---------------------------------------------------------------- variants
def paint_m1(w, t):
    for cij, key in M1_SCHEMES.items():
        x0, _, z0, _ = S.cell(*cij)
        if (t['x0'], t['z0']) == (x0 + 4, z0 + 3):
            return getattr(R2, f'paint_{key}')(w, t)
    raise KeyError(t)


def paint_m2(w, t):
    zones, body, _ = R2._base(w, t)
    top = t['top']
    lo = top - CROWN_ROWS + 1
    _quoins_to(w, t, body, 'polished_diorite', lo - 2)
    _put_all(w, [(x, y, z) for (x, y, z) in body
                 if lo <= y <= top and _perimeter(t, x, z)], 'polished_diorite')
    _put_all(w, _turrets(zones), 'polished_diorite')
    _course(w, t, lo - 1, 'stone_brick_stairs')


def paint_m3(w, t):
    zones, body, _ = R2._base(w, t)
    top = t['top']
    _quoins_to(w, t, body, 'polished_diorite', top)
    R2._window_trim(w, t, body, 'polished_diorite')
    _restair(w, t, top + CORBEL_DY, 'stone_brick_stairs', 'deepslate_brick_stairs')
    _course(w, t, top + CORBEL_DY, 'deepslate_brick_stairs')
    _base_course(w, t, 'deepslate_bricks')


def paint_m4(w, t):
    zones, body, coping = R2._base(w, t)
    top = t['top']
    _bands(w, t, body, 'deepslate_bricks')
    _put_all(w, [(x, y, z) for (x, y, z) in body if y == top and _perimeter(t, x, z)],
             'polished_diorite')
    _put_all(w, _turrets(zones), 'polished_diorite')
    _put_all(w, coping, 'polished_diorite')
    _restair(w, t, top + CORBEL_DY, 'stone_brick_stairs', 'deepslate_brick_stairs')
    _course(w, t, top + CORBEL_DY, 'deepslate_brick_stairs')


def paint_m5(w, t):
    zones, body, _ = R2._base(w, t)
    _bands(w, t, body, 'deepslate_bricks')
    _quoins_to(w, t, body, 'polished_diorite', t['top'])
    _put_all(w, _turrets(zones), 'polished_diorite')


# ---------------------------------------------------------------- labels
def _pts():
    x0, _, z0, _ = S.cell(*LABEL_CELL)
    g, h = C6.TOWERS[LABEL_CELL][:2]
    tx, tz = x0 + 4, z0 + 3                    # tower corner, as in concept 6
    top = g + h - 1
    return dict(
        turret=(tx + 0.5, top + 0.5, tz - 1),   # front face of the front-left turret
        low=(tx + 5.5, g + 6.5, tz),            # lower front wall
        crown=(tx + 4.5, top - 0.5, tz),        # wall head between the turrets
        head=(tx + 4.5, top + 0.5, tz),         # top course of the wall head
        ring=(tx + 4.5, top + CORBEL_DY + 0.7, tz - 1),
        course=(tx + 4.5, top - CROWN_ROWS + 0.7, tz - 1),
        corner=(tx, g + 7.5, tz),               # front-left corner arris
        lintel=(tx + 3.5, g + 6.5, tz),     # lintel over the lowest mid window
        coping=(tx + 3.5, top + 9.5, tz),       # top crow step of the front gable
        band=(tx + 6.5, g + BAND_FIRST + 0.5, tz),
    )


def _labels(key):
    p = _pts()
    return {
        'm1': [L('Front-left: diorite quoins + lintels (E)', p['corner'], 'left'),
               L('Stone bricks + cracked / mossy', p['low'], 'right')],
        'm2': [L('Diorite long/short quoins', p['corner'], 'left'),
               L('Stone bricks + cracked / mossy', p['low'], 'right'),
               L('Stone-brick string course', p['course'], 'right'),
               L('Diorite crown (top 3 rows)', p['crown'], 'right'),
               L('Diorite turrets', p['turret'], 'left')],
        'm3': [L('Diorite long/short quoins', p['corner'], 'left'),
               L('Diorite window lintels', p['lintel'], 'right'),
               L('Deepslate-brick corbel ring', p['ring'], 'right'),
               L('Stone-brick turrets and gables', p['turret'], 'left')],
        'm4': [L('Deepslate-brick course every 2nd floor', p['band'], 'right'),
               L('Deepslate-brick corbel ring', p['ring'], 'right'),
               L('Diorite wall-head course', p['head'], 'right'),
               L('Diorite turrets', p['turret'], 'left'),
               L('Diorite gable copings', p['coping'], 'left')],
        'm5': [L('Diorite long/short quoins', p['corner'], 'left'),
               L('Deepslate-brick band every 2nd floor', p['band'], 'right'),
               L('Stone bricks + cracked / mossy', p['low'], 'right'),
               L('Diorite turrets', p['turret'], 'left')],
    }[key]


def _m1_labels():
    """One label per tower naming its scheme (for the M1 cluster view)."""
    out = []
    names = {'b2': 'B2 diorite crown', 'e': 'E diorite quoins + lintels',
             'h': 'H deepslate quoins, lintels, corbel ring',
             'f': 'F diorite bands + turrets'}
    for cij, key in M1_SCHEMES.items():
        x0, _, z0, _ = S.cell(*cij)
        g, h = C6.TOWERS[cij][:2]
        tx, tz = x0 + 4, z0 + 3
        top = g + h - 1
        at = {'e': (tx, g + 7.5, tz),                          # front-left corner quoins
              'f': (tx, g + BAND_FIRST + BAND_EVERY + 0.5, tz + 5.5),  # left-face band
              'b2': (tx + 4.5, top - 0.5, tz),                 # crown, front face
              'h': (tx + 4.5, top + CORBEL_DY + 0.7, tz - 1),  # corbel ring, front
              }[key]
        side = 'left' if key in ('e', 'f') else 'right'
        out.append(L(f'{names[key]}', at, side))
    return out


# (key, title, paint, one-line description)
VARIANTS = [
    ('m1', 'M1. Per-tower mix', paint_m1,
     'each tower keeps one round-2 scheme: tall crown tower B2 (diorite crown), '
     'front-left E (diorite quoins + lintels), front-right H (deepslate-brick quoins, '
     'lintels, corbel ring, copings), back-left F (diorite bands + turrets).'),
    ('m2', 'M2. Quoins + crown', paint_m2,
     f'diorite long/short quoins up to a projecting stone-brick string course; '
     f'diorite top {CROWN_ROWS} rows of wall above it; diorite turrets; no lintels.'),
    ('m3', 'M3. Quoins + deepslate ring', paint_m3,
     f'diorite quoins and window lintels; deepslate-brick corbel ring under the '
     f'crown and a {BASE_ROWS}-row deepslate-brick base course (behind the yard '
     f'walls, not visible in the renders); stone turrets.'),
    ('m4', 'M4. Bands + diorite crown', paint_m4,
     f'flush deepslate-brick course every {BAND_EVERY} rows, deepslate-brick corbel '
     f'ring; diorite turrets, diorite wall-head course and gable copings.'),
    ('m5', 'M5. Quoins + bands', paint_m5,
     f'diorite quoins running through flush deepslate-brick bands every {BAND_EVERY} '
     f'rows; diorite turrets.'),
]
REFERENCE = ('e', 'E. Diorite quoins (round 2)', R2.paint_e)


def n_of(c, names):
    return sum(c[n] for n in names)


def fmt(n):
    return f'{n:,}'


def accent_note(c):
    return (f'{fmt(n_of(c, DIORITE))} diorite, '
            f'{fmt(n_of(c, DEEPSLATE))} deepslate brick')


def accent_sub(c):
    items = sorted(((c[n], n) for n in ACCENTS if c[n]), reverse=True)[:4]
    return 'Accents: ' + ', '.join(f'{n.replace("_", " ")} {fmt(k)}' for k, n in items)


def closeup(world, key, name):
    x0, x1, z0, z1 = S.cell(*LABEL_CELL)
    g = C6.TOWERS[LABEL_CELL][0]
    clip = {'x': (x0 + 1, x0 + 14), 'z': (z0 - 1, z0 + 14), 'y': (g - 3, None)}
    path = f'{OUT}/tower_house_mix_{key}_closeup.png'
    render(world, iso(**S.CAMERA), path, labels=_labels(key), scale=CLOSEUP_SCALE,
           clip=clip, title=f'{name}: one tower close up')
    print('wrote', path)


def cluster_view(world):
    x0, _, z0, _ = S.cell(1, 1)
    _, x1, _, z1 = S.cell(2, 2)
    g = min(v[0] for v in C6.TOWERS.values())
    clip = {'x': (x0, x1), 'z': (z0 - 2, z1), 'y': (g - 3, None)}
    path = f'{OUT}/tower_house_mix_m1_cluster.png'
    render(world, iso(**S.CAMERA), path, labels=_m1_labels(), scale=CLUSTER_SCALE,
           clip=clip, title='M1. Per-tower mix: the four towers, one scheme each')
    print('wrote', path)


def main():
    os.makedirs(f'{OUT}/_tiles', exist_ok=True)
    results = []
    for key, name, paint, _ in VARIANTS:
        world = C6.build(palette={'paint': paint})
        c = R2.count(world)
        results.append((key, name, world, c))
        path = f'{OUT}/tower_house_mix_{key}_iso.png'
        render(world, iso(**S.CAMERA), path, labels=_labels(key), scale=S.SCALE,
               title=f'Tower-house cluster, {name}: {accent_note(c)}')
        print('wrote', path)
        if key in CLOSEUPS:
            closeup(world, key, name)
        if key == 'm1':
            cluster_view(world)
    rkey, rname, rpaint = REFERENCE
    ref_world = C6.build(palette={'paint': rpaint})
    allr = results + [(rkey, rname, ref_world, R2.count(ref_world))]

    # ---- tables
    names = sorted({n for *_, c in allr for n in c},
                   key=lambda n: -max(c[n] for *_, c in allr))
    rows = ['| Block | ' + ' | '.join(nm for _, nm, _, _ in allr) + ' |',
            '|---|' + '---:|' * len(allr)]
    for n in names:
        rows.append(f'| {n} | ' + ' | '.join(fmt(c[n]) if c[n] else '-' for *_, c in allr)
                    + ' |')
    rows.append('| **Total placed** | ' + ' | '.join(f'**{fmt(sum(c.values()))}**'
                                                     for *_, c in allr) + ' |')
    table = '\n'.join(rows)
    summary = ['| Variant | Diorite | Deepslate brick | Stone bricks (plain) | '
               'Stone bricks (all kinds) | Total placed |',
               '|---|---:|---:|---:|---:|---:|']
    for _, name, _, c in allr:
        allsb = c['stone_bricks'] + c['cracked_stone_bricks'] + c['mossy_stone_bricks']
        summary.append(f'| {name} | {fmt(n_of(c, DIORITE))} | {fmt(n_of(c, DEEPSLATE))} | '
                       f'{fmt(c["stone_bricks"])} | {fmt(allsb)} | {fmt(sum(c.values()))} |')
    md = ['# Tower-house cluster: mixed accents (round 3)', '',
          'Block counts for the four-tower cluster (concept 6), whole build: towers, '
          'roofs, yard walls, plinths, steps and plot markers. Terrain is excluded, as '
          'in rounds 1 and 2. Every body is stone bricks with ~18% cracked and ~12% '
          'mossy (a little cobblestone as weathering). "Deepslate brick" counts deepslate '
          'bricks, deepslate-brick stairs and polished deepslate (lintels in H / M1). '
          'All accent sizes are estimates / proposals.', '']
    md += [f'- **{name}**: {desc}' for _, name, _, desc in VARIANTS]
    md += [f'- **{rname}** (reference): diorite quoins and window lintels only.', '',
           '\n'.join(summary), '', '## All blocks', '', table, '']
    with open(f'{OUT}/tower_house_mix.md', 'w') as f:
        f.write('\n'.join(md))
    print(f'wrote {OUT}/tower_house_mix.md')
    print('\n'.join(summary))

    # ---- comparison sheet (3 x 2)
    tiles = []
    for key, name, world, c in allr:
        tmp = f'{OUT}/_tiles/tower_house_mix_{key}.png'
        render(world, iso(**S.CAMERA), tmp, scale=TILE_SCALE)
        im = Image.open(tmp).convert('RGB')
        h = round(im.height * TILE_W / im.width)
        tiles.append((im.resize((TILE_W, h), Image.LANCZOS), f'{name}: {accent_note(c)}',
                      accent_sub(c)))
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
        tf = 34
        while d.textlength(title, font=font(tf)) > TILE_W - 28 and tf > 22:
            tf -= 1
        d.text((x + 14, y + 10), title, font=font(tf), fill=INK)
        sf = 21
        while d.textlength(sub, font=font(sf, bold=False)) > TILE_W - 28 and sf > 14:
            sf -= 1
        d.text((x + 14, y + 60), sub, font=font(sf, bold=False), fill=(90, 88, 84))
        sheet.paste(im, (x, y + tile_h - im.height))
    sheet.save(f'{OUT}/tower_house_mix_compare.png')
    print(f'wrote {OUT}/tower_house_mix_compare.png  {W}x{H}')


if __name__ == '__main__':
    main()
