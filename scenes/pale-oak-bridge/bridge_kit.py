"""Pale oak bridge: role palette and the builder shared by the bridge scenes.

A light masonry arch bridge in the white pale-oak farmhouse palette
(scenes/modular-castle/farmhouse_ranch/cottage_palettes.py, option 'a'): pale
stone arches (polished diorite rings, calcite spandrels), a pale-oak plank deck
with polished-diorite coping, pale-oak fence railings and stripped pale-oak
lantern posts. One arch module repeats: a short crossing is one arch between
the two shore abutments; a long crossing is several arches on piers in the
water. The deck rises gently in one-block steps (stairs on the walkway).

Frame (the repo's, inclusive ranges): x runs along the bridge, left bank to
right bank; y up; z across the deck, z = 0 the front (downstream) face, the
deck on z 0 .. DECK_W-1. x = 0 is the first open cell beside the left
abutment. The bank's walking level is y = 0 (grass at y = -1).

Every number is a PROPOSAL / ESTIMATE for a concept; none was given by the user.
"""

# ---------------------------------------------------------------- role palette
PALETTE = {
    'ring': 'polished_diorite',             # arch ring (voussoir band), pier shafts
    'ring_stair': 'polished_diorite_stairs',  # smooths the arch underside, caps
    'spandrel': 'calcite',                  # white fill between the arch and the deck
    'coping': 'polished_diorite',           # deck edge stones under the railings
    'coping_stair': 'polished_diorite_stairs',
    'deck': 'pale_oak_planks',              # walkway
    'deck_stair': 'pale_oak_stairs',        # walkway steps where the deck rises
    'rail': 'pale_oak_fence',               # railings
    'post': 'stripped_pale_oak_log',        # lantern posts
    'light': 'lantern',
    'footing': 'stone_bricks',              # abutment and pier footings under water
    'bank_top': 'grass_block',
    'bank_soil': 'dirt',
    'bank_rock': 'stone',
    'bed': 'gravel',
    'water': 'water',
}

# ---------------------------------------------------------------- shared dimensions
DECK_W = 5             # ESTIMATE: deck width across z: 3-wide walkway + a coping row each side
APPROACH = 3           # ESTIMATE: deck length on each bank beyond the abutment face
WATER_TOP = -4         # ESTIMATE: top water block; water surface 3 below the bank (y = -3)
WATER_LINE = WATER_TOP + 1   # the water surface (y = -3)
BED = -8               # ESTIMATE: channel bed (gravel) row; water 4 deep
SPRING = -5            # ESTIMATE: arch springing, under water: the ring leaves the water at y = -3
RISE_RATIO = 0.45      # ESTIMATE: arch rise / open span (10..12 -> 5, 14 -> 6)
DECK_END = -1          # ESTIMATE: deck row at the bank (walking level 0 = the bank)
LAND = 4               # ESTIMATE (context): bank shown beyond each approach
BANK_Z = 2             # ESTIMATE (context): bank and water shown beyond each deck face
CUTWATER = 2           # ESTIMATE: how far a pier's pointed cutwater runs out past each face


def arch_rise(span):
    return int(span * RISE_RATIO + 0.5)


def arch_profile(span, rise=None, spring=SPRING):
    """Underside row of the arch ring for each of `span` open cells (a segmental,
    near-elliptical curve; integer rows, lowest at the springing)."""
    rise = arch_rise(span) if rise is None else rise
    out = []
    for i in range(span):
        t = (i + 0.5 - span / 2) / (span / 2)          # -1 .. 1 across the span
        h = rise * max(0.0, 1 - t * t) ** 0.5
        out.append(spring + int(h + 0.5))
    return out


def layout(spans, pier_w):
    """[(kind, x0, x1)] along the bridge: 'arch' runs and 'pier' runs."""
    runs, x = [], 0
    for k, s in enumerate(spans):
        runs.append(('arch', x, x + s - 1))
        x += s
        if k < len(spans) - 1:
            runs.append(('pier', x, x + pier_w - 1))
            x += pier_w
    return runs, x                                     # x = total clear length


def deck_profile(runs, total, camber):
    """Deck row per x from -APPROACH to total-1+APPROACH: at least one row over each
    arch ring, a gentle camber, never dipping toward the middle."""
    xs = list(range(-APPROACH, total + APPROACH))
    need = {x: DECK_END for x in xs}
    for kind, x0, x1 in runs:
        if kind == 'arch':
            for i, yb in enumerate(arch_profile(x1 - x0 + 1)):
                need[x0 + i] = max(need[x0 + i], yb + 1)
    c, a = (total - 1) / 2, total / 2 + APPROACH
    for x in xs:
        t = (x - c) / a
        need[x] = max(need[x], DECK_END + int(round(camber * max(0.0, 1 - t * t))))
    # running max from each end toward the middle: no dips over the piers
    mid = (xs[0] + xs[-1]) / 2
    run = DECK_END
    for x in xs:
        if x <= mid:
            run = max(run, need[x]); need[x] = run
    run = DECK_END
    for x in reversed(xs):
        if x > mid:
            run = max(run, need[x]); need[x] = run
    return need


def terrain(w, total, water=True, p=PALETTE):
    """Banks either side and the channel between them (x 0 .. total-1). Over land the
    channel is a dry grassy hollow at the water surface level instead."""
    z0, z1 = -BANK_Z - CUTWATER, DECK_W - 1 + BANK_Z + CUTWATER
    xa, xb = -APPROACH - LAND, total + APPROACH + LAND - 1
    for x in range(xa, xb + 1):
        bank = x < 0 or x >= total
        if bank:
            w.fill(x, BED, z0, x, -4, z1, p['bank_rock'])
            w.fill(x, -3, z0, x, -2, z1, p['bank_soil'])
            w.fill(x, -1, z0, x, -1, z1, p['bank_top'])
        elif water:
            w.fill(x, BED, z0, x, BED, z1, p['bed'])
            w.fill(x, BED + 1, z0, x, WATER_TOP, z1, p['water'])
        else:
            w.fill(x, BED, z0, x, WATER_TOP - 1, z1, p['bank_soil'])
            w.fill(x, WATER_TOP, z0, x, WATER_TOP, z1, p['bank_top'])


