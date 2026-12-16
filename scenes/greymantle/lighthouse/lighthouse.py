"""Lighthouse on a sea-cliff headland: renders.

    python -m blockrender scenes/greymantle/lighthouse/lighthouse.py

    out/lighthouse_iso_sea.png           iso from the sea (front-left)
    out/lighthouse_iso_land.png          iso from the land (back-right): door, path, cottage
    out/lighthouse_front.png             front elevation from the sea, with rulers (in-game Y)
    out/lighthouse_plan_entry.png        plan at the entry level: store room, cottage, path
    out/lighthouse_plan_keeper.png       plan at the keeper's room
    out/lighthouse_plan_lantern.png      plan at the lantern room: lamp, hatch, fence railing on the glass
    out/lighthouse_section.png           section through the front row of the stair well
    out/lighthouse_cutaway_tower.png     the tower with a quarter cut away, in 3D: stair and rooms
    out/lighthouse_cutaway_lantern.png   the top of the shaft and the lantern room, cut open

All dimensions are the named constants in lighthouse_kit.py (ESTIMATE / COUNT tags there).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import lighthouse_kit as K                           # noqa: E402
from blockrender import World, render, iso, ortho, L, Style   # noqa: E402

OUT = 'out'
LABEL_SIZE = 24          # ESTIMATE (view only): label font px
SC_ISO, SC_FRONT, SC_PLAN, SC_ROOM, SC_SEC, SC_CUT, SC_LAN = 32, 30, 50, 110, 36, 46, 80   # ESTIMATE (view only): px per block
style = Style(label_size=LABEL_SIZE, label_gap=14, ao=0.30)

w, info = K.build()
TX, TZ, TOP, WS = K.TX, K.TZ, K.TOP, K.WATER_SURFACE
FS, FK, FW, FL = K.FLOORS
hx = info['helix']
yfmt = lambda y: f'y{y}'                          # design y == in-game y   # noqa: E731
zfmt = lambda z: f'z{z}'                          # noqa: E731
HEIGHT = K.FINIAL_Y + 1 - TOP
sub = (f'{info["count"]} blocks; cliff {K.CLIFF_HEIGHT} high, water y={WS}, clifftop y={TOP}; '
       f'tower {K.BASE_W} wide tapering to {K.SHAFT_W}, lantern {K.LANTERN_W} with a fence railing on the glass, '
       f'top y={K.FINIAL_Y + 1} ({HEIGHT} above the clifftop); all sizes ESTIMATE')
DOOR = K.face_cell(K.DOOR_SIDE, TOP)               # tower door (x, z)
LAD = K.LADDER                                     # ladder / hatch cell
CZ = (K.COT_Z0 + K.COT_Z1) // 2
RX = K.RAIL_W // 2                                 # fence railing half width
first = next(h for h in hx if h[3] == 'tread')
arrive = hx[-1]                                    # top landing under the ladder


def quadrant_cut(world, y_min, x_max=TX - 1):
    """The world with the tower's front-left quadrant (x <= x_max, z < TZ,
    from y_min up) taken away: the camera looks into the stair well."""
    out = World()
    out.blocks = {p: b for p, b in world.blocks.items()
                  if not (p[0] <= x_max and p[2] < TZ and p[1] >= y_min)}
    return out


def front_cut(world, y_min, z_max=TZ - 2):
    """The world with everything in front of the stair well's front row
    (z <= z_max, from y_min up) taken away: the ladder and top landing show."""
    out = World()
    out.blocks = {p: b for p, b in world.blocks.items() if not (p[2] <= z_max and p[1] >= y_min)}
    return out


def at(level):
    """The helix block whose top is walking level `level` and that a player
    steps off onto that floor from (for labels)."""
    return next(h for h in hx if h[1] + 1 == level)


def main():
    os.makedirs(OUT, exist_ok=True)
    clip_ctx = {'x': (-13, 19), 'z': (-18, 13)}
    # --- iso from the sea --------------------------------------------------
    render(w, iso('front-left', yaw=35), f'{OUT}/lighthouse_iso_sea.png', scale=SC_ISO, style=style,
           clip=clip_ctx, title='Lighthouse: from the sea', note=sub,
           labels=[
               L(f'Stepped deepslate-tile cap, finial (top y={K.FINIAL_Y + 1})', (TX, K.FINIAL_Y + 0.5, TZ), 'left'),
               L(f'Lantern room: {K.LANTERN_W}-wide ring of glass panes, sea-lantern lamp',
                 (TX - 2, FL + 2, TZ + 0.5), 'left'),
               L('Spruce-fence railing clinging to the glass, no walkway', (TX - RX + 0.5, FL + 0.7, TZ + 0.5), 'left'),
               L('Deepslate-brick sill: the shaft runs straight into the lantern', (TX - 2, K.SILL_Y + 0.5, TZ + 0.5), 'left'),
               L(f'Upper shaft {K.SHAFT_W} wide: only the stair inside', (TX - 2, 89, TZ + 0.5), 'left'),
               L('Polished-diorite band', (TX - 2, K.BAND_3 + 0.5, TZ + 0.5), 'left'),
               L(f'Setback {K.BASE_W} to {K.SHAFT_W} wide, stair ledge', (TX - 3, K.LEDGE_Y + 0.5, TZ + 0.5), 'left'),
               L('Watch-room window', (TX + 0.5, FW + 2, TZ - 3), 'left'),
               L('Deepslate-brick band at the watch-room floor', (TX - 3, K.BAND_1 + 0.5, TZ + 0.5), 'left'),
               L('Slit windows climbing with the stair', (TX + 0.5, 76, TZ - 3), 'left'),
               L(f'Lower shaft {K.BASE_W} wide: cobblestone plinth and skirt', (TX - 3, TOP + 1, TZ - 1), 'left'),
               L("Keeper's cottage: slate roof, chimney", (K.COT_X1, K.COT_RIDGE, CZ), 'right'),
               L(f'Headland, cliff {K.CLIFF_HEIGHT} high', (8, TOP - 3, K.HEAD_Z0), 'right'),
               L(f'Sea, water surface y={WS}', (15, WS, -14), 'right'),
           ])
    # --- iso from the land ----------------------------------------------------
    render(w, iso('back-right', yaw=35), f'{OUT}/lighthouse_iso_land.png', scale=SC_ISO, style=style,
           clip=clip_ctx, title='Lighthouse: from the land', note=sub,
           labels=[
               L('Finial', (TX + 1, K.FINIAL_Y + 0.5, TZ + 1), 'right'),
               L('Lantern glass, no door (reached by the inside ladder)', (TX + 0.5, FL + 2.5, TZ + 2.5), 'right'),
               L('Fence railing on the glass', (TX - 1.5, FL + 0.7, TZ + RX + 0.5), 'right'),
               L('Slit windows on every face', (TX + 0.5, 90, TZ + 3), 'right'),
               L('Watch room', (TX + 0.5, FW + 2, TZ + 4), 'right'),
               L("Keeper's room", (TX + 0.5, FK + 2, TZ + 4), 'right'),
               L('Tower door to the store room', (DOOR[0] + 0.5, TOP + 1, DOOR[1] + 1), 'right'),
               L("Keeper's cottage door", (K.COT_DOOR_X + 0.5, TOP + 1, K.COT_Z1 + 1), 'left'),
               L('Chimney over the smoker hearth', (K.COT_X1 + 0.5, K.COT_RIDGE + 2, CZ + 0.5), 'left'),
               L('Dirt path from the land', (K.PATH_X[0] + 1, TOP, 8), 'right'),
               L('Lantern post at the door', (K.PATH_X[0] - 0.5, TOP + 2, DOOR[1] + 1.5), 'left'),
           ])
    # --- front elevation ----------------------------------------------------------
    render(w, ortho('front'), f'{OUT}/lighthouse_front.png', scale=SC_FRONT, ruler=True, grid=True,
           ruler_vfmt=yfmt, ruler_vtitle='in-game Y', style=style, clip={'x': (-13, 19)},
           title='Lighthouse: front elevation from the sea', note=sub,
           labels=[
               L(f'Finial y={K.FINIAL_Y}', (TX + 0.5, K.FINIAL_Y + 0.5, TZ - 1), 'left'),
               L(f'Roof y {K.ROOF_Y}..{K.FINIAL_Y - 1}', (TX - 2, K.ROOF_Y + 0.5, TZ - 3), 'left'),
               L(f'Lantern glass y {FL}..{K.ROOF_Y - 1}, lamp on the newel', (TX - 1.5, FL + 2, TZ - 3), 'left'),
               L(f'Fence railing y={FL}, hung on the glass', (TX - RX + 0.5, FL + 0.7, TZ), 'left'),
               L(f'Sill y={K.SILL_Y}, lantern floor inside', (TX - 2, K.SILL_Y + 0.5, TZ), 'left'),
               L(f'Band y={K.BAND_3}', (TX - 2, K.BAND_3 + 0.5, TZ), 'left'),
               L(f'Setback ledge y={K.LEDGE_Y}', (TX - 3, K.LEDGE_Y + 0.5, TZ), 'left'),
               L(f'Watch room floor y={FW}, band y={K.BAND_1}', (TX - 3, K.BAND_1 + 0.5, TZ), 'left'),
               L(f"Keeper's room floor y={FK}", (TX - 3, FK + 0.5, TZ), 'left'),
               L(f'Store room floor y={FS} (clifftop)', (TX - 4, TOP + 0.5, TZ), 'left'),
               L(f'Stage 2: {K.SHAFT_W} wide, y {K.SETBACK_Y}..{K.SILL_Y - 1}', (TX + 3, 92, TZ), 'right'),
               L(f'Stage 1: {K.BASE_W} wide, y {TOP}..{K.SETBACK_Y - 1}', (TX + 4, FK + 3, TZ), 'right'),
               L(f"Keeper's cottage, ridge y={K.COT_RIDGE}", (K.COT_X1 - 1, K.COT_RIDGE - 0.5, K.COT_Z0 - 1), 'right'),
               L(f'Cliff {K.CLIFF_HEIGHT} high: water y={WS} to clifftop y={TOP}', (15, TOP - 3, 0), 'right'),
           ])
    # --- plans -------------------------------------------------------------------
    clip_plan = {'x': (-9, 13), 'z': (-14, 2)}
    render(w, ortho('top'), f'{OUT}/lighthouse_plan_entry.png', scale=SC_PLAN, ruler=True, grid=True, style=style,
           clip=dict(clip_plan, y=(None, TOP + 1)), ruler_vfmt=zfmt,
           title=f'Entry level plan (cut at y={TOP + 2}): store room, cottage, path', note=sub,
           labels=[
               L('Tower door (land side)', (DOOR[0] + 0.5, TOP, DOOR[1] + 0.5), 'left'),
               L(f'Stair starts here: first tread y={first[1]}', (first[0] + 0.5, first[1] + 1, first[2] + 0.5), 'left'),
               L('Newel (solid centre column)', (TX + 0.5, TOP + 2, TZ + 0.5), 'left'),
               L('Barrels and chests: the store', (TX - 2 + 0.5, TOP + 2, TZ + 0.5), 'left'),
               L('Cobblestone skirt', (TX - 4 + 0.5, TOP + 1, TZ + 0.5), 'left'),
               L('Door from the cottage into the tower', (K.COT_X0 + 0.5, TOP, CZ + 0.5), 'right'),
               L('Smoker hearth under the chimney', (K.COT_X1 - 0.5, TOP + 1, CZ + 0.5), 'right'),
               L('Chests, barrel, crafting table', (K.COT_X0 + 3.5, TOP + 1, K.COT_Z0 + 1.5), 'right'),
               L('Table and chair', (K.COT_X0 + 1.5, TOP + 1, K.COT_Z1 - 0.5), 'right'),
               L('Cottage door', (K.COT_DOOR_X + 0.5, TOP, K.COT_Z1 + 0.5), 'right'),
               L('Path to the land', (K.PATH_X[1] + 0.5, TOP, 1), 'right'),
           ])
    t = at(FK)
    clip_room = {'x': (TX - 4, TX + 4), 'z': (TZ - 4, TZ + 4)}
    render(w, ortho('top'), f'{OUT}/lighthouse_plan_keeper.png', scale=SC_ROOM, ruler=True, grid=True, style=style,
           clip=dict(clip_room, y=(None, FK + 1)), ruler_vfmt=zfmt,
           title=f"Keeper's room plan (cut at y={FK + 2})", note=sub,
           labels=[
               L('Bed', (TX - 2 + 0.5, FK + 1, TZ + 0.5), 'left'),
               L('Chest', (TX - 2 + 0.5, FK + 1, TZ - 0.5), 'left'),
               L('Barrel', (TX - 1 + 0.5, FK + 1, TZ - 1.5), 'left'),
               L('Open stair well: treads below and above', (TX - 0.5, FK, TZ + 1.5), 'left'),
               L(f'Step off the stair here (y={t[1]}, walking y={FK})', (t[0] + 0.5, t[1] + 1, t[2] + 0.5), 'right'),
               L('Newel', (TX + 0.5, FK + 1, TZ + 0.5), 'right'),
               L('Table with lantern, chair', (TX - 0.5, FK + 1.5, TZ + 2.5), 'left'),
               L('Bookshelves', (TX + 2.5, FK + 1, TZ + 1.5), 'right'),
               L(f'Spruce floor y={FK - 1}', (TX + 2.5, FK, TZ - 0.5), 'right'),
               L('Cottage roof', (K.COT_X0 + 1, K.COT_RIDGE - 1, CZ + 2), 'right'),
           ])
    render(w, ortho('top'), f'{OUT}/lighthouse_plan_lantern.png', scale=SC_ROOM, ruler=True, grid=True, style=style,
           clip={'x': (TX - RX - 1, TX + RX + 1), 'z': (TZ - RX - 1, TZ + RX + 1), 'y': (None, FL + 1)},
           ruler_vfmt=zfmt, title=f'Lantern room plan (cut at y={FL + 2}): lamp, hatch, fence railing on the glass', note=sub,
           labels=[
               L('Sea-lantern lamp on the newel', (TX + 0.5, FL + 2, TZ + 0.5), 'left'),
               L(f'Hatch: ladder up from the top landing (y={K.STAIR_TOP})', (LAD[0] + 0.5, K.SILL_Y + 1, LAD[1] + 0.5), 'left'),
               L(f'Polished-deepslate floor y={K.SILL_Y}', (TX + 1.5, FL, TZ - 0.5), 'right'),
               L(f'Glass panes, {K.LANTERN_W} wide ring', (TX - 2 + 0.5, FL + 2, TZ + 1.5), 'left'),
               L(f'Spruce-fence railing, {K.RAIL_W} wide, right against the glass', (TX + 2.5, FL + 1, TZ - 2.5), 'right'),
               L('No deck under the fences: they hang free', (TX + RX + 0.5, FL + 1, TZ + 1.5), 'right'),
           ])
    # --- section and cutaways -------------------------------------------------
    front_treads = [h for h in hx if h[3] == 'tread' and h[2] == TZ - 1]
    front_lands = [h for h in hx if h[3] == 'landing' and h[2] == TZ - 1 and h[0] == TX - 1]
    ft, fl = front_treads[len(front_treads) // 2 + 1], front_lands[len(front_lands) // 2 - 1]
    render(w, ortho('front'), f'{OUT}/lighthouse_section.png', scale=SC_SEC, ruler=True, grid=True,
           ruler_vfmt=yfmt, ruler_vtitle='in-game Y', style=style,
           clip={'z': (TZ - 1, None), 'x': (TX - RX - 1, K.COT_X1 + 2), 'y': (TOP - 3, None)},
           title=f'Section through the tower (cut at z={TZ - 1}, the front row of the stair well)',
           note=(f'newel stair: 3 x 3 well round a solid newel, {K.STAIR_RISE_PER_TURN} treads per turn, '
                 f'3 clear rows over every tread; {sum(1 for h in hx if h[3] == "tread")} treads from '
                 f'y={FS} to a top landing at walking y={K.STAIR_TOP}, then a {len(K.LADDER_Y)}-rung ladder '
                 f'to the lantern floor y={FL}'),
           labels=[
               L(f'Lantern room, walking y={FL}', (TX - 1, FL + 1, TZ), 'left'),
               L(f'Ladder y {K.LADDER_Y[0]}..{K.LADDER_Y[-1]} through the hatch', (LAD[0] + 0.5, K.STAIR_TOP + 2, TZ - 1), 'left'),
               L(f'Top landing, walking y={K.STAIR_TOP}', (arrive[0] + 0.5, arrive[1] + 0.5, TZ - 1), 'left'),
               L(f'Watch room, y={FW}', (TX - 2, FW + 1, TZ), 'left'),
               L(f"Keeper's room, y={FK}", (TX - 2, FK + 1, TZ), 'left'),
               L(f'Store room, y={FS}', (TX - 2, FS + 1, TZ), 'left'),
               L('Lamp: sea lanterns on a diorite pedestal', (TX + 0.5, FL + 2, TZ - 1), 'right'),
               L(f'Fence railing y={FL}, hanging free on the glass', (TX + RX + 0.5, FL + 0.6, TZ - 1), 'right'),
               L(f'Tread y={ft[1]} (polished-andesite stairs)', (ft[0] + 0.5, ft[1] + 0.5, TZ - 1), 'right'),
               L(f'Corner landing y={fl[1]} (polished andesite)', (fl[0] + 0.5, fl[1] + 0.5, TZ - 1), 'right'),
               L('Newel (deepslate bricks) behind the stair', (TX + 0.5, FK + 2.5, TZ - 1), 'right'),
               L("Keeper's cottage", (K.COT_X0 + 3, TOP + 1, CZ), 'right'),
           ])
    wq = quadrant_cut(w, TOP)
    render(wq, iso('front-left', yaw=40, pitch=26), f'{OUT}/lighthouse_cutaway_tower.png', scale=SC_CUT, style=style,
           clip={'z': (TZ - RX - 1, TZ + RX + 1), 'x': (TX - RX - 1, TX + RX + 1), 'y': (TOP - 2, None)},
           title="The tower with its front-left quarter cut away: the newel stair and the rooms", note=sub,
           labels=[
               L('Lamp on top of the newel', (TX + 0.5, FL + 2, TZ), 'right'),
               L(f'Upper shaft: the stair fills the 3 x 3 inside', (TX - 1, 89, TZ + 0.5), 'left'),
               L('Watch room: lectern, map table, chest', (TX - 2, FW + 1, TZ + 1), 'left'),
               L("Keeper's room: bed, chest, bookshelves", (TX - 2, FK + 1, TZ + 0.5), 'left'),
               L('Store room: barrels and chests', (TX - 2, FS + 1.5, TZ + 1), 'left'),
               L('Newel stair winding up round the newel', (TX, 82, TZ), 'right'),
               L('Treads facing the way up, landings on the corners', (TX + 1, 77, TZ), 'right'),
               L(f'First tread y={first[1]}', (first[0] + 0.5, first[1] + 0.5, first[2] + 0.5), 'right'),
               L('Fence railing on the lantern glass', (TX + RX + 0.5, FL + 0.7, TZ + 0.5), 'right'),
           ])
    y_lan = K.STAIR_TOP - 4
    wq = front_cut(w, y_lan)
    render(wq, iso('front-left', yaw=30, pitch=26), f'{OUT}/lighthouse_cutaway_lantern.png', scale=SC_LAN, style=style,
           clip={'z': (TZ - RX - 1, TZ + RX + 1), 'y': (y_lan, None), 'x': (TX - RX - 1, TX + RX + 1)},
           title=f'Top of the shaft and the lantern room, cut open in front of the stair well (z <= {TZ - 2} taken away)',
           note=sub,
           labels=[
               L('Stepped deepslate-tile cap', (TX - 1, K.ROOF_Y + 1, TZ - 1), 'left'),
               L('Chain to the roof', (TX + 0.5, K.ROOF_Y - 0.5, TZ + 0.5), 'left'),
               L('Two sea lanterns (the lamp)', (TX + 0.5, FL + 2, TZ), 'right'),
               L('Diorite pedestal on the newel', (TX + 0.5, FL + 0.5, TZ), 'right'),
               L(f'Ladder: {len(K.LADDER_Y)} rungs up through the hatch', (LAD[0] + 0.5, K.STAIR_TOP + 2.5, LAD[1] + 0.1), 'left'),
               L(f'Top landing of the stair (walking y={K.STAIR_TOP})', (arrive[0] + 0.5, arrive[1] + 1, arrive[2] + 0.5), 'left'),
               L('Last treads round the newel', (TX + 1.5, K.STAIR_TOP - 2, TZ - 1), 'right'),
               L('Polished-deepslate lantern floor', (TX - 1, K.SILL_Y + 1, TZ - 0.5), 'left'),
               L('Glass panes', (TX + 2, FL + 3, TZ - 0.5), 'right'),
               L('Spruce-fence railing on the glass, hanging free', (TX + RX + 0.5, FL + 0.7, TZ - 0.5), 'right'),
               L('Deepslate-brick sill', (TX + 2.5, K.SILL_Y + 0.5, TZ - 1), 'right'),
               L('Upper shaft wall, 5 wide', (TX + 2.5, K.STAIR_TOP + 1, TZ - 1), 'right'),
           ])


if __name__ == "__main__":
    main()
