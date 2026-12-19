"""Ward stone bridge: the build itself (constants + build functions).

A standalone stone bridge in the modular castle's ward stone style (the
`greymantle` style: weathered stone bricks, polished diorite accent, deepslate
brick second accent, chiseled keystones, cobblestone foot). Two spans:

    short  one segmental arch on shore abutments, no piers
    long   three arches on two river piers with pointed cutwaters, a lantern
           refuge in the parapet over each pier

Deck: flat at walking level y=69 by default (DECK_STYLE), or stepped
(build(..., deck='stepped')): the walk climbs in half-block slab steps (a row of
bottom slabs, then a full block, then a slab, ...) from the banks to
STEP_RISE_SHORT / STEP_RISE_LONG over the crown, the parapet and cornice step
with it one full block at a time, and the arches rise with the deck.

Post grid (an option, build(..., grid=True)): the approved bridge unchanged, plus a
gatepost in the parapet line on both faces at every world x ending in 0 or 5 and a
lantern on those ending in 0 (USER), shared with the path's edging G (post_grid.py).

Frame (the repo's): x runs along the bridge, left bank -> right bank, seen
from downstream; y is up; z runs INTO the build across the deck, z = 0 the
downstream (front) face, negative z downstream of the bridge. The clear river
channel is x = 0 .. SPAN-1; the abutments and their wingwalls run back into the
banks from x = -1 and x = SPAN.

Materials come from scenes/greymantle/styles/greymantle.json through the
castlekit Roles resolver, Canvas and parts (parts.parapet is the curtain wall's
crenellated parapet). Terrain roles are added as overrides here; nothing in the
castle folder changes.

Every number is a named constant. Source tags:
    COUNT     derived from other constants
    ESTIMATE  a design proposal (change freely; the build re-derives from it)
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CASTLE = os.path.dirname(os.path.dirname(HERE))          # scenes/greymantle
sys.path.insert(0, CASTLE)
sys.path.insert(0, os.path.dirname(os.path.dirname(CASTLE)))

from blockrender import World                        # noqa: E402
from castlekit import Style, Canvas, parts as P      # noqa: E402
import post_grid as G                                # noqa: E402

# ---------------------------------------------------------------- the site
WATER_SURFACE = 63      # ESTIMATE: water's top face at y=63 (vanilla sea level); top water blocks y=62
WATER_DEPTH = 3         # ESTIMATE: water blocks deep in the channel
SEABED = WATER_SURFACE - WATER_DEPTH - 1   # COUNT: y of the gravel bed (59)
DECK_HEIGHT = 6         # ESTIMATE: deck walking level above the water surface
DECK_TOP = WATER_SURFACE + DECK_HEIGHT     # COUNT: walking level y=69, paving blocks at y=68
BANK_TOP = DECK_TOP     # ESTIMATE: the banks' walking level, flush with the deck (no ramps)
APPROACH = BANK_TOP - WATER_SURFACE        # COUNT: 6; the banks slope 1:1, so the
                                           # wingwalls run 6 blocks back into each bank
REACH = 9               # ESTIMATE: river / banks shown upstream and downstream of the deck
BANK_EXTRA = 4          # ESTIMATE: bank top shown beyond each wing end

# ---------------------------------------------------------------- deck and parapet
DECK_W = 5              # ESTIMATE: overall width, z 0..4 (as concept 4's BRIDGE_W)
WALK_W = DECK_W - 2     # COUNT: 3 wide walk between the parapets (z 1..3): a cart or two people
PARAPET_PHASE = None    # COUNT (None): merlon phase chosen so both ends are merlons
POST_H = 2              # ESTIMATE: lantern post rows above the deck (wall, diorite), lantern on top
END_POST_H = 3          # ESTIMATE: taller bank-end gateposts (cobble, wall, diorite), lantern on top
GRID = False            # USER (option): build(..., grid=True) adds the 5/10 post grid to the
                        # approved crenellated parapet: a post on both faces at every world x
                        # ending in 0 or 5 ("posts on the bridge to align on the divisible by
                        # 5 coordinates"), built as the bank-end gatepost (cobblestone, stone
                        # brick, polished diorite; post_grid.GATEPOST), with a lantern on top
                        # where x ends in 0 ("lights to be on posts divisible by 10"). The post
                        # takes the place of that column's merlon or crenel; everything else
                        # (length, gateposts, refuges) is the approved bridge. Needs the
                        # bridge's world placement: build(..., origin=(X0, 0, Z0)), x along
                        # world x (east), z = Z0 the -z (north) face. See grid_origin().
GRID_LIGHTS = 'alternate'   # ESTIMATE: which face of a 10-line gets the lantern: 'alternate'
                        # = one face, north when the tens digit is even, south when odd (the
                        # path's rule, post_grid.light_side); 'both' = both faces. The
                        # bank-end gateposts are always lit both sides (approved)
PARAPET = 'crenel'      # ESTIMATE: 'crenel' = the curtain wall's crenellated parapet (approved,
                        # the default); 'deepslate_posts' = the rejected post-and-wall parapet,
                        # kept as an option only: a low stone-brick wall with diorite slab
                        # coping, a deepslate-brick post on every world x ending in 0 or 5, a
                        # lantern on those ending in 0, no gateposts; its deck runs on to the
                        # next 5-line beyond each wing end (up to 4 columns). Not the design

# ---------------------------------------------------------------- deck style
DECK_STYLE = 'flat'     # ESTIMATE (proposal): 'flat' = walking level y=69 end to end (the default);
                        # 'stepped' = the walk climbs in half-block slab steps (stone-brick slabs,
                        # andesite slabs at the kerbs) from the banks to a level over the crown;
                        # pass build(..., deck='stepped'). USER: all bridge slopes are slabs, not stairs
STEP_RISE_SHORT = 2     # ESTIMATE: stepped deck, short span: +2 over the arch (walking level y=71)
STEP_RISE_LONG = 3      # ESTIMATE: stepped deck, long span: +3 over the centre arch and both
                        # piers (y=72), +2 over each side arch's crown (+1 to +2.5 along it)
STEP_LANDING = 2        # ESTIMATE: level columns at each bank end (gatepost row + one) before the
                        # parabolic hump starts; its first half-step rounds to 0, so the first
                        # slab sits on the 4th column in from each end
STEP_SPANDREL = 1       # ESTIMATE: an arch under a raised deck rises by (deck level at its crown
                        # - STEP_SPANDREL), so its spandrel is this many courses thicker than flat

# ---------------------------------------------------------------- arches
SPRING = WATER_SURFACE  # COUNT: arches spring at the waterline (first open row y=63)
ARCH_RISE = 4           # ESTIMATE: open rows at the crown; every arch has the same crown, so
                        # the soffit crown block is at y=67 and the deck slab is 2 thick there
SHORT_SPAN = 9          # ESTIMATE: short span clear width (abutment face to face), no piers
LONG_ARCHES = (9, 11, 9)   # ESTIMATE: long span clear arch widths, left to right
PIER_T = 3              # ESTIMATE: pier thickness along the bridge
LONG_SPAN = sum(LONG_ARCHES) + PIER_T * (len(LONG_ARCHES) - 1)   # COUNT: 35 between abutments

# ---------------------------------------------------------------- piers
NOSE = 2                # ESTIMATE: cutwater nose length beyond each face (z -1, -2 / z 5, 6)
CUTWATER_TOP = WATER_SURFACE + 2   # ESTIMATE: y of the sloped deepslate-brick cap on the nose tip
REFUGE = True           # ESTIMATE (proposal): the pier's first nose row rises to the deck as a
                        # pilaster and the parapet steps out over it (a refuge with a lantern)

# ---------------------------------------------------------------- dry crossing (same short span)
ROAD_W = 3              # ESTIMATE: road under the arch in the dry-gully version
GULLY_FLOOR = WATER_SURFACE - 1   # COUNT: the gully floor's top block sits where the water was

ROLES = {                # ESTIMATE: terrain and deck roles added to the greymantle style
    'soil': 'dirt', 'rock': 'stone', 'bed': 'gravel', 'grass': 'grass_block',
    'road': 'dirt_path', 'deck_kerb': 'polished_andesite',
    'deck_slab': 'stone_brick_slab', 'deck_kerb_slab': 'polished_andesite_slab',
}


def roles():
    st = Style('greymantle')
    return st, st.roles('light', overrides=ROLES)


# ---------------------------------------------------------------- geometry
def arch_profile(n, rise=ARCH_RISE):
    """Open rows above SPRING for each of n columns of a segmental arch:
    the circle through both springing edges and the crown, sampled at the
    column centres and rounded (at least 1)."""
    a = n / 2
    r = (a * a + rise * rise) / (2 * rise)
    yc = rise - r
    out = []
    for i in range(n):
        dx = i + 0.5 - a
        out.append(max(1, min(rise, round(yc + math.sqrt(max(0.0, r * r - dx * dx))))))
    return out


def layout(arches, pier_t=PIER_T):
    """[(x0, x1)] of the arches and of the piers between them."""
    spans, piers, x = [], [], 0
    for k, n in enumerate(arches):
        spans.append((x, x + n - 1))
        x += n
        if k < len(arches) - 1:
            piers.append((x, x + pier_t - 1))
            x += pier_t
    return spans, piers, x


def step_rise(arches):
    """The stepped deck's rise for a bridge of these arches (short or long span)."""
    return STEP_RISE_SHORT if len(arches) == 1 else STEP_RISE_LONG


