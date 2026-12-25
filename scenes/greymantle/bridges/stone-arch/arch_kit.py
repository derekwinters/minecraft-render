"""Stone arch bridge: role palette, constants and the builder shared by the scene.

A sibling of the ward stone bridge in the same castle stone palette (weathered
stone bricks, polished diorite accent, deepslate-brick second accent, chiseled
keystones, cobblestone foot, polished andesite kerbs) with different details:
the arch shape and the parapet are switches, and there are no merlons.

    ARCH_STYLE  'pointed'    (default, Derek's choice) gothic two-centred arches on a taller deck
                'round'      semicircular arches; narrower arches spring higher
                'segmental'  wide, flat arches with a deepslate-brick hood course
                'lintel'     flat smooth-stone lintels (the clapper bridge)
    PARAPET     'fence'      (default, Derek's choice) a stone-brick wall railing between stone-brick posts
                'posts'      low capped stone-brick posts with gaps between
                'solid'      a plain low wall with diorite slab coping
    stepped     (option) the deck climbs one block at a time from each bank to
                a raised crown in half-block slab steps (no stairs on the walk):
                each rise is a bottom-slab cell, then the full block; the steps
                sit over the supports, so every bay is level and its arch
                simply rises with the deck
    dry         (option) the same bridge over a dry hollow with a lane
    grid        (option, fence only) placed in world x with the castle wall's
                rail-and-posts parapet (the wall-rail proposal): the approved
                stone-brick wall rail, a block post (one stone brick in the rail,
                level with its top) on every world x ending in 5 and a lantern post (stone
                brick, two stone-brick walls, a lantern) on every one ending in 0,
                the same stacks as the wall's relative to the rail top
    body        (option, grid mode, pointed arches) 'plain' (default, as approved)
                or 'wall': the bridge in the castle wall's general style (the
                buttressed curtain, PR 129) with the bridge's colours kept: the
                parapet corbelled 1 out on upside-down stone-brick stairs (rail
                and posts on the corbelled line), and its own bay layout so the
                columns line up as on the wall: 10-block bays (7-clear arches,
                3-thick piers centred on the world x ending in 0), every lantern
                post standing on a stepped buttress (2 steps, deepslate-brick
                stair caps; the pier middles over the water, the abutment faces
                nearest the banks) joined to it by a full stone brick in the
                corbel course, the block posts on the 5s over the arch crowns on
                the projecting keystones; the upstream cutwaters rise to the
                corbel course, a battered cobblestone plinth runs on the
                abutments in line with the piers' footings; see BODY below.
                opening=5 (option, Derek): the same 10-block bays with 5-clear
                arches between 5-thick piers, see WALL_BODY_OPENINGS
                parapet_out=0 (option, Derek: 5 across instead of 7): the
                parapet on the deck faces, the corbel course one row under it,
                see PARAPET_OUT_NARROW
                parapet_out='flush' (option, Derek: the whole bridge 5 wide):
                the parapet on the deck faces and nothing outside z 0..4 from
                the arch crown row up (no corbel course), see PARAPET_OUT_FLUSH
                end_post='2x2' (option, Derek, 7 across only): a 2x2 gate pier
                on each corner of each bank end, see END_POST_2X2
                bay=20 (option, Derek: arches 20 long): piers and buttresses
                on the world x that are multiples of 20, 17-clear four-centred
                (Tudor) arches centred on the odd 10-lines, lantern posts still
                on every 0-line (on the 20s over the buttresses, on the odd
                10s over the crown keystones), see WALL_BODY_BAY_20
                arch20='derek' (option, bay=20, Derek: "arch is good"): each
                17-wide opening built from the study arch's column profile
                (DEREK_*, shared with arch_runs.py), springing at the waterline
                with the keystone where the Tudor one is; see ARCH_20S

    short span  one opening on shore abutments, no piers
    long span   several openings on piers in the water, upstream cutwaters

Frame (the repo's, inclusive ranges): x runs along the bridge, left bank to
right bank, seen from downstream; y is up; z runs INTO the build across the
deck: z = 0 is the downstream face, the deck is z 0 .. DECK_W-1 and the
cutwaters point upstream (+z). x = 0 is the first open cell beside the left
abutment; the abutments run back into the banks from x = -1 and x = span.
Design y is in-game y (water surface at sea level, 63).

Source tags on every constant:
    COUNT     derived from other constants
    user      chosen by the user (Derek)
    USER      the user's rule, as stated
    ESTIMATE  a design proposal: the user gave no measurements for this concept
"""
import math

from blockrender import World

# ---------------------------------------------------------------- switches
ARCH_STYLE = 'pointed'  # user (Derek chose): default arch; 'round' | 'segmental' | 'pointed' | 'lintel'
PARAPET = 'fence'       # user (Derek chose): default parapet; 'fence' | 'posts' | 'solid'
STEPPED = False         # ESTIMATE: default deck is flat; the scene renders both
DRY = False             # ESTIMATE: default is over water; the scene renders one span over land

# ---------------------------------------------------------------- the site
WATER_SURFACE = 63      # ESTIMATE: top face of the water at y=63 (sea level); top water blocks y=62
WATER_DEPTH = 3         # ESTIMATE: water blocks deep in the channel (y 60..62)
BED = WATER_SURFACE - WATER_DEPTH - 1      # COUNT: gravel bed row, y=59
REACH = 6               # ESTIMATE (context): water and bank shown up- and downstream of the deck
LAND = 3                # ESTIMATE (context): bank top shown beyond each abutment
ROAD_W = 3              # ESTIMATE: lane under the bridge in the over-land version
FLOOR_TOP = WATER_SURFACE - 1              # COUNT: the dry floor's grass sits where the water was

# ---------------------------------------------------------------- deck
DECK_W = 5              # ESTIMATE: overall width across z (z 0..4), as the ward bridge
WALK_W = DECK_W - 2     # COUNT: 3-wide walk between the parapets (z 1..3)
END_POST_H = 3          # ESTIMATE: bank-end lantern posts (cobble, wall, diorite), lantern on top
                        # (grid mode: the lantern-post stack instead, GRID_END_POST)
FENCE_POST_EVERY = 4    # ESTIMATE: 'fence' parapet: a post every 4 columns (and over each pier)
POSTS_EVERY = 3         # ESTIMATE: 'posts' parapet: a post every 3 columns (2-wide gaps)

# ---------------------------------------------------------------- world grid (opt-in: build(..., grid=True))
# The bridge placed in game with the castle wall's parapet (the curtain's
# wall_rail proposal), so the wall, the bridge and the paths read as one design
# and line up on the world grid. x along the bridge is the in-game coordinate
# (world X or Z, whichever the bridge runs along). Heights count from the rail
# level (the walking level, para y), where the stone-brick wall rail stands;
# the wall's parapet row is one lower, which on the bridge is the deck's
# stone-brick face row, so the stacks match the wall's block for block above it.
POST_GRID = 10          # USER via the wall (PR 129): lantern posts on the 0s
BLOCK_POST_GRID = 5     # USER via the wall (PR 129): block posts on the 5s
LIGHT_GRID = 10         # USER: lanterns only on posts whose coordinate ends in 0 (the lantern posts)
BLOCK_POST_BODY = 1     # USER (Derek): posts on the 5s one block, level with the rail
BLOCK_POST_CAP = None   # USER (Derek): posts on the 5s one block, level with the rail (no slab cap,
                        # nothing above; the wall's block post is one stone brick in its rail line)
LANTERN_POST_BODY = 1   # USER via the wall (PR 129, Derek: "have the post be the same height as the
                        # intermediate post"): stone bricks at rail level, the block post's body (no slab) ...
LANTERN_POST_TOP = 'rail'      # USER via the wall (PR 129, Derek: "use 2 fences instead of a block and
LANTERN_POST_TOP_N = 2  # fence to raise it"): ... two stone-brick walls over the body, the lantern
                        # standing on the top one (lantern at rail level + 3, level with the bank-end
                        # posts' lanterns)
LANTERN_CORBEL = False  # ESTIMATE (the wall's buttresses under its lantern posts): an upside-down
                        # stone-brick stair under the cornice below each lantern post, outer faces;
                        # off: see the README (it reads as a stray step on the arch faces)
GRID_END_POST = 'lantern'   # USER (Derek): no diorite-capped posts at the bank ends; same as the lantern posts
                        # (grid mode: each bank-end post is the lantern-post stack; grid off keeps the
                        # approved cobblestone / wall / diorite / lantern post)
GRID_WEST_X = 100       # ESTIMATE: example in-game x of the west bank-end post
GRID_END_EXTEND = 0     # pending Derek: columns to extend the deck onto each bank (only 0 is built)

