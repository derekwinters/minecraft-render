"""Ward 1 front wall: texture and depth mockups (PROPOSAL, Dec 2026).

Ward 1's front curtain was built in game close to the stone wall rail design
(greymantle curtain variant 'buttressed_wallrail') with a different corner tower, and the
user found it boring: in game the stone bricks blend smoothly, and the black block outlines
of the design renders had made plain brick look busier than it is. These mockups are
drawn WITHOUT block outlines and with soft edge shading (Style ao), closer to the game,
all from one viewpoint so they compare fairly:

    python -m blockrender scenes/jarngard/wall_texture/wall_texture_scene.py

    out/wall_texture_a_as_built.png     (a) as built, approximating the in-game screenshot
    out/wall_texture_b_texture.png      (b) (a) + block mix only: cobble / andesite / mossy
                                            low, clean brick high
    out/wall_texture_c_fortress.png     (c) fortress: built-out arches, deepslate string
                                            course, tall arrow slit per bay, block mix,
                                            corbelled crenellated tower top
    out/wall_texture_d_gothic.png       (d) gothic: twin pointed deepslate lancets per bay,
                                            set 2 deep, a banner per bay, block mix, tower
                                            with overhang and a deepslate spire with purple
                                            glass (echoing the enchanting tower)
    out/wall_texture_compare.png        (e) a to d side by side
    out/wall_texture_c_bay.png          close-up of one bay of (c), labelled
    out/wall_texture_d_bay.png          close-up of one bay of (d), labelled

Every mockup starts from ward 1's own blocks: the ring built from the ward file with the
'buttressed_wallrail' curtain (the greymantle castlekit, unchanged), cropped to the front
run between the north-west corner tower and the gatehouse, as
scenes/greymantle/curtain_wallrail_section.py does. Nothing in the ward file or the
greymantle style changes. Coordinates below are the ward's design frame (x east along the
front wall, y up from the walking level, z into the ward; rz0 the field face); the views
are mirrored world-true by castlekit/handed.py (west, the corner tower, on the right, as
in the screenshot).

Wall numbers (CODE, greymantle styles/greymantle.json and the curtain form): the wall is
4 thick (field face rows d 0..3), solid from the ground to the walk, people stand on the
walk at g + 6; the parapet is corbelled 1 out (d -1), so the walk is 3 wide (d 0..2) with
the inner railing on d 3. Buttresses (1 out to the corbel row, 2 out at the foot) stand
under the lantern posts every 10 (world X 2650, 2660, 2670), so a bay is 9 blocks clear.
Every proposal here adds blocks on the field side at d -1 (in front of the face, flush with
the buttress faces) and below the walk; the walk, the rail and the posts are untouched.
The gothic mockup also clears the face row (d 0) inside its lancets (rows 1..3), leaving the
wall 3 thick there below rows 4..5 that carry the walk.
"""
import os
import random
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
GREY = os.path.join(ROOT, 'scenes', 'greymantle')       # the greymantle style: kits and data
sys.path.insert(0, GREY)
sys.path.insert(0, ROOT)

from PIL import Image, ImageDraw                        # noqa: E402

from blockrender import World, Block, render, iso, Style   # noqa: E402
from blockrender.render import BG, INK, font            # noqa: E402
from castlekit import Ward                              # noqa: E402
from castlekit import handed as H                       # noqa: E402
from check_identity import RING_IDS                     # noqa: E402

OUT = 'out'
NAME = 'wall_texture'
WARD = 'v10_ward'
VARIANT = 'buttressed_wallrail'   # USER, Dec 2026: the curtain approved for ward 1

# ---------------------------------------------------------------- the crop (design frame)
CONTEXT_X = (19, 62)        # DERIVED (view only): the corner tower (x 20..27), the whole free
                            # front run (x 28..57) and the west end of the gatehouse
FIELD_OUT = 3               # DERIVED: rows in front of the field face kept (buttress foot 2 out,
                            # tower skirt, overhangs)
