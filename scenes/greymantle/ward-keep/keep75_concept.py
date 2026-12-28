"""Ward keep, 75-block variant: two 24-tall tiers under a bigger spire, plus a
same-scale comparison with the 100.

    python -m blockrender scenes/greymantle/ward-keep/keep75_concept.py

    out/ward_keep75_iso.png      the 75 keep on its 32 x 32 plot, from the front-left
    out/ward_keep75_front.png    front elevation with a height ruler
    out/ward_keep75_section.png  section through the middle: storeys and windows
    out/ward_keep_100_vs_75.png  the 100 and the 75 side by side at one scale
                                 (front elevations and an iso row; tiles in
                                 out/_ward_keep_100_vs_75/; left out with
                                 --no-compare, as the docs site renders it)

Same keep as keep_concept.py (plot, 24 x 24 base, ward stone palette and
detailing, 12-tall storeys, 2-per-side setback, Gothic windows, arrow slits,
gatehouse, parapets, spire and beacon). The height plan follows the user's
question "what if 75 block was just two stacks instead of 3 and kept the 24
height": two 24-tall tiers (base 24 x 24, upper shaft 20 x 20), four storeys.
With two sections the steeple needs to be bigger (USER), so the spire drum is
16 x 16 (the 100's is 12 x 12), one more 2-per-side setback from the 20 x 20
deck like the others, 13 rows (y 48..60) with paired belfry openings on each
face; the pyramid rises in six 2-row rings (16, 14, 12, 10, 8, 6; y 61..72) to
the same 4 x 4 iron layer (y 73) and 2 x 2 beacons (y 74), top at 75. Every
other number, and its source tag, is in keep_concept.py. A three-tier 75
(tiers 24 / 12 / 12, the 100's spire) was tried and not chosen.

Concept renders only: no plans, cutaway or 3D files (keep_export.py is the 100).
"""
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import keep_concept as K                                        # noqa: E402
from blockrender import render, iso, ortho, L                   # noqa: E402
from blockrender.render import BG, INK, font                    # noqa: E402

# ---------------------------------------------------------------- height plan
TOTAL_HEIGHT = 75       # USER: ground to the top of the beacon, spire included
TIER_HEIGHTS = (24, 24)  # USER: "two stacks instead of 3 and kept the 24 height": base
                        # y 0..23, upper shaft y 24..47, 2 storeys each
SPIRE_W = 16            # ESTIMATE for the USER's "with two sections the steeple needs to be
                        # bigger" (was 12): the drum steps in SETBACK_STEP (2) per side from
                        # the 20 x 20 deck, as every other setback
SPIRE_INSET = (K.BASE - SPIRE_W) // 2   # COUNT: 4 per side from the base (the default for
                        # two tiers), so the walk round the drum is 1 row inside the parapet,
                        # as on the other setbacks
PYR_RINGS = (SPIRE_W - K.SPIRE_TIP) // 2   # COUNT: 6 rings, 16, 14, 12, 10, 8, 6 wide
PYR_STEEP = 2           # ESTIMATE: 2 rows per ring (the other keeps have 3), so the pyramid
                        # stays 12 rows and the drum keeps its 13; 3 per ring would need 18
PYR_ROWS = PYR_RINGS * PYR_STEEP   # COUNT: 12 (y 61..72)
SPIRE_DRUM = TOTAL_HEIGHT - 2 - PYR_ROWS - sum(TIER_HEIGHTS)   # COUNT: 13 (y 48..60); the 2
                        # is the iron layer (y 73) and the beacon row (y 74)
BELFRY_H = 7            # ESTIMATE: belfry openings y 50..56 (the 100's are 8 on a 14-row drum)
BELFRY_COLS = (4, 5, 10, 11)   # ESTIMATE: paired 2-wide openings on each 16-wide drum face
                        # (columns from the face's left corner): 4-wide piers at the
                        # corners (with the dark corner column) and between the pair
WIN_TIERS = (1,)        # ESTIMATE: Gothic windows in the upper shaft; the base keeps its slits
assert SPIRE_DRUM == 13 and PYR_RINGS == 6

KEEP75 = K.Keep(TOTAL_HEIGHT, TIER_HEIGHTS, SPIRE_DRUM, BELFRY_H,
                   spire_inset=SPIRE_INSET, win_tiers=WIN_TIERS, belfry_cols=BELFRY_COLS)
