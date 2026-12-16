"""Dwarven deepslate bridge: one parametric builder for every span.

    build_bridge(span, deck_w=DECK_W, ground='water' | 'land',
                 deck_profile='flat' | 'stepped',
                 parapet='merlon' | 'railing') -> (World, info)

The same code gives the short, shore-only bridge and the long, piered one:
a span up to MAX_CLEAR is one arch between the two abutments; a longer span
gets piers (PIER_W wide) so that no arch is wider than MAX_CLEAR. Over water
the piers get pointed cutwaters on both faces; over land the same piers stand
on square buttress footings. Nothing else changes.

Coordinates (CLAUDE.md): x runs along the bridge, left abutment to right
abutment; y up; z across the bridge, z = 0 is the front (upstream) parapet
face, so the river flows from -z to +z. The clear span is x = 0 .. span-1
(the opening between the abutment faces); the left abutment is x < 0, the
right one x >= span. The water's top face is y = 0 (water blocks y <= -1);
over land the valley floor's grass top is y = 0 too. The walking surface is
y = DECK_TOP (deck blocks at y = DECK_TOP - 1).

deck_profile='stepped' (the pale oak bridge's multi-level walkway, which the
user liked) lifts the deck over the clear span as a slab ramp: each step
rises half a block (full block, bottom slab, full block one row higher, ...),
the user's choice for every bridge slope. Level 0 at the banks,
STEP_RISE_SHORT rows at the crown of a single arch, STEP_RISE_LONG rows over
the middle of a piered bridge. The landings and gate towers stay at bank
level; ledge, corbels and fill follow the deck, the parapets, merlons and
lantern posts follow it in whole rows. See deck_levels().

parapet='railing' (the user's "fences in the bridge's materials"; stone has
no fences, so wall blocks) swaps the merlon parapet for a deepslate brick wall
rail on the deck ledge with tuff brick wall posts (see rail_posts()); lantern
posts and gate towers stay as they are.

Palette: copied from the dwarven castle (scenes/dwarven_castle on the
build/dwarven-castle branch, palette B as chosen by the user, plus the
copper accent study), not imported from it.

Sources: PALETTE = the castle's palette B / accent study (user's choice);
everything else is ESTIMATE (a design proposal, not yet reviewed by the user).
"""
import math

from blockrender import World

# ------------------------------------------------------------------ spans and widths
SHORT_SPAN = 11      # ESTIMATE: clear span of the short, shore-only bridge (one arch)
LONG_SPAN = 43       # ESTIMATE: clear span of the long bridge: 3 arches of 11 + 2 piers of 5
DECK_W = 5           # ESTIMATE: road width between the parapets (z 1..5)
MAX_CLEAR = 13       # ESTIMATE: widest single arch; longer spans get piers
PIER_W = 5           # ESTIMATE: pier width along the bridge (heavy, dwarven)

# ------------------------------------------------------------------ heights (y)
DECK_TOP = 7         # ESTIMATE: walking surface; deck blocks and the bank road at y = 6
SPRING_Y = 1         # ESTIMATE: arch springing line, 1 above the water surface
CROWN_Y = 4          # ESTIMATE: highest open row under the arch crown (5 rows clear over the water)
BASE_TOP = 1         # ESTIMATE: cobbled deepslate base on piers and abutments up to this row
CUT_TOP = 1          # ESTIMATE: cutwater solid up to this row, sloped stair cap on the row above
PARAPET_H = 2        # ESTIMATE: solid parapet row + merlon row above the walking surface

# ------------------------------------------------------------------ railing parapet (parapet='railing')
# User: "try fences on the dwarven bridge, same materials as the bridge". Stone has no
# fences in Minecraft, so the railing is wall blocks in the bridge's deepslate and tuff.
RAIL_CURB = 0        # ESTIMATE: solid deepslate brick rows under the railing; 0 = the walls stand straight
                     # on the deck ledge (chosen: reads as a fence); 1 = on a one-row curb (heavier, tried)
