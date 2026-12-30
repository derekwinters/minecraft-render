"""Cloudreach: shared helpers for the detailed Needlecrown Grand buildings.

The user asked for "more accurate renders for needlecrown now with actual
building designs. Start small just make some renders of small buildings to
get the design more fleshed out." Each building here is a module rendered on
its own at block scale, in the Needlecrown Grand look; the city does not use
them yet. Materials come from needlecrown_grand/needlecrown_grand.py so the
two stay in step.

Local coordinates per building: x left to right across the front, y up,
z into the building; z = 0 is the front wall, the terrace paving is at
y = 0 (walking surface y = 1) and the building's floors sit on it.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

import citykit as K                     # noqa: E402
from blockrender import World, render, iso, ortho  # noqa: E402

CITY = K.load_concept('needlecrown_grand')

# ------------------------------------------------------------------ materials (from the city module)
WALL, TRIM, PAVE = CITY.WALL, CITY.TRIM, CITY.PAVE                  # polished andesite, stone bricks, smooth stone
ROOF, ROOF_CAP = CITY.ROOF, CITY.ROOF_CAP                           # purple concrete stairs, amethyst ridge
GLASS, GOLD, PARAPET = CITY.GLASS, CITY.GOLD, CITY.PARAPET          # purple stained glass, gold, stone brick wall
CORBEL_BAND = CITY.CORBEL_BAND                                      # chiseled stone bricks
PANE = 'purple_stained_glass_pane'
TRIM_STAIRS, TRIM_SLAB = 'stone_brick_stairs', 'stone_brick_slab'
WOOD, WOOD_STAIRS, WOOD_SLAB = 'spruce_planks', 'spruce_stairs', 'spruce_slab'
DOOR, HATCH, FENCE = 'spruce_door', 'spruce_trapdoor', 'spruce_fence'
CHERRY_LOG, CHERRY_LEAVES = 'cherry_log', 'cherry_leaves'

MARGIN = 2               # paving round each building, blocks (ESTIMATE)
SHEET_SCALE = 22         # px per block on the overview sheet (keeps it over 1600 px wide)


def paving(w, x0, z0, x1, z1, block=PAVE):
    """The terrace floor round a building: one layer at y = 0."""
    w.fill(x0 - MARGIN, 0, z0 - MARGIN, x1 + MARGIN, 0, z1 + MARGIN, block)


def walls(w, x0, y0, z0, x1, y1, z1, block):
    """Four walls of a box, no floor or ceiling (World.hollow closes the box)."""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            w.put(x, y, z0, block)
            w.put(x, y, z1, block)
        for z in range(z0, z1 + 1):
            w.put(x0, y, z, block)
            w.put(x1, y, z, block)


def door(w, x, y, z, facing):
    w.put(x, y, z, DOOR, facing=facing, half='lower')
    w.put(x, y + 1, z, DOOR, facing=facing, half='upper')


def pane(w, x, y, z, axis):
    w.put(x, y, z, PANE, axis=axis)


def window(w, x, y0, z, h, axis, outward, sill=True, lintel=True):
    """A 1-wide window of purple glass panes h tall in a wall, with a chiseled lintel and an
    upside-down stair sill sticking out on the `outward` side ('-z', '+x', ...)."""
    for y in range(y0, y0 + h):
        pane(w, x, y, z, axis)
    if lintel:
        w.put(x, y0 + h, z, CORBEL_BAND)
    if sill:
        dx, dz = {'-z': (0, -1), '+z': (0, 1), '-x': (-1, 0), '+x': (1, 0)}[outward]
        w.put(x + dx, y0 - 1, z + dz, TRIM_STAIRS, facing={'-z': '+z', '+z': '-z', '-x': '+x', '+x': '-x'}[outward],
              half='top')


def gable_roof_z(w, x0, x1, z0, z1, y, over=1, cap=ROOF_CAP):
    """A gable roof of purple stairs over x0..x1, its ridge running along z (z0..z1), eaves at
    height y, overhanging `over` blocks all round. Returns the ridge's y."""
    left, right, k = x0 - over, x1 + over, 0
    while left + k < right - k:
        for z in range(z0 - over, z1 + over + 1):
            w.put(left + k, y + k, z, ROOF, facing='+x')
            w.put(right - k, y + k, z, ROOF, facing='-x')
        k += 1
    if left + k == right - k:
        for z in range(z0 - over, z1 + over + 1):
            w.put(left + k, y + k, z, cap)
    return y + k


def gable_roof_x(w, x0, x1, z0, z1, y, over=1, cap=ROOF_CAP):
    """As gable_roof_z with the ridge running along x."""
    front, back, k = z0 - over, z1 + over, 0
    while front + k < back - k:
        for x in range(x0 - over, x1 + over + 1):
            w.put(x, y + k, front + k, ROOF, facing='+z')
            w.put(x, y + k, back - k, ROOF, facing='-z')
        k += 1
    if front + k == back - k:
        for x in range(x0 - over, x1 + over + 1):
            w.put(x, y + k, front + k, cap)
    return y + k


def gable_fill_z(w, x0, x1, z, y, block=WALL):
    """Fill the triangular gable end at wall plane z under a gable_roof_z with eaves at y."""
    k = 0
    while x0 + k <= x1 - k:
        for x in range(x0 + k, x1 - k + 1):
            w.put(x, y + k, z, block)
        k += 1


def gable_fill_x(w, z0, z1, x, y, block=WALL):
    k = 0
    while z0 + k <= z1 - k:
        for z in range(z0 + k, z1 - k + 1):
            w.put(x, y + k, z, block)
        k += 1


