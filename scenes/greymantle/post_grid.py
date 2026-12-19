"""Greymantle post grid: the shared post rule of the ward stone bridge (bridges/ward-stone,
build(..., grid=True)) and the path's bridge-matched edging (path/, edging 'matched',
option G).

USER (Derek, Dec 2026): "I want to make a bridge and path that have the same style. I
also want the posts on the bridge to align on the divisible by 5 coordinates and the
lights to be on posts divisible by 10 coordinates. I don't want fences on the side of
the path because we couldn't jump over it. But we could use a similar material like
stone at ground level to keep the pattern and style consistent."
USER (Derek): "The old bridge design was approved": the grid is added to the approved
crenellated bridge; it does not replace it.

The rule, in world (in-game) coordinates, measured along the direction of travel (x on
a run heading east-west or at 45 degrees, z on a run heading north-south):

- every line ending in 0 or 5 (POST_EVERY): a post in the bridge's parapet line on both
  faces, and a flush MARK block in the path's border (ground level, nothing raised);
- every line ending in 0 (LIGHT_EVERY): a lantern on the post. On the bridge one face
  per line, on the path the lantern post stands just off the path; the side alternates
  by the tens digit (light_side), the path's own rule, so the lights zig-zag the same
  way along the path and across the bridge.

The post is the approved bridge's bank-end gatepost (GATEPOST: cobblestone, stone
bricks, polished diorite; END_POST_H = 3 in bridge.py), with a lantern on top on a light
line. The path's 5-line mark is the gatepost's diorite.

The rejected design (a deepslate-brick post in a low wall; the bridge option
parapet='deepslate_posts') keeps its post here as DEEPSLATE_*.

Sources: USER = stated by Derek; ESTIMATE = a proposal of this design.
"""

POST_EVERY = 5               # USER: posts on world coordinates divisible by 5
LIGHT_EVERY = 10             # USER: lights on the posts divisible by 10
GATEPOST = ('cobblestone', 'stone_bricks', 'polished_diorite')
                             # the approved bank-end gatepost, bottom to top (bridge.py roles
                             # base, wall, accent_a; END_POST_H = 3)
GATEPOST_H = len(GATEPOST)   # COUNT: 3, the lantern sits at walking level + 3
LIGHT = 'lantern'            # the gatepost's light, the path's and the bridge's
MARK = 'polished_diorite'    # ESTIMATE: the flush ground mark on the path's 5-lines: the
                             # gatepost's cap block and the bridge's accent (arch ring, coping)
BORDER = 'polished_andesite'  # ESTIMATE: the path's flush border rows: the approved deck's
                              # kerb block, so the kerb runs on off the bridge

# The rejected deepslate post (bridge option parapet='deepslate_posts' only).
DEEPSLATE_POST = 'deepslate_bricks'      # ESTIMATE (option): the post shaft
DEEPSLATE_POST_H = 2                     # ESTIMATE (option): shaft blocks
DEEPSLATE_CAP = 'polished_diorite_slab'  # ESTIMATE (option): a plain post's cap
DEEPSLATE_LIGHT_SEAT = 'polished_diorite'  # ESTIMATE (option): under the lantern


def on_post_line(v):
    """True on a world line ending in 0 or 5."""
    return v % POST_EVERY == 0


def on_light_line(v):
    """True on a world line ending in 0."""
    return v % LIGHT_EVERY == 0


def light_side(v):
    """The side of a light on line v: -1 (the -z / -x side, north or west) when the tens
    digit is even, +1 (south or east) when odd. The path's own rule (path_kit)."""
    return -1 if (v // LIGHT_EVERY) % 2 == 0 else 1


def stack(lit):
    """The gatepost's blocks from the walking level up: [(dy, block, props), ...]."""
    out = [(dy, b, {}) for dy, b in enumerate(GATEPOST)]
    if lit:
        out.append((GATEPOST_H, LIGHT, {}))
    return out


def put_post(put, x, y, z, lit):
    """Build one gatepost standing on walking level y at (x, z) with put(x, y, z, block,
    **props) (World.put, or Canvas.put_block)."""
    for dy, b, props in stack(lit):
        put(x, y + dy, z, b, **props)


def lantern_y(y):
    """The lantern's y on a gatepost standing on walking level y."""
    return y + GATEPOST_H


def deepslate_stack(lit):
    """The rejected deepslate post's blocks from the walking level up (option only)."""
    out = [(dy, DEEPSLATE_POST, {}) for dy in range(DEEPSLATE_POST_H)]
    if lit:
        out += [(DEEPSLATE_POST_H, DEEPSLATE_LIGHT_SEAT, {}), (DEEPSLATE_POST_H + 1, LIGHT, {})]
    else:
        out += [(DEEPSLATE_POST_H, DEEPSLATE_CAP, {'half': 'bottom'})]
    return out


def put_deepslate_post(put, x, y, z, lit):
    for dy, b, props in deepslate_stack(lit):
        put(x, y + dy, z, b, **props)
