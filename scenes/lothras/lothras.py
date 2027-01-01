"""Lothras: the sky city of the Highneedle style, a city of needles on every peak.

    python -m blockrender scenes/lothras/lothras.py

The design grew out of the cloud-city concepts (kept in git history): the user picked the
needle grown from the summit ("I still like that design the most", USER), asked for it
bigger with more towers and then "Let's make the tops bigger" (USER), and named it Lothras,
a city in the Highneedle style (USER). A wide needle of the mountain's banded rock grows from
the summit through the clouds and flares in a corbelled cone of dark blackstone bricks into
five tiers: a broad ring of houses, a market tier with turrets, a cherry garden, a ring of
turrets, and the keep with its spire. Terrace walls carry glass arcades; flights of stairs climb
between the tiers.

Each of the mountain's lesser peaks (west shoulder, east subpeak, south shoulder) grows a
crowned needle of the same design with two or three tiers of houses, turrets and a keep. Two
crowns join the centre: the east crown shares the lowest ring's floor as a district, and the
west crown shares the market tier's floor, its corbel drum rising through the lowest ring's
edge. The south crown stops just short of the ring behind a short gate bridge. Arched bridges
link the upper tiers, on pillars down to the floors below and braced where they fly free.

Inside every needle a stairwell ("a spiral staircase around a ladder to each pillar", USER):
a ladder up a central column with a spiral ramp of slabs round it, from a 2-wide foot door on the
hillside to a stair house on the lowest crown floor, which opens through a gateway in the terrace
wall above it onto the city.

Every route is walkable without jumping (USER, in game: "All the bridges I've looked at weren't
walkable"): bridge decks rise in half-block steps with their parapets on edge rows beside a clear
path 3 wide, flights of smooth quartz stairs climb between all the tiers of every needle, house
rings keep a 2-wide walk inside their parapets, and the stairwells climb half a block at a time.
routes.py lists the routes; tests/test_lothras_walkable.py walks them with blockrender.walk.

Every building has a door where the walk reaches it (USER: "none of the buildings have doors yet"), and
sea lanterns set into the stairwell linings, the foot corridors' ceilings and the hall floors light every
enclosed walk (USER: "the staircase towers need lighting"; checked with blockrender.light).

Every building is furnished (USER: "I want to add interiors to all the buildings"): lothras_interiors.py furnishes
houses as dwellings, market houses as shops, keeps, turrets and small houses; lothras_arcanum.py builds the Arcanum
(enchanting, alchemy, library) in the hall under the garden, lothras_armory.py the armory, smithy, archery range and
lounge in the west crown's halls, lothras_chapel.py the chapel in the hall under the turret ring, lothras_bazaar.py a
covered bazaar in the hall under the market tier (USER: "Feels like a large market or little shops could be
interesting", then "a mall inside around the sides"): a ring of huts, a mall of walk-in shops against the wall, four
gateways, a gallery with upper shops and a tea house; bazaar_render.py draws it. Every interior
keeps 2-wide walks and is lit to level 8 or more with themed lights (tests/test_lothras_interiors.py);
interiors_render.py draws them.

Green space (USER: "I'd like to add green space to lothras. The lawn area up there looks cool I'd like more space like
that but not everywhere"): four lawns in the cherry garden's look, grass and cherry trees with the light paving kept as
walks through and round them, in a chosen few places: the east and south crowns' rings and two open stretches of the
central lowest ring (GREENS, greens()). out/lothras_greens_plan.png shows them from above.

Street life (USER: "The city walkways need more on them. Flowers, benches, street lamps, etc. it needs to feel more loved in
and busy"): the last pass, streetkit.py, lines every walk with street lamps, benches, planters, market stalls, fountains,
banners and lanterns, keeps every walking lane as wide as it was and lights every open street cell to level 8
(tests/test_lothras_streets.py); streets_render.py draws it close up.

Massing level (ESTIMATE throughout). The materials are the Highneedle style's roles in its
palette (Nightstone Moon, USER: scenes/highneedle/roles.py): the city takes its blocks from
roles.palette(), so a change of the style's palette recolours the city in one edit. The
needle's rock below the waist, the mountain, the terrain and the clouds stay natural. y is world Y; the mountain is mountain/mountain.py unchanged (summit
y 164; peaks y 127, 116, 101).

Writes out/lothras_{iso,iso_back,front,close,greens_plan,section_needle,cutaway_needles}.png.
"""
import functools
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'highneedle'))

import citykit as K                     # noqa: E402
import peaktowers as P                  # noqa: E402
import lothras_interiors as I                   # noqa: E402  (furnishing, light and walk checks of every building)
import lothras_arcanum as arcanum                        # noqa: E402  (the enchanting and potions hall)
import lothras_armory as armory                         # noqa: E402  (the armory, smithy, archery range and lounge)
import lothras_chapel as chapel                         # noqa: E402  (the chapel in the hall under the turret ring)
import lothras_bazaar as bazaar                         # noqa: E402  (the covered bazaar in the hall under the market tier)
import streetkit                                         # noqa: E402  (street life along the walks: lamps, benches, stalls)
import roles as style_roles             # noqa: E402  (the Highneedle style's role palettes)
import house_sets as HS                 # noqa: E402  (the style's house material sets and roof shapes)
from blockrender import World, L        # noqa: E402

NAME = 'Lothras (Highneedle style)'
SLUG = 'lothras'

# ------------------------------------------------------------------ the central needle (ESTIMATES)
SUMMIT_Y = 164
NEEDLE_FROM_Y = 138      # starts on the peak, about 15 in radius there (terrain.py heightmap)
NEEDLE_BASE_R = 15       # the first concept: 14
NEEDLE_SUMMIT_R = 12     # first concept: 8 (first enlarged version: 10)
NEEDLE_WAIST_Y = 196     # first concept: 200
NEEDLE_WAIST_R = 11      # first concept: 7 (23 across instead of 15; first enlarged version: 9)
NEEDLE_HANG = 4          # below the summit: no needle block more than this above the ground
FLARE = 1.8              # corbel curve from the waist to the lowest tier (flares late, under the wide tops)
CRAG = 0.16

# ------------------------------------------------------------------ the central tiers (ESTIMATES)
# (floor top y, radius, what stands on it); lowest floor y 230 (USER: "way higher than the mountain")
# first concept: (232, 32), (246, 22), (260, 13)
# USER: "Let's make the tops bigger": first enlarged version (230, 37), (243, 27), (255, 19), (266, 14), (277, 9)
TIERS = [(230, 50, 'houses'), (243, 37, 'market'), (255, 26, 'garden'), (266, 17, 'turrets'),
         (277, 11, 'keep')]
KEEP = (6, 17, 19)       # the central keep: radius, wall height, warped cone (top about y 314)
HOUSES = (70, 36)        # houses attempted on the lowest ring and on the market tier
SMALL_HOUSES = 5         # tiny houses on a peak needle's tier
# Lots, outside walls included. USER: "Small houses would be dwellings" and "leave walking paths through the areas":
# a dwelling is at least 6 x 7 (4 x 5 clear inside, room for a 2-wide walk past its furniture), a few family houses
# 8 x 9; a shop at least 5 x 7 (3 x 5 inside: a counter and a 2-wide aisle). First: houses 4 x 5 to 5 x 6, market
# houses 3 x 4 to 4 x 4 (2 x 3 inside at the least, too small to furnish). Fewer fit, as agreed.
HOUSE_SIZES = {'houses': [(6, 7), (6, 7), (6, 7), (7, 7), (6, 8), (7, 8), (8, 9)],
               'market': [(5, 7), (5, 7), (5, 8), (6, 8)]}
LOT_TRIES = 20000        # random lot positions tried per tier (first: 3000; the bigger lots need more tries to pack)
HOUSE_IN = 1             # house lots keep this far from the terrace wall of the tier above (first: 2, as the trees)
LOT_RIM = 2              # a house lot keeps this many blocks clear of its tier's parapet every way (diagonals too),
                         # so the walk inside the parapet stays 2 wide where the rim runs diagonally

# ------------------------------------------------------------------ the peak needles (ESTIMATES)
# Each a small copy of the central design: needle radius at its foot (24 below the peak top, the peak's own width
# there), at the peak top and at its waist; tiers as above; keep (radius, wall height, cone).
FOOT_DEPTH = 24
# First enlarged version: crowns 21, 21 and 21 across with one or two small tiers; now about twice as wide.
PEAK_NEEDLES = {
    'West shoulder': dict(r=(9.5, 7.0, 6.0), waist_y=212,
                          tiers=[(243, 26, 'houses'), (255, 15, 'market'), (266, 8, 'keep')], keep=(4, 12, 10)),
    'East subpeak': dict(r=(9.0, 6.5, 5.5), waist_y=200,
                         tiers=[(230, 18, 'houses'), (243, 11, 'keep')], keep=(4, 10, 9)),
    'South shoulder': dict(r=(9.0, 6.5, 5.5), waist_y=200,
                           tiers=[(230, 20, 'houses'), (242, 11, 'keep')], keep=(4, 10, 8)),
}
# The bigger crowns would collide with the central rings, so two of them join a central tier as a
# district on the same floor: (peak, its tier index, central tier index). The east crown joins the
# lowest ring at y 230; the west crown joins the market tier at y 243, standing over the lowest
# ring's edge on its corbel drum. The south crown stops just short of the ring.
MERGES = [('West shoulder', 0, 1), ('East subpeak', 0, 0)]
# Bridges: (peak, its tier index, central tier index, sideways turn of the central landing in degrees)
BRIDGES = [('West shoulder', 1, 2, 0), ('East subpeak', 1, 1, 0), ('South shoulder', 0, 0, 0)]
PILLAR_REACH = 18        # a bridge pillar stands on whatever floor is at most this far below it
BRACE_RUN = 6            # a free (unsupported) run of the bridge at least this long gets a brace
BRIDGE_W = 3
BRIDGE_ARCH = 3
PILLAR_EVERY = 4         # arcade pillars where a bridge crosses a lower central terrace
CORRIDOR = 3             # houses and trees keep this far from a bridge's line

# ------------------------------------------------------------------ walking (ESTIMATES): every route walkable without jumping
# USER, walking the city in game: "All the bridges I've looked at weren't walkable." Every bridge deck, tier stair, gateway
# and stairwell is laid out so a player crosses without jumping (blockrender.walk; routes.py lists the routes,
# tests/test_lothras_walkable.py walks them): rises of half a block (slabs) or a stair, paths 2 to 3 wide and clear,
# 2 blocks of headroom or more.
FLIGHT_W = (3, 2)        # a flight between tiers is 3 stairs wide, 2 where 3 do not fit
FLIGHT_CLEAR = 2         # houses, trees and turrets keep this far from a flight and its landing
STAIR_SIDE = {'central': '-z', 'West shoulder': '-z', 'East subpeak': '-z',
              'South shoulder': '+x'}   # the south crown's -z side is its bridge's: its flights stand on +x
PROMENADE = 2            # houses and trees keep this many blocks clear inside each tier's parapet: a walk 2 wide round it
MARKET_TURRET_IN = 5     # the market turrets stand this far in from the rim, clear of that walk (first: 4)
TURRET_IN = 4            # the turret ring's turrets stand this far in from its rim, against the terrace wall above,
                         # leaving a walk 2 wide inside the parapet (first: 3, a gap of 1)
KEEP_TURRET_IN = 0       # the keep turrets stand on the keep terrace's rim, in its parapet line, on corbels where they
                         # overhang (first: 2 in, where they closed the terrace off at the diagonals)
KEEP_TURRET_NUDGE = (0, 10, -10, 20, -20)   # degrees: a keep turret moves round the rim this far to stand clear
KEEP_HOUSE_IN = 1        # the tiny houses round a keep stand 1 in from the rim, so a walk 2 wide or more runs round
                         # the keep inside them (first: 2.7 in)
