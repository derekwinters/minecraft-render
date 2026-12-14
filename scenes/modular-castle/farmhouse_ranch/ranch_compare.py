"""Side-by-side sheets: the current farmhouse (castlekit form farmhouse_keeper, as
farmhouse_spec.py builds it) vs ranch Concept A vs brick ranch Concept B vs the
story-and-a-half Concept C, each rendered with the same camera at the same scale, with a
title and a caption per tile.

    python -m blockrender scenes/modular-castle/farmhouse_ranch/ranch_compare.py

    out/ranch_compare_iso.png     front (north-west) and back (south-east) isometric rows
    out/ranch_compare_plans.png   main-level plans, basement plans, and the upper floors of
                                  the two-storey designs (the current one and Concept C)
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import ranch_kit as K                                    # noqa: E402
import concept_a                                         # noqa: E402
import concept_b                                         # noqa: E402
import concept_c                                         # noqa: E402
import farmhouse_export as FE                            # noqa: E402  (the current farmhouse)
from PIL import Image, ImageDraw                        # noqa: E402
from blockrender import render, iso, ortho              # noqa: E402
from blockrender.render import BG, INK, font            # noqa: E402

OUT = 'out'
TILE_ISO_SCALE = 30          # ESTIMATE (view only): px per block, every iso tile (same for all)
TILE_PLAN_SCALE = 34         # ESTIMATE (view only): px per block, every plan tile (same for all)
YAW = 35                     # ESTIMATE (view only): as the concept views
MARGIN, GAP, HEAD, TITLE_H, CAP_H = 40, 28, 90, 56, 96   # ESTIMATE (layout only, px)


def current():
    wd = FE.with_chunk(None)
    w, mine, info, b = FE.build(wd)
    f = info['local']
    n = len(mine)
    cap = [f'12 x 12, two storeys + basement, ridge Y {wd.dy() + wd.g + f["ridge"] - 1}; {n} blocks',
           'Stone bricks, cobblestone base, deepslate-tile roof; beds upstairs']
    return dict(world=FE.sub(w, mine), g=wd.g, main='ground floor',
                main_y=1, base_y=f['basement'] + 1, upper_y=f['f1'] + 3, cap=cap,
                title='Current farmhouse (PR 21)')


def ranch(mod, cap2):
    w, wd, c, info, mine = K.assemble(mod.build)
    fx0, fx1, fz0, fz1 = info['footprint']
    storeys = 'story-and-a-half' if 'up' in info else 'one storey'
    cap = [f'{fx1 - fx0 + 1} x {fz1 - fz0 + 1} incl. porch, {storeys} + basement, ridge Y '
           f'{wd.dy() + wd.g + info["ridge"] - 1}; {len(mine)} blocks', cap2]
    d = dict(world=K.sub(w, mine), g=wd.g, main='main level',
             main_y=K.FLOOR + 1, base_y=K.B + 1, cap=cap, title=info['title'])
    if 'up' in info:
        d['upper_y'] = info['up'] + 1
    return d


def tile(d, cam, path, scale, clip=None):
    render(d['world'], cam, path, scale=scale, clip=clip, min_long_side=0)
    return Image.open(path).convert('RGB')


def sheet(rows, header, path):
    """rows: [(row label, [(title, caption lines, image)])]."""
    cols = max(len(r[1]) for r in rows)
    m = ImageDraw.Draw(Image.new('RGB', (1, 1)))
    tw = max([im.width for _, r in rows for _, _, im in r]
             + [m.textlength(t, font=font(32)) + 28 for _, r in rows for t, _, _ in r]
             + [m.textlength(c, font=font(24, bold=False)) + 28 for _, r in rows
                for _, cap, _ in r for c in cap])
    tw = int(tw)
    rh = [max(im.height for _, _, im in r) + TITLE_H + CAP_H for _, r in rows]
    W = 2 * MARGIN + cols * tw + (cols - 1) * GAP
    H = 2 * MARGIN + HEAD + sum(rh) + GAP * len(rows) + 50 * len(rows)
    out = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(out)
    d.text((MARGIN, MARGIN), header, font=font(44), fill=INK)
    y = MARGIN + HEAD
    for (label, r), h in zip(rows, rh):
        d.text((MARGIN, y), label, font=font(34), fill=INK)
        y += 50
        for i, (title, cap, im) in enumerate(r):
            x = MARGIN + i * (tw + GAP)
            d.rounded_rectangle((x - 6, y - 6, x + tw + 6, y + h + 6), 14, fill=BG,
                                outline=(200, 196, 188), width=2)
            d.text((x + 14, y + 10), title, font=font(32), fill=INK)
            out.paste(im, (x + (tw - im.width) // 2, y + TITLE_H + (h - TITLE_H - CAP_H - im.height)))
            for k, line in enumerate(cap):
                d.text((x + 14, y + h - CAP_H + 8 + k * 38), line, font=font(24, bold=False), fill=INK)
        y += h + GAP
    out.save(path)
    print(f'wrote {path}  {W}x{H}')


def main():
    os.makedirs(f'{OUT}/_ranch_tiles', exist_ok=True)
    cur = current()
    a = ranch(concept_a, 'Birch planks, dark-oak posts, spruce-slab roof, brick chimney')
    b = ranch(concept_b, 'Red-brick walls, acacia timber, dark-oak roof')
    c = ranch(concept_c, 'Calcite walls, stripped-oak frame, cherry roof; beds upstairs')
    items = [('cur', cur), ('a', a), ('b', b), ('c', c)]
    t = f'{OUT}/_ranch_tiles'
    front = [(d['title'], d['cap'], tile(d, iso('front-left', yaw=YAW), f'{t}/{k}_front.png',
                                         TILE_ISO_SCALE)) for k, d in items]
    back = [(d['title'], d['cap'], tile(d, iso('back-right', yaw=YAW), f'{t}/{k}_back.png',
                                        TILE_ISO_SCALE)) for k, d in items]
    sheet([('Front (north) and west side, same camera and scale', front),
           ('Back (south) and east side', back)],
          'Farmhouse: current design vs ranch A vs brick ranch B vs story-and-a-half C',
          f'{OUT}/ranch_compare_iso.png')
    mains = [(f'{d["title"]}: {d["main"]}', d['cap'], tile(
        d, ortho('top'), f'{t}/{k}_main.png', TILE_PLAN_SCALE,
        clip={'y': (None, d['g'] + d['main_y'])})) for k, d in items]
    bases = [(f'{d["title"]}: basement', ['All the storage, reached by stairs (no ladders)'],
              tile(d, ortho('top'), f'{t}/{k}_base.png', TILE_PLAN_SCALE,
                   clip={'y': (None, d['g'] + d['base_y'])})) for k, d in items]
    upper = [(f'{cur["title"]}: upper floor', ['Three beds (keeper\'s room, guest room)'],
              tile(cur, ortho('top'), f'{t}/cur_upper.png', TILE_PLAN_SCALE,
                   clip={'y': (None, cur['g'] + cur['upper_y'])})),
             (f'{c["title"]}: upper floor', ['Three beds (master bedroom, guest room)'],
              tile(c, ortho('top'), f'{t}/c_upper.png', TILE_PLAN_SCALE,
                   clip={'y': (None, c['g'] + c['upper_y'])}))]
    sheet([('Main level plans (walls cut 2 high; front = north at the bottom)', mains),
           ('Basement plans (all storage)', bases),
           ('Upper floors with the beds: the current farmhouse and Concept C (the ranches have one level)',
            upper)],
          'Farmhouse plans: current design vs ranch A vs brick ranch B vs story-and-a-half C (same scale)',
          f'{OUT}/ranch_compare_plans.png')


if __name__ == '__main__':
    main()
