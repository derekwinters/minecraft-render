# Getting started

This guide writes a small Mason file in YAML, builds it, then grows it
one step at a time. YAML is Mason's default form; everything here also
works in Mason's line form (`*.mason`), which reads the same, and a short
Mason phrase is a fine YAML value where it reads better than a mapping.
The [language reference](../tools/mason.md) has every word in full.

Mason needs only the library's dependencies (Python 3, Pillow, numpy).
Run the commands from the repository's root:

```
pip install -r requirements.txt
```

## 1. Write your first file

Make a file named `house.mason.yaml`. The name must end in `.mason.yaml`
(or `.mason.yml`), so Mason reads it as YAML:

```yaml
# house.mason.yaml: my first Mason building
site: 1x1 chunks                     # a plot 16 x 16 blocks, of grass
yard: grass, dirt path to the door

buildings:
  - name: house
    box: {wide: 7, deep: 5, tall: 4} # size in blocks; tall: one storey
    walls: stone bricks
    door: {wall: front, block: oak}
    windows: {per wall: 2, block: glass panes}
    roof: {style: gable, block: oak}
```

- The words said once for the whole plot go at the top: `site`, `yard`,
  `theme`, `swap`.
- `buildings:` is a list, one entry per building, each starting `- `.
  Every other word goes on a building.
- Each key is one of Mason's [words](../tools/mason.md#words). A few words
  (`box`, `at`, `door`, `windows`, `roof`, `walls`, `storeys`) take a short
  `{ }` mapping of named parts. Every word also takes plain text, so
  `roof: gable, oak` is the same as `roof: {style: gable, block: oak}`.
- Blocks are written the way the game names them, in plain words:
  `stone bricks`, `oak planks`. A wood alone means its planks (`oak`).
- `#` starts a note that Mason ignores.

With no `at:`, the house stands in the middle of the plot.

## 2. Build it

One command builds everything for a file, with no script of its own:

```
python -m blockrender.mason build house.mason.yaml
```

It writes, under `out/`:

| File | What |
|---|---|
| `house_iso.png` | the labelled isometric view; each label a caption of a part, made from its line |
| `house_front.png` | the front elevation with block rulers |
| `house_rear.png`, `house_section.png` | from behind, and a cut through the middle, when there is something to see there |
| `house_3d/house_viewer.html` | the layer-by-layer 3D viewer, to open in a browser |
| `house_3d/house.litematic`, `house_3d/house.nbt` | a Litematica schematic and a structure-block file, to build it in game |
| `house_3d/house_placement.txt` | the corner to paste at |

Useful options:

| Option | What |
|---|---|
| `--out DIR` | write somewhere other than `out/` |
| `--views all` | add the close-ups (plan from above, inside, arches, ...); `--views iso,front` draws only those |
| `--no-exports` | pictures only: no viewer or schematics |
| `--list` | print what it would write, and stop |
| `--force` | draw every output again, even unchanged ones |
| `--jobs N` | how many pictures to draw at once (default: one per core) |

`build` also takes a folder, and builds every Mason file in it.

Mason checks the whole file before it builds anything. A mistake is one
line with the file, line and column, the building, the key, and what you
probably meant:

```
error: house.mason.yaml:10:5: in the house, 'windwos:': unknown key 'windwos'. Did you mean 'windows'? A building's keys: box, ...
1 mistake(s) in 1 file(s); nothing was built
```

## 3. Add a second building

A second building is a second entry in the list, with a `name:`. It
stands either by a corner of the plot or against another building, so
you never work out a position by hand:

```yaml
site: 1x1 chunks
yard: grass, dirt path to the door

buildings:
  - name: house
    at: {left: 6, front: 6}          # its front-left corner, from the plot's
    box: {wide: 7, deep: 5, tall: 4}
    walls: stone bricks
    door: {wall: front, block: oak}
    windows: {per wall: 2, block: glass panes}
    roof: {style: gable, block: oak}

  - name: shed
    at: back left                    # a corner of the plot
    box: {wide: 3, deep: 2, tall: 3}
    walls: spruce
    door: {wall: front, block: spruce}
    roof: {style: shed, block: spruce}

  - name: room
    at: {against: house, wall: back right}   # against the house's back wall, at its right
    box: {wide: 5, deep: 3, tall: 3}
    walls: cobblestone
    windows: {per wall: 1, block: glass panes}
    roof: shed, dark oak, high at the front
    open to: house                   # the wall between them is open inside
```

