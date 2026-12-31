"""Lothras site: the mountain under the sky city of Lothras (terrain only).

    python -m blockrender scenes/lothras/mountain/mountain.py

The user wants a city at cloud height, "maybe on a mountain but still way
higher than the mountain". This is the first step they asked for: the
mountain itself, before any building. y is world Y throughout (in-game
height), so the rulers and labels read as in the game. Written in plain
Python because Mason has no terrain words of that detail yet (USER).

Writes out/lothras_site_{iso,iso_back,front,plan,headroom}.png.
Only the plan and the headroom views show anything but terrain: the plan
adds contour lines, and the headroom view and the front elevation carry a
sparse glass marker at cloud level (y 192) so the picture reaches it.
"""
import os
import sys
import time

from PIL import ImageDraw

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from blockrender import World, render, iso, ortho, L  # noqa: E402
from blockrender.render import point_hidden  # noqa: E402
from terrain import MountainSpec, Ridge, Subpeak, build  # noqa: E402

# ------------------------------------------------------------------ heights (world Y)
CLOUD_Y = 192            # Minecraft's cloud layer; the city sits at "cloud height" (USER), y 192 in game
CITY_BOTTOM_Y = 230      # city band, bottom: Lothras's lowest ring (y 230), well above the summit
                         # (USER: "way higher than the mountain"; ESTIMATE: 230 to 260 in the brief)
CITY_TOP_Y = 314         # city band, top: Lothras's keep spire (y 314; build limit y 319)
BASE_Y = 40              # foot of the massif / valley floor (ESTIMATE; below sea level 63 so the
                         # relief fits under the clouds with clear headroom)
RELIEF = 124             # summit above the foot (ESTIMATE, brief: 120 to 150) -> summit y 164
SUMMIT_Y = BASE_Y + RELIEF
FLOOR_Y = BASE_Y - 6     # bottom of the diorama skirt at the map edge (ESTIMATE)
FOREST_TOP_Y = 88        # spruce forest line (ESTIMATE)
SNOW_Y = 126             # snow line on open slopes; up to SNOW_ASPECT lower on slopes facing -z (ESTIMATE)
SNOW_ASPECT = 10         # (ESTIMATE)
SUMMIT_SNOW_Y = 154      # above this snow holds on steep ground too (ESTIMATE)

# ------------------------------------------------------------------ footprint (blocks)
SIZE = 208               # the terrain tile is SIZE x SIZE columns, x and z 0..207 (ESTIMATE, brief: 160 to 240)
SUMMIT_X, SUMMIT_Z = 108, 112   # main summit, a little right of and behind the centre (ESTIMATE)
RADIUS = 100             # foot of the main cone, before ridges stretch it (ESTIMATE)
PROFILE = 1.6            # flank shape: >1 is concave, steep at the top and easing to the foot (ESTIMATE)
CRAG = 0.14              # crag and gully detail on the upper mountain, share of relief (ESTIMATE)
FOOTHILLS = 6            # rolling ground round the foot, blocks (ESTIMATE)
TREE_SPACING = 5         # one spruce candidate per 5 x 5 cell (ESTIMATE)
SEED = 7                 # the noise seed; the same seed always gives the same mountain

# ridges: angle in degrees (0 = +x, right; 90 = +z, away from the viewer), how far each
# stretches the massif and its half-width, both as shares of RADIUS (ESTIMATES)
RIDGES = [Ridge(-100, 0.55, 0.16), Ridge(-20, 0.70, 0.14), Ridge(60, 0.50, 0.15),
          Ridge(150, 0.65, 0.17), Ridge(215, 0.45, 0.13)]
# shoulders and subpeaks: offset from the summit (share of RADIUS), height (share of RELIEF)
# and width (share of RADIUS) (ESTIMATES)
SUBPEAKS = [Subpeak(-0.60, -0.20, 0.74, 0.42),     # west shoulder, front-left (top about y 127)
            Subpeak(0.58, 0.25, 0.66, 0.40),       # east subpeak, right (about y 116)
            Subpeak(0.05, 0.66, 0.58, 0.36)]       # north shoulder, behind (about y 101)
LAKE = (46, 44, 9)       # tarn in the front-left valley: x, z, radius; level from its rim (ESTIMATE)

# ------------------------------------------------------------------ markers (headroom view only)
CITY_SPAN = 96           # side of the square frame showing where the city will sit (ESTIMATE)
MARK_STEP = 4            # every 4th block of the marker frames is placed (sparse, ESTIMATE)
MARK_BLOCK = 'light_blue_stained_glass'
CONTOUR = 10             # plan contour interval, blocks; every 50 drawn heavier (ESTIMATE)