WARD_IN = 5                 # DERIVED (view only): rows behind the field face kept: the wall (4)
                            # and the tower (8 deep from 2 out) without the west curtain behind it
GROUND_PAD = 4              # ESTIMATE (view only): grass strip around the section, in blocks
GROUND_BLOCK = 'grass_block'  # ESTIMATE (view only): the ground drawn for context

# ---------------------------------------------------------------- as built (the in-game screenshot)
HOLE_ROW = 3                # COUNT, approximate (screenshot): a row of 1 x 1 dark holes, 1 deep, in
                            # the bay nearest the gatehouse (x 45..53), on every other column (under
                            # the corbel teeth, staggered against the recesses)
HOLE_BAYS = (2,)            # COUNT (screenshot): only that bay has the holes (bays counted 0.. from
                            # the tower)
RECESS_ROW = 2              # COUNT, approximate (screenshot): a row of 1 x 1 recesses, 1 deep, just
                            # above the cobblestone, on every other column (between the teeth), in
                            # every bay; row 2, since the design's plinth stair would hide row 1
BUTTRESS_GRID = 10          # USER: buttresses under the lantern posts, every 10 world X
TOWER_BOX = (20, 27, 20, 27)  # CODE: the corner tower's 8 x 8 footprint (design x0, x1, z0, z1),
                            # 2 out from the field face; the as-built tower stands on it
TOWER_TOP = 16              # ESTIMATE (screenshot: the tower body about twice the wall's height to
                            # its rail top, g + 8): the tower body rows g .. g + 15
TOWER_PRONG = 4             # ESTIMATE (screenshot): the "two-prong" top: a 2 x 2 pillar on each
                            # corner rising 4 above the deck (two seen from the field)
TOWER_SKIRT = 'polished_andesite'   # ESTIMATE (screenshot: a light smooth base course): the
                            # base ring 1 out at row 0, slab ledge at row 1

# ---------------------------------------------------------------- proposals (ESTIMATE)
ARCH_ROW = 4                # PROPOSAL: the arch crown row, the row of the second corbel tier (its
                            # teeth go), just under the parapet corbels at row 5 (walk - 1)
ARCH = 'deepslate_bricks'   # PROPOSAL: contrast for arches, piers' heads and the string course
ARCH_STAIRS = 'deepslate_brick_stairs'
COURSE_ROW = 5              # CODE: the parapet corbel row (walk - 1); in (c) and (d) its stairs and
                            # the post corbels turn deepslate: a dark string course under the walk
SLIT_ROWS = (1, 3)          # PROPOSAL: (c) a 1 x 3 arrow slit mid-bay, rows 1..3, 2 deep (d 0..1)
SLIT_DEPTH = 2
LANCET_CARVE = True         # PROPOSAL: (d) the face row inside each lancet cleared 1 deep (rows
                            # 1..3), so the lancet is 2 deep behind its arch
BANNER_ROW = 4              # PROPOSAL: (d) a red banner on the pier between the lancets, top at row 4
TOWER_SLITS = (3, 9)        # PROPOSAL: (c, d) rows of tower slits, 1 x 3, on the faces seen
SPIRE_STEP = 3              # PROPOSAL: (d) spire rows per step in (6 x 6 -> 4 x 4 -> 2 x 2)
SPIRE_GLASS = 'purple_stained_glass'   # PROPOSAL: (d) a purple light in each spire face
TEXTURE_SALT = 'jarngard-wall-1'       # PROPOSAL: the block mix seed (stable between runs)
# Block mix by row above the walking level: weights at the foot (row 1) fade linearly to
# those at TEXTURE_FADE rows up; the base course (row 0 and below) has its own mix.
TEXTURE_BASE = [('cobblestone', 0.50), ('mossy_cobblestone', 0.22), ('andesite', 0.16),
                ('stone', 0.12)]
TEXTURE_LOW = [('stone_bricks', 0.36), ('cobblestone', 0.12), ('andesite', 0.12),
               ('stone', 0.08), ('mossy_stone_bricks', 0.16), ('cracked_stone_bricks', 0.16)]
