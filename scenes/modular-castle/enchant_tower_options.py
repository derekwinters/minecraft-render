"""Enchanting bell tower: facade design options for the enchanting storey and
the bell stage, in Derek's design language (USER): "diorite posts with purple
glass in between; amethyst for post caps, roof trim". The tower body, 2-thick
floors, 6-block storeys, ladder, enchanting room (15 shelves, asserted) and
spire are shared; only the facade treatment changes (enchant_tower.OPTIONS).
The post layouts, glass choices and amethyst placements are PROPOSALS.

    A  Current                (the original enchant_tower.py design)
    B  Post and glass band
    C  Lantern crown
    D  Tall glass belvedere
    E  Posts on every storey
    F  E revised (more glass, enchanting room on top, bell in a spire lantern):
       own builder and renders in enchant_tower_f.py; this script appends its
       section to the .md
    G  F's body (more glass, 4 storeys, enchanting room on level 4) under E's
       roof, bell inside the spire: enchant_tower_g.py; section appended too

Run: python -m blockrender scenes/modular-castle/enchant_tower_options.py
Writes, per option X:  out/enchant_tower_opt<X>_iso.png
                       out/enchant_tower_opt<X>_closeup.png
plus out/enchant_tower_options_compare.png (all options side by side),
out/enchant_tower_opt<BEST>_cutaway.png and
scenes/modular-castle/enchant_tower_options.md.
"""
import os
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import enchant_tower as ET                               # noqa: E402
from enchant_tower import (X0, Z0, X1, XM, ZM, EY, BY, TOP, CHAMFER,   # noqa: E402
                           CAP_Y, TABLE, LADDER, ARCH_H, ENCH)
from blockrender import L, iso, render                   # noqa: E402
from blockrender.render import BG, INK, font             # noqa: E402

OUT = 'out'
HERE = os.path.dirname(os.path.abspath(__file__))
BEST = 'C'                    # recommended option (gets the cutaway)
CLOSE_Y0 = ET.floor_y(ENCH) - 1   # close-ups keep the rows from here up (render setting)
CUT_SCALE = 40                # cutaway px per block (render setting)
# compare sheet (render settings)
TILE_W = 620
TILE_SCALE = 12
TITLE_H = 120
GAP = 24
MARGIN = 40
HEADER = 'Enchanting bell tower: facade options (diorite posts, purple glass, amethyst)'

DIORITE = (ET.DIO, ET.DIO_STAIRS, ET.DIO_SLAB, 'diorite_wall')
GLASS = (ET.PGLASS, ET.PPANE)
AMETHYST = (ET.AMETHYST,)
CLUSTERS = (ET.CLUSTER,)

DESCRIPTIONS = {
    'A': ('The original design: a stone-brick wall with one 3 x 3 purple-pane window '
          'per flat face, diorite jambs and head, amethyst sills and keystone, purple '
          'glass blocks on the chamfers; stone bell stage with 3 x 4 arches.'),
    'B': ('The enchanting storey becomes a ring of 12 polished diorite posts (8 octagon '
          'vertices + 4 mid-faces) with purple glass panes filling every bay, floor to '
          'ceiling. Each post ends in an amethyst cap on the bell-floor row. The vertex '
          'posts run up from the base course and stop at the caps; bell stage as A.'),
    'C': ('Like B, but the 12 posts are pilasters standing one block proud of the wall '
          'on diorite stair corbels, with amethyst caps on their tops, and the bays are '
          'purple glass BLOCKS (deeper colour). An amethyst trim ring runs round the '
          'spire eaves (roof trim). Bell stage as A.'),
    'D': ('Enchanting room and bell stage read as one tall glass lantern: the 12 posts '
          'run unbroken from the enchanting floor to the cornice, purple panes between '
          'them on the enchanting storey, every bay open on the bell stage. Amethyst '
          'trim on the eaves ring and a stud on every step of the 8 spire hip lines; no '
          'post caps.'),
    'E': ('The post rhythm on every storey: 12 diorite posts from the base course to '
          'the cornice; the lower storeys get twin 1 x 2 purple lancets beside each '
          'mid-face post, the enchanting storey full glass bays, the bell stage twin '
          '1 x 4 openings. Amethyst caps only at the top: one block proud of each post in '
          'the cornice row under the eaves.'),
}