RAIL_POST_H = 2      # ESTIMATE: posts stand this many rows (the rail itself is 1 row)
WATER_DEPTH = 3      # ESTIMATE: water y -3..-1, gravel bed below

# ------------------------------------------------------------------ stepped deck (deck_profile='stepped')
STEP_RISE_SHORT = 2  # PALE OAK BRIDGE (user liked it): rows the deck climbs bank -> crown, single arch
STEP_RISE_LONG = 3   # PALE OAK BRIDGE (user liked it): rows the deck climbs bank -> middle, piered span
# the ramp climbs in half-block slab steps, at most one per block along x (user: slabs on every bridge slope)

# ------------------------------------------------------------------ abutments and gate towers
ABUT_LEN = 5         # ESTIMATE: abutment length along x, behind each arch springing
ABUT_OUT = 2         # ESTIMATE: abutment (and gate towers) stand this far outside the parapet line
TOWER_W = 3          # ESTIMATE: gate tower footprint 3 x 3, at the span end of each abutment
TOWER_BODY = 3       # ESTIMATE: tower rows above the deck: 1 cobbled base + 2 brick, then the ledge

# ------------------------------------------------------------------ terrain
ROAD_LEN = 8         # ESTIMATE: road (deepslate tiles) on each bank beyond the abutment
Z_PAD = 8            # ESTIMATE: terrain margin in front of and behind the bridge
CRACKED = 0.12       # PALETTE: castle palette B, 12% cracked deepslate bricks

# ------------------------------------------------------------------ palette (castle palette B + copper)
P = {
    'base': 'cobbled_deepslate',          # rough, low: foundations, cutwaters, tower base course
    'wall': 'deepslate_bricks',           # spandrel panels, abutment and pier panels, parapets
    'frame': 'polished_tuff',             # frame columns and the deck ledge (outer plane)
    'arch': 'tuff_bricks',                # arch ring
    'key': 'chiseled_tuff',               # keystones
    'structure': 'polished_deepslate',    # lantern posts, deck border, cutwater caps
    'bracket': 'deepslate_brick_stairs',  # upside-down corbels under the deck ledge
    'cap': 'polished_deepslate_stairs',   # cutwater / buttress caps
    'path': 'deepslate_tiles',            # walkway
    'path_accent': 'polished_granite',    # checker centre line (castle roof checker)
    'path_slab': 'deepslate_tile_slab',             # walkway ramp (stepped deck)
    'structure_slab': 'polished_deepslate_slab',    # border ramp (stepped deck)
    'accent_slab': 'brick_slab',                    # checker line ramp: SUBSTITUTE, the library has
                                                    # no polished_granite_slab; brick is the nearest colour
    'copper': 'weathered_cut_copper',     # trim: tower crown band, lantern post caps
    'metal': 'gold_block',                # one gold cap per tower (outer corner over the span)
    'light': 'lantern',
    'rail': 'deepslate_brick_wall',       # railing run (parapet='railing')
    'post': 'tuff_brick_wall',            # railing posts: arch ends, arch crowns, parapet steps
}


def layout(span):
    """Arch openings and piers along x for a clear span. Returns (arches, piers),
    each a list of (x0, x1) inclusive ranges."""
    if span <= MAX_CLEAR:
        return [(0, span - 1)], []
    n = math.ceil((span + PIER_W) / (MAX_CLEAR + PIER_W))
    opening = span - (n - 1) * PIER_W
    base, extra = divmod(opening, n)
    widths = [base] * n
    # give the remainder to the middle arches so the bridge stays symmetric
    order = sorted(range(n), key=lambda i: abs(i - (n - 1) / 2))
    for i in order[:extra]:
        widths[i] += 1
    arches, piers, x = [], [], 0
    for i, w in enumerate(widths):
        arches.append((x, x + w - 1))
        x += w
        if i < n - 1:
            piers.append((x, x + PIER_W - 1))
            x += PIER_W
    return arches, piers


