# Function rooms

Nine working rooms (Minecraft Bedrock) for the modular castle, plus a small
worker room with a bed in each new building (workshop, kitchen, stable). The
gatehouse ground floor (gatekeeper's room, guardroom, ladder up to the
armory) comes from the interiors thread (`interiors_modules.gatehouse`,
INTERIORS.md). Builders:
`rooms.py`. Renders and checks:

    python -m blockrender scenes/modular-castle/rooms_function.py

This writes `out/rooms_<room>_plan.png` (top-down, cut at floor +2) and
`out/rooms_<room>_cut.png` (3D cutaway) for every room, including the
`kitchen_loft` and `stable_loft` sheets, plus
`out/rooms_kitchen_smoker_section.png` and `out/rooms_overview.png`. It
also prints the checks (see "Checks" below) and stops if any fails.

The stable is **option A, CHOSEN by Derek**: the lean-to range with 7 stalls
against the curtain (`rooms.stable_wall_a`, see "Wall-attached stable"
below). `rooms_function.py` reuses that builder and the option-A checks and
views from `rooms_stable_wall.py` for its `rooms_stable_*` sheets and the
overview. The old freestanding two-cell stable (`rooms.stable`) is
superseded: its builder stays in `rooms.py` for reference, but nothing
renders it any more.

Sources: **USER**: 2-block floors, 16 x 16 cells. **AGREED**: 6-block
storeys (4 clear), windows at floor +1..+2. Everything else is an
**ESTIMATE** (a proposal).

## Coordinates used below

Rooms are given in each module's **interior** coordinates. `ix` runs left
to right from the inside face of the left wall, and `iz` runs front to back
from the inside face of the front wall. Heights are given as "floor +n",
where floor is the room's walking level; a block "at floor" stands on the
floor. The tower houses are the kit shells of INTERIORS.md: the tall tower
is 6 x 8 inside (`ix` 0..5, `iz` 0..7), the short tower 6 x 6 (`ix` 0..5,
`iz` 0..5). Shell, floors, newel stair, chimney breast, guard rails and
turret closets come unchanged from `interiors.py`; only the room fit-outs
are ours.

## Placement

| Room | Module | Storey (walk) | Interior |
|---|---|---|---|
| Derek's bedroom | Tall tower house (lord's chamber, refined) | +12 | 6 x 8 |
| Personal storage / wardrobe | Tall tower house (replaces the study / armoury) + 3 turret closets | +18 | 6 x 8 |
| Potion room (brewing) | Short tower house ("apothecary tower"; replaces the hall) | +6 | 6 x 6 |
| Potion store + nether wart | Short tower house (replaces the chamber) + 2 turret closets | +12 | 6 x 6 |
| Armory | Gatehouse upper floor | +6 | 11 x 5 |
| Loom and fabric room | NEW module "Workshop range", ground floor | 0 | 11 x 6 |
| Cartography room | Workshop range, upper floor | +6 | 11 x 6 |
| Kitchen + smokehouse | NEW module "Kitchen", 1 storey + loft | 0 (loft +6) | 10 x 6 |
| Stable | **Lean-to against the curtain** (option A, chosen), 1 storey + hay loft at the walk level; not a module cell | 0 (loft +6 = wall walk) | 32 x 7 |

The other storeys keep the interiors thread's rooms: store (0), hall (+6,
tall tower only) and garret.

### New modules (plain kit shells for the catalogue thread to style)

These modules are built from the kit's standard parts: a stone-brick mix
body (70 / 18 / 12), a cobblestone base course, chiseled stone-brick lintels
over the doors, dark oak doors, glass panes and a steep deepslate-tile gable
roof. Their floors are 2 blocks thick (stone bricks with a spruce finish).

| Module | Footprint (x by z), place in its cell | Walls | Floors | Openings |
|---|---|---|---|---|
| Workshop range | 13 x 8 at cell x 1..13, z 1..8 (like the great hall) | 12 rows | slabs g+4..5 and g+10..11 (roof-space floor) | front door ix 5; ground windows front ix 2, 8; upper windows front ix 1, 3, 7, 9 and both gables iz 1, 4 |
| Kitchen | 12 x 8 at cell x 2..13, z 2..9 | 6 rows | loft slab g+4..5 | front and back doors ix 7; windows front ix 1, 3, 5, left gable iz 2..3, back ix 0; big chimney on the +x gable |
| Stable (lean-to, option A) | 34 x 9 against a curtain's ward side: x 7..40 between two corner towers, ward wall 8 in from the walk row; the curtain is the back wall | 6 rows (ward wall), gables up to the roof | slab g+4..5 (loft = walk level) | 2 wagon doors in the ward wall (3 spruce fence gates, 3 high); ward-wall windows ix 2, 9, 17, 20, 29; mono-pitch roof from 3 above the walk (see the deviation below) |

