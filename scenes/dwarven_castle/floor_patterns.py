"""Floor pattern study: roof floors in polished granite + polished deepslate only.

The user (Derek) asked for other patterns than the round-5 1x1 checker, in the
same two blocks: "1 wide 2 long of each color", "granite crosses with polished
deepslate borders", and other ideas. Every pattern fills the same field: the
roof floor minus its 1-block polished deepslate border ring, which stays as
built (castle_v3.paint_floor).

Field sizes (inside the border):
  tower deck   9 x 9 with chamfered corners -> 7 x 7 field (odd)   castle_v3
  wall-walk   14 x 6                        -> 12 x 4 field (even) castle_v3
  patch       29 x 21                       -> 27 x 19 field (odd) ESTIMATE

Odd widths: patterns are laid out from the field centre so a 7-wide field is
mirror-symmetric where the pattern allows it. Period-4 patterns (crosses,
panels) use 3 + 1 + 3 on 7 and close whole at every edge of any 4k+3 field
(see lat4); the 27 x 19 patch puts a motif on the centre instead. Each pattern's caption says how it meets the edges.

Views:
  floor_patterns_decks.png    every pattern on a tower deck and the wall-walk (top-down)
  floor_patterns_patch.png    every pattern on a courtyard-scale patch (top-down)
  floor_patterns_<key>_front.png / _tower.png   candidates on castle_v3 (B), 3D
  floor_patterns_3d_compare.png                 the tower close-ups side by side

Coordinates as in CLAUDE.md (x right, y up, z into the castle). Ranges inclusive.

    python -m blockrender scenes/dwarven_castle/floor_patterns.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PIL import Image, ImageDraw  # noqa: E402

from blockrender import World, render, iso, ortho, L, Style, chamfered, ring  # noqa: E402
from blockrender.render import font, BG, INK  # noqa: E402
import castle_v3 as V  # noqa: E402

OUT = 'out'
STEM = 'floor_patterns'

# ---------------------------------------------------------------- materials (USER)
GRANITE = 'polished_granite'          # USER: only these two blocks
DEEPSLATE = 'polished_deepslate'      # USER
BORDER = V.ROOF_BORDER                # USER (round 5): polished deepslate border stays

# ---------------------------------------------------------------- geometry
# Tower deck: castle_v3 upper section footprint (TOWER_FACE_W 9 is USER; CHAMFER 1,
# UPPER_STEP 1, TOWER_DEPTH 11 are ESTIMATE there) -> 9 x 9 deck, x -13..-5, z -2..6.
DECK_X = (V.TOWER_X[0] + V.UPPER_STEP, V.TOWER_X[1] - V.UPPER_STEP)
DECK_Z = (V.TOWER_Z[0] + V.UPPER_STEP, V.TOWER_Z[1] - V.UPPER_STEP)
DECK_Y = V.CORNICE_Y                  # castle_v3 (USER): deck blocks at y 36, row 37
# Wall-walk: castle_v3 main face top behind the front parapet (MAIN_X, MAIN_Z ESTIMATE
# there) -> 14 x 6, x -3..10, z 1..6.
WALK_X = V.MAIN_X
WALK_Z = (V.MAIN_Z[0] + 1, V.MAIN_Z[1])
WALK_Y = V.MAIN_TOP                   # castle_v3 (ESTIMATE): y 27, row 28
# Courtyard-scale patch to show long-range repeats. ESTIMATE: chosen odd and 4n+3 inside
# the border so the period-4 patterns close cleanly; castle_full's courtyard is 40 x 28.
PATCH_W, PATCH_D = 29, 21             # ESTIMATE

# ---------------------------------------------------------------- views (ESTIMATE)
DECK_SCALE = 30                       # px per block, deck + wall-walk sheet
PATCH_SCALE = 22                      # px per block, patch sheet
SHEET_COLS = 3
FRONT_YAW, FRONT_PITCH = 45, 62       # as floor_study round 5: steep enough for the roofs
FRONT_SCALE = 30                      # px per block, same for every candidate
TOWER_YAW, TOWER_PITCH = 32, 64       # left tower top close-up
TOWER_CLIP = {'x': (V.TOWER_X[0] - 1, V.TOWER_X[1] + 2), 'y': (DECK_Y - 3, V.GOLD_Y),
              'z': (V.TOWER_Z[0] - 1, V.TOWER_Z[1] + 1)}
TOWER_SCALE = 66
SHEET3D_SCALE = 46                    # px per block in the 3D compare sheet

# Patterns shown in 3D: the reference plus the strongest candidates (chosen after
# looking at the swatch sheets; ESTIMATE, change freely).
CANDIDATES_3D = ('checker', 'crosses', 'panels', 'stacked_bricks')


# ================================================================ field coordinates
def ctr(u, n):
    """Centred integer coordinate: 0 on the centre cell (odd n); on even n the
    centre falls on the left/front of the two middle cells."""
    return u - (n - 1) // 2


def fold(u, n):
    """Distance from the centre line, mirror-folded: 0 on the centre cell (odd n),
    0 on both middle cells (even n), so the pattern is mirror-symmetric."""
    return abs(2 * u - (n - 1)) // 2


def lat4(u, n):
    """Phase in a period-4 lattice of 3-wide motifs and 1-wide gaps.
    0 = gap line, 1..3 = motif (2 = motif centre). For n = 4k+3 the motifs close
    whole at both edges: n = 7, 15, 23 (n % 8 == 7) put a gap line on the centre
    (7 = 3+1+3); n = 3, 11, 19, 27 (n % 8 == 3) put a motif on the centre.
    Other n leave cut motifs; on even n the motif centre is the left/front middle cell."""
    s = 0 if n % 8 == 7 else 2
    return (ctr(u, n) + s) % 4


class F:
    """One field cell: u, v from the left/front corner of the field, W x D field size,
    x, z its world cell."""
    def __init__(self, u, v, W, D, x, z):
        self.u, self.v, self.W, self.D, self.x, self.z = u, v, W, D, x, z


# ================================================================ patterns
# Each returns True for polished granite, False for polished deepslate.
def checker(c):
    """As built (castle_v3): world (x + z) even -> granite."""
    return (c.x + c.z) % 2 == 0


def stacked_bricks(c):
    """1 x 2 pieces, long across the front, joints lined up (a 2 x 1 checker)."""
    return ((c.u // 2) + c.v) % 2 == 0


def running_bond(c):
    """1 x 2 pieces, every other row offset by one, like brickwork."""
    return ((c.u + c.v % 2) // 2) % 2 == 0


def crosses(c):
    """Granite plus shapes (3 x 3) on a 4-block grid, 1 deepslate between."""
    a, b = lat4(c.u, c.W), lat4(c.v, c.D)
    return (a == 2 and b != 0) or (b == 2 and a != 0)


def panels(c):
    """3 x 3 granite squares in a 1-wide deepslate grid (inset panels)."""
    return lat4(c.u, c.W) != 0 and lat4(c.v, c.D) != 0


def basketweave(c):
    """2 x 2 squares of two 1 x 2 pieces (one of each colour), turned 90 deg
    in every other square."""
    i, j, a, b = c.u // 2, c.v // 2, c.u % 2, c.v % 2
    return (b == 0) if (i + j) % 2 == 0 else (a == 0)


def herringbone(c):
    """1 x 2 herringbone, the across pieces granite and the into pieces deepslate.
    In two colours that reads as 2-wide stepped diagonals."""
    return (c.u - c.v) % 4 < 2


def chevron(c):
    """Herringbone mirrored on the centre line: V shapes pointing to the front."""
    return (fold(c.u, c.W) + c.v) % 4 < 2


def diamonds(c):
    """Deepslate diagonal lattice (lines 4 apart) around small granite diamonds."""
    a, b = fold(c.u, c.W), fold(c.v, c.D)
    return (a + b) % 4 != 2 and (a - b) % 4 != 2


def frames(c):
    """Concentric 1-wide frames, granite against the border."""
    d = min(c.u, c.W - 1 - c.u, c.v, c.D - 1 - c.v)
    return d % 2 == 0


def compass(c):
    """Centre medallion: granite axis lines out to the border's midpoints and a
    2-wide granite diamond ring around a deepslate centre block."""
    a, b = fold(c.u, c.W), fold(c.v, c.D)
    if a + b == 0:
        return False
    R = max(2, min(c.W, c.D) // 3)
    return a == 0 or b == 0 or R - 1 <= a + b <= R


# key, title, function, how it handles the odd 7-wide deck and the even 12 x 4 wall-walk
PATTERNS = [
    ('checker', '0  1x1 checker (current, reference)', checker,
     'As built. 7x7: deepslate corners and centre (25 D / 24 G); corners blur into the border.'),
    ('stacked_bricks', '1a  1x2 bricks, stacked (USER idea)', stacked_bricks,
     '7 = 2+2+2+1: one single block ends every row, all on the right. Wall-walk 12 fits exactly.'),
    ('running_bond', '1b  1x2 bricks, running bond (USER idea)', running_bond,
     '7 = 1+2+2+2 / 2+2+2+1: the single block swaps ends row by row. Walk: rows 2+...+2 and 1+2+...+2+1. Reads as stripes.'),
    ('crosses', '2  Granite crosses (USER idea)', crosses,
     '7 = 3+1+3: four whole crosses, a deepslate cross line through the centre. Walk (even): 3 crosses, spare deepslate line at the back and right.'),
    ('panels', '3  Inset panels: 3x3 granite, deepslate grid', panels,
     '7 = 3+1+3: four whole panels, no cut pieces. Walk (even): 3 panels, spare deepslate line at the back and right.'),
    ('basketweave', '4  Basketweave (1x2 pairs, alternating)', basketweave,
     '7 = 2+2+2+1: half squares along the right and back edges. Walk 12x4 fits exactly.'),
    ('herringbone', '5  Herringbone, 1x2 (stepped diagonals)', herringbone,
     'Diagonal, so no edge is clean; symmetric only about one diagonal on the deck.'),
    ('chevron', '6  Chevron (herringbone mirrored)', chevron,
     'Mirrored on the centre column (1 wide on 7, 2 wide on the even wall-walk). Points front.'),
    ('diamonds', '7  Diamond lattice', diamonds,
     'Centred: a granite diamond on the deck centre, cut diamonds at every edge.'),
    ('frames', '8  Concentric frames', frames,
     'Fits any size: granite ring, deepslate ring, ... 7x7 ends on 1 deepslate block.'),
    ('compass', '9  Compass medallion', compass,
     'A deck design: needs an odd field (centre block). Even walk gets 2-wide axes.'),
]
PATTERN = {k: (t, f, n) for k, t, f, n in PATTERNS}


# ================================================================ painting
def paint(w, cells, y, fn, mirror=False):
    """Border ring polished deepslate; field cells by pattern fn (local coords).
    mirror=True runs u from the right (for the mirrored right tower)."""
    s = set(cells)
    edge = {(x, z) for (x, z) in cells
            if any((x + dx, z + dz) not in s for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
    field = [c for c in cells if c not in edge]
    fx0, fx1 = min(x for x, _ in field), max(x for x, _ in field)
    fz0, fz1 = min(z for _, z in field), max(z for _, z in field)
    W, D = fx1 - fx0 + 1, fz1 - fz0 + 1
    for (x, z) in cells:
        if (x, z) in edge:
            w.put(x, y, z, BORDER)
        else:
            u = (fx1 - x) if mirror else (x - fx0)
            w.put(x, y, z, GRANITE if fn(F(u, z - fz0, W, D, x, z)) else DEEPSLATE)
    return W, D


def deck_cells(mirror=False):
    cells = chamfered(DECK_X[0], DECK_X[1], DECK_Z[0], DECK_Z[1], V.CHAMFER)
    return [(V.CENTRE_X2 - x, z) for x, z in cells] if mirror else cells


def walk_cells():
    return [(x, z) for x in range(WALK_X[0], WALK_X[1] + 1) for z in range(WALK_Z[0], WALK_Z[1] + 1)]


def patch_cells():
    return [(x, z) for x in range(PATCH_W) for z in range(PATCH_D)]


def counts(fn, cells):
    w = World()
    paint(w, cells, 0, fn)
    names = [b.name for _, b in w.items()]
    return names.count(GRANITE), names.count(DEEPSLATE), len(names)


# ================================================================ swatches
def swatch(fn, cells, path, scale):
    w = World()
    paint(w, cells, 0, fn)
    render(w, ortho('top'), path, scale=scale, style=Style(margin=6, glow=0))
    return Image.open(path).convert('RGB')


def text_lines(d, text, fnt, width):
    words, lines, cur = text.split(), [], ''
    for wd in words:
        t = (cur + ' ' + wd).strip()
        if d.textlength(t, font=fnt) <= width:
            cur = t
        else:
            lines.append(cur)
            cur = wd
    return lines + [cur] if cur else lines


def grid_sheet(cells, out_path, title, note, cols=SHEET_COLS):
    """cells: list of (heading, caption, [images side by side]) or None for a key cell."""
    pad, gap, inner = 40, 34, 26
    fh, fc, ft, fn = font(28), font(19, bold=False), font(36), font(21, bold=False)
    tmp = ImageDraw.Draw(Image.new('RGB', (1, 1)))
    cw = max(sum(im.width for im in ims) + inner * (len(ims) - 1) for _, _, ims in cells if ims)
    cap_lines = max(len(text_lines(tmp, cap, fc, cw)) for _, cap, _ in cells)
    ih = max(max(im.height for im in ims) for _, _, ims in cells if ims)
    head_h, cap_h = 46, 8 + cap_lines * 26
    ch = head_h + ih + cap_h
    rows = (len(cells) + cols - 1) // cols
    note_lines = note.split('\n')
    W = 2 * pad + cols * cw + (cols - 1) * gap
    top = pad + 64
    H = top + rows * ch + (rows - 1) * gap + 20 + len(note_lines) * 30 + pad
    out = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(out)
    d.text((pad, pad), title, font=ft, fill=INK)
    for i, (head, cap, ims) in enumerate(cells):
        r, c = divmod(i, cols)
        x, y = pad + c * (cw + gap), top + r * (ch + gap)
        d.rounded_rectangle([x - 12, y - 6, x + cw + 12, y + ch + 2], 12, fill=BG,
                            outline=(208, 204, 196), width=2)
        d.text((x, y + 6), head, font=fh, fill=INK)
        xx = x
        for im in ims:
            out.paste(im, (xx, y + head_h + (ih - im.height) // 2))
            xx += im.width + inner
        for k, line in enumerate(text_lines(d, cap, fc, cw)):
            d.text((x, y + head_h + ih + 8 + k * 26), line, font=fc, fill=(70, 70, 78))
    yn = top + rows * ch + (rows - 1) * gap + 20
    for k, line in enumerate(note_lines):
        d.text((pad, yn + k * 30), line, font=fn, fill=(70, 70, 78))
    out.save(out_path)
    print(f'wrote {out_path}  {out.width}x{out.height}')


def swatch_sheets():
    tmp = f'{OUT}/.{STEM}'
    os.makedirs(tmp, exist_ok=True)
    deck_cells_, walk, patch = deck_cells(), walk_cells(), patch_cells()
    deck_items, patch_items = [], []
    for key, title, fn, how in PATTERNS:
        dk = swatch(fn, deck_cells_, f'{tmp}/{key}_deck.png', DECK_SCALE)
        wk = swatch(fn, walk, f'{tmp}/{key}_walk.png', DECK_SCALE)
        pt = swatch(fn, patch, f'{tmp}/{key}_patch.png', PATCH_SCALE)
        g, _, n = counts(fn, deck_cells_)
        deck_items.append((title, f'{how}  Deck: {g} granite of 49.', [dk, wk]))
        gp, _, npch = counts(fn, patch)
        patch_items.append((title, f'{gp} granite of {(PATCH_W - 2) * (PATCH_D - 2)} field blocks.', [pt]))
    grid_sheet(deck_items, f'{OUT}/{STEM}_decks.png',
               'Roof floor patterns, top-down: tower deck (9 x 9) and wall-walk (14 x 6)',
               'Only polished granite (red) and polished deepslate (dark); the 1-block polished deepslate '
               'border ring stays as built. Front of the castle at the bottom; 1 square = 1 block.\n'
               'Fields inside the border: deck 7 x 7 (odd), wall-walk 12 x 4 (even). Deck and wall-walk '
               'sizes from castle_v3 (deck width USER; wall-walk extent ESTIMATE there).')
    grid_sheet(patch_items, f'{OUT}/{STEM}_patch.png',
               f'Roof floor patterns, top-down: courtyard-scale patch ({PATCH_W} x {PATCH_D})',
               f'Same patterns on a larger floor so the repeats show (patch size ESTIMATE: odd and '
               f'{PATCH_W - 2} x {PATCH_D - 2} inside the border).\nPolished granite / polished '
               'deepslate, polished deepslate border. 1 square = 1 block.')


# ================================================================ 3D in context
def build_with(key):
    w = V.build('B')
    if key == 'checker':
        return w                                  # castle_v3 as built
    fn = PATTERN[key][1]
    paint(w, deck_cells(), DECK_Y, fn)
    paint(w, deck_cells(mirror=True), DECK_Y, fn, mirror=True)
    paint(w, walk_cells(), WALK_Y, fn)
    return w


def short(key):
    return PATTERN[key][0].split('  ', 1)[1].replace(' (USER idea)', '').replace(' (current, reference)', '')


def context_views():
    dcx = (DECK_X[0] + DECK_X[1]) / 2 + 0.5
    dcz = (DECK_Z[0] + DECK_Z[1]) / 2 + 0.5
    top = DECK_Y + 1
    tower_paths = []
    for key in CANDIDATES_3D:
        w = build_with(key)
        name = short(key)
        render(w, iso('front-left', yaw=FRONT_YAW, pitch=FRONT_PITCH),
               f'{OUT}/{STEM}_{key}_front.png', scale=FRONT_SCALE, style=Style(ao=0.38),
               title=f'Roof floors: {name}, castle_v3 (B) from the front-left, looking down',
               note='Polished granite / polished deepslate inside the polished deepslate border; '
                    'everything else castle_v3 (B) unchanged.',
               labels=[
                   L(f'Left tower deck: {name}', (dcx, top, dcz + 1), side='left'),
                   L('Polished deepslate border', (DECK_X[0] + 3.5, top, DECK_Z[1] + 0.5), side='left'),
                   L(f'Wall-walk: {name}', (WALK_X[0] + 4.5, WALK_Y + 1, WALK_Z[0] + 2.5), side='right'),
                   L('Right tower deck (mirror image)', (V.CENTRE_X2 - dcx + 1, top, dcz + 1),
                     side='right'),
               ])
        p = f'{OUT}/{STEM}_{key}_tower.png'
        cam = iso('front-left', yaw=TOWER_YAW, pitch=TOWER_PITCH)
        render(w, cam, p, scale=TOWER_SCALE, clip=TOWER_CLIP, style=Style(ao=0.38),
               title=f'Left tower deck: {name} (9 x 9, 7 x 7 inside the border)',
               labels=[
                   L(f'{name}', (dcx, top, dcz), side='left'),
                   L('Polished deepslate border', (DECK_X[0] + 0.5, top, DECK_Z[1] - 1.5), side='left'),
               ])
        sp = f'{OUT}/.{STEM}/{key}_tower_panel.png'
        render(w, cam, sp, scale=SHEET3D_SCALE, clip=TOWER_CLIP, style=Style(ao=0.38, margin=10))
        tower_paths.append((PATTERN[key][0], '', [Image.open(sp).convert('RGB')]))
    grid_sheet(tower_paths, f'{OUT}/{STEM}_3d_compare.png',
               'Left tower deck in context: reference and candidates',
               'castle_v3 (B) left tower top, clipped above row 34. Same camera for all.',
               cols=2)


if __name__ == '__main__':
    swatch_sheets()
    context_views()
