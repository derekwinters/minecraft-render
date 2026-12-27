"""Function rooms for the user's modular castle: builder module (no renders).

Nine working rooms (Minecraft Bedrock), fitted into the castle kit:

    tall tower house  +12  bedroom          (lord's chamber, refined)
                      +18  personal storage (+ 3 turret closets)
    short tower house +6   potion room      (brewing)
                      +12  potion store     (nether wart, turret closets)
    gatehouse         +6   armory           (upper floor, 11 x 5 inside)
    workshop range    0    loom and fabric room   (NEW module, 13 x 8)
                      +6   cartography room
    kitchen           0    kitchen + one automatic smoker (NEW, 12 x 8, loft)
    stable            0    7 stalls, tack room, hay loft at the walk level
                           (option A, CHOSEN: lean-to against the curtain,
                           stable_wall_a; the two-cell stable() is SUPERSEDED)

Worker rooms (bed, chest, lantern, door) in three new buildings: workshop
ground (front-left), kitchen loft and stable hay loft (groom's room). See
worker_room(). The gatehouse ground floor (gatekeeper's room, guardroom,
ladder to the armory) comes from interiors_modules.gatehouse.

The tower houses reuse interiors.py (shell, 2-block floors, newel stair,
chimney breast, closets) and only swap the room fit-outs. The gatehouse
reuses kit.gatehouse (armory only). The three new modules get a plain kit
shell here (stone-brick mix body, cobblestone base course, chiseled lintels, dark oak
doors, glass panes, deepslate-tile roof) for the catalogue thread to style.

All sizes are ESTIMATE (proposal) unless marked USER (2-block floors,
16 x 16 cells) or AGREED (6-block storeys, windows at floor+1..+2).

Every room builder returns a list of Item(text, (ix, dy, iz), side, work):
label text, a point in the frame's local interior coordinates (dy is
height above the floor finish), the label side, and whether it is a
working block that must be reachable on foot (checked by access()).
"""
import os
import sys
from collections import deque, namedtuple

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import interiors as I                        # noqa: E402
import kit as K                              # noqa: E402
import castle_site as S                      # noqa: E402
from blockrender import material             # noqa: E402

Item = namedtuple('Item', 'text at side work only')


def it(text, at, side='auto', work=False, only=None):
    """only='plan' or 'cut' keeps a label off the other view (e.g. a block
    hidden behind furniture in the cutaway)."""
    return Item(text, at, side, work, only)


# ================================================================ frames
class Frame:
    """Rectangular module: exterior corner (x0, z0), footprint W x D,
    1-block walls, so the interior is ix 0..W-3, iz 0..D-3. Same X/Z
    convention as interiors.T, so interiors._put works on it."""

    def __init__(self, x0, z0, W, D, g, H):
        self.x0, self.z0, self.W, self.D, self.g, self.H = x0, z0, W, D, g, H
        self.x1, self.z1 = x0 + W - 1, z0 + D - 1
        self.IW, self.ID = W - 2, D - 2
        self.top = g + H - 1

    def X(self, ix):
        return self.x0 + 1 + ix

    def Z(self, iz):
        return self.z0 + 1 + iz

    def at(self, ix, y, iz):
        return (self.X(ix), y, self.Z(iz))

    def floor(self, k):
        return K.floor_level(self.g, k)


P = I._put


def frame_on(w, t, ix, y, iz, wall, item):
    """Item frame hanging in cell (ix, y, iz) on its `wall` side."""
    P(w, t, ix, y, iz, 'item_frame', wall=wall, item=item)


def lantern(w, t, ix, F, iz):
    P(w, t, ix, F + K.CLEAR - 1, iz, 'lantern', hanging=True)


# ================================================================ worker rooms
# The user: "Every larger building having a small room for the worker ...
# Then I can grab a bed anywhere." One bed (sets the respawn point), one
# chest, one light, a door. The tower houses already have beds.
WORKER_LABEL = 'Worker room: bed (sets respawn), chest'
WORKER_BED = 'red_bed'
WORKER_DOOR = 'dark_oak_door'
WALL_RISE = 8                 # partitions rise from the floor until they meet the slab or roof


def worker_room(w, t, F, cells, walls, door, door_facing, bed, bed_facing, chest, chest_facing,
                light, hanging, mat='spruce_planks', side='left'):
    """A small worker room in frame t on floor F (interior coordinates).
    cells: the room's inside cells; walls: partition cells, built up from F
    until they meet the slab or roof above; door: a cell of `walls` that
    gets a 2-high door; bed: the foot cell, head one step toward bed_facing;
    chest; light: lantern cell (hung at floor + 3, or standing on the floor).
    Returns (items, info) for the labels and checks."""
    for ix, iz in walls:
        for y in range(F, F + WALL_RISE):
            if w.get(*t.at(ix, y, iz)) is not None:
                break
            P(w, t, ix, y, iz, mat)
    dx, dz = door
    for y in (F, F + 1):
        w.remove(*t.at(dx, y, dz))
    w.door(t.X(dx), F, t.Z(dz), WORKER_DOOR, facing=door_facing)
    w.bed(t.X(bed[0]), F, t.Z(bed[1]), WORKER_BED, bed_facing)
    hx, _, hz = {'+x': (1, 0, 0), '-x': (-1, 0, 0), '+z': (0, 0, 1), '-z': (0, 0, -1)}[bed_facing]
    head = (bed[0] + hx, bed[1] + hz)
    P(w, t, chest[0], F, chest[1], 'chest', facing=chest_facing)
    if hanging:
        lantern(w, t, light[0], F, light[1])
    else:
        P(w, t, light[0], F, light[1], 'lantern')
    mid = ((bed[0] + head[0]) / 2, (bed[1] + head[1]) / 2)
    items = [it(WORKER_LABEL, (mid[0], 0.6, mid[1]), side, True),
             it('worker-room chest', (chest[0], 1, chest[1]), side, True, only='check')]
    return items, dict(cells=set(cells), bed=(bed, head), chest=chest, light=light, door=door,
                       hanging=hanging)


# ================================================================ tower-house rooms
# Shells, floors, stair, chimney and closets come from interiors.py (the kit
# tower houses). Local interior coordinates (ix, iz), front-left = (0, 0).
#
# Tall: interior 6 x 8 (ix 0..5, iz 0..7). Newel stair ix 3..5, iz 5..7;
#   chimney breast (5, 3..4), hearth cells (4, 3..4); guard rails (2, 6..7);
#   side windows at iz 2 and 5, front/back windows at ix 1 and 4 (floor +1..+2);
#   top storey (+18): closet steps (0, 0), (5, 0), (0, 7) (turrets fl, fr, bl).
# Short: interior 6 x 6 (ix 0..5, iz 0..5). Newel stair ix 0..2, iz 0..2
#   (front-left, newel (1, 1)); breast (5, 2..3), hearth cells (4, 2..3);
#   windows at 1 and 4 on every wall; +6 landing (2, 2), rails (0..1, 3) and
#   (3, 0); +12 landing (0, 2), rails (3, 0..2) and (2, 3); top storey (+12):
#   closet steps (5, 0) and (0, 5) (turrets fr, bl).

def closet_cells(t):
    """{turret: (step cell, closet cells)} for the turrets this tower has."""
    cells = I._closet_cells(t.IW, t.ID)
    return {n: (cells[n][0], cells[n][2]) for n in t.spec['kit']['turrets']}


def room_bedroom(w, t, F, top):
    """the owner's bedroom (+12 tall): the lord's chamber, refined."""
    w.bed(t.X(1), F, t.Z(3), 'red_bed', '-x')                 # head on the left wall
    for iz in (2, 4):                                         # two night stands
        P(w, t, 0, F, iz, 'barrel')
        P(w, t, 0, F + 1, iz, 'candle', lit=True)
    P(w, t, 0, F + 3, 3, 'red_banner', wall='-x')             # banner over the bed head
    for iz in (6, 7):                                         # wardrobe (no window here)
        for y in (F, F + 1):
            P(w, t, 0, y, iz, 'spruce_planks')
            P(w, t, 1, y, iz, 'spruce_trapdoor', open=True, facing='-x')
    P(w, t, 0, F, 5, 'chest', facing='+x')                    # clothes chest under the window
    for ix, iz in ((2, 2), (2, 3), (2, 4), (3, 2), (3, 3), (3, 4)):   # rug
        P(w, t, ix, F, iz, 'red_carpet')
    P(w, t, 2, F, 0, 'dark_oak_slab', half='top')             # writing desk
    P(w, t, 3, F, 0, 'dark_oak_slab', half='top')
    P(w, t, 2, F + 1, 0, 'candle', lit=True)
    P(w, t, 3, F, 1, 'dark_oak_stairs', facing='+z')          # chair at the desk
    P(w, t, 4, F, 0, 'lectern')
    P(w, t, 5, F, 0, 'barrel')                                # spare blankets
    lantern(w, t, 2, F, 3)
    return [it('Red bed: sleeping sets your respawn point', (0.5, 1, 3), 'left', True),
            it('Night stands (barrels) + candles', (0, 1.4, 2), 'left', True),
            it('Red banner over the bed', (0, 3, 3), 'left'),
            it('Wardrobe: planks + open trapdoors', (0, 2, 6.5), 'left'),
            it('Clothes chest', (0, 1, 5), 'left', True),
            it('Rug (red carpet)', (2, 0.1, 3), 'left'),
            it('Writing desk + candle', (2.5, 1, 0), 'right', True),
            it('Chair', (3, 0.5, 1), 'right'),
            it('Lectern (journal)', (4, 1, 0), 'right', True),
            it('Blanket barrel', (5, 1, 0), 'right', True),
            it('Fireplace on the chimney breast', (5, 1, 3.5), 'right'),
            it('Hearth stones', (4, 0, 3.5), 'right', only='plan')]


def room_storage(w, t, F, top):
    """Personal storage / wardrobe (+18 tall), with the 3 turret closets."""
    for iz in (3, 4):                                         # left wall: double chest ...
        for y in (F, F + 1):                                  # ... stacked 2 high
            P(w, t, 0, y, iz, 'chest', facing='+x')
        frame_on(w, t, 0, F + 2, iz, '-x', {3: 'food', 4: 'sword'}[iz])
    for iz in (6, 7):                                         # back-left: double chest, 2 high
        for y in (F, F + 1):
            P(w, t, 1, y, iz, 'chest', facing='-x')
    for iz in (2, 5):                                         # barrels under the side windows
        P(w, t, 0, F, iz, 'barrel')
    for ix in (2, 3):                                         # front wall: barrel row, 2 high
        for y in (F, F + 1):
            P(w, t, ix, y, 0, 'barrel', facing='+z')
        frame_on(w, t, ix, F + 2, 0, '-z', ['arrow', 'paper'][ix - 2])
    P(w, t, 1, F, 0, 'crafting_table')
    for iz in (1, 2):                                         # shulker shelf by the window
        P(w, t, 5, F, iz, 'purple_shulker_box')
    P(w, t, 2, F, 4, 'ender_chest', facing='-x')
    lantern(w, t, 2, F, 2)
    for name, (step, cl) in closet_cells(t).items():          # a chest in each closet
        cx, cz = cl[1]
        P(w, t, cx, t.top - 3, cz, 'chest', facing='+x' if cx < 0 else '-x')
    return [it('Double chest, 2 high, item-frame labels above', (0, 2, 3.5), 'left', True),
            it('Double chest, 2 high', (1, 2, 6.5), 'left', True),
            it('Barrels under the windows', (0, 1, 2), 'left', True),
            it('Barrel row (2 high) + frames', (2.5, 2, 0.3), 'right', True),
            it('Crafting table', (1, 1, 0), 'left', True),
            it('Shulker-box shelf (lids need air above)', (5, 1, 1.5), 'right', True),
            it('Ender chest', (2, 0.8, 4), 'left', True),
            it('Turret closet: chest + candle', (0, 2.5, -1), 'left', only='plan'),
            it('Turret closet: chest + candle ', (6, 2.5, 0), 'right', only='plan'),
            it('Turret closet (3 in all): chest + candle', (6, 2.5, 0), 'right', only='cut'),
            it('Turret closet: chest + candle  ', (-1, 2.5, 7), 'left', only='plan'),
            it('Step up into the closet', (5, 0.5, 0), 'right', only='plan'),
            it('Chimney flue (no fire on this floor)', (5, 1, 3.5), 'right')]


