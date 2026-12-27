# Ward 1 front wall: texture and depth mockups (proposal)

Derek built ward 1's front curtain in game, close to the greymantle stone wall rail
curtain (`buttressed_wallrail`), with his own tall corner tower. He finds it boring. In game
the stone bricks blend smoothly, and the black block outlines in our renders had made
plain brick look busier than it is. These mockups are drawn **without block outlines**,
with soft edge shading in place of Minecraft's smooth lighting, and all from one viewpoint
so they compare fairly. Everything here except (a) is a **proposal**. Ward 1's ward file
(`scenes/greymantle/wards/v10_ward.json`) and the greymantle curtain are not changed.

```
python -m blockrender scenes/jarngard/wall_texture/wall_texture_scene.py
```

| Image | What it shows |
|---|---|
| `wall_texture_a_as_built.png` | (a) As built, approximating the screenshot |
| `wall_texture_b_texture.png` | (b) The block mix alone, on the wall as built |
| `wall_texture_c_fortress.png` | (c) Fortress: built-out flat arches, string course, arrow slits, block mix, corbelled and crenellated tower top |
| `wall_texture_d_gothic.png` | (d) Gothic: twin pointed lancets per bay, a banner per bay, block mix, tower with an overhang and a deepslate spire with purple glass |
| `wall_texture_compare.png` | (a) to (d) side by side at one scale |
| `wall_texture_c_bay.png`, `wall_texture_d_bay.png` | One bay of (c) and (d), labelled block by block |

## The wall it starts from

Every mockup starts from ward 1's own blocks: the ring is built from the ward file by the
greymantle castlekit and cropped to the free front run between the north-west corner
tower and the gatehouse (world X 2644..2673), as
`scenes/greymantle/curtain_wallrail_section.py` does. Then the mockup's blocks are added.

Wall numbers (CODE: `styles/greymantle.json` and `castlekit/forms/curtain_walk.py`):

- The wall is 4 thick and solid from the ground to the walk. You stand on the walk at g + 6.
- The parapet is corbelled 1 out on upside-down stairs at row 5 (walk - 1), with a second
  tier of corbels ("teeth") on every other column at row 4. So the walk is 3 wide (face rows
  d 0..2) with the inner railing on d 3.
- Buttresses stand under the lantern posts every 10 (world X 2650, 2660, 2670). They are 1
  out up to the corbel row and 2 out at the foot, so a bay is 9 blocks clear.
- From the tower end, the bays are: 6 wide (X 2644..2649), 9, 9, and 3 against the gatehouse.

## Do the ideas fit the standing wall?

- **Arches, string course, banners (c, d):** yes, with nothing taken down. The arches are
  built at d -1, in front of the existing face and flush with the buttress faces, on row 4
  (they replace the corbel teeth there) with stair springers on row 3. The string course
  swaps the row 5 corbel stairs and post corbels for deepslate brick ones. The walk, the
  rail and the posts stay as they are.
- **Arrow slits (c):** 1 x 3 on rows 1..3, cleared 2 deep (d 0..1). That leaves 2 rows of wall
  behind them. Rows 4..5, which carry the walk, are untouched.
- **Deep lancets (d):** the face row (d 0) is cleared inside each lancet, rows 1..3. That
  leaves the wall 3 thick there, and rows 4..5 under the walk are untouched. Without that
  step (`LANCET_CARVE = False`) the lancets are 1 deep, and nothing is cleared from the wall.
- **Height is the limit.** Only rows 1..4 sit between the plinth and the parapet corbels, so
  every arch is low: a flat arch over 9 blocks, or two 4-wide pointed lancets.
- **Texture (b):** this means swapping blocks in place. Derek's holes and recesses are
  filled back in (c) and (d), so they don't fight the new features.

## Sources

USER = stated by Derek. COUNT = counted from his screenshot (Dec 2026). CODE = read from
the ward and style data. ESTIMATE / PROPOSAL = made here. Every constant at the top of
`wall_texture_scene.py` carries its source. Still estimates:

- **Corner tower** (ESTIMATE): plain stone bricks on the design's 8 x 8 footprint, body 16
  high (about twice the wall's height to its rail top in the screenshot), a 2 x 2 pillar 4
  high on each corner (the "two-prong" top), and a polished andesite base course. Please
  count its height, width and prong size.
- **Derek's experiment** (COUNT, approximate): 1 x 1 recesses 1 deep on every other column
  (between the corbel teeth) just above the cobblestone, drawn on row 2. On row 1 the
  design's plinth stair would hide them, so Derek's wall may not have that plinth. Also 1 x 1
  holes on row 3 under the teeth, in the bay next to the gatehouse only.
- **Wall height:** drawn to the design (walk at g + 6). The screenshot hints that the face
  may be a row taller. Please count the rows from the ground to the walk.
- The style's cracked and mossy weathering mix is left out of every mockup, because the
  wall is plain stone bricks in game.

## View

The library has orthographic cameras only, with no perspective. The views use the
lowest-angle axonometric view that still reads: 9 degrees down, turned 20 degrees toward
the east so the tower's east side shows, as in the screenshot. They are drawn with
`Style(outline=1.0, silhouette=1.0)` (no outlines), edge shading (`ao`) and sky-light
darkening (`sky`, from full sky down), so a 1-deep hole or the face under an arch reads
darker. That approximates Minecraft's smooth lighting. It is not a real shadow.
