# Palespire workshops

Three work buildings to grow the Palespire town round the castle towers: a **glassmaker**, a **brewery** and a **stonemason**. They are
written in Mason, one YAML file each, as one family with three distinct
outlines, and shown together as a little street by a castle tower for scale.

Outsides first. Each building is a **villager workplace** (USER), with a job site block a villager can walk to from a door or an
open arch and a free block beside it to stand on:

| Building | Villager | Job site block |
|---|---|---|
| Glassmaker | librarian (librarians sell glass) | lectern, just inside the front door |
| Brewery | cleric | brewing stand, in line with the open doorway |
| Stonemason | mason | a stonecutter just inside each arch |

The rest of each interior stays plain (a spruce floor and ceiling, the walls
and openings, and the work items that read from outside: kilns, casks and
cauldrons, the stone yard), so it can change to other crafting and
storage: the job blocks are single `hall blocks:` lines (the lectern, the
brewing stand, the stonecutters) and easy to move or swap.

```
python -m blockrender.mason build scenes/palespire/workshops/
python -m blockrender scenes/palespire/workshops/workshop_street.py
```

| File | What it holds |
|---|---|
| `glassmaker.mason.yaml`, `brewery.mason.yaml`, `stonemason.mason.yaml` | one building each, written with the workshop hall words (`workshop hall:`, `hall opening:`, `quatrefoil:`, `wall kilns:`, `round tower:`, `stone yard:`, `gantry crane:`, `hall blocks:`; docs/tools/mason.md, "How a workshop hall is built"), every size on its line with its source |
| `glassmaker.mason.toml`, `brewery.mason.toml`, `stonemason.mason.toml` | each building's sidecar: its four pictures (cuts and labels) and its 3D files' folder and placement |
| `workshop_street.py` | the street: the three files stamped beside a castle tower, and its two pictures |