INGREDIENTS = ['blaze_powder', 'nether_wart', 'glowstone', 'redstone', 'gunpowder']


def room_potion(w, t, F, top):
    """Potion room (+6 short). Front-right counter by the stair, ingredient
    barrels along the back wall, cauldron beside the counter."""
    for ix in (3, 4, 5):                                      # counter; (3, 0) also guards the stair
        P(w, t, ix, F, 0, 'polished_deepslate')
    P(w, t, 4, F + 1, 0, 'brewing_stand')                     # one brewing stand, mid-counter
    P(w, t, 5, F, 1, 'cauldron', level=3, fill='water')       # water cauldron at the counter end
    for n, name in enumerate(INGREDIENTS):                    # ingredient barrels, back wall,
        P(w, t, n + 1, F, 5, 'barrel')                        # labels on their fronts
        frame_on(w, t, n + 1, F, 4, '+z', name)
    P(w, t, 0, F, 5, 'barrel')                                # glass bottles (a barrel, so it
    frame_on(w, t, 0, F + 1, 5, '+z', 'bottle')               # never pairs with a chest)
    P(w, t, 2, F, 3, 'lectern')                               # recipe book, at the stair head
    lantern(w, t, 3, F, 3)
    return [it('Brewing stand on a deepslate counter', (4, 1.5, 0), 'right', True),
            it('Counter end guards the stair', (3, 0.5, 0), 'right', only='cut'),
            it('Water cauldron (fill bottles)', (5, 1, 1), 'right', True),
            it('5 ingredient barrels, item-frame labels (open from the top)', (3, 1, 5),
               'right', True),
            it('Glass-bottle barrel, label on the wall above', (0, 1.2, 5), 'left', True),
            it('Lectern with the recipe book', (2, 1, 3), 'left', True),
            it('Fireplace', (5, 1, 2.5), 'right')]


def room_potion_store(w, t, F, top):
    """Potion store (+12 short, top storey): nether wart in sunk soul sand
    (wart needs no light), potion chest, a cauldron of potion, wart in the
    two turret closets."""
    for ix in (1, 2, 3, 4):                                   # sunk soul-sand bed 4 x 2
        for iz in (4, 5):
            P(w, t, ix, F - 1, iz, 'soul_sand')               # replaces the floor finish
            P(w, t, ix, F, iz, 'nether_wart')
    for iz in (4, 5):                                         # potion double chest
        P(w, t, 5, F, iz, 'chest', facing='-x')
    frame_on(w, t, 5, F + 1, 5, '+z', 'potion')
    P(w, t, 5, F, 1, 'cauldron', level=3, fill='potion')       # stored potion (Bedrock)
    P(w, t, 4, F, 0, 'barrel')                                # wart harvest barrel
    frame_on(w, t, 4, F, 1, '-z', 'nether_wart')
    lantern(w, t, 3, F, 3)
    ty = t.top - 3
    for name, (step, cl) in closet_cells(t).items():         # wart in the turret closets too
        for (cx, cz) in cl[:2]:
            P(w, t, cx, ty - 1, cz, 'soul_sand')
            P(w, t, cx, ty, cz, 'nether_wart')
    return [it('Nether wart in sunk soul sand (4 x 2, no light needed)', (2.5, 0.3, 4.5),
               'left', True),
            it('Potion chest (double) + label', (5, 1, 4.5), 'right', True),
            it('Cauldron of stored potion', (5, 1, 1), 'right', True),
            it('Wart harvest barrel + label', (4, 1, 0), 'right', True),
            it('Turret closet: wart on soul sand', (5, 1.9, -1), 'right', only='plan'),
            it('Turret closet: wart on soul sand ', (-1, 1.9, 5), 'left', only='plan'),
            it('Turret closet floor: soul sand (wart above the cut; 2 closets)', (6, 1.9, 0),
               'right', only='cut'),
            it('Step up into the closet', (5, 0.5, 0.3), 'right', only='plan'),
            it('Fireplace', (5, 1, 2.5), 'right')]


TALL_ROOMS = ['store', 'hall', 'bedroom', 'storage', 'garret']
SHORT_ROOMS = ['store', 'potion', 'potion_store', 'garret']
ROOM_FN = dict(bedroom=room_bedroom, storage=room_storage, potion=room_potion,
               potion_store=room_potion_store)
HEARTH_ROOMS = ('hall', 'bedroom', 'potion', 'potion_store')
ROOM_TITLE = dict(bedroom="the owner's bedroom", storage='Personal storage / wardrobe',
                  potion='Potion room (brewing)', potion_store='Potion store + nether wart',
                  armory='Armory', loom='Loom and fabric room', cartography='Cartography room',
                  kitchen='Kitchen + smokehouse', stable='Stable')


def tower(w, x0, z0, g, size, rooms):
    """interiors.tower_house ('tall' or 'short') with our room list: same
    shell, slabs, chimney, closets, stair and rails; our fit-outs where
    ROOM_FN has one, the interiors.py rooms otherwise. Each of our rooms
    gets a 'Stair landing' label. Returns (info, {room: items})."""
    t = I.shell(w, x0, z0, g, size)
    assert len(rooms) == t.n + 1, (size, rooms)
    I.slabs(w, t)
    I.chimney(w, t, [k for k, r in enumerate(rooms) if r in HEARTH_ROOMS])
    I.closets(w, t)
    path = I.stair(w, t)
    I.rails(w, t, path)
    info = dict(t=t, rooms=rooms, path=path, w=w)
    items = {}
    for k, r in enumerate(rooms):
        F = t.floors[k]
        if r in ROOM_FN:
            land = [t.L(*c) for c in I.landing(path, k)]
            mx = sum(c[0] for c in land) / len(land)
            mz = sum(c[1] for c in land) / len(land)
            n = f' ({len(land)} cells)' if len(land) > 1 else ''
            items[r] = ROOM_FN[r](w, t, F, k == t.n - 1) + [
                it(f'Stair landing{n}', (mx, 0, mz), 'left' if mx < t.IW / 2 else 'right')]
        else:
            I.ROOM_FN[(size, r)](w, t, F)
            items[r] = []
    return info, items


def tower_landing_exit(info, k):
    """A walkable room cell beside storey k's landing (the walking entry),
    in local coordinates."""
    t, path = info['t'], info['path']
    cells = {c for c, _, _ in path}
    for c in I.landing(path, k):
        for e in I.nb(c):
            ix, iz = t.L(*e)
            if 0 <= ix < t.IW and 0 <= iz < t.ID and e not in cells and \
                    walkable(info['w'], t, ix, iz, t.floors[k]):
                return (ix, iz)
    raise ValueError(k)


# ================================================================ gatehouse armory
HATCH = (9, 4)            # interiors thread: ladder hatch from the guardroom, local (11, 4)


def gatehouse_armory(w, cx0, cz0, g, p):
    """kit.gatehouse plus the armory on the upper floor (walk g + 6). Access
    (kit v3 + interiors thread): the wall-walk doors in both side walls at
    iz WALK_IZ, and a ladder from the guardroom through a 1 x 1 hatch at
    interior cell HATCH. The ground floor (gatekeeper's room, guardroom,
    ladder) is built by interiors_modules.gatehouse, which calls this."""
    info = K.gatehouse(w, cx0, cz0, g, p)
    x0 = cx0 + K.GATE_X
    bz0 = cz0 + K.GATE_FRONT                                  # kit v3 body
    t = Frame(x0, bz0, K.GATE_W, K.GATE_D, g, K.GATE_H)       # interior 11 x 5
    F = t.floor(1)
    items = room_armory(w, t, F)
    return t, F, items, info


WALK_IZ = (1, 2)          # kit v3: wall-walk doors in both side walls (interior rows)
ARMOR_STANDS = (4, 6)     # ESTIMATE: pair flanking the back-wall centre (ix 5)


def room_armory(w, t, F):
    """Armory (gatehouse +6, interior 11 x 5: ix 0..10, iz 0..4)."""
    for ix in ARMOR_STANDS:                                   # a symmetric pair of armour
        P(w, t, ix, F, 4, 'armor_stand', facing='-z')         # stands, flanking the wall centre
        P(w, t, ix, F + 3, 4, 'red_banner', wall='+z')        # banner above each stand
    # kit v3: the wall walk enters through 2 x 3 doors in both side walls at
    # iz WALK_IZ, so the left wall keeps those two rows clear
    weapons = ['sword', 'sword', 'bow', 'crossbow', 'trident', 'trident']
    for n, (iz, y) in enumerate([(3, F + 3), (4, F + 3), (3, F + 2), (4, F + 2), (3, F + 1),
                                 (4, F + 1)]):
        frame_on(w, t, 0, y, iz, '-x', weapons[n])            # weapon rack, left wall
    for ix in (0, 1):                                         # spare gear double chest
        P(w, t, ix, F, 0, 'chest', facing='+z')               # in the front-left corner
    frame_on(w, t, 0, F + 1, 0, '-z', 'chestplate')
    frame_on(w, t, 1, F + 1, 0, '-z', 'shield')
    P(w, t, 2, F, 0, 'smithing_table')                        # front wall work row
    P(w, t, 3, F, 0, 'anvil', axis='x')
    P(w, t, 4, F, 0, 'grindstone', axis='x')
    P(w, t, 6, F, 0, 'fletching_table')
    P(w, t, 7, F, 0, 'barrel')                                # arrows
    for ix in (8, 9):
        P(w, t, ix, F, 0, 'chest', facing='+z')               # arrow double chest
    for iz in (3, 4):
        P(w, t, 10, F, iz, 'chest', facing='-x')              # spare-gear double chest
    lantern(w, t, 3, F, 2)
    lantern(w, t, 8, F, 2)
    return [it('Armour stands: a pair flanking the back-wall centre', (4, 1.6, 4), 'left', True),
            it('Banner above each stand', (6, 3.4, 4), 'right', only='cut'),
            it('Weapon rack: item frames (swords, bows, crossbow, tridents)', (0, 2.5, 3.5), 'left'),
            it('Spare-gear double chest + labels', (0.5, 1, 0), 'left', True),
            it('Smithing table', (2, 1, 0), 'left', True),
            it('Anvil', (3, 1, 0), 'left', True),
            it('Grindstone', (4, 1, 0), 'right', True),
            it('Fletching table', (6, 1, 0), 'right', True),
            it('Barrel of arrows', (7, 1, 0), 'right', True),
            it('Arrow double chest', (8.5, 1, 0), 'right', True),
            it('Double chest: spare armour', (10, 1, 3.5), 'right', True),
            it('Wall-walk door (both side walls)', (10.6, 1, 1.5), 'right'),
            it('Ladder hatch from the guardroom below', (HATCH[0], 0, HATCH[1]), 'right')]


