"""Palespire workshops: the glassmaker, the brewery and the stonemason, and
the three as a little street by a castle tower. The renders.

    python -m blockrender scenes/palespire/workshops/workshops_renders.py

    out/palespire_workshops_street.png        the street from the front-left, labelled
    out/palespire_workshops_street_back.png   the street from the back-right
    out/palespire_glassmaker_iso.png          from the front-left, labelled
    out/palespire_glassmaker_iso_back.png     from the back-right
    out/palespire_glassmaker_front.png        front elevation with block rulers
    out/palespire_glassmaker_section.png      section through the front kiln (z = 2), seen from the front
    out/palespire_brewery_iso.png             (the same four views)
    out/palespire_brewery_iso_back.png
    out/palespire_brewery_front.png
    out/palespire_brewery_section.png         section through the tower's axis (x = 0), seen from the left
    out/palespire_stonemason_iso.png
    out/palespire_stonemason_iso_back.png
    out/palespire_stonemason_front.png
    out/palespire_stonemason_cutaway.png      everything above y 2 taken off

Every dimension is a named constant in the builders (glassmaker.py,
brewery.py, stonemason.py, workshop_kit.py), sources tagged there.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import workshop_kit as K                               # noqa: E402
import glassmaker as GM                                # noqa: E402
import brewery as BR                                   # noqa: E402
import stonemason as SM                                # noqa: E402
import roles                                           # noqa: E402
from blockrender import World, render, iso, ortho, L, Style   # noqa: E402
from blockrender.mason.stamp import stamped              # noqa: E402

TOWER = os.path.join(os.path.dirname(HERE), 'castle', 'tower.mason.yaml')   # the castle's tower, for scale

LABEL_SIZE = 24          # ESTIMATE (view only): label font px
ISO_YAW = 38             # ESTIMATE (view only): turned a little toward the front, as the castle's views
ISO_PITCH = 26           # ESTIMATE (view only)
MIN_LONG = 1900          # px on the long side
ISO_SCALE = 44           # ESTIMATE (view only): px per block in the labelled front-left views (long labels would
#                          otherwise shrink a low building to fit)
CUT_Y = 2                # ESTIMATE (view only): the stonemason cutaway keeps y <= 2, low enough to see the floor
SECTION_SCALE = 60       # ESTIMATE (view only): px per block in the glassmaker section (its labels are long)
STREET_SCALE = 22        # ESTIMATE (view only): px per block in the street views
GROUND_MARGIN = 3        # ESTIMATE (view only): grass round each building
STREET_GAP = 4           # ESTIMATE: blocks of grass between neighbours on the street, outermost block to outermost block
PATH_Z = (-8, -6)        # ESTIMATE: the street, a 3-wide dirt path in front of the buildings (fronts at z 0)
SKY = 0.7                # ESTIMATE (view only): as the castle's renders
SKY_FULL = 14
SKY_SPAN = 4
style = Style(label_size=LABEL_SIZE, label_gap=14, ao=0.30, sky=SKY, sky_full=SKY_FULL, sky_span=SKY_SPAN)
cut_style = Style(label_size=LABEL_SIZE, label_gap=14, ao=0.30)

WALL_TXT = f'Stone walls, {K.WALL_TOP} rows to the eaves; ceiling on row {K.CEILING_Y} (USER)'


def cam(view='front-left'):
    return iso(view, yaw=ISO_YAW, pitch=ISO_PITCH)


def grounded(w):
    """A copy of `w` on a grass plot (the elevations and the street use the bare build)."""
    g = World()
    K.paste(g, w, 0, 0)
    return K.with_ground(g, GROUND_MARGIN)


# ---------------------------------------------------------------------- glassmaker
def glassmaker():
    w, info = GM.build_glassmaker()
    P = roles.palette()
    n = K.count(w, P)
    h = info['hall']
    ry = info['ridge_y']
    (kx, kz) = info['kilns'][0]
    (kx2, kz2) = info['kilns'][1]
    st = info['stack_top']
    sub = (f'{GM.W} x {GM.D} hall, walls to y {K.WALL_TOP}, a 45-degree gable to the street (ridge y {ry}, '
           f'finials to y {info["finial_top"]}); two kilns, stacks to y {st}; {n} blocks. The one Palespire '
           f'building with glass. Sizes are proposals (ESTIMATE); wall height USER.')
    wg = grounded(w)
    render(wg, cam(), 'out/palespire_glassmaker_iso.png', title='Palespire glassmaker', note=sub,
           scale=ISO_SCALE, min_long_side=MIN_LONG, style=style, labels=[
               L(f'Kiln stack round an open flue, smoke from the fire in the kiln (top y {st})', (kx + 0.5, st + 1, kz - 0.5), side='left'),
               L(f'Kiln {GM.KILN_W} x {GM.KILN_W}, a lit blast furnace for its mouth', (kx - 1, GM.KILN_MOUTH_Y + 0.5, kz + 0.5), side='left'),
               L('Domed shoulder of stone brick stairs', (kx - 0.5, GM.KILN_BODY[1] + 1.25, kz - 1), side='left'),
               L('Corner pilaster 2 x 2, stone bricks', (-1, 2.5, -1), side='left'),
               L('Corbel table under the eaves', (-1, K.WALL_TOP + 0.5, h.z1 - 7 + 0.5), side='left'),
               L(f'Deepslate finial on each end of the ridge (y {ry})', (5.5, info['finial_top'] + 0.5, -0.5), side='right'),
               L('Stained glass quatrefoil in the gable', (5.5, 8.5, 0), side='right'),
               L('45-degree deepslate brick gable roof', (8.5, 9, 3.5), side='right'),
               L('Pointed portal: spruce door, stained glass sidelights and head', (5.5, 3.5, 0), side='right'),
               L(f'Twin stained glass lancets, {GM.LANCET_Y[1] - GM.LANCET_Y[0] + 1} tall', (8.5, 2.5, 0), side='right'),
               L(WALL_TXT, (9.5, 3.5, 0), side='right'),
           ])
    render(wg, cam('back-right'), 'out/palespire_glassmaker_iso_back.png',
           title='Palespire glassmaker, from the back-right',
           note='Three stained glass lancets down the right side, two at the back either side of the back door.',
           min_long_side=MIN_LONG, style=style, labels=[
               L('Kiln stacks', (kx2 + 0.5, st - 1, kz2 + 0.5), side='left'),
               L('Side lancets, stained glass', (h.x1 + 1, 2.5, GM.SIDE_LANCET_U[1] + 0.5), side='left'),
               L('Back door', (h.x1 - GM.BACK_DOOR_U + 0.5, 1.5, h.z1 + 1), side='right'),
               L('Back lancets', (h.x1 - GM.BACK_LANCET_U[0] + 0.5, 3, h.z1 + 1), side='right'),
           ])
    render(w, ortho('front'), 'out/palespire_glassmaker_front.png', title='Palespire glassmaker, front elevation',
           note='Block rulers: x across the front, y up from the floor course (grass at y = -1). The front kiln stands at the left.',
           ruler=True, grid=True, min_long_side=MIN_LONG, style=style, labels=[
               L(f'Finial, top y {info["finial_top"]}', (5.5, info['finial_top'] + 0.5, -1), side='left'),
               L(f'Kiln stack and smoke, top y {st}', (kx + 0.5, st + 0.5, kz - 1), side='left'),
               L(f'Ridge y {ry}', (4.5, ry + 0.5, -1), side='left'),
               L(f'Eaves on y {K.WALL_TOP + 1}', (0.5, K.WALL_TOP + 1.5, -1), side='left'),
               L(f'Wall top, row {K.WALL_TOP}', (1.5, K.WALL_TOP + 0.5, 0), side='left'),
               L('Quatrefoil', (6.5, 8.5, 0), side='right'),
               L(f'Portal: full width to y {GM.PORTAL_SPRING}, pointed head y {GM.PORTAL_SPRING + 1}',
                 (6.5, GM.PORTAL_SPRING + 1.5, 0), side='right'),
               L('Lancet, 4 panes of stained glass', (8.5, 3.5, 0), side='right'),
               L('Spruce door', (5.5, 1.5, 0), side='right'),
               L('Stone brick foot', (9.5, 0.5, 0), side='right'),
           ])
    render(w, ortho('front'), 'out/palespire_glassmaker_section.png',
           title=f'Palespire glassmaker, section through the front kiln (z = {kz}), seen from the front',
           note='The fire under each stack is a campfire closed in the kiln body, out of reach; an open 1 x 1 flue runs '
                'straight up from it through the stack, so its smoke rises in game. Inside the hall: the librarian\'s lectern '
                '(the villager job site; librarians sell glass), a working furnace behind each kiln, the spruce floor and ceiling.',
           clip={'z': (kz, None)}, ruler=True, grid=True, scale=SECTION_SCALE, min_long_side=MIN_LONG, style=cut_style, labels=[
               L('Open 1 x 1 flue up the stack', (kx + 0.5, 7.5, kz + 1), side='left'),
               L('Stack: four stone brick arms round the flue', (kx - 1, 9.5, kz), side='left'),
               L('Campfire closed in the kiln, under the flue', (kx + 0.5, GM.KILN_MOUTH_Y + 0.5, kz), side='left'),
               L('Lit blast furnace: the stoking mouth', (kx - 1, GM.KILN_MOUTH_Y + 0.5, kz + 0.5), side='left'),
               L('Furnace behind the kiln', (1.5, 1.5, kz), side='right'),
               L('Lectern: the librarian\'s job site, facing the front', (GM.LECTERN[0] + 0.5, 1.9, GM.LECTERN[1] + 0.5), side='right'),
               L(f'Spruce ceiling on row {K.CEILING_Y} (4 rows of air under it)', (5.5, K.CEILING_Y + 0.5, kz), side='right'),
               L('Spruce floor', (6.5, 0.5, kz), side='right'),
               L('Loft under the roof, the back gable behind it', (5.5, 7.5, kz), side='right'),
           ])
    return w, info


# ---------------------------------------------------------------------- brewery
def brewery():
    w, info = BR.build_brewery()
    P = roles.palette()
    n = K.count(w, P)
    h = info['hall']
    ft, tip = info['flue_top'], info['spire_tip']
    sub = (f'{BR.W} x {BR.D} hall, walls to y {K.WALL_TOP}, eaves to the street (ridge y {info["ridge_y"]}); a round tower '
           f'{BR.TOWER_D} across, 2 storeys to y {BR.TOWER_TOP}, its spire to y {tip} and the flue to y {ft}; {n} blocks. '
           f'Sizes are proposals (ESTIMATE); wall height and 2-storey tower USER.')
    wg = grounded(w)
    render(wg, cam(), 'out/palespire_brewery_iso.png', title='Palespire brewery', note=sub,
           scale=ISO_SCALE, min_long_side=MIN_LONG, style=style, labels=[
               L('Smoke up the open flue from a campfire in the spire top', (0.5, ft + 1.8, 0.5), side='left'),
               L(f'Stone brick flue round an open shaft, top y {ft}', (0.5, ft - 0.5, -1), side='left'),
               L('Round deepslate brick cone spire', (0.5, 14.5, -3), side='left'),
               L('Stepped corbel ring under the eave', (0.5, BR.CORBEL_Y + 0.5, -4), side='left'),
               L(f'Round tower, {BR.TOWER_D} across, 2 storeys (USER)', (-3, 6.5, 0.5), side='left'),
               L('Open slit on each storey', (0.5, 3, -3), side='left'),
               L('45-degree gable roof, eaves to the street', (7.5, 8, 2), side='right'),
               L('Pointed open doorway', (7.5, BR.DOOR_SPRING + 1, 0), side='right'),
               L('Casks', (9.5, 1.5, -2), side='right'),
               L('Water cauldron', (5.5, 0.8, -1), side='right'),
               L('Corner pilaster', (11, 3, -1), side='right'),
           ])
    render(wg, cam('back-right'), 'out/palespire_brewery_iso_back.png',
           title='Palespire brewery, from the back-right',
           note='The tower rises behind the hall\'s ridge; a goods door and slits at the back, two slits in the right gable.',
           min_long_side=MIN_LONG, style=style, labels=[
               L('Smoking spire', (0.5, tip, 0.5), side='left'),
               L('Right gable, two slits', (h.x1 + 1, 3, BR.SIDE_SLIT_U[1] + 0.5), side='left'),
               L('Goods door', (BR.BACK_DOOR_U + 0.5, 1.5, h.z1 + 1), side='right'),
               L('Back slits', (h.x1 - BR.BACK_SLIT_U[0] + 0.5, 3, h.z1 + 1), side='right'),
           ])
    render(w, ortho('front'), 'out/palespire_brewery_front.png', title='Palespire brewery, front elevation',
           note='Block rulers: x across the front, y up from the floor course. The tower stands on the hall\'s front-left corner (x 0).',
           ruler=True, grid=True, min_long_side=MIN_LONG, style=style, labels=[
               L(f'Flue top y {ft}', (0.5, ft + 0.5, -1), side='left'),
               L(f'Spire tip y {tip}', (0.5, tip + 0.5, 0), side='left'),
               L(f'Spire base y {BR.TOWER_TOP + 1}, overhangs 1', (-4, BR.TOWER_TOP + 1.5, 0), side='left'),
               L(f'Tower wall top y {BR.TOWER_TOP}', (-2.5, BR.TOWER_TOP + 0.5, -3), side='left'),
               L(f'Upper storey floor on y {BR.TOWER_FLOOR2}', (-2.5, BR.TOWER_FLOOR2 + 0.5, -3), side='left'),
               L(f'Ridge y {info["ridge_y"]}', (8.5, info['ridge_y'] + 0.5, 0), side='right'),
               L(f'Eaves on y {K.WALL_TOP + 1}', (10.5, K.WALL_TOP + 1.5, -1), side='right'),
               L('Pointed doorway, 3 wide, 4 tall', (8.5, 2.5, 0), side='right'),
               L('Brewing stand (the job block) between cauldrons, inside', (7.5, 1.4, 3), side='right'),
               L('Casks', (10.5, 0.5, -2), side='right'),
           ])
    render(w, ortho('left'), 'out/palespire_brewery_section.png',
           title='Palespire brewery, section through the tower\'s axis (x = 0), seen from the left',
           note=f'The tower\'s two storeys (floors on y {K.FLOOR_Y} and {BR.TOWER_FLOOR2}, the upper level with the hall\'s '
                f'ceiling) open into the hall; the campfire sits closed in the spire\'s top row, out of reach, under an open '
                f'1 x 1 flue, so its smoke rises in game. No stairs or ladders yet.',
           clip={'x': (0, None)}, ruler=True, grid=True, min_long_side=MIN_LONG, style=cut_style, labels=[
               L('Campfire closed in the spire\'s top row', (0, info['fire_y'] + 0.5, 0.5), side='right'),
               L('Open 1 x 1 flue over the fire', (0, ft - 0.5, 0.5), side='right'),
               L('Solid cone of deepslate bricks', (0, 14.5, -1.5), side='left'),
               L('Upper storey, 5 rows of air', (0, 8.5, -1.5), side='left'),
               L('Ground floor', (0, 2.5, -1.5), side='left'),
               L('Left gable wall of the hall', (0, 3, 6.5), side='right'),
           ])
    return w, info


# ---------------------------------------------------------------------- stonemason
def stonemason():
    w, info = SM.build_stonemason()
    P = roles.palette()
    n = K.count(w, P)
    h = info['hall']
    cx, ct = info['crane_x'], info['crane_top']
    sub = (f'{SM.W} x {SM.D} workshop, walls to y {K.WALL_TOP}, a half-pitch roof (ridge y {info["ridge_top"]:g}); '
           f'a {SM.YARD_X[1] - SM.YARD_X[0] + 1} x {SM.YARD_Z[1] - SM.YARD_Z[0] + 1} stone yard with a gantry crane to y {ct}; '
           f'{n} blocks. Sizes are proposals (ESTIMATE); wall height USER.')
    wg = grounded(w)
    render(wg, cam(), 'out/palespire_stonemason_iso.png', title='Palespire stonemason', note=sub,
           scale=ISO_SCALE, min_long_side=MIN_LONG, style=style, labels=[
               L(f'Half-pitch deepslate brick roof, ridge y {info["ridge_top"]:g}', (3.5, 7.6, 2.5), side='left'),
               L('Corner pilaster', (-1, 2.5, -1), side='left'),
               L('Open slits in the gable walls', (0, 3, h.z1 - SM.SIDE_SLIT_U[0] + 0.5), side='left'),
               L('Corbel table under the eaves', (1.5, K.WALL_TOP + 0.5, -1), side='left'),
               L('Two pointed arches on a pier: the open work bay', (3.5, SM.ARCH_SPRING + 1, 0), side='left'),
               L('Stonecutter (the job block), one in each arch', (SM.CUTTERS[1][0] + 0.5, 1.56, SM.CUTTERS[1][1]), side='left'),
               L('Spruce gantry crane: posts, knee braces and beam', (cx + 0.5, ct + 1, 3.5), side='right'),
               L('Hoist chain holding a block of stone bricks', (cx + 0.5, SM.HOIST_LOAD_Y + 1.5, SM.HOIST_Z), side='right'),
               L('Partly cut blocks: slabs and stairs', (14.5, 0.5, 0), side='right'),
               L('Raw stone', (15.5, 1, -1), side='right'),
               L('Stone bricks', (17.5, 1, -1), side='right'),
               L('Stone yard on gravel', (17.5, 0, 2.5), side='right'),
               L('Cobblestone', (19.5, 2, 0), side='right'),
           ])
    render(wg, cam('back-right'), 'out/palespire_stonemason_iso_back.png',
           title='Palespire stonemason, from the back-right',
           note='The yard\'s low stone brick wall closes its right side and back; it is open to the street.',
           min_long_side=MIN_LONG, style=style, labels=[
               L('Cobbled deepslate', (19.5, 2, 7), side='left'),
               L('Low stone brick wall', (SM.YARD_X[1] + 0.5, 1, 3.5), side='left'),
               L('Smooth stone blanks', (12.5, 1, 7.5), side='left'),
               L('Back door', (h.x1 - SM.BACK_DOOR_U + 0.5, 1.5, h.z1 + 1), side='right'),
               L('Right gable, open slits', (h.x1 + 1, 3, SM.SIDE_SLIT_U[1] + 0.5), side='right'),
           ])
    render(w, ortho('front'), 'out/palespire_stonemason_front.png', title='Palespire stonemason, front elevation',
           note='Block rulers: x across the front, y up from the floor course. The yard is on the right.',
           ruler=True, grid=True, min_long_side=MIN_LONG, style=style, labels=[
               L(f'Ridge y {info["ridge_top"]:g}', (4.5, 8.5, 0), side='left'),
               L(f'Eaves on y {K.WALL_TOP + 1}', (0.5, K.WALL_TOP + 1.5, -1), side='left'),
               L(f'Arch: full width to y {SM.ARCH_SPRING}, pointed head y {SM.ARCH_SPRING + 1}', (3.5, SM.ARCH_SPRING + 1.5, 0), side='left'),
               L('Step up to the floor', (2.5, 0.5, -1), side='left'),
               L(f'Crane beam on y {ct}', (cx + 0.5, ct + 0.5, 1), side='right'),
               L('Front crane post (the hoist hangs behind it)', (cx + 0.5, 3.5, SM.CRANE_Z[0]), side='right'),
               L('Yard stacks', (19.5, 1.5, 0), side='right'),
               L('Middle pier', (5.5, 2.5, 0), side='right'),
           ])
    render(w, cam(), 'out/palespire_stonemason_cutaway.png',
           title=f'Palespire stonemason, cutaway: everything above y {CUT_Y} taken off',
           note='The work bay: two stonecutters inside the arches and blocks being worked; the rest of the room is left '
                'open (USER: its use is still undecided).',
           clip={'y': (None, CUT_Y)}, min_long_side=MIN_LONG, style=cut_style, labels=[
               L('Stonecutters', (SM.CUTTERS[0][0] + 0.5, 1.6, SM.CUTTERS[0][1] + 0.5), side='left'),
               L('Blocks being worked', (2.5, 2, 7.5), side='left'),
               L('Spruce floor', (6.5, 1, 6.5), side='left'),
               L('Back door', (h.x1 - SM.BACK_DOOR_U + 0.5, 1.5, h.z1), side='right'),
               L('Crane posts', (cx + 0.5, CUT_Y + 1, SM.CRANE_Z[1] + 0.5), side='right'),
               L('Stacks in the yard', (12.5, 2, 4), side='right'),
           ])
    return w, info


# ---------------------------------------------------------------------- the street
def street(parts):
    """The three side by side (fronts on z 0) with a castle tower at the left end."""
    P = roles.palette()
    w = World()
    tw, tb = stamped(TOWER)                           # its grass left out
    tw.blocks = {(x - tb.box.x0, y, z - tb.box.z0): blk for (x, y, z), blk in tw.blocks.items()}   # its front on z 0
    pieces = [('tower', tw, tb.gothic_tower)] + parts
    cursor = 0
    placed = {}
    for name, pw, info in pieces:
        (x0, _, _), (x1, _, _) = pw.bounds()
        dx = cursor - x0
        K.paste(w, pw, dx, 0)
        placed[name] = (dx, info)
        cursor = x1 + dx + 1 + STREET_GAP
    (bx0, _, bz0), (bx1, _, bz1) = w.bounds()
    w.fill(bx0 - GROUND_MARGIN, -1, PATH_Z[0], bx1 + GROUND_MARGIN, -1, PATH_Z[1], P['path'])
    # a spur from the street to each front door
    for name, u in (('glassmaker', 5), ('brewery', 7), ('stonemason', 5)):
        dx, _ = placed[name]
        for z in range(PATH_Z[1] + 1, -1):
            w.put(dx + u, -1, z, P['path'])
            if name != 'glassmaker':
                w.put(dx + u - 1, -1, z, P['path'])
                w.put(dx + u + 1, -1, z, P['path'])
    K.with_ground(w, GROUND_MARGIN)
    return w, placed


def main():
    gw, gi = glassmaker()
    bw, bi = brewery()
    sw, si = stonemason()
    w, placed = street([('glassmaker', gw, gi), ('brewery', bw, bi), ('stonemason', sw, si)])
    t, tower = placed['tower']
    g, _ = placed['glassmaker']
    b, _ = placed['brewery']
    s, _ = placed['stonemason']
    tx = t + tower.wide / 2
    note = (f'Left to right: a castle tower ({tower.wide} x {tower.deep}, 54 tall) for scale, the glassmaker (to y '
            f'{gi["top"]}), the brewery (flue to y {bi["flue_top"]}) and the stonemason (to y {si["top"]}), '
            f'{STREET_GAP} blocks apart along a 3-wide path. One or two storeys each, well under the castle.')
    render(w, cam(), 'out/palespire_workshops_street.png', title='Palespire workshops: a little street by the castle',
           note=note, scale=STREET_SCALE, min_long_side=MIN_LONG, style=style, labels=[
               L(f'Castle tower, {tower.wide} wide, 54 tall (tower.mason.yaml)', (tx, 40, 0), side='left'),
               L('Glassmaker: stained glass, two kilns', (g + 5.5, 8.5, 0), side='left'),
               L('Kiln stacks', (g - 1.5, gi['stack_top'], 2.5), side='left'),
               L('Brewery: round tower, smoking spire', (b + 0.5, bi['spire_tip'] - 2, -1.5), side='right'),
               L('Brewhouse hall', (b + 7.5, 3.5, 0), side='right'),
               L('Stonemason: open work bay', (s + 5.5, 3, 0), side='right'),
               L('Stone yard and gantry crane', (s + SM.CRANE_X + 0.5, SM.CRANE_TOP + 1, 3.5), side='right'),
               L('The street: a dirt path', (s + 8.5, 0, PATH_Z[0] + 1.5), side='right'),
           ])
    render(w, cam('back-right'), 'out/palespire_workshops_street_back.png',
           title='Palespire workshops, from the back-right', scale=STREET_SCALE, min_long_side=MIN_LONG, style=style,
           note='The backs: a door in each, the stone yard\'s wall, the brewery tower over its hall.',
           labels=[
               L('Stone yard', (s + 16.5, 1, 8), side='left'),
               L('Stonemason', (s + 5.5, 4, 9), side='left'),
               L('Brewery', (b + 5.5, 4, 9), side='right'),
               L('Glassmaker', (g + 5.5, 4, 9), side='right'),
               L('Castle tower', (t + 5.5, 20, 11), side='right'),
           ])


if __name__ == '__main__':
    main()
