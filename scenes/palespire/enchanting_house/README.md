# Palespire enchanting house

A standalone enchanting building for the Palespire town round the castle: a
slender square stone tower-house where enchanting is done, written in Mason
(`enchanting_house.mason.yaml`). It brings the castle tower's look down to
village scale: 2 x 2 corner pilasters, twin lancets under a stepped
quatrefoil, a corbelled turret on every corner and a cluster of deepslate
brick spires round a central lantern storey. Every size is a proposal
(ESTIMATE) unless marked USER or RULE (from the style's design rules in
`../README.md`, "What makes it Palespire", or from the homes).

```
python -m blockrender.mason build scenes/palespire/enchanting_house/enchanting_house.mason.yaml
```

| File | What it holds |
|---|---|
| `enchanting_house.mason.yaml` | the building, written with the house words (`box:`, `storeys:`, `corners:`, `windows:`, `roof:`, `tower:`, `furniture:`, `blocks:`) and three buildings: the house, the lantern storey on its roof and the stair turret. Every size is a named constant in the header with its source. |
| `enchanting_house.mason.toml` | its sidecar: the pictures (cuts and labels), the 3D files' folder and placement |

## The building

| Part | Size | Source |
|---|---|---|
| House | 9 x 9 (11 x 11 over the pilasters), 4 storeys of 4 rows, walls to y 18 | ESTIMATE; storey height USER |
| Enchanting chamber | storeys 3 and 4 as one room, walking level y 10, ceiling y 19 (9 rows) | ESTIMATE |
| Roof deck | flat, walking level y 20, behind a crenellated parapet | ESTIMATE |
| Corner turrets | 3 x 3, corbelled a block out at every corner, 6 tall, spires to y 26 | RULE (bartizans) / ESTIMATE |
| Lantern storey | round, 5 across, one storey of 6 rows in the middle of the deck, the tallest spire (3 rows a ring) to y 34 | ESTIMATE |
| Stair turret | round, 7 across, on the right wall, 5 storeys (its top level with the deck), spire to y 32 | ESTIMATE, as the townhouse's |
| Chamber windows | on the front, left and back: twin lancets 1 wide, 5 tall (y 11-15) with a mullion, under a 1-3-1 quatrefoil (y 16-18) with stone stairs in its corner cells, on a stone brick sill | RULE (the tower's window group) / ESTIMATE sizes |
| Lower windows | 1 wide, 3 tall, in the lancets' columns (the library's left wall closed for its shelves) | ESTIMATE |

Overall the build is 18 x 36 x 13 blocks with the turret (the house alone 11
across over the pilasters) and 2270 blocks without the grass, tallest tip
y 34. Seen beside the rest of Palespire it stands between the townhouse (spire
tip y 32) and the castle tower (54), about 3 : 1 over the pilasters.

## Floors

- **Work floor** (ground, walking level y 0): a smithing table, an anvil and
  a grindstone along the left wall, a crafting table, a double chest of tools
  and three barrels along the back, a double chest of lapis by the front
  door. The door is in the middle of the front; the doorway onto the turret
  stair is in the middle of the right wall.
- **Library** (storey 2, y 5): bookshelves two high down the whole left wall
  and between the back windows, a lectern on a blue carpet in the middle
  (a librarian's job site), a brewing stand and water cauldron in the front
  right corner, a double chest of books by the turret doorway.
- **Enchanting chamber** (storeys 3-4, y 10): the enchanting table in the
  middle of the 7 x 7 room on a stone brick floor with lapis at its corners,
  in a 5 x 5 ring of **15 bookshelves** on the table's own row, one block of
  air between, the ring's one open cell facing the turret doorway. A 1-wide
  walk runs round the ring. Lanterns stand on the four corner shelves,
  candles on the middle shelf of each closed side and a lantern hangs on a
  chain high over the table (y 13, clear of the two rows the shelves need).
  Chests of lapis and books stand in the back corners, off the walk. The
  twin lancets and quatrefoils on three faces light the room by day.
- **Roof deck** (y 20): a walk round the lantern storey behind the parapet,
  lanterns standing in six of the crenels, reached through a doorway from the
  top of the stair turret.

The vanilla rule for a bookshelf: it is 2 blocks from the table on the
5 x 5 ring (on the table's row or the one above) and the block half-way back
toward the table, at the shelf's height, is air. 15 shelves give level 30.
`tests/test_palespire_enchanting_house.py` checks all 15 count, that a player
reaches every floor, the ring and the roof deck from the front door, that
every walking cell has block light 8 or more and that every block is a
Bedrock block (`blockrender.walk`, `blockrender.light`).

## Placement

No site is chosen. In the placement file the house's front-left corner (the
front wall's left end, not the pilaster) is at X 0, Z 0, its floor course at
Y 64 (ESTIMATE) and its front faces north; read
`palespire_enchanting_house_placement.txt` for the paste corner. The 3D files
are a Litematica `.litematic`, a structure-block `.nbt`, a Bedrock
`.mcstructure` and `_bedrock.mcpack`, and a viewer page.

## Decisions and open points

- **Told apart from greymantle's enchanting bell tower** (`enchant_tower_j11.py`,
  octagonal, diorite, purple glass, a bell spire) by Palespire's shape: a square
  shaft with corner pilasters, lancets and a quatrefoil, corbelled corner
  turrets and a cluster of spires. It is not a full Palespire tower (11 wide,
  54 tall): the chamber needs 7 x 7 inside, and a `gothic tower:` of that size
  would be 13 wide with 3-thick walls, a solid pier and open windows, and
  can't be furnished in Mason. It is a house of the homes' family instead.
- **The chamber is two storeys.** Mason's storeys are all one height, so the
  house has 4 storeys and storey 4's floor is taken out with a `blocks:` line,
  giving the chamber 9 rows for tall lancets and a quatrefoil. The turret
  passes storey 4 with no doorway.
- **The window group is flush.** The castle's lancets sit in a set-back inset
  wall under a stepped pointed arch; a Mason house wall is 1 thick, so here
  the lancets and quatrefoil are cut into the wall plane with `blocks:` lines
  and carry no arch or recess. The quatrefoil is 1-3-1 (the tower's is
  1-3-3-1) to fit under the ceiling.
- **Glazed windows**, as the homes: glass panes keep the lit rooms mob-safe.
- **Stepped spires.** Mason builds the corner turrets' spires as square
  stepped points; the lantern storey and the stair turret are round, so
  theirs are round cones. The same limit as the homes.
- **Mason patches**, the same as the townhouse's: the ladder Mason gives a
  house of storeys is taken out (the turret serves every floor), and a stone
  brick stair at the top of each lap of the newel stair makes the last step
  onto each floor climbable.
- **Sizes.** Every size is an ESTIMATE except the storey height (USER, from
  the tower hall and the homes); the window group, pilasters and corner
  turrets follow the style's rules. The ground level Y 64 is an ESTIMATE
  until a site is chosen.