# ================================================================ plain shell for new modules
def shell(w, x0, z0, W, D, g, H, slabs=(), roof_axis='x', windows=(), doors=(), top_slab=False):
    """Kit shell: stone-brick mix walls g..g+H-1, cobblestone base course,
    2-block floor slabs under the walking levels in `slabs` (storey k),
    steep deepslate-tile gable roof from g+H. windows: [(face, i, y)],
    doors: [(face, i, w)] (dark oak, chiseled lintel at floor+2).
    Returns (Frame, ridge_top)."""
    t = Frame(x0, z0, W, D, g, H)
    w.hollow(t.x0, g, t.z0, t.x1, t.top, t.z1, K.BODY)
    w.clear(t.x0 + 1, g, t.z0 + 1, t.x1 - 1, t.top, t.z1 - 1)
    w.fill(t.x0 + 1, g - 1, t.z0 + 1, t.x1 - 1, g - 1, t.z1 - 1, 'smooth_stone')   # ground floor
    for k in slabs:
        for y in K.slab_rows(g, k):
            w.fill(t.x0 + 1, y, t.z0 + 1, t.x1 - 1, y, t.z1 - 1,
                   'spruce_planks' if y == K.slab_rows(g, k)[-1] else 'stone_bricks')
    K.band(w, t.x0, t.x1, t.z0, t.z1, g, K.BASE)
    for face, i, y in windows:
        x, z = _wall_xz(t, face, i)
        for yy in range(y, y + K.WIN_H):
            w.put(x, yy, z, K.GLASS, axis='z' if face in ('left', 'right') else 'x')
    for face, i, y in doors:
        x, z = _wall_xz(t, face, i)
        f = {'front': '-z', 'back': '+z', 'left': '-x', 'right': '+x'}[face]
        w.door(x, y, z, K.DOOR, facing=f)
        w.put(x, y + 2, z, K.FEATURE)
    top = K.steep_gable(w, t.x0, t.x1, t.z0, t.z1, t.top + 1, roof_axis, K.BODY)
    K.weather(w)
    return t, top


def _wall_xz(t, face, i):
    if face == 'front':
        return t.X(i), t.z0
    if face == 'back':
        return t.X(i), t.z1
    if face == 'left':
        return t.x0, t.Z(i)
    return t.x1, t.Z(i)


def stair_straight(w, t, k, ix0, iz, n=K.STOREY - 1):
    """Straight stair up the back wall: treads at ix0..ix0+n-1 (row iz)
    climbing +x from storey k-1 to storey k; landing at ix0+n on storey k.
    Cuts the opening (never a 1-block shelf) and rails the upper edge."""
    lo = t.floor(k - 1)
    hi = t.floor(k)
    for j in range(n):
        s = lo + 1 + j                                        # walking level of tread j
        P(w, t, ix0 + j, s - 1, iz, K.TRIM_STAIRS, facing='+x')
        for y in (s, s + 1):
            if lo <= y <= hi - 1 and y >= hi - K.SLAB:
                w.remove(*t.at(ix0 + j, y, iz))
        if s + 1 >= hi - K.SLAB:                              # headroom cut reached the slab:
            for y in K.slab_rows(t.g, k):                     # take both layers
                if y != s - 1:
                    w.remove(*t.at(ix0 + j, y, iz))
        for y in range(lo, s - 1):                            # solid under the tread
            if y < hi - K.SLAB:
                P(w, t, ix0 + j, y, iz, 'stone_bricks')
    opening = [ix0 + j for j in range(n) if w.get(*t.at(ix0 + j, hi - 1, iz)) is None]
    for ix in opening:                                        # rail on the upper floor
        P(w, t, ix, hi, iz - 1, 'spruce_fence')
    P(w, t, min(opening) - 1, hi, iz, 'spruce_fence')
    return dict(treads=[(ix0 + j, lo + 1 + j) for j in range(n)], landing=(ix0 + n, iz),
                foot=(ix0 - 1, iz), opening=opening)


# ================================================================ workshop range
WORKSHOP = dict(W=13, D=8, H=2 * K.STOREY)   # ESTIMATE: great-hall footprint, 2 storeys
WORKSHOP_OFF = (1, 1)                        # ESTIMATE: in its cell, like the great hall
STAIR_IX0 = 1                                # straight stair: treads ix 1..5 on the back row
WORKSHOP_WORKER = [(ix, iz) for ix in range(3) for iz in range(3)]   # ESTIMATE: front-left 3 x 3


def workshop(w, cx0, cz0, g):
    W, D, H = WORKSHOP['W'], WORKSHOP['D'], WORKSHOP['H']
    up = K.floor_level(g, 1)
    wins = [('front', 2, g + 1), ('front', 8, g + 1)] + \
           [('front', i, up + 1) for i in (1, 3, 7, 9)] + \
           [('left', i, up + 1) for i in (1, 4)] + [('right', i, up + 1) for i in (1, 4)]
    t, top = shell(w, cx0 + WORKSHOP_OFF[0], cz0 + WORKSHOP_OFF[1], W, D, g, H, slabs=(1, 2),
                   windows=wins, doors=[('front', 5, g)])
    st = stair_straight(w, t, 1, STAIR_IX0, t.ID - 1)
    loom = room_loom(w, t, g)
    wi, wr = worker_room(w, t, g, WORKSHOP_WORKER, [(3, iz) for iz in range(4)] +
                         [(ix, 3) for ix in range(3)], door=(1, 3), door_facing='+z',
                         bed=(0, 1), bed_facing='-z', chest=(2, 0), chest_facing='+z',
                         light=(1, 1), hanging=True)
    loom += wi
    carto = room_cartography(w, t, up)
    # sheep pen in the yard behind
    px0, px1, pz0, pz1 = cx0 + 2, cx0 + 8, cz0 + 10, cz0 + 14
    for x in range(px0, px1 + 1):
        for z in range(pz0, pz1 + 1):
            if x in (px0, px1) or z in (pz0, pz1):
                w.put(x, g, z, 'oak_fence')
    w.put(px1, g, pz0 + 2, 'oak_fence_gate', facing='+x')
    for (x, z, f) in ((px0 + 2, pz0 + 2, '+x'), (px0 + 4, pz0 + 1, '-z'), (px0 + 3, pz0 + 3, '-x')):
        w.put(x, g, z, 'sheep', facing=f)
    return t, st, loom, carto, dict(pen=(px0, px1, pz0, pz1), worker=wr)


WOOL = ['wool_white', 'wool_red', 'wool_blue', 'wool_yellow', 'wool_green']
DYES = ['dye_red', 'dye_blue', 'dye_yellow', 'dye_green']


def room_loom(w, t, F):
    """Loom and fabric room (workshop ground floor, inside 11 x 6)."""
    # the front-left corner (ix 0..2, iz 0..2) is the worker room (workshop())
    P(w, t, 4, F, 0, 'loom', facing='+z')                     # one loom on the front wall
    P(w, t, 6, F, 0, 'cauldron', level=3, fill='water')       # Bedrock: dye leather armour
    for n, iz in enumerate((4, 5)):                           # banner display: left wall
        P(w, t, 0, F + 3, iz, 'red_banner' if n % 2 == 0 else 'blue_banner', wall='-x')
    for n, iz in enumerate(range(0, 4)):                      # wool barrels, one per colour
        P(w, t, 10, F, iz, 'barrel', facing='-x')
        frame_on(w, t, 9, F, iz, '+x', WOOL[n])
    for n, ix in enumerate(range(6, 10)):                     # dye barrels on the back wall
        P(w, t, ix, F, 5, 'barrel', facing='-z')
        frame_on(w, t, ix, F, 4, '+z', DYES[n])
    P(w, t, 10, F, 5, 'chest', facing='-z')                   # banner patterns, spare banners
    frame_on(w, t, 10, F + 1, 5, '+z', 'banner_pattern')
    P(w, t, 9, F, 0, 'crafting_table')                        # bed-making corner
    P(w, t, 8, F, 0, 'chest', facing='+z')
    w.bed(t.X(7), F, t.Z(1), 'blue_bed', '-z')                # a finished bed
    for (ix, iz), c in zip([(4, 2), (5, 2), (6, 2), (7, 2), (4, 3), (5, 3), (6, 3), (7, 3)],
                           ['red', 'white', 'blue', 'yellow'] * 2):
        P(w, t, ix, F, iz, f'{c}_carpet')
    lantern(w, t, 5, F, 2)
    lantern(w, t, 8, F, 3)
    return [it('Loom', (4, 1, 0), 'left', True),
            it('Water cauldron (Bedrock: dye leather armour)', (6, 1, 0), 'right', True),
            it('Banner display (left wall)', (0, 3, 4.5), 'left', only='cut'),
            it('Carpet sampler', (5.5, 0.1, 2.5), 'left'),
            it('Straight stair up (5 treads)', (3, 3, 5), 'left'),
            it('Wool barrels, one per colour + frames', (10, 1, 1.5), 'right', True),
            it('Dye barrels + frames', (7.5, 1, 5), 'right', True),
            it('Chest: banner patterns, spare banners', (10, 1, 5), 'right', True),
            it('Bed corner: crafting table', (9, 1, 0), 'right', True),
            it('Bed corner: planks chest', (8, 1, 0), 'right', True),
            it('Finished bed', (7, 0.6, 0.5), 'right'),
            it('Front door', (5, 1, -0.5), 'right', only='plan')]