TEXTURE_HIGH = [('stone_bricks', 0.94), ('cracked_stone_bricks', 0.06), ('andesite', 0.0),
                ('stone', 0.0), ('mossy_stone_bricks', 0.0), ('cobblestone', 0.0)]
TEXTURE_FADE = 7
DEEPSLATE_MIX = [('deepslate_bricks', 0.8), ('cracked_deepslate_bricks', 0.2)]

# ---------------------------------------------------------------- views
YAW = 20                    # ESTIMATE (view only): turned from straight-on toward the east, so the
                            # tower's east face shows a little, as in the screenshot
PITCH = 9                   # ESTIMATE (view only): the lowest look-down that still shows the walk
                            # line; the library has no perspective camera (orthographic only)
BAY_YAW = 24                # ESTIMATE (view only): close-ups
BAY_PITCH = 14
BAY_X = (33, 45)            # DERIVED: one full bay (x 35..43) with its two buttresses
LABEL_SIZE = 26             # ESTIMATE (view only)
MIN_LONG = 1800             # ESTIMATE (view only): long side of each picture, px
STYLE = dict(outline=1.0, silhouette=1.0, ao=0.5, ao_width=0.5, sky=0.6, sky_full=15,
             sky_span=3, label_size=LABEL_SIZE, label_gap=12)
#                           ESTIMATE (view only): outlines and silhouette lines off; soft edge
#                           shading (ao) and sky-light darkening from full sky (15) down, so a
#                           1-deep hole or a face under an arch reads darker, as in game
VIEW_SCALE = 38            # ESTIMATE (view only): px per block, the four views (one scale, so they
                            # compare 1:1)
TILE_SCALE = 22             # ESTIMATE (view only): px per block, the comparison sheet's tiles
TILES = os.path.join(OUT, '_' + NAME)   # the sheet's intermediate tiles (not site images)


def crop(w, keep):
    out = World()
    out.blocks = {p: b for p, b in w.blocks.items() if keep(*p)}
    return out


def copy(w):
    out = World()
    out.blocks = dict(w.blocks)
    return out


def pick(mix, pos, salt):
    r = random.Random(zlib.crc32(f'{pos}{salt}'.encode())).random()
    acc = 0.0
    for name, f in mix:
        acc += f
        if r < acc:
            return name
    return mix[-1][0]


class Site:
    """The cropped front wall and what the mockups need to know about it."""

    def __init__(self):
        wd = Ward(WARD)
        w, own, _, _ = wd.build(ids=RING_IDS, curtain=True, variants={'curtain': VARIANT})
        self.wd, self.g, self.rz0 = wd, wd.g, wd.ring[2]
        self.walk = wd.style.p.wall_walk
        x0, x1 = CONTEXT_X
        z0, z1 = self.rz0 - FIELD_OUT, self.rz0 + WARD_IN
        tower = set(own['corner_fl'])
        self.base = crop(w, lambda x, y, z: x0 <= x <= x1 and z0 <= z <= z1 and y >= self.g - 1
                         and (x, y, z) not in tower)
        plain(self.base)       # COUNT (screenshot): plain stone bricks in game, so the style's
        #                        cracked / mossy weathering mix is taken out of every mockup
        self.box = (x0 - GROUND_PAD, x1 + GROUND_PAD, z0 - GROUND_PAD, z1)
        g, d = self.g, self.rz0 - 1
        # piers on the field plane d -1 at the middle row: the tower face, the buttresses, the
        # gatehouse; the bays are the clear runs between them
        self.tower_x1 = TOWER_BOX[1]
        cols = [x for x in range(self.tower_x1 + 1, x1 + 1)
                if self.base.get(x, g + 3, d) is not None]
        X = lambda x: wd.xz(x, self.rz0)[0]               # noqa: E731  design x -> world X
        self.buttresses = [x for x in cols if X(x) % BUTTRESS_GRID == 0]
        self.gate_x = min(x for x in cols if x not in self.buttresses)
        edges = [self.tower_x1] + self.buttresses + [self.gate_x]
        self.bays = [(a + 1, b - 1) for a, b in zip(edges, edges[1:]) if b - a > 1]

    def Y(self, row):
        return self.g + row


