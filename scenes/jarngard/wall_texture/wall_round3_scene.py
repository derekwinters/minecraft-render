"""Ward 1 front wall, round 3: four variations of round 2's option B (PROPOSAL, Dec 2026).

The user leans toward round 2's option B (diorite pilasters, a diorite sill course, tall
slits) and asked for a few iterations on it. Each variation changes one or two things
about B, so the differences read clearly. Everything else is round 2's: the counted heights
(walk at g + 7), the all-stone wall rail and posts on top, the diorite parapet corbels, the
style's weathering mix, the camera, and the greymantle gatehouse and enchanting tower
beside the wall (wall_round2_scene.py builds all of it; this scene reuses it).

    python -m blockrender scenes/jarngard/wall_texture/wall_round3_scene.py

    out/wall_round3_b1_lighter.png     B1: quoined buttresses, one centred slit per bay
    out/wall_round3_b2_framed.png      B2: two slits per bay in diorite surrounds, stone
                                       buttresses with a diorite cap, no sill course
    out/wall_round3_b3_courses.png     B3: B plus a second diorite course under the corbels
    out/wall_round3_b4_tower.png       B4: B's wall, the corner tower keeps its own corner
                                       pillars with diorite caps and quoins
    out/wall_round3_compare.png        B1 to B4, 2 x 2, one scale
    out/wall_round3_bays.png           B and B1 to B4: front elevation of one bay, one scale
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import wall_texture_scene as R1                         # noqa: E402  crop, copy, sheet
import wall_round2_scene as R2                          # noqa: E402  site, B and its details

from PIL import Image, ImageDraw                        # noqa: E402

from blockrender import render, iso, ortho, Style            # noqa: E402
from blockrender.render import BG, INK, font            # noqa: E402
from castlekit import handed as H                       # noqa: E402
from castlekit.canvas import Canvas                     # noqa: E402

OUT = 'out'
NAME = 'wall_round3'
TILES = os.path.join(OUT, '_' + NAME)

# ---------------------------------------------------------------- the variations (PROPOSAL)
B1_QUOIN_PATTERN = ('long', 'stone', 'short', 'stone')
                            # PROPOSAL (B1): buttress front, rows 2 up, repeating: long = the
                            # front block and the face block either side in diorite, short = the
                            # front block only, stone = plain stone between the quoins
B1_SLITS_PER_BAY = 1        # PROPOSAL (B1): one slit per bay, centred
B2_SURROUND = True          # PROPOSAL (B2): each slit in a diorite surround: jambs either side,
                            # a sill under it and a head over it (as the enchanting tower's windows)
B2_CAP_ROW = R2.WALK - 1    # CODE: the buttress's full-block corbel (row 6) turns diorite in B2
B3_UPPER_ROW = R2.WALK - 2  # PROPOSAL (B3): a second diorite course in the face at row 5, just
                            # under the corbels; it replaces the slits' chiseled heads
SLIT_ROWS = R2.SLIT_ROWS    # round 2: slits 1 x 3, rows 2..4, 2 deep
SLIT_OFFSETS = (3, 2, 4)    # PROPOSAL: a pair of slits sits this far either side of the bay's middle
                            # (the first that lands both between corbel teeth), about at the thirds
                            # of a 9-wide bay; round 2's pair sat off-centre, 2 apart
B3_NO_TEETH = True          # PROPOSAL (B3): the second corbel tier (the teeth on every other column
                            # at row 5) taken off inside the bays, so the new course reads as one
                            # clean line under the corbels (with the teeth, in diorite or stone, it
                            # merged into a band or broke into a checker)
BAY_SCALE = 44              # ESTIMATE (view only): px per block, the bay elevations (one scale)
BAY_TILE_GAP = 30           # ESTIMATE (view only): px between bay tiles on the sheet


# ---------------------------------------------------------------- details
def slits(s, c, per_bay, head='feature', surround=False):
    """Tall narrow slits in every bay: `per_bay` 2, a pair placed symmetrically about the bay's
    middle on columns between corbel teeth (one in a narrow bay), or 1 centred; cleared
    SLIT_DEPTH deep. head: the
    role over each (None for none); surround: accent-A jambs, sill and head."""
    out = []
    for a, b in s.bays:
        w = b - a + 1
        if w < 3:
            continue
        m = (a + b) // 2
        want = [m]
        if per_bay == 2 and w >= 7:                      # a symmetric pair between teeth
            for off in SLIT_OFFSETS:
                if a <= m - off and m + off <= b and not s.tooth(m - off) and not s.tooth(m + off):
                    want = [m - off, m + off]
                    break
        for x in want:
            y0, y1 = s.Y(SLIT_ROWS[0]), s.Y(SLIT_ROWS[1])
            for y in range(y0, y1 + 1):
                for dd in range(R2.SLIT_DEPTH):
                    c.remove(x, y, s.rz0 + dd)
            if surround:
                for y in range(y0, y1 + 1):
                    for jx in (x - 1, x + 1):
                        c.put(jx, y, s.rz0, 'accent_a')
                c.put(x, y0 - 1, s.rz0, 'accent_a')
                c.put(x, y1 + 1, s.rz0, 'accent_a')
            elif head:
                c.put(x, y1 + 1, s.rz0, head)
            out.append(x)
    return out


def buttress_quoins(s, c):
    """(B1) Long-and-short accent-A quoins up each buttress front, rows 2 to below the
    corbel row, with plain stone courses between them (B1_QUOIN_PATTERN)."""
    d = s.rz0 - 1
    for x in s.buttresses:
        for row in range(2, R2.WALK - 1):
            kind = B1_QUOIN_PATTERN[(row - 2) % len(B1_QUOIN_PATTERN)]
            if kind == 'stone' or c.world.get(x, s.Y(row), d) is None:
                continue
            c.put(x, s.Y(row), d, 'accent_a')
            if kind == 'long':
                for fx in (x - 1, x + 1):
                    if c.world.get(fx, s.Y(row), s.rz0) is not None:
                        c.put(fx, s.Y(row), s.rz0, 'accent_a')


def buttress_cap(s, c):
    """(B2) Only the buttress's full-block corbel turns accent A: a cap where the buttress
    meets the corbel line; the buttress front stays stone."""
    for x in s.buttresses:
        if c.world.get(x, s.Y(B2_CAP_ROW), s.rz0 - 1) is not None:
            c.put(x, s.Y(B2_CAP_ROW), s.rz0 - 1, 'accent_a')


def upper_course(s, c):
    """(B3) A second accent-A course in the face at B3_UPPER_ROW across every bay."""
    for a, b in s.bays:
        for x in range(a, b + 1):
            c.put(x, s.Y(B3_UPPER_ROW), s.rz0, 'accent_a')


def b_tower(s, c):
    """Round 2 B's tower: quoins, a band at the corbel row, slits with sills, a
    machicolated head."""
    R2.tower_quoins(s, c, s.Y(R2.TOWER_BODY - 2))
    R2.tower_bands(s, c, R2.TOWER_BANDS[:1])
    R2.tower_slits(s, c)
    R2.machicolated_head(s, c)


def own_tower(s, c):
    """(B4) The user's tower with its corner pillars kept: diorite quoins to the deck, a
    band at the corbel row, slits with sills, diorite slab caps on the pillars."""
    R2.tower_quoins(s, c, s.Y(R2.TOWER_BODY - 1))
    R2.tower_bands(s, c, R2.TOWER_BANDS[:1])
    R2.tower_slits(s, c)
    x0, x1, z0, z1 = R2.TOWER_BOX
    y = s.Y(R2.TOWER_BODY + R2.TOWER_PRONG)
    for cx in (x0, x1 - R2.PRONG_W + 1):
        for cz in (z0, z1 - R2.PRONG_W + 1):
            c.fill(cx, y, cz, cx + R2.PRONG_W - 1, y, cz + R2.PRONG_W - 1, 'accent_a_slab',
                   type='bottom')


def start(s, prongs=False):
    w = R1.copy(s.wall)
    c = Canvas(w, roles=s.roles)
    R2.as_built_tower(s, c, prongs=prongs)
    R2.weather(s, w)
    R2.diorite_corbels(s, c)
    return w, c


def option_b(s):
    """Round 2's B as it was drawn (its slit pair off-centre), for the bay sheet."""
    w, c = start(s)
    R2.pilasters(s, c)
    R2.base_course(s, c)
    R2.wall_slits(s, c)
    b_tower(s, c)
    return w


