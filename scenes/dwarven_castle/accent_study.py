"""Accent study: other accent materials on the as-built castle front.

Every variant starts from castle_v3 variant B (castle_v3.build('B')) and only
swaps or adds a few accent blocks, so the geometry is identical:

  base       castle_v3 B as built, for comparison
  copper     oxidized copper grates instead of the window iron bars (the
             shroomlight stays behind), copper doors instead of the iron
             doors, and one lightning rod on each tower corner pillar's
             gold cap
  blackstone blackstone with gilded blackstone, low and rough, around the
             lava channels and at the foot of the falls; an obsidian surround
             (with crying obsidian) at each lavafall spout
  gem        emerald keystone at the top of the tuff arch, chiseled deepslate
             at the bracket-run ends and the lintel keystone, cracked deepslate
             tiles mixed into the walkway (plus a lapis keystone close-up)

Sources: every geometry number comes from castle_v3 / entrance (tagged
there). The constants below are this study's accent choices; each is
tagged ESTIMATE (a proposal for the user to judge) unless noted.

Coordinates as in CLAUDE.md (x right, y up, z into the castle, z = 0 main
front face). Ranges inclusive. Scene y = the user's row - 1.

    python -m blockrender scenes/dwarven_castle/accent_study.py
"""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PIL import Image, ImageDraw  # noqa: E402

from blockrender import render, iso, L, Style  # noqa: E402
from blockrender.render import font, BG, INK  # noqa: E402
import castle_v3 as V  # noqa: E402
import entrance as E  # noqa: E402

OUT = 'out'
STEM = 'accent_study'

# ---------------------------------------------------------------- copper (ESTIMATE: proposals)
COPPER_STAGE = 'oxidized'          # ESTIMATE: 'weathered' or 'oxidized'; oxidized reads best on deepslate
GRATE = f'{COPPER_STAGE}_copper_grate'     # replaces every iron_bars block (window panel plane)
COPPER_DOOR = f'{COPPER_STAGE}_copper_door'  # replaces the two iron doors (z 7)
ROD = f'{COPPER_STAGE}_lightning_rod'
ROD_Y = V.GOLD_Y + 1               # on top of each tower pillar's gold cap (row 43); one per corner

# ---------------------------------------------------------------- blackstone + obsidian (ESTIMATE)
GILDED_SHARE = 0.35                # ESTIMATE: share of gilded blackstone in the blackstone mix
RIM_X = E.CHANNEL_RIM_X            # entrance (USER): outer channel rims x -4 and 11
CHANNEL_Z = E.CHANNEL_Z            # entrance (USER): channels z -7..-1
FRONT_RIM_Z = CHANNEL_Z[0] - 1     # ESTIMATE: new edge row in front of each channel (z -8, was grass)
FALL_FOOT_Y = V.BASE_Y             # castle_v3 (ESTIMATE there): cobbled base rows 1-2 behind/beside the falls
SPOUT_Y = (V.FALL_TOP_B, V.FALL_TOP_B + 1)   # castle_v3 (USER): lava row 18 + cutout-stair row 19
CRYING_CELLS = 1                   # ESTIMATE: crying obsidian per spout (inner lower jamb)

# ---------------------------------------------------------------- gem + stone details (ESTIMATE)
KEYSTONE = 'emerald_block'
KEYSTONE_ALT = 'lapis_block'
# The tuff arch apex (entrance ARCH_ROWS, USER) is 2 wide (x 3..4) because the
# entrance is 8 wide about x = 3.5, so a single centred keystone is not
# possible: the keystone is the 2 blocks above the arch point.
KEYSTONE_CELLS = [(3, E.TUFF_Y[1], E.TUFF_Z), (4, E.TUFF_Y[1], E.TUFF_Z)]
LINTEL_KEY_CELLS = [(x, E.LINTEL_Y, z) for x in (3, 4) for z in range(E.TRIM_DEPTH)]  # ESTIMATE
BRACKET_ROWS = set(V.LOWER_BRACKETS) | set(V.UPPER_BRACKETS) | set(V.MAIN_BRACKETS)
MIN_RUN = 3                        # ESTIMATE: only runs this long get chiseled end stops
WALK_CRACKED = 0.25                # ESTIMATE: cracked tile share in the walkway
PATH_X, PATH_Z = E.PATH_X, E.PATH_Z   # entrance (USER): 6-wide walkway

