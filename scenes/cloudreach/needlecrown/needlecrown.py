"""Cloudreach concept 4, Needlecrown: a city grown from the summit on a stone needle.

    python -m blockrender scenes/cloudreach/needlecrown/needlecrown.py

The summit does not stop at y 164: it goes on as one colossal needle of the
mountain's own banded rock, tapering as it climbs through the clouds, then
flaring out in a corbelled cone into a tiered crown city: a broad lowest
ring of houses, a garden terrace above it, and the crown terrace with the
amethyst-capped spire. Stairs climb the terrace walls on the front. One
continuous silhouette from the peak to the spire.
Material identity: the mountain's stone, andesite and deepslate for the
needle, stone bricks and polished andesite for the city, purple roofs and
glass, amethyst, cherry gardens, gold tips.

Concept level (ESTIMATE throughout): massing, not a build plan. y is world
Y; the mountain is mountain/mountain.py unchanged (summit y 164); the
needle is added on top of it.

Writes out/cloudreach_needlecrown_{iso,front,close}.png.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import citykit as K                     # noqa: E402
from blockrender import World, L        # noqa: E402

NAME = 'Needlecrown'
SLUG = 'needlecrown'

# ------------------------------------------------------------------ the needle (ESTIMATES)
NEEDLE_FROM_Y = 140      # the needle starts on the peak, below the summit (y 164), where the
                         # mountain is about 14 blocks in radius (counted from terrain.py's heightmap)
NEEDLE_HANG = 4          # below the summit, needle blocks may stand at most this far above the
                         # ground under them, so the needle grows out of the peak without overhangs
SUMMIT_Y = 164           # mountain/mountain.py's summit (BASE_Y + RELIEF)
NEEDLE_BASE_R = 14       # its radius at NEEDLE_FROM_Y, the peak's own width there
NEEDLE_SUMMIT_R = 8      # its radius at the summit height (ESTIMATE)
NEEDLE_WAIST_Y = 200     # the narrowest point, just above the clouds
NEEDLE_WAIST_R = 7
FLARE = 1.5              # corbel curve from the waist to the lowest tier: >1 flares late (ESTIMATE)
CRAG = 0.16              # craggy variation of the needle's radius (share)
ROCK = ('stone', 'andesite', 'stone', 'deepslate')   # the mountain's own rock bands (terrain.py)
CORBEL = 'stone_bricks'
CORBEL_BAND = 'chiseled_stone_bricks'

# ------------------------------------------------------------------ the tiers (ESTIMATES)
# (floor top y, radius): the lowest floor 232 (USER: "way higher than the mountain")
TIERS = [(232, 32), (246, 22), (260, 13)]
CROWN = (5, 30)          # crown tower: radius, wall height on the top tier
CROWN_CAP = 18           # its amethyst cone (top about y 310)
TURRETS = 4              # small turrets round the crown tower
HOUSES = 30              # houses on the lowest ring (attempted)

WALL = 'polished_andesite'
TRIM = 'stone_bricks'
PAVE = 'smooth_stone'
ROOF = 'purple_concrete_stairs'
ROOF_CAP = 'amethyst_block'
GLASS = 'purple_stained_glass'
GOLD = 'gold_block'
PARAPET = 'stone_brick_wall'


def needle_radius(y, th):
    """The needle and its corbel flare: radius at height y and angle th."""
    t1 = TIERS[0][0] - 1                      # the lowest tier's floor blocks
    if y <= NEEDLE_WAIST_Y:
        if y <= SUMMIT_Y:
            f = (y - NEEDLE_FROM_Y) / (SUMMIT_Y - NEEDLE_FROM_Y)
            r = NEEDLE_BASE_R + (NEEDLE_SUMMIT_R - NEEDLE_BASE_R) * max(0.0, f)
        else:
            f = (y - SUMMIT_Y) / (NEEDLE_WAIST_Y - SUMMIT_Y)
            r = NEEDLE_SUMMIT_R + (NEEDLE_WAIST_R - NEEDLE_SUMMIT_R) * f
        crag = CRAG * (math.sin(3 * th + y * 0.13) * 0.6 + math.sin(7 * th - y * 0.21) * 0.4)
        return r * (1 + crag)
    f = (y - NEEDLE_WAIST_Y) / (t1 - NEEDLE_WAIST_Y)
    return NEEDLE_WAIST_R + (TIERS[0][1] - NEEDLE_WAIST_R) * f ** FLARE


def build_city(M, t):
    w = World()
    a = {}
    sx, sy, sz = K.summit_point(t)
    assert sy == SUMMIT_Y
    cx, cz = sx, sz
    t1 = TIERS[0][0] - 1

    # ---- the needle and the corbel under the lowest tier: a solid of revolution, shell only
    solid = set()
    for y in range(NEEDLE_FROM_Y, t1 + 1):
        R = TIERS[0][1] + 2
        for x in range(cx - R, cx + R + 1):
            for z in range(cz - R, cz + R + 1):
                dx, dz = x - cx, z - cz
                if math.hypot(dx, dz) <= needle_radius(y, math.atan2(dz, dx)) + 0.5:
                    solid.add((x, y, z))

    def pick(x, y, z):
        if y > NEEDLE_WAIST_Y + 2:
            return CORBEL_BAND if y % 5 == 0 else CORBEL
        wob = int(2 * math.sin(x * 0.4 + z * 0.23))
        return ROCK[((y + wob) // 4) % len(ROCK)]

    def above_ground(x, y, z):
        g = K.ground(t, x, z)
        return y >= g and (y >= SUMMIT_Y or y <= g + NEEDLE_HANG)
    K.put_shell(w, {c for c in solid if above_ground(*c)}, pick)
    a['needle'] = K.front_point(w, lambda x, y, z: y == 186)
    a['needle_hi'] = K.front_point(w, lambda x, y, z: y == 195)
    a['corbel'] = K.front_point(w, lambda x, y, z: y == NEEDLE_WAIST_Y + 10)
    a['foot'] = K.front_point(w, lambda x, y, z: y == sy + 2)

    # ---- the tiers: floors, walls between them, parapets
    for i, (fy, r) in enumerate(TIERS):
        cells = K.disc(cx, cz, r)
        for x, z in cells:
            w.put(x, fy - 1, z, PAVE)
        if i > 0:                                   # this tier's wall stands on the tier below
            prev = TIERS[i - 1][0]
            for x, z in K.perimeter(cells):
                for yy in range(prev, fy - 1):
                    arch = (yy - prev) % 7 in (2, 3, 4) and (x * 3 + z) % 4 == 0
                    w.put(x, yy, z, GLASS if arch else (TRIM if (yy - prev) % 7 == 0 else WALL))
        for x, z in K.perimeter(cells):
            w.put(x, fy, z, PARAPET)
        # a stair up the front from this tier to the next
        if i + 1 < len(TIERS):
            nfy, nr = TIERS[i + 1]
            rise = nfy - fy
            for k in range(rise):
                for x in range(cx - 1, cx + 2):
                    w.put(x, fy + k, cz - nr - rise + k, TRIM)
            for x in range(cx - 1, cx + 2):         # open the parapet at the stair head
                w.remove(x, nfy, cz - nr)
        a[f'tier{i}'] = K.front_point(w, lambda x, y, z, fy=fy: y == fy)

    # ---- lowest ring: houses and cherry trees
    fy0, r0 = TIERS[0]
    ring = {c for c, e in K.edge_distance(K.disc(cx, cz, r0)).items() if e > 2} - K.disc(cx, cz, TIERS[1][1] + 2)
    taken = K.rect(cx - 2, cz - TIERS[1][1] - 16, cx + 2, cz - TIERS[1][1])
    for i, (hx, hz, wx, wz) in enumerate(K.place_lots(ring, 101, HOUSES, [(4, 5), (5, 5), (4, 6), (5, 6)],
                                                       taken, tries=2000)):
        K.house(w, hx, hz, wx, wz, fy0, 5 + int(K.rnd(102, i) * 3), WALL if i % 2 else TRIM, ROOF, ROOF_CAP,
                window=GLASS, corner=TRIM)
    K.grove(w, ring - taken, fy0, 103, density=0.05, log='cherry_log', leaves='cherry_leaves')
    a['houses'] = K.front_point(w, lambda x, y, z: y == fy0 + 5 and (x, z) in ring)

    # ---- garden terrace: lawn, cherry trees, four chapels
    fy1, r1 = TIERS[1]
    garden = {c for c, e in K.edge_distance(K.disc(cx, cz, r1)).items() if e > 1} - K.disc(cx, cz, TIERS[2][1] + 1)
    for x, z in garden:
        w.put(x, fy1 - 1, z, 'grass_block')
    tk = K.rect(cx - 2, cz - r1, cx + 2, cz - TIERS[2][1])
    for k in range(4):
        th = math.pi / 4 + k * math.pi / 2
        hx, hz = int(cx + 17 * math.cos(th)) - 2, int(cz + 17 * math.sin(th)) - 2
        K.house(w, hx, hz, 5, 5, fy1, 6, TRIM, ROOF, ROOF_CAP, window=GLASS, corner=WALL)
        w.put(hx + 2, fy1 + 9, hz + 2, GOLD)
        tk |= K.rect(hx - 2, hz - 2, hx + 6, hz + 6)
    K.grove(w, garden - tk, fy1, 104, density=0.07, log='cherry_log', leaves='cherry_leaves')
    a['garden'] = K.front_point(w, lambda x, y, z: y == fy1 + 4 and (x, z) in garden)

    # ---- crown terrace: the crown tower, turrets
    fy2, r2 = TIERS[2]
    cr, ch = CROWN
    K.cylinder(w, cx, cz, fy2, fy2 + ch - 1, cr, WALL, band=TRIM, band_every=6, window=GLASS, window_every=5)
    for x, z in K.disc(cx, cz, cr):
        w.put(x, fy2 + ch - 1, z, TRIM)
    for x, z in K.perimeter(K.disc(cx, cz, cr + 1)):
        w.put(x, fy2 + ch - 1, z, TRIM)
        if (x + z) % 2 == 0:
            w.put(x, fy2 + ch, z, TRIM)
    K.cone(w, cx, cz, fy2 + ch, CROWN_CAP, cr, 'amethyst_block', tip=GOLD)
    a['spire'] = (cx + 0.5, fy2 + ch + CROWN_CAP + 1.5, cz + 0.5)
    for k in range(TURRETS):
        th = k * math.pi / 2 + math.pi / 4
        K.tower(w, int(round(cx + 9 * math.cos(th))), int(round(cz + 9 * math.sin(th))), fy2, 12, 1,
                TRIM, 'amethyst_block', roof_h=5, tip=GOLD)
    a['crown'] = K.front_point(w, lambda x, y, z: y == fy2 + 10 and math.hypot(x - cx, z - cz) <= cr + 0.6)
    return w, a


def city(M, t):
    """The concept's city World and its lowest floor (for the comparison sheets)."""
    return build_city(M, t)[0], TIERS[0][0]


