"""Palespire twin-tower castle: the parametric builder.

Two square gothic towers of plain stone joined by a lower, set-back,
crenellated curtain wall, after the reference picture (see the style README
for every pixel measurement and its conversion to blocks).

    build_tower(w, ox, oz, P)   one tower, front-left-bottom corner of its shaft at (ox, 0, oz)
    build_curtain(w, x0, x1, P) the curtain wall from x0 to x1 (inclusive)
    build_castle(palette_name)  the whole castle on a grass plot -> (World, info)
    build_single_tower(...)     one tower on its own plot -> (World, info)

Tower massing (every face the same but for the corner slits): two-block
corner pilasters running from
the ground to the belfry, the 7-wide panel between them set back 1 and closed
at the top by a stepped pointed arch, an inner pointed recess set back one
more (the inset wall, the panel's full width) with the quatrefoil, twin
lancets and a column of stair-pair slits at each side, in the inset wall's
corner cells by the pilasters, each slit half a block in from the reveal and
open toward the front or back face (USER), and a plinth flush with the pilasters. On top, a 3 x 3 corner turret over
each corner that overhangs the shaft by 1 on both axes and hangs a stepped
corbel 3 rows down the pilaster; the belfry walls between the turrets are
flush with the pilasters. Deepslate
brick eaves, a spire on every corner turret, a 7 x 7 central storey with
turrets and spires in its corners and the tallest spire in the middle.

Coordinates (repo rules): x left -> right across the front, y up, z into the
build, z = 0 the towers' front face plane. The ground is y = -1 (grass), the
first course of stone is y = 0.

Sources: USER = stated by the user, COUNT = counted in the reference
picture, ESTIMATE = measured in pixels and scaled (or assumed). Scale: 10.8 px
per block across the left tower's front face (119 px = 11 blocks, USER) and
10.5-10.8 px per block up it (square details: glass panes, the quatrefoil's
arms, the plinth openings, the spire tiers); heights are (736 - px) / 10.8
from the left tower's foot, rounded; pixel measurements are in
scenes/palespire/README.md.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

from blockrender import World                       # noqa: E402
import roles                                        # noqa: E402

# ------------------------------------------------------------------ tower shaft
TOWER_W = 11            # USER: the tower base is 11 blocks wide, outer face of one pilaster to the other
TOWER_D = 11            # ESTIMATE: assumed square (both visible faces carry the same pattern)
PIER_W = 2              # COUNT: corner pilasters 2 wide per face (22 px and 20 px at 10.8 px per block)
PANEL_SET = 1           # ESTIMATE: the panel between the pilasters is set back 1 (the right pilaster's reveal, 9-11 px on a receding face)
SHAFT_WALL = 3          # ESTIMATE: pilaster to the inside, so the two recess layers keep a 1-thick back
PLINTH_H = 4            # ESTIMATE: plinth y 0..3 between the pilasters, flush with them (top at 688 px: 47 px = 4.3 rows)
PLINTH_HOLE_U = (2, 4, 6, 8)   # COUNT: 4 openings per face, 1 wide, every other block (167, 190, 211, 232 px)
PLINTH_HOLE_Y = (0, 2)  # ESTIMATE: openings 3 tall (700-732 px: 32 px)
LEDGE_Y = 4             # ESTIMATE: a slab ledge on the plinth top, in front of the recessed panel (the lit band at 688 px)

# the pointed-arch recess on every face (u = 0..10 across the face, left to right)
RECESS_U = (2, 8)       # COUNT: the panel between the pilasters, 7 wide (75 px)
RECESS_Y0 = 4           # ESTIMATE: the panel starts on the plinth
ARCH_SPRING = 23        # ESTIMATE: top of the straight jambs (arch springs at 472 px -> 24.4)
#                         the pointed head steps in 1 a row: y 24 (5 wide), 25 (3), 26 (1); apex at 440 px -> 27.4
INNER_U = (2, 8)        # ESTIMATE / USER: the inset wall, set back 1 more, spans the whole panel between the
#                         pilasters' reveals, symmetric, so it holds a slit column on each side of the lancets
#                         (USER: "Stair-windows here too. so not just the outer walls. all walls have the
#                         stair-windows." and "It looks like there are the stair-windows on this side too, which
#                         likely means the tower should be symmetrical on all the outer walls. Stair-windows on
#                         both sides of the tall pillar-style windows."; earlier USER: "The half width,
#                         stair-windows, should be inset with the other, tall windows. as part if the inset
#                         wall."). On both sides it meets the pilaster's 2-deep reveal, as the picture shows on
#                         the right; the outer panel's frame shows as the 1-block ring round the arch head
INNER_SPRING = 22       # ESTIMATE: one row under the outer arch: head y 23 (5 wide, x 3-7), 24 (3, x 4-6) and a
#                         single-cell apex at y 25 (x 5), each row one in from the outer arch's (y 24-26)
LANCET_U = (4, 6)       # COUNT: two 1-wide lancets with a 1-block mullion
LANCET_Y = (8, 17)      # ESTIMATE: 535-645 px -> 8.4-18.6 with the pointed tips, 10 tall
QUATREFOIL_Y = 20       # ESTIMATE: bottom row (469-512 px -> 20.7-24.7)
QUATREFOIL_ROWS = (1, 3, 3, 1)  # COUNT: row widths bottom to top: 3 wide (33 px), arms 1 block (11 px)
QUATREFOIL_STAIRS = True        # USER: "stairs in the corners not blocks": the stone cells beside the 1-wide
#                                 arms are stairs turned away from the opening, so its outline steps in half
#                                 blocks (3 -> 2 -> 1 wide over 1 row, 46-41 px in the picture)
PUTLOG_U = (2, 8)       # USER: "Make the full block be on the inside column and the stair windows on the inside
#                         column." (pinned on the right tower's slit beside the quatrefoil): the column next to the
#                         lancets (u 3 / u 7) is plain full blocks and the slits sit in the inset wall's edge
#                         cells, u 2 and u 8, by the pilasters' reveals, as in the picture (front face, right: stone
#                         10 px from the lancet's edge at 210 px, slit 221-224 px, stone 4 px to the reveal at
#                         229 px). At depth 2 a face's u 8 is the same cell as the next face's u 2 (the corner of
#                         the inset walls), so each tower corner holds one slit column
#                         (see PUTLOG_STAIRS); it opens toward the front or back face (PUTLOG_OPEN_FACES).
#                         Was u 3 / u 7, one in from the reveal
PUTLOG_H = 2            # USER: "The small windows on the front fender are 2 blocks high not a single block"
PUTLOG_STAIRS = True    # USER: "These are actually stairs. One on the bottom and an upside down one on the top,
#                         to make a skinny half-block window." Each 1 x 2 corner cell is an upright stone stair under
#                         an upside-down one, both INNER-CORNER stairs with the tall back into the wall and the front
#                         quarter at the pilaster's reveal (USER: "Flip the stairs so there is a half block between
#                         the opening and the outside." and "Switch the orientation of the stair block in the same
#                         spot it's in."): solid but for the front quarter half a block in from the reveal, so the
#                         slit shows at u 2.5-3.0 / 8.0-8.5 with half a block of stair between it and the corner,
#                         from the bottom cell's middle to the top cell's, half a block deep, closed behind by the
#                         stair's back half, on the lancet side by the full block at u 3 / u 7 and on the reveal
#                         side by the stair's front quarter. Was the quarter at the cell's outer corner (u 2.0-2.5 /
#                         8.5-9.0, against the reveal). The cell is shared by two faces and no stair shape leaves
#                         that margin toward both, so each corner opens toward one face (PUTLOG_OPEN_FACES) and the
#                         other face meets a plain solid stair side. Outer-corner stairs were tried and rejected:
#                         their open three quarters run the full cell width across the front, so each slit read as
#                         a 1-wide hole. In the game a lone stair keeps a corner shape only when pasted or set with
#                         the debug stick: a block update next to it turns it back into a straight stair
PUTLOG_OPEN_FACES = ('-z', '+z')   # ESTIMATE: the faces the corner slits open toward, the front and back (the
#                                    front faces were where they showed best); the side faces (-x, +x) show solid
#                                    stone in their corner cells
PUTLOG_Y = (6, 9, 12, 15, 18, 21)    # COUNT/ESTIMATE: bottom row of each hole. 6 holes (COUNT), 13-14 px tall with
#                                      14-16 px between them (28-29 px pitch), spanning 494-650 px -> y 8.0-22.4.
#                                      2 tall with a 1-row gap (3-row pitch) is the tightest fit that keeps them
#                                      apart: y 6-7 ... 21-22, the top hole level with the quatrefoil's middle
#                                      rows, one row of panel under the arch head

# ------------------------------------------------------------------ belfry stage
BELFRY_Y0 = 28          # ESTIMATE: underside of the corner turrets (425 px -> 28.8); the shaft is y 0..27
BELFRY_H = 5            # ESTIMATE: belfry walls between the turrets, y 28..32, flush with the pilasters
BELFRY_WIN_U = (3, 5, 7)        # COUNT: three lit slits per face between the turrets (180, 201, 222 px)
BELFRY_WIN_Y = (29, 31) # USER: "There should be a one-block gap here. The windows here are 3 blocks, and the corner
#                         pillar windows are 4 blocks." 3 panes (379-422 px, 14.7 px a pane), bottoms at y 29 level with
#                         the turret slits' (416 px); y 32 stays plain stone, the 1-block gap below the eave band (371 px)
TURRET_W = 3            # COUNT: corner turrets 3 wide per face (35 px and 32 px)
TURRET_OUT = 1          # ESTIMATE: turrets overhang the shaft by 1 on both axes (belfry 137 px = 12.7 -> 13 wide; turret side 8.5 px)
TURRET_TOP = 33         # ESTIMATE: turret walls y 28..33, one row above the belfry walls
TURRET_WIN_Y = (29, 32) # USER (quote at BELFRY_WIN_Y): 4 panes in each turret face (356-416 px, 15 px a pane);
#                         bottoms level with the belfry slits', tops 1 row higher; y 33 is the turret's solid top row
CORBEL_ROWS = 3         # ESTIMATE: the stepped corbel under each turret hangs 3 rows (425-460 px), y 25..27
EAVE_Y = 33             # ESTIMATE: deepslate brick eave band and roof deck (360-377 px)
# Spires (USER): one continuous taper to one peak each, round in plan. Each spire is a list of
# row radii, bottom up: a row holds the cells within that distance of the spire's axis (a disc,
# so the corners drop out); its edge cells are deepslate brick stairs turned inward (outer-corner
# stairs where the edge turns), the inside full blocks, a radius 0 row one block. Then thin wall
# rows and the finial. Radii never grow going up, so there is no second flare.
CORNER_SPIRE = (2.3, 1.5, 1.5, 1.0, 0, 0)       # USER shape / ESTIMATE rows: y 34..39 on the 3 x 3 turret; tips at 274 px -> y 42
CORNER_SPIRE_THIN = 2   # ESTIMATE: deepslate brick wall rows under the finial
FINIAL_H = 1            # ESTIMATE: thin spike on every tip

# ------------------------------------------------------------------ central storey and spires
CENTRAL_W = 7           # ESTIMATE: its corner spires 56 px either side of the axis -> turret centres 3 out from the middle
CENTRAL_H = 5           # ESTIMATE: walls y 34..38 (pale wall 300-350 px), roof deck y 38
CENTRAL_PARAPET_U = (4, 6)      # ESTIMATE: two merlons per face between the turrets, y 39
CENTRAL_WIN_U = (4, 6)  # COUNT: two small windows per face (dark in the picture), 1 wide, open
CENTRAL_WIN_Y = 36      # ESTIMATE: bottom row of each window
CENTRAL_WIN_H = 2       # USER: "These should be two blocks high" (pinned on these windows): y 36-37, under the
#                         storey's top row (y 38) and its merlons (y 39)
CENTRAL_TURRET_W = 3    # ESTIMATE: turrets 3 wide in the storey's corners
CENTRAL_TURRET_TOP = 41 # ESTIMATE: turret walls y 34..41 (tops at 285 px)
CENTRAL_TURRET_WIN_Y = (38, 40)  # ESTIMATE: an open slit in each outer face, 2 deep
CENTRAL_SPIRE = (2.3, 1.5, 1.0, 0)              # USER shape / ESTIMATE rows: y 42..45; tips at 205 px -> y 48
CENTRAL_SPIRE_THIN = 2  # ESTIMATE
MID_BASE = (39, 40)     # ESTIMATE: dark 3 x 3 foot of the tallest spire's body on the storey roof, plain (no flare, USER)
MID_BODY = (41, 45)     # ESTIMATE: pale 3 x 3 body of the tallest spire (232-267 px)
MID_SPIRE = (2.3, 1.5, 1.5, 1.0, 0)             # USER shape / ESTIMATE rows: one roof on the body, y 46..50; tip at 155 px -> y 53
MID_SPIRE_THIN = 2      # ESTIMATE

# ------------------------------------------------------------------ curtain wall
WALL_LEN = 17           # COUNT/ESTIMATE: 180 px between the towers at 10.5-10.6 px per block
WALL_SETBACK = 2        # ESTIMATE: 17 px of the right tower's side face shows in front of the wall: the 2-block pilaster
WALL_T = 3              # ESTIMATE: not visible; a 2-wide walk behind the parapet
# The wall top (USER, pinned on the curtain wall's top in the comparison sheet): "This top looks like
# deepslate bricks, 2 block pilars and one block bottom, in deepslate. Then one block stone brick, and the
# supporting stairs. Your render has stairs, 3 stone blocks, then an additional stone block for the pilar.
# So it's one block too big, and should be split materials." Bottom up: the corbel stairs, ONE row of stone
# bricks, then the deepslate brick parapet: a continuous 1-row base with the merlons on it. The "2 block
# pilars" are read as 2 blocks counting that base row (base + 1 merlon row), which is what makes the top
# "one block too big" (stairs + 4 rows before, stairs + 3 now) and matches the picture: the merlons stand
# about 1.3 blocks above the deepslate row (13-14 px against 10.6 px blocks), the whole stack over the
# corbels about 3.2-3.4 rows (551 -> 515 px). The corbels and everything under them stay put
WALL_CORBEL_Y = 15      # ESTIMATE: machicolation corbels (551-565 px -> y 15-16.4 at 10.6 px per block from the wall's foot at 725 px)
BAND_Y = (16, 16)       # USER: "one block stone brick" over the supporting stairs (was y 16-17)
PARAPET_Y = 17          # USER: the deepslate brick "one block bottom" of the parapet, continuous
MERLON_H = 1            # USER / COUNT: the merlons rise 1 above the base ("2 block pilars" with the base row);
#                         13-14 px tall in the picture against 10.6 px blocks
MERLON_Y = PARAPET_Y + MERLON_H     # top row of the merlons: y 18 (was y 19, "one block too big", USER)
WALL_TOP = PARAPET_Y - 1            # ESTIMATE: walk floor blocks at y 16, walking surface y 17, the parapet
#                                     base's foot: the base is a 1-high breastwork in front of the walk and the
#                                     merlons stand 2 above it (a usable crenellation); the doorways and the
#                                     towers' walk-level floors follow it (was surface y 18)
# Inset arched bays (USER: "These are inset arches in the original, not buttresses", pinned on the
# curtain wall's bays): a flat wall face with a row of arched bays recessed into it; the piers between
# them are the unrecessed face. The dark strips in the picture are each bay's right reveal and the
# shadow beside it (sun from the right), not projecting piers.
BAY = 4                 # COUNT: bay pitch, a 1-wide pier + a 3-wide bay; the bays' right reveals at 318, 362, 402 px
#                         and the right tower's side face (40-45 px apart), slits 291-297, 336-343, 379-385, 419-425 px
BAY_W = 3               # ESTIMATE: slit centre to the bay's right reveal 15 px (1.5 blocks) once the 1-deep shift is
#                         taken off; centres the slit in a 3-wide bay
BAY_X0 = 2              # COUNT/ESTIMATE: the first bay starts 2 in from the wall's left end, so the bays sit at
#                         x +2..4, +6..8, +10..12, +14..16 and the last bay's right reveal is the right tower's side face
#                         (in the picture it runs into it). 17 = 1 + 4 x 4: the left-over block at the left end is
#                         a 1-wide inset against the left tower (the dark strip at 262-271 px, top 586 px = y 13)
BAY_DEPTH = 1           # USER (inset) / ESTIMATE (depth): the reveals show 9-10 px wide, as the right tower's 2-block
#                         side face shows 17-22 px
BAY_Y = (6, 12)         # USER: "Move the arch upside down stairs up one. The top of the arch should be one block not
#                         two blocks high." Full-width rows y 6-12 (ESTIMATE foot: the bay backs and the reveals
#                         reach down to 658-662 px, y 6); was y 6-11
BAY_HEAD = ((13, 1),)   # USER (same quote): the head is one row, y 13: an upside-down stone stair at each side (the
#                         opening narrows half a block) and the middle cell open, top y 14, one solid row (y 14)
#                         under the corbels. Was a 2-row head: stairs at y 12 and a 1-wide apex cell at y 13
END_INSET_Y = (6, 12)   # ESTIMATE: the 1-wide inset at the left end, flat top (586 px = y 13); kept at y 12 with the
#                         raised bay heads: its top now lines up with the bays' full-width rows (both top y 13)
SLIT_Y = (8, 11)        # ESTIMATE: bay slits 4 tall (597-636 px), centred in each bay, 1 deep into the bay's back
# Stone brick stairs at the foot (ESTIMATE; mossy, with leaves round them): (out from the wall face, top row);
# each step is stone bricks capped by a stone brick stair rising toward the wall. In the picture each group
# starts at the foot of a reveal (y 6) and steps down and out (stair tops at 664, 672, 680, 695, 707 px:
# y 5.8 to 1.7); the dark sides between the groups are their left faces. So: a stepped sill in each bay and
# a stepped plinth at each pier's foot that stands one further out.
BAY_SILL = ((0, 5), (1, 3), (2, 1))       # ESTIMATE: in the bay's recess (0 out) at y 5, then down and out
PIER_FOOT = ((1, 5), (2, 3), (3, 1))      # ESTIMATE: at each pier, 1 to 3 out; never above y 6, so no buttress

# ------------------------------------------------------------------ plot
GROUND_MARGIN = 4       # ESTIMATE: grass around the build
FLOORS = (3, WALL_TOP)  # ESTIMATE: interior floor blocks (walking surfaces y 4 and 17, the curtain walk's); belfry floor y 27
# Windows (USER): "The whole tower shouldn't have deepslate blocks in the windows. It looked dark just from
# shadows not deepslate." Every window, slit and plinth opening is open (air), no dark glass; only the
# belfry and turret slits keep their lit yellow glass.
PIER_CORE = 3           # ESTIMATE: a solid 3 x 3 stone pier up the middle of each tower room and of the central
#                         storey, and a solid column in each corner of the tower rooms (assumed; the picture
#                         shows only the outside), so a window looks into a dim bay onto the pier instead of
#                         straight through the tower, or round its corner, to the sky
SEED = 7                # weathering and growth randomness

OPP = {'-z': '+z', '+z': '-z', '-x': '+x', '+x': '-x'}
FACES = ('-z', '+x', '+z', '-x')


def fmap(ox, oz, face, u, d):
    """(x, z) of a cell on a tower face. u runs 0..TOWER_W-1 across the face
    from the left as seen from outside; d is the depth into the wall (0 = the
    pilasters' face, -1 = one block outside it)."""
    W, D = TOWER_W - 1, TOWER_D - 1
    if face == '-z':
        return ox + u, oz + d
    if face == '+z':
        return ox + W - u, oz + D - d
    if face == '-x':
        return ox + d, oz + D - u
    return ox + W - d, oz + u


def _xyz(ox, oz, face, u, y, d):
    x, z = fmap(ox, oz, face, u, d)
    return x, y, z


def face_dir(ox, oz, face, side):
    """World direction ('+x', '-z', ...) of +u (side 1) or -u (side -1) along a face."""
    ux, _, uz = (a - b for a, b in zip(_xyz(ox, oz, face, 1, 0, 0), _xyz(ox, oz, face, 0, 0, 0)))
    return {(1, 0): '+x', (-1, 0): '-x', (0, 1): '+z', (0, -1): '-z'}[(ux * side, uz * side)]


def ring(cx0, cx1, cz0, cz1):
    """Cells on the edge of the rectangle, each with the outward direction."""
    out = []
    for x in range(cx0, cx1 + 1):
        for z in range(cz0, cz1 + 1):
            if x in (cx0, cx1) or z in (cz0, cz1):
                if z == cz0:
                    f = '-z'
                elif z == cz1:
                    f = '+z'
                elif x == cx0:
                    f = '-x'
                else:
                    f = '+x'
                out.append((x, z, f))
    return out


STEP = {'+x': (1, 0), '-x': (-1, 0), '+z': (0, 1), '-z': (0, -1)}


def disc(r):
    """(dx, dz) offsets within distance r of the axis cell (r = 0: the axis)."""
    n = int(r)
    return {(dx, dz) for dx in range(-n, n + 1) for dz in range(-n, n + 1)
            if dx * dx + dz * dz <= r * r + 1e-9}


def disc_row(r):
    """One round spire row: [(dx, dz, kind, props)] with kind 'block' or
    'stairs'. An edge cell open on one side, or on three (an arm tip), is a
    stair with its tall back toward the axis; one open on two adjacent sides
    is an outer-corner stair, its remaining quarter toward the axis; the rest
    (and a 1-cell or 1-wide row) are full blocks."""
    cells = disc(r)
    out = []
    for dx, dz in sorted(cells):
        open_ = [d for d, (sx, sz) in STEP.items() if (dx + sx, dz + sz) not in cells]
        if len(open_) == 1:
            out.append((dx, dz, 'stairs', {'facing': OPP[open_[0]]}))
        elif len(open_) == 3:
            shut = next(d for d in STEP if d not in open_)
            out.append((dx, dz, 'stairs', {'facing': shut}))
        elif len(open_) == 2 and open_[0] != OPP[open_[1]]:
            # face the axis along the longer offset; the corner turns along the other
            a, b = sorted(open_, key=lambda d: -abs(dx if d in ('+x', '-x') else dz))
            out.append((dx, dz, 'stairs', {'facing': OPP[a], 'corner': ('outer', OPP[b])}))
        else:
            out.append((dx, dz, 'block', {}))
    return out


def spire(w, cx, cz, y, radii, P, thin=0, finial_h=0):
    """Round spire on the axis (cx, cz) from height y: one row per radius in
    `radii` (see disc_row; an edge cell that the next row covers is a full
    block, so the outline only ever steps in), then `thin` rows of wall blocks and `finial_h`
    rows of the finial. Blocks already there (a neighbouring turret, the
    eaves) are kept. Returns the tip y."""
    for i, r in enumerate(radii):
        above = disc(radii[i + 1]) if i + 1 < len(radii) else set()
        for dx, dz, kind, props in disc_row(r):
            x, z = cx + dx, cz + dz
            if (x, y, z) in w:
                continue
            if kind == 'stairs' and (dx, dz) not in above:
                w.put(x, y, z, P['roof_stairs'], half='bottom', **props)
            else:
                w.put(x, y, z, P['roof'])
        y += 1
    for k in range(thin):
        w.put(cx, y + k, cz, P['roof_wall'])
    y += thin
    for k in range(finial_h):
        w.put(cx, y + k, cz, P['finial'])
    return y + finial_h - 1


def pointed(u0, u1, y0, spring):
    """(u, y) cells of a pointed opening: straight from y0 to spring, then
    stepping in 1 a row on both sides up to a 1-wide apex (odd width)."""
    cells = [(u, y) for u in range(u0, u1 + 1) for y in range(y0, spring + 1)]
    k = 1
    while u0 + k <= u1 - k:
        cells += [(u, spring + k) for u in range(u0 + k, u1 - k + 1)]
        k += 1
    return cells


def quatrefoil_cells():
    """(u, y) cells of the quatrefoil window, centred on the face."""
    cu = TOWER_W // 2
    cells = []
    for i, width in enumerate(QUATREFOIL_ROWS):
        h = width // 2
        cells += [(u, QUATREFOIL_Y + i) for u in range(cu - h, cu + h + 1)]
    return cells


def quatrefoil_corner_cells():
    """(u, y, half, side) of the stair cells at the quatrefoil's inner
    corners: beside each narrow row, under or over the wider row next to it.
    side is -1 left of the centre, +1 right; half is 'top' when the wider row
    is below (the stair's open quarter is low, toward the opening)."""
    cu = TOWER_W // 2
    rows = QUATREFOIL_ROWS
    out = []
    for i, width in enumerate(rows):
        y = QUATREFOIL_Y + i
        for j, half in ((i - 1, 'top'), (i + 1, 'bottom')):
            if 0 <= j < len(rows) and rows[j] > width:
                for k in range(width // 2 + 1, rows[j] // 2 + 1):
                    out += [(cu - k, y, half, -1), (cu + k, y, half, 1)]
    return out


def outer_cells():
    return pointed(RECESS_U[0], RECESS_U[1], RECESS_Y0, ARCH_SPRING)


def inner_cells():
    return pointed(INNER_U[0], INNER_U[1], RECESS_Y0, INNER_SPRING)


def turret_corbel_cells():
    """(u, y) cells of the stepped corbel on one face, at depth -1: under the
    left turret (u -1..1) the steps narrow toward the corner going down, and
    the same mirrored under the right turret. The lowest cell of each column
    is an upside-down stair."""
    out = []
    top = BELFRY_Y0 - 1
    for i in range(TURRET_W):                       # column i in from the corner
        rows = CORBEL_ROWS - i
        for side_u in (-TURRET_OUT + i, TOWER_W - 1 + TURRET_OUT - i):
            for k in range(rows):
                out.append((side_u, top - k, k == rows - 1))
    return out


def _door_u(face, oz):
    """u of the doorway onto the curtain walk (z = WALL_SETBACK + 1) on a side face."""
    u = (WALL_SETBACK + 1) - oz
    return TOWER_D - 1 - u if face == '-x' else u


def _door_path(face, oz):
    """(u, d) cells of the passage from the walk into the room: straight through
    the wall (depth 0-2), then one step toward the face's middle and into the
    room beside its corner column. Going straight on would cut the corner column,
    which backs the next face's slit windows."""
    u = _door_u(face, oz)
    turn = u + (1 if u < TOWER_W // 2 else -1)
    return [(u, d) for d in range(SHAFT_WALL)] + [(turn, SHAFT_WALL - 1), (turn, SHAFT_WALL)]


def _door_cells(ox, oz, doors):
    """(x, z) cells of the doorway passages onto the curtain walk."""
    return {fmap(ox, oz, f, u, d) for f in doors for u, d in _door_path(f, oz)}


def build_tower(w, ox, oz, P, doors=()):
    """One tower with its shaft's front-left-bottom corner at (ox, 0, oz).

    doors: faces that get a 1 x 2 doorway at the curtain walk level
    (z = WALL_SETBACK + 1), for the face that meets the curtain wall.
    Returns a dict of key heights for labels.
    """
    W, D = TOWER_W, TOWER_D
    x1, z1 = ox + W - 1, oz + D - 1
    top = BELFRY_Y0 - 1                               # shaft's last row: the belfry floor
    sw = SHAFT_WALL
    door_xz = _door_cells(ox, oz, doors)
    # shaft: a solid block, then the hollow inside
    w.fill(ox, 0, oz, x1, top, z1, P['wall'])
    w.clear(ox + sw, 0, oz + sw, x1 - sw, top - 1, z1 - sw)
    for face in FACES:
        def put(u, y, d, b, **kw):
            w.put(*_xyz(ox, oz, face, u, y, d), b, **kw)

        def rm(u, y, d):
            w.remove(*_xyz(ox, oz, face, u, y, d))
        # plinth between the pilasters, flush with them, with its openings
        for u in range(RECESS_U[0], RECESS_U[1] + 1):
            for y in range(PLINTH_H):
                put(u, y, 0, P['base'])
        for u in PLINTH_HOLE_U:
            for y in range(PLINTH_HOLE_Y[0], PLINTH_HOLE_Y[1] + 1):
                # open through the wall: into the room under the first floor
                # (the outer two end against the side walls, 3 deep)
                for d in range(sw):
                    rm(u, y, d)
        # the panel between the pilasters, set back 1, closed by the pointed arch
        for u, y in outer_cells():
            for d in range(PANEL_SET):
                rm(u, y, d)
            put(u, y, PANEL_SET, P['frame'])
        for u in range(RECESS_U[0], RECESS_U[1] + 1):
            put(u, LEDGE_Y, 0, P['ledge'], half='bottom')
        # inner recess, one more back, with the windows in its back
        for u, y in inner_cells():
            rm(u, y, PANEL_SET)
            put(u, y, PANEL_SET + 1, P['wall'])
        # the windows: open (air) through the recess's 1-thick back into the room
        back = PANEL_SET + 1
        for u in LANCET_U:
            for y in range(LANCET_Y[0], LANCET_Y[1] + 1):
                rm(u, y, back)
        for u, y in quatrefoil_cells():
            rm(u, y, back)
        if QUATREFOIL_STAIRS:
            # the corner stairs' tall backs face away from the opening; their
            # open quarter looks into the room behind, like the opening
            for u, y, half, side in quatrefoil_corner_cells():
                away = face_dir(ox, oz, face, side)
                put(u, y, back, P['wall_stairs'], facing=away, half=half)
        # stepped corbels under the corner turrets, hanging down the pilasters
        for u, y, low in turret_corbel_cells():
            if low:
                put(u, y, -TURRET_OUT, P['corbel'], facing=OPP[face], half='top')
            else:
                put(u, y, -TURRET_OUT, P['corbel_block'])
    # stair-pair slits in the inset walls' corner cells, once every face's recess
    # is cut: a face's u 8 is the next face's u 2, so each corner is built once,
    # from the face it ends. Inner-corner stairs, the tall back into the wall and
    # the front quarter at the reveal: open only in the quarter half a block in
    # from the reveal, toward the front or back face (PUTLOG_OPEN_FACES); the
    # other face meets the stair's solid side.
    back = PANEL_SET + 1
    u0 = PUTLOG_U[1]
    for i, face in enumerate(FACES):
        nxt = FACES[(i + 1) % len(FACES)]          # the face whose u 2 this cell is
        shows, other = (face, nxt) if face in PUTLOG_OPEN_FACES else (nxt, face)
        x, z = fmap(ox, oz, face, u0, back)
        by_door = any((x + dx, z + dz) in door_xz for dx, dz in STEP.values())
        for y0 in PUTLOG_Y:
            if by_door and y0 <= WALL_TOP + 2 and y0 + PUTLOG_H - 1 >= WALL_TOP + 1:
                continue                        # it would open into the walk doorway's passage
            for k, y in enumerate(range(y0, y0 + PUTLOG_H)):
                if PUTLOG_STAIRS:
                    # back half away from the showing face, solid front quarter
                    # toward the other face's outside (the reveal)
                    w.put(x, y, z, P['wall_stairs'], facing=OPP[shows], corner=('inner', other),
                          half='bottom' if k == 0 else 'top')
                else:
                    w.remove(x, y, z)
    # floors and the ladder (interior)
    for fy in FLOORS:
        w.fill(ox + sw, fy, oz + sw, x1 - sw, fy, z1 - sw, P['floor'])
    pc = PIER_CORE // 2                              # the solid pier up the middle of the rooms
    w.fill(ox + W // 2 - pc, 0, oz + D // 2 - pc, ox + W // 2 + pc, top - 1, oz + D // 2 + pc, P['wall'])
    for x in (ox + sw, x1 - sw):                    # solid corners: the rooms are four window bays
        for z in (oz + sw, z1 - sw):
            w.fill(x, 0, z, x, top - 1, z, P['wall'])
    lx, lz = ox + sw, oz + D // 2                    # the ladder on the pier's left face, in the left bay
    for y in range(FLOORS[0] + 1, top + 1):
        w.put(lx, y, lz, P['ladder'], wall='+x')
    # belfry: walls flush with the pilasters, lit slits, the floor
    by0, by1 = BELFRY_Y0, BELFRY_Y0 + BELFRY_H - 1
    w.fill(ox + 1, top, oz + 1, x1 - 1, top, z1 - 1, P['floor'])
    w.put(lx, top, lz, P['ladder'], wall='+x')
    for x, z, f in ring(ox, x1, oz, z1):
        for y in range(by0, by1 + 1):
            w.put(x, y, z, P['wall'])
    # corner turrets: 3 x 3, overhanging the shaft corner by TURRET_OUT on both axes
    to = TURRET_OUT
    turret_c = []
    for cx in (ox - to + 1, x1 + to - 1):
        for cz in (oz - to + 1, z1 + to - 1):
            w.fill(cx - 1, by0, cz - 1, cx + 1, TURRET_TOP, cz + 1, P['wall'])
            turret_c.append((cx, cz))
    for face in FACES:
        def put(u, y, d, b, **kw):
            w.put(*_xyz(ox, oz, face, u, y, d), b, **kw)
        for u in BELFRY_WIN_U:
            for y in range(BELFRY_WIN_Y[0], BELFRY_WIN_Y[1] + 1):
                put(u, y, 0, P['window_lit'])
        for u in (-to + 1, W - 1 + to - 1):
            for y in range(TURRET_WIN_Y[0], TURRET_WIN_Y[1] + 1):
                put(u, y, -to, P['window_lit'])
        # eave band: deepslate bricks on the walls, a stair lip in front, a stair step behind
        for u in range(RECESS_U[0], RECESS_U[1] + 1):
            put(u, EAVE_Y, 0, P['roof'])
            put(u, EAVE_Y, -to, P['roof_stairs'], facing=OPP[face], half='bottom')
            put(u, EAVE_Y + 1, 0, P['roof_stairs'], facing=OPP[face], half='bottom')
            put(u, EAVE_Y + 1, 1, P['roof'])
    # stage ladder from the belfry floor up through the roof deck
    sx, sz = ox + 1, oz + D // 2 - 1               # beside the middle slit, not on it
    for y in range(by0, EAVE_Y + 1):
        w.put(sx, y, sz, P['ladder'], wall='-x')
    w.fill(ox + 1, EAVE_Y, oz + 1, x1 - 1, EAVE_Y, z1 - 1, P['roof'])
    w.put(sx, EAVE_Y, sz, P['ladder'], wall='-x')
    # central storey with small open windows, a parapet, turrets in its corners and the tallest spire
    cw = CENTRAL_W
    cx0, cz0 = ox + (W - cw) // 2, oz + (D - cw) // 2
    cx1, cz1 = cx0 + cw - 1, cz0 + cw - 1
    cy0, cy1 = EAVE_Y + 1, EAVE_Y + CENTRAL_H
    w.hollow(cx0, cy0, cz0, cx1, cy1, cz1, P['wall'])
    w.clear(cx0 + 1, cy0, cz0 + 1, cx1 - 1, cy1 - 1, cz1 - 1)
    w.fill(ox + W // 2 - pc, cy0, oz + D // 2 - pc, ox + W // 2 + pc, cy1 - 1, oz + D // 2 + pc, P['wall'])
    tw = CENTRAL_TURRET_W // 2
    for x, z in ((x, z) for x in (cx0, cx1) for z in (cz0, cz1)):
        w.fill(x - tw, cy0, z - tw, x + tw, CENTRAL_TURRET_TOP, z + tw, P['wall'])
    for face in FACES:
        def put(u, y, d, b, **kw):
            w.put(*_xyz(ox, oz, face, u, y, d), b, **kw)
        dc = (D - cw) // 2                          # the storey's face depth
        for u in CENTRAL_WIN_U:
            for y in range(CENTRAL_WIN_Y, CENTRAL_WIN_Y + CENTRAL_WIN_H):
                w.remove(*_xyz(ox, oz, face, u, y, dc))     # open into the storey
        for u in CENTRAL_PARAPET_U:
            put(u, cy1 + 1, dc, P['wall'])
        for u in (dc, W - 1 - dc):                  # the turrets' outer faces
            for y in range(CENTRAL_TURRET_WIN_Y[0], CENTRAL_TURRET_WIN_Y[1] + 1):
                for d in (dc - tw, dc):                     # the turret's outer face and its middle
                    w.remove(*_xyz(ox, oz, face, u, y, d))
    mx, mz = ox + W // 2, oz + D // 2
    w.fill(mx - 1, MID_BASE[0], mz - 1, mx + 1, MID_BASE[1], mz + 1, P['roof'])
    w.fill(mx - 1, MID_BODY[0], mz - 1, mx + 1, MID_BODY[1], mz + 1, P['wall'])
    for x, z in ((mx, mz - 1), (mx, mz + 1), (mx - 1, mz), (mx + 1, mz)):
        w.remove(x, (MID_BODY[0] + MID_BODY[1]) // 2, z)   # a 1-deep opening a face (the middle stays solid)
    mid_tip = spire(w, mx, mz, MID_BODY[1] + 1, MID_SPIRE, P, MID_SPIRE_THIN, FINIAL_H)
    central = [spire(w, x, z, CENTRAL_TURRET_TOP + 1, CENTRAL_SPIRE, P, CENTRAL_SPIRE_THIN, FINIAL_H)
               for x in (cx0, cx1) for z in (cz0, cz1)]
    corner = [spire(w, cx, cz, TURRET_TOP + 1, CORNER_SPIRE, P, CORNER_SPIRE_THIN, FINIAL_H)
              for cx, cz in turret_c]
    # doorways onto the curtain walk
    for face in doors:
        cells = [_xyz(ox, oz, face, u, yy, d) for u, d in _door_path(face, oz)
                 for yy in (WALL_TOP + 1, WALL_TOP + 2)]
        for c in cells:
            w.remove(*c)
        for u, d in _door_path(face, oz):
            # a solid floor under the passage: the turn runs over the top of the
            # lancet behind the curtain wall, which would leave a 1-wide drop
            if _xyz(ox, oz, face, u, WALL_TOP, d) not in w:
                w.put(*_xyz(ox, oz, face, u, WALL_TOP, d), P['wall'])
        # close any open cell in the wall beside the passage, so no window
        # sees out through the doorway
        for x, yy, z in cells:
            for nx, nz in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
                inside = ox + sw <= nx <= x1 - sw and oz + sw <= nz <= z1 - sw
                if (ox <= nx <= x1 and oz <= nz <= z1 and not inside
                        and (nx, yy, nz) not in w and (nx, yy, nz) not in cells):
                    w.put(nx, yy, nz, P['wall'])
    return {
        'shaft_top': top, 'belfry': (by0, by1), 'turret_top': TURRET_TOP, 'eave': EAVE_Y,
        'central': (cy0, cy1), 'corner_tip': max(corner), 'central_tip': max(central),
        'mid_tip': mid_tip, 'x0': ox, 'x1': x1, 'z0': oz, 'z1': z1, 'mid_base_top': MID_BASE[1],
    }


def build_curtain(w, x0, x1, P):
    """The curtain wall from x0 to x1 (inclusive), front face at z = WALL_SETBACK:
    a flat face with a row of inset (recessed) pointed-arch bays, a slit in each,
    stone brick stairs at the foot, then the machicolation corbels, a stone brick
    band and the deepslate brick crenellated parapet."""
    zf, zb = WALL_SETBACK, WALL_SETBACK + WALL_T - 1
    zr = zf + BAY_DEPTH                       # the bays' back face
    w.fill(x0, 0, zf, x1, WALL_TOP, zb, P['wall'])
    bays = []
    xa = x0 + BAY_X0
    while xa + BAY_W - 1 <= x1:
        bays.append((xa, xa + BAY_W - 1))
        xa += BAY
    in_bay = {x for a, b in bays for x in range(a, b + 1)}
    piers = [x for x in range(x0 + BAY_X0 - 1, x1 + 1) if x not in in_bay]
    ends = [x for x in range(x0, x0 + BAY_X0 - 1)]          # the left-over inset at the left end
    slits = [(a + b) // 2 for a, b in bays]
    # the bays: full width, then the stepped head
    for a, b in bays:
        w.clear(a, BAY_Y[0], zf, b, BAY_Y[1], zr - 1)
        for row, cut in BAY_HEAD:
            w.clear(a + cut, row, zf, b - cut, row, zr - 1)
        row = BAY_HEAD[0][0]
        for z in range(zf, zr):
            # half-block step: upside-down stairs, tall back toward the pier
            w.put(a, row, z, P['wall_stairs'], facing='-x', half='top')
            w.put(b, row, z, P['wall_stairs'], facing='+x', half='top')
    for x in ends:
        w.clear(x, END_INSET_Y[0], zf, x, END_INSET_Y[1], zr - 1)
    for x in slits:
        # 1 deep into the bay's back; the wall's back layer closes it, so no daylight through
        w.clear(x, SLIT_Y[0], zr, x, SLIT_Y[1], zb - 1)
    # the foot: a stepped sill in each bay (and the end inset), a stepped plinth at each pier
    def step(x, out, top):
        z = zf - out
        if top > 0:
            w.fill(x, 0, z, x, top - 1, z, P['base'])
        w.put(x, top, z, P['foot_stairs'], facing='+z')
    for x in sorted(in_bay) + ends:
        for out, top in BAY_SILL:
            step(x, out, top)
    for x in piers:
        for out, top in PIER_FOOT:
            step(x, out, top)
    # machicolation: corbels, the projecting band, the crenellated parapet
    zp = zf - 1
    for x in range(x0, x1 + 1):
        if (x - x0) % 2 == 0:
            w.put(x, WALL_CORBEL_Y, zp, P['trim_corbel'], facing='+z', half='top')
        for y in range(BAND_Y[0], BAND_Y[1] + 1):
            w.put(x, y, zp, P['trim'])
        w.put(x, PARAPET_Y, zp, P['parapet'])
        if (x - x0) % 2 == 0:
            for y in range(PARAPET_Y + 1, MERLON_Y + 1):
                w.put(x, y, zp, P['parapet'])
        w.put(x, WALL_TOP + 1, zb, P['parapet'])
    return {'zf': zf, 'zb': zb, 'zr': zr, 'bays': bays, 'piers': piers, 'ends': ends, 'slits': slits}


def weather(w, name):
    for i, (old, new, share, ymax) in enumerate(roles.WEATHERING.get(name, [])):
        w.replace(old, new, share, seed=SEED + i,
                  where=(lambda x, y, z, ymax=ymax: ymax is None or y <= ymax))


def growth(w, P, cells):
    """Leafy growth on the grass at the given (x, z) cells (only where empty)."""
    for x, z, hgt in cells:
        for y in range(hgt):
            if (x, y, z) not in w:
                w.put(x, y, z, P['growth'])


def ground(w, P, x0, x1, z0, z1):
    w.fill(x0 - GROUND_MARGIN, -1, z0 - GROUND_MARGIN, x1 + GROUND_MARGIN, -1, z1 + GROUND_MARGIN,
           P['ground'])


def build_castle(palette_name=roles.DEFAULT, with_ground=True):
    """The twin-tower castle: left tower, curtain wall, right tower, on grass
    (with_ground=False leaves the grass plot out, for the 3D exports).
    Returns (World, info)."""
    P = roles.palette(palette_name)
    w = World()
    lx = 0
    wx0 = lx + TOWER_W
    wx1 = wx0 + WALL_LEN - 1
    rx = wx1 + 1
    left = build_tower(w, lx, 0, P, doors=('+x',))
    right = build_tower(w, rx, 0, P, doors=('-x',))
    # the curtain wall's ends sit against the towers' side faces: fill their
    # recesses where the wall covers them, so the walk has no holes
    for face, ox in (('+x', lx), ('-x', rx)):
        for u in range(TOWER_D):
            for d in range(PANEL_SET + 1):
                for y in range(0, WALL_TOP + 1):
                    x, z = fmap(ox, 0, face, u, d)
                    if WALL_SETBACK <= z <= WALL_SETBACK + WALL_T - 1 and (x, y, z) not in w:
                        w.put(x, y, z, P['wall'])
    wall = build_curtain(w, wx0, wx1, P)
    weather(w, palette_name)
    zf = wall['zf']
    cells = []
    for i, x in enumerate(range(wx0, wx1 + 1)):
        # leaves in front of the bay sills, between the pier plinths
        if x not in wall['piers'] and i % 3 != 1:
            cells.append((x, zf - len(BAY_SILL), 1 + (i % 2)))
    for x in (lx + 1, lx + 9, rx + 1, rx + 9):
        cells.append((x, -1, 1))
    growth(w, P, cells)
    x1 = rx + TOWER_W - 1
    if with_ground:
        ground(w, P, lx, x1, 0, TOWER_D - 1)
    info = {'left': left, 'right': right, 'wall': wall, 'wall_x': (wx0, wx1),
            'x1': x1, 'palette': palette_name,
            'count': sum(1 for _, b in w.items() if b.name != P['ground'])}
    return w, info


def build_single_tower(palette_name=roles.DEFAULT, with_ground=True):
    """One tower on its own grass plot. Returns (World, info)."""
    P = roles.palette(palette_name)
    w = World()
    t = build_tower(w, 0, 0, P)
    weather(w, palette_name)
    growth(w, P, [(1, -1, 1), (9, -1, 1), (-1, 3, 1)])
    if with_ground:
        ground(w, P, 0, TOWER_W - 1, 0, TOWER_D - 1)
    return w, {'tower': t, 'palette': palette_name,
               'count': sum(1 for _, b in w.items() if b.name != P['ground'])}