# ---------------------------------------------------------------- castle-wall body (opt-in: build(..., body='wall'))
# The bridge's masonry in the castle wall's family (the buttressed curtain with the
# wall-rail parapet, PR 129), keeping the bridge's colours (diorite rings, chiseled
# keystones, deepslate-brick springers and caps, andesite kerbs). Needs grid=True
# (the posts it joins are the grid's) and the pointed arches; flat or stepped deck.
BODY = 'plain'          # USER (Derek): a bridge in the castle wall's general style, buttresses, keep the
                        # bridge's colours; 'plain' (as approved) | 'wall'
BODIES = ('plain', 'wall')
PARAPET_OUT = 1         # USER via the wall (PR 129): parapet corbelled 1 out on upside-down stone-brick
                        # stairs; rail and posts stand on the corbelled line (z = -1 and z = DECK_W)
PARAPET_OUT_NARROW = 0  # USER (Derek): a version 5 wide across instead of 7 (build(..., body='wall',
                        # parapet_out=0)): rail and posts on the deck faces (z = 0 and z = DECK_W - 1)
                        # as on the plain bridge, 3-wide walk with its kerbs and paving; the corbel
                        # course stays, one row under the parapet row (walk - 1, where the plain
                        # bridge's cornice is), with the joins under the lantern posts and on the
                        # buttresses; the crown keystones stay flush (nothing to project into)
PARAPET_OUT_FLUSH = 'flush'   # USER (Derek): the whole bridge 5 wide, fences on the edge (build(...,
                        # body='wall', parapet_out='flush')): rail and posts on the deck faces (z = 0
                        # and z = DECK_W - 1, the same stacks), 3-wide walk, and nothing outside z 0..4
                        # from the arch crown row (walk - 2) up: no corbel course, no cornice; the
                        # buttresses, cutwaters, plinth and footings stay below it (the wall's features)
FLUSH_TOP_DY = 2        # COUNT (the crown row is walk - 2): with 'flush' the buttress columns and the
                        # cutwaters' middles rise to walk - 3, the row under the crown row, and meet the
                        # deck face there, under their lantern posts
FLUSH_BUTTRESS_CAP = None   # ESTIMATE: the buttress column's top brick at walk - 3 stays a full brick
                        # (no weathering stair), so it reads as rising into the face under its post
PARAPET_OUTS = (PARAPET_OUT, PARAPET_OUT_NARROW, PARAPET_OUT_FLUSH)   # COUNT: 1 (7 across, default),
                        # 0 (5 across at the parapet, corbel course kept) or 'flush' (5 wide throughout)
# Derek: "try a different version with the 7 wide top still, but a 2x2 post on the ground
# connection sides": build(..., body='wall', end_post='2x2') (7 across only).
END_POST = 'lantern'    # USER (Derek): default bank-end post: the lantern-post stack (GRID_END_POST)
END_POST_2X2 = '2x2'    # USER (Derek): 2x2 posts at the bank ends
END_POSTS = (END_POST, END_POST_2X2)
END_PIER_W = 2          # USER (Derek): 2x2: the end column on the 0-line and the next one inward along
                        # x, by the two outer z columns of that side (z -1, 0 downstream; DECK_W - 1,
                        # DECK_W upstream), on each corner of each end
END_PIER_BODY = 2       # ESTIMATE: weathered stone bricks from rail level up, one row above the rail's top
END_PIER_CAP = 'pave_slab'     # ESTIMATE: a bottom stone-brick slab on each cell of the pier's top
END_PIER_LANTERN = 'outer'     # ESTIMATE: one lantern per pier, on a stone-brick wall over its outer
                        # corner (the 0-line column on the parapet line, where every other lantern post
                        # stands), level with the lantern posts' lanterns (rail level + 3)
BUTTRESS_STEPS = 2      # USER via the wall (PR 129): stepped buttresses 2 steps out
BUTTRESS_STEP2_UP = 3   # ESTIMATE: the lower (outer) step rises 3 rows over its base row (2 bricks and
                        # a stair cap), so on a pier its cap is level with the cutwater tip's (y=65)
BUTTRESS_CAP = 'accent_b_stairs'   # ESTIMATE (keep the bridge's colours): deepslate-brick stair caps,
                        # as the cutwaters (the wall's are stone-brick stairs)
BUTTRESS_CLEAR = 4      # ESTIMATE: the lower step's cap and the plinth's stairs stop at walk - 4,
                        # 2 rows of face under the corbel course (walk - 2)
BUTTRESS_MIN_ROWS = 2   # ESTIMATE: no buttress where fewer rows than this show between its base row
                        # and the corbel course
PIER_BUTTRESS = True    # ESTIMATE (the bridge's natural buttresses): a buttress on each pier's middle
                        # column downstream; upstream the cutwater's middle rises to the corbel course
ABUT_BUTTRESS = True    # USER (Derek: "the bridge columns should align with the buttress"): a buttress
                        # under every lantern post over an abutment (both faces), joined to it; none
                        # under the block posts
KEYSTONE_CORBEL = True  # ESTIMATE: the crown keystones project 1 into the corbel course (chiseled), so
                        # the course never hides them; they carry the block posts on the 5s

# ---------------------------------------------------------------- supports
PIER_T = 3              # ESTIMATE: pier thickness along the bridge
BATTER = 1              # ESTIMATE: the cobblestone footing stands 1 proud of every pier face
FOOTING_TOP = WATER_SURFACE                # COUNT: footing course (cobble stairs) at y=63, one row out
CUTWATER_TOP = WATER_SURFACE + 2           # COUNT: y=65, deepslate-brick stair cap on the nose
SHORT_ABUT_STEPS = 2    # ESTIMATE: stepped short span: 2 steps on each abutment (crown +2)
STEP_PITCH = 2          # COUNT (user: every slope is slabs): a 1-block rise takes 2 columns, slab then full
LONG_ABUT_STEPS = 1     # ESTIMATE: stepped long span: 1 step on each abutment, 1 over each pier

# ---------------------------------------------------------------- arch styles
# Per style (all ESTIMATE): deck_h = walking level above the water surface;
# crown = masonry courses between the crown's top open row and the paving
# (ring, and the hood for 'segmental'); short / long = clear opening widths,
# left to right; rise = open rows at the crown of a segmental arch; ratio =
# the pointed arch's radius as a share of its width (1.0 = equilateral).
# Every arch of a bridge reaches the same crown under a flat deck, so a
# narrower round or pointed arch springs higher off its pier.
ARCH_STYLES = {
    'round': dict(deck_h=7, crown=1, short=(9,), long=(5, 7, 9, 7, 5)),
    'segmental': dict(deck_h=6, crown=2, short=(13,), long=(11, 13, 11), rise=3),
    'pointed': dict(deck_h=8, crown=1, short=(8,), long=(6, 8, 8, 8, 6), ratio=0.8),
    'lintel': dict(deck_h=5, crown=0, short=(6,), long=(5, 5, 5, 5, 5)),
}
PARAPETS = ('fence', 'posts', 'solid')

# ---------------------------------------------------------------- wall-body bay layout (body='wall' only)
# Derek: "The bridge columns should align with the buttress on the bridge." As on the
# castle wall (a buttress under every lantern post, every 10), the wall-body bridge
# has its own openings: a pier centred on every world x ending in 0 over the water,
# so each lantern post stands on its pier's buttress and each block post (on the 5s)
# on an arch's keystone; the abutments run back to bank ends on 0-lines and carry a
# buttress under the lantern post nearest each bank.
WALL_BODY_BAY = 10      # USER (Derek): columns align with the buttresses; buttress and lantern post every 10
WALL_BODY_OPENING = WALL_BODY_BAY - PIER_T # COUNT: 7 clear between 3-thick piers on the 0-lines
                        # (the approved pointed arches are 6 and 8; ratio 0.8 kept)
WALL_BODY_SHORT = (WALL_BODY_OPENING,)     # ESTIMATE: one 7-clear arch centred on a 5-line (115), its
                        # jambs just inside the 0-lines (111, 119), lantern posts 110 and 120 on the
                        # abutments' buttresses (the approved short arch is 8 clear)
WALL_BODY_LONG = (WALL_BODY_OPENING,) * 5  # ESTIMATE: five 7-clear arches on four piers (120..150), as
                        # the approved five openings, central arch on 135 (approved: 6, 8, 8, 8, 6)
WALL_BODY_ABUT = WALL_BODY_BAY + 2         # COUNT: abutment length from the bank-end post (on a 0-line)
                        # to the first opening: 12, so the opening starts 2 past the next 0-line (112)
                        # and that line's lantern post (110) stands on the abutment with its buttress;
                        # the deck runs 4 onto level bank beyond the 1:1 slope (approved: 8, the slope)