OUT = 'out/lothras_site'


def spec():
    return MountainSpec(size=SIZE, base_y=BASE_Y, relief=RELIEF, floor_y=FLOOR_Y,
                        summit=(SUMMIT_X, SUMMIT_Z), radius=RADIUS, ridges=RIDGES,
                        subpeaks=SUBPEAKS, foothill_amp=FOOTHILLS, crag_amp=CRAG, profile=PROFILE,
                        lake=LAKE, forest_top_y=FOREST_TOP_Y, snow_y=SNOW_Y,
                        snow_aspect=SNOW_ASPECT, summit_snow_y=SUMMIT_SNOW_Y,
                        tree_spacing=TREE_SPACING, seed=SEED)


# ------------------------------------------------------------------ label anchors
def top_point(t, x, z):
    """The top face centre of column (x, z)."""
    return (x + 0.5, int(t.y[z, x]) + 1, z + 0.5)


def summit(t):
    z, x = divmod(int(t.y.argmax()), SIZE)
    return x, z


def peak_near(t, u, v, r=20, win=8):
    """The local top (highest column within `win` around it) nearest a
    subpeak's nominal place, searching within r of it."""
    cx, cz = SUMMIT_X + u * RADIUS, SUMMIT_Z + v * RADIUS
    best, bd = None, None
    for z in range(max(0, int(cz) - r), min(SIZE, int(cz) + r + 1)):
        for x in range(max(0, int(cx) - r), min(SIZE, int(cx) + r + 1)):
            here = t.y[z, x]
            if here < t.y[max(0, z - win):z + win + 1, max(0, x - win):x + win + 1].max():
                continue
            d = (x - cx) ** 2 + (z - cz) ** 2
            if bd is None or d < bd:
                best, bd = (x, z), d
    assert best, f'no local top near subpeak {u}, {v}'
    return best


def first(t, pred, key, cam=None):
    """The column (x, z) satisfying pred that minimises key; with a camera, the
    first such column whose top the camera can see."""
    cands = sorted(((key(x, z), x, z) for z in range(SIZE) for x in range(SIZE) if pred(x, z)))
    for _, x, z in cands:
        if cam is None or not point_hidden(t.world, cam, top_point(t, x, z)):
            return x, z
    raise ValueError('no visible column for a label')


def front_side(x, z):
    """Columns on the viewer's side of the summit in the front-left view."""
    return (x - SUMMIT_X) + (z - SUMMIT_Z) < -20


def anchors(t):
    cam = iso('front-left')
    a = {}
    sx, sz = summit(t)
    a['summit'] = top_point(t, sx, sz)
    a['shoulder'] = top_point(t, *peak_near(t, SUBPEAKS[0].u, SUBPEAKS[0].v))
    a['east'] = top_point(t, *peak_near(t, SUBPEAKS[1].u, SUBPEAKS[1].v))
    a['north'] = top_point(t, *peak_near(t, SUBPEAKS[2].u, SUBPEAKS[2].v))
    # the lowest snow on the front faces: where the snow line is
    p = first(t, lambda x, z: t.top[z, x] == 'snow_block' and front_side(x, z),
              lambda x, z: t.y[z, x], cam)
    a['snow'] = top_point(t, *p)
    # the highest tree on the front side: the forest line
    for tr in sorted(t.trees, key=lambda tr: -tr[1]):
        p = (tr[0] + 0.5, tr[1] + tr[3] + 2, tr[2] + 0.5)
        if front_side(tr[0], tr[2]) and not point_hidden(t.world, cam, p):
            a['forest'] = p
            break
    # a steep layered rock face and a scree slope, on the front side, mid-mountain
    p = first(t, lambda x, z: t.top[z, x] in ('stone', 'deepslate') and front_side(x, z)
              and 100 <= t.y[z, x] <= 118, lambda x, z: x + z, cam)
    a['rock'] = top_point(t, *p)
    p = first(t, lambda x, z: t.top[z, x] == 'gravel' and front_side(x, z)
              and 92 <= t.y[z, x] <= 110, lambda x, z: x + z, cam)
    a['scree'] = top_point(t, *p)
    lx, lz, _ = LAKE
    a['tarn'] = (lx + 0.5, t.water_y + 1, lz + 0.5)
    return a


