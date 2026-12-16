"""Nether portal hall with a Nether storage vault: renders.

    python -m blockrender scenes/greymantle/nether-portal/nether_portal.py

    out/nether_portal_iso.png             the hall from the front-left
    out/nether_portal_iso_rear.png        the hall from the back-right
    out/nether_portal_front.png           front elevation with a height ruler
    out/nether_portal_plan_main.png       main-floor plan: the portal, the stair opening, the fittings
    out/nether_portal_plan_vault.png      vault plan: chests, work row, display island, stair foot
    out/nether_portal_section_stair.png   section along the stair (from the left): hall over vault
    out/nether_portal_section_portal.png  section through the portal's plane (from the front)
    out/nether_portal_cutaway_hall.png    the hall cut at y 5, its front and left walls taken away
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
ROSE = {'-z': 'N', '+x': 'E', '+z': 'S', '-x': 'W'}   # ESTIMATE: compass with the export's placement (front to the north)
style = Style(label_size=LABEL_SIZE, label_gap=12, ao=0.30, glow=0.40)

w, info = K.build()
MID, PZ, VB = K.MID, K.PORTAL_Z, K.VB
treads = info['treads']
zfmt = lambda z: f'z{z}'                          # noqa: E731
yfmt = lambda y: f'y{y}'                          # noqa: E731
sub = (f'{info["count"]} blocks; one {K.PLOT} x {K.PLOT} plot. Hall {K.HX1 - K.HX0 + 1} x {K.HZ1 - K.HZ0 + 1}, '
       f'main floor y=0, ridge y={K.RIDGE_Y}; portal {K.PORTAL_IN_W} x {K.PORTAL_IN_H} inside a '
       f'{K.FRAME_W} x {K.FRAME_H} obsidian frame; vault floor y={VB}, {K.VAULT_TOP - VB + 1} clear; '
       f'{K.STAIR_TREADS}-tread stair. Design proposal: every size an estimate')


def cut(world, keep):
    out = World()
    out.blocks = {p: b for p, b in world.blocks.items() if keep(*p)}
    return out


def chest_point(i, y=VB + 1.5, dz=0.5):
    a, b, facing, _ = K.CHESTS[i]
    return ((a[0] + b[0]) / 2 + 0.5, y, (a[1] + b[1]) / 2 + dz)


# plan label targets in a row along one wall, staggered so the leaders do not cross
PLAN_DZ = {4: 0.55, 5: 0.25, 6: 0.25, 7: 0.85, 8: 0.25, 9: 0.75}


def main():
    os.makedirs(OUT, exist_ok=True)
    above = {'y': (-1, None)}
    zf = K.HZ0
    # --- iso views --------------------------------------------------------------
    render(w, iso('front-left', yaw=ISO_YAW, pitch=ISO_PITCH), f'{OUT}/nether_portal_iso.png',
           scale=SC_ISO, style=style, clip=above,
           title='Nether portal hall: from the front-left (design proposal)', note=sub,
           labels=[
               L(f'Deepslate-tile gable, 45 degrees, ridge y={K.RIDGE_Y}', (MID + 0.5, K.RIDGE_Y + 0.5, zf + 2), 'right'),
               L('Round gable window', (MID + 0.5, K.GABLE_WIN + 1, zf), 'left'),
               L(f'Diorite band on the wall top (y={K.WALL_TOP})', (K.HX0 + 2.5, K.WALL_TOP + 0.5, zf), 'left'),
               L('Diorite quoins', (K.HX0, K.WALL_TOP - 2.5, zf), 'left'),
               L('Windows: glass panes under chiseled heads', (K.WIN_XS[0] + 0.5, K.WIN_Y + 1, zf), 'left'),
               L(f'Cobblestone plinth, {K.BASE_ROWS} rows', (K.HX0 + 1.5, 0.5, zf), 'left'),
               L('Dark-oak door in diorite jambs, torches either side', (MID + 0.5, 1, zf), 'right'),
               L('Side windows, three per wall', (K.HX0, K.WIN_Y + 1, K.WIN_ZS[1] + 0.5), 'left'),
               L('Lantern posts at the path', (K.LAMP_POSTS[1][0] + 0.5, 2.5, K.LAMP_POSTS[1][1] + 0.5), 'right'),
           ])
    render(w, iso('back-right', yaw=ISO_YAW, pitch=ISO_PITCH), f'{OUT}/nether_portal_iso_rear.png',
           scale=SC_ISO, style=style, clip=above,
           title='Nether portal hall: from the back-right', note=sub,
           labels=[
               L('Ridge: full deepslate tiles', (MID + 0.5, K.RIDGE_Y + 1, K.HZ1 - 2), 'left'),
               L('Back gable with its round window', (MID + 0.5, K.GABLE_WIN + 1, K.HZ1 + 1), 'left'),
               L('Back windows', (K.WIN_XS[1] + 0.5, K.WIN_Y + 1, K.HZ1 + 1), 'left'),
               L('Eaves overhang 1', (K.HX1 + 1, K.ROOF_Y, K.HZ1 - 3), 'right'),
               L('Side windows', (K.HX1 + 1, K.WIN_Y + 1, K.WIN_ZS[1] + 0.5), 'right'),
               L('Diorite quoins on every corner', (K.HX1 + 1, K.WALL_TOP - 2.5, K.HZ1 + 1), 'right'),
           ])
    # --- front elevation --------------------------------------------------------------
    render(w, ortho('front'), f'{OUT}/nether_portal_front.png', scale=SC_FRONT, ruler=True, grid=True,
           ruler_vfmt=yfmt, ruler_vtitle='height above the main floor', style=style, clip=above,
           title='Nether portal hall: front elevation', note=sub,
           labels=[
               L(f'Ridge y={K.RIDGE_Y}', (MID + 0.5, K.RIDGE_Y + 0.5, zf - 1), 'right'),
               L(f'Gable window y {K.GABLE_WIN}..{K.GABLE_WIN + 1}', (MID - 0.5, K.GABLE_WIN + 0.5, zf), 'right'),
               L(f'Eaves y={K.ROOF_Y}, overhang {K.OVERHANG}', (K.HX0 - 0.5, K.ROOF_Y + 0.5, zf - 1), 'left'),
               L(f'Diorite band y={K.WALL_TOP}', (K.HX0 + 1.5, K.WALL_TOP + 0.5, zf), 'left'),
               L(f'Windows y {K.WIN_Y}..{K.WIN_Y + K.WIN_H - 1}', (K.WIN_XS[0] + 0.5, K.WIN_Y + 1, zf), 'left'),
               L(f'Plinth y 0..{K.BASE_ROWS - 1}', (K.HX0 + 1.5, 0.5, zf), 'left'),
               L(f'Wall {K.HX1 - K.HX0 + 1} wide, x {K.HX0}..{K.HX1}', (K.HX1 - 0.5, K.WALL_TOP - 1.5, zf), 'right'),
               L('Door, 2 high, chiseled head', (MID + 0.5, 1.5, zf), 'right'),
               L('Torch', (MID + 2.5, 2.5, zf - 1), 'right'),
               L('Lantern post', (K.LAMP_POSTS[1][0] + 0.5, 2.5, K.LAMP_POSTS[1][1]), 'right'),
           ])
    # --- plans ---------------------------------------------------------------------------
    t_top, t_bot = treads[-1], treads[0]
    plan_clip = {'x': (-1, K.PLOT), 'z': (-1, K.PLOT)}
    kw = dict(style=style, ruler=True, grid=True, compass=ROSE, ruler_vfmt=zfmt, scale=SC_PLAN)
    render(w, ortho('top'), f'{OUT}/nether_portal_plan_main.png', clip=dict(plan_clip, y=(None, 2)),
           title='Main floor plan (cut at y=3): the portal, the stair opening, the fittings', note=sub,
           labels=[
               L(f'Nether portal: {K.PORTAL_IN_W} wide, plane along x at z={PZ}', (MID + 0.5, 2, PZ + 0.3), 'left'),
               L(f'Obsidian frame {K.FRAME_W} x {K.FRAME_H}, bottom row sunk in the floor', (K.FX0 + 0.5, 2, PZ + 0.8), 'left'),
               L('Soul lanterns on blackstone posts', (K.POSTS[1][0] + 0.5, 2, K.POSTS[1][1] + 0.5), 'right'),
               L('Polished blackstone brick pad', (K.PAD[1] + 0.5, -0.1, K.PAD[3] + 0.5), 'right'),
               L('Arrival side: 3 rows clear behind the portal', (MID + 0.5, 0, PZ + 2.5), 'right'),
               L('Brewing stand (fire resistance)', (K.BREWING[0] + 0.5, 1, K.BREWING[1] + 0.5), 'right'),
               L('Armour stand (gold boots)', (K.ARMOUR[0] + 0.5, 1.5, K.ARMOUR[1] + 0.5), 'right'),
               L('Chests: the travel kit', (K.KIT_CHESTS[0][0] + 0.5, 1, K.KIT_CHESTS[0][1] + 1), 'right'),
               L(f'Stair down to the vault: top tread z={t_top[2]}, flush with the floor', (t_top[0] + 0.5, 0, t_top[2] + 0.5), 'left'),
               L('Stairwell opening: the flight below', (K.STAIR_X + 0.5, -2, 7.5), 'left'),
               L('Stone-brick wall rail round the opening', (K.STAIR_X + 1.5, 1, 7.5), 'left'),
               L('Side windows', (K.HX0 + 0.5, 2, K.WIN_ZS[2] + 0.5), 'left'),
               L('Door on the centre line', (MID + 0.5, 1, K.HZ0 + 0.5), 'left'),
               L('Path and lantern posts', (K.LAMP_POSTS[0][0] + 0.5, 2, K.LAMP_POSTS[0][1] + 0.5), 'left'),
           ], **kw)
    vcut = K.VAULT_TOP
    ix0, ix1, iz0, iz1 = K.ISLAND
    render(w, ortho('top'), f'{OUT}/nether_portal_plan_vault.png', clip=dict(plan_clip, y=(None, vcut)),
           title=f'Vault plan (floor y={VB}, cut at y={vcut + 1}): Nether storage', note=sub,
           labels=[L(K.CHESTS[i][3], chest_point(i, vcut), 'right') for i in range(4)] + [
               L(K.CHESTS[i][3], chest_point(i, vcut, PLAN_DZ[i]), 'right' if i >= 6 else 'left') for i in range(4, 8)] + [
               L(K.CHESTS[8][3], chest_point(8, vcut, PLAN_DZ[8]), 'right'),
               L(K.CHESTS[9][3], chest_point(9, vcut, PLAN_DZ[9]), 'right'),
               L('Smithing table: netherite upgrades', (K.SMITHING[0] + 0.5, VB + 1, K.SMITHING[1] + 0.2), 'left'),
               L('Blast furnace: ancient debris to scrap', (K.BLAST[0] + 0.5, VB + 1, K.BLAST[1] + 0.5), 'left'),
               L('Drop-off barrel', (K.DROP_OFF[0] + 0.5, VB + 1, K.DROP_OFF[1] + 0.8), 'left'),
               L(f'Stair: {K.STAIR_TREADS} treads up to the portal floor, in a walled slot', (K.STAIR_X + 0.5, vcut, 7.5), 'left'),
               L(f'Stair foot: landing z={t_bot[2] + 1}', (K.STAIR_X + 0.5, VB, t_bot[2] + 1.5), 'left'),
               L('Overflow barrels in the corners', (K.BARRELS[3][0] + 0.5, VB + 2, K.BARRELS[3][1] + 0.85), 'left'),
               L('Display island under the portal (see the vault cutaway)', (ix0 + 0.5, VB + 1, iz0 + 0.5), 'left'),
               L('Nether wart on soul sand', (ix0 + 1.5, VB + 0.5, K.WART_Z + 0.5), 'left'),
               L('Hanging lanterns', (K.VAULT_LANTERNS[1][0] + 0.5, vcut, K.VAULT_LANTERNS[1][1] + 0.5), 'right'),
           ], **kw)
    # --- sections ---------------------------------------------------------------------
    sx = K.STAIR_X
    render(w, ortho('left'), f'{OUT}/nether_portal_section_stair.png', scale=SC_SEC, ruler=True, grid=True,
           ruler_vfmt=yfmt, ruler_vtitle='height above the main floor', style=style,
           clip={'x': (sx, None), 'z': (-1, K.PLOT), 'y': (VB - 2, None)},
           title=f'Section along the stair (cut at x={sx}, seen from the left; front of the hall on the right)',
           note=(f'{K.STAIR_TREADS} treads, rise 1 run 1, from the main floor (y=0, top tread z={t_top[2]}) '
                 f'down to the vault (y={VB}, landing z={t_bot[2] + 1}); {K.HEADROOM} clear rows over every tread; '
                 f'vault {K.VAULT_TOP - VB + 1} clear under a 2-thick floor'),
           labels=[
               L(f'Main floor y=0 (floor blocks y=-1)', (sx, -0.5, K.IZ1 - 0.5), 'left'),
               L(f'Vault walking level y={VB}: polished deepslate floor y={VB - 1}, slab under', (sx, VB - 0.5, K.IZ1 - 0.5), 'left'),
               L(f'Ceiling y=-2 and main floor y=-1: 2 thick', (sx, -1.5, K.IZ1 - 2), 'left'),
               L(f'Bottom tread y={t_bot[1]}, landing behind it', (sx, t_bot[1] + 0.5, t_bot[2] + 0.5), 'left'),
               L(f'Top tread y={t_top[1]}, flush with the floor', (sx, t_top[1] + 0.5, t_top[2] + 0.5), 'right'),
               L('Treads: polished diorite stairs', (sx, treads[2][1] + 0.5, treads[2][2] + 0.5), 'right'),
               L('Deepslate-brick fill under the flight', (sx, VB + 0.5, treads[3][2] + 0.5), 'right'),
               L('Wall rail across the end of the opening', (sx + 0.5, 0.5, K.STAIR_TOP_Z + 4.5), 'right'),
               L('Tie beam and hanging lantern', (sx, K.WALL_TOP - 0.5, K.BEAM_ZS[0] + 0.5), 'right'),
               L('Roof: 45-degree deepslate-tile gable', (sx, K.ROOF_Y + 2, K.HZ0 - 1), 'right'),
               L('Portal frame seen edge on (beyond the cut)', (K.FX0, 3.5, PZ + 0.5), 'left'),
               L('Back wall chests in the vault', (sx, VB + 1.5, K.IZ1 + 0.5), 'left'),
           ])
    render(w, ortho('front'), f'{OUT}/nether_portal_section_portal.png', scale=SC_SEC, ruler=True, grid=True,
           ruler_vfmt=yfmt, ruler_vtitle='height above the main floor', style=style,
           clip={'z': (PZ, None), 'x': (-1, K.PLOT), 'y': (VB - 2, None)},
           title=f'Section through the portal (cut at z={PZ}, seen from the front)',
           note=(f'portal {K.PORTAL_IN_W} x {K.PORTAL_IN_H} inside a {K.FRAME_W} x {K.FRAME_H} obsidian frame '
                 f'(14 obsidian; the 4 corners are decorative crying obsidian), bottom row sunk in the floor; '
                 f'the vault below, its display island under the portal'),
           labels=[
               L(f'Nether portal blocks, y 0..{K.PORTAL_IN_H - 1}', (MID + 0.5, 2, PZ), 'left'),
               L('Obsidian frame', (K.FX0 + 0.5, 3.5, PZ), 'left'),
               L('Crying-obsidian corner (decorative)', (K.FX0 + 0.5, K.FY1 + 0.5, PZ), 'left'),
               L('Frame bottom row sunk in the floor', (K.FX0 + 1.5, K.FY0 + 0.5, PZ), 'left'),
               L('Soul lantern on a blackstone post', (K.FX1 + 1.5, K.POST_H + 0.5, PZ + 0.5), 'right'),
               L('Tie beam, lanterns', (K.BEAM_LANTERN_XS[1] + 0.5, K.WALL_TOP - 0.5, K.BEAM_ZS[1] + 0.5), 'right'),
               L('Back gable and its round window', (MID + 0.5, K.GABLE_WIN + 1, K.HZ1), 'right'),
               L('Display row: basalt, nether bricks, ancient debris, netherite, gilded blackstone',
                 (ix0 + 2.5, VB + 0.5, iz1), 'left'),
               L('Back-wall chests, 2 high', (ix1 - 0.5, VB + 0.5, K.IZ1 + 0.5), 'right'),
               L('Right-wall chests', (K.IX1 + 0.5, VB + 1.8, K.IZ1 - 2.5), 'right'),
               L(f'Vault: {K.VAULT_TOP - VB + 1} clear, deepslate-brick walls', (K.HX0 + 0.5, VB + 2.5, PZ), 'left'),
               L('Stair foot landing', (K.STAIR_X + 0.5, VB + 0.3, K.STAIR_BOTTOM_Z + 1.5), 'left'),
           ])
    # --- cutaways ---------------------------------------------------------------------
    wh = cut(w, lambda x, y, z: -3 <= y <= K.WALL_TOP - 2 and z > K.HZ0 and K.HX0 < x < K.PLOT and z < K.PLOT)
    render(wh, iso('front-left', yaw=ISO_YAW, pitch=40), f'{OUT}/nether_portal_cutaway_hall.png',
           scale=SC_CUT, style=style,
           title=f'The hall cut at y={K.WALL_TOP - 2}, its front and left walls taken away: the portal floor', note=sub,
           labels=[
               L(f'Nether portal, {K.PORTAL_IN_W} x {K.PORTAL_IN_H}', (MID + 0.5, 2.5, PZ), 'right'),
               L('Obsidian frame, crying-obsidian corners', (K.FX1 + 0.5, K.FY1 + 0.5, PZ), 'right'),
               L('Soul lanterns on blackstone posts', (K.POSTS[1][0] + 0.5, K.POST_H + 0.5, K.POSTS[1][1] + 0.5), 'right'),
               L('Polished blackstone brick pad', (K.PAD[1] + 0.5, 0, K.PAD[2] + 0.5), 'right'),
               L('Travel kit chests, brewing stand, armour stand', (K.IX1 + 0.5, 1, K.BREWING[1] + 0.5), 'right'),
               L('Stair down to the vault', (K.STAIR_X + 0.5, 0, t_top[2] + 1.5), 'left'),
               L('Wall rail round the stairwell', (K.STAIR_X + 1.5, 1, 7.5), 'left'),
               L('Side windows', (K.HX1 + 0.5, K.WIN_Y + 1, K.WIN_ZS[2] + 0.5), 'right'),
               L('Stone-brick floor (y=-1)', (5.5, 0, 6.5), 'left'),
           ])
    wv = cut(w, lambda x, y, z: VB - 2 <= y <= K.VAULT_TOP - 1 and z > K.HZ0 and x > K.HX0)
    render(wv, iso('front-left', yaw=14, pitch=44), f'{OUT}/nether_portal_cutaway_vault.png',
           scale=SC_VAULT, style=style,
           title=f'The vault cut at y={K.VAULT_TOP - 1}, its front and left walls taken away: Nether storage',
           note=sub,
           labels=[
               L('Front row: netherrack, blackstone, quartz, glowstone, magma',
                 (ix0 + 2.5, VB + 0.5, iz0), 'left'),
               L('Nether wart on soul sand, sunk in the floor', (ix0 + 0.5, VB + 0.3, K.WART_Z + 0.5), 'left'),
               L('Back row: basalt, nether bricks, ancient debris, netherite, gilded blackstone',
                 (ix0 + 3.5, VB + 1, iz1 + 0.5), 'right'),
               L('Drop-off barrel, blast furnace, smithing table', (K.BLAST[0] + 0.5, VB + 1, K.BLAST[1] + 0.5), 'right'),
               L('Right-wall chests, 2 high (contents on the plan)', (K.IX1 + 0.5, VB + 2, 6), 'right'),
               L('Back-wall chests, 2 high', (5, VB + 2, K.IZ1 + 0.5), 'left'),
               L('Stair down from the portal floor, in a walled slot', (K.STAIR_X + 0.5, K.VAULT_TOP - 1, 6.5), 'left'),
               L('Stair foot landing', (K.STAIR_X + 0.5, VB, K.STAIR_BOTTOM_Z + 1.5), 'left'),
           ])


if __name__ == '__main__':
    main()
