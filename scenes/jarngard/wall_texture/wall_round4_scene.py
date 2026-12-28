"""Ward 1 front wall, round 4: deepslate on top of round 3's B1 (PROPOSAL, Dec 2026).

The user picked round 3's B1 (long-and-short diorite quoins on the buttresses, one centred
slit per bay, the diorite sill course) and asked to try deepslate on the top of the wall:
the rail only, the lantern posts only, and everything above the diorite, plus a few more
variations of those. Only 3D views, no front elevations.

Reading of the user's words (stated in the README too):
- "fences": the wall rail on the parapet (the stone brick wall blocks, row walk + 1);
- "buttresses to the light posts": the lantern posts that rise from each buttress, from
  the rail row up to the lantern; the rail between them stays stone;
- "the block underneath": the parapet course between the diorite corbel line and the rail
  (row walk), so with the rail that is everything above the diorite.
Deepslate bricks for full blocks, deepslate brick wall for wall blocks; cracked stone
bricks turn cracked deepslate bricks (the weathering mix carries over; deepslate has no
mossy form). Everything else is B1 as in round 3.

    python -m blockrender scenes/jarngard/wall_texture/wall_round4_scene.py

    out/wall_round4_d1_rail.png         D1: rail deepslate
    out/wall_round4_d2_posts.png        D2: lantern posts deepslate
    out/wall_round4_d3_above.png        D3: everything above the diorite (parapet, rail, posts)
    out/wall_round4_d4_rail_posts.png   D4: rail and posts deepslate, parapet stone
    out/wall_round4_d5_parapet.png      D5: parapet course deepslate, rail and posts stone
    out/wall_round4_d6_tower.png        D6: D3, plus the corner tower's head in deepslate
    out/wall_round4_d7_buttresses.png   D7: buttresses and lantern posts deepslate, one dark
                                        vertical; diorite quoins kept; rail and parapet stone
    out/wall_round4_compare.png         B1 and D1 to D7, one scale
    out/wall_round4_bays.png            one bay of B1 and each variant, close 3D view
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import wall_texture_scene as R1                         # noqa: E402  crop
import wall_round2_scene as R2                          # noqa: E402  site, camera, style
import wall_round3_scene as R3                          # noqa: E402  B1

from PIL import Image, ImageDraw                        # noqa: E402

from blockrender import render, iso, Style              # noqa: E402
from blockrender.render import BG, INK, font            # noqa: E402
from castlekit import handed as H                       # noqa: E402

OUT = 'out'
NAME = 'wall_round4'
TILES = os.path.join(OUT, '_' + NAME)

# ---------------------------------------------------------------- the top of the wall
PARAPET_ROW = R2.WALK       # CODE: the parapet course on the diorite corbels (row 7, counted walk)
RAIL_ROW = R2.WALK + 1      # CODE: the wall rail on the parapet (row 8)
BUTTRESS_FROM = 1          # CODE: the buttress above its cobblestone foot (row 0), stepped foot included
POST_TOP = R2.WALK + 3      # CODE: the lantern posts run rows 8..10 over each buttress; lantern at 11
DEEP = {                    # PROPOSAL: stone brick family -> deepslate brick family
    'stone_bricks': 'deepslate_bricks',
    'mossy_stone_bricks': 'deepslate_bricks',
    'cracked_stone_bricks': 'cracked_deepslate_bricks',
    'stone_brick_wall': 'deepslate_brick_wall',
    'mossy_stone_brick_wall': 'deepslate_brick_wall',
    'stone_brick_stairs': 'deepslate_brick_stairs',
    'mossy_stone_brick_stairs': 'deepslate_brick_stairs',
    'stone_brick_slab': 'deepslate_brick_slab',
    'mossy_stone_brick_slab': 'deepslate_brick_slab',
}

# ---------------------------------------------------------------- pictures (view only)
TILE_SCALE = R2.TILE_SCALE  # round 2/3's tile scale, so the compare sheet matches round 3's
SHEET_COLS = 4              # ESTIMATE (view only): B1 and seven variants in two rows of four
BAY_SCALE = 40              # ESTIMATE (view only): px per block, the close bay views (one scale)
BAY_DEPTH = 4               # ESTIMATE (view only): the bay views keep the wall up to 4 behind the face


def deepen(w, cells):
    """Swap each stone-brick-family block at cells to its deepslate form, keeping its state."""
    for p in cells:
        b = w.get(*p)
        if b is not None and b.name in DEEP:
            w.put(*p, DEEP[b.name], **b.props)


def rail(s, w):
    """The rail on the field side of the parapet, between the tower and the gatehouse, not
    over the buttresses (the posts)."""
    d = s.rz0 - 1
    return [(x, s.Y(RAIL_ROW), d) for x in range(R2.TOWER_BOX[1] + 1, s.gate_x)
            if x not in s.buttresses]


def posts(s, w):
    d = s.rz0 - 1
    return [(x, s.Y(row), d) for x in s.buttresses for row in range(RAIL_ROW, POST_TOP + 1)]


def buttresses(s, w):
    """(D7) Every buttress block in front of the face, from the top of the cobblestone foot
    (row 1, with its stepped foot) up to the parapet row; diorite quoins stay diorite."""
    return [(x, s.Y(row), z) for x in s.buttresses for row in range(BUTTRESS_FROM, PARAPET_ROW + 1)
            for z in range(s.rz0 - 3, s.rz0)]


def parapet(s, w):
    d = s.rz0 - 1
    return [(x, s.Y(PARAPET_ROW), d) for x in range(R2.TOWER_BOX[1] + 1, s.gate_x)]


def tower_head(s, w):
    """(D6) The corner tower's parapet and merlons on its diorite corbel ring."""
    x0, x1, z0, z1 = R2.TOWER_BOX
    top = s.Y(R2.TOWER_BODY)
    return [p for p in w.blocks if x0 - 1 <= p[0] <= x1 + 1 and z0 - 1 <= p[2] <= z1 + 1
            and p[1] >= top]