# ---------------------------------------------------------------- views
FRONT_YAW = 30                     # turned toward the front face (45 = isometric)
FRONT_SCALE = 30                   # px per block, same for every variant
CLOSE_YAW, CLOSE_PITCH = 20, 16    # low enough to see the arch apex under the overhang
CLOSE_CLIP = {'x': (-5, 12), 'y': (-1, 22), 'z': (-9, 8)}
CLOSE_SCALE = 62
PANEL_FRONT_SCALE, PANEL_CLOSE_SCALE = 17, 34
GLOW_STYLE = dict(ao=0.38, glow=0.42)


# ---------------------------------------------------------------- variants
def accent_copper(w):
    w.replace('iron_bars', GRATE)
    w.replace('iron_door', COPPER_DOOR)
    for (x, y, z), b in list(w.items()):
        if b.name == V.METAL and y == V.GOLD_Y:
            w.put(x, ROD_Y, z, ROD)
    return w


def _mix(w, cells, seed):
    r = random.Random(seed)
    for (x, y, z) in cells:
        w.put(x, y, z, 'gilded_blackstone' if r.random() < GILDED_SHARE else 'blackstone')


def accent_blackstone(w):
    cells = []
    for x in RIM_X:                                   # outer channel rims
        cells += [(x, -1, z) for z in range(CHANNEL_Z[0], CHANNEL_Z[1] + 1)]
    for (a, b), rim in zip(E.CHANNEL_X, RIM_X):      # front edge of each basin, rim included
        cells += [(x, -1, FRONT_RIM_Z) for x in range(min(a, rim), max(b, rim) + 1)]
    for (a, b) in E.LAVAFALL_X:                       # foot of the falls: the cobbled base there
        for x in range(a - 1, b + 2):
            for y in range(FALL_FOOT_Y[0], FALL_FOOT_Y[1] + 1):
                if w.get(x, y, 0) is not None and w.get(x, y, 0).name == V.BASE:
                    cells.append((x, y, 0))
    _mix(w, cells, seed=5)
    # obsidian spout surround: jambs either side of the 2x2 notch, back wall behind it
    for i, (a, b) in enumerate(E.LAVAFALL_X):
        inner = b + 1 if i == 0 else a - 1            # jamb toward the entrance
        for x in (a - 1, b + 1):
            for y in SPOUT_Y:
                w.put(x, y, 0, 'obsidian')
        for x in (a, b):
            w.put(x, SPOUT_Y[1], 1, 'obsidian')
            w.put(x, SPOUT_Y[0], 1, 'obsidian')
        for k in range(CRYING_CELLS):
            w.put(inner, SPOUT_Y[0] + k, 0, 'crying_obsidian')
    return w


def bracket_ends(w):
    """Cells at the ends of upside-down bracket runs (runs of >= MIN_RUN)."""
    ends = []
    seen = set()
    for (x, y, z), b in sorted(w.items()):
        if y not in BRACKET_ROWS or b.name != V.BRACKET or b.get('half') != 'top':
            continue
        f = b.get('facing')
        step = (1, 0) if f in ('+z', '-z') else (0, 1)
        if (x, y, z) in seen:
            continue

        def same(p):
            n = w.get(*p)
            return n is not None and n.name == V.BRACKET and n.get('facing') == f and n.get('half') == 'top'
        # walk to the run start, then collect it
        p = (x, y, z)
        while same((p[0] - step[0], y, p[2] - step[1])):
            p = (p[0] - step[0], y, p[2] - step[1])
        run = []
        while same(p):
            run.append(p)
            p = (p[0] + step[0], y, p[2] + step[1])
        seen.update(run)
        if len(run) >= MIN_RUN:
            ends += [run[0], run[-1]]
    return ends


def accent_gem(w, gem=KEYSTONE):
    for c in KEYSTONE_CELLS:
        w.put(*c, gem)
    for c in LINTEL_KEY_CELLS:
        w.put(*c, 'chiseled_deepslate')
    for c in bracket_ends(w):
        w.put(*c, 'chiseled_deepslate')
    w.replace('deepslate_tiles', 'cracked_deepslate_tiles', WALK_CRACKED, seed=12,
              where=lambda x, y, z: PATH_X[0] <= x <= PATH_X[1] and PATH_Z[0] <= z <= PATH_Z[1]
              and y == E.PATH_TOP - 1)
    return w


# ---------------------------------------------------------------- labels
TX0, TX1 = V.TOWER_X
TZ0 = V.TOWER_Z[0]
WIN_X = (TX0 + TX1) // 2 - 1            # left window of the left tower's pairs
LEFT_FALL, RIGHT_FALL = E.LAVAFALL_X
row = V.row