Cells for the workshop and kitchen are not assigned yet. That is for the
catalogue thread. The stable takes no cell: it stands against the curtain
between two corner towers, keeping their door lanes clear.

## Room programmes

### Tower layouts (from interiors.py)
- **Tall**: newel stair in the back-right corner (`ix` 3..5, `iz` 5..7, newel (4, 6)); chimney breast (5, 3..4) on the +x wall, hearth cells (4, 3..4); guard rails (2, 6..7); windows at `iz` 2 and 5 on the side walls and `ix` 1 and 4 front and back (floor +1..+2). Turret closets (fl, fr, bl) on the +18 storey, reached by steps at (0, 0), (5, 0), (0, 7).
- **Short**: newel stair in the front-left corner (`ix` 0..2, `iz` 0..2, newel (1, 1)), clear of the breast; chimney breast (5, 2..3), hearth cells (4, 2..3); windows at 1 and 4 on every wall. +6: landing (2, 2), exits (3, 2) and (2, 3); rails (0..1, 3) and (3, 0). +12: landing (0, 2), exit (0, 3); rails (3, 0..2) and (2, 3). Turret closets (fr, bl only) on the +12 storey, steps at (5, 0) and (0, 5).

### Derek's bedroom (tall tower, +12)
Fire on the chimney breast (5, 3..4), hearth stones (4, 3..4) in the floor.
The stair lands on (4..5, 5).
- Red bed: foot (1, 3), head (0, 3) against the left wall. Sleeping in it sets the respawn point.
- Night stands: barrels at (0, 2) and (0, 4), each with a lit candle on top.
- Red banner over the head of the bed, left wall at (0, floor+3) (no window behind it).
- Wardrobe: spruce planks 2 high at (0, 6..7), with open spruce trapdoors as doors in (1, 6..7).
- Clothes chest at (0, 5), under the window; a blanket barrel at (5, 0).
- Rug: red carpet on (2..3, 2..4).
- Writing desk: dark oak top slabs at (2..3, 0) with a candle; chair (dark oak stairs) at (3, 1).
- Lectern (journal) at (4, 0). Lantern hung over (2, 3).

### Personal storage / wardrobe (tall tower, +18)
The breast carries only the flue on this storey. The stair lands on the
3-cell landing (4..5, 5) + (5, 6). Bulk storage stays in the separate
storage vault. Nothing stacked covers a window.
- Double chest 2 high on the left wall at (0, 3..4), item-frame labels on the wall at floor+2.
- Double chest 2 high at (1, 6..7), beside the back-left closet step.
- Barrel row on the front wall at (2..3, 0), 2 high, with frames above at floor+2.
- Barrels under the left windows at (0, 2) and (0, 5); crafting table at (1, 0).
- Shulker-box shelf at (5, 1..2) under the right window, nothing above (a shulker lid needs air to open).
- Ender chest at (2, 4).
- Turret closets: steps at (0, 0), (5, 0) and (0, 7) lead up into each turret; (0, 1), (4, 0) and (0, 6) stay free to reach them. Each closet has a chest and a lit candle.

### Potion room (short tower, +6)
Fire on the breast (5, 2..3). The stair lands at (2, 2) and comes out at
(3, 2) and (2, 3). The cutaway is cut at floor +2 so the stair column does
not hide the room.
- Brewing counter: polished deepslate at (3..5, 0) along the front wall, with **one brewing stand** on top at (4, 0), floor+1. The counter end at (3, 0) takes the place of the guard rail beside the stair.
- Water cauldron at (5, 1), at the counter end, for filling bottles.
- Ingredient barrels along the back wall at (1..5, 5): blaze powder, nether wart, glowstone, redstone, gunpowder. Each has an item-frame label on its front (in row `iz` 4), so open it from the top.
- Glass-bottle barrel at (0, 5), label on the back wall above it (no window there).
- Lectern with the recipe book at (2, 3), at the stair head. Lantern over (3, 3).

### Potion store + nether wart (short tower, +12, top storey)
Fire on the breast. The stair lands at (0, 2) and comes out at (0, 3).
- Nether-wart bed of 4 x 2 at (1..4, 4..5). The soul sand replaces the floor's upper layer (floor -1), so the floor is still 2 solid blocks thick and the bed is walkable. Wart needs no light.
- More wart on soul sand in the two turret closets (fr, bl; 2 cells each): 12 wart in all.
- Potion double chest at (5, 4..5), frame on the back wall above.
- Cauldron of stored potion at (5, 1). Bedrock only: a cauldron holds potions and tips arrows.
- Wart harvest barrel at (4, 0), label frame on its room side.
- Optional "potion tap" (not built): a dispenser fed with splash potions, fired by a button.