def counts(w):
    c = ET.K.count(w)
    return {k: sum(c[n] for n in names) for k, names in
            (('diorite', DIORITE), ('glass', GLASS), ('pane', (ET.PPANE,)),
             ('block', (ET.PGLASS,)), ('amethyst', AMETHYST), ('cluster', CLUSTERS))}


# ---------------------------------------------------------------- labels
def labels(key, info, close=False):
    o = ET.OPTIONS[key]
    vx = X0 + CHAMFER                          # front-left vertex post (x)
    pz = Z0 - 1 if o['pilaster'] else Z0       # front plane of the posts
    sb = info['spire_base']
    labs = [L('Amethyst finial', (XM + 0.5, info['spire_top'] - 0.5, ZM + 0.5), 'right')]
    if o['hips']:
        labs.append(L('Amethyst studs up the 8 spire hip lines', (X0 + 2.5, sb + 1.5, Z0), 'left'))
    else:
        labs.append(L('Octagonal deepslate-tile spire', (XM + 0.5, sb + 6, Z0 + 4), 'left'))
    if o['eaves']:
        labs.append(L('Amethyst roof trim on the eaves', (XM - 2.5, TOP + 1.5, Z0 - 1), 'right'))
    if o['caps'] == 'top':
        labs.append(L('Amethyst post caps in the cornice (top only)',
                      (vx + 0.5, TOP + 0.5, Z0 - 1), 'left'))
    # bell stage
    if o['bell'] == 'arches':
        labs.append(L('Bell stage: diorite arches, amethyst keystone',
                      (XM + 2.5, BY + 2, Z0), 'right'))
    elif o['bell'] == 'open':
        labs.append(L('Open belvedere: every bay open between posts',
                      (XM + 1.5, BY + 2, Z0 + 0.5), 'right'))
        labs.append(L('Posts run unbroken through both stages',
                      (vx + 0.5, BY + 2, Z0), 'left'))
    else:
        labs.append(L('Bell stage: twin openings beside the mid post',
                      (XM + 1.5, BY + 2, Z0 + 0.5), 'right'))
    # enchanting storey
    if o['ench'] == 'windows':
        labs += [L('Enchanting room: 3 x 3 purple glass', (XM + 1.5, EY + 2.5, Z0), 'right'),
                 L('Amethyst sill + clusters', (XM - 0.5, EY + 0.5, Z0), 'left'),
                 L('Purple glass on the chamfers', (X0 + 2.5, EY + 2.3, Z0 + 1), 'left')]
    else:
        gl = 'purple glass blocks' if o['glass'] == 'block' else 'purple glass panes'
        labs.append(L(f'Enchanting storey: {gl} in every bay',
                      (XM + 2, EY + 2, Z0 - (0 if o['glass'] == 'pane' else 0)), 'right'))
        labs.append(L('Purple glass on the chamfer bays', (X0 + 2.5, EY + 1.5, Z0 + 1),
                      'left'))
        if o['pilaster']:
            labs.append(L('Diorite pilasters, 1 block proud', (vx + 0.5, EY + 0.5, pz), 'left'))
            labs.append(L('Diorite stair corbel under each pilaster',
                          (XM + 0.5, ET.floor_y(ENCH) + 0.5, Z0 - 1), 'right'))
        else:
            labs.append(L('Polished diorite post (vertex)', (vx + 0.5, EY + 2, pz), 'left'))
        labs.append(L('Mid-face post', (XM + 0.5, EY + 3, pz), 'right'))
        if o['caps'] == 'ench':
            labs.append(L('Amethyst post caps', (vx + 0.5, CAP_Y + 0.5, pz), 'left'))
    if close:
        labs.append(L('Diorite string course at the floor', (X0, ET.floor_y(ENCH) + 1.5,
                                                             Z0 + CHAMFER + 0.5), 'left'))
        return labs
    # lower storeys
    if o['lower'] == 'twin':
        labs.append(L('Twin purple lancets beside each mid post',
                      (XM - 0.5, ET.walk_y(1) + 1.5, Z0), 'right'))
        labs.append(L('Diorite posts from the base course up', (X0, ET.walk_y(1), ZM + 0.5),
                      'left'))
    else:
        labs.append(L('Purple glass panes, diorite sill + head',
                      (X0, ET.walk_y(1) + 1.5, ZM + 0.5), 'left'))
        top = 'full height' if o['quoins'] == 'top' else 'up to the caps'
        labs.append(L(f'Diorite quoins on the vertices ({top})',
                      (X1 - CHAMFER + 0.5, ET.walk_y(1) + 2, Z0), 'right'))
    labs += [L('Door: diorite jambs, amethyst keystone', (XM + 0.5, ET.walk_y(0) + 1, Z0),
               'right'),
             L('Cobblestone plinth (16 x 16)', (ET.CELL - 1, ET.GROUND + 1.5, 2), 'right')]
    return labs