GATE_W, GATE_H = 3, 3    # the gateway out of the hall round each crown stair house, in the next tier's terrace wall
GATE_CLEAR = 6           # and a way out kept clear this far beyond it

# ------------------------------------------------------------------ the needle stairs (ESTIMATES)
# USER: "a spiral staircase around a ladder to each pillar". In every needle a lined stairwell: a
# ladder up one face of a central quartz brick column ('trim'), and a spiral round it. The spiral was
# one blackstone stair per block of rise, 16 to a turn; on the diagonals a step could only be reached from
# its side, so it could not be walked without jumping. It is now a walkable spiral ramp of blackstone
# slabs rising half a block at a time (blockrender.walk).
WELL_R = 3.65            # the stairwell's open radius (7 across); its lining stands round it (9 across outside)
SPIRAL_IN = 1.4          # the spiral's inner edge: 2 blocks wide (1.4 to 3.65 from the axis), round the ladder's eye
RISE_PER_TURN = 6        # at most this many blocks of rise per turn: half a block between neighbouring cells, 5.5 blocks
                         # of headroom (each stairwell takes a little less, to start at its door and end at LANDING_END)
LANDING_END = 240        # the spiral reaches the crown floor at this angle (degrees, 0 = +x, 90 = +z), just short of
                         # the door (DOOR_ANGLE); the top landing runs on round to it, open over the spiral below
LANDING_OVER = 4.5       # the landing floor covers the spiral only where it runs at least this far below (headroom)
DOOR_ANGLE = 270         # foot corridor and crown door face -z (toward the viewer's side)
DOOR_W = 2               # foot corridor, foot door and crown door: 2 wide (double doors)
FOOT_H = 3               # the foot corridor is 3 high (the doors 2, under a lintel)
FOOT_ABOVE = 3           # the foot door sits where the hillside is this far above the needle's foot
SLIT_EVERY = 4           # a window slit every 4 blocks of rise, between the peak top and the waist

# ------------------------------------------------------------------ doors and lights (ESTIMATES)
# USER: "none of the buildings have doors yet". Every building gets a door (DOOR, the style's warped door) where the
# walk network reaches it, opening level with the street onto its own floor (doors(); the door routes in
# tests/test_lothras_walkable.py). USER: "the staircase towers need lighting" (in game the stairwell was pitch dark):
# light blocks set flush into the stairwell lining, the foot corridors' ceilings and the floors of the halls round the
# stair houses, none on the walking path, so every enclosed walk has block light MIN_LIGHT or more (blockrender.light).
LAMP = 'sea_lantern'     # light 15, a pale cyan-white glow that suits Nightstone Moon (chosen; no role names a light block)
LAMP_ANGLES = (45, 135, 225, 315)   # in the stairwell lining, at head height over the ramp, 4 to a turn
CORRIDOR_LAMP_EVERY = 4  # a lamp in the foot corridor's ceiling every 4 blocks
HALL_LAMP_EVERY = 5      # a lamp in the hall floor every 5 blocks each way (block light 10 or more between them)
MIN_LIGHT = 8            # the least block light on any enclosed walk (no hostile mobs spawn at 8 or more)
ARMORY_NEEDLE = 'West shoulder'   # the armory fills this crown's hall (its interiors light it: no floor lamps)
# The central hall under the market tier holds the covered bazaar (lothras_bazaar.py), lit by lanterns on chains: no
# floor lamps there either.

# ------------------------------------------------------------------ lawns (ESTIMATES): green spaces in a few chosen places
# USER: "I'd like to add green space to lothras. The lawn area up there looks cool I'd like more space like that but not
# everywhere." The lawn up there is the cherry garden (y 255): grass with a sparse grove of cherry trees. Four more lawns
# in its look, a chosen few on open paving (greens()): grass_block floor, cherry trees at the garden's density, and the
# light paving kept as paths through and round them. Every lawn is open to the sky and leaves paved: the walk 2 wide
# inside the parapet (PROMENADE), a walk GREEN_WALL_WALK wide along the terrace wall of the tier above, GREEN_BUILDING_GAP
# round every building (its door included), every flight, landing, gateway and bridge corridor (the needle's blocked
# cells), the floor where a crown joins a central ring, and radial paths GREEN_PATH_W wide across the grass.
# Each lawn: name, needle, tier index, where on the ring (angle in degrees, 0 = +x, 90 = +z, None: all round), half its
# arc in degrees, the angles of its radial paths (none on the narrow central stretches, which have walks either side),
# its label side. Spots chosen on the floors left open (ESTIMATE): the east and south crowns' rings, which hold no houses,
# and two open stretches of the central lowest ring, on its west side and at its front, both seen from the front-left.
GREENS = [
    dict(name='West lawn', needle='central', tier=0, angle=156, span=12, paths=(), side='right'),
    dict(name='Front lawn', needle='central', tier=0, angle=232, span=13, paths=(), side='left'),
    dict(name='East crown lawn', needle='East subpeak', tier=0, angle=None, span=None, paths=(0, 90, 180),
         side='left'),
    dict(name='South crown lawn', needle='South shoulder', tier=0, angle=None, span=None, paths=(45, 135, 225, 315),
         side='right'),
]
GREENS_SEEN = ('West lawn', 'Front lawn', 'South crown lawn')  # labelled on the front-left views; the rest on the back
GREEN_WALL_WALK = 2      # a paved walk this wide kept along the terrace wall of the tier above
GREEN_BUILDING_GAP = 2   # paving kept this far round every building
GREEN_PATH_W = 3         # each radial path across a lawn
GREEN_MIN_PATCH = 8      # grass patches smaller than this stay paved (no specks)
GREEN_CELLS_PER_TREE = 33   # a cherry tree to this many cells of grass, as in the cherry garden (980 cells, 30 trees: counted)
GREEN_MIN_TREES = 2      # and at least this many on every lawn (the small central ones: 2)
GREEN_TREE_H = (4, 6)    # trunk heights, as the garden's (K.grove)
GREEN_TREE_ROOM = 2      # a tree stands only where its crown (this far round its log) is free of all but cherry leaves
GREEN_TREE_GAP = 3       # and at least this far from another tree's log (the garden's grove spacing)

# ------------------------------------------------------------------ materials: the style's roles
# Every block below comes from the Highneedle palette (roles.DEFAULT, Nightstone Moon), so the city
# follows the style. Where the city needs a block no role names, the choice is noted (ESTIMATE).
PAL = style_roles.palette()
RAMP = PAL['base_slab']              # stairwell spiral: blackstone slabs, half a block up at a time (bottom and top halves)
STEP = PAL['trim_stairs']            # flights between tiers: smooth quartz stairs (no calcite stairs exist)
DECK_SLAB = PAL['trim_slab']         # the half steps of the bridge decks: smooth quartz slabs (no calcite slabs exist)
WALL = PAL['wall_smooth']            # keep walls: smooth quartz (houses: HOUSE_SET_WEIGHTS below)
TRIM = PAL['trim']                   # house corners, bands, columns, pillars: quartz bricks
TERRACE = PAL['trim']                # terrace walls under each tier floor: quartz bricks (first: blackstone, too heavy)
# Floors and bridge decks: no role names a paving block (chosen). The first pick, polished blackstone
# everywhere, read too heavy from above (USER: "I agree the floors are heavy when that dark"), so the
# floors are a light field with a dark ring inside the parapet, kept for definition.
PAVE = 'calcite'                     # the field of every floor, the bridge decks, landings
PAVE_ALT = 'quartz_bricks'           # checkered with PAVE for a paved texture (None: a plain field)
PAVE_EDGE = 'polished_blackstone'    # the ring round each floor, under and inside the parapet
PAVE_EDGE_W = 2                      # ring width in blocks, counted from the floor's rim
TERRACE_BAND = PAL['wall']           # the band course in the terrace walls, every 7 up: blackstone bricks
ROOF, ROOF_CAP = PAL['roof_stairs'], PAL['roof']   # warped stairs, warped planks (cones and caps)
# Houses: each house one of the style's material sets (house_sets.SETS: wall field with an optional plinth,
# lower storey or band, corner columns, roof stairs and cap, glass) and one roof shape (house_sets.ROOFS: mostly
# the hip family at different heights, with steep gables, a dormer gable and a flat roof garden as accents), both
# picked per house from HOUSE_SET_WEIGHTS and HOUSE_ROOF_WEIGHTS. First: smooth quartz and quartz brick houses
# alternating under one low warped hip. USER: "make it so every single house isn't exactly the same", approved as
# previewed ("Highneedle yes") with "I do still want most to be the hip/round style maybe just different heights".
HOUSE_SET_WEIGHTS = HS.SET_WEIGHTS    # 3 : 3 : 2 : 2 : 2 : 1.5 : 1 : 1 (today's two sets most common)
HOUSE_ROOF_WEIGHTS = HS.ROOF_WEIGHTS  # hip family 11 of 15 (low 3, mid 3, steep 2, rounded 2, needle 1), accents 1 each
HOUSE_PICK_TRIES = 12    # re-picks: half avoid a neighbour's set, the rest its set and roof together (a picture choice)
HOUSE_NEAR = 12          # houses this close on one floor count as neighbours (ESTIMATE; 3 let two dark houses share a view)
GLASS = PAL['glass'].replace('_pane', '')          # arcades are full blocks: cyan stained glass
GOLD = PAL['gold']
PARAPET = 'polished_blackstone_brick_wall'         # no role names a wall block (chosen)
CORBEL, CORBEL_BAND = PAL['wall'], PAL['keystone']  # the flare: polished blackstone bricks, chiseled bands
DOOR, LIGHT = PAL['door'], PAL['light']             # warped doors, soul lanterns
GROVE_LOG, GROVE_LEAVES = 'cherry_log', 'cherry_leaves'  # kept: the gardens' pink (chosen)
ROCK = ('stone', 'andesite', 'stone', 'deepslate')       # natural: the mountain's own rock


def pave_block(x, z, edge):
    """The floor block at (x, z), `edge` steps in from the floor's rim (rim = 1)."""
    if edge <= PAVE_EDGE_W:
        return PAVE_EDGE
    if PAVE_ALT and (x + z) % 2:
        return PAVE_ALT
    return PAVE


# ------------------------------------------------------------------ one needle city (central or on a peak)
def needle_radius(y, th, from_y, base_r, top_y, top_r, waist_y, waist_r, t1, r_tier):
    """A needle: base_r at from_y narrowing to top_r at its peak's top, to waist_r at
    waist_y, then the corbel flaring to r_tier under the lowest tier (floor blocks at t1)."""
    if y <= waist_y:
        if y <= top_y:
            r = base_r + (top_r - base_r) * max(0.0, (y - from_y) / (top_y - from_y))
        else:
            r = top_r + (waist_r - top_r) * (y - top_y) / (waist_y - top_y)
        crag = CRAG * (math.sin(3 * th + y * 0.13) * 0.6 + math.sin(7 * th - y * 0.21) * 0.4)
        return r * (1 + crag)
    return waist_r + (r_tier - waist_r) * ((y - waist_y) / (t1 - waist_y)) ** FLARE


def corridor(a, b, half):
    """Cells (x, z) within `half` of the segment a-b."""
    (ax, az), (bx, bz) = a, b
    L_ = math.hypot(bx - ax, bz - az)
    out = set()
    for x in range(int(min(ax, bx) - half - 1), int(max(ax, bx) + half + 2)):
        for z in range(int(min(az, bz) - half - 1), int(max(az, bz) + half + 2)):
            s = max(0.0, min(L_, ((x - ax) * (bx - ax) + (z - az) * (bz - az)) / L_))
            if math.hypot(ax + (bx - ax) * s / L_ - x, az + (bz - az) * s / L_ - z) <= half:
                out.add((x, z))
    return out