assert KEEP75.spire_w == SPIRE_W and KEEP75.storeys == 4
assert all(h % K.STOREY_H == 0 for h in KEEP75.tier_heights)   # whole storeys
assert (KEEP75.pyr_rings, KEEP75.pyr_steep) == (PYR_RINGS, PYR_STEEP)
assert (KEEP75.spire_y, KEEP75.pyr_y, KEEP75.iron_y, KEEP75.top_y) == (48, 61, 73, 74)
assert KEEP75.top_y + 1 == TOTAL_HEIGHT == 75
DRUM_STEP = SPIRE_INSET - (KEEP75.tiers - 1) * K.SETBACK_STEP   # COUNT: 2
assert DRUM_STEP == K.SETBACK_STEP
PREFIX = 'ward_keep75'
NAME = 'Ward keep, 75 variant'

# ---------------------------------------------------------------- comparison (view only)
SCALE_CMP_FRONT = 15    # ESTIMATE (view only): px per block, both front elevations
SCALE_CMP_ISO = 13      # ESTIMATE (view only): px per block, both iso views
CMP_GAP = 40            # ESTIMATE (view only): px between tiles
CMP_ROW_GAP = 50        # ESTIMATE (view only): px between the front row and the iso row
CMP_MARGIN = 40         # ESTIMATE (view only)
CMP_HEAD = 90           # ESTIMATE (view only): header band
CMP_TILES = os.path.join(K.OUT, '_ward_keep_100_vs_75')
CMP_KEEPS = ((K.KEEP, '100 blocks', 'k100'), (KEEP75, '75 blocks', 'k75'))


def views(kp=KEEP75, prefix=PREFIX, name=NAME):
    """The three views of the two-tier keep: out/<prefix>_iso/_front/_section.png."""
    assert kp.tiers == 2, 'the labels name two tiers'
    os.makedirs(K.OUT, exist_ok=True)
    w, info = K.build(kp=kp)
    gx0, gx1, ax0, ax1 = info['gate']
    sx0, sx1, ta, tb, bo = info['spire']
    style = K.render_style()
    note = (f'{len(w)} blocks; plot {K.PLOT} x {K.PLOT} (2 x 2 plots), base {K.BASE} x {K.BASE} '
            f'centred, {K.RING}-block free ring; tiers {" / ".join(map(str, kp.tier_heights))} tall, '
            f'setbacks in {K.SETBACK_STEP} per side, spire drum {kp.spire_w} x {kp.spire_w}; '
            f'top of the beacon {kp.total_height} above the ground; storeys {K.STOREY_H} floor to '
            f'floor ({K.FLOOR_T}-thick slabs, {K.CLEAR_H} clear). Concept: no furnishings')
    t0, t1 = (K.tier_box(k, kp) for k in range(2))
    h1 = kp.tier_heights[1]
    mid = K.PLOT / 2
    common = [
        L(f'Beacon: {K.BEACON} x {K.BEACON} beacons on {K.SPIRE_TIP} x {K.SPIRE_TIP} iron, '
          f'top y={kp.total_height}', (bo + 1, kp.top_y + 1, bo + 1), 'right'),
        L(f'Spire: deepslate tiles, {kp.spire_w} wide, {kp.pyr_rings} rings of {kp.pyr_steep} rows, '
          f'y {kp.pyr_y}..{kp.iron_y - 1}', (mid, kp.pyr_y + 6, sx0 + 3), 'right'),
        L(f'Spire drum {kp.spire_w} x {kp.spire_w}, y {kp.spire_y}..{kp.pyr_y - 1}: '
          f'paired belfry openings, {kp.belfry_h} tall',
          (sx0 + BELFRY_COLS[-1] + 0.5, kp.spire_y + 5, sx0), 'right'),
        L(f'Setback 2, y={kp.spire_y}: walk round the spire, drum in {DRUM_STEP} per side',
          (t1[0] + 2.5, kp.spire_y + 1.5, t1[2]), 'left'),
        L(f'Upper shaft {t1[1] - t1[0] + 1} x {t1[1] - t1[0] + 1}, y {t1[4]}..{t1[5]}: '
          f'{K.storeys_txt(h1 // K.STOREY_H)}, Gothic windows',
          (t1[0] + 5.5, t1[4] + 7, t1[2] + 1), 'left'),
        L(f'Setback 1, y={t1[4]}: in {K.SETBACK_STEP} per side, lantern pinnacles',
          (t0[0] + 0.5, t1[4] + 3, t0[2] + 0.5), 'left'),
        L('String course: diorite band, deepslate-brick edge',
          (t0[1] - 1.5, t0[5] - 0.5, t0[2]), 'right'),
        L('Corner pilasters, diorite quoins', (t0[0] + 0.5, 14, t0[2]), 'left'),
        L('Gate towers flank the arch', (gx0 + 1.5, K.GATE_TOWER_H - 3, K.X0), 'right'),
        L('Gatehouse (ASSUMPTION): portcullis in a diorite arch',
          (mid, 2.5, K.X0 + K.PORTCULLIS_IN + 0.5), 'right'),
    ]
    slit_lab = (f'Base {K.BASE} x {K.BASE}, y 0..{t0[5]}: '
                f'{K.storeys_txt(kp.tier_heights[0] // K.STOREY_H)}, arrow slits')
    iso_labels = common + [
        L(slit_lab, (K.X0, K.SLIT_YS[1] + 1.5, t0[3] - K.SLIT_COLS[0] + 0.5), 'left'),
        L(f'{K.RING}-block free ring inside the plot', (2, 0, 20), 'left'),
        L(f'Plot edge: {K.PLOT} x {K.PLOT} (2 x 2 plots), dashed', (0, 0, 6), 'left'),
        L('Outside the plot (gravel, context)', (K.PLOT + 1, 0, 4), 'right'),
    ]
    render(w, iso('front-left', yaw=K.ISO_YAW, pitch=K.ISO_PITCH), f'{K.OUT}/{prefix}_iso.png',
           style=style, scale=K.SCALE_ISO, guides=K.plot_guides(),
           title=f'{name}: a {kp.total_height}-block keep tower in two tiers on a 2 x 2 plot (concept)',
           note=note, labels=iso_labels)
    front_labels = common + [
        L(slit_lab, (K.X0 + K.SLIT_COLS[0] + 0.5, K.SLIT_YS[2] + 1.5, K.X0), 'left'),
        L(f'{K.RING}-block free ring (left)', (2, -0.5, 0), 'left'),
        L(f'{K.RING}-block free ring (right)', (K.PLOT - 2, -0.5, 0), 'right'),
    ]
    render(w, ortho('front'), f'{K.OUT}/{prefix}_front.png', style=style, scale=K.SCALE_FRONT,
           ruler=True, grid=True, ruler_vtitle='height above ground',
           title=f'{name}: front elevation', note=note, labels=front_labels)
    section(kp, style, prefix, name)


