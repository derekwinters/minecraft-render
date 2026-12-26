"""Greymantle standard chunk vault: renders. The builder, every design constant and the rule
checks are in vault_kit.py; the constants here only say what to show.

    python -m blockrender scenes/greymantle/vault/standard_vault.py

    out/standard_vault_sheet.png         the standard on one sheet: plan, cutaway, section,
                                         network and the key numbers
    out/standard_vault_plan.png          one chunk at vault level (corner core)
    out/standard_vault_iso.png           cutaway from the north-west
    out/standard_vault_section.png       stepped section looking east, with the level ruler
    out/standard_vault_network.png       3 x 2 chunks: halls join on every chunk line
    out/standard_vault_core_options.png  the 7 core positions and the 8 orientations
    out/standard_vault_copper_slots.png  the 13 copper chest slots, recommended 4 ringed
    out/standard_vault_feed.png          section: hidden wall feed and the open ceiling line
    out/standard_vault_farmhouse.png     worked example: the farmhouse cottage, 2 plans
    out/standard_vault_farmhouse_iso.png worked example: the farmhouse lifted off its vault

Every view is drawn world-true (castlekit/handed.py: the design frame mirrored in x), so
in the plans north (the front) is at the bottom and east on the left.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import vault_kit as V                                   # noqa: E402  (sets the import paths)
from vault_kit import B, BAND, LOW, CEIL, CHUNK         # noqa: E402
from blockrender import World, render, ortho, iso, Style   # noqa: E402
from blockrender.render import font                     # noqa: E402
from castlekit import handed as H                       # noqa: E402
from castlekit.handed import L                          # noqa: E402
from PIL import Image, ImageDraw                        # noqa: E402

OUT = os.environ.get('OUT', 'out')
TILES = os.path.join(OUT, '_standard_vault')
PREFIX = 'standard_vault'
PLAN_SCALE = 56          # ESTIMATE (view only): px per block, one-chunk plans
ISO_SCALE = 48           # ESTIMATE (view only)
ISO_YAW = 28             # ESTIMATE (view only)
SECTION_SCALE = 52       # ESTIMATE (view only)
NETWORK_SCALE = 30       # ESTIMATE (view only): 3 x 2 chunks
PANEL_SCALE = 34         # ESTIMATE (view only): every core option panel (one scale)
MINI_SCALE = 8           # ESTIMATE (view only): orientation minis
FEED_SCALE = 58          # ESTIMATE (view only)
FARM_SCALE = 48          # ESTIMATE (view only): both farmhouse plans (one scale)
FARM_ISO_SCALE = 42      # ESTIMATE (view only)
FARM_LIFT = 12           # ESTIMATE (view only): the house drawn this many rows above its place
SHEET_SCALE = 30         # ESTIMATE (view only): the views on the standard sheet
FEED_CUT_Z = 6           # view only: the feed section cuts through slot 1 (z 6)
STYLE = Style(label_size=24, label_gap=14, glow=0.3)
PANEL_STYLE = Style(label_size=20, label_gap=10, glow=0.3, margin=20)
MINI_STYLE = Style(label_size=14, label_gap=6, glow=0.0, margin=8)
BG = (236, 233, 226)
INK = (30, 30, 30)
PURPLE = (140, 50, 170)  # deposit barrel over a copper chest
RED = (200, 60, 40)      # stair opening, top entry and approach at g
BLUE = (40, 90, 200)     # chunk lines / building walls above
SLOT_COL = {'spacer': (40, 110, 200), 'corner': (200, 110, 30), 'core': (140, 50, 170)}
CUT_TINT = (150, 40, 30, 45)


def top(x, y, z):
    return (x + .5, y + 1, z + .5)


def mid(x, y, z):
    return (x + .5, y + .5, z + .5)


def out(name):
    return os.path.join(OUT, f'{PREFIX}_{name}.png')


def tile(name):
    os.makedirs(TILES, exist_ok=True)
    return os.path.join(TILES, name + '.png')


def sub(w, keep):
    o = World()
    o.blocks = {p: b for p, b in w.blocks.items() if keep(p)}
    return o


def rect(x0, x1, z0, z1, y, col):
    a, b, c, d = (x0, y, z0), (x1 + 1, y, z0), (x1 + 1, y, z1 + 1), (x0, y, z1 + 1)
    return [(H.pt(p), H.pt(q), col) for p, q in ((a, b), (b, c), (c, d), (d, a))]


def plan_world(w, info):
    treads = set(info['treads'])
    return sub(w, lambda p: w.blocks[p].name not in ('hopper', 'lantern') and
               (-9 <= p[1] <= B + 1 or p in treads))


def plan_guides(info, barrels=True):
    g = []
    if barrels:
        for s in info['coppers'].values():
            x, z = s['at']
            g += rect(x, x, z, z, B + 1.2, PURPLE)
    c = info['core']
    cells = {(x, z) for x, y, z in c['slab_open'] if y == CEIL[1]} | {c['entry'], c['approach']}
    for x, z in cells:
        g += rect(x, x, z, z, B + 1.4, RED)
    return g


def tint(cells):
    """overlay: tint the given cut faces, each a list of 4 design points."""
    def draw(canvas, to_canvas):
        lay = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        for quad in cells:
            d.polygon([to_canvas(H.pt(p)) for p in quad], fill=CUT_TINT)
        canvas.alpha_composite(lay)
    return draw


def badges(items, r=18):
    """overlay: (text, design point, colour, ringed) -> a filled disc with the text."""
    fnt = font(19)

    def draw(canvas, to_canvas):
        d = ImageDraw.Draw(canvas)
        for text, p, col, ring in items:
            cx, cy = to_canvas(H.pt(p))
            rr = r + (2 if len(text) > 1 else 0)
            if ring:
                d.ellipse((cx - rr - 7, cy - rr - 7, cx + rr + 7, cy + rr + 7),
                          outline=(20, 20, 20), width=4)
            d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=col, outline=(255, 255, 255),
                      width=3)
            tw = d.textlength(text, font=fnt)
            d.text((cx - tw / 2, cy - 11), text, font=fnt, fill=(255, 255, 255))
    return draw


def grid_world(nx, nz, **kw):
    one, info = V.build('corner', **kw)
    w = World()
    for i in range(nx):
        for k in range(nz):
            for (x, y, z), b in one.blocks.items():
                w.blocks[(x + CHUNK * i, y, z + CHUNK * k)] = b
    return w, info


# ---------------------------------------------------------------- the standard: plan, iso, section
def plan(path=None, labels=True, scale=PLAN_SCALE, title=True):
    w, info = V.build('corner')
    labs = [
        L('Hall: the outer row of every chunk, walk g-6', top(0, -7, 8), 'right'),
        L('Stair and landing; open arches into the halls', top(3, -4, 6), 'right'),
        L('Iron door: the only way into the vault', mid(4, B, 3), 'right'),
        L('Vault ring, 1 thick', top(14, B + 1, 8), 'left'),
        L('30 double chests, 3 high, in 4 wall bays', top(13, B + 1, 10), 'left'),
        L('Copper chest in a wall slot (4 per vault)', top(13, LOW, 6), 'left'),
    ] if labels else []
    render(H.world(plan_world(w, info)), ortho('top'), path or out('plan'), labels=labs,
           scale=scale, guides=plan_guides(info), grid=labels, style=STYLE,
           title=('Standard chunk vault: plan at vault level (north / front at the bottom, '
                  'east on the left)') if title else None,
           note=('Purple: deposit barrel over a copper chest. Red dash: stair opening, top entry '
                 'and approach at ground level.') if labels else None)


def iso_view(path=None, labels=True, scale=ISO_SCALE, title=True):
    w, info = V.build('corner', ceiling=False)
    treads = set(info['treads'])
    cols = {p for s in info['coppers'].values() for p in s['col']}

    def keep(p):
        x, y, z = p
        if p in treads:
            return True
        if w.blocks[p].name == 'lantern' or y > BAND:
            return False
        if z <= 1 and x >= 5 and y > B:
            return False
        if x <= 1 and z >= 10 and y > B:
            return False
        return True
    labs = [
        L('Hall, walk g-6', top(8, -7, 0), 'right'),
        L('Arch, 2 high', mid(2, B, 1), 'right'),
        L('Stair: 5 treads, solid under', top(3, -3, 7), 'right'),
        L('Iron door', mid(4, B + 1, 3), 'right'),
        L('Copper chest under hoppers flush in the wall', mid(9, B + 1, 13), 'left'),
        L('Chest bays on the Model one room rules', top(13, B + 1, 8), 'left'),
    ] if labels else []
    render(H.world(sub(w, keep)), iso('front-right', yaw=ISO_YAW), path or out('iso'),
           labels=labs, scale=scale, style=STYLE,
           title=('Standard chunk vault: cutaway from the north-west (ceiling off, walls cut)'
                  if title else None))


def section(path=None, labels=True, scale=SECTION_SCALE, title=True):
    one, info = V.build('corner')
    big = World()
    for i in range(3):                                   # with neighbours: 2-wide halls
        for k in range(3):
            for (x, y, z), b in one.blocks.items():
                big.blocks[(x + CHUNK * (i - 1), y, z + CHUNK * (k - 1))] = b

    def cut(z):                                          # stepped: landing, stair, back wall
        return 2 if z <= 3 else (3 if z <= 8 else 4)
    pw = sub(big, lambda p: -2 <= p[2] <= 17 and cut(p[2]) <= p[0] <= 17 and p[1] >= -11
             and big.blocks[p].name != 'lantern')
    for x, z in {(x, z) for x, _, z in pw.blocks}:
        for y in (-11, -10, -9):
            if (x, y, z) not in pw.blocks:
                pw.put(x, y, z, V.NATURAL)
    faces = [[(x, y, z), (x, y + 1, z), (x, y + 1, z + 1), (x, y, z + 1)]
             for (x, y, z) in pw.blocks if x == cut(z)]
    labs = [
        L('Hall: 2 wide on the chunk line', top(2, -7, -1), 'right'),
        L('Arch, 2 high', mid(2, B, 1), 'right'),
        L('Iron door', mid(4, B + 1, 3), 'right'),
        L('Stair: 2 clear rows over every tread', top(3, -4, 6), 'right'),
        L('Chest column 3 high; sunken strip in front', mid(4, B + 1, 13), 'right'),
    ] if labels else []
    render(H.world(pw), ortho('right'), path or out('section'), labels=labs, scale=scale,
           title=('Standard chunk vault: stepped section looking east (north / front on the left)'
                  if title else None),
           ruler=labels, grid=False, overlay=tint(faces),
           ruler_vfmt=lambda y: ('g' if y == 0 else f'g{y:+d}') + f'  Y{V.G_WORLD_Y + y}',
           style=STYLE)


def network(path=None, labels=True, scale=NETWORK_SCALE, title=True):
    w, info = grid_world(3, 2)
    treads = set(info['treads'])
    pw = sub(w, lambda p: w.blocks[p].name != 'hopper' and
             (-9 <= p[1] <= B + 1 or (p[0] % 16, p[1], p[2] % 16) in treads
              or w.blocks[p].name == 'lantern'))
    g = []
    for x0 in (0, 16, 32, 48):
        g.append((H.pt((x0, B + 1, -1)), H.pt((x0, B + 1, 33)), BLUE))
    for z0 in (0, 16, 32):
        g.append((H.pt((-1, B + 1, z0)), H.pt((49, B + 1, z0)), BLUE))
    labs = [
        L('2-wide hall on every chunk line, under the lane', (16, B, 8), 'right'),
        L('2 x 2 crossing at a chunk corner', (32, B, 16), 'left'),
        L('Core: stair, landing, arches, iron door', top(3, B, 3), 'right'),
        L('Every chunk the same vault: 30 double chests, 4 golems', top(25, B, 24), 'right'),
        L('Chunk lines (blue)', (48, B + 1, 24), 'left'),
    ] if labels else []
    render(H.world(pw), ortho('top'), path or out('network'), labels=labs, scale=scale,
           guides=g, grid=labels, style=STYLE,
           title=('Standard vaults, 3 x 2 chunks: the halls join on every chunk line '
                  '(vault level, north at the bottom)') if title else None)


# ---------------------------------------------------------------- core options sheet
SYMS = [   # the 8 symmetries of the plot, on design cells (x, z)
    ('NW corner, west wall', lambda x, z: (x, z)),
    ('NW corner, north wall', lambda x, z: (z, x)),
    ('NE corner, east wall', lambda x, z: (15 - x, z)),
    ('NE corner, north wall', lambda x, z: (15 - z, x)),
    ('SW corner, west wall', lambda x, z: (x, 15 - z)),
    ('SW corner, south wall', lambda x, z: (z, 15 - x)),
    ('SE corner, east wall', lambda x, z: (15 - x, 15 - z)),
    ('SE corner, south wall', lambda x, z: (15 - z, 15 - x)),
]


def mini_world(fn):
    """Hall ring, ring and the corner core only, moved by fn."""
    c = V.CORES['corner']['core']
    treads = {(x, z) for x, z, _, _ in c['treads']}
    w = World()
    for x in range(16):
        for z in range(16):
            X, Z = fn(x, z)
            q = (x, z)
            if V.is_hall(x, z) or q in c['landing'] or q in c['arches']:
                w.put(X, 0, Z, V.HALL_FLOOR)
            elif V.is_ring(x, z):
                w.put(X, 1, Z, V.PAL['wall'])
            elif q in c['walls'] or q == c['entry']:
                w.put(X, 1, Z, V.PAL['wall_base'])
            elif q in treads:
                a, b = fn(x, z + 1)
                w.put(X, 1, Z, V.STAIRS, facing=V.DIRN[(a - X, b - Z)])
            elif q == c['door'][0]:
                w.put(X, 0, Z, 'iron_block')
            else:
                w.put(X, 0, Z, V.PAL['floor'])
    return w


def core_options():
    panels = []
    for k in V.CORE_ORDER:
        w, info = V.build(k, slots=[])
        o = info['opt']
        p = tile('core_' + k)
        render(H.world(plan_world(w, info)), ortho('top'), p, scale=PANEL_SCALE,
               guides=plan_guides(info, barrels=False), grid=True, style=PANEL_STYLE,
               title=f"{o['short']}: {info['double']} double chests, {info['golems_needed']} golems")
        panels.append((o['note'], Image.open(p).convert('RGB')))
    minis = []
    for i, (name, fn) in enumerate(SYMS):
        p = tile(f'mini{i}')
        render(H.world(mini_world(fn)), ortho('top'), p, scale=MINI_SCALE, style=MINI_STYLE)
        minis.append((name, Image.open(p).convert('RGB')))
    pad, ncol = 28, 4
    pw = max(p.width for _, p in panels)
    ph = max(p.height for _, p in panels) + 40
    W = ncol * pw + (ncol + 1) * pad
    head = 120
    H_ = head + 2 * ph + 3 * pad + 60
    sheet = Image.new('RGB', (W, H_), BG)
    d = ImageDraw.Draw(sheet)
    d.text((pad, 26), 'Service core options: vault-level plans at one scale, north at the bottom, '
           'east on the left', font=font(40), fill=INK)
    d.text((pad, 80), 'Red dash: stair opening, top entry and approach; the building floor must '
           'cover them. Copper chests go in wall slots (see the slot plan).',
           font=font(24, bold=False), fill=(70, 70, 70))
    fn_ = font(21, bold=False)
    for i, (note, p) in enumerate(panels):
        r, cl = divmod(i, ncol)
        x = pad + cl * (pw + pad)
        y = head + pad + r * (ph + pad)
        sheet.paste(p, (x + (pw - p.width) // 2, y))
        tw = d.textlength(note, font=fn_)
        d.text((x + (pw - tw) / 2, y + p.height + 6), note, font=fn_, fill=(60, 60, 60))
    # the 8th cell: the orientations
    x0 = pad + 3 * (pw + pad)
    y0 = head + pad + ph + pad
    d.text((x0, y0), 'Any of 8 orientations (corner core drawn):', font=font(22), fill=INK)
    mw = max(m.width for _, m in minis)
    mh = max(m.height for _, m in minis)
    gap = max(4, (pw - 4 * mw) // 3)
    fm = font(16, bold=False)
    for i, (name, m) in enumerate(minis):
        r, cl = divmod(i, 4)
        x = x0 + cl * (mw + gap)
        y = y0 + 44 + r * (mh + 56)
        sheet.paste(m, (x, y))
        for j, part in enumerate(name.split(', ')):
            d.text((x, y + mh + 2 + 18 * j), part, font=fm, fill=(40, 40, 40))
    sheet.save(out('core_options'))


# ---------------------------------------------------------------- copper slots
def copper_slots():
    w, info = V.build('corner', slots=[s[0] for s in V.SLOTS], golems=False)
    for n in V.RECOMMENDED:
        s = info['coppers'][n]
        gx, gz = s['golem']
        w.put(gx, s['golem_y'], gz, 'copper_golem',
              facing=V.DIRN[(s['at'][0] - gx, s['at'][1] - gz)])
    items = [(str(n), top(s[2][0], B + 1, s[2][1]), SLOT_COL[s[1]], n in V.RECOMMENDED)
             for s in V.SLOTS for n in [s[0]]]
    labs = [
        L('Spacer slots 1-6: chest at the foot of a spacer, costs no chest', (14.0, B + 2, 9.5),
          'left'),
        L('Corner slots 7-12: the end of an L-pillar or end pillar', (14.0, B + 2, 12.5), 'left'),
        L('Core-wall slot 13', (4.0, B + 2, 9.5), 'right'),
        L('Golem waits on the strip in front of its slot', mid(12, LOW, 6), 'left'),
    ]
    render(H.world(plan_world(w, info)), ortho('top'), out('copper_slots'), labels=labs,
           scale=PLAN_SCALE, grid=True, style=STYLE, overlay=badges(items),
           title='Copper chest slots (corner core): ringed = recommended set 1, 3, 5, 13',
           note=('Every copper chest and its hoppers sit in a wall line, flush with the chest '
                 'fronts. Blue: spacer slot (g-7). Orange: corner slot (g-7). Purple: core wall '
                 '(g-6). About 4 copper chests per 30-36 double chests.'))


# ---------------------------------------------------------------- feed
def feed():
    w, info = V.feed_build()
    barrels = {s['barrel'] for s in info['coppers'].values()}
    for z in range(2, 14):                               # a full-size building's walls
        for y in range(0, 3):
            for x in (2, 13):
                if (x, y, z) not in barrels:
                    w.put(x, y, z, V.BLDG_WALL_BLOCK)
    for x in range(3, 13):
        for y in range(0, 3):
            if (x, y, 13) not in barrels:
                w.put(x, y, 13, V.BLDG_WALL_BLOCK)
    zc = FEED_CUT_Z
    pw = sub(w, lambda p: zc <= p[2] <= 14 and 1 <= p[0] <= 14 and -9 <= p[1] <= 2
             and w.blocks[p].name != 'lantern')
    faces = [[(x, y, zc), (x + 1, y, zc), (x + 1, y + 1, zc), (x, y + 1, zc)]
             for (x, y, z) in pw.blocks if z == zc]
    ob = V.OPEN_FEED['barrel']
    hb = V.HIDDEN_FEED['barrel']
    n_open = len(info['coppers'][V.OPEN_FEED['slot']]['col'])
    labs = [
        L('Barrel anywhere on the floor', mid(*ob), 'right'),
        L('Line at g-2: shows in the vault ceiling, the floor above stays whole',
          mid(10, CEIL[0], zc), 'right'),
        L(f'Down the spacer pillar to the copper chest ({n_open} hoppers)', mid(13, -4, zc), 'left'),
        L('Barrel set in a wall over a slot: no line, hidden', mid(*hb), 'left'),
        L('Golem on the strip', mid(12, LOW, zc), 'left'),
    ]
    g = []
    for bx, by, bz in (ob, hb):                          # outline both barrels' front faces
        q = [(bx, by, bz), (bx + 1, by, bz), (bx + 1, by + 1, bz), (bx, by + 1, bz)]
        g += [(H.pt(q[i]), H.pt(q[(i + 1) % 4]), PURPLE) for i in range(4)]
    render(H.world(pw), ortho('front'), out('feed'), labels=labs, scale=FEED_SCALE, style=STYLE,
           overlay=tint(faces), guides=g,
           title=f'Feed: section at z {zc} looking south (east on the left), building walls on '
                 'the plot lines 2 and 13')


# ---------------------------------------------------------------- farmhouse example
def farm_surface():
    w, info = V.farm_build()
    opens = set(info['core']['slab_open'])
    hw, _ = V.house_world()
    for x in range(16):
        for z in range(16):
            if (x, -1, z) in opens or w.blocks.get((x, -1, z)) and w.blocks[(x, -1, z)].name == 'hopper':
                continue
            w.put(x, -1, z, 'gravel' if not V.is_usable(x, z) else 'grass_block')
    for p, b in hw.blocks.items():
        cur = w.blocks.get(p)
        if cur is None or cur.name not in ('hopper', 'barrel'):
            w.blocks[p] = b
    for p in V.FARM_YARD_COVER:
        w.put(*p, 'dirt_path')
    for p in opens:
        w.blocks.pop(p, None)
    return w, info


def farmhouse():
    CK = V.cottage()['CK']
    w, info = farm_surface()
    g = rect(*CK.BODY, 1.3, BLUE)
    for s in info['coppers'].values():
        x, _, z = s['barrel']
        g += rect(x, x, z, z, 2.2, PURPLE)
    c = info['core']
    for x, z in {(x, z) for x, y, z in c['slab_open'] if y == V.FARM_FLOOR_Y} | {c['entry']}:
        g += rect(x, x, z, z, 2.4, RED)
    labs = [
        L('Farmhouse in place: no move', top(4, 2, 7), 'right'),
        L('Deposit barrels (4): lines hidden in the raised floor', top(5, 1, 9), 'right'),
        L("Cellar stair opening: the kit's own", top(10, 0, 9), 'left'),
    ]
    render(H.world(sub(w, lambda p: p[1] <= 1 and w.blocks[p].name != 'lantern')), ortho('top'),
           tile('farm_surface'), labels=labs, scale=FARM_SCALE, guides=g, grid=True,
           style=PANEL_STYLE, title='Main floor (walk y 1)')
    w, info = V.farm_build()
    names = {'E': 'E', 'K': 'K', 'CD': 'CD', 'W': 'W'}
    items = [(names[n], top(s['at'][0], B + 1, s['at'][1]),
              SLOT_COL['core' if s['y'] == B else 'spacer'], False)
             for n, s in info['coppers'].items()]
    labs = [
        L('Arch into the front hall', top(10, -7, 1), 'left'),
        L('Iron door', mid(9, B + 1, 3), 'right'),
        L("The cottage's own stair: 7 treads", top(10, -3, 7), 'left'),
        L('Copper chests E, K, CD in the core walls; W in a spacer', (3.0, B + 2, 10.0), 'right'),
    ]
    render(H.world(plan_world(w, info)), ortho('top'), tile('farm_vault'), labels=labs,
           scale=FARM_SCALE, guides=rect(*CK.BODY, B + 2.2, BLUE), grid=True, style=PANEL_STYLE,
           overlay=badges(items),
           title=f"Vault (walk g-6): {info['double']} double chests, {len(info['coppers'])} golems")
    ps = [Image.open(tile(k)).convert('RGB') for k in ('farm_surface', 'farm_vault')]
    pad, th = 30, 120
    W = max(p.width for p in ps) + 2 * pad
    sheet = Image.new('RGB', (max(W, 1900), th + sum(p.height for p in ps) + 2 * pad), BG)
    d = ImageDraw.Draw(sheet)
    d.text((pad, 22), 'Worked example: the farmhouse cottage (Jarngard ward 1, plot 3, 2) over the '
           'standard vault', font=font(34), fill=INK)
    d.text((pad, 72), 'Its own cellar stair is the core. One scale, north at the bottom, east on the '
           'left. Blue: house walls. Purple: deposit barrel. Red: stair opening.',
           font=font(22, bold=False), fill=(70, 70, 70))
    y = th
    for p in ps:
        sheet.paste(p, (pad, y))
        y += p.height + pad
    sheet.save(out('farmhouse'))


def farmhouse_iso():
    w, info = V.farm_build(ceiling=False)
    treads = set(info['treads'])
    cols = {p for s in info['coppers'].values() for p in s['col']}

    def keep(p):
        x, y, z = p
        if p in treads or (p in cols and y < CEIL[0]):
            return True
        if w.blocks[p].name in ('lantern', 'barrel') or y > BAND:
            return False
        if z <= 1 and y > B and not (x == 10 or V.is_hall(x, z) and y < B):
            return False
        if x <= 1 and y > B:
            return False
        return True
    o = sub(w, keep)
    hw, _ = V.house_world()
    for (x, y, z), b in hw.blocks.items():
        if y >= 0 and b.name != 'lantern':
            o.blocks[(x, y + FARM_LIFT, z)] = b
    for s in info['coppers'].values():
        x, y, z = s['barrel']
        o.put(x, y + FARM_LIFT, z, 'barrel')
    g = [(H.pt((x + .5, y + FARM_LIFT, z + .5)), H.pt((x + .5, CEIL[0], z + .5)), PURPLE)
         for x, y, z in (s['barrel'] for s in info['coppers'].values())]
    labs = [
        L(f'Farmhouse lifted off (drawn {FARM_LIFT} rows up)', top(4, 4 + FARM_LIFT, 6), 'right'),
        L('Front hall, arch into the landing', top(10, -7, 0), 'left'),
        L("The cottage's stair: 7 treads, solid under", top(10, -2, 8), 'left'),
        L('Barrel lines drop to copper chests in the walls', mid(2, -4, 9), 'right'),
        L('36 double chests, 4 golems', top(13, B + 1, 6), 'left'),
    ]
    render(H.world(o), iso('front-right', yaw=ISO_YAW), out('farmhouse_iso'), labels=labs,
           scale=FARM_ISO_SCALE, guides=g, style=STYLE,
           title='Farmhouse over the standard vault: cutaway from the north-west (ceiling off)')


# ---------------------------------------------------------------- the standard sheet
SHEET_RULES = [
    'Dig every chunk g-9..g-1 before building (Jarngard: Y 84..92, g = Y 93). Vault walk g-6, 4 clear rows.',
    'Outer row of each chunk = hall: neighbours join into 2-wide halls on every chunk line.',
    'Ring 1 thick on rows 1 / 14; vault 12 x 12 on rows 2..13; chests 3 high on the Model one room rules.',
    'Core: corner standard (30 double chests, 4 golems), 8 orientations; slide in 2 (36) or 4 / middle (33);',
    '   deep: straight stair from any ring or a U-stair (33). One iron door, open arches to the halls.',
    'Copper chests in wall slots (recommended 1, 3, 5, 13), ~4 per vault. Barrel anywhere on the floor:',
    '   hidden in a wall over a slot, else a line at g-2 seen in the vault ceiling (about 20 hoppers max).',
]


def sheet():
    views = [('Plan at vault level', 'sheet_plan', plan),
             ('Cutaway from the north-west', 'sheet_iso', iso_view),
             ('Section looking east', 'sheet_section', section),
             ('3 x 2 chunks: the hall network', 'sheet_network', network)]
    imgs = []
    for head, name, fn in views:
        p = tile(name)
        fn(path=p, labels=False, scale=SHEET_SCALE if name != 'sheet_network' else SHEET_SCALE // 2,
           title=False)
        imgs.append((head, Image.open(p).convert('RGB')))
    pad = 30
    cw = max(i.width for _, i in imgs)
    rh = [max(imgs[0][1].height, imgs[1][1].height), max(imgs[2][1].height, imgs[3][1].height)]
    head_h, cap = 100, 46
    rules_h = 46 * len(SHEET_RULES) + 40
    W = 2 * cw + 3 * pad
    Hh = head_h + 2 * cap + sum(rh) + 3 * pad + rules_h
    s = Image.new('RGB', (W, Hh), BG)
    d = ImageDraw.Draw(s)
    d.text((pad, 28), 'Greymantle standard chunk vault', font=font(46), fill=INK)
    y = head_h
    for r in range(2):
        for c in range(2):
            head, im = imgs[2 * r + c]
            x = pad + c * (cw + pad)
            d.text((x, y), head, font=font(28), fill=INK)
            s.paste(im, (x + (cw - im.width) // 2, y + cap))
        y += cap + rh[r] + pad
    d.rounded_rectangle((pad, y, W - pad, y + rules_h - 10), radius=14, fill=(255, 255, 255),
                        outline=(190, 186, 178), width=2)
    for i, t in enumerate(SHEET_RULES):
        d.text((pad + 24, y + 20 + 46 * i), t, font=font(26, bold=not t.startswith('   ')),
               fill=(40, 40, 40))
    s.save(out('sheet'))


VIEWS = dict(sheet=sheet, plan=plan, iso=iso_view, section=section, network=network,
             core_options=core_options, copper_slots=copper_slots, feed=feed,
             farmhouse=farmhouse, farmhouse_iso=farmhouse_iso)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for k in ([a for a in sys.argv[1:] if a in VIEWS] or list(VIEWS)):
        VIEWS[k]()
        print('wrote', k)