def on_rim(w, cells, inside, floor, fy):
    """A building standing in a tier's parapet line: a corbel under each of its cells past the floor's edge,
    and no parapet left inside it."""
    for x, z in cells:
        if (x, z) not in floor:
            w.put(x, fy - 1, z, CORBEL)
    for x, z in inside:
        b = w.get(x, fy, z)
        if b is not None and b.name == PARAPET:
            w.remove(x, fy, z)
        if w.get(x, fy - 1, z) is None:
            w.put(x, fy - 1, z, PAVE_EDGE)


def house_front(x0, z0, x1, z1, cx, cz):
    """The side a house's door will face (as door_candidates picks first): the one facing most
    away from the needle's axis; its gable, dormer and turret follow it."""
    L_ = math.hypot((x0 + x1) / 2 - cx, (z0 + z1) / 2 - cz) or 1
    ox, oz = ((x0 + x1) / 2 - cx) / L_, ((z0 + z1) / 2 - cz) / L_
    return max(DIRS4, key=lambda d: (round(DIRS4[d][0] * ox + DIRS4[d][1] * oz, 3), -list(DIRS4).index(d)))


def varied_house(w, a, hx, hz, wx, wz, fy, hh, cx, cz, key):
    """A house on the lot (hx, hz, wx, wz), walls hh high on floor top fy, in a material set and roof shape picked from
    HOUSE_SET_WEIGHTS and HOUSE_ROOF_WEIGHTS, deterministically from `key` (as K.rnd): the roof only where it
    suits the lot (house_sets.eligible), re-picked while a neighbour within HOUSE_NEAR has the same set (the
    first half of HOUSE_PICK_TRIES) or the same set and roof, and a low hip wherever the roof would run into
    anything already built above its eave course (a terrace wall, a turret, a neighbour's roof); an eave cell
    that meets a wall is left out. Records (set, roof) in a['house_looks']; returns the front side and the set's
    slab, the hood the door pass hangs over a door that no eave covers."""
    x1, z1 = hx + wx - 1, hz + wz - 1
    front = house_front(hx, hz, x1, z1, cx, cz)
    fw = HS.front_width(wx, wz, front)
    looks = a.setdefault('house_looks', [])
    if not hasattr(w, 'house_looks'):
        w.house_looks = []           # every needle's houses, so a district's houses see the ring's
    near = [(sk, rk) for (bx0, bz0, bx1, bz1), by, sk, rk in w.house_looks if by == fy and
            bx0 - HOUSE_NEAR <= x1 + 1 and hx - 1 <= bx1 + HOUSE_NEAR and
            bz0 - HOUSE_NEAR <= z1 + 1 and hz - 1 <= bz1 + HOUSE_NEAR]
    roofs = {k: v for k, v in HOUSE_ROOF_WEIGHTS.items() if HS.eligible(k, fw, wx * wz)}
    for t in range(HOUSE_PICK_TRIES):
        sk = HS.pick(HOUSE_SET_WEIGHTS, K.rnd(*key, t, 71))
        rk = HS.pick(roofs, K.rnd(*key, t, 72))
        if t < HOUSE_PICK_TRIES // 2 and sk in (n[0] for n in near):
            continue                 # first try for a set no neighbour has, then only for a new set and roof pair
        if (sk, rk) not in near:
            break
    s = HS.SETS[sk]
    K.house(w, hx, hz, wx, wz, fy, hh, s['wall'], window=s['glass'], corner=s['corner'])
    HS.courses(w, hx, hz, x1, z1, fy, hh, s)
    if rk != 'hip' and any(w.get(x, y, z) is not None and (hx <= x <= x1 and hz <= z <= z1 or y > fy + hh + 1)
                           for x, y, z in HS.roof_blocks(hx, hz, x1, z1, fy, fy + hh, s, rk, front)):
        rk = 'hip'                   # (an eave cell against a wall is left out, as put_roof(only_empty) does)
    HS.put_roof(w, hx, hz, x1, z1, fy, fy + hh, s, rk, front, only_empty=True)
    looks.append(((hx, hz, x1, z1), sk, rk))
    w.house_looks.append(((hx, hz, x1, z1), fy, sk, rk))
    return front, HS.SLAB[s['cap']]


def small_house(w, hx, hz, fy, key):
    """A tiny 3 x 3 flat-topped house on a peak needle's tier, 4 high, in a material set picked as the
    houses' (its walls, corner columns and cap; the top in its corner block)."""
    s = HS.SETS[HS.pick(HOUSE_SET_WEIGHTS, K.rnd(*key, 73))]
    K.house(w, hx, hz, 3, 3, fy, 4, s['wall'], flat=s['corner'], window=None, corner=s['corner'])
    HS.courses(w, hx, hz, hx + 2, hz + 2, fy, 4, s)
    w.put(hx + 1, fy + 4, hz + 1, s['cap'])


def building(a, kind, fy, box=None, rnd=None, h=None, prefer=None):
    """Record a building in needle anchors a['buildings'] for the door pass (doors()) and the interiors
    (interiors.furnish_city): its kind, floor top fy and footprint, a box (x0, z0, x1, z1) of walls or a
    round tower (cx, cz, r), its wall height h, and the sides its door should face first (prefer)."""
    a.setdefault('buildings', []).append(dict(kind=kind, fy=fy, box=box, round=rnd, h=h, prefer=prefer))