def build_bridge(w, spans, pier_w=3, camber=2, water=True, p=PALETTE):
    """Build the bridge (and its banks) into World `w`. `spans` = open widths of the
    arches, left to right; one span = shore abutments only, more = piers between.
    Returns an info dict for labels and notes."""
    runs, total = layout(spans, pier_w)
    terrain(w, total, water, p)
    deck = deck_profile(runs, total, camber)
    zf, zb = 0, DECK_W - 1

    # ---- abutments: solid pale stone behind each bank face, on a footing
    for xa, xb in ((-APPROACH, -1), (total, total + APPROACH - 1)):
        w.fill(xa, BED, 0, xb, WATER_TOP, zb, p['footing'])
        for x in range(xa, xb + 1):
            w.fill(x, WATER_LINE, 0, x, deck[x] - 1, zb, p['spandrel'])
        face = -1 if xa < 0 else total
        # the face course toward the water in the ring stone
        w.fill(face, WATER_LINE, 0, face, -2, zb, p['ring'])

    # ---- arches and piers
    crowns, piers = [], []
    for kind, x0, x1 in runs:
        if kind == 'arch':
            prof = arch_profile(x1 - x0 + 1)
            for i, yb in enumerate(prof):
                x = x0 + i
                w.fill(x, yb, 0, x, yb, zb, p['ring'])
                if deck[x] - 1 > yb:
                    w.fill(x, yb + 1, 0, x, deck[x] - 1, zb, p['spandrel'])
            # smooth each step of the underside with an upside-down stair
            for i in range(len(prof) - 1):
                a, b = prof[i], prof[i + 1]
                if b == a + 1:
                    w.fill(x0 + i + 1, a, 0, x0 + i + 1, a, zb, p['ring_stair'],
                           half='top', facing='-x')
                elif a == b + 1:
                    w.fill(x0 + i, b, 0, x0 + i, b, zb, p['ring_stair'],
                           half='top', facing='+x')
            crowns.append(((x0 + x1 + 1) / 2, max(prof)))     # (crown x, ring underside)
        else:
            piers.append((x0, x1))
            w.fill(x0, BED, 0, x1, BED + 1, zb, p['footing'])
            w.fill(x0, BED + 2, 0, x1, WATER_LINE, zb, p['ring'])
            for x in range(x0, x1 + 1):
                w.fill(x, WATER_LINE + 1, 0, x, deck[x] - 1, zb, p['spandrel'])
            # pointed cutwaters both faces, capped with stairs just above the water
            mx = x0 + (x1 - x0) // 2
            for side in (-1, 1):
                z1 = -1 if side < 0 else DECK_W
                z2 = -2 if side < 0 else DECK_W + 1
                out = '+z' if side < 0 else '-z'          # cap stairs rise toward the face
                w.fill(x0, BED, z1, x1, WATER_TOP, z1, p['ring'])
                w.fill(mx, BED, z2, mx, WATER_TOP, z2, p['ring'])
                w.put(mx, WATER_LINE, z2, p['ring_stair'], facing=out)
                for x in range(x0, x1 + 1):
                    w.put(x, WATER_LINE, z1, p['ring_stair'], facing=out)
                # a slim pilaster up the face over the cutwater to the coping
                w.fill(mx, WATER_LINE, z1, mx, deck[mx] - 1, z1, p['ring'])
                w.put(mx, deck[mx], z1, p['coping_stair'], half='bottom', facing=out)

    # ---- deck: coping edges, walkway, steps
    xs = sorted(deck)
    for x in xs:
        y = deck[x]
        w.put(x, y, zf, p['coping']); w.put(x, y, zb, p['coping'])
        w.fill(x, y, 1, x, y, zb - 1, p['deck'])
    for i in range(len(xs) - 1):
        a, b = xs[i], xs[i + 1]
        if deck[b] == deck[a] + 1:
            w.fill(a, deck[a] + 1, 1, a, deck[a] + 1, zb - 1, p['deck_stair'], facing='+x')
        elif deck[a] == deck[b] + 1:
            w.fill(b, deck[b] + 1, 1, b, deck[b] + 1, zb - 1, p['deck_stair'], facing='-x')

    # ---- railings: fence on the coping, two high on the low side of each step
    for x in xs:
        for z in (zf, zb):
            w.put(x, deck[x] + 1, z, p['rail'])
    for i in range(len(xs) - 1):
        a, b = xs[i], xs[i + 1]
        lo = a if deck[b] > deck[a] else b if deck[a] > deck[b] else None
        if lo is not None:
            for z in (zf, zb):
                w.put(lo, deck[lo] + 2, z, p['rail'])

    # ---- lantern posts: the two bridge ends and over each pier
    post_xs = [xs[0], xs[-1]] + [x0 + (x1 - x0) // 2 for x0, x1 in piers]
    for x in post_xs:
        for z in (zf, zb):
            w.put(x, deck[x] + 1, z, p['post'])
            w.put(x, deck[x] + 2, z, p['light'])

    return dict(runs=runs, total=total, deck=deck, crowns=crowns, piers=piers,
                posts=sorted(set(post_xs)), length=len(xs), spans=list(spans),
                pier_w=pier_w, x0=xs[0], x1=xs[-1])