# Derek: "I'd like to see a version that is 5 blocks wide instead of 7": the arches 5 clear,
# as an option beside the 7-wide (the default). The 10-block bay is kept, so the lantern
# posts still stand on the buttresses: the piers thicken to 5, still centred on the 0-lines,
# and the arches stay centred on the 5-lines (block posts on the keystones).
WALL_BODY_OPENINGS = (7, 5)  # USER (Derek): the 7-wide (default, WALL_BODY_OPENING) and a version
                        # with 5-wide arches, both buildable (build(..., body='wall', opening=5))
WALL_BODY_OPENING_5 = 5 # USER (Derek): a version with 5-wide arches
WALL_BODY_PIER_5 = WALL_BODY_BAY - WALL_BODY_OPENING_5   # COUNT: 5-thick piers on the 0-lines (115..125
                        # arch, 118..122 pier around 120)
WALL_BODY_SHORT_5 = (WALL_BODY_OPENING_5,)   # USER (Derek) via the 7-wide: one 5-clear arch centred on 115
                        # (113..117), lantern posts 110 and 120 on the abutments' buttresses
WALL_BODY_LONG_5 = (WALL_BODY_OPENING_5,) * 5   # USER (Derek) via the 7-wide: five 5-clear arches on
                        # four 5-thick piers (118..122 .. 148..152), central arch on 135
WALL_BODY_ABUT_5 = WALL_BODY_BAY + WALL_BODY_BAY // 2 - (WALL_BODY_OPENING_5 - 1) // 2   # COUNT: 13, one
                        # longer than the 7-wide's 12: the narrower arch, still centred on the 5-line,
                        # starts one further from the bank (113, not 112), so the bank ends stay on the
                        # same 0-lines (short 100..130, long 100..170; same lengths, 31 and 71)
WALL_BODY_LAYOUTS = {   # COUNT: per clear opening: pier thickness, abutment length, short and long spans
    WALL_BODY_OPENING: dict(pier=PIER_T, abut=WALL_BODY_ABUT, short=WALL_BODY_SHORT, long=WALL_BODY_LONG),
    WALL_BODY_OPENING_5: dict(pier=WALL_BODY_PIER_5, abut=WALL_BODY_ABUT_5, short=WALL_BODY_SHORT_5,
                              long=WALL_BODY_LONG_5),
}

# Derek: "What if the arches of the bridge were 20 long instead of 10? Keep the buttress on each
# 20, keep the posts on each 10." build(..., body='wall', bay=20): a pier (with its buttress)
# centred on every world x that is a multiple of 20, one arch between each pair centred on the
# odd 10-line between them; the posts stay where they are (lantern posts on every 0-line, block
# posts on the 5s), so a lantern post stands on every buttress and the ones on the odd 10s sit
# over the arch crowns on the keystones.
WALL_BODY_BAY_20 = 20   # USER (Derek): arches 20 long, buttress on each 20, posts on each 10
WALL_BODY_BAYS = (WALL_BODY_BAY, WALL_BODY_BAY_20)   # USER (Derek): the 10-block bay (default) and
                        # the 20-block bay option, both buildable (build(..., body='wall', bay=20))
WALL_BODY_OPENING_20 = WALL_BODY_BAY_20 - PIER_T     # COUNT: 17 clear between 3-thick piers on the 20s
                        # (119..121, arch 122..138 centred on 130, pier 139..141)
WALL_BODY_SHORT_20 = (WALL_BODY_OPENING_20,)         # ESTIMATE: one 17-clear arch centred on an odd 10-line
                        # (110: 102..118) between abutment buttresses on the 20s either side (100, 120)
WALL_BODY_LONG_20 = (WALL_BODY_OPENING_20,) * 3      # ESTIMATE: three 17-clear arches on two piers (120,
                        # 140), arches centred on 110, 130, 150: 81 long, the nearest to the 10-bay's 71
                        # with an odd number of arches (a central arch) and ends on 0-lines (two arches:
                        # 61 long)
WALL_BODY_ABUT_20 = WALL_BODY_ABUT                   # COUNT: 12, the 10-bay's abutment rule kept: the
                        # opening starts 2 past the next 0-line, so the abutment buttress (and the lantern
                        # post on it) is the first 20-line in from each bank end, 10 from the end, and the
                        # bank ends land on the odd 10-lines (a bank-end lantern post, no buttress, as now)
WALL_BODY_WEST_X_20 = 90                             # ESTIMATE: example in-game x of the west bank-end post
                        # (an odd 10-line, 10 west of the abutment buttress on 100): short 90..130, long
                        # 90..170 (east end on the 10-bay long span's 170)
ARCH_PROFILE_20 = 'four-centred'   # ESTIMATE: a 17-wide two-centred arch at ratio 0.8 would rise 13 and
                        # even a semicircle 9; the deck keeps its height (walk y=71, 8 over the water), so
                        # the 20-block bay's arches are four-centred (Tudor) pointed arches springing at
                        # the waterline: steep haunch arcs, flat crown arcs meeting at a point
ARCH_20_RISE = ARCH_STYLES['pointed']['deck_h'] - 2 - ARCH_STYLES['pointed']['crown'] + 1   # COUNT: 6 open
                        # rows from the water surface (y=63) to the crown's top open row (y=68) under a
                        # flat deck; keystone y=69, deck face y=70, walk y=71 as now
ARCH_20_HAUNCH_R = 3.5  # ESTIMATE: radius of the haunch arcs (centred on the springing line)
ARCH_20_PHI = 60        # ESTIMATE: degrees round each haunch arc before the flat crown arc takes over
                        # (its centre below the springing on the line through the haunch centre)
                        # Heights per column: [2, 3, 3, 4, 4, 5, 5, 5, 6, 5, 5, 5, 4, 4, 3, 3, 2]; only
                        # the apex column (the keystone) reaches the full rise, so the crown reads pointed
WALL_BODY_LAYOUTS_20 = {   # COUNT: as WALL_BODY_LAYOUTS, for the 20-block bay
    WALL_BODY_OPENING_20: dict(pier=PIER_T, abut=WALL_BODY_ABUT_20, short=WALL_BODY_SHORT_20,
                               long=WALL_BODY_LONG_20, west_x=WALL_BODY_WEST_X_20,
                               profile=ARCH_PROFILE_20),
}
# Derek's arch: the 17-wide study arch (arch_runs.py; Derek: "arch is good"), as a column
# profile relative to its springing line S. arch_runs.py builds the study from these, and
# build(..., body='wall', bay=20, arch20='derek') builds every 17-wide opening from them, so
# the two cannot drift. Columns 1..17 across the opening, 9 under the keystone.
ARCH_20_DEREK = 'derek'    # USER (Derek: "arch is good"): build(..., bay=20, arch20='derek')
ARCH_20S = (ARCH_PROFILE_20, ARCH_20_DEREK)   # COUNT: the 20-block bay's arches: four-centred (default,
                        # unchanged) or Derek's arch
DEREK_WIDTH = WALL_BODY_OPENING_20   # COUNT: 17 clear, the 20-block bay's opening (the study's width)
DEREK_RUNS = (          # USER (Derek): his runs, crown outward: (first, last column), piece
    ((8, 10), 'slab'),  # USER (Derek): 8-10 slab
    ((6, 7), 'block'),  # USER (Derek): 6-7 / 11-12 block
    ((4, 5), 'slab'),   # USER (Derek): 4-5 / 13-14 slab
)
DEREK_HALF_STEP = 0.5   # USER (Derek: slab, block, slab): drop per run of his
DEREK_CROWN = 5.5       # COUNT (the study): the middle slabs' underside, S + 5.5 (68.5 on S = 63)
DEREK_KEYSTONE = 6      # COUNT (the study): the keystone row (chiseled above column 9), S + 6
# The ends, columns 3, 2, 1 on the left (15, 16, 17 mirrored): the soffit underside (outer half,
# inner half) over S, and the label. Each an upside-down stair, its low half outward (facing down
# the slope); column 1 the deepslate-brick jamb stair.
DEREK_ENDS = (
    ((4, 4.5), 'stair, inner half level with 4'),      # USER (Derek): 2, 3, 15, 16 stairs; level ESTIMATE
    ((3, 3.5), 'stair, a block lower'),                # USER (Derek): 2 and 16 up one block (from 2/2.5)
    ((0, 0.5), 'jamb stair, on the springing line'),   # ESTIMATE: the jamb stair, unchanged
)
_BAY_DEFAULT = object()    # opening not given: the bay's own (7 on the 10-block bay, 17 on the 20)


def derek_mirror(col, n=DEREK_WIDTH):
    """The column (1..n) mirrored about the centre: 8 -> 10, 1 -> 17."""
    return n + 1 - col