# ------------------------------------------------------------------ marker frames
def ring(w, y, x0, x1, z0, z1, step, block):
    """A sparse square outline at height y (every `step`-th block)."""
    for x in range(x0, x1 + 1):
        for z in (z0, z1):
            if (x - x0) % step == 0:
                w.put(x, y, z, block)
    for z in range(z0, z1 + 1):
        for x in (x0, x1):
            if (z - z0) % step == 0:
                w.put(x, y, z, block)


def with_city_frame(terrain_world, sx, sz):
    """The terrain plus a sparse glass box over the summit: a full ring at cloud
    level and at the bottom of the city band, corner posts and a sparse ring at
    the top of the band."""
    w = World()
    w.blocks.update(terrain_world.blocks)
    h = CITY_SPAN // 2
    x0, x1, z0, z1 = sx - h, sx + h, sz - h, sz + h
    ring(w, CLOUD_Y, x0, x1, z0, z1, 1, MARK_BLOCK)            # the cloud level: a full ring
    ring(w, CITY_BOTTOM_Y, x0, x1, z0, z1, 1, MARK_BLOCK)      # the lowest city floors: a full ring
    ring(w, CITY_TOP_Y, x0, x1, z0, z1, MARK_STEP, MARK_BLOCK)
    for x, z in ((x0, z0), (x1, z0), (x0, z1), (x1, z1)):
        for y in range(CLOUD_Y + MARK_STEP, CITY_TOP_Y, MARK_STEP):
            w.put(x, y, z, MARK_BLOCK)
    return w, (x0, x1, z0, z1)


def with_cloud_row(terrain_world):
    """The terrain plus a sparse row of glass across the front at cloud level,
    so the front elevation and its ruler reach y 192."""
    w = World()
    w.blocks.update(terrain_world.blocks)
    for x in range(0, SIZE, MARK_STEP):
        w.put(x, CLOUD_Y, 0, MARK_BLOCK)
    return w


# ------------------------------------------------------------------ plan contours
def contour_overlay(t):
    """Draw contour lines every CONTOUR blocks along the cell edges where the
    height crosses one, heavier every 50."""
    y = t.y

    def draw(canvas, to_canvas):
        d = ImageDraw.Draw(canvas)
        for z in range(SIZE):
            for x in range(SIZE):
                for dx, dz in ((1, 0), (0, 1)):
                    x2, z2 = x + dx, z + dz
                    if x2 >= SIZE or z2 >= SIZE:
                        continue
                    a, b = int(y[z, x]), int(y[z2, x2])
                    if a // CONTOUR == b // CONTOUR:
                        continue
                    lvl = max(a, b) // CONTOUR * CONTOUR
                    heavy = lvl % 50 == 0
                    yy = max(a, b) + 1
                    if dx:
                        p, q = (x2, yy, z), (x2, yy, z + 1)
                    else:
                        p, q = (x, yy, z2), (x + 1, yy, z2)
                    d.line([to_canvas(p), to_canvas(q)],
                           fill=(120, 40, 30, 230) if heavy else (60, 50, 40, 150),
                           width=3 if heavy else 1)
    return draw