def deck_levels(span, piers, deck=DECK_STYLE, rise=None):
    """Walking level above DECK_TOP in HALF blocks for each deck column x (wing
    end to wing end): even = a full-block column, odd = a bottom slab on top.
    'flat': 0 everywhere. 'stepped': a parabolic hump of `rise` blocks between
    STEP_LANDING level columns at each bank end, rounded to half blocks, level
    across each pier at a whole block (for the refuge), never more than one
    half-step between neighbours and never dipping toward the middle."""
    xa, xb = -APPROACH, span + APPROACH - 1
    lv = {x: 0 for x in range(xa, xb + 1)}
    if deck == 'flat':
        return lv
    if deck != 'stepped':
        raise ValueError(f'deck must be "flat" or "stepped", not {deck!r}')
    lo, hi = xa + STEP_LANDING - 0.5, xb - STEP_LANDING + 0.5
    c, a = (lo + hi) / 2, (hi - lo) / 2
    for x in lv:
        t = min(1.0, abs(x - c) / a)
        lv[x] = int(2 * rise * (1 - t * t) + 0.5)
    for (p0, p1) in piers:                     # a refuge needs a level, full-block pier top
        top = max(lv[x] for x in range(p0, p1 + 1))
        top += top % 2
        for x in range(p0, p1 + 1):
            lv[x] = top
    changed = True                             # at most one half-step between neighbours
    while changed:
        changed = False
        for x in lv:
            for n in (x - 1, x + 1):
                if n in lv and lv[x] < lv[n] - 1:
                    lv[x], changed = lv[n] - 1, True
    xs = sorted(lv)                            # running max from each end: no dips
    mid = (xa + xb) / 2
    for seq in ([x for x in xs if x <= mid], [x for x in reversed(xs) if x > mid]):
        run = 0
        for x in seq:
            run = max(run, lv[x])
            lv[x] = run
    return lv