def room_cartography(w, t, F):
    """Cartography room (workshop upper floor, inside 11 x 6)."""
    for ix in range(t.IW):                                    # map wall: 11 x 3 = 33 maps
        for y in (F + 1, F + 2, F + 3):
            frame_on(w, t, ix, y, t.ID - 1, '+z', 'map')
    P(w, t, 1, F, 0, 'cartography_table')
    P(w, t, 9, F, 0, 'cartography_table')
    for ix in range(3, 8):                                    # central planning table
        for iz in (2, 3):
            P(w, t, ix, F, iz, 'dark_oak_slab', half='top')
    for ix, iz in ((4, 2), (5, 2), (6, 3), (4, 3)):
        P(w, t, ix, F + 1, iz, 'white_carpet')                # charts spread out
    P(w, t, 5, F + 1, 3, 'green_carpet')
    P(w, t, 3, F + 1, 2, 'candle', lit=True)
    P(w, t, 7, F + 1, 3, 'candle', lit=True)
    P(w, t, 0, F, 2, 'lectern', facing='+x')
    for iz in (1, 2):                                         # paper / compass / map chest
        P(w, t, 10, F, iz, 'chest', facing='-x')
    frame_on(w, t, 10, F + 1, 1, '+x', 'paper')
    frame_on(w, t, 10, F + 1, 2, '+x', 'compass')
    P(w, t, 10, F, 4, 'barrel')                               # blank maps
    lantern(w, t, 2, F, 2)
    lantern(w, t, 8, F, 2)
    lantern(w, t, 5, F, 1)
    return [it('Map wall: 11 x 3 = 33 maps in item frames', (2, 2.5, 5), 'left'),
            it('Cartography table', (1, 1, 0), 'left', True),
            it('Cartography table ', (9, 1, 0), 'right', True),
            it('Planning table (slabs + carpet charts)', (4, 1, 2.5), 'left'),
            it('Lectern (atlas)', (0, 1, 2), 'left', True),
            it('Chest: paper, compasses, maps + labels', (10, 1, 1.5), 'right', True),
            it('Barrel: blank maps', (10, 1, 4), 'right', True),
            it('Stair arrives (landing)', (6, 0, 5), 'right'),
            it('Rail round the stair opening', (4, 0.6, 4), 'right'),
            it('Lanterns', (8, 3.3, 2), 'right')]


# ================================================================ kitchen
KITCHEN = dict(W=12, D=8, H=K.STOREY)        # ESTIMATE (brief): 1 storey + loft under the roof
KITCHEN_OFF = (2, 2)                         # ESTIMATE: in its cell; garden behind
SMOKERS = (3,)                               # ix of the one automatic smoker column
BANK_IZ = 3                                  # smoker row (iz); output chests at iz 2, fuel row iz 4
KITCHEN_DOOR = 7                             # ix of the front and back doors
HEARTH_IZ = 2                                # the one campfire in the chimney breast (iz 2..3)
KITCHEN_WORKER = [(ix, iz) for ix in range(3) for iz in range(4)]    # ESTIMATE: loft, ladder end


def kitchen(w, cx0, cz0, g):
    W, D, H = KITCHEN['W'], KITCHEN['D'], KITCHEN['H']
    wins = [('front', i, g + 1) for i in (1, 3, 5)] + [('left', i, g + 1) for i in (2, 3)] + \
           [('back', 0, g + 1)]
    t, top = shell(w, cx0 + KITCHEN_OFF[0], cz0 + KITCHEN_OFF[1], W, D, g, H, slabs=(1,),
                   windows=wins, doors=[('front', KITCHEN_DOOR, g), ('back', KITCHEN_DOOR, g)])
    F = g
    loft = K.floor_level(g, 1)
    # big chimney on the +x gable: breast inside (ix 9, iz 2..3) and the gable wall up past the ridge
    for iz in (2, 3):
        for y in range(F - 1, top + 2):
            P(w, t, t.IW - 1, y, iz, 'stone_bricks')
            w.put(t.x1, y, t.Z(iz), 'stone_bricks')
        w.put(t.x1, top + 2, t.Z(iz), K.TRIM_SLAB)
        P(w, t, t.IW - 1, top + 2, iz, K.TRIM_SLAB)
    for y in (F, F + 1):                                      # 1-wide fireplace in the breast
        w.remove(*t.at(t.IW - 1, y, HEARTH_IZ))
    P(w, t, t.IW - 1, F, HEARTH_IZ, 'campfire')               # one cooking fire
    items = room_kitchen(w, t, F)
    # loft: ladder up the left wall through a hole in the slab
    lx, lz = 0, t.ID - 1
    for y in range(F, loft):
        P(w, t, lx, y, lz, 'ladder', wall='-x')
    for y in K.slab_rows(g, 1):
        w.remove(*t.at(lx, y, lz))
    P(w, t, lx, loft - 1, lz, 'ladder', wall='-x')
    P(w, t, lx, loft - 2, lz, 'ladder', wall='-x')
    # worker room at the ladder end of the loft (ix 0..2, iz 0..3)
    wi, wr = worker_room(w, t, loft, KITCHEN_WORKER, [(3, iz) for iz in range(5)] +
                         [(ix, 4) for ix in range(3)], door=(1, 4), door_facing='+z',
                         bed=(0, 2), bed_facing='-z', chest=(0, 3), chest_facing='+x',
                         light=(0, 0), hanging=False, mat='stone_bricks')
    for ix in range(4, 8):                                    # loft store beyond it
        P(w, t, ix, loft, 0, 'hay_block')
    for ix in range(5, 10):
        P(w, t, ix, loft, t.ID - 1, 'barrel')
    P(w, t, 9, loft, t.ID - 2, 'barrel')
    P(w, t, 5, loft, 1, 'hay_block')
    loft_items = wi + [it('Ladder up from the kitchen', (0, -0.5, 5), 'left'),
                       it('Loft store: hay bales', (5.5, 1, 0), 'right'),
                       it('Loft store: barrels', (7, 1, 5), 'right'),
                       it('Chimney breast', (9, 1, 2.5), 'right')]
    # kitchen garden in the yard behind
    gx0, gx1, gz0, gz1 = cx0 + 1, cx0 + 14, cz0 + 11, cz0 + 15
    crops = ['wheat'] * 3 + ['carrots'] * 3 + ['potatoes'] * 3 + ['beetroots'] * 3
    for x in range(gx0, gx1 + 1):
        for z in range(gz0, gz1 + 1):
            if x in (gx0, gx1) or z in (gz0, gz1):
                w.put(x, g, z, 'oak_fence')
            elif z == (gz0 + gz1) // 2:
                w.put(x, g - 1, z, 'water')
            else:
                w.put(x, g - 1, z, 'farmland')
                w.put(x, g, z, crops[x - gx0 - 1])
    dx = t.X(KITCHEN_DOOR)
    w.put(dx, g, gz0, 'oak_fence_gate', facing='-z')
    for z in range(t.z1 + 1, gz0):
        w.put(dx, g - 1, z, 'dirt_path')
    return t, items, dict(garden=(gx0, gx1, gz0, gz1), loft=loft, ladder=(lx, lz),
                          worker=wr, loft_items=loft_items)


def room_kitchen(w, t, F):
    """Kitchen (interior 10 x 6: ix 0..9, iz 0..5)."""
    b = BANK_IZ
    for ix in SMOKERS:                                        # automatic smoker column
        P(w, t, ix, F + 1, b, 'smoker', facing='-z', lit=True)
        P(w, t, ix, F + 2, b, 'hopper', facing='down')        # input hopper on top
        P(w, t, ix, F + 3, b, 'chest', facing='-z')           # raw-food chest on it
        P(w, t, ix, F, b, 'hopper', facing='-z')              # output hopper under the smoker
        P(w, t, ix, F, b - 1, 'chest', facing='-z')           # output chest in front
        P(w, t, ix, F + 1, b + 1, 'hopper', facing='-z')      # fuel hopper into the back (side)
        P(w, t, ix, F + 2, b + 1, 'chest', facing='+z')       # fuel chest on it
        P(w, t, ix, F, b + 1, 'stone_bricks')                 # plinth under the fuel hopper
    for ix in (SMOKERS[0] - 1, SMOKERS[0] + 1):               # prep counter either side
        P(w, t, ix, F, b, 'spruce_slab', half='top')
    # left counter: water-cauldron sink, then a run of counter slabs
    P(w, t, 0, F, 0, 'cauldron', level=3, fill='water')
    for iz in (1, 2, 3, 4):
        P(w, t, 0, F, iz, 'spruce_slab', half='top')
    # long serving table with a bench
    for iz in (1, 2, 3, 4):
        P(w, t, 6, F, iz, 'spruce_slab', half='top')
        P(w, t, 7, F, iz, 'spruce_stairs', facing='+x')
    P(w, t, 6, F + 1, 2, 'cake')
    P(w, t, 6, F + 1, 3, 'candle', lit=True)
    P(w, t, 9, F, 0, 'composter', level=3, fill='compost')
    for (ix, iz) in ((9, 4), (9, 5)):                         # food barrels
        P(w, t, ix, F, iz, 'barrel')
    P(w, t, 8, F, 5, 'hay_block')
    lantern(w, t, 3, F, 1)
    lantern(w, t, 8, F, 2)
    s = SMOKERS[0]
    return [it('Input chest (raw food) on a hopper pointing DOWN', (s, 3.9, b), 'left', True),
            it('Smoker, raised 1 (smoker at floor + 1)', (s, 1.5, b), 'left', True, only='cut'),
            it('Output chest (cooked food)', (s, 0.9, b - 1), 'left', True),
            it('Fuel chest on a hopper into the smoker side (back)', (s, 2.9, b + 1), 'right', True),
            it('Prep counter either side of the smoker', (s + 1, 1, b), 'right'),
            it('Service aisle behind the smoker (fuel)', (4.5, 0, 5), 'right', only='plan'),
            it('Water cauldron = sink', (0, 1, 0), 'left', True),
            it('Counter (spruce top slabs)', (0, 1, 2.5), 'left'),
            it('Hearth: one campfire under the chimney', (9, 0.5, HEARTH_IZ), 'right', True),
            it('Long serving table + bench', (6, 1, 1.5), 'right'),
            it('Cake', (6, 1.5, 2), 'right', True, only='plan'),
            it('Composter', (9, 1, 0), 'right', True, only='plan'),
            it('Food barrels + hay bale', (9, 1, 4.5), 'right', True),
            it('Ladder to the loft', (0, 1.5, 5), 'left')]


# ================================================================ stable (SUPERSEDED)
# SUPERSEDED: the user chose the wall-attached stable, option A (stable_wall_a,
# below). This freestanding two-cell stable is kept for reference only and is
# no longer rendered by any scene.
# Two cells long: the brief's 8 stalls of 3 x 3 clear with fence
# dividers, a 3-wide aisle and an end bay need 21 x 13 (a 16 x 16 cell
# fits only 3 stalls a side). The paddock takes the rest of the pair.
STALL = 3                     # brief: stalls 3 wide x 3 deep (clear)
AISLE = 3                     # brief: 3-wide aisle along x
BAYS = 4                      # brief: 8 stalls = 4 a side
END_BAY = 3                   # tack room (front) / feed bay (back) at the -x end
STABLE_W = 2 + END_BAY + 1 + BAYS * STALL + (BAYS - 1)     # = 21 (2 walls)
STABLE_D = 2 + 2 * STALL + 2 + AISLE                         # = 13
STABLE_OFF = (1, 1)           # ESTIMATE: in the first of its two cells
STABLE_H = K.STOREY           # 1 storey (4 clear) + hay loft at +6 under the roof
STABLE_WORKER = [(ix, iz) for ix in range(3) for iz in range(4)]     # ESTIMATE: groom's room, loft


def stall_x(n):
    """ix of the first column of stall bay n (0..3)."""
    return END_BAY + 1 + n * (STALL + 1)