def front_labels(name):
    if name == 'base':
        return [
            L(f'Gold caps, row {row(V.GOLD_Y)}', (TX0 + 1.5, V.GOLD_Y + 1, TZ0 + 0.5), side='left'),
            L('Iron bars + shroomlight', (WIN_X + 0.5, 16.5, TZ0 + 1), side='left'),
            L('Lava spout (brick cutout)', (LEFT_FALL[0] + 0.5, SPOUT_Y[1] + 0.3, 0), side='right'),
            L('Polished deepslate channel rims', (RIM_X[1] + 0.5, -0.05, -5.5), side='right'),
            L('Deepslate tile walkway', (3.5, 0, -6), side='right'),
        ]
    if name == 'copper':
        return [
            L(f'{COPPER_STAGE.capitalize()} lightning rods on the gold caps', (TX0 + 1.5, ROD_Y + 0.9, TZ0 + 0.5), side='left'),
            L(f'{COPPER_STAGE.capitalize()} copper grates (were iron bars)', (WIN_X + 0.5, 16.5, TZ0 + 1), side='left'),
            L('Upper window grate', (WIN_X + 1.5, 30.5, TZ0 + 2), side='left'),
            L('Rods: one per corner pillar', (V.CENTRE_X2 - TX0 - 1 + 0.5, ROD_Y + 0.9, TZ0 + 0.5), side='right'),
            L('Copper doors (inside the recess)', (3.5, 5, 4), side='right'),
        ]
    if name == 'blackstone':
        return [
            L('Obsidian spout surround + crying obsidian', (LEFT_FALL[1] + 1.5, SPOUT_Y[1] + 0.5, 0), side='right'),
            L('Blackstone + gilded rims around the basins', (RIM_X[1] + 0.5, -0.05, -5.5), side='right'),
            L('Gilded front edge of the basin', (RIGHT_FALL[0] + 0.5, -0.05, FRONT_RIM_Z + 0.5), side='right'),
            L('Gilded rim, left basin', (RIM_X[0] + 0.5, -0.05, -5.5), side='left'),
        ]
    if name == 'gem':
        return [
            L('Chiseled deepslate bracket-run end stop', (10.5, 19.5, -0.05), side='right'),
            L('Chiseled end stops on the tower brackets', (TX0 + 2.5, 26.5, TZ0 + 1), side='left'),
            L('Chiseled deepslate lintel keystone', (4, E.LINTEL_Y + 0.5, -0.05), side='right'),
            L('Cracked deepslate tiles in the walkway', (3.5, 0, -5.5), side='right'),
        ]
    return []


def close_labels(name, gem='Emerald'):
    if name == 'base':
        return [
            L('Chiseled tuff arch top (keystone position)', (3.5, E.TUFF_Y[1] + 0.5, E.TUFF_Z), side='right'),
            L('Iron doors', (3.5, 3, E.DOOR_WALL_Z + 0.8), side='right'),
            L('Brick cutout spout', (LEFT_FALL[0] + 0.5, SPOUT_Y[1] + 0.4, 0), side='left'),
            L('Polished deepslate rim', (RIM_X[0] + 0.5, 0, -6.5), side='left'),
            L('Deepslate tile walkway', (3.5, 0, -6), side='right'),
        ]
    if name == 'copper':
        return [
            L(f'{COPPER_STAGE.capitalize()} copper doors', (3.5, 3, E.DOOR_WALL_Z + 0.8), side='right'),
        ]
    if name == 'blackstone':
        return [
            L('Obsidian jambs', (LEFT_FALL[0] - 0.5, SPOUT_Y[1] + 0.5, -0.05), side='left'),
            L('Crying obsidian', (LEFT_FALL[1] + 1.5, SPOUT_Y[0] + 0.5, -0.05), side='left'),
            L('Obsidian jamb (back wall also obsidian)', (RIGHT_FALL[1] + 1.5, SPOUT_Y[1] + 0.5, -0.05), side='right'),
            L('Blackstone + gilded foot of the fall', (LEFT_FALL[0] - 0.5, 0.5, -0.05), side='left'),
            L('Gilded blackstone rim', (RIM_X[0] + 0.5, 0, -5.5), side='left'),
            L('Gilded front edge', (RIGHT_FALL[1] + 0.5, 0, FRONT_RIM_Z + 0.5), side='right'),
        ]
    if name == 'gem':
        return [
            L(f'{gem} keystone (2 wide: the arch point is 2 wide)', (4, E.TUFF_Y[1] + 0.5, E.TUFF_Z), side='right'),
            L('Chiseled deepslate lintel keystone', (4, E.LINTEL_Y + 0.5, 0), side='right'),
            L('Chiseled end stop, row 20 brackets', (10.5, 19.5, -0.05), side='right'),
            L('Cracked deepslate tiles mixed in', (2.5, 0, -4.5), side='left'),
        ]
    return []


