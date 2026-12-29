# Nether portal hall

A standalone greymantle module on one 16 x 16 plot: a cross-gabled stone
hall whose taller portal bay houses a working Nether portal on its main
floor, and below it, under the whole plot, a storage vault for Nether
materials, reached by a stair from the portal floor. It is separate from
the lava house's "With the Nether portal room" variant (`portal_room.md`),
which puts a 4 x 5 portal in the lava house's upper storey.

`nether_portal.mason.yaml` describes it in Mason (the `portal hall:` kind
with its `portal bay:`, `portal:`, `storage vault:`, `apron:` and
`display:` lines, and `furniture:` lines for the travel kit and the vault's
fit-out); `nether_portal.mason.toml` names its pictures and 3D files. The
greymantle theme gives the stone bricks weathered with cracked and mossy
ones, the cobblestone plinth, the deepslate-tile roof and the dark oak door;
polished blackstone bricks are the portal bay's Nether trim.

The brief was a portal on the main floor, a Nether storage vault below it
and a stair between them, with no sizes, so every number except the plot,
its 2-block border with the path on its outer block and the vault's extent
(the whole plot, stated by the user) is an estimate, ready to be corrected.

## Frame

x runs left to right across the front, y is up, z runs into the build; the plot
is x, z 0..15 and z = 0 is its front edge. y = 0 is the main floor's walking
level (floor blocks at y = -1); the vault is below, at negative y. As on every
greymantle plot, the plot's 2-block border is the walkway and everything above
ground stands on the usable 12 x 12 (x, z 2..13): the border's outer block
(x or z 0, 15) is dirt path, the plot's half of the 2-wide path between two
plots, and the rest of it is grass.

## Design