### Armory (gatehouse upper floor, +6)
How you get in (kit v3 + interiors thread):
- **Wall-walk doors** (kit v3): 2 wide x 3 high in both side walls at `iz` 1..2 (cell z 1..2), at floor level (g+6). The curtain wall walk arrives through them from both sides.
- **Ladder hatch from the guardroom**: the interiors thread's ladder at cell (11, 4), against the back wall, runs from the guardroom on the ground floor up through a 1 x 1 hatch in the 2-block floor and arrives at armory cell (9, 4). The armory keeps that cell and the 4 rows above it clear.
- The roof deck is still reached only as in the kit.

The room:
- **2 armour stands**, a symmetric pair at (4, 4) and (6, 4) flanking the centre of the back wall (ix 5), facing the room.
- A red banner above each stand (floor +3), as the heraldry display.
- Weapon rack: item frames on the left wall at iz 3..4, floor +1..+3: 2 swords, bow, crossbow, 2 tridents (kept off the wall-walk door at iz 1..2).
- Spare-gear double chest in the front-left corner (0..1, 0), with chestplate and shield label frames above.
- Front-wall work row: smithing table (2, 0), anvil (3, 0), grindstone (4, 0), fletching table (6, 0), arrow barrel (7, 0), arrow double chest (8..9, 0).
- Spare-armour double chest at (10, 3..4), beside the hatch. Two lanterns.

### Loom and fabric room (workshop range, ground)
The front door is at ix 5. A straight stair runs up the back wall: treads
(1..5, 5) climbing +x, the opening in the slab above at ix 3..5, the landing
upstairs at (6, 5).
- The front-left corner (0..2, 0..2) is the worker room (see "Worker rooms").
- **One loom** at (4, 0) on the front wall, used from iz 1.
- Water cauldron at (6, 0), beside the front door. In Bedrock you can dye leather armour in it.
- Banner display: a red and a blue banner on the left wall at iz 4..5, floor +3 (beside the stair foot).
- Wool barrels at (10, 0..3), one per colour (white, red, blue, yellow), labelled with frames on their fronts.
- Dye barrels at (6..9, 5) on the back wall (red, blue, yellow, green dye), with frames.
- Chest of banner patterns and spare banners at (10, 5).
- Bed-making corner: crafting table (9, 0), planks chest (8, 0) and a finished blue bed with its head at (7, 0).
- Carpet sampler (red, white, blue, yellow) on (4..7, 2..3).
- In the yard behind: an oak-fence sheep pen at cell x 2..8, z 10..14, with a fence gate and 3 sheep. Shear them there.

### Cartography room (workshop range, +6)
- **Map wall**: 11 x 3 = **33 maps** in item frames on the back wall, floor +1..+3, across ix 0..10. It is drawn as filled maps, which fill their frames as in the game.
- **2 cartography tables** at (1, 0) and (9, 0), under the front windows.
- Central planning table: dark oak top slabs on (3..7, 2..3), with white and green carpet "charts" and two candles.
- Lectern (atlas) at (0, 2). Double chest at (10, 1..2) for paper, compasses and maps, with label frames. Barrel of blank maps at (10, 4).
- Spruce-fence rail round the stair opening, at (3..5, 4) and (2, 5). Three lanterns.

### Kitchen + smokehouse (kitchen module)
**One automatic smoker** at (3, 3). The column, from the bottom up:

| Height | Front (iz 2) | Smoker row (iz 3) | Back (iz 4) |
|---|---|---|---|
| floor +3 | | **input chest** (raw food) | |
| floor +2 | | hopper pointing **DOWN** into the smoker top = input slot | **fuel chest** |
| floor +1 | | **smoker**, front facing the room | hopper pointing -z into the smoker's back = a **side** = fuel slot |
| floor | **output chest** (cooked food) | hopper under the smoker pointing -z into the output chest | stone-brick plinth (not a hopper) |

- These are the same hopper rules in Bedrock and Java. A hopper pulls from the container above it and pushes the way its spout points. Into a smoker, the top is the input, any side is the fuel, and a hopper underneath pulls the output.
- Raising the smoker to floor+1 makes room for the output hopper and chest.
- Each chest stands alone (no neighbouring chest), so none pairs into a double chest.
- Prep counter: spruce top slabs at (2, 3) and (4, 3), either side of the smoker.
- In Bedrock a chest opens even with a block on top, so the input chests just under the ceiling still work.
- A front aisle (iz 0..1) reaches the output chest, the smoker front and the input chest. A service aisle along the back wall (iz 5) reaches the fuel chest.
- The plinth under the fuel hopper is deliberate. A hopper there would pull the fuel back out.
- Left counter: water cauldron as a sink (0, 0), then spruce top slabs at (0, 1..4).
- Hearth: **one campfire** at (9, 2) in a 1-wide fireplace in the chimney breast (9, 2..3). The breast and the +x gable rise past the ridge as a big chimney.
- Long serving table: spruce top slabs at (6, 1..4) with a bench at (7, 1..4), a **cake** at (6, 2) and a candle.
- Composter at (9, 0); food barrels at (9, 4..5); a hay bale at (8, 5).
- Ladder at (0, 5) up the left wall through the loft slab. The loft holds the worker room (0..2, 0..3), hay bales at (4..7, 0) and (5, 1), and barrels at (5..9, 5) and (9, 4).
- Kitchen garden in the yard behind (cell x 1..14, z 11..15), fenced with oak, with a fence gate on the path from the back door. Inside: farmland rows of wheat, carrots, potatoes and beetroot, with a water channel along the middle row. Water hydrates farmland up to 4 blocks away, so it reaches every crop.