def b1(s):
    w, c = start(s)
    buttress_quoins(s, c)
    R2.base_course(s, c)
    slits(s, c, B1_SLITS_PER_BAY)
    b_tower(s, c)
    return w


def b2(s):
    w, c = start(s)
    buttress_cap(s, c)
    slits(s, c, 2, surround=B2_SURROUND)
    b_tower(s, c)
    return w


def b3(s):
    w, c = start(s)
    if B3_NO_TEETH:
        for a, b in s.bays:
            for x in range(a, b + 1):
                if s.tooth(x):
                    w.remove(x, s.Y(R2.WALK - 2), s.rz0 - 1)
    R2.pilasters(s, c)
    R2.base_course(s, c)
    upper_course(s, c)
    slits(s, c, 2, head=None)
    b_tower(s, c)
    return w


def b4(s):
    w, c = start(s, prongs=True)
    R2.pilasters(s, c)
    R2.base_course(s, c)
    slits(s, c, 2)
    own_tower(s, c)
    return w


# ---------------------------------------------------------------- pictures
def view_tile(s, w, key):
    """The whole view, no title or labels, at round 2's tile scale, for the compare sheet."""
    os.makedirs(TILES, exist_ok=True)
    path = os.path.join(TILES, f'{key}.png')
    render(H.world(R2.assemble(s, w)), iso('front-left', yaw=R2.YAW, pitch=R2.PITCH), path,
           style=Style(**R2.STYLE), scale=R2.TILE_SCALE)
    return path


