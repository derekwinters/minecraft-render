"""Palespire castle next to its reference picture (a helper, not a site scene).

The reference picture is the user's and is not in the repo, so this script is
not listed in style.toml and CI never runs it. Run it by hand from the repo
root when the reference is at REFERENCE:

    PALESPIRE_COMPARE_OUT=DIR python -m blockrender scenes/palespire/castle/compare_reference.py

It writes three sheets to DIR (default out/_compare, which the docs site ignores):

    palespire_compare_reference.png  the whole reference next to the castle from a
                                     similar camera (front-left, low), both scaled
                                     to one height
    palespire_compare_tower.png      the reference's left tower, the tower's front
                                     elevation and the tower from the reference's
                                     angle, all scaled to the same block height (ground
                                     to the tallest tip), with dashed lines at the
                                     key heights across the picture and the elevation
    palespire_compare_closeup.png    close-ups at one scale (CLOSE_PX per block): the
                                     reference's quatrefoil and left-tower roof next to
                                     the same blocks of the tower's front elevation, and
                                     the roof from the reference's angle

If the reference is missing it says so and exits cleanly.
"""
import os
import sys

from PIL import Image, ImageChops, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import castle as C                                    # noqa: E402
import castle_renders as R                            # noqa: E402  (the renders' look: AO and sky light)
from blockrender import render, iso, ortho            # noqa: E402
from blockrender.render import BG, INK, font          # noqa: E402

REFERENCE = '/mnt/project-files/palespire/reference/reference.png'   # the user's picture (not committed)
CAM_YAW = 39             # ESTIMATE (view only): tan(yaw) = 95 / 119 px, the left tower's side and front faces
CAM_PITCH = 8            # ESTIMATE (view only): the reference is taken from near the ground
TILE_SCALE = 30          # px per block of the renders before scaling
PANEL_H = 1500           # px: every panel is scaled to this height
GAP = 40
MARGIN = 48
TITLE_H = 120
CAPTION_H = 90
# the reference's left tower: crop box, and the pixel rows of the tallest tip's top and the ground line
REF_TOWER_BOX = (20, 153, 300, 736)   # COUNT: finial top at 153 px, plinth foot at 736 px
REF_CASTLE_BOX = (0, 120, 572, 760)
LINE = (200, 40, 40)
# close-ups: REF_PX px per block across and up the reference's left tower (see the style README);
# each close-up is lined up on one point seen in both: the reference pixel and the block point
REF_PX = 10.8            # COUNT: 119 px for the 11-block front face
REF_QUAT = ((195.6, 490.6), (5.5, 22.0))   # COUNT: the quatrefoil's centre (opening 179-212 x 469-513 px)
REF_AXIS_X = 150         # COUNT: the tallest finial's x in the reference (the tower axis, x 5.5)
QUAT_PX = 72             # px per block in the quatrefoil close-ups
CLOSE_PX = 36            # px per block in the roof close-ups
QUAT_BOX = (2, 8, 19, 26)        # blocks x0, x1, y0, y1 (inclusive): the quatrefoil and the inner arch head
ROOF_Y0 = 34             # the roof close-up: everything from the eaves' top row up


def trim(im, bg=BG):
    box = ImageChops.difference(im.convert('RGB'), Image.new('RGB', im.size, bg)).getbbox()
    return im.crop(box) if box else im


def tile(w, cam, out_dir, name, light_world=None):
    path = os.path.join(out_dir, name)
    render(w, cam, path, scale=TILE_SCALE, style=R.style, light_world=light_world)
    im = trim(Image.open(path).convert('RGB'))
    os.remove(path)
    return im


def fit(im, h):
    k = h / im.height
    return im.resize((round(im.width * k), h), Image.LANCZOS)