### Stable (option A, chosen: lean-to against the curtain)
The full programme is under "Wall-attached stable" > "A" below: 7 stalls
(3 x 3 clear) in one row against the curtain, a 3-wide aisle on the ward
side, the tack room at the west end with a ladder to the loft, the hay loft
at g+6 flush with the wall walk, the groom's room in the loft's east end, and
two wagon doors in the ward wall (one to a fenced paddock).

Superseded: the freestanding two-cell stable (21 x 13, 8 stalls, paddock on
the second cell). Its builder `rooms.stable` is kept for reference and is no
longer rendered.

## Worker rooms

Derek: "Every larger building having a small room for the worker isn't a
bad idea. Then I can grab a bed anywhere when I need to." Each of the three
new buildings gets one small room with **one bed** (sleeping sets the
respawn point), **one chest**, **one lantern** and a **dark oak door**. The
tower houses already have beds and are unchanged. The gatehouse worker
room (gatekeeper's room, left of the gate passage) and its guardroom come
from the interiors thread; this thread's earlier guard bunk room there was
removed (see "Gatehouse ground floor and armory access" below). Every bed is red, with its
head toward the front (-z). All positions are ESTIMATE.

| Building | Room | Floor | Inside | Partition | Door | Bed (foot -> head) | Chest | Lantern |
|---|---|---|---|---|---|---|---|---|
| Workshop range | Front-left corner of the loom room | 0 | 3 x 3 (0..2, 0..2) | spruce planks at ix 3 (iz 0..3) and iz 3 (ix 0..2), floor to slab | (1, 3), from the walkway along iz 4 | (0, 1) -> (0, 0) | (2, 0), under the front window | hung over (1, 1) |
| Kitchen | Loft, at the ladder end | +6 | 3 x 4 (0..2, 0..3) | stone bricks at ix 3 (iz 0..4) and iz 4 (ix 0..2), up to the roof | (1, 4), one step from the ladder top (0, 5) | (0, 2) -> (0, 1) | (0, 3) | standing at (0, 0) |
| Stable (option A) | Groom's room, hay loft east end | +6 (walk level) | 4 x 3 (28..31, 3..5) | oak planks at ix 27 (iz 2..6) and iz 2, 6 (ix 28..31), up to the roof | (27, 4), from the walk or the ladder top (0, 6) across the loft | (29, 5) -> (30, 5), head to +x | (31, 3) | standing at (28, 3) |

- **Lofts**: the roof comes down to floor +2 over the front and back rows (iz 0 and the back row), so the beds lie in iz 1..2, which have 4 or more clear rows. The lantern stands on the floor in the low front corner. The loft plans are cut at floor +1 and the loft cutaways at floor +2, so the eaves do not hide the room.
- **Workshop**: the worker room is on the ground floor, so the cartography room keeps its map wall and its pair of cartography tables. To make room, the loom moved (3, 0) -> (4, 0), the water cauldron (0, 0) -> (6, 0), the carpet sampler one column right to (4..7, 2..3), a lantern (3, 2) -> (5, 2), and the banner display from the left wall at iz 1..4 (4 banners) to iz 4..5 (2 banners). The loom room still has its "finished bed" display in the bed-making corner. That bed is in another room.
- **Kitchen loft**: the hay bales moved from (2..7, 0) and (3, 1) to (4..7, 0) and (5, 1). The barrels moved from (2..7, 5) to (5..9, 5) and (9, 4), so the path from the ladder top along iz 5 to the rest of the loft stays clear.
- **Stable loft** (option A): hay bales stand under the low ward-side eaves (iz 1..2); the groom's room is at the high side under the roof, so its bed has 3 clear rows. Option A's frame: `ix` 0..31 from the west end wall, `iz` 0..6 from the ward wall to the curtain.
- **Sheets**: `rooms_loom_*` (updated), `rooms_kitchen_loft_*` and `rooms_stable_loft_*` (new). Each worker room is labelled "Worker room: bed (sets respawn), chest" on its plan and cutaway. The overview has 11 panels; the two stable panels show option A. The gatehouse ground floor is drawn by the interiors thread (`interiors_gatehouse_*`).

## Bedrock notes

- Brewing: a brewing stand needs blaze powder as fuel. Bottles are filled from a water cauldron (or a water source).
- Cauldrons (Bedrock): they hold water, lava, powder snow, **potions** (tip arrows by using them on the cauldron) and dyed water (dye leather armour).
- Item frames: clicking a frame turns its item. A container with a frame on its face is opened from another face, which is why barrels are labelled on the front and opened from the top. Frames on the wall above a column label stacked chests.
- Shulker boxes need a free block above to open; ender chests are shared across the world.
- Adjacent chests pair into double chests automatically. Single stores that sit next to chests are barrels.
- Nether wart grows on soul sand in any light, including darkness.
- Horse armour cannot go on armour stands. It is shown in item frames instead.
- Horses do not drink. The water troughs are decorative, but they are a working cauldron if needed.

## Checks (printed by `rooms_function.py`; last run: PASS)

- Tower houses: `interiors.check_tower` passes for both towers. It checks every rise of 0 or 1, at least 2 clear blocks of headroom, landings that open onto the floor, and every floor exactly 2 solid blocks (the potion store's soul sand counts as solid).
- Access: from each room's entry (the stair landing exit, door or landing) a walk-through finds every working block. A block counts when it stands next to a walkable cell, or when one low block lies between it and a walkable cell with nothing at head height (so the player can reach over).
    - The player opens gates and doors.
    - A cell with an open trapdoor at its edge is walkable.
    - Carpet, frames, banners, crops and lanterns do not block.
- Armory: the access walk runs three times, from each wall-walk door and from the ladder hatch (9, 4). Also checked: the hatch has ladder rungs from the ground floor up through the slab and 4 clear rows above it, and both wall-walk doors are open 3 high.
- Smoker: the input hopper points down with a chest on it, the output hopper points sideways into a chest, and the fuel hopper points into a side with a chest on it and no hopper under it.
- Stable (option A, from `rooms_stable_wall.checks_a`): each stall exactly 3 x 3 with one gate, a hay bale and a trough; ground access from a wagon door; the loft reached straight from the walk and by the ladder from the tack room; the groom's room; the wall walk clear end to end; the railing out along the loft (v5 rail gap) and standing at the gable ends; the 8 x 8 corner towers' ground doors and door lanes clear; one of each. The roof is printed as an OPEN deviation (see below), not a failure.
- Worker rooms: walked from the building's entry (front door, ladder top), each room is reached through its door. It holds exactly one bed, one chest and one lantern. Each bed cell has a reachable cell beside it and 2 free blocks above it (floor +1 and +2). The bed and the chest are also in the access check. A lantern standing on the floor counts as an obstacle; a hanging one does not.

## Block list (furnishing and working blocks per room)

| Room | Blocks |
|---|---|
| Bedroom | red bed, 3 barrels, 3 candles, chest, 2 dark oak slabs, dark oak stairs, lectern, red banner, 6 red carpet, 4 spruce trapdoors, lantern, campfire |
| Personal storage | 11 chests (8 + 3 closets), 6 barrels, 2 purple shulker boxes, ender chest, crafting table, 4 item frames, 3 candles, lantern |
| Potion room | brewing stand, 3 polished deepslate, water cauldron, 6 barrels, 6 item frames, lectern, lantern, campfire |
| Potion store | 12 soul sand + 12 nether wart, 2 chests, barrel, potion cauldron, 2 item frames, 2 candles, lantern, campfire |
| Armory | 2 armour stands, smithing table, anvil, grindstone, fletching table, 6 chests, barrel, 8 item frames, 2 banners, 2 lanterns (access: kit wall-walk doors, interiors-thread ladder) |
| Loom room | loom, 8 barrels, 2 chests, crafting table, blue bed, water cauldron, 8 item frames, 2 banners, 8 carpets, 2 lanterns; sheep pen (oak fence, fence gate) |
| Each worker room | red bed, chest, lantern, dark oak door; partition of spruce planks (workshop) or stone bricks (others) |
| Cartography | 2 cartography tables, 35 item frames (33 maps), 10 dark oak slabs, 5 carpets, lectern, 2 chests, barrel, 2 candles, 3 lanterns |
| Kitchen | smoker (automatic), 3 hoppers, 3 chests, campfire, water cauldron, composter, cake, 10 spruce slabs, 4 spruce stairs, 2 barrels, hay bale, 4 ladders, candle, 2 lanterns; loft: 6 barrels, 5 hay bales, worker room; garden: farmland, water, wheat, carrots, potatoes, beetroot, oak fence + gate |
| Stable (option A) | 38 oak fences, 7 oak fence gates, 6 spruce fence gates (2 wagon doors), 43 hay bales (7 in the stalls, 36 in the loft), 7 water cauldrons, 3 chests (tack 2 + groom 1), golden-carrot barrel, 6 item frames, lectern, 13 lanterns, 6 ladders, 3 roof posts (stripped spruce); paddock: oak fence + gate |

New library blocks used: smoker, hopper, brewing stand, cauldron (water,
potion), composter, loom, cartography table, smithing table, fletching
table, anvil, grindstone, lectern, ender chest, purple shulker box, soul
sand, nether wart, carrots, potatoes, beetroots, item frame (icons and filled
map), oak and spruce fence gates, cake, ladder, amethyst block, more wool and
carpet colours, and placeholder horse and sheep. All are drawn procedurally.

## Design changes from the brief

- **Short tower is now 6 x 6** (the kit's 8 x 8 shell), with the stair in the front-left corner, clear of the breast. See "Refit to the kit tower houses" below.
- **Stable is a lean-to against the curtain with 7 stalls** (option A, chosen by Derek), not the brief's 14 x 10 module with 8 stalls. The first answer, a freestanding 21 x 13 stable on two cells (8 stalls), is superseded.
- **Armory access**: kit v3's wall-walk doors and the interiors thread's ladder hatch from the guardroom. The side door and yard stair this thread first added are gone.
- **Wool store** has 4 colours, not one per colour of the game: a 5th barrel would have shut in the banner chest. Add colours as more barrel columns if wanted.
- **Hearths**: fires on the old hall/chamber storeys (bedroom, potion room, potion store); flue only in personal storage.

## Trimmed to one of each

Derek asked for one smoker, and one of each other working block like it, in
each room, unless a pair makes a nice symmetry (as in the cartography room).

- Kitchen: 4 automatic smokers -> **1** (ix 3); the 2 manual counter smokers, the counter-end campfire and the yard composter are gone; the hearth is 1 campfire, not 2. The freed cells became prep-counter slabs (2, 3), (4, 3) and counter slabs (0, 2..3); both aisles stay clear.
- Potion room: 3 brewing stands -> **1**, centred on the counter. One water cauldron.
- Loom room: 3 looms -> **1**. One water cauldron.
- Armory: 6 armour stands -> a **symmetric pair** at ix 4 and 6 with a banner above each (3 banners -> 2). One each of smithing table, anvil, grindstone and fletching table (unchanged).
- Kept: 2 cartography tables (symmetry), the stall troughs (one per stall), the 2 bedroom night stands, the wart bed, and storage chests and barrels. The bedroom, storage, potion store and stable already had one of each other working block.

## Refit to the kit tower houses

The interiors thread rebuilt both tower houses on the kit shells (8 x 10
tall, 8 x 8 short). The rooms here now sit on those shells unchanged.

- Short tower: 6 x 8 -> **6 x 6** inside; stair moved to the front-left (`ix` 0..2, `iz` 0..2); breast at (5, 2..3); turret closets 3 -> **2** (fr, bl).
- Potion room: the counter moved from the left wall to the front wall (3..5, 0), next to the stair; the cauldron moved to (5, 1); the ingredient barrels moved to the back wall (5 barrels, labels on their fronts); the glass-bottle barrel went to the back-left corner; the lectern went to the stair head (2, 3).
- Potion room, dropped: the second-tier ingredient double chest (no free wall cell left that keeps every barrel reachable), the amethyst block with its candle, and the purple carpet.
- Potion store: the wart bed is 4 x 2 along the back (was 2 x 4 on the left); the potion chest moved to (5, 4..5); the cauldron to (5, 1); the harvest barrel to (4, 0). Wart 14 -> 12 (2 closets, not 3). Dropped: the spare-potion barrel.
- Tall tower (bedroom, storage): the breast moved to (5, 3..4) and the side windows to `iz` 2 and 5, so the bed, banner, wardrobe, stacked chests and shulker shelf moved off the windows (positions above). Storage: the 4 double chests now stand as two 2-high stacks (left wall and back-left), one barrel more, the shulker shelf 3 -> 2.
- Cutaways of the short tower are cut at floor +2 (not +4) so the front-left stair column does not hide the room.

## Open estimates

- Every footprint and placement of the new modules (workshop 13 x 8, kitchen 12 x 8), the cells they go in, their window and door positions, and their 2-block floor materials. The stable lean-to's sizes (34 x 9, x 7..40 on one 48-long side), which curtain side it goes on, and its roof (see the open deviation under "Wall-attached stable").
- Room programmes and every furniture position above, including the three worker rooms.
- The colour set of the wool and dye stores, and the item-frame labels.
- Whether the workshop's upper storey keeps a roof-space slab (g+10..11, built now) or opens to the roof like the great hall.

## Refit to the kit v3 gatehouse (merge note)

Kit v3 moved the gatehouse body forward (front 1 row outside the curtain's
field face, `GATE_FRONT = -1`) and cut 2 x 3 wall-walk doors into both side
walls at the upper floor (interior rows `iz` 1..2). The armory keeps its
programme; only what blocked the new walk doors moved:
- the spare-gear double chest moved from the left wall (0, 0..1) to the
  front-left corner (0..1, 0), with its chestplate and shield labels above;
- the weapon rack moved to `iz` 3..4 at floor +1..+3 (still 6 frames).
- The yard stair clashed with the curtain: resolved by dropping it (next
  section).

## Gatehouse ground floor and armory access

After merging the interiors thread (kit v3 + gatehouse interiors):
- **Removed: the guard bunk room** this thread put on the gatehouse ground
  floor (3 x 4 at interior (0..2, 0..3), stone-brick partition, plank floor,
  red bed). It sat on the same cells as the interiors thread's gatekeeper's
  room. The ground floor is now the interiors thread's: gatekeeper's (worker)
  room left of the passage, guardroom with the portcullis winch and the ladder
  right of it. The `rooms_guard_room_*` sheets are gone; see
  `interiors_gatehouse_*`.
- **Removed: the yard stair and the +x armory door.** In the walled ward the
  curtain meets the gatehouse +x wall at cell z 0..2, exactly where the
  stair's last rises and landing (x 14, z 0..2) stood. The wall-walk doors and
  the ladder hatch already give access, so both are dropped.
- **Checks** (`rooms_function.py`): the ladder at (11, 4) has rungs from the
  ground floor up through the slab, with the hatch cell (9, 4) and 4 rows above
  it clear; both wall-walk doors (x 1 and x 13, `iz` 1..2, 3 high) are open;
  every armory working block is reachable from each of the three entries
  (either wall-walk door, the hatch). All PASS.

## Wall-attached stable (options A and B): A CHOSEN

**Decision:** Derek chose **option A** (the lean-to range with 7 stalls). It
replaces the freestanding two-cell stable in `rooms_function.py` and the
overview, and the vision uses it. **Option B** was not chosen; it is kept for
comparison (refitted to the v5 wall, rendered only by `rooms_stable_wall.py`).

**Open deviation (needs the catalog thread):** A's mono-pitch roof rises
**3 above the walk** at its inner edge (roof top g+9 vs the walk at g+6),
along 34 blocks. The catalog's lean-to rule says a lean-to's roof stays under
the walk. The catalog thread must accept this as an exception for the stable
(or ask for a change, e.g. B's low roof). catalog.md (v5) now lists it as a
USER-approved exception for the stable only; the function-rooms check still
prints it as OPEN, not as a failure.

Derek: "The short tower house connected to the outer wall. That could be a
cool idea for how the stable works as well." Scene:
`rooms_stable_wall.py`, builders `rooms.stable_wall_a` / `stable_wall_b`.
Renders: `stable_wall_{a,b}_iso`, `_cut`, `_section`, `_plan` (+ `a_plan_loft`,
`b_plan_walk`, `b_plan_hay`) and `stable_wall_compare.png`.

**How the wall joins (kit v5, catalog.md / kit.py; refit from v4).** The
curtain is **4 thick** (local rows 0..3, USER), solid to g+5, with the walk at
g+6 on rows 1..2 (2 wide, field parapet with merlons) and an **inner railing**
(a stone-brick wall block) on row 3 at walk level. The **corner towers are 8 x 8**
at local -3..4 on both axes, so their row 4 stands 1 proud of the curtain's
inner face; the ground door is 1 wide in the inner corner block (u 4, d 4),
facing along one curtain's lane, with 3 clear in front of it (lane rows d 4..5).
Option A is built the way the vision builds it: `kit.wall_attached`, mode
`'abut'` (the back wall stands against the curtain's inner face, d 4..11; the
curtain stays whole), u0 = `CORNER_IN + WALL_GAP + 1` = 7, 34 long, `walk_storey=1`
(g = the curtain's g, so the loft is at the walk), no walk door, and
`rail_gap=(1, W-2)`: the kit takes the railing out along the open loft between
the stone gable ends, and it stands again from each gable to the tower.

The scene draws one whole 48-long back side of the 3 x 3 ring with the real
`kit.curtain` and `kit.corner_tower`, ward at -z: curtain z 12..15 (railing row
z 12, walk z 13..14, parapet z 15), towers x -3..4 and 43..50. Both stables run
from x 7 to x 40: the gables stop 2 short of each tower's proud row (x 4 and 43).
The towers' ground doors open along the side curtains' lanes (x 4..5 and 42..43,
z 8..10), away from the stable, as in the vision (where the stable's two corner
towers open along the front and back lanes). All stable sizes are ESTIMATE.

**Matches the vision.** `vision.py` places this same builder
(`rooms.stable_wall_a` via `vision.stable_canonical`) on its right curtain, cell
(3, 1): x 60..67 is the 8-deep axis (d 4..11), z 31..64 the 34-long run (u 7..40),
g 9, loft and walk 15, roof top 18, railing out along x 68, z 32..63. Same
footprint, 7 stalls, same u0, depth and rail gap; only the side differs (our
scene uses a back curtain, so the vision is ours turned 90 degrees).

### A: lean-to range, loft off the walk (CHOSEN)
- Range 34 x 8 (x 7..40, d 4..11 from the cell edge; scene z 4..11), plus a 1-row eave. The curtain's inner face is the back wall of every stall.
- **7 stalls**, 3 x 3 clear, in one row against the curtain: fence-gate fronts, a hay bale and a water-cauldron trough against the curtain, a lantern over each. Aisle 3 wide (4 clear) on the ward side.
- **Tack room** at the west end (4 x 3, plank wall, door): 2 chests, the golden-carrot barrel, a lectern, and item frames for the saddle, the lead and iron, gold and diamond horse armour. A ladder in its corner runs up through the slab.
- 2-block slab at g+4..5, so the **hay loft floor is at g+6, flush with the walk**. The loft is open to the walk: the railing (row 3) is left out along it (x 8..39), so you step straight off the walk onto it. Hay is stacked under the low eaves.
- **Groom's room** in the loft's east end (4 x 3, oak-plank walls, door): 1 bed, 1 chest, 1 lantern. The bed lies along the 3-clear row under the high side of the roof.
- Roof: mono-pitch slate at 1 in 2, springing **3 above the walk** at its inner edge on 3 posts and falling to the ward wall (6 high).
- 2 wagon doors in the ward wall (3 fence gates, 3 high): one to a fenced paddock, one to the ward.
- Pros: the most stalls (7). Tall ground storey with full-height wagon doors. Hay is unloaded straight off the wall walk. One simple building.
- Cons: **breaks the lean-to rule**, because the roof stands 3 above the walk along 34 blocks and acts as a wall on the walk's ward side. The loft is also open to anyone on the walk.

### B: low lean-to + stable tower (NOT chosen; kept for comparison)
Refitted to v5 because it was cheap (the walk passage moved to the v5 walk rows); it is
not in the vision or the function-rooms overview.
- **Stable tower** 7 x 13 (x 7..13, z 4..16). It stands astride the curtain like the gatehouse (1 row outside the field face) and reaches 8 into the ward past the curtain's inner face. 3 storeys, deck at g+18 with merlons and diorite caps, light colourway.
    - Ground: **tack room** (same fit-out as A), with a door from the stable aisle and a ward door.
    - g+6: the **walk passes through** a 4-row passage (the curtain's rows) with walk doors in both side walls on the walk rows (2 x 3). A plank partition with a door leads to the **groom's room** (5 x 6): 1 bed, 1 chest, 1 lantern.
    - g+12: **hay loft** (hay bales).
    - One ladder in the field-side corner runs from the ground to the deck.
- Range 28 x 8 (x 13..40, d 4..11) as a **true lean-to**: the roof's top is flush with the walk surface (g+5), so the walk stays open, behind the railing, along the range. **6 stalls** (same stall fit-out) and a 2-wide feed bay at the east end with hay stacks.
- Wagon doors: one in the ward wall to a paddock, one in the east end to the lane. Both are 3 fence gates, only 2 high (under the low eave).
- Pros: follows every catalog rule. It gives Derek the tower-on-the-wall look he liked, and the groom sleeps right on the walk. Tack, groom and hay are stacked in one tower.
- Cons: 6 stalls, not 7. A low range: the aisle has 2 clear at the ward wall and the wagon doors are 2 high. Hay comes down a ladder from g+12, not straight from the walk. It adds a tower that the 48-apart rule does not need (more stone).

### Checks (printed by `rooms_stable_wall.py`; last run: PASS)
- Stalls: each is exactly 3 x 3 with one gate, a hay bale and a trough (A 7, B 6).
- Access: every working block is reachable, for A from a wagon door and for B from the wagon door and from the aisle door into the tower. The loft and the hay loft are checked from the walk or the ladder top.
- Worker rooms: one bed, one chest and one lantern; the room is reached through its door; 2 free rows above both bed cells.
- Ladders: A's runs from the tack room to the loft. B's runs from the ground to the deck and steps off at g+6 and g+12.
- Wall walk: every cell of the 2-wide walk (z 13..14) from the west corner tower's walk door to the east one (x 4..43) is standing room with 2 clear rows, end to end (through the stable tower in B).
- Railing (A): out along the loft (x 8..39 at z 12) and standing on x 5..7 and 40..42; the loft is reached from a walk cell (z 13) over the gap.
- Corner-tower door lanes (8 x 8 towers): the ground door is in place at (4, 11) and (43, 11), and its 3-long lane on rows d 4..5 (x 4..5 / 42..43, z 8..10) is clear at the ground and the row above. One lane cell per tower holds the kit's base-batter stair ring, a 1-high step with 2 clear above it, which counts as clear. One of each: 1 lectern, 1 golden-carrot barrel, 1 trough per stall, 1 bed. B's roof is under the walk. A's roof is reported as a deviation.