- **Massing**: a T in plan. The **hall** (outer walls x 3..11, z 3..8,
  9 x 6; 7 x 4 inside) has a 45-degree deepslate-tile gable with its ridge
  along x (eaves to the front and back, gables to the sides), ridge y 10.
  Behind it the **portal bay** (outer walls x 4..10, z 8..12, 7 x 5; 5 x 3
  inside; its front wall is the hall's back wall) stands taller: walls
  y 0..9 and its own 45-degree gable with the ridge along z at y 14, so its
  front gable rises out of the hall roof and the two roofs cross.
- **Walls**: a 2-row cobblestone plinth, stone bricks, diorite quoins on
  every corner (every other 2 rows). The hall has a diorite band on its
  wall top (y 6); the bay a polished-blackstone-brick band (y 9), its Nether
  trim.
- **Front**: a dark-oak door on the centre line (x 7) in diorite jambs
  under a chiseled head, sheltered by a small gabled deepslate hood (one
  block out, z 2, y 3..4) on two diorite corbels; a torch either side; a
  glass window under a chiseled head either side (x 4 and 10, y 2..3).
- **Border and apron**: the plot's 2-block border is the walkway round the
  building: dirt path on its outer block (x or z 0, 15), grass on the inner
  ring, crossed at the door by the andesite path (x 6..8, z 1). On the usable's front row (z 2) a cobbled
  apron x 2..12 with a polished-andesite path to the door and a stone-brick
  end under each of the two lantern posts (x 2 and 12); grass on the rest
  of the usable 12 x 12.
- **Windows**: a 2-wide window in each hall side wall (z 5..6, y 2..3) under
  a 2-wide window in each hall side gable (y 7..8), under chiseled heads; a
  lancet (y 2..5) in each bay side wall (z 10); a purple-stained-glass round
  (plus-shaped) window in each bay gable, centred on y 12, the only hint of
  the portal from outside.
- **Buttresses**: a two-step buttress (7 and 4 high) on each bay side wall
  (z 11, out to x 2 and 12) and a one-step buttress (6 high) either side of
  the portal on the bay's back wall (x 5 and 9, z 13); stone bricks on a
  cobblestone foot, weathered with polished-blackstone-brick stairs.
- **Inside the hall**: two dark-oak tie beams along z (x 5 and 9) at the
  wall top with a hanging lantern under each; the travel kit on the right
  wall (x 10, z 4..7): two chests (fire-resistance potions, gold armour), a
  brewing stand and an armour stand.
- **Arch into the bay**: the hall's back wall opens x 5..9 under a diorite
  arch (head y 5, chiseled key, deepslate-brick springers);
  in the opening a row of polished blackstone brick stairs is the one step
  up onto the dais.
- **Portal** (in the bay): a polished blackstone brick dais (x 5..9,
  z 9..11, blocks on y 0, walking level y 1). The obsidian frame is 5 wide
  and 6 tall, the portal sheet 3 x 4 inside it (one size up from the
  smallest 2 x 3), plane along x at z 11 against the bay's back wall,
  centred on x 7 (frame x 5..9, y 0..5); its bottom row is sunk in the dais,
  so the portal is entered straight from the dais. The 14 frame blocks are
  obsidian; the 4 corners are crying obsidian, decorative only. Round the
  frame a pointed arch of polished blackstone bricks: jambs x 4 and 10
  (y 1..5, set in the bay's side walls), a stepped point over the frame (stairs outside, upside-down
  stairs inside, y 6..8) with a gilded-blackstone keystone at y 8 and the
  cells under the point left open. A soul lantern on a 1-high blackstone
  post on each front corner of the dais, and a lantern on a chain from
  under the bay ridge over the dais.
- **Stair**: a straight 1-wide flight of 6 polished diorite stairs along the
  hall's left wall (x 4): the top tread (z 5, y -1) is flush with the main
  floor beside the door, the bottom tread (z 10) sits on the vault floor,
  with the landing at z 11 (under the bay). 3 clear rows over every tread.
  On the main floor the opening (x 4, z 6..7) has a stone-brick wall rail
  along its open side (x 5); its far end is the hall's back wall (z 8),
  under which the flight runs on (its footing block is cut for the
  headroom). In the vault the flight's open side is a solid deepslate-brick
  wall (x 5, z 5..8) and a rail on a block at z 9, so the flight runs in a
  walled slot.
- **Vault**: under the whole plot (walls on the plot edge, x 0..15,
  z 0..15; inside x 1..14, z 1..14, 14 x 14), walking level y -6 on a
  polished deepslate floor (y -7) over a stone-brick slab (y -8); 4 clear
  rows (y -6..-3) under a stone-brick ceiling (y -2). Under the building the
  main floor (y -1) sits on the ceiling, 2 thick; outside it the ceiling is
  under the grass border and pad, the door path and the apron (y -1), and the
  walls' top row round the plot edge is under the path ring, so nothing of the
  vault shows above ground. The hall and bay walls stand on a cobblestone footing row
  (y -1) on the ceiling.
  - **Stair slot**: the flight runs in a walled slot: the deepslate-brick
    wall on its right (x 5) and, on its left, a 3-thick wall (x 1..3,
    z 4..10) under the hall's left wall (a strip beside the flight would be
    dead space). The landing (z 11) opens into the back of the vault.
  - **Pillars**: two deepslate-brick pillars (deepslate-tile foot,
    polished-diorite cap) under the hall's front wall: its centre (x 7,
    z 3) and its right corner (x 11, z 3).
  - **Chests**: double chests 2 high, eighteen pairs, six on each of the
    front, right and back walls, contents suggested on the vault plan.
    Right wall (x 14, front to back): netherrack; blackstone and polished
    blackstone; basalt and smooth basalt; soul sand and soul soil; nether
    quartz and quartz blocks; glowstone and glowstone dust. Back wall (z 14,
    left to right): nether bricks; magma blocks and magma cream; nether wart
    and wart blocks; crimson and warped stems and planks; fungi, roots, vines
    and shroomlights; blaze rods and blaze powder. Front wall (z 1, left to
    right, under the border): ghast tears and fire charges; gold nuggets
    and ingots (bartering); barter loot (pearls, string, crying obsidian);
    ancient debris and netherite scrap; netherite ingots and upgrade
    templates; portal spares (obsidian, flint and steel). Overflow barrels
    2 high in the four corners.
  - **Work row** (left wall, at the stair foot, z 11..13): a drop-off barrel,
    a blast furnace (ancient debris to netherite scrap) and a smithing table
    (netherite upgrades).
  - **Display island** (x 8..11, z 6..9, 4 x 4, beside the stair slot): a
    front row of netherrack, blackstone, a magma block and nether bricks; a
    row of nether wart growing on soul sand sunk in the floor; quartz block,
    glowstone, polished basalt and a shroomlight; a back row of ancient
    debris, a netherite block, gilded blackstone and crying obsidian. Aisles
    2 wide all round it (x 6..7 between it and the stair slot).
  - **Aisles**: at least 1 clear row in front of every chest, the work row
    and the barrels, all reached on foot from the stair foot; six hanging
    lanterns on the ceiling.
- **Glow**: lanterns, soul lanterns, torches, glowstone, magma and the portal
  at the render's subtle glow.

## Decisions

- **Separate from the lava house's portal room**: this is its own module and
  plot. The lava house variant stays as it is.