def cut_labels(key):
    tx, ty, tz = TABLE
    return [
        L('Bell + spruce beam', (XM + 0.5, BY + ARCH_H - 0.5, ZM + 0.5), 'right'),
        L('Bell floor: 2 thick', (X0 + 1.5, ET.BELL_FLOOR + 1, ZM), 'left'),
        L('Purple glass blocks between the posts', (XM + 2, EY + 1, ET.Z1), 'right'),
        L('Diorite post (back mid-face)', (XM + 0.5, EY + 1.5, ET.Z1), 'left'),
        L('Enchanting table', (tx + 0.5, ty + 0.8, tz + 0.5), 'right'),
        L('Bookshelf ring: 15 in all (back half shown)', (tx - 1.5, ty + 2, tz + 1.5),
          'left'),
        L('Amethyst floor inlay', (tx + 1.5, ty, tz + 0.5), 'right'),
        L('Ladder', (LADDER[0] + 0.5, EY + 2, LADDER[1] + 0.9), 'right'),
        L('Enchanting floor: 2 thick', (X0 + 1.5, ET.floor_y(ENCH) + 1, ZM), 'left'),
    ]


# ---------------------------------------------------------------- renders
def tile(w, key, kind):
    os.makedirs(f'{OUT}/_tiles', exist_ok=True)
    tmp = f'{OUT}/_tiles/enchant_{key}_{kind}.png'
    clip = {'y': (CLOSE_Y0, None)} if kind == 'close' else None
    render(w, iso('front-left'), tmp, scale=TILE_SCALE * (2 if kind == 'close' else 1),
           clip=clip)
    im = Image.open(tmp).convert('RGB')
    return im.resize((TILE_W, round(im.height * TILE_W / im.width)), Image.LANCZOS)


def sheet(rows):
    """rows: list of (title, subtitle, full tile, close-up tile)."""
    cols = len(rows)
    full_h = max(r[2].height for r in rows)
    close_h = max(r[3].height for r in rows)
    head_h = 80
    W = 2 * MARGIN + cols * TILE_W + (cols - 1) * GAP
    H = 2 * MARGIN + head_h + TITLE_H + full_h + GAP + close_h + 20
    im = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(im)
    d.text((MARGIN, MARGIN), HEADER, font=font(44), fill=INK)
    for i, (title, sub, full, close) in enumerate(rows):
        x = MARGIN + i * (TILE_W + GAP)
        y = MARGIN + head_h
        d.rounded_rectangle((x - 6, y - 6, x + TILE_W + 6, H - MARGIN + 6), 14,
                            fill=BG, outline=(200, 196, 188), width=2)
        d.text((x + 14, y + 8), title, font=font(34), fill=INK)
        for j, line in enumerate(sub):
            d.text((x + 14, y + 54 + j * 28), line, font=font(22, bold=False), fill=INK)
        im.paste(full, (x, y + TITLE_H + full_h - full.height))   # bottom-aligned
        im.paste(close, (x, y + TITLE_H + full_h + GAP + close_h - close.height))
    path = f'{OUT}/enchant_tower_options_compare.png'
    im.save(path)
    print(f'wrote {path}  {W}x{H}')