# ---------------------------------------------------------------- shared edits
def plain(w):
    for p, b in list(w.items()):
        if b.name in ('cracked_stone_bricks', 'mossy_stone_bricks'):
            w.put(*p, 'stone_bricks', **b.props)


def as_built_tower(s, w):
    """The as-built corner tower (ESTIMATE from the screenshot): a plain stone-brick block on the
    design footprint, a light base course, a 2 x 2 pillar on each corner above the deck."""
    x0, x1, z0, z1 = TOWER_BOX
    g = s.g
    w.fill(x0 - 1, g - 1, z0 - 1, x1 + 1, g - 1, z1 + 1, 'cobblestone')
    w.fill(x0, g, z0, x1, g + TOWER_TOP - 1, z1, 'stone_bricks')
    for x in range(x0 - 1, x1 + 2):
        for z in range(z0 - 1, z1 + 2):
            if x in (x0 - 1, x1 + 1) or z in (z0 - 1, z1 + 1):
                if w.get(x, g, z) is None:
                    w.put(x, g, z, TOWER_SKIRT)
                    w.put(x, g + 1, z, TOWER_SKIRT + '_slab', type='bottom')
    return x0, x1, z0, z1


def prongs(s, w):
    x0, x1, z0, z1 = TOWER_BOX
    top = s.Y(TOWER_TOP)
    for cx in (x0, x1 - 1):
        for cz in (z0, z1 - 1):
            w.fill(cx, top, cz, cx + 1, top + TOWER_PRONG - 1, cz + 1, 'stone_bricks')


def user_experiments(s, w):
    """The as-built texture experiment: 1 x 1 recesses at RECESS_ROW in every bay on the columns
    between the corbel teeth, 1 x 1 holes at HOLE_ROW under the teeth in the bay nearest the
    gatehouse."""
    rz0 = s.rz0
    for i, (a, b) in enumerate(s.bays):
        for x in range(a, b + 1):
            if s.base.get(x, s.Y(ARCH_ROW), rz0 - 1) is None:       # between teeth
                w.remove(x, s.Y(RECESS_ROW), rz0)
            elif i in HOLE_BAYS:                                     # under a tooth
                w.remove(x, s.Y(HOLE_ROW), rz0)


def as_built(s):
    w = copy(s.base)
    as_built_tower(s, w)
    prongs(s, w)
    user_experiments(s, w)
    return w


def texture(s, w):
    """Idea 5: a seeded block mix, rough at the foot, clean brick high up."""
    for (x, y, z), b in list(w.items()):
        row = y - s.g
        if b.props:
            continue
        if b.name == 'cobblestone' and row <= 0:
            w.put(x, y, z, pick(TEXTURE_BASE, (x, y, z), TEXTURE_SALT))
        elif b.name == 'stone_bricks' and row >= 1:
            t = min(max((row - 1) / TEXTURE_FADE, 0.0), 1.0)
            mix = [(n, lo * (1 - t) + hi * t) for (n, lo), (_, hi) in zip(TEXTURE_LOW, TEXTURE_HIGH)]
            w.put(x, y, z, pick(mix, (x, y, z), TEXTURE_SALT))
        elif b.name == 'deepslate_bricks':
            w.put(x, y, z, pick(DEEPSLATE_MIX, (x, y, z), TEXTURE_SALT))


def string_course(s, w):
    """Idea 2: the parapet corbel row (row 5, d -1) in deepslate: a dark line under the walk."""
    y, d = s.Y(COURSE_ROW), s.rz0 - 1
    for x in range(s.tower_x1 + 1, s.gate_x):
        b = w.get(x, y, d)
        if b is None:
            continue
        if b.name == 'stone_brick_stairs':
            w.put(x, y, d, ARCH_STAIRS, **b.props)
        elif b.name in ('stone_bricks', 'cracked_stone_bricks', 'mossy_stone_bricks'):
            w.put(x, y, d, ARCH)


