"""Ward 1 front wall, round 2: detailing taken from the greymantle buildings (PROPOSAL,
Dec 2026).

Round 1 (wall_texture_scene.py) tried generic castle ideas: heavy deepslate bands, low
arches, banners, a stacked-box spire. The user found that none of them fit the building
style. This round starts from the greymantle buildings' own detailing (CODE):

- gatehouse (castlekit/forms/gate_twin_tower.py): machicolation corbels and arch voussoirs
  in accent A (polished diorite), deepslate-brick springers only, chiseled keystones;
- enchanting bell tower (castlekit/forms/tower_enchanting.py): cobblestone base course,
  diorite string courses at every floor band, diorite quoins on the vertices (every other
  3-row step), diorite sills under 1 x 2 windows, diorite posts round the top storey, a
  diorite corbel cornice, slate eaves and the stepped octagonal deepslate-tile spire
  (parts.octagon_stages) with purple lucarnes and an amethyst finial;
- tall tower house (castlekit/forms/tower_house_crow.py): long and short diorite quoins,
  3 rows each, slits on the ground storey;
- ward keep (ward-keep/keep_concept.py): corner pilasters with diorite quoins, a diorite
  band with a thin deepslate-brick edge, tall narrow windows.

Deepslate is roof (and a thin edge line) on those buildings, never a band on a wall face;
the light contrast is polished diorite. The stone wall rail and posts on top of the wall
stay all stone (USER: the user swapped the diorite-capped parapet for it), so the diorite
goes lower down. Every view shows the wall beside the greymantle gatehouse and the
enchanting tower behind it, so you can judge the fit.

    python -m blockrender scenes/jarngard/wall_texture/wall_round2_scene.py

    out/wall_round2_as_built.png       the wall as built, heights counted from the screenshot
    out/wall_round2_a_corbels.png      (A) diorite machicolation corbels and tower quoins
    out/wall_round2_b_pilasters.png    (B) A + diorite pilasters, base string course, tall
                                       slits with sills, a machicolated tower head
    out/wall_round2_c_belltower.png    (C) B's wall + the corner tower crowned like the
                                       enchanting tower: cornice, eaves, octagonal spire
    out/wall_round2_compare.png        as built, A, B and C side by side, one scale
    out/wall_round2_a_bay.png          close-ups of one bay, labelled
    out/wall_round2_b_bay.png
    out/wall_round2_c_tower.png        close-up of C's corner tower, labelled

Blocks: the ward is built from its ward file by the greymantle castlekit, unchanged. The
curtain is rebuilt with the walk at the counted height (one row above the design's g + 6:
the style's storey_clear overridden for the curtain only); the gatehouse and the
enchanting tower are the design's own. The north-west corner tower is replaced by the
user's tower as counted. Nothing in the ward file or the style changes.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import wall_texture_scene as R1                         # noqa: E402  round 1: crop, sheet, plain

from blockrender import World, Block, render, iso, Style   # noqa: E402
from castlekit import Ward                              # noqa: E402
from castlekit import handed as H                       # noqa: E402
from castlekit import parts as P                        # noqa: E402
from castlekit.canvas import Canvas                     # noqa: E402
from castlekit.style import overrides                   # noqa: E402
from check_identity import RING_IDS                     # noqa: E402

OUT = 'out'
NAME = 'wall_round2'
WARD = 'v10_ward'
VARIANT = 'buttressed_wallrail'   # USER, Dec 2026: the curtain approved for ward 1
CONTEXT_IDS = ['enchant']         # CODE: the enchanting tower stands behind the wall (plot 1, 1)

# ---------------------------------------------------------------- counted (screenshot)
# Counted from the in-game screenshot: stone bricks show 2 brick courses per block, about
# 11 px a course on the wall and 11 to 18 px on the tower (perspective).
WALK = 7                    # COUNT: 10 brick courses (5 rows) from the top of the cobblestone
                            # row to the underside of the parapet corbels, so the corbels sit at
                            # row 6 and the walk at g + 7 (design: g + 6)
PLINTH_STAIR = False        # COUNT: no cobblestone stair cap shows above the cobblestone row (the
                            # design's battered plinth cap at row 1 is not there)
TOWER_BOX = (20, 27, 20, 27)  # CODE: the corner tower's footprint, 8 x 8; COUNT: the screenshot's
                            # face reads about 7 to 8 blocks wide
TOWER_BODY = 13             # COUNT: 24 brick courses (12 rows) from the top of the base course
                            # (row 0) to the deck: the body is rows 0..12
TOWER_PRONG = 3             # COUNT: 6 courses: each corner pillar rises 3 rows above the deck
PRONG_W = 2                 # COUNT: each pillar shows 2 blocks across its top
TOWER_SKIRT = 'smooth_stone'  # COUNT (screenshot: a light, framed base course 1 out, a slab
                            # ledge over it): smooth stone ring at row 0, smooth stone slab at row 1
RECESS_ROW = 1              # COUNT, approximate: 1 x 1 recesses just above the cobblestone,
                            # between the corbel teeth, in every bay
HOLE_ROW = 3                # COUNT, approximate: 1 x 1 holes under the teeth, in the bay next to
HOLE_BAYS = (2,)            # the gatehouse only (bays counted from the tower)
BUTTRESS_GRID = 10          # USER: buttresses under the lantern posts, every 10 world X

# ---------------------------------------------------------------- proposals
QUOIN_ROWS = 3              # CODE (styles/greymantle.json quoin_rows): rows per quoin stone
QUOIN_FROM = 1              # CODE (enchanting tower quoin_from): first quoin row, over the base course
BASE_COURSE_ROW = 1         # PROPOSAL (B, C): a diorite string course on the face at row 1, the
                            # sill line of the slits (as the enchanting tower's sills)
SLIT_ROWS = (2, 4)          # PROPOSAL (B, C): tall narrow slits, 1 x 3, rows 2..4, 2 deep, two per
SLIT_DEPTH = 2              # 9-wide bay (one in a narrower bay), a chiseled head over each
TOWER_BANDS = (6, 12)       # PROPOSAL: tower string courses: at the walk's corbel row and the top
TOWER_SLIT_ROWS = (2, 8)    # PROPOSAL: tower slits, 1 x 2 (the style's window), diorite sill under
SPIRE_STAGES = [(0, 2, 2), (1, 2, 3), (2, 1, 3), (3, 0, 3)]   # PROPOSAL (C): the enchanting tower's
                            # (inset, chamfer, rows) stages scaled to an 8-wide octagon: 8, 6, 4, 2
WEATHER_OPTIONS = True      # PROPOSAL: the options use the style's own weathering mix (cracked and
                            # mossy stone bricks, styles/greymantle.json), as the buildings do

# ---------------------------------------------------------------- crop and views
CONTEXT_X = (17, 73)        # DERIVED (view only): the corner tower to the whole gatehouse
FIELD_OUT = 4               # DERIVED: rows in front of the field face kept
BACK_Z = 57                 # DERIVED: keep everything up to the back of the enchanting tower's plot
GROUND_PAD = 4              # ESTIMATE (view only)
YAW, PITCH = 20, 9          # ESTIMATE (view only): as round 1, low, turned toward the east
VIEW_SCALE = 30             # ESTIMATE (view only): px per block, the four views (one scale)
TILE_SCALE = 18             # ESTIMATE (view only): px per block, the comparison tiles
BAY_X = (33, 45)            # DERIVED: one full bay (x 35..43) and its two buttresses
BAY_YAW, BAY_PITCH = 24, 14
TOWER_CROP = (17, 30)       # DERIVED (view only): the corner tower close-up
LABEL_SIZE = 26
MIN_LONG = 1800
BAY_LONG = 2600             # ESTIMATE (view only): close-ups, so the bay is drawn large beside its labels
STYLE = dict(ao=0.35, ao_width=0.5, sky=0.5, sky_full=14, sky_span=2, label_size=LABEL_SIZE,
             label_gap=12)  # ESTIMATE (view only): the library's default look (no seams between
             #                coplanar blocks, crease and silhouette lines) plus soft edge shading.
             #                sky_full=14: the wall face under the corbel overhang (sky light 14,
             #                one level down, as in the game) keeps full brightness and reads as
             #                the parapet does; slits and other real recesses (13 and below) darken
TILES = os.path.join(OUT, '_' + NAME)


class Site:
    def __init__(self):
        wn = Ward(WARD)
        w, own, _, _ = wn.build(ids=RING_IDS + CONTEXT_IDS, curtain=True,
                                variants={'curtain': VARIANT})
        clear = WALK - wn.style.p.slab                   # walk = one storey = slab + clear rows
        with overrides(proportions={'storey_clear': clear}):
            wo = Ward(WARD)
            wc, owc, _, _ = wo.build(ids=RING_IDS, curtain=True, variants={'curtain': VARIANT})
        assert wo.style.p.wall_walk == WALK
        self.wd, self.g, self.rz0 = wn, wn.g, wn.ring[2]
        self.roles = wn.style.roles()
        x0, x1 = CONTEXT_X
        z0, z1 = self.rz0 - FIELD_OUT, BACK_Z
        keep = lambda x, y, z: x0 <= x <= x1 and z0 <= z <= z1 and y >= self.g - 1   # noqa: E731
        drop = set(own['curtain']) | set(own['corner_fl'])
        ctx = World()
        behind = lambda x, y, z: x <= TOWER_BOX[1] + 1 and z > TOWER_BOX[3]   # noqa: E731
        ctx.blocks = {p: b for p, b in w.blocks.items() if keep(*p) and p not in drop
                      and not behind(*p)}   # the west curtain and its seam tower left out
        wall = World()
        wall.blocks = {p: wc.blocks[p] for p in owc['curtain'] if keep(*p) and p in wc.blocks
                       and p not in ctx.blocks and not behind(*p)}
        R1.plain(wall)                                   # COUNT: plain stone bricks in game
        self.context, self.wall = ctx, wall
        self.box = (x0 - GROUND_PAD, x1 + GROUND_PAD, z0 - GROUND_PAD, z1)
        g, d = self.g, self.rz0 - 1
        X = lambda x: wn.xz(x, self.rz0)[0]              # noqa: E731
        self.X = X
        cols = [x for x in range(TOWER_BOX[1] + 1, x1 + 1) if wall.get(x, g + 3, d) is not None]
        self.buttresses = [x for x in cols if X(x) % BUTTRESS_GRID == 0]
        self.gate_x = min(x for x in range(TOWER_BOX[1] + 1, x1 + 1)
                          if (x, g + 3, d) in ctx.blocks)
        edges = [TOWER_BOX[1]] + self.buttresses + [self.gate_x]
        self.bays = [(a + 1, b - 1) for a, b in zip(edges, edges[1:]) if b - a > 1]
        if not PLINTH_STAIR:
            for x in range(TOWER_BOX[1] + 1, self.gate_x):
                b = wall.get(x, g + 1, d)
                if b is not None and b.name == 'cobblestone_stairs':
                    wall.remove(x, g + 1, d)

    def Y(self, row):
        return self.g + row

    def tooth(self, x):
        b = self.wall.get(x, self.Y(WALK - 2), self.rz0 - 1)
        return b is not None and 'stairs' in b.name


# ---------------------------------------------------------------- the as-built pieces
def as_built_tower(s, c, prongs=True):
    x0, x1, z0, z1 = TOWER_BOX
    g = s.g
    c.fill(x0 - 1, g - 1, z0 - 1, x1 + 1, g - 1, z1 + 1, 'base')
    c.fill(x0, g, z0, x1, g + TOWER_BODY - 1, z1, 'wall')
    for x, z in P.perimeter(x0 - 1, x1 + 1, z0 - 1, z1 + 1):
        if c.world.get(x, g, z) is None:             # the curtain meets the tower at x1 + 1
            c.world.put(x, g, z, TOWER_SKIRT)
            c.world.put(x, g + 1, z, TOWER_SKIRT + '_slab', type='bottom')
    if prongs:
        top = g + TOWER_BODY
        for cx in (x0, x1 - PRONG_W + 1):
            for cz in (z0, z1 - PRONG_W + 1):
                c.fill(cx, top, cz, cx + PRONG_W - 1, top + TOWER_PRONG - 1, cz + PRONG_W - 1, 'wall')


def experiments(s, w):
    for i, (a, b) in enumerate(s.bays):
        for x in range(a, b + 1):
            if not s.tooth(x):
                w.remove(x, s.Y(RECESS_ROW), s.rz0)
            elif i in HOLE_BAYS:
                w.remove(x, s.Y(HOLE_ROW), s.rz0)


# ---------------------------------------------------------------- greymantle details
def diorite_corbels(s, c):
    """(A) The parapet corbels (walk - 1) and the second tier of teeth (walk - 2) on the field
    side in accent A stairs: the gatehouse's machicolation corbels (gate_twin_tower.py)."""
    d = s.rz0 - 1
    for x in range(TOWER_BOX[1] + 1, s.gate_x):
        for row in (WALK - 1, WALK - 2):
            b = c.world.get(x, s.Y(row), d)
            if b is not None and b.name == 'stone_brick_stairs':
                c.put(x, s.Y(row), d, 'accent_a_stairs', **b.props)