def arch_tops(width):
    """Top open row of each column of a segmental arch `width` wide, springing
    at SPRING_Y with its crown soffit at CROWN_Y + 1."""
    a = width / 2
    h = CROWN_Y + 1 - SPRING_Y
    r = (a * a + h * h) / (2 * h)
    yc = SPRING_Y + h - r
    tops = []
    for i in range(width):
        u = i + 0.5 - a
        soffit = yc + math.sqrt(max(r * r - u * u, 0.0))
        tops.append(max(SPRING_Y, min(CROWN_Y, round(soffit) - 1)))
    return tops


def deck_levels(span, profile='flat'):
    """Deck rise in HALF rows above DECK_TOP for each x of the clear span 0 .. span-1.

    'flat': 0 everywhere. 'stepped': a slab ramp. The target is the pale oak
    bridge's camber, 2 * STEP_RISE_SHORT (one arch) or 2 * STEP_RISE_LONG
    (piers) half rows at the middle, rounded to half rows. Then:
    - x = 0 and span-1 are at bank level, so the landings and gate towers do
      not move, and no x is higher than its distance from the nearer bank
      (one half-row slab step per block at most);
    - each pier is level at its highest target, as far as that cap allows,
      so no step lands on a pier's lantern post;
    - the deck never dips toward the middle (running max from each end), and
      the cells toward the banks are raised where a level pier would leave a
      step of more than half a row.
    If the span is too short for the full rise, the ramp tops out lower
    (info['rise'] in build_bridge reports what was reached)."""
    assert profile in ('flat', 'stepped')
    if profile == 'flat':
        return {x: 0 for x in range(span)}
    arches, piers = layout(span)
    rise = 2 * (STEP_RISE_LONG if piers else STEP_RISE_SHORT)
    c, a = (span - 1) / 2, span / 2
    cap = {x: min(x, span - 1 - x) for x in range(span)}
    lv = {x: min(cap[x], int(rise * max(0.0, 1 - ((x - c) / a) ** 2) + 0.5)) for x in range(span)}
    for (p0, p1) in piers:
        top = min(max(lv[x] for x in range(p0, p1 + 1)), min(cap[x] for x in range(p0, p1 + 1)))
        for x in range(p0, p1 + 1):
            lv[x] = top
    left = [x for x in range(span) if x <= c]
    right = [x for x in reversed(range(span)) if x > c]
    for side in (left, right):
        run = 0
        for x in side:                          # no dips: running max from each end
            run = max(run, lv[x]); lv[x] = run
        for i in range(len(side) - 2, -1, -1):  # at most one half row per step
            lv[side[i]] = max(lv[side[i]], lv[side[i + 1]] - 1)
    assert all(abs(lv[x + 1] - lv[x]) <= 1 for x in range(span - 1)) and lv[0] == lv[span - 1] == 0
    return lv