VARIANTS = [
    ('base', 'Base: castle v3 B as built', lambda w: w,
     'iron bars, iron doors, gold caps, brick spouts, polished rims'),
    ('copper', 'Copper', accent_copper,
     f'{COPPER_STAGE} copper grates + doors, lightning rods on the gold caps'),
    ('blackstone', 'Blackstone + obsidian', accent_blackstone,
     'blackstone / gilded around the basins, obsidian spout surrounds'),
    ('gem', 'Gem keystone + stone details', accent_gem,
     'emerald keystone (inside the recess, see the close-up), chiseled end stops, cracked walkway tiles'),
]


def compare_sheet(rows, out_path):
    """One row per variant: front panel | close-up panel, each pasted 1:1."""
    ft, fs = font(40), font(24, bold=False)
    pad, gap, title_h = 36, 28, 96
    fronts = [Image.open(f).convert('RGB') for _, _, f, _ in rows]
    closes = [Image.open(c).convert('RGB') for _, _, _, c in rows]
    cw0 = max(i.width for i in fronts)
    cw1 = max(i.width for i in closes)
    rh = max(max(a.height, b.height) for a, b in zip(fronts, closes))
    W = 2 * pad + cw0 + gap + cw1
    H = 2 * pad + len(rows) * (title_h + rh) + (len(rows) - 1) * gap
    sheet = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(sheet)
    for i, ((title, sub, _, _), a, b) in enumerate(zip(rows, fronts, closes)):
        y = pad + i * (title_h + rh + gap)
        d.text((pad + 8, y + 4), title, font=ft, fill=INK)
        d.text((pad + 10, y + 54), sub, font=fs, fill=(80, 80, 88))
        for x, im, cw in ((pad, a, cw0), (pad + cw0 + gap, b, cw1)):
            sheet.paste(im, (x + (cw - im.width) // 2, y + title_h + (rh - im.height) // 2))
            d.rectangle([x, y + title_h, x + cw - 1, y + title_h + rh - 1], outline=(204, 200, 192), width=2)
    sheet.save(out_path)
    print(f'wrote {out_path}  {sheet.width}x{sheet.height}')


if __name__ == '__main__':
    front_cam = iso('front-left', yaw=FRONT_YAW)
    close_cam = iso('front-left', yaw=CLOSE_YAW, pitch=CLOSE_PITCH)
    st = Style(**GLOW_STYLE)
    tmp = f'{OUT}/.panels'
    os.makedirs(tmp, exist_ok=True)
    rows = []
    for name, title, fn, sub in VARIANTS:
        w = fn(V.build('B'))
        render(w, front_cam, f'{OUT}/{STEM}_{name}_front.png', scale=FRONT_SCALE, style=st,
               title=f'Accent study: {title}', note=sub, labels=front_labels(name))
        render(w, close_cam, f'{OUT}/{STEM}_{name}_entrance.png', scale=CLOSE_SCALE, style=st,
               clip=CLOSE_CLIP, title=f'Accent study: {title}, entrance and lavafalls',
               note=sub, labels=close_labels(name))
        pf, pc = f'{tmp}/{STEM}_{name}_f.png', f'{tmp}/{STEM}_{name}_c.png'
        render(w, front_cam, pf, scale=PANEL_FRONT_SCALE, style=Style(margin=16, **GLOW_STYLE))
        render(w, close_cam, pc, scale=PANEL_CLOSE_SCALE, style=Style(margin=16, **GLOW_STYLE),
               clip=CLOSE_CLIP)
        rows.append((title, sub, pf, pc))
    # lapis alternative: close-up only
    w = accent_gem(V.build('B'), gem=KEYSTONE_ALT)
    render(w, close_cam, f'{OUT}/{STEM}_gem_lapis_entrance.png', scale=CLOSE_SCALE, style=st,
           clip=CLOSE_CLIP, title='Accent study: lapis keystone alternative',
           note='As the gem variant, with a lapis block keystone instead of emerald.',
           labels=close_labels('gem', gem='Lapis'))
    compare_sheet(rows, f'{OUT}/{STEM}_compare.png')