def needle_city(w, t, cx, cz, from_y, radii, top_y, waist_y, tiers, keep, hang, seed, blocked, stairs='-z'):
    """Build a needle with its corbel and tiered crown city into w. radii = (foot, peak top, waist).
    blocked: cells kept clear of houses, trees, chapels and turrets (bridge corridors, stairs).
    stairs: the side ('-z', '+x'...) of the flights between the tiers (None: no flights). Returns anchors."""
    a = {}
    base_r, top_r, waist_r = radii
    t1 = tiers[0][0] - 1
    r0 = tiers[0][1]

    rad = functools.partial(needle_radius, from_y=from_y, base_r=base_r, top_y=top_y, top_r=top_r, waist_y=waist_y,
                            waist_r=waist_r, t1=t1, r_tier=r0)   # rad(y, th); a partial, not a closure: pickled
    solid = K.solid_of_revolution(cx, cz, from_y, t1, rad, r0 + 2)

    def pick(x, y, z):
        if y > waist_y + 2:
            return CORBEL_BAND if y % 5 == 0 else CORBEL
        wob = int(2 * math.sin(x * 0.4 + z * 0.23))
        return ROCK[((y + wob) // 4) % len(ROCK)]
    keep_fn = K.from_peak(t, hang=hang, summit_y=top_y + 1)
    solid = {c for c in solid if keep_fn(*c)}
    K.put_shell(w, solid, pick)
    a.update(solid=solid, from_y=from_y, top_y=top_y, waist_y=waist_y, fy=tiers[0][0], cx=cx, cz=cz, tiers=tiers)
    a['buildings'] = []
    a['needle'] = K.front_point(w, lambda x, y, z: y == (top_y + waist_y) // 2
                                and math.hypot(x - cx, z - cz) < r0)
    a['corbel'] = K.front_point(w, lambda x, y, z: y == (waist_y + t1) // 2 + 3
                                and math.hypot(x - cx, z - cz) < r0 + 1)
    a['rad'] = rad

    # floors, walls between tiers with cyan glass arcades, parapets, front stairs
    for i, (fy, r, _) in enumerate(tiers):
        cells = K.disc(cx, cz, r)
        ed = K.edge_distance(cells)
        for x, z in cells:
            w.put(x, fy - 1, z, pave_block(x, z, ed[(x, z)]))
        if i > 0:
            prev = tiers[i - 1][0]
            for x, z in K.perimeter(cells):
                for yy in range(prev, fy - 1):
                    arch = (yy - prev) % 7 in (2, 3, 4) and (x * 3 + z) % 4 == 0
                    w.put(x, yy, z, GLASS if arch else (TERRACE_BAND if (yy - prev) % 7 == 0 else TERRACE))
        for x, z in K.perimeter(cells):
            w.put(x, fy, z, PARAPET)
    corridors = set(blocked)                            # the bridge corridors handed in
    a['stair_cells'] = set()
    if stairs:
        flights(w, cx, cz, tiers, stairs, blocked, a)
        gateway(w, cx, cz, tiers, blocked)
    a['ways'] = set(blocked) - corridors                # the flights and gateways with their margins (street life keeps
                                                        # clear of them; build_city adds the bridge corridors)

    # what stands on each tier
    for i, (fy, r, kind) in enumerate(tiers):
        inner_r = tiers[i + 1][1] + 2 if i + 1 < len(tiers) else 0
        edge = 1 + PROMENADE                 # a walk round the tier inside its parapet (first: houses from 1 or 2 in)
        ring = {c for c, e in K.edge_distance(K.disc(cx, cz, r)).items() if e > edge} - K.disc(cx, cz, inner_r)
        ring -= blocked
        inner_floor = K.disc(cx, cz, r) - K.perimeter(K.disc(cx, cz, r))
        if kind in ('houses', 'market') and i + 1 < len(tiers):     # lots may stand nearer the wall above
            ring_l = {c for c, e in K.edge_distance(K.disc(cx, cz, r)).items() if e > edge} \
                - K.disc(cx, cz, tiers[i + 1][1] + HOUSE_IN) - blocked
        else:
            ring_l = ring
        lot_ring = {(x, z) for x, z in ring_l if all((x + i, z + j) in inner_floor for i in range(-LOT_RIM, LOT_RIM + 1)
                                                    for j in range(-LOT_RIM, LOT_RIM + 1))}
        if kind in ('houses', 'market'):
            n = HOUSES[0] if kind == 'houses' else HOUSES[1]
            taken = set(blocked)
            if kind == 'market':
                for k in range(4):
                    th = math.pi / 4 + k * math.pi / 2
                    tx, tz = int(round(cx + (r - MARKET_TURRET_IN) * math.cos(th))), \
                        int(round(cz + (r - MARKET_TURRET_IN) * math.sin(th)))
                    if (tx, tz) in ring and not K.disc(tx, tz, 2) & (a['stair_cells'] | corridors):
                        K.tower(w, tx, tz, fy, 14, 2, TRIM, ROOF_CAP, window=GLASS, roof_h=6, tip=GOLD)
                        building(a, 'market turret', fy, rnd=(tx, tz, 2))
                        taken |= K.disc(tx, tz, 4)
                a['market'] = K.front_point(w, lambda x, y, z, fy=fy: y == fy + 10
                                            and math.hypot(x - cx, z - cz) <= r)
            if r > 14:
                lots = K.place_lots(lot_ring, seed + i, n, HOUSE_SIZES[kind], taken, tries=LOT_TRIES) \
                    if ring else []
                for j, (hx, hz, wx, wz) in enumerate(lots):
                    hh = 5 + int(K.rnd(seed, i, j) * 3)
                    front, hood = varied_house(w, a, hx, hz, wx, wz, fy, hh, cx, cz, (seed, i, j))
                    building(a, 'market house' if kind == 'market' else 'house', fy,
                             box=(hx, hz, hx + wx - 1, hz + wz - 1), h=hh, prefer=(front,))
                    a['buildings'][-1]['hood'] = hood
            else:                            # a small tier: tiny flat-roofed houses between its rim and the wall above
                d = (r + inner_r - 2) / 2 + 0.3
                for j in range(SMALL_HOUSES):
                    th = 2 * math.pi * (j + 0.5) / SMALL_HOUSES
                    hx = int(round(cx + d * math.cos(th))) - 1
                    hz = int(round(cz + d * math.sin(th))) - 1
                    if K.rect(hx, hz, hx + 2, hz + 2) & blocked:
                        continue
                    small_house(w, hx, hz, fy, (seed, i, j))
                    building(a, 'small house', fy, box=(hx, hz, hx + 2, hz + 2), h=4)
                    taken |= K.rect(hx - 1, hz - 1, hx + 3, hz + 3)
            K.grove(w, ring - taken, fy, seed + 50 + i, density=0.04 if r > 14 else 0.0, log=GROVE_LOG, leaves=GROVE_LEAVES)
            if 'houses' not in a and r > 14:
                a['houses'] = K.front_point(w, lambda x, y, z, fy=fy, ring=ring: y == fy + 4 and (x, z) in ring)
        elif kind == 'garden':
            garden = {c for c, e in K.edge_distance(K.disc(cx, cz, r)).items() if e > 1} - K.disc(cx, cz, inner_r - 1)
            for x, z in garden:
                w.put(x, fy - 1, z, 'grass_block')
            tk = set(blocked) | K.disc(cx, cz, tiers[i + 1][1] + 1)
            # the chapel stands in the hall under the next tier (lothras_chapel.py): the ring here is too shallow for a nave
            # with pews either side of a 2-wide aisle (first: 4 x 4 chapels round the garden, 2 x 2 inside)
            K.grove(w, garden - tk, fy, seed + 70, density=0.08, log=GROVE_LOG, leaves=GROVE_LEAVES)
            a['garden'] = K.front_point(w, lambda x, y, z, fy=fy, g=garden: y == fy + 3 and (x, z) in g)
            a['garden_cells'] = garden
            a['garden_trees'] = sum(1 for x, z in garden if (b := w.get(x, fy, z)) is not None and b.name == GROVE_LOG)
        elif kind == 'turrets':
            nt = 8 if r >= 16 else 6
            for k in range(nt):
                th = k * 2 * math.pi / nt
                d = r - TURRET_IN
                tx, tz = int(round(cx + d * math.cos(th))), int(round(cz + d * math.sin(th)))
                if K.disc(tx, tz, 1) & (a['stair_cells'] | corridors):     # gives way to a stair
                    continue
                K.tower(w, tx, tz, fy, 10, 1, TRIM, ROOF_CAP, roof_h=5, tip=GOLD)
                building(a, 'turret', fy, rnd=(tx, tz, 1))
            a['turrets'] = K.front_point(w, lambda x, y, z, fy=fy: y == fy + 6 and math.hypot(x - cx, z - cz) <= r)
        if kind == 'keep':
            kr, kh, kc = keep
            K.cylinder(w, cx, cz, fy, fy + kh - 1, kr, WALL, band=TRIM, band_every=6, window=GLASS,
                       window_every=5)
            for x, z in K.disc(cx, cz, kr):
                w.put(x, fy + kh - 1, z, TRIM)
            for x, z in K.perimeter(K.disc(cx, cz, kr + 1)):
                w.put(x, fy + kh - 1, z, TRIM)
                if (x + z) % 2 == 0:
                    w.put(x, fy + kh, z, TRIM)
            K.cone(w, cx, cz, fy + kh, kc, kr, ROOF_CAP, tip=GOLD)
            building(a, 'keep', fy, rnd=(cx, cz, kr))
            a['spire'] = (cx + 0.5, fy + kh + kc + 1.5, cz + 0.5)
            nk = 6 if r >= 11 else (4 if r >= 8 else 2)
            turret_cells = set()
            for k in range(nk):
                th = k * 2 * math.pi / nk + math.pi / 4
                d = r - KEEP_TURRET_IN
                th_hk = 9 if r >= 9 else 6
                for nudge in KEEP_TURRET_NUDGE:          # round the rim a little, clear of the turret ring's roofs
                    t2 = th + math.radians(nudge)
                    tx, tz = int(round(cx + d * math.cos(t2))), int(round(cz + d * math.sin(t2)))
                    if not any((b := w.get(x, y, z)) is not None and b.name != PARAPET
                               for x, z in K.disc(tx, tz, 1) for y in range(fy, fy + th_hk)) and \
                            not any(w.get(x, y, z) is not None for x, z in K.disc(tx, tz, 2)
                                    for y in range(fy + th_hk, fy + th_hk + 6)):
                        break
                else:
                    continue
                if K.disc(tx, tz, 2) & (a['stair_cells'] | corridors):     # gives way to a stair or a bridge
                    continue
                K.tower(w, tx, tz, fy, th_hk, 1, TRIM, ROOF_CAP, roof_h=4, tip=GOLD)
                on_rim(w, K.disc(tx, tz, 1), {(tx, tz)}, K.disc(cx, cz, r), fy)
                building(a, 'keep turret', fy, rnd=(tx, tz, 1))
                turret_cells |= K.disc(tx, tz, 1)
            a['keep'] = K.front_point(w, lambda x, y, z, fy=fy: y == fy + kh // 2
                                      and math.hypot(x - cx, z - cz) <= kr + 0.6)
            if r >= 10:                      # a single-tier needle: tiny houses round its keep
                for j in range(min(SMALL_HOUSES, nk)):     # midway between the keep turrets
                    th = 2 * math.pi * (j + 0.5) / nk + math.pi / 4
                    hx = int(round(cx + (r - KEEP_HOUSE_IN) * math.cos(th))) - 1
                    hz = int(round(cz + (r - KEEP_HOUSE_IN) * math.sin(th))) - 1
                    if K.rect(hx, hz, hx + 2, hz + 2) & blocked or K.rect(hx - 1, hz - 1, hx + 3, hz + 3) & turret_cells:
                        continue                     # keeps a cell clear of the turrets: the terrace stays one walk
                    small_house(w, hx, hz, fy, (seed, i, j, 1))
                    on_rim(w, K.rect(hx, hz, hx + 2, hz + 2), {(hx + 1, hz + 1)}, K.disc(cx, cz, r), fy)
                    building(a, 'small house', fy, box=(hx, hz, hx + 2, hz + 2), h=4)
        a[f'tier{i}'] = K.front_point(w, lambda x, y, z, fy=fy, r=r: y == fy and math.hypot(x - cx, z - cz) <= r + 0.6)
    a['blocked'] = blocked                              # the flights, gateways and bridge corridors: kept paved by greens()
    return a


def flights(w, cx, cz, tiers, side, blocked, a):
    """Walkable stairs between every pair of tiers (K.tier_flight): a flight of STEP stairs along the
    front of each terrace wall on `side`, onto a landing of PAVE that meets the upper floor, whose
    parapet opens there; a TRIM pier under each outer corner of the landing. Their cells go into
    `blocked` (with a margin) so nothing is built on them; their anchors into a['flights']."""
    a['flights'] = []
    a.setdefault('stair_cells', set())                  # the stairs' own cells and 1 round them: turrets give way
    for (fy, r, _), (nfy, nr, _) in zip(tiers, tiers[1:]):
        f = K.tier_flight(r, nr, nfy - fy, widths=FLIGHT_W)
        assert f, f'no room for a stair from the tier y {fy} (radius {r}) to y {nfy} (radius {nr})'
        up = K.side_dir(side, '+x')
        cells = set()
        for dx, k, dz in f['stairs']:
            x, z = K.to_world(cx, cz, side, dx, dz)
            w.put(x, fy + k, z, STEP, facing=up)
            for y in range(fy + k + 1, fy + k + 4):       # headroom over every step
                w.remove(x, y, z)
            cells.add((x, z))
        for dx, dz in f['landing']:
            x, z = K.to_world(cx, cz, side, dx, dz)
            w.put(x, nfy - 1, z, PAVE)
            cells.add((x, z))
        joins = set()
        for dx, dz in f['rim'] + f['landing']:
            x, z = K.to_world(cx, cz, side, dx, dz)
            joins |= {(x + i, z + j) for i in (-1, 0, 1) for j in (-1, 0, 1)}
            if (dx, dz) in f['rim']:
                cells.add((x, z))
        for x, z in joins:                                 # open the parapet where the landing meets the floor
            b = w.get(x, nfy, z)
            if b is not None and b.name == PARAPET:
                w.remove(x, nfy, z)
        far = min(z for _, z in f['landing'])
        edge = [c for c in f['landing'] if c[1] == far]
        for dx, dz in (min(edge), max(edge)):             # piers under the landing's outer corners
            x, z = K.to_world(cx, cz, side, dx, dz)
            for y in range(fy, nfy - 1):
                w.put(x, y, z, TRIM if (y - fy) % 4 else CORBEL_BAND)
        for dx, dz in f['approach']:
            cells.add(K.to_world(cx, cz, side, dx, dz))
        for x, z in cells:
            blocked |= K.rect(x - FLIGHT_CLEAR, z - FLIGHT_CLEAR, x + FLIGHT_CLEAR, z + FLIGHT_CLEAR)
            a['stair_cells'] |= K.rect(x - 1, z - 1, x + 1, z + 1)
        xs = [dx for dx, _ in f['approach']] + [dx for dx, _ in f['landing']]
        outer = min(dz for _, _, dz in f['stairs'])
        for dx in range(min(xs), max(xs) + 1):              # a plaza from the flight out to the parapet
            for dz in range(-r, outer):
                blocked.add(K.to_world(cx, cz, side, dx, dz))
        mid = f['stairs'][len(f['stairs']) // 2]
        mx, mz = K.to_world(cx, cz, side, mid[0], mid[2])
        a['flights'].append((fy, nfy, f['width'], (mx + 0.5, fy + mid[1] + 1, mz + 0.5)))


def gateway(w, cx, cz, tiers, blocked):
    """A gateway out of the hall under the second tier, where the needle's stair house stands: the
    terrace wall opened GATE_W wide and GATE_H high on the stairwell door's side (-z), a band of
    CORBEL_BAND over it, and a clear way out kept free of houses."""
    if len(tiers) < 2:
        return
    fy, nr = tiers[0][0], tiers[1][1]
    half = GATE_W // 2
    wall = K.perimeter(K.disc(cx, cz, nr))
    for x in range(cx - half, cx + half + 1):
        for z in range(cz - nr - 1, cz):
            if (x, z) not in wall:
                continue
            for y in range(fy, fy + GATE_H):
                w.remove(x, y, z)
            w.put(x, fy + GATE_H, z, CORBEL_BAND)
    blocked |= K.rect(cx - half - 1, cz - nr - GATE_CLEAR, cx + half + 1, cz)


def cardinal(dx, dz):
    """The cardinal side ('+x', '-x', '+z', '-z') nearest a direction."""
    if abs(dx) >= abs(dz):
        return '+x' if dx > 0 else '-x'
    return '+z' if dz > 0 else '-z'


def stairwell(w, t, n):
    """A stairwell in needle n (needle_city's anchors): ladder on a central column, a spiral ramp of
    slabs round it (half a block up at a time, so it is walked without jumping), a 2-wide corridor and
    double door at the foot, a landing and a double door in a small stair house on the lowest crown
    floor, window slits along the spiral. Returns its anchors; adds the cells that must stay empty to
    n['air']."""
    cx, cz, solid, fy = n['cx'], n['cz'], n['solid'], n['fy']
    air = set()
    s = {}

    def d(x, z):
        return math.hypot(x - cx, z - cz)

    def rock(x, y, z):
        return (x, y, z) in solid or (0 <= x < t.y.shape[1] and 0 <= z < t.y.shape[0] and y < K.ground(t, x, z))
    # the foot door: down the -z side to where the hillside is near the needle's foot
    th_d = math.radians(DOOR_ANGLE)
    ux, uz = round(math.cos(th_d)), round(math.sin(th_d))
    px, pz = -uz, ux                                 # across the corridor: its second lane
    for k in range(5, 60):
        g = K.ground(t, cx + ux * k, cz + uz * k)
        if g <= n['from_y'] + FOOT_ABOVE:
            dd, door_y = k, g
            break
    s['door_y'], s['door'] = door_y, (cx + ux * dd, door_y, cz + uz * dd)
    top = fy - 1                                     # the crown floor's blocks
    rise = fy - door_y                               # from the well floor (top door_y) to the crown floor (top fy)
    th_end = LANDING_END                             # the spiral starts at the corridor (DOOR_ANGLE) and ends here:
    frac = ((th_end - DOOR_ANGLE) % 360) / 360       # whole turns plus this, each rising at most RISE_PER_TURN
    turns = math.ceil(rise / RISE_PER_TURN - frac) + frac
    per_turn = rise / turns
    th_s = th_end - 360 * turns
    ring = [(x, z) for x in range(cx - 5, cx + 6) for z in range(cz - 5, cz + 6)]
    ladder = (cx - 1, cz)

    def ang(x, z):
        return math.degrees(math.atan2(z - cz, x - cx)) % 360

    def surface(th):                                 # the ramp's floor top at unwrapped angle th, in half blocks
        return math.floor(2 * (door_y + (th - th_s) / 360 * per_turn) + 0.5) / 2
    for x, z in ring:                                # clear the well: the needle's rock shell crosses it where the
        if d(x, z) <= WELL_R:                        # needle meets the hillside
            for y in range(door_y, top):
                w.remove(x, y, z)
    # lining, floor, core column, ladder
    for x, z in ring:
        r = d(x, z)
        if WELL_R < r <= WELL_R + 1:
            for y in range(door_y - 1, top):
                w.put(x, y, z, TRIM if (y - door_y) % 8 else CORBEL_BAND)
        if r <= WELL_R:
            w.put(x, door_y - 1, z, TRIM)
            for y in range(door_y, top + 4):
                air.add((x, y, z))
    for y in range(door_y - 1, top + 4):
        w.put(cx, y, cz, TRIM)
    for y in range(door_y, top + 1):
        w.put(cx - 1, y, cz, 'ladder', wall='+x')
    s['ladder'] = (cx - 0.5, (door_y + top) / 2, cz + 0.5)
    lining = [(x, z) for x, z in ring if WELL_R < d(x, z) <= WELL_R + 1]
    enclosed = {(x, y, z) for x, z in ring if d(x, z) <= WELL_R for y in range(door_y, fy + 3)}
    # the spiral ramp: every turn of it over each cell of the 2-wide band, a bottom slab under a half,
    # a top slab under a whole block (an even ribbon half a block thick)
    band = [(x, z) for x, z in ring if SPIRAL_IN <= d(x, z) <= WELL_R and (x, z) != ladder]
    last = {}
    for x, z in band:
        phi = ang(x, z)
        th = th_end - ((th_end - phi) % 360)         # this cell's angle on the spiral's last turn
        last[(x, z)] = surface(th)
        while th >= th_s - 360:
            f = surface(th)
            if door_y < f < fy:
                if f % 1:
                    w.put(x, math.floor(f), z, RAMP, half='bottom')
                else:
                    w.put(x, int(f) - 1, z, RAMP, half='top')
            th -= 360
    # lamps set into the lining at head height over the ramp, 4 to a turn
    s['lamps'], lamp_cells = [], []
    for A in LAMP_ANGLES:
        lx, lz = min(lining, key=lambda c: math.hypot(c[0] - (cx + (WELL_R + 0.5) * math.cos(math.radians(A))),
                                                       c[1] - (cz + (WELL_R + 0.5) * math.sin(math.radians(A)))))
        lamp_cells.append((lx, lz))
        w.put(lx, door_y + 1, lz, LAMP)              # over the well's floor
        s['lamps'].append((lx, door_y + 1, lz))
        th = th_s + ((A - th_s) % 360)
        while th <= th_end:
            y = math.floor(surface(th)) + 1
            if door_y < y < top:
                w.put(lx, y, lz, LAMP)
                s['lamps'].append((lx, y, lz))
            th += 360
    mid = th_s + 360 * turns / 2
    s['spiral'] = (cx + 0.5 + 2.5 * math.cos(math.radians(mid)), surface(mid) + 0.5,
                   cz + 0.5 + 2.5 * math.sin(math.radians(mid)))
    # the top landing: the crown floor over the well, open over the spiral's last half turn below it
    for x, z in ring:
        if d(x, z) > WELL_R or (x, z) in ((cx, cz), ladder):
            continue
        f = last.get((x, z))
        if f is None or f >= fy or f <= fy - LANDING_OVER:   # the landing itself, or 2 blocks of headroom under it
            w.put(x, top, z, PAVE)
            air.discard((x, top, z))
        elif f == fy - 0.5:                          # the ramp's last half step, level with the floor blocks
            air.discard((x, top, z))
        else:
            w.remove(x, top, z)
    w.put(cx - 1, top, cz, 'ladder', wall='+x')
    # the stair house over the well on the crown floor, its double door facing -z
    for x, z in ring:
        r = d(x, z)
        if WELL_R < r <= WELL_R + 1:
            for y in range(fy, fy + 3):
                w.put(x, y, z, WALL if y < fy + 2 else TRIM)
        if r <= WELL_R + 1:
            w.put(x, fy + 3, z, TRIM)
        if r <= WELL_R:
            for y in range(fy, fy + 3):
                if (x, y, z) in w.blocks and (x, z) != (cx, cz) and (x, z) != ladder:
                    w.remove(x, y, z)
    for lx, lz in lamp_cells:                        # and in the stair house's wall at head height
        w.put(lx, fy + 1, lz, LAMP)
        s['lamps'].append((lx, fy + 1, lz))
    face = cardinal(ux, uz)
    cdx, cdz = cx + ux * 4, cz + uz * 4
    for j, hinge in enumerate(('left', 'right')[:DOOR_W]):
        w.door(cdx + px * j, fy, cdz + pz * j, DOOR, facing=face, hinge=hinge)
    w.put(cx + 1, fy + 2, cz, LIGHT, hanging=True)
    s['crown_door'] = (cdx + 0.5, fy + 1, cdz + 0.5)
    n['buildings'].append(dict(kind='stair house', fy=fy, box=None, round=(cx, cz, 4), door=(cdx, fy, cdz),
                               outside=(cdx + ux, fy, cdz + uz), inside=(cdx - ux, fy, cdz - uz), facing=face))
    # the foot corridor, DOOR_W wide, and its double door
    lanes = [(px * j, pz * j) for j in range(DOOR_W)]
    sides = [(-px, -pz), (px * DOOR_W, pz * DOOR_W)]
    for k in range(4, dd + 1):
        bx, bz = cx + ux * k, cz + uz * k
        for ox, oz in lanes:                         # 3 high inside, 2 at the door under a lintel
            x, z = bx + ox, bz + oz
            w.put(x, door_y - 1, z, TRIM)
            for y in range(door_y, door_y + FOOT_H):
                w.remove(x, y, z)
                air.add((x, y, z))
            enclosed |= {(x, y, z) for y in range(door_y, door_y + FOOT_H)}
            if k == dd:
                w.put(x, door_y + 2, z, CORBEL_BAND)
                air.discard((x, door_y + 2, z))
            elif rock(x, door_y + FOOT_H, z):
                lamp = (ox, oz) == lanes[0] and (dd - k) % CORRIDOR_LAMP_EVERY == 2
                w.put(x, door_y + FOOT_H, z, LAMP if lamp else TRIM)
                if lamp:
                    s['lamps'].append((x, door_y + FOOT_H, z))
        for ox, oz in sides:
            x, z = bx + ox, bz + oz
            if d(x, z) <= WELL_R:
                continue
            for y in range(door_y, door_y + FOOT_H):
                if rock(x, y, z) or k == dd:
                    w.put(x, y, z, TRIM)
    for j, hinge in enumerate(('left', 'right')[:DOOR_W]):
        x, z = cx + ux * dd + px * j, cz + uz * dd + pz * j
        w.door(x, door_y, z, DOOR, facing=face, hinge=hinge)
        air -= {(x, door_y, z), (x, door_y + 1, z)}
    # window slits beside the spiral where the needle stands free of the mountain
    s['slits'] = []
    for k in range(rise):
        y1 = door_y + k + 2
        if k % SLIT_EVERY or not (n['top_y'] + 3 <= y1 <= n['waist_y'] + 3):
            continue
        th = math.radians(th_s + 360 * k / per_turn)
        cells = []
        r = WELL_R + 0.6
        while True:
            x, z = int(round(cx + r * math.cos(th))), int(round(cz + r * math.sin(th)))
            if (x, y1, z) not in solid and r > WELL_R + 2:
                break
            if (x, z) not in cells:
                cells.append((x, z))
            r += 0.5
            if r > 20:
                break
        if not cells or K.ground(t, *cells[-1]) > y1 - 1:
            continue
        for x, z in cells:
            for y in (y1, y1 + 1):
                w.remove(x, y, z)
                air.add((x, y, z))
        for x, z in cells:
            for nx, nz in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
                if (nx, nz) not in cells and d(nx, nz) > WELL_R:     # frame the slit in the rock, not in the well
                    for y in (y1, y1 + 1):
                        if (nx, y, nz) in solid and (nx, y, nz) not in w.blocks:
                            w.put(nx, y, nz, TRIM)
            for y in (y1 - 1, y1 + 2):
                if (x, y, z) in solid and (x, y, z) not in w.blocks and d(x, z) > WELL_R:
                    w.put(x, y, z, TRIM)
        ox, oz = cells[-1]
        if (ox, y1 + 2, oz) in w.blocks:
            w.put(ox, y1 + 2, oz, CORBEL_BAND)
        s['slits'].append((ox + 0.5, y1 + 1, oz + 0.5))
    s.update(top=fy, rise=rise, turns=turns, per_turn=per_turn, foot_d=dd)
    n.setdefault('enclosed', set()).update(enclosed)
    n.setdefault('air', set()).update(air)
    return s


def hall_lamps(w, n, lamps=True):
    """Lamps set into the floor of the hall round needle n's stair house (under its second tier, inside that
    tier's terrace wall), HALL_LAMP_EVERY apart; adds the hall to n['enclosed']. lamps=False: a hall the
    interiors light themselves (the west crown's, the armory)."""
    cx, cz, fy = n['cx'], n['cz'], n['fy']
    nfy, nr, _ = n['tiers'][1]
    hall = K.disc(cx, cz, nr - 1)
    n['enclosed'] |= {(x, y, z) for x, z in hall for y in range(fy, fy + 2)}
    n['hall_lamps'] = []
    for x, z in sorted(hall) if lamps else ():
        if (x - cx) % HALL_LAMP_EVERY or (z - cz) % HALL_LAMP_EVERY or math.hypot(x - cx, z - cz) <= WELL_R + 2:
            continue
        b = w.get(x, fy - 1, z)
        if b is not None and b.name in (PAVE, PAVE_ALT, PAVE_EDGE) and w.get(x, fy, z) is None:
            w.put(x, fy - 1, z, LAMP)
            n['hall_lamps'].append((x, fy - 1, z))


DIRS4 = {'-z': (0, -1), '+z': (0, 1), '-x': (-1, 0), '+x': (1, 0)}


def door_candidates(b, cx, cz):
    """Door places for a recorded building, best first: (door cell, the cell inside it, the side it faces).
    Walls facing away from the needle's axis (toward the walk inside the parapet) first, middles first."""
    out = []
    if b['box']:
        x0, z0, x1, z1 = b['box']
        mx, mz = (x0 + x1) / 2, (z0 + z1) / 2
        for side, (ux, uz) in DIRS4.items():
            if ux:
                xs = x1 if ux > 0 else x0
                cells = [(xs, z) for z in range(z0 + 1, z1)]
            else:
                zs = z1 if uz > 0 else z0
                cells = [(x, zs) for x in range(x0 + 1, x1)]
            for c in cells:
                out.append((c, (c[0] - ux, c[1] - uz), side, (ux, uz), abs(c[0] - mx) + abs(c[1] - mz)))
    else:
        tx, tz, r = b['round']
        mx, mz = tx, tz
        for side, (ux, uz) in DIRS4.items():
            out.append(((tx + ux * r, tz + uz * r), (tx + ux * (r - 1), tz + uz * (r - 1)), side, (ux, uz), 0))
    L_ = math.hypot(mx - cx, mz - cz) or 1
    ox, oz = (mx - cx) / L_, (mz - cz) / L_
    prefer = b.get('prefer') or ()
    out.sort(key=lambda c: (prefer.index(c[2]) if c[2] in prefer else len(prefer),
                            -round(c[3][0] * ox + c[3][1] * oz, 3), c[4]))
    return [(c[0], c[1], c[2]) for c in out]


def doors(w, needles):
    """A door in every recorded building of every needle, where the walk network reaches it: the door
    cell is wall at its floor and the one above, the cell inside is a stand on the floor (2 blocks of
    headroom) and the cell outside is a stand the player reaches from the central stairwell's top
    (blockrender.walk, a player's width). Records door, outside, inside and facing in each building;
    door None where no place works (a building with no room inside, or walled in)."""
    from blockrender.walk import Walker
    wk = Walker(w, box=((0, K.CITY_LOW_Y - 4, 0), (230, K.WORLD_TOP_Y, 230)))
    c = needles[0]
    hub = wk.nearest((c['cx'], c['fy'], c['cz'] - 6), 6)
    reach = wk.reach(hub)
    for n in needles:
        for b in n['buildings']:
            if 'door' in b:
                continue
            b['door'] = None
            fy = b['fy']
            for (dx, dz), (ix, iz), side in door_candidates(b, n['cx'], n['cz']):
                ux, uz = DIRS4[side]
                if w.get(dx, fy, dz) is None or w.get(dx, fy + 1, dz) is None or w.get(dx, fy - 1, dz) is None:
                    continue
                if (dx, dz) == (ix, iz) or not wk.can_stand((ix, fy, iz)):
                    continue
                o = (dx + ux, fy, dz + uz)
                if not any(p in reach for p in wk.positions(o)):
                    continue
                w.door(dx, fy, dz, DOOR, facing=side)
                b.update(door=(dx, fy, dz), outside=o, inside=(ix, fy, iz), facing=side)
                hy = fy + (b.get('h') or 0)
                if b.get('hood') and w.get(o[0], hy, o[2]) is None:   # a gable end or dormer gives no eave over the
                    w.put(o[0], hy, o[2], b['hood'], half='top')      # door: a slab hood there, for its lantern
                break


def greens(w, needles):
    """The lawns (GREENS), in the cherry garden's look: grass laid over the open paving of a few chosen floors and a
    sparse grove of cherry trees on it, the paving kept as paths (see the GREENS notes). Runs after doors(), so the
    paving round every building and door is known. Records each lawn in its needle's anchors as n['greens']: name, fy,
    cells, trees, and label points for the front-left (front) and back-right (back) views."""
    by_name = {n['name']: n for n in needles}
    tree_blocks = (GROVE_LOG, GROVE_LEAVES)
    for k, g in enumerate(GREENS):
        n = by_name[g['needle']]
        cx, cz, tiers = n['cx'], n['cz'], n['tiers']
        fy, r, _ = tiers[g['tier']]
        nr = tiers[g['tier'] + 1][1] if g['tier'] + 1 < len(tiers) else -1
        keep = set(n['blocked'])                         # paving kept: flights, gateways, bridge corridors
        for m in needles:                                # round every building on this floor, any needle's
            for b in m['buildings']:
                if b['fy'] != fy:
                    continue
                cells = K.rect(*b['box']) if b['box'] else K.disc(*b['round'])
                gp = GREEN_BUILDING_GAP
                for x, z in cells:
                    keep |= K.rect(x - gp, z - gp, x + gp, z + gp)
            if m is not n:                               # where another needle's floor meets this one (a district)
                for mfy, mr, _ in m['tiers']:
                    if mfy == fy:
                        keep |= K.disc(m['cx'], m['cz'], mr + 1)
        for th in g['paths']:                            # radial paths across the lawn
            u, v = math.cos(math.radians(th)), math.sin(math.radians(th))
            for x, z in K.disc(cx, cz, r):
                along, across = (x - cx) * u + (z - cz) * v, abs(-(x - cx) * v + (z - cz) * u)
                if along > 0 and across <= GREEN_PATH_W / 2:
                    keep.add((x, z))
        top = K.WORLD_TOP_Y
        lawn = set()
        for (x, z), e in K.edge_distance(K.disc(cx, cz, r)).items():
            if e <= 1 + PROMENADE or (x, z) in keep or math.hypot(x - cx, z - cz) <= nr + GREEN_WALL_WALK + 0.5:
                continue
            if g['angle'] is not None:
                off = (math.degrees(math.atan2(z - cz, x - cx)) - g['angle'] + 180) % 360 - 180
                if abs(off) > g['span']:
                    continue
            b = w.get(x, fy - 1, z)
            if b is None or b.name not in (PAVE, PAVE_ALT):
                continue
            if any((o := w.get(x, y, z)) is not None and o.name not in tree_blocks for y in range(fy, top + 1)):
                continue                                 # open to the sky: no grass under a building, deck or floor
            lawn.add((x, z))
        lawn = set().union(*([()] + [p for p in K.components(lawn) if len(p) >= GREEN_MIN_PATCH]))
        for x, z in lawn:
            w.put(x, fy - 1, z, 'grass_block')
        # cherry trees: those already standing on it count, then more up to the garden's share
        trees = sorted(c for c in lawn if (b := w.get(c[0], fy, c[1])) is not None and b.name == GROVE_LOG)
        room = GREEN_TREE_ROOM
        want = max(GREEN_MIN_TREES, round(len(lawn) / GREEN_CELLS_PER_TREE))
        for x, z in sorted(lawn, key=lambda c: K.rnd(900 + k, *c)):
            if len(trees) >= want:
                break
            if not all((x + i, z + j) in lawn for i, j in K.N4) or w.get(x, fy, z) is not None \
                    or w.get(x, fy + 1, z) is not None:
                continue                                 # a log has grass round it, off the paths
            if any(abs(x - tx) <= GREEN_TREE_GAP and abs(z - tz) <= GREEN_TREE_GAP for tx, tz in trees):
                continue                                 # apart from the other trees, as in K.grove
            if any((o := w.get(x + i, y, z + j)) is not None and o.name != GROVE_LEAVES for i in range(-room, room + 1)
                   for j in range(-room, room + 1) for y in range(fy + 2, fy + 8)):
                continue                                 # its crown clear of buildings, decks and bridges
            K.tree(w, x, fy, z, GREEN_TREE_H[0] + int(K.rnd(900 + k, z, x) * (GREEN_TREE_H[1] - GREEN_TREE_H[0] + 1)),
                   GROVE_LOG, GROVE_LEAVES)
            trees.append((x, z))
        assert lawn, f'{g["name"]}: no open paving to lay it on'
        xs, zs = [x for x, _ in lawn], [z for _, z in lawn]
        mx, mz = sum(xs) / len(xs), sum(zs) / len(zs)     # label points: the grass nearest its middle, toward each view
        fx, fz = min(lawn, key=lambda c: math.hypot(c[0] - mx, c[1] - mz) + 0.3 * ((c[0] - mx) + (c[1] - mz)))
        bx, bz = min(lawn, key=lambda c: math.hypot(c[0] - mx, c[1] - mz) - 0.3 * ((c[0] - mx) + (c[1] - mz)))
        n.setdefault('greens', []).append(dict(name=g['name'], fy=fy, cells=lawn, trees=trees, side=g['side'],
                                               front=(fx + 0.5, fy, fz + 0.5), back=(bx + 0.5, fy, bz + 0.5)))


def build_city(M, t, street=True):
    """The city World, the central needle's anchors and the peak needles (towers). street=False leaves out the street
    life (streetkit.py), the city as it was before it."""
    w = World()
    sx, sy, sz = K.summit_point(t)
    assert sy == SUMMIT_Y
    peaks = {p['name']: p for p in P.peaks(M, t)}

    # plan the bridges first, so the houses keep clear of them
    plans = []
    corr_c = set()                                       # the bridge corridors on the central tiers
    blocked_c = set()
    blocked_p = {n: set() for n in peaks}
    for name, ti, ci, turn in BRIDGES:
        p, spec = peaks[name], PEAK_NEEDLES[name]
        fy, pr, _ = spec['tiers'][ti]
        cfy, cr, _ = TIERS[ci]
        assert fy == cfy, f'{name} tier {ti} (y {fy}) does not match central tier {ci} (y {cfy})'
        th = P.heading((sx, sz), (p['x'], p['z'])) + math.radians(turn)
        land = (int(round(sx + (cr - 1) * math.cos(th))), int(round(sz + (cr - 1) * math.sin(th))))
        start = K.rim_toward((p['x'], p['z']), pr, land, 1)
        plans.append((name, ti, ci, fy, start, land))
        c = corridor(start, land, CORRIDOR)
        corr_c |= c
        blocked_c |= c
        blocked_p[name] |= c

    for name, p in peaks.items():                        # no central houses under or in a peak crown
        blocked_c |= K.disc(p['x'], p['z'], PEAK_NEEDLES[name]['tiers'][0][1] + 2)
    blocked_c |= arcanum.plaza(sx, sz)                   # the Arcanum's portal and its plaza on the market tier
    for name, pi, ci in MERGES:
        p = peaks[name]
        d = math.dist((sx, sz), (p['x'], p['z']))
        assert d < PEAK_NEEDLES[name]['tiers'][pi][1] + TIERS[ci][1] - 1, f'{name} does not reach the ring'
        assert PEAK_NEEDLES[name]['tiers'][pi][0] == TIERS[ci][0]

    a = needle_city(w, t, sx, sz, NEEDLE_FROM_Y, (NEEDLE_BASE_R, NEEDLE_SUMMIT_R, NEEDLE_WAIST_R), SUMMIT_Y,
                    NEEDLE_WAIST_Y, TIERS, KEEP, NEEDLE_HANG, 700, blocked_c, stairs=STAIR_SIDE['central'])
    a['foot'] = K.front_point(w, lambda x, y, z: y == sy + 2)
    towers = {}
    for name, p in peaks.items():
        spec = PEAK_NEEDLES[name]
        ta = needle_city(w, t, p['x'], p['z'], p['top'] - FOOT_DEPTH, spec['r'], p['top'], spec['waist_y'],
                         spec['tiers'], spec['keep'], 40, 800 + p['x'], blocked_p[name], stairs=STAIR_SIDE[name])
        towers[name] = (p, spec, ta)
    a['ways'] |= corr_c | arcanum.plaza(sx, sz)         # street life keeps clear of the bridges and the Arcanum's plaza
    for name, (p, spec, ta) in towers.items():
        ta['ways'] |= blocked_p[name]

    # joined districts: open the parapets where a peak crown and a central tier share a floor
    for name, pi, ci in MERGES:
        p = peaks[name]
        fy, pr, _ = PEAK_NEEDLES[name]['tiers'][pi]
        cr = TIERS[ci][1]
        pd, cd = K.disc(p['x'], p['z'], pr), K.disc(sx, sz, cr)
        inside = K.disc(p['x'], p['z'], pr - 1) | K.disc(sx, sz, cr - 1)
        for x, z in (K.perimeter(pd) | K.perimeter(cd)) & inside:
            if (x, z) in pd and (x, z) in cd or (x, z) in K.disc(p['x'], p['z'], pr - 1) and (x, z) in cd \
                    or (x, z) in K.disc(sx, sz, cr - 1) and (x, z) in pd:
                b = w.get(x, fy, z)
                if b is not None and b.name == PARAPET:
                    w.remove(x, fy, z)
                w.put(x, fy - 1, z, PAVE)
        a.setdefault('merges', []).append((name, fy, K.front_point(
            w, lambda x, y, z, pd=pd, cd=cd, fy=fy: y == fy - 1 and (x, z) in pd and (x, z) in cd)))

    # the bridges: arched, walkable (half-block steps, a clear path between the rails), on pillars down to
    # the floor below, braced where they fly free
    a['bridges'] = []
    for name, ti, ci, fy, start, land in plans:
        for x, z in corridor(start, land, BRIDGE_W / 2 + 1):   # open the parapets where the bridge lands
            b = w.get(x, fy, z)
            if b is not None and b.name == PARAPET:
                w.remove(x, fy, z)
        mid, arch = K.bridge(w, start, land, fy, fy, BRIDGE_W, PAVE, PARAPET, arch=BRIDGE_ARCH, under=TRIM,
                             slab=DECK_SLAB)
        a['bridges'].append((name, fy, mid))
        L_ = math.dist(start, land)
        free = []
        for k in range(0, int(L_) + 1):
            s = k / L_
            x = int(round(start[0] + (land[0] - start[0]) * s))
            z = int(round(start[1] + (land[1] - start[1]) * s))
            deck = math.floor(K.bridge_surface(fy, fy, arch, s)) - 2
            floor = next((yy for yy in range(deck - 1, deck - PILLAR_REACH, -1) if w.get(x, yy, z)), None)
            if floor is None:
                free.append(s)
            elif k % PILLAR_EVERY == 0:
                for yy in range(floor + 1, deck):
                    w.put(x, yy, z, TRIM if (yy - floor) % 4 else CORBEL_BAND)
        if len(free) * L_ / max(1, int(L_)) >= BRACE_RUN:  # a brace from the peak needle to the free run
            p, spec, ta = towers[name]
            th = P.heading((p['x'], p['z']), land)
            s_b = free[len(free) // 2]
            bx, bz = start[0] + (land[0] - start[0]) * s_b, start[1] + (land[1] - start[1]) * s_b
            yb = K.bridge_surface(fy, fy, arch, s_b) - 3
            y0 = spec['waist_y'] - 4
            r_at = ta['rad'](y0, th) - 1
            P.brace(w, (p['x'] + 0.5 + r_at * math.cos(th), y0, p['z'] + 0.5 + r_at * math.sin(th)),
                    (bx + 0.5, yb, bz + 0.5), TRIM, CORBEL_BAND)

    # the needle stairs, last, so they open the floors they come up through
    w.carve = set()
    a['stairs'] = stairwell(w, t, a)
    w.carve |= a['air']
    for name, (p, spec, ta) in towers.items():
        ta['stairs'] = stairwell(w, t, ta)
        w.carve |= ta['air']
    needles = [a] + [ta for p, spec, ta in towers.values()]
    for n in needles:
        hall_lamps(w, n, lamps=n is not towers[ARMORY_NEEDLE][2] and n is not a)
    for name, n in [('central', a)] + [(name, ta) for name, (p, spec, ta) in towers.items()]:
        n['name'] = name
        for b in n['buildings']:
            b['needle'] = name
    armory.prepare(w, towers[ARMORY_NEEDLE][2])      # the lounge's door is found with the others
    chapel.prepare(w, a)                             # and the chapel's
    bazaar.prepare(w, a, CORBEL_BAND)                # the bazaar's four gateways, before the doors and lawns
    doors(w, needles)
    greens(w, needles)                               # the lawns, round the doors (USER: "more space like that")
    # the interiors (USER: "I want to add interiors to all the buildings"): the Arcanum in the hall under the
    # cherry garden, the armory in the west crown's hall, and every other building furnished and lit
    a['interiors'] = I.furnish_city(w, needles, extra=[
        lambda w_, ns, idx: arcanum.build(w_, a, idx),
        lambda w_, ns, idx: armory.build(w_, towers[ARMORY_NEEDLE][2], idx),
        lambda w_, ns, idx: chapel.build(w_, a, idx),
        lambda w_, ns, idx: bazaar.build(w_, a, idx)])
    # street life along the walks (USER: "The city walkways need more on them. Flowers, benches, street lamps, etc. it
    # needs to feel more loved in and busy"): lamps, benches, planters, stalls, fountains, kept off the walking lanes
    if street:
        a['street'] = streetkit.street_life(w, needles, PARAPET, (PAVE, PAVE_ALT, PAVE_EDGE), PROMENADE,
                                           (TERRACE, TERRACE_BAND))
    return w, a, towers


def city(M, t):
    """The city World and its lowest floor (for the comparison sheet)."""
    return build_city(M, t)[0], TIERS[0][0]


def back_point(world, pred):
    """A label anchor the back-right camera can see: the +x face of the block nearest that viewer."""
    x, y, z = max((p for p in world.blocks if pred(*p)), key=lambda p: (p[0] + p[2], p[1]))
    return (x + 1, y + 0.5, z + 0.5)


def fill_cut(world, t, n, cells):
    """Fill the given cut-face cells that are inside needle n's rock (or under the ground) and not
    meant to be air: the renders place only visible blocks, so a cut face would show hollow."""
    for x, y, z in cells:
        if (x, y, z) in world.blocks or (x, y, z) in n['air']:
            continue
        inside = (x, y, z) in n['solid']
        under = 0 <= x < t.y.shape[1] and 0 <= z < t.y.shape[0] and y < K.ground(t, x, z) - 1
        if inside or under:
            world.put(x, y, z, CUT_FACE)


CLOSE_CUT = 200          # the close-up's cut: the central city and the peak needles' crowns
VIEWS = ('iso', 'front', 'close', 'back', 'greens', 'section', 'cutaway')   # one image each (main)


def main(views=None):
    """Render the given views (VIEWS; default: the command-line arguments, or every view). The manifest runs the
    views as a few scenes side by side, each loading the city that citycache.py built once."""
    import citycache
    views = tuple(views if views is not None else sys.argv[1:] or VIEWS)
    unknown = [v for v in views if v not in VIEWS]
    if unknown:
        sys.exit(f'lothras.py: unknown view(s) {", ".join(unknown)}; choose from {", ".join(VIEWS)}')
    t, city_w, a, towers = citycache.load_city()
    sx, sy, sz = K.summit_point(t)
    top = max(y for _, y, _ in city_w.blocks)
    fys = [fy for fy, _, _ in TIERS]
    side = {'West shoulder': 'right', 'East subpeak': 'left', 'South shoulder': 'right'}

    def tower_text(name):
        p, spec, ta = towers[name]
        tops = max(y for x, y, z in city_w.blocks if math.hypot(x - p['x'], z - p['z']) < 6 and y > 200)
        tiers = ' and '.join(str(fy) for fy, _, _ in spec['tiers'])
        return f'{name} needle: peak y {p["top"]}, tier{"s" if len(spec["tiers"]) > 1 else ""} y {tiers}, ' \
               f'top y {tops}', tops
    tops = {n: tower_text(n)[1] for n in towers}
    iso_labels = [
        L(f'Keep and warped spire, top y {top}', a['spire'], side='left'),
        L(f'Keep terrace y {fys[4]}, turret ring y {fys[3]}', a['turrets'], side='left'),
        L(f'Cherry garden, the chapel door off it, y {fys[2]}', a['garden'], side='left'),
        L(f'Market tier: shops, turrets, Arcanum portal, y {fys[1]}', a['market'], side='left'),
        L(f'Lowest ring of dwellings, y {fys[0]}, {TIERS[0][1] * 2 + 1} across', a['houses']),
        L('Corbelled blackstone brick cone', a['corbel']),
        L(f'Needle of banded rock, {NEEDLE_WAIST_R * 2 + 1} across at its waist', a['needle']),
    ]
    for name, (p, spec, ta) in towers.items():
        iso_labels.append(L(tower_text(name)[0], ta['spire'], side=side[name]))
    lawns = [g for n in [a] + [ta for p, spec, ta in towers.values()] for g in n.get('greens', [])]
    seen_lawns = [g for g in lawns if g['name'] in GREENS_SEEN]
    for g in seen_lawns:                             # the lawns the front-left views show (the south crown's: the back view)
        iso_labels.append(L(f'{g["name"]}: grass and cherry trees, y {g["fy"]}', g['front'], side=g['side']))
    west_bridge = next(m for n, fy, m in a['bridges'] if n == 'West shoulder' and fy == 255)
    iso_labels.append(L('Arched bridges at the tier levels, on arcades over the terraces', west_bridge,
                        side='right'))
    front_labels = [L(f'Keep spire, top y {top}', a['spire'], side='left')]
    for i, (fy, r, _) in enumerate(TIERS[:4]):
        front_labels.append(L(f'Tier {i + 1}, y {fy}' + (' (lowest city floor)' if i == 0 else ''),
                              (sx + (r if i % 2 else -r) + 0.5, fy, 0), side='left' if i % 2 else 'right'))
    for name in ('West shoulder', 'East subpeak'):
        p, spec, ta = towers[name]
        front_labels.append(L(f'{name} needle, top y {tops[name]}', (p['x'] + 0.5, tops[name], 0), side=side[name]))
        front_labels.append(L(f'{name}, peak y {p["top"]}', (p['x'] + 0.5, p['top'] + 1, 0), side=side[name]))
    front_labels += [L(f'Needle waist, y {NEEDLE_WAIST_Y}', (sx + NEEDLE_WAIST_R + 0.5, NEEDLE_WAIST_Y, 0),
                       side='left'),
                     L(f'Cloud layer, y {K.CLOUD_Y}', (4.5, K.CLOUD_Y, 0), side='right'),
                     L(f'Summit, y {sy}', (sx + 0.5, sy + 1, 0), side='left'),
                     L('Foot of the mountain, y 40', (2, 41, 0), side='right')]
    close_labels = [
        L(f'Keep, warped spire, top y {top}', a['spire'], side='left'),
        L('Ring of turrets', a['turrets'], side='left'),
        L('Cherry garden; the chapel opens off it', a['garden'], side='left'),
        L('Market tier: shops and turrets', a['market'], side='left'),
        L('Cyan glass arcades in quartz brick terrace walls', a['tier1'], side='left'),
        L('Lowest ring: dwellings in varied stone, mostly hip roofs', a['houses']),
    ]
    for name, (p, spec, ta) in towers.items():
        close_labels.append(L(f'{name} needle crown', ta['spire'], side=side[name]))
    close_labels.append(L('Bridge arcade over the lower terraces', west_bridge, side='right'))
    for g in seen_lawns:
        close_labels.append(L(f'{g["name"]}, like the cherry garden', g['front'], side=g['side']))
    seen = [b for b in a['buildings'] if b['kind'] == 'house' and b['door'] and b['facing'] in ('-x', '-z')]
    if seen:                                         # the door nearest the front-left camera
        b = min(seen, key=lambda b: b['door'][0] + b['door'][2])
        dx, dy, dz = b['door']
        close_labels.append(L('A warped door on every building', (dx, dy + 1, dz + 0.5) if b['facing'] == '-x'
                              else (dx + 0.5, dy + 1, dz), side='left'))
    full = K.render_city(SLUG, NAME, t, city_w, iso_labels, front_labels, close_labels,
                            {'y': (CLOSE_CUT, None)}, [(fy, '') for fy in fys],
                            f'Five tiers from y {fys[0]} to {fys[4]} on a needle from the summit, '
                            'and a crowned needle on each lesser peak, two joined to the city as districts.',
                            close_note=f'Cut at y {CLOSE_CUT}: the needles go on down to the summit and the peaks.',
                            views=views)
    if 'back' in views:
        back_view(t, full, city_w, a, towers, top, tops, lawns)
    if 'greens' in views:
        greens_plan(full, a, lawns)
    needle_views(t, full, city_w, a, towers, views)


def back_view(t, full, city_w, a, towers, top, tops, lawns):
    """The city from the back-right, with the clouds: the south shoulder needle and its bridge."""
    import time
    from blockrender import render, iso
    sx, sy, sz = K.summit_point(t)
    fys = [fy for fy, _, _ in TIERS]
    t0 = time.time()
    sky = K.copy(full)
    K.clouds(sky, K.CLOUD_Y, 3, K.CLOUD_PUFFS, t.y.shape[0], K.cloud_keep(t))
    back_labels = [L(f'Keep spire, top y {top}', back_point(city_w, lambda x, y, z: y == top), side='left')]
    for name, (p, spec, ta) in towers.items():
        fy = spec['tiers'][-1][0]
        back_labels.append(L(f'{name} needle, top y {tops[name]}',
                             back_point(city_w, lambda x, y, z, p=p, fy=fy: y == fy + 3
                                        and math.hypot(x - p['x'], z - p['z']) < 5.5),
                             side='right' if name == 'East subpeak' else 'left'))
    back_labels.append(L(f'Lowest ring, y {fys[0]}', back_point(city_w, lambda x, y, z: y == fys[0] - 1
                                                                  and math.hypot(x - sx, z - sz) < TIERS[0][1] + 1)))
    for g in lawns:
        if g['name'] not in GREENS_SEEN:             # hidden behind the city from the front-left
            back_labels.append(L(f'{g["name"]}: grass and cherry trees, y {g["fy"]}', g['back'], side='right'))
    render(sky, iso('back-right'), f'out/{SLUG}_iso_back.png',
           title=f'{NAME}, from the back-right',
           note='The south shoulder needle and its bridge, hidden behind the city from the front.',
           labels=back_labels, min_long_side=2800, refine=True)
    print(f'back view in {time.time() - t0:.1f} s')


GREENS_PLAN_FROM = TIERS[0][0] - 3   # the green spaces plan shows the city from just under its lowest floor up


def greens_plan(full, a, lawns):
    """The green spaces from above: the cherry garden and the lawns (GREENS), each labelled with its size."""
    from blockrender import render, ortho
    sx, sz = a['cx'], a['cz']
    fy, r, _ = TIERS[2]
    gx, gz = min((c for c in a['garden_cells']), key=lambda c: (c[1], -c[0]))     # the garden's front edge
    labels = [L(f'Cherry garden, y {fy}, the model: {len(a["garden_cells"])} grass, {a["garden_trees"]} trees',
                (gx + 0.5, fy, gz + 0.5), side='left')]
    for g in lawns:
        xs, zs = [x for x, _ in g['cells']], [z for _, z in g['cells']]
        cx, cz = (min(xs) + max(xs)) // 2, (min(zs) + max(zs)) // 2
        px, pz = min(g['cells'], key=lambda c: math.hypot(c[0] - cx, c[1] - cz))
        labels.append(L(f'{g["name"]}, y {g["fy"]}: {len(g["cells"])} grass, {len(g["trees"])} trees',
                        (px + 0.5, g['fy'], pz + 0.5), side='left' if px > sx else 'right'))   # +x is drawn left
    render(full, ortho('top'), f'out/{SLUG}_greens_plan.png', clip={'y': (GREENS_PLAN_FROM, None)},
           title=f'{NAME}, green spaces from above',
           note='The cherry garden and the four lawns made in its look: grass, cherry trees, and the light paving '
                'kept as walks through and round them. Counts in blocks of grass and cherry trees. Front at the bottom.',
           labels=labels, min_long_side=3600)


CUT_BELOW = 4            # the cutaway starts this far below the lowest foot door
CUT_FACE = 'deepslate'   # cut rock is drawn dark, so the lit stairwells stand out
SECTION_PAD = 6          # the section frames the central stairwell this far beyond its foot and head


def needle_views(t, full, city_w, a, towers, views=('section', 'cutaway')):
    """The section through the central needle's stairwell and a cutaway of all four stairwells (those in views)."""
    sx, sy, sz = K.summit_point(t)
    st = a['stairs']
    if 'section' in views:
        needle_section(t, full, a, sx, sy, sz, st)
    if 'cutaway' in views:
        needle_cutaway(t, full, a, towers, sx, sz, st)


def needle_section(t, full, a, sx, sy, sz, st):
    """The section: a 2-block slice through the central needle's stairwell."""
    from blockrender import render, ortho
    # ---- section: a 2-block slice through the axis (the ladder's and the core's columns), from -x
    sec = K.copy(full)
    R = max(int(math.hypot(x - sx, z - sz)) for x, y, z in a['solid'] if y == a['fy'] - 1) + 2
    y0, y1 = st['door_y'] - SECTION_PAD, a['fy'] + SECTION_PAD + 4
    fill_cut(sec, t, a, [(x, y, z) for x in (sx - 1, sx) for y in range(y0, y1) for z in range(sz - R, sz + R + 1)])
    labels = [L(f'Crown door, y {a["fy"]}: into the hall under the market tier', st['crown_door'], side='left'),
              L(f'Top landing on the lowest ring\'s floor, y {a["fy"] - 1}', (sx - 0.5, a['fy'], sz + 2.5),
                side='left'),
              L(f'Ladder shaft, y {st["door_y"]} to {a["fy"] - 1}, on a quartz brick column', st['ladder']),
              L(f'Spiral ramp of slabs, 2 wide, half a block up at a time ({st["turns"]:.1f} turns)',
                min(((x - 0.5, y + 0.5, z + 0.5) for (x, y, z), b in sec.blocks.items()
                     if b.name == RAMP and x == sx - 1 and abs(y - (st['door_y'] + a['fy']) // 2) < 10),
                    key=lambda p: abs(p[1] - (st['door_y'] + a['fy']) // 2)), side='left'),
              L(f'Lined stairwell, {int(2 * WELL_R + 2)} across', (sx - 0.5, (st['door_y'] + a['fy']) // 2 + 9,
                                                                 sz + WELL_R + 1)),
              L(f'Foot door, y {st["door_y"]}, on the hillside', st['door']),
              L(f'Summit, y {sy}', (sx - 0.5, sy, sz + 0.5)),
              L(f'Corbel cone and lowest ring, y {a["fy"]}', (sx - 0.5, a['fy'] - 6, sz + R - 8), side='right')]
    render(sec, ortho('left'), f'out/{SLUG}_section_needle.png',
           clip={'x': (sx - 1, sx), 'y': (y0, y1), 'z': (sz - R, sz + R)},
           title=f'{NAME}, section through the central needle\'s stairwell',
           note='Seen from -x, a 2-block slice through the axis; the cut rock is drawn dark. The needle\'s foot '
                'door opens on the summit\'s hillside; the spiral and the ladder climb to the lowest ring.',
           labels=labels, min_long_side=2400, ruler=True, ruler_vtitle='world Y')


def needle_cutaway(t, full, a, towers, sx, sz, st):
    """The cutaway: every needle's front half taken away (the side toward the camera), crowns cut off."""
    from blockrender import render, iso
    needles = [('Central', a)] + [(name, ta) for name, (p, spec, ta) in towers.items()]
    cut = K.copy(full)

    def cap(x, z):                                   # cut everything above each crown's stair house
        h = min(n['fy'] for _, n in needles) + 4
        for _, n in needles:
            if math.hypot(x - n['cx'], z - n['cz']) <= n['r0'] + 3:
                h = max(h, n['fy'] + 4)
        return h
    radius = {}
    for _, n in needles:
        n['r0'] = max(math.hypot(x - n['cx'], z - n['cz']) for x, y, z in n['solid'] if y == n['fy'] - 1)
        r = {}
        for x, y, z in n['solid']:
            r[y] = max(r.get(y, 0), math.hypot(x - n['cx'], z - n['cz']))
        radius[id(n)] = r
    caps = {}
    for x, y, z in list(cut.blocks):
        c = caps.get((x, z))
        if c is None:
            c = caps[(x, z)] = cap(x, z)
        if y > c:
            del cut.blocks[(x, y, z)]
            continue
        if cut.blocks[(x, y, z)].name == 'ladder':
            continue
        for _, n in needles:
            if n['stairs']['door_y'] - 3 <= y <= n['fy'] + 4 and (x - n['cx']) + (z - n['cz']) < 0:
                rr = max(radius[id(n)].get(y, 0), 14) + 2
                if math.hypot(x - n['cx'], z - n['cz']) <= rr:
                    del cut.blocks[(x, y, z)]
                    break
    for _, n in needles:
        face = []
        for y in range(n['stairs']['door_y'] - 3, n['fy']):
            rr = int(max(radius[id(n)].get(y, 0), 14) + 2)
            for dx in range(-rr, rr + 1):
                if math.hypot(dx, dx) <= rr:
                    face.append((n['cx'] + dx, y, n['cz'] - dx))
        fill_cut(cut, t, n, face)
    labels = []
    sides = {'Central': 'left', 'West shoulder': 'right', 'East subpeak': 'left', 'South shoulder': 'right'}
    for name, n in needles:
        sw = n['stairs']
        labels.append(L(f'{name} stairwell: foot door y {sw["door_y"]}, crown door y {n["fy"]}, '
                        f'{sw["turns"]:.0f} turns', (n['cx'] + 0.5, n['fy'] + 3.5, n['cz'] + 0.5), side=sides[name]))
    labels += [L('Ladder on the central column', (sx - 0.5, (st['door_y'] + a['fy']) // 2 + 0.5, sz + 0.5),
                 side='right'),
               L('Spiral ramp round it', (sx + 0.5 + 2 * math.cos(math.radians(45)),
                                           (st['door_y'] + a['fy']) // 2 - 6.5, sz + 0.5 + 2 * math.sin(math.radians(45))),
                 side='right')]
    mid = (st['door_y'] + a['fy']) // 2
    lamp = min((p for p in st['lamps'] if p[0] > sx and p[2] > sz), key=lambda p: abs(p[1] - mid + 15))
    labels.append(L('Sea lanterns in the lining, 4 to a turn at head height', (lamp[0], lamp[1] + 0.5, lamp[2] + 0.5),
                    side='left'))
    east = towers['East subpeak'][2]                 # a lamp on the east crown's hall floor behind its stair house (the
    half = east['tiers'][1][1] * 0.7                 # central hall is the bazaar, lit by lanterns on chains)
    hl = min(east['hall_lamps'], key=lambda p: abs((p[0] - east['cx']) + (p[2] - east['cz']) - half)
             + abs(p[0] - p[2] - east['cx'] + east['cz']))
    labels.append(L(f'Sea lanterns in the crown halls\' floors, every {HALL_LAMP_EVERY} blocks',
                    (hl[0] + 0.5, hl[1] + 1, hl[2] + 0.5), side='left'))
    wst = towers['West shoulder'][2]['stairs']
    if wst['slits']:
        labels.append(L('Window slits along the spiral', max(wst['slits'], key=lambda p: p[1]), side='right'))
    low = min(n['stairs']['door_y'] for _, n in needles) - CUT_BELOW
    render(cut, iso('front-left'), f'out/{SLUG}_cutaway_needles.png', clip={'y': (low, None)},
           title=f'{NAME}, the four needle stairwells cut away',
           note='The half of each needle (and of the mountain round it) nearer the viewer is taken away, the cut '
                'rock drawn dark, and the crowns cut off above each stair house.',
           labels=labels, min_long_side=3400, refine=True)


if __name__ == '__main__':
    main()