def section(kp, style, prefix, name):
    """Front view of the back half (z >= SECTION_Z): floors cut through, the
    upper shaft's back-wall Gothic windows seen from inside, storey levels."""
    w, info = K.build(shadows=False, kp=kp)
    sx0, sx1, ta, tb, bo = info['spire']
    t0, t1 = (K.tier_box(k, kp) for k in range(2))
    zc = K.SECTION_Z
    labels = []
    n = 0
    for k, t in enumerate((t0, t1)):
        for i, fl in enumerate(K.storey_floors(k, kp)):
            n += 1
            if fl == 0:
                txt = f'Storey 1: floor y=0 (slab below grade), {K.CLEAR_H} clear to y={K.CLEAR_H}'
            else:
                deck = ' (setback deck)' if i == 0 else ''
                txt = f'Storey {n}: floor y={fl}{deck}, slab y {fl - K.FLOOR_T}..{fl - 1}'
            labels.append(L(txt, (t[0] + K.WALL_T + 1.5, fl - 0.5, zc), 'left'))
    assert n == kp.storeys
    labels.append(L(f'Spire walk y={kp.spire_y} on the upper shaft deck, {DRUM_STEP} in to the '
                    f'{kp.spire_w}-wide drum; hollow drum above', (sx0 - 1.5, kp.spire_y - 0.5, zc), 'left'))
    fl, up = K.storey_floors(1, kp)
    wx = t1[1] - K.WIN_COLS[1][0] - 0.5          # the '+z' face runs right to left
    wz = t1[3] - 1
    gy = fl + K.WIN_SILL
    labels += [
        L(f'Gothic window {K.WIN_W} x {K.WIN_H}: glass from {K.WIN_SILL} above the floor (y {gy})',
          (wx, gy + 1.5, wz), 'right'),
        L(f'Point: diorite stairs at y {gy + K.WIN_H} (glass behind), keystone '
          f'y {gy + K.WIN_H + 1}; head {K.WIN_REACH} above the sill',
          (wx, gy + K.WIN_H + 0.5, wz - 1), 'right'),
        L(f'Then the {K.FLOOR_T}-thick slab, y {fl + K.CLEAR_H}..{fl + K.STOREY_H - 1} '
          f'(bare wall outside)', (wx + 2, fl + K.CLEAR_H + 0.5, wz - 1), 'right'),
        L(f'Same window, upper storey (floor y={up})',
          (wx, up + K.WIN_SILL + 3, wz), 'right'),
        L('Arrow slits in the base still fit both storeys',
          (t0[1] - K.SLIT_COLS[0] + 0.5, K.SLIT_YS[1] + 1.5, t0[3] - 1), 'right'),
        L(f'Shell {K.WALL_T} thick, cut at z={zc}', (t0[0] + 1.5, 16, zc), 'left'),
    ]
    note = (f'Section: the back half of the keep (z >= {zc}) seen from the front. Storeys '
            f'{K.STOREY_H} floor to floor: {K.CLEAR_H} clear rows under a {K.FLOOR_T}-thick slab '
            f'(stone, spruce plank finish); the top slab of each tier is the setback deck')
    render(w, ortho('front'), f'{K.OUT}/{prefix}_section.png', style=style, scale=K.SCALE_FRONT,
           clip={'z': (zc, None)}, ruler=True, grid=True, ruler_vtitle='height above ground',
           title=f'{name}: section through the middle, storeys and windows',
           note=note, labels=labels)