def table(w, x, y, z):
    """A small table: a fence post under a spruce slab."""
    w.put(x, y, z, FENCE)
    w.put(x, y + 1, z, WOOD_SLAB)


def bed(w, x, y, z, facing):
    """A bed: foot at (x, y, z), head one block toward `facing`."""
    dx, dz = {'-z': (0, -1), '+z': (0, 1), '-x': (-1, 0), '+x': (1, 0)}[facing]
    w.put(x, y, z, 'red_bed', facing=facing, part='foot')
    w.put(x + dx, y, z + dz, 'red_bed', facing=facing, part='head')


def cherry_tree(w, x, y, z, h=5, r=2.5):
    for k in range(h):
        w.put(x, y + k, z, CHERRY_LOG)
    for dy in range(-1, 2):
        rr = r - abs(dy) * 0.8
        for dx in range(-3, 4):
            for dz in range(-3, 4):
                if math.hypot(dx, dz) <= rr and (dx, dz) != (0, 0) or dy == 1 and (dx, dz) == (0, 0):
                    w.put(x + dx, y + h - 1 + dy, z + dz, CHERRY_LEAVES)


def views(slug, name, w, size, labels, cut, plan_y, notes):
    """The five views of a single building, in the repo's single-building set:
    labelled iso from the front-left, iso from the back-right, front elevation with a ruler,
    a plan cut at plan_y, and a cutaway with the front half removed (clip `cut`).
    size = (x0, x1, z0, z1, top) of the building; labels: {'iso': [...], 'back': [...],
    'front': [...], 'plan': [...], 'cutaway': [...]}."""
    out = f'out/cloudreach_needlecrown_{slug}'
    title = f'Cloudreach, Needlecrown Grand building: {name}'
    render(w, iso('front-left'), f'{out}_iso.png', title=f'{title}, from the front-left', note=notes['iso'],
           labels=labels['iso'], min_long_side=2000, refine=True)
    render(w, iso('back-right'), f'{out}_iso_back.png', title=f'{title}, from the back-right', note=notes['back'],
           labels=labels['back'], min_long_side=2000, refine=True)
    render(w, ortho('front'), f'{out}_front.png', title=f'{title}, front elevation', ruler=True,
           ruler_vtitle='blocks above the terrace floor', ruler_htitle='blocks', note=notes['front'],
           labels=labels['front'], min_long_side=1800)
    render(w, ortho('top'), f'{out}_plan.png', clip={'y': (None, plan_y)},
           title=f'{title}, plan cut at {plan_y} blocks up', ruler=True, ruler_htitle='blocks',
           note=notes['plan'], labels=labels['plan'], min_long_side=1800)
    render(w, iso('front-left'), f'{out}_cutaway.png', clip=cut, title=f'{title}, cutaway', note=notes['cutaway'],
           labels=labels['cutaway'], min_long_side=2000, refine=True)
    print(f'{name}: {len(w.blocks)} blocks, footprint {size[1] - size[0] + 1} x {size[3] - size[2] + 1}, '
          f'top {size[4]} blocks above the terrace floor')


def sheet(entries, out, tiles_dir, title, footer):
    """Render each (slug, name, line, World) from the front-left at SHEET_SCALE, align them on
    their terrace floor's front-left corner (0, 0, 0) and lay them out in a row."""
    from PIL import Image, ImageChops, ImageDraw
    from blockrender.render import BG, INK, font
    os.makedirs(tiles_dir, exist_ok=True)
    tiles = []
    for slug, name, line, w in entries:
        path = f'{tiles_dir}/{slug}.png'
        anchor = []
        render(w, iso('front-left'), path, scale=SHEET_SCALE,
               overlay=lambda canvas, to_canvas: anchor.append(to_canvas((0, 0, 0))))
        im = Image.open(path).convert('RGB')
        b = ImageChops.difference(im, Image.new('RGB', im.size, BG)).getbbox()
        tiles.append((im.crop(b), name, line, (anchor[0][0] - b[0], anchor[0][1] - b[1])))
    pad, margin, head, cap = 40, 44, 120, 150
    floor = max(t[0].height - t[3][1] for t in tiles)          # below the anchor
    above = max(t[3][1] for t in tiles)
    W = int(2 * margin + sum(t[0].width + 2 * pad for t in tiles))
    probe = ImageDraw.Draw(Image.new('RGB', (10, 10)))
    foot = K.wrap_text(probe, footer, font(22), W - 2 * margin)
    H = int(2 * margin + head + cap + above + floor + 40 + 30 * len(foot))
    sheet_im = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(sheet_im)
    d.text((margin, margin), title, font=font(48), fill=INK)
    d.text((margin, margin + 62), f'Same camera and scale for all ({SHEET_SCALE} px a block).', font=font(28),
           fill=INK)
    x = margin
    base = margin + head + cap + above
    for im, name, line, (ax, ay) in tiles:
        tw = im.width + 2 * pad
        d.text((x + 10, margin + head + 10), name, font=font(36), fill=INK)
        for k, ln in enumerate(K.wrap_text(d, line, font(22), max(tw - 20, 300))):
            d.text((x + 10, margin + head + 60 + 28 * k), ln, font=font(22), fill=INK)
        sheet_im.paste(im, (int(x + pad), int(base - ay)))
        x += tw
    for k, ln in enumerate(foot):
        d.text((margin, H - margin - 30 * (len(foot) - k)), ln, font=font(22), fill=INK)
    sheet_im.save(out)
    print(f'wrote {out}  {W}x{H}')