def tower_quoins(s, c, top):
    """Long and short accent-A quoins on the tower's four corners, QUOIN_ROWS rows each,
    as the tall tower house (tower_house_crow.py)."""
    x0, x1, z0, z1 = TOWER_BOX
    for i, x in enumerate((x0, x1)):
        for j, z in enumerate((z0, z1)):
            dx, dz = (1 if i == 0 else -1), (1 if j == 0 else -1)
            for y in range(s.Y(QUOIN_FROM), top + 1):
                k = ((y - s.Y(QUOIN_FROM)) // QUOIN_ROWS) % 2
                for q in [(x, y, z), (x + dx, y, z) if k == 0 else (x, y, z + dz)]:
                    c.put(*q, 'accent_a')


def tower_bands(s, c, rows):
    x0, x1, z0, z1 = TOWER_BOX
    for r in rows:
        for x, z in P.perimeter(x0, x1, z0, z1):
            if c.get(x, s.Y(r), z) is not None:
                c.put(x, s.Y(r), z, 'accent_a')


def tower_slits(s, c):
    """1 x 2 slits (the style's window height) with an accent-A sill, on the field face and
    the east face, as the gatehouse towers' slits and the enchanting tower's sills."""
    x0, x1, z0, z1 = TOWER_BOX
    xm, zm = (x0 + x1) // 2, (z0 + z1) // 2
    for r in TOWER_SLIT_ROWS:
        for x, z, inward in ((xm, z0, (0, 1)), (x1, zm, (-1, 0))):
            for k in range(2):
                c.remove(x, s.Y(r + k), z)
                c.remove(x + inward[0], s.Y(r + k), z + inward[1])
            c.put(x, s.Y(r - 1), z, 'accent_a')


def pilasters(s, c):
    """(B) Buttress fronts faced in accent A from the foot step to the corbel: the enchanting
    tower's diorite posts. The lantern post above stays stone."""
    d = s.rz0 - 1
    for x in s.buttresses:
        for row in range(2, WALK):
            if c.world.get(x, s.Y(row), d) is not None:
                c.put(x, s.Y(row), d, 'accent_a')


def base_course(s, c):
    """(B) An accent-A string course in the face at BASE_COURSE_ROW, across every bay: the
    sill line of the slits (the enchanting tower's string courses and sills)."""
    for a, b in s.bays:
        for x in range(a, b + 1):
            c.put(x, s.Y(BASE_COURSE_ROW), s.rz0, 'accent_a')


def wall_slits(s, c):
    """(B) Tall narrow slits, two per 9-wide bay (one in a narrower one), each on a column
    between corbel teeth so its chiseled head shows; cleared SLIT_DEPTH deep."""
    out = []
    for a, b in s.bays:
        w = b - a + 1
        if w < 3:
            continue
        want = [a + w // 3, b - w // 3] if w >= 7 else [(a + b) // 2]
        for x0 in want:
            x = x0 if not s.tooth(x0) else (x0 + 1 if x0 + 1 <= b and not s.tooth(x0 + 1) else x0 - 1)
            for y in range(s.Y(SLIT_ROWS[0]), s.Y(SLIT_ROWS[1]) + 1):
                for dd in range(SLIT_DEPTH):
                    c.remove(x, y, s.rz0 + dd)
            c.put(x, s.Y(SLIT_ROWS[1] + 1), s.rz0, 'feature')
            out.append(x)
    return out


def machicolated_head(s, c):
    """(B) The tower head as the gatehouse towers': an accent-A corbel ring 1 out under the
    deck, a parapet on it and merlons (parts.machicolation)."""
    x0, x1, z0, z1 = TOWER_BOX
    top = s.Y(TOWER_BODY)
    P.machicolation(c, x0, x1, z0, z1, top - 1, corbel='accent_a_stairs', parapet='wall')
    c.fill(x0, top - 1, z0, x1, top - 1, z1, 'wall')


def bell_crown(s, c):
    """(C) The tower crowned as the enchanting bell tower (tower_enchanting.py): an accent-A
    corbel cornice 1 out at the top row, a slate eave ring, the stepped octagonal deepslate
    tile spire (parts.octagon_stages, stages scaled to 8 wide), purple lucarnes over accent-A
    sills on the second stage, an accent-A and amethyst finial."""
    x0, x1, z0, z1 = TOWER_BOX
    top = s.Y(TOWER_BODY) - 1
    P.course(c, x0, x1, z0, z1, top, 'accent_a_stairs')
    y = top + 1
    for x, z in P.perimeter(x0 - 1, x1 + 1, z0 - 1, z1 + 1):
        c.put(x, y, z, 'roof')
    c.fill(x0, y, z0, x1, y, z1, 'roof')
    o = P.Octagon(x0, z0, x1 - x0 + 1, SPIRE_STAGES[0][1])
    base = y + 1
    y = P.octagon_stages(c, o, base, SPIRE_STAGES)
    k0 = SPIRE_STAGES[1][0]
    ly = base + SPIRE_STAGES[0][2]
    xm, zm = o.xm, o.zm
    for x, z in ((xm, z0 + k0), (xm - 1, z0 + k0), (x1 - k0, zm), (x1 - k0, zm - 1),
                 (x0 + k0, zm), (x0 + k0, zm - 1), (xm, z1 - k0), (xm - 1, z1 - k0)):
        c.world.put(x, ly + 1, z, 'purple_stained_glass')
        c.put(x, ly, z, 'accent_a')
    c.put(xm, y, zm, 'accent_a')
    c.world.put(xm, y + 1, zm, 'amethyst_block')
    c.world.put(xm, y + 2, zm, 'amethyst_cluster')
    return base, y + 2


# ---------------------------------------------------------------- the four walls
def assemble(s, wall):
    """The context (gatehouse, enchanting tower, west curtain) plus this wall."""
    w = World()
    w.blocks = dict(s.context.blocks)
    w.blocks.update(wall.blocks)
    gb = Block('grass_block')
    x0, x1, z0, z1 = s.box
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            w.blocks.setdefault((x, s.g - 1, z), gb)
    return w


def as_built(s):
    w = R1.copy(s.wall)
    c = Canvas(w, roles=s.roles)
    as_built_tower(s, c)
    experiments(s, w)
    return w


def weather(s, w):
    if WEATHER_OPTIONS:
        s.wd.style.weather(w)


def option_a(s):
    w = R1.copy(s.wall)
    c = Canvas(w, roles=s.roles)
    as_built_tower(s, c)
    weather(s, w)
    diorite_corbels(s, c)
    tower_quoins(s, c, s.Y(TOWER_BODY - 1))
    tower_bands(s, c, TOWER_BANDS[:1])
    x0, x1, z0, z1 = TOWER_BOX                    # accent-A slab caps on the pillars (corner tower)
    for cx in (x0, x1 - PRONG_W + 1):
        for cz in (z0, z1 - PRONG_W + 1):
            c.fill(cx, s.Y(TOWER_BODY + TOWER_PRONG), cz, cx + PRONG_W - 1,
                   s.Y(TOWER_BODY + TOWER_PRONG), cz + PRONG_W - 1, 'accent_a_slab', type='bottom')
    return w


def wall_b(s, c):
    diorite_corbels(s, c)
    pilasters(s, c)
    base_course(s, c)
    return wall_slits(s, c)


def option_b(s):
    w = R1.copy(s.wall)
    c = Canvas(w, roles=s.roles)
    as_built_tower(s, c, prongs=False)
    weather(s, w)
    slits = wall_b(s, c)
    tower_quoins(s, c, s.Y(TOWER_BODY - 2))
    tower_bands(s, c, TOWER_BANDS[:1])
    tower_slits(s, c)
    machicolated_head(s, c)
    return w, slits


def option_c(s):
    w = R1.copy(s.wall)
    c = Canvas(w, roles=s.roles)
    as_built_tower(s, c, prongs=False)
    weather(s, w)
    slits = wall_b(s, c)
    tower_quoins(s, c, s.Y(TOWER_BANDS[1] - 1))
    tower_bands(s, c, TOWER_BANDS)
    tower_slits(s, c)
    spire = bell_crown(s, c)
    return w, slits, spire


# ---------------------------------------------------------------- pictures
def note(s, extra):
    X = s.X
    return (f'Ward 1 front wall, world X {X(CONTEXT_X[0])}..{X(CONTEXT_X[1])}, beside the greymantle '
            f'gatehouse (left) and enchanting tower (behind); the user\'s corner tower on the right. '
            f'Walk at g + {WALK} (counted). {extra}')


def view(s, w, path, title, extra, labels=(), crop=None, bay=False, scale=VIEW_SCALE):
    shown = assemble(s, w)
    if crop:
        shown = R1.crop(shown, crop)
    cam = iso('front-left', yaw=BAY_YAW if bay else YAW, pitch=BAY_PITCH if bay else PITCH)
    render(H.world(shown), cam, path, labels=labels, title=title, note=note(s, extra),
           style=Style(**STYLE), min_long_side=BAY_LONG if bay else MIN_LONG,
           scale=None if bay else scale)
    print('wrote', path)
    return path


def tile(s, w, key):
    os.makedirs(TILES, exist_ok=True)
    path = os.path.join(TILES, f'{key}.png')
    render(H.world(assemble(s, w)), iso('front-left', yaw=YAW, pitch=PITCH), path,
           style=Style(**STYLE), scale=TILE_SCALE)
    return path


def bay_crop(s):
    x0, x1 = BAY_X
    return lambda x, y, z: x0 <= x <= x1 and z <= s.rz0 + 4


def labels_a(s):
    a, b = s.bays[1]
    m, d = (a + b) // 2, s.rz0 - 1
    bt = s.buttresses[1]
    return [
        H.L('Wall rail and posts: all stone, as built', (m + 0.5, s.Y(WALK + 1) + 0.5, d + 0.5), 'right'),
        H.L('Parapet corbels in polished diorite (gatehouse machicolation)',
            (m + 2.5, s.Y(WALK - 1) + 0.5, d), 'right'),
        H.L('Second tier of corbels in diorite too', (m + 1.5, s.Y(WALK - 2) + 0.5, d), 'right'),
        H.L('Buttress and its block corbel stay stone', (bt + 0.5, s.Y(3) + 0.5, d), 'left'),
        H.L("The style's own weathering mix (cracked, mossy)", (a + 1.5, s.Y(2) + 0.5, s.rz0), 'left'),
    ]


def labels_b(s, slits):
    a, b = s.bays[1]
    d = s.rz0 - 1
    bt = s.buttresses[1]
    sl = [x for x in slits if a <= x <= b]
    return [
        H.L('Diorite corbels under the stone rail', ((a + b) / 2 + 0.5, s.Y(WALK - 1) + 0.5, d), 'right'),
        H.L('Buttress faced in diorite: a pilaster (enchanting tower posts)',
            (bt + 0.5, s.Y(4) + 0.5, d), 'left'),
        H.L('Chiseled stone-brick head', (sl[-1] + 0.5, s.Y(SLIT_ROWS[1] + 1) + 0.5, s.rz0), 'right'),
        H.L(f'Slit 1 x 3, {SLIT_DEPTH} deep', (sl[-1] + 0.5, s.Y(3) + 0.5, s.rz0), 'right'),
        H.L('Diorite string course: the slits\' sill line', (a + 1.5, s.Y(BASE_COURSE_ROW) + 0.5, s.rz0),
            'left'),
        H.L('Cobblestone base row, as built', (b - 0.5, s.Y(0) + 0.5, d), 'right'),
    ]


def labels_c(s, spire):
    x0, x1, z0, z1 = TOWER_BOX
    base, tip = spire
    xm = (x0 + x1) // 2
    return [
        H.L('Amethyst finial on a diorite block', (xm + 0.5, tip - 0.5, (z0 + z1) / 2 + 0.5), 'right'),
        H.L('Octagonal deepslate-tile spire, the enchanting tower\'s stages',
            (xm + 0.5, base + 5, z0 + 2), 'right'),
        H.L('Purple lucarne over a diorite sill', (xm + 0.5, base + SPIRE_STAGES[0][2] + 1.5, z0 + 1),
            'left'),
        H.L('Slate eave and diorite corbel cornice', (x1 + 1, s.Y(TOWER_BODY) - 0.5, z0 - 1), 'left'),
        H.L('Diorite string courses', (x0 + 2.5, s.Y(TOWER_BANDS[0]) + 0.5, z0), 'right'),
        H.L('Long and short diorite quoins (3 rows)', (x1 + 1, s.Y(4), z0), 'left'),
        H.L('Slit 1 x 2 with a diorite sill', (xm + 0.5, s.Y(TOWER_SLIT_ROWS[0]) + 1, z0), 'right'),
        H.L('Smooth stone base course, as built', (x0 + 1.5, s.Y(0) + 0.5, z0 - 1), 'right'),
    ]


def main():
    os.makedirs(OUT, exist_ok=True)
    s = Site()
    print('bays:', s.bays, 'buttresses:', s.buttresses, 'gatehouse at', s.gate_x)
    wa0 = as_built(s)
    wa = option_a(s)
    wb, slits_b = option_b(s)
    wc, slits_c, spire = option_c(s)
    view(s, wa0, f'{OUT}/{NAME}_as_built.png', 'Ward 1 front wall as built (heights counted)',
         f'Corbels at row {WALK - 1}; tower body {TOWER_BODY} rows with '
         f'{TOWER_PRONG}-row corner pillars (counted); recesses and holes approximate.')
    view(s, wa, f'{OUT}/{NAME}_a_corbels.png', '(A) Diorite corbels and quoins',
         'PROPOSAL: the parapet corbels in polished diorite (as the gatehouse), long and short '
         'diorite quoins and a band on the tower, diorite caps on its pillars; weathered stone.')
    view(s, wb, f'{OUT}/{NAME}_b_pilasters.png', '(B) Diorite pilasters, sill course, tall slits',
         'PROPOSAL: A + buttresses faced in diorite, a diorite string course at row 1, two tall '
         'slits per bay with chiseled heads; tower with quoins, slits and a machicolated head.')
    view(s, wc, f'{OUT}/{NAME}_c_belltower.png', '(C) B + a bell-tower crown on the corner tower',
         'PROPOSAL: the wall of B; the corner tower crowned as the enchanting tower: diorite '
         'cornice, slate eave, octagonal deepslate-tile spire, purple lucarnes, amethyst finial.')
    tiles = [(tile(s, wa0, 'as_built'), 'As built (counted)'),
             (tile(s, wa, 'a'), '(A) Diorite corbels and quoins'),
             (tile(s, wb, 'b'), '(B) Pilasters, sill course, slits'),
             (tile(s, wc, 'c'), '(C) B + bell-tower crown')]
    R1.sheet(tiles, f'{OUT}/{NAME}_compare.png',
             'Ward 1 front wall, round 2: greymantle detailing beside the gatehouse and enchanting tower')
    view(s, wa, f'{OUT}/{NAME}_a_bay.png', '(A) One bay: diorite corbels', 'One bay (world X 2650..2660).',
         labels_a(s), crop=bay_crop(s), bay=True)
    view(s, wb, f'{OUT}/{NAME}_b_bay.png', '(B) One bay: pilasters, sill course, slits',
         'One bay (world X 2650..2660). C has the same wall.', labels_b(s, slits_b), crop=bay_crop(s),
         bay=True)
    tx0, tx1 = TOWER_CROP
    view(s, wc, f'{OUT}/{NAME}_c_tower.png', '(C) The corner tower crowned as the enchanting tower',
         'The corner tower and the first bay.', labels_c(s, spire),
         crop=lambda x, y, z: tx0 <= x <= tx1 and z <= s.rz0 + 8, bay=True)
    return 0


if __name__ == '__main__':
    main()