def paste_row(sheet, tiles, x0, y_bottom):
    """Paste tiles left to right, bottom-aligned on y_bottom (the ground lines up:
    every tile has the same bottom margin and ruler)."""
    x = x0
    for t in tiles:
        sheet.paste(t, (x, y_bottom - t.height))
        x += t.width + CMP_GAP


def deck_labels(kp):
    """A label per setback walk of keep kp (the last is the walk round the spire)."""
    labs = []
    for k in range(1, kp.tiers + 1):
        y = kp.spire_y if k == kp.tiers else kp.tier_y0[k]
        x0 = K.tier_box(k - 1, kp)[0]
        labs.append(L(f'Setback {k}: walk at y={y}', (K.PLOT - x0 - 0.5, y + 1.5, x0), 'right'))
    return labs


def comparison():
    """The 100 and the 75: one front tile and one iso tile each, both fronts at
    one scale and both isos at one scale."""
    os.makedirs(CMP_TILES, exist_ok=True)
    style = K.render_style()
    mid = K.PLOT / 2
    fronts, isos = [], []
    for kp, title, tag in CMP_KEEPS:
        w = K.build(kp=kp)[0]
        n = '/'.join(str(h // K.STOREY_H) for h in kp.tier_heights)
        labels = [L(f'Top y={kp.total_height}', (mid, kp.top_y + 1, mid), 'right'),
                  L(f'Spire drum {kp.spire_w} wide, y {kp.spire_y}..{kp.pyr_y - 1}',
                    (mid, kp.spire_y + 6, K.X0 + kp.spire_inset), 'right')]
        labels += deck_labels(kp)
        labels.append(L(f'{kp.storeys} storeys ({n} per tier)',
                        (mid, K.GATE_TOWER_H + 1, K.X0), 'right'))
        fp = os.path.join(CMP_TILES, f'{tag}_front.png')
        ip = os.path.join(CMP_TILES, f'{tag}_iso.png')
        render(w, ortho('front'), fp, style=style, scale=SCALE_CMP_FRONT, ruler=True, grid=True,
               ruler_vtitle='height above ground', title=f'{title}: front', labels=labels)
        render(w, iso('front-left', yaw=K.ISO_YAW, pitch=K.ISO_PITCH), ip, style=style,
               scale=SCALE_CMP_ISO, guides=K.plot_guides(), title=f'{title}: from the front-left',
               labels=[L(title, (mid, kp.top_y + 1, mid), 'right')])
        fronts.append(Image.open(fp).convert('RGB'))
        isos.append(Image.open(ip).convert('RGB'))
    row_w = [sum(t.width for t in r) + CMP_GAP * (len(r) - 1) for r in (fronts, isos)]
    W = 2 * CMP_MARGIN + max(row_w)
    fh, ih = max(t.height for t in fronts), max(t.height for t in isos)
    H = 2 * CMP_MARGIN + CMP_HEAD + fh + CMP_ROW_GAP + ih
    sheet = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(sheet)
    d.text((CMP_MARGIN, CMP_MARGIN),
           f'Ward keep: {K.KEEP.total_height} blocks (tiers '
           f'{" / ".join(map(str, K.KEEP.tier_heights))}, {K.KEEP.spire_w}-wide spire) vs '
           f'{KEEP75.total_height} blocks (tiers {" / ".join(map(str, KEEP75.tier_heights))}, '
           f'{KEEP75.spire_w}-wide spire); same scale per row',
           font=font(40), fill=INK)
    top = CMP_MARGIN + CMP_HEAD
    paste_row(sheet, fronts, CMP_MARGIN, top + fh)
    paste_row(sheet, isos, CMP_MARGIN, top + fh + CMP_ROW_GAP + ih)
    path = os.path.join(K.OUT, 'ward_keep_100_vs_75.png')
    sheet.save(path)
    print(f'wrote {path}  {W}x{H}')


if __name__ == '__main__':
    views()
    if '--no-compare' not in sys.argv[1:]:
        comparison()