def clear_teeth(s, w, a, b):
    for x in range(a, b + 1):
        w.remove(x, s.Y(ARCH_ROW), s.rz0 - 1)


def segmental_arch(s, w, a, b):
    """(c) A flat arch at d -1 across the bay a..b: a deepslate crown row at ARCH_ROW,
    upside-down stair springers against each pier one row lower, a chiseled keystone."""
    d, top = s.rz0 - 1, s.Y(ARCH_ROW)
    for x in range(a, b + 1):
        w.put(x, top, d, ARCH)
    if b - a >= 4:
        w.put(a, top - 1, d, ARCH_STAIRS, facing='-x', half='top')
        w.put(b, top - 1, d, ARCH_STAIRS, facing='+x', half='top')
        if (b - a) % 2 == 0:
            w.put((a + b) // 2, top, d, 'chiseled_deepslate')


def pointed_arch(s, w, a, b, carve=False):
    """(d) A pointed arch at d -1 over a..b: each column, from the piers inward, a step
    higher: an upside-down stair springer with deepslate above it up to ARCH_ROW."""
    d, top = s.rz0 - 1, s.Y(ARCH_ROW)
    n = (b - a + 1) // 2
    for i in range(n):
        for x, f in ((a + i, '-x'), (b - i, '+x')):
            ys = top - (n - 1 - i)
            w.put(x, ys, d, ARCH_STAIRS, facing=f, half='top')
            for y in range(ys + 1, top + 1):
                w.put(x, y, d, ARCH)
            if carve:
                for y in range(s.Y(1), ys):
                    w.remove(x, y, s.rz0)
    if (b - a) % 2 == 0:                                   # odd width: a keystone on the middle
        w.put(a + n, top, d, 'chiseled_deepslate')
        if carve:
            for y in range(s.Y(1), top):
                w.remove(a + n, y, s.rz0)


def fill_experiments(s, w):
    """The as-built holes and recesses filled back (they would fight the new features)."""
    for a, b in s.bays:
        for x in range(a, b + 1):
            for row in (RECESS_ROW, HOLE_ROW):
                if w.get(x, s.Y(row), s.rz0) is None:
                    w.put(x, s.Y(row), s.rz0, 'stone_bricks')


def tower_overhang(s, w, crenels=True, role='stone_bricks'):
    """(c, d) Corbelled tower top: upside-down deepslate stairs 1 out on every column
    under the deck, a parapet ring 1 out on them; crenellated (merlons on alternate blocks
    with deepslate slab caps) or a plain low ring."""
    x0, x1, z0, z1 = TOWER_BOX
    top = s.Y(TOWER_TOP)
    ring = [(x, z) for x in range(x0 - 1, x1 + 2) for z in range(z0 - 1, z1 + 2)
            if x in (x0 - 1, x1 + 1) or z in (z0 - 1, z1 + 1)]
    for x, z in ring:
        corner = x in (x0 - 1, x1 + 1) and z in (z0 - 1, z1 + 1)
        f = '+z' if z == z0 - 1 else '-z' if z == z1 + 1 else '+x' if x == x0 - 1 else '-x'
        if corner:
            w.put(x, top - 1, z, ARCH)
        else:
            w.put(x, top - 1, z, ARCH_STAIRS, facing=f, half='top')
        w.put(x, top, z, role)
        if crenels:
            if (x + z) % 2 == 0 or corner:
                w.put(x, top + 1, z, role)
                w.put(x, top + 2, z, 'deepslate_brick_slab', type='bottom')
            else:
                w.put(x, top + 1, z, 'deepslate_brick_slab', type='bottom')
    w.fill(x0, top - 1, z0, x1, top - 1, z1, 'stone_bricks')   # the deck


def tower_slits(s, w, h=3):
    x0, x1, z0, z1 = TOWER_BOX
    cx = (x0 + x1) // 2
    cz = (z0 + z1) // 2
    for row in TOWER_SLITS:
        for k in range(h):
            y = s.Y(row + k)
            w.remove(cx, y, z0)                            # field face
            w.remove(x1, y, cz)                            # east face (seen in the view)
            w.remove(cx, y, z0 + 1)                        # 2 deep, so it reads dark
            w.remove(x1 - 1, y, cz)


def spire(s, w):
    """(d) A stepped deepslate-tile spire inside the parapet: 6 x 6, 4 x 4, 2 x 2, each
    SPIRE_STEP rows with a ring of tile stairs on its top row, purple glass in each face
    of the first step, a deepslate-tile wall finial."""
    x0, x1, z0, z1 = TOWER_BOX
    y = s.Y(TOWER_TOP)
    for k in range(3):
        a0, a1, b0, b1 = x0 + 1 + k, x1 - 1 - k, z0 + 1 + k, z1 - 1 - k
        for r in range(SPIRE_STEP):
            for x in range(a0, a1 + 1):
                for z in range(b0, b1 + 1):
                    edge = x in (a0, a1) or z in (b0, b1)
                    if r == SPIRE_STEP - 1 and edge and k < 2:
                        f = '+z' if z == b0 else '-z' if z == b1 else '+x' if x == a0 else '-x'
                        w.put(x, y, z, 'deepslate_tile_stairs', facing=f)
                    else:
                        w.put(x, y, z, 'deepslate_tiles')
            if k == 0 and r == 1:
                mx = (a0 + a1) // 2
                mz = (b0 + b1) // 2
                for x, z in ((mx, b0), (mx + 1, b0), (a1, mz), (a1, mz + 1),
                             (a0, mz), (a0, mz + 1), (mx, b1), (mx + 1, b1)):
                    w.put(x, y, z, SPIRE_GLASS)
            y += 1
    for x in (x0 + 3, x0 + 4):
        for z in (z0 + 3, z0 + 4):
            w.put(x, y, z, 'deepslate_tiles')
            w.put(x, y + 1, z, 'deepslate_tile_slab', type='bottom')
    w.put(x0 + 3, y + 1, z0 + 3, 'deepslate_tiles')
    w.put(x0 + 3, y + 2, z0 + 3, 'deepslate_tile_wall')
    w.put(x0 + 3, y + 3, z0 + 3, 'amethyst_block')
    w.put(x0 + 3, y + 4, z0 + 3, 'deepslate_tile_wall')


def texture_only(s):
    w = as_built(s)
    texture(s, w)
    return w


def fortress(s):
    w = copy(s.base)
    as_built_tower(s, w)
    fill_experiments(s, w)
    string_course(s, w)
    for a, b in s.bays:
        clear_teeth(s, w, a, b)
        segmental_arch(s, w, a, b)
        if b - a >= 4:
            mid = (a + b) // 2
            for y in range(s.Y(SLIT_ROWS[0]), s.Y(SLIT_ROWS[1]) + 1):
                for dd in range(SLIT_DEPTH):
                    w.remove(mid, y, s.rz0 + dd)
    tower_overhang(s, w, crenels=True)
    tower_slits(s, w)
    texture(s, w)
    return w


def gothic(s):
    w = copy(s.base)
    as_built_tower(s, w)
    fill_experiments(s, w)
    string_course(s, w)
    d = s.rz0 - 1
    for a, b in s.bays:
        clear_teeth(s, w, a, b)
        if b - a + 1 >= 9:                                  # two lancets and a pier between
            m = (a + b) // 2
            for y in range(s.Y(1), s.Y(ARCH_ROW) + 1):
                w.put(m, y, d, 'stone_bricks')
            w.put(m, s.Y(ARCH_ROW), d, ARCH)
            w.put(m, s.Y(BANNER_ROW), d - 1, 'red_banner', wall='+z')
            pointed_arch(s, w, a, m - 1, carve=LANCET_CARVE)
            pointed_arch(s, w, m + 1, b, carve=LANCET_CARVE)
        else:
            pointed_arch(s, w, a, b, carve=LANCET_CARVE)
    tower_overhang(s, w, crenels=False)
    tower_slits(s, w)
    spire(s, w)
    texture(s, w)
    return w


def with_ground(s, w):
    out = copy(w)
    gb = Block(GROUND_BLOCK)
    x0, x1, z0, z1 = s.box
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            out.blocks.setdefault((x, s.g - 1, z), gb)
    return out


# ---------------------------------------------------------------- pictures
def camera(bay=False):
    return iso('front-left', yaw=BAY_YAW if bay else YAW, pitch=BAY_PITCH if bay else PITCH)


def note(s, extra):
    X = lambda x: s.wd.xz(x, s.rz0)[0]              # noqa: E731
    return (f'Ward 1 front wall, world X {X(CONTEXT_X[0])}..{X(CONTEXT_X[1])}: north-west corner tower '
            f'(right), the free run, the gatehouse (left). Drawn without block outlines. {extra}')


def bay_labels_c(s):
    a, b = s.bays[1]
    m, d = (a + b) // 2, s.rz0 - 1
    return [
        H.L('String course: parapet corbels in deepslate',
            (m - 2.5, s.Y(COURSE_ROW) + 0.5, d), 'right'),
        H.L(f'Flat arch 1 out, row {ARCH_ROW}: deepslate bricks',
            (m + 0.5, s.Y(ARCH_ROW) + 0.5, d), 'left'),
        H.L('Springer: upside-down stair',
            (b + 0.5, s.Y(ARCH_ROW) - 0.5, d), 'left'),
        H.L('Bay face unchanged: 1 deep under the arch',
            (a + 2.5, s.Y(2) + 0.5, s.rz0), 'right'),
        H.L(f'Arrow slit 1 x 3, {SLIT_DEPTH} deep',
            (m + 0.5, s.Y(2) + 0.5, s.rz0), 'left'),
        H.L('Block mix: rough low, clean high',
            (a + 1.5, s.Y(1) + 0.5, s.rz0), 'right'),
        H.L('Base: cobble, mossy cobble, andesite',
            (m + 2.5, s.Y(0) + 0.5, d), 'left'),
    ]


def bay_labels_d(s):
    a, b = s.bays[1]
    m, d = (a + b) // 2, s.rz0 - 1
    return [
        H.L('String course in deepslate', (a + 1.5, s.Y(COURSE_ROW) + 0.5, d), 'right'),
        H.L('Pointed lancet, 4 wide',
            (m + 2.5, s.Y(ARCH_ROW) + 0.5, d), 'left'),
        H.L('Red banner on the pier', (m + 0.5, s.Y(BANNER_ROW) - 0.3, d - 1), 'left'),
        H.L('Pier between the lancets', (m + 0.5, s.Y(1) + 0.7, d), 'left'),
        H.L('Face cleared 1: lancet 2 deep',
            (a + 1.5, s.Y(2) + 0.5, s.rz0 + 1), 'right'),
        H.L('Block mix low, clean brick high', (b - 0.5, s.Y(1) + 0.5, d + 0.5), 'left'),
    ]


def render_one(s, w, path, title, extra, labels=(), bay=False):
    st = Style(**STYLE)
    shown = with_ground(s, w)
    if bay:
        x0, x1 = BAY_X
        shown = crop(shown, lambda x, y, z: x0 <= x <= x1)
    render(H.world(shown), camera(bay), path, labels=labels, title=title, note=note(s, extra),
           style=st, min_long_side=MIN_LONG, scale=None if bay else VIEW_SCALE)
    print('wrote', path)
    return path


def render_tile(s, w, key):
    """The view alone (no title, note or labels) at TILE_SCALE, for the sheet."""
    os.makedirs(TILES, exist_ok=True)
    path = os.path.join(TILES, f'{key}.png')
    render(H.world(with_ground(s, w)), camera(), path, style=Style(**STYLE), scale=TILE_SCALE)
    return path


def sheet(items, out, header):
    """Tiles in a 2 x 2 grid, each under its caption. The tiles share camera and scale, so
    they are aligned on their bottom-left corner (the ground slab's front corner)."""
    tiles = [(Image.open(p).convert('RGB'), cap) for p, cap in items]
    tw = max(t.width for t, _ in tiles)
    th = max(t.height for t, _ in tiles)
    cap_h, gap, margin, head = 64, 24, 40, 100
    W = 2 * tw + gap + 2 * margin
    Hh = head + 2 * (cap_h + th) + gap + margin
    S = Image.new('RGB', (W, Hh), BG)
    dr = ImageDraw.Draw(S)
    dr.text((margin, 30), header, fill=INK, font=font(40))
    for i, (im, cap) in enumerate(tiles):
        r, c = divmod(i, 2)
        x = margin + c * (tw + gap)
        y = head + r * (cap_h + th + gap)
        dr.text((x + 20, y + 14), cap, fill=INK, font=font(34))
        S.paste(im, (x, y + cap_h + th - im.height))
    S.save(out)
    print(f'wrote {out}  {S.width}x{S.height}')
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    s = Site()
    print('bays (design x):', s.bays, 'buttresses:', s.buttresses, 'gatehouse at', s.gate_x)
    render_one(s, as_built(s), f'{OUT}/{NAME}_a_as_built.png',
                   '(a) As built: ward 1 front wall, approximating the screenshot',
                   'Plain stone bricks; 1 x 1 recesses above the cobble and holes in the gatehouse '
                   'bay (approximate); corner tower an estimate (plain, prong top).')
    render_one(s, texture_only(s), f'{OUT}/{NAME}_b_texture.png',
                   '(b) Texture only: block mix on the wall as built',
                   'Cobblestone, andesite, stone, mossy and cracked bricks at the foot fading to '
                   'clean brick high up (seeded). Nothing else changed.')
    cw = fortress(s)
    render_one(s, cw, f'{OUT}/{NAME}_c_fortress.png',
                   '(c) Fortress: arches, string course, arrow slits, texture',
                   'PROPOSAL: flat deepslate arches built 1 out between the buttresses, deepslate '
                   'string course under the walk, a tall slit per bay, block mix; tower corbelled and '
                   'crenellated with slits.')
    dw = gothic(s)
    render_one(s, dw, f'{OUT}/{NAME}_d_gothic.png',
                   '(d) Gothic: pointed lancets, banners, spire',
                   'PROPOSAL: twin pointed deepslate lancets per bay, 2 deep, a red banner on each '
                   'pier, string course, block mix; tower corbelled with a deepslate spire and purple '
                   'glass.')
    tiles = [(render_tile(s, as_built(s), 'a'), '(a) As built (approximate)'),
             (render_tile(s, texture_only(s), 'b'), '(b) Texture only: block mix'),
             (render_tile(s, cw, 'c'), '(c) Fortress: arches, string course, slits, mix'),
             (render_tile(s, dw, 'd'), '(d) Gothic: lancets, banners, spire, mix')]
    sheet(tiles,
          f'{OUT}/{NAME}_compare.png', 'Ward 1 front wall: as built and three ways to liven it up '
                                       '(no block outlines)')
    render_one(s, cw, f'{OUT}/{NAME}_c_bay.png', '(c) Fortress: one bay, block by block',
               'One bay between buttresses (world X 2650..2660).', bay_labels_c(s), bay=True)
    render_one(s, dw, f'{OUT}/{NAME}_d_bay.png', '(d) Gothic: one bay, block by block',
               'One bay between buttresses (world X 2650..2660).', bay_labels_d(s), bay=True)
    return 0


if __name__ == '__main__':
    main()