def main():
    M, t = K.load_mountain()
    city, a = build_city(M, t)
    sx, sy, sz = K.summit_point(t)
    top = max(y for _, y, _ in city.blocks)
    (f0, _), (f1, _), (f2, _) = TIERS
    iso_labels = [
        L(f'Crown spire, amethyst cap, top y {top}', a['spire'], side='right'),
        L(f'Crown terrace, floor y {f2}', a['crown']),
        L(f'Garden terrace, floor y {f1}', a['garden'], side='right'),
        L(f'Lowest ring, floor y {f0}: houses and cherry trees', a['houses']),
        L('Corbelled stone cone under the city', a['corbel']),
        L(f'The needle: the mountain\'s rock, narrowest ({NEEDLE_WAIST_R * 2 + 1} across) at y {NEEDLE_WAIST_Y}',
          a['needle']),
        L(f'Summit, y {sy}: where the needle grows from the peak', a['foot'], side='right'),
    ]
    front_labels = [
        L(f'Crown spire, top y {top}', a['spire'], side='right'),
        L(f'Crown terrace, y {f2}', (sx - TIERS[2][1] + 0.5, f2, 0), side='left'),
        L(f'Garden terrace, y {f1}', (sx + TIERS[1][1] + 0.5, f1, 0), side='right'),
        L(f'Lowest ring, y {f0} (lowest city floor)', (sx - TIERS[0][1] + 0.5, f0, 0), side='left'),
        L('Corbelled cone', (sx + 10.5, NEEDLE_WAIST_Y + 12, 0), side='right'),
        L(f'Needle waist, y {NEEDLE_WAIST_Y}', (sx + NEEDLE_WAIST_R + 0.5, NEEDLE_WAIST_Y, 0), side='right'),
        L(f'Cloud layer, y {K.CLOUD_Y}', (4.5, K.CLOUD_Y, 0), side='left'),
        L(f'Summit, y {sy}: the needle\'s foot', (sx + 0.5, sy + 1, 0), side='right'),
        L('Foot of the mountain, y 40', (2, 41, 0), side='left'),
    ]
    close_labels = [
        L(f'Crown tower and amethyst spire, top y {top}', a['spire'], side='right'),
        L('Crown terrace: four turrets', a['crown']),
        L('Garden terrace: lawn, cherry trees, chapels', a['garden'], side='right'),
        L('Terrace walls with purple glass arcades', a['tier1']),
        L('Lowest ring: stone houses, purple roofs', a['houses']),
        L('Stairs up the front between the tiers', (sx + 0.5, f0 + 4, sz - TIERS[1][1] - 9.5), side='right'),
        L('Corbel: stone bricks, chiseled bands', a['corbel']),
        L('Needle of banded mountain rock', a['needle_hi']),
    ]
    K.render_concept(SLUG, NAME, t, city, iso_labels, front_labels, close_labels,
                     {'y': (190, None)},
                     [(f0, 'ring'), (f1, 'garden'), (f2, 'crown')],
                     f'The summit grows on as a stone needle into a tiered city, floors y {f0} to {f2}.',
                     close_note='Cut at y 190: the needle goes on down into the summit. Stone bricks and '
                                'andesite, purple roofs and glass, amethyst, cherry gardens.')


if __name__ == '__main__':
    main()