def derek_side_widths(n=DEREK_WIDTH):
    """Columns per run on the left side, centre outward, the centre column counted in
    the middle run, then one per end column: (2, 2, 2, 1, 1, 1) = 9; checked
    against DEREK_RUNS and DEREK_ENDS."""
    c = n // 2 + 1
    widths, nxt = [], c
    for (a, b), _ in DEREK_RUNS:
        if a <= c <= b:                   # the middle run, mirrored about the centre
            assert derek_mirror(a, n) == b, (a, b)
            a, b = a, c
        assert b == nxt, (a, b, nxt)
        widths.append(b - a + 1)
        nxt = a - 1
    assert len(DEREK_ENDS) == nxt, nxt
    widths += [1] * nxt
    assert sum(widths) == n // 2 + 1, widths
    return tuple(widths)


def derek_soffits(spring, n=DEREK_WIDTH):
    """Per column (left to right) of Derek's arch springing on y = spring: the underside
    (left half, right half) of the soffit, and the run index (0 the middle run; each end
    column its own run). His runs go outward from the crown, each half a block lower than
    the one before; columns 1-3 follow from DEREK_ENDS."""
    left = []                             # centre (index 0) outward to the jamb: ((outer, inner), k)
    widths = derek_side_widths(n)
    for k in range(len(DEREK_RUNS)):
        lev = spring + DEREK_CROWN - k * DEREK_HALF_STEP
        left += [((lev, lev), k)] * widths[k]
    for j, (bot, _) in enumerate(DEREK_ENDS):
        left.append(((spring + bot[0], spring + bot[1]), len(DEREK_RUNS) + j))
    half = n // 2
    out = [None] * n
    for d, ((o, i), k) in enumerate(left):
        out[half - d] = ((o, i), k)       # left side: the outer half is the left half
        out[half + d] = ((i, o), k)       # its mirror
    return out


def derek_piece(bot):
    """The piece that gives this soffit pair: (kind, first solid row, cell, facing).
    kind 'block' (cell None), 'slab' (top slab in cell) or 'stair' (upside-down)."""
    a, b = bot
    if a == b:
        if float(a).is_integer():
            return 'block', int(a), None, None
        return 'slab', int(a + 0.5), int(a - 0.5), None
    lo, hi = min(a, b), max(a, b)
    assert float(lo).is_integer() and hi == lo + 0.5, bot
    return 'stair', int(lo) + 1, int(lo), '-x' if a < b else '+x'


def derek_faces(w, b0, spring, z_faces, zs, p=None):
    """Derek's arch's face and soffit pieces for the opening starting at x = b0 springing on
    y = spring, as the study builds them (the masonry above each column's first solid row is
    the caller's): on the face rows (z_faces) the diorite ring on each column's first solid
    row (the chiseled keystone above the middle column) and down each riser, polished diorite
    slabs and stairs (deepslate-brick stairs at the jambs), the jamb ring up each support
    from the springing line; between the faces stone-brick slabs and stairs. Returns the
    per-column (pieces, first solid row by x, ring cells (x, y))."""
    p = p or PALETTE
    n = DEREK_WIDTH
    cols = derek_soffits(spring, n)
    pieces = [derek_piece(bot) for bot, _ in cols]
    top = {b0 + i: pc[1] for i, pc in enumerate(pieces)}
    b1 = b0 + n - 1
    mid = b0 + n // 2
    ring = set()
    for z in zs:
        face = z in z_faces
        for x in range(b0, b1 + 1):
            if face:
                w.put(x, top[x], z, p['feature'] if x == mid else p['accent_a'])
                ring.add((x, top[x]))
                for nb in (x - 1, x + 1):                     # the ring down each riser
                    if nb in top and top[nb] < top[x]:
                        for y in range(top[nb], top[x]):
                            w.put(nb, y, z, p['accent_a'])
                            ring.add((nb, y))
            kind, _, cell, facing = pieces[x - b0]
            if kind == 'slab':
                w.put(x, cell, z, p['accent_a_slab'] if face else p['pave_slab'], half='top')
            elif kind == 'stair':
                jamb = x in (b0, b1)
                blk = (p['accent_b_stairs'] if jamb else p['accent_a_stairs']) if face else p['trim_stairs']
                w.put(x, cell, z, blk, facing=facing, half='top')
        if face:
            for x, nb in ((b0, b0 - 1), (b1, b1 + 1)):
                for y in range(spring, top[x] + 1):           # jamb ring up the support
                    w.put(nb, y, z, p['accent_a'])
                    ring.add((nb, y))
    return cols, pieces, top, ring


def _opening(opening, bay=WALL_BODY_BAY):
    if opening is _BAY_DEFAULT:
        return WALL_BODY_OPENING_20 if bay == WALL_BODY_BAY_20 else WALL_BODY_OPENING
    return opening


def wall_body_layout(opening=_BAY_DEFAULT, bay=WALL_BODY_BAY):
    """The wall-body bay layout for a bay (WALL_BODY_BAYS) and a clear opening (10-block bay:
    one of WALL_BODY_OPENINGS; 20-block bay: WALL_BODY_OPENING_20): dict(pier=, abut=, short=,
    long=[, west_x=, profile=])."""
    if bay not in WALL_BODY_BAYS or isinstance(bay, bool):
        raise ValueError(f"body 'wall' bay must be one of {WALL_BODY_BAYS}, not {bay!r}")
    opening = _opening(opening, bay)
    layouts = WALL_BODY_LAYOUTS_20 if bay == WALL_BODY_BAY_20 else WALL_BODY_LAYOUTS
    if opening not in layouts or isinstance(opening, bool):
        raise ValueError(f"body 'wall' opening on the {bay}-block bay must be one of {tuple(layouts)}, "
                         f"not {opening!r}")
    return layouts[opening]


# ---------------------------------------------------------------- role palette
# The ward stone bridge's blocks (castle 'greymantle' style, light colourway),
# defined here so this module does not depend on the castle folder.
PALETTE = {
    'wall': 'stone_bricks',                 # masonry body (weathered by WEATHER)
    'base': 'cobblestone',                  # footings, foot of the abutments, end-post base
    'base_stairs': 'cobblestone_stairs',    # footing ledge
    'trim_stairs': 'stone_brick_stairs',    # cornice, soffit smoothing (never on the walk)
    'pave_slab': 'stone_brick_slab',        # deck steps: every walking slope is a slab
    'rail': 'stone_brick_wall',             # fence railing, end-post shaft
    'feature': 'chiseled_stone_bricks',     # keystones
    'accent_a': 'polished_diorite',         # voussoir ring, end-post head
    'accent_a_stairs': 'polished_diorite_stairs',
    'accent_a_slab': 'polished_diorite_slab',   # post caps and coping
    'accent_b': 'deepslate_bricks',         # segmental hood course
    'accent_b_stairs': 'deepslate_brick_stairs',  # springers, cutwater caps
    'pave': 'stone_bricks', 'kerb': 'polished_andesite',
    'kerb_slab': 'polished_andesite_slab',  # kerb on the deck steps
    'lintel': 'smooth_stone',               # the lintel style's deck slabs (the castle's paving)
    'light': 'lantern',
    'bank_top': 'grass_block', 'bank_soil': 'dirt', 'bank_rock': 'stone',
    'bed': 'gravel', 'water': 'water', 'path': 'dirt_path',
}
# ESTIMATE (the castle style's weathering mix): every plain wall block by position
WEATHER = (('stone_bricks', 70), ('cracked_stone_bricks', 18), ('mossy_stone_bricks', 12))


def _pick(mix, x, y, z, salt=0):
    """A fixed pseudo-random choice from (name, weight) pairs by position."""
    h = (x * 73856093) ^ (y * 19349663) ^ (z * 83492791) ^ (salt * 2654435761)
    h = (h ^ (h >> 13)) * 1274126177 & 0xFFFFFFFF
    r = h % sum(wt for _, wt in mix)
    for name, wt in mix:
        if r < wt:
            return name
        r -= wt
    return mix[-1][0]


def _wall(w, x, y, z):
    w.put(x, y, z, _pick(WEATHER, x, y, z))


def _r(v):
    return int(math.floor(v + 0.5))


# ---------------------------------------------------------------- arch shapes
def profile(style, n):
    """Open rows above the springing line for each of the n columns of one arch."""
    s = ARCH_STYLES[style]
    if style == 'round':                       # semicircle on the opening's width
        a = n / 2
        return [max(1, _r(math.sqrt(max(0.0, a * a - (i + 0.5 - a) ** 2)))) for i in range(n)]
    if style == 'segmental':                   # circle through both springings and the crown
        a, rise = n / 2, s['rise']
        r = (a * a + rise * rise) / (2 * rise)
        yc = rise - r
        return [max(1, min(rise, _r(yc + math.sqrt(max(0.0, r * r - (i + 0.5 - a) ** 2)))))
                for i in range(n)]
    if style == 'pointed':                     # two-centred: each half an arc of radius R
        R = s['ratio'] * n
        out = []
        for i in range(n):
            u = i + 0.5
            u = u if u <= n / 2 else n - u     # mirror the right half onto the left
            out.append(max(1, _r(math.sqrt(max(0.0, R * R - (u - R) ** 2)))))
        return out
    raise ValueError(style)


