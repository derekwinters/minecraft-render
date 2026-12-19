"""Greymantle post grid: the shared post language of the ward stone bridge's matched
parapet (bridges/ward-stone, parapet='posts') and the path's matched edging (path/,
edging 'matched', option G).

USER (Derek, Dec 2026): "I want to make a bridge and path that have the same style. I
also want the posts on the bridge to align on the divisible by 5 coordinates and the
lights to be on posts divisible by 10 coordinates. I don't want fences on the side of
the path because we couldn't jump over it. But we could use a similar material like
stone at ground level to keep the pattern and style consistent."

The rule, in world (in-game) coordinates, measured along the direction of travel (x on
a run heading east-west or at 45 degrees, z on a run heading north-south):

- every line ending in 0 or 5 (POST_EVERY): a post on the bridge, a flush mark of the
  post block in the path's border (ground level, nothing raised);
- every line ending in 0 (LIGHT_EVERY): a lantern on that post. On the path the lantern
  post stands just off the path; on the bridge the post is in the parapet. One side
  per line, by the tens digit (light_side), as the path's posts already alternate, so
  the lights zig-zag the same way across the bridge and along the path.

The post is the same everywhere: POST_H blocks of POST (deepslate bricks), then either a
CAP (a polished diorite slab, the bridge parapet's coping) or, on a light line, the
LIGHT_SEAT (polished diorite) with a lantern on it.

Sources: USER = stated by Derek; ESTIMATE = a proposal of this design.
"""

POST_EVERY = 5               # USER: posts on world coordinates divisible by 5
LIGHT_EVERY = 10             # USER: lights on the posts divisible by 10
POST = 'deepslate_bricks'    # ESTIMATE: the post shaft: the style's second accent, dark
                             # against the stone-brick parapet and the path's stone
POST_H = 2                   # ESTIMATE: shaft blocks above the walking level
CAP = 'polished_diorite_slab'  # ESTIMATE: a plain post's cap: the parapet's coping slab
LIGHT_SEAT = 'polished_diorite'  # ESTIMATE: under the lantern on a light post
LIGHT = 'lantern'            # the path's and the bridge's light
MARK = POST                  # ESTIMATE: the flush ground mark on the path's 5-lines:
                             # the post block, laid in the path's border
BORDER = 'polished_andesite'  # ESTIMATE: the path's flush border rows: the bridge deck's
                              # kerb block, so the kerb runs on off the bridge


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
    """The post's blocks from the walking level up: [(dy, block, props), ...]."""
    out = [(dy, POST, {}) for dy in range(POST_H)]
    if lit:
        out += [(POST_H, LIGHT_SEAT, {}), (POST_H + 1, LIGHT, {})]
    else:
        out += [(POST_H, CAP, {'half': 'bottom'})]
    return out


def put_post(put, x, y, z, lit):
    """Build one post standing on walking level y at (x, z) with put(x, y, z, block,
    **props) (World.put, or Canvas.put_block)."""
    for dy, b, props in stack(lit):
        put(x, y + dy, z, b, **props)


def lantern_y(y):
    """The lantern's y on a light post standing on walking level y."""
    return y + POST_H + 1
