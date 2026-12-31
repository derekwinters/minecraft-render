# Palespire homes

Three homes for the Palespire town round the castle towers: a **cottage**, a
**family house** and a **townhouse**. Each is written in Mason, one YAML file,
and they are shown side by side, next to the tower hall for scale. They belong
together through the same materials and details, and each has its own size,
shape and height. Every size is a proposal (ESTIMATE) unless marked USER.

```
python -m blockrender.mason build scenes/palespire/homes/
python -m blockrender scenes/palespire/homes/homes_street.py
```

| File | What it holds |
|---|---|
| `cottage.mason.yaml`, `family_house.mason.yaml`, `townhouse.mason.yaml` | one home each, written with the house words (`house:`, `windows:`, `tower:`, `stairs:`, `partition:`, `furniture:`, `blocks:`; docs/tools/mason.md). Every size is a named constant in the header with its source. |
| `cottage.mason.toml`, `family_house.mason.toml`, `townhouse.mason.toml` | each home's sidecar: its pictures (cuts and labels), its 3D files' folder and placement |
| `homes_street.py` | the three homes and the tower hall stamped in a row along a dirt path, as a labelled view and a front elevation |

## The family

What they share, from the castle and the tower hall (the palespire theme):

- Plain stone walls on a stone brick foot, stone brick corner pilasters 2 x 2
  standing out, and stone brick trim.
- Pointed (arched) doors and 2-wide pointed windows, 3 tall. Windows are glazed
  with glass panes, so mobs can't get in; the tower hall uses the same panes.
- Deepslate brick roofs at the tower hall's 45-degree pitch (USER).
- Storeys of 4 rows of air, with the next floor on row 5 (USER, from the tower
  hall and the workshops).
- A spruce floor, a ceiling under every roof, a chimney up the left wall with
  the hearth at its foot and a capped top.
- A spire or tower that rises above the ridge.

What sets each one apart is its outline:

| Home | Footprint | Storeys | Ridge | Top | Silhouette |
|---|---|---|---|---|---|
| Cottage | 9 x 9 | 2 | y 14 | spire tip y 18 | a small square house, gable to the street, with a 3 x 3 turret corbelled out of its front-right corner |
| Family house | 12 x 9 | 2 | y 14 | spire tips y 24 | wide and low, eaves to the street, with a 3 x 3 tower 4 storeys tall in each front corner |
| Townhouse | 8 x 11 (+ turret 7 across) | 3 | y 18 | spire tip y 32 | narrow and tall, gable to the street, with a round stair turret of 5 storeys on its right side under a round cone spire |

The tower hall beside them reaches y 12. The castle towers reach 54.

## Interiors

Every home has beds, a kitchen and hearth, storage and a table. Walking paths
are kept at least 1 block wide, and every walking cell has a light level of 8
or more from hanging lanterns and candles. This was checked with
`blockrender.walk` and `blockrender.light`: from the front door you can reach
every floor, and no walking cell is darker than 8.

- **Cottage**
  - Ground floor: a kitchen along the right wall (barrel, smoker, crafting
    table, water cauldron), a double food chest in the back corner, a table of
    slabs with stair chairs in the middle, and the hearth in the left wall.
  - Stairs: a straight spruce stair up the back wall.
  - Storey 2: one bedroom with a double bed between candle-lit barrel night
    stands, a double clothes chest and a carpet.
- **Family house**
  - Ground floor: one big room. A kitchen runs along the right wall (barrel,
    smoker, crafting table, furnace, water cauldron), with a double food chest
    and a barrel at the back, a dining table with stair chairs, and the hearth.
  - Stairs: a straight stair up the back wall to a landing.
  - Storey 2: stone partitions with doors split the floor into four rooms.
    - Front left: the children's room, with two single beds and a toy chest.
    - Front right: the main bedroom, with a double bed, candle-lit bedside
      barrels and a chest.
    - Back right: the store room, with chests and barrels.
    - Back left: the landing.
- **Townhouse**
  - Each floor has a doorway onto the turret's newel stair.
  - Ground floor: the kitchen and dining room (smoker, crafting table, larder
    barrels, water cauldron, a table with chairs, a double food chest), with
    the hearth in the left wall.
  - Storey 2: a parlour and study, with bookshelves, a lectern, two armchairs,
    a carpet and chests.
  - Storey 3: the bedroom, with a double bed, candle-lit night stands and
    clothes chests.
  - Top: the turret stair goes on to a lookout under the spire, with a lantern
    on the newel.

## Placement

None of the homes has a site yet. In each placement file, the house's front-left
corner is at X 0, Z 0, its floor course is at Y 64 (ESTIMATE), and its front
faces north. Read `<name>_placement.txt` for the paste corner. The 3D files are
a Litematica `.litematic`, a structure-block `.nbt`, a Bedrock `.mcstructure`
and `_bedrock.mcpack`, and a viewer page.

## Decisions and open points

- **Glazed windows.** The windows use glass panes, not open holes, so a lit
  room stays mob-safe.
- **Stepped spires.** The towers on the cottage and the family house come to
  square stepped deepslate brick spires, because Mason builds a spire on a box
  tower that way. Only the townhouse's round turret gets a round cone.
- **Climbable stairs.** These are patched with `blocks:` lines because of Mason
  limits; they are possible library fixes:
  - The newel stair in the townhouse turret leaves a full-block rise onto each
    floor. A stone brick stair block at the top of each lap fixes it.
  - Mason always gives the townhouse's storeys a ladder. It is taken out, and
    its floor holes are planked over, because the turret stair serves every
    floor.
  - Turning stairs leave the same full-block rise and can't take
    `top step in the floor`. The cottage and the family house use a straight
    stair up the back wall instead, which is why their hearths sit in the left
    wall.
- **Sizes.** Every size is an ESTIMATE except the storey height and the roof
  pitch (USER, carried over from the tower hall). The ground level Y 64 is an
  ESTIMATE until a site is chosen.
