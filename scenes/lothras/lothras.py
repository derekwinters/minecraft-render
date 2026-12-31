"""Lothras: the sky city of the Highneedle style, a city of needles on every peak.

    python -m blockrender scenes/lothras/lothras.py

The design grew out of the cloud-city concepts (kept in git history): the user picked the
needle grown from the summit ("I still like that design the most", USER), asked for it
bigger with more towers and then "Let's make the tops bigger" (USER), and named it Lothras,
a city in the Highneedle style (USER). A wide needle of the mountain's banded rock grows from
the summit through the clouds and flares in a corbelled cone of dark blackstone bricks into
five tiers: a broad ring of houses, a market tier with turrets, a cherry garden with chapels, a ring of
turrets, and the keep with its spire. Terrace walls carry glass arcades; flights of stairs climb
between the tiers.

Each of the mountain's lesser peaks (west shoulder, east subpeak, north shoulder) grows a
crowned needle of the same design with two or three tiers of houses, turrets and a keep. Two
crowns join the centre: the east crown shares the lowest ring's floor as a district, and the
west crown shares the market tier's floor, its corbel drum rising through the lowest ring's
edge. The north crown stops just short of the ring behind a short gate bridge. Arched bridges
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

Massing level (ESTIMATE throughout). The materials are the Highneedle style's roles in its
palette (Nightstone Moon, USER: scenes/highneedle/roles.py): the city takes its blocks from
roles.palette(), so a change of the style's palette recolours the city in one edit. The
needle's rock below the waist, the mountain, the terrain and the clouds stay natural. y is world Y; the mountain is mountain/mountain.py unchanged (summit
y 164; peaks y 127, 116, 101).

Writes out/lothras_{iso,iso_back,front,close,section_needle,cutaway_needles}.png.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'highneedle'))

import citykit as K                     # noqa: E402
import peaktowers as P                  # noqa: E402
import roles as style_roles             # noqa: E402  (the Highneedle style's role palettes)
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
HOUSE_SIZES = {'houses': [(4, 5), (5, 5), (4, 6), (5, 6)], 'market': [(3, 4), (4, 4), (3, 5)]}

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
    'North shoulder': dict(r=(9.0, 6.5, 5.5), waist_y=200,
                           tiers=[(230, 20, 'houses'), (242, 11, 'keep')], keep=(4, 10, 8)),
}
# The bigger crowns would collide with the central rings, so two of them join a central tier as a
# district on the same floor: (peak, its tier index, central tier index). The east crown joins the
# lowest ring at y 230; the west crown joins the market tier at y 243, standing over the lowest
# ring's edge on its corbel drum. The north crown stops just short of the ring.
MERGES = [('West shoulder', 0, 1), ('East subpeak', 0, 0)]
# Bridges: (peak, its tier index, central tier index, sideways turn of the central landing in degrees)
BRIDGES = [('West shoulder', 1, 2, 0), ('East subpeak', 1, 1, 0), ('North shoulder', 0, 0, 0)]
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
              'North shoulder': '+x'}   # the north crown's -z side is its bridge's: its flights stand on +x
PROMENADE = 2            # houses and trees keep this many blocks clear inside each tier's parapet: a walk 2 wide round it
MARKET_TURRET_IN = 5     # the market turrets stand this far in from the rim, clear of that walk (first: 4)
TURRET_IN = 4            # the turret ring's turrets stand this far in from its rim, against the terrace wall above,
                         # leaving a walk 2 wide inside the parapet (first: 3, a gap of 1)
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

# ------------------------------------------------------------------ materials: the style's roles
# Every block below comes from the Highneedle palette (roles.DEFAULT, Nightstone Moon), so the city
# follows the style. Where the city needs a block no role names, the choice is noted (ESTIMATE).
PAL = style_roles.palette()
RAMP = PAL['base_slab']              # stairwell spiral: blackstone slabs, half a block up at a time (bottom and top halves)
STEP = PAL['trim_stairs']            # flights between tiers: smooth quartz stairs (no calcite stairs exist)
DECK_SLAB = PAL['trim_slab']         # the half steps of the bridge decks: smooth quartz slabs (no calcite slabs exist)
WALL = PAL['wall_smooth']            # house and keep walls: smooth quartz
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


def needle_city(w, t, cx, cz, from_y, radii, top_y, waist_y, tiers, keep, hang, seed, blocked, stairs='-z'):
    """Build a needle with its corbel and tiered crown city into w. radii = (foot, peak top, waist).
    blocked: cells kept clear of houses, trees, chapels and turrets (bridge corridors, stairs).
    stairs: the side ('-z', '+x'...) of the flights between the tiers (None: no flights). Returns anchors."""
    a = {}
    base_r, top_r, waist_r = radii
    t1 = tiers[0][0] - 1
    r0 = tiers[0][1]

    def rad(y, th):
        return needle_radius(y, th, from_y, base_r, top_y, top_r, waist_y, waist_r, t1, r0)
    solid = K.solid_of_revolution(cx, cz, from_y, t1, rad, r0 + 2)

    def pick(x, y, z):
        if y > waist_y + 2:
            return CORBEL_BAND if y % 5 == 0 else CORBEL
        wob = int(2 * math.sin(x * 0.4 + z * 0.23))
        return ROCK[((y + wob) // 4) % len(ROCK)]
    keep_fn = K.from_peak(t, hang=hang, summit_y=top_y + 1)
    solid = {c for c in solid if keep_fn(*c)}
    K.put_shell(w, solid, pick)
    a.update(solid=solid, from_y=from_y, top_y=top_y, waist_y=waist_y, fy=tiers[0][0], cx=cx, cz=cz)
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

    # what stands on each tier
    for i, (fy, r, kind) in enumerate(tiers):
        inner_r = tiers[i + 1][1] + 2 if i + 1 < len(tiers) else 0
        edge = 1 + PROMENADE                 # a walk round the tier inside its parapet (first: houses from 1 or 2 in)
        ring = {c for c, e in K.edge_distance(K.disc(cx, cz, r)).items() if e > edge} - K.disc(cx, cz, inner_r)
        ring -= blocked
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
                        taken |= K.disc(tx, tz, 4)
                a['market'] = K.front_point(w, lambda x, y, z, fy=fy: y == fy + 10
                                            and math.hypot(x - cx, z - cz) <= r)
            if r > 14:
                lots = K.place_lots(ring, seed + i, n, HOUSE_SIZES[kind], taken, tries=3000) \
                    if ring else []
                for j, (hx, hz, wx, wz) in enumerate(lots):
                    K.house(w, hx, hz, wx, wz, fy, 5 + int(K.rnd(seed, i, j) * 3), WALL if j % 2 else TRIM, ROOF,
                            ROOF_CAP, window=GLASS, corner=TRIM)
            else:                            # a small tier: tiny flat-roofed houses between its rim and the wall above
                d = (r + inner_r - 2) / 2 + 0.3
                for j in range(SMALL_HOUSES):
                    th = 2 * math.pi * (j + 0.5) / SMALL_HOUSES
                    hx = int(round(cx + d * math.cos(th))) - 1
                    hz = int(round(cz + d * math.sin(th))) - 1
                    if K.rect(hx, hz, hx + 2, hz + 2) & blocked:
                        continue
                    K.house(w, hx, hz, 3, 3, fy, 4, WALL if j % 2 else TRIM, flat=TRIM, window=None)
                    w.put(hx + 1, fy + 4, hz + 1, ROOF_CAP)
                    taken |= K.rect(hx - 1, hz - 1, hx + 3, hz + 3)
            K.grove(w, ring - taken, fy, seed + 50 + i, density=0.04 if r > 14 else 0.0, log=GROVE_LOG, leaves=GROVE_LEAVES)
            if 'houses' not in a and r > 14:
                a['houses'] = K.front_point(w, lambda x, y, z, fy=fy, ring=ring: y == fy + 4 and (x, z) in ring)
        elif kind == 'garden':
            garden = {c for c, e in K.edge_distance(K.disc(cx, cz, r)).items() if e > 1} - K.disc(cx, cz, inner_r - 1)
            for x, z in garden:
                w.put(x, fy - 1, z, 'grass_block')
            tk = set(blocked)
            nc = 8 if r >= 24 else 6
            for k in range(nc):
                th = math.pi / nc + k * 2 * math.pi / nc
                d = (r + tiers[i + 1][1]) / 2                   # between this rim and the wall above
                hx = int(round(cx + d * math.cos(th))) - 2
                hz = int(round(cz + d * math.sin(th))) - 2
                if K.rect(hx, hz, hx + 3, hz + 3) & blocked:
                    continue
                K.house(w, hx, hz, 4, 4, fy, 6, TRIM, ROOF, ROOF_CAP, window=GLASS, corner=WALL)
                w.put(hx + 1, fy + 8, hz + 1, GOLD)
                tk |= K.rect(hx - 2, hz - 2, hx + 5, hz + 5)
            K.grove(w, garden - tk, fy, seed + 70, density=0.08, log=GROVE_LOG, leaves=GROVE_LEAVES)
            a['garden'] = K.front_point(w, lambda x, y, z, fy=fy, g=garden: y == fy + 3 and (x, z) in g)
        elif kind == 'turrets':
            nt = 8 if r >= 16 else 6
            for k in range(nt):
                th = k * 2 * math.pi / nt
                d = r - TURRET_IN
                tx, tz = int(round(cx + d * math.cos(th))), int(round(cz + d * math.sin(th)))
                if K.disc(tx, tz, 1) & (a['stair_cells'] | corridors):     # gives way to a stair
                    continue
                K.tower(w, tx, tz, fy, 10, 1, TRIM, ROOF_CAP, roof_h=5, tip=GOLD)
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
            a['spire'] = (cx + 0.5, fy + kh + kc + 1.5, cz + 0.5)
            nk = 6 if r >= 11 else (4 if r >= 8 else 2)
            for k in range(nk):
                th = k * 2 * math.pi / nk + math.pi / 4
                d = r - 2
                tx, tz = int(round(cx + d * math.cos(th))), int(round(cz + d * math.sin(th)))
                if K.disc(tx, tz, 1) & (a['stair_cells'] | corridors):     # gives way to a stair or a bridge
                    continue
                K.tower(w, tx, tz, fy, 9 if r >= 9 else 6, 1, TRIM, ROOF_CAP, roof_h=4, tip=GOLD)
            a['keep'] = K.front_point(w, lambda x, y, z, fy=fy: y == fy + kh // 2
                                      and math.hypot(x - cx, z - cz) <= kr + 0.6)
            if r >= 10:                      # a single-tier needle: tiny houses round its keep
                for j in range(SMALL_HOUSES):
                    th = 2 * math.pi * (j + 0.5) / SMALL_HOUSES + math.pi / SMALL_HOUSES
                    hx = int(round(cx + (r - 2.7) * math.cos(th))) - 1
                    hz = int(round(cz + (r - 2.7) * math.sin(th))) - 1
                    if K.rect(hx, hz, hx + 2, hz + 2) & blocked:
                        continue
                    K.house(w, hx, hz, 3, 3, fy, 4, WALL if j % 2 else TRIM, flat=TRIM, window=None)
                    w.put(hx + 1, fy + 4, hz + 1, ROOF_CAP)
        a[f'tier{i}'] = K.front_point(w, lambda x, y, z, fy=fy, r=r: y == fy and math.hypot(x - cx, z - cz) <= r + 0.6)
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
    face = cardinal(ux, uz)
    cdx, cdz = cx + ux * 4, cz + uz * 4
    for j, hinge in enumerate(('left', 'right')[:DOOR_W]):
        w.door(cdx + px * j, fy, cdz + pz * j, DOOR, facing=face, hinge=hinge)
    w.put(cx + 1, fy + 2, cz, LIGHT, hanging=True)
    s['crown_door'] = (cdx + 0.5, fy + 1, cdz + 0.5)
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
            if k == dd:
                w.put(x, door_y + 2, z, CORBEL_BAND)
                air.discard((x, door_y + 2, z))
            elif rock(x, door_y + FOOT_H, z):
                w.put(x, door_y + FOOT_H, z, TRIM)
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
    n.setdefault('air', set()).update(air)
    return s


def build_city(M, t):
    w = World()
    sx, sy, sz = K.summit_point(t)
    assert sy == SUMMIT_Y
    peaks = {p['name']: p for p in P.peaks(M, t)}

    # plan the bridges first, so the houses keep clear of them
    plans = []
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
        blocked_c |= c
        blocked_p[name] |= c

    for name, p in peaks.items():                        # no central houses under or in a peak crown
        blocked_c |= K.disc(p['x'], p['z'], PEAK_NEEDLES[name]['tiers'][0][1] + 2)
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


def main():
    import time
    from blockrender import render, iso
    M, t = K.load_mountain()
    city_w, a, towers = build_city(M, t)
    sx, sy, sz = K.summit_point(t)
    top = max(y for _, y, _ in city_w.blocks)
    fys = [fy for fy, _, _ in TIERS]
    side = {'West shoulder': 'left', 'East subpeak': 'right', 'North shoulder': 'left'}

    def tower_text(name):
        p, spec, ta = towers[name]
        tops = max(y for x, y, z in city_w.blocks if math.hypot(x - p['x'], z - p['z']) < 6 and y > 200)
        tiers = ' and '.join(str(fy) for fy, _, _ in spec['tiers'])
        return f'{name} needle: peak y {p["top"]}, tier{"s" if len(spec["tiers"]) > 1 else ""} y {tiers}, ' \
               f'top y {tops}', tops
    tops = {n: tower_text(n)[1] for n in towers}
    iso_labels = [
        L(f'Keep and warped spire, top y {top}', a['spire'], side='right'),
        L(f'Keep terrace y {fys[4]}, turret ring y {fys[3]}', a['turrets'], side='right'),
        L(f'Cherry garden and chapels, y {fys[2]}', a['garden'], side='right'),
        L(f'Market tier with turrets, y {fys[1]}', a['market'], side='right'),
        L(f'Lowest ring of houses, y {fys[0]}, {TIERS[0][1] * 2 + 1} across', a['houses']),
        L('Corbelled blackstone brick cone', a['corbel']),
        L(f'Needle of banded rock, {NEEDLE_WAIST_R * 2 + 1} across at its waist', a['needle']),
    ]
    for name, (p, spec, ta) in towers.items():
        iso_labels.append(L(tower_text(name)[0], ta['spire'], side=side[name]))
    west_bridge = next(m for n, fy, m in a['bridges'] if n == 'West shoulder' and fy == 255)
    iso_labels.append(L('Arched bridges at the tier levels, on arcades over the terraces', west_bridge,
                        side='left'))
    front_labels = [L(f'Keep spire, top y {top}', a['spire'], side='right')]
    for i, (fy, r, _) in enumerate(TIERS[:4]):
        front_labels.append(L(f'Tier {i + 1}, y {fy}' + (' (lowest city floor)' if i == 0 else ''),
                              (sx + (r if i % 2 else -r) + 0.5, fy, 0), side='right' if i % 2 else 'left'))
    for name in ('West shoulder', 'East subpeak'):
        p, spec, ta = towers[name]
        front_labels.append(L(f'{name} needle, top y {tops[name]}', (p['x'] + 0.5, tops[name], 0), side=side[name]))
        front_labels.append(L(f'{name}, peak y {p["top"]}', (p['x'] + 0.5, p['top'] + 1, 0), side=side[name]))
    front_labels += [L(f'Needle waist, y {NEEDLE_WAIST_Y}', (sx + NEEDLE_WAIST_R + 0.5, NEEDLE_WAIST_Y, 0),
                       side='right'),
                     L(f'Cloud layer, y {K.CLOUD_Y}', (4.5, K.CLOUD_Y, 0), side='left'),
                     L(f'Summit, y {sy}', (sx + 0.5, sy + 1, 0), side='right'),
                     L('Foot of the mountain, y 40', (2, 41, 0), side='left')]
    close_labels = [
        L(f'Keep, warped spire, top y {top}', a['spire'], side='right'),
        L('Ring of turrets', a['turrets'], side='right'),
        L('Cherry garden with chapels', a['garden'], side='right'),
        L('Market tier: houses and turrets', a['market'], side='right'),
        L('Cyan glass arcades in quartz brick terrace walls', a['tier1']),
        L('Lowest ring: quartz houses, warped roofs', a['houses']),
    ]
    for name, (p, spec, ta) in towers.items():
        close_labels.append(L(f'{name} needle crown', ta['spire'], side=side[name]))
    close_labels.append(L('Bridge arcade over the lower terraces', west_bridge, side='left'))
    full = K.render_city(SLUG, NAME, t, city_w, iso_labels, front_labels, close_labels,
                            {'y': (CLOSE_CUT, None)}, [(fy, '') for fy in fys],
                            f'Five tiers from y {fys[0]} to {fys[4]} on a needle from the summit, '
                            'and a crowned needle on each lesser peak, two joined to the city as districts.',
                            close_note=f'Cut at y {CLOSE_CUT}: the needles go on down to the summit and the peaks.')
    # the back view
    t0 = time.time()
    sky = K.copy(full)
    K.clouds(sky, K.CLOUD_Y, 3, K.CLOUD_PUFFS, t.y.shape[0], K.cloud_keep(t))
    back_labels = [L(f'Keep spire, top y {top}', back_point(city_w, lambda x, y, z: y == top), side='right')]
    for name, (p, spec, ta) in towers.items():
        fy = spec['tiers'][-1][0]
        back_labels.append(L(f'{name} needle, top y {tops[name]}',
                             back_point(city_w, lambda x, y, z, p=p, fy=fy: y == fy + 3
                                        and math.hypot(x - p['x'], z - p['z']) < 5.5),
                             side='left' if name == 'East subpeak' else 'right'))
    back_labels.append(L(f'Lowest ring, y {fys[0]}', back_point(city_w, lambda x, y, z: y == fys[0] - 1
                                                                  and math.hypot(x - sx, z - sz) < TIERS[0][1] + 1)))
    render(sky, iso('back-right'), f'out/{SLUG}_iso_back.png',
           title=f'{NAME}, from the back-right',
           note='The north shoulder needle and its bridge, hidden behind the city from the front.',
           labels=back_labels, min_long_side=2800, refine=True)
    print(f'back view in {time.time() - t0:.1f} s')
    needle_views(t, full, city_w, a, towers)


CUT_BELOW = 4            # the cutaway starts this far below the lowest foot door
CUT_FACE = 'deepslate'   # cut rock is drawn dark, so the lit stairwells stand out
SECTION_PAD = 6          # the section frames the central stairwell this far beyond its foot and head


def needle_views(t, full, city_w, a, towers):
    """The section through the central needle's stairwell and a cutaway of all four stairwells."""
    from blockrender import render, iso, ortho
    sx, sy, sz = K.summit_point(t)
    st = a['stairs']
    # ---- section: a 2-block slice through the axis (the ladder's and the core's columns), from -x
    sec = K.copy(full)
    R = max(int(math.hypot(x - sx, z - sz)) for x, y, z in a['solid'] if y == a['fy'] - 1) + 2
    y0, y1 = st['door_y'] - SECTION_PAD, a['fy'] + SECTION_PAD + 4
    fill_cut(sec, t, a, [(x, y, z) for x in (sx - 1, sx) for y in range(y0, y1) for z in range(sz - R, sz + R + 1)])
    labels = [L(f'Crown door, y {a["fy"]}: into the hall under the market tier', st['crown_door'], side='right'),
              L(f'Top landing on the lowest ring\'s floor, y {a["fy"] - 1}', (sx - 0.5, a['fy'], sz + 2.5),
                side='right'),
              L(f'Ladder shaft, y {st["door_y"]} to {a["fy"] - 1}, on a quartz brick column', st['ladder']),
              L(f'Spiral ramp of slabs, 2 wide, half a block up at a time ({st["turns"]:.1f} turns)',
                min(((x - 0.5, y + 0.5, z + 0.5) for (x, y, z), b in sec.blocks.items()
                     if b.name == RAMP and x == sx - 1 and abs(y - (st['door_y'] + a['fy']) // 2) < 10),
                    key=lambda p: abs(p[1] - (st['door_y'] + a['fy']) // 2)), side='right'),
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
    # ---- cutaway: every needle's front half taken away (the side toward the camera), crowns cut off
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
    sides = {'Central': 'right', 'West shoulder': 'left', 'East subpeak': 'right', 'North shoulder': 'left'}
    for name, n in needles:
        sw = n['stairs']
        labels.append(L(f'{name} stairwell: foot door y {sw["door_y"]}, crown door y {n["fy"]}, '
                        f'{sw["turns"]:.0f} turns', (n['cx'] + 0.5, n['fy'] + 3.5, n['cz'] + 0.5), side=sides[name]))
    labels += [L('Ladder on the central column', (sx - 0.5, (st['door_y'] + a['fy']) // 2 + 0.5, sz + 0.5),
                 side='left'),
               L('Spiral ramp round it', (sx + 0.5 + 2 * math.cos(math.radians(45)),
                                           (st['door_y'] + a['fy']) // 2 - 6.5, sz + 0.5 + 2 * math.sin(math.radians(45))),
                 side='left')]
    wst = towers['West shoulder'][2]['stairs']
    if wst['slits']:
        labels.append(L('Window slits along the spiral', max(wst['slits'], key=lambda p: p[1]), side='left'))
    low = min(n['stairs']['door_y'] for _, n in needles) - CUT_BELOW
    render(cut, iso('front-left'), f'out/{SLUG}_cutaway_needles.png', clip={'y': (low, None)},
           title=f'{NAME}, the four needle stairwells cut away',
           note='The half of each needle (and of the mountain round it) nearer the viewer is taken away, the cut '
                'rock drawn dark, and the crowns cut off above each stair house.',
           labels=labels, min_long_side=3400, refine=True)


if __name__ == '__main__':
    main()
