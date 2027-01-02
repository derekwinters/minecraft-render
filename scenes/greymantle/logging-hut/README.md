# Logging hut and lumber store

A design in the greymantle style: the ward's lumber store on one 16 x 16 plot. A
9 x 9 timber cabin with a hearth and a sawmill, a covered log yard at its side,
a chopping yard in front, and a golem-sorted storage cellar under the whole plot.
It is written in Mason, `logging_hut.mason.yaml`, with its pictures and 3D files
described in `logging_hut.mason.toml`. Ward 2 (`scenes/jarngard/ward2/`) stamps
the same file onto its centre plot.

The design (USER): **all storage in a basement, like the other ward buildings**
(the stonemason's vault); **stairs to the basement, not ladders**; the **main level
is decorative and functional space** (hearth, sawmill, tools), with no chests on it,
only the deposit barrels that drop into the cellar.

    python -m blockrender.mason build scenes/greymantle/logging-hut/logging_hut.mason.yaml

## Frame

The file's frame is the plot's own: x from the plot's left edge, z into it from
its front edge, y 0 the walking level. The hut's front door is at the front
(z 5), facing the gravel lane in the plot's 2-block border.

## Size

- **One plot module: 16 x 16, usable 12 x 12** (x and z 2..13, USER). Everything
  above grade stays inside the usable area.
- Hut 9 x 9 (x and z 5..13), interior 7 x 7, walls rows 1..5 on a cobblestone foot
  (row 0), ridge at y 10.
- Covered log yard 3 wide along the hut's left side (x 2..4, z 2..13); the
  chopping yard in front (z 2..4).
- **Cellar** under the **whole plot** (a 1-thick ring on the plot's edge, 14 x 14
  inside), its walk 6 down (y -6, world Y 87), 4 clear rows under a ceiling slab at
  y -2; the sunken strip and the bottom chest row one row lower.

## What is in it

### Main level (living and work space, no storage)

- Birch-plank walls in a stripped-spruce frame (corner posts and wall plate),
  windows 2 tall from row 2 with spruce trapdoor shutters, a flush dark oak gable
  over dark oak log tie beams with a lantern under each.
- **Hearth** in the back wall: a campfire between stone cheeks under a mantel, the
  stack up through the ridge, capped with polished diorite, a chimney fire in pale
  oak trapdoors on top. A red rug and two chairs face it.
- **Sawmill** on the left wall: two stonecutters with a saw frame over each, the
  crafting and fletching tables, a grindstone, a stripped-log planing bench.
- **Axe rack** on the front wall inside: six axe frames, an armour stand in the
  lumberjack's kit and a lectern for the tally book.
- **Doors**: the front door in the middle of the front, a stripped spruce lintel
  over it and a torch each side; a loading double door in the left wall onto the
  log yard.
- **Deposit barrel**: the cellar's one drop, just inside the front door by the axe
  rack, with a frame on its lid; its hoppers run straight down the vestibule wall
  into the copper chest.

### Stair (no ladders)

The cellar stair runs inside the right wall from the front door down to the back,
1 wide, solid under every tread and 3 clear rows over each, with a spruce-fence rail
round the stairwell on the main floor. Below grade it comes down a solid vestibule
to its foot, with a lantern over it, and **one iron door** with a
polished-blackstone button each side.

### Cellar (all the storage)

Built as the stonemason's vault: double chests 3 high in columns along the walls
over a 1-row sunken strip, a full-block spacer between columns, solid corner and
end pillars, a polished-diorite frame band (floor + 2) and a deepslate-tile cornice
(floor + 3), and a spine of chests 2 high on both faces.

- **53 double chests**: a column per wood, its planks in the strip, logs on the floor row
  and stripped logs in the third row over them (a later expansion: the vault can start
  2 high); a spine column holds logs with planks over them. Each has a labelled frame:
  jungle, birch and acacia on the vestibule wall, oak and spruce on the spine's right
  face, cherry on the north ring, dark oak on the south ring; the other columns are
  spare, their frames empty.
- **One copper chest and one copper golem** (the greymantle vault rule): the copper
  chest takes the foot of the vestibule wall's acacia column, inside the iron door,
  fed from behind by the deposit barrel's 7 hoppers down the vestibule wall. The
  golem prefers its **golem bay**, the 10 double chests it walks to first, all in the
  two rows the vault starts with and all labelled with the most common woods: acacia
  log, birch planks and log, oak and spruce logs and planks, dark oak planks and log,
  jungle planks (numbered in the sidecar's `plan_copper` cut, kept but not drawn). After 10 misses it wanders
  and tries the others, so the third rows and the far runs still get sorted, only
  slower, or by hand. Acacia planks have no chest: the copper chest took their row.
- A tool chest (spare axes and saws) with an axe and a saw frame over it; seven
  lanterns over the aisles.
- Castle stone: deepslate-brick walls on a deepslate-tile course, polished-deepslate
  floor, stone-brick slabs, polished-diorite stairs; not weathered.

### Outside

- Grass yard with a dirt path from the front door to the gravel lane.
- **Covered log yard**: a steep dark oak lean-to on dark oak log posts over coarse
  dirt, a log stack per wood (2 to 3 high) and a hand cart in the cart bay.
- **Chopping yard**: two chopping blocks, stripped-log offcuts, a sawbuck, a water
  cauldron and two lantern posts.

## Downloads and placement

`out/logging_hut_3d/`: `logging_hut.litematic`, `logging_hut.nbt`,
`logging_hut_viewer.html` and `logging_hut_placement.txt`, **2208 blocks**.

- The 3D files are in the **module frame**, the file's frame turned round: X and Z
  count from the plot's north-west corner, the front door faces **+Z (south)**.
  **Paste corner = plot corner X, Y 84, plot corner Z** (pad Y 92 - 8), box X 0..15,
  Y 84..104, Z 0..15, no rotation, no mirror. Y 87 is the cellar floor, Y 93 the
  walking level (USER: ground level 93).
- **Dig first**: the cellar needs a pit under the whole plot (Y 84..91), or paste
  with Litematica's replace-all.
- Not in the files (place by hand): 64 item frames, 1 copper golem, 1 armour stand
  and the 2 chopping blocks (no vanilla block: a stripped oak log with an axe in it).
  Chests are exported empty; put one item of the column's kind in each, the golem
  bay's ten first (the golem drops anything in an empty chest among them).

## Renders

Five pictures, `out/logging_hut_<view>.png`: iso front-left and rear, the front
elevation, and the main-level and cellar plans. The sidecar keeps the cutaways,
sections and the copper column plan (`plan_copper`: the drop, the hopper column, the
copper chest, the iron door and the golem bay numbered) but does not draw them: the site publishes a building's 3D views, front
elevation and floor plans.

## Sources

The plot size and usable area, the ground level Y 93, the storage in a cellar
reached by stairs, the cellar under the whole plot and the grass yard with its dirt
path are stated by the user; every other size is an estimate (the design's
proposal), noted in the file.