def variant(*parts):
    def build(s):
        w = R3.b1(s)
        for part in parts:
            deepen(w, part(s, w))
        return w
    return build


VARIANTS = [
    ('d1', 'rail', variant(rail), 'D1: rail',
     'D1: the wall rail in deepslate brick wall; posts, parapet and all else as B1.'),
    ('d2', 'posts', variant(posts), 'D2: lantern posts',
     'D2: the lantern posts over the buttresses in deepslate; the rail between them stays stone.'),
    ('d3', 'above', variant(parapet, rail, posts), 'D3: all above the diorite',
     'D3: everything above the diorite corbel line in deepslate: parapet course, rail and posts.'),
    ('d4', 'rail_posts', variant(rail, posts), 'D4: rail and posts',
     'D4: rail and lantern posts in deepslate; the parapet course under them stays stone.'),
    ('d5', 'parapet', variant(parapet), 'D5: parapet course',
     'D5: only the parapet course on the corbels in deepslate bricks; rail and posts stone.'),
    ('d6', 'tower', variant(parapet, rail, posts, tower_head), 'D6: D3 and tower head',
     "D6: D3, plus the corner tower's parapet and merlons on its diorite corbel ring in deepslate."),
    ('d7', 'buttresses', variant(buttresses, posts), 'D7: buttresses and posts',
     'D7: each buttress and its lantern post in deepslate; diorite quoins kept; rail stone.'),
]


def view_tile(s, w, key):
    os.makedirs(TILES, exist_ok=True)
    path = os.path.join(TILES, f'{key}.png')
    render(H.world(R2.assemble(s, w)), iso('front-left', yaw=R2.YAW, pitch=R2.PITCH), path,
           style=Style(**R2.STYLE), scale=TILE_SCALE)
    return path


def bay_tile(s, w, key):
    """One bay and its buttresses, the main views' low angle, closer."""
    os.makedirs(TILES, exist_ok=True)
    path = os.path.join(TILES, f'bay_{key}.png')
    x0, x1 = R2.BAY_X
    shown = R1.crop(R2.assemble(s, w), lambda x, y, z: x0 <= x <= x1
                    and z <= s.rz0 + BAY_DEPTH and y >= s.g - 1)
    render(H.world(shown), iso('front-left', yaw=R2.YAW, pitch=R2.PITCH), path,
           style=Style(**R2.STYLE), scale=BAY_SCALE)
    return path


def grid(items, out, header, sub, cols=SHEET_COLS):
    """Tiles in a grid under captions, bottom-left aligned (same camera and scale)."""
    tiles = [(Image.open(p).convert('RGB'), cap) for p, cap in items]
    tw = max(t.width for t, _ in tiles)
    th = max(t.height for t, _ in tiles)
    k = max(1.0, tw / 900)                       # type grows with the tiles, so wide sheets read
    margin, head, cap_h, gap = 40, int(130 * k), int(60 * k), 24
    rows = (len(tiles) + cols - 1) // cols
    W = cols * tw + (cols - 1) * gap + 2 * margin
    Hh = head + rows * (cap_h + th + gap) + margin
    S = Image.new('RGB', (W, Hh), BG)
    dr = ImageDraw.Draw(S)
    dr.text((margin, int(26 * k)), header, fill=INK, font=font(int(40 * k)))
    dr.text((margin, int(80 * k)), sub, fill=(90, 90, 90), font=font(int(24 * k)))
    for i, (im, cap) in enumerate(tiles):
        r, c = divmod(i, cols)
        x = margin + c * (tw + gap)
        y = head + r * (cap_h + th + gap)
        dr.text((x + 16, y + int(12 * k)), cap, fill=INK, font=font(int(32 * k)))
        S.paste(im, (x, y + cap_h + th - im.height))
    S.save(out)
    print(f'wrote {out}  {S.width}x{S.height}')
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    s = R2.Site()
    base = R3.b1(s)
    tiles = [(view_tile(s, base, 'b1'), 'B1 (round 3)')]
    bays = [(bay_tile(s, base, 'b1'), 'B1 (round 3)')]
    for key, slug, fn, short, long in VARIANTS:
        w = fn(s)
        R2.view(s, w, f'{OUT}/{NAME}_{key}_{slug}.png', f'Round 4, {short}',
                'PROPOSAL: B1 with ' + long)
        tiles.append((view_tile(s, w, key), short))
        bays.append((bay_tile(s, w, key), short))
    grid(tiles, f'{OUT}/{NAME}_compare.png', 'Ward 1 front wall, round 4: deepslate on B1',
         'B1 and seven deepslate variants, one camera and scale; diorite and all else as B1.')
    grid(bays, f'{OUT}/{NAME}_bays.png', 'Round 4: one bay of B1 and each variant',
         f'World X {s.X(R2.BAY_X[0])}..{s.X(R2.BAY_X[1])}: one bay and its two buttresses, '
         'the main views\' low angle, closer, one scale.')
    return 0


if __name__ == '__main__':
    main()