def stable(w, cx0, cz0, g):
    """SUPERSEDED by stable_wall_a (option A, chosen). Not rendered."""
    W, D = STABLE_W, STABLE_D
    az0 = STALL + 1                                           # aisle rows iz 4..6
    wins = [('front', stall_x(n) + 1, g + 1) for n in range(BAYS)] + \
           [('back', stall_x(n) + 1, g + 1) for n in range(BAYS)] + [('front', 1, g + 1)]
    t, top = shell(w, cx0 + STABLE_OFF[0], cz0 + STABLE_OFF[1], W, D, g, STABLE_H, slabs=(1,),
                   windows=wins)
    F = g
    # wagon openings on both gables: 3 wide x 3 high, closed by fence gates
    for x in (t.x0, t.x1):
        for iz in range(az0, az0 + AISLE):
            for y in (F, F + 1, F + 2):
                w.remove(x, y, t.Z(iz))
            w.put(x, F, t.Z(iz), 'spruce_fence_gate', facing='-x' if x == t.x0 else '+x',
                  open=(x == t.x1))
            w.put(x, F - 1, t.Z(iz), 'smooth_stone')
        for iz in range(az0 - 1, az0 + AISLE + 1):
            w.put(x, F + 3, t.Z(iz), K.FEATURE)              # lintel
    items = room_stable(w, t, F)
    # hay loft: ladder in the feed bay, hay and barrels on the loft
    loft = K.floor_level(g, 1)
    lx, lz = 0, t.ID - 1
    for y in range(F, loft):
        P(w, t, lx, y, lz, 'ladder', wall='-x')
    for y in K.slab_rows(g, 1):                               # hole in the slab, ladder through it
        P(w, t, lx, y, lz, 'ladder', wall='-x')
    # groom's room in the front-left corner of the loft (ix 0..2, iz 0..3), over the tack room
    wi, wr = worker_room(w, t, loft, STABLE_WORKER, [(3, iz) for iz in range(5)] +
                         [(ix, 4) for ix in range(3)], door=(1, 4), door_facing='+z',
                         bed=(0, 2), bed_facing='-z', chest=(0, 3), chest_facing='+x',
                         light=(0, 0), hanging=False, mat='stone_bricks')
    for ix in range(2, t.IW - 1, 2):
        for iz in (0, 1, t.ID - 2, t.ID - 1):
            if ix > 3 or iz > 4:                              # not inside the groom's room
                P(w, t, ix, loft, iz, 'hay_block')
    P(w, t, 4, loft + 1, 0, 'hay_block')
    loft_items = wi + [it('Ladder up from the feed bay', (0, -0.5, 10), 'left'),
                       it('Hay bales along the eaves', (10, 1, 0), 'right'),
                       it('Hay bales along the eaves ', (12, 1, 10), 'right')]
    # paddock: the rest of the two-cell pair, oak fence
    px0, px1, pz0, pz1 = t.x1 + 2, cx0 + 31, cz0 + 1, cz0 + 14
    for x in range(px0, px1 + 1):
        for z in range(pz0, pz1 + 1):
            if x in (px0, px1) or z in (pz0, pz1):
                w.put(x, g, z, 'oak_fence')
    for iz in range(az0, az0 + AISLE):                        # open to the +x wagon gate
        w.remove(px0, g, t.Z(iz))
    for z in (t.Z(az0) - 1, t.Z(az0 + AISLE)):                 # fence run from wall to paddock
        w.put(t.x1 + 1, g, z, 'oak_fence')
    w.put(px0 + 4, g, pz0 + 2, 'horse', facing='+z')
    w.put(px0 + 6, g, pz1 - 3, 'horse', facing='-x')
    w.put(px1 - 2, g, pz0 + 6, 'hay_block')
    w.put(px1 - 2, g, pz0 + 8, 'cauldron', level=3, fill='water')
    return t, items, dict(paddock=(px0, px1, pz0, pz1), loft=loft, aisle=(az0, az0 + AISLE - 1),
                          worker=wr, loft_items=loft_items)


def room_stable(w, t, F):
    """Stable (interior 19 x 11): stalls iz 0..2 (front) and 8..10 (back),
    fence lines iz 3 and 7, aisle iz 4..6, end bay ix 0..2."""
    fz = {'front': STALL, 'back': t.ID - 1 - STALL}          # fence rows 3 and 7
    rows = {'front': range(0, STALL), 'back': range(t.ID - STALL, t.ID)}
    for side in ('front', 'back'):
        z = fz[side]
        back = 0 if side == 'front' else t.ID - 1
        for ix in range(END_BAY, t.IW):                       # fence line along the aisle
            P(w, t, ix, F, z, 'oak_fence')
        for n in range(BAYS):
            x0 = stall_x(n)
            gate = x0 + 1
            P(w, t, gate, F, z, 'oak_fence_gate', facing='+z' if side == 'front' else '-z',
              open=(n == 3 and side == 'back'))
            if n < BAYS - 1:                                  # divider fence
                for iz in rows[side]:
                    P(w, t, x0 + STALL, F, iz, 'oak_fence')
            P(w, t, x0, F, back, 'hay_block')                 # hay bale (feed)
            P(w, t, x0 + 2, F, back, 'cauldron', level=3, fill='water')   # water trough
            lantern(w, t, x0 + 1, F, rows[side][1])
            if (n + (side == 'back')) % 2 == 0:
                P(w, t, x0 + 1, F, rows[side][1], 'horse',
                  facing='+z' if side == 'front' else '-z')   # head to the aisle
        for iz in rows[side]:                                 # end-bay partition
            P(w, t, END_BAY, F, iz, 'spruce_planks' if side == 'front' else 'oak_fence')
            if side == 'front':
                P(w, t, END_BAY, F + 1, iz, 'spruce_planks')
    # tack room: front end bay, closed by a plank wall with a door
    for ix in range(0, END_BAY):
        for y in (F, F + 1):
            P(w, t, ix, y, fz['front'], 'spruce_planks')
    P(w, t, END_BAY, F, fz['front'], 'spruce_planks')
    P(w, t, END_BAY, F + 1, fz['front'], 'spruce_planks')
    w.remove(*t.at(1, F, fz['front'])); w.remove(*t.at(1, F + 1, fz['front']))
    w.door(t.X(1), F, t.Z(fz['front']), 'dark_oak_door', facing='+z')
    for ix in (0, 1):
        P(w, t, ix, F, 0, 'chest', facing='+z')               # saddles, leads
    P(w, t, 2, F, 0, 'barrel')                                # golden carrots
    frame_on(w, t, 0, F + 1, 0, '-z', 'saddle')
    frame_on(w, t, 1, F + 1, 0, '-z', 'lead')
    frame_on(w, t, 2, F + 1, 0, '-z', 'golden_carrot')
    for iz, a in ((1, 'horse_armor'), (2, 'gold_horse_armor')):
        frame_on(w, t, 0, F + 1, iz, '-x', a)                 # horse armour on display
    frame_on(w, t, 0, F + 2, 1, '-x', 'diamond_horse_armor')
    P(w, t, 2, F, 2, 'lectern', facing='-x')
    lantern(w, t, 1, F, 1)
    # feed bay (back end): hay stacks, ladder corner kept free
    for (ix, iz) in ((1, 8), (2, 8), (2, 9)):
        P(w, t, ix, F, iz, 'hay_block')
    P(w, t, 2, F + 1, 8, 'hay_block')
    P(w, t, 1, F, 10, 'barrel')
    lantern(w, t, 1, F, 5)
    lantern(w, t, 9, F, 5)
    lantern(w, t, 17, F, 5)
    s0 = stall_x(0)
    return [it('Stall 3 x 3 (clear) with fence-gate front', (s0 + 1, 0.3, 1), 'left'),
            it('Hay bale (feed)', (s0, 1, 0), 'left', True),
            it('Water trough (water cauldron)', (s0 + 2, 1, 0), 'left', True),
            it('Fence gate into the stall', (s0 + 1, 1, 3), 'left'),
            it('Oak-fence divider', (stall_x(1) - 1, 1, 1), 'left', only='plan'),
            it('Tack room: chests (saddles, leads)', (0.5, 1, 0), 'left', True),
            it('Golden-carrot barrel', (2, 1, 0), 'left', True, only='plan'),
            it('Horse armour in item frames (stands cannot hold it)', (0, 2, 1.5), 'left'),
            it('Lectern (stud book)', (2, 1, 2), 'left', True, only='plan'),
            it('Feed bay: hay stacks', (2, 1.5, 8.5), 'left'),
            it('Ladder to the hay loft', (0, 1.5, 10), 'left'),
            it('Aisle 3 wide (x), wagon gates both gables', (10, 0, 5), 'right'),
            it('Wagon gate: 3 fence gates (open shown)', (19, 1, 5), 'right'),
            it('Horse (placeholder)', (stall_x(2) + 1, 1.5, 1), 'right'),
            it('Stall lantern', (stall_x(3) + 1, 3.3, 9), 'right', only='plan')]


# ================================================================ checks
PASSABLE = {'red_carpet', 'blue_carpet', 'white_carpet', 'purple_carpet', 'green_carpet',
            'yellow_carpet', 'candle', 'lantern', 'item_frame', 'ladder', 'red_banner',
            'blue_banner', 'torch', 'nether_wart', 'wheat', 'carrots', 'potatoes', 'beetroots'}


def passable(w, p):
    b = w.blocks.get(p)
    if b is not None and b.name == 'lantern' and not b.get('hanging'):
        return False                   # a lantern standing on the floor is in the way
    if b is None or b.name in PASSABLE:
        return True
    if 'fence_gate' in b.name:
        return True                    # the player opens gates (horses do not)
    if b.name.endswith('_door'):
        return True
    if b.name.endswith('_trapdoor') and b.get('open'):
        return True                    # a 3/16 panel at the cell edge: 13/16 left to walk
    return False


def walkable(w, t, ix, iz, F):
    x, z = t.X(ix), t.Z(iz)
    below = w.blocks.get((x, F - 1, z))
    return below is not None and passable(w, (x, F, z)) and passable(w, (x, F + 1, z))


def reach(w, t, F, entry, extra=()):
    """Cells of floor F reachable on foot from `entry` (interior coords)."""
    cells = {(ix, iz) for ix in range(t.IW)
             for iz in range(t.ID)} | set(extra)
    seen = set()
    q = deque([entry])
    while q:
        c = q.popleft()
        if c in seen or c not in cells or not walkable(w, t, c[0], c[1], F):
            continue
        seen.add(c)
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q.append((c[0] + dx, c[1] + dz))
    return seen