Places in the files are counted from the hall's front-left corner (x
across the front, z into the hall, negative outside it to the left and in
front), y 0 the floor course; the sidecars' labels are in the site's
frame (the hall's corner plus its `at:`).

## The family

What the three share, so they read as Palespire and as one set:

- **A compact stone hall**, 11 x 9 (USER: as small as the tower hall),
  plain stone walls on a one-course stone brick foot.
- **Walls 5 rows over the floor, the ceiling on row 5** (USER, as on the tower
  hall: 4 rows of air under a ceiling on row 5): floor blocks on y 0, walls y 1-5, a spruce ceiling on y 5
  (the loft floor), eaves on y 6. Every opening tops out at y 4.
- **A 2 x 2 stone brick pilaster on every corner**, standing 1 proud of both
  faces, from the ground to the eaves (the castle's corner pilasters, scaled).
- **A corbel table** of upside-down stone brick stairs under each eave, every
  other block, like the curtain wall's machicolation corbels.
- **Pointed openings**: a 3-wide opening runs full width to y 3 and closes in a
  head row with an upside-down stone stair each side and the middle open (the
  castle's curtain bays), in a stone brick frame. 1-wide slits and lancets
  have a stone brick lintel.
- **Deepslate brick roofs** with a 1-block overhang all round: 45 degrees
  (the tower hall's accepted pitch, USER: shallower than the theme's steep)
  or a half pitch of slabs; the gable walls are stone.
- **One or two storeys, low beside the castle**: the tallest point of the
  three is the brewery's flue at y 20; the castle tower is 54.
- Weathering as on the castle, but only in the bottom two rows (the foot and
  the first stone row).
- **Open windows**, as on the castle, except at the glassmaker: it is the one
  Palespire building with glass, to show off its work.

What sets each apart: the glassmaker's gable faces the street with coloured
glass and two smoking kiln stacks; the brewery has a round tower and a
smoking spire on its corner; the stonemason is low and long, open-fronted,
with its yard and crane.

## Glassmaker (`glassmaker.mason.yaml`)

| Line | Value | Source |
|---|---|---|
| `workshop hall:` `wide`, `deep` | 11 x 9 | ESTIMATE |
| `workshop hall:` `ridge`, `roof` | ridge front to back, 45 degrees: ridge block y 11 | ESTIMATE |
| `workshop hall:` `finials` | a deepslate brick wall post and a chain on each end of the ridge, to y 13 | ESTIMATE |
| `hall opening:` front, `at: 4 to 6` | x 4-6, full width y 1-3, pointed head y 4, stone brick ring frame; spruce door in the middle, stained glass sidelights and head | ESTIMATE |
| `hall opening:` front, `at: [2, 8]` | x 2 and 8, y 1-4: four panes of coloured glass each | ESTIMATE |
| `quatrefoil:` | a 5-cell cross of coloured glass in the gable, y 7-9 | ESTIMATE |
| `hall opening:` right, back, left | three lancets down the right side, two at the back, one on the left between the kilns | ESTIMATE |
| `hall opening:` back, `at: [5]`, `door` | a spruce door in the middle of the back | ESTIMATE |
| `wall kilns:` `at`, `wide`, `bodies` | two 3 x 3 stone brick kilns against the left wall (z 1-3 and 5-7, x -3..-1), body y 0-2, a domed shoulder of stairs on y 3 | ESTIMATE |
| `wall kilns:` `mouths` | a lit blast furnace in the middle of each outer face, y 1 (a subtle glow) | ESTIMATE |
| `wall kilns:` `stacks` | stack y 4-10: four stone brick arms (a plus in plan) round an open 1 x 1 flue that runs straight up from the campfire in the kiln body to the open top | ESTIMATE |
| `hall blocks:` furnaces | a working furnace inside behind each kiln | ESTIMATE |
| `hall blocks:` lectern | the librarian's lectern at x 4, z 5, facing the front, the free block in front of it (z 4) reached from the front door | ESTIMATE |

Glass colours (ESTIMATE, easy to change on the lines): blue, light blue,
red, yellow and purple in the portal; green, yellow, red and blue up the
front lancets; orange, magenta, light blue and yellow down the sides; an
orange, blue, yellow and red quatrefoil. Six of these colours were added to
the library for this building (red, orange, green, blue, light blue,
magenta). 746 blocks; 15 x 14 x 11 with the kilns and overhangs.

## Brewery (`brewery.mason.yaml`)

| Line | Value | Source |
|---|---|---|
| `workshop hall:` `wide`, `deep` | 11 x 9 | ESTIMATE |
| `workshop hall:` `ridge`, `roof` | ridge along the street, 45 degrees: ridge block y 10 | ESTIMATE |
| `hall opening:` front, `at: 6 to 8`, `step` | x 6-8, pointed, open (no door: the use is open), stone brick ring frame, a stone brick step | ESTIMATE |
| `hall opening:` right and back | two slits in the right gable, three at the back with a goods door, y 2-4, open | ESTIMATE |
| `round tower:` `across`, `centred at` | round, 7 across (rows 3-5-7-7-7-5-3), centred on the hall's front-left corner block, so it stands 3 out of the front and the side | ESTIMATE |
| `round tower:` `walls` | walls y 0-11: two storeys (USER), one row over the hall's ridge | USER / ESTIMATE |
| `round tower:` `upper floor` | upper floor blocks on y 5, level with the hall's ceiling: 5 rows of air above | ESTIMATE |
| `round tower:` `opening` | the tower opens into the hall through its wall block on the diagonal: 3 tall on the ground floor, 2 into the loft | ESTIMATE |
| `round tower:` `slits` | an open slit on each storey toward the street and the side | ESTIMATE |
| `round tower:` (its top row) | a ring of upside-down stone brick stairs one out on the top wall row: the stepped corbel under the spire's eave | ESTIMATE |
| `round tower:` `spire radii` | round cone of deepslate brick stairs and blocks, row radii 4.5, 3.8, 3.2, 2.6, 2.0, 1.5, 1.0 (y 12-18), the castle's spire rule; it overhangs the walls by 1 | ESTIMATE |
| `round tower:` `flue` | a stone brick flue on the cone's top row, y 19-20: four arms round an open 1 x 1 shaft; the campfire sits in the middle of the top row (y 18), walled in by its stairs and the cone below, straight under the shaft | ESTIMATE |
| `hall blocks:` outside | three barrels lying and one standing right of the doorway, a water cauldron left of it | ESTIMATE |
| `hall blocks:` inside | the brewing stand between two water cauldrons in line with the doorway; casks along the back wall | ESTIMATE |

965 blocks; 16 x 21 x 14. No stairs or ladders yet: how the tower and loft
are reached waits on what the rooms are for.

## Stonemason (`stonemason.mason.yaml`)

| Line | Value | Source |
|---|---|---|
| `workshop hall:` `wide`, `deep` | 11 x 9 | ESTIMATE |
| `workshop hall:` `ridge`, `roof` | ridge along the street, a half pitch: a stair lip, then slabs rising half a block a cell, ridge at y 8.5, the lowest of the three | ESTIMATE |
| `hall opening:` front, `at: 2 to 4` and `6 to 8`, `step` | two pointed arches x 2-4 and 6-8 on a middle pier (x 5): the open work bay, each with a stone brick step | ESTIMATE |
| `hall opening:` left, right and back | two slits in each gable, two at the back either side of a door | ESTIMATE |
| `hall blocks:` | a stonecutter just inside each arch; a few blocks being worked inside | ESTIMATE |
| `stone yard:` `across`, `back` | a 9 x 10 yard on gravel to the right (x 12-20, z -1..8) | ESTIMATE |
| `stone yard:` `wall` | a 1-high stone brick wall on its right and back, open to the street | ESTIMATE |
| `blocks:` (the yard's stock) | stacks of stone, stone bricks, cobblestone, cobbled deepslate and smooth stone, partly cut stone brick slabs, stone stairs and a polished deepslate slab | ESTIMATE |
| `gantry crane:` `across`, `posts`, `beam` | a spruce gantry: two log posts at z 1 and 7 on x 16, y 0-6, a log beam along z on y 7, upside-down spruce stair knee braces | ESTIMATE |
| `gantry crane:` `hoist` | a chain from the middle of the beam (y 3-6) holding a block of stone bricks at y 2 | ESTIMATE |

646 blocks without the gravel (736 with it); 22 x 10 x 11 with the yard.

## The street (`workshop_street.py`)

A castle tower (`../castle/tower.mason.yaml`, 11 x 11, 54 tall) at the left
end, then the glassmaker, the brewery and the stonemason, each (the tower too) stamped from
its Mason file without its site's grass, fronts on z 0,
`STREET_GAP` = 4 blocks of grass between neighbours (ESTIMATE), along a
3-wide dirt path (`PATH_Z` z -8..-6, ESTIMATE) with a spur to each front
door.

## Decisions and open points

- All sizes, colours and placements are ESTIMATE; the only user
  numbers are the wall height (5 rows with the ceiling on row 5) and the
  2-storey tower, both from the tower hall.
- The campfire smoke in the renders is drawn, not exported. The campfires
  are exported lit, each under an open 1 x 1 flue that runs straight up to
  the sky (the kiln stacks and the brewery flue are four stone brick arms
  round the shaft), so the smoke rises in game without relying on it
  passing through blocks. Each campfire is walled in on four sides and
  below (in the kiln body, in the spire's top row), out of reach, so nobody
  walks on it; only the open flue top leads to it.
- The brewery's doorway is left open (no door) so the brewing stand and
  cauldrons show; a door can go in once the use is settled.
- The kilns face outward (their lit mouths on the left side), so the glow
  reads from the street; the furnaces inside are the glassmaker's working
  blocks.
- The brewery tower has no stairs or ladder and the halls' lofts have no
  way up yet; left for the interior decision.
- The test walks a villager in from the street (a flood fill over 2-tall
  free cells, doors passable) and checks each job block has a reachable
  free block beside it.
- Each building's pictures are its sidecar's cuts, drawn by Mason's
  `build` (its standard iso camera and style, the titles from the cuts);
  the street keeps its own camera, notes and sky shading.
- The 3D files leave out the site's grass; their placement offset takes
  the hall's front-left corner to X 0, Z 0 at Y 64 (no site chosen yet).
- The 3D viewers were exported but not screenshotted in a headless browser
  (Playwright isn't installed here).
