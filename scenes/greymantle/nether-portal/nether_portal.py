"""Nether portal hall with a Nether storage vault: renders.

    python -m blockrender scenes/greymantle/nether-portal/nether_portal.py

    out/nether_portal_iso.png             the hall from the front-left
    out/nether_portal_iso_rear.png        the hall from the back-right
    out/nether_portal_front.png           front elevation with a height ruler
    out/nether_portal_plan_main.png       main-floor plan: the hall, the portal bay, the stair opening
    out/nether_portal_plan_vault.png      vault plan: chests, work row, display island, stair foot
    out/nether_portal_section_stair.png   section along the stair (from the left): hall over vault
    out/nether_portal_section_portal.png  section across the portal bay, the portal face on (from the front)
    out/nether_portal_cutaway_hall.png    the portal floor: hall cut low, bay to its wall top, roofs off
    out/nether_portal_cutaway_vault.png   the vault cut at y -4, its front and left walls taken away

The 3D files (Litematica, structure .nbt, viewer) come from export_nether_portal.py.
All dimensions are the named constants in nether_portal_kit.py (ESTIMATE / COUNT tags there).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import nether_portal_kit as K                        # noqa: E402
from blockrender import World, render, iso, ortho, L, Style   # noqa: E402

OUT = 'out'
LABEL_SIZE = 24         # ESTIMATE (view only): label font px
SC_ISO, SC_FRONT, SC_PLAN, SC_SEC, SC_CUT, SC_VAULT = 46, 44, 80, 50, 58, 84   # ESTIMATE (view only): px per block
ISO_YAW, ISO_PITCH = 38, 28     # ESTIMATE (view only)
CUT_YAW, CUT_PITCH = 25, 34    # ESTIMATE (view only): the hall cutaway looks over the cut arch at the portal
CUT_HALL_Y = 4          # ESTIMATE (view only): the hall's walls and the arch cut at y 4 (beams and arch head off) in the cutaway
PLOT_RGB, USABLE_RGB = (200, 70, 50), (60, 120, 200)   # ESTIMATE (view only): dashed plot edge and usable 12 x 12
ROSE = {'-z': 'N', '+x': 'E', '+z': 'S', '-x': 'W'}   # ESTIMATE: compass with the export's placement (front to the north)
style = Style(label_size=LABEL_SIZE, label_gap=12, ao=0.30, glow=0.40)

w, info = K.build()
MID, PZ, VB = K.MID, K.PORTAL_Z, K.VB
treads = info['treads']
zfmt = lambda z: f'z{z}'                          # noqa: E731
yfmt = lambda y: f'y{y}'                          # noqa: E731
U0, U1 = K.USABLE
sub = (f'{info["count"]} blocks; one {K.PLOT} x {K.PLOT} plot, everything above ground on the usable '
       f'{U1 - U0 + 1} x {U1 - U0 + 1} inside the {K.BORDER}-block border (the walkway: dirt path on the outer block, grass).\nHall {K.HX1 - K.HX0 + 1} x {K.HZ1 - K.HZ0 + 1} '
       f'(ridge y={K.RIDGE_Y}) and a {K.BX1 - K.BX0 + 1} x {K.BZ1 - K.BZ0 + 1} portal bay (ridge y={K.BAY_RIDGE_Y}), '
       f'main floor y=0; portal {K.PORTAL_IN_W} x {K.PORTAL_IN_H} in a {K.FRAME_W} x {K.FRAME_H} obsidian frame '
       f'on a one-step dais; vault under the whole plot, {K.VX1 - K.VX0 - 1} x {K.VZ1 - K.VZ0 - 1} inside, floor y={VB}, '
       f'{K.VAULT_TOP - VB + 1} clear; {K.STAIR_TREADS}-tread stair.\n'
       f'Design proposal: every size an estimate but the plot rules and the vault\'s extent')
TRIM = 'polished blackstone brick'


def plot_guides(y=0):
    """Dashed outlines on the ground: the plot edge (16 x 16) and the usable 12 x 12."""
    out = []
    for (a, b), rgb in (((0, K.PLOT), PLOT_RGB), ((U0, U1 + 1), USABLE_RGB)):
        pts = [(a, y, a), (b, y, a), (b, y, b), (a, y, b)]
        out += [(pts[i], pts[(i + 1) % 4], rgb) for i in range(4)]
    return out


def cut(world, keep):
    out = World()
    out.blocks = {p: b for p, b in world.blocks.items() if keep(*p, b)}
    return out


def chest_point(i, y=VB + 1.5, dz=0.5):
    a, b, facing, _ = K.CHESTS[i]
    return ((a[0] + b[0]) / 2 + 0.5, y, (a[1] + b[1]) / 2 + dz)


def main():
    os.makedirs(OUT, exist_ok=True)
    above = {'y': (-1, None)}
    zf = K.HZ0
    bz0, bz1 = K.BZ0, K.BZ1
    # --- iso views --------------------------------------------------------------
    render(w, iso('front-left', yaw=ISO_YAW, pitch=ISO_PITCH), f'{OUT}/nether_portal_iso.png',
           scale=SC_ISO, style=style, clip=above,
           title='Nether portal hall: from the front-left (design proposal)', note=sub,
           labels=[
               L(f'Portal bay gable, ridge y={K.BAY_RIDGE_Y}, crossing the hall roof', (MID + 0.5, K.BAY_RIDGE_Y + 0.5, bz0 + 2), 'right'),
               L('Purple-glass round window over the portal', (MID + 0.5, K.BAY_GABLE_WIN + 0.5, bz0), 'left'),
               L(f'Hall roof: 45-degree deepslate tiles, ridge along x, y={K.RIDGE_Y}', (K.HX1 - 2, K.RIDGE_Y + 0.5, 6.5), 'right'),
               L('Side gable windows', (K.HX0, K.GABLE_WIN_Y + 1, K.GABLE_WIN_ZS[0] + 1), 'left'),
               L('Two-step buttress, blackstone weathering', (K.BX0 - 2, K.BUTTRESS_SIDE_H[1] - 1.5, K.BUTTRESS_SIDE_Z + 0.5), 'left'),
               L(f'Diorite band (y={K.WALL_TOP}) and quoins', (K.HX0, K.WALL_TOP - 2.5, zf), 'left'),
               L(f'Cobblestone plinth, {K.BASE_ROWS} rows', (K.HX0 + 1.5, 0.5, zf), 'left'),
               L('Cobbled apron, andesite path to the door', (K.COURT[0] + 2.5, -0.5, K.COURT[2] + 0.5), 'left'),
               L(f'{K.BORDER}-block walkway: dirt path on the outer block, grass inside it', (1, -0.5, 0.5), 'left'),
               L('Gabled deepslate hood on diorite corbels', (MID + 0.5, K.DOOR_HOOD_Y + 1, zf - 1), 'right'),
               L('Dark-oak door in diorite jambs', (MID + 0.5, 1, zf), 'right'),
               L('Windows under chiseled heads', (K.FRONT_WIN_XS[1] + 0.5, K.WIN_Y + 1, zf), 'right'),
               L('Lantern posts on the apron ends', (K.LAMP_POSTS[0][0] + 0.5, 2.5, K.LAMP_POSTS[0][1] + 0.5), 'left'),
           ])
    render(w, iso('back-right', yaw=ISO_YAW, pitch=ISO_PITCH), f'{OUT}/nether_portal_iso_rear.png',
           scale=SC_ISO, style=style, clip=above,
           title='Nether portal hall: from the back-right', note=sub,
           labels=[
               L(f'Portal bay ridge y={K.BAY_RIDGE_Y}', (MID + 0.5, K.BAY_RIDGE_Y + 1, bz1 - 1), 'left'),
               L('Hall roof, ridge along x', (K.HX1 - 1, K.RIDGE_Y + 0.5, 6.5), 'left'),
               L('Hall side gable (right)', (K.HX1 + 1, K.WALL_TOP + 2, 4.5), 'left'),
               L('Lancet window in the bay side', (K.BX1 + 1, K.LANCET_Y + 2, K.LANCET_Z + 0.5), 'left'),
               L('Two-step side buttress', (K.BX1 + 3, K.BUTTRESS_SIDE_H[1] - 1.5, K.BUTTRESS_SIDE_Z + 0.5), 'left'),
               L('Back gable: purple-glass round window', (MID + 0.5, K.BAY_GABLE_WIN + 0.5, bz1 + 1), 'right'),
               L(f'Polished-blackstone-brick band on the bay (y={K.BAY_TOP})', (K.BX0 + 1.5, K.BAY_TOP + 0.5, bz1 + 1), 'right'),
               L('Buttresses with blackstone caps, either side of the portal', (K.BUTTRESS_BACK_XS[0] + 0.5, K.BUTTRESS_BACK_H - 0.5, bz1 + 2), 'right'),
               L('Diorite quoins', (K.BX1 + 1, K.BAY_TOP - 3.5, bz1 + 1), 'right'),
           ])
    # --- front elevation --------------------------------------------------------------
    render(w, ortho('front'), f'{OUT}/nether_portal_front.png', scale=SC_FRONT, ruler=True, grid=True,
           ruler_vfmt=yfmt, ruler_vtitle='height above the main floor', style=style, clip=above,
           title='Nether portal hall: front elevation', note=sub,
           labels=[
               L(f'Portal bay ridge y={K.BAY_RIDGE_Y}', (MID + 0.5, K.BAY_RIDGE_Y + 0.5, bz0), 'right'),
               L(f'Purple-glass round window y {K.BAY_GABLE_WIN - 1}..{K.BAY_GABLE_WIN + 1}', (MID - 0.5, K.BAY_GABLE_WIN + 0.5, bz0), 'left'),
               L(f'Hall ridge y={K.RIDGE_Y}', (K.HX1 - 1.5, K.RIDGE_Y + 0.5, zf - 1), 'right'),
               L(f'Eaves y={K.ROOF_Y}, overhang {K.OVERHANG}', (K.HX0 - 0.5, K.ROOF_Y + 0.5, zf - 1), 'left'),
               L(f'Diorite band y={K.WALL_TOP}', (K.HX0 + 1.5, K.WALL_TOP + 0.5, zf), 'left'),
               L(f'Windows y {K.WIN_Y}..{K.WIN_Y + K.WIN_H - 1}', (K.FRONT_WIN_XS[0] + 0.5, K.WIN_Y + 1, zf), 'left'),
               L(f'Plinth y 0..{K.BASE_ROWS - 1}', (K.HX0 + 0.5, 0.5, zf), 'left'),
               L(f'Hall {K.HX1 - K.HX0 + 1} wide, x {K.HX0}..{K.HX1}', (K.HX1 - 0.5, K.WALL_TOP - 1.5, zf), 'right'),
               L(f'Hood y {K.DOOR_HOOD_Y}..{K.DOOR_HOOD_Y + 1} on diorite corbels', (MID + 0.5, K.DOOR_HOOD_Y + 0.5, zf - 1), 'right'),
               L('Door, 2 high, chiseled head', (MID + 0.5, 1.5, zf), 'right'),
               L('Bay buttresses beyond', (K.BX1 + 2.5, K.BUTTRESS_SIDE_H[1] - 0.5, K.BUTTRESS_SIDE_Z), 'right'),
               L('Lantern post', (K.LAMP_POSTS[0][0] + 0.5, 1.5, K.LAMP_POSTS[0][1]), 'left'),
           ])
    # --- plans ---------------------------------------------------------------------------
    t_top, t_bot = treads[-1], treads[0]
    plan_clip = {'x': (-1, K.PLOT), 'z': (-1, K.PLOT)}
    kw = dict(style=style, ruler=True, grid=True, compass=ROSE, ruler_vfmt=zfmt, scale=SC_PLAN)
    dx0, dx1, dz0, dz1 = K.DAIS
    render(w, ortho('top'), f'{OUT}/nether_portal_plan_main.png', clip=dict(plan_clip, y=(None, 3)), guides=plot_guides(4),
           title='Main floor plan (cut at y=4): the hall, the portal bay, the stair opening', note=sub,
           labels=[
               L(f'Nether portal: {K.PORTAL_IN_W} wide, plane along x at z={PZ}, against the back wall', (MID + 0.5, 3, PZ + 0.5), 'right'),
               L(f'Pointed {TRIM} arch round the frame', (K.SURROUND_X[1] + 0.5, 3, PZ + 0.5), 'right'),
               L(f'Dais: {TRIM}s, one step up', (dx1 - 0.5, K.DAIS_Y + 0.9, dz0 + 1.5), 'right'),
               L('Soul lanterns on the dais corners', (K.DAIS_LANTERNS[1][0] + 0.5, 3, K.DAIS_LANTERNS[1][1] + 0.5), 'right'),
               L('Step: blackstone stairs in the arch', (dx1 - 1.5, 0.5, K.STEP_Z + 0.5), 'right'),
               L('Brewing stand (fire resistance)', (K.BREWING[0] + 0.5, 1, K.BREWING[1] + 0.5), 'right'),
               L('Armour stand (gold boots)', (K.ARMOUR[0] + 0.5, 1.5, K.ARMOUR[1] + 0.5), 'right'),
               L('Chests: the travel kit', (K.KIT_CHESTS[0][0] + 0.5, 1, K.KIT_CHESTS[0][1] + 1), 'right'),
               L('Bay buttresses', (K.BX1 + 2.5, 3, K.BUTTRESS_SIDE_Z + 0.5), 'right'),
               L(f'Stair down to the vault: top tread z={t_top[2]}, flush with the floor', (t_top[0] + 0.5, 0, t_top[2] + 0.5), 'left'),
               L('Stairwell opening: the flight below', (K.STAIR_X + 0.5, -2, 7.5), 'left'),
               L('Stone-brick wall rail round the opening', (K.STAIR_X + 1.5, 1, 6.5), 'left'),
               L('Lancet window', (K.BX0 + 0.5, 3, K.LANCET_Z + 0.5), 'left'),
               L('Side windows', (K.HX0 + 0.5, 3, K.SIDE_WIN_ZS[1] + 0.5), 'left'),
               L('Door on the centre line', (MID + 0.5, 1, K.HZ0 + 0.5), 'left'),
               L('Cobbled apron and lantern posts', (K.LAMP_POSTS[0][0] + 0.5, 2, K.LAMP_POSTS[0][1] + 0.5), 'left'),
               L(f'Path ring (outer block) and grass border: {K.BORDER}-block walkway (plot edge red, usable {U1 - U0 + 1} x {U1 - U0 + 1} blue)', (0.5, -0.5, 7.5), 'left'),
               L('Andesite door path on across the grass to the path ring', (MID + 0.5, -0.5, 1.5), 'left'),
           ], **kw)
    vcut = K.VAULT_TOP
    ix0, ix1, iz0, iz1 = K.ISLAND
    right = [i for i, ch in enumerate(K.CHESTS) if ch[2] == '-x']
    back = [i for i, ch in enumerate(K.CHESTS) if ch[2] == '-z']
    front = [i for i, ch in enumerate(K.CHESTS) if ch[2] == '+z']
    vw = K.VX1 - K.VX0 - 1
    render(w, ortho('top'), f'{OUT}/nether_portal_plan_vault.png', clip=dict(plan_clip, y=(None, vcut)),
           title=(f'Vault plan (floor y={VB}, cut at y={vcut + 1}): Nether storage under the whole plot, '
                  f'{vw} x {K.VZ1 - K.VZ0 - 1} inside'), note=sub,
           labels=[L(K.CHESTS[i][3], chest_point(i, vcut), 'right') for i in right] + [
               L(K.CHESTS[i][3], chest_point(i, vcut, 0.75), 'left' if k < 3 else 'right')
               for k, i in enumerate(back)] + [
               L(K.CHESTS[i][3], chest_point(i, vcut, 0.25), 'left' if k < 3 else 'right')
               for k, i in enumerate(front)] + [
               L('Smithing table: netherite upgrades', (K.SMITHING[0] + 0.5, VB + 1, K.SMITHING[1] + 0.5), 'left'),
               L('Blast furnace: ancient debris to scrap', (K.BLAST[0] + 0.5, VB + 1, K.BLAST[1] + 0.5), 'left'),
               L('Drop-off barrel at the stair foot', (K.DROP_OFF[0] + 0.5, VB + 1, K.DROP_OFF[1] + 0.5), 'left'),
               L(f'Stair: {K.STAIR_TREADS} treads up to the portal floor, in a walled slot', (K.STAIR_X + 0.5, vcut, 7.5), 'left'),
               L(f'Stair foot: landing z={t_bot[2] + 1}', (K.STAIR_X + 0.5, VB, t_bot[2] + 1.5), 'left'),
               L(f'{K.STAIR_WALL[1] - K.STAIR_WALL[0] + 1}-thick wall under the hall\'s left wall', (K.STAIR_WALL[0] + 1, vcut, 6.5), 'left'),
               L('Overflow barrels in the four corners', (K.BARRELS[0][0] + 0.5, VB + 2, K.BARRELS[0][1] + 0.5), 'left'),
               L('Display island (see the vault cutaway)', (ix0 + 0.5, VB + 1, iz0 + 0.5), 'left'),
               L('Nether wart on soul sand', (ix0 + 1.5, VB + 0.5, K.WART_Z + 0.5), 'left'),
               L('Pillars under the hall walls', (K.PILLARS[1][0] + 0.5, vcut, K.PILLARS[1][1] + 0.5), 'right'),
               L('Hanging lanterns', (K.VAULT_LANTERNS[2][0] + 0.5, vcut, K.VAULT_LANTERNS[2][1] + 0.5), 'right'),
           ], **kw)
    # --- sections ---------------------------------------------------------------------
    sx = K.STAIR_X
    render(w, ortho('left'), f'{OUT}/nether_portal_section_stair.png', scale=SC_SEC, ruler=True, grid=True,
           ruler_vfmt=yfmt, ruler_vtitle='height above the main floor', style=style,
           clip={'x': (sx, None), 'z': (-1, K.PLOT), 'y': (VB - 2, None)},
           title=f'Section along the stair (cut at x={sx}, seen from the left; front of the hall on the right)',
           note=(f'{K.STAIR_TREADS} treads, rise 1 run 1, from the main floor (y=0, top tread z={t_top[2]}) '
                 f'down to the vault (y={VB}, landing z={t_bot[2] + 1}, under the portal bay); {K.HEADROOM} clear rows '
                 f'over every tread; vault {K.VAULT_TOP - VB + 1} clear under a 2-thick floor, '
                 f'from the plot\'s front edge to its back edge'),
           labels=[
               L('Main floor y=0 (floor blocks y=-1)', (sx, -0.9, K.IZ0 + 0.5), 'right'),
               L(f'Vault walking level y={VB}: polished deepslate floor y={VB - 1}, slab under', (sx, VB - 0.5, K.IZ1 + 3.5), 'left'),
               L('Ceiling y=-2 and main floor y=-1: 2 thick', (sx, -1.5, bz0 + 2.5), 'left'),
               L(f'Bottom tread y={t_bot[1]}, landing behind it', (sx, t_bot[1] + 0.5, t_bot[2] + 0.5), 'left'),
               L(f'Top tread y={t_top[1]}, flush with the floor', (sx, t_top[1] + 0.7, t_top[2] + 0.5), 'right'),
               L('Treads: polished diorite stairs', (sx, treads[2][1] + 0.5, treads[2][2] + 0.5), 'right'),
               L('Deepslate-brick fill under the flight', (sx, VB + 0.5, treads[3][2] + 0.5), 'right'),
               L('Hall back wall: the flight runs on under it', (sx, 1.5, K.HZ1 + 0.5), 'left'),
               L('Hall roof, ridge along x', (sx, K.RIDGE_Y + 0.5, 6.5), 'right'),
               L(f'Portal bay: walls to y={K.BAY_TOP}, ridge y={K.BAY_RIDGE_Y}', (K.BX0, K.BAY_TOP - 1.5, bz1 - 1), 'left'),
               L('Lancet window', (K.BX0, K.LANCET_Y + 2, K.LANCET_Z + 0.5), 'left'),
               L('Back-wall chests in the vault', (sx, VB + 1.5, K.CHESTS[back[0]][0][1] + 0.5), 'left'),
               L('Front-wall chests, under the border', (sx, VB + 1.5, K.CHESTS[front[0]][0][1] + 0.5), 'right'),
           ])
    vz = K.STAIR_BOTTOM_Z + 1                            # the vault is cut at the stair foot's landing row
    wp = cut(w, lambda x, y, z, b: z >= (PZ - 2 if y >= -1 else vz))
    render(wp, ortho('front'), f'{OUT}/nether_portal_section_portal.png', scale=SC_SEC, ruler=True, grid=True,
           ruler_vfmt=yfmt, ruler_vtitle='height above the main floor', style=style,
           clip={'x': (-1, K.PLOT), 'y': (VB - 2, None)},
           title=(f'Section across the portal bay (cut at z={PZ - 2}, the vault at z={vz}, '
                  f'seen from the front)'),
           note=(f'portal {K.PORTAL_IN_W} x {K.PORTAL_IN_H} inside a {K.FRAME_W} x {K.FRAME_H} obsidian frame '
                 f'(14 obsidian; the 4 corners are decorative crying obsidian), bottom row sunk in a one-step dais, '
                 f'a pointed {TRIM} arch round it; the vault below, the stair foot on the left'),
           labels=[
               L(f'Nether portal blocks, y {K.FY0 + 1}..{K.FY0 + K.PORTAL_IN_H}', (MID + 0.5, 2.5, PZ), 'left'),
               L('Obsidian frame, crying-obsidian corners', (K.FX0 + 0.5, K.FY1 + 0.5, PZ), 'left'),
               L(f'Pointed arch: {TRIM}s, gilded-blackstone key', (MID + 0.5, K.SURROUND_KEY_Y + 0.5, PZ), 'left'),
               L(f'Dais y={K.DAIS_Y}, frame bottom row sunk in it', (K.FX0 + 1.5, K.DAIS_Y + 0.5, PZ - 2), 'left'),
               L('Soul lantern on a blackstone post', (K.DAIS_LANTERNS[1][0] + 0.5, K.DAIS_Y + 2.5, K.DAIS_LANTERNS[1][1] + 0.5), 'right'),
               L('Lantern on a chain from the ridge', (MID + 0.5, K.CHAIN_LANTERN[2] + 0.5, K.CHAIN_LANTERN[1] + 0.5), 'right'),
               L('Back gable and its round window', (MID + 1.5, K.BAY_GABLE_WIN + 0.5, bz1), 'right'),
               L(f'Blackstone band y={K.BAY_TOP}', (K.BX0 + 0.5, K.BAY_TOP + 0.5, PZ - 2), 'left'),
               L('Back-wall chests, 2 high', (K.CHESTS[back[-1]][1][0] + 0.5, VB + 0.5, K.VZ1), 'right'),
               L('Right-wall chests', (K.VX1 - 0.5, VB + 1.5, vz), 'right'),
               L(f'Vault: {K.VX1 - K.VX0 - 1} wide inside, {K.VAULT_TOP - VB + 1} clear, deepslate-brick walls on the plot edge',
                 (K.VX0 + 0.5, VB + 2.5, vz), 'left'),
               L('Stair foot landing under the bay', (K.STAIR_X + 0.5, VB + 0.3, K.STAIR_BOTTOM_Z + 1.5), 'left'),
               L('Drop-off barrel on the left wall', (K.DROP_OFF[0] + 0.5, VB + 0.5, K.DROP_OFF[1]), 'left'),
           ])
    # --- cutaways ---------------------------------------------------------------------
    def hall_keep(x, y, z, b):
        if b.name.startswith('deepslate_tile') and y > K.WALL_TOP:
            return False                                 # the roofs
        if z <= bz0 and y > CUT_HALL_Y:
            return False                                 # the hall and the arch head, cut low so the bay shows
                                                         # over them (v4: the narrower bay hid the portal)
        x_min = K.BX0 if z > bz0 else K.HX0
        return -2 <= y <= K.BAY_TOP and zf < z < K.PLOT and x_min < x < K.PLOT
    wh = cut(w, hall_keep)
    render(wh, iso('front-left', yaw=CUT_YAW, pitch=CUT_PITCH), f'{OUT}/nether_portal_cutaway_hall.png',
           scale=SC_CUT, style=style,
           title=(f'The portal floor: hall and arch cut at y={CUT_HALL_Y}, the bay at its wall top, roofs, '
                  f'front and left walls taken away'), note=sub,
           labels=[
                              L('Lantern on a chain from the ridge', (MID + 0.5, K.CHAIN_LANTERN[2] + 0.5, K.CHAIN_LANTERN[1] + 0.5), 'right'),
               L('Diorite arch into the portal bay (head cut away)', (K.ARCH_X1 + 1.5, CUT_HALL_Y - 0.5, bz0), 'right'),
               L('Soul lanterns on the dais', (K.DAIS_LANTERNS[1][0] + 0.5, K.DAIS_Y + 2.5, K.DAIS_LANTERNS[1][1] + 0.5), 'right'),
               L('Travel kit chests, brewing stand, armour stand', (K.IX1 + 0.5, 1, K.BREWING[1] + 0.5), 'right'),
               L(f'Nether portal, {K.PORTAL_IN_W} x {K.PORTAL_IN_H}, against the bay back wall', (MID - 0.5, 2.5, PZ), 'left'),
               L(f'Pointed {TRIM} arch round the frame', (K.FX0 + 0.5, K.FY1 + 2.5, PZ), 'left'),
               L('Obsidian frame, crying-obsidian corners', (K.FX1 + 0.5, K.FY1 + 0.5, PZ), 'right'),
               L('Dais, one step up', (K.DAIS[0] + 1.5, K.DAIS_Y + 1, K.DAIS[2] + 0.5), 'left'),
               L('Stair down to the vault', (K.STAIR_X + 0.5, 0, t_top[2] + 1.5), 'left'),
               L('Wall rail round the stairwell', (K.STAIR_X + 1.5, 1, 7.5), 'left'),
               L('Stone-brick floor (y=-1)', (7.5, 0, 6.5), 'left'),
           ])
    wv = cut(w, lambda x, y, z, b: VB - 2 <= y <= K.VAULT_TOP - 1 and z > K.VZ0 and x > K.VX0)
    render(wv, iso('front-left', yaw=14, pitch=44), f'{OUT}/nether_portal_cutaway_vault.png',
           scale=SC_VAULT, style=style,
           title=f'The vault cut at y={K.VAULT_TOP - 1}, its front and left walls taken away: Nether storage',
           note=sub,
           labels=[
               L('Front row: netherrack, blackstone, magma, nether bricks', (ix0 + 0.5, VB + 1, iz0 + 0.5), 'left'),
               L('Nether wart on soul sand, sunk in the floor', (ix0 + 1.5, VB + 0.4, K.WART_Z + 0.6), 'left'),
               L('Quartz block, glowstone, polished basalt, shroomlight', (ix0 + 0.5, VB + 1, K.DISPLAY_ROWS[1][0] + 0.5), 'left'),
               L('Back row: ancient debris, netherite, gilded blackstone, crying obsidian', (ix1 + 0.5, VB + 1, iz1 + 0.5), 'right'),
               L('Work row at the stair foot: drop-off barrel, blast furnace, smithing table', (K.BLAST[0] + 0.5, VB + 1, K.BLAST[1] + 0.5), 'left'),
               L(f'Front-wall chests, {len(front)} pairs (contents on the plan)', (K.CHESTS[front[0]][1][0] + 0.5, VB + 2, K.VZ0 + 1), 'left'),
               L(f'Right-wall chests, {len(right)} pairs, 2 high', (K.VX1 - 0.5, VB + 2, 7), 'right'),
               L(f'Back-wall chests, {len(back)} pairs, 2 high', (K.CHESTS[back[0]][0][0] + 0.5, VB + 2, K.VZ1), 'left'),
               L('Stair down from the portal floor in a walled slot', (K.STAIR_X + 0.5, VB + 1, K.STAIR_BOTTOM_Z + 0.5), 'left'),
               L('Pillars under the hall walls', (K.PILLARS[1][0] + 0.5, K.VAULT_TOP, K.PILLARS[1][1] + 0.5), 'right'),
               L('Overflow barrels in the corners', (K.BARRELS[1][0] + 0.5, VB + 2, K.BARRELS[1][1] + 0.5), 'right'),
           ])


if __name__ == '__main__':
    main()