def rail_posts(span, deck_profile='flat'):
    """x of the railing posts over the clear span. A post stands on the low
    side of every parapet step (it is RAIL_POST_H high, so the rail one row
    up meets it), at each arch's end columns and at its crown (the keystone
    column, both for an even arch), except where that would stand right next
    to a step post. The pier lantern posts sit between them."""
    arches, _ = layout(span)
    lv = deck_levels(span, deck_profile)
    prow = {x: (v + 1) // 2 for x, v in lv.items()}
    steps = {x for x in range(span)
             if any(nx in prow and prow[nx] == prow[x] + 1 for nx in (x - 1, x + 1))}
    xs = set(steps)
    for (a0, a1) in arches:
        for x in (a0, a1, (a0 + a1) // 2, (a0 + a1 + 1) // 2):
            if not (steps & {x - 1, x + 1}):
                xs.add(x)
    return sorted(xs)


def build_bridge(span, deck_w=DECK_W, ground='water', deck_profile='flat', parapet='merlon'):
    assert ground in ('water', 'land')
    assert parapet in ('merlon', 'railing')
    w = World()
    zf, zb = 0, deck_w + 1                 # front and back parapet planes
    dk = DECK_TOP - 1                       # deck block row
    found = -WATER_DEPTH - 1                # foundations reach the bed
    arches, piers = layout(span)
    lv = deck_levels(span, deck_profile)    # deck rise per clear-span x, in half rows

    def row(x):
        """Whole rows of deck rise at x (the full deck block's row is dk + row(x))."""
        return lv[x] // 2

    def prow(x):
        """Parapet rise at x in whole rows: on a slab cell the parapet takes the
        next row up, so it steps once per whole row of the ramp."""
        return (lv[x] + 1) // 2
    x_lo = -ABUT_LEN - ROAD_LEN
    x_hi = span + ABUT_LEN + ROAD_LEN - 1
    z_lo, z_hi = zf - Z_PAD, zb + Z_PAD

    def faces():
        """(face plane z, outward step) for the front and the back face."""
        return ((zf, -1), (zb, +1))

    def zfacing(out):
        return '+z' if out < 0 else '-z'     # tall half of a stair toward the bridge

    # ---------------------------------------------------------------- terrain
    for x in range(x_lo, x_hi + 1):
        d = -x if x < 0 else x - span + 1   # distance onto the bank (>= 1 on a bank)
        for z in range(z_lo, z_hi + 1):
            w.put(x, found - 1, z, 'stone')
            if d >= 1:                       # bank: steps up from the water to the road level
                top = min(dk, -1 + 2 * d)
                for y in range(found, top + 1):
                    w.put(x, y, z, 'stone' if y < top - 2 else 'dirt')
                w.put(x, top, z, 'grass_block')
            elif ground == 'water':
                w.put(x, found, z, 'gravel')
                w.fill(x, found + 1, z, x, -1, z, 'water')
            else:
                w.fill(x, found, z, x, -2, z, 'dirt')
                w.put(x, -1, z, 'grass_block')
    if ground == 'land':
        w.replace('grass_block', 'coarse_dirt', 0.10, seed=3, where=lambda x, y, z: y == -1)

    # ---------------------------------------------------------------- abutments
    for side in (-1, +1):
        xs = [(-1 - i) if side < 0 else (span + i) for i in range(ABUT_LEN)]
        x_span_end, x_land_end = xs[0], xs[-1]
        for x in xs:
            for z in range(zf - ABUT_OUT, zb + ABUT_OUT + 1):
                for y in range(found, dk):
                    w.put(x, y, z, P['base'] if y <= BASE_TOP else P['wall'])
            # outer faces: frame columns at both ends, ledge at deck level
            for zface in (zf - ABUT_OUT, zb + ABUT_OUT):
                for y in range(BASE_TOP + 1, dk):
                    if x in (x_span_end, x_land_end):
                        w.put(x, y, zface, P['frame'])
                w.put(x, dk, zface, P['frame'])
            # landing: wide deck between the gate towers
            for z in range(zf - ABUT_OUT + 1, zb + ABUT_OUT):
                border = z in (zf - ABUT_OUT + 1, zb + ABUT_OUT - 1)
                w.put(x, dk, z, P['structure'] if border else P['path'])
        # face toward the water: frame columns at the corners
        for zface in (zf - ABUT_OUT, zb + ABUT_OUT):
            for y in range(BASE_TOP + 1, dk):
                w.put(x_span_end, y, zface, P['frame'])
        # low parapet along the landing's outer edge, behind the towers
        for x in xs[TOWER_W:]:
            for zface in (zf - ABUT_OUT, zb + ABUT_OUT):
                if parapet == 'merlon':
                    w.put(x, DECK_TOP, zface, P['wall'])
                    continue
                for y in range(DECK_TOP, DECK_TOP + RAIL_CURB):
                    w.put(x, y, zface, P['wall'])
                post = x == x_land_end
                for k in range(RAIL_POST_H if post else 1):
                    w.put(x, DECK_TOP + RAIL_CURB + k, zface, P['post' if post else 'rail'])
        # gate towers on the span end of the landing
        txs = xs[:TOWER_W]
        for (zface, out) in faces():
            tzs = [zface + out * k for k in range(ABUT_OUT + 1)]   # parapet plane outward
            t0 = DECK_TOP
            ledge = t0 + TOWER_BODY
            for x in txs:
                for z in tzs:
                    corner = x in (txs[0], txs[-1]) and z in (tzs[0], tzs[-1])
                    w.put(x, t0, z, P['base'])
                    for y in range(t0 + 1, ledge):
                        w.put(x, y, z, P['frame'] if corner else P['wall'])
                    w.put(x, ledge, z, P['frame'])
                    w.put(x, ledge + 1, z, P['copper'])
                    if corner:
                        w.put(x, ledge + 2, z, P['wall'])
                        # one gold cap per tower, on its outer corner over the span
                        if x == txs[0] and z == tzs[-1]:
                            w.put(x, ledge + 3, z, P['metal'])
                        else:
                            w.put(x, ledge + 3, z, 'polished_deepslate_slab')
            w.put(txs[1], ledge + 2, tzs[1], P['light'])
        # bank road
        for i in range(ROAD_LEN):
            x = (x_land_end - 1 - i) if side < 0 else (x_land_end + 1 + i)
            for z in range(zf + 1, zb):
                w.put(x, dk, z, P['path'])

    # ---------------------------------------------------------------- piers
    for (p0, p1) in piers:
        for x in range(p0, p1 + 1):
            for z in range(zf, zb + 1):
                for y in range(found, dk + row(x)):
                    w.put(x, y, z, P['base'] if y <= BASE_TOP else P['wall'])
            for zface in (zf, zb):
                if x in (p0, p1):
                    for y in range(BASE_TOP + 1, dk + row(x)):
                        w.put(x, y, zface, P['frame'])
        mid = (p0 + p1) // 2
        half = (p1 - p0) // 2
        for (zface, out) in faces():
            if ground == 'water':
                # pointed cutwater: rows narrow by 1 each side per step out
                for k in range(1, half + 2):
                    z = zface + out * k
                    xa, xb = p0 + (k - 1), p1 - (k - 1)
                    for x in range(xa, xb + 1):
                        w.fill(x, found, z, x, CUT_TOP, z, P['base'])
                        if xa == xb:
                            w.put(x, CUT_TOP + 1, z, P['cap'], facing=zfacing(out))
                        elif x == xa:
                            w.put(x, CUT_TOP + 1, z, P['cap'], facing='+x')
                        elif x == xb:
                            w.put(x, CUT_TOP + 1, z, P['cap'], facing='-x')
                        else:
                            w.put(x, CUT_TOP + 1, z, P['structure'])
            else:
                # square buttress footing, same height as the cutwater
                z = zface + out
                for x in range(p0, p1 + 1):
                    w.fill(x, found, z, x, CUT_TOP, z, P['base'])
                    w.put(x, CUT_TOP + 1, z, P['cap'], facing=zfacing(out))
            # lantern post on the parapet over the pier centre
            pt = DECK_TOP + prow(mid)
            if parapet == 'railing':      # the post stands on the curb, its top where the merlon version's is
                for y in range(DECK_TOP + prow(mid) + RAIL_CURB, pt + 1):
                    w.put(mid, y, zface, P['structure'])
            w.put(mid, pt + 1, zface, P['structure'])
            w.put(mid, pt + 2, zface, P['copper'])
            w.put(mid, pt + 3, zface, P['light'])

    # ---------------------------------------------------------------- arches and spandrels
    keystones = []
    for (a0, a1) in arches:
        tops = arch_tops(a1 - a0 + 1)
        n = len(tops)
        for i, t in enumerate(tops):
            x = a0 + i
            dkx = dk + row(x)                      # full deck block row at this x
            nb = [tops[j] for j in (i - 1, i + 1) if 0 <= j < n]
            ring_hi = max([t + 1] + [v for v in nb])     # close vertical steps in the ring
            ring_hi = min(ring_hi, dk - 1)
            is_key = i in ((n - 1) // 2, n // 2)
            for zface, out in faces():
                for y in range(t + 1, ring_hi + 1):
                    w.put(x, y, zface, P['key'] if is_key else P['arch'])
                # recessed spandrel panel above the ring, corbel under the deck ledge
                if ring_hi < dkx - 1:
                    w.put(x, dkx - 1, zface, P['bracket'], half='top', facing=zfacing(out))
                w.put(x, dkx, zface, P['frame'])
            if is_key:
                keystones.append((x, ring_hi, zf))
            # body behind the faces: spandrel fill / barrel vault
            for z in range(zf + 1, zb):
                for y in range(t + 1, dkx):
                    w.put(x, y, z, P['wall'])
    # deck ledge over the piers
    for (p0, p1) in piers:
        for x in range(p0, p1 + 1):
            for zface in (zf, zb):
                w.put(x, dk + row(x), zface, P['frame'])

    # ---------------------------------------------------------------- deck, parapets
    centre = zf + (deck_w + 1) // 2

    def surface(x, z, slab=False):
        if z in (zf + 1, zb - 1):
            return P['structure_slab' if slab else 'structure']
        if z == centre and x % 2 == 0:
            return P['accent_slab' if slab else 'path_accent']
        return P['path_slab' if slab else 'path']

    def parapet_up(x):
        """True if the parapet at x is one row below a neighbour's."""
        return any(nx in lv and prow(nx) == prow(x) + 1 for nx in (x - 1, x + 1))

    posts = set(rail_posts(span, deck_profile))
    for x in range(0, span):
        dkx = dk + row(x)
        for z in range(zf + 1, zb):
            w.put(x, dkx, z, surface(x, z))
            if lv[x] % 2:                           # half-row step: a bottom slab on the full block
                w.put(x, dkx + 1, z, surface(x, z, slab=True), half='bottom')
        # parapet from the deck's top row (it closes the face beside a slab)
        # up to its solid row at DECK_TOP + prow(x), then the merlon row
        pt = DECK_TOP + prow(x)
        if parapet == 'railing':
            # curb from the deck's top row (it closes the face beside a slab) up
            # to RAIL_CURB rows over the parapet level, then a wall-block rail;
            # a post is RAIL_POST_H high, so on the low side of a step it meets
            # the rail one row up and the railing has no gap
            rail = pt + RAIL_CURB
            post = x in posts
            for zface in (zf, zb):
                for y in range(dkx + 1, rail):
                    w.put(x, y, zface, P['wall'])
                for k in range(RAIL_POST_H if post else 1):
                    if w.get(x, rail + k, zface) is None:
                        w.put(x, rail + k, zface, P['post' if post else 'rail'])
            continue
        for zface in (zf, zb):
            for y in range(dkx + 1, pt + PARAPET_H - 1):
                w.put(x, y, zface, P['wall'])
            top = pt + PARAPET_H - 1                # merlon row
            # merlon every other block; on the low side of a parapet step it is
            # always two high, so its solid row meets the higher one next to it
            if (x % 2 == 0 or parapet_up(x)) and w.get(x, top, zface) is None:
                w.put(x, top, zface, P['wall'])
    # centre line continues across the landings
    for x in list(range(-ABUT_LEN, 0)) + list(range(span, span + ABUT_LEN)):
        if x % 2 == 0:
            w.put(x, dk, centre, P['path_accent'])

    w.replace(P['wall'], 'cracked_deepslate_bricks', CRACKED, seed=7)

    info = {
        'span': span, 'deck_w': deck_w, 'ground': ground,
        'arches': arches, 'piers': piers, 'keystones': keystones,
        'zf': zf, 'zb': zb, 'dk': dk,
        'deck_profile': deck_profile,
        'parapet': parapet,
        'rail_posts': rail_posts(span, deck_profile) if parapet == 'railing' else [],
        'half_levels': lv,                                   # deck rise per x in half rows
        'levels': {x: v / 2 for x, v in lv.items()},         # the same in rows (walking surface - DECK_TOP)
        'rise': max(lv.values()) / 2,
        'tower_ledge': DECK_TOP + TOWER_BODY,
        'count': len(w.blocks),
    }
    return w, info
