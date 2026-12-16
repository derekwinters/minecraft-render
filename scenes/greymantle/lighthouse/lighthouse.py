"""Lighthouse on a sea-cliff headland: renders.

    python -m blockrender scenes/greymantle/lighthouse/lighthouse.py

    out/lighthouse_iso_sea.png           iso from the sea (front-left)
    out/lighthouse_iso_land.png          iso from the land (back-right): door, path, cottage
    out/lighthouse_front.png             front elevation from the sea, with rulers (in-game Y)
    out/lighthouse_plan_entry.png        plan at the entry level: store room, cottage, path
    out/lighthouse_plan_keeper.png       plan at the keeper's room
    out/lighthouse_plan_gallery.png      plan at the gallery: lantern room, lamp, gallery door
    out/lighthouse_section.png           section through the front row of the stair well
    out/lighthouse_cutaway_tower.png     the tower with a quarter cut away, in 3D: stair and floors
    out/lighthouse_cutaway_lantern.png   the lantern room and gallery with a quarter cut away, close up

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
SC_ISO, SC_FRONT, SC_PLAN, SC_GAL, SC_SEC, SC_CUT, SC_LAN = 30, 28, 44, 70, 34, 40, 72   # ESTIMATE (view only): px per block
style = Style(label_size=LABEL_SIZE, label_gap=14, ao=0.30)

w, info = K.build()
TX, TZ, TOP, WS = K.TX, K.TZ, K.TOP, K.WATER_SURFACE
FS, FK, FO, FW, FL = K.FLOORS
hx = info['helix']
yfmt = lambda y: f'y{y}'                          # design y == in-game y   # noqa: E731
zfmt = lambda z: f'z{z}'                          # noqa: E731
sub = (f'{info["count"]} blocks; cliff {K.CLIFF_HEIGHT} high, water y={WS}, clifftop y={TOP}; '
       f'tower {K.BASE_W} wide tapering to {K.SHAFT_W}, lantern {K.LANTERN_W}, top y={K.FINIAL_Y + 1} '
       f'({K.FINIAL_Y + 1 - TOP} above the clifftop); all sizes ESTIMATE')
DOOR = K.face_cell(K.DOOR_SIDE, TOP)               # tower door (x, z)
GDOOR = (TX, TZ + K.LANTERN_W // 2)                # gallery door in the glass
CZ = (K.COT_Z0 + K.COT_Z1) // 2
RX = K.GALLERY_W // 2                              # gallery half width
first = next(h for h in hx if h[3] == 'tread')
arrive = hx[-1]


def quadrant_cut(world, y_min):
    """The world with the tower's front-left quadrant (x < TX, z < TZ, from
    y_min up) taken away: the camera looks into the stair well."""
    out = World()
    out.blocks = {p: b for p, b in world.blocks.items()
                  if not (p[0] < TX and p[2] < TZ and p[1] >= y_min)}
    return out


def tread_at(level):
    """The helix tread whose top is walking level `level` (for labels)."""
    return next(h for h in hx if h[3] == 'tread' and h[1] + 1 == level)


def main():
    os.makedirs(OUT, exist_ok=True)
    clip_ctx = {'x': (-16, 26), 'z': (-24, 13)}
    # --- iso from the sea --------------------------------------------------
    render(w, iso('front-left', yaw=35), f'{OUT}/lighthouse_iso_sea.png', scale=SC_ISO, style=style,
           clip=clip_ctx, title='Lighthouse: from the sea', note=sub,
           labels=[
               L('Stepped deepslate-tile cap and finial', (TX, K.ROOF_Y + 2, TZ), 'left'),
               L('Lantern room: glass panes round a sea-lantern lamp', (TX - 3, FL + 2, TZ - 1), 'left'),
               L('Gallery: diorite deck, stone-brick wall railing', (TX - RX, FL, TZ), 'left'),
               L('Two rows of deepslate-brick corbels', (TX - 5, K.DECK_Y - 1.5, TZ), 'left'),
               L(f'Watch room windows (y {FW}..{FW + 1})', (TX - 1, FW + 1, TZ - 4), 'left'),
               L(f'Setback: {K.BASE_W} wide to {K.SHAFT_W} wide, stair ledge', (TX - 5, K.LEDGE_Y + 0.5, TZ - 1), 'left'),
               L('Polished-diorite band', (TX - 5, K.BAND_1 + 0.5, TZ - 1), 'left'),
               L('Slit windows climbing with the stair', (TX, 78, TZ - 5), 'left'),
               L('Cobblestone plinth and skirt', (TX - 2, TOP + 0.5, TZ - 6), 'left'),
               L("Keeper's cottage: slate roof, chimney", (K.COT_X1, K.COT_RIDGE, CZ), 'right'),
               L(f'Headland, cliff {K.CLIFF_HEIGHT} high', (10, TOP - 3, K.HEAD_Z0), 'right'),
               L(f'Sea, water surface y={WS}', (20, WS, -18), 'right'),
           ])
    # --- iso from the land ----------------------------------------------------
    render(w, iso('back-right', yaw=35), f'{OUT}/lighthouse_iso_land.png', scale=SC_ISO, style=style,
           clip=clip_ctx, title='Lighthouse: from the land', note=sub,
           labels=[
               L('Gallery door in the lantern glass', (GDOOR[0], FL + 1, GDOOR[1] + 1), 'right'),
               L('Gallery railing', (TX + 4, FL + 0.5, TZ + 5), 'right'),
               L('Watch room', (TX, FW + 1, TZ + 4), 'right'),
               L('Oil store (stage 2)', (TX + 4, FO + 2, TZ + 2), 'right'),
               L("Keeper's room", (TX, FK + 2, TZ + 5), 'right'),
               L('Tower door to the store room', (DOOR[0], TOP + 1, DOOR[1] + 1), 'right'),
               L("Keeper's cottage door", (K.COT_DOOR_X, TOP + 1, K.COT_Z1 + 1), 'left'),
               L('Chimney over the smoker hearth', (K.COT_X1, K.COT_RIDGE + 2, CZ), 'left'),
               L('Dirt path from the land', (K.PATH_X[0] + 1, TOP, 8), 'right'),
               L('Lantern post at the door', (K.PATH_X[0] - 1, TOP + 2, DOOR[1] + 1), 'left'),
           ])
    # --- front elevation ----------------------------------------------------------
    render(w, ortho('front'), f'{OUT}/lighthouse_front.png', scale=SC_FRONT, ruler=True, grid=True,
           ruler_vfmt=yfmt, ruler_vtitle='in-game Y', style=style, clip={'x': (-16, 26)},
           title='Lighthouse: front elevation from the sea', note=sub,
           labels=[
               L(f'Finial y={K.FINIAL_Y}', (TX, K.FINIAL_Y + 1, TZ - 1), 'left'),
               L(f'Roof y {K.ROOF_Y}..{K.FINIAL_Y - 1}', (TX - 3, K.ROOF_Y + 1, TZ - 3), 'left'),
               L(f'Lantern glass y {FL}..{K.ROOF_Y - 1}, lamp on the newel', (TX - 2, FL + 2, TZ - 3), 'left'),
               L(f'Gallery deck y={K.DECK_Y}, walking y={FL}', (TX - RX, K.DECK_Y + 0.5, TZ), 'left'),
               L(f'Corbels y {K.DECK_Y - 2}..{K.DECK_Y - 1}', (TX - 6, K.DECK_Y - 1.5, TZ), 'left'),
               L(f'Watch room floor y={FW}, deepslate-brick band y={K.BAND_2}', (TX - 4, K.BAND_2 + 0.5, TZ), 'left'),
               L(f'Oil store floor y={FO}, ledge y={K.LEDGE_Y}', (TX - 5, K.LEDGE_Y + 0.5, TZ), 'left'),
               L(f"Keeper's room floor y={FK}", (TX - 5, FK + 1, TZ), 'left'),
               L(f'Store room floor y={FS} (clifftop)', (TX - 6, TOP + 0.5, TZ), 'left'),
               L(f'Stage 2: {K.SHAFT_W} wide', (TX + 4, FW - 2, TZ), 'right'),
               L(f'Stage 1: {K.BASE_W} wide', (TX + 5, FK + 3, TZ), 'right'),
               L(f"Keeper's cottage, ridge y={K.COT_RIDGE}", (K.COT_X1, K.COT_RIDGE - 1, K.COT_Z0 - 1), 'right'),
               L(f'Cliff {K.CLIFF_HEIGHT} high: water y={WS} to clifftop y={TOP}', (20, TOP - 3, 0), 'right'),
           ])
    # --- plans -------------------------------------------------------------------
    clip_plan = {'x': (-10, 17), 'z': (-17, 2)}
    render(w, ortho('top'), f'{OUT}/lighthouse_plan_entry.png', scale=SC_PLAN, ruler=True, grid=True, style=style,
           clip=dict(clip_plan, y=(None, TOP + 1)), ruler_vfmt=zfmt,
           title=f'Entry level plan (cut at y={TOP + 2}): store room, cottage, path', note=sub,
           labels=[
               L('Tower door (land side)', (DOOR[0] + 0.5, TOP, DOOR[1] + 0.5), 'left'),
               L(f'Stair starts here: first tread y={first[1]}', (first[0] + 0.5, first[1] + 1, first[2] + 0.5), 'left'),
               L('Newel (solid centre column)', (TX + 0.5, TOP + 1, TZ + 0.5), 'left'),
               L('Barrels and chests: the store', (TX - 4 + 0.5, TOP + 2, TZ + 0.5), 'left'),
               L('Cobblestone skirt', (TX - 6 + 0.5, TOP + 1, TZ + 0.5), 'left'),
               L('Door from the cottage into the tower', (K.COT_X0 + 0.5, TOP, CZ + 0.5), 'right'),
               L('Smoker hearth under the chimney', (K.COT_X1 - 0.5, TOP + 1, CZ + 0.5), 'right'),
               L('Chests, barrels, crafting table', (10.5, TOP + 1, K.COT_Z0 + 1.5), 'right'),
               L('Table and chair', (10.5, TOP + 1, K.COT_Z1 - 0.5), 'right'),
               L("Cottage door", (K.COT_DOOR_X + 0.5, TOP, K.COT_Z1 + 0.5), 'right'),
               L('Path to the land', (K.PATH_X[1] + 0.5, TOP, 1), 'right'),
           ])
    t = tread_at(FK + 1)
    render(w, ortho('top'), f'{OUT}/lighthouse_plan_keeper.png', scale=SC_PLAN, ruler=True, grid=True, style=style,
           clip={'x': (-8, 8), 'z': (-17, -1), 'y': (None, FK + 1)}, ruler_vfmt=zfmt,
           title=f"Keeper's room plan (cut at y={FK + 2})", note=sub,
           labels=[
               L('Bed', (TX - 3 + 0.5, FK + 1, TZ - 1.5), 'left'),
               L('Chest', (TX - 4 + 0.5, FK + 1, TZ + 1.5), 'left'),
               L('Barrel', (TX - 2 + 0.5, FK + 1, TZ + 3.5), 'left'),
               L('Open stair well: treads below and above', (TX - 0.5, FK, TZ + 1.5), 'left'),
               L('Newel', (TX + 0.5, FK + 1, TZ + 0.5), 'right'),
               L(f'Next tread up: y={t[1]}', (t[0] + 0.5, t[1] + 1, t[2] + 0.5), 'left'),
               L('Table with lantern, chair', (TX + 2.5, FK + 2, TZ - 2.5), 'right'),
               L('Bookshelves', (TX + 3.5, FK + 1, TZ + 2.5), 'right'),
               L(f'Spruce floor y={FK - 1}', (TX + 2.5, FK, TZ + 3.5), 'right'),
               L('Cottage roof', (K.COT_X0 + 2, K.COT_RIDGE, CZ), 'right'),
           ])
    render(w, ortho('top'), f'{OUT}/lighthouse_plan_gallery.png', scale=SC_GAL, ruler=True, grid=True, style=style,
           clip={'x': (TX - RX - 1, TX + RX + 1), 'z': (TZ - RX - 1, TZ + RX + 1), 'y': (None, FL + 1)},
           ruler_vfmt=zfmt, title=f'Gallery plan (cut at y={FL + 2}): lantern room and gallery', note=sub,
           labels=[
               L('Sea-lantern lamp on the newel', (TX + 0.5, FL + 1, TZ + 0.5), 'left'),
               L(f'Stair arrives here (landing y={arrive[1]})', (arrive[0] + 0.5, arrive[1] + 1, arrive[2] + 0.5), 'right'),
               L('Stair hole: last treads below', (TX - 0.5, FL - 1, TZ + 1.5), 'left'),
               L('Gallery door', (GDOOR[0] + 0.5, FL, GDOOR[1] + 0.5), 'right'),
               L('Glass panes, polished-deepslate mullions', (TX - 3 + 0.5, FL + 1, TZ - 2 + 0.5), 'left'),
               L(f'Gallery deck, {K.GALLERY_W} wide octagon', (TX + 5.5, FL, TZ - 3.5), 'right'),
               L('Stone-brick wall railing', (TX - RX + 0.5, FL + 1, TZ + 0.5), 'left'),
           ])
    # --- section and cutaways -------------------------------------------------
    front_treads = [h for h in hx if h[3] == 'tread' and h[2] == TZ - 1]
    front_lands = [h for h in hx if h[3] == 'landing' and h[2] == TZ - 1]
    ft, fl = front_treads[len(front_treads) // 2], front_lands[len(front_lands) // 2 - 1]
    render(w, ortho('front'), f'{OUT}/lighthouse_section.png', scale=SC_SEC, ruler=True, grid=True,
           ruler_vfmt=yfmt, ruler_vtitle='in-game Y', style=style,
           clip={'z': (TZ - 1, None), 'x': (TX - RX - 2, K.COT_X1 + 2), 'y': (TOP - 3, None)},
           title=f'Section through the tower (cut at z={TZ - 1}, the front row of the stair well)',
           note=(f'newel stair: 3 x 3 well round a solid newel, {K.STAIR_RISE_PER_TURN} treads per turn, '
                 f'3 clear rows over every tread; {sum(1 for h in hx if h[3] == "tread")} treads from '
                 f'y={FS} to y={FL}; floors every {K.STOREY_RISE}'),
           labels=[
               L(f'Lantern room, walking y={FL}', (TX - 2, FL + 1, TZ), 'left'),
               L(f'Watch room, y={FW}', (TX - 3, FW + 1, TZ), 'left'),
               L(f'Oil store, y={FO}', (TX - 3, FO + 1, TZ), 'left'),
               L(f"Keeper's room, y={FK}", (TX - 4, FK + 1, TZ), 'left'),
               L(f'Store room, y={FS}', (TX - 4, FS + 1, TZ), 'left'),
               L('Lamp: sea lanterns on a diorite pedestal', (TX + 0.5, FL + 2, TZ - 1), 'right'),
               L(f'Tread y={ft[1]} (polished-andesite stairs)', (ft[0] + 0.5, ft[1] + 0.5, TZ - 1), 'right'),
               L(f'Corner landing y={fl[1]} (polished andesite)', (fl[0] + 0.5, fl[1] + 0.5, TZ - 1), 'right'),
               L('Newel (deepslate bricks) behind the stair', (TX + 0.5, FK + 2.5, TZ - 1), 'right'),
               L("Keeper's cottage", (K.COT_X0 + 3, TOP + 1, CZ), 'right'),
           ])
    wq = quadrant_cut(w, TOP)
    render(wq, iso('front-left', yaw=40, pitch=26), f'{OUT}/lighthouse_cutaway_tower.png', scale=SC_CUT, style=style,
           clip={'z': (TZ - RX - 1, TZ + RX + 1), 'x': (TX - RX - 1, TX + RX + 1), 'y': (TOP - 2, None)},
           title="The tower with its front-left quarter cut away: newel stair and floors", note=sub,
           labels=[
               L('Lamp on top of the newel', (TX + 0.5, FL + 2, TZ), 'right'),
               L('Watch room: lectern, map table, chest', (TX - 3, FW + 1, TZ + 1), 'left'),
               L('Oil store: barrels', (TX - 3, FO + 1, TZ + 1), 'left'),
               L("Keeper's room: chest, bookshelves", (TX - 3, FK + 1, TZ + 0.5), 'left'),
               L('Store room: barrels and chests', (TX - 4, FS + 1, TZ + 1), 'left'),
               L('Newel stair winding up round the newel', (TX - 1, FO + 1, TZ + 1), 'right'),
               L(f'Treads facing the way up, landings on the corners', (TX + 1, FK - 1, TZ), 'right'),
               L(f'First tread y={first[1]}', (first[0] + 0.5, first[1] + 0.5, first[2] + 0.5), 'right'),
               L('Arrival landing on the lantern floor', (arrive[0] + 0.5, arrive[1] + 1, arrive[2] + 0.5), 'right'),
               L('Gallery door', (GDOOR[0] + 0.5, FL + 1, GDOOR[1]), 'left'),
           ])
    wq = quadrant_cut(w, FW - 1)
    render(wq, iso('front-left', yaw=40, pitch=30), f'{OUT}/lighthouse_cutaway_lantern.png', scale=SC_LAN, style=style,
           clip={'z': (TZ - RX - 1, TZ + RX + 1), 'y': (FW - 1, None), 'x': (TX - RX - 1, TX + RX + 1)},
           title='Lantern room and gallery with the front-left quarter cut away', note=sub,
           labels=[
               L('Stepped deepslate-tile cap', (TX + 1, K.ROOF_Y + 2, TZ + 2), 'left'),
               L('Chain to the roof', (TX + 0.5, K.ROOF_Y - 0.5, TZ), 'left'),
               L('Two sea lanterns (the lamp)', (TX + 1, FL + 2.5, TZ + 0.5), 'right'),
               L('Diorite pedestal on the newel', (TX, FL + 0.5, TZ + 0.5), 'left'),
               L('Last treads up through the floor', (TX - 1, FL - 2, TZ + 0.5), 'left'),
               L('Glass panes, polished-deepslate mullions', (TX - 3, FL + 2, TZ + 2), 'left'),
               L('Gallery door', (GDOOR[0] + 0.5, FL + 1, GDOOR[1]), 'left'),
               L('Stair arrives on this landing', (arrive[0] + 0.5, arrive[1] + 1, arrive[2] + 0.5), 'right'),
               L('Gallery deck and railing', (TX + 6, FL, TZ - 3), 'right'),
               L('Two rows of corbels under the deck', (TX + 1.5, K.DECK_Y - 1.5, TZ - 5), 'right'),
               L('Watch room windows', (TX + 1, FW + 1, TZ - 4), 'right'),
           ])


if __name__ == "__main__":
    main()