# ------------------------------------------------------------------ render
def main():
    t0 = time.time()
    t = build(spec())
    a = anchors(t)
    sx, sz = summit(t)
    sy = int(t.y.max())
    assert sy == SUMMIT_Y
    w = t.world
    print(f'terrain: {len(w.blocks)} blocks, {len(t.trees)} trees, summit y {sy}, '
          f'tarn level y {t.water_y}, built in {time.time() - t0:.1f} s')
    compass = {'+x': 'E', '-z': 'N'}   # as a default export would place it: the front-left view looks south-east (ESTIMATE, for orientation only)

    render(w, iso('front-left'), f'{OUT}_iso.png',
           title='Lothras site: the mountain, from the front-left',
           note=f'{SIZE} x {SIZE} blocks; foot y {BASE_Y}, summit y {SUMMIT_Y}; '
                f'clouds at y {CLOUD_Y}; the city of Lothras from y {CITY_BOTTOM_Y} up',
           labels=[L(f'Summit, y {sy}', a['summit']),
                   L(f'West shoulder, y {int(a["shoulder"][1]) - 1}', a['shoulder']),
                   L(f'East subpeak, y {int(a["east"][1]) - 1}', a['east'], side='left'),
                   L(f'Snow line, about y {SNOW_Y - SNOW_ASPECT} to {SNOW_Y}', a['snow']),
                   L('Layered rock face', a['rock'], side='left'),
                   L('Scree (gravel, andesite)', a['scree']),
                   L(f'Forest line, about y {FOREST_TOP_Y}', a['forest'], side='left'),
                   L(f'Tarn, water at y {t.water_y}', a['tarn'])],
           compass=compass, min_long_side=2800, refine=True)

    render(w, iso('back-right'), f'{OUT}_iso_back.png',
           title='Lothras site: the mountain, from the back-right',
           labels=[L(f'Summit, y {sy}', a['summit']),
                   L(f'West shoulder, y {int(a["shoulder"][1]) - 1} (farther away)', a['shoulder']),
                   L(f'North shoulder, y {int(a["north"][1]) - 1}', a['north'])],
           compass=compass, min_long_side=2000, refine=True)

    wf = with_cloud_row(w)
    render(wf, ortho('front'), f'{OUT}_front.png', ruler=True,
           title='Lothras site: front elevation, world Y on the ruler',
           note=f'Dashed: the snow and forest lines. The glass dots mark the cloud layer at y {CLOUD_Y}, '
                f'{CLOUD_Y - SUMMIT_Y} blocks above the summit; the city of Lothras sits higher still, from y {CITY_BOTTOM_Y}',
           labels=[L(f'Cloud level, y {CLOUD_Y}', (SIZE - 4 + 0.5, CLOUD_Y + 0.5, 0), side='left'),
                   L(f'Summit, y {sy}', (sx + 0.5, sy + 1, 0), side='left'),
                   L(f'Snow line, about y {SNOW_Y - SNOW_ASPECT} to {SNOW_Y}', (1, SNOW_Y, -1), side='right'),
                   L(f'Forest line, about y {FOREST_TOP_Y}', (1, FOREST_TOP_Y, -1), side='right'),
                   L(f'Foot of the massif, y {BASE_Y}', (2, BASE_Y + 1, 0), side='right')],
           guides=[((0, SNOW_Y, -1), (SIZE, SNOW_Y, -1)), ((0, FOREST_TOP_Y, -1), (SIZE, FOREST_TOP_Y, -1))],
           ruler_vtitle='world Y', min_long_side=2000)

    bare = World()
    bare.blocks.update({k: v for k, v in w.blocks.items()
                        if v.name not in ('spruce_log', 'spruce_leaves')})
    render(bare, ortho('top'), f'{OUT}_plan.png',
           title=f'Lothras site: plan with {CONTOUR}-block contours (heavy every 50), trees left out',
           labels=[L(f'Summit, y {sy}', a['summit']),
                   L(f'West shoulder, y {int(a["shoulder"][1]) - 1}', a['shoulder'], side='right'),
                   L(f'East subpeak, y {int(a["east"][1]) - 1}', a['east'], side='left'),
                   L(f'North shoulder, y {int(a["north"][1]) - 1}', a['north'], side='left'),
                   L(f'Tarn, y {t.water_y}', a['tarn'], side='right')],
           overlay=contour_overlay(t), compass=compass, min_long_side=2000)

    wh, (x0, x1, z0, z1) = with_city_frame(w, sx, sz)
    render(wh, iso('front-left'), f'{OUT}_headroom.png',
           title='Lothras site: headroom for the city above the summit',
           note=f'Glass frame: the city band, {CITY_SPAN} x {CITY_SPAN} over the summit, from the lowest city floors '
                f'(about y {CITY_BOTTOM_Y}) to the tallest spires (about y {CITY_TOP_Y}); the lower ring is the cloud layer '
                f'(y {CLOUD_Y}). The summit (y {SUMMIT_Y}) is {CITY_BOTTOM_Y - SUMMIT_Y} blocks below the city.',
           labels=[L(f'Top of the city band, about y {CITY_TOP_Y}', (x0 + 0.5, CITY_TOP_Y + 0.5, z1 + 0.5), side='right'),
                   L(f'Lowest city floors, about y {CITY_BOTTOM_Y}', (x0 + 0.5, CITY_BOTTOM_Y + 0.5, z1 + 0.5), side='right'),
                   L(f'Cloud level, y {CLOUD_Y}', (x0 + 0.5, CLOUD_Y + 0.5, z1 + 0.5), side='right'),
                   L(f'Summit, y {sy}: {CITY_BOTTOM_Y - sy} blocks below the city', a['summit'], side='left'),
                   L(f'Foot, y {BASE_Y}', (0.5, BASE_Y + 1, 0.5), side='right')],
           guides=[((sx + 0.5, sy + 1, sz + 0.5), (sx + 0.5, CITY_BOTTOM_Y, sz + 0.5))],
           min_long_side=2400)
    print(f'rendered in {time.time() - t0:.1f} s')


if __name__ == '__main__':     # lothras.py imports spec() from here
    main()