- **Portal size**: 3 x 4 inside (the brief: standard or slightly larger), so
  it reads as the bay's centrepiece and two players can step in side by
  side, while it still takes only 14 obsidian.
- **Portal against the back wall**: the bay is only 3 deep inside, so the
  frame stands against its back wall and is entered from the front; a
  player arriving from the Nether steps out forward onto the dais.
- **Bottom row sunk in the dais**: no extra step into the portal itself.
- **Stair by the door**: the flight starts beside the door and runs along the
  left wall, so the vault is reached without crossing the portal floor; it
  lands under the bay.
- **Vault under the whole plot**: its walls stand on the plot edge; its
  ceiling stays at y -2 under the path ring, the grass and the apron, so it
  shows nowhere above ground. Storage stays on the walls (six chest pairs a
  wall) so the middle stays open round the island; the left wall carries the
  work row at the stair foot instead of chests.
- **Supports**: Minecraft needs none, but a hall standing on an open
  14 x 14 ceiling looks wrong in the cutaways, so the hall's left wall stands
  on the 3-thick wall beside the stair and two modest pillars stand under
  its front wall.
- **Walkway margin**: everything above ground, overhangs and buttresses
  included, stays on the usable 12 x 12 inside the 2-block border; a 7-wide
  bay is the narrowest that keeps the 5-wide frame, the arch's jambs in its
  side walls.
- **Hall cutaway**: the opening into the bay would hide the portal, so the
  cutaway takes the hall and the arch's head off at y 4.
- **Survival**: every block is obtainable in survival. Crying obsidian
  (corners), gilded blackstone (keystone and display), ancient debris and the
  netherite block are the rarer ones; the corners can be plain obsidian, the
  keystone a chiseled stone brick, and the display blocks can be added as
  they are found.
- **3D files frame**: no site is chosen, so the files are in the plot frame:
  X and Z count from the plot's north-west corner, the door faces north
  (-Z), the main floor is at the ward's Y 93 (pad Y 92), the vault's walking
  level is Y 87 and its slab Y 85, so the paste corner is plot corner X,
  Y 85, plot corner Z. The vault takes the whole plot, so dig the whole
  16 x 16 plot out to Y 85 first. `[placement] offset` in the sidecar moves
  it once a site is chosen.
- **What the 3D files hold**: the hall, the bay, the vault and the plot's
  ground row (the dirt path ring, the grass, the door path and the apron).
  The armour stand is an entity and is not exported.

Open questions: where the hall goes (the 3D files are in the plot frame until
then); whether the portal should be the smallest 2 x 3 or larger still; item
frames or signs on the vault chests; a hopper drop-off from the portal floor
into the vault.

## Renders

`python -m blockrender.mason build scenes/greymantle/nether-portal/nether_portal.mason.yaml`
writes, in `out/`:

- `nether_portal_iso.png`, `nether_portal_iso_rear.png`: the hall and its
  portal bay from the front-left and the back-right;
- `nether_portal_front.png`: front elevation;
- `nether_portal_plan_main.png`: the main floor and the bay, cut at y 4;
- `nether_portal_plan_vault.png`: the vault under the whole plot, cut at y -2;
- `nether_portal_section_stair.png`: section along the stair (cut at x 4,
  seen from the left): the 6 treads from the portal floor to the vault;
- `nether_portal_section_portal.png`: section across the portal bay (cut at
  z 9, seen from the front): the portal under its pointed arch, the vault below;
- `nether_portal_cutaway_hall.png`: the portal floor in 3D, cut at y 4,
  front and left walls off, looking over the arch at the portal;
- `nether_portal_cutaway_vault.png`: the vault in 3D, cut open.

## 3D files

The same command writes, in `out/nether_portal_3d/`: `nether_portal.litematic`,
`nether_portal.nbt`, `nether_portal_viewer.html` (a self-contained browser
viewer with a layer slider) and `nether_portal_placement.txt` (the paste
corner). 2,134 blocks, box 16 x 23 x 16, paste corner X 0, Y 85, Z 0 in the
plot frame (see Decisions).

## Checks

`tests/test_mason_nether_portal.py`: the frame is 14 obsidian round a 3 x 4
sheet of portal blocks sunk in the dais with the step up to it, the pointed
arch has its keystone, the bay ridge stands above the hall ridge, everything
above ground stays on the usable 12 x 12, the stair has 6 treads with 3 clear
rows over each, a player walks from the door down into the vault, the vault's
walls stand on the plot edge, and the eighteen chest pairs, the work row and
the display island are in place.