def write_md(results):
    base = results[0][3]
    lines = ['# Enchanting bell tower: facade options', '',
             'Scene: `enchant_tower_options.py` (the builder is `enchant_tower.build(option)`; '
             'the treatments are in `enchant_tower.OPTIONS`).',
             "Derek's brief (USER): diorite posts with purple glass in between; amethyst as "
             'post caps, roof trim, or wherever it works. The tower body, 2-thick floors, '
             '6-block storeys, ladder, enchanting room (15 shelves, asserted on every '
             'build) and spire are the same in every option; only the facade changes. '
             'Post positions, glass type and amethyst placements are proposals.', '',
             'Posts: the 8 octagon vertices plus the middle of the 4 flat faces = 12 posts. '
             'Each flat face is then post / 2 glass / post / 2 glass / post, each chamfer '
             'a 2-cell glass bay.', '',
             '## Key block counts (whole module)', '',
             '| Option | Polished diorite (+ stairs, wall) | Purple glass (panes + blocks) '
             '| Amethyst blocks | Amethyst clusters |',
             '|---|---|---|---|---|']
    for key, title, w, c in results:
        dd = c['diorite'] - base['diorite']
        da = c['amethyst'] - base['amethyst']
        sd = '' if key == 'A' else f' ({dd:+d})'
        sa = '' if key == 'A' else f' ({da:+d})'
        lines.append(f"| {title} | {c['diorite']}{sd} | {c['glass']} ({c['pane']} + "
                     f"{c['block']}) | {c['amethyst']}{sa} | {c['cluster']} |")
    lines += ['', 'Diorite includes the shared floor checker, plinth coping, string courses '
              'and spire lucarne sills; amethyst includes the shared floor inlay, ring '
              'corners, door keystone and finial. Differences from A are in brackets.', '',
              '## Options', '']
    for key, title, w, c in results:
        lines += [f'### {title}', '', DESCRIPTIONS[key], '',
                  f'Renders: `enchant_tower_opt{key}_iso.png`, '
                  f'`enchant_tower_opt{key}_closeup.png`.', '']
    lines += ['## Recommendation', '',
              f'**{ET.OPTIONS[BEST]["title"]}.** It is the clearest reading of the brief: the '
              'posts are real pilasters with depth and shadow, the glass between them is the '
              'saturated purple of glass blocks, and the amethyst sits exactly where it was '
              'asked for (12 post caps and one eaves trim ring) while staying an accent. '
              'The rest of the tower keeps the stone body, so the glass crown is the one '
              'feature that stands out. Cutaway: `enchant_tower_opt' + BEST +
              '_cutaway.png`.', '',
              '- B is the lighter, cheaper version of the same idea (flush posts, panes) '
              'if C feels too heavy.',
              '- D is the most dramatic silhouette (a glass lantern under the spire) but '
              'the amethyst hip lines compete with the spire and the open bell stage '
              'has no parapet.',
              '- E gives the most consistent facade but repeats the posts so often that '
              'the enchanting storey stands out less.',
              '- A combination worth trying: C with E\'s twin lancets on the lower storeys.',
              '']
    import enchant_tower_f                 # option F has its own section and scene
    import enchant_tower_g                 # option G: F's body, E's roof
    lines += ['', enchant_tower_f.md_section(), '', enchant_tower_g.md_section()]
    with open(os.path.join(HERE, 'enchant_tower_options.md'), 'w') as f:
        f.write('\n'.join(lines))
    print('wrote enchant_tower_options.md')


def main():
    results, rows = [], []
    for key in ET.SECTION_OPTIONS:         # A-E; F, G render in their own scenes
        o = ET.OPTIONS[key]
        w, info = ET.build(key)
        c = counts(w)
        results.append((key, o['title'], w, c))
        render(w, iso('front-left'), f'{OUT}/enchant_tower_opt{key}_iso.png',
               labels=labels(key, info), title=f'Enchanting bell tower, option {o["title"]}')
        render(w, iso('front-left'), f'{OUT}/enchant_tower_opt{key}_closeup.png',
               labels=labels(key, info, close=True), clip={'y': (CLOSE_Y0, None)},
               title=f'Option {o["title"]}: enchanting storey, bell stage, spire')
        sub = (f"Diorite {c['diorite']}  Purple glass {c['glass']}",
               f"Amethyst {c['amethyst']} blocks, {c['cluster']} clusters")
        rows.append((o['title'], sub, tile(w, key, 'full'), tile(w, key, 'close')))
        if key == BEST:
            render(w, iso('front-left', yaw=ET.CUT_YAW, pitch=ET.CUT_PITCH),
                   f'{OUT}/enchant_tower_opt{key}_cutaway.png', labels=cut_labels(key),
                   clip={'z': (ZM, None), 'y': (ET.floor_y(ENCH), TOP)}, scale=CUT_SCALE,
                   title=f'Option {o["title"]}: cutaway of the enchanting room '
                         '(front half removed)')
    sheet(rows)
    write_md(results)


if __name__ == '__main__':
    main()