def sheet(panels, caps, title, lines=None, line_span=0):
    """Panels side by side under a title. lines: [(fraction from the bottom, text)]
    drawn dashed across the first line_span panels."""
    left = MARGIN + (150 if lines else 0)
    W = sum(p.width for p in panels) + GAP * (len(panels) - 1) + left + MARGIN
    H = TITLE_H + PANEL_H + CAPTION_H + MARGIN
    out = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(out)
    d.text((MARGIN, 30), title, fill=INK, font=font(40))
    x = left
    xs = []
    for p, cap in zip(panels, caps):
        out.paste(p, (x, TITLE_H))
        y = TITLE_H + PANEL_H + 14
        for part in cap.split('\n'):
            d.text((x, y), part, fill=INK, font=font(24, bold=False))
            y += 30
        xs.append((x, x + p.width))
        x += p.width + GAP
    if lines:
        x0, x1 = xs[0][0] - 10, xs[line_span - 1][1] + 10
        f = font(22, bold=False)
        for frac, text in lines:
            y = round(TITLE_H + PANEL_H * (1 - frac))
            for sx in range(x0, x1, 16):
                d.line((sx, y, min(sx + 9, x1), y), fill=LINE, width=2)
            tw = d.textlength(text, font=f)
            d.text((x0 - 12 - tw, y - 13), text, fill=LINE, font=f)
    return out


def ref_blocks(ref, anchor, x0, x1, y0, y1, k):
    """The reference over blocks x0..x1, y0..y1 (inclusive) at k px per
    block, lined up by anchor = ((px, py), (block x, block y))."""
    (px, py), (bx, by) = anchor
    box = (round(px + (x0 - bx) * REF_PX), round(py - (y1 + 1 - by) * REF_PX),
           round(px + (x1 + 1 - bx) * REF_PX), round(py - (y0 - by) * REF_PX))
    return ref.crop(box).resize(((x1 - x0 + 1) * k, (y1 - y0 + 1) * k), Image.LANCZOS)


def ren_blocks(w, out_dir, x0, x1, y0, y1, k):
    """The front elevation of blocks x0..x1, y0..y1 (inclusive) at k px per
    block (the blocks must reach every edge of the window)."""
    im = tile(w.clipped(x=(x0, x1), y=(y0, y1)), ortho('front'), out_dir, '_palespire_close.png', light_world=w)
    return im.resize(((x1 - x0 + 1) * k, (y1 - y0 + 1) * k), Image.LANCZOS)


def closeup(ref, wt, t, cam, out_dir):
    """Rows of close-ups at one scale, each with its caption, under a title."""
    qx0, qx1, qy0, qy1 = QUAT_BOX
    top = t['mid_tip']
    roof = wt.clipped(y=(ROOF_Y0, None))
    rx0, rx1 = min(x for (x, _, _), _ in roof.items()), max(x for (x, _, _), _ in roof.items())
    axis = ((REF_AXIS_X, REF_TOWER_BOX[3]), (C.TOWER_W / 2, 0))
    rows = [
        [(ref_blocks(ref, REF_QUAT, qx0, qx1, qy0, qy1, QUAT_PX), 'Reference: quatrefoil and a\nslit window (right)'),
         (ren_blocks(wt, out_dir, qx0, qx1, qy0, qy1, QUAT_PX), f'Render: x {qx0}-{qx1}, y {qy0}-{qy1}; corner\n'
                                                                 'stairs, stair-pair slits by the pilasters (USER)')],
        [(ref_blocks(ref, axis, rx0, rx1, ROOF_Y0, top, CLOSE_PX), f'Reference: left tower roof, y {ROOF_Y0}-{top}\n'
                                                                    '(perspective: both faces show)'),
         (ren_blocks(wt, out_dir, rx0, rx1, ROOF_Y0, top, CLOSE_PX), f'Render: front elevation, y {ROOF_Y0}-{top}'),
         (fit(tile(roof, cam, out_dir, '_palespire_close_angle.png', light_world=wt), (top - ROOF_Y0 + 1) * CLOSE_PX),
          f'Render: the reference\'s angle (yaw {CAM_YAW}, pitch {CAM_PITCH})')],
    ]
    f = font(24, bold=False)
    W = max(sum(p.width for p, _ in r) + GAP * (len(r) - 1) for r in rows) + 2 * MARGIN
    H = TITLE_H + sum(max(p.height for p, _ in r) + CAPTION_H for r in rows) + MARGIN
    out = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(out)
    d.text((MARGIN, 30), f'Palespire close-ups at one scale per row ({QUAT_PX} / {CLOSE_PX} px per block)', fill=INK, font=font(40))
    y = TITLE_H
    for r in rows:
        x = MARGIN
        rh = max(p.height for p, _ in r)
        for p, cap in r:
            out.paste(p, (x, y + rh - p.height))
            cy = y + rh + 12
            for part in cap.split('\n'):
                d.text((x, cy), part, fill=INK, font=f)
                cy += 30
            x += p.width + GAP
        y += rh + CAPTION_H
    return out