def four_centred(n, rise, r1=ARCH_20_HAUNCH_R, phi=ARCH_20_PHI):
    """Open rows above the springing line for each of the n columns of a four-centred
    (Tudor) pointed arch of `rise` rows: from each jamb a haunch arc of radius r1 centred
    on the springing line, phi degrees round, then a flat crown arc tangent to it, the two
    crown arcs meeting at the apex (n/2, rise). Rounded to whole rows; only the apex
    column (two for an even n) reaches the full rise, so the crown reads pointed."""
    a = n / 2
    c, s = math.cos(math.radians(phi)), math.sin(math.radians(phi))
    d = ((a - r1) ** 2 + rise * rise - r1 * r1) / (2 * ((a - r1) * c - rise * s + r1))
    assert d > 0, 'four-centred arch: haunch too wide or too steep for the rise'
    big, cx, cy = d + r1, r1 + d * c, -d * s     # crown arc radius and centre (left half)
    assert cx > a, 'four-centred arch: the crown arcs must meet in a point'
    tu = r1 - r1 * c                             # where the haunch arc hands over
    out = []
    apex = {(n - 1) // 2, n // 2}
    for i in range(n):
        u = i + 0.5
        u = u if u <= a else n - u
        if u <= tu:
            y = math.sqrt(max(0.0, r1 * r1 - (u - r1) ** 2))
        else:
            y = cy + math.sqrt(max(0.0, big * big - (u - cx) ** 2))
        out.append(max(1, min(rise if i in apex else rise - 1, _r(y))))
    return out


# ---------------------------------------------------------------- layout
def layout(openings, pier_t=PIER_T):
    """Bays [(x0, x1)] (open cells) and piers [(x0, x1)] between them; span = clear length."""
    bays, piers, x = [], [], 0
    for k, n in enumerate(openings):
        bays.append((x, x + n - 1))
        x += n
        if k < len(openings) - 1:
            piers.append((x, x + pier_t - 1))
            x += pier_t
    return bays, piers, x


def deck_levels(span, piers, stepped, abut_steps, abut_len):
    """Deck level (0 = flat) for every x from -abut_len to span+abut_len-1, and
    the step cells [(x, facing)].

    Stepped: from each bank the deck climbs one block at each step cell, which
    carries a bottom slab (half a block) on its level, so the walk grades
    level, slab, level + 1. The step cells are every STEP_PITCH-th cell of the
    abutment counted back from the channel (so each slab has a full cell
    above it before the next one) and the first (bank-side) cell of every
    pier up to the middle. Left half computed, right half mirrored, so the
    crown sits in the middle and every bay is level."""
    xs = range(-abut_len, span + abut_len)
    if not stepped:
        return {x: 0 for x in xs}, []
    mid = (span - 1) / 2
    steps = [-1 - STEP_PITCH * k for k in range(abut_steps)]
    assert not steps or steps[-1] > -abut_len + 1, 'abutment too short for its slab steps'
    steps += [p0 for (p0, p1) in piers if p1 < mid]
    lev = {}
    for x in xs:
        m = x if x <= mid else span - 1 - x
        lev[x] = sum(1 for s in steps if s < m)
    cells = [(s, '+x') for s in steps] + [(span - 1 - s, '-x') for s in steps]
    return lev, sorted(cells)


# ---------------------------------------------------------------- terrain
def terrain(w, span, walk, dry=False, p=PALETTE, extra=0):
    """Channel (water, or a dry grassy floor with a lane) between x 0..span-1,
    banks either side sloping 1:1 up to the walking level, then level for
    LAND columns (LAND + extra where the abutments run on past the slope's
    top). Returns the box shown."""
    app = walk - WATER_SURFACE
    x0, x1 = -app - extra - LAND, span + app + extra + LAND - 1
    z0, z1 = -REACH, DECK_W - 1 + REACH
    lane0 = (span - ROAD_W) // 2
    for x in range(x0, x1 + 1):
        d = -1 - x if x < 0 else x - span if x >= span else None
        for z in range(z0, z1 + 1):
            if d is None:
                if dry:
                    w.fill(x, BED, z, x, FLOOR_TOP - 1, z, p['bank_soil'])
                    road = lane0 <= x < lane0 + ROAD_W
                    w.put(x, FLOOR_TOP, z, p['path'] if road else p['bank_top'])
                else:
                    w.put(x, BED, z, p['bed'])
                    w.fill(x, BED + 1, z, x, WATER_SURFACE - 1, z, p['water'])
                continue
            top = min(WATER_SURFACE - 1 + d, walk - 1)
            for y in range(BED, top + 1):
                w.put(x, y, z, p['bank_top'] if y == top else
                      p['bank_soil'] if y >= top - 2 else p['bank_rock'])
            if (x < -app or x >= span + app) and 1 <= z <= DECK_W - 2 and top == walk - 1:
                w.put(x, top, z, p['path'])           # approach path in line with the walk
    return x0, x1, z0, z1


# ---------------------------------------------------------------- the bridge
def _block_post(w, x, y, z, p=PALETTE):
    """The wall's block post from rail level y: BLOCK_POST_BODY stone bricks
    (the weathered mix) in the rail line, top level with the rail top; a
    bottom-slab cap only if BLOCK_POST_CAP is set (it is not)."""
    for k in range(BLOCK_POST_BODY):
        _wall(w, x, y + k, z)
    if BLOCK_POST_CAP:
        w.put(x, y + BLOCK_POST_BODY, z, p[BLOCK_POST_CAP], half='bottom')


def _lantern_post(w, x, y, z, p=PALETTE):
    """The wall's lantern post from rail level y: LANTERN_POST_BODY stone
    bricks (the weathered mix), LANTERN_POST_TOP_N stone-brick walls, a
    lantern standing on the top one."""
    for k in range(LANTERN_POST_BODY):
        _wall(w, x, y + k, z)
    for k in range(LANTERN_POST_TOP_N):
        w.put(x, y + LANTERN_POST_BODY + k, z, p[LANTERN_POST_TOP])
    w.put(x, y + LANTERN_POST_BODY + LANTERN_POST_TOP_N, z, p['light'])


def grid_origin(openings, arch=ARCH_STYLE, west_x=GRID_WEST_X, body=BODY, opening=_BAY_DEFAULT,
                bay=WALL_BODY_BAY):
    """World offset (added to the build's local x) that puts the west bank-end
    post (local xa) on world x = west_x. openings is unused (xa depends on the
    arch's deck height, or the wall body's abutment for its bay and opening, alone) but
    kept so callers name the bridge they place."""
    if west_x % POST_GRID:
        raise ValueError(f'west_x {west_x} is not on the {POST_GRID}-grid (a world x ending in 0)')
    xa = (-wall_body_layout(opening, bay)['abut'] if body == 'wall'
          else -ARCH_STYLES[arch]['deck_h'] - GRID_END_EXTEND)
    return west_x - xa


def _buttress(w, x, low, base, top, side, walk, p=PALETTE):
    """A castle-wall stepped buttress on column x against the face on `side`
    (-1: downstream, in front of z = 0; +1: upstream, behind z = DECK_W - 1):
    the first step (1 out) cobblestone from `low` to the base row, weathered
    bricks up to top - 1 (the corbel course at `top` joins it with a full brick,
    placed with the course); the second step (2 out) cobblestone to the base
    row, then bricks, a BUTTRESS_CAP stair facing the face on base +
    BUTTRESS_STEP2_UP (no higher than walk - BUTTRESS_CLEAR). Returns its cells."""
    z1 = -1 if side < 0 else DECK_W
    z2 = z1 + side
    toward = '+z' if side < 0 else '-z'
    cells = []
    for y in range(low, base + 1):
        for z in (z1, z2):
            w.put(x, y, z, p['base'])
            cells.append((x, y, z))
    for y in range(base + 1, top):
        _wall(w, x, y, z1)
        cells.append((x, y, z1))
    cap = min(base + BUTTRESS_STEP2_UP, walk - BUTTRESS_CLEAR)
    if cap > base:
        for y in range(base + 1, cap):
            _wall(w, x, y, z2)
            cells.append((x, y, z2))
        w.put(x, cap, z2, p[BUTTRESS_CAP], facing=toward)
        cells.append((x, cap, z2))
    return cells


def _end_pier(w, corner, cells, walk, p=PALETTE):
    """A 2x2 gate pier (END_POST_2X2) on the cells [(x, z)] from rail level:
    END_PIER_BODY rows of weathered stone bricks, a bottom END_PIER_CAP slab on
    each cell but the outer corner `corner` (the 0-line column on the parapet
    line), which carries a stone-brick wall and a lantern (END_PIER_LANTERN),
    level with the lantern posts' lanterns."""
    ys = {walk[x] for x, _ in cells}
    assert len(ys) == 1, 'a bank-end pier stands on a level deck'
    y = ys.pop()
    for (x, z) in cells:
        for k in range(END_PIER_BODY):
            _wall(w, x, y + k, z)
        top = y + END_PIER_BODY
        if (x, z) == corner and END_PIER_LANTERN == 'outer':
            for k in range(LANTERN_POST_BODY + LANTERN_POST_TOP_N - END_PIER_BODY):
                w.put(x, top + k, z, p[LANTERN_POST_TOP])
            w.put(x, y + LANTERN_POST_BODY + LANTERN_POST_TOP_N, z, p['light'])
        else:
            w.put(x, top, z, p[END_PIER_CAP], half='bottom')


def build_bridge(w, openings, arch=ARCH_STYLE, parapet=PARAPET, stepped=STEPPED,
                 dry=DRY, abut_steps=None, p=PALETTE, grid=False, ox=0, body=BODY,
                 opening=_BAY_DEFAULT, parapet_out=PARAPET_OUT, end_post=END_POST, bay=WALL_BODY_BAY,
                 arch20=ARCH_PROFILE_20):
    """Build one stone arch bridge (and its banks) into World w.

    openings: clear width of each opening, left to right; one = shore
    abutments only, more = piers in the water. arch / parapet: the style
    switches. grid (fence parapet only): the castle wall's parapet in world
    x (world x = local x + ox): a lantern post on every column whose world x
    is divisible by POST_GRID, a block post on the other multiples of
    BLOCK_POST_GRID, the rail everywhere else; blocks still go in at local x.
    body 'wall' (grid mode, pointed arches, over water): the castle wall's
    body, see BODY; opening (body 'wall'): the clear opening its bay layout
    is drawn for, WALL_BODY_OPENINGS (7, the default, or 5: 5-thick piers);
    parapet_out (body 'wall'): PARAPET_OUTS, 1 (default: the parapet corbelled
    1 out, 7 across) or 0 (on the deck faces, 5 across, PARAPET_OUT_NARROW) or
    'flush' (on the deck faces, nothing outside z 0..4 from the crown row up,
    PARAPET_OUT_FLUSH); end_post (body 'wall', parapet_out 1): END_POSTS,
    'lantern' (default) or '2x2' (a 2x2 gate pier on each corner of each end);
    bay (body 'wall'): WALL_BODY_BAYS, 10 (default) or 20 (piers and buttresses
    on the multiples of 20, 17-clear four-centred arches on the odd 10-lines,
    WALL_BODY_BAY_20; opening then defaults to, and must be, 17); arch20
    (bay 20): ARCH_20S, 'four-centred' (default, the Tudor arches) or 'derek'
    (Derek's arch, the study's column profile DEREK_*, springing so its
    keystone row sits where the Tudor keystone does, under the deck face row).
    Returns an info dict for labels and notes."""
    if arch not in ARCH_STYLES:
        raise ValueError(f'arch must be one of {sorted(ARCH_STYLES)}, not {arch!r}')
    if parapet not in PARAPETS:
        raise ValueError(f'parapet must be one of {PARAPETS}, not {parapet!r}')
    if grid and parapet != 'fence':
        raise ValueError(f'grid mode places fence posts; parapet {parapet!r} has none to place')
    assert POST_GRID == LIGHT_GRID and POST_GRID % BLOCK_POST_GRID == 0, 'lanterns on the lantern posts'
    if body not in BODIES:
        raise ValueError(f'body must be one of {BODIES}, not {body!r}')
    wall_body = body == 'wall'
    if wall_body and not (grid and arch == 'pointed' and not dry):
        raise ValueError("body 'wall' is built for the grid (grid=True), pointed arches, over water")
    assert PARAPET_OUT == 1 and BUTTRESS_STEPS == 2, 'the wall body is drawn 1 out, 2 steps'
    if parapet_out not in PARAPET_OUTS:
        raise ValueError(f'parapet_out must be one of {PARAPET_OUTS}, not {parapet_out!r}')
    if not wall_body and parapet_out != PARAPET_OUT:
        raise ValueError("parapet_out sets the wall body's parapet; it needs body='wall'")
    flush = parapet_out == PARAPET_OUT_FLUSH
    out = 0 if flush else parapet_out            # parapet planes 1 out (7 across) or on the faces
    course_dy = FLUSH_TOP_DY if flush else 1 + parapet_out   # corbel course one row under the parapet row
                                                 # (flush: no course; the columns stop under the crown row)
    if end_post not in END_POSTS:
        raise ValueError(f'end_post must be one of {END_POSTS}, not {end_post!r}')
    pier2 = end_post == END_POST_2X2
    if pier2 and not (wall_body and parapet_out == PARAPET_OUT):
        raise ValueError("end_post '2x2' is built for body='wall' with the 7-across parapet (parapet_out=1)")
    wb = wall_body_layout(opening, bay)
    opening = _opening(opening, bay)
    if not wall_body and (opening != WALL_BODY_OPENING or bay != WALL_BODY_BAY):
        raise ValueError("opening and bay choose the wall body's bay layout; they need body='wall'")
    bay_w = bay if wall_body else POST_GRID       # buttresses on the multiples of this (wall body)
    if wall_body and bay == WALL_BODY_BAY_20 and any(n != opening for n in openings):
        raise ValueError(f"body 'wall', bay {bay}: every opening is {opening} clear, not {list(openings)} "
                         f"(use short(body='wall', bay={bay}) / long(...))")
    if arch20 not in ARCH_20S:
        raise ValueError(f'arch20 must be one of {ARCH_20S}, not {arch20!r}')
    derek = arch20 == ARCH_20_DEREK
    if derek and not (wall_body and bay == WALL_BODY_BAY_20):
        raise ValueError("arch20 chooses the 20-block bay's arches; it needs body='wall', bay=20")
    if GRID_END_EXTEND:
        raise NotImplementedError('GRID_END_EXTEND: extending the deck onto the banks is pending Derek')
    S = ARCH_STYLES[arch]
    walk0 = WATER_SURFACE + S['deck_h']          # flat walking level
    app = S['deck_h']                            # 1:1 bank run
    abut = wb['abut'] if wall_body else app      # abutment length (wall body: to a 0-line)
    pier_t = wb['pier'] if wall_body else PIER_T
    bays, piers, span = layout(openings, pier_t)
    if abut_steps is None:
        abut_steps = SHORT_ABUT_STEPS if not piers else LONG_ABUT_STEPS
    lev, steps = deck_levels(span, piers, stepped, abut_steps, abut)
    xa, xb = -abut, span + abut - 1
    walk = {x: walk0 + lev[x] for x in lev}
    box = terrain(w, span, walk0, dry, p, extra=abut - app)
    W = DECK_W

    # --- arches: first solid row (soffit) per bay column, spring per bay
    top, springs, rises, profiles, soffits = {}, [], [], [], []
    for (b0, b1) in bays:
        n = b1 - b0 + 1
        crown_top = walk[b0] - 2 - S['crown']    # top open row at the crown
        if derek:                                # Derek's arch: keystone row on the crown course
            spring = crown_top + 1 - DEREK_KEYSTONE
            assert spring >= WATER_SURFACE, f"Derek's arch would spring below the water ({spring})"
            cols = derek_soffits(spring, n)
            prof = [derek_piece(bot)[1] - spring for bot, _ in cols]   # first solid row over the spring
            springs.append(spring)
            rises.append(max(prof))
            profiles.append(prof)
            soffits.append([bot for bot, _ in cols])
            for i, h in enumerate(prof):
                top[b0 + i] = spring + h
            continue
        if arch == 'lintel':
            prof = [crown_top - WATER_SURFACE + 1] * n
        elif wall_body and wb.get('profile') == ARCH_PROFILE_20:
            prof = four_centred(n, ARCH_20_RISE)  # the 20-block bay: Tudor arches under the same deck
        else:
            prof = profile(arch, n)
        spring = crown_top - max(prof) + 1
        assert spring >= WATER_SURFACE, f'{arch} arch of {n} would spring below the water'
        springs.append(spring)
        rises.append(max(prof))
        profiles.append(prof)
        for i, h in enumerate(prof):
            top[b0 + i] = spring + h

    # --- masonry: abutments, piers and spandrels up to the deck's face row
    for x in range(xa, xb + 1):
        y0 = top.get(x, BED + 1)
        for z in range(W):
            for y in range(y0, walk[x] - 1):
                _wall(w, x, y, z)

    # --- piers: cutwater upstream, battered cobblestone footing all round
    joins, buttresses = set(), []                # wall body: corbel-course joins, (x, where)
    for (p0, p1) in piers:
        pm = (p0 + p1) // 2
        body = {(x, z) for x in range(p0, p1 + 1) for z in range(W)}
        z1, z2 = W, W + 1                        # nose rows beyond the upstream face
        for x in range(p0, p1 + 1):
            for y in range(BED + 1, CUTWATER_TOP + 1):
                _wall(w, x, y, z1)
            w.put(x, CUTWATER_TOP + 1, z1, p['accent_b_stairs'], facing='-z')
            body.add((x, z1))
        for y in range(BED + 1, CUTWATER_TOP):
            _wall(w, pm, y, z2)
        w.put(pm, CUTWATER_TOP, z2, p['accent_b_stairs'], facing='-z')
        for x in (pm - 1, pm + 1):                # shoulders beside the tip, one lower
            if p0 <= x <= p1 and x != pm:         # (a 5-thick pier: its nose tapers, corners footed)
                for y in range(BED + 1, CUTWATER_TOP - 1):
                    w.put(x, y, z2, p['base'])
                w.put(x, CUTWATER_TOP - 1, z2, p['accent_b_stairs'], facing='-z')
                body.add((x, z2))
        body.add((pm, z2))
        if wall_body:                            # the cutwater's middle rises to the corbel course
            for y in range(CUTWATER_TOP + 1, walk[pm] - course_dy):
                _wall(w, pm, y, z1)
            if PIER_BUTTRESS:                    # downstream: a stepped buttress, 2 out
                body |= {(pm, -1), (pm, -2)}
        foot = {}
        for (x, z) in body:
            for dx, dz, f in ((1, 0, '-x'), (-1, 0, '+x'), (0, 1, '-z'), (0, -1, '+z')):
                c = (x + dx, z + dz)
                if c not in body and c not in foot:
                    foot[c] = f
        for (x, z), f in foot.items():
            for y in range(BED + 1, FOOTING_TOP):
                w.put(x, y, z, p['base'])
            if not dry or FOOTING_TOP > FLOOR_TOP:
                w.put(x, FOOTING_TOP, z, p['base_stairs'], facing=f)
        if wall_body:
            joins.add(pm)
            if PIER_BUTTRESS:
                buttresses.append((pm, 'pier'))
                _buttress(w, pm, BED + 1, FOOTING_TOP - 1, walk[pm] - course_dy, -1, walk[pm], p)

    # --- cobblestone foot where the abutment faces meet the bank slope
    for x in list(range(xa, 0)) + list(range(span, xb + 1)):
        d = -1 - x if x < 0 else x - span
        y = (FLOOR_TOP if dry else min(WATER_SURFACE - 1 + d, walk0 - 1)) + 1
        if y <= walk0 - 3:
            for z in (0, W - 1):
                w.put(x, y, z, p['base'])
    if wall_body:                                # buttresses under the lantern posts over the abutments
        for x in list(range(xa, 0)) + list(range(span, xb + 1)):
            d = -1 - x if x < 0 else x - span
            bank = min(WATER_SURFACE - 1 + d, walk0 - 1)
            course = walk[x] - course_dy
            post = xa < x < xb and (x + ox) % bay_w == 0   # (20-block bay: the 20-lines only)
            if ABUT_BUTTRESS and post and course - bank - 1 >= BUTTRESS_MIN_ROWS:
                buttresses.append((x, 'abutment'))
                joins.add(x)
                for side in (-1, 1):
                    _buttress(w, x, bank, bank, course, side, walk[x], p)
            elif bank + 1 <= walk0 - BUTTRESS_CLEAR:  # battered plinth: base + base stairs, 1 out
                for zp, f in ((-1, '+z'), (W, '-z')):
                    w.put(x, bank, zp, p['base'])
                    w.put(x, bank + 1, zp, p['base_stairs'], facing=f)

    # --- face details of each opening: ring, keystone, springers, soffit stairs, hood
    ring_cells = set()
    for (b0, b1), spring, prof in zip(bays, springs, profiles):
        n = b1 - b0 + 1
        if arch == 'lintel':
            continue
        if derek:                                # the study's pieces, faces diorite, soffit stone brick
            ring_cells |= derek_faces(w, b0, spring, (0, W - 1), range(W), p)[3]
            continue
        mid = sorted({b0 + (n - 1) // 2, b0 + n // 2})
        for z in range(W):
            face = z in (0, W - 1)
            for x in range(b0, b1 + 1):
                if face:
                    w.put(x, top[x], z, p['feature'] if x in mid else p['accent_a'])
                    ring_cells.add((x, top[x]))
                for nb, toward in ((x - 1, '-x'), (x + 1, '+x')):
                    if nb in top and b0 <= nb <= b1 and top[nb] < top[x]:
                        if face:
                            for y in range(top[nb], top[x]):
                                w.put(nb, y, z, p['accent_a'])
                                ring_cells.add((nb, y))
                        w.put(x, top[x] - 1, z, p['accent_a_stairs'] if face else p['trim_stairs'],
                              facing=toward, half='top')
            if face:
                for x, nb, f in ((b0, b0 - 1, '-x'), (b1, b1 + 1, '+x')):
                    for y in range(spring, top[x] + 1):       # jamb ring up the support
                        w.put(nb, y, z, p['accent_a'])
                        ring_cells.add((nb, y))
                    if top[x] - spring >= 2:                 # springer in the corner
                        w.put(x, top[x] - 1, z, p['accent_b_stairs'], facing=f, half='top')
    if arch == 'segmental':                      # deepslate-brick hood outside the ring
        for (x, y) in sorted(ring_cells):
            for c in ((x, y + 1),):
                if c in ring_cells or c[0] not in walk or c[1] > walk[c[0]] - 2:
                    continue
                b = w.get(c[0], c[1], 0)
                if b is not None and b.name in dict(WEATHER):
                    for z in (0, W - 1):
                        w.put(c[0], c[1], z, p['accent_b'])

    # --- deck: paving and kerbs (lintels across each lintel bay), face rows, cornice
    lintel = set()
    if arch == 'lintel':
        for (b0, b1) in bays:
            lintel.update(range(b0 - 1, b1 + 2))
    for x in range(xa, xb + 1):
        y = walk[x] - 1
        for z in range(W):
            if x in lintel:
                w.put(x, y, z, p['lintel'])
            elif z in (0, W - 1):
                _wall(w, x, y, z)
            else:
                w.put(x, y, z, p['kerb'] if z in (1, W - 2) else p['pave'])
        for zc, f in ((-1, '+z'), (W, '-z')):
            if wall_body:
                continue                         # the corbelled parapet row, below
            if w.get(x, y, zc) is None:
                w.put(x, y, zc, p['trim_stairs'], facing=f, half='top')
    # steps: a bottom slab across the walk (kerbs included) on the low cell before
    # each rise, so every walking slope is half-block slabs, never stairs
    step_x = {}
    for x, f in steps:
        step_x[x] = f
        for z in range(1, W - 1):
            w.put(x, walk[x], z, p['kerb_slab'] if z in (1, W - 2) else p['pave_slab'], half='bottom')

    # --- parapet on both faces: base level beside a step is the higher neighbour's
    para = {x: max(walk[n] for n in (x - 1, x, x + 1) if n in walk) for x in walk}
    pier_mid = [(p0 + p1) // 2 for (p0, p1) in piers]
    post_x, lit_x = set(), set()
    if grid:                                     # world grid: replaces every-4, pier and step posts
        post_x = {x for x in range(xa + 1, xb) if (x + ox) % BLOCK_POST_GRID == 0}
        lit_x = {x for x in post_x if (x + ox) % POST_GRID == 0}
    elif parapet == 'fence':
        post_x = {x for x in range(xa, xb + 1) if (x - xa) % FENCE_POST_EVERY == 0}
        post_x |= set(pier_mid) | set(step_x)
    elif parapet == 'posts':
        post_x = {x for x in range(xa, xb + 1) if (x - xa) % POSTS_EVERY == 0}
        post_x |= set(step_x) | {xb}
    corbel_course = {}                           # wall body: (x, z) -> 'stair' | 'join' | 'keystone'
    end_piers = {}                               # end_post '2x2': (x, z) cells of each pier's footprint
    if pier2:
        for xs in ((xa, xa + 1), (xb - 1, xb)):
            for zs in ((-1, 0), (W - 1, W)):
                end_piers[(xs[0] if xs[0] == xa else xs[1], zs[0] if zs[0] < 0 else zs[1])] = \
                    [(x, z) for x in xs for z in zs]
    if wall_body:                                # parapet corbelled 1 out, the course at walk - 2
                                                 # (parapet_out 0: on the faces, the course at walk - 1;
                                                 # 'flush': no course)
        joins |= lit_x | {xa, xb}
        for zc, zf, f in () if flush else ((-1, 0, '+z'), (W, W - 1, '-z')):
            for x in range(xa, xb + 1):
                y = walk[x] - course_dy
                behind = w.get(x, y, zf)
                if KEYSTONE_CORBEL and behind is not None and behind.name == p['feature']:
                    w.put(x, y, zc, p['feature'])
                    corbel_course[(x, zc)] = 'keystone'
                elif x in joins:
                    _wall(w, x, y, zc)
                    corbel_course[(x, zc)] = 'join'
                else:
                    w.put(x, y, zc, p['trim_stairs'], facing=f, half='top')
                    corbel_course[(x, zc)] = 'stair'
                if out:
                    _wall(w, x, walk[x] - 1, zc)  # the parapet row, 1 out
    faces = (-1, W) if wall_body and out else (0, W - 1)
    for z in faces:
        for x in range(xa + 1, xb):
            y = para[x]
            for yy in range(walk[x], y):         # beside a step: wall under the raised piece
                _wall(w, x, yy, z)
            if parapet == 'solid':
                _wall(w, x, y, z)
                w.put(x, y + 1, z, p['accent_a_slab'], half='bottom')
            elif x in lit_x:
                _lantern_post(w, x, y, z, p)
            elif grid and x in post_x:
                _block_post(w, x, y, z, p)
            elif x in post_x:
                _wall(w, x, y, z)
                w.put(x, y + 1, z, p['accent_a_slab'], half='bottom')
            elif parapet == 'fence':
                w.put(x, y, z, p['rail'])
        for x in (xa, xb):                       # bank-end lantern posts
            y = walk[x]
            if grid and GRID_END_POST == 'lantern':
                _lantern_post(w, x, y, z, p)     # Derek: the lantern posts' stack, no diorite
                continue
            w.put(x, y, z, p['base'])
            for yy in range(y + 1, y + END_POST_H - 1):
                w.put(x, yy, z, p['rail'])
            w.put(x, y + END_POST_H - 1, z, p['accent_a'])
            w.put(x, y + END_POST_H, z, p['light'])
    for corner, cells in end_piers.items():      # Derek: 2x2 posts at the bank ends
        _end_pier(w, corner, cells, walk, p)

    corbels = set()                              # the wall's buttresses, as corbels (LANTERN_CORBEL)
    if grid and LANTERN_CORBEL:
        for x in sorted(lit_x):
            for zc, f in ((-1, '+z'), (W, '-z')):
                if w.get(x, walk[x] - 2, zc) is None:
                    w.put(x, walk[x] - 2, zc, p['trim_stairs'], facing=f, half='top')
                    corbels.add((x, walk[x] - 2, zc))

    if wall_body:                                # Derek: the columns align with the buttresses
        bx = sorted(x for x, _ in buttresses)    # (20-block bay: the lantern posts on the 20s)
        want = sorted(x for x in lit_x if (x + ox) % bay_w == 0)
        centred = all((b0 + b1) % 2 == 0 and ((b0 + b1) // 2 + ox) % bay_w == bay_w // 2
                      for b0, b1 in bays)        # each arch centred between its buttresses
        if bx != want or not centred or (ox + xa) % POST_GRID or (ox + xb) % POST_GRID:
            raise ValueError(
                f"body 'wall' needs a buttress under every lantern post on the {bay_w}-grid and a lantern "
                f"post on every buttress, arches centred between them, bank ends on the {POST_GRID}-grid: "
                f"openings {list(openings)} give buttresses {[x + ox for x in bx]}, lantern posts "
                f"{sorted(x + ox for x in lit_x)}, arch centres "
                f"{[(b0 + b1) / 2 + ox for b0, b1 in bays]}, ends {xa + ox}, {xb + ox} "
                f"(use short(body='wall', opening={opening}, bay={bay}) / long(...))")

    crown = max(lev.values())
    return dict(bays=bays, piers=piers, span=span, lev=lev, walk=walk, walk0=walk0,
                steps=sorted(step_x), crown=crown, xa=xa, xb=xb, length=xb - xa + 1,
                springs=springs, rises=rises, profiles=profiles, box=box, arch=arch,
                parapet=parapet, stepped=stepped, dry=dry, openings=list(openings),
                deck_h=S['deck_h'], posts=sorted(post_x), grid=grid, ox=ox,
                grid_posts=[(x, x + ox, x in lit_x) for x in sorted(post_x)] if grid else [],
                corbels=sorted(corbels), body=body, faces=faces,
                buttresses=sorted(buttresses), joins=sorted(joins), corbel_course=corbel_course,
                opening=opening if wall_body else None, pier_t=pier_t,
                parapet_out=parapet_out if wall_body else None,
                course_dy=course_dy if wall_body else None,
                end_post=end_post, end_piers=end_piers, bay=bay if wall_body else None,
                arch_profile=(ARCH_20_DEREK if derek else wb.get('profile', arch)) if wall_body else arch,
                soffits=soffits)


def build(openings, arch=ARCH_STYLE, parapet=PARAPET, stepped=STEPPED, dry=DRY, abut_steps=None,
          grid=False, west_x=None, body=BODY, opening=_BAY_DEFAULT,
          parapet_out=PARAPET_OUT, end_post=END_POST, bay=WALL_BODY_BAY, arch20=ARCH_PROFILE_20):
    """A fresh World with terrain and one bridge. Returns (world, info).

    grid=True places the bridge in world x: the west bank-end post on west_x
    and the castle wall's parapet between the bank ends: a lantern post on
    every world x divisible by POST_GRID (ending in 0), a block post on every
    other one divisible by BLOCK_POST_GRID (ending in 5), the stone-brick wall
    rail between. The World is then in world x; info keeps the bridge's local
    x (bays, walk, xa, ...) and gives the offset as info['ox'] (world x =
    local x + ox). body='wall' (grid mode only): the castle wall's body;
    opening (body 'wall'): 7 (default) or 5, the clear width its bays are
    drawn for (pass the matching short/long openings); parapet_out (body
    'wall'): 1 (default, 7 across parapet to parapet), 0 (5 across) or
    'flush' (5 wide from the crown row up); end_post (body 'wall', 7 across):
    'lantern' (default) or '2x2' (a 2x2 gate pier on each corner of each end);
    bay (body 'wall'): 10 (default) or 20 (WALL_BODY_BAY_20; pass short/long(...,
    bay=20)); arch20 (bay 20): 'four-centred' (default) or 'derek' (Derek's arch).
    west_x defaults to GRID_WEST_X (100), or WALL_BODY_WEST_X_20 (90) on
    the 20-block bay, whose bank ends land on the odd 10-lines."""
    if not grid:
        w = World()
        info = build_bridge(w, openings, arch=arch, parapet=parapet, stepped=stepped,
                            dry=dry, abut_steps=abut_steps, body=body, opening=opening,
                            parapet_out=parapet_out, end_post=end_post, bay=bay, arch20=arch20)
        return w, info
    if west_x is None:
        west_x = WALL_BODY_WEST_X_20 if body == 'wall' and bay == WALL_BODY_BAY_20 else GRID_WEST_X
    ox = grid_origin(openings, arch, west_x, body, opening, bay)
    local = World()
    info = build_bridge(local, openings, arch=arch, parapet=parapet, stepped=stepped,
                        dry=dry, abut_steps=abut_steps, grid=True, ox=ox, body=body,
                        opening=opening, parapet_out=parapet_out, end_post=end_post, bay=bay,
                        arch20=arch20)
    w = World()
    for (x, y, z), b in local.blocks.items():
        w.blocks[(x + ox, y, z)] = b
    return w, info


def short(arch=ARCH_STYLE, body=BODY, opening=_BAY_DEFAULT, bay=WALL_BODY_BAY):
    """The short span's openings for an arch style (body 'wall': WALL_BODY_SHORT,
    WALL_BODY_SHORT_5 with opening=5, WALL_BODY_SHORT_20 with bay=20)."""
    return wall_body_layout(opening, bay)['short'] if body == 'wall' else ARCH_STYLES[arch]['short']


def long(arch=ARCH_STYLE, body=BODY, opening=_BAY_DEFAULT, bay=WALL_BODY_BAY):
    """The long span's openings for an arch style (body 'wall': WALL_BODY_LONG,
    WALL_BODY_LONG_5 with opening=5, WALL_BODY_LONG_20 with bay=20)."""
    return wall_body_layout(opening, bay)['long'] if body == 'wall' else ARCH_STYLES[arch]['long']