def access(w, t, F, entry, items, name):
    """Every working block (item.work) must have a reachable cell beside it
    (4-neighbour) or be reachable itself (blocks on the floor you stand on)."""
    ok = reach(w, t, F, entry)
    bad = []
    for itm in items:
        if not itm.work:
            continue
        ix, iz = round(itm.at[0] - 0.49), round(itm.at[2] - 0.49)
        cells = {(int(ix), int(iz))}
        # a label point between two cells (x.5) covers both
        if (itm.at[0] * 2) % 2 == 1:
            cells.add((int(itm.at[0] + 0.5), int(iz)))
        if (itm.at[2] * 2) % 2 == 1:
            cells.add((int(ix), int(itm.at[2] + 0.5)))
        near = any((cx + dx, cz + dz) in ok for (cx, cz) in cells
                   for dx, dz in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)))
        # or reach over one low block: a reachable cell 2 away in a straight
        # line, with nothing at head height (floor+1, +2) in between
        for (cx, cz) in cells:
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                mid = t.at(cx + dx, F + 1, cz + dz)
                if (cx + 2 * dx, cz + 2 * dz) in ok and passable(w, mid) and \
                        passable(w, (mid[0], F + 2, mid[2])):
                    near = True
        if not near:
            bad.append(itm.text)
    lines = [f'{name}: {len(ok)} walkable cells reached from {entry}; '
             f'{sum(1 for i in items if i.work)} working blocks; '
             + ('all reachable' if not bad else f'UNREACHABLE: {bad}')]
    return lines, bad


def check_worker(w, t, F, entry, wr, name):
    """Worker room: reachable through its door from the building's entry;
    exactly one bed, one chest and one light inside; every bed cell has a
    reachable cell beside it and 2 free blocks above it (headroom)."""
    ok = reach(w, t, F, entry)
    cells = wr['cells']
    count = {'bed': 0, 'chest': 0, 'light': 0}
    for ix, iz in cells:
        for y in range(F, F + K.CLEAR):
            b = w.blocks.get(t.at(ix, y, iz))
            if b is None:
                continue
            if b.name.endswith('_bed'):
                count['bed'] += 1
            elif b.name == 'chest':
                count['chest'] += 1
            elif b.name in ('lantern', 'candle'):
                count['light'] += 1
    errs = []
    if count != {'bed': 2, 'chest': 1, 'light': 1}:       # a bed is 2 cells
        errs.append(f'contents {count}')
    for c in wr['bed']:
        if c not in cells:
            errs.append(f'bed cell {c} outside the room')
        x, z = t.X(c[0]), t.Z(c[1])
        if not all(passable(w, (x, y, z)) for y in (F + 1, F + 2)):
            errs.append(f'headroom over {c}')
    beside = [n for c in wr['bed'] for n in I.nb(c) if n in ok]
    if not beside:
        errs.append('bed not reachable')
    inside = ok & cells
    if not inside:
        errs.append('room not reachable through its door')
    d = w.blocks.get(t.at(wr['door'][0], F, wr['door'][1]))
    if d is None or not d.name.endswith('_door'):
        errs.append('no door')
    xs = {c[0] for c in cells}
    zs = {c[1] for c in cells}
    line = (f'  {name}: {len(xs)} x {len(zs)} inside, door {wr["door"]}, bed {wr["bed"][0]}->'
            f'{wr["bed"][1]} (2 clear above, reached from {sorted(set(beside))[:2]}), '
            f'chest {wr["chest"]}, lantern {wr["light"]} -> ' + ('OK' if not errs else f'FAIL {errs}'))
    return [line], ([name] if errs else [])


DIRV = {'down': (0, -1, 0), '+x': (1, 0, 0), '-x': (-1, 0, 0), '+z': (0, 0, 1), '-z': (0, 0, -1)}


def check_smokers(w, t, F):
    """Hopper rules (Java and Bedrock): a hopper pulls from the container
    above it and pushes toward its spout. Into a smoker: from the top =
    input slot, from a side = fuel slot; a hopper under the smoker pulls the
    output. Checks every smoker in SMOKERS (now one)."""
    def b(p):
        return w.blocks.get(p)
    lines, bad = [], []
    for ix in SMOKERS:
        s = t.at(ix, F + 1, BANK_IZ)
        assert b(s).name == 'smoker'
        up, down = (s[0], s[1] + 1, s[2]), (s[0], s[1] - 1, s[2])
        ok = []
        h = b(up)
        ok.append(h and h.name == 'hopper' and h.get('facing') == 'down' and
                  b((up[0], up[1] + 1, up[2])).name == 'chest')
        h = b(down)
        if h and h.name == 'hopper':
            d = DIRV[h.get('facing')]
            tgt = b((down[0] + d[0], down[1] + d[1], down[2] + d[2]))
            ok.append(d[1] == 0 and tgt is not None and tgt.name == 'chest')
        else:
            ok.append(False)
        fuel = False
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (s[0] + dx, s[1], s[2] + dz)
            h = b(q)
            if h and h.name == 'hopper':
                d = DIRV[h.get('facing')]
                if (q[0] + d[0], q[1] + d[1], q[2] + d[2]) == s:
                    top = b((q[0], q[1] + 1, q[2]))
                    under = b((q[0], q[1] - 1, q[2]))
                    fuel = top is not None and top.name == 'chest' and \
                        (under is None or under.name != 'hopper')
        ok.append(fuel)
        tag = ['input (top, hopper DOWN, chest on it)', 'output (hopper under, into chest)',
               'fuel (hopper into the side, chest on it)']
        res = ', '.join(f'{n} {"OK" if o else "FAIL"}' for n, o in zip(tag, ok))
        lines.append(f'  smoker ix {ix}: {res}')
        if not all(ok):
            bad.append(ix)
    return lines, bad


def check_stalls(w, t, F):
    """Each stall: the area fenced off from the aisle (fences, gates and
    walls bound it) is exactly 3 x 3 and has exactly one fence gate."""
    lines, bad = [], []
    for side, iz0 in (('front', 0), ('back', t.ID - STALL)):
        for n in range(BAYS):
            x0 = stall_x(n)
            start = (x0 + 1, iz0 + 1)
            seen, q, gates = set(), deque([start]), set()
            while q:
                c = q.popleft()
                if c in seen:
                    continue
                if not (0 <= c[0] < t.IW and 0 <= c[1] < t.ID):
                    continue
                blk = w.blocks.get(t.at(c[0], F, c[1]))
                if blk is not None and ('fence' in blk.name or blk.name == 'spruce_planks'):
                    if 'fence_gate' in blk.name:
                        gates.add(c)
                    continue
                seen.add(c)
                for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    q.append((c[0] + dx, c[1] + dz))
            xs = {c[0] for c in seen}
            zs = {c[1] for c in seen}
            ok = len(seen) == 9 and len(xs) == 3 and len(zs) == 3 and len(gates) == 1
            lines.append(f'  stall {side} {n + 1}: {len(xs)} x {len(zs)} = {len(seen)} cells, '
                         f'{len(gates)} gate -> {"OK" if ok else "FAIL"}')
            if not ok:
                bad.append((side, n))
    return lines, bad


def block_list(w, keep):
    """Counter of block names inside the boxes in `keep` [(x0,x1,y0,y1,z0,z1)]."""
    from collections import Counter
    c = Counter()
    for (x, y, z), b in w.items():
        for (x0, x1, y0, y1, z0, z1) in keep:
            if x0 <= x <= x1 and y0 <= y <= y1 and z0 <= z <= z1:
                c[b.name] += 1
                break
    return c


def is_full(name):
    m = material(name)
    return m.opaque and m.shape == 'full'


# ================================================================ wall-attached stable (A / B)
# The user: "The short tower house connected to the outer wall. That could be a
# cool idea for how the stable works as well." Two proposals that use the
# curtain (kit v4: 3 thick, walk at g + 6 on local rows 1..2, no yard rail)
# as the stable's back wall. Both are drawn against a BACK curtain: the
# curtain's inner (walk) row is z = zc, the ward lies at z < zc, and the
# range runs along x between the two corner towers' door lanes.
#
#   A  lean-to range: 7 stalls in one row against the wall, 3-wide aisle on
#      the ward side, 2-block slab, hay loft at g + 6 = the walk level, open
#      to the walk; mono-pitch roof springing 3 above the walk's inner edge.
#   B  low lean-to (roof under the walk, the catalog's lean-to rule) with 6
#      stalls, plus a 3-storey stable tower astride the curtain like the
#      gatehouse: tack room (g), walk passage + groom's room (g + 6, the walk
#      passes through), hay loft (g + 12), deck g + 18.
# All sizes ESTIMATE (proposal) unless marked.
WS_DEPTH = 8                  # ESTIMATE: range d 3..10: stalls 3 + fence 1 + aisle 3 + ward wall 1
WS_X0, WS_X1 = 7, 40          # ESTIMATE: 3 clear of both corner towers' ground doors (u 4..6, 41..43)
A_STALLS = 7                  # ESTIMATE: 7 x 3 + 6 dividers + tack room 4 + partition = 32 inside
A_TACK = 4                    # ESTIMATE: A's tack room ix 0..3 in the stall row
A_ROOF_UP = 3                 # ESTIMATE: A's roof springs 3 above the walk at its inner edge
A_POSTS = (8, 16, 24)         # ESTIMATE: ix of the roof posts on the walk edge of A's loft
A_WAGON = ((11, 13), (23, 25))   # ESTIMATE: ix spans of A's two 3-wide wagon doors (ward wall)
A_LOFT_DOORS = (4, 26)        # ESTIMATE: closed back (closed=True): ix of the two 1-wide doors
                              # from the walk into the loft (tack-room end, groom's-room end)
A_CLOSED_LADDER = (3, 5)      # ESTIMATE: closed back: the tack-room ladder moves off the walk-side
                              # row (0, 6) to (3, 5), on the partition to stall 1
B_TOWER = (7, 13)             # ESTIMATE: stable tower x 7..13 (7 wide, interior 5)
B_TOWER_OUT = 1               # ESTIMATE: 1 outside the curtain's field face (like the gatehouse)
B_TOWER_STOREYS = 3           # ESTIMATE: tack g, walk + groom g + 6, hay loft g + 12, deck g + 18
B_STALLS = 6                  # ESTIMATE: 6 x 3 + 6 dividers + 2-wide feed bay = 26 inside
B_WAGON = (12, 14)            # ESTIMATE: ix span of B's ward-wall wagon door (2 high)
WS_GATE = 'spruce_fence_gate'
ROOF_SLAB = 'deepslate_tile_slab'


def mono_roof(w, x0, x1, z_hi, z_lo, y_hi, eave=1):
    """Mono-pitch slate roof at 1 in 2, high over row z_hi (against the
    curtain), falling toward -z down to the ward wall z_lo, plus `eave`
    rows of overhang. Returns {z: first blocked row} (the underside)."""
    under = {}
    for z in range(z_hi, z_lo - eave - 1, -1):
        k = z_hi - z
        y = y_hi - k // 2
        for x in range(x0, x1 + 1):
            if z < z_lo:
                w.put(x, y, z, K.ROOF, facing='+z')
            elif k % 2 == 0:
                w.put(x, y, z, K.SLATE)
            else:
                w.put(x, y, z, ROOF_SLAB)
        under[z] = y
    return under


def wagon_door(w, cells, g, h, facing, opened=()):
    """Wagon door: `cells` [(x, z)] cleared g..g+h-1, fence gates on the
    floor row (the gates in `opened` drawn open)."""
    for x, z in cells:
        w.clear(x, g, z, x, g + h - 1, z)
        w.put(x, g, z, WS_GATE, facing=facing, open=(x, z) in opened)
        w.put(x, g - 1, z, 'smooth_stone')