def main(out_dir='out/_compare'):
    if not os.path.exists(REFERENCE):
        print(f'reference not found at {REFERENCE}; nothing to compare')
        return 0
    os.makedirs(out_dir, exist_ok=True)
    ref = Image.open(REFERENCE).convert('RGB')
    cam = iso('front-left', yaw=CAM_YAW, pitch=CAM_PITCH)

    # the whole castle
    w, info = C.build_castle(with_ground=False)
    ren = tile(w, cam, out_dir, '_palespire_compare_tile.png')
    panels = [fit(ref.crop(REF_CASTLE_BOX), PANEL_H), fit(ren, PANEL_H)]
    caps = ['Reference (perspective, low evening sun)',
            f'Render: front-left, yaw {CAM_YAW}, pitch {CAM_PITCH} (axonometric, no perspective)']
    s = sheet(panels, caps, 'Palespire: the reference picture and the render')
    path = os.path.join(out_dir, 'palespire_compare_reference.png')
    s.save(path)
    print(f'wrote {path}  {s.width}x{s.height}')

    # the tower, at one block height
    wt, it = C.build_single_tower(with_ground=False)
    t = it['tower']
    rows = t['mid_tip'] + 1                         # y 0 .. tip, inclusive
    elev = tile(wt, ortho('front'), out_dir, '_palespire_compare_front.png')
    angle = tile(wt, cam, out_dir, '_palespire_compare_angle.png')
    ref_t = ref.crop(REF_TOWER_BOX)
    px = (REF_TOWER_BOX[3] - REF_TOWER_BOX[1]) / rows
    panels = [fit(ref_t, PANEL_H), fit(elev, PANEL_H), fit(angle, PANEL_H)]
    caps = [f'Reference, left tower: ground to tip {REF_TOWER_BOX[3] - REF_TOWER_BOX[1]} px\n'
            f'= {rows} rows at {px:.1f} px per block',
            f'Render: front elevation, y 0 to {t["mid_tip"]}\n(lines: the render\'s heights)',
            f'Render: the reference\'s angle\n(yaw {CAM_YAW}, pitch {CAM_PITCH})']
    marks = [(C.PLINTH_H, 'plinth top'), (C.LANCET_Y[0], 'lancets'), (C.LANCET_Y[1] + 1, 'lancet tops'),
             (C.QUATREFOIL_Y, 'quatrefoil'), (C.ARCH_SPRING + 4, 'arch apex'),
             (C.BELFRY_Y0 - C.CORBEL_ROWS, 'corbel foot'), (C.BELFRY_Y0, 'turret base'),
             (C.EAVE_Y, 'eaves'), (t['corner_tip'] + 1, 'corner tips'),
             (t['central_tip'] + 1, 'central tips'), (rows, 'tallest tip')]
    lines = [(y / rows, f'{text} y{y}') for y, text in marks]
    s = sheet(panels, caps, 'Palespire tower against the reference, at the same block height',
              lines=lines, line_span=2)
    path = os.path.join(out_dir, 'palespire_compare_tower.png')
    s.save(path)
    print(f'wrote {path}  {s.width}x{s.height}')

    # close-ups of the quatrefoil and the roof
    s = closeup(ref, wt, t, cam, out_dir)
    path = os.path.join(out_dir, 'palespire_compare_closeup.png')
    s.save(path)
    print(f'wrote {path}  {s.width}x{s.height}')
    return 0


if __name__ == '__main__':
    main(os.environ.get('PALESPIRE_COMPARE_OUT', 'out/_compare'))