def bank_top(d):
    """Top block y of the natural bank d columns back from the water's edge."""
    return min(WATER_SURFACE - 1 + d, BANK_TOP - 1)


# ---------------------------------------------------------------- terrain
def terrain(c, span, dry=False, ext=(0, 0)):
    """River (or dry gully) between x 0..span-1, sloped banks either side; ext: extra
    bank columns shown at the (left, right) end (the deepslate-posts option's run-on)."""
    x0, x1 = -APPROACH - BANK_EXTRA - ext[0], span + APPROACH + BANK_EXTRA - 1 + ext[1]
    z0, z1 = -REACH, DECK_W - 1 + REACH
    road = range((span - ROAD_W) // 2, (span - ROAD_W) // 2 + ROAD_W)
    for x in range(x0, x1 + 1):
        d = -1 - x if x < 0 else x - span if x >= span else None
        for z in range(z0, z1 + 1):
            if d is None:                      # channel
                if dry:
                    for y in range(SEABED, GULLY_FLOOR):
                        c.put(x, y, z, 'soil')
                    c.put(x, GULLY_FLOOR, z, 'road' if x in road else 'grass')
                else:
                    c.put(x, SEABED, z, 'bed')
                    for y in range(SEABED + 1, WATER_SURFACE):
                        c.put(x, y, z, 'water')
                continue
            top = bank_top(d)
            for y in range(SEABED, top + 1):
                c.put(x, y, z, 'grass' if y == top else 'soil' if y >= top - 2 else 'rock')
    return x0, x1, z0, z1


# ---------------------------------------------------------------- the bridge
def _zface(side, k=0):
    """z of the row k blocks out from the front (side -1) or back (+1) face."""
    return -k if side < 0 else DECK_W - 1 + k


def _in(side):
    return '+z' if side < 0 else '-z'


def _post(c, x, z, y=DECK_TOP):
    """Pier lantern post on walking level y: POST_H rows (stone brick, diorite
    on top), lantern above."""
    c.fill(x, y, z, x, y + POST_H - 2, z, 'wall')
    c.put(x, y + POST_H - 1, z, 'accent_a')
    c.put(x, y + POST_H, z, 'lantern')


def grid_origin(arches, near=0, end='west'):
    """The world x0 (of bridge x = 0) at or after `near` that puts the `end` wing end
    ('west' = bridge x -APPROACH, 'east' = the other) on a world 10-line, the approved
    length unchanged. The short span (21 long) then has both ends on 10-lines; the long
    span (47 long) has the other end one block past a 5-line."""
    span = layout(arches)[2]
    off = -APPROACH if end == 'west' else span + APPROACH - 1
    return near + (-(near + off)) % G.LIGHT_EVERY


def run_on(span, gx):
    """The deepslate-posts parapet's deck run-on (left, right): columns added beyond each wing
    end so that both ends land on a world 5-line; gx is the world x of bridge x = 0."""
    xa, xb = -APPROACH, span + APPROACH - 1
    return (xa + gx) % G.POST_EVERY, (-(xb + gx)) % G.POST_EVERY


def build_bridge(c, arches, dry=False, deck=DECK_STYLE, rise=None, parapet=PARAPET,
                 grid=GRID, grid_lights=GRID_LIGHTS):
    """One bridge on Canvas c. arches: clear widths, left to right; deck: 'flat'
    or 'stepped' (rise: the stepped deck's rise in blocks, default
    step_rise(arches)). Returns info for labels: spans, piers, span, profiles,
    arch rises, per x the full-block level `walk` (paving at walk-1), `slab`
    (a bottom slab on top) and `level` (the walking surface, walk + 0.5 on a
    slab), the parapet base, post positions. parapet: 'crenel' (approved) or
    'deepslate_posts' (the rejected option); grid: the 5/10 post grid on the crenellated
    parapet (GRID); info['grid_posts'] lists the grid's posts [(x, z, y, lit)]."""
    if parapet not in ('crenel', 'deepslate_posts'):
        raise ValueError(f'parapet must be "crenel" or "deepslate_posts", not {parapet!r}')
    if grid and parapet != 'crenel':
        raise ValueError('grid=True is the crenellated parapet\'s option')
    spans, piers, span = layout(arches)
    xa, xb = -APPROACH, span + APPROACH - 1          # wing ends, deck x range
    body = range(0, DECK_W)
    lv = deck_levels(span, piers, deck, step_rise(arches) if rise is None else rise)
    gx = c.pos(0, 0, 0)[0]                           # world x of bridge x = 0
    if parapet == 'deepslate_posts' or grid:
        assert not c.rotate and not c.axes, 'the post grid needs x along world x'
    if parapet == 'deepslate_posts':
        ea, eb = run_on(span, gx)                    # deck runs on to the next 5-lines
        xa, xb = xa - ea, xb + eb
        for x in range(xa, xb + 1):
            lv.setdefault(x, 0)                      # level with the bank
    walk = {x: DECK_TOP + v // 2 for x, v in lv.items()}   # full-block level (paving at walk-1)
    slab = {x: v % 2 == 1 for x, v in lv.items()}          # a bottom slab on top of the paving
    level = {x: walk[x] + (0.5 if slab[x] else 0) for x in walk}   # the walking surface
    para = dict(walk)                                      # parapet base: steps per full block
    for x in lv:
        if x + 1 in lv:
            assert abs(lv[x + 1] - lv[x]) <= 1, 'deck steps must be half a block'

    # solid masonry: abutments + wingwalls + spandrels + piers, waterline to deck
    # (under the arches only from the springing line up, so the water or the
    # gully floor runs on underneath)
    under = {x for (s0, s1) in spans for x in range(s0, s1 + 1)}
    for x in range(xa, xb + 1):
        for z in body:
            c.fill(x, SPRING if x in under else SEABED + 1, z, x, walk[x] - 2, z, 'wall')
    # cut the arches; under a raised deck an arch rises with it (STEP_SPANDREL)
    profiles, rises = [], []
    for (s0, s1) in spans:
        crown = min(lv[s0 + (s1 - s0) // 2], lv[s0 + (s1 - s0 + 1) // 2]) // 2
        rises.append(ARCH_RISE + max(0, crown - STEP_SPANDREL))
        prof = arch_profile(s1 - s0 + 1, rises[-1])
        profiles.append(prof)
        for i, h in enumerate(prof):
            assert SPRING + h <= walk[s0 + i] - 2, 'arch ring would cut the deck'
            c.clear(s0 + i, SPRING, 0, s0 + i, SPRING + h - 1, DECK_W - 1)
    # pier cutwaters (both faces): row 1 full width, row 2 the tip
    for (p0, p1) in piers:
        pm = (p0 + p1) // 2
        for side in (-1, 1):
            z1, z2 = _zface(side, 1), _zface(side, 2)
            top1 = walk[pm] - 2 if REFUGE else CUTWATER_TOP
            for x in range(p0, p1 + 1):
                c.fill(x, SEABED + 1, z1, x, top1, z1, 'wall')
            c.fill(pm, SEABED + 1, z2, pm, CUTWATER_TOP - 1, z2, 'wall')
            # sloped caps: the tip, and the shoulders of row 1 when it stops low
            c.put(pm, CUTWATER_TOP, z2, 'accent_b_stairs', facing=_in(side))
            for x in (p0, p1):
                c.put(x, CUTWATER_TOP - 1, z2, 'accent_b_stairs', facing=_in(side))
            if not REFUGE:
                for x in range(p0, p1 + 1):
                    c.put(x, CUTWATER_TOP + 1, z1, 'accent_b_stairs', facing=_in(side))
    # weather this bridge's plain masonry (not the terrain, not another bridge)
    _weather(c, xa, xb, piers, max(walk.values()))
    # cobblestone foot where the wingwall faces meet the bank slope
    for x in list(range(xa, 0)) + list(range(span, xb + 1)):
        d = -1 - x if x < 0 else x - span
        y = (GULLY_FLOOR if dry else bank_top(d)) + 1
        if y <= DECK_TOP - 3:
            for side in (-1, 1):
                c.put(x, y, _zface(side), 'base')

    # arch rings on the faces, keystones, springers; soffit smoothing stairs
    for (s0, s1), prof in zip(spans, profiles):
        n = s1 - s0 + 1
        top = {s0 + i: SPRING + h for i, h in enumerate(prof)}   # first solid row per column
        mid = sorted({s0 + (n - 1) // 2, s0 + n // 2})
        for z in body:
            face = z in (0, DECK_W - 1)
            for x in range(s0, s1 + 1):
                if face:                                   # voussoir ring
                    c.put(x, top[x], z, 'feature' if x in mid else 'accent_a')
                # step stairs: in the higher column's top open cell
                for nb, toward in ((x - 1, '-x'), (x + 1, '+x')):
                    if nb in top and top[nb] < top[x]:
                        for y in range(top[nb], top[x]):
                            if face:
                                c.put(nb, y, z, 'accent_a')
                        c.put(x, top[x] - 1, z, 'accent_a_stairs' if face else 'trim_stairs',
                              facing=toward, half='top')
            if face:
                # ring up the jambs where the edge columns meet the abutment/pier
                for x, nb in ((s0, s0 - 1), (s1, s1 + 1)):
                    for y in range(SPRING, top[x] + 1):
                        c.put(nb, y, z, 'accent_a')
                    if top[x] - SPRING >= 2:            # springer in the corner
                        c.put(x, top[x] - 1, z, 'accent_b_stairs',
                              facing='-x' if x == s0 else '+x', half='top')

    # deck: paving, andesite kerbs along the parapets
    kerb = (1, DECK_W - 2)
    for x in range(xa, xb + 1):
        for z in range(1, DECK_W - 1):
            c.put(x, walk[x] - 1, z, 'deck_kerb' if z in kerb else 'pave')
    # half-steps: a row of bottom slabs across the walk on each odd column (andesite kerbs)
    for x in range(xa, xb + 1):
        if slab[x]:
            for z in range(1, DECK_W - 1):
                c.put(x, walk[x], z, 'deck_kerb_slab' if z in kerb else 'deck_slab', half='bottom')
    # cornice: upside-down trim stairs one out from each face on the deck row, under the
    # parapet (one row above the arch crowns, so the keystones stay in view)
    for side in (-1, 1):
        zc = _zface(side, 1)
        for x in range(xa, xb + 1):
            c.put(x, walk[x] - 1, _zface(side), 'wall')
            if c.get(x, walk[x] - 1, zc) is None:
                c.put(x, walk[x] - 1, zc, 'trim_stairs', facing=_in(side), half='top')
    # crenellated parapet (the curtain wall's), both faces; on a stepped deck one
    # run per full-block level (beside a slab it starts at the slab's base), the
    # merlon rhythm kept across the steps
    if parapet == 'deepslate_posts':
        posts, gposts = _deepslate_parapet(c, xa, xb, piers, walk, para, gx)
    else:
        posts, gposts = _crenel_parapet(c, xa, xb, piers, walk, para), []
        if grid:
            gposts = _grid_posts(c, xa, xb, piers, walk, gx, grid_lights)
    return dict(spans=spans, piers=piers, span=span, profiles=profiles, rises=rises,
                posts=posts, wing=(xa, xb), deck=deck, walk=walk, slab=slab, level=level,
                parapet=para, style=parapet, grid=bool(grid), grid_posts=gposts, gx=gx)


def _crenel_parapet(c, xa, xb, piers, walk, para):
    """The curtain wall's crenellated parapet on both faces, bank-end gateposts and the
    pier refuges with their lantern posts. Returns the posts [(x, z, height)]."""
    phase = (-xa) % 2 if PARAPET_PHASE is None else PARAPET_PHASE
    runs, x0 = [], xa
    for x in range(xa, xb + 1):
        if x == xb or para[x + 1] != para[x]:
            runs.append((range(x0, x + 1), para[x]))
            x0 = x + 1
    posts = []
    for side in (-1, 1):
        zf = _zface(side)
        for xs, y in runs:
            P.parapet(c, xs, y, zf, phase=phase)
        # bank-end gateposts with lanterns
        for x in (xa, xb):
            _gatepost(c, x, walk[x], zf, lit=True)
            posts.append((x, zf, END_POST_H))
        # refuges over the piers (the deck is level across each pier)
        for (p0, p1) in piers:
            pm = (p0 + p1) // 2
            y = walk[pm]
            if not REFUGE:
                c.clear(pm, y, zf, pm, y + 2, zf)
                _post(c, pm, zf, y)
                posts.append((pm, zf, POST_H))
                continue
            z1 = _zface(side, 1)
            for x in range(p0, p1 + 1):
                c.clear(x, y, zf, x, y + 2, zf)
                c.put(x, y - 1, zf, 'deck_kerb')
                c.put(x, y - 1, z1, 'wall')
            c.clear(p0, y - 2, z1, p1, y - 2, z1)
            c.fill(p0, y - 2, z1, p1, y - 2, z1, 'wall')
            for x in (p0, p1):
                c.put(x, y, z1, 'wall')
                c.put(x, y + 1, z1, 'accent_a_slab')
            _post(c, pm, z1, y)
            posts.append((pm, z1, POST_H))
            # corbels under the refuge's outer edge
            z2 = _zface(side, 2)
            for x in range(p0, p1 + 1):
                if c.get(x, y - 2, z2) is None:
                    c.put(x, y - 2, z2, 'trim_stairs', facing=_in(side), half='top')
    return posts


def _gatepost(c, x, y, z, lit=True):
    """The bank-end gatepost on walking level y: cobblestone, END_POST_H - 2 rows of
    stone brick, polished diorite, a lantern on top when lit."""
    c.clear(x, y, z, x, y + 3, z)
    c.put(x, y, z, 'base')
    c.fill(x, y + 1, z, x, y + END_POST_H - 2, z, 'wall')
    c.put(x, y + END_POST_H - 1, z, 'accent_a')
    if lit:
        c.put(x, y + END_POST_H, z, 'lantern')


def grid_lit(wx, side, end, lights=GRID_LIGHTS):
    """Whether the grid post on world x wx on face side (-1 north, +1 south) carries a
    lantern: only on a 10-line; at a bank end (a gatepost) always."""
    if end:
        return True
    if not G.on_light_line(wx):
        return False
    return lights == 'both' or G.light_side(wx) == side


def _grid_posts(c, xa, xb, piers, walk, gx, lights):
    """The 5/10 post grid on the approved crenellated parapet: a gatepost (no lantern off
    the 10-lines) on both faces at every world x ending in 0 or 5, taking that column's
    merlon or crenel. In a refuge bay the parapet line is the bay's outer row: a grid
    post there replaces the bay's corner pier, and where the refuge's own lantern post
    stands on the line it counts as the grid post (unchanged). A bank-end gatepost on a
    line is the grid post. Returns [(x, z, y, lit)]."""
    bay = {}
    if REFUGE:
        for (p0, p1) in piers:
            for x in range(p0, p1 + 1):
                bay[x] = (p0 + p1) // 2
    out = []
    for side in (-1, 1):
        for x in range(xa, xb + 1):
            wx = x + gx
            if not G.on_post_line(wx):
                continue
            end = x in (xa, xb)
            y = walk[x]
            z = _zface(side, 1 if x in bay else 0)
            lit = grid_lit(wx, side, end, lights)
            if end or bay.get(x) == x:            # the gatepost / the refuge post already
                out.append((x, z, y, c.get(x, y + (END_POST_H if end else POST_H), z) is not None))
                continue
            if x in bay:
                c.clear(x, y, z, x, y + 2, z)      # the bay's corner pier
            _gatepost(c, x, y, z, lit)
            out.append((x, z, y, lit))
    return out


def _refuge(c, side, p0, p1, y):
    """The refuge bay over a pier (the deck is level across it): the face row opened,
    the deck carried out one row on the pilaster, corbels under its outer edge."""
    zf, z1, z2 = _zface(side), _zface(side, 1), _zface(side, 2)
    for x in range(p0, p1 + 1):
        c.clear(x, y, zf, x, y + 2, zf)
        c.put(x, y - 1, zf, 'deck_kerb')
        c.put(x, y - 1, z1, 'wall')
    c.clear(p0, y - 2, z1, p1, y - 2, z1)
    c.fill(p0, y - 2, z1, p1, y - 2, z1, 'wall')
    for x in range(p0, p1 + 1):
        if c.get(x, y - 2, z2) is None:
            c.put(x, y - 2, z2, 'trim_stairs', facing=_in(side), half='top')


def _deepslate_parapet(c, xa, xb, piers, walk, para, gx):
    """The rejected deepslate-posts parapet (an option, not the design) on both faces: a low stone-brick wall with a
    diorite slab coping, a deepslate-brick post on every world x ending in 0 or 5 and a
    lantern on the posts ending in 0, on the side light_side gives (both sides at a
    bridge end). Over each pier the refuge bay keeps its shape; its outer row carries
    the wall and whichever grid posts fall on it. Returns (posts, grid): posts as the
    crenellated parapet's [(x, z, height)] for the lit ones, grid [(x, z, y, lit)]."""
    refuge_x = {}
    if REFUGE:
        for (p0, p1) in piers:
            for x in range(p0, p1 + 1):
                refuge_x[x] = (p0, p1)
    posts, grid = [], []
    for side in (-1, 1):
        if REFUGE:
            for (p0, p1) in piers:
                _refuge(c, side, p0, p1, walk[(p0 + p1) // 2])
        for x in range(xa, xb + 1):
            z = _zface(side, 1 if x in refuge_x else 0)
            y = para[x]
            c.put(x, y, z, 'wall')
            c.put(x, y + 1, z, 'accent_a_slab', half='bottom')
            wx = x + gx
            if not G.on_post_line(wx):
                continue
            lit = G.on_light_line(wx) and (x in (xa, xb) or G.light_side(wx) == side)
            c.clear(x, y, z, x, y + G.DEEPSLATE_POST_H + 1, z)
            G.put_deepslate_post(c.put_block, x, y, z, lit)
            grid.append((x, z, y, lit))
            if lit:
                posts.append((x, z, G.DEEPSLATE_POST_H + 1))
    return posts, grid


def _weather(c, xa, xb, piers, ytop=DECK_TOP):
    """The style's weathering mix (stone / cracked / mossy bricks) on this
    bridge's own masonry only, by a fixed hash of the design position."""
    style = Style('greymantle')
    tmp = World()
    zs = range(-NOSE, DECK_W + NOSE)
    for x in range(xa, xb + 1):
        for y in range(SEABED + 1, ytop):
            for z in zs:
                b = c.get(x, y, z)
                if b is not None:
                    tmp.blocks[(x, y, z)] = b
    style.weather(tmp)
    for (x, y, z), b in tmp.blocks.items():
        c.put_block(x, y, z, b.name, **b.props)


def build(arches, dry=False, origin=(0, 0, 0), world=None, deck=DECK_STYLE, rise=None,
          parapet=PARAPET, grid=GRID, grid_lights=GRID_LIGHTS, terrain_on=True):
    """World with terrain and one bridge. deck: 'flat' (DECK_STYLE's default) or
    'stepped'; rise overrides the stepped deck's STEP_RISE_*; parapet: 'crenel'
    (approved) or 'deepslate_posts' (the rejected option); grid: the 5/10 post grid on
    the crenellated parapet (GRID). The grid follows world x, so origin matters:
    origin[0] is the world x of the first clear column (grid_origin() picks one). terrain_on=False leaves the
    river and banks to the caller. Returns (world, info)."""
    _, R = roles()
    w = world if world is not None else World()
    c = Canvas(w, origin=origin, roles=R)
    span = layout(arches)[2]
    ext = run_on(span, origin[0]) if parapet == 'deepslate_posts' else (0, 0)
    box = terrain(c, span, dry=dry, ext=ext) if terrain_on else None
    info = build_bridge(c, arches, dry=dry, deck=deck, rise=rise, parapet=parapet, grid=grid,
                        grid_lights=grid_lights)
    info['box'] = box
    info['origin'] = origin
    return w, info
