"""Ward keep, 75-block variant: the 100-block keep scaled down to 75, plus a
same-scale comparison of the two.

    python -m blockrender scenes/greymantle/ward-keep/keep75_concept.py

    out/ward_keep75_iso.png      the 75 keep on its 32 x 32 plot, from the front-left
    out/ward_keep75_front.png    front elevation with a height ruler
    out/ward_keep75_section.png  section through the middle: storeys and windows
    out/ward_keep_100_vs_75.png  the 100 and the 75 side by side at one scale
                                 (front elevations and an iso pair; tiles in
                                 out/_ward_keep_100_vs_75/)

Same keep as keep_concept.py (plot, 24 x 24 base, ward stone palette and
detailing, 12-tall storeys, 2-per-side setbacks, Gothic windows, gatehouse,
spire and beacon); only the height plan differs: all three setbacks and the
same 12-row pyramid stay, the middle and upper shafts drop to one storey each
and the spire drum shortens so the beacon's top lands at 75. Every other
number, and its source tag, is in keep_concept.py.

Concept renders only: no plans, cutaway or 3D files (keep_export.py is the 100).
"""
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import keep_concept as K                                        # noqa: E402
from blockrender import World, render, iso, ortho, L            # noqa: E402
from blockrender.render import BG, INK, font                    # noqa: E402

# ---------------------------------------------------------------- height plan
TOTAL_HEIGHT = 75       # USER: ground to the top of the beacon, spire included
TIER_HEIGHTS = (24, 12, 12)   # ESTIMATE (the user's proposed scaling): base 24 (2 storeys),
                        # middle and upper shafts 12 (1 storey each); shaft rows y 0..47
PYR_ROWS = 12           # COUNT: the 100's pyramid unchanged (4 rings of 3 rows)
SPIRE_DRUM = TOTAL_HEIGHT - 2 - PYR_ROWS - sum(TIER_HEIGHTS)   # COUNT: 13 (y 48..60), was 14;
                        # the 2 is the iron layer and the beacon row
BELFRY_H = 7            # ESTIMATE: belfry openings y 50..56 (was 8), one shorter with the drum
assert SPIRE_DRUM == 13

KEEP75 = K.Keep(TOTAL_HEIGHT, TIER_HEIGHTS, SPIRE_DRUM, BELFRY_H)
assert KEEP75.pyr_steep * KEEP75.pyr_rings == PYR_ROWS and KEEP75.storeys == 4

# ---------------------------------------------------------------- comparison (view only)
GAP_X = K.PLOT + 2 * K.CONTEXT   # COUNT: front pair: the 75 sits 36 to the right, gravel
                                 # strips touching
ISO_GAP_X = 48          # ESTIMATE (view only): iso pair: far enough apart that the 100 does
                        # not hide the 75 from the front-left
SCALE_CMP_FRONT = 15    # ESTIMATE (view only): px per block, both front elevations
SCALE_CMP_ISO = 13      # ESTIMATE (view only): px per block, both iso views
CMP_GAP = 40            # ESTIMATE (view only): px between the two tiles
CMP_MARGIN = 40         # ESTIMATE (view only)
CMP_HEAD = 90           # ESTIMATE (view only): header band
CMP_TILES = os.path.join(K.OUT, '_ward_keep_100_vs_75')


def side_by_side(builds, gap):
    """One World with the keeps in a row, gap apart along x (the first at x 0)."""
    w = World()
    for i, wk in enumerate(builds):
        dx = i * gap
        for (x, y, z), b in wk.items():
            w.blocks[(x + dx, y, z)] = b
    return w


def deck_labels(kp, dx, side):
    """A label per setback walk (and the beacon top) of keep kp shifted dx."""
    labs = []
    for k in range(1, kp.tiers + 1):
        y = kp.spire_y if k == kp.tiers else kp.tier_y0[k]
        x0 = K.tier_box(k - 1, kp)[0]
        x = dx + (x0 + 0.5 if side == 'left' else K.PLOT - x0 - 0.5)
        labs.append(L(f'Setback {k}: walk at y={y}', (x, y + 1.5, x0), side))
    return labs


def comparison():
    os.makedirs(CMP_TILES, exist_ok=True)
    builds = [K.build(kp=kp)[0] for kp in (K.KEEP, KEEP75)]
    w = side_by_side(builds, GAP_X)
    style = K.render_style()
    mid = K.PLOT / 2
    def tops(gap):
        return [L(f'{kp.total_height} blocks', (dx + mid, kp.top_y + 1, mid), side)
                for kp, dx, side in ((K.KEEP, 0, 'left'), (KEEP75, gap, 'right'))]
    front_labels = tops(GAP_X)
    for kp, dx, side in ((K.KEEP, 0, 'left'), (KEEP75, GAP_X, 'right')):
        front_labels += deck_labels(kp, dx, side)
        n = '/'.join(str(h // K.STOREY_H) for h in kp.tier_heights)
        front_labels.append(L(f'{kp.storeys} storeys ({n} per tier)',
                              (dx + mid, K.GATE_TOWER_H + 1, K.X0), side))
    f_path = os.path.join(CMP_TILES, 'front.png')
    i_path = os.path.join(CMP_TILES, 'iso.png')
    render(w, ortho('front'), f_path, style=style, scale=SCALE_CMP_FRONT,
           ruler=True, grid=True, ruler_vtitle='height above ground',
           title='Front elevations, same scale', labels=front_labels)
    render(side_by_side(builds, ISO_GAP_X), iso('front-left', yaw=K.ISO_YAW, pitch=K.ISO_PITCH),
           i_path, style=style, scale=SCALE_CMP_ISO,
           guides=K.plot_guides() + K.plot_guides(ISO_GAP_X),
           title='From the front-left, same scale', labels=tops(ISO_GAP_X))
    tiles = [Image.open(p).convert('RGB') for p in (f_path, i_path)]
    W = 2 * CMP_MARGIN + sum(t.width for t in tiles) + CMP_GAP
    H = 2 * CMP_MARGIN + CMP_HEAD + max(t.height for t in tiles)
    sheet = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(sheet)
    d.text((CMP_MARGIN, CMP_MARGIN),
           f'Ward keep: {K.KEEP.total_height} blocks vs {KEEP75.total_height} blocks '
           f'(tiers {" / ".join(map(str, K.KEEP.tier_heights))} vs '
           f'{" / ".join(map(str, KEEP75.tier_heights))}, same spire pyramid)',
           font=font(44), fill=INK)
    x = CMP_MARGIN
    for t in tiles:                               # bottom-aligned: the ground lines up
        sheet.paste(t, (x, H - CMP_MARGIN - t.height))
        x += t.width + CMP_GAP
    path = os.path.join(K.OUT, 'ward_keep_100_vs_75.png')
    sheet.save(path)
    print(f'wrote {path}  {W}x{H}')


if __name__ == '__main__':
    K.views(KEEP75, prefix='ward_keep75', name='Ward keep, 75 variant')
    comparison()