def bay_tile(s, w, key):
    """Front elevation of one bay (BAY_X, field side only) at BAY_SCALE, no labels."""
    os.makedirs(TILES, exist_ok=True)
    path = os.path.join(TILES, f'bay_{key}.png')
    x0, x1 = R2.BAY_X
    shown = R1.crop(R2.assemble(s, w), lambda x, y, z: x0 <= x <= x1 and z <= s.rz0 + 4
                    and y >= s.g)
    render(H.world(shown), ortho('front'), path, style=Style(**R2.STYLE), scale=BAY_SCALE)
    return path


def bay_sheet(items, out, header, sub):
    tiles = [(Image.open(p).convert('RGB'), cap) for p, cap in items]
    tw = max(t.width for t, _ in tiles)
    th = max(t.height for t, _ in tiles)
    margin, head, cap_h, cols = 40, 130, 56, 3
    rows = (len(tiles) + cols - 1) // cols
    W = cols * tw + (cols - 1) * BAY_TILE_GAP + 2 * margin
    Hh = head + rows * (cap_h + th + BAY_TILE_GAP) + margin
    S = Image.new('RGB', (W, Hh), BG)
    dr = ImageDraw.Draw(S)
    dr.text((margin, 26), header, fill=INK, font=font(40))
    dr.text((margin, 80), sub, fill=(90, 90, 98), font=font(24, bold=False))
    for i, (im, cap) in enumerate(tiles):
        r, c = divmod(i, cols)
        x = margin + c * (tw + BAY_TILE_GAP)
        y = head + r * (cap_h + th + BAY_TILE_GAP)
        dr.text((x + 10, y + 12), cap, fill=INK, font=font(30))
        S.paste(im, (x + (tw - im.width) // 2, y + cap_h + th - im.height))
    S.save(out)
    print(f'wrote {out}  {S.width}x{S.height}')
    return out


VARIANTS = [
    ('b1', 'lighter', b1, 'B1: lighter',
     'B1: buttresses quoined (long and short diorite) instead of faced; one centred slit per bay; '
     'sill course kept.'),
    ('b2', 'framed', b2, 'B2: framed slits',
     'B2: two slits per bay, each in a diorite surround (jambs, sill, head); no sill course; '
     'stone buttresses with a diorite cap at the corbel row.'),
    ('b3', 'courses', b3, 'B3: two courses',
     'B3: B plus a second diorite course under the corbels (it replaces the slit heads; the '
     'second tier of corbel teeth comes off), so each bay reads as a framed panel.'),
    ('b4', 'tower', b4, "B4: B with the user's tower",
     "B4: B's wall unchanged; the corner tower keeps its own corner pillars, with diorite caps, "
     'quoins, a band and slits.'),
]


def main():
    os.makedirs(OUT, exist_ok=True)
    s = R2.Site()
    worlds = {'b': option_b(s)}
    tiles = []
    for key, slug, fn, short, long in VARIANTS:
        w = fn(s)
        worlds[key] = w
        R2.view(s, w, f'{OUT}/{NAME}_{key}_{slug}.png', f'Round 3, {short}', 'PROPOSAL: ' + long)
        tiles.append((view_tile(s, w, key), short))
    R1.sheet(tiles, f'{OUT}/{NAME}_compare.png',
             'Ward 1 front wall, round 3: four variations of option B')
    bays = [(bay_tile(s, worlds['b'], 'b'), 'B (round 2)')] + \
           [(bay_tile(s, worlds[k], k), short) for k, _, _, short, _ in VARIANTS]
    bay_sheet(bays, f'{OUT}/{NAME}_bays.png', 'Round 3: one bay of B and each variation',
              'Front elevation of one bay (world X 2649..2661) and its two buttresses, one scale; '
              'the wall rail and posts stay all stone.')
    return 0


if __name__ == '__main__':
    main()