def wall_stalls(w, t, F, ix_first, n, close_last):
    """n stalls of STALL x STALL against the back (curtain) side of frame t:
    rows iz ID-3..ID-1, fence line iz ID-4 with a gate in each stall front,
    fence dividers between stalls (and after the last if close_last). Hay
    bale and water cauldron on the curtain side of every stall, a lantern
    over its middle. Returns (stall start cells, items)."""
    back = t.ID - 1
    fz = back - STALL
    rows = range(back - STALL + 1, back + 1)
    last = ix_first + n * (STALL + 1) - 1 - (0 if close_last else 1)
    for ix in range(ix_first, last + 1):
        P(w, t, ix, F, fz, 'oak_fence')
    starts, items = [], []
    for k in range(n):
        x0 = ix_first + k * (STALL + 1)
        P(w, t, x0 + 1, F, fz, 'oak_fence_gate', facing='-z', open=(k == n - 1))
        if k < n - 1 or close_last:
            for iz in rows:
                P(w, t, x0 + STALL, F, iz, 'oak_fence')
        P(w, t, x0, F, back, 'hay_block')
        P(w, t, x0 + 2, F, back, 'cauldron', level=3, fill='water')
        P(w, t, x0 + 1, F + K.CLEAR - 1, rows[1], 'lantern', hanging=True)
        if k % 2 == 0:
            P(w, t, x0 + 1, F, rows[1], 'horse', facing='-z')
        starts.append((x0 + 1, rows[1]))
        items += [it(f'stall {k + 1} hay', (x0, 1, back), work=True, only='check'),
                  it(f'stall {k + 1} trough', (x0 + 2, 1, back), work=True, only='check')]
    s0 = ix_first + (n // 2) * (STALL + 1)                   # label a middle stall
    items = [it('Stall 3 x 3 (clear), fence-gate front', (s0 + 1, 0.3, rows[0]), 'right'),
             it('Hay bale (feed) against the curtain', (s0, 1, back), 'right'),
             it('Water trough (water cauldron)', (s0 + 2, 1, back), 'right'),
             it('Fence gate into the stall', (s0 + 1, 1, fz), 'right')] + items
    return starts, items


def tack_fit(w, t, F, cells_x, iz_back, frame_wall_x, lect, light):
    """Tack room fit-out: 2 chests + golden-carrot barrel along the curtain
    side (iz_back), item frames above them (saddle, lead, golden carrot),
    horse armour framed on the -x wall, one lectern, one hanging lantern."""
    cx = cells_x
    for ix in cx[:2]:
        P(w, t, ix, F, iz_back, 'chest', facing='-z')
    P(w, t, cx[2], F, iz_back, 'barrel')
    for ix, item in zip(cx, ('saddle', 'lead', 'golden_carrot')):
        frame_on(w, t, ix, F + 1, iz_back, '+z', item)
    fx, (fa, fb) = frame_wall_x
    frame_on(w, t, fx, F + 1, fa, '-x', 'horse_armor')
    frame_on(w, t, fx, F + 1, fb, '-x', 'gold_horse_armor')
    frame_on(w, t, fx, F + 2, fa, '-x', 'diamond_horse_armor')
    P(w, t, lect[0], F, lect[1], 'lectern', facing='-x')
    lantern(w, t, light[0], F, light[1])
    return [it('Tack room: chests (saddles, leads)', (cx[0] + 0.5, 1, iz_back), 'left', True),
            it('Golden-carrot barrel', (cx[2], 1, iz_back), 'left', True),
            it('Horse armour in item frames', (fx, 1.5, fa + 0.5), 'left'),
            it('Lectern (stud book)', (lect[0], 1, lect[1]), 'left', True)]


A_WINDOWS = (2, 9, 17, 20, 29)   # ESTIMATE: ix of A's ward-wall windows
A_LIGHTS = (4, 12, 20, 28)       # ESTIMATE: ix of A's aisle lanterns


def stable_wall_a(w, zc, g, roof=True, closed=False, x1=WS_X1, stalls=A_STALLS,
                  posts=A_POSTS, wagon=A_WAGON, loft_doors=A_LOFT_DOORS, windows=A_WINDOWS,
                  lights=A_LIGHTS):
    """Option A, lean-to range against the curtain (inner walk row z = zc).
    closed=True (The user: "I don't like the back of the stable being open"):
    the loft gets a stone-brick wall on its walk side (the row iz ID-1, up to
    the roof's high edge, roof posts kept in it) with two 1-wide doors
    (A_LOFT_DOORS) from the walk, and the tack-room ladder moves off that row
    (A_CLOSED_LADDER). x1 / stalls / posts / wagon / loft_doors / windows /
    lights refit the range to another length (defaults: 34 long, 7 stalls;
    the 'wall outside the plots' vision refits it to 30 long, 6 stalls, for a
    16 x 32 two-plot module). Returns (t, items, info)."""
    x0 = WS_X0
    t = Frame(x0, zc - WS_DEPTH, x1 - x0 + 1, WS_DEPTH + 1, g, K.STOREY)
    F, loft = g, K.floor_level(g, 1)
    assert loft == g + K.WALL_WALK                 # loft floor = walk level
    z0 = t.z0
    w.fill(x0, g, z0, x1, loft - 1, z0, K.BODY)                # ward wall
    for x in (x0, x1):
        w.fill(x, g, z0, x, loft - 1, zc - 1, K.BODY)          # end walls
        w.put(x, g, z0, K.BASE)
    w.fill(x0, g, z0, x1, g, z0, K.BASE)                       # base course
    for x in (x0, x1):
        w.fill(x, g, z0, x, g, zc - 1, K.BASE)
    w.fill(t.X(0), g - 1, t.Z(0), t.X(t.IW - 1), g - 1, t.Z(t.ID - 1), 'smooth_stone')
    for y in K.slab_rows(g, 1):
        w.fill(t.X(0), y, t.Z(0), t.X(t.IW - 1), y, t.Z(t.ID - 1),
               'spruce_planks' if y == loft - 1 else 'stone_bricks')
    y_hi = loft + A_ROOF_UP
    if roof:
        under = mono_roof(w, x0, x1, zc - 1, z0, y_hi)
    else:
        under = {z: y_hi - (zc - 1 - z) // 2 for z in range(z0 - 1, zc)}
    for x in (x0, x1):                                         # gable ends up to the roof
        for z in range(z0, zc):
            w.fill(x, loft, z, x, under[z] - 1, z, K.BODY)
    for ix in posts:                                           # roof posts on the walk edge
        w.fill(t.X(ix), loft, t.Z(t.ID - 1), t.X(ix), under[zc - 1] - 1, t.Z(t.ID - 1),
               'stripped_spruce_log')
    # ---- ground storey
    for ix in windows:                                         # ward-wall windows
        for y in (F + 1, F + 2):
            w.put(t.X(ix), y, z0, K.GLASS, axis='x')
    doors = []
    for a, b in wagon:
        cells = [(t.X(ix), z0) for ix in range(a, b + 1)]
        wagon_door(w, cells, F, 3, '-z', opened=cells[:1] if a == wagon[1][0] else ())
        for ix in range(a - 1, b + 2):
            w.put(t.X(ix), F + 3, z0, K.FEATURE)                # lintel
        doors.append(cells)
    starts, items = wall_stalls(w, t, F, A_TACK + 1, stalls, close_last=False)
    fz = t.ID - 1 - STALL                                      # 3
    for ix in range(A_TACK):                                   # tack room front wall + door
        for y in range(F, F + K.CLEAR):
            P(w, t, ix, y, fz, 'spruce_planks')
    for iz in range(fz, t.ID):                                 # partition to stall 1
        for y in range(F, F + K.CLEAR):
            P(w, t, A_TACK, y, iz, 'spruce_planks')
    w.remove(*t.at(1, F, fz)); w.remove(*t.at(1, F + 1, fz))
    w.door(t.X(1), F, t.Z(fz), 'dark_oak_door', facing='-z')
    items += tack_fit(w, t, F, (1, 2, 3), t.ID - 1, (0, (4, 5)), lect=(3, 4), light=(2, 5))
    if closed:                                                 # on the partition to stall 1
        ladder = A_CLOSED_LADDER
        for y in range(F, loft):
            P(w, t, ladder[0], y, ladder[1], 'ladder', wall='+x')
    else:
        ladder = (0, t.ID - 1)                                 # tack-room corner, up to the loft
        for y in range(F, loft):
            P(w, t, ladder[0], y, ladder[1], 'ladder', wall='+z')
    for ix in lights:
        lantern(w, t, ix, F, 1)                                # aisle lights
    items += [it('Tack room (closed, door to the aisle)', (1.5, 0.2, 4.5), 'left', only='plan'),
              it('Ladder: tack room to the loft', (0, 1.5, 6), 'left'),
              it('Aisle 3 wide along the wall', (16, 0, 1), 'right'),
              it('Wagon door: 3 fence gates, 3 high', (wagon[1][0] + 1, 1.2, -1), 'right'),
              it('Curtain = back wall of every stall', (22, 2.5, 7), 'right'),
              it('Horse (placeholder)', (A_TACK + 1 + 2 * (STALL + 1) + 1, 1.5, 5), 'right', only='cut')]
    # ---- loft at the walk level
    hay = []
    for ix in range(1, t.IW - 5):
        if ix not in posts:
            P(w, t, ix, loft, 1, 'hay_block')                  # under the low eaves
            if ix % 2:
                P(w, t, ix, loft, 2, 'hay_block')
                hay.append(ix)
    wix = t.IW - 4                                             # groom's room ix 28..31
    wi, wr = worker_room(w, t, loft, [(ix, iz) for ix in range(wix, t.IW) for iz in (3, 4, 5)],
                         [(wix - 1, iz) for iz in range(2, 7)] +
                         [(ix, iz) for ix in range(wix, t.IW) for iz in (2, 6)],
                         door=(wix - 1, 4), door_facing='-x', bed=(wix + 1, 5), bed_facing='+x',
                         chest=(t.IW - 1, 3), chest_facing='-x', light=(wix, 3),
                         hanging=False, mat='oak_planks', side='right')
    made = []
    if closed:                                                 # walk-side wall, 2 doors
        iz = t.ID - 1
        for ix in range(t.IW):
            if ix in posts:
                continue                                       # the posts stay in the wall
            for y in range(loft, under[zc - 1]):
                P(w, t, ix, y, iz, K.BODY)
        for ix in loft_doors:
            w.remove(*t.at(ix, loft, iz)); w.remove(*t.at(ix, loft + 1, iz))
            w.door(t.X(ix), loft, t.Z(iz), 'dark_oak_door', facing='+z')
            made.append(ix)
    loft_items = wi + [
        it('Hay loft floor = wall-walk level (g+6)', (12, 0, 4), 'left'),
        (it('Loft closed on the walk side: stone-brick wall, 2 doors', (loft_doors[0], 1.5, 6),
            'left') if closed else
         it('Loft open to the walk: step straight off it', (4, 0.5, 6), 'left')),
        it('Hay bales under the low eaves', (hay[3], 1, 2), 'left', True),
        it('Ladder up from the tack room', (0, 0.5, 6), 'left'),
        it('Roof post on the walk edge', (posts[1], 1.5, 6), 'right'),
        it('Roof: 1 in 2 from 3 above the walk', (18, 3.2, 6), 'right', only='cut')]
    return t, items, dict(loft=loft, starts=starts, worker=wr, loft_items=loft_items,
                          doors=doors, roof_top=y_hi, under=under, ladder=ladder,
                          closed=closed, loft_doors=made)


def stable_wall_b(w, zc, g, p, roof=True):
    """Option B: low lean-to range under the walk + stable tower astride the
    curtain (inner walk row z = zc). Returns (range frame, tower frame,
    items by level, info)."""
    tx0, tx1 = B_TOWER
    z0 = zc - WS_DEPTH
    zf = zc + K.WALL_THICK - 1                               # curtain field face row
    T = Frame(tx0, z0, tx1 - tx0 + 1, zf + B_TOWER_OUT - z0 + 1, g, B_TOWER_STOREYS * K.STOREY)
    top = T.top                                              # deck slab top row (g + 17)
    w.hollow(T.x0, g, T.z0, T.x1, top, T.z1, K.BODY)
    w.clear(T.X(0), g, T.Z(0), T.X(T.IW - 1), top, T.Z(T.ID - 1))
    w.fill(T.X(0), g - 1, T.Z(0), T.X(T.IW - 1), g - 1, T.Z(T.ID - 1), 'smooth_stone')
    for k in range(1, B_TOWER_STOREYS + 1):
        for y in K.slab_rows(g, k):
            w.fill(T.X(0), y, T.Z(0), T.X(T.IW - 1), y, T.Z(T.ID - 1),
                   'spruce_planks' if (y == K.floor_level(g, k) - 1 and k < B_TOWER_STOREYS)
                   else K.FLOOR_MAT)
    K.band(w, T.x0, T.x1, T.z0, T.z1, g, p['a']['full'])     # accent base course
    K.band(w, T.x0, T.x1, T.z0, T.z1, top, p['b']['full'])   # string course at the deck
    S.crenellate(w, T.x0, T.x1, T.z0, T.z1, top + 1, mat=K.BODY)
    for x, z in K.perimeter(T.x0, T.x1, T.z0, T.z1):
        if w.get(x, top + 1, z) is not None:
            w.put(x, top + 2, z, p['a']['slab'])
    K.banner(w, (T.x0 + T.x1) // 2, top - 2, T.z0 - 1, '+z')
    lad = (0, T.ID - 1)                                      # field-side corner, all the way up
    for y in range(g, top + 1):
        P(w, T, lad[0], y, lad[1], 'ladder', wall='+z')
    walk = g + K.WALL_WALK
    for x in (T.x0, T.x1):                                   # the walk passes through
        w.clear(x, walk, zc, x, walk + K.WALK_DOOR_H - 1, zc + 1)
    # ward door + aisle door (ground), windows
    w.door(T.X(2), g, T.z0, K.DOOR, facing='-z')
    w.put(T.X(2), g + 2, T.z0, K.FEATURE)
    aisle_door = (T.x1, T.Z(1))
    w.door(aisle_door[0], g, aisle_door[1], K.DOOR, facing='+x')
    w.put(T.x1, g + 2, aisle_door[1], K.FEATURE)
    for k in (1, 2):
        F = K.floor_level(g, k)
        for ix in (1, 3):
            K.window(w, T.X(ix), F + 1, T.z0)
        for x in (T.x0, T.x1):
            K.window(w, x, F + 1, T.Z(3), axis='z')
    for y in (g + 1, g + 2):
        w.put(T.x0, y, T.Z(3), K.BARS)                        # ground slit
    # ---- tack room (ground)
    titems = tack_fit(w, T, g, (1, 2, 3), T.ID - 1, (0, (4, 5)), lect=(4, 6), light=(2, 5))
    titems += [it('Tack room in the tower (ground)', (2, 0.2, 2), 'right'),
               it('Door from the stable aisle', (T.IW, 1, 1), 'right'),
               it('Ward door', (2, 1, -1), 'right'),
               it('Ladder to the walk, groom, loft, deck', (lad[0], 1.5, lad[1]), 'left')]
    # ---- walk passage + groom's room (+6)
    F1 = K.floor_level(g, 1)
    part = K.WALL_THICK                                      # partition 3 rows in from the field side
    piz = T.ID - 1 - part                                    # iz 6
    wi, wr = worker_room(w, T, F1, [(ix, iz) for ix in range(T.IW) for iz in range(piz)],
                         [(ix, piz) for ix in range(T.IW)], door=(2, piz), door_facing='+z',
                         bed=(0, 2), bed_facing='-z', chest=(0, 4), chest_facing='+x',
                         light=(T.IW - 1, 0), hanging=False, mat='oak_planks', side='right')
    witems = wi + [it('Walk passage: the walk runs through the tower', (2, 0.3, T.ID - 2), 'left'),
                   it('Walk door (both side walls), 2 x 3', (0, 1.5, zc - T.Z(0)), 'left'),
                   it("Door to the groom's room", (2, 1, piz), 'left'),
                   it('Ladder (through every floor)', (lad[0], 1.5, lad[1]), 'left')]
    # ---- hay loft (+12)
    F2 = K.floor_level(g, 2)
    for ix in range(1, T.IW):
        for iz in range(0, 4):
            P(w, T, ix, F2, iz, 'hay_block')
            if iz < 2 and ix > 1:
                P(w, T, ix, F2 + 1, iz, 'hay_block')
    lantern(w, T, 2, F2, 6)
    hitems = [it('Hay loft (+12): hay bales', (3, 1, 3), 'right', True),
              it('Ladder up from the tack room', (lad[0], 1.5, lad[1]), 'left')]
    # ---- range (lean-to under the walk)
    x0, x1 = T.x1, WS_X1
    R = Frame(x0, z0, x1 - x0 + 1, WS_DEPTH + 1, g, K.STOREY)
    y_hi = walk - 1                                          # roof top flush with the walk surface
    if roof:
        under = mono_roof(w, x0 + 1, x1, zc - 1, z0, y_hi)
    else:
        under = {z: y_hi - (zc - 1 - z) // 2 for z in range(z0 - 1, zc)}
    w.fill(x0 + 1, g, z0, x1, under[z0] - 1, z0, K.BODY)       # ward wall (2 high)
    for z in range(z0, zc):
        w.fill(x1, g, z, x1, under[z] - 1, z, K.BODY)         # end wall up to the roof
    w.fill(x0 + 1, g, z0, x1, g, z0, K.BASE)
    w.fill(x1, g, z0, x1, g, zc - 1, K.BASE)
    w.fill(R.X(0), g - 1, R.Z(0), R.X(R.IW - 1), g - 1, R.Z(R.ID - 1), 'smooth_stone')
    for ix in (3, 7, 19, 23):
        w.put(R.X(ix), g + 1, z0, K.GLASS, axis='x')
    starts, items = wall_stalls(w, R, g, 0, B_STALLS, close_last=True)
    fb = B_STALLS * (STALL + 1)                              # feed bay ix 24..25
    for c in ((fb, 6), (fb + 1, 6), (fb + 1, 5)):
        P(w, R, c[0], g, c[1], 'hay_block')
    P(w, R, fb + 1, g + 1, 6, 'hay_block')
    for ix in (4, 12, 20):
        P(w, R, ix, g + 2, 1, 'lantern', hanging=True)      # under the low roof
    front = [(R.X(ix), z0) for ix in range(B_WAGON[0], B_WAGON[1] + 1)]
    wagon_door(w, front, g, 2, '-z', opened=front[:1])
    endd = [(x1, R.Z(iz)) for iz in range(3)]
    wagon_door(w, endd, g, 2, '+x')
    items += [it('Aisle 3 wide (2 clear at the ward wall)', (9, 0, 1), 'right'),
              it('Wagon door: 3 gates, 2 high', (B_WAGON[0] + 1, 1, -1), 'right'),
              it('End wagon door to the lane', (R.IW, 1, 1), 'right'),
              it('Feed bay: hay stacks', (fb + 0.5, 1, 6), 'right'),
              it('Horse (placeholder)', (2 * (STALL + 1) + 1, 1.5, 5), 'right', only='cut')]
    return R, T, dict(ground=items, tack=titems, walk=witems, hay=hitems), dict(
        starts=starts, worker=wr, F1=F1, F2=F2, ladder=lad, aisle_door=aisle_door,
        under=under, roof_top=y_hi, front=front, end=endd)


def check_stall_cells(w, t, F, starts, name):
    """Each stall (flood fill from its start cell, bounded by fences, gates
    and planks or the frame walls) must be exactly 3 x 3 with one gate."""
    lines, bad = [], []
    for k, start in enumerate(starts):
        seen, q, gates = set(), deque([start]), set()
        while q:
            c = q.popleft()
            if c in seen or not (0 <= c[0] < t.IW and 0 <= c[1] < t.ID):
                continue
            blk = w.blocks.get(t.at(c[0], F, c[1]))
            if blk is not None and ('fence' in blk.name or blk.name == 'spruce_planks'):
                if 'fence_gate' in blk.name:
                    gates.add(c)
                continue
            seen.add(c)
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q.append((c[0] + dx, c[1] + dz))
        xs = {c[0] for c in seen}
        zs = {c[1] for c in seen}
        inside = [w.blocks.get(t.at(c[0], F, c[1])) for c in seen]
        hay = any(b is not None and b.name == 'hay_block' for b in inside)
        water = any(b is not None and b.name == 'cauldron' for b in inside)
        ok = len(seen) == 9 and len(xs) == 3 and len(zs) == 3 and len(gates) == 1 and hay and water
        lines.append(f'  {name} stall {k + 1}: {len(xs)} x {len(zs)} = {len(seen)} cells, '
                     f'{len(gates)} gate, hay {"yes" if hay else "NO"}, trough '
                     f'{"yes" if water else "NO"} -> {"OK" if ok else "FAIL"}')
        if not ok:
            bad.append(f'{name} stall {k + 1}')
    return lines, bad


def check_walk(w, x0, x1, zc, walk, name):
    """Wall-walk continuity: every walk cell (x0..x1, rows zc and zc + 1)
    stands on a solid block with 2 free rows above it, and a flood fill on
    the walk level reaches the far end from the near end."""
    def ok(x, z):
        below = w.blocks.get((x, walk - 1, z))
        return below is not None and passable(w, (x, walk, z)) and passable(w, (x, walk + 1, z))
    cells = {(x, z) for x in range(x0, x1 + 1) for z in (zc, zc + 1)}
    blocked = sorted(c for c in cells if not ok(*c))
    seen, q = set(), deque([(x0, zc)])
    while q:
        c = q.popleft()
        if c in seen or c not in cells or not ok(*c):
            continue
        seen.add(c)
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q.append((c[0] + dx, c[1] + dz))
    through = (x1, zc) in seen
    res = 'OK' if through and not blocked else f'FAIL blocked {blocked[:6]}'
    return [f'  {name}: walk x {x0}..{x1}, rows z {zc}..{zc + 1} at y {walk}: '
            f'{len(cells) - len(blocked)}/{len(cells)} cells clear, end to end '
            f'{"yes" if through else "NO"} -> {res}'], ([] if res == 'OK' else [name])
