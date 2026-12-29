# Tall tower house

A design in the greymantle style: a four-storey stone tower house with a garret
under a steep crow-stepped slate roof, three turrets corbelled out of its corners
and a chimney stack over the right wall, on one 16 x 16 plot (ward 1, plot (2, 2)).
Inside, a switchback stair climbs the back of the tower from the ground floor to
the garret, and every floor is furnished. It is written in Mason,
`tall_tower_house.mason.yaml`, with its pictures and 3D files described in
`tall_tower_house.mason.toml`. Ward 1 (`wards/v10_ward.json`, key `mason`)
stamps the same file onto its plot. `tower_workshop.mason.yaml` draws the floor 2
workshop on its own (below).

    python -m blockrender.mason build scenes/greymantle/tall-tower-house/tall_tower_house.mason.yaml
    python -m blockrender.mason build scenes/greymantle/tall-tower-house/tower_workshop.mason.yaml

## Frame

The file's frame is the plot's own: x from the plot's left edge, z into it from
its front edge, y 0 the walking level. The door is in the middle of the front.
The pictures are drawn in this frame, so left and right are the file's, seen from
the front. The 3D files are in world coordinates (`out/tall_spec_3d/tall.*`; the
tower's box X 2674..2685, Y 91..127, Z -191..-178).

## Size

- Tower 8 x 10 (x 4..11, z 3..12), interior 6 x 8, 4 storeys of 6 rows on floors
  2 thick (walking levels y 0, 6, 12, 18, the garret 24); the wall head at y 23, the
  crown its top 2 rows in polished diorite over a deepslate-brick corbel course,
  the ridge at y 32.
- The ground storey has its own floor (USER): stone under smooth stone over the
  whole interior, its top at the walking level.
- Turrets 3 x 3 at the front-left, front-right and back-left corners, 6 rows from 3
  under the wall head, under slate spires with oak fence finials.
- The chimney stack 2 wide over the right wall's middle (z 7..8), stone-brick slab
  caps, a lit campfire in its flue inside a ring of open pale oak trapdoors.
- Long and short polished diorite quoins, 3 rows each; windows 2 tall from row 1 on
  the upper storeys, slits on the ground storey, garret windows in the gables; the
  2-wide dark oak door under a chiseled lintel with a torch each side; 2 red
  banners on the front.

## Stair (switchback)

No turning treads (USER): wherever the stair changes direction there is a flat
landing. The stair is a closed loop of 10 cells, 2 lanes of 5 along the back of the
tower (interior rows 6 and 7 from the front, cells 1..5 from the left), one lap per
storey:

- From the floor landing at the left end, 3 polished andesite treads up to the
  right along the inner lane; a flat 2-cell half-landing of polished andesite
  across the right end at floor +3; 3 treads back to the left along the back-wall
  lane, the top one set in the next floor, flush with it (USER: 3 stairs up one way,
  3 up the other). The floor landing then turns flat into the next flight.
- 6 treads per storey, 24 in all, every one in a straight run facing the way it is
  walked; 16 changes of direction, all on flat landings; 2 or more clear rows over
  every tread and landing.
- A 5-cell opening in each floor, floors 2 solid everywhere else; guard rails
  round the opening, stone-brick wall on the ground floor and spruce fence above.
- In world coordinates the stair fills X 2678..2682, Z -182..-181.

## Rooms (furniture)

The room plan is settled (USER, Dec 2026). Furniture only: walls, windows, door,
floors, stair and rails are the shell's; nothing stands on a stair, landing or
opening cell, on the way off a landing or in front of a window. The shell has no
chimney breast inside, so each fireplace is a campfire against the right wall under
a hood of upside-down stone-brick stairs. Interior cells count from the inside of
the front-left corner.

| floor | room | pieces |
|---|---|---|
| +0 | Store | cask rack of barrels on their side, 2 high, on the right; upright barrels front left; a double chest; hay; a lantern |
| +6 | Hall | long spruce table with benches and the lord's seat at its head, candles; red runner; sideboard (barrel and chest); fireplace of 2 campfires; 2 lanterns |
| +12 | The main bedroom | red bed, night stands with candles, banner, clothes chest, rug, desk and lectern, fireplace; the wardrobe on the right wall with open trapdoor doors |
| +18 | Personal storage | stacked double chests (one on the front wall) with item frames, barrels, a shulker shelf, the ender chest, the crafting table; barrels in the nooks under the turret corbels |
| +24 | Garret | 3 blue bunks, heads to the left eave; hay; 2 chests; a lantern under the ridge |

The 6 item frames are entities: the 3D files list them to place by hand.

## Floor 2 workshop

The in-game tower's floor 2 is a 6 x 6 workshop (USER). `tower_workshop.mason.yaml`
draws that room alone, from an in-game screenshot: stone-brick floor, walls and
ceiling, 4 clear rows (ESTIMATE), two 1 x 2 glass-pane windows with a torch pair
between them on the far wall and on the right wall (COUNT), diorite columns at the
far corners (COUNT), and the stair up and down at the front, its opening at the far
left of the stair wall (USER: "the stairs open all the way left, not in the
middle"; seen from inside, facing the windows). The furnishing is a storage wall
with a rug: a 12-barrel cask wall in a spruce frame with item-frame labels,
starting one block in from the stair wall so the way in stays clear, double chests
with potted flowers and candles, a station bench (anvil, smithing table, loom,
crafting table), corner bookshelves, a 4 x 4 blue-bordered, white-centred rug with
a runner to the stair, red and blue banners and two hanging lanterns. All blocks
are easy survival blocks.

| Block | In the room | New to get |
|---|---|---|
| blue carpet | 14 | 14 |
| barrel | 12 | 12 |
| spruce log | 8 | 8 |
| chest | 4 | 1 |
| item frame | 4 | 4 |
| white carpet | 4 | 4 |
| candle | 3 | 3 |
| bookshelf | 2 | 2 |
| flower pot | 2 | 2 |
| lantern | 2 | 2 |
| anvil | 1 | 0 |
| armour stand | 1 | 1 |
| blue banner | 1 | 1 |
| crafting table | 1 | 0 |
| loom | 1 | 0 |
| red banner | 1 | 1 |
| smithing table | 1 | 0 |

"New to get" leaves out what is already in the room (3 chests, anvil, smithing
table, loom, crafting table): 55 blocks. The two far-wall torches come down (the
banners take their place) and the two right-wall torches stay. Banners, flower pots,
item frames and the armour stand count as one item each; each flower pot holds one
flower.

## Tests

`tests/test_mason_tall_tower_house.py`: the shell, the chimney fire, the stair
(`interiors.check_stair` with flat turns), the rooms, the ward stamp (the ward's
blocks for the tower are the file's, moved onto plot (2, 2)) and the workshop.