- `at: back left` (or `{corner: back left}`) puts a building in a corner
  of the plot.
- `at: {against: house, wall: back right}` stands it against another
  building, sharing its wall; `{over: house, wall: back right}` stands
  it over the house as a storey on top, at that corner.
- `at: {left: 6, front: 6}` places it by blocks from the plot's
  front-left corner.
- The entry named `house`, or the one with no `name:`, is the house.
  Any building can be named after `against:`.

Step 83 of the language ladder builds the same three buildings, with a
raised floor and log corners added:

[![Step 83: the house, a shed in the back left corner and a room against the house](../styles/examples/mason-step83-open-to-the-house/mason_step83_open_to_the_house_iso.webp){ loading=lazy .no-lightbox }](../styles/examples/mason-step83-open-to-the-house/index.md)

## 4. Change materials with a theme and `swap`

A theme says once what each part is made of, so a file can say only
what the building is. With `theme: greymantle` the walls are weathered
stone bricks on a cobblestone foot, the corners dark oak logs and the
roof steep deepslate tiles, all without a block in the file:

```yaml
theme: greymantle
site: 1x1 chunks

buildings:
  - name: house
    box: {wide: 7, deep: 5, tall: 4}
    door: {wall: front}
    windows: {per wall: 2}
    roof: {style: gable}
```

A block the building names itself wins over the theme's, part by part:
`roof: {style: gable, block: oak}` is an oak roof on a greymantle house.
The greymantle theme's roofs are `pitch steep`; a building's own
`pitch` wins too. `pitch` takes `low` (a block up for every two in,
slabs then full blocks), `normal` (the default, all stairs) or `steep`
(two up for every one): `roof: {style: gable, block: oak, pitch: normal}`
is a plain 45-degree oak gable on a greymantle house (step 137, the
three pitches side by side):

[![The same spruce gable at pitch steep, normal and low](../styles/examples/mason-step137-roof-pitch/mason_step137_roof_pitch_front.webp){ loading=lazy .no-lightbox }](../styles/examples/mason-step137-roof-pitch/index.md)

`swap:` changes one block for another everywhere the build uses it,
and everything made of it goes with it (the stairs and slabs of a roof,
a door, fences, panes):

```yaml
theme: timber
swap: {calcite: quartz, spruce: dark oak}
site: 1x1 chunks

buildings:
  - name: house
    box: {wide: 7, deep: 5, tall: 4}
    storeys: 2
    door: {wall: front}
    windows: {per wall: 2}
    roof: {style: gable}
```

That is the timber theme's house with quartz walls in place of calcite
plaster, and dark oak in place of spruce (theme step 5, here beside the
plain timber house):

[![The timber house (left) and the same house with calcite swapped for quartz and spruce for dark oak (right)](../styles/examples/mason-theme05-swap/mason_theme05_swap_pair.webp){ loading=lazy .no-lightbox }](../styles/examples/mason-theme05-swap/index.md)

`swap:` also takes a list, `swap: [white concrete with pale oak]`. To try
a swap without editing the file, `render` draws one unlabelled view:

```
python -m blockrender.mason render house.mason.yaml --swap "white concrete=quartz"
```

The themes Mason has are `plain` (the default), `timber`, and the
styles' own, such as `greymantle` and `palespire`. More in
[Themes](../tools/mason.md#themes) and
[Swapping a material](../tools/mason.md#swapping-a-material).

## 5. Look up a word's keys

`keys` lists the YAML keys a word takes, and how each is written in YAML
and on a Mason line:

```
python -m blockrender.mason keys door
```

```
door:  like door: {wide: 2, move: ...}
  wide: 'wide: 2' (on a Mason line, '{n} wide')
  move: 'move: ...' (on a Mason line, '{t} of the middle')
  arched: 'arched: yes or no' (on a Mason line, 'arched')
  wall: 'wall: front' (on a Mason line, '{p}')
  block: 'block: stone bricks' (on a Mason line, '{b}')
  also read: corner (= wall), material (= block), place (= wall), side (= wall), where (= wall), width (= wide)
```

`python -m blockrender.mason keys` with no word lists every word's
mapping, one line each; `keys tower roof` shows several at once.

## Next

- Copy from a real building: the [examples](examples.md) list the
  greymantle buildings written in YAML.
- Every word, with what it builds: the
  [language reference](../tools/mason.md#words).
- To put a building on this site, list its file in its style's
  `style.toml` as a scene ([Style manifest](../tools/style-manifest.md)).
