# Mason: the build language

Mason describes a simple structure in a short YAML file, without Python
(or, the other form, in a few plain Mason lines). It is being grown one
feature at a time: each step adds one thing, then
the language is reread and simplified before the next step. The steps are
in `scenes/examples/mason/`, and the [Language log](#language-log) below
says what each step added and what each refinement changed.

To try a building without installing anything, open the
[live editor](../mason/editor.md): it checks Mason as you type,
underlines mistakes and shows the building in 3D, in the browser.

## Start here: a file in YAML

The easiest way to write a Mason file is its YAML form, a file named
`*.mason.yaml`: the things said once for the whole plot at the top, then
`buildings:`, a list with one entry per building, each saying its size,
where it stands, and its walls, door, windows and roof. Adding a building
is adding an entry; a second building with other sizes goes in another
corner by its own `at:`.

```yaml
# house.mason.yaml: a house, a shed and a belfry on one plot
theme: greymantle                    # what each part is made of when the file doesn't say
site: 2x1 chunks                     # a plot 32 wide, 16 deep, of grass
yard: grass, dirt path to the door

buildings:
  - name: house                      # the house: the building others stand against
    at: {left: 4, front: 5}          # its front-left corner, from the plot's
    box: {wide: 7, deep: 5, tall: 4} # the size in blocks; tall is one storey's walls
    storeys: 2
    walls: {block: stone bricks, foot: cobblestone}
    door: {wall: front, block: oak}
    windows: {per wall: 2, tall: 2, block: glass panes}
    roof: {style: gable, block: oak}
    chimney: back right, bricks      # any word also takes its line's text

  - name: shed
    at: back left                    # a corner of the plot
    box: {wide: 3, deep: 2, tall: 3}
    walls: spruce
    door: {wall: front, block: spruce}
    roof: {style: shed, block: spruce}

  - name: belfry
    at: {corner: front right}
    box: {wide: 7, deep: 7, tall: 4}
    plan: octagon
    storeys: 3
    roof: {style: spire, block: deepslate tiles, stages: [3, 3, 3, 3]}
```

Each key is one of Mason's [words](#words), so the table below is the
reference for both forms. A few words (`box`, `at`, `door`, `windows`,
`roof`, `walls`, `storeys`) take a short `{ }` mapping of named parts;
every word also takes the plain text of its line, a short Mason phrase,
so anything the mapping has no key for is still sayable (`chimney: back
right, bricks`). Use whichever reads better: a phrase is often the
clearer value for a word of one or two parts, and for furniture and
other things placed by the block (`- barrel, 5 from left, 0 from front`
reads more easily than the same barrel as a six-line mapping).
In Python, `compile_file('house.mason.yaml')` (from `blockrender.mason`)
builds it and its `.world` renders as any scene's does, as the greymantle
`*_mason.py` scripts do; see also [Seeing a file](#seeing-a-file).

YAML is the default form: every step of the ladder
(`scenes/examples/mason/`) and every greymantle module is a
`.mason.yaml` file. The same file can also be written as Mason lines
(`house.mason`), one word a line, the other buildings' lines starting
with their names (`shed box: 3 wide, 2 deep, 3 tall`); it reads the same
and builds exactly the same blocks, and `python -m blockrender.mason
to-mason house.mason.yaml` and `to-yaml house.mason` turn one into the
other (see [Mason lines: the other form](#mason-lines-the-other-form)).
To copy from, the greymantle modules
`tall-tower-house/tall_tower_house.mason.yaml`,
`bank/bank_small.mason.yaml`, `watch-tower/watch_tower.mason.yaml` and
`farmhouse_ranch/cottage.mason.yaml` note the Python sources on each
line, and the wayside chapel, `chapel/chapel.mason.yaml`, and the bakery,
`bakery/bakery.mason.yaml`, were written in YAML from the start.
`python -m blockrender.mason keys tower` lists every key of a word's
mapping and how each is written. More on the YAML form: [The YAML form: a
list of buildings](#the-yaml-form-a-list-of-buildings).

## The YAML form: a list of buildings

A file named `*.mason.yaml` (or `*.mason.yml`) is read as Mason's YAML
form: the same words and meanings, written as a list of buildings, each
with its size, place, walls, door, windows and roof. It builds exactly the
blocks the same file in Mason lines builds. Here is step 83 both ways,
the line form on the right:

<table>
<tr><th>YAML form (<code>step83_open_to_the_house.mason.yaml</code>)</th><th>Mason lines (<code>to-mason</code> writes them from it)</th></tr>
<tr><td>

```yaml
site: 1x1 chunks
yard: grass, dirt path to the door, gravel lane 2 wide, oak fence, gate

buildings:
  - name: house
    at: {left: 6, front: 6}
    box: {wide: 7, deep: 5, tall: 4}
    foundation: {type: raised, height: 1, block: cobblestone}
    walls: stone bricks
    corners: oak logs
    door: {wall: front, block: oak}
    windows: {per wall: 2, block: glass panes}
    roof: {style: gable, block: oak}

  - name: shed
    box: {wide: 3, deep: 2, tall: 3}
    at: back left
    walls: spruce
    door: {wall: front, block: spruce}
    roof: {style: shed, block: spruce}

  - name: room
    box: {wide: 5, deep: 3, tall: 3}
    at: {against: house, wall: back right}
    foundation: {type: raised, height: 1, block: cobblestone}
    walls: cobblestone
    corners: oak logs
    windows: {per wall: 1, block: glass panes}
    roof: shed, dark oak, high at the front
    open to: house
```

</td><td>

```
site: 1x1 chunks
at: 6 from left, 6 from front
box: 7 wide, 5 deep, 4 tall
foundation: raised, 1 high, cobblestone
walls: stone bricks
corners: oak logs
door: front, oak
windows: 2 per wall, glass panes
roof: gable, oak
yard: grass, dirt path to the door, gravel lane 2 wide, oak fence, gate
shed box: 3 wide, 2 deep, 3 tall
shed at: back left
shed walls: spruce
shed door: front, spruce
shed roof: shed, spruce
room box: 5 wide, 3 deep, 3 tall
room at: against the house, back right
room foundation: raised, 1 high, cobblestone
room walls: cobblestone
room corners: oak logs
room windows: 1 per wall, glass panes
room roof: shed, dark oak, high at the front
room open to: house
```

</td></tr>
</table>

- The words said once for the whole site go at the top: `theme`, `swap`, `site`,
  `ground`, `yard`, and the yard's `plots`, `pens`, `paths`, `fountain`,
  `stores`, `lantern posts` and `dock`. Every other word goes on a building.
- `buildings:` is the list, one entry per building, each starting `- `.
  The entry with no `name:`, or `name: house`, is the house (the one other
  buildings stand `against`); each other entry is a second building, as
  the lines that start with its name are in Mason (`name: shed` is the
  `shed ...:` lines). A building's place in the list is the order it is
  read in; where it stands is its `at:`.
- Each key is a Mason word, and its value is the text after the word's
  colon on a Mason line, so every word works: `roof: gable, oak, pitch steep`.
  A word's other names work too (`doors:`, `stories:`), and `_` may stand
  for a space (`open_to:`).
- Every word with parts also takes a mapping of them, one key a part, in
  the order the line says them: the same line, structured. A key is the
  part's own Mason words (`per wall`, `tall`, `belfry sills`, `topped
  with`) and its value the rest of the part: a number (`tall: 2` is `2
  tall`), a block or other words (`coping: polished diorite` is `polished
  diorite coping`), `yes` or `no` for a mark (`arched: no` is `not
  arched`), a list for numbers or blocks in turn (`front: [3, 8]` is
  `front at 3 and 8`, `topped with: [iron blocks, beacons]` is `topped
  with iron blocks then beacons`), and a short mapping for a part with
  two numbers (`belfry: {wide: 2, tall: 8}` is `belfry openings 2 wide by
  8 tall`). A path's routes are a list, each its `start` and the legs
  `then` after it:

  ```yaml
  paths:
    wide: 5
    block: polished andesite
    routes:
      - start: {left: 22, front: 36}
        then: [10 to the right, rising 3, 6 to the back right]
      - across: 14
  buildings:
    - box: {wide: 24, deep: 24, tall: 10}
      windows:
        tall: 2
        front: none
        left: [3]
        front upstairs: 1
      roof:
        style: flat
        block: stone bricks
        parapet: yes
        crenellated: yes
        spire: yes
        drum: 14
        belfry: {wide: 2, tall: 8}
        belfry sills: polished diorite
        stages: {count: 4, rows: 3}
        topped with: [iron blocks, beacons]
  ```

  The mapping is read as the very Mason line it lists (`roof: flat, stone
  bricks, parapet, crenellated, spire, drum 14 tall, ...`), so it builds
  and labels as that line does. The keys of every word are in
  `blockrender/mason/yaml_parts.py` (`PARTS`), and `python -m
  blockrender.mason keys` lists them (`keys tower door`: every key of
  those words, with how each is written in YAML and on a Mason line); a
  key a word doesn't have is a mistake, with the nearest key it does. A
  few keys people guess are read as the key meant, when the word has no
  key of that name itself (`ALIASES`): `width`, `depth` and `height` are
  `wide`, `deep` and `tall`; `side`, `place` and `where` are a door's,
  patio's, wing's or balcony's `wall`, and `side`, `place`, `corner` and
  `wall` a tower's or chimney's `where`; `material` is `block`. `trim:
  {block: polished diorite}` is `trim: polished diorite`. The older short mappings
  below still read:

  | Word | Mapping | Same as |
  |---|---|---|
  | `box` | `{wide: 7, deep: 5, tall: 4}` | `7 wide, 5 deep, 4 tall` |
  | `at` | `{left: 2, front: 3}`, `{corner: back right}`, `{against: house, wall: back right}`, `{over: house, wall: back right}` | `2 from left, 3 from front`, `back right`, `against the house, back right`, `over the house, back right` |
  | `door` | `{wall: front, block: oak, wide: 2, move: 1 left, arched: yes}` | `front, oak, 2 wide, 1 left of the middle, arched` |
  | `windows` | `{per wall: 2, tall: 2, wide: 1, block: glass panes, arched: yes}` | `2 per wall, 2 tall, 1 wide, glass panes, arched` |
  | `windows` | `{front: [3, 8], back: [5], each side: 1, tall: 2, up: 2}` | `2 tall, 2 up, front at 3 and 8, back at 5, 1 on each side` |
  | `windows` | `{between the columns: yes, front rows: [1, 9], back: [6, 9], back rows: [9], towers: [15, 21, 26], slits: yes}` | `between the columns at rows 1 and 9, back at 6 and 9 at rows 9, slits in the towers at rows 15, 21 and 26` |
  | `windows` | `slits:` a mapping on its own lines under it, `front: [4, 8, 15, 19]`, `rows: [6, 12, 18]`, `tall: 3`, `open: yes` (or a list of them, `- front: [...]`) | `open slits 3 tall in the front at 4, 8, 15 and 19 at rows 6, 12 and 18` |
  | `roof` | `{style: gable, block: oak, ridge: front to back, pitch: steep, flush: yes}` | `gable, oak, ridge front to back, pitch steep, flush` |
  | `roof` | `{style: spire, block: deepslate tiles, stages: [1, 2, 3], first: 1 out, chamfers: [4, 3, 3], solid: yes}` | `spire, deepslate tiles, solid, in stages of 1, 2 and 3 rows, the first 1 out, chamfers 4, 3 and 3` |
  | `roof` | `{style: spire, topped with: [polished diorite, amethyst block]}` | `spire, topped with polished diorite then amethyst block` |
  | `roof` | `stages:` a list of `- {rows: 1, out: 1, chamfer: 4}`, `- {rows: 3, in: 2}` | `in stages of 1 and 3 rows, the first 1 out, stepping in 2` (each chamfer, when one is said, on every stage) |
  | `walls` | `{block: stone bricks, foot: cobblestone, upstairs: spruce, weathered: no}` | `stone bricks, cobblestone at the foot, spruce upstairs, not weathered` |
  | `storeys` | `{count: 6, set back: 2 every 2 storeys}` | `6, set back 2 every 2 storeys` |
  | `frontispiece` | `{wide: 12, tall: 14, out: flush, band: deepslate bricks, parapet: yes, crenellated: yes, coping: polished diorite, towers: 3 wide by 20 tall, tower band: polished diorite, slits: [6, 12], slits tall: 3}` | `12 wide, 14 tall, flush, deepslate bricks band, parapet, crenellated, polished diorite coping, towers 3 wide by 20 tall, polished diorite tower band, slits 3 tall in the towers at rows 6 and 12` |
  | `frontispiece` | `{passage: 4 wide by 5 tall, arched: yes, portcullis: lowered, arch ring: polished diorite, keystones: chiseled stone bricks, springers: deepslate bricks, doors: 3 in}` | `passage 4 wide by 5 tall, arched, portcullis lowered, polished diorite arch ring, chiseled stone bricks keystones, deepslate bricks springers, doors 3 in` |

  A mark set to `no` is `not` the mark, to turn a theme's off. In the
  windows mapping a wall (`front`, `back`, `left`, `right`, `each side`)
  takes a list of the blocks its windows are at (`front: [3, 8]`) or a
  number spread along it (`front: 2`); `front rows: [1, 9]` puts that
  wall's windows at rows; `towers: [15, 21]` the towers' (`slits: yes`
  makes them slits); `slits:` with a mapping on the lines under it (a
  wall, `each side` or `all round` with its blocks, `rows`, `tall`,
  `open`) cuts a wall's slits of their own; a key ending ` upstairs` is for the storeys above
  the ground one (`front upstairs: [3, 7]`, `tall upstairs: 1`). A list
  in a `{ }` is the one `[ ]` inside another that Mason reads on one line;
  the slits' mapping goes on its own lines, never in a `{ }`. Anything
  else a line can say (a half storey, a chimney) is written as the line's
  text.
- A word said more than once (a second set of towers, more stores) takes
  a list, one item per line: `tower:` then `- front left, 3 wide` and
  `- back right, 3 wide` under it.
- A key Mason doesn't know is a mistake, as a Mason word is, with its line
  number. So is a key on the wrong level (`box:` at the top), a mapping
  part a word doesn't have, and any YAML beyond what Mason reads
  ("Errors", below).
- Mason reads only a small part of YAML, with no library: `key: value`
  lines, lists of `- ` items, `{ }` and `[ ]` of plain values on one line,
  `#` notes, values plain or in quotes, and a long value folded (`key: >`,
  its words on the lines indented under it, joined with spaces). Anchors,
  tags, `|` text and tabs are refused. A value with `: ` or ` #`
  in it goes in quotes; a comma inside `{ }` too.
- `swap:` takes a mapping of each block to what it becomes, `swap:
  {white concrete: pale oak, oak: spruce}`, or a list of swaps, `swap:
  [white concrete with pale oak]` (see [Swapping a material](#swapping-a-material)).
- `python -m blockrender.mason to-yaml house.mason` prints a Mason file's
  YAML form (`-o house.mason.yaml` writes it): the note at its top kept,
  then a line `# Written from house.mason by ...to-yaml`; each line's note
  after its key (over it when the two would run past 100 columns), a note
  on lines of its own over the key that follows it; each value of two
  parts or more as its mapping, on one line when it fits (`box: {wide: 7,
  deep: 5, tall: 4}`), else a part a line, and a value of one part (or one
  whose parts don't all have keys) as its text, folded when too long; no
  line past 100 columns; a blank line between the buildings. Every line
  fixture in `tests/fixtures/mason/`, and the Mason lines `to-mason` writes
  for each ladder step, the bakery and the chapel, converts back to a YAML
  file that builds the same blocks (`tests/test_mason_yaml.py`).
- `python -m blockrender.mason to-yaml --check <files-or-folders>` writes
  nothing: it lists each `.mason.yaml` twin that `to-yaml` wrote (its top
  note says so) and that is no longer what `to-yaml` writes from its
  `.mason`, with the command that writes it again, and exits 1 if there is
  one. A twin written by hand is left out, and so is a YAML file with no
  `.mason` beside it (every YAML file in the repo): it is its own source.
- `python -m blockrender.mason to-mason house.mason.yaml` goes the other
  way, for a building written first in YAML: it prints the file's Mason
  lines (`-o house.mason` writes them), the words said once for the site
  first, then the house's lines, then each other building's, each
  starting with its name, a blank line between; each value the very
  Mason text its key stands for. The note at the top is kept, then a line
  `# Written from house.mason.yaml by ...to-mason`; a key's note and every
  note on the lines of its value go after its line, joined with `; `, and
  a note on lines of its own over the line of the key under it. A folder
  build then builds the YAML, the source, and leaves that `.mason` out;
  `to-mason --check <files-or-folders>` lists each twin it wrote that is
  stale. No twins are kept in the repo (the YAML is the source; `to-mason`
  prints the lines on demand), and the tests write them in a scratch
  folder to hold both checks (`tests/test_mason_yaml.py`, `Twins`,
  `ToMason`, `YamlOnly`): every YAML file in the repo gives lines that
  read into the same facts and build the same blocks. Repeated items (two
  `trees:`) take each its own notes, and a note that only starts another
  (`design choice` beside `design choice: the nave`) is left out.

`scenes/greymantle/farmhouse_ranch/cottage.mason.yaml` is the greymantle
cottage written this way, and `step113_yaml.mason.yaml` is the step that
introduced the YAML form (every step is a YAML file now).

## Mason lines: the other form

A Mason file can also be written as plain lines, in a file named
`*.mason`: one word a line, with what the YAML form puts in a building's
entry said on that building's own lines. It builds exactly what the same
file in YAML builds; the `to-mason` and `to-yaml` commands (in [The YAML
form](#the-yaml-form-a-list-of-buildings), below its table) write one
from the other. The examples in this reference and in the [Language
log](#language-log) are YAML keys whose values are often these same
phrases, so the rules below hold for a phrase as a YAML value too. A
house in lines:

```
site: 1x1 chunks
box: 7 wide, 5 deep, 4 tall per storey
storeys: 2
stairs: oak
foundation: raised, 1 high, cobblestone
walls: stone bricks
corners: oak logs
door: front, oak
patio: front, 3 deep, oak
balcony: front, oak
windows: 2 per wall, glass panes
roof: gable, oak
chimney: back right, bricks
```

The smallest file is one line, `box: 7 wide, 5 deep, 4 tall`: a stone
brick box in the middle of a one-chunk plot of grass (in YAML,
`buildings:` then `- box: 7 wide, 5 deep, 4 tall`).

- One fact per line: a word, a colon, then what it says. The lines can
  come in any order; the step files read from the ground up.
- Inside a line, commas separate the parts, in any order
  (`4 tall, 7 wide, 5 deep` is the same box). `and` works as a comma
  too: `doors: front and back, oak`.
- `#` starts a note that Mason ignores, to the end of the line.
- Capitals don't matter, and a word may be singular or plural
  (`window:` is `windows:`). `stories:` is `storeys:`.
- A place may say `wall`, `side` or `corner`, and may start with `the`:
  `doors: the front wall and left side` is `doors: front and left`, and
  `chimney: the back right corner` is `chimney: back right`.
- A word that marks the whole line (`weathered`, `roofed`, `on posts`,
  `with a hearth`) may be a part of its own or come in front of another:
  `walls: weathered stone bricks` is `walls: stone bricks, weathered`.
- `not` in front of a mark turns it off: `walls: not weathered`. That
  matters where a theme sets the mark (see [Themes](#themes)); for any
  other mark it is the same as leaving the mark out. A roof's pitch is a
  setting, not a mark: `roof: gable, pitch normal` is the normal pitch
  under a theme's `pitch steep`.
- Blocks are written the way the game names them, in plain words:
  `stone bricks`, `oak planks`. Singular or plural both work (`oak logs`
  is oak log, `stone brick` is stone bricks), and a wood alone means its
  planks (`oak` is oak planks).
- A second building on the same site has lines of its own, each starting
  with its name: `shed box: 3 wide, 2 deep, 3 tall`, `shed at: back
  left`, `shed roof: shed, spruce` (see [How a second building is
  built](#how-a-second-building-is-built)). The lines with no name are the
  house; `site:`, `theme:` and `yard:` are said once, for every building.
  A building stands by a corner of the plot (`at: back left`) or against
  another (`room at: against the house, back right`), so no position is
  worked out by hand.
- A mistake stops Mason with the file name and line number, for example
  `house.mason:3: unknown word 'colour'. Words Mason knows: site, box, ...`.

## Errors

`python -m blockrender.mason build` and `to-yaml` check every file before
building anything (`blockrender/mason/check.py`). Each mistake is one line:
the file, the line and column, the building, the key, what is wrong, and
what is allowed or the nearest word meant. Every mistake in every file is
said at once, then the command stops with exit status 1 and builds nothing:

```
error: house.mason.yaml:25:5: in the shed, 'windwos:': unknown key 'windwos'. Did you mean 'windows'? A building's keys: box, wall run, bridge, ...
error: house.mason.yaml:27:19: in the shed, 'roof:': 'pointy' is not a roof style. Roof styles: gable, hip, shed, flat, spire (or hipped, lean-to, lean to, cone, steeple)
error: house.mason.yaml:31:19: in the room, 'at:': there is no building called 'barn' to stand against. Buildings in this file: house, shed, room, workshop
3 mistake(s) in 1 file(s); nothing was built
```

The check reads each key (or line) with its word's own reader, so its
words, parts and styles are the readers' own, and a file that builds
passes it. Beyond one key it checks a building named twice, a key said
twice under two names (`storeys:` and `stories:`), a building standing
against, over, or opening into one the file doesn't have, `on the bridge`
with no bridge, and a sidecar's `builds_on` naming no file. In the YAML
form it also says when a key is written the line form's way (`shed walls:`
in the shed's entry is `walls:`). YAML itself it can't read (a tab, a bad
indent) stops at that line. The line form gets the same checks, a line at
a time. A mistake only the whole build shows (a building too big for its
site, buttresses with a wing, a lantern post under a tree's leaves)
still comes from the compiler, one at a time, with the file and line,
the building and the key (`house.mason.yaml:6: in the shed, 'walls:':
buttresses stand along a square box's walls so far: leave out the
wing`; no column). A window the file asks for that can't go in is said
too: one placed at a block that would open onto a tower, the stairs, a
wing's roof or a chimney stops the build (`the right window at 2 would
open onto the tower beside it: move it, or leave it out`), and a wall's
spread windows (`2 at the front`) that go in on no storey are a warning
the build command prints (`warning: ...: the front wall's windows can't
go in: the tower beside it is in the way of each`) and builds on; a
yard part that runs into something names what it hit (`the
lantern posts run into oak leaves at x = 12, z = 6: move them`). No error prints a
Python traceback; `--debug` shows it.

## Words

Each example is a YAML key as it goes in a building's entry (or at the
top of the file, for a word said once for the site). Where the word's
mapping fits on one line it comes first, `YAML ...`, then a Mason line,
`line ...` (mostly the same example; for a few words each shows another
use). Any other example is a phrase, which is both the YAML value and
the line (`chimney: back right, bricks` in YAML is the line `chimney:
back right, bricks`); a phrase is often the better YAML value, and for
furniture and things it is the usual one. A building's own lines start
with its name in the line form (`shed box: ...`), and its keys go in its
entry in YAML. `python -m blockrender.mason keys <word>` lists a word's
whole mapping.

| Word | Example | Means |
|---|---|---|
| `label` (on any line) | YAML `door: {wall: front, label: "Guard room door: dark oak, diorite jambs"}`; line `door: front, label "Guard room door: dark oak, diorite jambs"` | Optional, at the end of any line: the caption the pictures give that part, in place of the one Mason makes from the line (see [Seeing a file](#seeing-a-file)). Its capitals are kept; it builds nothing. In a line written as plain text it holds no colon. |
| `theme` | `theme: greymantle` | Optional. The look: what each part is made of when the file doesn't say, read from the theme's file (see [Themes](#themes)). A block written in the file wins. Left out, the theme is `plain`, Mason's own blocks. |
| `swap` | YAML `swap: {white concrete: pale oak, oak: spruce}`; line `swap: white concrete with pale oak, oak with spruce` | Optional, once for the whole site. One block for another, everywhere the build uses it: the blocks the theme gave and the file's own, and what is made of it with it (its stairs, slabs, walls, fences, fence gates, doors, trapdoors and panes); weathered walls weather the new block. Several swaps go on one line with commas; each maps from the block as it was, so they don't chain. A theme file may swap too, for the theme's blocks only; a later swap of the same block wins (see [Swapping a material](#swapping-a-material)). |
| `site` | `site: 1x1 chunks` | Optional. The plot, in chunks across by chunks back. A chunk is 16 x 16 blocks, so `2x1 chunks` is 32 wide and 16 deep; `site: 28x20 blocks` gives it in blocks instead (a stretch of wall cut from a ring). It is covered in grass. Left out, it is `1x1 chunks`. |
| `ground` | YAML `ground: {cliff: 7, back from the front: 16, water: 3}`; line `ground: cliff 7 high, 16 back from the front, water 3 deep in front` | Optional, once for the whole site. Ground that isn't flat: the ground rises `7 high` at the row `16 back from the front` (the cliff's face), stone (or `andesite cliff 7 high`) under a row of earth and the grass on top; in front of the face the ground is low, and `water 3 deep in front` makes it water on a gravel bed. `ground: river 27 wide, 3 deep, banks 3 high` runs a river across the site, front to back, in place of a cliff: a channel 27 wide along x, water 3 deep in it on a gravel bed (`sand bed`, `bed of sand` for another block), a bank either side 3 high, stone (or `andesite banks 3 high`) under two rows of earth and the grass, its face sheer or `sloping`, a block up for every block back from the water's edge; it lies under a bridge's middle (with no bridge, the site's), or `22 from left` puts its left edge there. On a river y = 0 is the water's surface under a bridge, which stands on the riverbed with its ends on the banks (see [How a bridge is built](#how-a-bridge-is-built)). Every building, yard part and path stands on the ground where it is. y = 0 is the ground the house stands on (with no house, the low ground in front, or the water's surface), so a house on the clifftop or a bank builds exactly as on a flat site and the low ground is 7 below it. A building stands on one level, all on the clifftop or all in front, never in the water, all on one bank; the yard's fence and lane stop at the water. Left out, the site is one flat layer of grass. `dry` leaves a river's channel dry, a gully: grass on earth at the water's bottom row, nothing over it (`ground: river 11 wide, 3 deep, banks 3 high, dry`). |
| `headland` | `headland: 39 wide, 35 deep, cliff 7 high, land 14 deep at the back, point 21 wide 13 out at 8 from left with chamfers of 3, sea 2 deep on gravel, stone then andesite then cobblestone at 66 and 86 percent, faces recessed 12 percent, seed 11 placed at -16 70 -21, boulder at 6 12 2 high, oak tree at 5 27` | Once, for the whole site, in place of the flat grass: a rocky sea cliff under any building. The land runs the whole width along the back (`14 deep at the back`), its top the site's ground (grass at y -1, a row of dirt under it), its face a cliff `7 high` from the sea's surface; the `point` stands out of it toward the front, its front corners cut back (`chamfers of 3`). In front and round the point lies the sea, `2 deep` on a bed of gravel. The rock under the soil is the first, second or third block by a hash of each cell's place and the `seed` (under 0.66, under 0.86, else); `faces recessed 12 percent` takes that share of the open face cells back a block; `placed at -16 70 -21` fixes the hash to the world (the site's front-left corner at the walking level is that place). Each `boulder at 6 12 2 high` sets a rock with its top at the sea's surface; each `oak tree at 5 27` a broadleaf tree on the clifftop, the trees' seeds 1, 2, 3 ... in order. In YAML `boulders:` and `trees:` are lists (`{left: 6, front: 12, high: 2}`, `{wood: oak, left: 5, front: 27}`). |
| `box` | YAML `box: {wide: 7, deep: 5, tall: 4}`; line `box: 7 wide, 5 deep, 4 tall` | The building's size in blocks. `tall` is the height of the walls of one storey, above its floor; `4 tall per storey` says so and means the same. `2 tall upstairs` makes the storey above a half storey: walls 2 high (a knee wall), its room under the roof (`box: 8 wide, 6 deep, 4 tall, 2 tall upstairs`, with `storeys: 2`). `6 tall at the top` gives the top storey walls of their own height, a bell stage or a lantern's shaft (`box: 11 wide, 11 deep, 4 tall, 5 tall at the top`; `top storey 6 tall` the same); it needs 2 storeys or more, and is not a half storey. `6, 4 and 5 tall` gives each storey its own height in turn, from the ground up, one for each storey (`box: 26 wide, 10 deep, 6, 4 and 5 tall` with `storeys: 3`); not with a half storey or `at the top`. |
| `wall run` | YAML `wall run: {long: 24, thick: 4, tall: 6}`; line `wall run: 24 long, 4 thick, 6 tall` | In place of `box:`: a building that is a wall, solid from the ground to its top row, `24 long` along the front, `4 thick` front to back, `6 tall`; its front is the field face, its back the inner face. `wall run: 68 wide, 68 deep, 4 thick, 6 tall` runs it round a square instead, a ring that wide and deep outside, the yard inside open, its outside the field face all round. Its `walls:` line gives the block, the foot (the field face's bottom row) and weathering; `walk:` its top; `tower:` towers along it; `floor:` the towers' floors (see [How a wall run is built](#how-a-wall-run-is-built)). A wall run has no roof, door, windows or storeys so far; its site may have a yard, paths and `blocks:` lines as a house's. `run of wall:` is `wall run:`. |
| `field face` | `field face: cobblestone foundation, plinth 1 high, polished diorite band over the foot, deepslate bricks buttresses under the lantern posts, slits 3 tall in every bay over the band` | Optional, on a wall run. The wall's outer face: a `foundation` row under it, the foot's block `plinth N high`, a course of a block `band over the foot` (the row over the plinth), a buttress of a block stepped out of the face `under the lantern posts` of the walk's rail (a stair at its foot), `quoins over the band` (a block in each buttress at the band's row + 1) and the block `where the buttresses meet the corbels`; `slits 3 tall in every bay over the band` opens one in the middle of each stretch between buttresses, `slits 2 deep` and `chiseled stone bricks slit heads` a block over each; `slits 3 tall at 7 and 26 over the band` puts them at those columns instead, counted from the run's left (a stretch cut from a longer wall keeps the wall's own). `stair on the plinth` sets a stair of the foot's block on the plinth, its back to the wall (`stone brick stair on the plinth` of that block): a battered plinth. `plinth 1 high to the ends` runs the plinth off both ends of a straight run (`to the left end`, `to the right end` one), as a stretch of a longer wall. The quoins and the join go with the buttresses, the slits with the band. |
| `gap` | YAML `gap: {wide: 12, move: 8 right}`; line `gap: 12 wide, 8 right of the middle` | Optional, on a wall run. A gap in the front wall for a building of its own (a gatehouse): the wall, its walk and its rail stop either side; `right` or `left of the middle` as seen from inside, looking out the front (+x or -x). |
| `bridge` | YAML `bridge: {long: 45, wide: 5, high: 4}`; line `bridge: 45 long, 5 wide, 4 high` | In place of `box:`: a bridge, its deck `45 long` along the front, `5 wide` across, its walking level `4 high` above the ground (the deck's own row the one under it, of the floor line's block, the walls' if none). An `arches:` or a `piers:` line says what carries it, of the walls line's block; the walls line gives that block, its foot (the bottom row of the outside faces) and weathering; `walk:` a parapet or a rail on both edges of the deck; a second building may stand on its deck, `cover at: on the bridge` (see [How a bridge is built](#how-a-bridge-is-built)). A bridge has no roof, door, windows or storeys of its own. |
| `gatehouse` | `gatehouse: 12 wide, 7 deep, 12 tall, floors at 7 and 12, towers 3 wide 2 out 18 tall, railed on polished diorite corbels` | In place of `box:`: a gatehouse, its body `12 wide`, `7 deep` and `12 tall` from the ground to its deck, floors 2 thick under the rows named by `floors at`, and a tower at each front corner, `3 wide`, standing `2 out` of the body's front and flush at its sides, `18 tall` (more than the body). `tower slits 2 tall at rows 1, 8 and 13` opens a slit in each tower's outer faces at those rows; `walk doors 2 wide at row 7 2 from the front` opens the side walls where a curtain's walk comes in; `windows 2 tall over the jambs at row 8` and `red banners over the passage at row 10` dress the front and back upstairs. `railed on polished diorite corbels` tops the body and both towers with a parapet on corbels, `deepslate brick wall rail` and `deepslate bricks posts` its rail and its corner lantern posts' block; `cobblestone foundation` a row under it. `machicolated on polished diorite corbels` tops them crenellated instead: a corbel course a block out in each top row, a parapet of the walls on it and merlons on that from each corner, every other block; `hip of deepslate tiles` then lays a low hipped roof of that block on the body's deck behind its front row, a ring of stairs a row stepping in. A `passage:` line goes through the middle of the body. |
| `windmill` | `windmill: base 9 across with chamfers of 2, 4 tall, raised 1, skirt of deepslate tiles, tower 7 across with chamfers of 1, stepping in to 5 across at row 11 on a course, polished andesite band, dark oak planks curb, floors at rows 1, 7, 13 and 19, cap 5 wide 6 deep 3 tall` | In place of `box:`: a tower mill round the middle of its `at:` square. The base an octagon `9 across` (`chamfers of 2`: \|x\| + \|z\| within its half-width + 2), its walls the foot's block `4 tall`, its floor at row 0 (`raised 1`); `skirt of deepslate tiles` slopes its roof (stairs on the wall's top row, a full tile on the chamfers, a second ring round the tower's foot). The tower (the walls' block) rises out of it, `stepping in to 5 across at row 11 on a course` of the walls' stairs, up to the `band` and the `curb` (the cap floor's two rows). `floors at rows` are walked on (the base's first), each inside the ring round it. `windows 2 tall on the four faces of each storey`, `base windows on the left and back`, `doors front and right` (the theme's door, `chiseled stone bricks lintels`, `cobblestone steps` outside); `cap 5 wide 6 deep 3 tall` on the curb, flush with the tower's front, its `cap walls`, `cap posts`, `cap deck` and `cap roof` (the theme's) and `panes in its sides 3 from the front`; `stone bricks chimney 4 right and 2 behind of the axis rising 5` stands a stack on the base's wall from the skirt's eaves row, 5 rows up, a wall of its block on top (or, in a corner of the base outside the tower, from the skirt's upper ring). Its rooms take `furniture:` lines, counted from the inside of each floor's ring (`upstairs`, `on storey 3`, the cap's `on storey 4`). A `cellar:` line digs a cellar under the base's octagon (see [How a cellar is built](#how-a-cellar-is-built)), its things `in the cellar`. |
| `sails` | `sails: 4, 6 long, cloth 2 wide from 2 out, hub 2 in front of the cap, turning anticlockwise, spruce log stocks, white wool cloth, spruce fence lattice, dark oak log hub` | With `windmill:`. A windshaft out of the cap's front gable at the cap's middle row to a hub `2 in front of the cap`, four stocks `6 long`, the cloth `2 wide` on each stock's trailing side `from 2 out` a block behind them, a lattice on its outer edge, every other bar and the tip. |
| `machinery` | `machinery: dark oak log upright shaft from row 7, spur wheel at row 10, wallower under the windshaft, spruce trapdoor gears, spruce planks brake wheel 2 behind the axis, millstones 1 in front of the axis under a hopper chute, sack hoist 1 left and 1 in front of the axis, ladder at 2 behind on a post behind` | With `windmill:`. The upright shaft up the axis to the windshaft, the spur wheel and wallower (trapdoors round the shaft), the brake wheel (a ring round the windshaft), the millstones (a smooth stone bed and runner on the first storey) under a chute of hoppers to the next floor and a bin over it, the sack hoist (a sack on the base's floor, its chain up through every floor to under the ridge), and a `ladder at` each floor in turn through the floor over it, `on a post behind` (a post of the `posts` block up to that floor's slabs) or `on the left wall`. |
| `portal hall` | `portal hall: 9 wide, 6 deep, walls 7 tall, plinth 2 rows, polished diorite quoins every 2 rows, polished diorite band, overhang 1, windows 2 tall from row 2 under chiseled stone bricks heads, front windows at 1 and 7, side windows at 2 and 3, gable windows from row 7, door hood at row 3, polished diorite door surround, torches beside the door, dark oak beams at 2 and 6 with lanterns 3 in, stone brick wall rail` | In place of `box:`: a stone hall (an odd number wide) where `at:` puts it, its walls `7 tall` of the walls line's block on its foot (`plinth 2 rows`), quoins on the corners (two rows on, two off), a band on the top row, under a 45-degree gable of the theme's roof along x (`overhang 1`), the side gables filled. Windows have a head block over them, front ones counted from the hall's left corner, side ones (and the `gable windows` over them) from its front corner; the theme's door in the middle of the front in a `door surround` round a key of the heads' block, a gabled hood on two corbels `at row 3`, `torches beside the door`; tie `beams` front to back on the top row, a lantern under each `3 in` from the front wall; the `rail` round the stair opening. It has its `portal bay:`, `portal:`, `storage vault:` and `apron:` lines, and may have a `display:`; its things stand by `furniture:` lines, counted from the inside of the hall's front-left corner, or `in the cellar` from the inside of the vault's walls. |
| `portal bay` | `portal bay: 7 wide, 5 deep, walls 10 tall, polished blackstone bricks band, lancets 4 tall from row 2 at 2, purple stained glass pane rose windows at row 12, arch 5 tall on deepslate brick springers, side buttresses 7 and 4 tall at 3, back buttresses 6 tall at 1 and 5` | With `portal hall:`. A taller bay centred behind the hall, its front wall the hall's back wall, under a 45-degree gable along z crossing the hall's ridge, its band on its top row and across its front gable; a lancet in each side wall, a rose (a plus of panes) in each gable, an `arch` opening the hall into it (a ring of the door surround, a key of the heads' block, springers in its top corners), stepped buttresses of the walls' block on the foot's out of its sides and back, capped with the band's stairs. |
| `portal` | `portal: 3 wide, 4 tall, crying obsidian corners, polished blackstone bricks dais, gilded blackstone key, soul lanterns on the dais corners, lantern on a chain at row 9` | With `portal hall:`. A Nether portal `3 wide, 4 tall` inside its obsidian frame against the bay's back wall, the frame's bottom row sunk in a dais over the bay's floor, a row of the dais's stairs in the arch up onto it; a pointed arch of the dais's block round the frame with the `key` at its point; soul lanterns on posts at the dais's front corners; a lantern on a chain from the bay's ridge. |
| `storage vault` | `storage vault: 6 deep, deepslate bricks, deepslate tiles foot, polished deepslate floor, stone bricks slab, stair at 3 9 climbing to the front, headroom 3, wall beside the stair 3 thick, pillars at 6 2 and 10 2, polished diorite pillar caps` | With `portal hall:`. A vault under the whole site, its walk `6 deep`: its walls on the site's edge (the `foot` on its walk row), a floor 2 thick (the `floor` on the `slab`, the slab its ceiling too); a straight `stair` of the pillar caps' stairs climbing from that place (counted from the inside of its walls) to the hall's floor, filled under, a wall beside its open side, the hall's floor open over it with the hall's rail round the opening; the `wall beside the stair` under the hall's left wall; `pillars` of its walls up to its ceiling. |
| `apron` | `apron: cobblestone, stone bricks ends, polished andesite path 3 wide on to the lane, spruce fence lantern posts 2 tall` | With `portal hall:`. A strip of that block along the hall's front, a block out and a block past each corner, its `ends` of another, a `path` to the door across it and on across the grass to the lane, `lantern posts` on its ends. |
| `display` | `display: at 7 5, row of netherrack then blackstone, row of nether wart on soul sand` | With `portal hall:`. An island of blocks on the vault's walk at that place (counted from the inside of its walls): each `row of` blocks left to right, from the front; `nether wart on soul sand` plants a row in soul sand set in the floor. |
| `lighthouse` | `lighthouse: base rows 3 7 7 9 9 9 7 7 3, rooms rows 3 5 5 5 3, skirt rows 3 7 9 9 11 11 11 9 9 7 3, shaft rows 3 5 7 7 7 5 3, lantern rows 3 5 7 7 7 5 3, cap rows 3 5 7 7 7 5 3 then 3 5 5 5 3 then 3 3 3, 3 storeys of 5 rows, shaft 14 tall, plinth 2 tall, lantern 4 tall, deepslate bricks band at row 9, polished diorite bands at rows 14 and 22, door at the back, watch windows 1 wide 2 tall on storey 3, slits 2 tall, polished andesite slab landings, polished andesite treads, deepslate bricks newel, stair from the front left corner, 2 sea lanterns on polished diorite, deepslate bricks sill, deepslate brick wall finial, path 2 wide to the back` | In place of `box:`: a round stone lighthouse round the middle of its `at:` square (the base's). Every footprint is a round plan by its rows, front to back (odd, the same both ways). The base, its walls solid from the outline in to the `rooms` round a 3 x 3 well, `3 storeys of 5 rows` walked on, on its `plinth` of the foot's block, a `skirt` of the foot's stairs round its foot; the `shaft` steps in over it on a ledge of the walls' stairs, `14 tall` to the `sill`; the `lantern`, `4 tall` of the theme's glass round its outline on a floor, the lamp (`2 sea lanterns on polished diorite`) on the newel and a chain to the `cap`, its rows a row each, stairs round each edge, the `finial` on top. Bands are rows of a block round the walls. The newel stair winds anticlockwise from the store floor up into the lantern, `treads` on the well's edges, top-half `slab landings` on its corners, three rows clear over every step; a slit `2 tall` behind each tread where it cuts nothing; the door through the wall, `watch windows` on the four flats of that storey; `path 2 wide to the back` from the door, a branch to the cottage's door and a lantern post. Its `keeper's cottage:` line is needed; its things stand by `furniture:` lines, counted from the inside of the rooms' front-left corner (`on storey 2`, `on storey 3`). |
| `keeper's cottage` | `keeper's cottage: 7 long, 5 deep, on the right flat, 3 stone rows, door in the back at 3, windows at 2 and 5, chimney in the far gable` | With `lighthouse:`. A cottage against the tower's flat, its walls `3 stone rows` (the foot's block, then the walls') under a gable of the theme's roof along its length, its far end overhung a block; a door to the land counted from its near end, an inner door through the tower's wall, panes in the land-side wall, a chimney in the far gable two rows over the ridge. |
| `gothic tower` | `gothic tower: 11 wide, 11 deep, pilasters 2 wide, panel set back 1, walls 3 thick, plinth 4 tall, plinth openings 3 tall at 2 and 4 and 6 and 8, stone brick slab ledge at row 4, arch springs at row 23, inner arch springs at row 22, lancets at 4 and 6 rows 8 to 17, quatrefoil rows 1 then 3 then 3 then 1 wide from row 20, stairs in the quatrefoil corners, corner slits 2 tall at 2 and 8 from rows 6 and 9 and 12 and 15 and 18 and 21, slits open to the front and back, belfry from row 28 5 tall, belfry slits at 3 and 5 and 7 rows 29 to 31, yellow stained glass lit glass, turrets 3 wide 1 out up to row 33, turret slits rows 29 to 32, corbels 3 rows, eaves at row 33, corner spires of radii 2.3 then 1.5 then 1.5 then 1.0 then 0 then 0 under 2 wall rows, central storey 7 wide 5 tall, central merlons at 4 and 6, central windows 2 tall at 4 and 6 from row 36, central turrets 3 wide up to row 41, central turret slits rows 38 to 40, central spires of radii 2.3 then 1.5 then 1.0 then 0 under 2 wall rows, middle spire foot rows 39 to 40, middle spire body rows 41 to 45, middle spire of radii 2.3 then 1.5 then 1.5 then 1.0 then 0 under 2 wall rows, deepslate brick wall spire walls, chain finials 1 tall, floors at rows 3 and 16, pier 3 wide, grass 4 round` | In place of `box:`: the palespire style's square gothic tower, its shaft's front-left corner where `at:` puts it, the same on all four faces (u across a face from its right as seen from outside: the build's -x end on the front): corner `pilasters` to the belfry; between them a `plinth` with its `openings` and a slab `ledge`, the panel `set back` under a pointed arch that `springs` at its row and steps in a block a row, an inner recess a block further back (its arch a row lower) with open `lancets`, a `quatrefoil` (its rows' widths bottom up, stairs in its corners) and `corner slits`: an upright stair under an upside-down one in the inset walls' corner cells, open half a block in from the reveal toward the faces they `open to`. Over the shaft the `belfry` flush with the pilasters, slits of the `lit glass`; corner `turrets` overhanging `out` on stepped `corbels`; the `eaves` band and roof deck; a `central storey` with merlons, open windows and corner turrets; round spires (a row a radius, edge cells the roof's stairs turned in, then `wall rows` of the `spire walls` and the `finials`); plank `floors`, a solid `pier`, solid corners, ladders; `grass` round the build. Walls, foot, trim, stairs, roof and floor are the theme's. With `low weathering:` and `growth:`. |
| `twin towers` | YAML `twin towers: {towers: tower.mason.yaml, apart: 17, grass: 4}`; line `twin towers: towers from tower.mason.yaml, 17 apart, grass 4 round` | In place of `box:`: two towers of the named file's `gothic tower:` line (built, not stamped: each gets a doorway onto the walk, and the weathering runs over the whole castle), `17 apart`, the left one where `at:` puts it, joined by its `curtain wall:` line, which is needed. |
| `curtain wall` | `curtain wall: set back 2, 3 thick, corbels at row 15, band rows 16 to 16, deepslate bricks parapet at row 17, merlons 1 tall, bays 3 wide every 4 from 2 recessed 1, bay rows 6 to 12, bay heads at row 13 narrowed 1, end inset rows 6 to 12, slits rows 8 to 11, bay sills 0 and 1 and 2 out at rows 5 and 3 and 1, pier feet 1 and 2 and 3 out at rows 5 and 3 and 1, leaves along the foot` | With `twin towers:`. The wall between the towers, its front `set back` from theirs, `3 thick`, its walk floor the row under the `parapet`'s 1-row base: machicolation `corbels` (the trim's upside-down stairs, every other block), a `band` of the trim and the parapet with `merlons` on every other block in front, a parapet row along the walk's back; inset arched `bays` in its front (a one-row head of upside-down stairs `narrowed 1`), a 1-wide `end inset` against the left tower, a `slit` in each bay's back; stepped `bay sills` and `pier feet` of the foot's block under the theme's stairs, each step `out` from the face to its row; `leaves along the foot` in front of the sills. |
| `low weathering` | `low weathering: seed 7, 6 percent of stone to mossy stone bricks up to row 5, 25 percent of stone bricks to mossy stone bricks up to row 3` | With `gothic tower:` or `twin towers:`. Blocks swapped low down: each swap its share of the blocks up to its row, picked at random from its own seed (the `seed` for the first, then one more each) over the whole build. Not the walls' `weathered`, which reaches the whole wall. |
| `growth` | `growth: oak leaves, clump at 1 -1 1 high, clump at 9 -1 1 high` | With `gothic tower:` or `twin towers:`. Clumps of the block, each `high` blocks tall, where nothing stands, counted from the (left) tower's front-left corner. |
| `lava house` | `lava house: 12 wide, 12 deep, 2 storeys of 6 rows, slabs 2 thick, dripstone block upper floor, polished diorite band at the upper floor, deepslate bricks eaves course, iron double door 3 tall at 5, iron bars transom, chiseled stone bricks lintel, deepslate bricks jambs, lanterns on brackets at 4 and 7 at row 5, iron bars windows 2 tall from row 1, ground windows at 3 and 8, upper side windows at 2 to 4 and 8 to 9, upper end windows at 5 to 6, polished diorite window jambs, chiseled stone bricks heads, lanterns at 5 3 and 5 8, stone brick stair on a dripstone block core along the back from 2, hipped roof` | In place of `box:`: a stone hall for an infinite lava supply, from its `at:` corner, every place in its lines counted from that corner. Walls 1 thick of the walls' block on a course of the foot's, the floor's block inside; the upper slab and the roof deck `2 thick`, the gallery walking on the `upper floor`; a `band` on the slab's rows, an `eaves course` on the walls' top row. The double door in the front wall under its `transom` and `lintel` between its `jambs`, lanterns hung under stairs `on brackets` over it; panes of bars on the ground storey in both side walls, upstairs in runs in the side and end walls between `window jambs` under `heads`; `lanterns` hung under each ceiling; a stair of `treads` on a `core` along the back wall climbing to the right into the gallery; a flush `hipped roof` of the theme's roof, one ring a row. Its `lava strips:` line is needed; `smelting hall:`, `heat vent:` and `dripstone:` lines are its own. |
| `lava strips` | `lava strips: rows 2 wide at 2 and 8, 5 long, from 1, cauldrons half full, polished deepslate curb, railed with stone brick wall, dripstone block posts with stalagmites 2 tall` | With `lava house:`. Each row a strip of columns: a cauldron on the floor (`half full`: lava in half of them, spread by place), a pointed dripstone hanging over it from a dripstone block, a lava source on that, closed in a `curb` round the strip and a row behind it; over each strip a viewing hole through the upper slab, `railed` round the gallery's edge and the stair well, a `post` with stalagmites at each corner of the holes. |
| `smelting hall` | `smelting hall: blast furnace then furnace then blast furnace then furnace from 2 at row 8, chain at row 9` | With `lava house:`. Furnaces 2 apart along a row facing the aisle, each with an ore chest over a down hopper, a fuel chest over a side hopper and an output hopper under it into a chain of hoppers in the floor along the `chain` row to one ingot chest. |
| `heat vent` | `heat vent: 2 wide, at 5 row 9, up to row 18, campfire in pale oak trapdoors, campfire facing right` | With `lava house:`. A grate of bars in the roof deck and a stone stack 2 wide on it through the roof `up to row` N, a lit campfire on top `in` a ring of open trapdoors, its front to one side. |
| `dripstone` | `dripstone: benches at 1 8 and 1 9 upstairs, stalagmites 2 tall at 10 10, stalagmites 2 tall at 1 10 upstairs` | With `lava house:`. Dripstone blocks for benches and stalagmites of pointed dripstone on the ground floor or `upstairs`, each at a place `x z` from the hall's corner. |
| `keep` | `keep: 24 wide, 3 tiers of 24 rows, set back 2 a tier, storeys of 12 rows on floors 2 thick, spruce planks storey floors, walls 3 thick, pilasters 3 wide with panels recessed 1, polished diorite trim, deepslate bricks edge, chiseled stone bricks heads, quoins every 3 rows, foot 2 high, arrow slits 3 tall at 4 and 8 and 15 and 19 from rows 6 and 12 and 18, gothic windows 2 wide 6 tall 2 up reaching 8, windows at 5 and 13 in tier 2, windows at 4 and 10 in tier 3, glazed openings` | In place of `box:`: a square keep tower from its `at:` corner, its `tiers` each `set back` a side from the one below, each tier's storeys on slabs `2 thick` (the `storey floors` block over the walls' block inside), its top slab the deck of a crenellated walk with a lantern pinnacle at each corner. Walls `3 thick` of the theme's weathered walls on a `foot` of its foot block; on every face `pilasters` at the corners with `quoins` of the `trim` long and short, the panels between them `recessed`; at each tier's top a string course of the `trim` under an `edge` row, a plinth of the edge on the walk above. `arrow slits` open through the base tier's walls at columns counted along each face from its left; `gothic windows` in the panels of the tiers `windows` names, a sill of the trim, glass, a point of the trim's upside-down stairs and a keystone of the `heads`. `newel stairs of spruce stairs on a stone bricks newel in the back left corner` (YAML `newel stairs: {block: spruce stairs, newel: stone bricks, corner: back left}`; `back right`, `front left`, `front right`) climbs from the ground floor through every storey to the spire drum's floor: a ring 3 x 3 round a newel in that inside corner of each tier, a flat landing of the stairs' planks on each corner (where the way turns) and a stair on each side, entered from its low side (4 rows a lap), the next tier's ring 2 in along the diagonal (it needs `set back 2`), the way crossing on the corner landing the two rings share; at each floor a corner landing level with it beside a doorway, the top one a straight flight out of the ring onto the drum's floor; 3 clear rows over every stair and landing, the slabs cut inside the walls only; on each storey a stair tower of the newel's block round the rings, floor to ceiling, with masonry under the steps and a doorway 3 tall at the way off; a lantern in a niche beside a landing wherever a step would be more than 4 from one. `spruce fence stair railing` (YAML `stair railing: spruce fence`) stands that block round the stairwell's hole on the drum's floor (the storeys have their towers), open at the way off. `glazed openings` (YAML `glazed openings: yes`) sets the theme's glass panes in every arrow slit (in the panels' plane), tower slit and belfry opening (1 in); the gate's passage stays open. `spruce door walk door at left 9 in tier 2` (YAML `walk doors: [{door: spruce door, face: left, at: 9, tier: 2}]`; faces `front`, `back`, `left`, `right`; tier 2 and up) cuts a doorway 2 tall through that face's wall at that column of the tier's lowest storey, out onto the set-back walk below: a door of that block in the panel's plane under a block of the `heads`, its sill level with floor and walk. Its `keep gate:` and `beacon spire:` lines are its own. |
| `keep gate` | `keep gate: 12 wide, towers 3 wide 20 tall, wall 14 tall, tower slits at rows 6 and 12, passage 4 wide 4 tall, chiseled stone bricks keystones, deepslate brick stairs springers, iron bars portcullis 1 in, doors 3 in, torches either side, smooth stone paving, dirt path 4 wide to the front` | With `keep:`. A gatehouse in the middle of the front face, flush with the pilasters: two `towers` with slits and merlons, a crenellated `wall` between them, the `passage` through it under an arch of the trim with `keystones` and `springers`, a `portcullis` lowered a block in, the theme's doors `3 in`, `torches` either side, the passage's `paving`, and a `path` across the ground in front. |
| `beacon spire` | `beacon spire: drum 14 tall 6 in, belfry openings 8 tall at 5 and 6, 3 rows a ring, iron block top 4 wide, beacons 2 wide` | With `keep:`. On the top tier's deck, a hollow `drum` set `in` from the base on each side, a walk round it, its corners and foot of the keep's edge and a band of the trim at its top; `belfry openings` 2 wide on each face at columns from its left, a sill of the trim's slabs under and a head over each; a pyramid of the theme's roof in rings a block in, `rows a ring`, up to a `top` layer and the `beacons` on it in the middle. `stile through the belfry openings at 5 and 6 on the front` (YAML `stile: {at: [5, 6], face: front}`) makes that face's openings at those columns (among the belfry's) a way onto the drum's walk with no jump: a stair up off the walk, a second trim slab behind the sill, a stair down onto the drum's floor, the opening's glass taken out. |
| `vault workshop` | `vault workshop: 12 wide, 12 deep, walls 4 tall, storey 6, door 2 wide at 7, windows 2 tall from row 1, front windows at 4 and 11, back windows at 4 and 7 and 8 and 11, tie beams at 5 and 10, lanterns at 8 and 12` | In place of `box:`: a one-storey stone workshop from its `at:` corner, its walls `4 tall` of the theme's walls on a course of its foot, quoins of the `trim` (polished diorite) at the corners, a door `2 wide` at a place counted from the site's left, in a surround of the trim under a chiseled head; panes `2 tall from row 1` under a lintel of deepslate bricks in each wall at the places named (x for the front and back, z for the sides); a steep gable of the theme's roof along x on dark oak `tie beams` with `lanterns` hung under them (the z of each); a spruce floor. The vault's walk is a `storey` under the workshop's. Its `furnace bank:`, `golem vault:` and `copper chest:` lines are its own. |
| `furnace bank` | `furnace bank: 4 furnaces at 4 from 8, fuel at 3, hand-over at 3 13, deposit barrel at 3 12` | With `vault workshop:`. Furnaces along a row (`at 4`, z `from 8` on), each fed by a hopper from a barrel over it and fuelled from the back (`fuel at 3`); their output a line of hoppers in the floor slab to the first copper chest's column (`hand-over`), and that bay's deposit barrel in the room. |
| `golem vault` | `golem vault: chests 3 high, with spacers, band 2 up, cornice 3 up, left run 3 to 10, front run 3 to 12, strip 2 to 13, spine across 7 from front 5 to 10 2 high, vestibule wall 13 from front 1 to 6, vestibule stair 14 from front 2 to 6 turning at 7, iron door at 1` | With `vault workshop:`. The vault under the whole plot: a deepslate ring on the plot's edge with a diorite `band` and a `cornice` up from its walk; chest columns `3 high` in a run along each wall named (the row just inside it, from and to), a post between columns (`with spacers`), posts at the corners and run ends, a sunk `strip` with steps up out of it; a `spine` of double chests on both sides of a core; the `vestibule` with the stair from the workshop climbing beside its wall and turning up under the back wall, one `iron door` with a button either side; lanterns hung from the cornice. A run's `holding` (`left run 3 to 10 holding cobbled deepslate and deepslate and ...`) labels its chests, column by column in cell order, each column bottom up (the sunk row, the walk, the row over it), `spare` for an empty frame; `spine front holding` / `spine back holding` the spine's faces, column by column, walk row then the one over it. Any `holding` hangs item frames with their icons (as castlekit's labelled frames) in place of the open ones. |
| `copper chest` | YAML `copper chest: {at: 2 13, facing: front, golem at: 3 12}`; line `copper chest: at 2 13, facing front, golem at 3 12` | With `golem vault:`, one line for each chest run, in the runs' order; with `storage cellar:`, one line for each copper chest, the runs naming theirs: a copper chest, its copper golem, a hopper column from the workshop's floor down into it and a deposit barrel over that (the first fed by the furnace bank). |
| `copper column` | YAML `copper column: {at: 1 9 and 1 10, facing: right, fed at: 1 10, line: [2 -1 13, 2 -2 13, 2 -2 10, 0 -2 10]}`; line `copper column: at 10 6 and 10 5, facing left, fed at 10 6, barrel at 11 0 6` | With `golem vault:` or `storage cellar:`, once, in place of the `copper chest:` lines (the greymantle vault rule: one copper chest a vault). A double copper chest takes the bottom row of the chest column at the two cells named (its chests over it stay), facing the room; its copper golem waits in front of the `fed at` cell (the first cell when not said); `golems: 2` (line `2 golems`) stands a second golem at the same chest, in front of its other cell, for a busy vault with a lot of turnaround (the stonemason), whose chest would otherwise stand full: every other vault has one. Its hoppers replace the wall cell straight behind that cell (the ring, a vestibule wall or a spine's core), from the top of its `line` down to the chest's row, the last one feeding the chest from behind. The `line` is its corners (x y z, y from the walking level), joined by straight runs that never climb, from under the deposit barrel to the top of that wall cell, so it can run along the vault's ceiling under the floor above; with no line the hoppers start straight under the `barrel at` (a frame on its lid, `barrel holding` its item). Under a vault workshop the line starts at the cell the furnace bank hands over to, so the bank and its deposit barrel feed it. Every run's chests go nearest it first; the golem prefers the ten or so nearest, and after 10 misses wanders and tries the others, so the farther chests still get sorted, only slower. A line that does not end on the wall cell behind the chest is refused. |
| `hut` | `hut: 9 wide, 9 deep, walls 5 tall, door at 9, double door on the left at 9, windows 2 tall from row 2, front windows at 7 and 11, right windows at 8, tie beams at 7 and 9 and 11, lanterns at 9, hearth at 9, stack capped with polished diorite, chimney fire in pale oak trapdoors facing back, dark oak roof, dark oak log beams, spruce floor, stripped spruce log lintels, stripped spruce log frame, spruce trapdoor shutters, red tulip flower pots by the door, torches by the doors, dirt path to the lane` | In place of `box:`: a one-storey timber hut from its `at:` corner, its walls (the `walls:` line's block) `5 tall` on a course of the theme's foot, a floor of the block named; a flush 45-degree gable of the `roof` along x, its ridge over the middle row, its ends of the walls' block. The front door at a place counted from the site's left under a `lintel`, a `double door` in a side wall (its z), panes `2 tall from row 2` at the places named in each wall (x for the front and back, z for the sides), `tie beams` across at those z with `lanterns` hung under them over the ridge row; the `hearth` in the back wall's middle (its x): a campfire between cheeks under a mantel, its stack up through the ridge, `capped with` a block and a lit campfire on it ringed by open trapdoors (`chimney fire`). `frame` sets the corner posts and the wall plate in the walls' place; `shutters` beside each window, `flower pots by the door`, `torches by the doors`, and a path of the block named from the front door to the site's lane (`dirt path to the lane`). Its `log yard:`, `log stacks:`, `hand cart:`, `sawbuck:` and `storage cellar:` lines are its own. |
| `log yard` | `log yard: left, 3 wide, from 2 to 13, dark oak roof, dark oak log posts 3 tall at 2 and 12, coarse dirt` | With `hut:`. A steep lean-to against a side wall, `3 wide` out from it, along z `from 2 to 13`: stairs of the roof block falling outward from the wall plate, on posts `3 tall` at the z named at its outer edge, over a floor of the last block named. |
| `log stacks` | `log stacks: at 2 5, 2 long, 3 and 2 and 3 high, cherry and dark oak and acacia` | With `hut:`. A stack of logs per wood, lying left to right, `2 long` from x 2, one row back from the last from z 5 on, each as `high` as its number in turn. |
| `hand cart` | YAML `hand cart: {at: 2 2, long: 3}`; line `hand cart: at 2 2, 3 long` | With `hut:`. A cart 2 wide and `3 long` going back from its place: a bed of spruce slabs on oak fence wheels at its corners, spruce fence rails round its right side and its left side's ends, oak logs lying front to back in the middle of its left side. |
| `sawbuck` | YAML `sawbuck: {at: 5 2, long: 3, in front: stripped spruce log, behind: oak log}`; line `sawbuck: at 5 2, 3 long, stripped spruce log in front, oak log behind` | With `hut:`. Oak fence legs at the ends of two rows `3 long` across, a log lying along each, of the block named `in front` and `behind`. |
| `storage cellar` | `storage cellar: 6 deep, chests 3 high, with spacers, band 2 up, cornice 3 up, stair at 12 from 12 to 7, railed at 12 11, vestibule 13 to 14 by 6 to 14, iron door at 11 13, posts at 1 1 and 14 5, strip 2 to 9 by 13, steps at 9 10 facing left, spine at 5 from 4 to 11 2 high sorted by copper chests 2 and 6, lanterns at 8 9 and 3 5, tool chest at 13 5 facing front holding axe then saw, lantern over the foot` | With `hut:`. The golem-sorted cellar under the whole plot, its walk `6 deep`: a deepslate ring on the plot's edge, a slab under the ground and a diorite `band` and a `cornice` up from the walk; the `stair` up from the cellar along x 12, z 12 to 7, solid under its treads with 3 clear rows over them and a fence rail round its opening (`railed at`); the solid `vestibule` round it (boxes `x by z`, each `a to b`) with one `iron door` and a button either side; `posts` from the walk to the cornice; the sunk `strip` (one row lower) and its `steps`; a `spine` of double chests `2 high` on both faces of a core along x 5 (or `along z`), each face sorted by the copper chest named; `lanterns` hung from the cornice, a `tool chest` with its frames, a lantern over the stair's foot. Its `chest run:` and `copper chest:` lines are its own. `spine right holding spruce and birch` (or `left`, `front`, `back`) gives that spine face's columns a wood each in turn along it: logs in the walk's row, planks over them, a labelled frame each. |
| `chest run` | `chest run: 9 14 to 2 14, facing front, holding oak and spruce and birch, sorted by copper chest 1` | With `storage cellar:`, one line for each run. Columns of double chests `chests` high (the bottom one in the strip) from cell to cell along a wall, a spacer between columns, facing the way named; each column holds a wood in turn, 3 high its planks in the strip, logs on the walk and stripped logs in the third row over them (a later expansion), 2 high its logs and planks, an item frame for each chest (`spare` an empty column); `sorted by copper chest 1` names the copper chest (counted from 1, in the `copper chest:` lines' order) its golem fills it from. |
| `tower house` | `tower house: 8 wide, 10 deep, 4 storeys of 6 rows, floors 2 thick, stone bricks floors, stone under smooth stone ground floor, polished diorite quoins 3 rows long and short, deepslate brick stairs corbels under a polished diorite crown 2 rows, windows 2 tall from row 1, slits on the ground storey, door at the front, chiseled stone bricks lintel, torches either side of the door, red banners 3 under the top, crow-stepped roof front to back, garret windows in the gables` | In place of `box:`: a stone tower house from its `at:` corner, walls 1 thick of the `walls:` line's block (the theme's when left out) on a course of the theme's foot, `4 storeys of 6 rows`, a slab `2 thick` of the `floors` block under every storey above the ground one, the top one the garret's floor; a `ground floor` of its own over the inside, its top at the walking level. `quoins` up each corner, `long and short` in courses of `3 rows`, up to the `crown`: the walls' top rows of that block on a ring of upside-down `corbels` one out. Panes `2 tall from row 1` upstairs, 2 in from each corner at the front and back and either side of the chimney's place in the sides, open `slits` in their place on the ground storey; the theme's door, a pair `at the front` in the middle under a `lintel`, `torches either side`; two `banners` on the front `3 under the top`; a steep gable of the theme's roof `front to back` (or `left to right`), `crow-stepped` up each gable end, `garret windows` in the gables. Its `corner turrets:`, `chimney stack:` and `switchback stair:` lines are its own; its rooms are `furniture:` lines counted from the inside of the front-left corner, `on storey 2` and up (the garret the storey over the last). |
| `corner turrets` | `corner turrets: front left and front right and back left, 3 wide, 6 tall, 3 under the top, oak fence finials` | With `tower house:`. A square turret on each corner named, `3 wide`, corbelled out over the corner on a ring of the crown's corbels, `6 tall` from `3 under the top` of the walls, its top rows of the crown's block, a pane in two of its faces, a steep spire of the theme's roof with a `finial` on its tip. (Not `turrets:`, which is `tower:`.) |
| `chimney stack` | `chimney stack: right wall, 2 wide, stone brick slab caps, campfire in pale oak trapdoors, hay under the fire` | With `tower house:`. The stack `2 wide` over the middle of the `right wall` (or `left`), of the walls' block from the wall head up through the roof to a row over the ridge, a slab `cap` on each column; `campfire in pale oak trapdoors` a lit campfire in the first column's cap with open trapdoors round it where nothing solid stands; `hay under the fire` a hay bale under it, only where the stack hides it on every side. |
| `switchback stair` | `switchback stair: 5 long at 6 and 7 from front from 1 from left, floor landing at the left end, polished andesite stairs treads, polished andesite landings, stone brick wall rails, spruce fence rails upstairs` | With `tower house:`. A stair that turns only on flat landings, one lap of a 2-wide loop `5 long` a storey, its lanes `at 6 and 7 from front`, `from 1 from left` (counted from the inside's front-left corner): from the `floor landing at the left end`, 3 `treads` up to the right along the front lane, a 2-cell `landing` across the right end, 3 treads back along the back lane, the top one set in the next floor. Each floor cut open over it, two rows clear over every step; `rails` round the opening on the ground floor, `rails upstairs` on the floors above. |
| `arch bridge` | `arch bridge: 81 long, 5 wide, walk 8 over the water, abutments 12 long, stone bricks paving, polished andesite kerbs` | In place of a house: a stone bridge with the castle wall's body over its river, the site's one building, its banks placing it (no `at:`): its deck `81 long` and `5 wide` throughout, the walk `8` over the water surface (y 0), `abutments 12 long` from each bank end to the first opening; the walk's middle row of the `paving` block between rows of the `kerbs` block, a rail and posts on the edge rows. Its body is the `walls:` line's block (`weathered: yes` weathers it). The site must be the bridge and its banks exactly (`site: 87x17 blocks`: the length and its land each end, the width and the river's reach either side). Its `drawn arches:`, `cutwaters:`, `wall buttresses:`, `bridge posts:` and `river banks:` lines are its own. |
| `drawn arches` | `drawn arches: 3, 17 wide, on piers 3 thick, polished diorite faces, chiseled stone bricks keystones, deepslate brick jamb stairs` | With `arch bridge:`. `3` openings `17 wide` between piers `3 thick`, each the drawn arch: over the springing line (the water surface) a `jamb` stair, two upside-down stairs, then level runs of top slab, block and top slab half a block apart up to the `keystone` under the deck's face row, the arch's `faces` (ring, slabs and stairs) of that block on both faces and the walls' block between. The openings and piers must fit the length with the abutments. |
| `cutwaters` | YAML `cutwaters: {up: 2, caps: deepslate brick stairs, footings: cobblestone}`; line `cutwaters: 2 over the water, deepslate brick stairs caps, cobblestone footings` | With `arch bridge:`. On each pier's upstream face a 2-row nose (the pier's width, then the tip with lower shoulders) rising `2 over the water` under stair `caps`; each pier on a `footing` one proud on every face up to the water surface, topped with a sloped ledge of its stairs. |
| `wall buttresses` | `wall buttresses: every 20, from 10, 2 steps, cobblestone base, deepslate brick stairs caps` | With `arch bridge:`. The castle wall's stepped buttress `every 20` along, the first `from 10` past the west bank end: on a pier's downstream face, and on both faces where one falls on an abutment (a plinth along the bank where none does); `2 steps`, the first rising in whole blocks to the deck's face row, the second 2 out under a stair `cap`, over `base` rows. |
| `bridge posts` | YAML `bridge posts: {lanterns: 10, blocks: 5, rail: stone brick wall}`; line `bridge posts: lanterns every 10, blocks every 5, stone brick wall rail` | With `arch bridge:`. On both edge rows, a lantern post on every 10th block from the west bank end (a block at rail level, two of the rail's walls, a lantern), the bank-end posts too, a block post on every 5th between (one block in the rail, level with its top), the `rail` everywhere else. |
| `river banks` | YAML `river banks: {deep: 3, reach: 6, banks: 3, bed: gravel}`; line `river banks: 3 deep, 6 reach, 3 long, gravel bed` | With `arch bridge:`. The river under the openings `3 deep` over a `bed` of that block, reaching `6` either side of the deck to the site's edges; the banks sloping a block a block from the water up to the walking level, running `3 long` of land past each bank end, a cobblestone plinth along them and a dirt path on the approach. |
| `cliff dock` | `cliff dock: 58 long, cliff 7 high, 13 deep, water 3 deep, 16 reach, rough face 12, seed 7` | In place of a house: a dock at the foot of a cliff over the sea, the site's one building, its boathouse's `at` placing it (no `at:`). The site's x runs along the face, z into the cliff, y 0 the clifftop's walking level: the water fills the site's front `16 reach` deep, `water 3 deep` over a gravel bed; the cliff stands behind it `13 deep` and `7 high` over the water, its rock stone, andesite and cobblestone by a fixed pattern (`seed 7`), `rough face 12` of every hundred face blocks set a block back, under 2 rows of dirt and a grass top, `58 long` from the site's left. The site must be the cliff and its water exactly (`site: 58x29 blocks`). Its `cliff stair:` and `boathouse:` lines are needed; its `dock walk:`, `dock slips:`, `hoist:`, `trees:` and `lettering:` lines are its own. |
| `cliff stair` | `cliff stair: 2 wide, head at 17, 3 flights of 2, landings 2 long, foot 2 long, 3 clear` | With `cliff dock:`. A stair `2 wide` cut down the face going right from its first tread at x 17, `3 flights of 2` treads with `landings 2 long` between, the face's row left as a parapet of the walls' wall block; at its foot a tunnel `2 long` onto the deck, `3 clear` rows under the rock, a lantern hung in each column; lantern gateposts either side of the head, a lantern on the parapet over each landing. The flights must come down to the deck. |
| `dock walk` | `dock walk: 3 wide, from 6, spruce planks deck, spruce log piles every 3, spruce fence rail from 7 to 28, gap 12 to 14, lantern posts at 6 and 18 and 28` | With `cliff dock:`. A walkway `3 wide` along the cliff's foot on the water `from 6` to the last finger, its `deck` block, `piles` under its outer edge `every 3`, a `rail` on that edge from x to x but a `gap` (under the hoist's hook), `lantern posts` (two of the rail's posts and a lantern) on the rail at those x. |
| `dock slips` | `dock slips: 4, 3 wide, fingers 2 wide, 9 long, boats in 1 and 3, boats 5 long` | With `cliff dock:`. `4` slips `3 wide` between finger piers `2 wide` running `9 long` out from the walkway, the first a block past the stair's foot; piles under each finger, mooring posts at their tips and halfway, a lantern on alternate tips; a boat (a hull of oak slabs and stairs `5 long`, a fence mast and a lantern) in each slip named, counted from the left. |
| `boathouse` | `boathouse: 9 wide, 7 deep, at 6 18, 3 stone rows, 2 timber rows, door 3 back, loading bay 3 to 5` | With `cliff dock:`. On the clifftop, `9 wide` and `7 deep` from its front-left corner `at 6 18`: a foot course and stone rows of the theme's walls (`3 stone rows`), timber corner posts, `2 timber rows` of planks between posts with panes, the theme's door in the right wall `3 back` from its front with lantern posts either side, a `loading bay` 3 rows high open in the front wall (counted from its left), a low gable of the theme's roof along x a block out all round over a tie beam and a hanging lantern, chests and barrels inside, paving to the stair head. |
| `hoist` | YAML `hoist: {at: 7, hook: 3}`; line `hoist: at 7, hook 3 out` | With `cliff dock:`. A timber post against the boathouse's front `at 7` from its left, an arm over the edge to the hook `3 out` from the face, a chain down to a barrel over the walkway, barrels under it. |
| `lettering` | YAML `lettering: {text: järngård, letters: polished blackstone, panel: stone}`; line `lettering: JÄRNGÅRD, polished blackstone letters, on a stone panel` | With `cliff dock:`. The word in 4-high block capitals of the `letters` block, the umlaut's dots and the ring in two rows over them, inlaid flush in a flat `panel` over the clear face right of the stair's foot, from the deck up to the top face row, the word in its middle (letters J, A, R, N, G, D, Ä, Å so far); the cliff must be long enough for it. |
| `path network` | `path network: 5 wide, walk 3 wide, finished, corner at -15 -12, stone bricks edges, weathered, chiseled stone bricks inlays, chiseled stone bricks centres` | In place of a house: paths laid from centreline waypoints over shaped ground, filling the site (no `at:`). Every place on its lines is in game: `corner at -15 -12` says where the site's front-left corner is. Each path `5 wide`, the middle `walk 3 wide` and an edge row each side; `finished` lays the walk from the `walk mix:`, the edge rows of the `edges` block (`weathered`: cracked and mossy mixed in), the `inlays` block in the edge rows where a run crosses an in-game line ending in 5 and the `centres` block at each junction's and the landing's middle, and a lantern post on each post spot; `rough dirt path` (any block) lays every cell of that block, its slab for half steps (none for dirt path), a torch on the ground on each post spot; `markers` lays the plan in yellow (centreline), white (walk) and red (edge) wool on flat grass. Its other lines are its own. See [Toward greymantle: the path](#toward-greymantle-the-path). |
| `walk mix` | `walk mix: chevron bands 2, dark polished andesite 50 then andesite 20, light stone bricks 46 then cracked stone bricks 15, plain stone bricks 32 then polished andesite 30, at most 2 of a block in a row, at most 3 of a look in a row, salt my-path` | With `path network:`. Each walk block picked from its chevron band's blocks by weight (`dark` and `light` in turn, bands `2` along the centreline less the distance out from it, so they bend into Vs; `plain` off the routes, on the landing's sides), by a checksum of its in-game place and the `salt`; then the middle of any run along x or z longer than `at most 2` of one block or `at most 3` of one look (the block less its cracked, mossy and polished) picked again. |
| `path posts` | `path posts: every 10, in pairs, 2 apart, stone bricks body, stone brick wall shaft 2 high` | With `path network:`. A post where a run crosses an in-game line ending in 0 (`every 10`), on each edge row (`in pairs`; else one, its side by the tens digit), none within 4 of a junction nor `2 apart` from another post or a stamped bridge's bank-end post; a `body` block, a `shaft` that high and a lantern on top. Junction posts on a crossing's four inner corners, a tee's branch mouth and far edge row. |
| `route` | YAML `route: [{through: [2 24, 2 4, 8 -2]}]`; line `route: through 2 24 then 2 4 then 8 -2 then 49 -2` | With `path network:`, a line a path. Its centreline from waypoint to waypoint a block at a time, never diagonally (a 45-degree run a staircase); a corner waypoint gets the square round it; walk wins over edge where pieces overlap. |
| `junction` | `junction: cross at 2 16`, `junction: tee at 32 -2, branch to the back` | With `path network:`, a line each. A crossing's or a tee's middle (the `centres` block) and its posts; a tee's branch side. |
| `landing` | `landing: from -1 23 to 5 27, posts at -1 23 then 5 23` | With `path network:`. A pad between those corners, its outer ring edge row but where it meets stairs, its posts where it says. |
| `mound` | YAML `mound: {left: 14, right: 25, front: "-10", back: 6, high: 3, run: 2}`; line `mound: left edge 14, right edge 25, front edge -10, back edge 6, 3 high, 1 up every 2` | With `path network:`, a line each. A terraced rise, a block up every `2` in from each edge it says to `3 high`; an edge left out is open (the castle hill: `right edge 16, front edge 28, 6 high, 1 up every 1`). |
| `river` | YAML `river: {left: 62, wide: 17, deep: 3, surface: "-8", bed: gravel}`; line `river: from x 62, 17 wide, 3 deep, surface at -8, gravel bed` | With `path network:`. A channel across the site, its water's surface at that level and its bed `3 deep` under it on a gravel row; the banks either side a block up a block from the surface to the ground's level. |
| `gate stub` | YAML `gate stub: {wide: 4, left: 0, front: 28, rise: 6, gate: 5}`; line `gate stub: 4 wide, from x 0, stairs from z 28, 6 high, gate 5 high` | With `path network:`. A flight of stone-brick stairs up the hill from that z, `6 high`, on a platform before a gate `5 high` through a stub of wall 3 thick with merlons on every other block, its stone bricks a little cracked; the paths stop at the stairs. |
| `path bridge` | `path bridge: path_bridge.mason.yaml at 47 -8 -10` | With `path network:`. Another Mason file beside it (a bridge) stamped with its corner at that in-game place, its ground with it; the paths stop at its deck and keep their posts from its bank-end posts. |
| `ship` | `ship: 26 long, beam 7, draught 3, deck 1, gunwale 2, bow 8 long, bow power 0.6, stern 3 long, transom 5 wide, bilge 0 then 1 then 2, dark oak planks hull, oak planks deck, pale oak planks wale on row 0, stern at 21 -8, bow to the west, corner at -14 63 -16` | In place of a house: a ship afloat, its hull built row by row from the water up (the bow tapering over its `bow` rows by `bow power`, the stern to the `transom`, the `bilge` rows narrowing below the water), the deck `deck` above the water and the bulwark `gunwale` above that, the `wale` block on its row. Places along the ship are *u* from the stern, *h* up from the water and *v* across (+ the dock side); `stern at` puts the stern and centreline in game, and `corner at` says where the site's corner is in game. Its other lines are its own. See [Toward greymantle: the ship at the crane berth](#toward-greymantle-the-ship-at-the-crane-berth). |
| `ship castle` | `ship castle: from 0 to 6, on row 2, 3 rows, pale oak planks walls, oak planks floor, oak fence rail, dark oak log posts, windows at 0 2 -1 then 0 2 1` | With `ship:`, one line for each castle, stern tier first: a raised deck from *u* to *u* on its row, walls of its rows round it with posts at the corners, a fence rail on top, glass panes at the windows (*u h v*). |
| `ship doors` | `ship doors: oak door at 6 2 -u then 22 2 +u` | With `ship:`. Doors in the castles' end walls at *u h*, facing toward the stern (`-u`) or the bow (`+u`). |
| `hold ports` | `hold ports: polished blackstone at 9 then 12 then 16 then 19, on row 0` | With `ship:`. That block in both hull sides at each *u* on its row. |
| `bowsprit` | YAML `bowsprit: {long: 2, row: 4, block: stripped oak log}`; line `bowsprit: 2 long, on row 4, stripped oak log` | With `ship:`. A spar out beyond the stem on its row. |
| `stern lanterns` | YAML `stern lanterns: {row: 9, across: 2}`; line `stern lanterns: on row 9, at 2 across` | With `ship:`. Lanterns on the top castle's stern corners, that far each side of the centreline. |
| `rudder` | `rudder: rows -2 to 2, dark oak planks` | With `ship:`. A rudder behind the stern on those rows. |
| `gangway` | YAML `gangway: {at: 14, wood: oak}`; line `gangway: at 14, oak` | With `ship:`. A gap in the dock-side bulwark at *u*, with a slab gangway of that wood down to the walkway. |
| `mast` | `mast: at 12, rows 2 to 20, stripped oak log` | With `ship:`. A mast on the centreline at *u* over those rows. |
| `pattern sail` | `pattern sail: rows 4 up, stripped oak log yard, white wool w, black wool b, bbbbbbbbb then bbwwwwwbb then ...` | With `mast:`. A square sail across the beam at the mast, its bottom that many rows above the deck, drawn from its rows (top first, one letter a block, each letter's block named before it), a yard of that block along its top. |
| `pennant` | YAML `pennant: {block: black banner, row: 20, side: water}`; line `pennant: black banner, on row 20, on the water side` | With `mast:`. A banner on the mast at that row. |
| `ship things` | `ship things: red bed facing +v at 1 2 0, candle x2 at 3 3 -1, dark oak trapdoor facing +u open at 5 6 0, bell along v at 24 5 0` (YAML a `label` and a `things` list) | With `ship:`, a repeated line: blocks set at *u h v* inside or on the ship, only into air, each with its count (`x2`), facing, half (`top`), `open`, `hanging` or axis (`along v`). Its label names the group in `<name>_decor_materials.txt`, the list of what to bring written beside the 3D files. |
| `berth` | YAML `berth: {file: cliff_dock.mason.yaml, at: "-6 70 -16", west: "-14", deep: 6}`; line `berth: cliff_dock.mason.yaml, at -6 70 -16, west to -14, water 6 deep` | With `ship:`. Another Mason file beside it (a dock) stamped round the ship with its corner at that in-game place, its cliff, water and bed run on west to that x and its water deepened to that many blocks, its piles carried down. |
| `vault house` | `vault house: 10 wide, 12 deep, walls 10 tall, ridge front to back, band on row 5, loft on row 6, corner at 2 2, walking level y 93, stone bricks walls, cobblestone base, polished andesite band, chiseled stone bricks quoins, deepslate tiles roof, smooth stone floor, spruce planks loft floor, stone bricks loft slab, weathered 70 stone bricks then 18 cracked stone bricks then 12 mossy stone bricks, salt kit` | In place of a house: a stone house over standard chunk vaults (`blockrender/mason/vault_house.py`), its places its own (x from its left wall, z from its front wall, y the row over its walk), `corner at` its front-left corner on the site. Walls `10 tall` with a base row, a `band` row and quoins every other row, a floor row, a `loft` floor 2 thick, a flush gable roof of the roof block's stairs with its ridge `front to back` or `left to right` and a ridge cap of its slabs; `weathered` mixes the walls' block, everywhere in the file, by each block's place in game (`walking level y`, `salt`). Its other lines are its own. |
| `chunk vault` | `chunk vault: corner at -2 14, turned swap, copper column D2, hatch spruce trapdoor` | With `vault house:` or `vault plot:`, one line for each chunk: the standard chunk vault (`blockrender/mason/chunk_vault.py`: hall rows that join the neighbours', a ring, the core with its stair, 30 to 36 double chests) with its chunk's corner at that place, in one of its 8 turns; its stair comes up through the house's floor, or under a closed `hatch` in the yard. `core in 2` picks another core (`corner`, `out 1`, `in 2`, `in 4`, `middle`, `deep straight`, `deep u`), `no slots` (`slots none`) leaves the copper chests out, `golems at 1 3` stands a golem at those slots only. `copper column D2` (YAML `copper column: D2`) makes that chest column (its bay's letter, its number along the run from 1) the vault's one copper column: a double copper chest at its foot (the bottom row, g-7), its other 2 double chests kept over it, its golem on the strip in front, and its hopper column in the wall directly behind it (the ring, or the core wall behind a core-face column) from g-1 down to the chest's row, the last hopper pointing sideways into the chest's back; `cell 2` puts the hoppers behind the column's second cell; `bay holding: [terracotta, white glazed terracotta, ...]` names the goods of its golem bay, the column's 10 nearest double chests in the lower two rows by walking distance from its golem (the ones it tries first), nearest first, exactly one a chest (left out, they are `main goods 1..10`), and `overflow holding: [...]` the goods of the further chests, sorted more slowly or filled by hand: the further lower-row chests nearest first, then the third row, a later expansion (the rest read `further chest` or `third row, later expansion`); `line 9 -1 7 then 9 -2 7 then 14 -2 7 barrel at 9 0 7` feeds its top from a barrel on a vault plot (under a vault house, a `deposit feed:` line does). A line that names no copper column gets no copper chest; a second is refused. `slots 1 3 5 13` fits copper chests in the older 13 wall slots (in a pillar's foot, or on the walk in the core wall) with golems and hopper columns, for the buildings that list them; `no slots` (`slots none`) says none. An own core in place of a standard one: `own stair from 10 3 to 10 9, stair top at row 0, headroom 3, landing at 10 2 then 10 3, door at 9 3 facing -x, arches at 10 1, approach at 10 10, solid at 9 11, pillars at 2 2 then ..., building floor from 5 7 to 10 10, run W +x from 2 4 to 2 11` (a run a bay of chest columns along those cells, facing that way; repeated in YAML `runs`). `copper E at 11 8 facing +x golem at 12 8 line 9 -1 10 then 11 -1 10 barrel at 9 0 10` (or `copper 3`, a standard slot, with its own `line` and `barrel`) fits a copper chest there, its golem, its hopper column and line up to the barrel (YAML `coppers`). |
| `vault ground` | `vault ground: grass block yard from 0 0 to 11 27, gravel lanes, under the wall from x 12, sealed at x 13, stone bricks seal` | With `chunk vault:`. The floor row over every vault's chunk, the yard block inside its square and the lanes' round it, left out `under the wall` (`from x 12`, `from z 12`, `from 9 9`; `to x -3`, `to z -3` for a wall on the left or the front) where a wall's foundation stands on the vault; each `sealed` hall row filled with a 1-thick wall. |
| `house doors` | `house doors: dark oak door, front 2 wide at 4, left at 9` | With `vault house:`. A front door of leaves at x, a lintel of the band's block over each, and single doors in the side walls at z. |
| `house windows` | `house windows: glass pane, 2 tall from row 1, front at 2 then 7, left at 4 then 8` | With `vault house:`. Panes in each wall named at those places. |
| `gable windows` | `gable windows: iron bars, at 3 then 4` | With `vault house:`. That block in both gable heads on the first roof row. |
| `storage stacks` | `storage stacks: chest, 3 high from row 6, framed, +x at 1 1 then 1 3, spruce log posts at 1 2` (YAML `columns` a list) | With `vault house:`, a repeated line: columns of chests or barrels facing as said, an item frame on each chest's face if `framed`, posts between them. |
| `house things` | `house things: water cauldron at 1 0 1 to 1 0 3, loom facing +x at 3 0 10, ladder facing -x on +x at 8 0 10 to 8 6 10, air at 4 0 4 to 5 2 4` (YAML a `label` and a `things` list) | With `vault house:`, a repeated line: blocks set at places (`to` a box, `then` more places; `air` clears them) in the order written, each facing, `on` a wall, `along` an axis, `top`, `hanging` or `open`. |
| `deposit feed` | `deposit feed: vault 1, column D2, barrel at 5 2, line 5 -1 2 then 5 -2 2 then 4 -2 2` | With `chunk vault:`, a repeated line: a barrel on the walk with an item frame and its hopper line to the copper chest of that vault's copper column (`column D2`) or older slot (`slot 5`), straight down when the barrel stands over its hopper column, else along the corners of its `line`, which never climbs and ends on the column's top at g-2. |
| `vault plot` | `vault plot: stone fill from row -9 to -11` (`bare` for none) | In place of a house: standard chunk vaults with no house over them (`blockrender/mason/vault_house.py`), the site its box: its `chunk vault:` lines, `vault ground:`, `stamp:` and `house things:` in that order, the copper chests fitted last; `stone fill` fills natural stone under every vault's chunk between those rows. The standard's own drawings (`scenes/greymantle/vault/`). |
| `stamp` | `stamp: ../farmhouse_ranch/cottage_white_pale_oak.variant.toml, at 0 0 0, mirrored, rows from -1` | With `vault plot:`, a repeated line: another Mason file (or variant) built and set down with its site's corner at that place, `mirrored` across its x, only its rows from that one up (its own cellar left out). |
| `animal pens` | `animal pens: inside 2 to 13 from left and 2 to 45 from front, corner kept clear 2 to 3 from left and 44 to 45 from front, fence along the front at 2, fence along the right at 13, gate 2 wide at 7 between piers 3 high, entry lane 3 to 4, airlock gate at 6, keeper spur at 2, gravel lanes on the front and right` | In place of a house: a dirt path over the ground `inside` its square (a `corner kept clear` for a tower), a single oak fence along the front and the right, the main `gate` of oak fence gates between stone brick `piers` with a lantern on each, the `entry lane` under it closed by an `airlock gate` (the x of its column), the `keeper spur` the pens' gates open onto, and gravel on the site's border on the sides named. Its `animal pen:` and `service spot:` lines are its own. |
| `animal pen` | YAML `animal pen: {animals: sheep, wide: 9, deep: 11, at: 4 14, shade: yes}`; line `animal pen: sheep, 9 wide, 11 deep, at 4 14, shade` | With `animal pens:`, one line for each pen, front to back: a pen of grass inside its fence ring, its corner `at`; its gate in the left fence at its front row into a double-gate airlock, a trough of two water cauldrons in its front right corner, lanterns on the ring's right-hand corners; `shade` a pergola of oak log posts under an oak slab roof in its back left corner with hay beside it, `coop` a raised spruce hen house on stilts with a ramp, nest hoppers over an egg chest, perches, a seed feeder and a dust bath; its animals (`12 animals`, or as many as its floor allows) spread over the free floor, entities left out of the 3D files. |
| `service spot` | `service spot: 3 wide, 2 deep, at 10 3, water cauldrons at 12 3 and 12 4, barrel at 11 3, chest at 11 4 facing left` | With `animal pens:`. Gravel on its square and the things named on it, each at its place. |
| `enchanting tower` | `enchanting tower: 11 wide, chamfers of 3, 3 storeys of 6 rows, floors 2 thick, polished diorite trim, polished diorite and smooth stone checkered floors, enchanting room 4 tall under a dark oak planks ceiling, quoins every 3 rows from row 1, windows 2 tall from row 1, sills on storeys 1 and 2, chiseled stone bricks door head, diorite wall lantern posts 2 either side of the door, purple stained glass between posts, amethyst block caps` | In place of `box:`: an octagonal tower from its `at:` corner, its corners cut by the `chamfers`, `storeys` walked on floors `2 thick` with `checkered floors` inside, a diorite string course at each floor; the top storey is the `enchanting room`, its own height under its `ceiling`, diorite posts at the octagon's corners with the glass `between posts` and `caps` on them, a corbel ring of the trim's stairs round the deck. `quoins` of the trim at the octagon's vertices; a pane in each flat face, none over the door, `sills` on the storeys named; the theme's door under its `door head`, `lantern posts` either side of it. Its `bell spire:` and `enchanting room:` lines are needed; `winding stair:` is its own. |
| `bell spire` | `bell spire: stages of 2 then 3 then 3 then 3 then 3 rows, chamfers 3 then 3 then 2 then 2 then 1, eaves 1 out, bell chamber in the lowest 2 stages, bell 3 up on a spruce log beam, purple stained glass lucarnes, polished diorite then amethyst block then amethyst cluster finial` | With `enchanting tower:`. A spire of the theme's roof over the deck in octagonal `stages`, each a block in with its own chamfer, an eave row `out` under them; the `bell chamber` hollow in its lowest stages, the `bell` hung from a `beam` across it, `lucarnes` of glass in its four flat faces; the `finial` blocks on the point, one over another. |
| `enchanting room` | `enchanting room: table in the middle, bookshelves in a ring of 2, 15 bookshelves, amethyst block corners with amethyst cluster, candles on the side and back shelves, amethyst block inlay round the table` | With `enchanting tower:`. The enchanting table in the middle of the top storey, its `bookshelves` 2 high in a ring a block of air out from it, the front gap left open; `corners` of the ring a block with a cluster on top, `candles` on the shelves' tops, an `inlay` in the floor round the table. |
| `winding stair` | `winding stair: round the walls from 1 right of the middle at the back going right, rail kept off 2 in from the door, polished andesite stairs treads, polished andesite landings, stone brick wall rails, spruce fence rails upstairs` | With `enchanting tower:`. A stair in the lane along the octagon's wall, from the place named `going` round, 3 `treads` up each flat face and a flat landing across each chamfer, a lap over the lower storeys, cut through the floors; `rails` round the openings (`rails upstairs` above the ground floor), the rail `kept off` the cells by the door. |
| `arches` | YAML `arches: {count: 3, wide: 17}`; line `arches: 3, 17 wide` | On a bridge. The body solid from the ground to the deck, with this many arched openings this wide through it, front to back, on piers 3 thick between them (`on piers 2 thick`), in the middle of the bridge, the ends left over solid; each opening's top a half ellipse from the ground at its sides to its crown 3 rows under the walking level, each step of it an upside-down stair; a block on the line rings each opening on both faces with it (`arches: 3, 17 wide, polished diorite`). `smooth` steps each opening's top in half blocks instead, its crown's underside 2.5 under the walking level: from the crown outward runs of two columns each half a block lower (top slabs, then whole blocks, ...) while the half ellipse allows, then a stair a column, each a block lower, down to a stair on the springing line; the slabs and stairs of the ring's block on the faces, of the walls' between (`arches: 3, 17 wide, polished diorite, smooth`; at least 5 wide). |
| `piers` | YAML `piers: {count: 2, thick: 3}`; line `piers: 2, 3 thick` | On a bridge. This many piers this thick along the bridge (3 if not said), from the ground to under the deck, as wide as it, the bays between open, a solid end at each end as long as a pier is thick, the bays equal; `11 apart` says the bays, the ends taking what is left (`piers: 2, 3 thick, 11 apart`). `1 wider` makes each pier a block wider than the deck on both sides; `cutwaters` sets a nose on each face at its middle (an odd thickness), the foot's block from the riverbed up to the water and a stair of the walls on it, pointing out; `dark oak log caps` lays a row of that block across its top, a row free over it under the deck (`piers: 2, 3 thick, 1 wider, cutwaters, dark oak log caps`). `piers: 0` is a bridge on its two solid ends alone, as long as `3 thick` says, open between. On a river, `set into the bed` sets the ends and piers a row into the bed, as footings are, the ends' bottom row the foot's block right through and the piers' bottom row over the water the walls'. |
| `plan` | `plan: round` | Optional. The box's shape seen from above, filling its square: `round` (a Minecraft circle: the cells whose middles lie within half the width of the middle, 7 wide rows 3, 5, 7, 7, 7, 5, 3; `circle`, `circular` the same) or `octagon` (its corners cut at 45 degrees as far in as a regular octagon's, width / (2 + 1.41) to the nearest block: 7 wide 2 in, 9 and 11 wide 3; `octagonal` the same). The walls, floors, foot, band, band at the top, weathering, plinth, storeys set back and a flat roof's slabs, parapet and merlons follow it; a spire over it is a cone of rings of the same shape; the door and windows go in its four flat faces (see [How a round plan is built](#how-a-round-plan-is-built)). The box is as wide as it is deep, at least 5. Left out, or `square`, the box's square. `shape:` is `plan:`. |
| `storeys` | YAML `storeys: {count: 6, set back: 2 every 2 storeys}`; line `storeys: 2` | Optional. How many storeys are stacked, each as tall as `box:` says, with a floor between them. Left out, one. `set back 2 every 2 storeys` steps them in, tier by tier: every 2 storeys the walls stand 2 blocks further in on every side, the floor round them a terrace (`storeys: 6, set back 2 every 2 storeys`; `every storey` or left out, each storey; `stepping in` and `stepped in` are the same). Each side may have its own: `set back 4 at the sides, 1 at the front` steps in 4 at the left and right and 1 at the front, a side not named not at all (here the back, sheer from the ground to the top); `4 then 3` is 4 for the first tier and 3 more for the next, the last number again for any after (`storeys: 3, set back 4 then 3 at the sides, 1 at the front`; `at the left`, `at the right`, `at the back`; `none at the back` says it). |
| `tiers` | `tiers: storey 3, deepslate bricks, 2 thick, iron block bands at rows 1 and 4, iron block corners up to the merlons, polished deepslate lid over the walls`; YAML a list of those lines | Optional, with `storeys:` set back, once for each storey it changes. That storey's walls of their own block, `deepslate bricks at the foot` a foot of another, `2 thick` walls (the room inside them smaller), `bands at rows 1 and 4` rows of a block round it, `corners up to the merlons` straps at its corners up through the parapet, `lid over the walls` the floor under the roof carried over the walls' tops (it needs `floor: ..., under the roof`). |
| `stairs` | `stairs: oak` | Optional. `stairs: yes` takes the theme's block. A straight flight of stairs up to each floor above, in place of the ladder. The block is made into stairs for you, as for a roof. Add `turning` for a flight that turns round an inside corner on a one-block landing (`stairs: spruce, turning`; `L-shaped` is the same), so a tall storey fits on short walls and keeps clear of doors. Add `winding` for stairs that go round and round just inside the walls, through every floor, from the block beside the front door, a stair up where the way runs straight and a flat landing where it turns (`stairs: winding, stone bricks`; on a round plan its slants are landings; `round the walls` the same; see [How winding stairs are built](#how-winding-stairs-are-built)); `winding round a newel` winds them round a column of their block in the middle of the room instead, the 8 blocks round it, 4 up a lap (`spiral` and `with a newel` the same; the room needs a middle block, an odd width). Add `to the roof` to winding stairs to take them on up through the floor under the roof onto a flat roof's deck (`stairs: winding round a newel, stone, to the roof`; needs `roof: flat` and a floor under the roof; a building `on the roof` keeps the hole). Winding stairs go with storeys set back, round each smaller tier. `outside at the sides` puts the stairs outside instead, with storeys set back: on each terrace that has a terrace over it, a straight flight against each side of the tier standing on it, climbing from the back toward the front, solid under, to a landing level with the terrace above, the parapet open beside the landing and a door out of the tier under it; the ladder stays the way up inside (`stairs: stone bricks, outside at the sides`; `outside on the left`, `outside`; see [How storeys set back are built](#how-storeys-set-back-are-built)). Needs `storeys:` of 2 or more. `staircase:` is `stairs:`. `over the door` lets a straight flight pass over the block just inside a door or in front of a hearth once a stair is 3 rows up (`stairs: spruce, over the door`). Also `climbing to the left`, `over the stairs down`, `top step in the floor`, `on stringers of spruce planks`, `curved`, `with barrels under it, 2 high`, `railed with spruce fence`: see [How shops, taverns and kilns are said](#how-shops-taverns-and-kilns-are-said). `switching back` runs the first storey's flight along the inside of the back wall climbing to the right (`2 from the left` starts it that far in) and each next a row in front, climbing the other way; `from storey 3` starts them there, a stair tower the way up below; each flight is its own storey's rise, so storeys of other heights work, and a set-back tier's flight stays inside its walls (YAML `stairs: {block: stone bricks, switching back: yes, from storey: 3, from the left: 9, top step in the floor: yes}`). |
| `flight` | `flight: stone bricks, 0 from left, 7 from front, 8 to the right, railed with stone brick wall`; YAML a list of those lines | Optional, once for each flight (in place of the ladder). A flight of stairs from that place in the room (`upstairs` or `on storey 2` from that floor), in legs that each climb a tread a block (`8 to the right`, `5 to the front, 1 to the right`), each tread facing the next; `off to the back` steps off the top that way; `solid under` fills under the treads; `railed with X` sets a rail of that block round the opening above. Three rows over each tread stay clear. |
| `at` | YAML `at: {left: 2, front: 3}`; line `at: 2 from left, 3 from front` | Optional. Where the house's front-left corner sits on the site: the box's, or with a wing (or a tower outside) on the left, the corner of the box and wing (or tower) together. Left out (or `at: middle`), the house is in the middle of the site. A corner of the plot stands it there, inside the lane, with room for its eaves (`at: back right`; `front left`, `front right`, `back left`; `the back right corner of the site` is the same), and an edge stands it in that edge's middle (`at: back`; `front`, `left`, `right`). A second building needs one, and may say `against the house, back right`: against the house's back wall, sharing it, at its right end, its right side in line with the house's: the wall first, then which end of it (`against the house, right back` is the right wall at its back end), or the wall alone for its middle (`against the house, back`); any other building may be named in place of the house (`against the shed, right`). `against: house, back right` is the same line, written short. `right of the house` (or `left of`, `behind`) is against that wall at its front (behind: its left) end, and `on the roof` on the house's flat roof, in the middle of its deck, or on a bridge's deck (`on the bridge`, its floor the deck, its walls on the deck's edges when as big; see [How a second building is built](#how-a-second-building-is-built)). `over the house, back right` stands it over the house and every building that opens into it, a storey on them, its back right corner on their plan's: the roofs below stop round it and a ladder climbs to it (see [How a storey over part of the plan is built](#how-a-storey-over-part-of-the-plan-is-built)). |
| `foundation` | YAML `foundation: {type: raised, height: 1, block: cobblestone}` or the same keys on lines of their own; line `foundation: raised, 1 high, cobblestone` (sunk, `foundation: sunk, 1 deep`) | Optional. What the box stands on. `type: raised` lifts it onto a solid plinth `height` blocks above the ground, with a step up at the front; `block` is the plinth's block, the theme's `foundation:` block when left out (plain: cobblestone); `set into ground: yes` (line `set into the ground`) carries the podium down into the ground's row too; `steps: stone brick` (line `stone brick steps`) makes the steps of that block's stairs. `type: sunk` sets the box `height` blocks into the ground: the floor is that far below the grass; a sunk foundation has no `block`, `steps` or `set into ground`. `height` is needed either way. (`raised:` and `sunk:` were this word's two old halves: either now stops with a message saying how to write it.) |
| `cellar` | YAML `cellar: {tall: 3, stairs down: yes}`; line `cellar: 3 tall` | Optional. A storey under the ground floor with this many blocks of headroom, reached by a ladder, or with `stairs down` by a flight of stairs along the back wall (`spruce stairs down` of that block; see [How a cellar is built](#how-a-cellar-is-built)). The cellar is under the box only (not a wing or patio); `under the whole site` digs it under the whole plot instead, its walls on the site's edge (`cellar: 4 tall, under the whole site`; `under the whole plot`, `under the site` are the same). A block on the line makes its walls and floor of that block, not the house's walls' and floor's (`cellar: 4 tall, under the whole site, deepslate bricks`; `of deepslate bricks` is the same). A box can be sunk or have a cellar, not both. `basement:` and `undercroft:` are `cellar:`; a storage vault of chests under a farm is `vault:`. Also `climbing to the left`, `along the left wall`, `railed with spruce fence`, `closed with cobblestone`, its own floor, courses at the foot and top and `dark oak beams at 2 and 5 from left`: see [How shops, taverns and kilns are said](#how-shops-taverns-and-kilns-are-said). |
| `vault` | `vault: 6 deep` | Optional, in a yard, once. A storage vault dug under the whole site, its walk this many rows under the ground (y -6), its ring of walls on the site's edge of deepslate bricks (`of stone bricks`), a course of the trim (deepslate tiles; `deepslate tile trim`) at the walk and the cornice and a band (polished diorite; `polished diorite band`) between, a floor of polished deepslate on a stone brick slab (`polished deepslate floor`, `stone brick slab`), the slab its ceiling too, under each building's rooms its walls' block. The chests, the stair and the rest are the lines below (see [How a storage vault is built](#how-a-storage-vault-is-built)). |
| `chest walls` | `chest walls: left 4 to 11, 3 high, frames holding potato, wheat`; YAML a list of those lines | With `vault:`, said once for each run. Chests against that wall of the vault from 4 to 11 along it: two chests, a post of the trim, two chests, each column 3 high (`2 high`) under an item frame (`frames holding ...`, an item in each frame in turn); a run ending 3 blocks or fewer from a corner fills the rest with posts; in front of the chests the walk is sunk a row, an item frame in it under each pair (`strip frames holding sugar, paper`, an item in each in turn), a step up out of it by the last post. `chest wall:` is the same. |
| `chest spine` | `chest spine: 5 from left, 5 to 12 from front` | With `vault:`, any number. A spine of chests down the vault on a core of the walls' block, chests 2 high (`3 high`) on both sides facing out, in pairs between trim posts, a frame over each column; `across 5 from front, 3 to 10 from left` runs one left to right. `right frames holding potato, beetroot` (or `left`, `front`, `back` across) puts an item in each of that face's frames in turn along the spine; `spare` leaves one empty (in `chest walls` too). |
| `vault stair` | `vault stair: 10 from left, 4 to 10 from front, door on the left` | With `vault:`, once. A straight flight up from the walk to the building over it, a tread a row up at each block, the first on the walk and the top step in the floor, so it is as long as the vault is deep (an error otherwise); in a core 3 wide from 3 blocks before it to 1 past it, a lantern landing at its foot and an iron door beside the landing (`door on the right`), a button either side. `10 to 4` climbs toward the front, `across 6 from front, 3 to 9 from left` left to right. |
| `sorting` | `sorting: 3 3 facing back, golem on the left, fed from above` | With `vault:`, any number. A copper chest on the walk at (3, 3) facing that way, a copper golem beside it (`golem on the left`, `on the right` seen from behind the chest, or `in front`, the plain place); `fed from above` drops a line of hoppers into it from the floor over it. `sorting: column at 6 8 and 6 9, facing right, fed at 6 9, barrel at 7 1 10, line 7 0 10 then 7 -1 10 then 7 -1 9 then 5 -1 9` puts the vault's one copper chest at the foot of that chest column instead, fed from behind, as the `copper column` word. |
| `vault lanterns` | `vault lanterns: 3 8, 5 4` | With `vault:`. A lantern hanging from the cornice's row over each x z named. |
| `walls` | YAML `walls: {block: stone bricks, foot: cobblestone, upstairs: spruce}`, `walls: {block: stone bricks, foot: cobblestone, foot rows: 2, thick: 3, pilasters: 3, recessed: 1}`; line `walls: stone bricks, cobblestone at the foot, spruce upstairs` | Optional. The block the walls are made of; the theme's if left out (plain: stone bricks). A block marked `at the foot` is the bottom row of the ground storey's walls, a base course (`at the bottom` is the same); `no foot` means none, over a theme's; `cobblestone 2 high at the foot` makes it that many rows, 1 to 4 (`cobblestone at the foot 2 high` the same; YAML `foot rows: 2`). A block marked `upstairs` is the walls of every storey above the ground storey; it needs `storeys:` of 2 or more (`upstairs spruce` is the same). Any of the three may be left out, in any order. Add `weathered` to mix cracked and mossy blocks into them (`walls: stone bricks, weathered`, or `walls: weathered stone bricks`; `worn` is the same); `not weathered` keeps a theme's weathering off. A block marked `band at the upper floor` is one row of it round the walls, level with the floor between the ground storey and the one above (`walls: stone bricks, polished diorite band at the upper floor`); `band under the upper floor` puts it in the ground storey's top row, just under that floor. It needs `storeys:` of 2 or more; as thick as the floor on floors 2 thick. `band at every floor` runs it at each floor between storeys and at the floor under the roof, and round towers standing out or outside at the same rows (`deepslate brick band at every floor`; `at each floor` the same, `under every floor` the rows just under each; it needs 2 storeys or a floor under the roof). `1 high` (or `2 high`) gives a band at a floor that many rows, from the floor's lowest row (`deepslate brick band 1 high at every floor`). A block marked `band at the top` is a band in the walls' top row, or `2 high` in their top two, a crown or a wall plate (`polished diorite band 2 high at the top`; `at the eaves`, `at the head` the same; `stripped spruce log plate` on walls that aren't open is `stripped spruce log band at the top`); `on deepslate brick corbels` (a part of its own, or after the band) stands it on a course of corbels a block out (see [How a band is built](#how-a-band-is-built)). `polished diorite then deepslate brick band at every set-back` runs a band round the face of the tier under each set-back, in the rows of the floor there (and of the floor under the roof), its blocks bottom up a row each, the last for any rows more; `with a plinth` lays the last block again round the tier above in its lowest row, on the walk (YAML `set-back bands: [polished diorite, deepslate bricks], plinth: yes`; it needs storeys set back, and not a wing, a patio or a tower so far; the house's one band).  A block marked `posts every 3` stands one post of it every 3 blocks along each wall, between the corners, the walls' full height (`walls: calcite, dark oak posts every 3 upstairs` on the storeys above the ground one only); `battens` and `studs` are the same as `posts`. A place after them stands them in those walls only (`oak log posts every 3 in the open front`; `at the front`, `at the front and back`, `on the sides`). They are counted from the left (or front) corner; `from the right` counts them from the right corner, and `from the back` along the sides from the back one (`oak log posts every 3 from the right in the open front`). `open` leaves the walls out, the building on its corner posts with a beam along the top of each side (`walls: open`, `none` or `no walls`; `open, on posts` says the same; `no beam` leaves the beam out, the roof on the posts alone; `dark oak log beam` makes it of that block, whatever the posts are, `beam of dark oak logs` the same); `open at the front` (`at the front and back`, `on the sides`) leaves only those walls out, as a stable's front (see [How open walls are built](#how-open-walls-are-built)).  `buttresses every 8` stands a stepped buttress every 8 blocks along each wall, counted from its left (or front) corner, wherever the wall's column has no door or window and nothing stands outside it: a block wide, a block out from the ground to the row under the eaves with a stair of the walls on it, 2 out for its lowest third (2 rows at least) with a stair on that, its lowest row the foot's block (`stone brick buttresses every 8` names their block; `buttressed every 8` the same); on a wall run, along the field face only, up to the walk's row, none in front of a passage (see [How buttresses are built](#how-buttresses-are-built)). Not with a plan, a wing or open walls so far.  `3 thick` makes the walls 3 blocks thick, inward from their face, on every storey and tier: behind each block of the face its block again, behind a window, door or passage the opening running on through, a floor's edge inside them wall, the ladder on their inside face (`walls: stone bricks, 3 thick`; `3 blocks thick` the same); the box must leave a room inside them; not with a plan, a wing, a jetty, stairs, open walls or a chimney inside so far, nor on a wall run or a bridge, which have thicknesses of their own.  `panels recessed 1 between pilasters 3 wide` sets each face's wall back a block between a pilaster 3 wide at each corner (the corner in it), in each tier from the row above its lowest (on the ground, above the foot) to its top storey's last row of wall, through the floors between; a window, trim or a door in a panel goes back with it, a door whole (`recessed panels between pilasters 3 wide`, `panels set back 1 ...` the same; YAML `pilasters: 3, recessed: 1`; it needs walls thicker than the recess, and not corners standing out, a jetty, buttresses, a batter, towers standing out or outside, or a passage so far; see [How recessed panels are built](#how-recessed-panels-are-built)).  `battered` stands the walls on a sloped foot a block out, from the ground: full rows of the foot's block (the walls' when there is none), then a row of its stairs on top, their backs to the wall; 2 rows (a full row and the stair) unless it says `battered 3 high`, or `battered 1 high` for the stair alone (`with a battered foot`, `battered plinth`, `a batter 2 high` the same). Round a square box's four walls on the ground, round a raised box's plinth, none in front of a door or a passage nor where something already stands (a step, a buttress, a tower); on a wall run, along the field face, a block clear of each tower (see [How a batter is built](#how-a-batter-is-built)). On open walls, `braced with spruce` stands an upside-down stair of that wood beside each post and corner in the row under the beam, and `tie beams` lays a log of the beam's block across the building over each inner pair of posts, a row above the beam. `deepslate brick band 1 high at the top of every floor between storeys` lays the band in the top rows of each storey under another, none under the roof. Also `mixed with stone, andesite and stone bricks`: see [How shops, taverns and kilns are said](#how-shops-taverns-and-kilns-are-said). `band below the set-backs` rings the tier under each set-back floor with the band at every floor, not the tier set back on it. |
| `corners` | `corners: oak logs` | Optional. A post of another block at each of the box's four corners, the full height of the walls. The theme's if left out; with no theme corners, the walls' block. A block marked `upstairs` is the posts of every storey above the ground storey (`corners: stone bricks, dark oak logs upstairs`), and the beam under walls upstairs; it needs `storeys:` of 2 or more, and the ground storey's posts are the line's other block, or the theme's (`dark oak logs upstairs` alone keeps a theme's corners below). `spruce logs on stone bricks` stands each post on a pier of that block, its lowest block (`on stone brick piers`, `on piers of stone bricks`; not with `standing out`). Add `standing out` to make each post a pilaster 2 x 2, standing a block out of both walls, from the ground to the eaves (`corners: stone bricks, standing out`; `sticking out` and `pilasters` are the same, and `2 wide` may be said); not with a wing or a jetty so far. `quoins` sets stones of the line's block in the walls' corners in place of posts, long and short: in courses of 2 rows (`quoins 3 high` for 3) counted from the walls' lowest row, the corner stone and the one beside it along the front or back wall in one course, along the side wall in the next (`corners: polished diorite, quoins 3 high`; `long and short`, `long and short quoins`, `quoined` the same); `every other row` sets the corner stone alone in every other row instead, the walls' block between (`corners: polished andesite, every other row`; `alternate rows` the same). Quoins go up each tier's corners and each tower's but a corbelled turret's, and take the place of the walls' blocks only, never the foot, a band, a window or a door (see [How quoins are built](#how-quoins-are-built)); not with `standing out`, a pier, posts upstairs, a wing or open walls so far. `every other 2 rows` sets the corner stone 2 rows on, 2 off; `from the foot` counts the quoins' courses from the walls' lowest row, the foot included (`corners: polished diorite, every other 2 rows, from the foot`). `over the bands` sets the quoins in the bands' rows too; `none on the set-back tiers` leaves a tier set back with plain corners. |
| `floor` | `floor: oak planks` | Optional. The block of every floor. A block marked `upstairs` is the floors between storeys (`floor: smooth stone, spruce upstairs`); it needs `storeys:` of 2 or more. Left out, the theme's; with no theme floor, the ground floor is the walls' block and any floor between storeys is oak planks. `2 thick` makes every floor above the ground two rows, the walls' block under the floor's (`floor: spruce, 2 thick`; `2 blocks thick` is the same); a storey's `tall` is still its room, so it is 4 + 2 = 6 floor to floor. A block marked `under the roof` lays a floor over the top storey too, as thick as the others, the walls carried up round it and the roof on it: a garret floor or a roof deck (`floor: spruce, 2 thick, stone bricks under the roof`; `under the roof` alone is the floors upstairs' block); not with a half storey. A theme gives the floors' blocks only. `inside the walls` lays the ground floor inside the walls only, and out under any open wall. Also `ceiling at the plate`, `ceiling over the walls`, `slatted`, `cobblestone under the walls`: see [How shops, taverns and kilns are said](#how-shops-taverns-and-kilns-are-said). `lines of polished diorite every 4` lays that block in the ground floor where the count across plus the count back is a whole number of 4s, diagonal lines (`the other way`: across less back), never under a tower's doorway; YAML `lines: polished diorite every 5 the other way`. `smooth stone on the terraces` (YAML `terraces: smooth stone`) paves the terraces of storeys set back. |
| `wing` | YAML `wing: {wall: right, wide: 5, deep: 3}`; line `wing: right, 5 wide, 3 deep` | Optional. A second, smaller box joined to the box's `right` or `left` side, making an L-shaped plan. `5 wide` is how far it sticks out from the box; it can be as deep as the box but no deeper. It has the box's height, storeys, walls, corners and floor, and a roof of the same style. `1 storey` makes it lower than a taller box (`wing: left, 5 wide, 3 deep, 1 storey`); it can have fewer storeys than the box, not more. `back` makes it a cross wing out of the middle of the box's back wall, a T-shaped plan: `wing: back, 7 wide, 4 deep` is 7 wide along that wall (3 or more, no wider than the box) and sticks out 4 behind it, its roof running back from the box so a gable's ridge crosses the box's (see [How a wing is built](#how-a-wing-is-built)). `11 tall` gives a wing at the back walls of their own height, on a house of one storey: taller, they go up through the box's roof and its gable rises out of the box's slope (`wing: back, 7 wide, 4 deep, 11 tall`). |
| `door` | YAML `door: {wall: front, block: oak}`; line `door: front, oak` | Optional. A two-high door in the middle of the front wall. The block is made into a door for you (`oak` and `oak door` both mean an oak door); left out, it is the theme's (plain: oak). The places are `front`, `back`, `left` and `right` (the middle of that wall of the box) and, with a wing, `wing front` (the middle of the wing's front wall); `doors: front and back, oak` makes two. Left out, the place is `front`. `2 wide` makes every door on the line a pair side by side (`door: front, dark oak, 2 wide`); a door is 1 or 2 wide. `1 right of the middle` moves every door on the line along its wall (`left` or `right` in a front or back wall, as seen from inside, looking out the front: -x or +x; `front` or `back` in a side wall; `of the middle` may be left out). `arched` puts a pointed arch over every door on the line, which must be 2 wide (`door: front, 2 wide, arched`; `pointed` is the same). A place marked `upstairs` is a door in that wall of every storey above the ground one, opening onto a ledge (`doors: front and back upstairs`; `upstairs at the back` is the same); the line's block, width, move and arch are for it too. `polished diorite jambs` sets a column of that block either side of each door, `chiseled stone bricks head` a row over it, and `torches either side` a wall torch on the face either side (`door: front, polished diorite jambs, chiseled stone bricks head, torches either side`). Also `left 1 back`, `left open`, `dark oak log head`: see [How shops, taverns and kilns are said](#how-shops-taverns-and-kilns-are-said). `polished andesite threshold` lays the floor's row under each door of that block; `torches beside it` hangs a wall torch right beside each side (`torches either side`: 2 out). `polished diorite portal 5 high` stands jambs of that block a block out from the front wall either side of the door, from the ground, joined by a lintel at that row with a slab on top. |
| `passage` | YAML `passage: {wide: 4, tall: 4, arched: yes, portcullis: yes}`; line `passage: 4 wide, 4 tall, arched, portcullis` | Optional. A gate passage, front to back, in the middle of the front: through a wall run's whole thickness (and through a tower standing over it), the walk carried over it on the wall; or through a box's ground storey, its front and back walls opened that wide and tall, the room between the gate hall, no window in or beside it on the ground storey. `arched` steps its top row's two end blocks in with upside-down stairs of the walls' block on both faces (`pointed` the same); `portcullis` hangs iron bars across its top row a block in from the front, raised. `2 left of the middle` moves it along the wall; on a wall run round a square, `back`, `left` or `right` puts it in that side's middle. At most as tall as the wall less its top row (a box's ground storey's walls); not with a front door, a plan, a wing or open walls. `gate passage:`, `gateway:` and `archway:` are `passage:`. In place of `arched`, an arch of blocks on both faces: `polished diorite voussoirs` round the opening, `chiseled stone bricks keystones` at its crown, `deepslate bricks springers` at its feet and `iron bars teeth` hanging under it; `torches either side` a torch beside the opening on both faces (`in front`: the front only), on the front of a buttress where one stands beside the opening; through a side wall of a ring the arch and torches stand on that wall's faces. Also: `spruce fence gates 2 in` a row of them across it that many in from the front, facing out; `a torch inside 3 in on the left` on its side wall, 2 up; `ceiling up to the floor` fills the gap over it with the floor's block up to the floor over it; `the field face cleared below the corbels` takes the field face's dressing in front of it out up to under the parapet's corbels (else to the walk); `slits 2 tall over the jambs at row 8` a slit in the wall over each jamb on both faces; `red banners over the passage at row 8` a banner over its middle (two for an even width) a block out on both faces; `machicolations on polished diorite corbels at row 10` a parapet over it a block out on both faces: a corbel at that row, a block of the walls over it and a merlon capped with the walls' slab every 3 from its left. In YAML, `side: left` puts it in that side's middle. |
| `frontispiece` | YAML `frontispiece: {wide: 12, tall: 14, out: flush, band: deepslate bricks, parapet: yes, crenellated: yes, coping: polished diorite, towers: 3 wide by 20 tall, passage: 4 wide by 5 tall, arched: yes, portcullis: lowered}`; line `frontispiece: 12 wide, 14 tall, 1 out, parapet, crenellated, towers 3 wide by 20 tall, passage 4 wide by 5 tall, arched, portcullis` | Optional. A block standing out of the middle of the front wall from the ground, as a gatehouse front, a porch tower or a keep's forebuilding: `12 wide` along the front, `14 tall` in rows from the floor, `1 out` of the face (to 4), or `flush`, in the face itself, filling the recess of panels between pilasters (`walls: ..., panels recessed 1 ...`); of the walls' block, the foot's in the foot's rows. `2 left of the middle` moves it along the wall. `deepslate brick band` lays its top row of that block (`band at the top`). `parapet` raises a row round its top, `crenellated` stands merlons on that (with no parapet, on its top row), counted from each corner as a flat roof's, and `polished diorite coping` caps merlons and gaps with slabs (`coping` alone: the walls'). `towers 3 wide by 20 tall` raises its end columns to that row (`at the ends`), crenellated and coped as it is, `polished diorite tower band` their top row; `slits 3 tall in the towers at rows 6 and 12` cuts a slit up the middle of each tower at those rows from the floor, through it and the wall behind. `passage 4 wide by 5 tall` opens a way in, in its middle, through it and the front wall into the room: `arched` stands upside-down stairs in its top corners on the front face (the walls', or `deepslate brick springers`), `portcullis` hangs iron bars across its top row a block in (`portcullis lowered`: every row), `polished diorite arch ring` rings it as the castle kit's arches (jambs from its second row, a head over it, a tip over its middle, `chiseled stone brick keystones` in the head's middle, the portcullis's teeth between the springers; it is arched), and `doors 3 in` hangs a row of the theme's doors across it that far in. Windows of the front wall behind it are walled up. On a square box, not with a front door or a `passage:` line (see [How a frontispiece is built](#how-a-frontispiece-is-built)). `gate front:` and `forebuilding:` are `frontispiece:`. |
| `jetty` | `jetty: 1 block at the front` | Optional. The storeys above the ground storey stick out this many blocks past the front wall (`1 block` may be left out), with the floor between showing underneath. `jetty: front and sides` sticks out at both sides too. `overhang:` is `jetty:`. Needs `storeys:` of 2 or more; not with a balcony or a roofed patio so far, and with `sides`, not with a wing or a chimney. Also `on dark oak corbels`: see [How shops, taverns and kilns are said](#how-shops-taverns-and-kilns-are-said). |
| `patio` | YAML `patio: {wall: front, deep: 3, block: oak}`; line `patio: front, 3 deep, oak` | Optional (`deck:`, `porch:` and `veranda:` are `patio:`). A deck across the whole front of the box, level with its floor, this many blocks out. `front` may be left out; `left` or `right` lays it along that side wall instead, the box's whole depth, its roof falling away from the wall (`patio: left, 3 deep, roofed`; so far on a box on the ground, with nothing else against that wall). Its roof climbs a block for every two, stairs and slabs (`pitch low`, the default); add `pitch normal` for a roof that climbs a block for every one, all stairs (`patio: left, 3 deep, roofed, pitch normal`; a patio has no `pitch steep`). Left out, it is 3 deep and the theme's block (plain: oak planks). Add `roofed` for a lean-to roof over it on two posts (`covered` is the same); `roofed with dark oak` makes the roof of that block, not the deck's wood, and `4 posts` adds a post either side of the front steps. Add `railed` for a fence round its edge, open at the front steps (`fenced` is the same); the posts and the railing are one fence, of the deck's wood or `railed with oak`. At the front, `3 wide` makes it a porch in the middle of the wall, at the front door, that wide, its roof and railing as wide (at least 2 wide, as wide as the door and a block each side for posts when roofed; `patio: front, 2 deep, 3 wide, roofed`; not with a balcony so far). `roofed flat` gives it a flat roof instead of a lean-to: a beam of the roof's block over the patio, level with the floor over the ground storey (as thick), or the walls' top row on a one-storey box, slabs of it on top (`roofed flat with stone bricks`; `flat` beside `roofed with ...` the same); `2 storeys tall` stands the roof by that many storeys, a giant order; `polished diorite columns` makes its posts full blocks of that block (`posts of polished diorite`, `on polished diorite pillars`). `6 polished diorite columns` (or `6 posts`, `6 columns`) stands a row of that many along its front edge instead of the corner posts, a colonnade: as far apart as fit, the same gap between each two, what is left over split between the two ends, so a door in the middle of an even row opens between the middle two (`patio: front, 2 deep, 18 wide, on the ground, roofed flat with stone bricks, 2 storeys tall, 6 polished diorite columns`; 4 keeps its meaning, the corners and beside the front steps). `on the ground` lays the deck at the ground's level, not the floor's, the front step up to the door on it (`at ground level`, `at grade`; on a box on the ground or raised). Together, a portico: `patio: front, 1 deep, 4 wide, on the ground, roofed flat with stone bricks, 2 storeys tall, polished diorite columns`. `chiseled stone brick bases and capitals` makes each column's lowest block its base and its top block its capital, of that block (`chiseled stone brick bases`, `capitals of stone bricks`, `on ... bases`, `with ... capitals` for one alone; columns only). `cornice` edges a flat roof's front row with stairs of the roof's block in place of slabs, their backs to the wall (`deepslate brick cornice` for another block; `with a cornice` the same). A band in the walls (`band at every floor`) runs along a flat roof's beam too, in the rows where it is level with it: the entablature's band. `columns 1 in from the ends` stands the end columns that far in; `stone brick steps all along the front` makes the front row a step of those stairs between the columns and the rows behind it a porch of the floor's block; `lanterns at the ends` hangs one under the roof at each end. |
| `balcony` | YAML `balcony: {wall: front, block: oak}`; line `balcony: front, oak` | Optional. The upper storey's floor carried out over the whole patio, with a fence round its edge and a door onto it above the front door. Needs `storeys:` of 2 or more, and a `patio:` under it or `on posts` (`balcony: front, oak, on posts`). Left out, the block is the theme's (plain: oak planks); the fence is the same wood's (oak if the block is not a wood). Only `front` so far, and it may be left out. |
| `windows` | YAML `windows: {per wall: 2, block: glass panes, tall: 2}`; line `windows: 2 per wall, glass panes, 2 tall` | Optional. This many windows, each one block wide, in every outside wall, the wing's too, on every storey. A wall too short for that many gets as many as fit. `2 tall` makes each window 2 blocks high (`2 high` is the same); a window is at most one block less tall than a storey. `2 wide` makes each window a pair of panes side by side; a window is 1 or 2 wide; `2 wide on each side` (`at the front`, `on the left`, ...) is those walls' own width on the ground storey (YAML `wide on each side: 2`). Left out, the block is the theme's (plain: glass panes) and the windows are 1 tall and 1 wide (`windows: 2 per wall`). `open` in place of the block leaves each window an empty hole, no glass (`windows: 3 per wall, 2 tall, open`; `open holes`, `no glass`, `empty` and `air` are the same); trim still frames it. `arched` steps each window's top row in to a point (`windows: 2 per wall, 3 tall, 2 wide, arched`; `pointed` is the same): it needs windows 2 wide and 2 tall or more. A number or size marked `upstairs` is for the storeys above the ground storey (`windows: 2 per wall, 2 tall, 1 per wall upstairs`); it needs `storeys:` of 2 or more. A wall may have its own number: `windows: 2 at the front, 3 at the back, 2 on each side` (`on the left`, `on the right`; `each side` is both); a wall with no number of its own takes the `per wall` one, or none. A wall's windows may go at chosen blocks in place of spread: `windows: front at 3 and 8, back at 5, 2 tall` (`front at 2, 5 and 8`; `each side at 4`), counted along the wall from the box's front left corner as the `at:` line counts, x along the front and back, z along the sides (0 the corner; a pair's lower block), on every storey; one off the wall's run between its corners, or on the ground storey's door or hearth, is a mistake; marked `upstairs` for the storeys above (`front at 3 and 7 upstairs`). `between the columns` puts the front's windows in the middle of each gap between a roofed front patio's columns or posts but the door's (`windows: iron bars, 2 tall, 2 wide, between the columns`). `2 up` starts each window two rows up from the floor in place of one, over a base course (`2 up upstairs` for the storeys above; a window's up and tall at most the storey's height). A wall's windows may go at rows in place of one a storey: `left at rows 2 and 7` (each counted up from the ground storey's walking level, row 0, to the window's lowest block; as tall as the windows of the storey it is in, which it must fit), at the blocks the wall is placed at (`front at 3 and 8 at rows 1 and 9`, `between the columns at rows 1 and 9`), else the wall's number or one in its middle. `slits in the towers at rows 15, 21 and 26` cuts a slit a block wide in the middle of each tower's two outer faces at each row, as tall as the windows upstairs, a solid tower's too, in place of the towers' windows storey by storey (`in the towers at rows ...`: as wide as the windows upstairs; not on a corbelled turret). A tower's walls take the wall's number or the `per wall` one, never the box's blocks. A wall may have slits of its own beside its windows: `open slits 3 tall in the front at 4, 8, 15 and 19 at rows 6, 12 and 18` cuts a slit a block wide at each of those blocks (counted as a placed window's) and rows (each slit's lowest block, up from the walking level), 3 tall, open, through the wall; YAML, on the lines under `windows:`, `slits:` then `front: [4, 8, 15, 19]`, `rows: [6, 12, 18]`, `tall: 3`, `open: yes`. `on each side` (`each side:`) is both sides, `all round` (`all round:`; `in each wall` is the same) all four; `on the left`, `in the back`. Left out, `open` gives slits of the windows' block and the size as tall as the windows of the storey they are in (`3 high` is the same as `3 tall`); each wall's slits are said once, but another wall's may have another size. A slit off the wall's run between its corners, across a floor, into a window, a door or the hearth, or shut inside a thick wall (a ladder's backing) is a mistake. `shutters: oak at the front` hangs open trapdoors of that wood either side of each ground-storey window on those walls; `sills: oak slab at the sides and back` sets a sill under each, a slab outside or a full block in the wall. Also `0 up upstairs`, `lintel of dark oak log across the front`, `pentice of deepslate tiles at the front on stone brick brackets`: see [How shops, taverns and kilns are said](#how-shops-taverns-and-kilns-are-said). `behind the stairs too` keeps windows a flight passes in front of. A wall's slits may be said again at another row (`open slits 2 tall in the front at 6 and 10 at row 9`), so long as the rows don't overlap. |
| `trim` | `trim: deepslate bricks` | Optional. `trim: yes` takes the theme's block. A lintel of this block over every door, window and hearth, and a sill under every window, on every storey and every wall (the wing's too). It replaces only wall (the walls' block, the foot or the walls upstairs), never a corner post, a beam or the roof. Needs a door, windows or a hearth. `lintel:` and `sill:` point here. Also `polished andesite round the windows`: see [How shops, taverns and kilns are said](#how-shops-taverns-and-kilns-are-said). `sills only` leaves out the lintels; `at the back and sides` trims those walls only; `over the door head` sets the door's lintel a row up, over its head (`door: ..., chiseled stone brick head`). `lintels only` sets the lintels and no sills; slits in a wall are trimmed as windows. |
| `plinth` | `plinth: cobblestone, at the back and sides` | Optional. A row of that block on the ground along each named wall, a stair of it on that stepping up to the wall (left out, every wall), where the ground is free. |
| `buttresses` | `buttresses: 2 high, at 2 and 6 from the front, on the sides` | Optional. A column of the walls' block (weathered with them; or the block named) a block out from each named wall at those places along it, counted from its front (or left) corner, on the plinth when there is one, that many rows high under a stair cap; `from the ground` stands it on the ground past a raised box's podium, `deepslate bricks 3 high at the foot` makes its lowest rows that block. Walls `buttresses every 8` are the stepped kind. |
| `roof` | YAML `roof: {style: gable, block: oak}`, `roof: {style: spire, block: deepslate tiles, stages: [3, 3, 3]}`; line `roof: gable, oak` | Optional. A roof on the box: a style and a block. The styles are `gable` (two slopes and a ridge), `hip` (all four sides slope) and `shed` (one slope, rising to the back, one block for every two back; `roof: shed, high at the back, oak` says so, and `high at the front` turns it to rise to the front), `flat` (one layer of slabs, or over a floor under the roof that floor itself, the deck; `roof: flat, oak, parapet` puts a low wall round it, and `crenellated` merlons on that wall, every other block: `roof: flat, oak, parapet, crenellated`, or `crenellated parapet`; `battlemented`, `castellated` and `with battlements` are the same; the merlons are counted from each corner of its wall, or `merlons on even blocks` stands them on the site's even x along the front and back and even z along the sides (`merlons on odd blocks` the others), the same on a tower's or a walk's line; `parapet 2 tall` makes it 2 rows of wall (1 to 4; `a 2 high parapet` the same); `corner pinnacles of polished diorite with lanterns` carries each corner of the parapet (the terraces' too) a row over its merlon, a block of polished diorite on it and a lantern on that, as the greymantle keep's walks (`corner pinnacles` alone: the walls' block, no lantern; needs `crenellated`; a square box with no wing so far); `polished diorite coping` lays a slab of that block on every column of the parapet, on each merlon and on the parapet between them, the terraces' parapets too (`coping` alone: the walls' own slab; `coped with polished diorite`, `a coping of polished diorite` the same); `corbelled 1 out` steps the deck a block out all round on a course of corbels, the parapet on its edge (`corbelled out 1`; `on deepslate brick corbels` or `corbelled 1 out on deepslate bricks` names their block, the walls' if left out; not with a wing or a tower so far); `parapet on polished diorite corbels` stands the parapet itself a block out on a course of those stairs in the walls' top row, the deck the box's own size, and runs on round towers standing out (`parapet on corbels`: the walls' stairs; not with `corbelled 1 out`, a wing or a plan); `spire of deepslate tiles` stands a spire in the middle of its deck, the deck less the parapet and a walk of one round it, or `12 wide`; `drum 14 tall` stands it on a hollow drum of the walls that many rows high, `on a drum 14 tall` is the same, `2 thick` makes the drum's walls that many blocks thick, inward from its face (1 to 3, leaving room inside); `belfry openings 2 wide by 8 tall` cuts an opening that wide and tall in the middle of each of the drum's faces, from 2 rows over its foot, through its walls, `polished diorite belfry sills` a slab of that block under each in the face and `chiseled stone brick belfry heads` a block over each (`belfry sills of ...` the same); `deepslate brick drum corners` makes the drum's four outer corners that block every row, `deepslate brick drum foot` a ring of it round the drum's face in its lowest row and `polished diorite drum band` in its top row (in YAML `roof: {style: flat, ..., spire: deepslate tiles, drum: 14, drum thick: 2, belfry: 2 wide by 8 tall, belfry sills: polished diorite, belfry heads: chiseled stone bricks, drum corners: deepslate bricks, drum foot: deepslate bricks, drum band: polished diorite}`; see [How a spire on a deck is built](#how-a-spire-on-a-deck-is-built)); left out, the spire's block is the theme's roof block; `hip of deepslate tiles` (or `gable of ...`; `hip on the deck` for the theme's roof block) stands a low roof on the deck inside the parapet instead, flush and at the normal pitch, on the largest rectangle of the deck that nothing stands on, clear of the towers' tops, see [How a roof on a deck is built](#how-a-roof-on-a-deck-is-built)) and `spire` (a tall point, stepping in a block every two rows, on a square box of odd width with no wing; `cone` is the same). `3 rows a ring` makes a spire or cone climb that many rows to each ring in place of two, a steeper point (1 to 4; `1 row a ring` a low cap; on a spire on the deck too: `spire of deepslate tiles, drum 4 tall, 3 rows a ring`). `in stages of 1, 2, 3 and 3 rows` builds a spire (or cone, or a spire on the deck) in stages instead, from the bottom up, each stage that many rows of its block, the first as wide as the walls and each after it a block in on every side, with no eave of its own; the last stage is the top, no point added, so the walls may be any width the stages fit (`in 4 stages of 3 rows`; `the first 1 out` stands the first stage a block outside the walls, an eave as a stage, or `the first 2 in` inside them; `stepping in 1, 2 and 1` says how far in each stage after the first steps, or one number for all; on an octagon `chamfers 4, 3, 3 and 2` cuts each stage's corners that far in, one a stage, else as its width says; over a floor under the roof the first stage is in that floor's top row, as a flat roof's deck is; not with `flush` or rows a ring; in YAML `stages: [3, 3, 3]`, see [How a spire in stages is built](#how-a-spire-in-stages-is-built)). `topped with polished diorite then amethyst block then amethyst cluster` lays a finial on a spire's top (or a spire on the deck's), a layer a row, bottom up, each a block in on every side from the one under it while it is wider than 2: on the ward keep's 6 x 6 top, `topped with iron blocks then beacons` is 4 x 4 of iron under 2 x 2 beacons (`capped with`, `tipped with`, `a finial of` the same; in YAML `topped with: [iron blocks, beacons]`). `solid` fills a sloping roof or a spire with its full block under its slopes, no attic left inside (`roof: spire, deepslate tiles, solid`; on a flat roof, its spire on the deck: `roof: flat, stone bricks, parapet, spire, drum 14 tall, solid`; `filled` the same; not a flat roof alone). `hipped` is `hip` and `lean-to` is `shed`. The block is made into stairs and slabs for you (`oak`, `oak planks` and `oak stairs` all mean oak stairs and slabs; `deepslate tiles` and `stone bricks` work the same way), so it must be a block the game has both of: `roof: gable, stone` says "there are no slabs of 'stone'". Left out, it is the theme's (plain: oak). Add `crow-stepped` to a gable for crow-stepped gables: each end wall carried up through the roof a block above its slope, stepped, with no verge (`roof: gable, deepslate tiles, pitch steep, crow-stepped`; `crow stepped`, `with crow steps`, `stepped gables` and `corbie-stepped` are the same). `crow-stepped with polished diorite` caps each step in that block (`of polished diorite` is the same). `gable walls up` carries each end wall up to the slope and no further, no steps: the roof's courses stop inside the gable walls (`roof: gable, flush, gable walls up`; `gable walls through` the same; a gable only, not with `crow-stepped`). `pitch` says how fast a gable, hip or shed roof climbs: `pitch normal` (the default, a block up for every block in, all stairs), `pitch steep` (two up for every one, a full block under each stair; `roof: gable, deepslate tiles, pitch steep`) or `pitch low` (a hip or gable only: one up for every two, a ring of slabs then one of full blocks; `roof: hip, deepslate tiles, pitch low`). The rise names each too: `pitch 1/2`, `pitch 1`, `pitch 2` (not degrees); `steep pitch` is `pitch steep`; in YAML `pitch: steep`. Not `pitch steep` on a flat roof or a spire (a spire is steep already). Left out, the roof takes the theme's pitch, else normal; `pitch normal` keeps a theme's steep roof gentle. The old words `steep`, `not steep` and `low pitched` (and `steeply pitched`, `low-pitched`, `half pitch`, `half pitched`) stop with the new spelling, see [How a roof's pitch is built](#how-a-roofs-pitch-is-built). Add `eaves above the walls` to a gable, hip or shed roof to start it a row higher, its first row of stairs over the walls' top row instead of level with it, the walls carried up a row to meet it (`eaves over the walls`, `eaves a row up` the same; not with dormers, a half storey or a jetty so far). Add `flush` for a roof with no overhang, its eaves and gable ends in line with the walls (`roof: hip, deepslate tiles, flush`; `no overhang`, `no eaves`, `flush eaves` and `flush with the walls` are the same); `flush at the back and sides` takes it off those sides only (`flush at the sides`: the left and right; `overhang at the front` says the same as `flush at the back and sides`: only the sides named keep their overhang); not with a parapet; on a spire, `flush` all round only, the spire springing from the walls with no eave; over a round or octagonal plan (`plan:`), the spire is a cone of rings of its shape. A gable or hip roof's ridge runs along the box's longer side; `ridge front to back` turns it so a gable faces the front, and `ridge side to side` keeps it across the front whatever the box's shape (`left to right` and `back to front` also work). A wing's roof is the same style, unless the line adds `shed on the wing` (`roof: gable, oak, shed on the wing`): then the wing, which must have fewer storeys than the box, gets a lean-to against the box's wall. `low pinnacles` sets a flat roof's corner pinnacles in the coping's row, not over it; `a brazier at the front left` (`front right`, `back left`, `back right`) stands a hay block with a lit campfire on it in that corner of the deck; `ridge beam of dark oak planks` lays a row of that block under a gable's ridge; a hip roof `topped with spruce fence` has its point a full block and the finial on it. `full ridge` caps a gable's ridge with full blocks in place of slabs. Also `gable posts`, `gable windows`, `calcite cowl with a vane`: see [How shops, taverns and kilns are said](#how-shops-taverns-and-kilns-are-said). `eaves on stone brick corbels` sets an upside-down stair under each eave stair along the ridge's sides, outside the walls. `merlons on the even squares` (or `odd`) puts a crenellated parapet's merlons where x and z add up even (or odd), and on every corner. |
| `dormers` | `dormers: 2 at the front` | Optional. Small gabled windows standing out of the roof's slope over that wall (`front`, `back`, or for a ridge front to back, `left` and `right`; left out, `front`), lighting a half storey: each 3 wide, its window as tall as the knee wall and one row more, its roof the roof's block, its walls the walls upstairs' block, its window the windows line's block (or the theme's). `dormers: 2 at the front, 1 at the back` puts them on both slopes. Spread along the wall in equal shares. Needs `2 tall upstairs` (or any half storey) on the box line and a gable roof. `dormer:` is `dormers:`. `standing out` stands each dormer's face a block in front of the wall, over the eave, closed under the window down to the floor. |
| `tower` | YAML `tower: {where: front left, wide: 3, storeys: 3}`; line `tower: front left, 3 wide, 3 storeys` | Optional. A square of the box in one corner (`front left`, `front right`, `back left` or `back right`) rising through the roof: `3 wide` along both sides, and its storeys counted from the ground, more than the box's. It has the walls of the storeys above the ground one, the box's corners and floor, windows by the windows line, and a hip roof of the roof's block; `spire` gives it a spire of the roof's block instead (`tower: front left, 3 wide, 3 storeys, spire`), on a tower of odd width. Several corners raise one in each, all alike (`tower: front left and back right, 3 wide, 3 storeys`; `every corner`, `each corner` or `all four corners` for the four; `the front corners`, `the back corners`, `the left corners` or `the right corners` for a pair), with a block of the box between two on one side. `outside` stands it beside the box instead, against the side wall at that corner, its front (or back) in line with the box's, from the ground up with walls of its own and a doorway into the house on each of the box's storeys (`tower: front left, 5 wide, 3 storeys, outside, spire`; `beside the box` is the same). `standing out` stands each tower a block out of both walls instead, from the ground, the box's corner in its middle (`tower: every corner, 3 wide, 4 storeys, standing out`; `sticking out` and `standing proud` are the same), with a block of the wall beside it; `standing 2 out` stands it 2 out of both walls, and `2 out at the front` (`at the back`, `at the sides`) out of those walls by their own amount, the rest by the standing out's (`tower: every corner, 5 wide, 31 tall, standing 1 out, 2 out at the front, crenellated`; `flush at the sides` for none), a block of the wall between two; towers standing out go with storeys set back, rising from the ground beside the tiers; `crenellated` gives a tower a flat top with merlons on its rim in place of a roof (`battlemented`, `castellated` the same); `stone brick coping` caps each merlon with a slab of that block (`coping` alone: the walls' slab); `merlons on even blocks` stands its merlons on the site's even blocks, as the roof line's; `crenellated on polished diorite corbels` stands the top's parapet a block out all round on a course of those stairs in its top row, the merlons on it (`crenellated on corbels`: the walls' stairs; on a box's tower or a wall run's, not a turret). `solid` fills a tower with its walls' block from its foot to its top, no rooms or windows inside, its spire or hip roof solid too (`tower: every corner, 5 wide, 31 tall, standing out, crenellated, solid`; in a corner, from over the box; not outside the box or corbelled). A tower's height may be said in rows from its foot in place of storeys (`tower: every corner, 3 wide, 23 tall, standing out, crenellated`; `23 high`, `23 rows tall` the same): its storeys are the box's, as many as reach that row, the last cut off there; in a corner, outside or standing out, more rows than the box's walls. `corbelled` hangs a turret off the corner instead, a bartizan: a block out of both walls, its walls as many rows as `6 tall` says, half under the eaves and half over, on a ring of corbels of the walls' stairs (`tower: the front corners, 3 wide, 6 tall, corbelled, spire`; `on corbels` and `corbelled out` are the same; `on deepslate brick corbels` or `corbelled on deepslate bricks` names their block).  On a wall run, towers stand along the wall from the ground: in a ring's corners (`every corner`, `front left`), in the middle of a side (`left`, `back`; a side alone is its middle), in the middle of a straight run (`middle`) or at its ends (`both ends`, `left end`, `right end`), flush with the field face or `standing 2 out` of it (`standing out` is 1), each storey as tall as the wall with a floor at its top, the walk going through by a doorway; a tower in the middle of a side reaches from the field face (or as far out as it stands) to the inner face, any other is square. A wall run may say `tower:` more than once, each line a set of towers of their own size (`tower: every corner, 8 wide, 2 storeys, standing 2 out, crenellated` and `tower: left, back and right, 4 wide, 2 storeys, standing 2 out`). `battered` rings each tower of the line with a batter from the ground, as the walls line's (`battered 1 high`: a ring of stairs alone, the greymantle corner towers' base batter; on a storeyed tower of a wall run (`floors at`) the ring is the tower's own, of the block `at the foot` (else the wall's foot), on its foundation, none in front of its ground door or in the wall's yard); on a box, for a tower standing out or outside. `band at the top` makes a tower's top row the walls' band (round its ring; `banded through` also through a solid tower's core at every band row); `floors into the inside corner` carries each floor into the tower's cell in the room's corner; `rooms on storeys 2 and 3` hollows a solid tower into a room on each, a doorway from the house in the wall beside its inner corner; `the back left one a stair tower to storey 3` makes that 5-wide tower a stair round a newel (the walls' block, chiseled every 4 rows) up to that storey, a doorway onto each floor (YAML `rooms on storeys: 2 and 3`, `stair tower: {which: back left, to: 3}`). A tower on a wall run may be `railed on polished diorite corbels`: a shell to its deck with a parapet on corbels, the rail and lantern posts at its corners; then `skirt of smooth stone` (round its foot outside the ward), `polished diorite band level with the corbels`, `slits 2 tall at rows 2 and 8` with `polished diorite sills`, `floors at 7 and 12`, `ladder in the front right corner on the front wall`, `door in the inner corner facing right` or `door double on the ward side` with a `chiseled stone bricks lintel`, `walk doors framed in polished diorite` where the walk comes in, `red banner on the field face at row 9` (`left of the middle` on an even face; `on the right face` and so on hangs it on that face, `left of the middle` there toward the front), `cobblestone at the foot` and `lanterns under its corbels capped`; `ladder in the front left corner on the front wall from the first floor` starts the ladder at the first floor, the floor under it solid. A tower on a wall run with `floors at 7 and 12` and no rail is a storeyed tower, a gate tower: its shell to its top row, the floors, `solid below the first floor` (a passage through the wall cuts through it), `cobblestone at the foot`, `deepslate bricks band at the top` (its top row), `crenellated` with `merlons on odd squares` and `stone brick coping`, the walls' parapet stopping at it, `walk doors framed in polished diorite`, the ladder and `torch in the front right corner on the right wall at row 9`; `1 right of the middle` (`front`, `back`, `left`) moves a tower in the middle of a side along it. |
| `chimney` | YAML `chimney: {where: left, block: stone bricks, hearth: yes}`; line `chimney: left, stone bricks, with a hearth` | Optional. A one-block column outside the box, from the ground to 2 blocks above the top of the roof: against the middle of a wall (`left`, `right`, `back` or `front`), or beside a side wall at one corner (`front left`, `front right`, `back left` or `back right`). `with a hearth` (or `with a fireplace`) puts a fire in the wall at floor level, in front of a chimney in the middle of a wall. `inside` stands the stack in the room instead, a block in from both walls at a corner (`chimney: inside, back right, bricks, with a hearth`), up through every floor and the roof; its hearth is a fire in its foot. `inside` with a wall (`chimney: inside, right, 2 wide, with a hearth`) stands it in the room against that wall's middle instead, a chimney breast, the wall behind it carried up with it through the roof. `3 wide` makes a chimney in the middle of a wall a stack that many blocks along it (`chimney: left, stone bricks, 3 wide, with a hearth`; `across` is the same), its hearth in front of the middle block. `1 back of the middle` moves a chimney in the middle of a wall along it, as on the door line (`chimney: left, stone bricks, 3 wide, 1 back of the middle`). `capped` puts a slab of the chimney's block on top of every column (`capped with deepslate bricks`: a slab of that; `with a cap` is the same), and `1 above the ridge` stops the stack 1 block above the roof's top in place of 2 (`over the roof` is the same). Left out, the block is the theme's (plain: bricks). `campfire on top` stands a lit campfire on the stack in a ring of open dark oak trapdoors (`campfire on top in spruce trapdoors`). Also `hearth of deepslate bricks`, `mantel` (`hood`), `foot`, `campfire between the slabs`, `3 deep above the roof`, `deepslate brick band at the top`, `fire on hay`: see [How shops, taverns and kilns are said](#how-shops-taverns-and-kilns-are-said). Inside, `from the eaves` stands the stack from the walls' top up (a forge hood carries the smoke to it), `hollow` keeps its flue open, `3 deep` its depth. |
| `hearth` | `hearth: right, 4 from front, 2 wide, deepslate bricks, polished deepslate hearthstone, hood, flue 3 above the floor over it, capped` | Optional, once. A hearth in that inside wall, that far from the room's front: jambs of the block either side the storey's height, campfires on a hearthstone sunk in the floor, a `hood` of stairs over them, a `flue` of the block up the wall to that many rows above the floor over it, `capped` with a slab. |
| `furniture` | `furniture: oven, bricks, 0 from left, 2 from front`; in YAML a list, each item best as the phrase (`- oven, bricks, 0 from left, 2 from front`) or a mapping `{thing: oven, block: bricks, left: 0, front: 2}` | Optional, said once for each thing (in YAML a list). One thing standing in a room, placed in the room's own coordinates as ROOMS.md places a room's fit-out: `0 from left` from the inside face of the left wall, `2 from front` from the inside face of the front wall, on the ground storey's floor; `upstairs` (or `on storey 2`, storeys counted from 1) on the floor above, `floor +1` that many rows over the floor (a lantern on a barrel). The thing comes first: `oven` (3 wide, 2 deep, 3 rows: a lit fire in its mouth under an arch, an upside-down stair, a chamber behind it, a dome of stairs on top; of bricks or the block named; `on polished andesite` makes its bottom row of that block; `facing front` is the way out of its mouth), `counter` (a row of spruce planks or the block named, a slab's top half, `3 long` left to right or `3 deep` front to back; `topped with cake and candle` sets those on it in turn), `bed` (`red bed`, `white bed`, 2 long, its head the way it faces, the back by default), `lantern` (hanging from whatever is over it, the floor above or the roof; `standing` on the floor or `floor +1`), or any block by name (`barrels`, `chest`, `smoker`, `crafting table`): one, a row `3 long` or `3 deep`, a stack `2 high`, `facing front` turning its face, `lit` lighting a smoker, furnace or campfire. Each thing must be inside the room, on a floor, in no other thing, ladder or stair, not on the block just inside a door or in front of a hearth, nor where the ladder comes up. `furnishings:`, `fittings:` and `fit-out:` are `furniture:`. A furnished building gets its room pictures (see [Seeing a file](#seeing-a-file)). `5 times, 8 apart` sets it that many times along x, each that far from the last (`going back` along z); `lying front to back` (`left to right`, `upright`) turns a log, anvil or bell that way; `on stone bricks` stands one block on a block of another; a tall plant (lilac, peony, rose bush) gets both its halves; a hanging lantern hangs from the first block over it that isn't a stack of things under it. `in the loft` stands a thing on the floor under the roof. `fed smoker` (or `fed furnace`, `fed blast furnace`) is a cooker fed by hoppers, 3 deep from the front: a chest for the cooked food in front under a hopper, a chest of food over the cooker, a chest of fuel behind on a stone brick stand (`on X`). `hay rack, 5 long` is hay between two fence posts 2 high under a slab roof (spruce; `oak hay rack`). A carpet may lie in front of a door or hearth; `lit` lights candles too; `open` opens a trapdoor, door or fence gate (a wardrobe's doors); `full of water` (or `filled with water`) fills a cauldron. Also `table, benches`, `barrel rack`, `in the cellar`, `hanging on a chain`, `over blue ice`, `in the floor`, `holding raw meat`, `ends in the walls`: see [How shops, taverns and kilns are said](#how-shops-taverns-and-kilns-are-said). A block or a table may be both `3 long` and `2 deep`, a patch (a floor's, with `in the floor`); `holding a then b then c` gives a row's or a patch's frames one thing each, in turn; `in the front right tower` stands it in that tower's room (`tower: ..., rooms on storeys 2 and 3`), counted from the inside of its walls. `on the terrace over storey 1` stands a thing on that storey's terrace, counted from the inside of that storey's walls; `on the roof deck` inside a flat roof's parapet; `dark oak benches` (or `benches of X`) makes a table's benches of that wood; `facing up` turns a barrel's lid up; a banner (or a wall sign, `spruce wall sign` or `oak wall sign`: a board with rows of dark writing, no letters) `facing front` hangs on the wall behind it; with `5 times`, `holding a then b ...` gives each time its own thing. |
| `partition` | YAML `partition: {left: 4, door: 3 from front, block: oak planks}`; line `partition: 4 from left, door 3 from front, oak planks`; YAML a list, each `{left: 4, door: 3 from front, block: oak planks}` | Optional, said once for each inner wall (in YAML a list). A wall across a storey's room, from its floor to its ceiling: `4 from left` stands it front to back on the room's column 4, counted as furniture is from the inside face of the left wall, `3 from front` left to right on row 3 from the inside of the front wall. It has a doorway 1 wide and 2 tall in its middle, or `doorway 3 from front` (along the wall: from the front for a wall from the left, from the left for one from the front) puts it there; `door 3 from front` hangs the building's door in it, `spruce door 3 from front` another; `no doorway` leaves it whole. `upstairs` or `on storey 3` stands it on that storey, `on every storey` on each; the line's block is its, else the storey's walls'. It stands on air alone: a partition against an outside wall, in a ladder, a stair, a thing or another partition, on the block a door, a hearth or the way down keeps clear, or with its doorway past its end is a mistake that says so. Furniture keeps clear of the block either side of a doorway. A plan leaves the wall over a doorway out, so the doorway shows; the plans, cutaways and section label each partition (see [How a partition is built](#how-a-partition-is-built)). `in the loft` stands it on the floor under the roof, up to the roof; `0 to 3 from front` (or `from left`) stands a short wall along those blocks only. Also `spruce doors at 1, 4 and 6 from left`, `posts at its ends`: see [How shops, taverns and kilns are said](#how-shops-taverns-and-kilns-are-said). `vault door 3 from front, entered from the left` sets a strongroom's door in it: iron doors either side of a 2-high iron pier, polished diorite jambs, a lever outside, a button inside; `2 thick` makes the wall that thick (the door in the far leaf, a recess 3 wide in the near one); `floored beyond with polished deepslate` lays that block in the floor's row on the far side, under the tower rooms there and the recess too. |
| `stalls` | `stalls: 3, 2 wide, 2 from left, on coarse dirt` | Optional, once, on a building with `walls: open at the front`. Stalls side by side on the ground storey, the first 2 from the inside of the left wall, each 2 wide and the room's depth, a fence between two (spruce; `oak fence`), a gate of the fence's wood across each stall's front, a hay block and a water cauldron at each stall's back (`no feed`), a lantern over its front (`no lanterns`); `on coarse dirt` floors them. |
| `blocks` | `blocks: hopper at 4 0 4, facing down`; `blocks: spruce slab at 1 0 2 to 1 0 5, half top`; YAML a list of those lines | Optional, said once for each block or box (in YAML a list). Sets a block at x y z from the house's front-left corner on its ground (x across the front, y up, z into the house; negative x and z are outside it; a yard with no building counts from the site's corner), or every block of a box `to` its far corner, both corners inclusive, after everything else is built, so it wins over what is there; `air` takes blocks away. After the place, `facing front` (`back`, `left`, `right`, `up`, `down`) turns it, `half top`, `level 3`, `fill water`, `part head` set any property by name and value, and a name alone (`lit`, `open`, `hanging`) sets one on. The file's swaps, a variant's too, apply to these blocks. It is for the odd block no word says, a few lines with a comment each: a drop-off hopper, a door left open (see [How odd blocks are set](#how-odd-blocks-are-set)). |
| `sign` | YAML `sign: {kind: banner, block: red, wall: front, left: 3, row: 2}`; line `sign: hanging, spruce, front, 6 from left` | Optional, said once for each sign. A sign outside on a wall's face, the number from the wall's left corner (from the front corner on a side wall), as a front window's: `hanging` is a hanging sign of that wood under a spruce fence bracket out of the wall, its board across the wall (`facing front` turns it to the street); `banner` a wall banner of that colour, 2 rows tall. Both hang under the ground storey's top row; `at row 2` names the row of the bracket (the banner's top) from the floor, below an eave. `banner:`, `hanging sign:` and `shop sign:` are `sign:`. Also `2 out`: see [How shops, taverns and kilns are said](#how-shops-taverns-and-kilns-are-said). `on storey 3` hangs it on that storey's wall, its row counted from that storey's floor. |
| `yard` | `yard: grass, dirt path to the door, gravel lane 2 wide, spruce fence, gate` | Optional. The site round the house, each part a noun with its block in front (`spruce fence`) or after `of` (`fence of spruce`): the ground (a block alone; left out, grass; `lawn` is grass too), a `path` from the yard's front edge to the front door's lowest step (`to the door` may be left out; as wide as the front door, or `3 wide path`; left out, dirt path, and `dirt path` and `path of dirt` both mean it), a `lane` round the site's edge, the yard inside it (`gravel lane 2 wide`, `2-wide lane of gravel`; left out, 2 wide and gravel; `2 in from the edge` sets the yard in that far with no lane, its ground out to the site's edge, as a plot whose border is another's), and a `fence` round the yard's edge, open where the path comes in (left out, of the patio's wood, the theme's: plain oak, greymantle spruce; `fenced with oak` is `oak fence`), or `walled`: a wall round the yard's edge of the house's walls, its foot the bottom row, 2 tall (`walled, 3 tall`; `walled with stone bricks` or `wall of stone bricks` is all that block); `crenellated` stands merlons on a wall's top every other block, counted from each corner of the yard's edge, and `polished diorite coping` a slab of that block on every column, merlon or not (`coping` alone: the wall's own slab; a wall only). `along the front` puts the fence or wall on the yard's front edge only (`at the front`, `across the front`); `along the front and left` on those sides (`on the sides`; `walled along the front and left` for a wall). The fence runs from its opening round each way and ends where it meets a building, as a paddock's fence runs into its stable. `spruce fence to the lean-to` runs the yard's back edge along that building's front, so the fence meets its front corners and stops, the building half out of the yard (`up to the lean-to`, `as far as`; `to the house` for the house). `gate` hangs a fence gate of the fence's wood in the opening (`with a gate`, `gated`; `spruce gate` names its wood); `gate 2 wide` makes the opening that wide, a gate in each block, and `9 from left` hangs it there, its left block 9 from the site's left edge, as `at:` counts (`gate 3 from right`: its right block from the right edge; `gate 2 wide, 9 from left` or `2 wide gate 9 from left`), the path, if any, coming in through it. A size on its own (`2 wide`) belongs to a part only when the line has one it can be: say it in the part otherwise. `deepslate bricks 4 tall gate posts` stands a post of that block either side of the gate, that tall; `gate lintel of dark oak log` lays a beam over the gate on them, `gate lanterns` a lantern on each post; `corner pinnacles of polished diorite with lanterns` (on a crenellated wall) sets that block on each corner merlon and a lantern on it. A lane `along the front and left` paves only those edges (with `in from the edge`); `2 clear at the right and back` stops the yard, its lane and its fence that far short of those edges, the strip left as plain ground; `worn with coarse dirt` scatters worn patches over the ground, none behind a building. Also `walled ... along the back and sides, from 10 from front`, `gate ... at the back`: see [How shops, taverns and kilns are said](#how-shops-taverns-and-kilns-are-said). |
| `plots` | `plots: 2 wide, 8 deep, 3 from left, 4 from front, wheat, carrots, potatoes` | Optional, in the yard, said once for the site. A strip of crop plots, one for each crop named, left to right from that corner (counted from the site's edges, as `at:` is), each `2 wide` and `8 deep`, in pairs either side of a channel of water a block wide (a lone last plot has its channel on its left); `a path every 4 plots` puts a path a block wide of the yard's path block after every 4 (an even number). Each crop grows on the ground it needs (sand under sugar cane and cactus, soul sand under nether wart, podzol under mushrooms, farmland under the rest, dirt under any other block), as tall as it grows (sugar cane 3, bamboo 8, a pitcher plant 2), cactus, pumpkins and melons on every other block. `pumpkins`, `melons`, `beetroot`, `mushrooms`, `berries` are the game's own names said plainly. A site may have plots, pens and paths with no building at all (see [How plots, pens and paths are built](#how-plots-pens-and-paths-are-built)). `plot:` is `plots:`. A crop may be a mix, `poppy + dandelion`, planted in turn row by row; `path` leaves a plot a walk; `cocoa` grows pods on jungle log posts; `water both sides of the cane` gives a sugar cane plot a channel on its outer side too, when that column is free. |
| `garden` | `garden: 4 wide, 2 deep, 3 from left, 12 from front, carrots, beetroots, oak hurdle along the front and sides, gap 1 from left` | Optional, in the yard, any number. A kitchen garden: each column front to back one crop, the crops in turn left to right, on their ground (farmland, sand for sugar cane), with a hurdle of that wood's fence a block outside it on all four sides or those said (a side's end corner only where another side meets it), and a gap in the front hurdle that far from its left end. `kitchen garden:` and `vegetable patch:` are the same. |
| `pens` | `pens: 9 wide, 7, 11 and 19 deep, 3 from left, 5 from front, gates on the left` | Optional, in the yard. Fenced pens one behind the other, each `9 wide` inside, as deep as each number in turn, sharing the fence between two, the fence's front-left corner at that place; each pen's gate in its left fence at its front row (`gates on the right`, or `gates at the front`: in the middle of its front fence). The fence is the yard's, or `spruce fence` names it, the gates of its wood. `pen:` is `pens:`. |
| `paths` | `paths: 5 wide, across 8 from front, back 20 from left` | Optional, in the yard. Straight paths: `across 8 from front` runs left to right inside the yard's edge, its front row 8 from the site's front; `back 20 from left` front to back, its left column 20 from the site's left; each as wide as the line says, of the yard's path block or the one named (`polished andesite`); `back 12 from left from 0 to 5` runs one only from z 0 to 5 (`across 10 from front from 2 to 9` from x 2 to 9; in YAML a route's `back: {left: 12, from: 0, to: 5}`), and `2 wide across 10 from front` gives one path its own width. `stone brick edges` makes each path's two outer rows of that block (not where two cross); `lantern posts every 10` stands a post with a lantern on top on each edge every 10 blocks along, counted from the site's edge, none at or beside a crossing, 2 rows of oak fence or of the block named (`stone brick wall lantern posts every 10`). A path may instead be laid leg by leg from a start: `starting at 4 from left and 10 from front` (its middle there), then each leg `then 12 to the right` (`to the front`, `to the back`, `to the left`), `then 6 to the back right` a 45 degree leg of 6 steps (`front left`, `front right`, `back left`), and `rising 3` (or `falling 3`) after a leg climbs it that much along it, a slab of the path's block as a half step where the next block is a block higher; climbing a block a block, the leg is a flight of stairs. A path starting or ending on another makes a crossing or a tee, its lantern posts on the inner corners of its edge rows; a path that starts at a place an even number wide has its extra row on the walker's right. On ground that isn't flat a path starts at the ground's level there; where it runs below the ground, the ground is cut away over it, open to the sky, a strip a block wide left between it and a drop (a cliff's face) cut down to a parapet a block high of the path's wall, or `then 2 to the right, in a tunnel`: 3 rows clear under the ground, its mouth open (see [How plots, pens and paths are built](#how-plots-pens-and-paths-are-built)). |
| `dock` | `dock: 3 wide, 46 long, 6 from left, spruce, railed, lantern posts every 12, 4 slips 3 wide, 9 long` | Optional, once, with `ground: ..., water 3 deep in front`. A walkway of the wood's planks (the theme's patio block if none is named) on the water along the cliff's foot, against its face, `3 wide`, `46 long` from `6 from left`, a block over the water's top row, on piles of the wood's logs standing on the bed every 3 along its outer row. `4 slips 3 wide, 9 long` puts 4 slips of water at its right end between finger piers 2 wide (`fingers 1 wide`), one more finger than slips, the last at the walkway's end, 9 long out from it, piles down each finger's sides every 3 and at its tip; each tip has a mooring post 2 high at both corners, a lantern on one of them, left and right in turn, and a post a block high on both sides halfway along. `railed` runs a fence of the wood along the walkway's water edge from its second block to 2 short of the first finger; `lantern posts every 12` stands a lantern post on it at the walkway's start, every 12 and at the rail's end (none within 2 of it). |
| `fountain` | YAML `fountain: {wide: 4, deep: 4, left: 10, front: 6}`; line `fountain: 4 wide, 4 deep, 10 from left, 6 from front` | Optional, in the yard. A basin standing there, its front-left corner that far from the site's left and front: a rim a block high round its edge, of the theme's walls' block or the one named (`stone bricks`), a coping of slabs on the rim (the rim's, or `polished diorite coping`), water inside on a floor of the rim's block (or `stone floor`). At least 3 x 3; not on a path or anything else standing there. A site may have more than one, a line each. `basin:` is `fountain:`. |
| `stores` | YAML `stores: {wide: 2, deep: 3, left: 2, front: 8, goods: barrels and hay}`; line `stores: 2 wide, 3 deep, 2 from left, 8 from front, barrels and hay` | Optional, in the yard. Yard stores on a patch that big, from that corner: the blocks named in turn like a chequerboard (`hay` and `hay bales` are hay blocks, `crates` barrels), each a block high or `stacked 2 high`; or laid cell by cell, `rows b2 h, h b, b2 -` (YAML `rows: [b2 h, h b, b2 -]`): rows front to back, each cell left to right, `b` a barrel, `h` a hay bale, a number after it its stack's height, `-` nothing, the patch as big as the rows. A site may say `stores:` more than once, a patch each; not on a path or anything else standing there. |
| `trees` | YAML `trees: [{kind: oak, left: 6, front: 17, seed: 3}]` (a list, an entry a tree); `trees: oak, 6 from left, 17 from front, seed 3` | Optional, in the yard; a line a tree. A broadleaf tree with its trunk at that place on the ground (counted from the site's edges, as `at:` is): a trunk 4 to 6 tall by its seed (a birch a row taller), leaves in its top four rows, 5 x 5 for the lower two and 3 x 3 for the top two, the 3 x 3s' corners left out and the 5 x 5s' in a ragged pattern by the seed and the place, as the greymantle castle kit's trees, cell for cell; leaves only where nothing stands. `oak` or `birch` (oak if left out); `seed` 1 if left out. Its trunk on ground nothing else stands on. `tree:` is the same. See [How trees are built](#how-trees-are-built). |
| `lantern posts` | `lantern posts: at 3 and 12 from left, at 5 and 12 from front` | Optional, in the yard. A lantern post at every pair of the places said, each 2 rows of oak fence (or the block named) with a lantern on top, as the paths' posts. `lanterns:` and `lamp posts:` are the same. |
| `stakes` | YAML `stakes: {square: {from: 2, to: 13}, posts: {block: oak fence, high: 2}, marks: dirt path}`; line `stakes: 2 to 13, oak fence posts 2 high, dirt path marks` | Optional, in the yard. A plot staked out for later on the square from 2 to 13 (from the site's left and front, both ways): a post of the block named, that many rows, at each corner, and a mark of the other block in the ground's row on every other block of the square's edge (where x + z is even), the corners too. |
| `things` | YAML `things: [well, 2 from left, 2 from front, water 3 deep]`; line `things: well, 2 from left, 2 from front, water 3 deep` | Optional, any number. The yard's furniture: the same words as `furniture:`, counted from the site's left and front edges, standing on the ground there (`floor +1` higher); a block already there from the yard or a building is an error. `well` builds a 3 x 3 head of cobblestone (or the line's block) with an open mouth, water `3 deep` down its shaft, fence posts at its corners, a spruce roof (`roofed with oak`) and a chain hanging in the mouth. Several are a list in YAML. `yard things:` and `props:` are `things:`. |
| `flowers` | `flowers: 3 from left, 3 from front, 10 wide, 8 deep, dandelion, poppy, cornflower, 2 each` | Optional, any number. A flower bed: the kinds in turn, `2 each` blocks of each before the next, planted row by row on every free grass block of that rectangle; the count runs on from one bed into the next. `flower beds:` is `flowers:`. |
| `ladder` | `ladder: back right, to the roof` | Optional. Where the ladder up through the floors climbs: the back wall's left end (the plain place) or `back right`; `to the roof` carries it on up through the floor under the roof onto a flat roof's deck (needs `roof: flat` and that floor). Needs 2 storeys or more, and not with `stairs:`. `front left` sets it against the left wall in the inside front-left corner; `on the side wall` sets it on the left wall at its back end (`on the right wall` for the right). `outside, right, 4 from the front` climbs the top tier of storeys set back from its terrace to the flat roof's deck, up that face that far from its front, and opens the parapet at its head. |
| `ends` | YAML `ends: {wider: 1, caps: stone brick slab, steps: yes}`; line `ends: 1 wider, stone brick slab caps, steps` | On a bridge on piers. The solid ends `1 wider` than the deck on both sides, `stone brick slab caps` slabs of that block on the wider part in the deck's row, `steps` a row of stairs of the walls up onto the deck off each end. `abutments:` is `ends:`. |
| `stringers` | `stringers: stripped spruce log` | On a bridge on piers. Logs of that block along under the deck: both edges end to end, and the middle over the open bays. `sills:` is `stringers:`. |
| `open to` | `room open to: house` (YAML: `open to: house` in the room's entry) | Optional. Takes out the wall this building shares with that one, so the two are one room: between their corner posts, on every storey the two have at one level, a row left over each opening as its lintel, the floors as they were (see [How a building opens into another](#how-a-building-opens-into-another)). Either building may say it (`open to: room` on the house is the same); `joined to`, `open into` and `opens into` are the same. Several are written `open to: house and shed`. |
| `walk` | YAML `walk: {crenellated: yes, railed: yes}`; line `walk: crenellated, railed` | Optional, on a wall run or a bridge. On a bridge, `parapet` (a row of the walls' block, `crenellated` merlons on it) or `railed` (the walls' wall block, or `railed with spruce fence`) runs along both edges of the deck, at the walking level. On a wall run its top row is a walk: `parapet` a row of the walls' block on the field face, `crenellated` merlons on it every other block (`crenellated` alone says both), counted from each corner of the ring or end of the run, or on the site's even blocks with `merlons on even blocks` (`odd` the others), `railed` a rail of the walls' wall block on the inner face (`railed with spruce fence` names it); `corbelled 1 out` stands the parapet a block out of the field face on a course of upside-down stairs of the walls (`on deepslate brick corbels` names their block; `parapet on deepslate brick corbels` says both), the walk a block wider. `parapet 2 tall` makes the parapet 2 rows of wall (on a bridge too), and `polished diorite coping` lays a slab on every column of it, on each merlon and between them (on a bridge too; not with a rail on the parapet). `rail on the parapet` stands a row of the walls' wall block along the parapet's top in place of merlons (`spruce fence rail on the parapet` names it; `a rail along the parapet` the same); in it, `posts every 5` sets a block of the walls every 5, and `lantern posts every 10` every 10 a block carrying two more of the rail's block and a lantern, the lantern 4 over the walk; the posts are counted along each side from its left (or front) end, `starting 1 from the left` the first that far in (on a wall run only so far). `wall walk:` is `walk:`. On a wall run, `corbelled on polished diorite, in 2 tiers` sets a second row of corbels under the first on every other block; `deepslate brick wall rail on the parapet` a rail along it; `posts every 5` and `lantern posts every 10` posts in the rail, `deepslate bricks posts` their block (a lantern post's foot too), counted from `starting 2 from the left and 6 from the front` (the front and back from the left, the sides from the front); `second tier on odd blocks` puts the second tier on the site's odd blocks (`even`, the default, the others). |
| `workshop hall` | `workshop hall: 11 wide, 9 deep, walls 5 tall, pilasters 2 wide at every corner, corbels every 2 along the left and right, ridge front to back, 45-degree roof, eaves 1, finials 2 tall, weathered to row 1 seed 11` | In place of `box:`: a compact stone hall from its `at:` corner, a course of the theme's foot under the theme's walls to the row `walls 5 tall`, the theme's floor at y 0 and as a ceiling on that row, 2 x 2 pilasters of the foot block at the corners named, a corbel every 2nd block under the eaves along two sides, a gable roof of the theme's roof (`45-degree` or `half-pitch`) with its ridge `front to back` or `along the front`, finials on the ridge's ends, moss and cracks low down only. Its `hall opening:`, `quatrefoil:`, `wall kilns:`, `round tower:`, `stone yard:`, `gantry crane:` and `hall blocks:` lines are its own, counted from the hall's front-left corner ([How a workshop hall is built](#how-a-workshop-hall-is-built)). |
| `hall opening` | `hall opening: front, at 4 to 6, rows 1 to 3, ring frame, sidelights blue then light blue then red, head glass yellow then purple, door` | With `workshop hall:`, any number, cut in order. One 3-wide pointed opening (`at 4 to 6`) or 1-wide square-headed ones (`at 2 and 8`) in a wall, over `rows`, under a lintel of the trim (or a `ring frame` round it, or `no frame`); stained glass a colour a row, bottom up (`stained glass`, a 3-wide one's `sidelights` and `head glass`); a `door` in the middle with a step up to it, or a `step` across an open one. |
| `quatrefoil` | `quatrefoil: front, centred at 5 8, orange bottom, blue sides, yellow middle, red top` | With `workshop hall:`. A plus of 5 stained glass cells in a gable wall, after the roof. |
| `wall kilns` | `wall kilns: against the left wall, at 2 and 6, 3 wide, bodies 3 rows tall, mouths at row 1, stacks to row 10, smoke 4 puffs, stone bricks` | With `workshop hall:`. A kiln against a side wall at each place along it: a square body, a domed shoulder of its stairs, a stack of four arms round an open flue, a lit blast furnace for its mouth and a lit campfire closed in under the flue. |
| `round tower` | `round tower: 7 across, centred at 0 0, walls to row 11, upper floor on row 5, opening into the hall at 2 2 3 and 2 tall, slits to the front and left at rows 2 to 4 and 8 to 10, spire radii 4.5 3.8 3.2 2.6 2.0 1.5 1.0, flue 2 tall` | With `workshop hall:`. A round two-storey tower on a block of the hall, the hall left out inside it: its ring of walls, floors, a way into the hall, slits, a corbel ring, a round cone spire a row a radius and a flue over a campfire closed in its top. |
| `stone yard` | `stone yard: across 12 to 20, back -1 to 8, gravel floor, stone brick wall 1 high` | With `workshop hall:`. A gravel yard beside the hall with a low wall on its right and back, after the weathering; its stock goes in `blocks:` lines. |
| `gantry crane` | `gantry crane: across 16, posts at 1 and 7, beam on row 7, hoist at 4 holding stone bricks on row 2, spruce wood` | With `workshop hall:`. Two log posts, a log beam along z with a brace inside each post, and a chain from the beam holding a block. |
| `hall blocks` | `hall blocks: lectern at 4 1 5, facing front` | With `workshop hall:`, any number. Read as `blocks:` lines, from the hall's corner, but set before the hall's weathering (the trade's fittings: a lectern, furnaces, casks, stonecutters, blocks being worked). |
| `norse hall` | `norse hall: 29 long, 11 wide, walls 4 tall, eaves 2, overhang 1, bowed 1 over the end 5, sheer 1 and 2, posts every 4, side door at 10, porch, gable doors left and right, dragon finials` | In place of `box:`, on a Norse site (the Frosthaven style): the timber hall every Frosthaven building is made from, its front-left corner (the front wall's left end, at its widest) at the file's `at:` ([How a Norse site is built](#how-a-norse-site-is-built)). A footing course (a third mossy) under a sill beam, posts `every` N and daub panels to the row under `walls N tall`; a roof of the theme's roof stairs `eaves` past the long walls and `overhang` past the gables, banded in the theme's stairs, on props, with a trapdoor fringe; `bowed B over the end L` steps the long walls in near the gables; `sheer A and B` lifts the ridge over the end bays and the overhang; a `side door` (with a gabled `porch`), hooded `gable doors`, an `open left gable`, crossed `dragon` or `small` finials (or `no`); `no inner posts`, `no smoke louvre`, `no daub`, `no props`, `no fascia`, `no bands`; `seed`; `raised 3 on stilts` lifts the whole hall onto dark oak stilts on cobble pads under its corners and wall posts, its props carried down to the yard (no porch: lay the steps in `blocks:`). Said twice (a list in YAML), the second hall, `from X Z`, is a wing. YAML: `long`, `wide`, `walls`, `eaves`, `overhang`, `bowed: {by, end}`, `sheer`, `posts`, `side door`, `porch`, `gable doors`, `finials`, `open left gable`, `inner posts: no`, `raised`, ... |
| `long fire` | YAML `long fire: {at: 14 5, each way: 3}`; line `long fire: at 14 5, 3 each way` | On a Norse site: campfires in a cobble kerb along x, N each way of the place, a cauldron at the right end. |
| `palisade` | `palisade: run from -15 to 15, gap for a 4 wide gate, buttresses every 6 from -13` or `palisade: ring 81 across, centred at 0 0, gap for a 4 wide gate` | On a Norse site: spruce logs on a cobble footing, every other one a row taller with a fence tip, a fighting walk of slabs on fence posts inside (`walk on row N`, default row 2), raking buttresses outside (a run only); the gap in the run's middle or on the ring's front row. `extended 62 east` draws a ring out into a D: its west half, straight runs along its north and south rows 62 past its east edge and a straight east end, its corners `corners rounded 12` (default 10). `logs N tall`, `seed`. |
| `palisade gate` | YAML `palisade gate: {wide: 4, tall: 4, at: 0}`; line `palisade gate: 4 wide, 4 tall, at 0` | On a Norse site: the gate in the palisade's gap at column `at`: dark oak posts, a carved lintel, a gabled hood with horn finials, banners, plank leaves swung open. |
| `watchtower` | YAML `watchtower: {corner: 4 2, square: 5, deck: 7}`; line `watchtower: corner 4 2, 5 square, deck on row 7` | On a Norse site: dark oak posts, knee braces under an overhanging deck with a fence rail, a hipped banded roof with a gilded finial, a ladder inside. |
| `open water`, `plank jetty`, `longship` | YAML `open water: {across: "-15 to 17", out: "-27 to -1", deep: 3}`; line `open water: across -15 to 17, out -27 to -1, 3 deep`; `plank jetty: across -1 to 1, out -1 to -13`; `longship: stern at -11, centred on -20, 23 long, beam 7, oars to the front` | On a Norse site: water over a sand bed (its surface a row below the yard, the grass over it taken away); a plank deck on log piles (`deck on row N`, default -1, flush with the yard); a clinker longship with a dragon prow, stern scroll, shield row, oars (`to the front`, `back`, `both` or `none`) and a striped sail (`no mast`, `no shields`). Each may be said more than once but the longship. |
| `woodpile`, `lantern pole`, `drying rack`, `spruce tree` | `woodpile: from 2 to 8 at 9, 2 tall, logs along x`; `lantern pole: at 6 -5, 3 tall`; `drying rack: from -4 to -2 at 2, 2 tall, hung with leather`; `spruce tree: at 3 9, 7 tall` | On a Norse site, each said as often as wanted: the yard's dressing, counted from the hall's corner. |

`box` is the only line needed; the rest are optional. `block` or `blocks`
after a number may be left out (`storeys: 2 storeys` is `storeys: 2`).

### How the box is built

The floor is level with the ground, and the walls stand on it. The box is
hollow.

### How a round plan is built

`plan: round` or `plan: octagon` keeps the box's square and fills only
the plan's cells in it. Each storey's walls are the cells with a side
outside the plan, one block thick, meeting corner to corner on the
slants, as the greymantle lighthouse, kiln and windmill build theirs;
everything inside them is the room, its floor and the floors between
storeys laid over it. There are no corners, so no corner posts (a
theme's are left out). The four flat faces, the straight runs at the
plan's front, back and sides (round 7: 3 blocks; octagon 11: 5), take
the door in their middle and the windows spread along them, as a
square's walls between its corners do. The ladder climbs against the
back wall at the left end of its flat face. A plinth fills the plan, a
foot, a band and a band at the top run round its ring, and storeys set
back are each the same shape, a block (or as many as said) smaller all
round, the terrace round them and its parapet following them. A flat
roof's slabs cover the plan a block out (over the walls when `flush`),
or with a parapet stand on the ring with slabs inside it, merlons on
every other block of the ring, one in the middle of each flat face. A
spire over a plan is a cone: as a square spire, an eave a block out
(none when `flush`), then rings of the plan's shape, each a block
smaller all round, two rows each, a full block under a stair facing in,
to a point.

So far a plan can't have a wing, a jetty, a patio, a balcony, a tower,
a chimney, dormers, a cellar, a sunk floor, an opening into another
building, posts along the walls, open walls, corners standing out, or a
gable, hip or shed roof: each stops with a message.

### How a raised box is built

`foundation: {type: raised, height: 1}`: the plinth fills the box's footprint from the ground up, and the floor is
its top layer (the floor's block inside the walls, the plinth's block
under them). `4 tall` still means 4 blocks of wall above the floor, so
the whole box and its roof move up. A stair of the plinth's block (or the
block itself, when it has no stairs) climbs to the floor in the middle of
the front, one per block of height.

### How a sunk box is built

`foundation: {type: sunk, height: 1}`: the site gets dirt under its grass, down to the box's floor. The floor is
that many blocks below the grass, the walls start on it (so the lowest
wall blocks stand where the grass was), and the inside is dug out. `4
tall` still counts from the floor, so less of the wall shows above the
ground. With a door, a stair of the walls' block is cut into the ground
in front of it, one per block sunk, down to the floor.

### How a cellar is built

The cellar is dug under the ground floor, which stays where it was and
becomes the cellar's ceiling. `3 tall` is 3 blocks of headroom, like
`tall` on the `box:` line, so the cellar's floor (the floor's block) is
4 blocks under the ground floor. Its walls are the walls' block (the
ground storey's), with no windows; on a raised box the plinth keeps its
own block where it passes round the cellar. The site gets dirt under
its grass down to the cellar's floor, as for a sunk box.

A ladder against the back wall, in the inside back-right corner, climbs
from the cellar's floor up through a hole in the ground floor. The
ladder up to the next storey (or the stairs) starts in the back-left
corner, so the two never meet; turning stairs that would reach the
back-right corner go to another.

`cellar: 4 tall, under the whole site` digs it under the whole plot, as
the greymantle stonemason's vault was first written:
its floor goes out to the site's edge and its walls stand on that edge,
the walls' block, so the site's sides show them in place of earth.
Round the house the ground (grass, the lane, the path) stays where it
was and is the cellar's ceiling, so the headroom under the yard is
counted from the ground, the same as under a house on the ground; under
a raised house the cellar reaches a row higher, into the plinth. The
house's walls stand on the ground floor, with nothing under them. The
ladder is where it was, in the house's back-right corner.

`cellar: 4 tall, under the whole site, deepslate bricks` makes the
cellar's walls (under the box or round the site) and its floor of
deepslate bricks, the house's walls and floors above keeping their own
blocks.

`cellar: 3 tall, stairs down` puts a flight of stairs in place of the
ladder: along the inside of the back wall, climbing to the right from the
cellar's floor, a stair up for each block along, its top step in the
ground floor's row at the back-right corner, the floor over each step
taken out for headroom. The stairs are the cellar walls' block made into
stairs (the floor's, else stone brick stairs), or the line's (`spruce
stairs down`). The room must be a block longer inside than the flight is
high; the block in front of the top step stays clear of furniture and
partitions.

Under a windmill (`windmill:`) the cellar is the base's octagon dug
down, its walls under the base's walls: `cellar: 3 tall, cobblestone,
stone brick floor, stone brick stairs down, along the left wall, railed
with spruce fence, closed with cobblestone` (the greymantle windmill).
The flight runs along the inside of one straight side, a stair a row,
its top stair in the base floor's row: `along the left wall` from the
front end of that side (stepped off sideways, toward the room, from the
top stair's high half) down toward the back, its foot landing straight
on inside the same side; otherwise along the back wall, climbing toward
the right (`climbing to the left`). The side must be a block longer than
the flight is high (a base 9 across with chamfers of 2 has sides 5 long
inside: a cellar 3 tall). The floor is open over every stair, the rail
on the room's side (not beside the top stair) and across the far end. A
windmill's cellar is under its base only, with its own block, floor,
stairs, rail and `closed with`.

### How a storage vault is built

```
vault: 6 deep
chest walls:
  - left 4 to 11, frames holding potato, wheat, carrot, beetroot
  - back 4 to 11
chest spine: 5 from left, 5 to 12 from front
vault stair: 10 from left, 4 to 10 from front, door on the left
sorting: [3 3 facing back, 7 10 facing back fed from above]
vault lanterns: 3 8, 5 4, 7 7
```

A storage vault is a cellar of chests under a whole farm, as the
greymantle cottage's. Every place on its lines is counted from the site's
front-left corner (x from the left, z from the front), as `blocks:` lines
in a yard are, so it does not move with the house.

`vault: 6 deep` sets its walk at y -6. The ring of walls on the site's
edge runs from 3 rows under the walk up to the ground, in three courses:
the trim at the walk, the band two rows up, the trim again over it as
the cornice; its corners stay the walls' block. The floor is two rows
thick, the slab under the floor block. The ceiling is a row of the
slab's block at y -2 under the ground; under each building's rooms the
row between that and the room's floor is the building's walls' block.

A `chest walls:` run stands in the row just inside the ring. Along it go
two chests, a post of the trim, two chests, and so on; a run that ends 3
blocks or fewer from a corner fills the gap with posts. Each column of
chests stands from a row under the walk, 3 high, facing the room, an item
frame on the ring over it. In front of the chests the walk is sunk a row,
of the band's block, so the lowest chest opens at the walk's level; an
item frame lies in that strip under the left chest of each pair, and a
step of the band's stairs climbs out of it by the last post.

A `chest spine:` is the same two-sided: a core of the walls' block,
chests both sides facing out, the band on top.

The `vault stair:` must climb exactly as many rows as the vault is deep:
its first tread is on the walk, its top step in the building's floor.
Its core is 3 wide, in the ring's courses, from 3 blocks before the first
tread (the landing, with a lantern on the core's wall and a button) to a
block past the top step; the floor and ceiling are opened over the
flight with 3 rows of headroom. The iron door stands in the core's side
at the landing, a button outside it.

A `sorting:` place is a copper chest on the walk with a copper golem
beside it; `fed from above` drops hoppers into it from the floor above,
for a drop-off in the house. `vault lanterns:` hang from the cornice row.

### How a partition is built

`partition: 4 from left, door 3 from front, oak planks` stands a wall of
oak planks on the room's column 4 (from the inside face of the left
wall, as furniture counts), from the front wall's inside to the back
wall's, every row from the floor to the ceiling. Its doorway is the
block 3 from the front, 2 rows tall; `door` hangs the building's door in
it (the door line's block, else the theme's), facing along x. A
partition from the front runs left to right instead, its door facing
along z. On the storeys above, a partition stands in that storey's room
(`upstairs`, `on storey 3`); `on every storey` stands one on each, on
the same column.

The partitions go up after the ladder, stairs, hearth and chimney and
before the furniture, so a partition in any of them is a mistake, and
furniture fits round the partitions. The section, the plans, the
cutaway and the storey cutaways label each partition where it is.

### How storeys are built

Each storey is a box as tall as `box:` says. Between one storey and the
next is a floor one block thick: the walls' block all round (so the
outside reads as one tall wall, and the corner posts run the full height)
and oak planks inside, or the `floor:` block. `box: 7 wide, 5 deep, 4
tall` with `storeys: 2` is 4 + 1 + 4 = 9 blocks of wall. The door is on
the ground storey only; the windows are the same on every storey, one
above the other. The roof sits on top of the last storey, and a chimney
grows with it.

`floor: spruce, 2 thick` makes each floor between storeys two rows: the
walls' block in the lower row and the floor's block on top, as the
greymantle style's slabs are ("floors are 2 blocks thick"). `4 tall`
still counts the room, so the storeys are 4 + 2 = 6 apart and the walls
of three storeys are 4 + 2 + 4 + 2 + 4 = 16 high. Stairs climb a block
more to each floor (5 for a storey 4 tall), the top one in the floor's
lower row, the floor open over every stair a storey's height under it;
a band `at the upper floor` is as many rows as the floor.
`stone bricks under the roof` lays one more floor over the top storey,
the walls carried up round it: the tall tower house's garret floor (its
crown), the lava house's roof deck, the kitchen house's loft floor. The
roof stands on it, and without stairs the ladder climbs through it into
the roof (not under a flat roof, which has no room).

A ladder, against the back wall in the inside back-left corner, climbs
from the ground floor through a hole in each floor above. It comes with
`storeys:`; there is no line for it. `stairs:` replaces it. Where a tower
standing out takes that corner, the ladder moves along the back wall to
the first block clear of it.

### How storeys set back are built

`storeys: 3, set back 2 every storey` builds each storey 2 blocks in
from the one below on every side; `every 2 storeys` keeps two storeys
to a tier before the next steps in. Where a tier steps in, the floor
under it is carried out to the walls of the tier below: a terrace,
edged with a row of that tier's walls. With a roof `parapet`, each
terrace gets one too (and with `crenellated`, merlons), so a keep's
walks match its top. The roof stands on the top tier. The ladder
climbs in each upper tier's back-left corner, a pier of wall behind it
where the tier below has no wall there. So far a set-back house can't
have a jetty, a wing, a tower, a balcony, a chimney, stairs, a half
storey or corners standing out: each of those meets a wall that moves.

`set back 4 then 3 at the sides, 1 at the front` steps each side in by
its own amounts: the left and right 4 for the second tier and 3 more for
the third, the front 1 for each, the back not at all, so it rises sheer
(the barracks). Every word that follows the tiers (the terraces, their
parapets, the ladder, winding stairs) asks each tier for its own box,
so nothing else changes. `stairs: stone bricks, outside at the sides`
lays a flight on each terrace against the sides of the tier standing on
it, a block out of the tier's wall: one stair per block from the
terrace's walking level to the one above, the lowest at the back, each
on a column of the tier's walls' block; then a landing a block in from
the tier's front wall, as thick as the floor, its top level with the
terrace above's floor, that terrace's parapet and merlon over the
tier's wall beside it taken out, and a door from the tier onto the
terrace under the landing (when the front is set back, so there is room
to step out). The top tier has no flight: the roof is reached by the
ladder inside. A flight needs a side set back 2 or more (the parapet
and the stair) and room from the tier's front to the terrace's back
wall.

### How a half storey is built

`box: 7 wide, 5 deep, 4 tall, 2 tall upstairs` with `storeys: 2` builds
the ground storey 4 high and the storey above 2 high: a knee wall, with
the room under the roof. It is the storey's own height and nothing more,
so the floor between, the beam, the corner posts, the ladder or stairs
and the roof are built as for any second storey; the roof just starts
lower (on the step 38 house, the walls' top is y = 7, not y = 9). A half
storey is the top one (`storeys: 2`), lower than the ground storey.

Its windows follow one rule: a window upstairs needs wall over it. Under
the eaves, the knee wall's top row has the roof over it, so the front
and back walls of a gable roof get none (dormers are for those, see
[How dormers are built](#how-dormers-are-built)); in the gable ends the wall goes on up, so a window there may
even reach above the knee wall, as far as the gable has wall over it. A
hip roof has no gable ends, so only a knee wall of 3 or more gets
windows (in its lower rows).

### How walls upstairs are built

`walls: stone bricks, spruce upstairs` makes the ground storey's walls
stone bricks and every storey above it spruce planks. The floor between
them shows on the outside as a beam: a row of the corners' block (logs
lie along the wall) between the corner posts, with the floor's block
inside. The corner posts run the full height as before, so with
`corners: oak logs` the upper storey reads as a simple timber frame. The
roof's gable ends (and a shed's filled-in sides, or a parapet) are the
upper walls' block. Windows and doors are placed as before.

### How a base course is built

`walls: stone bricks, cobblestone at the foot` makes the bottom row of
the ground storey's walls cobblestone, all the way round, the corners
included: the corner posts start on top of it, so it reads as one band.
A door cuts through it like any wall; the windows are above it. On a
sunk box it is the lowest row that shows, the one at the grass. On a
raised house it sits on the plinth, so with a cobblestone plinth the
house has a two-block cobblestone base: the plinth under the floor, the
foot beside it. A wing gets the same foot.

### How weathered walls are built

`weathered` swaps some blocks of the walls for their cracked and mossy
kinds: about 18 in 100 cracked and 12 in 100 mossy, the rest as they
are. Which blocks is fixed by where they are, so a file builds the same
house every time (there is no seed to set), and moving it with `at:`
gives a different but just as even pattern. It touches the walls' blocks
(the walls, the foot and the walls upstairs) wherever they stand in the
edge of the house: walls, gable ends, a parapet, the cellar's walls, and
a plinth's edge when it is the foot's block. It never touches a chimney,
the corners, trim or floors inside.

Only some blocks have such kinds: stone bricks (cracked and mossy),
cobblestone (mossy), deepslate bricks and polished blackstone bricks
(cracked). Others stay as they are, so `walls: stone bricks, calcite
upstairs, weathered` weathers the stone and leaves the calcite clean.
When nothing on the line can weather, Mason says so and lists the blocks
that can.

### How corners standing out are built

`corners: stone bricks, standing out` builds each corner post as a
pilaster: a 2 x 2 column of the corners' block, the box's corner block
and the three blocks outside it, so it stands a block proud of both
walls and shows 2 blocks of face on each. It rises from the ground (a
raised box's plinth stands beside it; a sunk box's starts at its floor)
to the top of the walls, under the roof's eaves, which run over it. With
a foot, its bottom row that shows is the foot's block, so the band goes
round it. The walls, doors and windows stay where they were: the
pilasters are outside the box, so the rooms are the same. They need a
block of the site round the box, and a house with no wing or jetty so
far (the wing would meet a pilaster at the shared wall).

### How recessed panels are built

`walls: stone bricks, cobblestone 2 high at the foot, 3 thick, panels
recessed 1 between pilasters 3 wide` (in YAML `walls: {block: stone
bricks, foot: cobblestone, foot rows: 2, thick: 3, pilasters: 3,
recessed: 1}`) builds the walls whole and thickened first, then, tier by
tier (a set-back tier its own; a box not set back one tier), takes the
face out of every column of each face but the 3 at each end, from the
row above the tier's lowest (the ground tier's foot, 2 rows here, stays
whole) to its top storey's last row of wall; the floor over it stays at
the face, a band between the tiers. What stood in the face other than
wall (glass, a window's trim, the stairs of an arch) is put a block back
in the wall behind, so a window sits in the panel's plane with its
opening running on behind it; a door goes back whole, its foot too. The
weathering of weathered walls takes the panels' new face as well. The
greymantle ward keep's tiers are built this way (`keep_concept.py`'s
`PILASTER_W` and `BASE_COURSE`).

### How quoins are built

`corners: polished diorite, quoins 3 high` builds the walls as if the
corners line named no block (the walls run round the corners), then,
once everything else in the walls is built (windows, bands, towers),
sets the quoins:

- Each storey's four corners, a tier set back having corners of its own,
  from the storey's lowest row (the floor's rows under it included) to its
  top; and each tower's four corners from its foot to its top, but a
  corbelled turret's. A box corner inside a tower standing out is left
  out (it is the tower's middle); under a turret hung off a corner the
  box's corner stops under the turret's corbels.
- The rows are counted in courses from the box's lowest wall row, so the
  courses are level all round. Long and short: in even courses the corner
  stone and the one beside it along the front or back wall, in odd courses
  the corner stone and the one beside it along the side wall, each turned
  inward. Every other row: the corner stone alone in the even rows.
- A quoin replaces only the walls' block (or the walls upstairs'): a foot,
  band, crown, window, door, merlon or corbel stays.

### How a jetty is built

Every storey above the ground storey is built as if the box were that
much deeper, out at the front (and wider, with `sides`). The floor under
the upper storey runs out to the new front wall, so from below the
overhang shows its edge: the walls' block, or with walls upstairs, the
oak log beam. The ground storey, its door, step and windows stay where
they were. The upper storey gets its own corner posts at its own
corners, and its windows are shared out along its own, longer walls.
The roof sits on the upper storey, so it overhangs the jettied wall by
one block like any other.

### How stairs are built

One stair for each block of storey height, each one block up and one
block along from the last, then one block of the floor above to step off
onto: `4 tall` takes 4 stairs and 5 blocks of wall. The flight runs along
the inside of the back wall, climbing from left to right, when the back
wall is long enough inside; otherwise along the left wall, climbing from
the front. If neither is long enough, Mason says so. The floor above is
open over every stair but the lowest, so there is headroom all the way
up. With more storeys, each flight sits right above the last.

`turning` bends the same flight round an inside corner of the room: it
is as many blocks long (one per block of storey height, then the floor
above), but the middle one sits in the corner as a landing, a full block
of the stairs' wood, where the flight turns. Half the stairs (rounded
down) come before the landing, the rest after it: `4 tall` is two stairs
up one wall, the landing, one stair along the next wall, then the floor
above. Mason picks the corner: the first of back left, back right, front
left and front right where the flight fits, in each corner first up the
side wall and turning onto the back (or front) wall, then the other way
round. Every flight, straight or turning, keeps clear of the block just
inside each door and in front of a hearth, and its stairs keep off the
top of the cellar's ladder; if no corner is left, Mason says what is in
the way, or how long the two walls must be.

### How winding stairs are built

`stairs: winding` takes the cells just inside the walls, every one with
a block of wall beside it or at its corner, in order round the room:
the front, the right, the back, the left. It starts beside the front
door, going right, so the stair has climbed out of the way by the time
it comes round to the door. Where the way runs straight the cell is a
stair, a block up; where it turns (a square's corner, every block of a
round plan's slant) it is a landing, a full block of the stairs' block,
level with the stair before it, as the greymantle enchanting tower's
winding stair is flat across each chamfer. It goes on round to a stair
under each floor's top row, steps off onto the floor, and on from the
next block, up to the top storey; the floors are open over every block
of the way a storey's height, and a window that would open onto a stair
is left as wall. A storey set back: the way goes round the smaller room
from the nearest block. A lap needs 4 stairs at least, so there are 3
clear rows under the lap above, and the way must be above head height
in front of a door. `winding round a newel` runs the same way round the
8 blocks round the room's middle block, a column of the stairs' block
from the ground floor to the top floor's top row, a stair on each side
and a landing at each corner, 4 up a lap, as the greymantle
lighthouse's newel stair. `to the roof` takes the way on round the top
storey to a stair under the floor under the roof, the deck open over the
way above it a storey's height (the newel's top block stays in the
deck), so a lantern or lookout `on the roof` is reached from below: the
building on the roof is open over the same blocks.

### How a patio is built

The deck is as wide as the box and level with the floor: on the ground
for a box on the ground, on a solid plinth for a raised box (the plinth's
block under it), and dug into the ground for a sunk box. The door opens
onto it. The front step moves from the wall to the patio's front edge,
in the middle: a raised box's steps go down to the grass, a sunk box's
go up to it.

### How a patio at a side is built

`patio: left, 3 deep, spruce, roofed` lays the deck along the whole left
wall, from the front corner to the back, 3 blocks out, level with the
floor. Its roof is the front patio's lean-to turned to the side: rows
along the wall, the lowest at the deck's outer edge, climbing a block for
every two towards the wall, its top row against it at the eaves (or
under the upper windows). The posts stand at the deck's two outer
corners (`4 posts`: and either side of the railing's opening). `railed`
runs the fence along the outer edge and both ends back to the wall, open
in line with a door in that wall, or in the middle. So far the box is on
the ground (not raised or sunk), with no balcony or jetty, and the wing,
a tower outside or a chimney stands on the other side.

`pitch normal` (on a patio at the front or a side) builds its roof of
stairs alone, a block up for every block in, so 3 deep falls 2 from the
wall to the posts, where the usual lean-to (`pitch low`, the default)
falls 1. A patio's lean-to has no `pitch steep`: it would climb into the
windows over it. The theme's pitch is the house roof's, not the patio's.

### How a patio roof is built

`roofed` puts a lean-to over the whole patio, of the patio's wood
(oak stairs and slabs for an oak patio): rows across the patio, a stair
then a slab in turn, climbing one block for every two towards the house,
like a shed roof turned to face the front. Its top row sits against the
front wall: on a one-storey house it is the main roof's front eave row,
so the two roofs meet; over a half storey it is at the half storey's
floor (its knee wall has no windows to keep clear of); on a taller house
it is just under the upper windows. `roofed with dark oak` builds it of
that block's stairs and slabs instead (the block must have both, as for
a roof). A theme gives no block of its own for it: the deck's block
comes from the theme's `patio:` line, and the roof is that wood unless
the house's line says `roofed with`. Its front edge stands on a fence post of the same wood at each
outer corner, from the deck up. `4 posts` adds two more, one either side of
the front steps (the posts round a doorway); a step too near a corner
for them is an error. If the edge would come less than 2
blocks above the deck (a patio too deep for the house), Mason says so.
A roofed patio can't have a balcony over it.

### How a patio railing is built

`railed` puts a fence one block up from the deck along its front edge
and down both sides to the wall, open over the front steps (or, with no
steps, in front of the front door). The posts of a roofed patio and the
railing are one fence: of the deck's wood (oak for a deck that is not a
wood), or `railed with oak` (`railed with oak fence` is the same). A
patio can be railed without a roof.

### How a balcony is built

The floor between the ground and upper storeys runs on out of the front
wall, over the whole patio, in the balcony's block. A fence stands along
its front edge and down both sides, back to the wall. A door from the
upper storey, the front door's block, opens onto it in the middle of the
front wall, right above the front door; the windows keep clear of it as
they do of the front door. The patio below keeps its full height.

With `on posts` it needs no patio: it reaches 3 blocks out (a patio's
depth when none is given), and a fence post of the same wood stands
under each outer corner, from the ground up to the balcony floor. Over
a patio, `on posts` puts the same two posts on the deck.

### How the door and windows are placed

The door stands on the floor in the middle of the front wall (left of
the middle when the wall's length is even), two blocks high. On a raised
box it opens onto the top of the front step.

A door moved off the middle (`door: front, 1 right of the middle`) is
built just as one in the middle, that many blocks along: everything
that follows a door follows it (its step, its lintel, windows clear of
it and the block either side, stairs clear of the block inside it, and
a balcony's door above the front door). "Right" and "left" are as seen
from the front, on the back wall too, so `doors: front and back, 1 right
of the middle` puts both doors in line. A door moved onto or past a
corner is an error.

A pair (`2 wide`) takes the two blocks nearest the middle of its wall:
centred on a wall of even length, and on an odd one (a 7-wide box) the
middle block and the one to its left, the same tie-break as a single
door on an even wall. The two doors are hinged at their outer sides.
Everything that follows a door follows both: a step under each, a
lintel over each, windows clear of both and the block either side, and
stairs never over the block just inside either. A balcony's door stays
a single door over the middle. A pair needs a block of wall between it
and each corner, or Mason says the wall is too short.

Windows start one block up from the floor, so a one-block window's top
lines up with the top of the door. A taller window (`2 tall`) keeps the
same bottom and grows upward, so its top is above the door's; there is
always a row of wall under it, so a window can be at most one block less
tall than its storey (Mason says so otherwise). Each wall is shared out into equal stretches,
one per window, and a window goes in the middle of each. The corners are
never windows, and in a front wall neither are the door and the block
either side of it. A wall with room for fewer gets as many as fit (a
wall with no room gets none). A window that would open onto a stair just
inside any of its rows is left as wall.

An open window (`open`) is placed and sized just as a glazed one, and
takes the same lintel and sill; its blocks are simply left empty, after
everything else is built, so a gable filled up under the roof or a
dormer's window stays a hole too.

A pair (`2 wide`) is placed by the same rule: the two blocks nearest the
middle of its stretch (on a tie, the right or back one, as for a single
window). A wall gets as many pairs as fit with a block of wall either
side of each, so a 4-block wall gets one pair in its middle, not two
touching; a pair never straddles a door. On a 7-wide box the front wall
beside a door has no room for a pair, so it gets none; a 9-wide box has
a pair either side.

A wall's own number (`3 at the back`) is spread along it by the same
rule; any wall the line doesn't name gets the `per wall` number, and
with none, no windows (`windows: 2 at the front` is the front only; a
wing's walls are named only by `per wall`). An own number marked
`upstairs` (`1 at the front upstairs`) is for the storeys above; what
upstairs doesn't say is as below.

Windows marked `upstairs` (`1 per wall upstairs`, `1 tall upstairs`, `1 wide upstairs`)
change only the storeys above the ground one; what the line doesn't mark
is the same on every storey, so `2 tall, 1 per wall upstairs` makes the
one window upstairs 2 tall too. Upstairs windows of their own are spread
over their own wall: they keep clear of a door on that storey (a
balcony's) and of a chimney against the wall's middle, not of the doors
and hearth below.

A wing door stands in the middle of the wing's front wall, like the
front door in the box's. On a raised or sunk house it gets its own step.

A back door stands in the middle of the back wall, opening outwards. On
a raised house a step goes down from it to the grass behind; on a sunk
house a step is cut up to the grass. The back windows keep clear of it
as the front windows do of the front door.

A side door (`left` or `right`) stands in the middle of that side wall,
opening outwards, with its own step like a back door. The windows in
that wall keep clear of it and the block either side; on a 5-deep box
that leaves no room for any. A side door can't go in the wall the box
shares with a wing.

Stairs inside never cover the block just inside a door: if a door is in
the way of the back wall's flight (a back door), they take the left
wall; if that is in the way too (a left door) or too short, Mason says
so.

A door upstairs (`doors: front and back upstairs`) stands in the
middle of its wall on every storey above the ground one, on the floor
between storeys, placed, sized and moved by the line as the doors below
are. Under it the floor's block (the floor between storeys) runs a
block out of the wall, as wide as the door: a ledge, as a loading door
has, with nothing under it. The windows keep clear of it as of any door
(on every storey, unless the windows upstairs are set apart), a lintel
goes over it, and the stairs keep clear of the block inside it, so no
stairwell opens there. It needs a full storey (not a half storey), not
the wall shared with a wing, not a chimney in that wall's middle, room
on the site for its ledge, and at the front no balcony (whose door is
there already) or patio roof.

### How an arch is built

An arch is two upside-down stairs side by side, each with its lower step
at the outer side, so the opening narrows from two blocks to one in the
middle for half a block and then closes: a small pointed top. An arched
window's arch is its own top row (a `3 tall` window is open two rows and
arched in the third), so it needs windows 2 tall or more; a door is
always 2 high, so its arch stands in the row over it. Either needs a
pair (`2 wide`): a one-block opening has no middle to step in to.

The arch's stairs are the trim's block, or with no trim the walls'
block, so it must be a block the game has stairs of (`walls: calcite`
with no trim says so). The trim's lintel goes over the arch: over the
window's top row, as for any window, and over a door's arch, a row
higher than over a plain door. Every window on the line is arched,
the tower's too; the dormers' windows and a balcony's door are not.

### How a spire is built

A spire is square rings of the roof's block, each a block inside the one
below, stepping in to a point: first an eave of stairs one block out
from the walls all round (one row), then, from the walls in, two rows a
ring, a full block under a stair that faces in, so it climbs two rows
for every block in, and at the top a point one block wide, a full block
under the block's wall (`deepslate tiles` ends in a deepslate tile wall;
a block with no wall, such as oak, ends in a second full block). It is
hollow inside. It needs a square to stand on, and an odd width so the
rings close on one block: a box 9 x 9 takes 11 rows; a 3-wide tower
takes 5. The roof's `pitch` doesn't apply (a theme's `pitch steep`
leaves a spire as it is), and a spire has no ridge. A spire on the box can't
cover a wing so far; a tower's spire is the same, standing on the
tower's walls.

### How a spire in stages is built

`roof: spire, deepslate tiles, in stages of 1, 2, 3, 3, 3, 3 and 3 rows,
the first 1 out, chamfers 4, 3, 3, 2, 2, 1 and 0` builds the spire as a
list of stages, from the bottom up, as the greymantle Python builds the
enchanting tower's and the ward keep's. In YAML it is a list:

```yaml
roof:
  style: spire
  block: deepslate tiles
  stages:
    - {rows: 1, out: 1, chamfer: 4}
    - {rows: 2, chamfer: 3}
    - {rows: 3, chamfer: 3}
```

or, every stage a block in from the one under it, `roof: {style: spire,
block: deepslate tiles, stages: [3, 3, 3, 3]}`. A stage is the plan's
shape pulled in by its inset on every side: the first as wide as the
walls (`the first 1 out`: a block outside them, `out: 1`), each after it a
block in from the one under it (`stepping in 1, 2 and 1`, or `in: 2` on
a stage). Each of its rows is full blocks of the roof's block from its
edge in to the next stage's ring, so the stage above stands on it and the
middle is hollow; its top row's edge is stairs facing in, but a stage of
5 cells or fewer is full blocks. The last stage is covered all over and
is the top: no point is added, so a stage list may end flat (the keep's
6 x 6, for a beacon) or on a single block (the enchanting tower's
needle). On an octagon each stage's corners are cut as a regular
octagon's of its width, or by its own chamfer (`chamfers ...`, one for
each stage, or `chamfer:` on every stage in YAML). Over a floor under the
roof the first stage is in that floor's top row, as a flat roof's deck
is; on a drum, on the row over it. `solid` fills under the stages.

### How a spire on a deck is built

`roof: flat, stone bricks, parapet, spire of deepslate tiles, drum 14
tall` builds the flat roof as before, then a square in the middle of
the top storey's deck: as wide as the line says, or the deck less the
parapet and a walk of one block inside it (a 16-wide top storey takes a
12-wide spire). With a drum, a ring of the top storey's walls a block
thick (or as the line says, `drum 14 tall, 2 thick`: the cells less than
2 in from its face) stands on that square, the deck under it solid, as
many rows above the deck as the line says, hollow inside; the spire stands on the
drum, or with none on the deck itself. The spire is built as a spire
roof is (see [How a spire is built](#how-a-spire-is-built)): an eave a
block out, then rings two rows each; on an even width the last ring is
2 x 2, each block topped with the block's wall, so a spire on a deck
may be any width. Left without a block, it is the theme's roof block
(greymantle: deepslate tiles), as a tower's roof is.

A drum may have a belfry: `belfry openings 2 wide by 8 tall` takes out
of the middle of each face (its first column `(width - 1) // 2`, as the
ward keep's `belfry_cols`) that many columns, from the drum's third row
up, through its whole thickness; the sill is a bottom slab in the face
in the row under the opening, the head a block in the face in the row
over it. The drum's corners are laid first, then the foot ring in its
lowest row and the band in its top row round its face, so a corner
under the band is the band's block, then the openings.

### How a roof on a deck is built

`roof: flat, stone bricks, parapet on polished diorite corbels,
crenellated, hip of deepslate tiles` builds the flat roof and its parapet,
then a hip roof (or `gable of ...`, a gable) on the deck: flush and at
the normal pitch, its first ring on the row over the deck along the edge of the
largest rectangle of the deck inside the parapet (the box itself when the
parapet stands out on corbels, else a block in) that nothing stands on in
that row. The towers' tops and a stair head stand there, so the roof
keeps clear of them: on the greymantle gatehouse, the deck's front row,
where the towers' backs are, is left as a walk and the roof is 12 x 6
behind it. Its rings climb a row a block in, as any hip roof's; on an even
span the top is two rows of stairs facing each other. It is built after
the towers. A deck carries a spire or a roof, not both.

### How a gable roof is built

The ridge runs along the box's longer side (along the width when the box
is square), unless the roof line says which way: `ridge front to back`
puts a gable over the front wall and one over the back, `ridge side to
side` puts them over the side walls. The roof overhangs the walls by one block all round and climbs
one block for each block inward. When the span is odd, a slab of the same
block caps the ridge. The triangles at each end are the walls' block
(the `upstairs` block, when there is one).

`crow-stepped` carries each gable's end wall up through the roof: the
roof's blocks over the gable wall are the walls' block, and a block more
stands on each, one row above the slope, so the gable's edge steps up to
the ridge (two rows a step on a steep roof, one on a gentle one), as the
greymantle tower houses' gables. The roof has no verge past a
crow-stepped gable; its eaves still overhang unless it is `flush`. `crow-stepped
with polished diorite` makes each step's top block of that block, a
coping over the walls' gable. `gable walls up` does the same without the
steps: the gable wall fills the roof's end column up to the slope and no
block stands over it, the roof's courses stopping inside the walls, as
the greymantle kitchen house's steep gable.

### How odd blocks are set

```
blocks:
  - smoker at 4 1 4, facing front, lit
  - hopper at 4 2 4, facing down
  - spruce slab at 1 0 2 to 1 0 5, half top
  - air at 10 16 3
```

Each `blocks:` line is read as a block (or `air`), a place, an optional
far corner and the block's properties. After the whole site is built,
yard and ground included, each line in turn puts its block at every cell
of its box, x y z counted from the house's front-left corner on the
ground it stands on (a yard with no building: the site's front-left
corner), so a later line wins over an earlier one and over every word;
`air` removes what is there. Then the file's swaps run over every block,
these too, so a variant's `swap` turns them as it turns the walls. A
stamp keeps a `blocks:` line's grass or dirt under y 0 (the site's own
ground it leaves out). The words say the building; `blocks:` says what no
word does, a handful of one-offs a file, each with a comment saying why:
the cottage's drop-off hoppers into the vault, the stable's door halves.
A run of blocks that repeats is a word's job (the vault's chests are
`chest walls:`, the stable's stalls `stalls:`, the food farm's beds
`plots:` and `garden:`).

### How a hip roof is built

(`ridge front to back` and `ridge side to side` turn a hip roof's short
ridge the same way as a gable's.)

Like a gable roof, but the two ends slope too, so there are no
triangles of wall. Each layer is a ring of stairs one block inside the
one below. On a long box the top is a short ridge of slabs (or two rows
of stairs meeting, when the span is even); on a square box with an odd
span, a single slab.

### How a shed roof is built

One slope across the whole box, rising from the front to the back, one
block for every two blocks back: a row of stairs, then a row of slabs
half a block higher, in turn. It has a one-block overhang all round. The side
walls are filled up to the slope with the walls' block, and the back
wall up to the roof, so the back is the tall side.

### How a flat roof is built

One layer of slabs of the roof's block, sitting on top of the walls and
overhanging them by one block all round. Nothing is filled in above the
walls. A chimney rises to 2 blocks above the slabs.

With `parapet`, there is no overhang: the walls go on up one block, in
the walls' block, round the edge, and the slabs fill the inside at the
same level. The corner posts stop below it, so the parapet reads as a
band of the walls' block along the top. On a wing the parapet runs round
the wing's roof too, and the box's wall between them stands as part of
the box's parapet.

Over a floor under the roof (`floor: ..., 2 thick, stone bricks under
the roof`), that floor is the deck: no slabs are laid over it, its top
row is walked on, and the parapet stands on the walls round it, a row
higher than the floor's top (step 84), as the greymantle keep's top deck
and the small bank's roof slab. With no parapet, the floor alone is the
roof.

With `crenellated`, merlons of the same block stand on the parapet, one
row higher: one at each corner, then every other block along each wall,
counted from the nearer corner, so a wall reads the same from either
end (an even wall has a merlon, or a gap, two wide in its middle). A
wing's parapet gets its own; the box's wall between them keeps the
box's.

With `parapet 2 tall`, the parapet is that many rows of the walls' block,
and the merlons stand on its top row. With `polished diorite coping`
(step 111), each column of the parapet gets a slab of that block on its
top: on a merlon over the merlon, between merlons over the parapet's top
row, as the greymantle castle's `parts.parapet` (the keep's, the curtain
walk's and the watch tower's lookout copings); on a parapet with no
merlons, all along its top, as the banks'. A terrace's parapet (storeys
set back) is the roof's, so it has the same rows and coping. Outside
stairs don't go through a coped or taller parapet so far.

With `corbelled 1 out`, the deck steps out a block all round: the
walls' top row gets a ring of the corbels' block outside it (the deck's
edge), on a course of that block's stairs upside down under it, facing
in, as the greymantle castle's corbel courses. The parapet and its
merlons stand on the ring, the slabs fill everything inside it, over the
walls' top too, so the walk is the box's own size and the deck two wider
each way. The house's walls and corner posts are as before, up to their
top row.

With `parapet on polished diorite corbels` (step 112), the deck doesn't
step out: the course of upside-down stairs is in the walls' top row
itself, a block outside it, facing in, and the parapet stands on it a row
higher, its merlons on that, as the greymantle gatehouse's
`machicolation`. The walk is the walls' top and the deck inside them.
Towers standing out (or outside) keep their own walls: the course and the
parapet go round them, beside their walls and between them, and nothing
of it goes inside one.

### How eaves above the walls are built

With `eaves above the walls`, every row of a gable, hip or shed roof is
built a row higher than without it: the eave row a block out at the row
over the walls' top, the next row over the wall a row over that, and so to
the ridge, a row higher too. Where a row passes over a wall, the wall is
filled up to it as always, so the walls (and a gable's end walls) gain a
row under the roof. A flat roof's slabs and a spire's eave already lie
over the walls' top.

### How a flush roof is built

`flush` takes away the roof's one-block overhang all round: the lowest
row of stairs sits on the walls' top, in line with their outside face,
and a gable's end rows stop over the gable walls. Every row over the
walls is where it would be with the overhang, so the ridge is as high
as before; only the ring outside the walls is gone. It works on a
gable, hip, shed or flat roof, at any pitch, and on a wing's and a
tower's roof, which follow the box's. A spire keeps its eave, and a
parapet has none already.

`flush at the back and sides` (or `overhang at the front`) takes away
only the blocks outside those walls: the back eave and the gable ends'
verges, the front eave a block out as before. The rows are where they
would be with the overhang all round, so the ridge stays; the sides are
the box's own, left and right as seen from inside, looking out the front (-x and +x), whichever way the
ridge runs.

### How a roof's pitch is built

`pitch` on the roof line says how fast a sloping roof climbs, by name or
by its rise, the blocks up for each block in (`roof: gable, spruce, pitch
steep`; in YAML `roof: {style: gable, block: spruce, pitch: steep}`):

| pitch | rise | a gable or hip | a shed |
|---|---|---|---|
| `pitch low` | `1/2` | a ring of slabs a row over the walls, then one of full blocks beside it, and so on up: one up for every two in | not a shed's |
| `pitch normal` (the default) | `1` | all stairs, one up for every one in | stairs and slabs, one up for every two back |
| `pitch steep` | `2` | two up for every one in, a full block of the roof's block under each stair but the overhang's, so the slope is solid | all stairs, one up for every one back |

The rise is a gable's or hip's: a shed climbs half as fast at each
pitch, as it always has. Degrees are not a pitch (`pitch 45` says to
write low, normal or steep). `steep pitch` is `pitch steep`, and the
pitch may come anywhere on the line. Everything else is the same at
every pitch: the one-block overhang all round (gable ends too), a slab
on an odd ridge (a full block with `full ridge`), the gable triangles
filled up in the walls' block, a wing's roof at the box's pitch, a
chimney 2 above the ridge. A tower's hip follows the roof: steep under a
steep roof, else normal. A flat roof has no pitch, and a spire is steep
already (`pitch steep` on either is an error); `pitch low` is a hip or
gable's only.

A line without `pitch` takes the theme's (`roof: deepslate tiles, pitch
steep` in the theme; see [Themes](#themes)) where the roof can take it
(a theme's `pitch low` leaves a shed normal), else normal. The house's
own `pitch` always wins.

Mason's roofs once said `steep`, `not steep` and `low pitched` (with
`steeply pitched`, `low-pitched`, `half pitch` and `half pitched`), in
YAML `steep: yes` and `low pitched: yes`. Each now stops with its new
spelling: `'steep' is now 'pitch steep', like 'roof: gable, oak, pitch
steep'`, `'steep: no' is now 'pitch: normal'`. On a patio the old
`steep` (all stairs) is `pitch normal`. Step 137
(`step137_roof_pitch.mason.yaml`) shows the three side by side.

### How trim is built

`trim:` names one block, and the rule is the same for every opening: one
block of it straight over each door (two above the door's foot), each
window (over its top row, however tall it is) and a hearth, and one
straight under each window. A balcony door
gets a lintel too. Trim takes the place of wall only: the foot of the
walls (a sill in the base course), the walls upstairs, the walls' own
block. Where the block over or under an opening is anything else (a
corner post, the beam, a floor, the roof, or nothing yet because the
window is in the top row), it is left as it is. Nothing goes beside an
opening, so trim never runs into a corner or another window.

### How a wing is built

The wing's back wall is in line with the box's, so a wing less deep than
the box is set back from the front: that step in the front is the L. The
wing shares the box's side wall, and the stretch of it between the wing's
front and back walls is left open, so inside it is one L-shaped room on
each storey. The wing gets its own corner posts, also where its front
meets the box. The box and wing are placed together: centred on the
site, or with `at:` naming their front-left corner.

The wing's roof is the box's style and block, its ridge running out from
the box. It stops at the box: it never goes over the box's walls, and it
covers the box's overhang on that side. A wing no deeper than the box has
a ridge no higher, so on the box's gable end (a box wider than deep) the
wing's roof meets the gable wall cleanly. Against a sloping side (a deep
box, or a hip roof's end) small gaps can show where the slopes cross.

A wing with fewer storeys (`1 storey`) is open into the box only on its
own storeys; above them the shared wall is an outside wall of the box,
with windows like any other. The wing's roof sits on the wing's own top
and stops at that wall. A window there stays when it is above the wing's
roof and is left as wall when any of it is behind the roof (a steep wing
roof can climb past a window's bottom).

A shed on the wing (`roof: gable, oak, shed on the wing`) is a lean-to,
built like the roof over a patio: rows of stairs and slabs in turn, one
block up for every two in, its top row against the box's wall at the
height of the storey above the wing, so just under that storey's
windows. It slopes down away from the box over the wing and one block
past its outer wall and its front and back. The wing's walls follow the
slope: they stop under it at the outer side and are built up to it near
the box. The outer wall must keep 3 blocks above the floor, so a wing
too wide for that gets "make the wing narrower". A wing as tall as the
box has no wall above it to lean on, so it needs fewer storeys.

A cross wing (`wing: back, 5 wide, 4 deep`) stands behind the middle of
the box's back wall (a block left of the middle when the two widths can't
be centred), sharing that stretch of it, which is opened up between the
wing's corner posts; with `at:` left out the box and wing together are
centred on the site. Its roof is the box's style running back from the
shared wall, so a gable's ridge runs front to back, across the box's: on
a box wider than deep the two ridges cross, a T. The box's roof stops over
the wing (its back eave between the wing's side walls is left out) and
the wing's front gable stands on the shared wall, built over the box's
roof wherever the wing's roof is higher, as the greymantle Nether portal
hall's bay rises out of its hall's roof. The box's back wall gets windows
only beside the wing, a block clear of its corner posts; no door, chimney
or tower goes where the wing is, a door can't go in the wing's front (it
is the box's back wall) and a cross wing has no lean-to so far.

`wing: back, 7 wide, 4 deep, 7 tall` gives the cross wing walls of their
own height, on a house of one storey. Taller than the box's, its walls on
the shared wall go on up through the box's roof, and its roof and front
gable stand above the box's back slope. Lower, the box's back eave runs on
over the wing's roof. A window must fit in the lower of the two.

The patio and stairs stay on the box. Windows go in the wing's outside
walls as in the box's (the wall the box and wing share gets none), and
`doors: front, wing front` puts a door in the wing's front wall too. A
chimney cannot go on the wing's side.

### How dormers are built

A dormer is 3 blocks wide: a cheek of the walls upstairs' block either
side and a window between them. Its face stands in the plane of the wall
below it, so the knee wall goes on up into it, and the window runs from
one block above the floor (like every window) to one row above the knee
wall: on a 2-tall knee wall, 2 tall. The main roof's eave is cut away in
front of it. Its roof is a little gable of the roof's block running back
from one block in front of the face: a stair on each cheek, a slab on
the ridge over the window, a gable block of the walls over the window.
It runs back until the main roof over its middle is as high as its
ridge, and the main roof is cleared under it as far as that.

The dormers on a slope are spread along its wall from corner to corner:
the wall is shared out equally, one share each, and a dormer goes in the
middle of each share; when it can't be centred, it moves to the nearer
end of the wall, so the dormers sit evenly about the middle (a single
one on an even wall goes left of the middle, as a door does). The
farmhouse cottage's 8-wide wall gets its two at x = 4 to 6 and 9 to 11,
the cheeks on the corner posts, as the Python cottage's. A wall needs a
block of roof between two dormers: an 8-wide wall has room for 2, an
11-wide one for 3; Mason says so when the line asks for more.

A wall with dormers gets no windows of its own upstairs. Dormers need a
half storey and a gable roof, on a slope that falls to their wall (not
a gable end); a chimney against that wall's middle is in their way.

### How a tower is built

A tower is a square of the box in one corner: its two outer walls are the
box's walls, so below the eaves it is part of the rooms and adds nothing
inside. At the eaves the box's roof is cleared over the tower and over
the overhang on its outer sides, and the tower's own storeys go up from
there, each built as a storey of the box is: a floor at the eaves, the
walls of the storeys above the ground one (with a beam under them when
they differ from the ground storey's), corner posts, and windows by the
`windows:` line's upstairs number and size. A tower wall gets a window
only where the box's roof is not right in front of it, so on the side
facing the roof only the ones above it show. On top is a hip roof of
the roof line's block (at pitch steep if the roof is), which on a square tower
is a small pyramid. With `spire` on the tower line it is a spire of the
roof line's block instead (see [How a spire is built](#how-a-spire-is-built)),
which needs a tower of odd width.

`tower: every corner, 3 wide, 3 storeys` builds one in each corner (or
in each corner named: `front left and back right`), each as above, all
the same width, storeys and roof. Two towers on one side leave at least
a block of the box between them, so the roof (or the deck and its
parapet) shows between; their eaves may touch on a narrow box.

A tower is at least 3 wide and leaves 2 blocks of the box beside it on
each side. Its walls must reach the box's ridge (a steep roof needs a
taller tower). It can't share a corner with a corner chimney, can't
stand where a wing's roof would run into it, and a jettied house can't
have one so far. There is no way up into it yet; it is a lookout seen
from outside.

### How a solid tower or roof is built

`solid` on the tower line fills each tower inside its walls, from its foot
(the ground for a tower standing out; over the box's top row for one in
the box's corner) to its top row, with the walls' block of the storey each
row is in: the floors and the house's ladder inside it too. Its storeys
get no windows, and its hip roof or spire is solid as well. On the roof
line, after a sloping roof or a spire is built, each column under it is
filled with the roof's full block (`deepslate tiles` under deepslate tile
stairs) from the row over the walls' top up to under the roof's top block
there; the eaves, which hang a row out, have nothing under them to fill.
On a spire on the deck, the fill starts over the drum. Only empty cells are
filled: a crow step or a chimney stays as it is.

### How a corbelled turret is built

`tower: front left, 3 wide, 6 tall, corbelled` hangs a turret off the
corner: a 3 x 3 square a block out of the front and the side wall, the
rest over the box's corner. Its walls, the top storey's block, run 6 rows
from 3 under the box's top row to 2 over it (the tower houses' `top - 3`),
standing on a ring of upside-down stairs of the walls'
block (or the corbels' block) under their lowest row, one under each of
its outer blocks, as the greymantle tower houses' turrets. On top is a
hip roof of the roof's block, or with `spire` a spire. Its two outer walls
get windows by the windows line's upstairs number and size, in the middle
of its height (a 1-tall window 2 rows over its lowest). The box's walls
and roof run on inside it; it has no floor or way in so far. Several corners hang one each, all alike.

### How a tower standing out is built

`tower: every corner, 3 wide, 4 storeys, standing out` stands a 3 x 3
tower at each corner a block out of the front (or back) and the side
wall, the box's corner post in its middle, as the greymantle small
bank's corner towers. It is built from the ground as a box of its own,
storey by storey (its floors as thick as the box's), on the plinth of a
raised box, its walls in place of the box's where they meet; the box's
windows keep out of it, and its own windows are on the storeys above the
box's, where its outer walls are clear. With `crenellated` its top is
flat, merlons on its rim (on a tower 3 wide, one at each corner), in
place of the hip roof; with `stone brick coping`, a slab on each merlon,
the gaps between left open, as the castle's `cap_merlons`. With
`crenellated on polished diorite corbels`, a course of those stairs runs a
block outside its top row, facing in, a parapet ring of its walls on them a
row up and the merlons on that ring by the parapet's rule; a coping goes
on the ring's every column. Turrets standing out from the eaves are
`corbelled`; these stand on the ground.

### How a tower outside is built

`tower: front left, 5 wide, 3 storeys, outside` stands a 5 x 5 tower
against the outside of the box's left wall, its front in line with the
box's front: `front left` names the corner it stands at, and its side
wall is the one it stands against. It is built from the ground as the
box is, storey by storey (on a raised box, on a plinth of its own), with
the box's walls, corners, floors and storey height, its storeys counted
from the ground, more than the box's. On each of the box's storeys a
doorway, a block wide and 2 high, goes through both walls in the middle
of the stretch they share (clear of the box's corner), and the box's
wall behind the tower gets no windows; the stairs keep clear of the
block inside the doorway. Its windows follow the windows line on every
storey, where nothing stands in front of them; on top is a hip roof or,
with `spire`, a spire of the roof line's block. Its walls must reach the
box's ridge, so the box's roof runs into its side and the tower's walls
close off the overhang.

A tower outside is 3 wide or more and no deeper than the box. It can't
stand on the wing's side, where a chimney stands, or in front of a door
in that side wall; with corners standing out, the pilaster at its corner
is left out (the tower stands there). A house with a tower outside is
centred on the site with the tower, as with a wing. There is no way up
it yet: like a tower in the corner, it is seen from outside.

### How a band is built

`walls: stone bricks, polished diorite band at the upper floor` puts one
row of polished diorite round the outside walls at the height of the
floor between the ground storey and the one above (round the jettied
storey's foot, where it sticks out). `band under the upper floor` puts it
in the row below, the ground storey's top row. The band takes the place
of the walls' blocks only (the walls, the foot and the walls upstairs):
a window, door, lintel or corner post of another block keeps its place,
so oak log corners run through it. A log band lies along each wall. With
walls upstairs of their own, the row at the upper floor is the beam under
them, so the band goes under it. A wing with an upper floor gets the band
too. On floors 2 thick, the band at the upper floor is 2 rows.

`walls: stone bricks, polished diorite band 2 high at the top` puts the
band in the walls' top rows instead, a crown (left out, `1 high`), round
the top storey and a wing, taking the place of the walls' blocks as the
band does; with a floor under the roof, those rows are round it, as the
tall tower house's crown is its garret floor. A corbelled turret takes
it too, in as many rows of its own top, as the tower houses' turret
heads. One row of logs is a timber house's wall plate:
`walls: birch, stripped spruce log plate` is `stripped spruce log band at
the top` (on an open wall, a plate is its beam). `on deepslate brick
corbels` sets a course of upside-down stairs of that block a block out
of the walls all round, in the row under the band, where nothing else
stands (`on corbels`: the walls' block), as the greymantle castle's
`parts.course`; a roof with eaves hides it, so the tower houses' roofs
are flush. A house may have one band at the upper floor and one at the
top.

### How posts are built

`walls: stone bricks, spruce upstairs, oak log posts every 3 upstairs`
stands an oak log in each outside wall every 3 blocks, counted from its
left corner (the front and back walls) or its front corner (the sides),
between the corners. Without `upstairs` they run the walls' full height
from the ground, standing on a foot; with it they start at the floor
above the ground storey. Like a band, posts take the place of the walls'
blocks only: a window, door or beam keeps its place, so a post that
falls on a window is left out there. A band runs over them. A wing gets
posts too.

### How a bridge is built

The deck's box is placed as a box is (`at:`), its bounds the deck. On
arches, the body under it is solid, the walls' block, from the ground to
the row under the deck; the openings stand in the middle of the bridge,
each `wide` blocks, a pier `thick` between two, the ends left over the
abutments (the left the shorter by one when odd). Column i of an opening
is open from the ground to row `ceil((c + 1) * sqrt(1 - (u / (w / 2))^2))
- 1`, `u` its distance from the opening's middle, `w` its width and `c`
the crown's open row, 3 under the walking level (a row of body over it,
then the deck), as the greymantle stone bridge's keystone sits under its
deck's face row. Where the next column toward the middle is open higher,
the block over this one is an upside-down stair of the walls, its low
part to the outside, as the Python arch's stairs face. A ring block
replaces the body's blocks round each column's top on both faces. On
piers, the deck's length less the piers splits into equal bays and two
ends as long as a pier is thick, or `apart` gives the bays and the ends
take what is left; each pier and end is solid from the ground to the
row under the deck. The foot is the bottom row of whatever stands on
the outside faces; then the deck row of the floor's block and the walk
on both edges. A building `on the bridge` is built as a house is, its
floor at the walking level, in the middle of the deck: a covered
bridge's sides are `walls: open` on posts and its roof the roof line's.

Over a river (`ground: river 27 wide, 3 deep, banks 3 high`) y = 0 is
the water's surface, so `high` is the walking level over the water. The
river must lie between the bridge's ends. The body, the ends and the
piers start on the riverbed, the row over the bed's (y -3 for water 3
deep), through the water and through the banks' earth, so each end stands
in its bank; an opening is open from the riverbed, the water in it. A
foot is every block under the water's surface as well as the bottom row
above it on the outside faces, and weathering reaches the riverbed.

Smooth arches (`smooth` on the arches line) are built in half blocks.
Each column's top has an underside in each half: from the crown, whose
underside is 2.5 under the walking level (a top slab under the row under
the deck), outward in runs of two columns (the middle column in both
halves when the width is odd), each run half a block lower than the one
before, so slab, block, slab; a run is laid while the half ellipse
through the crown, at the run's outer column, is no more than half a
block under it. The columns left are a stair each, the first one's inner
half level with the last run, each a block lower, and the last column is
a stair on the springing line. A column whose halves are level is a
whole block (open under) or a top slab; one whose halves differ is an
upside-down stair, its low half outward. The pieces are the ring's slabs
and stairs on the two faces and the walls' between; the ring is the
first solid block over each column on both faces, down each step to the
next column's and up each side from the springing line to the jamb's.
For an opening 17 wide under a deck walking 8 up this is the Python stone
bridge's arch (the chosen runs) cell for cell.

### How a wall run is built

`wall run: 24 long, 4 thick, 6 tall` fills every column of the wall with
the walls' block from y 0 to its top row, y 5, with the foot (the walls
line's `at the foot`) along the field face's bottom row only, the way a
curtain's field face stands on its course. Round a square, the columns are
the ring `thick` blocks in from the outside.

`walk:` builds on the top row: the parapet one row high on the field face
(round a square, all round the outside), merlons on it a row higher by the
parapet's rule (each corner, then every other block from the nearer end),
and the rail one row high on the inner face. `corbelled 1 out` puts the
parapet a block outside the field face, an upside-down stair facing the
wall under each of its blocks in the top row's level. `parapet 2 tall`
gives it 2 rows, the merlons or rail on the top one; a coping puts a slab
on each column of the parapet, on a merlon or between, except inside a
tower.

Each tower is a box of storeys as tall as the wall: its room the wall's
height less the floor (`floor: 2 thick` on a 6-tall wall: 4 clear and 2 of
floor), a floor at the top of each storey, so its second storey's floor is
level with the walk. The wall inside it is cleared first, then its hollow
walls and floors are built and its top crenellated (or left flat, or a
spire of the theme's roof block); wherever the walk's columns meet its
walls, a doorway 3 high is cut through them. Weathering mixes cracked and
mossy blocks into every block of the walls' block, the parapet and towers
too.

### How a gate passage is built

`passage: 4 wide, 4 tall` takes the columns in the middle of the front
(moved as `2 left of the middle` says): through a wall run, every block
from the ground up its height, from the field face (or the front of a
tower standing over it) to the inner face, so the wall above and its walk
stay; through a box, only the front and back walls, the ground storey's
room left as the gate hall under the floor above. `arched` puts an
upside-down stair of the walls' block in each end of the top row on both
faces, facing in, as the greymantle gatehouse's springers; `portcullis`
fills the top row a block behind the front with iron bars, between the
arch's corners. On a box, windows the ground storey would have had in or
beside the opening are wall instead.

### How a frontispiece is built

`frontispiece: 12 wide, 14 tall, 1 out` takes the columns in the middle
of the front (moved as `2 left of the middle` says) and builds a solid
block of the ground storey's walls there from the floor up, `1 out` of
the face back to it; `flush` builds it in the face's own row instead,
and with panels recessed between pilasters fills the recess behind it,
so it stands flush with the pilasters, as the greymantle ward keep's
gatehouse. Its rows in the foot's rows are the foot's block; a band is
its top row. Towers are its end columns carried up to their own row,
the band of the towers in their top row. A parapet is a row on its rim
over its top (between the towers, when it has them); merlons stand on
that rim, every other block counted from each corner, on the towers'
rims too; a coping is a slab on each merlon and on the top of each gap,
the parapet's or the towers' top row.

A slit is cut up the middle column of each tower, from the frontispiece's
front back through the walls' thickness, its rows counted from the
floor. A passage is cleared in its middle columns from its front back
through the front wall, or to the row of doors when they stand further
in, from the floor up its height; the springers go in its top row's end
columns on the front face, facing out of the opening; a ring's jambs
stand a column out each side from its second row to the head row over
it, the tip on the head's middle one or two columns; the teeth fill the
top row between the springers. A raised portcullis is the top row a
block in, between the springers; a lowered one every row, the whole
width. The doors are a row across the passage, hinged in pairs, facing
out.

It is built last in the walls, after the panels and the bands at every
set-back, before the quoins and the weathering, which weathers it with
the walls. A window of the front wall behind it, its lowest row under
the frontispiece's top there, is walled up through the wall's thickness.

### How buttresses are built

`buttresses every 8` counts from the wall's left (or front) corner: a
buttress at 8, 16, ... short of the far corner. Each is a block wide, its
upper step a block out of the wall from the ground to the row under the
top, capped with a stair of the walls' block facing the wall, its lower
step 2 out for a third of that (2 rows at least), capped the same, both
standing on the foot's block, as the greymantle curtain's
`buttresses` feature (heights 5 and 2 on its 6-row wall). On a box the top
is the row under the eaves and a column with a door or window in it, or
anything already outside it, is skipped; on a wall run they stand on the
field face (all round on a ring), towers clear any in their footprints,
and a passage clears the two columns in front of it.

### How a batter is built

A batter is laid after everything else that stands at the walls' foot,
so it fits round it: for each cell a block out of the wall (a box's ring
runs its front and back rows to the corners), from the ground row y 0,
`rows - 1` full blocks of the foot's block and then that block's stair,
right way up, its tall back to the wall (a block with no stairs is laid
whole). A cell that already holds a block at y 0 (a step, a deck, a
buttress's foot, a tower, a chimney) is left as it is, and so is a cell
in front of a doorway on the ground storey or a passage's column. On a
wall run the cells are the field face's, grown a block (all round on a
ring, less its four corners), less those within a block of a tower, as
the greymantle curtain's plinth stops a block short of each tower
(`end_gap` 1). A tower line's batter rings each of its towers the same
way, after the wall, so its cells against the wall are already taken.

### How a chimney is built

`left` means against the outside of the left wall, in its middle (the
same block a side door would take; left of the middle when the wall's
length is even). `back right` means outside the right wall, at its back
end: the column touches the corner post from the side. It stands on the grass (beside a
raised box's plinth, not on it) and rises to 2 blocks above the ridge, or
2 above the walls when there is no roof, replacing the roof's overhang
where it passes through.

### How an inside chimney is built

`chimney: inside, back right` stands a one-block stack in the room, a
block in from the back wall and a block in from the right wall (so the
corner itself stays free for the cellar's ladder or the stairs, and the
walls keep their windows). It rises from the floor through every floor
between storeys and through the roof, to 2 blocks above the ridge, the
roof's block taken out only where it passes. `with a hearth` puts a
campfire in its lowest block, open above it (the fireplace's mouth),
the stack going on from the block above that. Stairs keep off the stack
and, with a hearth, every block beside it. An inside chimney at a corner
needs a box at least 5 wide and 5 deep, can't come up
through a dormer, and can't share a corner with a tower.

### How a chimney cap is built

`capped` puts one slab on top of each column of the stack, a row over
its top, of the chimney's own block (`capped with deepslate bricks`: of
that block, which must come as a slab). A breast's cap covers the wall
carried up behind it too. The stack is as tall as without a cap, so the
cap is the row above it: a chimney 2 above the ridge (the rule) has its
cap 3 above. `1 above the ridge` (any number from 1) sets how far the
stack's top stands over the roof's top, or over the walls with no roof;
with a cap, the cap is one row higher.

### How a hearth is built

`with a hearth` takes out the wall block at floor level in front of the
chimney and puts a campfire there: a fire in the wall, the chimney right
behind it, the wall going on above it. The windows in that wall keep
clear of the hearth and the block either side, as they do of a door, on
every storey; on a 5-deep box that leaves the ground storey's side wall
blank. Stairs never cover the block in front of the fire; if they have
nowhere else to go, Mason says so. A door and a chimney can't share a
wall's middle, and a hearth needs a chimney in the middle of a wall.

### How a wide chimney is built

`chimney: left, 3 wide` stands three columns side by side against the
outside of the left wall, each from the ground to 2 blocks above the
ridge, centred on the wall's middle as a pair of doors is (where it
can't be centred exactly, a half block nearer the left, or the front).
Its middle block (of an even width, the left, or front, one of the two) is where
a one-block chimney would stand, and `with a hearth` puts the fire in
the wall in front of it. No window opens onto the stack, on any storey;
the windows round it keep a block clear of the hearth as before. A wide
chimney stands in the middle of a wall so far (not at a corner or
inside), and fits between the wall's corners.

### How a chimney breast is built

`chimney: inside, right` stands the stack in the room, against the
inside of the right wall's middle, from the floor up through every floor
between storeys and through the roof, to 2 blocks above the ridge. It
may be wide and moved along the wall as a chimney outside is (`chimney:
inside, right, 2 wide, 1 front of the middle`). Above the walls the
wall behind it rises with it, so the stack that shows over the roof is
two blocks deep, its back in line with the wall: a gable chimney.
`down through the foot` makes the wall behind it of its block in the
walls' foot's rows too (YAML `through the foot: yes`). `with
a hearth` puts a campfire in the foot of its middle block, open above.
No window opens onto it; stairs keep off it and the block in front of
the fire. It can't stand where a tower in the box's corner rises (nor a
block beside it), or against a wall with dormers over it. Unlike a corner chimney, it stands against its wall, not a
block in: a breast is part of its wall.

### How plots, pens and paths are built

They are laid after the yard's ground, lane and fence and after every
building, in the order paths, plots, pens: a path's blocks in the
ground's layer, its edge rows (outside a crossing) of their block and
its posts on them; then the plots left to right, each pair a plot, its
water channel and a plot, a path column before the next pair when
`a path every N plots` says, each plot's cells its crop's ground in the
ground's layer and the crop over it; then the pens front to back, each
a fence ring sharing its front row with the pen before, the gate in it.
A plot or a pen may not stand on a building or the yard's fence (a pen's
fence may be the yard's fence), nor run off the site. With no `box:`,
`wall run:` or `bridge:` line the site is a yard on its own: its box is
the yard's inside, its fence runs round the yard (or along the sides
named) from the gate, which stands in the middle of the front unless the
line places it, and the yard can't have a path to a door.

A path laid leg by leg (`starting at 22 from left and 44 from front,
then 20 to the front, then 6 to the front right, then 24 to the right`)
follows the greymantle path kit's rules. Its middle runs from the start
one block at a time, each leg to its end, a 45 degree leg a staircase of
blocks, x then z in turn; each middle block is laid across the way it
came, half the width either side, and a square that wide round each
corner, so a bend has no notch; where two paths overlap, the walk wins
over the edge. `rising 3` spreads the climb over the leg's blocks as
evenly as it can, its last block at the top; `falling 3` is the same
climb walked the other way, so a leg up and a leg down make a mound alike
on both sides (`then 6 to the right, rising 3`: 1, 1, 2, 2, 3, 3; `then 6
to the right, falling 3`: 3, 3, 2, 2, 1, 1, then the ground). Each block
is at its walking level, earth under it down to the ground; a block whose
neighbour along the path is a block higher has a slab of its block on it,
the half step. A leg that climbs a block for every block is a flight: its
blocks' top rows are stairs of the walk and the edge, facing up the
flight. The lantern posts stand on the edge rows at each crossing's inner
corners, either side of a tee's branch and across from it, then in pairs
where a path's middle crosses a line ending in 0 (x for a leg mostly
across, z for one mostly back), none within 4 of where paths meet, none
within 2 of another, none on stairs.

### How a fountain, stores and lantern posts are built

They are laid after the paths, each on ground nothing else stands on: a
path, a building, the yard's fence, plots or pens, or another of them,
in the order the lines come. A fountain's rim is a ring a block high
with its coping of slabs on top, the water inside level with the ground
on a floor of the rim's block, so the water's surface is a block under
the coping. Stores go in turn along each row from its left, the next row
starting one further on, so a patch of two kinds is a chequerboard.
Lantern posts stand at every pair of the places said: two places from
the left and two from the front are four posts, a block of fence each
row and a lantern on top; `1 high` makes each post that tall (a fence's
corner post with its lantern).

### How trees are built

```yaml
trees:
  - {kind: oak, left: 6, front: 17, seed: 3}
  - {kind: oak, left: 10, front: 9, seed: 5}
```

(the lines `trees: oak, 6 from left, 17 from front, seed 3` and `trees:
oak, 10 from left, 9 from front, seed 5`) stand two oaks in the yard, the
greymantle stable's shade oaks. Each is laid after the paths, as a
fountain or stores are: its trunk from the ground up, `4 + (seed x
2654435761 >> 7) mod 3` rows (4, 4, 5, 5, 5, 6 for seeds 1 to 6), then
four rows of leaves from three under the trunk's top to one over it,
each a square round the trunk, 5 x 5 for the lower two and 3 x 3 for the
top two. A 3 x 3's corners are left out; a 5 x 5's corner is kept when
`x x 7 + z x 13 + its row + seed` is a multiple of 3 (its row counted
from the ground), so the leaves are ragged the same way every time. A
leaf goes only where nothing stands yet: a tree beside a wall wraps its
leaves round it.

### How a yard is built

The yard is the site's ground layer (y = -1, where the grass was), so
nothing of the house moves. With a lane, the outer ring of the site that
many blocks wide is the lane's block and everything inside it the
yard's ground; with none, the whole site is the yard. `2 in from the
edge` lays the yard's edge (its fence, its path's start) where a lane 2
wide would put it, the ground all the way out, and a house must keep
inside that edge as it keeps out of a lane. The path runs
from the yard's front edge (the lane's inner edge, or the site's front
edge) straight back to the block in front of the lowest front step
(the patio's steps with a patio; with no steps, to the wall or the
deck), centred on the steps (a 3-wide path for a door at x 7 is x 6 to
8; when it can't be centred, the extra block goes on the left, as the
cottage's 2-wide path at x 7..8 for its door at x 8), in the ground's
layer. The fence stands on the yard's edge, one
block tall all round, and leaves open the blocks where the path comes
in (where it would, with no path): in line with the front door, as wide
as the path. `gate` puts a fence gate there, closed, along the fence.
A gate with a width or a place makes the opening its own: `gate 2 wide`
is two gates side by side, and `9 from left` stands its left block at
x 9 (counted from the site's edge, as `at:` is), between the yard's
front corners. The path then runs straight back from the gate, as wide
as the path says or as the front door, in the gate's middle (the
extra block on the left), so a gate off the door's line has its path
off it too.
A wall (`walled`) stands where a fence would, as many rows as it is
tall, open from the ground up where the path comes in; a gate in it is
of the patio's wood (plain oak, greymantle spruce). Left without a
block, it is the house's walls on the house's foot, so a greymantle
yard wall is weathered stone bricks on a cobblestone row, weathered
with the house, as the watch tower's and the butcher's yard walls are.

The house must keep out of the lane: nothing of it may stand in the
lane's lowest three rows (its eaves may overhang the lane higher up), so
a house too near the edge gets "the house stands in the lane: move it
with at:, or make the lane narrower". The fence (or wall) runs from the
opening both ways all round the yard's edge; each run ends where it
meets a building (the house, a wing, a tower outside or a second
building), the rest of that run not built (with no building on the edge
the two runs are the same ring),
so a fence meets a house's wall and stops there rather than going round
it. `along the front and left` builds only the runs' blocks on those
sides. With `to the lean-to`, the yard's back edge is that building's
front row (the lean-to's z0), so the runs along the sides meet its
front corners and the back run its side wall. The fence must not run into anything else of the house (a step,
a patio, a chimney), and the path needs room between the yard's edge
and the steps.

### How open walls are built

`walls: open` leaves the walls out between the corners: the corner
posts (the corners line's block, the theme's dark oak logs in
greymantle, or the walls' block with none) stand the storey's full
height, and the top row of each open side is a beam of the same block
lying along it, the plate the roof stands on. A post on a pier
(`corners: spruce logs on stone bricks`) has the pier's block in its
lowest row, at the ground (or the floor), the post above it. A beam
of its own block (`walls: open, dark oak log beam`) is that block along
every open side and over the corner posts at its ends, the posts
stopping under it, a ring on an open building (a post carried up to a
roof above it goes on over the beam). A post along the walls
(`oak log posts every 3`) still stands in an open side, under the beam,
and then the beam is of the posts' block, the timber they carry (`oak
log posts every 3 in the open front` stands them there only, none in
the closed walls). On a building of more storeys, each storey's open
side is open from its own floor, a beam in its top row; the floor's edge
between them stays. A post in an open side stands from the floor (the
foot's row too) to the top beam, through the floors' edges, under each
storey's beam. `boarded above with spruce planks` boards each upper
storey's open side, from the row over the beam below to its top, with
that block between the posts (`yes`: the posts' wood as planks), a
loft's front over an open stable.
Above an open side nothing fills in under the roof: a gable end or a
shed's high side is open, and the corner posts at its ends are carried
up to meet the roof. Along a shed's high side, open, the beam goes up
under the roof's edge (a post there carried up to it), the plate the
roof's high edge stands on. Open all round, the building has no floor or foot
of its own (it stands on the site's ground or yard) unless the file
says one (`floor: spruce`). `open at the front` (or any walls) leaves
those out only; the rest are walls as before, with their floor and
foot, and windows go in the walls that are there.

An open wall has no door (`the front wall is open: it needs no door`).
An open building has no wing, jetty, balcony, tower, chimney, cellar,
dormers, trim, band, walls upstairs or corners standing out so far. A
theme gives blocks, so `open` goes in the house's own line.

### How a second building is built

Every entry in `buildings:` with a `name:` other than `house` is a
building of that name:

```yaml
buildings:
  - name: house
    box: {wide: 7, deep: 5, tall: 4}

  - name: shed
    box: {wide: 3, deep: 2, tall: 3}
    at: {left: 3, front: 3}
    walls: spruce
    door: {wall: front, block: spruce}
    roof: {style: shed, block: spruce}
```

In Mason lines, every line whose word has a name in front is a building
of that name:

```
shed box: 3 wide, 2 deep, 3 tall
shed at: 3 from left, 3 from front
shed walls: spruce
shed door: front, spruce
shed roof: shed, spruce
```

A building is built exactly as a house is, from its own lines (any word
but `site`, `theme` and `yard`), in the file's theme, so `shed walls:`
left out is the theme's walls. It needs a box and an `at:`: where its
front-left corner stands (a second building in the middle of the site
would stand in the house), a corner or an edge of the plot (`at: back
left` in the shed's entry, as for the house), or against another
building:

```yaml
  - name: room
    box: {wide: 4, deep: 3, tall: 3}
    at: {against: house, wall: back right}

  - name: log store
    against: shed, right
```

(in Mason lines `room box: 4 wide, 3 deep, 3 tall`, `room at: against the
house, back right`, `log store against: shed, right`).

`against the house, back right` stands its box against the house's back
wall, sharing it (their boxes overlap by the wall's one block), at the
wall's right end: its right side in line with the house's. The wall
comes first, then the end: a front or back wall's ends are its left and
right, a side wall's its front and back (`right back` is the right
wall, at its back end). The wall alone stands it in the wall's middle
(`against the house, back`; an odd block left over goes on the left or
the front). The wall is the box's ground storey; a building may be named
in place of the house (`against the shed, right`), and is then built
first, whatever order the lines come in. `against: shed, right` is the
same as `at: against the shed, right`. `right of the house` (`left of the
house`, `behind the house`; `against the house's right wall` is the
same) says it as before: against that wall, its front (or behind, its
left side) in line with the house's, so `behind the house` is `against
the house, back left`.

A corner of the plot (`at: back right`) stands the building in that
corner of the yard: inside the lane (or a yard set in from the edge),
or with neither on the site's edge, with room on the plot for what
stands out of its box: its eaves (a block, none on a flush side), a
front patio and the steps off it, a step at a side or back door, a
chimney outside, corners or towers standing out. A side alone (`at:
back`) is the middle of that edge, the same room kept from it. The
house may say it too (`at: back right`); a wing or a tower outside
counts with its box. The name is any word or words that are not
a Mason word (`shed`, `smokehouse`, `cold store`), and may start with
`the`; `the shed roof:` is `shed roof:`.

The site's ground and the yard are laid once: a building's floor takes
the place of the ground under it, and the yard's fence (or wall) and
lane must keep clear of every building, as of the house. Two buildings
may share a wall (their boxes overlap by one block, along a wall): the
wall is the house's (or the one built first's), with a door either of
them puts in it, and no window of it opens onto the other building (its
windows there are wall). The house's (or that building's) eaves and
verges stop at the other building's walls, up to their top; above them
its blocks stay. A building may not run further
into another ("the shed runs into the house: two buildings may share a
wall, no more"). It can't be sunk or have a cellar so far (the earth a
cellar needs is laid under the whole site, with the house's).

`lookout at: on the roof` (`on the deck`, `on the house's roof`, `on
top of the house`) stands a building on the house's flat roof instead:
in the middle of the top storey's deck (the house's front-left corner
when as big), its floor level the deck's walking level, one above the
roof's slabs. Its blocks win over the house's where they meet, so the
posts of a lookout open on posts (`lookout walls: open`) take the place
of the corner merlons of a crenellated parapet. The house needs a flat
roof with nothing else on its deck (no spire), and the building may be
no bigger than the deck.

### How a building opens into another

```yaml
  - name: room
    box: {wide: 5, deep: 3, tall: 3}
    at: {against: house, wall: back right}
    open to: house
```

(in Mason lines `room box: 5 wide, 3 deep, 3 tall`, `room at: against the
house, back right`, `room open to: house`).

Two buildings that share a wall (one stood against the other, or `right
of the house`) are two closed boxes; `open to:` takes out the wall
between them. The wall is the strip their ground storeys' boxes share,
less every corner of either box: the corner post they share and the
other building's corner, standing in the house's wall, stay, so the
opening runs between them (a room 5 wide against the house's back wall
opens 3 wide). On each storey the two have at one level (the same floor
height), its rows from the floor up are taken out but the storey's top
row, left as the lintel over the opening, as wide as it; a storey of one
the other has at another level keeps its wall. The floor under the
wall, a floor between storeys, the roofs and the eaves stay as they
were. A post along the wall (`posts every 3`) stays, and so does a block
a ladder hangs on. A door or window in that wall goes with it.

The two floors must be level ("the room's floor (y = 1) and the house's
(y = 0) must be level to open into each other: raise one with
'foundation: {type: raised, height: 1}'"), the two must share a wall ("share no wall to open: stand the
room against it"), and a chimney in the wall stops it ("the house's
chimney stands in the wall between the room and the house"). Either
building may say it, of the house or of any other building; said by
both, it is one opening.

### How a storey over part of the plan is built

```yaml
  - name: room
    box: {wide: 5, deep: 4, tall: 4}
    at: {against: house, wall: back right}
    open to: house

  - name: upper
    box: {wide: 5, deep: 8, tall: 4}
    at: {over: house, wall: back right}
    walls: spruce
    windows: 1 per wall
    roof: {style: gable, block: spruce, ridge: front to back}
```

(in Mason lines each of these starts with the building's name: `upper
box: 5 wide, 8 deep, 4 tall`, `upper at: over the house, back right`, ...).

`at: over the house, back right` stands a second building over others,
as a storey (or more) on them, not on the ground. It stands over the plan
of the building it names and every building that opens into it or that
it opens into (`open to:`), and theirs in turn: here the house and its
back room, one plan. Its box is a rectangle of that plan: `back right`
puts its back right corner on the plan's back right corner (the plan's
outline from above, the house and the room together), an edge alone
(`over the house, back`) in that edge's middle, and nothing more in the
middle of the plan. Every block of it must stand over the plan ("it would
stand over nothing at x = 6, z = 9"), no bigger than the plan, and every
building under it must be as tall, so it stands level ("the buildings
under it must be as tall").

Its floor is where the next storey's floor would be on the buildings under
it, its walls from there up are built as any building's, from its own
lines: walls, corners, windows, storeys, roof. Where its edge is on the
plan's edge its walls stand over the walls below, the floor's row in them
that wall's block (a corner post below carried up as a post); elsewhere
they stand on the floor. The roofs below stop round it: every block over
it above the walls below is taken out, and a block further out where its
edge is on the plan's edge, so the eaves go too; what is left of a roof
runs into its wall. A building wholly under it loses its roof, so it may
leave its roof line out. A window that would open onto a roof below is
wall. A ladder climbs to it from the floor below, against a wall of the
plan's edge it shares (its back first, then its left, right and front),
in a room below, clear of windows and doors, through a hole in its floor;
with more than one storey, its own ladder goes on up in the same column.

So far it stands over square boxes with no wing, tower, chimney in its
way or flat roof (a flat roof's deck takes `on the roof`), and has no
door, plinth, cellar, wing, patio, balcony, jetty, tower, chimney or
`open to:` of its own; no building stands against it. In the YAML form,
`at: {over: house, wall: back right}`.

### How shops, taverns and kilns are said

Words for the rooms and fronts of the greymantle shops (the tavern, the
butcher, the apothecary), each said on the line it belongs to:

- **Cellar**: `stone brick stairs down, climbing to the left` turns the
  flight to climb leftward; `along the left wall` runs it front to back
  beside the left wall instead, its top tread in the floor row by the front
  wall, descending toward the back. `railed with spruce fence` rails the
  opening on the room's side; `closed with cobblestone` fills under the
  flight. `smooth stone floor` is the cellar's own floor, `cobblestone at
  the foot and top` a course at both ends of its walls, and `dark oak beams
  at 2 and 5 from left` beams under the floor above, front to back. `first
  step under the floor` starts the flight a row lower, its top tread under
  the floor row, so the flight is one tread shorter (the floor is opened
  only over treads with fewer than 4 rows clear).
- **Stairs**: `climbing to the left` turns the flight; `over the stairs
  down` stands it in the strip over the cellar flight, a scissor stair in
  one strip along the back wall. `top step in the floor` adds one tread,
  the top one in the floor's own row (the floor above is opened only where
  a tread has fewer than 4 rows clear); `on stringers of spruce planks`
  fills under each tread of the ground storey's flight with that block,
  down to a solid floor. `curved` (`curving`) runs one flight a storey
  round the inside of the wall from the block beside the front door, a
  stair on every cell, each facing the next and one row up, no landings; a
  round plan's stairs may be curved (or winding). `with barrels under it,
  2 high` fills under each tread with that block, at most that many rows
  (`2 high` left out: up to the tread); `railed with spruce fence` sets a
  fence on each block of the floor above beside the opening over the
  flight, but not where the top tread steps off.
- **Partition**: `spruce doors at 1, 4 and 6 from left` puts a door at each
  place; `posts at its ends` stands a post of the walls' post block where
  the partition meets the outer wall.
- **Floor**: `ceiling at the plate` closes the top storey at the wall
  plate; `ceiling over the walls` fills a row over the walls' top where the
  roof leaves it open; `slatted` lays the upper floor in alternate rows of
  trapdoors and slabs (a drying floor); `cobblestone under the walls` sets a
  footing of that block under the walls' rim.
- **Walls**: `mixed with stone, andesite, mossy stone bricks and stone
  bricks` swaps the walls' blocks round the house for those, each as often
  (a block said twice comes twice as often), the same pattern every build;
  never in the foot's rows. `pattern 93` picks another of those patterns
  (any whole number; a building whose block-by-block mix should match
  another file's says the same number). A band `over the corners` (`deepslate
  bricks band 1 high at the top, band over the corners`) runs the band over
  the corner blocks too. `the shared wall its own` lets a second building's
  walls win the strip it shares with the first, above the ground.
- **Corners**: `none at the back right` (any corner) leaves that corner's
  quoins out; `above the foot` starts them over the foot's rows.
- **Jetty**: `on dark oak corbels` sets upside-down stairs under the jetty
  at every post.
- **Windows**: `0 up upstairs` puts the upper windows on the upper floor's
  first row; `lintel of dark oak log across the front` is one beam over all
  the ground storey's front openings; `pentice of deepslate tiles at the
  front on stone brick brackets` is a row of slabs one block out along the
  front wall over them, on upside-down stair brackets (`over the door`: the
  door's width and one more each side, a door hood).
- **Trim**: `polished andesite round the windows` frames every window with
  jambs, a head and corners of that block.
- **Door**: `left 1 back` moves the door in that wall on its own; `left
  open` leaves that door out, a doorway; `dark oak log head` lays a log head
  along the wall, carried through a shared wall. `back polished andesite
  head` gives that door alone its own head; `front polished andesite stairs
  beside the head` (or without the place, every ground-storey door) sets an
  upside-down stair either side of the head, facing in toward it.
- **Roof**: `gable posts: dark oak log` stands a post up each gable's
  middle; `gable windows: right` sets a small window in that gable. `pitch
  low` rises half a block a ring (slabs on the level rings, full blocks
  where the next ring climbs), on a hip or gable; `calcite cowl with a vane`
  tops a spire with a cowl of that block and a fence vane. A spire in
  stages under a cowl is a shell, an oast's cone: each row its stage's ring,
  full blocks where the row above stands on it and stairs facing in where
  it steps in, the last row a ring of full blocks under the cowl. `valley
  closed` (YAML `valley closed: yes`) on a second building's roof fills the
  gap where its roof meets the first's, a block in from the shared wall.
- **Chimney**: `hearth of deepslate bricks` lines the fire's jambs, lintel
  and hearthstone; `mantel` (`hood`) sets upside-down stairs over the fire;
  `foot: cobblestone` is the stack's bottom row; `campfire between the
  slabs` lights the cap; `3 deep above the roof` widens the stack inward
  over the walls, the flue open in the wall over the fire; `deepslate brick
  band at the top` bands its top row; `fire on hay` sets the campfire on a
  hay bale (a signal fire's smoke). A stack `3 deep above the roof` steps
  in over the roof where the roof is higher than the wall line, and lays a
  row of the stack's block over the mantel either side, the breast.
- **Furniture and things**: `dark oak table, 2 deep, benches` is a table of
  the wood's slabs with a bench of its stairs along each long side; `barrel
  rack, 4 long` barrels 2 high under a shelf of spruce slabs; `in the
  cellar` places a thing on the cellar's floor; `hanging on a chain` hangs it
  on a chain up to whatever is over it; `over blue ice` sets that block in
  the floor under it; `in the floor` sets the thing in place of the floor
  block (a sunk campfire), and `on deepslate bricks` with it sets that block
  under it, in the row below; `holding raw meat` gives an item frame its item or
  a flower pot its plant, and `holding arrow then food then paper` gives a
  row's (a patch's) frames their things in turn, along the row, the front row
  first, one for each; `ends in the walls` carries a row's ends into the
  walls (a beam across a room); `upside down` sets a stair or a slab in its
  top half (a corbel, an arch's springer). In the yard, `in the ground`
  sets a thing in place of the ground block (a path, a trough's base).
- **Sign**: `2 out` hangs a hanging sign's board two blocks out on a longer
  bracket. A hanging sign under a pentice hangs from it with no bracket.
- **Yard**: `walled with cobblestone along the back and sides, from 10 from
  front` runs the wall from that row back (a wall that leaves out `front`
  starts behind the buildings); it stops at anything standing on the ground
  and at a side not said. `spruce gate 2 wide at the back, 6 from left` sets
  the gate in the back wall.
- **Garden**: `in a checkerboard` sets the crops in turn along each row as
  well as across (`red mushroom, brown mushroom, in a checkerboard`); `on
  grass block` lays that block under the crops in place of each crop's own
  ground.
- **Sidecar**: `iso = "front-right"` (or `"front-left"`) picks the corner
  the iso view looks from; `[placement] earth = false` leaves the site's
  earth (the dirt under the ground) out of the 3D files, so they hold the
  building, its yard and the lane; `[placement] folder = "windmill"` writes
  them in `out/windmill/` in place of `out/<name>_3d/`.

### How a workshop hall is built

`workshop hall:` (blockrender/mason/workshop_hall.py) builds the
Palespire workshops' family of halls in the hall's own frame, its
front-left corner at x 0, z 0 and its floor course at y 0 (the walking
surface inside y 1, the site's grass y -1), then stands it on the site
at its `at:` corner; every place on its lines is counted from that corner,
negative x and z outside it to the left and in front. In order:

1. the hall: the foot's course and the walls round the rim (leaving out
   the columns inside a `round tower:`'s circle), the floor and the
   ceiling inside, the pilasters, the corbels;
2. each `hall opening:` line in turn: its frame, its cells cut or glazed,
   the stairs either side of a pointed head, its door and step;
3. the gable roof (`45-degree`: a stair a row with a full block ridge;
   `half-pitch`: a stair lip then slabs rising half a block a block, a full
   block under a top slab at the gables), the gable walls filled up to it;
4. the `quatrefoil:`, the finials, the `wall kilns:`, the `round tower:` (its
   column cleared, its walls, floors, opening, slits, corbel ring, top
   row, spire and flue);
5. the `hall blocks:` lines, then the low weathering (`weathered to row 1
   seed 11`: the Palespire castle's shares of mossy stone bricks in the
   stone and of mossy and cracked stone bricks in the stone bricks, in the
   rows up to that one only, the same seed giving the same blocks);
6. the `stone yard:` and the `gantry crane:`, clean of the weathering;
   the file's `blocks:` lines come last, as in any file.

The blocks are the theme's: walls and foot, the trim for the frames and
the flue, its stairs for the corbels and steps, the walls' stairs for the
pointed heads, the roof's block, stairs, slab and wall, the floor (also
the ceiling) and the door; a kiln's block is its line's (stone bricks),
its mouth a blast furnace, the fires campfires, a finial's top a chain.
A campfire carries the picture's smoke (`smoke 4 puffs`), which the 3D
files leave out.

### How a Norse site is built

`norse hall:`, `palisade:`, `plank jetty:` and `longship:`
(blockrender/mason/norse.py, the builders in norse_kit.py) build the Frosthaven
style's buildings in the words' own frame, its corner (`at:`) at x 0, z 0
and the yard at y 0 below the footing course, then stand it on the site
one row down, so the footing course is the site's y 0 and the grass y -1;
every place on their lines is counted from that corner. In order: the
halls, the long fires, the palisade (its gap for the gate), the gate on
the palisade's front row, the watchtower, the open water (the grass over
it taken away), the jetties, the longship, then the woodpiles, lantern
poles, drying racks and trees; the file's `blocks:` lines come last, as in
any file. A Norse site is the file's one building, with no other main
word. The roles come from the theme (`roles_from`): its walls and foot,
the corners (the frame and props), the trim (sill beam and posts), the
floor, the roof (shingles, the palisade's logs), the stairs (verges and
bands) and the door; the daub, accents, banners and lights are the
builders' own.

## Themes

A theme says, once, what each part of a house is made of, so a house file
can say only what the house is:

```yaml
theme: greymantle
buildings:
  - box: {wide: 7, deep: 5, tall: 4}
    roof: gable
```

builds weathered stone brick walls on a cobblestone foot, dark oak log
corners and a steep (`pitch steep`) deepslate tile gable roof. The theme is a plain-text
file of Mason lines, one part per line, each saying blocks (and, on the
walls and roof lines, how they look):

```
# scenes/greymantle/greymantle.theme
stairs: spruce
foundation: cobblestone
walls: stone bricks, cobblestone at the foot, weathered
corners: dark oak logs
floor: smooth stone, spruce upstairs
door: dark oak
patio: spruce
balcony: spruce
windows: glass panes
trim: polished diorite
roof: deepslate tiles, pitch steep
chimney: deepslate bricks
```

- **A block in the house's file wins, part by part.** `roof: hip` is a
  hip roof of the theme's deepslate tiles; `roof: hip, oak` is oak. The
  walls line goes part by part too: `walls: andesite` keeps the theme's
  cobblestone foot (write `andesite at the foot` to change it, or `no
  foot` for none).
- **A theme gives blocks, never parts.** Its `roof:` line says what a
  roof is made of; the house gets a roof only from a `roof:` line of its
  own. The walls, corners and floor are always there, so the theme's
  apply to every house. The floor goes part by part as the walls do:
  `floor: oak` keeps the theme's floors upstairs.
- **`yes` says a part is there, made of the theme's block:** `trim: yes`,
  `stairs: yes`. It works on any line a theme can set, and means every
  part of the line left out (`door: yes` is a front door, `patio: yes`
  a 3 deep one); a line that needs more says so (`roof: yes`: "which
  roof?"). A block the theme doesn't give is an error at the line:
  plain gives no trim or stairs, so `trim: yes` without a theme says
  "with no theme, the trim needs a block: write one, like 'trim:
  polished diorite'". Walls `upstairs` in a theme are used only by a house with
  more than one storey.
- **A theme line may say how its part looks:** the mark `weathered` on
  the walls line, and a pitch on the roof line, `pitch low`, `pitch
  normal` or `pitch steep` (greymantle has both: the style weathers its
  walls and its slate roofs are `pitch steep`). The house's own line wins
  here too: a house in greymantle is weathered and steep-roofed unless
  its file says `walls: not weathered` or `roof: gable, pitch normal`.
  The theme's weathering takes only where the walls can weather (a house
  with `walls: oak` under greymantle is just oak), and its pitch only on
  a roof that can take it: a gable, hip or shed (a flat roof stays flat,
  a spire as it is, and a theme's `pitch low` leaves a shed normal). Every other mark (`parapet`, `roofed`, `on posts`, `with a
  hearth`, `shed on the wing`, a ridge's way) says what a house has, so
  it stays in the house's file. A theme line may be a mark or a pitch
  alone (`walls: weathered`, `roof: pitch steep`: plain's blocks).
- **A part a theme leaves out is plain's.** `plain`
  (`blockrender/mason/themes/plain.theme`) is Mason's own blocks, and a
  file without `theme:` is built in it, so every older file builds the
  same blocks as before. It leaves out the corners and the floor: the
  corners are then the walls' block, the ground floor too, and the floors
  between storeys oak planks.
- **Where themes live.** For `theme: NAME`, Mason reads `NAME.theme`
  from the first of (a name in two style folders, or in a style folder
  and the library, is an error; a theme in the house's own folder wins
  over both): the house file's own folder; a style's folder,
  `scenes/<style>/` (the greymantle theme is
  `scenes/greymantle/greymantle.theme`, beside the style's other files);
  the library's `blockrender/mason/themes/` (generic themes: `plain`;
  `timber`, plaster between oak posts on a stone foot; and twelve
  material palettes, each with a `pitch steep` roof: `sandstone` (sandstone,
  polished granite), `brick` (red brick, dark oak, spruce roof), `cherry`
  (calcite, cherry), `copper` (weathered deepslate bricks, oxidised
  copper roof), `blackstone` (weathered polished blackstone bricks, gold
  corners), `mud` (mud bricks, mangrove), `nether` (nether bricks, crimson
  roof), `endstone` (end stone bricks, warped), `purpur` (purpur, end
  stone bricks), `birch` (birch planks, spruce), `seaside` (light blue
  terracotta, white concrete corners, quartz trim, spruce roof) and
  `lapis` (lapis, quartz). Each is the starting point of one of the
  colour theme ideas in `scenes/colour-themes/`, twelve palettes kept for
  future styles, whose own themes live in that folder and are on the site
  page Colour theme ideas).
- A theme file follows the house file's rules: `#` notes, any order,
  singular or plural, and each word once. A mistake names the theme file
  and line, for example `greymantle.theme:3: there are no slabs of
  'stone'`. A theme line says one block (the walls and floor lines may
  add `at the foot` and `upstairs`): `roof: gable, deepslate tiles` in a
  theme says the style goes in the house's own roof line. The walls and
  roof lines may add their look (`weathered`, `pitch steep`). A theme's
  windows may be `open` (`windows: open`): that is the windows' block,
  so a house's own `windows: 2 per wall, glass panes` glazes them, and
  `open` in the house's line opens a theme's glass. The words a
  theme can set: `stairs`, `foundation` (the block a raised box stands
  on, `foundation: cobblestone`), `walls`, `corners`, `floor`, `door` (and the balcony's
  door), `patio`, `balcony` (its fence is the block's wood), `windows`,
  `trim`, `roof` (the tower's and the wing's roof too) and `chimney`.

### Swapping a material

`swap:` changes one block for another everywhere a house uses it, so a
theme's look can change one material at a time:

```yaml
theme: timber
swap: {calcite: quartz, spruce: dark oak}
buildings:
  - box: {wide: 7, deep: 5, tall: 4}
    door: front
    roof: gable
```

is the timber house with quartz in place of the calcite plaster, and a
dark oak roof, door and trim in place of spruce
(`theme05_swap.mason.yaml`, with a pair render beside the timber house).

- **What is made of a block goes with it.** `swap: spruce with dark oak`
  turns the roof's spruce stairs and slabs, the spruce door, fences,
  fence gates and trapdoors into dark oak ones (and `glass with purple
  stained glass` the glass panes): each kind both blocks have, walls
  and panes included. A wood alone (`oak`) is its planks, as on every
  line; its logs are a block of their own (`swap: oak logs with spruce
  logs`). A kind named on its own (`oak slab with spruce slab`) swaps alone, and
  wins over the kind its whole block would bring.
- **Several swaps, one line.** `swap: white concrete with pale oak, oak
  with spruce`; `swaps:` is the same word. Swaps on a line don't chain:
  each maps from the block as it was, so `oak with spruce, spruce with
  birch` turns oak to spruce and spruce to birch, not oak to birch.
- **Weathered walls weather the new block.** The swap comes before the
  weathering: `walls: stone bricks, weathered` with `swap: stone bricks
  with deepslate bricks` mixes cracked deepslate bricks into the walls
  in Mason's pattern, as if the house were built of deepslate bricks;
  with quartz, which has no cracked or mossy kind, the walls are plain
  quartz.
- **In a theme file too.** A theme's `swap:` line changes the blocks the
  theme gives (plain's, for the parts it leaves out, included) and
  nothing the house file names itself. A house's own `swap:` changes
  every block of the build, the theme's and its own. So blocks are
  settled in this order: the theme's lines, the swaps of the theme it
  starts from, its own swaps, the house's own lines, the house's swaps
  and last the command line's `--swap`. A later swap of the same block
  wins, with no error: `swap: spruce with mangrove` in a house whose
  theme swaps spruce with dark oak makes the theme's spruce mangrove.
  The house's and the command line's swaps are one set (`--swap` wins
  for the same block, and they don't chain); a house swap also changes
  a block a theme swap made (theme `spruce with dark oak`, house `dark
  oak with mangrove`: mangrove).
- **A theme built on another.** A theme file may start with `theme:
  NAME`: it reads that theme first, in place of plain, then its own
  lines win and its swaps apply to everything it gives:

  ```
  # scenes/examples/mason/harbour.theme
  theme: timber
  walls: white concrete, stone bricks at the foot
  swap: oak with pale oak, spruce with dark oak
  ```

  (`theme05b_theme_built_on_another.mason.yaml` builds the theme 3 house in
  it.) A ring of themes starting from each other is an error that names
  them: `a.theme:1: themes can't start from each other in a ring:
  a.theme -> b.theme -> a.theme`.
- **Mistakes**, at the swap's line: a block Mason doesn't know (`there
  is no block called 'spruse'`), a block swapped with itself, the same
  block swapped twice, a whole block swapped with stairs or a slab
  (`swap like for like`), and a new block that lacks a kind the build
  has: `swap: oak with polished tuff` on a house with a gable roof says
  `there are no slabs of 'polished tuff', and the build has oak slab (from
  swapping 'oak')`. A theme's swap is checked against what the house
  builds, so a theme that swaps spruce for a wood with no doors is fine
  for a house with no door. (A house that names that same block itself,
  `door: front, spruce`, gets the theme's message too: the build can't
  tell the two apart.)
- **In the YAML form** `swap:` is said at the top of the file, as a
  mapping of each block to what it becomes, `swap: {white concrete: pale
  oak, oak: spruce}`, or a list, `swap: [white concrete with pale oak,
  oak with spruce]` (or `- ` items under it); `to-yaml` writes the
  mapping.
- **From the command line,** `python -m blockrender.mason render
  house.mason --swap "white concrete=quartz" --swap "oak=spruce"`
  builds the file and renders it (`out/house_iso.png`; `--view front`,
  `-o`), each `--swap` said after the file's own swaps (it wins for the same block). From Python,
  `compile_file(path, swaps=['white concrete=quartz'])`.

## Toward greymantle: the farmhouse cottage

Which greymantle modules Mason writes, and the words each needs, is in
the [greymantle inventory](mason-greymantle-inventory.md).

The farmhouse cottage module is written in Mason:
`scenes/greymantle/farmhouse_ranch/cottage.mason.yaml` (the spruce finish)
and `cottage_white_pale_oak.variant.toml` beside it (the white pale oak
finish: the same file with its spruce, oak, birch and mud brick swapped
for pale oak, spruce and bricks, its beds and carpet recoloured). Each
line's note names the design's measurement it follows. The pictures keep
the module's names through the sidecar's `files` (`cottage_kit_base_*`
for the spruce, the variant's own `files` for `cottage_kit_a_*`): the
views from the front and back, the front elevation, a plan and a cutaway
of each level (`plan_cellar`, `plan_ground`, `plan_storey2` and the
cutaways), the vault cutaway at z 8 and the sections down the cellar
stair and along the main stair (`cuts`). The 3D files are at ward 1's
plot (3, 2), walking level Y 93.

```
vault: 6 deep
walls: {block: spruce, battens: {block: stripped spruce log, every: 2},
        band: {block: stripped spruce logs, at: the upper floor}, foot: none, weathered: no}
porch: {wall: front, deep: 2, block: birch, roofed: with dark oak, pitch: normal, posts: 4, railed: oak}
windows: {per wall: 2, tall: 2, left: [2], right: [2], wide on each side: 2, up upstairs: 0}
dormers: 2 at the front
chimney: {inside: yes, where: back right, block: bricks, hearth: yes}
```

(some of its lines). Its words say the house, the porch, the rooms (the
kitchen and hearth, the dining table, three beds upstairs), the stairs
and the vault under the whole plot (double chests 3 high along the walls
and a spine, item frames, copper golems sorting into copper chests, one
iron door at the foot of the vault stair); its `blocks:` lines the
vault's drop-off corner and its tools, the porch's steps, benches,
lanterns and roof ends, the back window over the stair's foot, the
dormers' flower pots and gables. The white finish's `[[within]]` tables
keep the vault's ceiling boards spruce and make the kitchen's counter and
stools pale oak. Ward 1 stamps the white finish on its plot.

## Toward greymantle: the tavern

The tavern module is written in Mason:
`scenes/greymantle/tavern/tavern.mason.yaml`; its notes give each size and
its source (the plot rules USER, the rest estimates). Its pictures keep the
module's names through the sidecar's `files` (`tavern_iso_front`,
`_iso_rear`, `_front`, a plan and a cutaway of the cellar, the taproom and
the guest-room floor, and `tavern_section` through the stair strip, a
`cuts` entry), with the 3D files in the plot frame, walking level Y 93.

```
cellar: 4 tall, stone brick stairs down, climbing to the left, railed with spruce fence, closed with cobblestone, smooth stone floor, cobblestone at the foot and top, dark oak beams at 2 and 5 from left
floor: spruce, ceiling at the plate
jetty: 1 block at the front, on dark oak corbels
stairs: spruce, climbing to the left, over the stairs down
roof: {style: gable, pitch: normal, full ridge: yes, gable posts: dark oak log, gable windows: right}
partition:
  - 4 from front, upstairs, spruce doors at 1, 4 and 6 from left, calcite, posts at its ends
sign: hanging, spruce, front, 5 from left, at row 3, 2 out
```

(some of its lines). Every part is in words, with no `blocks:` lines: the
scissor stair (the cellar flight under the up flight in one strip), the
cellar's racks, the taproom's tables and benches, the bar and back bar,
the hearth with its mantel, the three guest rooms off the corridor, the
lantern posts and the hanging sign.

## Toward greymantle: the armory

The third greymantle module written in Mason is the armory and smithy,
`scenes/greymantle/armory/armory.mason.yaml`, beside the Python armory
(castlekit's `armory_smithy` form, its sizes in `styles/greymantle.json`;
unchanged):

```yaml
theme: greymantle
site: 1x1 chunks

buildings:
  - name: house
    at: {left: 3, front: 4}
    box: {wide: 10, deep: 9, tall: 6}
    corners: stone bricks
    door: {wall: front, wide: 2}
    windows: {tall: 2, front: 2, each side: 1}
    roof: {style: gable, pitch: normal, flush: yes}
    chimney: back, stone bricks, 4 wide, with a hearth, 1 above the ridge, capped
```

(the file adds a note on each line naming the Python measurement it
follows). The Python armory draws its door on the plot's +z side, the
forge against the curtain at -z; Mason's front is the door's side, so
the file turns the armory round on its plot (x 15 - x, z 15 - z). The
armory is symmetric across its door, so only z changes: the body's
z 3..11 is z 4..12 here. y = 0 is the walking level in both.
`python -m blockrender.mason build scenes/greymantle/armory/armory.mason.yaml`
renders it, with `out/armory_mason_compare.png` beside the Python
armory (turned the same way).

What matches: the 10 x 9 hall at x 3..12; the theme's weathered stone
bricks on a cobblestone base course, walls to y 5, with no corner posts;
the smooth stone floor; the 45 degree deepslate tile gable along x,
ridge at y 10 on the centre row, with no eaves (step 56: its lowest
rows on the walls at y 6, its ends over the gable walls); the dark oak double door at x 7..8; a
2-tall window in each end wall at the Python's row (z 8 here) and none
in the forge wall; a stone brick stack 4 wide at the Python's x 6..9
(step 52), inside against the forge wall where the Python's hood is
(`chimney: inside, back, ...`, Greymantle 73), with a fire under the flue at x 7, its top at the Python
stack's (y 11, `stack_over` 1 above the ridge) and slabs on it at the
cap's row (y 12) (step 57).

What differs, or the Python armory has that Mason can't say yet:

| Missing | Suggested Mason |
|---|---|
| The forge stack 3 deep, standing on the wall from the eaves up over a 2-wide flue; Mason's is 1 deep, inside against the back wall from the ground (Greymantle 73), over one fire | `chimney: back, ..., on the wall` |
| The forge hood: masonry over the whole hearth row inside, with a corbelled lip, blast furnaces and two lava pots in it | later: a `room:` word, or `chimney: ..., with a hood` |
| ~~Windows a row higher (y 2..3)~~ | done, steps 120 and 121: `windows: 2 tall, 2 up, front at 2 and 7, each side at 4` |
| ~~The front windows at x 5 and 10, either side of the door alike~~ | done, step 120: `front at 2 and 7` |
| A lintel over the door only (Mason's trim puts lintels and sills on the windows too) | `trim: chiseled stone bricks, over the doors` |
| The textured variant: buttresses, a battered plinth, corbelled eaves | `walls: ..., buttresses at the sides` |
| The tie beams, lanterns, anvils, racks, furnaces and storage | later: a `room:` word (#172) |
| The yard: paving, a trough, a covered armour rack, logs, lantern posts | `yard: ...` (#171) |

## Toward greymantle: the kitchen house

The kitchen house module is written in Mason:
`scenes/greymantle/kitchen_house/kitchen_house.mason.yaml`; each line's
note names the measurement it follows (the style's proportions: storey
6, 4 clear rows under the loft). Its pictures are `kitchen_iso`, `_rear`,
`_front`, `_plan_ground`, `_cutaway_ground`, `_plan_loft` (a cut over the
loft) and `_section` (through the smoker column), with the 3D files at
ward 1's plot (1, 2), walking level Y 93; `ward_scene.py` draws it on its
plot too (`ward_kitchen_iso`).

```
box: {wide: 12, deep: 8, tall: 4}
floor: {thick: 2, under the roof: yes}
doors: {wall: front and back, move: 3 right, jambs: deepslate bricks, head: deepslate bricks}
roof: {style: gable, flush: yes, gable walls up: yes}
chimney: {inside: yes, where: right, block: stone bricks, wide: 2, hearth: yes, through the foot: yes, capped: deepslate bricks}
furniture:
  - {thing: spruce stairs, left: 7, front: 1, deep: 4, facing: right}
```

(some of its lines). Its words say the window sills, the counters and
serving table, the smoker column (hoppers feeding a lit smoker, chests
under and over it), the loft's worker room with its bed, chest and
lantern and the ladder up to it on the left wall, the hay and the
barrels, the chimney's breast down through the foot and its cap (a
campfire in a ring of trapdoors), and the kitchen yard: a vegetable
patch in a hurdle, the woodpile and the wash; its two `blocks:` lines the
hearth's floor and the trodden way to the woodpile.

## Toward greymantle: the lava house

The lava house module is written in Mason:
`scenes/greymantle/lava_house/lava_house.mason.yaml`, a building of the
`lava house:` kind with its `lava strips:`, `smelting hall:`, `heat vent:`
and `dripstone:` lines (see [Words](#words)), in its own frame (the door at
the front, y 0 the walking level). Ward 1 stamps it on plot (3, 1)
(`"mason": "lava_house/lava_house.mason.yaml"` with `"turn": 3` in
`wards/v10_ward.json`: the door faces west onto the lane, the vent stack
stands on the curtain side). Its pictures are the module page's twelve,
the sidecar's cuts in the ward's frame (`[placement] rotate = 3`), and its
3D files go in `out/lava_house_3d/` at world Y (the sidecar's offset
`[2688, 93, -192]`); `ward_scene.py` adds the with-curtain files and the
plot-in-the-ward picture, as it does for the armory.

```
lava house: {wide: 12, deep: 12, storeys: {count: 2, rows: 6}, slabs: 2, door: {block: iron, tall: 3, at: 5}}
lava strips: {rows: {wide: 2, at: [2, 8]}, long: 5, from: 1, cauldrons half full: yes}
smelting hall: {furnaces: {kinds: [blast furnace, furnace, blast furnace, furnace], from: 2, row: 8}, chain at row: 9}
heat vent: {wide: 2, at: {left: 5, row: 9}, up to row: 18, campfire in: pale oak}
```

## Toward greymantle: the ward keep

The ward keep module is written in Mason:
`scenes/greymantle/ward-keep/keep.mason.yaml`, a building of the `keep:`
kind with its `keep gate:` and `beacon spire:` lines (see
[Words](#words)): three tiers of two storeys set back 2 a side, the
pilasters with their quoins and the recessed panels, the string courses,
deck edges and plinths, the crenellated walks with lantern pinnacles, the
base tier's arrow slits and the upper tiers' Gothic windows with their
points and keystones; the gatehouse with its towers, arch, portcullis and
doors; the hollow belfry drum, the stepped pyramid, the iron layer and
the beacons. Its pictures are the module page's nine (the sidecar's
cuts, their labels the sidecar's `[[labels]]`), and its 3D files go in
`out/ward_keep_3d/`, in the plot frame at the ward's walking level (the
sidecar's offset `[0, 93, 0]`, `earth = false`). The 75-block keep is its
variant, `keep75.variant.toml`, which says the `keep:` and
`beacon spire:` lines again for two tiers under a 16-wide drum.

```
keep: {wide: 24, tiers: {count: 3, rows: 24}, set back: 2, storeys: {rows: 12, thick: 2}, walls: 3, pilasters: {wide: 3, recessed: 1}, ...}
keep gate: {wide: 12, towers: {wide: 3, tall: 20}, wall: 14, passage: {wide: 4, tall: 4}, portcullis: {block: iron bars, in: 1}, doors in: 3, ...}
beacon spire: {drum: {tall: 14, in: 6}, belfry openings: {tall: 8, at: [5, 6]}, rows a ring: 3, top: {block: iron block, wide: 4}, beacons: 2}
```

## Toward greymantle: the watch tower

The watch tower module is written in Mason:
`scenes/greymantle/watch-tower/watch_tower.mason.yaml`; each line's note names the source of its size. The
module's pictures are named by the sidecar's `files`: `watch_tower_iso`,
`_iso_rear`, `_front`, `_plan_ground`, `_plan_bunk` (storey 2),
`_plan_armoury` (storey 3), `_plan_lookout` (the lookout's roof),
`_section`, `_cutaway`, and the 3D files at the plot's frame, walking
level Y 93, the placement note saying so. Its main lines give the
pictures their captions with `label` ("Guard room door: dark oak, diorite
jambs").

```
yard: 3 wide dirt path to the door, walled, 3 tall, crenellated, polished diorite coping, gate,
      deepslate bricks 4 tall gate posts, gate lintel of dark oak log, gate lanterns,
      corner pinnacles of polished diorite with lanterns
things: well, 2 from left, 2 from front, water 3 deep
walls: battered, cobblestone 3 high at the foot, deepslate brick band 1 high at the top of every floor between storeys
corners: polished diorite, every other 2 rows, from the foot
ladder: back right, to the roof
door: front, polished diorite jambs, chiseled stone bricks head, torches either side
roof: flat, stone bricks, parapet, crenellated, polished diorite coping, corner pinnacles of polished diorite
      with lanterns, low pinnacles, a brazier at the front left, corbelled 1 out, on deepslate brick corbels
lookout roof: hip, flush, pitch normal, solid, topped with spruce fence
lookout furniture: bell, 2 from left, 2 from front, floor +4, lying left to right
```

(some of its lines; the file's are each on one line). Every storey is
furnished: the guard room's bench, crafting table, furnace, chest, barrel
and lantern; the bunk room's three beds and chests; the armoury's armour
stands, anvil, grindstone, fletching table, chests and barrel.

Not yet in Mason: an eave slab over the shed's front (`roof: ..., a slab
eave at the front` would say it), the quoins in the deck slab's rows, and
hay and barrels stacked over the shed's back posts.

## Toward greymantle: the butcher

The butcher module is written in Mason:
`scenes/greymantle/butcher/butcher.mason.yaml`, the shop the house and the
smokehouse a second building beside it, sharing its wall. Its notes give
each size and its source. Its pictures keep the module's names through the
sidecar's `files`: the views, the elevation, a plan of each level, the
cutaways of the shop, the smokehouse, the loft and the cold store,
and the sections at z 7 and x 9 (`cuts`); the 3D files are in the plot
frame.

```
yard: grass, dirt path to the door, gravel lane 2 wide, walled with cobblestone along the back and sides, from 10 from front, 1 tall, stone brick wall coping, spruce gate 2 wide at the back, 6 from left
cellar: 3 tall, cobblestone, stone brick floor, stone brick stairs down, along the left wall, railed with spruce fence, closed with cobblestone
windows: 2 tall, ..., open slits 2 tall in the front at 3, 4 and 5 at rows 1, lintel of dark oak log across the front, pentice of deepslate tiles at the front on stone brick brackets
walls: cobblestone, cobblestone at the foot, mixed with stone, andesite, mossy stone bricks and stone bricks, deepslate bricks band 1 high at the top
doors: back and left, left 1 back, left open, dark oak log head
chimney: right, stone bricks, 3 wide, 1 back, with a hearth, with a hood, 3 deep above the roof, deepslate brick band at the top, fire on hay
```

(some of its lines). The stall, the meat on chains, the cold store's ice,
the curing racks and the yard's woodpile, hay and trough are `things:` and
`furniture:`; one commented `blocks:` line sets the hoist beam out of the
front gable.

## Toward greymantle: the stable

The stable module is written in Mason:
`scenes/greymantle/stable/stable.mason.yaml`; each line's note names the
measurement it follows. Its pictures are `stable_iso_court` (from the
paddock side), `stable_iso_lane` (from behind), `stable_front`,
`stable_plan` and `stable_cutaway_ground`, in the module's own frame
(16 x 32); ward 1 stamps it on plots (0, 0) + (1, 0), mirrored and turned
a quarter turn (`turn`, `mirror`), and `ward_scene.py` draws it there in
its row along the front curtain (`stable_context`).

```
box: {wide: 12, deep: 5, tall: 3, tall upstairs: 1}
walls: {open: at the front, posts: {block: spruce log, every: 3, where: from the right in the open front}, boarded above: spruce planks}
roof: {style: gable, pitch: normal, flush: at the back and sides}
yard: {block: grass, lane: {block: gravel, wide: 2, along: front and left}, in from the edge: 2, clear: {wide: 2, along: right and back}, fence: {block: oak, along: front and left}, gate: 2 wide, left: 9}
```

(some of its lines). Its words say the stalls (a gate pair, hay and a
cauldron in each), the tack corner (a chest, a barrel, an armour stand
and the ladder to the loft), the boarded loft front, the loft's hay, the
full-block ridge, the paddock's hay rack, trough, corner lantern and
trodden coarse dirt, and the horses; its `blocks:` lines the apron
trodden bare, the patch by the trough, the tack room's door and the hay
door in the left gable. Its 3D files hold the module's own 14 x 30.

## Toward greymantle: the apiary

The apiary module is written in Mason:
`scenes/greymantle/apiary/apiary.mason.yaml`; each line's note names the source of its size. The pictures
(`apiary_iso`, `_iso_rear`, `_front`, `_plan`, `_section`, `_cutaway`)
are named by the sidecar's `files` and `cuts`, the section through the
hive column at x 7 and the cutaway of the lean-to; the sidecar's own
`labels` name the hives and the flower beds. The 3D files (with the
`.obj` and its `.mtl`) are at the plot's frame, walking level Y 93.

```
things: campfire, lit, facing front, 6 from left, 6 from front, 6 long
things: yellow carpet, 6 from left, 6 from front, 6 long, floor +1
things: beehive, facing front, 6 from left, 6 from front, 6 long, floor +2
flowers: 3 from left, 3 from front, 10 wide, 8 deep, dandelion, poppy, ..., 2 each
things: lilac, 3 from left, 3 from front
lean-to floor: dirt path
```

(some of its lines: the back row the same facing back, the lanterns
under the gable, the lean-to's cauldron, chest, barrels, honey block and
bench, the tall flowers and azaleas).

## Toward greymantle: the stonemason

The stonemason module is written in Mason:
`scenes/greymantle/stonemason/stonemason.mason.yaml`, a building of the
`vault workshop:` kind with its `furnace bank:`, `golem vault:` and
`copper column:` lines (see [Words](#words)): the 12 x 12 workshop of
weathered stone bricks on a cobblestone foot, the diorite quoins, the
door in its diorite surround under a chiseled head, the panes under
deepslate lintels, the steep slate gable on dark oak tie beams with
lanterns; the furnace bank feeding the vault and the stonemason's
fit-out; and under the whole plot the golem vault: its deepslate ring
with the diorite band and cornice, the chest columns round the walls on
their sunken strip, the spine of double chests, the one copper chest and
its golem at the foot of the left run's back column, fed from behind by
the furnace bank's line along the vault ceiling, the stair down under the back
wall through a vestibule and one iron door. Its pictures are the module
page's five (the sidecar's cuts, their labels the sidecar's
`[[labels]]`), and its 3D files go in `out/stonemason_3d/`, at ward 1's
plot (3, 0); the ward stamps the same file on that plot, and
`ward_scene.py` writes the 3D files with the curtain alongside.

```
vault workshop: {wide: 12, deep: 12, walls: 4, storey: 6, door: {wide: 2, at: 7}, windows: {tall: 2, row: 1}, ...}
furnace bank: {furnaces: {count: 4, at: 4, from: 8}, fuel: 3, hand-over: 3 13, deposit barrel: 3 12}
golem vault: {chests: 3, with spacers: yes, band: 2, cornice: 3, left run: {from: 3, to: 10}, ...}
copper column: {at: 1 9 and 1 10, facing: right, fed at: 1 10, line: [2 -1 13, 2 -2 13, 2 -2 10, 0 -2 10]}
```

## Toward greymantle: the animal pens

The animal pens module is written in Mason:
`scenes/greymantle/animal-pens/animal_pens.mason.yaml`, a yard of the
`animal pens:` kind with its `animal pen:` and `service spot:` lines (see
[Words](#words)): the gated front fence between stone brick piers, the
entry lane's second gate, the keeper's spur, and the chicken, sheep and
cow pens one behind the other, each with its double-gate airlock, trough
and lanterns, the sheep and cows with a pergola and hay, the chickens
with their coop on stilts. Its pictures are the module page's (the
sidecar's cuts, their labels the sidecar's `[[labels]]`; `ward_scene.py`
draws the top plan with the curtain beside it), and its 3D files go in
`out/animal_pen_3d/`, at ward 1's west column of plots, which the ward
stamps the same file on.

```
animal pens: {inside: {from left: 2 to 13, from front: 2 to 45}, front fence: 2, gate: {wide: 2, at: 7, piers: 3}, ...}
animal pen: {animals: chickens, wide: 9, deep: 7, at: 4 6, count: 12, coop: yes}
service spot: {wide: 3, deep: 2, at: 10 3, water cauldrons: [12 3, 12 4], things: [barrel at 11 3, ...]}
```

## Toward greymantle: the logging hut

The logging hut module is written in Mason:
`scenes/greymantle/logging-hut/logging_hut.mason.yaml`, a building of the
`hut:` kind with its `log yard:`, `log stacks:`, `hand cart:` and `sawbuck:`
lines over a `storage cellar:` with its `chest run:` and `copper column:`
lines (see [Words](#words)), and a `furniture:` line for each piece of the
fit-out: the 9 x 9 birch hut in its stripped spruce frame, its hearth and
sawmill, the covered log yard along its left side, the chopping yard in
front, and the golem-sorted cellar under the whole plot (53 double chests,
one copper chest at the foot of the vestibule wall's acacia column fed from
behind by a deposit barrel by the front door, its golem bay of the 10
double chests it walks to first, in the two rows the vault starts with, labelled with the common woods, its golem, the stair down a
vestibule to one iron door). Each
line's note names the measurement it follows. Its pictures are the module
page's fourteen (the sidecar's cuts, their labels the sidecar's
`[[labels]]`), and its 3D files go in `out/logging_hut_3d/`, in the module
frame: the file's plot turned round, its front door to +Z, the paste corner
the plot's corner at Y 84. Ward 2 stamps the same file onto its centre plot.

```
hut: {wide: 9, deep: 9, walls: 5, door: 9, double door: {wall: left, at: 9}, windows: {tall: 2, row: 2}, ...}
log yard: {side: left, wide: 3, from: 2 to 13, roof: dark oak, posts: {block: dark oak log, tall: 3, at: [2, 12]}, ground: coarse dirt}
storage cellar: {deep: 6, chests: 3, with spacers: yes, band: 2, cornice: 3, stair: {at: 12, from: 12, to: 7}, ...}
chest run: {from: 10 12 to 10 5, facing: left, holding: [oak, spruce, birch]}
copper column: {at: 10 6 and 10 5, facing: left, fed at: 10 6, barrel at: 11 0 6, barrel holding: oak log}
```

## Toward greymantle: the mini gate

The mini gate between wards is written in Mason, its three forms each a
building file in `scenes/greymantle/mini-gate/`: a `wall run:` 26 or 28
long cut from ward 1's east curtain on a `site: 28x20 blocks`, with ward 2's
staked ground in front and ward 1's lane behind (`yard:`, `paths:` with
spans and widths, two `blocks:` lines for the ground's rows under it), in the
mini gate kit's local frame (the wall seen from ward 2, north on the right,
z 8 the field face). Form A (`mini_gate.mason.yaml`) is the east seam tower
as built, a railed tower, with a `passage:` 2 wide through its ground
storey (the gatehouse's arch, a portcullis, fence gates, torches, its
ceiling closed up to the first floor) and its ladder `from the first floor`;
form B (`mini_gate_b.mason.yaml`) a storeyed gate tower 8 wide, flush in the
curtain band, `solid below the first floor`, a band at the top, merlons
capped with slabs, and a 4-wide passage with slits over its jambs, banners
and machicolations on both faces; form B2 (`mini_gate_b2.mason.yaml`) a
4-wide passage through the curtain, its field face cleared below the
corbels. `mini_gate_as_built.mason.yaml` and `mini_gate_b_as_built.mason.yaml`
are the wall as built on each seam: each form's sidecar names one as
`changes`, so its 3D files in `out/mini_gate_3d/` (in world coordinates,
the gate and a block round it) come with the block-by-block work list.
Each form's pictures are its sidecar's cuts (`yaw = 30` on the isos), its
labels the sidecar's `[[labels]]`; `mini_gate_context.py` draws ward 1 and
a staked ward 2 joined by gate A, stamped from its file. Järngård's ward 2
builds gate B into ward 1's west curtain from Mason too: it stamps ward 1's
ring from `scenes/jarngard/ward2/ward1_curtain_gate.variant.toml`, the
ring with one more tower and a passage on its left side.

```
tower: {where: middle, move: 1 right, wide: 8, tall: 12, floors at: [7, 12], solid below the first floor: yes, band at the top of: deepslate bricks, crenellated: yes, merlons: odd squares, coping: stone brick, ...}
passage: {wide: 4, tall: 4, move: 1 right, ..., fence gates: {block: spruce, in: 2}, slits over the jambs: {tall: 2, row: 8}, banners: {colour: red, row: 8}, machicolations: {corbels: polished diorite, row: 10}}
```

## Toward greymantle: the Nether portal hall

The Nether portal hall module is written in Mason:
`scenes/greymantle/nether-portal/nether_portal.mason.yaml`, a building of
the `portal hall:` kind (see [Words](#words)) with its `portal bay:`,
`portal:`, `storage vault:`, `apron:` and `display:` lines and a
`furniture:` line for the travel kit and each piece of the vault's
fit-out (`cellar: yes` in YAML, `in the cellar` on a Mason line); each
line's note names the measurement it follows. Its pictures are the module
page's nine (`nether_portal_iso`, `nether_portal_iso_rear`, the front, two
plans, two sections and two cutaways, the sidecar's cuts), and its 3D files
go in `out/nether_portal_3d/`, in the plot frame, the main floor's walking
level Y 93.

```
portal hall: {wide: 9, deep: 6, walls tall: 7, plinth rows: 2, overhang: 1}
portal bay: {wide: 7, deep: 5, walls tall: 10, arch: {tall: 5, springers: deepslate brick}}
portal: {wide: 3, tall: 4, corners: crying obsidian, dais: polished blackstone bricks}
storage vault: {deep: 6, stair: {left: 3, front: 9, climbing: front}, wall beside the stair: 3}
apron: {block: cobblestone, path: {block: polished andesite, wide: 3}}
```

## Toward greymantle: the tall tower house

The tall tower house module is written in Mason:
`scenes/greymantle/tall-tower-house/tall_tower_house.mason.yaml`, a
building of the `tower house:` kind with its `corner turrets:`,
`chimney stack:` and `switchback stair:` lines (see [Words](#words)), and a
`furniture:` line for each piece of the rooms: the 8 x 10 tower of four
storeys and a garret under its crow-stepped roof, three turrets corbelled
out of its corners, the chimney stack over the right wall with a lit
campfire in its flue, the switchback stair along the back that turns only
on flat landings, and the furnished rooms (store, hall, the main bedroom,
personal storage, garret bunks). Each line's note names its source. Its
pictures are the module page's (the sidecar's cuts, their labels the
sidecar's `[[labels]]`, the plans two sheets), and its 3D files go in
`out/tall_spec_3d/`, in world coordinates. Ward 1 stamps the same file onto
plot (2, 2). `tower_workshop.mason.yaml` draws the in-game tower's floor 2
workshop on its own.

```
tower house: {wide: 8, deep: 10, storeys: {count: 4, rows: 6}, floors: 2, ground floor: {under: stone, top: smooth stone}, ...}
corner turrets: {where: front left and front right and back left, wide: 3, tall: 6, under the top: 3, finials: oak fence}
chimney stack: {wall: right, wide: 2, caps: stone brick slab, campfire: {trapdoors: pale oak}}
switchback stair: {lanes: {long: 5, at: 6 and 7, left: 1}, floor landing at the left end: yes, treads: polished andesite stairs, ...}
```

## Toward greymantle: the small bank

The fifteenth greymantle module written in Mason, in its massing, is the
small bank, `scenes/greymantle/bank/bank_small.mason.yaml`, beside the Python
small bank (`bank_small_kit.py`, its sizes the constants at its top;
unchanged). Step 81 stood its towers out of the walls and its refinement
crenellated them:

```yaml
theme: greymantle
site: 1x1 chunks
yard: grass, gravel lane 2 wide

buildings:
  - name: house
    at: {left: 3, front: 3}
    box: {wide: 10, deep: 10, tall: 4}
    storeys: 3
    foundation:
      type: raised
      height: 1
      block: deepslate bricks
    walls: no foot, deepslate brick band 1 high at every floor
    corners: stone bricks
    floor: polished andesite, stone bricks upstairs, 2 thick, under the roof
    door: {wall: front, wide: 2}
    patio: front, 1 deep, 4 wide, deepslate bricks, on the ground, roofed flat with stone bricks, 2 storeys tall, polished diorite columns
    windows: iron bars, 2 tall, 2 wide, none at the front, 1 at the back, 1 on each side
    roof: {style: flat, block: stone bricks, parapet: yes}
    tower: every corner, 3 wide, 23 tall, standing out, crenellated
```

(the file adds a note on each line naming the Python constant it
follows). Both are in the plot's frame; Mason's y 0 is the Python's
walking level Y 93. `python -m blockrender.mason build
scenes/greymantle/bank/bank_small.mason.yaml` renders it, with
`out/bank_small_mason_compare.png` beside the Python small bank.

What matches: the body's walls at x 3..12, z 3..12 (`X0`..`Z1`) on a
deepslate brick podium a block high (`PODIUM`); three storeys walking at
Y 94, 100 and 106 (`F0`, `F1`, `F2`), each slab 2 thick (`SLAB`) and the
roof slab at Y 110..111 the deck, walked on at Y 112 (`ROOF`), the
parapet on the walls round it (step 84); the weathered stone bricks with no base course; the deepslate brick
bands at each slab's lower row (Y 98, 104 and 110), round the towers
too (step 86); the
polished andesite hall floor; the four 3 x 3 towers (`TOWER`, `TOWERS`)
a block out of both walls, from the podium, their masonry to Y 116
(`TOWER_TOP`, `23 tall`, step 85) and the corner merlons on Y 117; the dark oak double door at
x 7..8 (`DOOR_X`); the portico in front of it at z 2 (`COL_Z`): two
polished diorite columns at x 6 and 9 (`COLUMNS`) from Y 93 to 103, a
giant order of two storeys, the stone brick entablature at Y 104..105
level with the vault floor, slabs where the cornice is (Y 106), the step
up to the door on its row (step 87); the barred window pairs in the sides (z 7..8) and the
back (x 7..8), 2 rows over each floor; the grass and the gravel lane.

What differs, or the Python small bank has that Mason can't say yet:

| Missing | Suggested Mason |
|---|---|
| The coping slabs on the towers' merlons | #210 |
| The portico's entablature and cornice from tower to tower (x 5..10, Mason's 6..9), the steps beside the columns and the lanterns (its bases, capitals, cornice and band done, step 108) | `patio: ..., 6 wide` with the columns placed |
| The band under the towers' tops (Y 116), a coping on the parapet; the andesite quoins (every other row on the towers' corners) are written, step 107b, but over the bands, where Mason's band wins | #210 |
| ~~No windows on the vault floor, the front's pair over the door on the first floor only~~ | done, step 123: `front at 4 at row 7, back at 4 at rows 1 and 7, ...`; the towers' slits, step 123b |
| ~~The towers solid~~ | done, step 115: `tower: ..., solid` |
| The trading desk and tellers, the storage, the counting room, the vault and its door, the stairs | later: a `room:` word (#172), `stairs: ..., turning` |

## Toward greymantle: the enchanting tower

The enchanting tower module is written in Mason:
`scenes/greymantle/enchanting-tower/enchant_tower.mason.yaml`, a building
of the `enchanting tower:` kind with its `bell spire:`,
`enchanting room:` and `winding stair:` lines (see [Words](#words)): the
octagon of three storeys with its quoins, checkered floors, sills and
lantern posts, the purple glass round the enchanting room; the spire in
stages over its bell chamber, with lucarnes and the amethyst finial; the
table in its ring of 15 bookshelves; the stair round the octagon's wall
with its landings and rails. A `furniture:` line sets each thing in the
three rooms. Its pictures are the module page's four: the view, the
front, the stair cutaway with the front and left walls taken away (the
sidecar's `walls_away`) and the sheet of the three levels' plans (the
sidecar's `[sheets.stair_plans]`). Its 3D files go in `out/enchant_spec_3d/` as
`enchant_short_spiral.*`, at ward 1's plot (1, 1) (the sidecar's offset
`[2656, 93, -208]`, without the plot's grass and earth).

```
enchanting tower: {wide: 11, chamfers: 3, storeys: {count: 3, rows: 6}, floors: 2, enchanting room: {tall: 4, ceiling: dark oak planks}, ...}
bell spire: {stages: [2, 3, 3, 3, 3], chamfers: [3, 3, 2, 2, 1], eaves: 1, bell chamber: 2, finial: [polished diorite, amethyst block, amethyst cluster], ...}
enchanting room: {ring: 2, bookshelves: 15, ...}
winding stair: {from: {cells: 1, side: right, going: right}, ...}
```

## Toward greymantle: the apothecary

The apothecary module is written in Mason:
`scenes/greymantle/apothecary/apothecary.mason.yaml`, the shop range the
house and the kiln a round second building against its back. Its notes give
each size and its source. Its pictures keep the module's names through the
sidecar's `files`: the views, the elevation, the plans of the ground, the
drying floor and the garden, the cutaways of the shop, the cleric's corner,
the stillroom and the drying floor, and the section at z 10 (`cuts`); the
3D files are in the plot frame.

```
walls: cobblestone, cobblestone at the foot, mixed with cobblestone, stone, stone, andesite, mossy stone bricks and stone bricks
floor: spruce, cobblestone under the walls, ceiling over the walls
windows: 2 tall, front at 1 and 5, left at 2, pentice of deepslate tiles at the front over the door on polished andesite brackets
trim: polished andesite round the windows
roof: hip, deepslate tiles, pitch low, full ridge
floor: smooth stone, spruce upstairs, slatted, cobblestone under the walls
roof: spire, deepslate tiles, in stages of 1, 2 and 1 rows, calcite cowl with a vane
```

(some of its lines; the last two are the kiln's). The herb garden is
`garden:`, the flowers, pots and lantern post `things:`, the stillroom's
cauldrons round the sunken fire and the drying floor's beams `furniture:`.
Five commented `blocks:` lines set the potion shelves in the walls, the
still's pipe and the oculus.

## Palespire: the twin-tower castle and its tower

The palespire style's twin-tower castle and its tower are written in Mason:
`scenes/palespire/castle/tower.mason.yaml`, a building of the
`gothic tower:` kind, and `scenes/palespire/castle/castle.mason.yaml`, of
the `twin towers:` kind with its `curtain wall:` line, which builds both
its towers from the tower file (see [Words](#words)); both have their
`low weathering:` and `growth:` lines, and each number its source. Their
pictures are the module pages' (the sidecars' cuts, every label as
written, with each view's note, camera turn and sky light), and their 3D
files go in `out/palespire_castle_3d/` and `out/palespire_tower_3d/`
(design y 0 at Y 64). The palespire workshop street stamps the tower.

```
gothic tower: {wide: 11, deep: 11, pilasters: 2, belfry: {from: 28, tall: 5}, eaves: 33}
twin towers: {towers: tower.mason.yaml, apart: 17, grass: 4}
curtain wall: {set back: 2, thick: 3, parapet: {block: deepslate bricks, row: 17}}
```

## Toward greymantle: the lighthouse

The lighthouse module is written in Mason:
`scenes/greymantle/lighthouse/lighthouse_round.mason.yaml`, a building of
the `lighthouse:` kind with its `keeper's cottage:` line (see
[Words](#words)) on a `headland:` (the cliff, the sea, the boulders and
the trees, its rock by a seeded hash fixed to the world), and a
`furniture:` line for each thing in the store, the keeper's room, the
watch room and the cottage. Its pictures are the module page's eight
(`lighthouse_round_iso_sea`, `lighthouse_round_iso_land`, the front, four
plans and the cutaway with the tower's front-left quarter taken away,
the sidecar's cuts, that one by its `away`), and its 3D files go in
`out/lighthouse_round/`, at world Y (the clifftop Y 70; the sidecar's
offset `[-16, 70, -21]`).

```
headland: {wide: 39, deep: 35, cliff: 7, land: 14, point: {wide: 21, out: 13, left: 8, chamfers: 3}}
lighthouse: {base: 3 7 7 9 9 9 7 7 3, rooms: 3 5 5 5 3, shaft: 3 5 7 7 7 5 3, storeys: {count: 3, rows: 5}}
keeper's cottage: {long: 7, deep: 5, flat: right, stone rows: 3, door: 3, windows: [2, 5]}
```

## Toward greymantle: the windmill

The windmill module is written in Mason:
`scenes/greymantle/windmill/windmill.mason.yaml`, a building of the
`windmill:` kind (see [Words](#words)) with its `sails:` and
`machinery:` lines and a `furniture:` line for each thing in its rooms;
each line's note names the measurement it follows. Its pictures are the
module page's fourteen (`windmill_iso_front`, `windmill_iso_rear`, the
elevations, five plans, three cutaways and two sections, the sidecar's
cuts), and its 3D files go in `out/windmill/` (`[placement] folder`), in
the plot frame, walking level Y 93.

```
windmill:
  base: {across: 9, chamfers: 2}
  base tall: 4
  tower: {across: 7, chamfers: 1}
  stepping in: {across: 5, row: 11}
  floors at rows: [1, 7, 13, 19]
  cap: {wide: 5, deep: 6, tall: 3}
sails: {count: 4, long: 6, cloth: {wide: 2, from: 2}, hub in front of the cap: 2}
machinery: {upright shaft: {block: dark oak log, from: 7}, millstones: 1 in front}
```

## Toward greymantle: the bakery

The second greymantle module written YAML first, with no Python form
before it (after the wayside chapel, Greymantle 88), is the bakery,
`scenes/greymantle/bakery/bakery.mason.yaml`: a new building for the
stone town, every number an estimate (a proposal for review). `python -m
blockrender.mason to-mason` prints its Mason lines, and `python -m blockrender.mason build
scenes/greymantle/bakery/bakery.mason.yaml` (or the folder) draws its
iso, rear, front and section pictures, its room pictures, and its viewer and schematics with
no script and no sidecar of its own (the style's `mason.toml` names them
`bakery_mason_*`).

```yaml
theme: greymantle
site: 1x1 chunks
yard:
  block: grass
  path: dirt path to the door
  lane: {block: gravel, wide: 2}
stores: {wide: 2, deep: 2, left: 11, front: 2, goods: [barrels, hay]}
lantern posts: at 7 from left, at 1 from front

buildings:
  - name: house
    at: {left: 2, front: 5}
    box: {wide: 7, deep: 6, tall: 4, tall upstairs: 2}
    storeys: 2
    corners: {block: polished diorite, quoins: yes}
    floor: {block: spruce, upstairs: spruce}
    door: {wall: front, move: 1 left}
    windows:
      tall: 2
      front: [4]
      wide: 2
      back: none
      left: [2]
      right: none
    trim: yes
    patio: {wall: front, deep: 2, wide: 3, roofed: yes}
    dormers: 1 at the front
    roof: {style: gable, pitch: steep}
    sign: hanging, spruce, front, 6 from left
    furniture:
      - barrels, 3 from left, 0 from front, 2 long, topped with cake
      - counter, spruce planks, 1 from left, 2 from front, 3 long, topped with candle and cake
      - barrel, 2 from left, 3 from front
      - crafting table, 3 from left, 3 from front
      - lantern, 2 from left, 1 from front
      - red bed, 3 from left, 3 from front, upstairs, facing right
      - chest, 2 from left, 3 from front, upstairs, facing front
      - lantern, 2 from left, 3 from front, upstairs, floor +1, standing

  - name: bakehouse
    box: {wide: 5, deep: 6, tall: 4}
    at: right of the house
    walls: {block: bricks, foot: cobblestone}
    corners: stone bricks
    floor: stone bricks
    doors: left
    windows: {tall: 2, front: 1}
    roof: {style: hip, pitch: normal}
    chimney:
      where: back
      block: bricks
      wide: 3
      capped: stone bricks
    sign: banner, red, front, 3 from left, at row 2
    furniture:
      - oven, bricks, 0 from left, 2 from front, facing front, on polished andesite
      - barrel, 2 from left, 0 from front
      - lantern, 2 from left, 0 from front, floor +1, standing
```

(the file adds a note on each key naming its dimension, `SHOP_W`,
`OVEN_ROWS` and the rest, and its source: the catalog's plot, storey and
window standards, every other number an ESTIMATE). The shop is 7 x 6 of
the theme's weathered stone bricks on a cobblestone foot, polished
diorite quoins in courses of 2, a loft with a knee wall 2 high under a
steep deepslate tile gable (ridge along x at y 12), a dormer over the
front, the dark oak door at x 4 under a spruce door hood on two posts,
a shop window 2 wide at x 6..7, the theme's sills and lintels. The
bakehouse stands against its east wall, front in line: a 5 x 6 brick oven
room on a cobblestone foot, stone brick corners, under a low hipped roof
(ridge at y 6), opening into the shop, its chimney stack 3 wide on the
back wall to y 8, capped. Barrels and hay stand before it, a lantern
post by the shop path, inside the gravel lane.

Its rooms are written in the YAML too (Greymantle 91), with the words
`furniture:` and `sign:`. Across the bakehouse's back wall, at the
chimney's foot, stands the oven: 3 wide and 2 deep, a lit fire in its
mouth under an upside-down brick stair, a chamber behind, a dome of brick
stairs, on a row of polished andesite. The shop has two barrels of cakes
in its window, a spruce counter with candles and a cake, a flour barrel
and the baker's crafting table behind it and a lantern hanging from the
loft floor; the loft, up the ladder, is the baker's room: a red bed, a
chest and a lantern on it. A hanging sign on a fence bracket hangs at
the shop's right front corner and a red banner on the bakehouse front,
under its eave. `build` adds the room pictures: `bakery_mason_rooms`
(the shop), `_rooms_bakehouse`, `_rooms_upstairs` (the loft) and
`_rooms_plan`.

What it has not got yet: a flour loft hoist; the bakehouse's chimney is
the stack Mason makes, not a flue drawn through the oven.

## Toward greymantle: the stone arch bridge

The stone arch bridge module is written in Mason:
`scenes/greymantle/bridges/stone-arch/stone_arch_bridge.mason.yaml`, a
building of the `arch bridge:` kind with its `drawn arches:`,
`cutwaters:`, `wall buttresses:`, `bridge posts:` and `river banks:`
lines (see [Words](#words)): the castle wall's body on 20-block bays, 5
wide throughout, three drawn arches 17 wide on piers 3 thick with
upstream cutwaters, a stepped buttress on every 20, lantern posts on the
10s and block posts on the 5s, over its river between sloping banks. Each
line's note names its source. Its pictures keep the module's names
(`arch_bridge_long_iso`, `_front`, `_closeup`, the sidecar's cuts, their
labels the sidecar's `[[labels]]` in in-game numbers), and its 3D files go
in `out/arch_bridge_3d/`, placed so the file's x 3 is in-game x 90 and the
water surface y 63.

```
arch bridge: {long: 81, wide: 5, walk: 8, abutments: 12, paving: stone bricks, kerbs: polished andesite}
drawn arches: {count: 3, wide: 17, piers: 3, faces: polished diorite, keystones: chiseled stone bricks, jambs: deepslate brick}
wall buttresses: {every: 20, from: 10, steps: 2, base: cobblestone, caps: deepslate brick stairs}
bridge posts: {lanterns: 10, blocks: 5, rail: stone brick wall}
```

## Toward greymantle: the cliff dock

The cliff dock module is written in Mason:
`scenes/greymantle/cliff-dock/cliff_dock.mason.yaml`, a building of the
`cliff dock:` kind with its `cliff stair:`, `dock walk:`, `dock slips:`,
`boathouse:`, `hoist:` and `trees:` lines (see [Words](#words)): the cliff 7
high over the water, the stair cut down its face to a tunnel at its foot,
the walkway on piles with four slips and two boats, the boathouse with its
loading bay and the hoist over the edge, the clifftop's oaks. Its pictures
keep the module's names (`cliff_dock_iso_water`, `_front`, the plans, the
section and the cutaway, the sidecar's cuts and `[[labels]]`, in in-game
numbers), and its 3D files go in `out/cliff_dock/`, the water's surface at
Y 63. `cliff_dock_lettering.mason.yaml` is its lettering variant: the cliff 7
longer and `lettering: JÄRNGÅRD, polished blackstone letters, on a stone
panel`.

```
cliff dock: {long: 58, cliff: 7, deep: 13, water: 3, reach: 16, rough face: 12, seed: 7}
cliff stair: {wide: 2, head: 17, flights: {count: 3, treads: 2}, landings: 2, foot: 2, clear: 3}
dock slips: {count: 4, wide: 3, fingers: 2, long: 9, boats in: [1, 3], boats: 5}
boathouse: {wide: 9, deep: 7, at: {x: 6, z: 18}, stone rows: 3, timber rows: 2, door: 3, loading bay: {from: 3, to: 5}}
```

## Toward greymantle: the gate court

The gate court module is written in Mason:
`scenes/greymantle/gate_court.mason.yaml`, a yard on its own (see
[Words](#words)): grass with a gravel lane, the main route 4 wide in dirt
path from z 4 to 15, lantern posts on both sides, the 4 x 4 basin of stone
bricks with a polished diorite coping on a stone floor, the stores laid cell
by cell with `rows`, and the oak fence hitching rail as a `blocks:` line.
Its pictures keep the module's names (`gate_court_iso`, `gate_court_front`),
its 3D files go in `out/court_spec_3d/`, and ward 1 stamps the same file on
its plot.

```
paths: {wide: 4, block: dirt path, routes: [{back: {left: 6, from: 4, to: 15}}]}
fountain: {wide: 4, deep: 4, left: 10, front: 6, block: stone bricks, coping: polished diorite, floor: stone}
stores:
  - {left: 2, front: 8, rows: [b2 h, h b, b2 -]}
```

## Toward greymantle: the path

The path module is written in Mason: `scenes/greymantle/path/path.mason.yaml`,
a building of the `path network:` kind with its `walk mix:`, `path posts:`,
`route:`, `junction:`, `landing:`, `mound:`, `river:`, `gate stub:` and
`path bridge:` lines (see [Words](#words)): the showcase layout of the 5-wide
path, its randomised chevron walk between weathered stone-brick edge rows,
chiseled inlays on the 5s and lantern posts in pairs on the 0s, the landing
at the foot of the castle's 4-wide gate stairs, a crossing, curves, a climb
over a mound, a tee, and the stone arch bridge's short span
(`path_bridge.mason.yaml`, the bridge module's own words) stamped over its
river. Every place is in game, so the posts' rule reads off the numbers.
Its two rough stages are variants, the same file with its `path network:`
line saying `rough dirt path` or `rough cobblestone`
(`path_dirt.variant.toml`, `path_cobblestone.variant.toml`), and the curve
plan a file of its own in marker blocks (`path_layout.mason.yaml`). The
pictures keep the module's names (`path_finished_iso`, `_plan`, `_closeup`,
`path_section`, `path_bridge_head`, `path_landing`, `path_crossing`,
`path_tee`); the stage pictures are sheets of the variants' views
(`path_compare`, `path_slope_stages`) and the curve plan a sheet of the
plan file's (`path_curve_layout`), and the rulers read in game
(`rulers = "in game"`). Its 3D files go in `out/path_3d/`, ground level at
Y 64.

```
path network:
  wide: 5
  walk: 3
  stage: finished
  corner: {x: -15, z: -12}
route:
  - through: [2 24, 2 4, 8 -2, 49 -2]
junction:
  - {tee: 32 -2, branch: back}
mound:
  - {left: 14, right: 25, front: -10, back: 6, high: 3, run: 2}
path bridge: {file: path_bridge.mason.yaml, at: 47 -8 -10}
```

## Toward greymantle: the ship at the crane berth

The ship at the crane berth module is written in Mason:
`scenes/greymantle/cliff-dock/ship_g1.mason.yaml`, a building of the
`ship:` kind with its `ship castle:`, `ship doors:`, `hold ports:`,
`bowsprit:`, `stern lanterns:`, `rudder:`, `gangway:`, `mast:`, `pattern
sail:`, `pennant:` and `ship things:` lines (see [Words](#words)): the
caravel 26 x 7 in dark oak, its two-tier aftcastle and forecastle, one mast
with the 9 x 15 skull-and-crossbones sail drawn from its rows and a black
banner at the masthead, and its decoration in three labelled groups (the
captain's cabin, the navigation room, the decks), listed as what to bring
in `ship_g1_decor_materials.txt` beside its 3D files. The file is the ship
alone, in the cliff dock's coordinates, so its 3D files in
`out/ship_options/g1/` paste into the dock's at the berth;
`ship_g1_berth.variant.toml` adds `berth:`, the cliff dock's own file
stamped round it, for the berth picture. The pictures keep the module's
names (`ship_options_g1_berth`, `_sail`, `_lower_room`, `_upper_room`,
`_plan_lower`, `_plan_upper`).

```
ship:
  long: 26
  beam: 7
  draught: 3
  hull: dark oak planks
  stern at: {x: 21, z: -8}
  bow to: west
  corner: {x: -14, y: 63, z: -16}
mast:
  at: 12
  rows: {from: 2, to: 20}
  block: stripped oak log
pattern sail: {bottom: 4, yard: stripped oak log, inks: [white wool w, black wool b], pattern: [bbbbbbbbb, bbwwwwwbb, ...]}
berth: {file: cliff_dock.mason.yaml, at: -6 70 -16, west: -14, deep: 6}
```

## Toward palespire: the workshops

The Palespire workshops are written in Mason:
`scenes/palespire/workshops/glassmaker.mason.yaml`, `brewery.mason.yaml`
and `stonemason.mason.yaml`, each a building of the `workshop hall:` kind
(see [Words](#words) and [How a workshop hall is built](#how-a-workshop-hall-is-built)),
every block the same as the Python builders they replace. The glassmaker:
its stained glass portal, lancets and quatrefoil, its finials and its two
kilns, a lectern and furnaces as `hall blocks:`. The brewery: the
`round tower:` with its smoking spire, the casks, cauldrons and brewing
stand as `hall blocks:`. The stonemason: two pointed arches with steps,
the stonecutters and the blocks being worked as `hall blocks:`, the
`stone yard:`, the `gantry crane:` and the yard's stock as `blocks:`
lines. Each one's four pictures are its sidecar's cuts (their labels the
sidecar's `[[labels]]`) under the module page's names, and its 3D files go
in `out/palespire_<name>_3d/` at the same corner as before (the sidecar's
placement offset takes the hall's corner back to X 0, Z 0).
`workshops/workshop_street.py` stamps the three files beside a castle
tower for the street.

```
workshop hall: {wide: 11, deep: 9, walls: 5, pilasters: {wide: 2, at: every corner}, ridge: front to back, roof: 45-degree, ...}
hall opening: {wall: front, at: 4 to 6, rows: 1 to 3, frame: ring, sidelights: [blue, light blue, red], door: yes}
wall kilns: {against: left, at: [2, 6], wide: 3, bodies: 3, mouths: 1, stacks: 10, block: stone bricks}
round tower: {across: 7, centred at: 0 0, walls: 11, upper floor: 5, spire radii: 4.5 3.8 3.2 2.6 2.0 1.5 1.0, flue: 2}
```

## Seeing a file

One command builds everything for a Mason file, or for every Mason file
in a folder, with no script of its own. A Mason file is either form:
Mason lines (`.mason`) or the YAML form (`.mason.yaml`, `.mason.yml`).

```
python -m blockrender.mason build scenes/greymantle/butcher/butcher.mason.yaml
python -m blockrender.mason build scenes/examples/mason/step113_yaml.mason.yaml
python -m blockrender.mason build scenes/examples/mason          # every step
python -m blockrender scenes/greymantle/tavern/tavern.mason.yaml # the same
python -m blockrender.mason to-yaml house.mason -o house.mason.yaml
python -m blockrender.mason to-mason house.mason.yaml -o house.mason
python -m blockrender.mason keys tower
```

| Command | What |
|---|---|
| `build <file-or-folder> [more ...]` | every output of each file (below); a folder means each `.mason`, `.mason.yaml`, `.mason.yml` and `.variant.toml` file in it, not its subfolders. Options: `--out DIR` (default `out`), `--views standard\|all\|iso,front,...`, `--jobs N` (default one per core), `--no-exports` (pictures only), `--force` (draw unchanged outputs too), `--list` (print what it would write, and stop), `--debug` (show an error's Python traceback); every file is checked first ("Errors", above) |
| `to-yaml <file.mason> [-o FILE]` | the file's YAML form, printed, or written to `FILE` (a `.mason.yaml`); it builds the same blocks ("The YAML form", above) |
| `to-yaml --check <file-or-folder> [more ...]` | writes nothing; lists each `.mason.yaml` twin `to-yaml` wrote that is not what it writes now (a folder: its subfolders too), exit 1 if any ("The YAML form", above) |
| `to-mason <file.mason.yaml> [-o FILE]` | the other way: a YAML file's Mason lines, printed, or written to `FILE` (its `.mason` twin); they build the same blocks ("The YAML form", above) |
| `to-mason --check <file-or-folder> [more ...]` | writes nothing; lists each `.mason` twin `to-mason` wrote that is not what it writes now from its YAML (a folder: its subfolders too), exit 1 if any |
| `keys [word ...]` | each word's YAML mapping, one line each; with words, every key of theirs and how it is written in YAML and on a Mason line, and the guessed keys read as one of them |
| `reference [word ...] [--json]` | the language reference as data (reference.py): for each word (or the words named), its "Means" text from the [Words](#words) table above, its first example there as the YAML form writes it, its keys with the kind of value each takes and its choices when they are a fixed set of words, the other names it goes by, the sections the row links to, the steps of the ladder that add it, and the group it is listed in (by the module that reads it: the site, the box, walls, roofs, and so on); `--json` prints it all as JSON, which the site's [live editor](../mason/editor.md) reads for its Reference pane. Nothing in it is written by hand: a word with no row says nothing, and there are no per-key descriptions or value ranges because nothing in Mason states them |
| `render <file> [--swap "OLD=NEW" ...] [--view iso\|front\|back\|left\|right\|top] [-o FILE]` | one view of the file with no labels, to `out/<file>_<view>.png` (or `FILE`); each `--swap` comes after the file's own `swap:` and wins for the same block (`swap.py`) |

A YAML file is named and found like a `.mason` file: its name without
`.mason.yaml` (`step113_yaml.mason.yaml` gives `out/mason_step113_yaml_iso.png`),
its sidecar `<stem>.mason.toml`. When a folder holds both `x.mason` and
its twin `x.mason.yaml`, the folder build builds only one, so the
pictures are not written twice: `x.mason`, unless `to-mason` wrote it
from the YAML (its top note says so), when the YAML is the source and is
the one built (the bakery's); name the other to build it on its own.

It writes, under `out/` (`--out` to change):

| File | What |
|---|---|
| `<name>_iso.png` | the isometric view from the front corner on the side with the wing, a side door or another building |
| `<name>_rear.png` | from behind, when there is something to see there: a back door (the house's or another building's), a chimney at the back, a shed roof, a wing, or a building behind the house |
| `<name>_front.png` | the front elevation with rulers (on a long build the rulers number every 2, 5 or 10 blocks, so the numbers stay apart) |
| `<name>_section.png` | a cut across the box, seen from the front, through a hearth in a side wall or else through the middle: for more than one storey, a cellar, or a floor raised or sunk; with a path cut into the ground, a cut along the path instead |
| `<name>_cut.png` | a path cut into the ground: the cut close up, from the front corner |
| `<name>_dock.png` | a dock: cut along its walkway's outer row, seen from the front (the piles on the bed) |
| `<name>_compare.png` | the building beside one built in Python, when its sidecar names one (below) |
| `<name>_rooms.png`, `<name>_rooms_<building>.png` | a furnished site (`furniture:`): each building's ground storey cut out on its own, its front and left walls and what is over its ceiling cut away, from the front left, each thing labelled with its line (the house's `_rooms`, each other building's `_rooms_<name>`) |
| `<name>_rooms_upstairs.png` | the same for the storey above, when something stands there, cut out on its own from its floor to its walls' top (`_rooms_storey3` and up for higher storeys) |
| `<name>_rooms_plan.png` | a plan of the furnished ground storeys, cut at floor +2 (as ROOMS.md draws a room) |
| `<name>_3d/<name>_viewer.html` | the layer-by-layer 3D viewer ([Exports](exports.md)), the building on its site; its materials list leaves out the site's ground (the plot's grass and earth, the yard's lane, paths of gravel or dirt path, a cliff or river; paving of smooth stone or the like counts as the building's) ([The site's ground](exports.md#the-sites-ground)) |
| `<name>_3d/<name>.litematic`, `.nbt` | Litematica schematic and structure-block file, with the site's ground |
| `<name>_3d/<name>.mcstructure`, `_bedrock.mcpack` | Bedrock structure file and behaviour pack, written with the Java files unless the sidecar sets `bedrock = false` |
| `<name>_3d/<name>_placement.txt` | the corner to paste at |

Those are the standard views. `--views all` (or `views = "all"` in a
sidecar) adds a close-up of each feature:
`_top.png` (the plan from above, chunk edges dashed), `_inside.png`
(the ground storey with its front and left walls and the floor above cut
away) and `_upper.png` (the floor between storeys on its own) for
stairs, `_hearth.png` (a slice by the hearth's wall, seen from inside)
for a hearth, `_chimney.png` (a cut through an inside stack), `_arch.png`
(the front wall on its own) for arched windows or doors, `_side.png` (a
cut through the door, seen from the left, or across a side patio) for a
patio, balcony or jetty, `_left.png` or `_right.png` for a side door,
`_back.png` (or `_left.png`, `_right.png`) for a door upstairs in that
wall, `_plan.png` (the ground storey's walls from above) for a tower
outside or a wall taken out, `_opening.png` for that wall, and
`_rear.png` for weathered walls too. `--views iso,front` draws only the
views named.

Two more kinds are drawn only when asked for by name (or `plans` for
every plan, `cutaways` for every storey's cutaway; `all` leaves them
out), as a module's sidecar does to publish them: `_plan_ground.png`,
the whole site cut 2 rows over the ground floor, from above;
`_plan_storey2.png`, `_plan_storey3.png`, ... the house and 2 blocks
round it, cut 2 rows over each floor above; `_plan_<name>_storey2.png`,
... the same for a second building of more storeys (`_plan_barn_storey2`
for `barn`); `_plan_roof.png`, a building on the house's roof cut at its
top; `_plan_cellar.png`; `_cutaway.png`, the iso view from the front left
with the front half cut away at the section's row (any building with a
box); and `_cutaway_ground.png`, `_cutaway_storey2.png`, ... each storey
cut 2 rows over its floor (its doors whole) with everything over it
taken off, seen in 3D from the front left, a plan in 3D, and
`_cutaway_cellar.png`, the cellar with the ground floor over it taken
off. A plan leaves the wall over each partition's doorway out, so the
doorway shows; a storey cutaway labels only what the cut leaves in
sight. A sidecar's `files` keeps an old picture's name for any of them
(`files = { cutaway_ground = "tavern_inside" }`), as for every view. A sidecar
`[cuts.<name>]` adds views of its own, a camera and a clip. On these
views each label names the thing it points at (`Campfire`), one for
things one behind another; each label goes in the column on its point's
side, top to bottom as the points are.

The labels are chosen from what the file builds
(`blockrender/mason/labels.py`): a part the building has gets one, a
part it lacks gets none. Each points at a 3D point of the part it names
(the door's lower half, the roof's front slope, the chimney's top), never
at a pixel. A wall run's labels point along its field face, each at a
column in sight, clear of the towers and the passage: the run itself
mid-face between buttresses, its `at:` at the field face's left end (when
no tower hides it), the `walls` line at a buttress's upper step, the walk
at its parapet, and each tower line at the frontmost of its towers.
Before a picture is drawn, each label becomes one short
caption (`blockrender/mason/captions.py`), the way a drawn plate names a
part, never broken over two boxes:

- a line's own caption wins: any line may end `label "..."`, in the YAML
  form a `label:` key in its mapping (`door: {wall: front, jambs: polished
  diorite, label: "Guard room door: dark oak, diorite jambs"}`); in a
  line written as plain text the label is part of the text
  (`corners: polished diorite, label "Diorite quoins"`), and then holds no
  colon, as YAML reads `: ` as a key;
- else the caption is made from the line: the part's name (`Lookout
  roof`, `Building` for the box, the thing of a `things:` line), then what
  it is made of and how, the block the theme gave it first (`Door: dark
  oak, polished diorite jambs`). Placings and sizes the picture shows
  anyway (`7 from left`, `facing front`, `z = 0 to 6`, `at y = 4`) are
  left out, and the caption stops at a phrase before 52 letters;
- a label Mason worked out keeps its words, cleaned the same way
  (`Open all round: posts, the roof on them`); one that says no more than
  a name and a number (`Path 1`) is left out;
- a sidecar's own `labels` keep their words.

The standard pictures keep their labels readable
(`blockrender/mason/tidy.py`). The iso view and the front elevation
label nearly the same lines, so each part is labelled in whichever of
the two shows it better:

- a part whose point is hidden in one view (a block stands between it
  and the viewer) is left out of that view when the other shows it in
  sight, for example windows in a side wall the iso looks away from;
- a view with more than 10 rows of labels a side (20 in all) hands parts
  to the other view: the iso hands on the parts seen face on (windows,
  corners, walls, storeys, ...), the front the parts seen in depth (the
  yard, the cellar, the chimney, the theme, the roof, ...);
- in every view, two labels whose points stand within a third of a block
  on screen become one caption (`Door: dark oak; lantern`), and no more
  than 3 points stand within 2.5 blocks of each other: in such a crowd a
  label Mason worked out is left out before a file line, a later line
  before an earlier, so leaders don't fan into one spot. The site, the
  box, the door and the sidecar's own labels always stay;
- a view keeps at most 20 labels, the last ones said left out first;
- each label goes in the column on the side of the picture its point is
  on (the sides part about the building's blocks from the ground up, not
  the middle of its site), the two columns kept about as long, so a
  leader rarely crosses the building.

Each of these labels is free to move: once the picture is drawn, the
renderer moves a label to the other column when that leaves fewer
crossing leaders and less leader over the building, and orders each
column so leaders do not cross (see `docs/tools/blockrender.md`,
"Labels"). Close-ups and the plan from above start with their labels on
the sides listed and are free to move the same way (a sidecar cut with
`as_written` keeps its sides).

Labels aim at the middle of what they name: a window's label at the
middle of its height (not its bottom row, which in an elevation would put
the dot on the sill below), and the storeys, upper walls, beam and
upstairs windows on the front face of their own storey, a tier set back
or a jettied storey included; on a round or cut plan, a point with no
block at it moves to the nearest block of that face. The plan of the
ground storey's thick walls (`_walls.png`) is cut at the lowest row of
its windows or slits and says what the cut passes through.

### Measuring the labels

```
python -m blockrender.tools label-report [paths ...] [--views standard|all|iso,front,...]
    [--out DIR] [--jobs N] [--json FILE] [--compare FILE] [--quiet]
```

draws the pictures of the building files named (a folder: every building
file in it and its subfolders; no path: `scenes/greymantle` and
`scenes/examples/mason`) and prints for each its labels, how many pairs
of leaders cross, and how many pixels of leader lie over the picture.
`--json` keeps the numbers; `--compare` prints each picture whose numbers
changed since an earlier `--json` run, and both totals. `--out` keeps the
pictures (by default they go in a folder that is removed).
A file that builds on another, named in its first note ("the step 31
house": `step31_*.mason` in the same folder), labels only the site, the
box and the lines it adds or changes; a view drawn for an older feature,
such as the hearth, keeps its own labels when the file adds nothing to
it. A theme example (`focus = "theme"`) draws only `_iso.png` and
`_front.png`, labelling the lines a theme gave a block to (`walls
(theme): ...`), and, when it is built on another file in another theme,
turns the theme's marks off with `not`, or swaps its blocks with
`swap:`, `_pair.png`: both houses side by side. A theme label then says
the block the swap made of the theme's.

### Sidecars

What a picture needs beyond the building comes from small TOML files,
nearest last: `mason.toml` in each folder from the style folder down to
the file's (with `[match."<glob>"]` tables for the file names that
match), then `<stem>.mason.toml` beside the file (`x.mason.toml` for
`x.mason` and `x.mason.yaml` alike). Every key is optional:

| Key | Default | What |
|---|---|---|
| `name` | `"{stem}"` | output name: `out/<name>_<view>.png`; may use `{stem}` |
| `title` | `"{words} in Mason ({file})"` | the pictures' title; may use `{stem}`, `{file}`, `{words}` (the stem in words), and for a numbered stem (`step11b_shed_roof`) `{kind}`, `{number}`, `{what}` |
| `views` | `"standard"` | `"standard"`, `"all"`, or a list of view names |
| `exports` | `true` | `false` for pictures only, or a list of formats (`litematic`, `nbt`, `mcstructure`, `mcpack`, `html`, `obj`, `json`; [Exports](exports.md)); a list with `litematic` or `nbt` brings the Bedrock pair too |
| `bedrock` | `true` | `false`: no Bedrock `.mcstructure` or `.mcpack` beside the Java files |
| `placement` | origin | `{ offset = [x, y, z], rotate = 0, mirror_x = false, note = "..." }` for the schematics' world corner (with `mirror_x = true` every picture of the file is drawn mirrored too, so it shows the build as the 3D files place it); `note` is written at the top of the placement note (where the frame is, say); `ground = false` leaves the site's plain grass at y -1 out of the 3D files (the viewer's materials leave out all the site's ground anyway), `box = { x = [0, 13], z = [0, 29] }` keeps only the blocks inside it and `cut = [{ x = [11, 13], y = [-1, -1], z = [27, 29] }]` none inside those (inclusive, in the file's own frame); `folder = "mini_gate_3d"` names the 3D files' folder; `changes = "mini_gate_as_built.mason.yaml"` also writes `<name>_changes.txt`, the work from that file's build (the same site and frame, the build as it stands) to this one, block by block in world coordinates: each block to take out, each to place (into air, or replacing the one shown after "was") |
| `scale` | fitted | px per block in the isometric views |
| `front_scale` | fitted | px per block in the front elevation |
| `top_scale` | fitted | px per block in the plan from above (`top`): a long, narrow site's plan reads larger |
| `files` | none | `{ rear = "watch_tower_iso_rear", plan_storey2 = "watch_tower_plan_bunk" }`: a view's picture under that name, `out/<file>.png`, in place of `out/<name>_<view>.png` (a module switched to Mason keeps its pictures' old names) |
| `cuts` | none | `[cuts.section]` with `camera = "ortho left"` (`ortho front`, `back`, `right`, `top`; `iso front-left`, ...), `clip = { x = [7, ""], z = [3, 10] }` (`""` for no end, inclusive), `title`, `labels = false`, `scale` (px per block) and `away = { x = ["", 15], z = ["", 13], y = [0, ""] }` (a box taken away, a tower's quarter for a cutaway) and `only = { y = [-1, 0], blocks = ["hopper", "barrel"] }` (inside that box only those blocks stay: the hopper lines under a floor) and `walls_away = "front and left"` (those walls taken away, their labels with them, for a cutaway down into the rooms) and `yaw = 30` (an iso turned that many degrees off the line along x, in place of 45) and `pitch = 30` (an iso looking down at that many degrees, for a lower or a steeper look); `away` may be a list of boxes, `away = [{ x = [4, 7], y = [24, ] }, { x = [8, 11], y = [27, ] }]`, taken away together (a lifted roof slope); `note` (a line under the picture), `guides` (dashed lines, below), `style = {ao = 0.3, sky = 0.7, sky_full = 14, sky_span = 4}` (the look, render.Style's) and `as_written = true` (only the sidecar's labels for that view, word for word and on the sides they name: no captions, no crowd tidying, no furniture labels): a view of its own, the things and furniture inside the clip labelled; a cut of a view's name (`section`, `cutaway`) takes that view's place; `keep = [{ x = [0, 3], y = [-7, -2], z = [0, 3] }]` keeps boxes whatever the clip, `away` or `without` take, `without = ["lantern"]` leaves those blocks out (an entry may be a box with its blocks, `{ blocks = ["spruce stairs"], y = [2, 3] }`: those blocks left out inside it only, a roof's eaves for a cutaway), `tint = [{ x = [6, 6], y = [-7, -5], z = [12, 12] }]` shades the cut faces of the kept blocks in those boxes (a section's cut); `guides` draws dashed lines: `[[[x, y, z], [x, y, z], [r, g, b]]]` (each a line from, to and its colour) or tables, `[{ box = { x = [4, 5], z = [4, 5] }, y = -5, colour = [200, 60, 40] }]` a dashed box at that height (or `from`/`to`, or `points` closed into a line); `marks = [{ at = [6.5, -6, 2.5], text = "5", colour = [40, 90, 200], ringed = true }]` numbered discs at points |
| `sheets` | none | `[sheets.stair_plans]` with `views = ["level_1", "level_2", "level_3"]`, `title` and `captions` (one a view): one picture of those views side by side, each under its caption, its tiles in `out/_<file>/`; `down = true` sets them one under another; a view `"path_dirt.variant.toml:stage_tile"` is another file's (a variant or a building file beside this one), drawn from its own world with its own sidecar's cut and labels; a sheet's name is a view name too (not `plans`, which means every plan, nor `compare`); `columns = 4` lays them in a grid instead, every cell the same size, the pictures trimmed to their blocks, `notes` (one a view) a wrapped line under each caption, `subtitle` a line under the title, `footer` a box of lines under the grid (a line starting with spaces runs on from the one before, not bold) |
| `rulers` | none | `"in game"`: the ortho views' rulers number the blocks in game, the placement's `offset` added (a site whose corner is in-game x -15 shows -15 at its left edge) |
| `focus` | none | `"theme"`: a theme example, as above |
| `builds_on` | from the first note | the file it builds on, relative to it |
| `labels` | none | extra labels: `[{ text = "...", at = [x, y, z], side = "left", views = ["iso"] }]` |
| `compare` | none | `{ python = "../some_scene.py:build", label = "Python: ...", title = "...", camera = "front-left", gap = 4, underground = false }`: draw `_compare.png`, the World that function returns on the left, at -x (its walking level at y 0), and the Mason building on the right, at +x (seen from the front, as drawn, the Mason building is on the picture's left); on a site more than twice as wide as deep (a bridge, a strip of plots), the Python in front and the Mason behind it, so both stay big. `mason = "timber_bridge_short.mason.yaml"` in place of `python` puts another Mason file there (`mine = "..."` labels this one) |

`scenes/examples/mason/mason.toml` names the steps `mason_<stem>` and
draws one picture a step, its isometric view (`views = ["iso"]`; the
docs site shows one 3D view a ladder step); `scenes/greymantle/mason.toml`
names the modules `<stem>_mason`, and each module's `<stem>.mason.toml`
holds its title where it differs from the default, its pictures' names and
its `views`: a building publishes its 3D views, its front elevation and a
plan of each floor, and keeps any other cut (a section, a cutaway, a
close-up) in the sidecar undrawn until its name goes back in `views`.
A style's `style.toml` lists a `.mason` or `.mason.yaml` file (or a
folder of them) as the scene: `scene = "butcher/butcher.mason.yaml"`,
`scene = "mason/step113_yaml.mason.yaml"`.

### Variants

A module's material or colour variant is the same building in other
blocks, so it is not a second building file: it is a small TOML file
beside the building, `<name>.variant.toml`, naming the building and its
swaps (`blockrender/mason/variant.py`):

```toml
of = "cottage.mason.yaml"
swap = { "oak planks" = "dark oak planks", "cobblestone" = "mossy cobblestone" }
title = "Cottage in dark oak"
files = { iso = "cottage_dark_iso" }       # keep an old picture's name
```

`build` reads it as it reads a building file: the building compiled with
the swaps after its own `swap:` line, as `--swap` does (a block's
stairs, slabs, walls and doors follow it), the labels naming the blocks
it became. Its pictures take the folder's `mason.toml`s, then the
building's own sidecar (views, labels, cuts, placement) but for that
sidecar's `name`, `title` and `files`, which are the building's own
pictures, then the variant's keys (any sidecar key); so it writes
`out/<name>_<view>.png` from its own stem. A `[[within]]` table gives a
box its own swaps in place of the variant's:

```toml
[[within]]                     # the vault's ceiling boards stay spruce
box = { x = [5, 10], y = [-1, -1], z = [7, 10] }   # inclusive, in the site's frame
swap = {}
```

`swap = {}` keeps the blocks there as the building has them; `swap = {
"dark oak planks" = "pale oak planks" }` turns them to that instead. A folder build builds its
variants with its buildings, and `check` checks the building and then
the swaps. Edit the building and every variant follows.

A `[house]` table changes the house's own lines, each a word and its
Mason words, in place of the building's line for that word (or one more
line when the building has none): the textured armory is the armory with

```toml
[house]
roof = "gable, pitch normal, flush at the sides, full ridge, eaves on stone brick corbels"
plinth = "cobblestone, at the back and sides"
buttresses = "2 high, at 2 and 6 from the front, on the sides"
```

A word said again and again takes its number: `"tower 3" = "..."` says a
wall run's third tower again, and `"tower 8"` on a ring of seven adds one.
Järngård's ward 2 stamps ward 1's ring that way with gate B in its west
curtain (`scenes/jarngard/ward2/ward1_curtain_gate.variant.toml`: one
more tower and a `passage` line); it is the city's copy of the ring, not
a module variant.

A variant of shape (a round lighthouse for a square one, a taller tower)
is a building file of its own, with `builds_on` in its sidecar so its
pictures label what it changes. In a style's `style.toml` the module
lists the building file and every variant file in its `scene`, and each
`[[module.variants]]` lists its pictures (docs/tools/style-manifest.md,
"Variants"). `scenes/examples/mason/step136_cottage.mason.yaml`,
`step136b_cottage_dark.variant.toml` and
`step136c_cottage_two_storeys.mason.yaml` are the example.

### Stamping onto another World

A city's ward, a site plan or any scene puts a Mason building on a plot
with `blockrender/mason/stamp.py`:

```python
from blockrender.mason.stamp import stamp
st = stamp(world, 'scenes/examples/mason/step136_cottage.mason.yaml', at=(40, 9, 24), turn=1)
```

`stamp` builds the file (a `.mason`, `.mason.yaml` or `.variant.toml`),
leaves out its site's own ground (the grass under the site, the dirt
under it), but not ground over a cellar dug under the site, a bed of dirt
in the grass's row or ground a `blocks:` line sets,
and puts the rest into `world` with the site's front-left corner at
`at`, turned `turn` quarter turns clockwise seen from above and mirrored
in its own x first with `mirror=True`, its doors, stairs and logs turned
with it; the turned site keeps its corner at `at`. Each column it reaches
below y 0 is dug out of `world` from its lowest block first, so a cellar
is open (but for the cells `keep` leaves out). `swaps=('oak planks=spruce planks',)` swaps more blocks;
`keep(x, y, z)` leaves blocks out (a ward's lanes); `ground=True` keeps
the site's ground (a cliff or a river needs it). It returns the Build,
the blocks it put and the box they cover, and `st.point(x, y, z)` takes
a point in the file's `blocks:` frame (from the house's front-left
corner) to the world's, turned as the blocks are, for a label on the
stamped building; `stamped(path)` gives the
blocks in the file's own frame. A greymantle ward stamps one onto its
plots with the placement key `"mason"` (scenes/greymantle/castlekit/ward.py):

```json
{"id": "cottage", "plots": [[2, 1]], "mason": "cottage/cottage.mason.yaml", "turn": 1,
 "swap": {"oak planks": "spruce planks"}}
```

The file is from `scenes/greymantle/`; its site is centred in the plots,
turned and mirrored as a standalone building is (`turn`, `mirror`), its
low blocks in the outer border left out as a lane (`"trim": false` keeps
them: the food farm's fence stands on the lanes' inner edge), its y 0 the
ward's walking level; the ward's weathering then runs over it with the
rest; the building's info carries that `point` (`infos[bid]['point']`). Ward 1 stamps the kitchen house, the stable, the food farm and the
farmhouse cottage (its white pale oak variant) this way.
`scenes/examples/mason_stamp_plots.py` stamps four onto a 2 x 2 grid.

### Same bytes, and quick

The same files always give the same bytes: nothing depends on the time,
the process, the hash seed or the order of a set (`tests/test_mason_build.py`
builds twice in fresh processes with different hash seeds and compares).
A picture is drawn again only when something it depends on changed: each
output's key (a hash of the file, its sidecars, its theme, the file it
builds on, the library's code and the view; and the comparison's Python
for `_compare.png`) is kept in `out/_mason/<name>.json`, and an output
whose key matches and whose file is there is skipped (`--force` draws
everything). The pictures are drawn in parallel, one process per core
(`--jobs`). Building the butcher takes about 1.5 s for six outputs, and
0.2 s when nothing changed; the whole Mason set of 140 files (665
pictures and their 3D files) took about 110 s on 4 cores, against 405 s
for its pictures alone drawn one after another by the old per-building
scripts.

The command never reads a building file itself: `blockrender/mason/load.py`
maps a file to a compiled Build by its ending (`LOADERS`: `.mason`,
`.mason.yaml` and `.mason.yml` all go to `compile_file`, which picks the
reader by the name), so another format is one more reader there. From Python,
`blockrender.mason.compile_file(path)` returns the parts and a `World`
of blocks.

## How the compiler is organised

The compiler is in `blockrender/mason/`, one small file per word. Each
word's file starts with a few plain sentences saying what the word does,
then holds how its line is read (its parts, the words that change it and
its error messages) and how it is built (where its blocks go).

| File | Holds |
|---|---|
| `compiler.py` | The order everything runs in, top to bottom: read every line, lay out the house (where each part stands, and every check that needs only the plan), then place the blocks from the ground up. Also `Build`, what a file compiles to. |
| `yaml_form.py` | The YAML form (`*.mason.yaml`): reading a list of buildings into the same facts as `words.parse` (`parse_yaml`, each key through `words.add`), the short mappings (`FORMS`), and writing a Mason file's YAML form (`to_yaml`, for `python -m blockrender.mason to-yaml`). `yaml_subset.py` is the small YAML reader under it. |
| `words.py` | The list of words, in the order of the word table above (the order `Words Mason knows: ...` lists them), their other names (`stories:`), words that belong on another line (`hearth:`), and reading a file line by line. |
| `reading.py` | Helpers every reader shares: splitting a line into parts, a block in plain words, a number, a size, a place or corner, and the error message with the file and line. |
| `geometry.py` | Shapes more than one word builds with: a storey, a door's spot in the middle of a wall, a wall's run between its corners, windows spread along it, a lean-to, posts and a fence. |
| `theme.py` | `theme:`: finding a theme's file, reading it over plain's, the words a theme can set (`LOOKS`) and the marks it may carry (`MARKS`). `compiler.py` gives each part the file names no block for the theme's (`given_by_theme`). The theme files of the library are in `themes/` (`plain.theme`). A theme file may start from another (`theme: timber`) and swap blocks. |
| `swap.py` | `swap:`: reading a swap line (`read_swap`) and `--swap` (`read_cli`), layers merged with the later swap winning (`merge`), the kinds a block takes with it (`family`: stairs, slabs, walls, fences, gates, doors, trapdoors, panes), swapping a theme's blocks (`swap_blocks`) and every block of a build (`swap_world`, which `compile_text` runs last, weathering a weathered block again from its new block: `walls.weather` notes each one). |
| `site.py` | `site:` and `at:`: the plot, where the house stands, and the grass and earth. |
| `dock.py` | `dock:`: the walkway, its fingers and slips, the piles, the posts and the rail, on the water at the cliff's foot. |
| `ground.py` | `ground:`: a cliff and water, or a river and its banks (`place_river`, where it lies); `level(site, x, z)`, the walking level anywhere on the site; `reshape`, setting a site built flat on its ground; `on_ground`, laying a yard part on the ground where it stands. |
| `plan.py` | `plan:`: the shape of a round or octagonal plan, its wall ring, inside and flat faces, which every word building round the walls asks for (`rim`, `inside`, `faces`), and what a plan can't have yet. |
| `box.py` | `box:` and `storeys:`: the box, its floor and its storeys, and the terraces where storeys are set back. |
| `foundation.py` | `foundation:`: raised on a plinth or sunk into the ground, the floor's level, and the steps outside the doors. |
| `cellar.py` | `cellar:`: the room under the ground floor (or the whole site) and its ladder. |
| `walls.py` | `walls:`, `corners:` and `floor:`: what the box is made of, the foot, the walls upstairs, weathering, corners standing out, and open walls on posts. |
| `wing.py` | `wing:`: the wing, the wall it shares with the box, and its roof (a shed on the wing too, and a cross wing behind the box). |
| `doors.py` | `door:`: where each door goes and building it. |
| `jetty.py` | `jetty:`: the upper storeys sticking out, and what it can't go with. |
| `patio.py` | `patio:`: the deck and the roof over it. |
| `balcony.py` | `balcony:`: the floor carried out, its fence and its door. |
| `stairs.py` | `stairs:`, and the ladder it replaces: a straight or turning flight, or winding stairs round the walls or a newel; outside stairs up a set-back tier's sides (`outside_tiers`, `build_outside`). |
| `windows.py` | `windows:`: how many fit in each wall, and what they keep clear of; windows at chosen blocks, rows and between the columns; a wall's slits of their own (`slits_in`). |
| `trim.py` | `trim:`: lintels and sills. |
| `roof.py` | `roof:`: every style by one rule, flush or with eaves, and the merlons on a parapet. |
| `dormers.py` | `dormers:`: spreading the dormers along a slope's wall, and building each. |
| `tower.py` | `tower:`: the corner tower, and a corbelled turret; the places a wall run's towers may name. |
| `batter.py` | A battered foot round a box, along a wall run's field face and round towers; the walls and tower lines read it (`walls.py`: `BATTER`, `battered_rows`). |
| `bridge.py` | `bridge:`, `arches:` and `piers:`: a building that is a bridge, its arches or piers laid out along it and built under its deck, its walk on the deck's edges. `compiler.py` builds one in place of a box (`_bridge`); a building on its deck goes through `on the bridge`. |
| `plots.py` | `plots:`, `pens:`, `paths:` (straight, or leg by leg: `Route`, `build_routes`), `fountain:`, `stores:` and `lantern posts:`: the crop table, reading each line and laying each out in the yard. `compiler.py` builds them after the yard (`_yard_parts`), and builds a site with a yard and no building (`_grounds`). |
| `passage.py` | `passage:`: the gate passage's columns, its arch and portcullis, through a wall run or a box. |
| `frontispiece.py` | `frontispiece:`: a block standing out of the middle of the front, its band, parapet, merlons and coping, its towers and slits, and its passage with its arch, ring, portcullis and doors; the windows behind it walled up. |
| `wallrun.py` | `wall run:` and `walk:`: a building that is a wall, straight or round a square, its walk, and its towers' boxes and doorways. `compiler.py` builds one in place of a box (`_wall_run`). |
| `chimney.py` | `chimney:`: the column, the hearth and the cap. |
| `yard.py` | `yard:`: the ground round the house, the path, the lane round the site, the fence or wall and its gate. |
| `over.py` | A building over others (`upper at: over the house, back right`): the plan it stands over (`joined`), where it stands on it and what it checks (`lay_out`), and standing it there: the roofs below taken out round it, the floor's edge, its windows onto a roof shut and the ladder up (`stand_over`). |
| `others.py` | A second building (`shed box:`): what it needs, the order they are built in (each after the one it stands against), standing it on the site beside the house, a wall shared at most, and taking that wall out (`open to:`). `site.py` works out where `at: back right` and `against the house, back right` put it. `words.py` reads the name in front of a line's word; `compiler.py` builds each building as it builds the house. |

A new word gets a file of its own, a line in `words.py`, and a step in
`compiler.py` where it is laid out or built.

## Language log

### Step 1: a site and a box

Added `site:` and `box:`, written as

```
site: 1x1 chunks
box: 7 x 5, walls 4 high, stone bricks
```

The box is centred on the site, with a floor and hollow walls.

### Step 2: a gable roof

Added `roof: gable, oak stairs`.

### Refinement after step 2

Reread both files as a reader on a phone would. Changes:

| Before | After | Why |
|---|---|---|
| `box: 7 x 5, walls 4 high, stone bricks` | `box: 7 wide, 5 deep, 4 tall` and `walls: stone bricks` | `7 x 5` didn't say which number was the width. One line held three things in a fixed order; now each line says one thing and the size words can come in any order. |
| `walls 4 high` | `4 tall` | Matches `wide` and `deep`, and is shorter. |
| `roof: gable, oak stairs` | `roof: gable, oak` | A roof is always stairs, so the word added nothing. `oak stairs` and `oak planks` still work. The block may be left out (oak). |
| floor always the walls' block | optional `floor:` | Lets a floor differ without touching the walls. |
| box always centred | optional `at: 2 from left, 3 from front` | Places the box; still centred when left out. |
| `1x1 chunks` only | `1x1`, `1 x 1`, `chunk` or `chunks` | Fewer ways to get an error for nothing. |

### Step 3: corner posts

Added `corners: oak logs`: a post at each corner, the full height of the
walls, in another block. The proposal was `walls: stone bricks, corners oak
logs`; a line of its own keeps the rule from the last refinement (one
thing per line) and reads the same. Block names may now be plural.

### Step 4: raised on a plinth

Added `raised: 1, cobblestone`, like the farmhouse: the floor sits on a
plinth one block above the grass, with a step up in the middle of the
front. The step leads to a blank wall until the door step. A front cut
view is drawn for a raised box.

### Step 5: sunk into the ground

Added `sunk: 1`: the floor is one block below the grass, the lowest row of
wall is below grade, and the site gets a layer of dirt under its grass. A
front cut view shows the part below the ground.

### Refinement after step 5

Reread all five files as a reader on a phone would. The test ladder files
were updated to match (steps 1 to 3 needed no change).

| Before | After | Why |
|---|---|---|
| `raised: 1, cobblestone` | `raised: 1 block on cobblestone` | `1, cobblestone` didn't say what the 1 counted or what the cobblestone was for. The old form still works, and so does `raised: 1`. |
| `sunk: 1` | `sunk: 1 block` | Matches `raised`. `sunk: 1` still works. |
| `raised:` and `sunk:` as two words, or one word with a sign (`floor level: +1` / `-1`)? | kept as two words | Plain words say which way without a plus or minus sign, and a box is never both (Mason says so if a file tries). |
| `raised:` / `sunk:` last in the file | right after `box:`, before `walls:` | The step files now read from the ground up: the plot, the box, what it stands on, its walls, its corners, its roof. Line order still doesn't matter to Mason. |
| `walls:` needed | optional, stone bricks if left out | The smallest file is now two lines (`site:` and `box:`). |
| words listed in the order they were added | listed ground up | Error messages and this page list words in the order a file reads. |

### Step 6: a door and windows

Added `door: front, oak` and `windows: 2 per wall, glass panes`. The door
meets the raised box's front step; a sunk box gets a stair down to its
door. The proposal said `2 per side`; `per wall` says plainly that every
wall gets them, the front and back too, not only the left and right sides.
The front step's label no longer says "no door yet".

### Step 7: a chimney

Added `chimney: back right, bricks`, as proposed: a brick column outside
the right wall at the back corner, its top 2 above the ridge. "Outside
that corner" could mean behind the back wall or beside the side wall;
Mason puts it beside the side wall, where it stands against the gable
end on a wide box. No smoke or fire on top: less decor. A view from
behind is drawn for a chimney at the back.

### Refinement after step 7

Reread all seven files as a reader on a phone would. No step file needed
a change: every earlier file still compiles to the same blocks.

| Before | After | Why |
|---|---|---|
| `site:` needed | optional, `1x1 chunks` if left out | Most builds sit on one chunk. The smallest file is now one line (`box:`). The step files keep their `site:` line, since it says where the box is. |
| `windows:` only (or `corners:`, `walls:`) | `window:` or `windows:`, `corner:` or `corners:`, and so on | The singular and plural are easy to mix up when typing on a phone; both mean the same. |
| labels in the pictures in their own words (`Raised 1 block on cobblestone`, `Corners: oak log posts`) | each label quotes its line (`raised: 1 block on cobblestone`, `corners: oak logs`), with what Mason worked out in brackets | The picture and the file now read the same, so a reader can match a line to what it built. |
| `door: front, oak`: drop `front`, as it is the only wall a door can go in? | kept | It tells the reader where the door is. `door: oak` still works. |
| `door:` and `roof:` take a material (`oak`), the other words take a block (`oak logs`, `glass panes`) | kept | A door or roof is always made into a door or stairs, so the material is enough; `oak` alone would not say whether corners are logs or planks. |
| `windows: 2 per wall` (proposed `2 per side`) | kept from step 6 | "Side" could mean only the left and right walls. `2 in each wall` also works. |

### Step 8: a second storey

Added `storeys: 2`, as proposed. The open question was whether `4 tall`
in `box:` means the whole house or one storey. It means one storey, as
it always did (the walls above a floor), and the step file says so with
`4 tall per storey`; `4 tall` alone still works. The house is then 9
blocks of wall: two storeys of 4 and a floor between. The floor between
is oak planks unless `floor:` names a block, so it shows against the
stone in the cut view. A ladder in the back-left corner comes with it
(no line of its own). A cut view is drawn for more than one storey.

### Step 9: a patio

Added `patio: front, 3 deep, oak planks`, as proposed: a deck across the
whole front, level with the floor. On the raised house it replaces the
single step, and the step goes down from the patio's front edge, in the
middle. `deep` matches `box:`. A cut through the door, seen from the
left, shows the patio level with the floor.

### Refinement after step 9

Reread all nine files as a reader on a phone would. Only the step 9 file
changed (`oak planks` to `oak`); every file, step 9 included, still
compiles to exactly the same blocks as before the refinement.

| Before | After | Why |
|---|---|---|
| `patio: front, 3 deep, oak planks` | `patio: front, 3 deep, oak` | Reads like `door: front, oak` and `roof: gable, oak`. A wood alone now means its planks wherever a block goes (`floor: spruce`), so there is one way to say "oak" across the file. `oak planks` still works. |
| `stone brick`, `glass pane`, `oak plank`: an error | the same blocks as the plurals | A plural already worked for a block named in the singular (`oak logs`); now the singular works for one named in the plural. One less thing to remember. |
| `stories: 2` (American spelling): unknown word | the same as `storeys: 2` | Both spellings are common. |
| `floors: 2`: "there is no block called '2'" | "'floor:' is what the floors are made of; for how many storeys, write 'storeys: 2'" | `floors:` is `floor:` (the floors' block), so a number there is almost surely meant as storeys; the message now says so. |
| `box: ... 4 tall` with `storeys: 2`: 4 in all, or 4 each? | `4 tall per storey` in the step files; `4 tall` alone still means one storey | Says it in the file instead of only in this page. |
| six words each with their own code for "a number or a corner, and a block, in any order" | one shared reader | Not a language change: the compiler is smaller, and every such line now gives the same kind of message (`'x' is extra: write it like 'windows: 2 per wall, glass panes'`). A door or patio at the back now says "can only go at the front so far". |

### Step 10: stairs inside

Added `stairs: oak`, as proposed: a straight flight in place of the
ladder, along the back wall (it fits: 4 stairs and a block to step off
onto, in the 5 blocks inside the back wall). The floor above is open over
every stair but the lowest; leaving the lowest covered means a flight on
a third storey stands on floor, not over a hole. There is no line for
which wall: Mason picks the back, then the left. The outside of the
house is unchanged; two new views show the inside.

### Step 11: hip and shed roofs

Added two roof styles to the step 3 house: `roof: hip, oak` (step 11)
and `roof: shed, oak` (step 11b). Both are one word on the `roof:` line,
so they went in one step with two files, one per style. The three styles
are built by one rule in Mason (rows of stairs climbing one per block,
the wall filled up under any row that passes over it), so every earlier
file still builds exactly the same gable roof. A shed rises to the back
for now; it is as steep as a gable, so on a 5-deep box its back edge is
6 above the walls.

### Refinement after step 11

Reread all twelve files as a reader on a phone would. Only the step 11b
file changed (it now says `high at the back`); every file still compiles
to exactly the same blocks as before the refinement.

| Before | After | Why |
|---|---|---|
| `roof: shed, oak` | `roof: shed, high at the back, oak` | The line didn't say which way the roof slopes; now the file says it, the way `door: front` says where the door is. It may be left out (the back is the only high side so far); `rising to the back` also works, and another side says "only be high at the back so far". On a gable or hip roof it says those are the same height all round. |
| `hip`, `shed` only | also `hipped` and `lean-to` | The names people often use for these roofs. |
| `stairs:` only | also `staircase:` | Some readers call the flight a staircase. |
| `stairs: oak` next to the front step (`raised:`): two kinds of steps? | kept | The front step comes with `raised:` or `sunk:` and has no line of its own, so `stairs:` only ever means the flight inside; the labels say "front step" and "stairs: oak (4 up, along the back wall)". |
| stairs: pick a wall with `stairs: back, oak`? | not added | Mason picks the back, then the left, and the label says which; one less thing to write. |
| `roof:` styles each built their own way | one rule for all three | Not a language change: the compiler is smaller, and a fourth style is a few lines. |

### Step 12: a wing, for an L-shaped plan

Added `wing: right, 5 wide, 3 deep` to the step 3 house. The proposal
was `4 deep`; `3 deep` sets the wing 2 back from the front, so the L
reads clearly in the plan.

`wing:` or a second, named `box:` line? A second box would need a name
on each line (`box shed: ...`), a way to say where it goes (`at:` for
each box), and a rule for which box each `walls:` or `roof:` line means;
that breaks "one fact per line, each word once". `wing:` says in one line
what it is and where it goes, and takes everything else from the box.
It is less general (one wing, on a side, back in line), which is the
simple, robust rule this step needed.

The wing's roof follows one rule: the same style, its ridge running out
from the box, stopping at the box. A lower wing roof butts into the
box's gable wall; there is no valley. The house is centred as a whole,
so the step 3 house moves 2 blocks left; apart from that, only the wing,
its roof and the opening in the shared wall are new.

### Refinement after step 12

Reread all thirteen files as a reader on a phone would. No step file
needed a change; every file still compiles to exactly the same blocks.

| Before | After | Why |
|---|---|---|
| `at:` placed the box, even with a wing on the left | `at:` places the house: the front-left corner of the box and wing together | Without `at:` the whole house was already centred, so `at:` now means the same thing: where the house goes. No step file uses `at:` with a wing, so nothing moved. |
| `box: 7 wide, 5 deep` (no height): "box needs how tall it is"; `wing: right, 3 tall`: "'3 tall' is not right here" | "say how tall the box is, like 'box: 7 wide, 5 deep, 4 tall'"; "a wing is as tall as the box: leave out '3 tall'" | One message shape for a missing size on both lines, and a plain reason when a wing is given a height. |
| `wing:` or a second `box:`? | `wing:` kept | Rereading the step 12 file, `wing: right, 5 wide, 3 deep` still says where and how big in one line, and nothing else in the file had to change. A second named box stays a later option, if a house ever needs two wings. |
| `wing: right, 5 wide`: 5 counting the shared wall, or not? | not, as built | The front elevation shows 5 blocks of new wall beside the box, so the number matches what a reader counts. The label says the back is in line. |
| two size readers (`box:` and `wing:`) | one | Not a language change: the compiler is smaller. |

### Step 13: doors and windows in the wing

Added a wing door and windows in the wing's walls, with no new word:
`doors: front, wing front, oak` and `windows: 2 per wall, glass panes`
on the step 12 house.

Where does a wing door go? Three readings were tried:

| Reading | Kept? | Why |
|---|---|---|
| `wing door: front, oak` | no | A two-word word. It invites `wing windows:`, `wing roof:` and so on, so every word could come twice; "each word once" breaks. |
| `door: wing front, oak` | yes, as a place | `door:` still appears once and the line still says where. |
| `doors: front, wing front, oak` | yes, in the step file | The same rule, with both places on one line. A word may be plural, so `doors:` reads naturally for two. |

`windows:` already meant every wall, so it now reaches the wing's outside
walls too. The wing's walls are short: with its door and the blocks
beside it, the wing's front has room for one window, and its 3-deep side
for one. Rather than stop with an error, a wall too short for the count
now gets as many as fit. The labels quote the word as written
(`doors:`, not `door:`).

Two open points from earlier steps were fixed here:

- On step 10, a back window sat behind the second stair. A window that
  would open onto a stair just inside it now stays wall. Step 10 changes
  by one block: (6, 2, 9) is stone bricks, not a glass pane.
- The step 11b shed roof looked too tall (its back edge 6 above the
  walls on a 5-deep box). It now climbs one block for every two back,
  in stairs and slabs in turn, so its back edge is at y = 6, not 9. Step
  11b is the only file this changes; the gable and hip roofs are as
  before.

### Step 14: a flat roof

Added `roof: flat, oak` to the step 3 house: a layer of oak slabs on the
walls with the same one-block overhang as the other roofs. It is a
fourth style on the `roof:` line, so there is no new word, and Mason
builds it by the same rule as the others: rows across the box from
front to back, here with no climb at all and slabs in place of stairs.

A parapet (a low wall round the edge) was left out: it needs a second
block and a rule for how it meets the overhang, and a flat roof reads
clearly without it. It can come later as `roof: flat, oak, parapet`.

### Refinement after step 14

Reread all sixteen files as a reader on a phone would. No step file
needed a change; every file still compiles to exactly the same blocks
as before the refinement.

| Before | After | Why |
|---|---|---|
| `roof: flat, oak slabs`: "there are no stairs of 'oak slabs'" | the same as `roof: flat, oak` | A flat roof is slabs, so a reader will write slabs. Any roof now takes `oak slabs` (or `oak slab`) as its block; it still means oak, made into stairs or slabs as the style needs. A block with neither says "no stairs or slabs of". |
| `door: wing front` only | also `door: front of the wing` | Reads as a sentence; `wing` alone also works. |
| `doors: front, wing front, oak` or `wing door: front, oak`? | `doors:` kept | Rereading step 13, the one line still says where every door is. `wing door:` would start a second set of words for the wing. |
| `windows: 2 per wall` now means "up to 2" in a short wall: say `up to 2 per wall`? | kept | Most walls get exactly the number; the wing's short walls are the exception, and the picture shows them. A longer line for every file to cover a few walls was not worth it. |
| flat roof parapet | not added | See step 14. |
| `sunk:` and `storeys:` each with their own reader | one reader for a line that is a single number | Not a language change: the compiler is smaller, and both say "should be how many blocks (or storeys), like 'sunk: 1'". |

### Step 15: a balcony

Added `balcony: front, oak` to the step 10 house: its upper floor
carried out over the patio, an oak fence round the edge, and a door onto
it above the front door. Nothing else on the house changes.

A balcony without a patio: posts down to the ground, or an error? Mason
says "a balcony stands over the patio: add 'patio: front'". Posts would
be a second thing for one line to build (and a second block to name),
and a patio under a balcony is what the step asked for. A balcony on a
one-storey house says "add 'storeys: 2'". The balcony takes the
patio's depth; there is no `3 deep` on its line, so the two can't
disagree. The fence's wood follows the balcony's block, so there is no
fence block to name either.

### Refinement after step 15

Reread all seventeen files as a reader on a phone would. No step file
needed a change; every file still compiles to exactly the same blocks
as before the refinement.

| Before | After | Why |
|---|---|---|
| `deck:`: unknown word | the same as `patio:` | Many readers call it a deck; this page already did. |
| `balcony: front, 3 deep, oak`? | not added | The balcony is as deep as the patio under it; a second number could only disagree. |
| `balcony: front, oak, spruce fence`? | not added | The fence follows the balcony's wood. One less block to name. |
| balcony without a patio: posts to the ground? | an error, kept from step 15 | One line builds one thing. Posts can come later as their own step if a house needs them. |
| `door:` names the balcony's door too (`door: front, balcony, oak`)? | not added | The balcony always has a door, so the line would only repeat `balcony:`. It takes the front door's block. |
| the door, patio and balcony each with their own code for "front only so far" | one | Not a language change: the compiler is a little smaller, and a door's places are kept by name (`front`, `wing front`). |

### Step 16: a back door

Added `back` as a door place, with no new word: `doors: front, back,
oak` on the step 6 house. The back door is in the middle of the back
wall, with a step down to the grass behind (a step cut up to it on a
sunk house), built by the same rule as the front step. The back windows
move out one block each to keep clear of the door, as the front windows
always have; that is the only other change from step 6.

Stairs and a back door meet in the step 10 house: the flight runs along
the back wall, right where the door would open. Rather than move the
door, the flight takes the left wall; on a house whose left wall is too
short for it, Mason says "the stairs would block the back door". The
ladder (in the back-left corner) never meets a back door.

### Step 17: a parapet on a flat roof

Added `parapet` to the `roof:` line, with no new word: `roof: flat, oak,
parapet` on the step 14 house. The walls go on up one block round the
edge, in the walls' block, and the slabs fill the inside at the same
level.

Does the parapet replace the overhang? Yes. An overhang outside a
parapet would be a ledge round the house, not eaves: it would hold rain
rather than shed it, and it would hide the parapet from below. With no
overhang the parapet sits right on the wall line, so the outside reads
as one wall that rises a block above the roof. Only a flat roof takes a
parapet; on another style Mason says "only a flat roof has a parapet".

The corner posts stop at the walls' old top rather than running up
through the parapet: the parapet is "a one-block wall of the walls'
block", and one block for the whole ring is simplest to read and build.

### Step 18: a roof over the patio

Added `roofed` to the `patio:` line, with no new word: `patio: front, 3
deep, oak, roofed` on the step 9 house. A lean-to of oak stairs and
slabs covers the whole patio, sloping down away from the house, on an
oak fence post at each outer corner. The step 9 house reads more clearly
than a one-storey one: on one storey the patio roof joins the main
roof's eaves and is hard to tell apart.

Three choices, each to keep the line short:

| Choice | Why |
|---|---|
| the roof's block is the patio's wood, made into stairs and slabs | `roofed` alone says enough; `patio: front, oak, spruce roof` would be a second block on one line. |
| one block up for every two out, as a shed roof climbs | At one for one, a 3-deep patio on a one-storey house would leave 1 block of headroom at the edge. At one for two it leaves 2 there and 4 on step 9. |
| the top row at the eaves (one storey) or under the upper windows | Both are found from the house, so the line needs no height. |

A roofed patio with a balcony says "a roofed patio can't have a balcony
over it": the balcony is already a roof over the patio, and the two
would fight over the same blocks.

### Refinement after step 18

Reread all twenty files as a reader on a phone would. Two step files
changed, in wording only: step 13 now says `doors: front and wing front,
oak` and step 16 `doors: front and back, oak`. Every file, those two
included, still compiles to exactly the same blocks as before the
refinement.

| Before | After | Why |
|---|---|---|
| `doors: front, back, oak`: three parts that look alike | `doors: front and back, oak` | `and` now separates parts like a comma, anywhere (`at: 4 from left and 5 from front`). The two places read as one phrase and the block as another, the way it would be said aloud. Commas still work. |
| `patio: front, 3 deep, oak, roofed` or a `patio roof:` word? | `roofed` kept | `patio roof:` would be a two-word word, the start of a second set of words for the patio. `covered` and `with a roof` also work. |
| `roof: flat, oak, parapet` or `parapet: stone bricks`? | `parapet` kept on the roof line | A parapet only exists on a flat roof, and its block is the walls'; a word of its own would need a rule for when it is ignored. `with a parapet` also works. |
| `patio: ..., roofed` with a `balcony:` | an error, kept from step 18 | Both are a roof over the patio. |
| a back-only door with a patio: the side view cut at x = 0 | the cut goes through the middle of the box | Not a language change: the door's own x, y, z (a copy of the front door's place) are gone; each door is kept only by place. |
| the roof and patio lines each picked out their extra word (`parapet`, `roofed`) their own way | one shared helper | Not a language change: the compiler is a little smaller. |

### Step 19: a side door

Added `left` and `right` as door places, with no new word: `doors: front
and left, oak` on the step 6 house. The door stands in the middle of the
left wall with its own step down to the grass, built by the same rule as
the back door's. The iso view looks from the door's side, and a new
elevation shows that side flat on.

The left wall of a 5-deep box is 3 blocks between its corners; the door
and the block either side of it take all three, so that wall's two
windows go. Rather than squeeze them in or add a rule for it, the
existing rule ("windows keep clear of a door and the block either side")
decides, and the label says "none beside the door".

Stairs had one special case (a back door pushes them to the left wall).
It is now one rule for every door: the flight never covers the block
just inside a door. No step file changes because of it; on a house much
wider than its storey is tall, a back door no longer moves the flight
when the flight doesn't reach the middle of the back wall.

### Step 20: a balcony on posts

Added `on posts` to the `balcony:` line, with no new word: `balcony:
front, oak, on posts` on the step 8 house, which has no patio. The upper
floor runs out 3 blocks over the grass, with the same fence and door as
the step 15 balcony, on an oak fence post at each outer corner, from the
ground to the balcony floor. The balcony over a patio (step 15) builds
exactly as before.

Three choices, each to keep the line short:

| Choice | Why |
|---|---|
| 3 blocks out, with no depth on the line | A patio's default depth, so a balcony on posts matches one over a patio. A depth word would only be needed here, and could disagree with a patio's. |
| the posts are the balcony's wood, as a fence | The fence round the edge is already that; no second block to name. |
| `on posts` with a patio puts the posts on the deck | One meaning for the words wherever they appear. Without either, Mason says "a balcony stands over the patio or on posts". |

### Refinement after step 20

Reread all twenty-two files as a reader on a phone would. No step file
needed a change; every file still compiles to exactly the same blocks
as before the refinement.

| Before | After | Why |
|---|---|---|
| `doors: front and left wall`: "there is no door of 'left wall'" | the same as `doors: front and left` | With four walls to choose from, a reader will often say "the left wall" or "the left side". A place may now end in `wall` or `side` (or, for a chimney, `corner`) and start with `the`, on the `door:`, `chimney:`, `patio:` and `balcony:` lines. Block names keep their own words, so `corners: cobblestone wall` is still the cobblestone wall block. |
| `balcony: front, oak` with no patio: build it on posts without being told? | `on posts` kept, and the error names it | The line then says what is built; a reader can't mistake a balcony on posts for one over a patio that was left out. The message is "a balcony stands over the patio or on posts: add 'patio: front' or write 'balcony: front, on posts'". |
| `balcony: front, 2 deep, oak, on posts`? | not added | See step 20: 3 out, like a patio. |
| `door: left` with the wing on the left | an error, kept from step 19 | "the left wall is shared with the wing: put the door on the right". The opening into the wing is already there. |
| a left wall with no room for windows beside its door: move the door off centre? | kept: the door in the middle, no windows | One rule for every door ("the middle of its wall") and one for every window ("clear of a door and the block either side"). The label says "none beside the door". |
| doors in the front, back and wing front, each with its own code for where it goes and where its step runs | one rule for every wall | Not a language change (step 19): a door's place is the middle of its wall, its step runs out from it, and the windows and stairs keep clear of every door the same way. |

### Step 21: walls upstairs

Added `upstairs` to the `walls:` line, with no new word: `walls: stone
bricks, spruce upstairs` on the step 8 house. The ground storey stays
stone; the upper storey is spruce planks, standing on a beam of oak logs
(the corners' block) where the floor between them meets the outside
wall. With the oak log corner posts that is a simple timber frame: no
studs or braces, flat planks between.

How per-storey walls fit "each word once" was the question. The
candidates:

| Wording | Kept? | Why |
|---|---|---|
| `walls: stone bricks, spruce upstairs` | yes | The walls stay one word on one line, and the line says what they are, bottom and top. `upstairs` marks a part the way `roofed` or `on posts` does elsewhere. Read aloud, it is how one would say it. |
| `upstairs: spruce planks` | no | A new word that names a place, not a part: upstairs could mean the walls, the floor or the windows. It would also be the first word that changes another word's meaning (`walls:`). |
| `storey 2: spruce planks` | no | A word with a number in it is the start of `storey 3:`, `storey 1:` and the twins the rules forbid; and it says no more than `upstairs` on a two-storey house. |
| `upper walls: spruce planks` | no | A two-word twin of `walls:`, like the `patio roof:` turned down after step 18. |

Two smaller choices: the beam is the corners' block, so there is no
second frame block to name (with no `corners:` line it is the walls'
block, a plain band); and `upstairs` means every storey above the
ground, so a third storey needs nothing more.

### Refinement after step 21

Reread all twenty-three files as a reader on a phone would. No step file
needed a change; every file still compiles to exactly the same blocks.

| Before | After | Why |
|---|---|---|
| `upstairs: spruce planks`: "unknown word 'upstairs'" and the list of every word | "the walls upstairs go on the walls line, like 'walls: stone bricks, spruce upstairs'" | It is the first thing a reader will try, so the message now says where it goes. `beam: oak logs` likewise says the beam is the corners' block. |
| `walls: stone bricks, spruce` (no `upstairs`) | an error, kept: "'spruce' is extra: write it like 'walls: stone bricks, spruce upstairs'" | Two blocks with nothing to say which is where would be a guess. |
| the beam: its own block on the walls line (`walls: stone bricks, spruce upstairs, oak log beam`)? | not added | The corners' block already says what the frame is made of; a third block on one line would be hard to read. |
| `upstairs` on other lines (`windows: 1 per wall upstairs`)? | not added yet | Nothing needs it so far. If a later step does, `upstairs` will mean the same there: every storey above the ground. |

### Step 22: a jetty

Added `jetty: 1 block at the front` to the step 21 house: the timber
upper storey sticks out one block over the stone front wall, as the
tavern's does. The floor between them runs out under the jettied wall,
so the oak log beam shows on its underside; the side cut shows it.
`jetty: front and sides` puts it out at both sides too; the back stays
flush, as on the tavern.

The jetty is built by one rule: above the ground storey the box is a
block deeper (and wider with `sides`), and everything above, the
windows and roof included, follows from that box. On this house the
roof is one block deeper too, with its ridge at the same height.

| Choice | Why |
|---|---|
| `jetty:` as its own word, not `storeys: 2, jettied` | The jetty says where and how far; on the storeys line it would be a second fact. |
| `1 block` may be left out | Most jetties are one block; `jetty: front` is enough. |
| an error with a wing, a balcony or a roofed patio | Each of those meets the front wall at the upper floor, where the jetty now is. A balcony would be the jetty's floor running on out, and a patio roof would butt into the beam. Leaving them out keeps the rule to one line; a later step can join them if a house needs it. A plain patio is fine: the jetty overhangs its back row. |
| with `sides`, an error with a chimney | The chimney stands against the side wall at the ground, and the upper storey would run into it. |

### Refinement after step 22

Reread all twenty-four files as a reader on a phone would. No step file
needed a change; every file still compiles to exactly the same blocks.

| Before | After | Why |
|---|---|---|
| `jetty:` only | also `overhang:` | "Jetty" is the builder's word; a reader who doesn't know it will say overhang. |
| `jetty: 1 block at the front` or `jetty: front` in the step file? | `1 block at the front` kept | The file then says how far, which the side cut shows; `jetty: front` still works. |
| four different messages for what a jetty can't go with | one: "a jettied house can't have a wing so far: leave out one or the other" (or a balcony, a roofed patio, a chimney with `sides`) | Not a language change: one rule in the compiler and one shape of message. |
| a jetty with a chimney at the front corner | allowed, kept | With the jetty only at the front, the chimney beside the side wall is clear of the upper storey. |

### Step 23: a cellar

Added `cellar: 3 tall` to the step 22 house, as the tavern has: a
storey under the ground floor, its walls the stone of the ground storey,
with no windows, and a ladder down in the back-right corner. Only what
is under the ground floor changes; the house above is exactly step 22's.

| Choice | Why |
|---|---|
| `cellar: 3 tall`, not `storeys: 2 and a cellar` | `storeys:` counts the storeys above the ground and stays one number; the cellar has its own height, which the storeys line could not hold. `tall` means headroom, as on the `box:` line. |
| a ladder, not the stairs carried on down | On a 7 x 5 house the inside walls are 5 and 3 blocks long; the flight up takes the back wall, and a 3-tall flight down needs 4 blocks along another wall clear of it and the door. A ladder always fits. The back-right corner is never under a stair (the top of a flight is the floor above), so there is one place for it and no line to choose it. |
| sunk and a cellar together: an error | Both lower something into the ground: `sunk:` lowers the ground floor itself, `cellar:` adds a storey under it. Together a reader could not tell which floor is which. |
| the ground floor stays the floor's block, not planks | It changes nothing above the ground, so the cellar step adds only what is under it. |

### Refinement after step 23

Reread all twenty-five files as a reader on a phone would. No step file
needed a change; every file still compiles to exactly the same blocks.

| Before | After | Why |
|---|---|---|
| `cellar:` only | also `basement:` | The other common name for it. |
| `storeys: 2 and a cellar`: "storeys should be how many storeys" | "the cellar goes on a line of its own, like 'cellar: 3 tall'" | The first thing a reader may try; the message now says where it goes. |
| `cellar: 3 tall` or `cellar: 3 deep`? | `tall` kept | `deep` already means front to back on the `box:`, `wing:` and `patio:` lines; a cellar's height is headroom, like a storey's. `cellar: 3` also works. |
| sunk and cellar: let both through, the cellar under the sunk floor? | the error kept | See step 23. A later step can allow it if a house needs a sunk floor over a cellar. |
| `cellar:` under the wing too? | not added | The tavern's cellar is under the stone storey only; one box is the simple rule. |

### Step 24: a stone tile roof

Added nothing to the language: `roof: gable, deepslate tiles` on the
step 23 house, greymantle's roof. The roof line already turned a block
into its stairs; now every style is checked to take a stone block the
same way as a wood, and a block the game has no stairs or slabs of is
an error on the roof's line instead of a roof with stairs on the ridge.

| Choice | Why |
|---|---|
| a roof needs both stairs and slabs, whatever the style | One rule to remember. Only some roofs use slabs (an odd span, a shed, a flat roof), so a rule per style would make the same block work on one house and fail on the next. The message says which is missing: "there are no slabs of 'stone'". |
| `deepslate tiles`, not `deepslate tile stairs` | The block as it is named, like `oak`; the stairs and slabs follow. Both spellings work. |
| calcite upstairs, in the new file only | Against oak logs, spruce planks are nearly the same brown; white calcite makes the timber frame read at a glance, as on greymantle's pale cottage. Step 21 to 23 keep spruce. |

### Refinement after step 24

Reread all twenty-six files as a reader on a phone would. No step file
needed a change; every file still compiles to exactly the same blocks.

| Before | After | Why |
|---|---|---|
| `roof: gable, stone`: "there are no slabs of 'stone'" | the same, then "Did you mean 'stone brick'?" | The message now names the nearest block the game has both stairs and slabs of, so a reader can fix the line without a list. |
| `roof: gable, slate` (the word greymantle's notes use)? | not added | Blocks are written the way the game names them; one name per block keeps the list a reader must know short. |
| calcite upstairs in steps 21 to 23 too? | not changed | Those files show the step they added; step 24 shows the paler wall. |
| the cut views' "Ground" and "Floor" leaders crossed on a raised house with a cellar | the ground's label moved to the left, at the grass's top edge, and the cellar's two labels aim at whole blocks in order | Not a language change: the pictures read cleanly. |

### Step 25: a base course

Added `at the foot` to the `walls:` line, with no new word: `walls: stone
bricks, cobblestone at the foot, calcite upstairs` on the step 24 house.
The ground storey's bottom row of wall is cobblestone, greymantle's
base course.

| Wording | Kept? | Why |
|---|---|---|
| `walls: stone bricks, cobblestone at the foot, calcite upstairs` | yes | The walls stay one word; the line reads bottom, middle and top, the way one would say it. `at the foot` marks a part like `upstairs`. |
| `footing: cobblestone` or `base: cobblestone` | no | A second word for part of the walls. `base` also sounds like the plinth. Both now point to the walls line (`PART_OF`). |
| make `raised:` the base course (no plinth, just a cobblestone row) | no | They are two facts: `raised:` lifts the floor and puts a step at the door; the foot only changes a row of wall. Greymantle has both: the hen house is raised on stilts and has a cobble base course. On a raised house they stack. |

The step 21 refinement turned down a third block on the walls line (for
the beam). That block named a different part (the frame, which the
corners line already names); the foot is the walls themselves, so it
belongs here, and the line still reads as one sentence.

Two smaller choices: the band runs under the corner posts (one block for
the whole ring, like the parapet), and it is one row high (greymantle's
base courses are one row; a height on the line can come later).

### Refinement after step 25

Reread all twenty-seven files as a reader on a phone would. No step file
needed a change; every file still compiles to exactly the same blocks.

| Before | After | Why |
|---|---|---|
| a sunk box's foot was its bottom row, under the grass, where no one sees it | the foot is the lowest row that shows: on a sunk box, the one at the grass | A base course is there to be seen at the ground; the line means the same on every house. |
| `base course: cobblestone`: "unknown word" and the list of every word | "the foot of the walls goes on the walls line, like 'walls: stone bricks, cobblestone at the foot'" (also for `base:`, `foot:` and `footing:`) | The first words a reader may try. |
| `at the foot` only | also `at the bottom` and `at the base` | Plain synonyms on a phone. |
| `cobblestone foot` (no `at the`)? | not added | `at the foot` reads as a place, like `upstairs`; `cobblestone foot` would look like a block name. |
| the long walls line shrank the house in the picture | the iso and front views widen with their label columns | Not a language change: the pictures keep the house a readable size. |

### Step 26: a side chimney with a hearth

Added walls as chimney places and `with a hearth`, with no new word:
`chimney: left, stone bricks, with a hearth` on the step 25 house. The
brick chimney at the back corner is gone (`chimney:` is said once); a
stone one stands in the middle of the left wall, through the gable's
overhang, with a campfire in the wall in front of it. Stone, not bricks,
because greymantle's chimneys are stone.

| Choice | Why |
|---|---|
| `chimney: left` for the middle of a wall, `chimney: back right` for a corner | A door already says `left` for the middle of the left wall; a chimney now reads the same way. Corners keep their two words, so every earlier file builds as before. |
| `with a hearth` on the chimney line, not `hearth: left` | A hearth is the bottom of a chimney; a word of its own would be a second line about one thing, and could disagree with the chimney's place. `with a fireplace` also works. |
| the chimney against the outside of the wall, the fire in the wall | The simplest build that reads as a fireplace: one block of wall becomes the fire, with stone behind it and above it. A chimney breast inside the room (greymantle's tavern) would take floor space and need a rule for what it pushes aside. |
| a campfire for the fire | One block, already drawn with a small flame and a soft glow. Netherrack and fire would be two blocks and a brighter glow. |
| windows and stairs keep clear as for a door | The same rule as a door ("clear of it and the block either side"; stairs never in front of it), so there is nothing new to learn. |
| a hearth only with a chimney in the middle of a wall | At a corner the wall block in front of the chimney is the corner post. Mason says "a hearth is in the middle of a wall". |
| a front chimney with a jetty, a door in the chimney's wall: errors | The jetty would run into it; the door and chimney want the same block. |

### Refinement after step 26

Reread all twenty-eight files as a reader on a phone would. No step file
needed a change; every file still compiles to exactly the same blocks.

| Before | After | Why |
|---|---|---|
| `hearth: left`: "unknown word" and the list of every word | "the hearth goes on the chimney line, like 'chimney: left, stone bricks, with a hearth'" (also for `fireplace:`) | The first thing a reader may try. |
| `chimney: left side`, `chimney: right back` | the same as `left` and `back right` | A chimney's place now reads exactly like a door's (`wall` or `side` may follow), and a corner's two words come in either order. |
| a side chimney without `with a hearth`: build the hearth anyway? | not added | The line says what is built; a chimney may serve a stove or nothing yet. |
| `chimney: left, with a hearth, 2 wide`? | not added | One block wide, like every chimney so far; greymantle's 2-wide stacks can come later if a house needs one. |
| a chimney kept its corner as two yes/no facts and its wall as a third | one place, a wall or a corner | Not a language change: the compiler reads and keeps a chimney's place the way it keeps a door's. |
| the plan's chimney label crossed the box's | from above, a chimney on the left is labelled on the left, and the plan widens with its labels like the iso and front views | Not a language change. |

Open: on a box only 3 deep, the ladder up (inside the back-left corner)
stands in front of a hearth in the middle of the left wall. No step file
has a box that shallow; a later step can move the ladder or say so.

### Step 27: a steep roof

*Since [step 137](#step-137-a-roofs-pitch) this is `pitch steep`; `steep` is an error naming it.*

Added `steep` to the roof line, with no new word: `roof: gable,
deepslate tiles, steep` on the step 26 house. The ridge goes from y = 12
to y = 15 and the chimney rises with it, greymantle's tall slate gable.

| Choice | Why |
|---|---|
| `steep` | One plain word a reader on a phone would say. `pitch: steep` would be a second line about the roof; `2 up for each 1 in` reads like a sum. Mason says the numbers in the picture's label instead. `steeply pitched` also works. |
| two up for each block in, a full block under each stair | Greymantle's steep gables climb two rows per step. A stair on a full block keeps the slope solid and the tiles' outline crisp; an upside-down stair under each would add a shape to learn. |
| one rule for every sloping style: twice as fast | A shed (one for every two) becomes one for one, all stairs; a hip's sloping ends climb like its sides. A flat roof doesn't slope: `roof: flat, oak, steep` is an error. |
| the overhang stays one block all round | The overhang row is a single stair at the walls' top, as before; greymantle's steep gables keep a one-block eave and verge. |

Every earlier file still compiles to exactly the same blocks.

### Refinement after step 27

Reread all twenty-nine files as a reader on a phone would. No step file
needed a change; every file still compiles to exactly the same blocks.

| Before | After | Why |
|---|---|---|
| `roof: steep gable, oak`: "'steep gable' is extra" | the same as `roof: gable, oak, steep` | It is how one says it aloud. The step file keeps `steep` as a part of its own, like `parapet`, so it reads as one more fact on the line. |
| `pitch: steep` as a word of its own? | not added | A second line about the roof, which could disagree with the first. |
| `steep` on the patio's roof? | not added | A lean-to over a deck stays low so the upper windows show above it; steep would push it up into them. |
| a shed's slab rows were a rule of their own ("every other row, unless steep") | a row is slabs when the next row in is at the same height | Not a language change: one rule covers a shed, a steep shed and every other style, and the compiler is shorter for it. |

### Step 28: trim round doors and windows

Added `trim:`, a new word: `trim: deepslate bricks` on the step 27
house, greymantle's accent block. Every opening gets a dark lintel, and
every window a sill, on the stone ground storey and the calcite upstairs
alike.

| Wording | Kept? | Why |
|---|---|---|
| `trim: deepslate bricks` | yes | A fact about every opening on every wall, so it is not part of the door's or the windows' line: on both, the two lines would have to agree. One word, one block. |
| `door: front, oak, with deepslate trim` and the same on `windows:` | no | Two places for one fact, and a hearth would need a third. |
| `lintels:` / `sills:` | no | Two words for one block; both now point to `trim:` (`PART_OF`). |

| Choice | Why |
|---|---|
| a lintel over and a sill under, nothing beside | It reads as a frame from a distance and can never collide: openings are spread along a wall, so a ring round each would run into corner posts, the next window and the door's neighbours. Greymantle's door lintels and window sills are the same idea. |
| trim takes the place of wall only | One rule decides every awkward case (a window in the top row, under the beam, next to the roof) without a list of exceptions. |
| on timber and calcite walls upstairs too | The rule is about openings, not walls; dark lintels on pale calcite read like the timber frame. A house that wants none upstairs leaves out `trim:` (a per-storey trim can come later). |
| the sill may sit in the foot | The base course is wall; a dark sill in the cobblestone row reads as the window's, and the band still shows between windows. |
| `trim:` with no door, windows or hearth: an error | A line that builds nothing would leave a reader puzzled; Mason says "there is nothing to trim". |

Every earlier file still compiles to exactly the same blocks.

### Refinement after step 28

Reread all thirty files as a reader on a phone would. No step file
needed a change; every file still compiles to exactly the same blocks.

| Before | After | Why |
|---|---|---|
| a word that points to its line (`hearth:`, `foot:`, `lintel:`) had to be listed singular and plural | singular and plural both point to its line, as for every other word | The rule a reader already knows ("singular or plural both work") now holds everywhere; the compiler lists each such word once. |
| `trim: deepslate bricks, chiseled stone bricks over the door`? | not added | Greymantle puts a chiseled lintel over its doors, but two blocks on the trim line is a second rule to learn; one block reads well enough. It can come back as a modifier if a house needs it. |
| `surrounds:` (greymantle's notes) for `trim:`? | not added | A surround goes round the sides too, which Mason's trim never does; the word would promise something it doesn't build. |
| the hearth picture said "Wall over the fire" over a lintel | "Lintel over the fire: deepslate bricks" when trimmed | Not a language change: the label names what is there. |

### Step 29: weathered walls

Added `weathered` to the walls line, with no new word: `walls: stone
bricks, cobblestone at the foot, calcite upstairs, weathered` on the
step 28 house. The stone ground storey and the cellar get cracked and
mossy bricks, the cobblestone foot a little moss, greymantle's worn
body mix; the calcite upstairs stays clean.

| Wording | Kept? | Why |
|---|---|---|
| `walls: stone bricks, weathered` | yes | Weathering is how the walls look, so it marks the walls line like `upstairs` and `at the foot`. One word says it. |
| `weathering: 18% cracked, 12% mossy` | no | A second line about the walls, and numbers a reader must invent. `weathering:` now points to the walls line. |
| a `seed:` to choose the pattern | no | The pattern is fixed by position: a file always builds the same house, and nothing new to learn. |

| Choice | Why |
|---|---|
| about 70 / 18 / 12 | Greymantle's body mix for stone bricks, from its material list. |
| blocks without kinds stay as they are; an error only when nothing on the line can weather | `weathered` reads as a fact about the whole wall; the pale calcite above a worn stone storey is what one would expect. A line where it does nothing at all is most likely a mistake. |
| the edge of the house only | Floors default to the walls' block; a mossy floor indoors would be odd, and a stone chimney has its own line. |
| mossy cobblestone added to the library | The cobblestone foot is greymantle's base course; without its mossy kind half the walls line would never weather. It is a generic block, in its own commit. |

Every earlier file still compiles to exactly the same blocks.

### Refinement after step 29

Reread all thirty-one files as a reader on a phone would. No step file
needed a change; every file still compiles to exactly the same blocks.

| Before | After | Why |
|---|---|---|
| `walls: weathered stone bricks`: "there is no block called 'weathered stone bricks'" | the same as `walls: stone bricks, weathered` | How one says it. |
| `roof: steep gable` worked by a rule of its own for `steep` (refinement after step 27) | one rule for every word that marks a line: a part of its own, or in front of another part (`roofed`, `on posts`, `with a hearth` too) | One rule to learn instead of a special case per word; the step 27 special case is gone from the compiler. |
| `walls: stone bricks, weathered, 30%`? | not added | The mix is greymantle's; a number on the line is a second thing to get right. A heavier or lighter mix can come later as a word (`walls: stone bricks, very weathered`) if a ruin needs one. |
| weather the chimney and plinth too? | not changed | `weathered` is on the walls line, so it weathers the walls; a chimney or plinth that wants it can say so on its own line in a later step. |
| the rear view: only for a chimney at the back, a shed roof, a wing or a back door | also for weathered walls, from the side away from a chimney in a side wall, sized to its labels | Not a language change: the back and right walls show the most stone. |

### Step 30: taller windows

Added a height to the windows line, with no new word: `windows: 2 per
wall, glass panes, 2 tall` on the step 29 house. Every window is two
blocks high, on both storeys; the lintels move up over the new top row.

| Wording | Kept? | Why |
|---|---|---|
| `windows: 2 per wall, glass panes, 2 tall` | yes | The same `tall` as the box's and the cellar's line: how many blocks high. `2 high` also works. |
| `windows: 2 per wall, tall windows` | no | It doesn't say how tall, and a third size would need a third word. |
| `window height: 2` | no | A second line about the windows. |

| Choice | Why |
|---|---|
| the bottom stays one block above the floor; the window grows upward | The sill row under each window is what makes it read as a window and not a door. Lining the tops up with the door's would push a 2-tall window down to the floor. So a 2-tall window's top is one block above the door's, and its lintel one above the door's lintel; greymantle's tall windows sit the same way. |
| at most one block less tall than the storey | A window as tall as the storey would have no row of wall under it. On a 4-tall storey a window can be 3 tall: its top in the wall's top row and no lintel (the trim rule already leaves anything that isn't wall). |
| a stair beside any row of the window keeps it as wall | The rule for one-block windows, applied to every row. |

Every earlier file still compiles to exactly the same blocks.

### Refinement after step 30

Reread all thirty-two files as a reader on a phone would. No step file
needed a change; every file still compiles to exactly the same blocks.

| Before | After | Why |
|---|---|---|
| `windows: 2 per wall, 2 wide`: "there is no block called '2 wide'" | "a window is one block wide; say how tall, like 'windows: 2 per wall, glass panes, 2 tall'" | The first other size a reader may try. |
| `windows: 2 per wall, tall` or `0 tall`: "there is no block called 'tall'. Did you mean 'allium'?" | "how tall, in blocks? ..." | Says what is missing. |
| `windows: 2 per wall, 2 tall, 3 tall`: "no block called '3 tall'" | "'3 tall' is extra: say how tall once" | The same message as any other part given twice. |
| `windows: 2 per wall, 2 wide, 2 tall` for wider windows? | not added | One block wide keeps the spacing rule (a window and the block either side of a door) simple; wide windows can come as their own step if greymantle needs them. |
| tall windows only on the ground storey? | not added | The windows are the same on every storey, one above the other; a per-storey window line would be a second rule. |

### Step 31: a double front door

Added a width to the door line, with no new word: `door: front, dark
oak, 2 wide` on the step 30 house. A pair of dark oak doors stands at x
= 6 and 7, with a step under each and a lintel over each; the front
windows next to it give way, so each storey's front keeps one window, at
x = 9.

| Wording | Kept? | Why |
|---|---|---|
| `door: front, dark oak, 2 wide` | yes | The same `wide` as the box's line; a reader counts the doors. |
| `door: front, dark oak, double` | no | Reads well, but it is a second way to say a size; `2 wide` also tells a reader how much wall it takes. |
| `doors: front, dark oak` meaning a pair | no | `doors:` already means more than one place (`doors: front and back`). |

| Choice | Why |
|---|---|
| on an odd wall, the middle block and the one to its left | A pair can't be centred on a 7-wide wall. Mason keeps the rule it has for one door on an even wall (the lower block of a tie), rather than refusing: the house still builds, and an 8-wide box centres it. This house shows the cost: the front is lopsided, one window on the right. |
| `2 wide` applies to every door on the line | One line, one size; a house wanting a wide front door and a narrow back door can come later as `front 2 wide`. |
| at most 2 wide | The game's double door is a pair; a wider opening would be a gate, not a door. |
| the balcony's door stays single | It is the upper storey's door, not the front door; one block over the middle reads fine above a pair. |
| the same block for both | One block on the line. |

Every earlier file still compiles to exactly the same blocks.

### Refinement after step 31

Reread all thirty-three files as a reader on a phone would. No step
file needed a change; every file still compiles to exactly the same
blocks.

| Before | After | Why |
|---|---|---|
| `door: front, oak, double` (or `double doors`, `pair`): "there is no door of 'double'" | "for a pair of doors, say how wide, like 'door: front, oak, 2 wide'" | The words most readers will try first now lead to the one way to say it, without a second spelling to learn. |
| `door: front, 3 tall`: "there is no door of '3 tall'" | "a door is always 2 high: leave out the height" | Windows now take a height, so a reader may try one on a door. |
| `door: front, 2 wide, 2 wide`: "there is no door of '2 wide'" | "'2 wide' is extra: say how wide once" | The same message as any other part given twice. |
| `door: front 2 wide and back`? | not added | Each door its own width means a size inside a place; it can come when a house needs it. |
| windows spread round a pair on an odd wall? | not changed | The lopsided front is the honest result of a pair on a 7-wide wall, and the docs say an 8-wide box centres it; a special spacing rule for that case would be one more thing to learn. |

### Step 32: a gable at the front

Added the ridge's direction to the roof line, with no new word: `roof:
gable, deepslate tiles, steep, ridge front to back` on the step 31
house. The steep slate gable now faces the front over the jetty, the
ridge at y = 17, and the chimney rises with it to y = 19.

| Wording | Kept? | Why |
|---|---|---|
| `ridge front to back` (and `ridge side to side`) | yes | Says what a builder looks at: the top line of the roof and which way it runs. It names both ends, so it can't be read the wrong way round, and it works for a hip roof's ridge too. |
| `gable at the front` | no | Puts `gable` twice on the line (`roof: gable, ..., gable at the front`), and on a hip roof there is no gable to put anywhere. |
| `gables at the sides` | no | The same twin word, and it names the default, which a file rarely needs to say. |
| `facing the front` | no | A roof's "facing" could mean its slope or its gable; readers split on it. |

| Choice | Why |
|---|---|
| left out: along the longer side, as before | Every earlier file builds the same. |
| `ridge side to side` too | A deep box (5 wide, 9 deep) would otherwise always get its gable at the front; this keeps it across. |
| gable and hip only | A shed roof has no ridge (it is high at the back) and a flat roof has none: Mason says so. |
| a wing's roof still runs out from the box | The ridge line is about the box; a turned wing roof can come when a house needs it. |
| the gable ends are the walls' block, upstairs block when there is one | The same rule as the side gables. |

Every earlier file still compiles to exactly the same blocks.

### Refinement after step 32

Reread all thirty-four files as a reader on a phone would. No step file
needed a change; every file still compiles to exactly the same blocks.

| Before | After | Why |
|---|---|---|
| `ridge: front to back` on a line of its own: "unknown word 'ridge'" and every word | "the ridge goes on the roof line, like 'roof: gable, oak, ridge front to back'" | The ridge is part of the roof, like the hearth is part of the chimney. |
| `roof: gable, ridge north to south`: "there is no block called 'ridge north to south'" | "say which way the ridge runs: 'ridge front to back' or 'ridge side to side'" | Mason has no compass; the two ways it knows are named. |
| `ridge front-to-back` | the same as `ridge front to back` | How many people type it. |
| `ridge front to back` on the wing too? | not added | The wing's ridge always runs out from the box, so it meets the box's roof; turning it needs a rule for where the two roofs meet. |

### Step 33: fewer windows upstairs

Added a number marked `upstairs` to the windows line, with no new word:
`windows: 2 per wall, glass panes, 2 tall, 1 per wall upstairs` on the
step 32 house. The ground storey keeps its windows; each upper wall gets
one window in its middle, 2 tall like the ones below, the front one
centred under the gable at x = 7.

| Wording | Kept? | Why |
|---|---|---|
| `1 per wall upstairs` on the windows line | yes | The same `upstairs` mark as the walls line (`calcite upstairs`): one rule for any part that is different above the ground storey. |
| `windows upstairs: 1 per wall` | no | A second line about the windows, and a word with a space in it. |
| `1 per wall on the upper storey` | no | Longer, and a third name for upstairs. |

| Choice | Why |
|---|---|
| a part not marked `upstairs` is for every storey | So `2 tall` needs saying once; `1 tall upstairs` changes it above. |
| upstairs windows of their own spread over their own wall | Kept clear of the door below, the one front window upstairs would be pushed to the corner (x = 9, as in step 32); a window upstairs is not beside that door. They still keep clear of a balcony door, and of a chimney in the wall's middle, which stands in front of the wall on every storey. |
| only the number and height change upstairs | A different glass upstairs can come when a house needs it. |

Every earlier file still compiles to exactly the same blocks.

### Refinement after step 33

Reread all thirty-five files as a reader on a phone would. No step file
needed a change; every file still compiles to exactly the same blocks.

| Before | After | Why |
|---|---|---|
| `windows: 2 windows per wall`: "how many?" | the same as `2 per wall` (`1 window per wall upstairs` too) | How many people say it; the word is already the line's. |
| `windows: 2 per wall, upstairs: 1 per wall`: "no block called 'upstairs: 1 per wall'" | the same as `1 per wall upstairs` | A colon inside a line reads naturally after a word. |
| `1 per wall downstairs` (or `on the ground floor`): "no block called ..." | "what isn't marked 'upstairs' is for the ground storey" | One mark, not two: the plain part is the ground storey. |
| `windows: 2 per wall upstairs` alone: "how many?" | "how many on the ground storey?" | Says which number is missing. |
| `1 per wall above` or `on the upper storey`? | not added | A second and third name for `upstairs`. |

### Step 34: a lower wing

Added a storey count to the wing line, with no new word: `wing: left,
5 wide, 3 deep, 1 storey` on the step 21 house (on the left, as its
chimney is at the back right). The wing is one storey high, its oak
gable's ridge at y = 6, against the house's left wall; both upper
windows in that wall, at y = 7, stay above it.

| Wording | Kept? | Why |
|---|---|---|
| `wing: left, 5 wide, 3 deep, 1 storey` | yes | The same count as the `storeys:` line, on the line of the part it is about. |
| `wing: ..., lower` or `single-storey` | no | Doesn't say how much lower, and a third storey would need another word. |
| `wing: ..., 4 tall` | no | `tall` is one storey's height; a wing of another storey height would need its own floors. |

| Choice | Why |
|---|---|
| left out: as many storeys as the box | Every earlier file builds the same. |
| fewer, not more, than the box | A wing taller than the house would need a rule for where the house's roof meets its wall. |
| windows behind the wing's roof are left as wall | The roof is outside the wall, so glass there would look at the underside of the roof. A window above it stays, as in this file. |
| a front jetty and a wing now go together | The jetty is at the front, the wing at the side, so they never meet; only `jetty: front and sides` still can't have a wing. |

Every earlier file still compiles to exactly the same blocks.

### Refinement after step 34

Reread all thirty-six files as a reader on a phone would. No step file
needed a change; every file still compiles to exactly the same blocks.

| Before | After | Why |
|---|---|---|
| `wing: ..., 1-storey` | the same as `1 storey` | How many people type it. |
| `wing: ..., one storey`, `single storey`, `lower` or `1 floor`: "'lower' is not a size" | "for a lower wing, say how many storeys, like 'wing: right, 5 wide, 3 deep, 1 storey'" | The words a reader tries first lead to the one way to say it. |
| `wing: ..., 3 tall`: "a wing is as tall as the box" | "a wing's storeys are as tall as the box's; for a lower wing, say how many storeys" | It is now true only per storey, and says what to write instead. |
| numbers as words (`one storey`) everywhere? | not added | Every line takes digits; one way to write a number. |
| a wing on the jettied side (`jetty: front and sides`)? | not changed | The upper storey would hang over the wing's roof; it needs its own rule. |

### Step 35: paired windows

Added a width to the windows line, with no new word: `windows: 2 per
wall, glass panes, 2 wide` on the step 6 house, made 9 wide and 6 deep
so the pairs fit. A pair stands either side of the door (x = 4-5 and
9-10), two pairs at the back with a block of wall between, and one pair
in the middle of each side.

| Wording | Kept? | Why |
|---|---|---|
| `2 wide` on the windows line | yes | The same `wide` as the box and the door; a reader counts the panes. |
| `paired` or `double windows` | no | A second way to say a size, as `double` was for the door. |
| `2 per wall, in pairs` | no | Reads as four windows to a wall, or two; `2 wide` can't be misread. |

| Choice | Why |
|---|---|
| one spacing rule: the panes nearest the middle of each stretch | A one-block window is the same rule with one pane, so every earlier file builds the same. |
| as many as fit with wall either side | Two pairs on a 4-block wall would touch as one 4-wide window. The same rule now holds for single windows; no earlier file had a wall where it mattered. |
| a pair is never split by a door | It would be two windows that the file didn't ask for. |
| `2 wide` is for every storey; `1 wide upstairs` narrows the ones above | The same rule as `2 tall`: what isn't marked `upstairs` is for every storey. |
| trim spans the pair | The lintel and sill go over and under each pane, so they come with no new rule. |
| at most 2 wide | Wider than a pair reads as a shop front; it can come when a house needs it. |
| one reading pass for the line's sizes | A size or count goes to the ground storey, or to upstairs when marked: one rule for `tall`, `wide` and `per wall`. |

The box line changed too (9 wide, 6 deep): on a 7-wide box a pair has no
room beside the door. Every earlier file still compiles to exactly the
same blocks.

### Refinement after step 35

Reread all thirty-seven files as a reader on a phone would. No step file
needed a change; every file still compiles to exactly the same blocks.

| Before | After | Why |
|---|---|---|
| `windows: 2 per wall, paired` (or `double windows`, `in pairs`): "there is no block called 'paired'" | "for paired windows, say how wide, like 'windows: 2 per wall, glass panes, 2 tall, 2 wide'" | The words a reader tries first lead to the one way to say it, as for a pair of doors. |
| `3 wide` windows? | not added | A pair is the game's widest window that still reads as a window. |

### Step 36: a shed on the wing

Added a mark to the roof line, with no new word: `roof: gable, oak, shed
on the wing` on the step 34 house. The wing's gable becomes a lean-to,
from y = 3 at its outer edge up to y = 6 against the house's left wall,
under the upper windows at y = 7. The wing's walls follow it: 3 tall at
the outer side, built up to y = 5 by the house.

| Wording | Kept? | Why |
|---|---|---|
| `roof: gable, oak, shed on the wing` | yes | A roof fact on the roof line, marked for the part it is about, as `calcite upstairs` is on the walls line. The block and the house's style stay said once. |
| `wing: left, 5 wide, 3 deep, 1 storey, shed roof` | no | `roof` would be written on two lines, and the wing line would hold a roof. |
| `wing: ..., shed` | no | Reads as "the wing is a shed". |
| `wing roof: shed` | no | A word with a space in it, and a second line about the roof. |

| Choice | Why |
|---|---|
| the lean-to is built as the patio's roof is | One lean-to rule: the patio's roof code now builds both. |
| its top row just under the storey above | So the upper windows stay; from the wing's eaves a 5-wide shed would climb past them. |
| the wing's walls follow the slope | A lean-to's outer wall is lower than the house's; this is what makes it read as one. |
| a wing as tall as the box: an error | There is no wall above it to lean on. |
| the wing's door and windows are unchanged | The outer wall keeps 3 blocks above the floor, room for a door and a window with its lintel. |

Every earlier file still compiles to exactly the same blocks.

### Refinement after step 36

Reread all thirty-eight files as a reader on a phone would. No step file
needed a change; every file still compiles to exactly the same blocks.

| Before | After | Why |
|---|---|---|
| `wing: ..., shed roof` (or `shed`, `gable`): "'shed roof' is not a size" | "the wing's roof goes on the roof line, like 'roof: gable, oak, shed on the wing'" | The first place a reader tries leads to the one way to say it. |
| a `wing roof:` line: "unknown word" | the same pointer to the roof line | As `ridge:` and `hearth:` lines already do. |
| `roof: shed on the wing` alone: "which roof?" | "which roof for the house? Write it like 'roof: gable, oak, shed on the wing'" | Says that the house's own roof is still needed. |
| a shed on the wing as tall as the box? | not added | It would meet the box's eaves; it can come when a house needs it. |

### Step 37: a corner tower

Added a word: `tower: front left, 3 wide, 3 storeys` on the step 21
house. The front left 3 x 3 of the house rises one storey above the
eaves, its spruce walls up to y = 14 with a window in each wall at
y = 12 (the back and right ones just clear the gable), and a small oak
hip roof on top at y = 16.

| Wording | Kept? | Why |
|---|---|---|
| `tower: front left, 3 wide, 3 storeys` | yes | A corner as the chimney line says it, `wide` as the box says it, and storeys counted from the ground as the `storeys:` and wing lines count them. |
| `tower: front left, 3 wide, 1 storey above` | no | A second way to count storeys; `above` what would also need saying. |
| `tower: front left, 3 wide, 3 deep, ...` | no | A tower is square, so one size says it. |

| Choice | Why |
|---|---|
| inside the corner, its outer walls the box's | It shares walls with the house and needs no rule for where it meets the ground, the plinth or the doors. |
| built storey by storey, as the box is | The box's storey code builds it; the tower adds only the cleared roof, its windows and its roof. |
| its roof always a hip of the house's block | One fewer thing to say; a square hip is the small pyramid towers have. |
| windows by the windows line's upstairs rule | No new words; a wall facing the house's roof keeps a window only where the roof is not in front of it. |
| errors for a corner chimney, a wing's roof and a jetty in its way | Each would need a rule for how they meet; none is needed yet. |
| trim not on the tower yet, and weathering only on its outer walls | Trim is worked out before the roof is built, and weathering goes by the box's edge; both can follow when a house needs them. |

Every earlier file still compiles to exactly the same blocks.

### Refinement after step 37

Reread all thirty-nine files as a reader on a phone would. No step file
needed a change; every file still compiles to exactly the same blocks.

| Before | After | Why |
|---|---|---|
| `tower: front left, 3 wide, 1 storey above`: "say which corner and how many storeys" | "count the tower's storeys once, from the ground, like 'tower: front left, 3 wide, 3 storeys'" | One message per mistake: the corner, the count and the size each say what is missing. |
| `tower: front left, back right, ...`: the second corner ignored | "'back right' is extra: a tower stands in one corner" | Nothing a reader writes is dropped without a word. |
| `turret:` | the same as `tower:` | The word many readers use for a small corner tower. |
| a tower in the middle of a wall, or two towers? | not added | One corner tower is what greymantle's houses need first. |

### The compiler split into one file per word

Not a language change: the compiler, one file of about 1,360 lines, is
now a folder of small files, one per word (see
[How the compiler is organised](#how-the-compiler-is-organised)). Every
step file compiles to exactly the same blocks, and every message is word
for word the same, `Words Mason knows: ...` in the same order. The word
table above now lists `wing` after `floor`, the order Mason lists the
words in.

### Theme 1: walls, corners and roof from a theme

Added a word, `theme:`, and theme files (see [Themes](#themes)), on a
new ladder of example files, `theme01_greymantle.mason.yaml` and
`theme01b_override.mason.yaml`. A theme covers the walls (with the foot and
the walls upstairs), the corners and the roof's block.

| Wording | Kept? | Why |
|---|---|---|
| a `.theme` file of Mason lines (`roof: deepslate tiles`) | yes | A theme is literally "the lines a house leaves out": nothing new to learn, and each line read by the word's own reader, with the same messages. |
| a theme in JSON or Python (as the greymantle style's roles) | no | Not editable on a phone by a non-programmer; it needs names (`wall`, `base`, `beam`) that are not Mason's words. |
| `style: greymantle` | no | "Style" already means a whole folder of builds in this repo. |
| `theme: greymantle` | yes | A look, in one word, at the top of the file. |

| Choice | Why |
|---|---|
| a theme gives blocks, never parts | A theme with a roof line must not put a roof on every house; the house says what it has, the theme what it's made of. |
| the file wins part by part | `roof: hip` keeps the theme's block and `roof: hip, oak` changes it: one rule for every line, the walls' foot and upstairs included. |
| Mason's own blocks are a theme, `plain` | The defaults are now a file a reader can open, not numbers in the code; one rule, file over theme over plain, and every older file builds the same blocks. |
| the corners and floor stay out of plain | Their defaults follow the walls (a box with no corners line has no posts); a block in plain could not say that. |
| themes in the house's folder, then `scenes/<style>/`, then the library | A style's theme stays in its folder (as CLAUDE.md asks); generic ones in the library; a file can carry its own. |
| no `weathered` in a theme yet | A flag in a theme couldn't be turned off from a file; step T2 decides. |

Every earlier file still compiles to exactly the same blocks; a test
pins each one's blocks (`tests/mason_step_blocks.json`).

### Refinement after theme 1

Reread the theme files and both examples as a reader on a phone would.
No step file needed a change; every file still compiles to exactly the
same blocks.

| Before | After | Why |
|---|---|---|
| `roof: gable, deepslate tiles` in a theme: "there is no block called 'gable, deepslate tiles'" | "a theme line says one block, like 'roof: deepslate tiles'; the rest goes in the house's own 'roof:' line" | The first thing a reader copies into a theme is a house's line; the message says what a theme holds. |
| `theme: greymantle, oak roof`: "a theme is one name" | the same, adding "a block of your own goes on its part's line, like 'roof: gable, oak'" | Points to where an override goes. |
| the labels: `walls: stone bricks ...  (from the theme)`, split in two | `walls (theme): stone bricks, cobblestone at the foot` | One short label; a line the file wrote with the theme's block says `(deepslate tiles from the theme; ...)`. |

### Theme 2: every part from a theme

A theme now sets every block a house file can name: the stairs, the
plinth (`raised: on cobblestone`), the floor, doors, patio, balcony,
windows, trim and chimney, as well as the walls, corners and roof. A new
mark on the floor line, `upstairs`, gives the floors between storeys
their own block, as the walls line does (`floor: smooth stone, spruce
upstairs`: greymantle's stone ground floor and timber floors above). A
new answer, `yes`, says a part is there in the theme's block:
`theme02_every_part.mason.yaml` names no block at all.

| Wording | Kept? | Why |
|---|---|---|
| `trim: yes`, `stairs: yes` | yes | A line whose only part is its block needs a word that says "this, in the theme's block"; `yes` is the shortest, and one rule for every themed line. |
| `trim:` with nothing after it | no | Reads as a line left unfinished, and Mason already says "needs something after the colon". |
| `stairs: straight`, `trim: lintels and sills` | no | Each line would get a word of its own for the same thing. |
| `floor: smooth stone, spruce upstairs` | yes | The walls line's `upstairs` mark, on the floor line; no new word. |
| `raised: on cobblestone` in a theme | yes | Reads as the house line does (`raised: 1 block on cobblestone`); `raised: cobblestone` works too. |
| `plinth:` in a theme | no | A second word for the same part. |

| Choice | Why |
|---|---|
| a theme sets blocks only, not `weathered`, `steep` or sizes | A theme mark couldn't be turned off from a house file (there is no "unweathered"), which breaks "the file wins". Recorded as a later step: a mark in a theme would need its "off" word first. |
| the floor part by part, as the walls | One rule: a block the file leaves out is the theme's, part by part; `floor: oak` without a theme still means every floor oak. |
| a block the theme lacks: an error at the house's line | Plain gives no trim or stairs (no house file ever had them without a block), so the message names the theme and gives a block to write. |
| the balcony's door: the front door's block, else the theme's door | A balcony with no `door:` line still gets the theme's door. |

Every earlier file still compiles to exactly the same blocks.

### Refinement after theme 2

Reread the theme files and the three examples as a reader on a phone
would. No step file needed a change; every file still compiles to
exactly the same blocks.

| Before | After | Why |
|---|---|---|
| `trim:` with nothing after it: "'trim:' needs something after the colon" | adds "or 'yes' for the theme's block" (on the lines a theme can set) | The message names the short way. |
| `trim: yes` in a theme file: "there is no block called 'yes'" | "a theme names the block itself, like 'trim: polished diorite'" | `yes` is the house file's word; the theme is where the block is named. |
| `trim: yes` with no theme: "the theme plain says no block for the trim" | "with no theme, the trim needs a block: write one, like 'trim: polished diorite'" | The reader never wrote "plain"; the message talks about their file. |
| the theme files' labels: every computed label too | only the lines a theme gave a block to, with the box and the theme | Twenty labels crossed; a theme picture is about blocks. |

### Theme 3: a second theme

Added a generic theme to the library, `timber` (calcite walls on a stone
brick foot between oak log corners, oak floors, spruce doors, trim and
roof, brick chimney), and `theme03_timber.mason.yaml`: the theme 2 house with
only its theme line changed. The pair render shows both houses side by
side; every block of the house is in the same place, and more than 300
of them change.

| Choice | Why |
|---|---|
| `timber` in the library, `greymantle` in its style's folder | Timber belongs to no style; greymantle's blocks are its style's roles. Both are found by name, so a file doesn't say where a theme is. |
| the same file with one line changed | Proves the shape: a theme changes every block and nothing else (a test checks the places match). |
| a side-by-side render | The comparison, in one picture. |

No change to the language was needed for a second theme. Every earlier
file still compiles to exactly the same blocks.

### Refinement after theme 3

Reread both themes and the four examples. The timber theme needed no new
word, mark or message, and no file changed; every file still compiles to
exactly the same blocks.

| Before | After | Why |
|---|---|---|
| two style folders (or a style and the library) with a theme of the same name: the first found, quietly | "two themes are called 'stone': scenes/a/stone.theme and scenes/b/stone.theme; rename one" | With more styles and themes, a name must say one file. A theme in the house's own folder still wins over both, on purpose. |

### Theme 4: marks in a theme, and `not`

*Since [step 137](#step-137-a-roofs-pitch) the roof line's mark is a pitch: `pitch steep` in the theme, `pitch normal` in the house for `not steep`.*

A theme line may now carry a mark for how its part looks: `weathered`
on the walls line, `steep` on the roof line. To keep "the file wins", a
house file needs a way to turn a mark off, so one rule was added for
every mark: `not` in front of it (`walls: not weathered`, `roof: gable,
not steep`, `roof: not steep gable`). The greymantle theme now weathers
its walls (the style's own mix, 18 cracked and 12 mossy in 100) and
makes its roofs steep (the castle's slate roofs climb two rows for each
one in). New examples: `theme04_marks.mason.yaml` (both marks from the theme)
and `theme04b_not_weathered.mason.yaml` (both turned off), with a pair render.

| Wording | Kept? | Why |
|---|---|---|
| `not weathered`, `not steep`: `not` before any mark | yes | One rule for every mark, now and later; reads as said aloud. |
| `unweathered`, `clean`; `gentle`, `low` | no | One new word per mark, each to learn and look up; `clean` and `low` say other things too. |
| `weathered: no` (a word of its own) | no | A second line for one part breaks "each word once"; the mark belongs on its part's line. |
| `walls: stone bricks, weathered no` | no | Reads backwards. |

| Choice | Why |
|---|---|
| a theme carries only `weathered` and `steep` | They say how a part looks, as a block does. The other marks (`parapet`, `roofed`, `on posts`, `with a hearth`, `shed on the wing`, the ridge's way) say what a house has, and a theme gives blocks, never parts. |
| a mark: the file's (`steep` or `not steep`), else the theme's | The same precedence as blocks, mark by mark: `roof: hip, oak` under greymantle is a steep oak hip roof. |
| `not` on a mark no theme can set is allowed | One rule; it means the same as leaving the mark out. |
| the theme's weathering where the walls can weather; its steep only on a sloping roof | A theme mark must not make an error at a line that never said it (`walls: oak` under greymantle). Written in the file, `weathered` on oak is still an error. |
| `weathered` and `not weathered` on one line: an error | Two facts that disagree; the message says keep one. |

Files whose blocks changed on purpose, all in the greymantle theme:
`theme01_greymantle`, `theme01b_override` (its oak hip roof is now
steep: the file names the block, not the mark) and `theme02_every_part`
are weathered and steep-roofed. The theme 3 test now compares the
greymantle and timber houses below the roof. Every step file still
compiles to exactly the same blocks.

### Refinement after theme 4

Reread the theme files, both new examples and the lines with marks as a
reader on a phone would. No file needed a change; every file builds the
same blocks as after theme 4.

| Before | After | Why |
|---|---|---|
| `roof: gable, not stepp`: "there is no block called 'not stepp'" | "'not stepp': 'not' goes in front of a mark this line can have: steep, parapet, shed on the wing. Did you mean 'steep'?" | A misspelt mark after `not` is not a block; the message lists the line's marks. |
| `corners: not oak`: "there is no block called 'not oak'" | "'not oak': 'not' goes only in front of a mark, like 'walls: not weathered' or 'roof: gable, not steep'" | `not` turns marks off, not blocks. |
| `roof: deepslate tiles, parapet` in a theme: "a theme line says one block, like 'roof: deepslate tiles'" | "a theme line says one block and may add 'steep', like 'roof: deepslate tiles, steep'" | The message shows the one mark the line may carry. |

### Theme 5: swapping a material

Added a word, `swap:` (see [Swapping a material](#swapping-a-material)),
for a house file and a theme file, themes that start from another
(`theme: timber` in a theme file), the YAML mapping and list forms, and
`python -m blockrender.mason render --swap`. New examples:
`theme05_swap.mason.yaml` (the theme 3 house with two blocks swapped) and
`theme05b_theme_built_on_another.mason.yaml` with `harbour.theme` beside it,
each with a pair render.

| Wording | Kept? | Why |
|---|---|---|
| `swap: white concrete with pale oak` | yes | Reads as said aloud; the block first, then what it becomes. |
| `replace:`, `instead of:` | no | `swap` is one short word; `instead of` reads backwards with the old block second. |
| `white concrete -> pale oak`, `white concrete: pale oak` | no | Symbols where a word does; a second colon on a line. The YAML mapping says it that way, where it is plain YAML. |

| Choice | Why |
|---|---|
| a swap takes the block's stairs, slabs, walls, fences, gates, doors and trapdoors | "Use pale oak instead of oak" means the oak roof's stairs too; a swap that left them would need a line per kind. |
| logs are not a kind of planks | A wood's logs and planks are two blocks a theme sets on two lines (`corners: oak logs`, `floor: oak`); swap each as wanted. |
| the theme's swaps change only the theme's blocks; the house's every block | A theme is "the lines a house leaves out", so its swaps can only reach those; a house's swap is the last word on its own build. |
| a theme's missing kind is a mistake only if the house builds it | A theme must not make an error at a house that never used the part (as with its marks). |
| swaps on a line don't chain | `oak with spruce, spruce with oak` swaps the two; each swap reads the block as it was. |
| a later swap of the same block wins, across layers, with no error | A house can change a theme's choice as it changes a theme's block; the command line can try a block without editing the file. |
| a swap comes before the weathering | Weathered walls of the new block look as if built of it (its own cracked and mossy kinds, in Mason's fixed pattern). Mason notes each block it weathers, and the swap weathers the new block there. |
| a wood's panes and a glass's panes go with it | `glass with tinted glass` should not leave plain panes in the windows. |

Every step file still compiles to exactly the same blocks.

### Greymantle 1: the farmhouse cottage

No new word: the first greymantle module, the farmhouse cottage, is
written in Mason with the words above (see [Toward greymantle: the
farmhouse cottage](#toward-greymantle-the-farmhouse-cottage)), in
`scenes/greymantle/farmhouse_ranch/cottage.mason.yaml`, with a scene of its
own (`cottage_mason.py`: iso, front, a cut through the middle, and the
Python cottage beside it).

| Choice | Why |
|---|---|
| the form, not the blocks | Footprint, height, roof, porch, doors, windows and chimney match; dormers, battens and the yard are left for later steps (less decor). |
| `3 tall per storey`, `storeys: 2` | Mason has no half storey: two 3-row storeys put the walls' top at y = 7, as the Python cottage's (4 rows below and a 2-row knee wall). The first item on the missing list. |
| greymantle with the cottage's own blocks | Shows a module in the style's theme that differs from it: the file names spruce, mud bricks and dark oak, and `not weathered`, `not steep`; the door and window blocks come from the theme. |
| the file in the module's folder, beside the Python cottage | A module's Mason file lives with the module; the theme is found in the style's folder. |
| a test pins the form to the Python cottage's numbers | `tests/test_mason_cottage.py` reads `exterior_studies.D1_*`, so the two cannot drift apart unseen. |

Every other file builds the same blocks.

### Refinement after greymantle 1

Reread `cottage.mason.yaml` as a reader on a phone would. One line read
wrong: `walls: spruce, spruce at the foot, not weathered` says a foot
the cottage doesn't have, only to hide the theme's cobblestone one.

| Before | After | Why |
|---|---|---|
| `walls: spruce, spruce at the foot` (to have no foot under greymantle) | `walls: spruce, no foot` | Says what is meant; a foot the file names `no` beats the theme's, as any block the file names does. `no base course` is the same. |

The cottage's four corner posts now run down to the plinth (the band of
spruce "foot" had covered their lowest block), as the Python cottage's
posts do; no other file changes.

### Step 38: a half storey

Added a height marked `upstairs` to the box line, with no new word:
`box: 7 wide, 5 deep, 4 tall, 2 tall upstairs` on the step 21 house. The
upper storey's spruce walls are 2 high (y = 6 to 7), the gable roof
starts there with its ridge at y = 10, and the four windows upstairs are
in the two gable ends, with spruce over each; the front and back knee
walls have none, as the eaves are over them.

| Wording | Kept? | Why |
|---|---|---|
| `box: ..., 4 tall, 2 tall upstairs` | yes | The same `upstairs` mark as the walls, floor and windows lines, on the line that says how tall. |
| `storeys: 1.5` | no | A half storey's height is not half; it says nothing of how tall the knee wall is. |
| `knee wall: 2 tall` | no | A new word for a height the box line already holds. |
| `storeys: 2, the top one 2 tall` | no | A height on the count's line, and longer. |

| Choice | Why |
|---|---|
| `storeys: 2` still said | One fact per line: the box line says how tall, the storeys line how many. |
| the top storey only, and lower than the ground one | Under the roof is what makes it a half storey; a third storey would put one between. |
| a window upstairs needs wall over it | One rule gives windows in the gable ends only, keeps them from opening under the eaves, and lets a tall one reach into a gable. |
| the roof fills its gable round a window | So a window reaching above the knee wall keeps its glass; no earlier file had anything there. |
| not with a tower so far | The tower's storeys would be knee walls too; it can come when a house needs it. |

Every earlier file still compiles to exactly the same blocks.

### Refinement after step 38

Reread all forty files as a reader on a phone would. No step file
needed a change; every file still compiles to exactly the same blocks.

| Before | After | Why |
|---|---|---|
| `storeys: 1.5` (or `1 and a half`): "storeys should be how many storeys" | "for a half storey, write 'storeys: 2' and say how tall it is on the box line, like 'box: 8 wide, 6 deep, 4 tall, 2 tall upstairs'" | How most people first write a half storey; the message leads to the one way. |
| a `knee wall:` or `half storey:` line: "unknown word" | "a half storey's height goes on the box line, like ..." | As `ridge:` and `hearth:` lines already point to their line. |
| `box: ..., 2 tall knee wall`: "not a size" | "say how tall the half storey's walls are, like '... 2 tall upstairs'" | Names the part the reader meant. |

### Step 39: dormers

Added a word: `dormers: 2 at the front` on the step 38 house. Two
dormers stand on the front slope at x = 4 to 6 and 8 to 10, their
windows (y = 7 to 8) right over the ground storey's, each under a little
oak gable whose ridge slab is at y = 10, as high as the main ridge.

| Wording | Kept? | Why |
|---|---|---|
| `dormers: 2 at the front` | yes | A count and a place, as a reader says it; `at the front` as the jetty line says it. |
| `roof: gable, oak, 2 dormers at the front` | no | Dormers are a part with a window in it, not how the roof is; and the roof line is already the longest. |
| `windows: ..., 2 dormers at the front` | no | The windows line says how many in each wall; dormers stand on the roof. |
| `dormers: 2 at the front, 1 at the back` | yes | Each slope says its own count; one line for all the dormers. |

| Choice | Why |
|---|---|
| no block on the line | A dormer is made of the house's blocks: the roof's, the walls upstairs' and the windows'. A block would need saying which part it is. |
| 3 wide, and the window as tall as the knee wall plus one | The size follows the house, so the line is just a count; it is the Python cottage's dormer. |
| the face in the wall's plane | It stands on the knee wall and needs nothing under it; the Python cottage's stands one block forward, on its porch roof. |
| spread in equal shares, ties to the wall's ends | The windows' rule, but symmetric about the middle; it puts the cottage's two where the Python cottage has them. |
| too many: an error, not fewer | A count on a line of its own should be built as said, or Mason says how many fit. |
| gable roofs only so far | A hip roof's sloping ends meet a dormer by a corner; it can come when a house needs it. |
| the dormer windows have no trim | Trim is put in before the roof; less decor. |

Every earlier file still compiles to exactly the same blocks.

### Refinement after step 39

Reread all forty-one files as a reader on a phone would. No step file
needed a change; every file still compiles to exactly the same blocks.

| Before | After | Why |
|---|---|---|
| `dormers: 2 at the front and back`: "how many, and on which slope?" | "say how many at the back too, like 'dormers: 2 at the front, 2 at the back'" | `and` is a comma, so `back` stands alone; the message shows the way to give both. |
| `dormers: 2 at the front, 2 tall`: "'2 tall' is extra" | "a dormer is 3 wide and its window as tall as the knee wall and one row more: leave out '2 tall'" | Says why there is no size to give. |

### Step 40: a door off the middle

Added a distance to the door line, with no new word: `door: front, oak,
1 right of the middle` on the step 39 house. The door moves to x = 8 with
its step; the front window left of it moves to x = 6, clear of the door
and the block beside it, and the one right of it has no room.

| Wording | Kept? | Why |
|---|---|---|
| `1 right of the middle` | yes | Says where from and how far, as a reader would point it out; `of the middle` may be left out. |
| `at x 8` | no | Mason's lines say where things are against the house, never in coordinates. |
| `off-centre` | no | Doesn't say which way or how far. |
| `door: front 1 right, back` (a distance for one place) | no | A part that belongs to one place on a line of several needs a rule of its own; the distance is for every door on the line, as `2 wide` is. |

| Choice | Why |
|---|---|
| left and right as seen from inside, looking out the front (-x and +x), on the back wall too | So a front and back door with the same distance line up, as the farmhouse cottage's do. |
| front and back along a side wall | The only way a side wall runs; a left or right there is an error that says so. |
| the balcony's door follows the front door | It stands over the front door; in the middle, it would be over a wall. |

Every earlier file still compiles to exactly the same blocks.

### Refinement after step 40

Reread all forty-two files as a reader on a phone would. No step file
needed a change; every file still compiles to exactly the same blocks.

| Before | After | Why |
|---|---|---|
| `door: front, 1 right of centre`: "there is no door of '1 right of centre'" | the same as `1 right of the middle` (`center` too) | The word many readers use for the middle. |
| `door: front, off centre`: "there is no door of 'off centre'" | "say which way and how far from the middle, like 'door: front, 1 right of the middle'" | The first thing a reader tries leads to the one way to say it. |

### Step 41: windows wall by wall

Added a number for one wall to the windows line, with no new word:
`windows: 1 at the front, 3 at the back, 2 on each side, glass panes` on
the step 40 house. The back wall gets three windows (x = 5, 7 and 9); the
front keeps its one beside the door and the sides their two.

| Wording | Kept? | Why |
|---|---|---|
| `3 at the back`, `2 on each side` | yes | A count and a place, as the dormers line says them; `per wall` stays the number for every other wall. |
| `windows: front 1, back 3, sides 2` | no | Reads as a table, not as said aloud. |
| a `back windows:` line | no | A word with a space, and the windows written on several lines. |

| Choice | Why |
|---|---|
| a wall the line doesn't name: the `per wall` number, else none | `windows: 2 at the front` means the front only, as said; `1 per wall, 3 at the back` changes one wall. |
| an own number, a `per wall` number and sizes each may be marked `upstairs` | The one upstairs rule: what isn't marked is for every storey. |
| still as many as fit | A wall's own number is spread and fitted as every window is; `3 at the back` on the farmhouse cottage would get 2, as its back door leaves room for only two. |

Every earlier file still compiles to exactly the same blocks.

### Refinement after step 41

Reread all forty-three files as a reader on a phone would. No step file
needed a change; every file still compiles to exactly the same blocks.

| Before | After | Why |
|---|---|---|
| `windows: 2 per wall, 0 at the front` worked, but `none at the front` (or `no windows on the left`): "there is no block called ..." | the same as `0 at the front` | How a reader says a blank wall. |
| `windows: 2 per side`: "there is no block called '2 per side'" | "for the side walls, write '2 on each side'; for every wall, '2 per wall'" | `per side` could mean either; the message gives both. |

### Greymantle 2: the cottage with the new words

`cottage.mason.yaml` now uses steps 38 to 41: `box: 8 wide, 6 deep, 4 tall, 2
tall upstairs` (the Python cottage's 4 rows and 2-row knee wall, in place
of two 3-row storeys), `dormers: 2 at the front` (x = 4 to 6 and 9 to 11,
windows y = 7 to 8, as the Python dormers), `doors: front and back, 1
right of the middle` (both at x = 8) and `windows: 2 per wall, 1 on each
side upstairs, 2 tall` (2-tall windows at the Python front's x = 5 and
10, and one in the middle of each gable). The front, the windows and the
dormers now match the Python cottage's numbers, which
`tests/test_mason_cottage.py` checks.

| Choice | Why |
|---|---|
| a ladder, not `stairs: spruce` | A 4-row storey needs a 5-block flight; along the back wall it covers the back door, and the side walls are 4 blocks inside. Mason says so; stairs that turn are on the missing list. |
| `2 per wall, 1 on each side upstairs`, not a number for every wall | It builds the same windows as `2 at the front, 2 at the back, 2 on each side` in fewer words; the gable rule leaves the front and back knee walls blank. |
| the porch roof one row higher than the Python one | Mason's lean-to tops out just under the upper storey's windows, which on a half storey is the knee wall's lowest row (eave y = 5); the Python porch roof meets the girt (y = 4). On the missing list. |

Blocks that changed on purpose: only the cottage's. Every other file
builds the same blocks.

### Refinement after greymantle 2

Reread `cottage.mason.yaml` as a reader on a phone would. Nothing needed
refining: each new line says one fact in the words of its step, and the
notes say where the Python cottage differs (the ladder, the back's third
window). Every file builds the same blocks as after greymantle 2.

### Step 42: stairs that turn

Added a mark to the stairs line, with no new word: `stairs: oak,
turning` on the step 41 house. Two oak stairs climb the left wall from
the front (z = 6 and 7), an oak plank landing fills the back left corner
(y = 3), and one stair along the back wall reaches the floor above at
x = 7, open over every block but the lowest.

| Wording | Kept? | Why |
|---|---|---|
| `turning` | yes | Says what the reader sees, as a mark on the line it changes, like `steep` on a roof. |
| `L-shaped`, `with a landing` | same as `turning` | Other ways a reader says it. |
| `stairs: spruce, along the left wall, turning` | no | Naming the walls is a second fact for one choice; Mason picks the corner, as it picks the wall for a straight flight. |
| a `landing:` line | no | The landing is part of the flight, not a part of its own. |

| Choice | Why |
|---|---|
| the same length as a straight flight, bent in the middle | One block up per block along, as every Mason stair; the landing is one of those blocks, so `4 tall` still takes 5 blocks. |
| half the stairs before the landing, rounded down | Two legs as even as they can be; on a 4-tall storey both walls need 3 blocks. |
| corners tried back left first, side wall first | Where the ladder and the straight flight already go, so a flight only moves when something is in the way. |
| the landing a full block of the stairs' wood | A flat place to turn on, as the roof's full blocks are its stairs' wood. |
| the top of the cellar's ladder kept clear | A turning flight reaches into a back corner, where the cellar's ladder comes up; no earlier file had them meet. |
| `turning` only when said | A file says what it gets: a straight flight that doesn't fit is an error, not a quiet turn. |

Every earlier file still compiles to exactly the same blocks. The plan
of the floor between storeys now points "Step off the top stair here" at
the block the top stair faces (for a straight flight up the left wall it
had pointed to the right of it).

### Refinement after step 42

Reread all forty-four files as a reader on a phone would. No step file
needed a change; every file still compiles to exactly the same blocks.

| Before | After | Why |
|---|---|---|
| a straight flight with no room, or blocking a door: "there is no room for stairs: ..." | the same, then "add 'turning' to bend them round a corner, like 'stairs: oak, turning'", when a turning flight would fit | The way out of the error, in the reader's words. |
| `stairs: oak, turning, back left` (or `in the back left corner`): "there is no block called ..." | "Mason picks where the stairs go, keeping them clear of the doors: leave out 'back left'" | Says why there is no place to give. |
| `stairs: spiral, oak`: "there is no block called 'spiral, oak'" | "Mason's stairs are straight, or turn once at a landing: write it like 'stairs: oak, turning'" | The nearest thing Mason has. |

### Greymantle 3: the cottage climbs stairs

`cottage.mason.yaml` now has `stairs: spruce, turning` in place of its
ladder, as the Python cottage has stairs ("real stairs, no ladders"):
two spruce stairs up the left wall, a spruce landing in the back left
corner, one stair along the back wall to the half storey. The back door
and the cellar's ladder (in the back right corner) stay clear.

| Choice | Why |
|---|---|
| turning stairs, though two windows close | The landing stands inside the left wall's back window and the back wall's left one; Mason keeps a window off a stair. Stairs are a rule for the cottage; the windows are on the missing list. |

Blocks that changed on purpose: only the cottage's.

### Step 43: a porch roof of its own, on posts, with a railing

Added three parts to the patio line, with no new word: `patio: front, 2
deep, birch, roofed with dark oak, 4 posts, railed` on the step 42
house. The dark oak lean-to meets the wall at the half storey's floor
(y = 5) and comes down to y = 4 over the posts; birch fence posts stand
at the corners (x = 4 and 10) and either side of the step (x = 7 and 9),
and a birch railing runs round the deck, open at x = 8 over the step.

| Wording | Kept? | Why |
|---|---|---|
| `roofed with dark oak` | yes | The block goes with the mark it is for, as a reader says it. |
| a `porch roof:` line | no | A new word for a part of the patio; the patio line already says it is roofed. |
| `4 posts` | yes | A count, as dormers and windows say it; 2 (the corners) when left out. |
| `posts at 4, 6, 9 and 11` | no | Coordinates; Mason places parts by the house. |
| `railed`, `railed with oak` | yes | A mark, and its block the same way as the roof's. |
| `with a railing, oak fence` | no | Two parts for one fact. |

| Choice | Why |
|---|---|
| the roof's block from the line, else the deck's wood; no theme line for it | A theme line says one block for its part; the theme's deck block flows into the roof, as before, so every earlier file builds the same. |
| posts and railing one fence | The railing joins the posts: two fence blocks would meet as two woods. |
| 2 or 4 posts | 4 is the posts round a doorway, the Python porch's; any other count needs a rule for spacing. |
| the railing's gap over the front steps | You walk up the steps through it; with no steps, it is in front of the door. |
| over a half storey, the roof meets the floor | The knee wall has no front windows to clear, so the porch roof comes down a row, as the Python porch's meets its girt. Only the farmhouse cottage had a roofed patio on a half storey. |

Blocks that changed on purpose: the farmhouse cottage's porch roof, one
row lower (y = 4 to 5). Every other file builds the same blocks.

### Refinement after step 43

Reread all forty-five files as a reader on a phone would. No step file
needed a change; every file still compiles to exactly the same blocks.

| Before | After | Why |
|---|---|---|
| `porch: 2 deep, roofed`: "unknown word 'porch'" | the same as `patio:` (`veranda:` too) | The word most readers use for a roofed deck at the door. |
| a `posts:`, `railing:` or `porch roof:` line: "unknown word" | "the patio's roof, posts and railing go on the patio line, like ..." | As `hearth:` points to the chimney line. |
| `patio: oak, railing` or `a roof`: "there is no block called ..." | "for a fence round the deck, write 'railed' ..." / "for a roof over the deck, write 'roofed' ..." | The words a reader tries first lead to the marks. |

### Greymantle 4: the cottage's porch

`cottage.mason.yaml`'s porch is now `porch: front, 2 deep, birch, roofed with
dark oak, 4 posts, railed with oak`: the Python porch's dark oak roof,
its eave at y = 4 and top row at the girt (y = 5), oak fence posts at
the corners and round the step, and an oak railing round the deck, open
at the step. Its posts beside the step stand at x = 7 and 9, not the
Python's 6 and 9: Mason's step is as wide as the door. Blocks that
changed on purpose: only the cottage's.

### Step 44: a chimney inside, through the roof

Added a place to the chimney line, with no new word: `chimney: inside,
back right, bricks, with a hearth` on the step 43 house, a block deeper
(`6 deep`) so the stack comes up behind the dormers. The brick stack
stands at x = 8, z = 8, a block in from the back and right walls; a
campfire burns in its foot (y = 1) under an open block, and it rises
through the half storey's floor (y = 5) and the roof to y = 12.

| Wording | Kept? | Why |
|---|---|---|
| `inside, back right` | yes | Where it stands, as a reader says it; the same corner words as an outside chimney. |
| `chimney: back right, inside the house` | same | `inside the house`, `indoors` read the same. |
| `chimney: back right, through the roof` | no | Every chimney goes past the roof; it says nothing of where it stands. |
| a `stack:` line | no | A second word for a chimney. |

| Choice | Why |
|---|---|
| a block in from both walls | The Python cottage's stack (x = 9, z = 9); the corner stays free for a ladder or stairs, and no wall loses a window. |
| corners only so far | One rule for where it stands; against a wall's middle inside can come when a house needs it. |
| the fire in its foot, open above | The simplest hearth a free-standing stack can have; no breast or mantel (less decor). |
| stairs off every block round a hearth | A free-standing fire has no one front. |
| through a dormer: an error | The dormer clears the main roof where it stands; a stack in it would split it. |

Every earlier file still compiles to exactly the same blocks.

### Refinement after step 44

Reread all forty-six files as a reader on a phone would. No step file
needed a change; every file still compiles to exactly the same blocks.

| Before | After | Why |
|---|---|---|
| `chimney: inside, bricks`: "where? Write a wall ... or a corner" | "which corner? An inside chimney stands at one, like 'chimney: inside, back right'" | An inside chimney can't take a wall, so the message offers only what works. |
| `chimney: back right, with a hearth`: "a hearth is in the middle of a wall" | the same, then "or put the chimney inside, like 'chimney: inside, back right, with a hearth'" | A hearth at a corner is what an inside chimney gives. (Made with step 44.) |
| `chimney: back right, inside the house`: "there is no block called 'the house'" (a mark read by its shortest name) | the same as `inside` | A mark is now read by its longest name that fits, on every line. |
| a check that an inside stack isn't just inside a door | taken out | The stack is two blocks from every wall, so it never can be. |

### Greymantle 5: the cottage's chimney inside, and a reread

`cottage.mason.yaml` now says `chimney: inside, back right, bricks, with a
hearth`: the brick stack stands at the Python cottage's (9, 9), a block
in from the back and right walls, just behind the right dormer, with a
fire in its foot, rising through the half storey and the back slope to
y = 12. The turning stairs and the cellar's ladder stay clear of it.

Reread the whole file as a reader on a phone would. Two notes had gone
stale and were reworded: the windows line said "2 fit by its door" (the
stairs' landing now closes the left wall's back window and the back
wall's left one), and the stairs line's note became one plain clause.
Every line still says one fact in the words of its step.

`tests/test_mason_cottage.py` checks the stack against `D1_CHIMNEY`, the
porch against `D1_PORCH_EAVE`, the posts and the railing, and the
turning stairs. Blocks that changed on purpose: only the cottage's.

### Step 45: open windows

Added a block in the windows line's block's place, with no new word:
`windows: 2 per wall, open, 2 wide, 2 tall` on the step 35 house. Every
pair of windows is an empty hole two blocks wide and two high, in the
same places the glass panes were; nothing else changes.

| Wording | Kept? | Why |
|---|---|---|
| `open` | yes | What a reader sees, and what the palespire style calls them ("open windows"). |
| `no glass`, `air` | same as `open` | Other ways a reader says it; `air` is the game's name for nothing. |
| `open windows` as a mark, with `not open` | no | Open is what the window is made of, not how it looks: with a mark, `windows: open, glass panes` would say two things for one block. |
| `windows: 2 per wall, holes` | no | Reads as the wall's damage, not a window. |

| Choice | Why |
|---|---|
| in the block's place | Precedence needs no new rule: the file's block beats the theme's, so a theme's `open` is glazed by a file's `glass panes`, and a file's `open` opens a theme's glass. |
| a theme may say `windows: open` | A theme line says the block of its part; the palespire theme's windows are open holes. |
| trim the same as on glass | A lintel and sill frame the hole, as on the castle's openings. |
| the holes emptied last | A gable is filled up under the roof after the windows go in; emptying them last keeps a half storey's gable windows open. |

Every earlier file still compiles to exactly the same blocks.

### Refinement after step 45

Reread all forty-seven step files as a reader on a phone would. No step
file needed a change; every file still compiles to exactly the same blocks.

| Before | After | Why |
|---|---|---|
| `windows: 2 per wall, open, glass panes`: "'glass panes' is extra" | "an open window has no block: keep 'open' or the block" | Names the clash, not just the extra part. |
| `windows: 2 per wall, not open` (over a theme's open windows): "'not' goes only in front of a mark" | "'open' stands in place of the windows' block: for glass, write the block, like ..." | `not` is how marks turn off; the message shows how open turns off. |
| `windows: 2 per wall, empty` (or `open holes`): "there is no block called ..." | the same as `open` | Other words a reader tries first. |

### Step 46: pointed arches

Added a mark to the windows and door lines, with no new word: `windows:
2 per wall, open, 2 wide, 3 tall, arched` and `door: front, oak, 2 wide,
arched` on the step 45 house, a block taller (`5 tall`) and with `trim:
polished andesite`. Each open window is two rows of hole and, in its top
row, two polished andesite stairs upside down stepping in to a point; a
pair of oak doors stands under an arch of its own at y = 3, a lintel
over it at y = 4.

| Wording | Kept? | Why |
|---|---|---|
| `arched` | yes | What a reader sees, as a mark on the line it changes, like `turning` on the stairs. |
| `pointed`, `pointed arch` | same as `arched` | The palespire style's own words; Mason has only the one arch, so they mean it. |
| `stepped 2` (a portal stepping in ring by ring) | no, not yet | A second arch and a size for it; one rule first. On the list for when the store's portal needs it. |
| an `arch:` line | no | The arch belongs to its opening; a line of its own would need saying which. |

| Choice | Why |
|---|---|
| a pair only | Upside-down stairs at the two sides are the simplest blocky point; one block has no middle. |
| the window's own top row; over a door | A window's height is the reader's number, so `3 tall` stays 3 rows; a door is always 2 high and can't give a row. |
| stairs of the trim's block, else the walls' | The arch is part of the frame; with no trim it is cut from the wall itself. A theme gives the trim, so it gives the arch's block too, with no new theme line. |
| the lintel over the arch | Trim's one rule (a block over each opening) with the arch counted as part of the opening. |
| doors and windows; not dormers or the balcony door | The openings the line names; a dormer's window is the knee wall's height and one row, and a balcony's door is one wide. |

Every earlier file still compiles to exactly the same blocks.

### Refinement after step 46

Reread all forty-eight step files as a reader on a phone would. No step
file needed a change; every file still compiles to exactly the same blocks.

| Before | After | Why |
|---|---|---|
| `windows: ..., round arch` (or `door: ..., rounded`): "there is no block called ..." | "Mason's arch is a pointed one, stepped in from stairs: write it like '... arched'" | Blocks can't make a round arch at this size; the message says what there is. |
| an `arch:` or `arches:` line: "unknown word" | "an arch goes on its opening's line: 'windows: ..., arched' or 'door: ..., arched'" | As `lintel:` points to the trim line. |
| `windows: ..., with arches`: "there is no block called ..." | the same as `arched` | How a reader says it for many windows. |

### Step 47: spires

Added a roof style and a mark on the tower line: `tower: front left, 3
wide, 2 storeys, spire` on the step 46 house, its roof now `gable,
deepslate tiles`. Over the tower's walls (to y = 11) a ring of stairs
sticks out a block at y = 12, a 3 x 3 ring (a full block, a stair) fills
y = 13 and 14, and the point is a deepslate tile under a deepslate tile
wall, at y = 16. Step 47b, `roof: spire, deepslate tiles` on the same
house made a 9 x 9 square with no tower, puts a spire over the whole box,
its point at y = 16.

| Wording | Kept? | Why |
|---|---|---|
| `roof: spire` | yes | A roof style like the others; the block goes beside it, as `roof: gable, oak`. |
| `tower: ..., spire` | yes | The tower's roof is the tower's part; the mark says what it has, like `turning` on the stairs. |
| `cone`, `steeple` (a roof style) | same as `spire` | Other words a reader uses. |
| `roof: gable, spires on the gables` | no, not yet | A second kind of spire, sized to a gable; one rule first. |
| `roof: gable, oak, spire on the tower` | no | It would say the tower's part on the roof's line. |

| Choice | Why |
|---|---|
| square, stepping in a block every two rows | The simplest pointed roof in blocks: a ring, a full block under a stair, so it reads as a steep slope, as steep as a steep roof. Round spires need a rule for each radius. |
| an eave one row of stairs, one block out | Mason's one-block overhang, as every roof has; one row, so the spire doesn't sit on a thick slab. |
| an odd width only | Even rings close on four blocks, a flat top; the error names the two widths that work. |
| the point a wall of the roof's block | The palespire style's spires end in a thin wall-block tip; a block with no wall ends in a full block. |
| on a box with no wing | A wing's roof runs into the box's; a spire has no slope it could meet. |
| hollow | Seen from outside it is the same; cut, it shows the room under the point. |

Every earlier file still compiles to exactly the same blocks.

### Refinement after step 47

Reread all fifty step files as a reader on a phone would. No step file
needed a change; every file still compiles to exactly the same blocks.

| Before | After | Why |
|---|---|---|
| a `spire:` (or `cone:`, `steeple:`) line: "unknown word" | "a spire goes on the roof line, like 'roof: spire, deepslate tiles', or on the tower line, like '... spire'" | As `ridge:` points to the roof line; a spire has two homes, so it names both. |
| `roof: gable, spire`: "'spire' is extra" | "a spire is the whole roof: write 'roof: spire, ...' on a square box, or for a spire on the tower, 'tower: ..., spire'" | The likely meaning is a spire on the tower; the message shows where. |
| `tower: ..., spire roof` (or `a spire`): "'roof' is not a size" | the same as `spire` | How a reader says it. |

### Step 48: corner pilasters

Added a mark to the corners line, with no new word: `corners: stone
bricks, standing out` on the step 46 house, its walls now `stone`. Each
corner is a 2 x 2 stone brick pilaster, a block proud of the front and
side walls, from the ground (y = 0, beside the plinth) to the top of the
walls (y = 5), with the roof's eave running over it.

| Wording | Kept? | Why |
|---|---|---|
| `standing out` | yes | What a reader sees, as a mark on the line it changes, like `turning` on the stairs. |
| `sticking out`, `pilasters`, `proud` | same as `standing out` | Other ways a reader says it. |
| `2 wide, standing out 1` (the issue's wording) | `2 wide` may be said, no number after `standing out` | A pilaster that stands out is always 2 x 2 and a block out, so the numbers say nothing a reader can change; one rule first. |
| `walls: stone, panels set back 1` | no | The same look from the street, but it moves every wall in, its doors and windows with it, and makes the rooms smaller; the pilasters standing out keep the box as it was. |
| a `pilasters:` line | no | A pilaster is the corner post; the corners line already says it. |

| Choice | Why |
|---|---|
| outside the box | Nothing inside changes: the doors, windows, stairs and the box's size stay where they are. |
| from the ground to the top of the walls | It carries the eave; on a plinth it stands on the grass beside it, as a chimney does. |
| built before the roof and the patio | Whatever is built on the house (the eaves, a deck's roof, a balcony) runs over it, as it would over a wall. |
| the foot round it | A base course is one band all round, as on the corner posts. |
| no wing or jetty | The wing's wall would meet a pilaster at the shared corner; a jetty's upper corners stand somewhere else. One rule first. |
| no theme mark | A theme gives blocks; standing out says what a house has. |

`corners: not oak` now says "'not' goes in front of a mark this line
can have: standing out", as on every line with a mark. Every earlier
file still compiles to exactly the same blocks.

### Refinement after step 48

Reread all fifty-one step files as a reader on a phone would. No step
file needed a change; every file still compiles to exactly the same blocks.

| Before | After | Why |
|---|---|---|
| `walls: stone, panels set back 1` (the issue's other wording): "there is no block called ..." | "Mason stands the corners out of the walls rather than setting the walls back: write 'corners: stone bricks, standing out'" | The same look; the message leads to the one rule. |
| a `pilasters:` (or `panels:`) line: "unknown word" | "pilasters are the corner posts standing out: write ..." | As `lintel:` points to the trim line. |
| a theme's `corners: standing out`: "there is no block called 'standing out'" | "a theme gives the corners' block, and the house says what it has: 'standing out' goes in the house's own 'corners:' line" | A theme gives blocks, never parts; the message says where the mark goes. |

### Step 49: a door upstairs

Added a mark to a door's place, with no new word: `doors: front and back
upstairs, oak, 2 wide, arched` on the step 48 house, now two storeys.
The front keeps its pair on the ground; the back wall gets a pair of
arched oak doors upstairs (y = 7 and 8), with a ledge of oak planks a
block out under them (y = 6), the store's goods door.

| Wording | Kept? | Why |
|---|---|---|
| `back upstairs` | yes | The windows line's `upstairs`, on the place it marks: `1 at the front upstairs` there, `back upstairs` here. |
| `upstairs at the back` | same | How a reader says it the other way round. |
| `door: back, upstairs, 2 wide` (the issue's wording) | no | `upstairs` as a part of its own would mark every place on the line; `doors: front and back upstairs` needs it on one. |
| a `loading door:` line | no | A second word for a door; and `hoist:` can come later as a part of its own. |

| Choice | Why |
|---|---|
| a ledge, not an error | A door upstairs with no balcony is a loading door; the ledge is the least that says so and that you can stand on, one rule with no railing or stair. A balcony already gives a way in from outside. |
| every storey above the ground one | What `upstairs` means on the windows and walls lines. |
| the ledge the floor's block | It is the floor between storeys carried out, as a balcony's floor is. |
| the line's width, move and arch for both | One line, one door: a different door upstairs can come when a house needs it. |
| no half storey | Under the eaves the roof's lowest row stands right outside the door. |
| at the front, not with a balcony or patio roof | The balcony has its door there; a patio roof runs across the wall. |

Every earlier file still compiles to exactly the same blocks.

### Refinement after step 49

Reread all fifty-two step files as a reader on a phone would. No step
file needed a change; every file still compiles to exactly the same blocks.

| Before | After | Why |
|---|---|---|
| `door: back, upstairs` (the issue's wording, `upstairs` a part of its own): "which wall upstairs?" | "'upstairs' goes on the place it marks, like 'door: back upstairs' ..., or 'doors: front and back upstairs'" | Shows where the mark goes, not just that a wall is missing. |
| `door: back, second floor` (or `on the first storey`): "there is no door of ..." | "a door on the storeys above the ground one is marked 'upstairs', like ..." | Storeys are counted differently from place to place; `upstairs` says it once. |
| a `loading door:` (or `goods door:`) line: "unknown word" | "a door upstairs goes on the door line, like 'doors: front and back upstairs'" | As `lintel:` points to the trim line. |

### Step 50: a tower outside the box

Added a mark to the tower line, with no new word: `tower: front left, 5
wide, 3 storeys, outside, spire` on the step 49 house. A 5 x 5 tower
stands against the left wall at the front (x = 1 to 5, z = 5 to 9), from
the plinth up to its walls' top at y = 17 and an oak spire's point at
y = 24, with a doorway through both walls into the house at z = 7 on
each storey. The house, tower and all, is centred on the site.

| Wording | Kept? | Why |
|---|---|---|
| `outside` | yes | The issue's word, and what a reader sees; a mark on the line it changes, as `spire` is. |
| `beside the box`, `outside the house` | same as `outside` | Other ways a reader says it. |
| `tower: left, at the front, ...` (a wall and an end) | no | The corner words already name both: the corner it stands at, the side wall it stands against. |
| `in front of the box` (a tower off the front wall) | no, not yet | A second way for a tower to stand; one rule first, and the store's tower stands at the side. |
| a `stair tower:` line | no | The tower is the part; a way up inside it comes later. |

| Choice | Why |
|---|---|
| against the side wall, its front in line | The issue's placing (the store's stair tower), and the house's front stays one plane. |
| built from the ground as the box is | One way to build a tower's storeys: the box's own, so its storey heights, floors and corners match the house's. |
| more storeys than the box, reaching the ridge | The tower's wall closes off the box's roof overhang on that side; a lower tower would need a roof that meets a slope. |
| a doorway on each of the box's storeys | The simplest way in from the house, in the middle of the shared stretch, kept clear of the box's corner. |
| no windows in the wall behind it | A window there would open onto the tower's wall. |
| no pilaster at its corner | The tower stands where it would; the other three corners keep theirs. |
| centred with the tower | As a wing is: the house is what stands in the middle. |

Every earlier file still compiles to exactly the same blocks.

### Refinement after step 50

Reread all fifty-three step files as a reader on a phone would. No step
file needed a change; every file still compiles to exactly the same blocks.

| Before | After | Why |
|---|---|---|
| `tower: against the left wall, ..., outside` (or `in front`, `next to`): "'against the left wall' is not a size" | "name the corner: a tower outside stands at it, against that side wall, like ..." | A reader says where it stands by the wall; the corner says both. |
| `tower: ..., outside, with a door` (or `doorway`): "... is not a size" | "a tower outside has a doorway into the house on each storey, with no word for it: ..." | The doorway comes with `outside`; the message says so. |
| a note in the docs naming the issue for a way up the tower | "seen from outside", as the corner tower | The reference says what Mason does, not where work is tracked. |

### Step 51: corner posts upstairs only

Added a mark to the corners line, with no new word: `corners: stone
bricks, oak logs upstairs` on the step 22 house. The ground storey's
corners are stone bricks like its walls (and its cobblestone foot runs
round them), and oak log posts stand at the corners of the jettied
storey above, from the beam at y = 5 up: the tavern's stone storey under
its timber one.

| Wording | Kept? | Why |
|---|---|---|
| `oak logs upstairs` | yes | The walls and floor lines' `upstairs`, on the line it changes. |
| `upstairs oak logs` | same | The other order, as on the walls line. |
| `corners: upstairs only, oak logs` | no | `only` says nothing the mark doesn't; the ground storey's posts are the line's other block. |
| a `posts:` line | no | A second word for the corners. |

| Choice | Why |
|---|---|
| the beam under walls upstairs is the posts' block | The posts stand on it: one timber frame, as the tavern's. |
| part by part over a theme | As the walls and floor: `dark oak logs upstairs` alone keeps the theme's corners below. |
| not with `standing out` | A pilaster is one post from the ground to the eaves; two blocks on it can come when a house needs them. |
| a theme line still says one block | A theme gives the corners' block; a house says where they change. |

Every earlier file still compiles to exactly the same blocks.

### Refinement after step 51

Reread all fifty-four step files as a reader on a phone would. No step
file needed a change; every file still compiles to exactly the same blocks.

| Before | After | Why |
|---|---|---|
| `corners: oak logs on the upper storey` (or `second floor`, `above`): "there is no block called ..." | "the posts of the storeys above the ground one are marked 'upstairs', like ..." | Storeys are counted differently from place to place; `upstairs` says it once. |
| `corners: oak logs upstairs only` (or `stone bricks downstairs`): "there is no block called ..." | "the block with no mark is the ground storey's posts, so say both, like 'corners: stone bricks, oak logs upstairs'" | Under a theme, leaving the ground storey's block out keeps the theme's posts, not "none". |
| a `corner posts:` (or `quoins:`) line: "unknown word" | "the posts at the corners go on the corners line, like ..." | As `beam:` points to the corners line. |
| a `beam:` line: "set it with 'corners: oak logs'" | adds "or for the posts upstairs only, 'corners: stone bricks, oak logs upstairs'" | The beam is the posts upstairs' block now. |

### Greymantle 6: the tavern

The tavern is the second greymantle module in Mason,
`scenes/greymantle/tavern/tavern.mason.yaml` (see [Toward greymantle: the
tavern](#toward-greymantle-the-tavern)), picked from the [greymantle
inventory](mason-greymantle-inventory.md) as the module closest to
"yes". Every part of its form had a word but one: its stone storey's
corners are stone and its timber storey's dark oak, which step 51 added
(`corners: stone bricks, dark oak logs upstairs`).

| Choice | Why |
|---|---|
| `box: ..., 5 tall` with `storeys: 2`, not `4 tall upstairs` | The Python upper storey is 4 rows and a plate, 5 in all, with the eaves on the plate: two storeys of 5 put the walls' top and the ridge where the Python's are. `4 tall upstairs` would make a half storey and drop the roof a row. |
| `roof: gable, not steep` | The Python roof climbs one for one (45 degrees), though the style's slate roofs are steep. |
| `chimney: left, stone bricks` | The Python stack is the walls' stone, not the theme's deepslate bricks. |
| `stairs: yes` | The theme's spruce, one straight flight along the back wall, as the Python up flight. |

`tests/test_mason_tavern.py` checks the footprint, the jetty, every
height, the roof, the corners and beam, the door, the chimney and the
front windows against `tavern_kit.py`'s constants. Blocks that changed
on purpose: none in any other file.

### Greymantle 7: the armory

The armory is the third greymantle module in Mason,
`scenes/greymantle/armory/armory.mason.yaml` (see [Toward greymantle: the
armory](#toward-greymantle-the-armory)), next in the [greymantle
inventory](mason-greymantle-inventory.md) after the tavern. Every part of
its form had a word; no new word was needed.

| Choice | Why |
|---|---|
| the file turned round on its plot | Mason's door side is its front; the Python armory's door is at +z. The armory is symmetric across the door, so x is unchanged. |
| `box: ..., 6 tall` | The base course (y 0) and walls to y 5 are 6 rows: the theme's foot is the base course. |
| `corners: stone bricks` | The Python armory has no posts; the theme's dark oak corners would add them. |
| `chimney: back, stone bricks, with a hearth` | The forge's stack is in the curtain-side wall, over a fire; Mason's chimney is 1 wide so far (#198 adds width). |
| no `trim:` | The Python armory has a lintel over its door only; Mason's trim also frames every window. |

`tests/test_mason_armory.py` checks the footprint, the walls, the roof,
the door, the windows and the chimney against the armory's measurements
in `styles/greymantle.json`. Blocks that changed on purpose: none in any
other file.

### Step 52: a wide chimney

Added a size to the chimney line (#198), with no new word: `chimney:
left, stone bricks, 3 wide, with a hearth` on the step 26 house. The
stack is three blocks along the left wall (z 6..8), its middle block
where step 26's column stood, the fire in front of it.

| Wording | Kept? | Why |
|---|---|---|
| `3 wide` | yes | The door and windows lines' size, on the line it changes; one fact, said once. |
| `3 across` | same | A reader may say it so. |
| `a breast` / `a forge hood` | no | A breast or hood is the room's side of a chimney; the outside stack comes first, and the hood is decor (a later `room:`). |
| `3 x 1` | no | A chimney against a wall is one block deep; the other number would say nothing. |

| Choice | Why |
|---|---|
| centred as a door pair | One rule for a run of blocks in a wall's middle: `door: front, 2 wide` and `chimney: back, 4 wide` line up alike. |
| the hearth at the middle block | Where a one-block chimney's fire is, so widening a chimney never moves its fire. |
| no window onto the stack | A window there would open onto stone; the hearth's block of wall either side still holds. A 1-wide chimney keeps its old windows, so older files build the same blocks. |
| in a wall's middle only | The tavern's and armory's stacks are; a corner or inside stack can widen when a house needs it. |

Every earlier file still compiles to exactly the same blocks.

### Refinement after step 52

Reread every chimney line in the step files and the three greymantle
files as a reader on a phone would. No file needed a change; every file
still compiles to exactly the same blocks. One gap showed: the tavern's
3-wide stack is centred a block back of its wall's middle (z 8..10 on
z 5..12), which a size alone can't say.

| Before | After | Why |
|---|---|---|
| a chimney fixed at its wall's middle | `chimney: left, 3 wide, 1 back of the middle` moves it along the wall | The door line's move, read the same way (`of the middle` may be left out); one rule for a run of blocks in a wall. Only for a chimney in a wall's middle: a corner chimney stands at its corner. |
| `chimney: left, 3 deep` (or `thick`): "... is extra" | "a chimney against a wall is one block deep; say how far along the wall" | A reader who thinks of a stack's size says both numbers. |
| `chimney: left, forge hood` (or `breast`): "... is extra" | "Mason builds the chimney's stack outside the wall; say how wide it is" | A forge hood or breast is the room's side of the chimney. |
| a `chimney breast:` (or `hood:`, `forge:`, `stack:`, `flue:`) line: "unknown word" | "the chimney's stack goes on the chimney line, as wide as it is" | As `hearth:` points to the chimney line. |

The door line's move and the chimney's share one reader (`_move` in
`reading.py`).

### Greymantle 8: the wide chimney in the tavern and the armory

Step 52 and its refinement put each module's chimney at its Python size.

| File | Was | Now |
|---|---|---|
| `tavern.mason.yaml` | `chimney: left, stone bricks, with a hearth`: 1 wide at z 8, the fire at z 8 | `chimney: left, stone bricks, 3 wide, 1 back of the middle, with a hearth`: z 8..10, the fire at z 9, as the Python tavern's |
| `armory.mason.yaml` | `chimney: back, stone bricks, with a hearth`: 1 wide at x 7 | `chimney: back, stone bricks, 4 wide, with a hearth`: x 6..9, as the Python forge stack |

Blocks that changed on purpose: those two files only. In the tavern the
ground storey's left window (z 10..11, which would now open onto the
stack) is gone, and one upstairs at z 5..6 stands where the Python's
upstairs west windows are (z 6..7). `tests/test_mason_tavern.py` and
`tests/test_mason_armory.py` now check every column of each stack and
the fire against the Python constants.

### Step 53: a chimney breast inside a wall

Let `inside` take a wall as well as a corner, with no new word:
`chimney: inside, left, stone bricks, 2 wide, with a hearth` on the step
52 house. A stone breast two blocks wide stands in the room against the
left wall's middle (z 6..7), the fire in its foot, up through the floor
between storeys and the roof with the wall behind it; the kitchen
house's gable chimney, and the lava house's vent.

| Wording | Kept? | Why |
|---|---|---|
| `inside, left` | yes | The two parts the line already has: where (`left`, a wall's middle) and `inside`. |
| `chimney breast` | no (points to the line) | A second name for the same stack: `breast`, `hood` or `forge` in the line now says "a chimney breast is a chimney inside, against its wall" (after step 52 it said the stack is outside), and a `chimney breast:` line names `inside, left` too. |
| `against the left wall, inside` | same | `against the` and `wall` are dropped from a place, as everywhere. |

| Choice | Why |
|---|---|
| against the wall, not a block in | A breast belongs to its wall: the kitchen house's touches its gable. A corner stack stays a block in so the corner is free for a ladder; a wall's middle has no such use. |
| the wall behind carried up | Above the walls a breast alone would stand in the roof's slope a block in from the gable; the Python kitchen carries the gable wall up with it, so the stack reads as one chimney. Below the walls' top the wall keeps its own block. |
| no window onto it | As a wide stack outside. |
| wide and moved, as outside | One rule for a chimney in a wall's middle, in or out. |

The step 44 test that stopped `chimney: inside, left` ("stands at a
corner so far") now builds a breast. Every earlier file still compiles to
exactly the same blocks.

### Refinement after step 53

Reread the chimney lines and the chimney's checks against every other
part a breast meets. No file needed a change; every file still compiles
to exactly the same blocks.

| Before | After | Why |
|---|---|---|
| a breast inside the square of a tower in the box's corner: the tower cleared the roof round it and built through it | "the chimney breast stands where the tower rises: put the tower in a corner away from the left wall's middle, or make the tower narrower" | The tower's storeys and the breast can't share blocks; said at the tower line, where the corner tower's own chimney check is. |
| the dormer check looked at the stack's one middle block | every block of the stack and the wall carried up behind it | A wide stack's other blocks count too (the dormer line already keeps off a chimney's wall). |

### Greymantle 9: the kitchen house

The kitchen house is the fourth greymantle module in Mason,
`scenes/greymantle/kitchen_house/kitchen_house.mason.yaml` (see [Toward
greymantle: the kitchen house](#toward-greymantle-the-kitchen-house)). Of
the two modules the inventory said needed only a wide chimney, it is the
nearer: with step 52 (a wide stack) and step 53 (a breast inside a wall's
middle) every part of its form has a word. The lava house also needs a
flush hip roof and a stack a block in from its wall, and has its viewing
holes; it waits.

| Choice | Why |
|---|---|
| `box: ..., 4 tall, 1 tall upstairs` with `storeys: 2` | The Python storey is 6 rows: 4 clear, the loft's 2-row slab, then the roof. A half storey of 1 row stops the walls at y 5 and starts the roof where the Python's does; the loft floor is one row (y 4), not two. |
| `none on the left upstairs` | The half storey's gable would take the left wall's window too; the Python loft has none. |
| `roof: gable` | The theme's steep deepslate tiles are the Python's. |
| no `trim:` | The Python's door surrounds and sills are two accent blocks, not one trim. |

`tests/test_mason_kitchen_house.py` checks the footprint, the walls and
loft, the roof, the doors, the windows, the breast and the ladder against
the kitchen house's measurements in `styles/greymantle.json`. Blocks that
changed on purpose: none in any other file.

### Step 54: a band round the walls

Added a mark to the walls line (#165), with no new word: `walls: stone
bricks, polished diorite band at the upper floor` on the step 8 house. A
row of polished diorite runs round the walls at y = 5, level with the
floor between the storeys; the oak corner posts run through it.

| Wording | Kept? | Why |
|---|---|---|
| `polished diorite band at the upper floor` | yes | One part of the walls line, like `cobblestone at the foot`: a block and where it goes. |
| `band under the upper floor` | yes | The tavern's band is the stone storey's top row, under its beam; `under` says so. `below` is the same. |
| `band at the first floor` | same | Some readers count the floor above the ground as the first. |
| a `band:` line | no (points to the line) | The band is part of the walls; `band:`, `girt:`, `string course:` and `belt course:` point to the walls line. |
| `band at y 5`, `band at row 5` | no | A reader names the floor, not a row number; a height changes with the box. |
| `polished diorite band` alone | no | Says no place; the message asks for one. |

| Choice | Why |
|---|---|
| replaces the walls' blocks only | As trim does: openings and posts of another block stay, so a band never closes a window or hides a corner post. |
| not where the beam is | With walls upstairs the floor row is the beam (step 21); the message points to `under the upper floor`. |
| one band | The modules with bands have one; a second can come when a house needs it. |
| not in a theme | A band is a part a house has, not what a part is made of. |

Every earlier file still compiles to exactly the same blocks.

### Refinement after step 54

Reread the walls lines of every step file and module with a band in mind,
and wrote the tavern's and the cottage's bands the ways a reader might.
No file needed a change; every file still compiles to exactly the same
blocks.

| Before | After | Why |
|---|---|---|
| `walls: a polished diorite band at the upper floor`: "there is no block called 'a polished diorite'" | the same band | A reader says "a band"; the article says nothing. |
| `walls: band of polished diorite under the upper floor`: "say the band's block and where it runs" | the same band | The other order of the same words, as `upstairs spruce` is `spruce upstairs`. |

### Greymantle 10: the band on the tavern and the cottage

Step 54 gave both modules the band their Python kits have.

| File | Now |
|---|---|
| `tavern.mason.yaml` | `walls: calcite upstairs, polished diorite band under the upper floor`: the top stone row, Y 97, as the Python's BAND_Y, its corners too (they are the walls' stone) |
| `cottage.mason.yaml` | `walls: spruce, stripped spruce logs band at the upper floor, no foot, not weathered`: the girt at y 5 (D1_GIRT_Y), between the corner posts |

Blocks that changed on purpose: those two files only, in the band's row.
`tests/test_mason_tavern.py` and `tests/test_mason_cottage.py` check the
band's row and block against the kits' constants.

### Step 55: posts along the walls

Added a mark to the walls line (#164), with no new word: `walls: stone
bricks, spruce upstairs, oak log posts every 3 upstairs` on the step 51
house. Oak logs stand in the spruce walls every 3 blocks, between the
corner posts; the stone storey keeps its plain walls.

| Wording | Kept? | Why |
|---|---|---|
| `oak log posts every 3 upstairs` on the walls line | yes | Posts are part of the walls, as a band is: a block, how far apart, and where. |
| `posts every 3` on the corners line | no | The corners line is four posts at the corners; posts along a wall are the wall's, and a reader looks for them with the walls. |
| `battens`, `studs` | same | What the cottage's kit and a builder call the same thing. |
| `every 3 blocks` | same | The unit said out loud. |
| a `timber frame:` line | no (points to the line) | `timber frame`, `half timbering`, `battens:` and `studs:` lines point to the walls line. |
| `timber framed` on the walls line | no | Says no block or spacing; the message gives an example. |
| `posts every 1` | no | That is a wall of posts; posts stand at least 2 apart. |

| Choice | Why |
|---|---|
| counted from the left or front corner | One rule a reader can count on any wall; the tavern's posts sit 3 from its left corner. |
| the walls' blocks only | As the band: windows and doors keep their places, so a reader never loses one to a post. |
| a band over the posts | The girt runs across the frame, as in the cottage. |
| not in a theme | Posts are a part a house has, not what a part is made of. |

Every earlier file still compiles to exactly the same blocks.

### Refinement after step 55

Wrote the tavern's and the cottage's posts the ways a reader might, and
tried each against the compiler. No file needed a change; every file
still compiles to exactly the same blocks.

| Before | After | Why |
|---|---|---|
| `walls: a dark oak log post every 3 upstairs`: "there is no block called 'a dark oak post every 3'" | the same posts | Singular and plural both work, as everywhere. |
| `walls: posts of dark oak log every 3`: "there is no block called ..." | the same posts | The other order, as `band of polished diorite`. |
| `walls: dark oak log posts upstairs every 3`: "say the posts' block and how far apart" | the same posts | `upstairs` may come before or after the spacing. |
| `walls: dark oak posts upstairs`: "there is no block called 'dark oak posts'" | "say the posts' block and how far apart" | A post or band word in any part of the line now gets the message for its form, not a missing block. |

A wood name alone is still its planks (`dark oak posts` are dark oak
planks), as on every other line; say `dark oak log posts` for logs.

### Greymantle 11: posts on the tavern and battens on the cottage

Step 55 gave both modules the frame their Python kits have.

| File | Now |
|---|---|
| `tavern.mason.yaml` | `walls: calcite upstairs, dark oak log posts every 3 upstairs, ...`: posts at x 6 and 9 front and back, the Python's POSTS_X; on the gables at z 7 and 10, where the Python has one at z 9 |
| `cottage.mason.yaml` | `walls: spruce, stripped spruce log battens every 2, ...`: a batten on each even column, the Python's D1_BATTEN_EVERY, matching it column for column on the front and the sides |

Blocks that changed on purpose: those two files only, in the posts'
columns. `tests/test_mason_tavern.py` and `tests/test_mason_cottage.py`
check them against the kits' constants. The tavern's iso and front
labels moved so the walls leader points at a post and no leaders cross.

### Step 56: a roof with no overhang

Added a mark to the roof line, with no new word: `roof: hip, oak,
flush` on the step 11 house. The hip roof starts on the walls' top, its
lowest ring in line with the walls' faces; the ridge stays at y 6. The
armory's, the kitchen house's and the lava house's Python roofs are
built this way.

| Wording | Kept? | Why |
|---|---|---|
| `flush` | yes | One word a builder uses for it, a mark on the line it changes, like `steep`. |
| `no overhang`, `no eaves`, `flush eaves`, `flush with the walls` | same | What a reader looking at the picture says. |
| `overhang: 0` / `eaves: none` lines | no | A second line for a part of the roof; and `overhang:` is already the jetty's other name. |
| `roof: hip, 0 overhang` | no | A number for a thing that is there or not; the modules have a one-block overhang or none. |
| `flush` in a theme | no | A theme gives blocks and how they look (`weathered`, `steep`); greymantle's modules differ (the cottage and the tavern have eaves), so each house says it. |

| Choice | Why |
|---|---|
| the rows over the walls stay where they were | Flush takes away the ring outside the walls and nothing else, so a reader adding it never moves the ridge, a chimney's top or a tower's check. It is also the Python gables' rule: the armory's ridge (y 10) is the same with or without eaves. |
| a wing's and a tower's roof follow | One roof line, one look. |
| not on a spire, not with a parapet | A spire's eave is its foot; a parapet roof has no overhang already: the message says leave it out. |

Every earlier file still compiles to exactly the same blocks.

### Refinement after step 56

Wrote the flush roof the ways a reader might, on the step 27 house's
steep gable (`step56b_flush_gable.mason.yaml`: `roof: gable, deepslate
tiles, steep, no overhang`). The ridge (y 15) and the chimney's top
(y 17) stay where they were; the jettied storey's roof starts on its
own front wall. No other file needed a change; every file still
compiles to exactly the same blocks.

| Before | After | Why |
|---|---|---|
| `roof: gable, with eaves` (or `eaves`, `1 block overhang`, `overhang of 2`): "... is extra" | "a roof overhangs the walls by one block already; for none, write it like 'roof: gable, oak, flush'" | A reader who thinks of the eaves says them; the message names the one choice there is. |
| an `eaves:` (or `eave:`, `verge:`) line: "unknown word" | "the eaves go on the roof line ..." | As `ridge:` points to the roof line. |
| the roof's label added "no overhang" | the line alone | The line already says it, word for word. |

### Greymantle 12: flush roofs on the armory and the kitchen house

Step 56 gave both modules the roof their Python forms draw. The armory's
`gable_profile` runs over `body_x` and `body_z` only, and the kitchen
house's `steep_gable` has no eaves or verge (both checked in
`castlekit/forms/`); the cottage and the tavern keep their eaves (the
tavern's `ROOF_OVERHANG` and `VERGE`, the cottage's `D1_ROOF_BASE` a
block out).

| File | Was | Now |
|---|---|---|
| `armory.mason.yaml` | `roof: gable, not steep`: eaves at z 3 and 13, y 5 | `roof: gable, not steep, flush`: the lowest rows on the walls at y 6, as the Python's |
| `kitchen_house.mason.yaml` | `roof: gable`: eaves and verges a block out | `roof: gable, flush`: on the walls from y 6, the ends over the gable walls |

Blocks that changed on purpose: those two files only, in the ring
outside the walls. The ridges (y 10 and y 13) did not move.
`tests/test_mason_armory.py` and `tests/test_mason_kitchen_house.py`
check that every roof block is over the walls' footprint and that the
lowest row sits on the walls.

### Greymantle 13: the lava house

The lava house is the fifth greymantle module in Mason,
`scenes/greymantle/lava_house/lava_house.mason.yaml` (see [Toward greymantle:
the lava house](#toward-greymantle-the-lava-house)). With step 56 its
flush hipped roof has a word; its vent stack is written with the words
step 53 gave a chimney breast.

| Choice | Why |
|---|---|
| `box: ..., 5 tall` with `storeys: 2` | Puts the gallery floor at the Python slab's top row (y 5), the windows on both storeys at the Python's rows and the gallery's walking level at y 6. The walls then stop a row under the Python's (its 2-thick roof deck), so the roof is a row lower; `6 tall` would match the top and miss every floor and window. |
| `chimney: inside, back, 2 wide` | The nearest stack Mason has: a breast against the back wall's middle, at the Python's x 7..8, a block nearer the wall than the Python's (z 12 for 11). A stack a block in is a later word, with the vent's cap (#169). |
| no `stairs:` | Mason would put the flight along the left wall, over its window; the ladder stands at the Python stair's foot. |
| `door: front, iron, 2 wide` | The iron double door; the iron-bar transom over it is decor. |
| the file in the house's own frame | The Python's `turn` is where the ward wants the door; the form is the same either way, and the compare draws the Python unturned. |

`tests/test_mason_lava_house.py` checks the footprint, the storeys, the
band, the roof, the door, the windows, the stack and the ladder against
the lava house's measurements in `styles/greymantle.json`. Blocks that
changed on purpose: none in any other file.

### Step 57: a chimney cap

Added two marks to the chimney line (#169), with no new word: `chimney:
left, stone bricks, 3 wide, with a hearth, capped` on the step 52 house.
A stone brick slab sits on each of the stack's three columns, a row
over its top (y 15); nothing else moves.

| Wording | Kept? | Why |
|---|---|---|
| `capped` | yes | The issue's word; one mark on the line it finishes. |
| `capped with deepslate bricks` | yes | The kitchen house's cap is its accent block, not the stack's; `with` names the block as `roofed with` does on the patio line. |
| `with a cap`, `a cap of ...` | same | A reader may say it as a thing the chimney has. |
| `1 above the ridge` | yes | The greymantle stacks stand 1 above the ridge under their cap (the tavern, the armory); the rule's 2 would put the cap a row high. Said as a builder measures it. |
| `top at the ridge` / `0 above the ridge` | no | A stack's smoke must clear the roof: the message says at least 1. |
| a `cap:` line | no | The cap is the chimney's; a second line would split one fact. |
| `smoking` (a campfire on top) | not yet | The cottage's, kitchen's and lava house's caps hold a campfire in trapdoors; that is decor on a cap and can come as its own mark. |

| Choice | Why |
|---|---|
| the cap above the stack, the stack unchanged | Adding `capped` never moves anything already built; the cap is one more row. |
| a slab on every column | The tavern's and armory's caps are slabs over the whole stack (the armory's round an open flue). |
| a breast's cap covers its wall | The wall carried up is part of the stack above the roof. |

Every earlier file still compiles to exactly the same blocks.

### Refinement after step 57

Wrote the tavern's cap the ways a reader might
(`step57b_cap_above_the_ridge.mason.yaml`: `chimney: ..., 1 above the ridge,
capped with deepslate bricks` on the step 57 house): the stack stops a
row lower (y 13) and its cap stands where step 57's top was. No other
file needed a change; every file still compiles to exactly the same
blocks.

| Before | After | Why |
|---|---|---|
| a `cap:` (or `chimney cap:`, `chimney pot:`) line: "unknown word" | "the cap goes on the chimney line, like 'chimney: left, stone bricks, capped' ..." | As `hearth:` points to the chimney line. |
| the chimney's label said only its top | "top at y = 13, its cap at y = 14" | Two rows a reader checks against the Python. |

The two marks read in either order, and `top 1 above the ridge` and
`1 block over the roof` are the same.

### Greymantle 14: caps on four modules

Step 57 gave four modules the cap their Python forms draw, each at the
Python's cap row.

| File | Now |
|---|---|
| `tavern.mason.yaml` | `..., 1 above the ridge, capped`: the stack to Y 109 (`CHIMNEY_TOP`, one above `RIDGE_Y`, where Mason's rule had it a row higher), stone brick slabs on Y 110 where the Python has slabs at the ends and a campfire between |
| `armory.mason.yaml` | `..., 1 above the ridge, capped`: the stack to y 11 (`stack_over` 1), slabs on y 12, as `parts.chimney` caps it (round an open flue there) |
| `kitchen_house.mason.yaml` | `..., capped with deepslate bricks`: the stack to y 15, a deepslate brick slab on y 16, the Python's accent cap |
| `lava_house.mason.yaml` | `..., capped`: the vent to y 18 (`vent_top`), slabs on y 19, the Python's cap row; Mason's roof is a row lower, so the rule's 2 above the ridge already reaches the Python's top |

The cottage keeps its stack bare: its Python cap is a campfire in a
ring of trapdoors, with no slab, which `smoking` may say later.

Blocks that changed on purpose: those four files only, in the stack's
top row and the cap. The module tests check each stack's top and cap
against the Python constants.

### Step 58: crenellations

Added a mark to the roof line (#193), with no new word: `roof: flat,
oak, parapet, crenellated` on the step 17 house. Stone brick merlons
stand on the parapet at y 5: at each corner and every other block, the
front wall's at x 4, 6, 8 and 10.

| Wording | Kept? | Why |
|---|---|---|
| `crenellated` | yes | The issue's word; a mark on the parapet the line already has (`crenellated parapet` reads in front of it). |
| `battlemented`, `castellated`, `with battlements` | same | What other readers call it. |
| `crenellated` without `parapet` | no (says how) | The merlons stand on the parapet; one word for one part, and the message gives the line. A `flat, crenellated` that meant both would be two facts in one word. |
| a `battlements:` line | no | Part of the roof; a second line would split it. |
| `merlons every 2` | no | The castle's merlons are always every other block; a spacing can come if a module differs. |

| Choice | Why |
|---|---|
| counted from the nearer corner | The greymantle castle's `parts.crenellate` rule: every wall symmetric, corners solid. |
| the walls' top block | As the parapet itself. |
| a wing's own merlons | Its parapet is a ring of its own; the shared wall stays the box's. |

Every earlier file still compiles to exactly the same blocks.

### Refinement after step 58

Wrote a small keep in stone with its lower wing
(`step58b_crenellated_wing.mason.yaml`: `roof: flat, stone bricks,
crenellated parapet` on the step 34 house): each parapet has its own
merlons, the wing's a storey under the keep's. No other file needed a
change; every file still compiles to exactly the same blocks.

| Before | After | Why |
|---|---|---|
| a `battlements:` (or `crenellations:`, `merlons:`, `parapet:`) line: "unknown word" | "the parapet and its merlons go on the roof line, like 'roof: flat, stone bricks, parapet, crenellated'" | As `ridge:` and `eaves:` point to the roof line. |
| the parapet's label said "no overhang" | "merlons on it at y = 11" when crenellated | What the reader checks. |

The barracks, the watch tower and the curtain still need more than
merlons (set-back tiers, a lookout stepping out, a wall run); the
inventory keeps them.

### Step 59: storeys set back

Added a mark to the storeys line (#196), with no new word: `storeys: 3,
set back 2 every storey` on the step 58 house made 11 x 11. Each storey
stands 2 blocks in from the one below on every side (11, 7 and 3 wide),
the floor round each a terrace with a crenellated parapet, as the roof.

| Wording | Kept? | Why |
|---|---|---|
| `set back 2 every 2 storeys` on the storeys line | yes | How the storeys stack is the storeys line's fact; `set back` is the builder's word, and it reads as one sentence. |
| `stepping in`, `stepped in`, `set in` | same | What a reader looking at the picture says. |
| a `tier:` (or `tiers:`) line | no | Twin words: a tier's storeys would be said on two lines, and `storeys:` would have to add them up. |
| `box: ..., 2 in every 2 storeys` | no | The box line is a size; a set-back is how the storeys stack. |
| `storeys: 3, 2 in` | no | Says no tier; the message asks for one. |
| different set-backs at the front and sides (the barracks) | not yet | One rule all round reads simply; a side's own number can come as the windows line's did. |

| Choice | Why |
|---|---|
| all round, the same each tier | The keep steps 2 in on every side every 24 blocks. |
| the terrace's edge and parapet are the lower tier's walls | The lower tier's walls carried up, as the roof's parapet is. |
| a parapet on a terrace only with the roof's | One edge for the whole house: a keep with a crenellated top has crenellated walks; a house with a gable has plain terraces. |
| the ladder on a pier in each tier's corner | A ladder needs a wall behind it; the upper tier's corner is where it comes through the floor. |
| not with a jetty, wing, tower, balcony, chimney, stairs | Each meets a wall that moves; said at the storeys line, one at a time. |

Every earlier file still compiles to exactly the same blocks.

### Refinement after step 59

Wrote the keep's tiers the way the ward keep's README says them: two
storeys a tier (`step59b_tiers_of_two.mason.yaml`: `storeys: 4, set back 2
every 2 storeys` under a hip roof). The upper tier is 7 x 7 on an
11 x 11 base, a plain terrace round it. No other file needed a change;
every file still compiles to exactly the same blocks.

| Before | After | Why |
|---|---|---|
| a `tier:` (or `tiers:`, `setback:`, `terrace:`) line: "unknown word" | "a set-back goes on the storeys line, like 'storeys: 6, set back 2 every 2 storeys'" | The word a reader reaches for first points to where it goes. |
| the front view's box label aimed at the top tier's height, off the ground tier's corner | at the ground tier's top | The box line is the ground tier's size. |
| the storeys label said "a floor between" | "each tier 2 in, a terrace round it" | What the line adds. |

### Greymantle 15: the ward keep, in its basic form

With step 59's set-back storeys and step 58's crenellations, the ward
keep's tiers have words; see [Toward greymantle: the ward
keep](#toward-greymantle-the-ward-keep). The barracks waits: its tiers
step in by different amounts at the front, sides and back, and it
stands on a battered base.

| Choice | Why |
|---|---|
| `box: ..., 11 tall` | 12 floor to floor, as the Python's: Mason's 1-row floor and 11 rows of wall put every storey's walking level at the Python's (0, 12, 24, ...), so the tiers and their decks line up. |
| `storeys: 6, set back 2 every 2 storeys` | The Python's `SETBACK_STEP` every `SETBACK_EVERY` (24 rows, two storeys). |
| `roof: flat, stone bricks, parapet, crenellated` | The walk round the top deck; the spire on it is still to come. The same parapet then edges the two lower decks, as the Python's walks do. |
| `windows: ..., 8 tall, arched` | `WIN_REACH` 8: the Python's glass and pointed head. |
| `door: front, 2 wide, arched` | The nearest door to the gate. |

`tests/test_mason_keep.py` checks the plot, the base, every tier's box
and floor, the walks and their merlons, the top deck and the windows
against `keep_concept.py`. Blocks that changed on purpose: none in any
other file.

### Step 60: a yard

Added the word `yard:` (#171): `yard: grass, dirt path to the door,
gravel lane 2 wide, oak fence, gate` on the step 6 house. A gravel ring
2 wide round the 16 x 16 site (the greymantle plots' lane border), grass
inside it, a dirt path from the lane (z 2) to the front step, an oak
fence round the grass and a gate at x 7 where the path comes in.

Of the eight modules the inventory says need a yard, and the ported
ones that have one, the most common yard is the same: the plot's 2-block
lane (gravel at the tavern and the butcher, a dirt path at the Nether
portal hall), grass inside it, and a path from the lane to the door
(dirt path at the tavern, butcher and watch tower, 3 wide at the tavern
and the watch tower). Next come a fence or a wall round the yard with a
gate where the path comes in (the cottage's pickets along the front,
the apiary's spruce fence, the watch tower's wall on the plot edge, the
butcher's back yard). Step 60 says those; the wall is the refinement's.

| Wording | Kept? | Why |
|---|---|---|
| one `yard:` line, each part a noun (`path`, `lane`, `fence`, `gate`) | yes | One fact, the ground round the house, as the issue's wording (`yard: path to the front, picket fence, flowers`); a reader names each thing in the yard once. |
| the block in front (`spruce fence`, `gravel lane`) or after `of` (`fence of spruce`) | yes | Both are how people say it; `dirt path` is the game's block and the noun at once, so it means a path of dirt path. |
| the size in the part (`3 wide path`, `gravel lane 2 wide`) | yes | A path and a lane both have a width: a bare `2 wide` would not say whose. It may stand alone when only one part can have it. |
| `path:`, `lane:`, `fence:` lines | no | Four lines for one yard, and each would need the others' places; they point to the yard line (refinement). |
| a `ground:` or `garden:` word | no | The same fact under another name. |
| `path to the front` / `to the back door` | front only | Every module's path so far goes to the front door; a back path (the butcher's) can come later. |
| `gate at the front` | the gate is where the path comes in | A gate anywhere else would need a place of its own; the path decides it, so `gate` alone says it. |
| lane 2 wide when left out | yes | The greymantle plot rule (`BORDER = 2`). |
| fence of the patio's wood when left out | yes | A theme gives blocks, and greymantle's patio wood (spruce) is the style's fences (the tavern's railing, the butcher's gate); plain's is oak. No new theme line was needed. |

| Choice | Why |
|---|---|
| the yard is the ground layer only | Adding a yard never moves the house: every earlier block stays (the test compares the step 6 house block for block inside the fence). |
| the fence opens where the path would come in, path or not | A yard with no way in is never wanted; the opening and the gate follow the door. |
| the lane's walking room checked | The ward rule keeps the lane clear; the eaves may overhang it from y 3 up (rows y 0 to 2 are checked). |

Every earlier file still compiles to exactly the same blocks.

### Refinement after step 60

Wrote the watch tower's yard the way its README says it, on the step 60
house with weathered walls (`step60b_walled_yard.mason.yaml`: `yard:
cobblestone, 3 wide path to the door, walled, 3 tall, gate`): a paved
yard walled round the site's edge in the house's walls on its foot,
weathered with them, three oak gates where a 3-wide path comes in.

| Before | After | Why |
|---|---|---|
| a fence only | `walled`, `walled with stone bricks`, `wall of ...`, `N tall` | The watch tower's, the butcher's and the gate court's yards are walled; a wall of the house's own walls is what they build. |
| a `path:` (or `lane:`, `fence:`, `gate:`, `garden:`, `lawn:`, `paving:`, `courtyard:`) line: "unknown word" | "the ground round the house goes on the yard line, like ..." | The word a reader reaches for first points to where it goes. (`wall:` stays the walls line's other name.) |
| the wall's label named the first block it found (a mossy one) | the wall's blocks as the line gives them, "stone bricks on cobblestone" | What the reader wrote, not what weathering made. |
| a weathered house's back-wall label aimed at the eave | a row lower, on the wall | The eave hid the point it named. |

| Wording | Kept? | Why |
|---|---|---|
| `walled` alone is the house's walls | yes | A theme gives blocks; the walls are already the style's stone, so the yard wall matches without a new theme line. |
| `stone brick wall` meaning the game's thin wall block | no | A yard wall is built of full blocks; `stone brick wall` reads as a wall of stone bricks. |
| merlons on a yard wall (the watch tower's) | not yet | `crenellated` belongs to the roof line's parapet now; on the yard it can come as its own mark. |
| a theme `yard:` line | not yet | The yard's blocks come from the theme already (the patio's wood, the walls); a lane or path block of the style's own can come when a module differs. |

Every earlier file still compiles to exactly the same blocks.

### Labels: the module renders no wider than a phone wants

The tavern's iso render was 4900 px wide: its labels quote whole lines,
and the walls line is 150 letters, so the label column (and the canvas
fitted round it) grew with it. The six module scenes now share
`scenes/greymantle/mason_labels.py`: `wrap` breaks a label longer than
52 letters after a comma into pieces under one another, all aimed at
the same point, and the part Mason worked out (in brackets) stays on the
last piece when it fits. Every render is now 2240 to 2460 px wide (the
tavern's iso 2314 px). No blocks changed.

| Choice | Why |
|---|---|
| break at commas, every word kept | A label still quotes its line word for word: a reader matches it to the file. |
| `...` cut-offs | no: the cut part is often the one the picture shows. |
| shorter lines in the .mason files | no: the file says what the house is; the picture adapts to it. |

### Greymantle 16: the yard on the tavern and the cottage

Step 60 gave both ported houses the yard their Python plots draw.

| File | Now |
|---|---|
| `tavern.mason.yaml` | `yard: grass, 3 wide dirt path to the door, gravel lane 2 wide`: the gravel lane on the 2-block border (`BORDER`), the lawn on the usable 12 x 12, the dirt path at `PATH_X` 6..8 from the lane (z 2) to the door (z 4) |
| `cottage.mason.yaml` | `yard: grass, 2 wide dirt path to the door, gravel lane 2 wide, oak fence along the front`: the ward's gravel lane, design1's dirt path at x 7..8 on z 2 (`D1_STEPS`), the oak pickets on z 2 |

| Choice | Why |
|---|---|
| `along the front` added to the fence | The cottage's pickets run along the lane only; a fence all round would add 30 blocks the Python doesn't have. |
| a path that can't be centred puts its extra block on the left | The Python cottage's steps and path are x 7..8 for a door at 8; it is also the door pair's rule. Step 60's files don't change (their paths centre). |
| the armory, kitchen house and lava house keep no yard | Their Python plots are plain grass round the house, with decor (a trough, logs, a garden behind with a back path) Mason has no word for yet. |

Blocks that changed on purpose: those two files only, in the ground
layer and the cottage's pickets on z 2. The module tests check the lane,
the path and the pickets against the Python constants.

### Step 61: a spire on the deck

Added parts to the roof line, with no new word: `roof: flat, oak,
parapet, crenellated, spire of deepslate tiles, drum 4 tall` on the
step 59 house made 15 x 15 in two tiers. A hollow stone brick drum
7 x 7 stands in the middle of the top deck (y 9 to 13), the walk and
the merlons round it, and a deepslate tile spire on it to a point at
y 22. This is the ward keep's top: its spire stands on a drum on the
top tier's deck.

| Wording | Kept? | Why |
|---|---|---|
| `spire of deepslate tiles` on the roof line | yes | The spire is the roof's crown: one line says the whole top. `of` names its block, as on the yard line, since the line's block is the deck's. |
| `deepslate tile spire`, `a spire`, `with a spire` | same | What a reader says. |
| `drum 14 tall`, `on a drum 14 tall`, `a 14-tall drum` | yes | The keep's README word; a size in its part, so nothing on the line is in doubt. |
| a `top:` line | no | A second line for one roof: its spire would be said away from the deck it stands on. A `top:` (or `drum:`, `spire:`) line points to the roof line. |
| `tower: middle, 12 wide, ...` | no | A tower is a corner of the box rising through a sloping roof; its storeys count from the ground and are as tall as the box's, so the keep's 14-row drum could not be said. |
| belfry openings in the drum | not yet | A mark on the drum (`drum 14 tall, open`) can come with the keep's belfry. |

| Choice | Why |
|---|---|
| the deck less the parapet and a walk of one | The keep's `SPIRE_INSET`: one setback past the top tier, so a 16-wide top takes a 12-wide drum and a walk round it. |
| the drum of the top storey's walls | The keep's drum is its wall stone; a block of its own can come later. |
| a spire of any width on a deck | The keep's drum is 12 wide: an even spire ends in a 2 x 2 top (the Python's in a 4 x 4 iron layer and beacons). A spire roof and a tower's spire keep their odd widths. |
| the spire's block from the theme's roof | As a tower's roof: a theme gives blocks, and the roof line's block is the deck's. |

Every earlier file still compiles to exactly the same blocks.

### Refinement after step 61

Wrote a spire straight on the deck the way a reader might, on the step
61 house as one storey 12 x 12 (`step61b_even_spire.mason.yaml`: `roof:
flat, oak, crenellated parapet, a deepslate tile spire`): an 8-wide
spire, its eave on the walk, stepping in to a top of 2 x 2 at y 13.

| Before | After | Why |
|---|---|---|
| a spire wider than the deck ran over the parapet | "the spire stands on the deck, inside its edge: make it 2 to 3 wide" (or "the deck is too small for a spire") | Said at the roof line, with the widths that fit. |
| a `drum:` or `top:` line: "unknown word" | "a spire goes on the roof line, like ... 'roof: flat, stone bricks, parapet, spire, drum 14 tall'" | As `spire:` already pointed there. |
| the roof's label aimed at the spire's eave, behind the merlons | at its first ring's front, over them; the label says the point's height, and a `Drum:` label its size | What the reader checks. |

Every earlier file still compiles to exactly the same blocks.

### Greymantle 17: the ward keep's spire

Step 61 gave the keep its spire: `roof: flat, stone bricks, parapet,
crenellated, spire, drum 14 tall`. The drum stands in the middle of the
top deck at the Python's x, z 10..21, from the deck to y 85, and the
spire, of the theme's roof block (deepslate tiles, the Python's `roof`
role), starts at y 86, the Python pyramid's first row.

| Choice | Why |
|---|---|
| `spire` with no block | The theme's roof block is the Python's pyramid block; the line's block (stone bricks) is the deck's. |
| `drum 14 tall` | `SPIRE_DRUM`: with the deck at y 71, the drum's rows run y 72..85, as the Python's. |
| no width on the spire | The deck less the parapet and a walk is 12, `SPIRE_W`. |

What still differs is in [Toward greymantle: the ward
keep](#toward-greymantle-the-ward-keep): the drum's thickness and belfry,
the pyramid's pitch (Mason's spire climbs two rows a ring from an eave,
the Python's three with none; both reach the iron layer's row, y 98).

Blocks that changed on purpose: `keep.mason.yaml` only, above the top deck.
`tests/test_mason_keep.py` checks the drum, the walk round it, the
pyramid's first row and the point against `keep_concept.py`.

### Greymantle 18: the watch tower, in its basic form

With step 60's walled yard, the watch tower's outpost has words for
everything but its lookout; see [Toward greymantle: the watch
tower](#toward-greymantle-the-watch-tower).

| Choice | Why |
|---|---|
| `box: ..., 6 tall` with `storeys: 3` | 7 floor to floor, as the Python's: every storey's walking level and its slits at the Python's rows. |
| `windows: 3 tall, open, 1 per wall, none at the front, 2 per wall upstairs` | The slits are holes with no glass; spread as Mason spreads windows, they land on the Python's columns (3 below, 2 and 4 above). |
| `roof: flat, stone bricks, parapet, crenellated` | The lookout's walk and merlons, on the shaft's own walls: the corbelled platform and the roof on posts are still to come. |
| `yard: 3 wide dirt path to the door, walled, 3 tall, gate` | The wall on the plot's edge (no lane, as the Python's), its foot the theme's cobblestone and the rest weathered stone bricks; the gate's spruce is the theme's patio wood, the Python's `timber_gate`. |

`tests/test_mason_watch_tower.py` checks the shaft, the storeys, the
door, every slit, the deck, the yard wall, the gate and the path against
`watch_tower.py`. Blocks that changed on purpose: none in any other file.

### Step 62: two buildings on one site

Added a second building to a file (#195), with no new word: each of its
lines starts with its name. `step62_two_buildings.mason.yaml` is the step 60
house moved to the back right of its yard (`at: 6 from left, 6 from
front`) with a spruce shed in the front left: `shed box: 3 wide, 2 deep,
3 tall`, `shed at: 3 from left, 3 from front`, `shed walls: spruce`,
`shed door: front, spruce`, `shed roof: shed, spruce`. The shed's floor
takes the grass's place, and the oak fence goes round both.

Before choosing, the three greymantle sites with two buildings: the
butcher's smokehouse shares the shop's east wall and is taller, under a
hip roof where the shop has a gable facing the street; the watch tower's
supply shed stands apart in the back corner of the walled yard, open on
posts under a lean-to; the apiary's hive shelter stands in the middle of
the fenced yard, the keeper's lean-to at its back. Each second building
has its own size, place, walls and roof, and shares the site, the theme
and the yard.

| Wording | Kept? | Why |
|---|---|---|
| the name in front of each line (`shed roof: shed, spruce`) | yes | Every line still says one fact on its own, and the lines can come in any order: a reader sees whose roof it is on the line itself. Each word appears once per building, and a misplaced word still points to its line. |
| a `building: shed` line, the lines under it the shed's | no | The lines would mean something different moved up or down the file: Mason's lines can come in any order. |
| one file per building, the site file listing them (`buildings: shop, shed`) | no | Three files for one plot, on a phone; a reader flips between files to see where the shed stands beside the house. It may come back for a city's ward, many modules on one map. |
| a separator line (`---`) between buildings | no | Order again, and nothing says which building a line is. |
| `box 2:`, `second roof:` | no | Numbers say nothing a reader can picture; `smokehouse roof` does. |
| `the shed roof:` | same | What a reader says. |
| `wing:` for the smokehouse | no | A wing is part of the house: its height, walls and roof style are the box's, so the butcher's taller, hipped smokehouse in rubble could not be said. |

| Choice | Why |
|---|---|
| `site`, `theme` and `yard` once, with no name | One plot, one look, one ground round every building: `shed yard:` says "the yard is the ground round every building: write 'yard:' once". The theme applies to every building, part by part (file > theme > plain, building by building). |
| a building needs `at:` | In the middle of the site it would stand in the house. |
| two buildings may share a wall, no more | The butcher's shop and smokehouse share one; any deeper overlap is a mistake, said at the `at:` line. |
| where they meet, the house's blocks stay; a door goes through | The shared wall is the house's (the butcher's x 8 is the shop's stone), and a door the second building puts in it opens through. |
| no cellar or sunk floor on a second building so far | The earth under a cellar is laid under the whole site with the house's. |
| the picture labels a building's own lines | `shed box:`, `shed roof:` quote the file as the house's labels do; the site and yard are labelled once. |

Every earlier file still compiles to exactly the same blocks.

### Refinement after step 62

Wrote the butcher's shape the way a reader says it, on the step 62
house moved to the left of its yard (`step62b_shared_wall.mason.yaml`): a
taller cobblestone smokehouse under a deepslate hip, `smokehouse at:
right of the house`, the two sharing the house's right wall, the
smokehouse's door through it (`smokehouse door: left, spruce`).

| Before | After | Why |
|---|---|---|
| a building beside the house placed by counting (`at: 9 from left, 6 from front`) | `at: right of the house` (`left of the house`, `behind the house`, `against the house's right wall`) | What a reader says; the box shares the wall, its front in line, without counting the house's corner. |
| the house's windows in the shared wall stayed, opening into the smokehouse | closed with the house's walls | The butcher's shared wall has none: a window there looks into the next room. |
| the house's verge stood in the smokehouse's wall and room | stops at its walls, up to their top | A roof meets the wall of the building beside it. |
| a `shed:` line pointed to the wing's roof only | also says a shed of its own is a second building, `shed box: ...` | The reader most likely meant one. |
| the picture labelled a side door in a shared wall in the iso view, where the house hides it | the cut through the middle labels it, "through the left wall, shared with the house"; the iso looks from the side the other building is on | The label points at what shows. |

| Wording | Kept? | Why |
|---|---|---|
| `right of the house` sharing the wall | yes | The butcher's smokehouse and every terrace of buildings share theirs; a gap would say `at:` in numbers. |
| `next to the house` | no | Which side? The line would need a second part. |
| a separate `shares: right wall` line | no | Where a building stands is its `at:` line's fact. |

Every earlier file still compiles to exactly the same blocks.

### Step 63: open on posts

Added `open` to the walls line (#199): the step 62 shed with `shed
walls: open` and `shed corners: oak logs` in place of its spruce walls
and door. An oak log at each corner, a beam along the top of each side
(y 2), the spruce shed roof on them, the back posts carried up to the
roof's high edge; the yard's grass under it.

The modules it is for: the watch tower's supply shed (four posts under a
lean-to, nothing between), the apiary's hive shelter (four posts and a
beam ring under a gable) and the stable's open stall front (three walls
and posts along the fourth). The issue's wording was "no walls, or one
open wall on posts".

| Wording | Kept? | Why |
|---|---|---|
| `walls: open` | yes | It is what the walls are: one fact on the line it belongs to, with no new word. The posts are the corners, which every box has. |
| `none`, `no walls`, `open, on posts` | same | What a reader says. `on posts` alone says nothing the corners don't. |
| `open at the front`, `at the front and back`, `on the sides` | yes | The stable's front and the apiary lean-to's: a place, as a door's. |
| a `posts:` line, or `walls: none, posts at the corners` | no | A second line for the walls' fact; the corners line already says the posts' block, and the walls line's `posts every 3` stands more along an open side. |
| `roof: shed, on posts` | no | The roof would say the building has no walls: a reader looks for that on the walls line. |
| `open` in a theme | no | A theme gives blocks, never parts. |

| Choice | Why |
|---|---|
| a beam of the corners' block along the top of each open side | The apiary's dark oak beam ring and the watch tower shed's plate: a roof needs something under its eaves. |
| no floor or foot when open all round | The watch tower's shed and the apiary's shelter stand on the yard. A floor in the file wins. |
| the posts at an open side's ends carried up to the roof | The watch tower shed's back posts reach its plate under the high edge. |
| the gable or high side over an open wall open | The Python apiary's gables and sheds are open above the beam. |

Every earlier file still compiles to exactly the same blocks.

### Refinement after step 63

Wrote the stable's and the apiary lean-to's shape, one wall open, on the
step 63 house (`step63b_open_front.mason.yaml`): the shed made a spruce
lean-to 5 wide, `shed walls: spruce, open at the front, oak log posts
every 2`. Its back and sides are walls with a floor; an oak log stands
in the open front every 2 blocks under the beam (and in the walls, as
battens).

| Before | After | Why |
|---|---|---|
| a box 2 deep (or wide) lost the middle of its walls (the room inside was cleared across them) | its walls stay | The step 62 shed, 2 deep, had a hole in its back wall at x 4; the lean-to showed it. No earlier file has a box 2 deep or wide, so only step 62's blocks change. |
| an `open:` (or `open sides:`, `open front:`) line: "unknown word" | "open walls go on the walls line, like 'walls: open' or 'walls: stone bricks, open at the front'" | The word a reader reaches for points to its line. |
| `walls: open at the front and back` read as a wall of "back" | one part: the front and back open | `and` is a comma elsewhere, but here it joins the places of one mark, as on the door line. |

| Wording | Kept? | Why |
|---|---|---|
| posts along an open side from the walls line's `posts every 2` | yes | The stable's stall posts and the apiary's: the same posts a timber wall has, standing alone where the wall is open. |
| posts only in the open side (`posts every 2 in the open front`) | not yet | The lean-to's battens on the closed walls are timber framing; a place for the posts can come with the stable. |

Blocks that changed on purpose: `step62_two_buildings.mason.yaml` only (its
shed's back wall closed at x 4). Every other file still compiles to
exactly the same blocks.

### Greymantle 19: the watch tower's shed

Steps 62 and 63 gave the watch tower its supply shed: four lines named
`shed`, a box 4 x 3 at the Python's `SHED` (x 1..4, z 12..14), open on
the theme's dark oak posts, under a spruce lean-to.

| Choice | Why |
|---|---|
| `shed box: 4 wide, 3 deep, 3 tall` | `SHED`, and `SHED_FRONT_H` 3: the front posts y 0..2, the roof's low edge on them at y 3. |
| `shed walls: open` | Four posts and nothing between, as the Python's; the posts are the theme's corners (dark oak logs, the Python's `beam` role). |
| `shed roof: shed, spruce, flush` | The theme's steep lean-to climbs a row a block: y 3, 4, 5 from front to back, the Python's rows. `flush`: an overhang would stand on the yard wall at x 0 (the Python's runs past the right side only). |
| the lookout's roof on posts | not yet: it stands on the tower's deck, and a second building stands on the ground. A deck spire on four posts (`roof: flat, ..., spire on posts 5 tall`) is the likelier word. |

Blocks that changed on purpose: `watch_tower.mason.yaml` only, the shed's.
`tests/test_mason_watch_tower.py` checks its posts and roof rows against
`watch_tower.py`.

### Greymantle 20: the butcher

Steps 62 and 62b let the butcher be written: the shop is the house, and
eight lines named `smokehouse` stand the taller hipped smokehouse
against its east wall; see [Toward greymantle: the
butcher](#toward-greymantle-the-butcher).

| Choice | Why |
|---|---|
| `smokehouse at: right of the house` | The Python's x 8 is the shop's wall, shared: Mason's shared wall is the house's, its windows closed. |
| `smokehouse box: 5 wide, 7 deep, 7 tall` | `HX0..HX1` with the shared x 8, `Z0..Z1`; walls Y 93..99, one room to the roof. |
| `roof: gable, ridge front to back, not steep, flush` (the shop) | The gable faces the street at 45 degrees; flush, its eaves stand on the side walls, as the Python's (whose verges still run a block past the gables). |
| `smokehouse roof: hip, flush, not steep` | From the eaves at Y 100 to the ridge at Y 102 over x 10, as `hip_cells`. |
| `smokehouse chimney: right, stone bricks, 3 wide, 1 back of the middle, with a hearth` | The breast on x 13 at z 6..8, the fire at `FIRE` (12, 7), its top 2 above the smokehouse's ridge: Y 104, `CHIM_TOP`. |
| `smokehouse doors: back and left` | The back door at x 10; the doorway into the shop in the middle of the shared wall (z 6, the Python's z 7), as one line moves every door it names. |
| `smokehouse walls: cobblestone` | The rubble mix's commonest stone, weathered by the theme. |

`tests/test_mason_butcher.py` checks the shop, its loft, cellar, band,
door, gable and windows, the smokehouse, its hip, doors and chimney, and
the lane and path against `butcher_kit.py`. Blocks that changed on
purpose: none in any other file.

### Step 64: posts in the open front

Added a place to the walls line's posts, for the stable's open front:
`step64_posts_in_the_open_front.mason.yaml` is the step 63b house with its
lean-to made a little stone stall, `shed walls: stone bricks, open at
the front, oak log posts every 2 in the open front`, and no corners line
(the corners are the walls' stone). The oak posts stand in the open
front only; the closed back and sides are plain stone.

The Python stable's front: spruce log posts between its stalls, a
spruce log lintel across them, and stone end and back walls with no
timber in them. Step 63b's posts went in every wall, as battens.

| Wording | Kept? | Why |
|---|---|---|
| `posts every 2 in the open front` | yes | The place says where the posts stand, on the part it marks; the step 63b log named this wording. |
| `at the front`, `along the front wall`, `at the front and back`, `on the sides` | same | What a reader says; the places are the open line's. |
| posts standing in the open walls only, with no place said | no | Step 63b's lean-to has battens in its closed walls on purpose; a rule would change its blocks. |
| a `posts:` line | no | The posts are part of the walls, on the walls line. |

| Choice | Why |
|---|---|
| the beam along an open side is the posts' block where posts stand in it | The stable's lintel is the posts' spruce, not the stone corners': a frame of one timber. With no posts, it is still the corners' block. |
| each storey of an open side opens from its own floor | Before, a storey above the ground one was cleared from the ground up, taking the ground storey's beam with it; no earlier file is open on two storeys. |

Every earlier file still compiles to exactly the same blocks.

### Refinement after step 64

Counted the stable's posts from the side they are laid out from, on the
step 64 house (`step64b_posts_from_the_right.mason.yaml`): the stall's posts
every 3 `from the right`, its one post 3 blocks in from the right corner.

The Python stable's posts are at x 4, 7 and 10 on a range x 2..13: a
tack bay 1 wide at the left, then three stalls 2 wide, each with its
posts. Counted from the left corner, every 3 puts them at 5, 8 and 11.

| Before | After | Why |
|---|---|---|
| posts always counted from the left (or front) corner | `from the right` (`from the back` on the sides) counts them from the other corner | The stable's stalls are laid out from the right, the odd bay at the left. |
| `from the left` or `from the right` on a part that is not posts: a block called that | "posts are counted from the left or front corner; 'from the right' ... counts them from the other" | Points the reader at the posts mark. |

| Wording | Kept? | Why |
|---|---|---|
| `from the right`, `counted from the right`, `from the right corner` | yes | What a reader says. |
| posts centred along the wall | no | A wall 10 between its corners can't centre posts every 3; and the earlier files' posts would move. |
| `posts at 2, 5 and 8` | no | Counting blocks, where `every 3` says the pattern. |

Every earlier file still compiles to exactly the same blocks.

### Step 65: a fence into the house

Added sides to the yard's fence and a rule for where it meets a
building, for the stable's paddock: `step65_fence_into_the_house.mason.yaml`
is the step 60 house moved to the back left of its yard (`at: 2 from
left, 9 from front`), `yard: ..., oak fence along the front and left,
gate`. The fence runs from the gate along the front and up the left
side, and ends at the house's front corner.

The Python stable's paddock: an oak fence on its front and its west
side, running into the stable range's corner; its east side is the
ward's curtain, so it has no fence there, and none behind the range.

| Wording | Kept? | Why |
|---|---|---|
| `oak fence along the front and left` | yes | Step 60's `along the front` with more places, `and` joining them as on the walls line's `open at the front and back`. |
| `at the front and the left side`, `on the sides` | same | What a reader says. |
| `oak fence, no fence on the right` | no | Says what isn't there; the places say what is. |
| a fence that runs into a building ends there, with no word | yes | It is what a fence does; the step 60 rule stopped with "the fence would run into the house". |
| `oak fence to the house` | not yet | The stable needs no more than sides and the rule; a fence ending in line with a building comes with the apiary. |

| Choice | Why |
|---|---|
| the fence is two runs from the opening, each round to the back's middle, each ending at the first building it meets | A fence is built from the gate out: where one meets a wall it stops, and nothing is left dangling behind the building (the stable has no fence behind its range). With no building on the edge, the two runs make step 60's ring, block for block. |
| a run meets a building in its footprint: the box, a wing, a tower outside, a second building | Eaves overhang a fence. A step, a patio or a chimney in the way is still a mistake. |
| a gate needs the front among the sides | The gate hangs where the path comes in, in the front edge. |

Every earlier file still compiles to exactly the same blocks.

### Refinement after step 65

Walled the step 65 paddock in stone (`step65b_walled_along_the_sides.mason.yaml`):
`walled along the front and left`, a wall 2 tall on those sides, ending
at the house, its gate where the path comes in.

| Before | After | Why |
|---|---|---|
| `walled along the front` (and `fenced ...`) read as a ground called that | a wall (or fence) on those sides | `walled` stands for `wall` everywhere else on the line; its places should follow it too. |
| `paddock:` (`pen:`, `enclosure:`) said "the ground round the house goes on the yard line" | "a paddock is the yard, fenced: write it on the yard line, like 'yard: grass, oak fence along the front and left, gate'" | The word a reader reaches for for a stable's yard points to the line and the wording. |
| `along the front, left and right` in the reference | left out | `and` is a comma, so the line would read 'left' as a ground; two places joined by `and` (or `the sides`) is what the line takes. |

Every earlier file still compiles to exactly the same blocks.

### Greymantle 21: the stable

Steps 64 and 65 let the stable be written: its open front on spruce
posts, and its paddock fence on two sides running into the range; see
[Toward greymantle: the stable](#toward-greymantle-the-stable).

| Choice | Why |
|---|---|
| `box: 12 wide, 5 deep, 3 tall, 1 tall upstairs` with `storeys: 2` | `wall_h` 4 over the base course is walls y 0..4; `loft_y` 3 puts the loft floor at y 3, a half storey of one row above it. |
| `walls: open at the front, spruce log posts every 3 from the right in the open front` | The open timber front: the posts at the partition and the stall dividers, counted from the right corner (the tack bay is the odd one at the left), and the lintel of the same timber at the ground storey's top row. |
| `corners: stone bricks` | The end walls' stone runs round the corners; the theme's dark oak posts would stand at them. |
| `roof: gable, not steep` | A low gable, a row a block: the ridge at y 7 as the Python's, the front eave over the stall front. |
| `yard: grass, gravel lane 2 wide, oak fence along the front and left, gate` | The fence role (oak) on the usable area's edge (z 2, x 2), into the range's corner; the east side is the ward's curtain. The lane is the ward's border round the module. |

`tests/test_mason_stable.py` checks the range, the loft floor, the posts
and lintel, the gable's ridge and front eave, and the paddock's fence
against the Python form. A rule changed on the way (step 64's fix):
a post in an open wall stands from the floor to the top beam, through the
foot's row and the floor's edge. Blocks that changed on purpose: none in
any other file.

### Step 66: a fence to the shed

Added a building for the yard's fence to run to (the apiary's gap):
`step66_fence_to_the_shed.mason.yaml` is the step 60 house with a stone
lean-to in the back left of its yard, open at the front (`shed walls:
stone bricks, open at the front`), and `yard: ..., oak fence to the
shed, gate`. The yard's back edge is the lean-to's front row: the left
side runs into its front-left corner, the back edge from the right side
into its right wall, and the lean-to's back stands outside the fence.

The Python apiary has its fence meet the shed rather than surround it; its
spruce fence runs into the two front corners of the beekeeper's lean-to
and stops there, a back fence along the lean-to's front line (z 11) and
a flower bed outside it beside the lean-to.

| Wording | Kept? | Why |
|---|---|---|
| `oak fence to the shed` | yes | What the owner said ("the fence hit the shed"), on the fence's own part; a second building's name already says which. |
| `up to the shed`, `as far as the shed`, `running to the shed`, a part of its own `to the shed` | same | What a reader says. |
| `oak fence 10 deep` | no | Counting blocks for what a reader sees as "up to the shed"; it would break when the shed moves. |
| `shed at: ..., in the fence` on the shed's line | no | The fence is the yard's fact: one line says where it runs. |
| a fence that goes round a building in its way | no | Step 65's rule: a fence that meets a building ends there. |

| Choice | Why |
|---|---|
| the back edge is the building's front row (its z0) | The apiary's back fence is on the lean-to's front line, z 11; the side fences meet its front corners. |
| each run goes all the way round to the opening's other side, ending where it meets a building | With step 65's runs to the back's middle, the back run from the right stopped at the middle and left a gap (x 7) between it and the lean-to; going all the way, it reaches the lean-to's wall. With no building in the way the two runs are the same ring, so every earlier file keeps its blocks. |
| a run that meets a building stops even on a side the fence isn't on | The stable's run up its unfenced east side meets the range, so nothing is built behind it on the west. |
| `to the house` | The house is a building the fence can run to. |

Every earlier file still compiles to exactly the same blocks.

### Refinement after step 66

Turned the step 66 lean-to to face the yard
(`step66b_high_at_the_front.mason.yaml`): `shed roof: shed, spruce, flush,
high at the front`, tall over its open front and falling to its back
wall, as the apiary's beekeeper's lean-to ("make the apiary roof slant
the other way, tall part in the front").

| Before | After | Why |
|---|---|---|
| "a shed roof can only be high at the back so far" | `high at the front` rises to the front; the sides still say how to write it | The apiary's lean-to; its open front faces into the yard under the high edge. |
| the step pictures said "back edge at y = 4" for every shed | "front edge" for one high at the front | The label says what the picture shows. |

| Wording | Kept? | Why |
|---|---|---|
| `high at the front`, `rising to the front` | yes | The words a shed roof already had for its back. |
| `sloping to the back` | no | Which way it falls is the same fact as which side is high; one wording each way is enough. |
| `high at the left` (or right) | not yet | No greymantle module has one. |

Every earlier file still compiles to exactly the same blocks.

### Greymantle 22: the plate under a lean-to's high edge

Writing the apiary's lean-to (open at its high front) showed the beam
along an open high side standing at the posts' top, under a gap of open
rows, the roof's high edge on nothing. A beam is the plate the roof
stands on, so along a shed roof's high side, when that side is open, it
now goes up under the roof's edge; a post in that side is carried up to
it.

The watch tower's shed (open all round, high at the back) gets the
Python's plate under its high edge at y 4, which its "What differs"
table listed. Blocks that changed on purpose: `watch_tower.mason.yaml` (the
shed's back beam from y 2 to y 4) and `step66b_high_at_the_front.mason.yaml`
(the lean-to's front beam from y 1 to y 3, re-pinned). Every other file
still compiles to exactly the same blocks.

### Greymantle 23: the apiary

Steps 63, 66 and 66b let the apiary be written: the hive shelter open on
its posts is the house, and five lines named `lean-to` stand the
beekeeper's lean-to in the back-left corner, the yard's fence running to
it; see [Toward greymantle: the apiary](#toward-greymantle-the-apiary).

| Choice | Why |
|---|---|
| the shelter as the house, the lean-to a second building | The yard's path and gate are the shelter's (in front of its middle); the lean-to stands half out of the yard, as `fence to the lean-to` says. |
| `box: 8 wide, 6 deep, 5 tall` with `walls: open` | `POST_X`, `POST_Z`; `POST_H` 4: posts y 0..3, the beam ring in the top row at y 4. |
| `roof: gable, flush, not steep` | `ROOF_PITCH` 1 and no overhang: eaves at y 5 on the beams, the ridge rows z 6 and 7 at y 7. |
| `yard: ..., fence to the lean-to, gate` | `FENCE_Z` 2 and `LEANTO_Z0` 11; the fence and gate the theme's spruce, the Python's `timber_fence`. |
| `lean-to box: 5 wide, 3 deep, 2 tall` | `LEANTO`; `LEANTO_BACK_H` 2: the back wall y 0..1, the roof's low edge on it at y 2. |
| `lean-to corners: stone bricks` | The stone walls run round the corners; the theme's dark oak posts would stand at them. |
| `lean-to roof: shed, spruce, flush, high at the front` | `LEANTO_SLOPE` '-z': the theme's steep lean-to climbs a row a block, y 2 at the back to 4 at the open front, as `leanto_roof_y`. |

`tests/test_mason_apiary.py` checks the posts, the beam ring, the
gable's eaves and ridge, the lean-to's walls, roof rows and open front,
and the fence block for block against `apiary.py`. Blocks that changed on
purpose: none in any other file (the lean-to's plate came with
Greymantle 22).

### Step 67: a lookout on the roof

Added a place for a second building, on the house's roof, for the watch
tower's lookout (its roof on four posts over the deck):
`step67_lookout_on_the_roof.mason.yaml` is the step 58 house made 7 x 7 and
two storeys, with `lookout box: 7 wide, 7 deep, 4 tall`, `lookout at: on
the roof`, `lookout walls: open`, `lookout corners: oak logs` and
`lookout roof: hip, spruce, flush`. Four oak posts stand on the deck at
its corners, through the corner merlons, a beam ring on them, and a
spruce pyramid over the walk.

| Wording | Kept? | Why |
|---|---|---|
| a second building `at: on the roof` | yes | The lookout is a small building of its own: its size, its open walls on posts and its own roof are each a line it already has, named `lookout`. Only where it stands is new, on the line for that. |
| `on the deck`, `on the house's roof`, `on top of the house` | same | What a reader says. |
| a mark on the roof line, `roof: flat, ..., spire on posts 5 tall` | no | The roof line would carry a second roof's style, posts and height: several facts on one line, and only a spire's shape. |
| a `lookout:` word | no | Another word for what a building already says: a size, walls, a roof. A later rooftop shed or belfry is a building on the roof too. |
| `storeys: 4`, the top one open | no | The lookout's roof is not the house's, and its storey would be the tower's full width with no deck round it to stand on later. |

| Choice | Why |
|---|---|
| in the middle of the top storey's deck | The watch tower's roof posts stand on the shaft's corners; a smaller lookout centres itself. |
| its floor at the deck's walking level | The deck's slabs are its floor; open all round, it has none of its own. |
| its blocks win over the parapet's | The posts stand where the corner merlons were, as the watch tower's stand at the walk's corners. |
| a flat roof, no spire, no bigger than the deck | A building stands on a deck, and one thing stands in its middle. |

Every earlier file still compiles to exactly the same blocks.

### Refinement after step 67

Stood the step 67 lookout's roof on its posts alone
(`step67b_no_beam.mason.yaml`): `lookout walls: open, no beam`. The posts
rise to the top row, nothing between them, the hip roof's eaves on the
posts, the walk open up to the roof.

The watch tower's lookout roof stands on four dark oak posts with no
beam ring: `ROOF_CLEAR` 5 (stated by the owner) clear rows from the deck
to the eaves. With a beam in the top row, a lookout 5 tall has 4 clear
under it, and a lookout 6 tall puts its roof a row too high.

| Before | After | Why |
|---|---|---|
| an open wall always had a beam along its top | `no beam` (`without a beam`, `no plate`) leaves it out | The owner's 5 clear rows under the lookout's eaves. |
| `no beam` on closed walls | "the beam runs along the top of an open wall: write it like 'walls: open, no beam'" | Points to the part it marks. |
| a `lookout:` (or `belfry:`) line said "unknown word" | "a lookout on the deck is a building of its own on the roof: name its lines, like ..." | The word a reader reaches for points to the wording. |

| Wording | Kept? | Why |
|---|---|---|
| `open, no beam` on the walls line | yes | The beam is part of an open wall, said where the wall is. |
| `roof: hip, on the posts` | no | The roof line would say what the walls have. |

Every earlier file still compiles to exactly the same blocks.

### Greymantle 24: the watch tower's lookout roof

Steps 67 and 67b gave the watch tower its lookout roof: four lines named
`lookout`, a building 7 x 7 and 5 tall on the tower's deck, open on the
theme's dark oak posts with no beam, under a low hip, the pyramid.

| Choice | Why |
|---|---|
| `lookout box: 7 wide, 7 deep, 5 tall` | `ROOF_W` 7 (the walk inside the parapet, the shaft's 7 x 7), `ROOF_CLEAR` 5 (the owner's): the posts y 21..25. |
| `lookout at: on the roof` | The posts stand on the deck at the shaft's corners, the lookout in the deck's middle. |
| `lookout walls: open, no beam` | Four posts and nothing between, the roof on them, as the Python's; the posts are the theme's corners, dark oak (the Python's `beam` role). |
| `lookout roof: hip, flush, not steep` | A pyramid of the theme's deepslate tiles, a row a ring, from `ROOF_Y` 26 to 29, its eaves in line with the posts. |

`tests/test_mason_watch_tower.py` checks the posts block for block and
the pyramid's rings against `watch_tower.py`. Blocks that changed on
purpose: `watch_tower.mason.yaml` only (the lookout added; the corner merlons
at y 21 are its posts). Every other file still compiles to exactly the
same blocks.

### Step 68: the yard in from the edge

Added a yard set in from the site's edge with no lane, for the stable:
`step68_in_from_the_edge.mason.yaml` is the step 65 house with `yard: grass,
dirt path to the door, 2 in from the edge, oak fence along the front and
left, gate`. The fence stands where it stood inside step 65's lane, the
grass runs to the site's edge.

The Python stable's paddock fence stands on its plot's usable edge, 2 in;
the 2 blocks round it are the ward's border, laid by the ward, not the
stable, so on its own the stable has grass there. The Mason stable said
`gravel lane 2 wide` to put the fence there, and drew a lane the Python
doesn't have.

| Wording | Kept? | Why |
|---|---|---|
| `2 in from the edge` | yes | Says where the yard's edge is, which is the fact; the ground needs no word. |
| `2 blocks in from the site's edge`, `set 2 in from the edges` | same | What a reader says. |
| `grass lane 2 wide` | no | Needs no code, but calls a strip of lawn a lane; the reader sees no lane. |
| `oak fence 2 in` on the fence's part | no | The path starts at the same edge, and a wall stands there too: the yard's edge is the yard's fact. |
| `inset 2`, `margin 2` | no | Layout words a reader on a phone may not use. |

| Choice | Why |
|---|---|
| the edge is where a lane as wide would put it | A file can swap a lane for grass and keep its fence, path and gate where they were. |
| a lane and `in from the edge` together is an error | Both say where the yard's edge is. |

Every earlier file still compiles to exactly the same blocks.

### Refinement after step 68

Walled the step 68 paddock (`step68b_walled_in_from_the_edge.mason.yaml`):
`walled along the front and left, 2 in from the edge`, the wall where
the fence stood, grass all round it.

| Before | After | Why |
|---|---|---|
| `oak fence 2 in from the edge` in one part: "'... ' is extra" | "the yard's edge is a part of its own ...: write it like 'oak fence, 2 in from the edge'" | The edge is the yard's, for the fence, the wall and the path alike; the message points to the part. |
| `site: 1x1 chunks, 2 in from the edge`: "site should look like ..." | "how far in the yard stands goes on the yard line" | The site is the plot; where the yard stands on it is the yard's fact. |
| the plan said nothing of the edge with no lane | a label "Yard's edge: 2 blocks in from the site's edge, no lane" | With no lane, nothing on the ground shows where the edge is. |

Every earlier file still compiles to exactly the same blocks.

### Greymantle 25: the stable with no lane

Step 68 took the gravel lane out of the stable: `yard: grass, 2 in from
the edge, oak fence along the front and left, gate`. The Python stable
builds no ground of its own outside its paddock; the border round its
module is the ward's, so on its own module it stands in grass. Its
paddock fence stays on z 2 and x 2. `tests/test_mason_stable.py` checks
there is no gravel. Blocks that changed on purpose: `stable.mason.yaml` only
(the lane's gravel is grass). Every other file still compiles to exactly
the same blocks.

### Step 69: a gate placed

Added a width and a place to the yard's gate, for the stable's and the
apiary's gates: `step69_gate_placed.mason.yaml` is the step 68 house with no
path and `gate 2 wide, 9 from left`, a pair of oak gates in the front
fence at x 9 and 10, off the door's line.

The Python stable's paddock gate is 2 wide at x 9..10, where its lane
comes in; the apiary's is 1 wide at x 7, a block left of its shelter's
middle. Mason hung a gate where the path came in, as wide as the path,
in line with the front door (the middle of the house with none).

| Wording | Kept? | Why |
|---|---|---|
| `gate 2 wide, 9 from left` | yes | The owner's wording; `from left` counts as `at:` does, from the site's edge. |
| `2 wide gate 9 from left`, `gate, 2 wide, 9 from left`, `gate 3 from right`, `3 blocks from the right edge` | same | What a reader says; a place on its own is the gate's, as a size on its own is the one part that can take it. |
| `gate 1 left of the middle` | no | The middle of what: the yard, the site or the house? `from left` names its edge. |
| `gate at the lane` | no | The stable's lane is the ward's, not the stable's; a count says where. |
| `gate 7 from the yard's left` | no | Counted from the site's edge, as every other place on the site. |

| Choice | Why |
|---|---|
| the path comes in through the gate | A path that missed its gate would cross the fence; the apiary's path runs straight in at its gate. |
| the gate is at least as wide as the path | The path goes through it. |
| the gate stands between the yard's front corners | A gate in a corner has no fence to hang on. |

Every earlier file still compiles to exactly the same blocks.

### Refinement after step 69

Walled the step 69 paddock and gave it its path again
(`step69b_wide_gate_round_the_path.mason.yaml`): `gate 3 wide, 4 from left`
round a 1-wide path to the door, which comes in through the gate's
middle block.

| Before | After | Why |
|---|---|---|
| `gate 3 from front`: "'...' is extra" | "the gate hangs in the yard's front edge, so count it from the left or right edge of the site" | The gate is in the front edge; only a count along it says where. |
| the gate's label said "where the path comes in" | "3 wide, x = 4 to 6" for a gate with a width or a place | The label says what Mason worked out. |
| a path in a wider gate | in the gate's middle, the extra block on the left | As a path is centred on the steps. |

Every earlier file still compiles to exactly the same blocks.

### Greymantle 26: the stable's and the apiary's gates

Step 69 hung both gates where the Python's hang: the stable's `gate 2
wide, 9 from left`, a pair at x 9..10 (its `gate_x`), and the apiary's
`gate 7 from left` (`GATE_X`), its dirt path now in through the gate at
x 7, as `PATH_FRONT`, where it ran at x 8. `tests/test_mason_stable.py`
and `tests/test_mason_apiary.py` check the gates (and the apiary's path)
against the Python. Blocks that changed on purpose: `stable.mason.yaml` and
`apiary.mason.yaml` only. Every other file still compiles to exactly the same
blocks.

### Step 70: flush at some sides

Added sides to `flush`, for the stable's roof: `step70_flush_at_the_sides.mason.yaml`
is the step 2 house with `roof: gable, oak, flush at the back and sides`,
the gable ends in line with the side walls and the back eave with the
back wall, only the front eave a block out.

The Python stable's gable overhangs its open front (`eave_front`) and is
flush at the back and at both gables; the butcher's shop roof is the
other way, flush at its eaves on the sides and a block past at its
gables, front and back.

| Wording | Kept? | Why |
|---|---|---|
| `flush at the back and sides` | yes | The owner's wording; `flush` already said "no overhang", and the places say where, as on the walls line's `open at the front`. |
| `overhang at the front` (`overhanging`, `with an overhang at the front only`) | same | Says it the other way round, naming the sides that keep it; for a reader who sees the one eave. |
| `flush at the sides` | yes | The left and right walls, as `sides` means everywhere else. |
| `flush at the gable ends`, `flush at the eaves` | no | Which walls those are depends on the ridge; the four walls are what every other line names. |
| `no front overhang` | no | Says what isn't there, and `no overhang` already means every side. |

| Choice | Why |
|---|---|
| a flush side takes away only the blocks outside its wall | Every row over the walls stays where it was, so the ridge and a chimney's top don't move; `flush` all round builds exactly what it did. |
| `flush` and `flush at ...` together is an error | `flush` is every side. |

Every earlier file still compiles to exactly the same blocks.

### Refinement after step 70

Turned the step 70 gable to face the front
(`step70b_turned_flush_at_the_sides.mason.yaml`): `ridge front to back, flush
at the sides`, the eaves now on the side walls and in line with them, the
gables over the front and back a block out, as the butcher's shop roof.

| Before | After | Why |
|---|---|---|
| `overhang of 2`, `eaves:` said "for none, 'flush'" | they add "or for some sides, 'flush at the sides'" | The reader who wants one eave out finds the wording. |

| Choice | Why |
|---|---|
| the sides stay the box's when the ridge turns | `flush at the sides` means the left and right walls whether they carry eaves or gables, as `sides` does on every other line. |

Every earlier file still compiles to exactly the same blocks.

### Greymantle 27: roofs flush at some sides

Step 70 gave three roofs the overhang the Python's have: the stable's
`flush at the back and sides` (every slate tile where the Python's is),
the butcher's shop `flush at the sides` (its verges a block past the
gables at z 2 and 10, its eaves on the side walls), and the watch
tower's shed `overhang at the right` (its spruce roof x 1..5, a block
past the right side, flush at its front and back, clear of the yard
wall). The tests check each against the Python. Blocks that changed on
purpose: `stable.mason.yaml`, `butcher.mason.yaml` and `watch_tower.mason.yaml` only.
Every other file still compiles to exactly the same blocks.

### Step 71: posts on piers

Added a pier under each corner post, for the apiary's shelter:
`step71_posts_on_piers.mason.yaml` is the step 63 house with `shed corners:
spruce logs on stone bricks`, each of the open shed's posts a stone brick
block at the ground and spruce logs above it, the beam the posts' spruce.

The Python apiary's shelter stands on four spruce posts, each on a stone
brick pier block (`PIER_H` 1), under a dark oak beam ring. Mason's posts
were one block from the ground to the beam.

| Wording | Kept? | Why |
|---|---|---|
| `corners: spruce logs on stone bricks` | yes | The issue's wording, on the corners line: the pier is part of the post, as `upstairs` is. |
| `on stone brick piers`, `on piers of stone bricks`, `on a stone brick pier` | same | What a reader says. |
| `walls: open, spruce posts on stone piers` | no | The posts of an open building are its corners; the walls line already names the posts along a wall, and two lines would name the same post. |
| `piers: stone bricks` | no | A word for one block of a post. |
| `on stone bricks 2 tall` | not yet | Every greymantle pier is one block. |

| Choice | Why |
|---|---|
| the pier is the post's lowest block, at the walking level | The apiary's pier is y 0, the post y 1..3, the beam y 4: the storey keeps its height. |
| not with `standing out` | A pilaster stands from the ground already. |
| `on the upper storey` still points to `upstairs` | The pier is a block, never a storey. |

Every earlier file still compiles to exactly the same blocks.

### Refinement after step 71

Gave the step 71 shed a beam of another wood
(`step71b_beam_of_another_wood.mason.yaml`): `shed walls: open, dark oak log
beam`, spruce posts on stone piers under a dark oak beam, as the
apiary's shelter.

| Before | After | Why |
|---|---|---|
| an open wall's beam was the posts' block, or the corners' | `dark oak log beam` names its own | The apiary's posts are spruce and its beam ring dark oak; the issue's second half. |
| `oak beam` on closed walls: "'...' is extra" | "the beam runs along the top of an open wall: write it like 'walls: open, dark oak log beam'" | Points to the part it marks. |

| Wording | Kept? | Why |
|---|---|---|
| `walls: open, dark oak log beam` | yes | The beam is part of an open wall, said where `no beam` is. |
| `beam of dark oak logs`, `a dark oak log plate` | same | What a reader says. |
| `corners: ..., dark oak beam` | no | The corners line is the posts; the beam lies along the walls. |

Every earlier file still compiles to exactly the same blocks.

### Greymantle 28: the apiary's posts on piers

Step 71 and its refinement gave the apiary's shelter its frame: `walls:
open, dark oak log beam` and `corners: spruce logs on stone bricks`, the
spruce posts on stone brick piers under a dark oak ring, every post,
pier and beam block where the Python's is.

| Choice | Why |
|---|---|
| a beam of its own block lies over the corner posts too | The Python's beam ring is whole, dark oak at the corners, the posts stopping under it; with the posts' or the corners' own block nothing changes. |

`tests/test_mason_apiary.py` checks the piers, the posts and the ring.
Blocks that changed on purpose: `apiary.mason.yaml`, and
`step71b_beam_of_another_wood.mason.yaml` (its shed's beam now over its
corner posts, re-pinned). Every other file still compiles to exactly the
same blocks.

### Step 72: a corbelled deck

Added corbels to a flat roof's parapet, for the watch tower's lookout
platform: `step72_corbelled_deck.mason.yaml` is the step 58 house with `roof:
flat, oak, parapet, crenellated, corbelled 1 out`, a ring of stone bricks
outside the walls' top row on upside-down stone brick stairs, the
crenellated parapet on the ring.

The Python watch tower's top steps out a block all round (`OVERHANG` 1),
a 9 x 9 platform over its 7 x 7 shaft: a course of deepslate brick
stairs, a deepslate brick ring on it level with the shaft's top, and the
parapet on that ring, so the roof's posts stand clear inside it.

| Wording | Kept? | Why |
|---|---|---|
| `corbelled 1 out` | yes | The owner's wording, on the roof line beside `parapet`, which it carries. |
| `corbelled out 1`, `corbelled` (1 out) | same | The issue's wording, and the plain mark. |
| `on deepslate brick corbels`, `corbelled 1 out on deepslate bricks` | yes | The corbels' block, which the Python's are; the walls' when left out. |
| `machicolated` | no | Machicolations are holes between corbels; the tower's course is solid. |
| a `corbels:` line | no | The corbels are part of the deck's edge, said on the roof line. |
| `jetty: 1 block all round` on the roof | no | A jetty carries a storey; this carries the parapet alone. |

| Choice | Why |
|---|---|
| the ring at the walls' top row, the corbels under it | As the Python: the edge level with the shaft's last row, the course a row below, the parapet above. |
| 1 out only | Every greymantle corbelled deck steps out one block. |
| not with a wing or a tower | The ring would run through them. |

Every earlier file still compiles to exactly the same blocks.

### Refinement after step 72

Stood the step 67b lookout on a corbelled deck
(`step72b_lookout_on_a_corbelled_deck.mason.yaml`): `roof: flat, oak,
parapet, crenellated, corbelled 1 out, on deepslate brick corbels`. The
parapet is now outside the walls, so the lookout's posts stand on the
walk at the walls' corners, clear of the merlons, where step 67's took
the corner merlons' place.

| Before | After | Why |
|---|---|---|
| a `corbels:` (or `machicolations:`, `platform:`) line: "unknown word" | "the corbels go on the roof line, under the parapet, like 'roof: flat, stone bricks, parapet, corbelled 1 out'" | The word a reader reaches for points to the line. |
| the step pictures had no label for the course | "Corbels: deepslate brick stairs, the deck 1 block out all round at y = 8" | The label says the block and where the deck's edge is. |

Every earlier file still compiles to exactly the same blocks.

### Greymantle 29: the watch tower's corbelled platform

Step 72 gave the watch tower its lookout platform: `roof: flat, stone
bricks, parapet, crenellated, corbelled 1 out, on deepslate brick
corbels`, a 9 x 9 deck on a deepslate brick course and edge ring, the
crenellated parapet on the ring. The lookout's four posts now stand on
the walk at the shaft's corners, clear of the merlons, as the Python's
roof posts do. `tests/test_mason_watch_tower.py` checks the course, the
edge ring and the parapet's ring against `watch_tower.py`. Blocks that
changed on purpose: `watch_tower.mason.yaml` only. Every other file still
compiles to exactly the same blocks.

### Step 73: a cellar under the whole site

Dug a cellar under the whole plot (#170), for the stonemason's vault and
the logging hut's basement, each under its whole 16 x 16 plot:
`step73_cellar_under_the_site.mason.yaml` is a two-storey house on the
ground with `cellar: 3 tall, under the whole site` and a yard with a
lane. The cellar's walls stand on the site's edge, its floor goes out to
them, and the ground (the grass, the lane and the path) stays over it as
its ceiling; the ladder down is where it was.

| Wording | Kept? | Why |
|---|---|---|
| `under the whole site` | yes | Mason's name for the plot is the site (`site: 1x1 chunks`). |
| `under the whole plot`, `under the site`, `under the plot` | same | The issue's wording, and shorter. |
| `whole-plot cellar`, `cellar: 4 tall, 16 wide, 16 deep` | no | A size says nothing a site doesn't; the cellar would be placed by hand. |
| a `vault:` word | no | A vault is a cellar; one word for one part. |

| Choice | Why |
|---|---|
| the ground its ceiling round the house | One rule for the headroom: counted from the ground, as under a house on the ground. The Python's vault has a slab under its pad as well; that is a ceiling 2 thick, said if ever needed. |
| the walls on the site's edge, not in from it | As both Python vaults: the ring on the plot's edge, rows 0 and 15. |
| the ladder where it was | The way down still comes into the house. |

Every earlier file still compiles to exactly the same blocks.

### Refinement after step 73

Gave the cellar a block of its own (`step73b_cellar_of_its_own_block.mason.yaml`:
`cellar: 3 tall, under the whole site, deepslate bricks`), as both
Python vaults have deepslate brick walls under stone or timber houses.

| Before | After | Why |
|---|---|---|
| the cellar's walls were always the house's walls' block | a block on the cellar line is its walls' and floor's (`deepslate bricks`, `of deepslate bricks`) | The vaults under greymantle houses are deepslate; one block on the line it belongs to, as on every other part's line. The floor goes with it: a workshop's spruce floor is no vault floor (the stonemason's showed it). |
| `vault:` and `undercroft:` were "unknown word" | they are `cellar:`, as `basement:` is | The word the stonemason's README uses; reversing step 73's "no": it is another name for the same part, not a second word. |

| Alternative | Why not |
|---|---|
| `cellar walls: deepslate bricks` | Reads as a second building called "cellar". |
| the theme gives the cellar a block | Every greymantle cellar so far (the tavern's, the cottage's) is the walls' block; a theme block would change them. A file says it. |

Every earlier file still compiles to exactly the same blocks.

### Greymantle 30: the stonemason

Step 73 and its refinement made the **stonemason** writable: its
workshop is a plain one-storey box, and its vault a cellar under the
whole plot of deepslate bricks (`cellar: 4 tall, under the whole site,
deepslate bricks`). `scenes/greymantle/stonemason/stonemason.mason.yaml`
follows the Python's measurements; its roof matches row for row.
`tests/test_mason_stonemason.py` checks the footprint, walls, quoins,
vault ring, door, windows and roof against `styles/greymantle.json`.
No other file's blocks changed.

### Step 74: a patio at a side

Laid a patio along a side wall, for the logging hut's covered log yard
beside the hut: `step74_patio_at_a_side.mason.yaml` has `patio: left, 3 deep,
spruce, roofed` and `doors: front and left`. The deck runs the left
wall's length, 3 out; its lean-to falls away from the wall to a post at
each outer corner.

| Wording | Kept? | Why |
|---|---|---|
| `patio: left` (`right`) | yes | The place words every other line uses; the patio line already took `front`. |
| `3 deep` | yes | How far it stands out from its wall, as at the front. `3 wide` and `3 out` read the same, for a side. |
| `patio: back` | not yet | No module asks for it; it would meet the back door's steps. |
| a `lean-to:` word | no | A lean-to on posts over a deck is the patio, roofed. |
| a second building `log yard box: ...` | no | It has no walls of its own; the patio already says deck, roof and posts. |

| Choice | Why |
|---|---|
| the box's whole depth | As a front patio is the box's whole width. |
| only on a box on the ground so far | Steps down a side deck's edge are a rule of their own; both modules that want it stand on the ground. |
| the railing open in line with the side door | As a front railing opens at the front steps. |

Every earlier file still compiles to exactly the same blocks.

### Refinement after step 74

*Since [step 137](#step-137-a-roofs-pitch) the patio's `steep` is `pitch normal` (all stairs), its default `pitch low`.*

Gave a patio's roof the steep pitch the logging hut's log yard has
(`step74b_steep_patio_roof.mason.yaml`: `patio: left, 3 deep, spruce, roofed,
steep`, on the step 74 house a block taller so the posts keep 2 blocks).

| Before | After | Why |
|---|---|---|
| a patio's roof always climbed a block for every two, stairs and slabs | `steep` makes it climb a block for every one, all stairs | The Python log yard's lean-to falls 5, 4, 3 from the hut's wall; `steep` is the roof line's word for twice as fast, marking the patio's roof here. |
| the side cut's label said "stairs and slabs" whatever the roof | "a block up for every one" for a steep one | The label says what was built. |

| Alternative | Why not |
|---|---|
| the theme's `steep` on the patio roof too | Every themed front patio (the cottage's porch) would change; the theme marks the roof line only. |
| `pitch 45` | A number nobody counts in blocks. |

Every earlier file still compiles to exactly the same blocks.

### Greymantle 31: the logging hut

Steps 73 and 74, with their refinements, made the **logging hut**
writable: its basement is a cellar under the whole plot, and its covered
log yard a steep patio along its side (`patio: left, 3 deep, coarse dirt,
roofed with dark oak, steep`). The file is the Python plot turned round,
so its door faces the front. Its roof and lean-to match the Python's row
for row. `tests/test_mason_logging_hut.py` checks the footprint, walls,
roof, log yard, doors, hearth and cellar against `styles/greymantle.json`
and `buildings/logging_hut.json`. No other file's blocks changed.

### Step 75: towers at every corner

Raised a tower in several corners at once (#200), for the banks' corner
towers and the tall tower house's turrets:
`step75_towers_at_every_corner.mason.yaml` is an 11 x 11, two-storey house
with a crenellated flat roof and `tower: every corner, 3 wide, 3
storeys`: four 3 x 3 towers a storey above the deck, each with its hip
roof, the parapet running between them.

| Wording | Kept? | Why |
|---|---|---|
| `every corner` | yes | The issue's wording. |
| `each corner`, `all four corners`, `the four corners` | same | What a reader says for the same thing. |
| `front left and back right` | yes | Corners named as on every other line, `and` a comma; each named once. |
| a second `tower:` line, or `tower 2:` | no | One fact per line: the towers are alike, so one line says them. |
| `towers: 4` | no | Four of what, where: the corners say it. |

| Choice | Why |
|---|---|
| all alike | Every greymantle building with corner towers has them the same; towers that differ would be second buildings. |
| a block of the box between two on one side | So the box's roof or parapet shows between them; less and they would be one wall. |
| not `outside` so far | Each tower outside would push the house along the site; no module asks for it. |

Changed on purpose: `tower: front left, back right, ...` used to be an
error ("'back right' is extra"); it now raises both. Every earlier file
still compiles to exactly the same blocks.

### Refinement after step 75

Named a pair of corners in two words (`step75b_towers_at_the_front_corners.mason.yaml`:
`tower: the front corners, 3 wide, 4 storeys, spire`, two spired towers
rising through a gable's front slope).

| Before | After | Why |
|---|---|---|
| two towers at the front: `front left and front right` | `the front corners` (`back`, `left`, `right`; `both front corners`, `the front two corners`) | How a reader says it, as a bank's or a church's front pair. |
| `at every corner`, `in the front left`: "extra" | `at` and `in` may come in front of the corners | They read naturally on a tower line. |

Every earlier file still compiles to exactly the same blocks.

### Step 76: a cross wing

Joined a wing to the middle of the box's back wall, its roof crossing the
box's ridge, for the greymantle Nether portal hall's bay:
`step76_cross_wing.mason.yaml` is a 9 x 6 hall with `wing: back, 5 wide, 4
deep`, a T-shaped plan whose two gables cross at the same height.

| Wording | Kept? | Why |
|---|---|---|
| `wing: back` | yes | The wing line's place words; a wing on the back is the third place a wing can be. |
| `5 wide, 4 deep` | yes | As for every box: wide along x, deep along z. A side wing's `wide` is already how far it sticks out along x; a back wing's `deep` is how far it sticks out along z. |
| `cross wing:` as a word of its own | no | It is the wing, put somewhere else; one word for one part. |
| `roof: gable, cross-gabled` | no | The roof follows from where the wing is: a wing's roof always runs out from the box. |
| `wing: front` | not yet | No module asks for it; it would meet the front door, steps, patio and jetty. |
| `wing: back, ..., at the left` (an L) | not yet | No module asks for it; the middle is what the portal hall needs. |

| Choice | Why |
|---|---|
| in the middle of the back wall | As the portal hall's bay; a door's middle rule when the widths can't be centred. |
| no wider than the box | A wing wider than the box would be the box. |
| the box's roof left out over the wing, the wing's gable built over the box's roof on the shared wall | The Python portal hall's rule: the hall's roof stops at the bay, and the bay's front gable rises out of it. The same rule gives a lower wing's roof under the box's slope. |
| no lean-to on a cross wing | A lean-to against the back wall would be a shed roof of the wing; no module asks for it. |

`_roof_on`'s `keep_out` now takes the column's x and z, so a roof can stop
over part of the box. Every earlier file still compiles to exactly the
same blocks.

### Refinement after step 76

Gave a cross wing walls of their own height, as the portal hall's bay
stands taller than its hall (`step76b_taller_cross_wing.mason.yaml`: `wing:
back, 7 wide, 4 deep, 7 tall` on the step 76 hall, its gable rising out of
the hall's back slope to a ridge 4 above the hall's).

| Before | After | Why |
|---|---|---|
| a wing was the box's height, or whole storeys lower; `7 tall` on the wing line was an error | `7 tall` gives a wing at the back its own wall height | The bay's walls are 10 rows to the hall's 7; storeys can't say that. `tall` is the box line's own word for the same thing. |
| the box's roof was always left out over a cross wing | only over a wing as tall or taller | A lower wing tucks under the box's back eave. |

| Alternative | Why not |
|---|---|
| `taller`, `3 taller` | A height said the way the box says it is one rule to learn. |
| own height on a side wing | A side wing's roof stops at the box's side wall; a taller one would leave a gable with nothing behind it. Not yet asked for. |
| own height with several storeys | The storeys' floors would not line up with the box's; no module asks. |

Every earlier file still compiles to exactly the same blocks.

### Greymantle 32: the Nether portal hall

Step 76 and its refinement made the **Nether portal hall** writable: its
portal bay is a cross wing behind the hall, taller than it (`wing: back,
7 wide, 4 deep, 11 tall`), its gable crossing the hall's ridge and rising
out of its back slope. `scenes/greymantle/nether-portal/nether_portal.mason.yaml`
follows the Python kit's constants; both roofs match row for row but for
the ridge blocks. `tests/test_mason_nether_portal.py` checks the hall, the
bay, both roofs, the door and the vault against `nether_portal_kit.py`.
New gap found: windows in a wing's own walls (#219). No other file's
blocks changed.

### Step 77: crow-stepped gables

Stepped the gables up through the roof, for the tall tower house:
`step77_crow_stepped_gables.mason.yaml` is a narrow two-storey stone house with
`roof: gable, deepslate tiles, steep, crow-stepped`, its ridge front to
back, the front gable climbing in steps of two rows to a block over the
ridge.

| Wording | Kept? | Why |
|---|---|---|
| `crow-stepped` | yes | The builder's name; the issue's and the tower house's word. |
| `crow stepped`, `with crow steps`, `stepped gables`, `corbie-stepped` | same | How else it is said (corbie is the Scots word). |
| a `gables:` word | no | The gables are the roof's ends; one line for the roof. |
| `parapet` on a gable | no | A parapet is a flat roof's ring wall, and a crow-stepped gable steps. |

| Choice | Why |
|---|---|
| the roof's blocks over the gable wall are wall, a block more on each | The Python tower house's `steep_gable(crow=...)`: its gable cells are the wall role, and the crow block one row above the stair row of each column. |
| no verge, the eaves as before | The steps stand on the wall's face, so nothing runs past them; the eaves are another side's. |
| only on a gable | A hip, shed, flat roof or spire has no gable end to step. |

Every earlier file still compiles to exactly the same blocks.

### Refinement after step 77

Capped the crow steps in a block of their own
(`step77b_crow_steps_of_their_own_block.mason.yaml`: `roof: gable, deepslate
tiles, steep, crow-stepped with polished diorite`), as the greymantle
connections kit's tower houses cope each step in the accent block.

| Before | After | Why |
|---|---|---|
| the steps were always the walls' block | a block after `crow-stepped with` (or `of`, `in`) is the steps' | The coping is a part of the steps; on their own line's mark, as `capped with` on the chimney line. |

| Alternative | Why not |
|---|---|
| `crow steps: polished diorite` | A line for one part of the roof. |
| steps two blocks wide on a gentle roof | No module asks for it; the Python steps climb a block a column. |

Every earlier file still compiles to exactly the same blocks.



### Step 78: turrets corbelled out of the corners

Hung a turret off each front corner on corbels (#185), for the tall tower
house: `step78_corbelled_turrets.mason.yaml` is the step 77 house with `tower:
the front corners, 3 wide, 6 tall, corbelled, spire`, each turret a block
out of both walls, its walls from y 6 to 11 on corbels at y 5, under a
spire.

| Wording | Kept? | Why |
|---|---|---|
| `tower: ..., corbelled` | yes | A turret is a tower (`turret:` is already `tower:`); `corbelled` is the roof line's word for stepping out on corbels. |
| `on corbels`, `corbelled out` | same | The issue's wording, and how a builder says it. |
| `6 tall` | yes | It has no storeys of its own: its walls' height in rows, as the box says `tall`. |
| a `turrets:` or `bartizan:` word | no | It is a tower in a corner, hung where a tower stands; one word. |
| `from 3 under the eaves` | not yet | Half under, half over is the tower houses' turret; said if another asks. |

| Choice | Why |
|---|---|
| a block out of both walls, the rest over the box | The Python `parts.turret` at the corner's feet (x0 - 1, z0 - 1). |
| half its walls under the eaves, half over | The tower houses': 6 rows from 3 under the wall head. |
| built over the box's roof and walls | A turret hangs in front of both; where they meet its walls win. |
| no windows so far | Left for the refinement (below). |

Every earlier file still compiles to exactly the same blocks.

### Refinement after step 78

Gave each corbelled turret windows in its two outer walls
(`step78b_turret_windows.mason.yaml`: the step 78 house with turrets off three
corners, as the tall tower house's, each with a pane in the middle of its
front or back and its side face, halfway up), as the Python turrets' two
panes.

| Before | After | Why |
|---|---|---|
| a turret had no windows | the windows line's upstairs number and size in its two outer walls, in the middle of its height | A tower's windows come from the windows line; the turret's do too, with no word of their own. Its inner sides are over the box's roof. |

| Alternative | Why not |
|---|---|
| `tower: ..., slits` | The windows line already says how many and what block; one place for windows. |
| windows from a row over its floor, as a tower's | A turret has no floor; its middle is where the Python's panes are. |

Changed on purpose: `step78_corbelled_turrets.mason.yaml`, which has a windows
line, now has a pane in each turret's outer walls (its pin is updated).
Every other earlier file still compiles to exactly the same blocks.

### Greymantle 33: the tall tower house

Steps 77 and 78, with their refinements, made the **tall tower house**
writable: its crow-stepped gables (`roof: gable, flush, crow-stepped`) and
its three turrets corbelled out of the corners (`tower: front left, front
right and back left, 3 wide, 6 tall, corbelled on deepslate bricks,
spire`), lit by the windows line. `scenes/greymantle/tall-tower-house/tall_tower_house.mason.yaml`
follows the Python form's measurements; its walking levels, turrets and
roof's shape match, the roof a row lower for the Python's 2-thick floors.
`tests/test_mason_tall_tower_house.py` checks the footprint, storeys,
roof, turrets, door and chimney against `styles/greymantle.json`. New
gaps found: floors 2 thick (#220), and a crown and corbel course at the
walls' head (#221). No other file's blocks changed.

### Step 79: floors 2 thick

Made the floors between storeys two rows thick (#220), for the
greymantle modules whose slabs are: `step79_floors_two_thick.mason.yaml` is a
three-storey stone house with `floor: spruce, 2 thick`, each floor stone
bricks under spruce, the storeys 6 apart and the stairs climbing 5.

| Wording | Kept? | Why |
|---|---|---|
| `floor: ..., 2 thick` | yes | The issue's and the owner's words ("floors are 2 blocks thick"); on the floor line, a part of it. |
| `2 blocks thick`, `2 rows thick` | same | How else it is said. |
| `box: ..., 6 tall` | no | The room is what a builder measures; the floor's thickness is the floor's. |
| a `slab:` word | no | A slab is a floor; one line for the floors. |

| Choice | Why |
|---|---|
| the walls' block under, the floor's on top | The style's `floor` role is the wall block (stone bricks), with a finish on top: the kitchen house's planks, the lava house's dripstone. |
| `tall` stays the room's height | The Python storey of 6 is 4 clear rows and the slab; the walking levels match with `4 tall`. |
| the ground floor stays one row | It lies on the ground; the Python's ground floor of 2 is under the walking level. |
| a stair more to each floor, the top one in the floor's lower row | A flight still rises a block a step from floor to floor. |
| a band at the upper floor as thick as the floor | The lava house's diorite band covers both rows of its slab. |

Every earlier file still compiles to exactly the same blocks.

### Refinement after step 79

Laid a floor over the top storey (`step79b_floor_under_the_roof.mason.yaml`:
`floor: spruce, 2 thick, stone bricks under the roof`), the walls carried
up round it and the roof on it, as the tall tower house's garret floor
(its crown rows), the lava house's roof deck and the kitchen house's loft
floor are.

| Before | After | Why |
|---|---|---|
| the roof stood on the top storey's walls | a block marked `under the roof` is a floor over the top storey, the walls round it | A part of the floors: on the floor line, a block with its place, as `upstairs` is. |
| a loft was a half storey (`1 tall upstairs`) | a floor under the roof, the roof's room over it | The kitchen house's loft floor is the slab on its walls' top rows. |

| Alternative | Why not |
|---|---|
| `garret floor:` or `ceiling:` | A line for one floor; the floor line has the rest. |
| always a floor over the top storey with `2 thick` | A file says what it has; the step 79 house has none. |
| stairs into the roof | No module has them; the ladder (with no stairs) reaches the kitchen's loft as the Python's does. |

Every earlier file still compiles to exactly the same blocks.

### Greymantle 34: floors 2 thick on three modules

Step 79 and its refinement put the greymantle slabs under three
comparisons: the **tall tower house** (`box: 8 wide, 10 deep, 4 tall`,
`floor: smooth stone, stone bricks upstairs, 2 thick, under the roof`),
its wall head at y 23 and ridge at y 31 as the Python's; the **lava
house** (`4 tall`, `floor: ..., 2 thick, stone bricks under the roof`),
its upper slab and roof deck 2 thick, its diorite band on both rows of
the slab, the roof's ridge at the Python's y 17 and the vent a row over
it (`1 above the ridge`); the **kitchen house** (`box: 12 wide, 8 deep, 4
tall`, `floor: 2 thick, under the roof`), its loft slab on the walls' top
rows in place of a half storey. Measured as the share of filled cells
the Python and Mason builds have in common (rooms and decor count
against): the tall tower house from 0.67 to 0.82, the lava house from
0.45 to 0.78, the kitchen house from 0.77 to 0.85.

Changed on purpose: a corbelled turret now starts 3 rows under the wall
head, not 2, as the Python `parts.turret` at `top - 3` (it matched
before only because the tower house's head was a row low), so
`step78_corbelled_turrets.mason.yaml` and `step78b_turret_windows.mason.yaml` have
their turrets a row lower (their pins are updated); the tall tower
house's stay where they were, at y 20. The three comparisons change as
above. Every other file compiles to exactly the same blocks. The ward
keep's slabs are 2 thick too, but its top deck is the top slab itself,
and Mason's flat roof lays its deck over the floor under the roof: a gap
(#222).

### Step 80: a band at the top of the walls

Put a band in the walls' top rows (#214, #221): `step80_band_at_the_top.mason.yaml`
is the step 79b house with `walls: stone bricks, polished diorite band 2
high at the top`, its top two rows (round the floor under the roof) of
diorite under a flush roof, the tower houses' crown.

| Wording | Kept? | Why |
|---|---|---|
| `band ... at the top` | yes | The band is already the walls line's word for a row of another block; `at the top` says where, as `at the upper floor` does. |
| `2 high` | yes | A crown is rows of wall; `high` as for windows. |
| `at the eaves`, `at the head` | same | How a builder says it. |
| `stripped spruce log plate` | same, 1 high | The wall plate (#214) is the band at the top in logs; on an open wall `plate` was already its beam, the same row. |
| `crown:` or `plate:` words | no | Parts of the walls; one line for the walls. |

| Choice | Why |
|---|---|
| in place of the walls' blocks only | As the band: windows, doors and corner posts of another block keep their place (the logging hut's posts run through its plate). |
| a corbelled turret takes it too | The tower houses' turret heads are the crown's accent; with no word of its own. |
| one band at the upper floor and one at the top | The lava house has both: diorite at its slab, deepslate bricks at the eaves. |

Every earlier file still compiles to exactly the same blocks.

### Refinement after step 80

Stood the band on corbels (`step80b_on_corbels.mason.yaml`: `walls: stone
bricks, polished diorite band 2 high at the top, on deepslate brick
corbels`), a course of upside-down stairs a block out round the walls in
the row under the band, as the tower houses' corbel course.

| Before | After | Why |
|---|---|---|
| a crown flush with the walls | `on deepslate brick corbels` sets the course under it | A part of the band, as `on deepslate brick corbels` is of a corbelled deck on the roof line. |

| Alternative | Why not |
|---|---|
| `corbel course:` | A line for one part of the walls. |
| the band stepped out over the corbels | The Python crown is flush, the course under it a moulding. |
| corbels under the band at the upper floor | No module asks for it yet. |

Every earlier file still compiles to exactly the same blocks. The step
pictures now break a long line's label at its commas (labels only).

### Greymantle 35: crowns, an eaves course and wall plates

Step 80 and its refinement put the walls' heads on four comparisons: the
**tall tower house**'s crown (`walls: polished diorite band 2 high at the
top, on deepslate brick corbels`), its top 2 rows and its turrets' in
diorite over the corbel course at y 21; the **lava house**'s deepslate
brick eaves course at y 11 beside its diorite band at the slab
(`deepslate brick band at the top`); the **logging hut**'s stripped
spruce wall plate (`stripped spruce log plate`) and the **tavern**'s dark
oak plate at Y 103 (`dark oak log plate`). Cells holding the same block
as the Python's: the tall tower house from 866 to 968, the lava house from
716 to 760, the logging hut from 287 to 315. No other file's blocks
changed.

### Step 81: towers standing out of the walls

Stood the corner towers a block out of both walls, from the ground
(#218), for the greymantle banks: `step81_towers_standing_out.mason.yaml` is
the step 75 house with `tower: every corner, 3 wide, 3 storeys, standing
out`, each 3 x 3 tower round its corner of the box.

| Wording | Kept? | Why |
|---|---|---|
| `standing out` | yes | The corners line's word for a pilaster a block proud of both walls; the issue's. |
| `sticking out`, `standing proud` | same | How else it is said. |
| `standing out 1` | no | One block is what the banks have; said if a module asks for more. |
| `outside` | no, already taken | A tower outside stands beside the box, against one wall. |

| Choice | Why |
|---|---|
| a block out of both walls, the box's corner in its middle | The small bank's towers at x 2..4 round its walls' x 3, the turret's place. |
| from the ground, on the plinth | The bank's towers stand on its podium. |
| hollow, storey by storey | As every Mason tower; the Python's 3 x 3 towers are solid, a difference inside only. |
| its windows above the box only | The small bank's slits are over the roof; below, its walls are the box's corners. |

Every earlier file still compiles to exactly the same blocks.

### Refinement after step 81

Gave the towers a crenellated top (`step81b_crenellated_towers.mason.yaml`:
`tower: every corner, 3 wide, 3 storeys, standing out, crenellated`), a
merlon at each corner of each tower in place of its hip roof, as the
small bank's.

| Before | After | Why |
|---|---|---|
| a tower had a hip roof or a spire | `crenellated` on the tower line: a flat top, merlons on its rim | The roof line's word for merlons; a tower's top is the tower line's. |

| Alternative | Why not |
|---|---|
| the tower taking the roof line's parapet | The small bank's deck has a plain parapet, its towers merlons. |
| a coping slab on each merlon | Mason's merlons have none yet (#210 is a taller parapet with a coping). |

Every earlier file still compiles to exactly the same blocks.

### Greymantle 36: the small bank

Step 81 and its refinement made the **small bank**'s massing writable:
`scenes/greymantle/bank/bank_small.mason.yaml` (see [Toward greymantle: the
small bank](#toward-greymantle-the-small-bank)), its towers `standing out,
crenellated` on floors 2 thick. Cells in common with the Python small
bank's: 0.82 of the two together. `tests/test_mason_bank_small.py`
checks its body, storeys, towers, door and windows against
`bank_small_kit.py`. No other file's blocks changed.

### Step 82: by a corner of the lot, or against another building

Stood a second building by a corner of the plot or against another
building, with no position worked out by hand (#225):
`step82_by_the_lot_corner.mason.yaml` is the step 62 house with its shed in
the back left corner of the yard (`shed at: back left`) and a back room
against the house's back wall, at its right end (`room at: against the
house, back right`).

| Wording | Kept? | Why |
|---|---|---|
| `at: back right` | yes | `at:` is already where a building stands; a corner is said as the chimney and tower lines say one. |
| `at: back`, `front`, `left`, `right` | yes | An edge's middle, the same vocabulary. |
| `against the house, back right` | yes | The issue's; the wall first, then which end of it, so every wall and both its ends read the same way. |
| `against the house, back` | yes | The wall alone: its middle. |
| `against the shed, right` | yes | Any building, not only the house. |
| `in the corner:`, `beside:`, `next to:` words | no | A second word for where a building stands; one line, `at:`, says it. |
| `right back` for the back right corner of the plot | same | A corner of the plot has one meaning in either order. |

| Choice | Why |
|---|---|
| inside the lane, with room for the eaves | The lane must be clear of the house's lowest rows; eaves off the plot would hang over the next one. |
| room for a patio, steps, a chimney, corners or towers standing out | So `at: front left` works for any house, not just a plain box. |
| against a wall: sharing it | As `right of the house` already did: the two boxes overlap by the wall, the house's wall stays. |
| a building against another is built after it | The lines can come in any order. |

Every earlier file still compiles to exactly the same blocks. A
building's windows in a wall another building shares are now closed for
every building, not only the house, and every building's eaves stop at
the walls of one built after it; no earlier file has two second buildings
sharing a wall, so none changes. The step pictures label a building
stood this way in the plan and, behind the house, in a new view from
behind.

### Refinement after step 82

Stood a building against another building, not the house, written short
(`step82b_against_another_building.mason.yaml`: the shed moved to the front
left corner, `shed at: front left`, its roof flush at the sides, and
`log store against: shed, right`).

| Before | After | Why |
|---|---|---|
| `log store at: against the shed, right` | `log store against: shed, right` the same | The issue's wording reads as a line of its own; it is `at:` all the same, so the file can't say both. |

| Alternative | Why not |
|---|---|
| a parent's name nested (`shed log store box:`) | A building's name is any words; nesting would be a second way to say where it stands. |
| `against:` with a number (`2 from the back`) | No module asks for it yet; `at:` takes numbers. |

Every earlier file still compiles to exactly the same blocks.

### Step 83: a building open into another

Joined two buildings that touch into one room (#226):
`step83_open_to_the_house.mason.yaml` is the step 82 house with its back
room a block wider and `room open to: house`: the wall the two share
taken out between their corner posts, 3 wide and 2 high, under a lintel
of the house's stone bricks.

| Wording | Kept? | Why |
|---|---|---|
| `open to: house` | yes | Says what happens to the wall; `open` already means a wall taken out on the walls line. |
| `joined to`, `open into`, `opens into` | same | The issue's and how else it is said. |
| `open` as a mark on the `at:` line | no | A building can share a wall without being stood against it (`right of the house`, numbers); the opening is a fact of its own. |
| `walls: open to the house` | no | The walls line is the building's own walls; this is a wall two buildings share. |

| Choice | Why |
|---|---|
| between the corner posts | The structure stays: the posts the two stand on, the other's corner in the house's wall. |
| the top row a lintel | The house's wall above the opening needs something to stand on, and a doorway reads as one. |
| the floor, floors between and roofs kept | Only the wall goes; the two roofs meet as they did. |
| the floors must be level | An opening onto a step would need stairs; said, not guessed. |
| one word for either building, of any building | The house may open into its room, a lean-to into a shed. |

Every earlier file still compiles to exactly the same blocks. The step
pictures show the opening in a plan of the ground storey cut and a view
with the house in front of it cut away.

### Refinement after step 83

Opened every storey the two share (`step83b_open_on_every_storey.mason.yaml`:
the house and its room both `storeys: 2`, the room 4 tall as the house
is): an opening on each storey under its own lintel, the floor between
them kept in the wall.

| Before | After | Why |
|---|---|---|
| a room of one storey, one opening | a room of two storeys, an opening on each | `open to:` opens every storey the two have at one level, with no word more; a storey at another level keeps its wall, its floor not meeting the other's. |

| Alternative | Why not |
|---|---|
| `open to: house, ground storey only` | No module asks for it yet. |
| an opening as high as the storey, no lintel | The wall above would stand on nothing; the lintel is the house's own wall. |

Every earlier file still compiles to exactly the same blocks.

### Step 84: the deck on the floor under the roof

Made the floor under the roof a flat roof's deck (#222):
`step84_deck_on_the_floor_under_the_roof.mason.yaml` is the step 79b house
with `roof: flat, stone bricks, parapet, crenellated`: its floor under
the roof (y 16 and 17) is walked on, the parapet stands on the walls
round it at y 18, the merlons on that at y 19.

| Wording | Kept? | Why |
|---|---|---|
| no new word | yes | The file already says both parts: a floor under the roof and a flat roof with a parapet. The deck is that floor, as a builder lays it. |
| `roof: flat, on the floor` | no | A second way to say what the floor line says. |

| Choice | Why |
|---|---|
| no slabs over the floor | The Python keep's and small bank's top slabs are walked on; a layer more put the deck a row high. |
| the parapet a row over the floor's top, on the walls | As the set-back terraces' parapet (step 59) and the Python `parapet_ring`, at the walking level. |
| with no parapet, the floor alone | No overhang of slabs round a floor; no module asks for one. |
| things on the deck stand on the floor | A lookout on the roof, a spire's drum and a chimney count from the deck, now the floor's top row. |

Changed on purpose: the **small bank**, the one earlier file with a flat
roof over a floor under the roof, loses its layer of slabs at Y 112; its
parapet stays at Y 112, now a row over the deck as the Python's. Cells
in common with the Python small bank's: from 0.82 to 0.84 of the two
together. Every other file compiles to exactly the same blocks.

### Greymantle 37: the ward keep on floors 2 thick

Step 84 put the **ward keep** on its 2-thick slabs (`box: 24 wide, 24
deep, 10 tall`, `floor: stone bricks, spruce upstairs, 2 thick, stone
bricks under the roof`): 10 clear rows under each slab as the Python's
`CLEAR_H`, the top slab at y 70..71 its deck, the walk and parapet round
it at y 72 and the merlons at y 73, as `parapet_ring`'s, where before
the deck's slabs were at y 71 and the parapet a row low. Its storeys
still walk at y 0, 12, 24, 36, 48 and 60. Cells in common with the
Python keep's: from 0.28 to 0.39 of the two together (its walls are 3
thick, Mason's 1, so the share stays low); cells holding the same block
from 2363 to 3844. No other file's blocks changed.

### Step 85: a tower's height in rows

Said a tower's height in rows from its foot (#223):
`step85_tower_in_rows.mason.yaml` is the step 81b house with `tower: every
corner, 3 wide, 13 tall, standing out, crenellated`, each tower's walls
13 rows from the ground, to y 12, its merlons at y 13.

| Wording | Kept? | Why |
|---|---|---|
| `13 tall` in place of `3 storeys` | yes | The issue's; already a corbelled turret's word for its walls' rows, so one word for a tower's height either way. |
| `13 high`, `13 rows tall` | same | How else it is said. |
| `3 storeys, 1 row more` | no | Two numbers for one height. |
| `top at y = 12` | no | A builder counts rows from the foot; a y depends on the plinth. |

| Choice | Why |
|---|---|
| counted from the tower's foot | As a turret's `6 tall`; a tower stands from the box's floor level, on the plinth with it. |
| storeys as the box's, the last cut off at the top row | The tower's floors stay level with the house's; the small bank's masonry ends a row into its top slab. |
| storeys or rows, not both | One height, said once. |
| no windows in a storey cut off under them | A window needs its rows under the top. |
| in a corner, outside or standing out | The rule is the tower's, not one kind's. |

Every earlier file still compiles to exactly the same blocks.

### Greymantle 38: the small bank's towers in rows

Step 85 counted the **small bank**'s towers in rows (`tower: every
corner, 3 wide, 23 tall, standing out, crenellated`): their masonry Y 94
to 116 as the Python's `TOWER_TOP`, the corner merlons on Y 117, where
before they were whole storeys, a row high. Cells in common with the
Python small bank's: 0.842 before and after (1722 of 2046 cells, then
1706 of 2026: the towers a row lower, but their tops less solid than
the Python's solid towers); cells holding the same block 848 before and
after. No other file's blocks changed.

### Step 86: a band at every floor

Ran the band at every floor (#224): `step86_band_at_every_floor.mason.yaml`
is the step 84 house with `walls: stone bricks, polished diorite band at
every floor`, a diorite band at each of its 2-thick floors (y 4 and 5,
10 and 11) and at the floor under the roof (y 16 and 17).

| Wording | Kept? | Why |
|---|---|---|
| `band at every floor` | yes | The issue's; the band's own word, with `every floor` for where, as `the upper floor` already says one. |
| `at each floor`, `under every floor` | same / yes | How else it is said; `under` as for the upper floor, the rows just under each. |
| `bands:` or a `string courses:` line | no | A part of the walls; one line for the walls. |
| `band at floors 1, 2 and 3` | no | No module bands some floors and not others. |

| Choice | Why |
|---|---|
| the floor under the roof counts | The small bank's band at its roof slab (Y 110); it is a floor. |
| as thick as each floor | As the band at the upper floor (step 79): the lava house's band covers its slab. |

Every earlier file still compiles to exactly the same blocks.

### Refinement after step 86

Gave the band a height and ran it round towers
(`step86b_band_one_high_round_the_towers.mason.yaml`: `deepslate brick band
1 high at every floor`, and `tower: every corner, 3 wide, 21 tall,
standing out, crenellated`, the box a block deeper for two towers on a
side): a band a row high at each floor's lowest row (y 4, 10 and 16),
round the towers too.

| Before | After | Why |
|---|---|---|
| a band at a floor was as thick as the floor | `1 high` sets its rows, from the floor's lowest | The small bank's bands are the slabs' lower rows; `high` as for the band at the top (step 80). |
| a band ran round the box (and wing) only | round towers standing out or outside, at the same rows, up to their tops | The small bank's bands run round its towers; a tower from the ground has the house's floors at its side. |

| Alternative | Why not |
|---|---|
| `round the towers` said | A band round a tower beside it is what the modules have; one fewer word. |
| a band round a tower in a corner of the box | Its lower walls are the box's, banded already; above the box, it has no floors of the house. |

Every earlier file still compiles to exactly the same blocks.

### Greymantle 39: the small bank's bands

Step 86 and its refinement banded the **small bank** (`walls: no foot,
deepslate brick band 1 high at every floor`): deepslate bricks at each
slab's lower row, Y 98, 104 and 110, round the walls and the four towers,
as the Python's `accent_b` rows. Cells in common with the Python small
bank's stay 0.84 of the two together (the band changes blocks, not
cells); cells holding the same block from 848 to 962. No other file's
blocks changed.

### Step 87: a porch in the middle of the wall

Made a patio as wide as it says, in the middle of its wall at the front
door (#155): `step87_porch_in_the_middle.mason.yaml` is the step 18 house
with `patio: front, 2 deep, 3 wide, oak, roofed`, a porch 3 wide at the
door, its own lean-to on a post at each outer corner, the step down from
its edge.

| Wording | Kept? | Why |
|---|---|---|
| `3 wide` on the patio line | yes | A porch is a patio not across the whole front; `wide` is how far along the wall, as for a box. `porch:` was already `patio:`. |
| `3 wide` meaning the depth | changed | It was another way to say `3 deep`; no file said it, and along the wall is what `wide` means everywhere else. |
| a `porch:` or `bay:` word of its own | no | The same deck, roof and posts; one line. |
| `in the middle`, `at the door` | no | Where a narrow patio goes: the front door is in the wall's middle, the steps under it. |

| Choice | Why |
|---|---|
| centred on the front door | The porch is for the door; the steps come down under it. |
| its posts a block either side of the door at least | A post on the step would block it. |
| at the front only, with no balcony | A side patio runs the box's depth; a balcony over a narrow patio waits for a module. |

Every earlier file still compiles to exactly the same blocks.

### Refinement after step 87

Gave the patio a flat roof on columns, standing by more than one storey
(`step87b_portico.mason.yaml`: the house three storeys high, `patio: front, 1
deep, 5 wide, oak, on the ground, roofed flat with stone bricks, 2
storeys tall, polished diorite columns`): a portico, its stone brick beam
level with the floor over the second storey (y 10), slabs on it, on two
polished diorite columns, a giant order, its deck on the ground and the
step up to the door on it, as the greymantle small bank's.

| Before | After | Why |
|---|---|---|
| a patio's roof was a lean-to | `roofed flat`: a beam of the roof's block level with the floor over it, slabs on top | The roof line's word for a roof that doesn't slope; a portico's entablature is level with a floor. |
| over the ground storey | `2 storeys tall` stands it by that many | A giant order; `storeys` and `tall` as on the tower line. |
| posts of the fence | `polished diorite columns` | A post of a block, as `oak log posts every 3` on the walls line; `columns` and `pillars` are posts. |
| a deck at the floor, the steps down from its edge | `on the ground`: the deck at the ground's level, the step up to the door on it | The small bank's portico row is its steps; a deck at the floor would put a step in the lane. |

| Alternative | Why not |
|---|---|
| a `portico:` word | A portico is a patio with a flat roof on columns; three marks, each useful on its own. |
| capitals and bases on the columns, a cornice | Decor; the small bank's are a block each, left for later. |

Every earlier file still compiles to exactly the same blocks.

### Greymantle 40: the small bank's portico

Step 87 and its refinement put the **small bank**'s portico in Mason
(`patio: front, 1 deep, 4 wide, deepslate bricks, on the ground, roofed
flat with stone bricks, 2 storeys tall, polished diorite columns`): two
polished diorite columns at x 6 and 9 on the portico row (z 2), from the
plinth to Y 103, under a stone brick entablature at Y 104..105, level
with the vault floor, and slabs at Y 106; the step up to the door on the
same row, as the Python's steps. Cells in common with the Python small
bank's: from 0.84 to 0.86 of the two together (1706 of 2026 cells, then
1740 of 2026); cells holding the same block from 962 to 983. A portico 6
wide, tower to tower, with `4 posts` measured 0.856: its two outer
columns are not the Python's. No other file's blocks changed.

### Step 88: a round plan

Gave the box a shape seen from above (#194): `step88_round_plan.mason.yaml`
is a round tower 9 wide, `box: 9 wide, 9 deep, 4 tall` with `plan:
round`, rows 5, 7, 9, 9, 9, 9, 9, 7, 5: two storeys on a cobblestone
plinth, the foot and a diorite band round the circle, the door and a
window in each flat face, and a cone of deepslate tiles from y 10 to
its point at y 20.

| Wording | Kept? | Why |
|---|---|---|
| `plan: round`, `plan: octagon` | yes | One small word for the shape; the box line keeps saying the size, so every number stays where it was. |
| `circle`, `circular`, `octagonal`, `shape:` | same | How else it is said. |
| `plan: square` | yes | The box's own square, said outright. |
| `box: 9 wide, round` | no | The box line is sizes; a shape on it would be a second kind of part there. |
| `plan: octagon, corners cut 2` | no | One more number to get right; a regular octagon's cut follows from the width, and a round plan covers the rounder octagons (round 9 is the windmill's base). |
| `round tower:`, `drum:` words | no | A round building is a box with a plan; every other word still works on it. |

| Choice | Why |
|---|---|
| a cell's middle within half the width | The library's `disc`; round 5, 7 and 9 are the lighthouse's, kiln's and windmill's rows. |
| an octagon cut width / (2 + 1.41) | A regular octagon's; 11 wide cuts 3, the enchanting tower's, and 7 cuts 2 (the same cells as round 7). |
| walls the cells with a side outside | One block thick, corner to corner on the slants, as every greymantle round build. |
| doors and windows in the four flat faces | Where a builder puts them on a round tower, and the same rule as a square's walls between its corners. |
| a cone: the spire's rule, rings of the plan | One roof word; a plan changes the rings' shape, not how they climb. |
| `flush` on any spire | The kiln's and the lighthouse's cones spring from the walls; a square spire may too. |
| words that can't follow it stop | A wing or a gable on a circle would be guesswork; said, not built wrong. |

Every earlier file still compiles to exactly the same blocks.

### Refinement after step 88

Made the plan an octagon and set its storeys back
(`step88b_octagon_set_back.mason.yaml`: the step 88 house 11 wide, `plan:
octagon`, `storeys: 3, set back 1 every 2 storeys`, `roof: flat, stone
bricks, parapet, crenellated`): rows 5, 7, 9, 11, 11, 11, 11, 11, 9, 7,
5, the top tier an octagon 9 wide, the terrace round it, its parapet
and merlons, and the roof's parapet following the octagon, a merlon in
the middle of each flat face.

| Before | After | Why |
|---|---|---|
| a tier set back was a smaller square | the plan's shape, smaller | The lighthouse's shaft steps in from round 7 to round 5. |
| merlons counted from a wall's corners | round a plan, every other block of its ring, one mid-face | A plan has no corners to count from. |

| Alternative | Why not |
|---|---|
| a tier of another shape (round on an octagon) | No module asks for it. |

Every earlier file still compiles to exactly the same blocks.

### Step 89: winding stairs

Wound the stairs round the room (#202): `step89_winding_stairs.mason.yaml`
is the step 88 tower three storeys high with `stairs: winding, stone
bricks`: from the block beside the front door round to the right, a
stair up wherever the way runs straight and a flat landing on each of
the circle's slants, 4 stairs to each floor, through both floors.

| Wording | Kept? | Why |
|---|---|---|
| `winding` on the stairs line | yes | The issue's; a mark on the stairs, as `turning` is. |
| `round the walls`, `wound` | same | How else it is said. |
| `curved`, `circular`, `helical` | no, with a message | They say what it looks like, not where it goes; the message names `winding`. |
| `3 treads per face` | no | Where the way runs straight is a stair, where it turns a landing: the plan says it. |

| Choice | Why |
|---|---|
| just inside the walls, stepping on the slants | A stair against the wall leaves the room's middle free; on a slant the way steps side to side so every block meets the next. |
| a landing wherever it turns | A stair faces one way; the enchanting tower's stair is flat across each chamfer. |
| from beside the front door, going right | The door's block is reached last, highest. |
| one way through every floor | A tower's stair goes on up; the floors are open over it. |
| at least 4 stairs a lap | 3 clear rows under the lap above, as the lighthouse's. |
| in any box, square or round | The rule is the way round the room, not the plan's. |

Every earlier file still compiles to exactly the same blocks. The step
pictures show the stairs in the tower's back left quarter, the rest cut
away.

### Refinement after step 89

Wound the stairs round a newel (`step89b_round_a_newel.mason.yaml`: the step
89 tower with `stairs: winding round a newel, stone bricks`): the 8
blocks round a column of stone bricks in the room's middle, a stair on
each side and a landing at each corner, 4 up a lap, the column from the
ground floor to the top floor.

| Before | After | Why |
|---|---|---|
| winding stairs went round the walls | `round a newel`: round a column in the middle | The lighthouse's stair winds round its newel, the rooms round it. |
| `spiral` stopped with a message | `spiral` is winding round a newel | What a builder means by a spiral stair. |

| Alternative | Why not |
|---|---|
| a well wider than 3 x 3 | No module asks for one. |
| slabs for the landings | The lighthouse's; Mason's landings are full blocks, as on a turning flight. |

Every earlier file still compiles to exactly the same blocks.

### Step 90: a top storey of its own height

Gave the top storey a height of its own (#194, for the enchanting
tower's room and the lighthouse's shaft): `step90_top_storey_of_its_own.mason.yaml`
is the step 89 tower with `box: 9 wide, 9 deep, 4 tall, 6 tall at the
top`: its third storey's walls 6 rows, y 11 to 16, under the cone.

| Wording | Kept? | Why |
|---|---|---|
| `6 tall at the top` on the box line | yes | Where every storey's height is said, as `2 tall upstairs` is. |
| `top storey 6 tall` | same | How else it is said. |
| `storeys: 3, the top 6 tall` | no | The storeys line counts them; their heights are the box's. |
| a height for each storey | no | No module asks for more than its top. |

| Choice | Why |
|---|---|
| its windows, floors and stairs as the others' | A taller room, nothing else changed. |
| not with a half storey | A half storey is the top storey already, its height said `upstairs`. |

Every earlier file still compiles to exactly the same blocks. The cone
of steps 88 and 89 now backs each ring with the next one's blocks, so
no gap shows through a slant; their pins changed with it.

### Greymantle 41: the enchanting tower

Steps 88 and 90 wrote the **enchanting bell tower**
(`scenes/greymantle/enchanting-tower/enchant_tower.mason.yaml`): `box: 11 wide, 11 deep, 4
tall, 5 tall at the top` with `plan: octagon`, four storeys on floors 2
thick, a diorite band at every floor, a dark oak floor under the roof
and `roof: spire, deepslate tiles`, a cone of octagonal rings. Cells in
common with the Python tower's: 0.79 of the two together (1526 of 1924
cells above the ground); cells holding the same block 457. No other
file's blocks changed.

### Greymantle 42: the apothecary

Steps 88 and 90 wrote the **apothecary**
(`scenes/greymantle/apothecary/apothecary.mason.yaml`): the hipped shop range
as the house and the kiln a second building, `kiln plan: round`, `kiln
box: 7 wide, 7 deep, 4 tall, 5 tall at the top`, against the range's
back wall at numbers, its doorway through the wall they share, under
`kiln roof: spire, deepslate tiles, flush`. Its drum's wall is the
Python's ring cell for cell. Cells in common with the Python
apothecary's: 0.62 of the two together (384 of 623 cells above the
ground; the Python's cone is shorter and its garden walls are not
Mason's); cells holding the same block 129. No other file's blocks
changed.

### Refinement after step 90: winding stairs up to the roof

`step90b_stairs_up_to_the_roof.mason.yaml` is the step 89b tower with its
top storey set back a block and `stairs: winding round a newel, stone
bricks, to the roof` under `roof: flat, stone brick slabs, parapet`:
the stairs go on round the smaller top room and up through the floor
under the roof onto the deck. Winding stairs now go with storeys set
back (straight and turning ones still don't).

| Wording | Kept? | Why |
|---|---|---|
| `to the roof` on the stairs line | yes | Where the way up is said; a lighthouse's stair to its lantern, a tower's to its deck. |
| `up to the roof`, `onto the roof` | same | How else it is said. |
| `roof: flat, ..., stairs up` | no | The stairs line says where they go. |
| `to the roof` on a straight flight | not yet | No module asks for it; it says so. |

| Choice | Why |
|---|---|
| needs `roof: flat` and a floor under the roof | Something to come out on and through. |
| a building `on the roof` is open over the stairs | So the lighthouse's lantern is reached from its stair. |

Every earlier file still compiles to exactly the same blocks.

### Greymantle 43: the lighthouse

Steps 88 to 90b wrote the **lighthouse**
(`scenes/greymantle/lighthouse/lighthouse.mason`): a round tower 7 wide
of three storeys set back to a 14-row shaft (`4 tall, 14 tall at the
top`, `storeys: 4, set back 1 every 3 storeys`), its stair winding round
a newel to the roof, a round glass lantern on the roof under a flush
cap, the keeper's cottage against it; the tower, shaft and lantern are
the Python's footprints cell for cell. Cells in common with the Python
lighthouse's: 0.66 of the two together (623 of 945 cells above the
ground); cells holding the same block 288. No other file's blocks
changed.

### Greymantle 44: the windmill's body

Step 88 wrote the **windmill**'s body
(`scenes/greymantle/windmill/windmill.mason.yaml`): `plan: round` with
`storeys: 3, set back 1 every storey` gives the Python's three
octagons, 9, 7 and 5 wide, cell for cell, on floors 2 thick, and the
cap a building on the roof's deck under a gable, ridge front to back.
Cells in common with the Python windmill's body: 0.71 of the two
together (558 of 781 cells above the ground; 0.64 with the sails);
cells holding the same block 254. No other file's blocks changed.

### Pictures: one command for every file

No new word. The pictures, the 3D viewer and the schematics of every
Mason file now come from one command, `python -m blockrender.mason build
<file-or-folder>` (see [Seeing a file](#seeing-a-file)), in place of the
nineteen greymantle `*_mason.py` scenes and the step ladder's
`mason_steps.py`. The ladder's labeller moved into the library
(`blockrender/mason/labels.py`) and labels every file from what it
builds; what differs between files (an output name, a title, a
comparison with the Python building) is in TOML sidecars. Most step
pictures came out byte for byte as the old script drew them; the others
differed in that the sections are drawn larger, fitted to their labels,
and the theme examples' roof labels also say the roof's pitch (labels
have since been rearranged: see [Tidier labels](#tidier-labels)). The greymantle modules
gain a view from behind where there is something to see there and a
section where there is more than one storey or a cellar; their labels
are the generic ones now, not hand-placed. No blocks changed.

| Choice | Why |
|---|---|
| Sidecars in TOML | The `.mason` file says what is built; output names, titles and comparisons are about the pictures. TOML is what `style.toml` uses, read with the standard library. |
| A loader by extension | The command is independent of the file format: a YAML reader would be one entry in `LOADERS`. |
| A key per output, kept in `out/_mason/` | Re-running after editing one file redraws that file's pictures only; a library change redraws everything. |
| One process per core | A picture takes 0.3 to 1.5 s and compiling 0.02 s: drawing is the cost, and pictures are independent. |

### Tidier labels

No new word. On busy buildings (the tavern, the butcher, the watch
tower) a picture had up to 33 labels, and their leaders crossed the
building and each other: 77 crossings over the 61 standard greymantle
pictures. The renderer now keeps a split label's pieces together, orders
each column to avoid crossings and right-aligns the left column, so every
leader leaves its column on one line; Mason puts each label on the side
its point is on and moves parts between the iso and the front as above.
The greymantle pictures now have 3 crossings and 870 labels (from 1002);
the leaders run over a quarter less of the building. No blocks changed.

| Choice | Why |
|---|---|
| A part moves only to a view that labels it too | Each part stays labelled in some standard picture. |
| The cap counts rows (a split label's pieces) | A row is what takes room in the column. |
| Over the cap only when nothing can move | Losing a part's label is worse than a long column. |
| A point counts as hidden only behind a block 1.5 or more away | Points sit on or in the block they name (a roof stair, a pane); a nearer block is usually that part. |
| The left column right-aligned | Leaders leaving boxes of different widths crossed each other; from one line they can be ordered not to. |

### Step 91: a wall run

Gave Mason a building that is a wall (#201): `step91_wall_run.mason.yaml` is
`wall run: 24 long, 4 thick, 6 tall` in stone bricks on a cobblestone
foot, `walk: crenellated, railed` and `tower: both ends, 5 wide, 2
storeys, standing out, crenellated`, on `floor: spruce, 2 thick`: a solid
wall to y 5, its parapet at y 6 with merlons at y 7, a stone brick wall
rail inside, and a tower 5 x 5 at each end a block out of the field face,
its floor level with the walk at y 5, the walk going through it by a
doorway 3 high, its top at y 11.

| Wording | Kept? | Why |
|---|---|---|
| `wall run:` in place of `box:` | yes | A wall is a kind of building of its own: its sizes are a length and a thickness, not a room's; every other line reads as before. |
| `wall:` | no | One letter from `walls:`, a very different line. |
| `walk:` with `parapet`, `crenellated`, `railed` | yes | The walk is the wall's top, its own part; `parapet` and `crenellated` are the roof line's words, meaning the same. |
| `roof: flat, parapet, crenellated` on a wall | no | A wall has no roof over a room; its parapet stands on one face, not round it. |
| `tower: both ends, ..., standing out` | yes | The tower word, with the places a wall has; `standing 2 out` says how far. |
| `towers every 20` | not yet | No module asks for evenly spaced towers. |

| Choice | Why |
|---|---|
| the foot on the field face only | Where the greymantle curtain's course is; the inner face stands on the ward's ground. |
| a tower's storeys the wall's height | The greymantle towers' floors meet the walk (the style's `walk_storeys` 1, storey 6). |
| a doorway 3 high where the walk meets a tower | The style's `walk_door_h`. |
| no roof, door or windows on a wall run yet | Said, not guessed; the gate passage is the next step. |

Every earlier file still compiles to exactly the same blocks.

### Refinement after step 91

Ran the wall round a square (`step91b_round_a_square.mason.yaml`: `wall run:
32 wide, 24 deep, 4 thick, 6 tall`): a ring with a yard of grass inside,
the parapet round its outside and the rail round its inside, a tower 6 x 6
in each corner standing 2 out, and a second tower line, `tower: left and
right, 4 wide, 2 storeys, standing 2 out, crenellated`, a narrower tower
in the middle of each side from 2 out of the field face to the inner face,
as the greymantle seam towers.

| Before | After | Why |
|---|---|---|
| a wall run was straight | `wide` and `deep` run it round a square | The greymantle curtain is a ring round the ward. |
| one `tower:` line a building | a wall run may say it again, each line a set of towers | The curtain's corner towers are 8 wide, its seam towers 4: two lists, as a person would write them. |
| `tower: left` stopped with "which corner?" | on a wall run, a side alone is its middle | As a door's `left` is; on a box it still asks which corner. |

| Alternative | Why not |
|---|---|
| sizes for each place on one tower line | One line, one size, reads plainer. |
| a box with walls 4 thick and no roof | A ring is not a room; the walk, foot and towers follow the wall, not a box's walls. |

Every earlier file still compiles to exactly the same blocks.

### Step 92: a gate passage

Gave Mason a way through a wall (#201): `step92_gate_passage.mason.yaml` is
the step 91 wall with `passage: 4 wide, 4 tall, arched, portcullis`: a
passage x 14 to 17 through all 4 blocks of the wall, its top corners
stepped in with upside-down stairs on both faces, a raised portcullis of
iron bars a block in from the field face, and the wall and its walk
carried over it.

| Wording | Kept? | Why |
|---|---|---|
| `passage:` with a width and height | yes | The opening's own line; it goes through whatever stands there, a wall or a building. |
| `arched`, `portcullis` | yes | `arched` as on the door line; a portcullis is one mark, raised. |
| `gate passage`, `gateway`, `archway` | same | How else it is said. |
| `gate:` | no | The yard's gate is a fence gate on the yard line. |
| `door: front, 4 wide` | no | A door is 1 or 2 wide and hung; a passage is open, under the wall. |

| Choice | Why |
|---|---|
| in the middle of the front, moved as a door is | The gatehouse's and the mini gate's passages are on their walls' middles, or a lane's. |
| through a tower standing over it | The mini gate's first form is a seam tower's ground storey opened through. |
| a portcullis a block in from the front | The mini gate's (`PORTCULLIS`, 1 in from the field face). |

Every earlier file still compiles to exactly the same blocks.

### Refinement after step 92

Ran the passage through a box (`step92b_through_a_box.mason.yaml`: a box 12
wide and 7 deep of two storeys on floors 2 thick, towers standing out at
its front corners, crenellated, and the same passage line): its front and
back walls opened, the ground storey the gate hall under the floor, as the
greymantle gatehouse's body; the windows that would have stood beside the
opening on the ground storey are wall.

| Before | After | Why |
|---|---|---|
| a passage went through a wall run | through a box's front and back walls too | The gatehouse is a building over its passage. |

| Alternative | Why not |
|---|---|
| walls along the passage inside the box | The gatehouse's ground storey is one hall, the passage its middle. |

Every earlier file still compiles to exactly the same blocks.

### Step 93: buttresses

Stood buttresses along a wall (#197): `step93_buttresses.mason.yaml` is the
step 92 wall with `walls: stone bricks, cobblestone at the foot,
buttresses every 6` and its parapet `corbelled 1 out` (the walk's mark
from step 91): a stepped buttress at x 10 and x 22 on the field face, a
block out to y 4 under a stair at y 5, the corbel's row, and 2 out at its
foot under a stair at y 1; the one at x 16 would stand in front of the
passage, so it doesn't.

| Wording | Kept? | Why |
|---|---|---|
| `buttresses every 6` on the walls line | yes | A part of the walls, as `posts every 3` is; one number, how far apart. |
| `stone brick buttresses every 6` | yes | Their block, as posts and bands name theirs. |
| `buttresses: every 6, 2 deep, 5 tall` | no | Three more numbers to get right; the steps follow from the wall's height. |
| `stepped` | no | Every buttress is stepped so far; a word for nothing. |

| Choice | Why |
|---|---|
| a block out to under the top, 2 out for a third | The greymantle curtain's (5 and 2 on its 6 rows). |
| from the left corner, every N | As posts are counted; the greymantle curtain's every 8 from its ring's corner lands on the Python's columns. |
| none in front of a passage, a door or a window | The mini gate clears the buttress in front of its passage. |

Every earlier file still compiles to exactly the same blocks.

### Refinement after step 93

Stood buttresses along a box's walls (`step93b_buttresses_on_a_box.mason.yaml`:
a hall 10 x 7 with a double door, two windows a wall and `walls: stone
bricks, cobblestone at the foot, buttresses every 3`): a buttress every 3
from each corner wherever the wall's column is whole, capped under the
eaves, so none stands in front of the door or a window.

| Before | After | Why |
|---|---|---|
| buttresses stood on a wall run | along a box's four walls too | The large bank, the Nether portal hall and the armory's textured variant are buttressed buildings. |

| Alternative | Why not |
|---|---|
| moving windows to make room | The windows line says where they go; the buttresses fit round them. |

Every earlier file still compiles to exactly the same blocks.

### Greymantle 45: the curtain wall

Steps 91 to 93 wrote the **curtain wall**
(`scenes/greymantle/curtain.mason.yaml`): `wall run: 68 wide, 68 deep, 4
thick, 6 tall` round ward 1's ring, `walls: buttresses every 8`, `floor:
2 thick`, `walk: crenellated, corbelled 1 out, railed`, the corner
towers (`tower: every corner, 8 wide, 2 storeys, standing 2 out,
crenellated`), the seam towers on a second tower line (`tower: left,
back and right, 4 wide, ...`) and the gate passage where the gatehouse
goes (`passage: 4 wide, 4 tall, arched, 8 right of the middle`). It is
compared with the Python ring's "buttressed" field face without the
gatehouse. Cells in common: 0.86 of the two together (8130 of 9449
cells from the walking level up); cells holding the same block 4341.
Not yet: the battered plinth, ward 1's stone wall rail and lantern
posts, the towers' corbelled tops. No other file's blocks changed.

### Greymantle 46: the gatehouse

Steps 91 and 92 wrote the **gatehouse**
(`scenes/greymantle/gatehouse.mason.yaml`): a box 12 x 7 of two storeys on
floors 2 thick, `passage: 4 wide, 4 tall, arched, portcullis` through
its ground storey in the Python's place (x 62 to 65 in the ward's
frame), crenellated towers at the front corners a storey taller, a
crenellated parapet round its deck, and the curtain's stubs as two more
buildings, `left curtain wall run: 6 long, 4 thick, 6 tall` and the
right. Cells in common with the Python gatehouse and its stubs: 0.64 of
the two together (983 of 1535); cells holding the same block 510. Not
yet: the towers 2 out at the front and flush at the sides (a box's
towers stand a block out of both walls), their corbelled tops, the
body's corbelled parapet, the diorite surround, banners and torches. No
other file's blocks changed.

### Greymantle 47: the mini gate

Steps 91 to 93 wrote the **mini gate**, form A
(`scenes/greymantle/mini-gate/mini_gate.mason.yaml`): `wall run: 27 long, 4
thick, 6 tall` in the kit's local frame, `walls: buttresses every 10`,
`walk: parapet, corbelled 1 out, railed`, the seam tower `tower:
middle, 4 wide, 2 storeys, standing 2 out`, and its ground storey
opened as `passage: 2 wide, 4 tall, arched, portcullis`. Cells in common
with the Python gate's: 0.73 of the two together (761 of 1047); cells
holding the same block 388. Not yet: the plinth, a crenellated tower
top, the diorite arch rings, the wall rail and lantern posts, and the
Python's buttresses on the world's grid (Mason counts from the wall's
end). No other file's blocks changed.

### Step 94: a battered foot

Stood the walls on a sloped foot (#233): `step94_battered_foot.mason.yaml` is
the step 93b hall without its buttresses, `walls: stone bricks,
cobblestone at the foot, battered`: a block out all round, a row of
cobblestone at y 0 and a row of cobblestone stairs at y 1, their backs to
the wall, the ring's front and back rows running to the corners; the two
cells in front of the double door are left clear.

| Wording | Kept? | Why |
|---|---|---|
| `battered` on the walls line | yes | A part of the walls' foot, as the foot itself is; one word, no numbers to get right. |
| `battered 3 high` | yes | The barracks' base is 2 rows and its stair; the height counts the stair, as a person counts rows in a picture. |
| `battered 1 high` | yes | The stair alone, the greymantle corner towers' ring. |
| `battered foot`, `battered plinth`, `a batter 2 high` | same | How else it is said. |
| `plinth:` as a word | no | `raised:` already stands a box on a plinth; a batter is the walls' foot. |
| `battered 1 out` | not yet | Every greymantle batter on flat ground is a block out. |

| Choice | Why |
|---|---|
| the foot's block, the walls' when there is none | The watch tower's and the curtain's are cobblestone, the barracks' deepslate bricks, each the block of the wall's foot. |
| a full row, then the stair (2 high) unless said | The watch tower (`BATTER_ROWS` 2) and the curtain's plinth (`rows` 1 and its cap). |
| laid last, round what stands there | Steps, buttresses, towers and chimneys keep their cells; no batter in front of a door or a passage. |

Every earlier file still compiles to exactly the same blocks.

### Refinement after step 94

Battered a wall run and its towers
(`step94b_battered_wall_and_towers.mason.yaml`: the step 93 wall with
`battered` on its walls line and `battered 1 high` on its tower line):
the batter runs along the field face between the buttresses, a block
clear of each tower and of the passage, and each tower is ringed by a row
of stairs at y 0.

| Before | After | Why |
|---|---|---|
| a batter went round a box | along a wall run's field face too, and round towers | The curtain's plinth and its corner towers' base batter. |
| `tower:` had no foot of its own | `battered` on the tower line | The curtain's corner towers are ringed by a stair, the wall between them a row and a stair: two heights, said where each belongs. |

| Alternative | Why not |
|---|---|
| the walls' batter round the towers too | The greymantle towers' batter differs from the wall's. |

Every earlier file still compiles to exactly the same blocks.

### Greymantle 48: battered feet on the watch tower, the curtain and the mini gate

Step 94 gave three written modules their batter. The **watch tower**
(`walls: battered`) has its battered foot cell for cell with the Python's
(a cobblestone ring and a ring of its stairs, none at the door): cells in
common 0.70 of the two together (944 of 1355; 0.65 before), the same
block 465 (403). The **curtain wall** (`walls: buttresses every 8,
battered`, its corner towers `battered 1 high`): 0.90 (8544 of 9487;
0.86), the same block 4652 (4341). The **mini gate** (`walls: buttresses
every 10, battered`): 0.76 (799 of 1049; 0.73), the same block 424 (388).
The barracks still needs set-backs that differ side by side. No other
file's blocks changed.

### Step 95: a bridge

Gave Mason a building that is a bridge (#203):
`step95_bridge_on_arches.mason.yaml` is `bridge: 41 long, 5 wide, 7 high` in
stone bricks, `floor: smooth stone`, `arches: 3, 9 wide, polished
diorite` and `walk: railed`: a solid body from the ground to y 5, the
smooth stone deck at y 6, three openings x 7 to 15, 19 to 27 and 31 to 39
on piers 3 thick, ends 4 long, each opening's top stepping from y 1 at
its sides to its crown at y 3 with upside-down stairs, the blocks round
it polished diorite on both faces, and a stone brick wall rail along both
edges at y 7.

| Wording | Kept? | Why |
|---|---|---|
| `bridge:` in place of `box:` | yes | A bridge is a kind of building of its own: its sizes are a deck's, its height the walking level; every other line reads as before. |
| `arches: 3, 17 wide` | yes | How many and how wide: the two numbers a person counts; the piers between follow (3 thick). |
| `piers: 2, 3 thick` | yes | The other way a deck is carried; `11 apart` only when the bays aren't equal. |
| `arches: 3, 17 wide, polished diorite` | yes | The ring's block, as a band or a beam names its own. |
| `abutments: 3 long` | no | The ends are what is left; one number fewer to get right. |
| `pointed`, `round`, `segmental` arches | not yet | Both greymantle bridges' arches are one shape so far. |
| `walk:` on a bridge | yes | The wall run's walk word: a parapet or a rail, here on both edges. |

| Choice | Why |
|---|---|
| the walking level as `high` | The deck's top is what lines up with a bank or a road; the deck row is under it. |
| the crown 3 under the walk | The stone bridge's keystone row walk - 2, its deck face row walk - 1. |
| the openings in the middle, ends left over | The stone bridge's 81 with three 17s on piers 3 leaves 12 each end, as the Python's. |
| flat ground, no river | Mason's site is flat so far; the water and banks are ground that isn't flat (the cliff dock's gap too). |

Every earlier file still compiles to exactly the same blocks.

### Refinement after step 95

Covered a bridge on piers (`step95b_covered_bridge_on_piers.mason.yaml`:
`bridge: 33 long, 5 wide, 4 high`, `floor: spruce`, `piers: 2, 3 thick`,
`walk: railed with spruce fence`, and a second building `cover box: 33
wide, 5 deep, 4 tall` with `cover at: on the bridge`, `cover walls: open,
dark oak log beam, stripped spruce log posts every 4` and `cover roof:
gable, dark oak`): two piers 3 thick with bays of 7 and ends 3 long,
the fence on both edges, and the cover's posts every 4 standing in it,
its beam at y 7 and its gable over it.

| Before | After | Why |
|---|---|---|
| a building stood `on the roof` of a flat roof | `on the bridge` too, on its deck | A covered bridge's sides and roof are a building: the open walls, posts and roof words, unchanged. |
| a bridge stood on arches | on piers too | The timber bridge's long span. |

| Alternative | Why not |
|---|---|
| `roof:` on the bridge line | The roof belongs to the cover, with its posts; a bridge without one has none. |
| `sides: spruce fence, posts every 4` | The walk and the open walls already say it. |

Every earlier file still compiles to exactly the same blocks.

### Greymantle 49: the stone arch bridge

Step 95 wrote the **stone arch bridge**
(`scenes/greymantle/bridges/stone-arch/stone_arch_bridge.mason.yaml`), the
chosen design: `bridge: 81 long, 5 wide, 8 high` in weathered stone
bricks, `arches: 3, 17 wide, on piers 3 thick, polished diorite` and
`walk: railed`, its frame the Python's moved 80 along and 5 across, y 0
the waterline. Its deck lands on world x 90 to 170, walking at y 71, its
openings on 102..118, 122..138 and 142..158, as the Python's. Cells in
common from the waterline up, the river and banks left out: 0.88 of the
two together (2307 of 2633), every cell of Mason's among them; the same
block 1204, 1974 leaving weathering aside. Not yet: the river and its
banks, the piers' feet and cutwaters, the buttresses on the 20s, the
lantern and block posts, the cornice, the kerbs and the exact steps of
the drawn arch (slabs where Mason has stairs). No other file's blocks
changed.

### Greymantle 50: the timber bridge

Step 95b wrote the **timber covered bridge**, its long span
(`scenes/greymantle/bridges/timber/timber_bridge.mason.yaml`): `bridge: 45
long, 5 wide, 4 high` on `piers: 2, 3 thick` (bays of 11, ends 3, as
`ABUT_LEN`), a spruce deck with a spruce fence on both edges, and its
cover on the deck, open on stripped spruce log posts every 4 under a dark
oak log plate, a dark oak gable over it. Cells in common from the water
up, the banks left out: 0.73 (956 of 1301); the same block 836. Not yet:
the abutments' wings and caps, the piers' caps and cutwaters, the sill
logs and stringer, the braces and tie beams, the portals' lintels and
gable infill (Mason's open gables are open), the step and the lantern
posts. No other file's blocks changed.

### Step 96: crop plots in a yard

Laid crop plots in a yard (#234): `step96_crop_plots.mason.yaml` is a site
with no building, `yard: gravel, 1 in from the edge, oak fence along the
front and left, gate 2 wide, 15 from left`, and `plots: 2 wide, 6 deep,
3 from left, 4 from front, a path every 4 plots` with eight crops: plots
at x 3, 6, 8, 11, 14, 17, 19 and 22, water channels at x 5, 10, 16 and
21, a dirt path at x 13; the sugar cane on sand 3 tall, the cactus and
the pumpkins on every other block, the nether wart on soul sand.

| Wording | Kept? | Why |
|---|---|---|
| `plots:` with the crops named in order | yes | The crops are what a person picks; the list reads as the strip does, left to right. |
| `2 wide, 8 deep`, `3 from left, 4 from front` | yes | The size of each and where the strip starts, as `box:` and `at:` say them. |
| `a path every 4 plots` | yes | The food farm's walks between groups; one number. |
| `water: every 2 plots` | no | Plots in pairs round water is how a farm is watered (water reaches 4 blocks); not a choice to make. |
| crops on the yard line | no | Fifteen crops make the yard line unreadable; a line of their own. |
| a yard on its own, no `box:` | yes | The food farm, the pens and a path have no building. |

| Choice | Why |
|---|---|
| each crop's ground and height from a table | The game's rule (sand under cane, soul sand under wart), the food farm's heights; nothing to say. |
| a lone last plot with its water on its left | The food farm's bamboo has its channel beside it. |

Every earlier file still compiles to exactly the same blocks.

### Refinement after step 96

Stood pens in a yard (`step96b_pens.mason.yaml`: `yard: grass, gravel lane 2
wide, oak fence along the front and right, gate 2 wide, 7 from left`,
`paths: 2 wide, dirt path, across 2 from front, back 2 from left` and
`pens: 7 wide, 4, 5 and 6 deep, 4 from left, 5 from front, gates on the
left`): three pens inside x 5 to 11, z 6 to 9, 11 to 15 and 17 to 22,
sharing the fence rows z 10 and 16, the yard's fence on the right their
own, each gate at x 4 on its pen's front row, and the dirt path across
the front and down the left.

| Before | After | Why |
|---|---|---|
| a yard was fenced round its edge | pens inside it, one behind the other | The animal pens: chickens, sheep and cows each fenced, sharing a fence. |
| a yard's path went to the front door | `paths:` lays straight paths anywhere in it | The pens' entry lane and spur, and the path module. |

| Alternative | Why not |
|---|---|
| a line for each pen | Their width and fence are the same; one line, their depths in turn. |
| airlocks (two gates) | One module so far; a later word. |

Every earlier file still compiles to exactly the same blocks.

### Step 97: paths

Laid straight paths with edges and lantern posts
(`step97_paths.mason.yaml`: `paths: 5 wide, polished andesite, stone brick
edges, stone brick wall lantern posts every 10, across 14 from front,
back 14 from left`): two paths crossing at x and z 14 to 18, their walk
polished andesite, their outer rows stone bricks, all walk where they
cross, and a pair of posts on the edges at x (or z) 0, 10, 20 and 30, 2
rows of stone brick wall with a lantern on top, none at the crossing.

| Wording | Kept? | Why |
|---|---|---|
| `across 14 from front`, `back 14 from left` | yes | Which way it runs and where, from the site's edges as everything else is. |
| `stone brick edges` | yes | The greymantle path's flush edge rows. |
| `lantern posts every 10` | yes | The greymantle posts on every line ending in 0; counted from the site's edge. |
| `from 4,8 to 30,8` | no | Coordinates in pairs are hard to read; a path runs the yard's length. |
| bends, curves, slopes | not yet | The path module's showcase has them; a straight network first. |

Every earlier file still compiles to exactly the same blocks.

### Greymantle 51: the food farm

Step 96 wrote the **food farm** (`scenes/greymantle/food_farm.mason.yaml`): a
yard on its own, gravel inside its oak fence along the front and left,
the gate at x 23 and 24, and `plots: 2 wide, 8 deep, 3 from left, 4 from
front, a path every 4 plots` with the fifteen crops in the Python's
order (the dye flowers as poppies). Fourteen plots land on the Python's
columns cell for cell, each crop on its ground; the bamboo stands 2 left
of the Python's (whose last walk is 2 wide). Cells in common above the
ground, the curtain and towers left out: 0.48 (304 of 633), the same
block 275; in the ground layer 416 of 640 the same block. Not yet: the
berry bed, the service bay, the lantern posts, the cocoa's jungle posts,
the dirt path walks and the first channel. No other file's blocks
changed.

### Greymantle 52: the animal pens

Step 96b wrote the **animal pens**, option A
(`scenes/greymantle/animal-pens/animal_pens.mason.yaml`): a grass yard in a gravel lane,
its oak fence along the front and right with the gate at lx 7 and 8, the
dirt path across the front and down the left, and `pens: 9 wide, 7, 11
and 19 deep, 3 from left, 5 from front, gates on the left`: the chicken,
sheep and cow pens on the Python's boxes, each gate on the Python's
outer airlock gate. Cells in common above the ground, the animals left
out: 0.49 (130 of 268), the same block 128, all but 2 of Mason's fences
among the Python's; in the ground layer 533 of 640 the same block. Not
yet: the chicken coop on stilts, the pergolas, the airlocks' inner gates,
the service spot, troughs, feed and lanterns. The path module needs
bends, curves and slopes, so it is not written yet. No other file's
blocks changed.

### Step 98: set-backs that differ side by side

Stepped tiers in by side (#235): `step98_set_back_by_side.mason.yaml` is
`box: 22 wide, 10 deep, 5, 4 and 4 tall` with `storeys: 3, set back 4
then 3 at the sides, 1 at the front`: the ground tier x 5 to 26, the
second 4 in at each side and 1 at the front, the third 3 more at each
side and 1 more at the front, the back wall sheer from the ground to the
roof; storeys 5, 4 and 4 tall on floors 2 thick, so the tiers start at y
0, 7 and 13; a crenellated parapet round each terrace and the roof.

| Wording | Kept? | Why |
|---|---|---|
| `set back 4 at the sides, 1 at the front` | yes | Each side as a person sees it; a side not named isn't set back, the barracks' sheer back. |
| `4 then 3` | yes | Tier by tier, in the order they rise; the last again for any more, so `set back 2` is unchanged. |
| `none at the back` | yes | Says the sheer side out loud, when that reads better. |
| `6, 4 and 5 tall` on the box line | yes | A height for each storey in turn, as the pens line gives each pen's depth; one list, no new key. |
| `ground storey 6 tall` | no | One more word for one storey; the list says every storey. |
| `set back: front 1, sides 4` | no | Keys and values: harder to read than the sentence. |

| Choice | Why |
|---|---|
| a side not named not set back | The barracks' back is sheer; naming one side and getting the rest stepped would surprise. |
| each tier asks for its own box | The terraces, parapets, ladder and winding stairs follow without change. |

The parsed model: `Box` has two new fields, `heights` (each storey's
height, `()` when the box line gives one) and `setback_sides` (`{side:
amounts}`, `{}` when the set-back is the same all round); `storeys:`
reads to four values, the sides last. Every earlier file still compiles
to exactly the same blocks.

### Refinement after step 98

Climbed the tiers outside (#236, `step98b_outside_stairs.mason.yaml`: the step 98
tiers and `stairs: stone bricks, outside at the sides`): on the lower
terrace, a flight of six against each side of the middle tier, from z 8
up to z 3, each on a column of stone bricks, the landing at z 2 at y 12,
level with the upper terrace's floor, the parapet over the tier's wall
beside it open, and an oak door out of the middle tier under the landing.

| Before | After | Why |
|---|---|---|
| storeys set back had no stairs but winding ones | `outside at the sides` | The barracks' terraces are climbed outside, against each end of the bunk tier. |
| stairs went inside | inside, or outside | One stairs line: where they climb is a part of it. |

| Alternative | Why not |
|---|---|
| `outside stairs:` as a word | The stairs line already says the block and the way they climb. |
| a flight to the roof too | The barracks climbs to its watch platform by a ladder; a later word. |
| no door under the landing | The terrace would be reachable only from above. |

The parsed model: `Stairs.outside` (the sides, `()` inside). Every
earlier file still compiles to exactly the same blocks.

### Greymantle 53: the barracks

Steps 98 and 98b wrote the **barracks**
(`scenes/greymantle/barracks/barracks.mason.yaml`): `box: 26 wide, 10 deep, 6,
4 and 5 tall` raised a block on deepslate bricks, `storeys: 3, set back 4
then 3 at the sides, 1 at the front`, floors 2 thick under a crenellated
watch platform, `walls: stone bricks, deepslate bricks at the foot,
battered 3 high`, open slits and `stairs: stone bricks, outside at the
sides`. Its three tiers land on the Python's `TIER1`, `TIER2` and `KIT`
boxes and levels, its outside stairs on `ext_treads()` and its doors onto
terrace 1 cell for cell, 72 of the base course's 72 stairs among Mason's
74. Cells in common from the lane up: 0.80 of the two together (2407 of
3024), the same block 1199. Not yet: the kit block's walls 2 thick, iron
bands and straps and no windows (Mason puts slits in every tier), the
slits' lintels, the portal, the banners, the ladder to the platform and
the rooms. No other file's blocks changed. The test is
`tests/test_mason_barracks.py`.

### Step 99: towers standing out by different amounts

Stood corner towers out of each wall by its own amount (#237):
`step99_towers_out_by_side.mason.yaml` is a 26 x 9 block of two storeys,
floors 2 thick under a parapet, with `tower: every corner, 5 wide, 3
storeys, standing 1 out, 2 out at the front, crenellated`: each tower 5 x
5, 2 out of the front wall (z 1 to 5 against the wall at z 3), 1 out of
the sides (x 2 to 6 against x 3) and the back, a storey past the roof to
its merlons.

| Wording | Kept? | Why |
|---|---|---|
| `standing 1 out, 2 out at the front` | yes | The standing out word, its amount, then a side's own: the large bank's towers as a person sees them. |
| `flush at the sides` | yes | The gatehouse's towers, flush with the side walls and 2 out at the front. |
| `standing 2 out` on a box | yes | The wall run's wording; a box's towers were a block out only. |
| `standing out 2 at the front and 1 at the sides` | same | How else it is said. |
| `front out: 2` | no | A key and a number; the sentence reads better. |

| Choice | Why |
|---|---|
| a side not named takes the standing out's amount | One number for most towers, a second only where it differs. |
| towers standing out with storeys set back | They rise from the ground at the ground tier's corners; the attic over the middle never meets them. |

The parsed model: `Tower.out_at` (`{side: blocks}`, `{}` when the same
all round) and `Tower.out_of(side)`, `Tower.corner(box, place)`. A wall
run's tower with a side's own amount stops with a message. Every earlier
file still compiles to exactly the same blocks.

### Refinement after step 99

Added a colonnade and an attic (#238, `step99b_colonnade_and_attic.mason.yaml`: the
step 99 block with a third storey, `storeys: 3, set back 8 at the sides
every 2 storeys`, and `patio: front, 2 deep, 18 wide, on the ground,
roofed flat with stone bricks, 2 storeys tall, 6 polished diorite
columns`): six columns at x 8, 11, 14, 17, 20 and 23 on the deck's front
edge between the towers, the door's opening between the middle two, the
entablature level with the floor over the second storey; the attic over
the middle, x 11 to 20, the front and back sheer, a parapet round its
terrace.

| Before | After | Why |
|---|---|---|
| a portico stood on its two corner posts | a row of any number, evenly | The large bank's colonnade of six. |
| an attic had no word | a top storey set back at the sides | Step 98's word: `set back 8 at the sides every 3 storeys`. |

| Alternative | Why not |
|---|---|
| `colonnade:` as a word | A colonnade is a portico with more columns: the patio word, one number. |
| `attic:` as a word | It is a storey set back; one word fewer. |
| `columns every 3` | The count is what a person sees; the spacing follows the width. |

The parsed model: `Patio.post_count` may be any number from 2 (2 and 4
keep their meaning). Every earlier file still compiles to exactly the
same blocks.

### Greymantle 54: the large bank

Steps 99 and 99b wrote the **large bank**
(`scenes/greymantle/bank/bank_large.mason.yaml`): `box: 26 wide, 9 deep, 6, 4,
4 and 4 tall` raised a block on deepslate bricks, `storeys: 4, set back 8
at the sides every 3 storeys` (the attic), floors 2 thick, banded at
every floor, `tower: every corner, 5 wide, 31 tall, standing 1 out, 2 out
at the front, crenellated` and the colonnade of six polished diorite
columns two storeys tall. Its body, attic, towers, columns and
entablature land on the Python's `X0..X1`, `ATTIC_X`, `TOWERS`, `COLUMNS`
and `ENTABLATURE_Y` cell for cell, its floors on `F1`, `F2` and `F3`.
Cells in common from the walking level up: 0.80 of the two together (4752
of 5966), the same block 2795. Not yet: the column bases, capitals and
cornice, the quoins, slits and barred windows, the buttresses on the back,
the copings and the rooms. No other file's blocks changed. The test is
`tests/test_mason_bank_large.py`.

### Step 100: a path that bends and climbs

Laid a path leg by leg (#239): `step100_path_bends_and_climbs.mason.yaml`
is one path 5 wide, `starting at 4 from left and 24 from front, then 4 to
the right, then 6 to the front right, then 4 to the right, then 6 to the
right, rising 3, then 6 to the right, falling 3, then 8 to the right`: a
45 degree leg from x 8 to 14 (its middle stepping x, z, x, z), a climb
over x 19 to 24 to y 3 and back down over x 25 to 30, a slab half step
at x 18, 20, 22, 27, 29 and 31 right across, earth under the raised
blocks, the edge rows stone bricks and a pair of lantern posts on x 20
and 30, standing at the path's level.

| Wording | Kept? | Why |
|---|---|---|
| `starting at 4 from left and 10 from front` | yes | Where it starts, from the site's edges, as `at:` says a place. |
| `then 12 to the right` | yes | One leg at a time, the way a person walks it; no coordinates in pairs. |
| `then 6 to the front right` | yes | A 45 degree leg: the two ways it goes at once; 6 steps each way. |
| `rising 3`, `falling 3` | yes | After the leg it climbs; the half steps follow from the rule. |
| `from 4,8 to 30,8` | no | Coordinates in pairs (as at step 97). |
| `curving right` | not yet | The kit's smooth 90 is two 45s, which the legs already say. |

| Choice | Why |
|---|---|
| the kit's centreline and brush | The greymantle path's bends, cell for cell. |
| the climb spread evenly, down the same climb reversed | The kit's mound: 1 up every 2, alike both ways. |
| earth under a raised path | The ground is flat so far; the mound round it is the cliff dock's gap (ground that isn't flat). |

The parsed model: `Paths.routes`, a `Route` each (its start and legs),
and `Paths.heights` and `Paths.steps` set when built. Every earlier file
still compiles to exactly the same blocks.

### Refinement after step 100

Stairs and junctions (#240, `step100b_path_stairs_and_junctions.mason.yaml`):
a path across at z 14, a second starting on it going to the front (a
tee) and a third going back from the same block (with the second, a
crossing) whose last leg climbs 6 over 6 blocks, a flight of stairs of
polished andesite with stone brick stairs at its edges; a fourth leaving
at x 36 to the back and bending back right, a tee. Each crossing has a
lantern post on the four inner corners of its edge rows, each tee one
either side of its branch's mouth and one across from it.

| Before | After | Why |
|---|---|---|
| a climb had half steps | a climb of a block a block is stairs | The gate stairs at the path's start. |
| posts stood on lines alone | at crossings and tees too | The kit's junction posts. |

| Alternative | Why not |
|---|---|
| `stairs` on the leg | Climbing a block a block says it; one word fewer. |
| a junction word | Where paths meet is where one starts on another. |

Every earlier file still compiles to exactly the same blocks.

### Greymantle 55: the path

Steps 100 and 100b wrote the **path**
(`scenes/greymantle/path/path.mason.yaml`): the showcase's six paths, moved 20
along and 20 back so its lines ending in 0 stay on lines ending in 0, 5
wide of polished andesite between stone brick edges, its 45 degree bends,
the climb over the mound, the gate stairs as a flight, the crossing and
the tee with their posts. Of the Python's 618 path cells Mason lays 598,
each at its walking level; of the blocks on those cells, 811 of 995 (0.82)
are in both, 417 the same block (the Python's walk a random mix of five
stones); 21 of its 23 lantern posts, every one of Mason's among them.
Not yet: the landing pad and its posts, the chevron walk, the inlays, the
mound beyond the path, the gate stub, the river and the bridge. No other
file's blocks changed. The test is `tests/test_mason_path.py`.

### Step 101: a fountain in a paved yard

Stood a fountain in a yard (#241): `step101_fountain.mason.yaml` is a yard on
its own paved with stone bricks inside a gravel lane, a path 3 wide
across it at z 2, and `fountain: 5 wide, 5 deep, 6 from left, 6 from
front, stone bricks, polished diorite coping`: a rim of stone bricks at
y 0 round x 6 to 10, z 6 to 10, polished diorite slabs on it at y 1, and
nine blocks of water inside at y 0 on stone bricks.

| Wording | Kept? | Why |
|---|---|---|
| `fountain:` as a word | yes | A thing that stands in a yard, as a pen does; its size and place as the plots and pens say them. |
| `polished diorite coping` | yes | The rim's cap is what a person names; slabs of it follow. |
| `basin:` | same | How else it is said. |
| `fountain: ..., 2 x 2 water` | no | The water is what the rim leaves. |
| a jet or a spout | not yet | The greymantle basin has none. |

| Choice | Why |
|---|---|
| the rim the theme's walls' block | The court's `wall` role. |
| the water on a floor of the rim's block | One block fewer to name; the court's basin floor is stone. |

The parsed model: `Fountain` (plots.py), and `Build.yard_things`, the
yard's fountains, stores and lantern posts in their lines' order.
`fountain:`, `stores:` and `lantern posts:` may each be said more than
once, as a wall run's `tower:` (`REPEATS`). Every earlier file still
compiles to exactly the same blocks.

### Refinement after step 101

Stores and lantern posts (#242,
`step101b_stores_and_lantern_posts.mason.yaml`: the step 101 yard with
`stores: 3 wide, 2 deep, 2 from left, 11 from front, barrels and hay`, a
second patch `stacked 2 high`, and `lantern posts: at 3 and 12 from left,
at 5 and 13 from front`): barrels and hay bales in turn on each patch, and
four posts of oak fence with a lantern on each.

| Before | After | Why |
|---|---|---|
| a yard had pens, plots and paths | stores and posts standing in it too | The gate court's stores and lanterns. |
| posts stood along paths | at places of their own | The court's posts stand either side of its route, 3 out. |

| Alternative | Why not |
|---|---|
| each stack spelled out (`Bh, hb`) | A pattern of letters is a code to learn; in turn reads plainly. |
| `lantern post:` a line each | Four lines for four posts; two lists say a grid. |

Every earlier file still compiles to exactly the same blocks.

### Greymantle 56: the gate court

Steps 101 and 101b wrote the **gate court**, its fountain variant
(`scenes/greymantle/gate_court.mason.yaml`): a yard on its own, its main route
a path 4 wide of dirt path at x 6 to 9, a lantern post either side front
and back at x 3 and 12, z 5 and 12, the basin at x 10 to 13, z 6 to 9
with its polished diorite coping, and the two patches of stores. Its
posts, basin and stores land cell for cell: of the Python court's 60
blocks, 53 are where Mason has one too (Mason 54; 0.87 of the two
together), 45 the same block. Not yet: the hitching rail, the stores'
stacks in the Python's own pattern, the basin's stone floor and
weathering. No other file's blocks changed. The test is
`tests/test_mason_gate_court.py`.

### Step 102: ground that isn't flat

Gave the site a shape (#243): `step102_cliff.mason.yaml` says `ground: cliff
6 high, 12 back from the front, water 3 deep in front`: on a site 32 x 32
the ground rises 6 blocks at z 12, stone from the bed's row up under a
row of dirt and the grass (the Python dock's soil); in front of the face, water 3 deep (y -9 to
-7) on gravel at y -10. A cottage stands on the clifftop at z 14, its
ground y 0, its blocks exactly those of the same lines on a flat site.

| Wording | Kept? | Why |
|---|---|---|
| `ground:` as a word | yes | The ground is the site's, said once, as the yard is. |
| `cliff 7 high, 16 back from the front` | yes | How high, then where its face stands, from the front as `at:` counts. |
| `water 3 deep in front` | yes | What is at the cliff's foot, and how deep. |
| `heights: 0 0 7 7 ...` (a height map) | no | Numbers in a grid are a code; one cliff says the cliff dock. |
| `hill`, `slope`, a cliff along a side | not yet | No greymantle module needs them. |

| Choice | Why |
|---|---|
| y = 0 the house's ground | A house builds as it always has; its labels, sizes and every check stay as they were. The low ground's level is the cliff's height below. |
| with no house, y = 0 the low ground | A yard on its own counts up from the front, as the water's surface. |
| built flat, then set on the ground | One lookup (`level`) in place of the many places that take the ground as y = -1: the flat ground's blocks and the fence move to their column's level, the buildings stay; yard parts are laid on the ground where they stand. |
| a building on one level | A box over the edge would hang or bury itself; Mason says so. |
| no fence or lane on water | The yard ends at the water's edge. |

The parsed model: `Ground` (ground.py: `cliff`, `back`, `water`, `block`,
and `datum`, the height y = 0 stands at, set when the house is placed),
on `Site.ground` (None with no `ground:` line); `level(site, x, z)`, the
walking level at a column. The Build is unchanged: every coordinate in
it is the world's. A path leg by leg starts at the ground's level where
it starts (`lay_out_route(route, start)`); the step pictures draw the
chunk edges on the ground at each level. A file with no `ground:` line
runs none of it: every earlier file still compiles to exactly the same
blocks.

### Step 103: a path cut into the ground

Took a path down a cliff (#244): `step103_stairs_cut_into_the_cliff.mason.yaml`
is a cliff 7 high with water at its foot and one path, `2 wide, stone
bricks, starting at 6 from left and 13 from front, then 2 to the right,
falling 2, then 2 to the right, ...`: it starts on the clifftop beside
the face and goes down it in three flights of 2 stone brick stairs with a
landing 2 long between each, then 2 on `in a tunnel` along the foot. Where
it runs below the ground the ground is cut away over it, open to the sky;
the face between it and the water is cut down to a stone brick wall a
block high; the tunnel is 3 rows clear under the clifftop, its mouth open
on the face, its floor at y 0, the water's top row y -1.

| Wording | Kept? | Why |
|---|---|---|
| a path's legs, falling | yes | Stairs and landings are what a path climbing a block a block already says (step 100b); the cliff is what it cuts. |
| the cut, the parapet, unsaid | yes | They follow from the ground and the path: one rule, nothing to name. |
| `in a tunnel` after a leg | yes | Whether a leg is under the rock is the one thing the rule can't know. |
| `stairs: cut into the cliff` | no | `stairs:` is a building's; a new word for what the path says. |
| `railed` | not yet | The parapet comes with the cut; a rail elsewhere waits on a module. |

| Choice | Why |
|---|---|
| a path 2 wide, its extra row on the walker's right | The cliff dock's stair is 2 wide; on the right whichever way it goes. Step 100's 'make it an odd number wide' is gone. |
| the parapet the path's block's wall | The Python dock's stone brick wall. |
| the tunnel 3 rows clear | The Python dock's foot tunnel. |
| the cut open to the sky | The Python dock's notch. |

The parsed model: `Route.tunnels`, the index of each leg in a tunnel;
`Paths.cuts` and `Paths.rails` set when built. The step pictures add
`_cut.png` (the cut close up) and `_section.png` (cut along the path)
when a path is cut in. A path on a flat site never runs below the
ground: every earlier file still compiles to exactly the same blocks.

### Step 104: a dock

Laid a dock at the cliff's foot (#245): `step104_dock.mason.yaml` is the step
103 cliff and its path, and `dock: 3 wide, 28 long, 2 from left, spruce,
railed, lantern posts every 4, 3 slips 3 wide, 8 long`: a walkway of
spruce planks at y 0, a block over the water, along the face at z 9 to
11 from x 2 to 29, the tunnel at the path's foot opening onto it; at its
right end 3 slips 3 wide between 4 finger piers 2 wide at x 13, 18, 23
and 28, 8 long out to z 1; spruce log piles on the gravel bed every 3
along the outer row and down each finger; at each tip a mooring post 2
high on both corners, a lantern on one; a spruce fence along the outer row
from x 3 to 11, lantern posts at x 2, 6 and 11.

| Wording | Kept? | Why |
|---|---|---|
| `dock:` as a word | yes | One thing on the water, as a fountain is one thing in a yard. |
| `3 wide, 28 long, 2 from left` | yes | The walkway's size and where it starts; along the cliff's foot is where a dock is. |
| `3 slips 3 wide, 8 long` | yes | What follows the slips is theirs; the fingers between them follow. |
| `railed`, `lantern posts every 4` | yes | As a patio is railed and a path's posts are said. |
| `fingers 2 wide` | same | Said only when not 2. |
| boats in the slips, cargo | not yet | Decor, not the dock's form. |

| Choice | Why |
|---|---|
| the slips at the walkway's right end | The Python dock's; the walkway's left end is where the stair and hoist land. |
| piles every 3, mooring posts and a lantern at each tip | The Python dock's, cell for cell. |
| the rail 2 short of the first finger | The Python dock's: the fingers' mouths stay open. |
| the deck a block over the water | Its top level with a path's walking level 1 over the water's surface. |

The parsed model: `Dock` (dock.py), on `Build.dock`; its `y`, `deck`,
`fingers`, `water`, `piles`, `rail` and `lanterns` set when built. The
step pictures add `_dock.png`, cut along the walkway's outer row. Every
earlier file still compiles to exactly the same blocks.

### Greymantle 57: the cliff dock

Steps 102 to 104 wrote the **cliff dock**
(`scenes/greymantle/cliff-dock/cliff_dock.mason.yaml`), the last greymantle
module Mason couldn't say: on a site 64 x 32, a cliff 7 high with its
face at z 16 over water 3 deep; on the clifftop the boathouse, 9 x 7, its
stone brick walls on a cobblestone course, the top 2 rows a spruce band,
spruce log corner posts, a gable along x, its door in the east wall; the
stair 2 wide cut down the face from x 16 in three flights of 2 with two
landings, the face a stone brick wall parapet, the foot tunnel 3 clear
under the rock; the walkway 3 wide from x 6 to 51 at y -7 on spruce log
piles, four slips 3 wide between fingers 2 wide and 9 long, a rail and
lantern posts at x 6, 18 and 28; lantern posts at the door and the stair
head. Moved so the site starts at the Python's corner (x + 6, z + 16, y -
70: the clifftop is y 0), of the Python's 12810 blocks 12366 are where
Mason has one too (Mason 12477 in its bounds; 0.957 of the two together),
9982 the same block, most of them terrain (all 11625 of the Python's rock,
earth, water and bed cells, its rock a mix where Mason's is stone); of
the built blocks, 733 of the Python's 1185 (with 283 of trees) are in
Mason's 829 (0.57), 640 the same. The stair's treads, landings and
parapet (but the top stair's), the tunnel, the walkway, fingers, piles,
rail and the dock's lanterns land cell for cell. Not yet: the hoist, the
loading bay, the eaves a row higher, the windows in the timber row, the
trees, boats, crates, the forecourt's paving and the lanterns in the
tunnel and on the landings. It has no renders of its own yet. No other
file's blocks changed. The test is `tests/test_mason_cliff_dock.py`.

### Step 105: a river under a bridge

Ran a river under a bridge (#246): `step105_river.mason.yaml` is the step
95b bridge on piers (33 long, walking 4 up, piers 3 thick) without its
cover, on a site 48 x 16 with `ground: river 27 wide, 3 deep, banks 3
high`: a channel x 10 to 36, under the bridge's middle, running front to
back, water y -3 to -1 on gravel at y -4; a bank either side, sheer,
stone up to y -1, dirt at y 0 and 1, grass at y 2. The deck (y 3) is a
row over the banks' grass, as the Python timber bridge's; the piers
stand on the gravel, cobblestone (the foot) up to the water's surface,
stone bricks over it; the solid ends x 7 to 9 and 37 to 39 stand in the
banks from the riverbed up.

| Wording | Kept? | Why |
|---|---|---|
| `river 27 wide, 3 deep` | yes | The river's two numbers, as `cliff 7 high` gives the cliff's. `water 3 deep` reads the same, as on a cliff line. |
| `banks 3 high` | yes | What stands each side, how high, as the cliff's height. |
| `sloping` | yes | The stone bridge's banks climb a block a block; sheer when not said. |
| `22 from left` | same | Only when the river isn't under the bridge's middle; `at:` counts from the left the same way. |
| `sand bed` | yes | The bed's block, when not gravel (on a cliff's water too). |
| `river: 27 wide` as a word of its own | no | The river is the site's ground, as the cliff is: one line. |
| a river along x, a bend, a ford | not yet | Both greymantle bridges cross a river running front to back. |

| Choice | Why |
|---|---|
| y 0 the water's surface under a bridge | A bridge's `high` is then its walking level over the water: 8 for the stone bridge (y 71 over the waterline 63), 4 for the timber. |
| the river under the bridge's middle | Both Python bridges' rivers fill the span between the ends: 81 - 57 = 24, 12 each side; 45 - 39 = 6, 3 each side. |
| the body from the riverbed | The Python bridges' piers and abutments stand on the bed; an end stands in its bank, nothing to say. |
| two rows of earth on a bank | Both Python bridges' banks; the cliff keeps its one (the Python dock's). |
| everything under the water the foot | The timber bridge's cobblestone footings fill its piers and abutments below the surface. |
| a bridge needs a river, a dock a cliff | Each is what its module has; Mason says so. |

The parsed model: `Ground` (ground.py) gains `river` (its width, 0 for a
cliff), `left` (its left edge, set when laid out unless said), `banks`,
`sloping` and `bed` (`gravel` unless said, on a cliff too), the property
`right`, and the property `earth` (rows of earth under the grass: 2 on a
river, 1 on a cliff); `cliff` and `back` now default to 0 so a river is
`Ground(water=3, river=27, banks=3)`. `height` and `wet` follow the
river. `place_river(src, n, site, bridge)` places it and checks it lies
on the site and between the bridge's ends; on a river the datum is 0
under a bridge, the bank's height under a house. `build_bridge` takes a
`bottom`, the body's lowest row (0 on dry ground). `ground` is now a word
a bridge may have (`BRIDGE_WORDS`). The Build is unchanged. The step
pictures draw the chunk edges on the ground at each column's level and
label the river at the left bank's face. A file with no river builds
exactly as before: every earlier file still compiles to exactly the same
blocks.

### Refinement after step 105

Sloped the banks (`step105b_sloping_banks.mason.yaml`: the step 95 bridge on
three arches 9 wide on a site 64 x 16, `ground: river 33 wide, 3 deep,
banks 7 high, sloping, sand bed`): the river x 15 to 47 under the three
openings, water on sand at y -4; each bank climbs a block for every block
back from the water's edge, its first column level with the water's
surface (grass at y -1), to 7 at x 7 and x 55, level with the walking
level. The body stands on the sand from y -3, its ends x 11 to 14 and 48
to 51 through the slopes, each opening open down to the water.

| Before | After | Why |
|---|---|---|
| a bank's face sheer | `sloping` too | The Python stone arch bridge's banks slope 1:1 up to its walking level. |
| the bed gravel | `sand bed` names another | The river's bed is the one block of it a person may want to change. |

| Alternative | Why not |
|---|---|
| `slope 1 in 1` | The one slope a module has; a number to get right for nothing. |
| `banks 7 high at 45 degrees` | Says the same in more words. |

Every earlier file still compiles to exactly the same blocks.

### Greymantle 58: the bridges over their river

Steps 105 and 105b put both greymantle bridges over their river. The
**stone arch bridge** says `ground: river 57 wide, 3 deep, banks 8 high,
sloping`: the river under its three openings (world x 102 to 158, the
Python's span), water y -3 to -1 (the Python's 60 to 62) on gravel, its
banks climbing 1:1 from the water's edge to the walking level, as the
Python's `terrain()`; its body now stands on the riverbed. The **timber
bridge** says `ground: river 39 wide, 3 deep, banks 3 high`: the river
between its stone ends (`LONG_CLEAR` 39), sheer banks with their grass at
y 2 (`BANK_TOP` 3), the deck a row over it; its piers and ends stand on
the bed, cobblestone (their foot) up to the water's surface, as the
Python's footings.

| Shared with the Python | Before | After |
|---|---|---|
| stone: built cells from the waterline up | 2307 of 2633 (0.88), 1204 the same | unchanged |
| stone: every built cell, under the water too | 2307 of 3267 (0.71), 1204 the same | 2757 of 3267 (0.84), 1439 the same (2424 leaving weathering aside) |
| stone: river and banks, in the Python's terrain box | 1178 of 7732 (0.15), 18 the same | 7002 of 7722 (0.91), 6984 the same |
| timber: built cells from the water's top row up | 956 of 1301 (0.73), 836 the same | unchanged |
| timber: every built cell, under the water too | 956 of 1653 (0.58), 836 the same | 1136 of 1653 (0.69), 1016 the same |
| timber: river and banks, in the Python's terrain box | 792 of 4166 (0.19), none the same | 3810 of 4286 (0.89), 3786 the same |

What differs on the ground: the Python shows the banks 3 to 6 blocks
beyond the bridges and the river 6 up and down stream, where Mason's
ground fills the whole site; the stone bridge's approach path in line
with the walk and the timber bridge's dirt path and step are not yet
said. Under the water the Python's pier feet stand a block proud
(the stone bridge's batter and cutwaters, the timber bridge's cutwater
noses and abutment wings) and its footings go down into the bed's row.
No other file's blocks changed.

### Step 106: smooth arches

Smoothed a bridge's arches (#247): `step106_smooth_arches.mason.yaml` is
`bridge: 51 long, 5 wide, 7 high` on `arches: 3, 13 wide, polished
diorite, smooth`: three openings x 9 to 21, 25 to 37 and 41 to 53, each
top in half blocks: the middle three columns top slabs at y 4 (their
underside y 4.5), two whole blocks each side at y 4, then a stair a column
at y 3 and y 2, low to the outside, and the jamb stair on the ground at
y 0; polished diorite slabs and stairs on the faces, stone brick slabs
and stairs between, the polished diorite ring over each column, down
each step and up each side. The step pictures add `_arch.png`, the first
opening close up from the front.

| Wording | Kept? | Why |
|---|---|---|
| `smooth` on the arches line | yes | One word for the whole profile: its runs and stairs follow from the width and the height. |
| smooth the default | no | Every earlier bridge would change; whole steps stay the default. |
| `runs: 8-10 slab, 6-7 block, ...` (the drawn arch text) | no | The column-by-column list the arch study needs; the rule gives the same arch from two numbers already said. |
| `pointed`, `segmental` | not yet | The greymantle bridges' arches are this one shape. |

| Choice | Why |
|---|---|
| runs of two, half a block lower each | the chosen runs (8-10 slab, 6-7 block, 4-5 slab). |
| the runs end where the half ellipse falls more than half a block under them | For 17 wide this leaves three columns of stairs, as the user's; it gives a sensible arch at other widths (7 wide: one run then a stair). |
| stairs a block lower each, the first level with the last run | the chosen columns 3 and 2 (4/4.5, 3/3.5). |
| the jamb a stair on the springing line, a wall up to the next | the user's column 1, the 2.5-block drop faced with the ring. |
| the crown's underside 2.5 under the walk | the user's middle slabs (68.5 under the walk at 71); a row of body over them, then the deck. |

The parsed model: `Arches.smooth` (False unless said). `smooth_soffits(wide,
under)` gives each column's underside pair; `build_smooth` lays one
opening. The Build is unchanged. A file with no `smooth` builds as
before: every earlier file still compiles to exactly the same blocks.

### Greymantle 59: the drawn arch on the stone bridge

Step 106 gave the **stone arch bridge** its smooth arches: `arches: 3, 17
wide, on piers 3 thick, polished diorite, smooth`. Each opening is now
the drawn arch (`DRAWN_RUNS` in `arch_kit.py`): top slabs over the middle
three columns, whole blocks either side half a block lower, top slabs
half a block lower again, a stair at columns 3 and 2, the jamb stair on
the springing line; polished diorite on the faces, stone brick slabs and
stairs between. Each opening matches the Python's block for block,
facing and half too, but the four jamb stairs (deepslate brick in the
Python) and the two chiseled keystones.

| Shared with the Python | Before | After |
|---|---|---|
| built cells from the waterline up | 2307 of 2633 (0.88), 1204 the same, 1974 leaving weathering aside | 2427 of 2633 (0.92), 1402 the same, 2193 leaving weathering aside |
| every built cell, under the water too | 2757 of 3267 (0.84), 1439 the same | 2877 of 3267 (0.88), 1637 the same |

Not yet: the deepslate brick springers and the chiseled keystone (accent
blocks on the ring), the piers' feet and cutwaters, the buttresses on the
20s, the lantern and block posts, the cornice and the kerbs. No other
file's blocks changed.


### Step 107: long and short quoins

Set quoins in a box's corners (#248): `step107_quoins.mason.yaml` is the step
80b house with `corners: polished diorite, quoins 3 high`. In each corner
of its walls, in courses of 3 rows from y 0: y 0 to 2 the corner stone and
the one beside it along the front (or back) wall, y 3 to 5 the corner
stone and the one beside it along the side wall, and so on to the walls'
top, where the crown keeps its own block. The walls run round the corners
in stone bricks; no post is built.

| Wording | Kept? | Why |
|---|---|---|
| `quoins` on the corners line | yes | The corners line already says what is at the corners; one mark turns its block from a post into quoins. |
| `quoins 3 high` | yes | The course's height, as a band's `2 high`; 2 when not said. |
| `long and short`, `long and short quoins`, `quoined` | yes, the same | The mason's names for it. |
| `long and short every 3` (the tall tower house's suggestion) | no | `3 high` says the same with the word every other height in Mason uses. |
| a `quoins:` line | no | A second line for the corners' fact; `quoins:` now points to the corners line. |

| Choice | Why |
|---|---|
| courses counted from the box's lowest wall row, the same rows all round | The Python tower house's ((y - g) // quoin_rows), the foot row in the first course. |
| the first course along the front or back wall, the next along the side | The Python's (k = 0: x + dx). |
| only the walls' blocks replaced | A foot, band, crown, window or door stays: the tower house's crown and base course keep their blocks. |
| each tier's own corners, each tower's but a turret's | A set-back tier's corners are its own; the Python turrets have none. |
| under a turret hung off a corner, the corner stops under its corbels | The Python's quoins stop there, the turret's middle above. |

The parsed model: `read_corners` returns a fifth item, the quoins: `None`,
or `('long and short', rows)` or `('every other row', 1)`. The Build's Box
has three new fields: `quoins` (the block, '' for none), `quoin_way`
(`'long and short'` or `'every other row'`) and `quoin_rows`; with quoins
`box.corners` is the walls' block. `build_quoins` lays them after the
towers. A file with no quoins builds as before: every earlier file still
compiles to exactly the same blocks.

### Refinement after step 107: quoins every other row

`step107b_quoins_every_other_row.mason.yaml` is the step 81b house with
`corners: polished andesite, every other row`: the corner stone alone at y
0, 2, 4, ..., the walls' block between, in each tower's four corners (the
box's own corners are the towers' middles, so they are left out). The step
pictures point the corners label at the front-left tower's corner.

| Wording | Kept? | Why |
|---|---|---|
| `every other row` | yes | Plain, and the banks' pattern exactly. |
| `alternate rows`, `quoins every other row` | yes, the same | |
| `quoins 1 high, short only` | no | Two marks for one pattern. |

### Greymantle 60: quoins on the tall tower house and both banks

Step 107 gave the **tall tower house** its quoins: `corners: polished
diorite, quoins 3 high`, cell for cell with the Python's (the diorite
cells left different are the turrets' heads). Step 107b gave the **small
bank** and the **large bank** theirs: `corners: polished andesite, every
other row`, on each tower's four corners. The Python small bank's quoins
also cover its bands at the corners; Mason's band wins there, as the large
bank's does.

| Shared with the Python (from the walking level up) | Before | After |
|---|---|---|
| tall tower house | 1588 of 1918 cells (0.83), 968 the same block | 1588 of 1918, 1043 the same |
| small bank | 1740 of 2026 cells (0.86), 983 the same block | 1740 of 2026, 1111 the same |
| large bank | 4752 of 5966 cells (0.80), 2795 the same block | 4752 of 5966, 2966 the same |

No other file's blocks changed.

### Step 108: column bases, capitals and a cornice

Gave a portico's columns their bases and capitals and its flat roof a
cornice (#249): `step108_bases_capitals_and_cornice.mason.yaml` is the step 87b
house with `patio: ..., polished diorite columns, chiseled stone brick
bases and capitals, cornice`. Each column's lowest block (on the ground,
y 0) and top block (y 9, under the beam) are chiseled stone bricks; the
roof's front row at y 11 is stone brick stairs, facing the wall, in place
of slabs.

| Wording | Kept? | Why |
|---|---|---|
| `chiseled stone brick bases and capitals` | yes | The patio line already says the columns; their ends follow in the same words. |
| `bases` or `capitals` alone after `and` | yes | Takes the block named with the other. |
| `cornice`, `deepslate brick cornice` | yes | One word; the roof's own block unless named. |
| `column bases:`, `capitals:` lines | no | Second lines for the patio's fact. |
| a cornice on the house's own flat roof | not yet | The banks' parapets have coping instead (#210). |

| Choice | Why |
|---|---|
| the base the column's lowest block, the capital its top | The Python banks' (`column_base` on the ground row, `capital` under the entablature); the column keeps its height. |
| the cornice's stairs facing the wall, bottom half | The Python's (`cornice`, facing +z). |
| the cornice on the front row only | The large bank's porch row keeps its slab (`trim_slab`). |

### Refinement after step 108: the band along the entablature

`step108b_band_along_the_entablature.mason.yaml` is the step 99b block with
`walls: stone bricks, deepslate brick band 1 high at every floor` and the
colonnade's bases, capitals and cornice. The walls' band at y 10 is level
with the colonnade's beam (y 10 to 11), so it runs along the beam too, the
whole depth of the porch: the entablature's deepslate band, as the large
bank's. No word: a band said for the walls goes where the walls' floor is.

The parsed model: `Patio` has three new fields, `base_block`,
`capital_block` (block names, '' for none) and `cornice` ('' none, 'yes'
for the roof's block, or a block name). `build_patio_roof` now lays the
roof and posts (`roof_and_posts`, which returns the roof's lowest row) and
then the bases and capitals. The Build is unchanged otherwise. Files with
neither builds as before but those with a band level with a flat patio
roof's beam: the two banks only.

### Greymantle 61: the banks' column ends, cornices and entablature bands

Steps 108 to 108b gave both banks `chiseled stone brick bases and
capitals, cornice` on their portico and colonnade, and the walls' band at
every floor now runs along their entablatures, as the Python's.

| Shared with the Python (from the walking level up) | Before | After |
|---|---|---|
| small bank | 1740 of 2026 cells, 1111 the same block | 1740 of 2026, 1123 the same |
| large bank | 4752 of 5966 cells, 2966 the same block | 4752 of 5966, 3032 the same |

Not yet: the small bank's entablature and cornice from tower to tower (x 5
to 10; Mason's portico is 4 wide at the columns, x 6 to 9), the lanterns
and the steps beside the columns. No other file's blocks changed.

### Step 109: walls more than 1 thick

Thickened the walls (#250): `step109_thick_walls.mason.yaml` is the step 59b
house with `walls: stone bricks, 2 thick`. Each tier's walls run 2 blocks
in from their face: the ground storey's room is x 4 to 10 inside walls
x 2..3 and 11..12, the upper tier's x 6 to 8. The windows and the door cut
through both rows, the floors' edges inside the walls are stone bricks,
and the ladder hangs on the walls' inside face. The step pictures add
`_walls.png`, the ground storey cut through its windows from above.

| Wording | Kept? | Why |
|---|---|---|
| `3 thick` on the walls line | yes | The walls' own fact, the word every other thickness in Mason uses (`floor: ..., 2 thick`, `wall run: ..., 4 thick`). |
| `walls: 3 blocks thick` | yes, the same | |
| `thick walls` alone | no | No number: how thick? |
| inward, the box's size its outside | yes | The box line keeps saying the footprint; the room shrinks, as the keep's. |

| Choice | Why |
|---|---|
| built last, behind the face's blocks | Everything in the face (windows, doors, bands, posts, quoins) is already there; behind an opening the opening runs on. |
| a floor's edge in the walls turned to wall | The Python keep's slabs run under its walls in its own stone; only the floor's finish stops at the inside face. |
| an inner corner the side wall's block, not the post's | A corner post is the face's; behind it is masonry. |
| refused with stairs, a wing, a plan, a jetty, a chimney inside | Each stands against the inside face, which moves; later steps can move them in. |

The parsed model: `read_walls` returns a thirteenth item, the thickness
(None when not said). The Build's Box has a new field `wall_thick` (1
unless said). `thicken` lays the rows inward; `inner(b, k)` is box b k
blocks in, used for the ladder. A file with no thickness builds as before:
every earlier file still compiles to exactly the same blocks.

### Greymantle 62: the ward keep's walls 3 thick

Step 109 gave the **ward keep** its shell: `walls: 3 thick` (WALL_T 3).
Each tier's walls are 3 blocks thick, the windows and the arched door
through them, the slabs' edges in the walls stone.

| Shared with the Python (from the walking level up) | Before | After |
|---|---|---|
| ward keep | 7500 of 19442 cells (0.39), 3844 the same block | 13176 of 19898 (0.66), 7616 the same |

Not yet: the recessed panels between the corner pilasters (the walls 2
thick there), the quoins every other 3 rows on the arris, the base tier's
slits in place of windows, the gatehouse and the belfry. No other file's
blocks changed.

### Step 110: a wall rail and lantern posts on the walk

Gave a wall run's parapet ward 1's stone wall rail (#251):
`step110_wall_rail_and_lantern_posts.mason.yaml` is the step 93 wall, 44 long,
with `walk: parapet, corbelled 1 out, railed, rail on the parapet, posts
every 5, lantern posts every 10, starting 2 from the left`. Along the
corbelled parapet's top (y 7) a row of stone brick wall; every 5 blocks
from x 2 in, a block of stone bricks in it; every 10, that block carrying
two more of the wall and a lantern at y 10, 4 over the walk. The towers'
floors and decks are stone bricks (`floor: stone bricks, stone bricks
upstairs, 2 thick`), their merlons on the deck.

| Wording | Kept? | Why |
|---|---|---|
| `rail on the parapet` | yes | Says where the rail stands; `railed` keeps its meaning, the inner face. |
| `posts every 5`, `lantern posts every 10` | yes | The yard paths' `lantern posts every 10`, the walls' `posts every 3`. |
| `starting 1 from the left` | yes | The Python's posts are on the world's grid; a run's own frame needs the first one's place. |
| `block posts every 5` | no | `posts` alone is a block of the walls already. |
| a `lantern posts:` line for the walk | no | The yard's word stands lanterns on the ground; these stand in the rail. |

| Choice | Why |
|---|---|
| the rail in place of merlons, not with them | the user's design: no merlons on the rail curtain. |
| a lantern post a block post with two of the rail's block on it | The wall rail section's (`LANTERN_TOP` 4, "the post the same height as the intermediate post and use 2 fences"). |
| counted along each side from its left or front corner | One rule for a straight run and a ring; `starting` shifts the grid. |
| the towers' stone decks from the floor line | The deck is the floor under the merlons; the theme's upstairs floor is spruce, so the file says stone for both floors. No new word. |

The parsed model: `Walk` has four new fields, `top_rail` ('' none, 'wall'
for the walls' wall block, or a block), `posts`, `lanterns` (0 none) and
`start`. `parapet_rail` lays the rail and posts. The Build is unchanged. A
file with no rail on the parapet builds as before: every earlier file
still compiles to exactly the same blocks.

### Greymantle 63: the mini gate's wall rail, and the towers' stone decks

Step 110 gave the **mini gate** ward 1's stone wall rail, a block post
every 5 and a lantern post every 10 from x 3 (the world's X ending in 0
and 5), and its seam tower `crenellated` on a stone deck (`floor: stone
bricks, stone bricks upstairs, 2 thick`). Its stretch is now 28 long, x 2
to 29 as the Python's, which puts the tower (x 14 to 17) and its passage
(x 15 and 16) on the Python's columns. The **curtain wall**'s towers'
floors and decks are stone bricks too.

| Shared with the Python (from the walking level up) | Before | After |
|---|---|---|
| mini gate | 799 of 1049 cells (0.76), 424 the same block | 925 of 991 (0.93), 512 the same |
| curtain wall | 8544 of 9487 cells (0.90), 4652 the same block | 8544 of 9487, 4842 the same |

The curtain's Python is ward 1's crenellated "buttressed" face, so it
keeps its merlons; the rail is for the "buttressed_wallrail" face when the
curtain is written in it. Not yet: the merlons' copings (#210) and the
corbelled tower tops. No other file's blocks changed.


### Greymantle 64: the gatehouse's towers flush at the sides

The **gatehouse**'s towers now say `standing out, 2 out at the front,
flush at the sides` (step 99's words), as the Python's stand: x 58 to 60
and 67 to 69 in the ward's frame, flush with the body's side walls, and z
19 to 21, 2 out of its front. Nothing in the language changed.

| Shared with the Python (from the ground up) | Before | After |
|---|---|---|
| gatehouse | 983 of 1535 cells (0.64), 510 the same block | 1108 of 1432 (0.77), 606 the same |

Not yet: the towers' corbelled tops, the body's corbelled parapet and
small roof, the diorite surround. No other file's blocks changed.

### Step 111: copings on the parapet and the merlons

Capped the parapet and the merlons (#210): `step111_coping.mason.yaml` is the
step 81b house with `roof: flat, oak, parapet, crenellated, polished
diorite coping` and `tower: every corner, 3 wide, 3 storeys, standing out,
crenellated, stone brick coping`. On the parapet (y 10) every column gets
a polished diorite slab on its top: y 12 over a merlon, y 11 over the
parapet between merlons. On each tower's rim, a stone brick slab on each
corner merlon (y 15); the gaps stay open.

| Wording | Kept? | Why |
|---|---|---|
| `polished diorite coping` | yes | The fountain's word (`polished diorite coping`, step 101), on the line with the parapet or merlons it caps. |
| `coping` alone | yes | The walls' own slab, as the banks' stone brick coping. |
| `coped with polished diorite`, `a coping of polished diorite` | yes, the same | The issue's `coped with`. |
| `merlon caps` on the tower line | no | One word for one part: a tower's coping is on its merlons because that is all its rim has. |
| a `coping:` line | no | A second line for the parapet's fact; `coping:` now points to the line. |

| Choice | Why |
|---|---|
| a slab on every column of the parapet, merlon or not | The castle's `parts.parapet` and `wall_run` (coping on the merlons and crenels): the keep's, the curtain walk's, the watch tower's. |
| on a tower's merlons only | Its merlons stand on its rim, with no parapet row under the gaps: `cap_merlons` (the banks', the curtain's and the mini gate's towers). |
| the coping's slab of the block said, or the block itself when the game has none | A coping is slabs; `stone brick slab coping` names the slab. |
| the terraces' parapets coped too | A set-back walk's parapet is the roof's (step 59), the keep's set-back walks as its top. |
| not with a rail on the parapet, nor through outside stairs | The rail stands where the coping would; the stairs' opening is 2 rows. |

### Refinement after step 111: a parapet 2 rows tall

`step111b_parapet_two_tall.mason.yaml` is the step 59 stepped tower with
`roof: flat, oak, parapet 2 tall, polished diorite coping`: round the top
deck and each terrace, two rows of the walls' block and a polished diorite
slab on each column, the banks' coped parapet a row taller.

| Wording | Kept? | Why |
|---|---|---|
| `parapet 2 tall` | yes | The issue's wording; `tall` as every other height. |
| `a 2 high parapet`, `parapet 2 rows tall` | yes, the same | |
| on the walk line (`walk: parapet 2 tall`) | yes | A wall run's or a bridge's parapet the same way; merlons, a rail or a coping on its top row. |
| `parapet 5 tall` | no (1 to 4) | Taller is a wall. |

The parsed model: `Roof` has two new fields, `coping` ('' none, 'yes' for
the walls', or a block) and `parapet_rows` (1); `Walk` has `coping` and
`rows`; `Tower` has `coping`. Reading: `_coping` and `_parapet_rows` in
reading.py. Building: `cope`, `raise_parapet`, `coping_slab` and `rim` in
roof.py, `crenellate_top` in tower.py (a box's and a wall run's towers);
`build_terraces` takes the coping maker and the rows. The Build is
unchanged. Every earlier file still compiles to exactly the same blocks.

### Greymantle 65: copings on the banks, the keep, the watch tower, the curtain and the mini gate

Step 111 gave the greymantle modules their copings, each as its Python's:
the **small bank** and the **large bank** `parapet, stone brick coping`
and `crenellated, stone brick coping` on their towers; the **ward keep**
`polished diorite coping` on its top walk and the set-back walks; the
**watch tower** the same on its lookout's parapet; the **curtain wall**
`polished diorite coping` on its walk, its corner towers on two lines
(`front left and back right`, polished diorite merlon caps; `front right
and back left`, deepslate brick: the ward's accent alternates) and stone
brick caps on the seam towers; the **gatehouse**'s curtain stubs a polished
diorite coping; the **mini gate**'s tower stone brick caps.

| Shared with the Python (from the walking level up) | Before | After |
|---|---|---|
| small bank | 1740 of 2026 cells, 1123 the same block | 1780 of 2026 (0.88), 1163 the same |
| large bank | 4752 of 5966 cells, 3032 the same block | 4838 of 5966 (0.81), 3118 the same |
| ward keep | 13176 of 19898 cells, 7616 the same block | 13404 of 19898 (0.67), 7832 the same |
| watch tower | 944 of 1355 cells, 465 the same block | 976 of 1355 (0.72), 465 the same |
| curtain wall | 8544 of 9487 cells, 4842 the same block | 8741 of 9574 (0.91), 4986 the same |
| gatehouse | 1108 of 1432 cells, 606 the same block | 1116 of 1436 (0.78), 612 the same |
| mini gate | 925 of 991 cells, 512 the same block | 931 of 993 (0.94), 518 the same |

The watch tower's same blocks don't rise: its lookout deck is a row under
the Python's, so its coping is too. Not yet: the keep's and the watch
tower's corner pinnacles with their lanterns (and the brazier), the
merlons on the world's even columns (the curtain, the stubs and the mini
gate count them from each end), the seam towers' and the mini gate
tower's top bands. No other file's blocks changed.

### Step 112: a parapet and tower tops on corbels

Stood a parapet and the towers' tops on corbels (#252):
`step112_corbelled_tops.mason.yaml` is a gatehouse-like block 12 x 7 of two
storeys with `roof: flat, stone bricks, parapet on polished diorite
corbels, crenellated` and `tower: the front corners, 3 wide, 3 storeys,
standing out, 2 out at the front, flush at the sides, crenellated on
polished diorite corbels`. A course of polished diorite stairs, upside
down and facing in, rings the walls a block out in their top row (y 11);
the parapet stands on it (y 12), the merlons on that (y 13). It runs on
round the towers: beside their sides, which are flush with the walls, and
between them at the front. Each tower's top is the same at y 17 to 19.

| Wording | Kept? | Why |
|---|---|---|
| `parapet on polished diorite corbels` | yes | The thing carried, then `on ... corbels`, as the band's `band 2 high at the top, on deepslate brick corbels` and the turret's `on deepslate brick corbels`. |
| `crenellated on polished diorite corbels` on the tower line | yes | A tower's top has no parapet word; its crenellated top is what stands on them. |
| `corbelled 1 out` on the roof | kept for the deck | The watch tower's lookout: the deck steps out, an edge row on the corbels; here the parapet alone stands out. |
| `machicolated` | no | The castle kit's name, but one more word to learn; the corbels say it. |
| `on polished diorite corbels` alone on a tower | no | A turret's corbels already (step 78). |

| Choice | Why |
|---|---|
| the course in the walls' top row, no edge row | The gatehouse's `machicolation`: corbels at T, parapet T + 1, merlons T + 2. |
| none where something stands already, nor in a tower | `parts.course` skips taken cells; the Python's course and parapet also run through the towers' hollows, Mason's not. |
| a tower's merlons on the bigger ring | `machicolation` crenellates the ring a block out. |
| allowed with towers, unlike a corbelled deck | The gatehouse's body and towers both. |

### Refinement after step 112: a wall run's towers crenellated on corbels

`step112b_corbelled_towers_on_a_wall.mason.yaml` is the step 93 wall with
`tower: both ends, 5 wide, 2 storeys, standing out, crenellated on
deepslate brick corbels` and `walk: crenellated, parapet on deepslate
brick corbels, railed`: each tower's parapet a block out on deepslate
brick stairs in its top row (y 11), merlons on it, and the walk's parapet
said the step 112 way, the same blocks as `corbelled 1 out, on deepslate
brick corbels`.

The parsed model: `Roof` has a new field `parapet_corbels` ('' none,
'yes' the walls', or a block); `Tower` has `top_corbels`; the walk's
`parapet on ... corbels` sets `Walk.corbel` to 1 and its `corbel_block`.
Reading: `parapet_on_corbels` in roof.py. Building: `corbel_course` in
roof.py; `crenellate_top` lays a tower's corbelled top and sets its
`roof_y` to the merlons' row; the box's roof is kept out of towers
standing out or outside when its parapet is on corbels. The Build is
unchanged. Every earlier file still compiles to exactly the same blocks.
The step pictures' parapet label now gives the merlons' row from the top
storey's top row, right over a floor under the roof too (it said a row low
there), and a walk's label its coping.

### Greymantle 66: the gatehouse's machicolations

Step 112 gave the **gatehouse** its machicolations, as the Python's:
`roof: flat, stone bricks, parapet on polished diorite corbels,
crenellated` (the corbels at y 11, a block out of the body's walls, the
parapet on them round the body and on past the towers' flush sides and
between them, the merlons at y 13) and `tower: ..., crenellated on
polished diorite corbels` (corbels at y 17, parapet 18, merlons 19), each
cell for cell with the Python's but its course, parapet and merlon inside
the towers' hollows.

| Shared with the Python (from the ground up) | Before | After |
|---|---|---|
| gatehouse | 1116 of 1436 cells (0.78), 612 the same block | 1266 of 1410 (0.90), 752 the same |

The **curtain wall** needs neither: ward 1's corner and seam towers end in
capped merlons on their rim, no corbels (the inventory said corbelled
tops), and its walk's corbelled parapet already meets each tower's wall as
the Python's does. Not yet: the gatehouse's small hip roof inside the
parapet, the diorite surround, banners and torches. No other file's
blocks changed.

### Step 113: the YAML form, a list of buildings

Let Mason read a YAML list of buildings as well as its lines (#227):
`step113_yaml.mason.yaml` is the step 83 house written that way, on a
site two chunks wide, with a fourth entry: a workshop 6 x 4 in the front
right corner (`at: {corner: front right}`), its gable ridge front to
back. Adding a building is adding an entry. See [The YAML form: a list
of buildings](#the-yaml-form-a-list-of-buildings).

| Choice | Why |
|---|---|
| the keys are Mason's words, the values their lines' text | Every word works on day one, one meaning for both forms, and the word table stays the reference. |
| short mappings for box, at, door, windows, roof, walls and storeys only | The common words, where the parts read well named; a mapping for every word would be a second language to learn. |
| the house is the entry with no name, or `name: house` | Other buildings stand `against the house`; a house called something else would need its name in every `against`. |
| shared words at the top, or on the house | Mason's `site:`, `yard:` and `theme:` are once for every building; the house is unnamed, so they are allowed there too. |
| a small YAML reader of our own | The repo takes no dependency but Pillow and numpy; Mason needs a few YAML shapes, and everything else is refused with its line. |
| `.mason.yaml`, not `.yaml` | A Mason file in either form is found as `*.mason*`, and the reader is picked by the name. |

The parsed model is unchanged: `parse_yaml` gives exactly what
`words.parse` gives, `{building's name: {word: (line number, value, value
as written, word as written)}}`, each key read by its word's reader with
the key's line number, its text the Mason line's (a mapping turned into
it) and its word as written the Mason line's (`room box`). `words.add`
is the one line of `parse` both share; `words.read_any` picks the reader
by the file's name, and `compile_text` calls it, so `compile_file` builds
a `.mason.yaml` file and every tool built on it does too. The build
command reads `.mason.yaml` and `.mason.yml` files like `.mason` ones
(a `.mason.yaml` beside a `.mason` of the same name is its twin, left out
of a folder build). `step83_open_to_the_house.mason.yaml` and the cottage's twin build
the same blocks as their originals. Every earlier file still compiles to
exactly the same blocks.

### Step 114: an upper storey over part of the plan

Put a storey over only part of a plan (#228): the owner wanted a second
storey over a back addition and the strip of house beside it ("drop a
6x11 rectangle or whatever covers it"), which Mason could only do by
recutting the house into two buildings.
`step114_upper_storey_over_part_of_the_plan.mason.yaml` is the step 83 house
(its shed left out), its back room a block deeper and as tall as the
house, with `upper box: 5 wide, 8 deep, 4 tall` and `upper at: over the
house, back right`: a spruce storey over the room and the two columns of
the house beside it, 5 x 8, its floor at y 5 where a second storey's
would be, its walls over the house's front and right walls and the
room's back and right walls, those walls' blocks in the floor's row
(the house's corner post carried up). The house's gable roof stops at its
left wall, the room needs no roof under it, and a ladder climbs from the
room against its back wall (x 9, y 1 to 5) through its floor. See [How a
storey over part of the plan is built](#how-a-storey-over-part-of-the-plan-is-built).

| Wording | Kept? | Why |
|---|---|---|
| `upper at: over the house, back right` | yes | An `at:` like `against the house, back right`: the building it is placed by, then which corner; the box line says how big, as every building's does. |
| `upper storey: 6 wide, 11 deep, at the back right` | no | A new word that is a box and a place in one line, and a building's own walls, windows and roof would need words of their own. |
| `room on top: over the room and 2 into the house` | no | Counting into another building is a second way to say a size the box already says. |
| `on top of the house, back right` | no | `on top of the house` already means on its flat roof's deck (`on the roof`). |

| Choice | Why |
|---|---|
| over the named building and everything it opens into | A plan of several boxes is one room only where they open into each other; the owner's addition opened into the house. |
| a second building, not a word on the house | It has its own walls, windows, storeys and roof, as any building; Mason already reads all of them. |
| buildings under it as tall | A storey stands on one floor level; a step in the floor is for later. |
| the roof taken out over it and one block further on the plan's edge | The lower roof runs into its walls; its eaves don't hang out under the upper walls. |
| a ladder, not stairs | A ladder against an outer wall needs no room planned below; stairs up into it are for later. |

The parsed model: `at:` may read `over ...` into `over.Over(who, wall,
end)`, a new `at` value beside `Against` and `OnLot`, filled in with the
names of the plan's buildings (`under`), its rectangle (`rect`), its
floor's lowest row (`floor_y`) and its ladder. Building: `over.lay_out`
from `_house`, `over.stand_over` from `stand_beside`; `in_order` builds a
building over others after every building on the ground. The YAML `at`
mapping takes `over:`. The step pictures label its `at:` as they do a
building stood against another. Every earlier file still compiles to
exactly the same blocks.

### Refinement after step 114: two storeys over part of the plan

`step114b_two_storeys_over_part_of_the_plan.mason.yaml` is the step 114
house in the YAML form, its upper storey `storeys: 2`: the ladder from the
room climbs through its floor (y 1 to 5) and its own ladder goes on up in
the same column (y 6 to 9) to the storey above. The house and the room are
as they were; the same lines in Mason build the same blocks.

### Greymantle 67: the watch tower on floors 2 thick, its deck at the Python's level

No new word: the **watch tower** now says its floors as the Python's,
`box: 7 wide, 7 deep, 5 tall` and `floor: stone bricks, spruce upstairs, 2
thick, under the roof` (step 79's words): each storey 5 rows of wall on a
slab 2 thick, still 7 floor to floor, and the slab under the roof its
deck, walked on at y 21 (`DECK_Y`). The corbel course, the deck's edge
ring, the parapet, its merlons and their coping all rise a row to the
Python's, cell for cell.

| Shared with the Python (from the ground up) | Before | After |
|---|---|---|
| watch tower | 976 of 1355 cells (0.72), 465 the same block | 1081 of 1323 (0.82), 641 the same |

Not yet: the yard wall's merlons and coping, the gate's posts and
lanterns, the corner pinnacles, the solid pyramid and its finial. No other
file's blocks changed.

### Step 115: solid towers and roofs

Filled a tower or a roof with its block (#253):
`step115_solid_towers.mason.yaml` is the step 81 house with `tower: every
corner, 3 wide, 4 storeys, standing out, crenellated, solid`: each corner
tower stone bricks from the ground to its top row (y 0 to 18), no rooms,
floors or windows inside, the merlons on its rim. The greymantle banks'
corner towers are masonry through, and the ward keep's spire and the watch
tower's pyramid are filled with tiles; Mason built every one hollow.

| Wording | Kept? | Why |
|---|---|---|
| `solid` | yes | One mark, the same on the tower and the roof line: what the part is made of all through. |
| `filled` | yes, the same | |
| `solid masonry`, `filled with stone bricks` | no | The block is the walls' (a tower) or the roof's (a roof) already; a second block inside is for later. |
| `no rooms` | no | Says what is missing, not what is there. |

| Choice | Why |
|---|---|
| a tower in the box's corner filled from over the box | Its lower storeys are the box's rooms. |
| no windows in a solid tower | A window into masonry is a blind hole. |
| a solid tower's spire or hip roof solid too | A solid tower is solid to its tip; a hollow tower with a solid spire is for later. |
| not outside the box, nor a corbelled turret | A tower outside has doorways into the house on every storey; a turret hangs off the wall. |
| only empty cells filled | A chimney, a crow step or a ladder already in the attic stays. |

### Refinement after step 115: a solid spire

`step115b_solid_spire.mason.yaml` is the step 61 house with `roof: flat, oak,
parapet, crenellated, spire of deepslate tiles, drum 4 tall, solid`: the
spire filled with deepslate tiles under its rings, from over the drum to
its point, as the ward keep's. The same `solid` fills a hip, gable or shed
roof under its slopes (`roof: hip, oak, solid`) and a cone over a round or
octagonal plan; a flat roof alone has nothing to fill and says so.

The parsed model: `Roof` and `Tower` each have a new field `solid`
(False). Reading: `SOLID` in roof.py, read by `read_roof` and
`read_tower` with `_flag`. Building: `fill_solid` (and `_column_top`) in
roof.py, called at the end of `_roof_on`, `_spire_on` and `_cone_on`;
`fill_tower` in tower.py; a deck spire's and a tower's roof take the
`solid` on. The Build is unchanged. Every earlier file still compiles to
exactly the same blocks.

### Greymantle 68: solid towers on the banks, a solid spire on the keep

Step 115 filled the parts the Python builds solid: the **large bank**'s
and the **small bank**'s corner towers (`tower: ..., crenellated, stone
brick coping, solid`), the **ward keep**'s spire (`spire, drum 14 tall,
solid`), the **watch tower**'s lookout pyramid (`lookout roof: hip, flush,
not steep, solid`) and the **apothecary**'s hipped roof (`roof: hip,
deepslate tiles, not steep, solid`).

| Shared with the Python (from the walking level up) | Before | After |
|---|---|---|
| large bank | 4838 of 5966 cells (0.81), 3118 the same block | 5378 of 6218 (0.86), 3399 the same |
| small bank | 1780 of 2026 cells (0.88), 1163 the same block | 1844 of 2026 (0.91), 1197 the same |
| ward keep | 13404 of 19898 cells (0.67), 7832 the same block | 13988 of 19898 (0.70), 8416 the same |
| watch tower | 1081 of 1323 cells (0.82), 641 the same block | 1116 of 1323 (0.84), 676 the same |
| apothecary | 384 of 623 cells (0.62), 129 the same block | 402 of 623 (0.65), 132 the same |

Not used: the enchanting tower's spire is solid in the Python too, but
Mason's cone is taller (2 rows a ring to the Python's 3 rows a stage
from a wider base): filled, it shares less (0.76, from 0.79), so it waits
for a cone's own rows. The large bank's front-left tower has a small room
and a ladder shaft in the Python; Mason's is solid through. No other
file's blocks changed.

### Step 116: merlons on the site's even blocks

Stood merlons on the site's even blocks (#254):
`step116_merlons_on_even_blocks.mason.yaml` is the step 91b ring with `walk:
crenellated, merlons on even blocks, railed`: along the front and back
every merlon at an even x, along the sides at an even z, counted from the
site's corner, so the rhythm runs on unbroken from tower to tower.
Counted from each corner of the ring, as before, the 32-wide front and
back each had two merlons side by side in the middle. The greymantle
ward's walls stand their merlons on the world's even columns.

| Wording | Kept? | Why |
|---|---|---|
| `merlons on even blocks` | yes | Says where they stand, in the blocks every line counts in. |
| `merlons on odd blocks` | yes | The other half, for a wall whose corner falls the other way. |
| `merlons on the even columns`, `merlons on even blocks of the site` | yes, the same | |
| `merlons in line with the world` | no | The site is what Mason counts in; a world is the Python's frame. |
| `merlons from the left` | no | A wall has many lefts; a block's number has one. |

| Choice | Why |
|---|---|
| x along the front and back, z along the sides | Each merlon counted along its wall, as the castle kit's `crenellate` with world parity. |
| on the roof, tower and walk lines alike | One wording wherever merlons stand. |
| not round a plan | A round ring's merlons follow its faces (step 88). |

The parsed model: `Walk`, `Roof` and `Tower` each have a new field
`merlons` (None: counted from each corner; 0 even; 1 odd). Reading:
`_merlons` in reading.py (`MERLONS`), called by `read_walk`, `read_roof`
and `read_tower`. Building: `crenellate` in roof.py takes `parity`. The
Build is unchanged. Every earlier file still compiles to exactly the same
blocks.

### Greymantle 69: the curtain's merlons on the even columns

Step 116 stood the **curtain wall**'s walk merlons and the **gatehouse**'s
curtain stubs' on the site's even blocks (`walk: crenellated, merlons on
even blocks, ...`), as ward 1's. The corner and seam towers' merlons are
caps on their corners in the Python, and stay as they are.

| Shared with the Python (from the walking level up) | Before | After |
|---|---|---|
| curtain wall | 8741 of 9574 cells (0.91), 4986 the same block | 8794 of 9521 (0.92), 5122 the same |
| gatehouse | 1266 of 1410 cells (0.90), 752 the same block | 1268 of 1406 (0.90), 758 the same |

The mini gate's walk has a rail on its parapet, no merlons, and its
tower's merlons are corner caps as the curtain's: nothing to move. No
other file's blocks changed.

### Step 117: eaves above the walls

Started a roof a row higher (#255): `step117_eaves_above_the_walls.mason.yaml`
is the step 2 house with `roof: gable, oak, eaves above the walls`: the
eave stairs at y 4, over the walls' top row (y 3), not level with it, the
front and back walls carried up a row under the next row of stairs, the
ridge at y 7. Mason's roofs start level with the walls' top; the greymantle
lighthouse's cottage and the cliff dock's boathouse sit their eaves on the
walls, so each whole roof was a row low.

| Wording | Kept? | Why |
|---|---|---|
| `eaves above the walls` | yes | Says where the eaves are, which is what differs; the rest of the roof follows them. |
| `eaves over the walls`, `eaves a row up` | yes, the same | |
| `roof on the walls` | no | Every roof is on its walls. |
| `raised 1` | no | `raised:` is the house's own plinth. |
| a taller box | no | It adds a row of wall all round, windows and floors too, not only under the roof. |

| Choice | Why |
|---|---|
| every row a row up, the ridge too | The roof's shape is unchanged; it stands a row higher. |
| the walls filled up to it | The same rule as any row over a wall; no gap under the eaves. |
| not a flat roof or a spire | Their slabs and eave already lie over the walls' top. |
| not with dormers, a half storey or a jetty so far | Each sets its own rows against the roof's slope. |

The parsed model: `Roof` has a new field `eaves_up` (False). Reading:
`EAVES_UP` in roof.py, read with `_flag`. Building: `_roof_on` lifts each
row by it; the compiler refuses it with dormers, a half storey or a jetty.
A wing's roof is the roof's copy, so it follows. The Build is unchanged.
Every earlier file still compiles to exactly the same blocks.

### Greymantle 70: the lighthouse's cottage and the cliff dock's boathouse roofs

Step 117 put the **lighthouse**'s cottage roof (`cottage roof: gable,
deepslate tiles, not steep, eaves above the walls`, the eaves at y 73 as
`COT_RIDGE` counts them) and the **cliff dock**'s boathouse roof on their
walls, as the Python's.

| Shared with the Python | Before | After |
|---|---|---|
| lighthouse (from the walking level up) | 623 of 945 cells (0.66), 288 the same block | 676 of 911 (0.74), 339 the same |
| cliff dock (built blocks) | 733 of 1281 cells (0.57), 640 the same block | 831 of 1211 (0.69), 728 the same |
| cliff dock (all, terrain too) | 12366 of 12921 (0.957), 9982 the same | 12464 of 12851 (0.970), 10070 the same |

Not used: the apothecary's hipped roof starts at the walls' top too, but
climbs in half rows to a ridge at y 100; a row up, it shares more cells
(0.67 from 0.65) but its ridge would be a row over the Python's, so it
waits for a roof of half rows. No other file's blocks changed.

### Step 118: a crenellated yard wall under a coping

Gave the yard wall a parapet's top (#256):
`step118_crenellated_yard_wall.mason.yaml` is the step 60b house with `yard:
cobblestone, 3 wide path to the door, walled, 3 tall, crenellated,
polished diorite coping, gate`: merlons on the wall's top (y 3) every
other block, counted from the nearer corner of the yard's edge, so each
corner is a merlon and the 16-long back wall has two side by side in the
middle, and a polished diorite slab on every column, on a merlon (y 4) or
on the wall between them (y 3), as the greymantle watch tower's yard wall.

| Wording | Kept? | Why |
|---|---|---|
| `crenellated`, `polished diorite coping` on the yard line | yes | The parapet's own words (steps 59 and 111), on the line that says the wall. |
| `walled, crenellated` read as one part | yes | Each is a part of the line, in any order. |
| a `yard wall:` line | no | A second line for one wall; the yard line says it already. |
| on a fence | no | A fence has no top to crenellate or cope. |

| Choice | Why |
|---|---|
| counted from each corner of the yard's edge | The watch tower's yard: its sides read the same from either end, as a parapet's (`crenellate`). |
| the merlons of the wall's block, the foot only at the bottom | The wall's top row is its block. |
| a coping on every column | As the parapet's (step 111): the watch tower's slabs over merlons and crenels alike. |
| none on the gate | The gate is an opening; its posts and lintel are for later. |

The parsed model: `Yard` has two new fields, `crenellated` (False) and
`coping` ('' none, 'yes' the wall's, or a block). Reading: `read_yard`
takes them with `_flag` and `_coping` after the sides are joined.
Building: `top_of_wall` in yard.py (using `crenellate` and `cope` from
roof.py), called by `build_fence`. The Build is unchanged. Every earlier
file still compiles to exactly the same blocks.

### Greymantle 71: the watch tower's crenellated yard wall

Step 118 gave the **watch tower**'s yard wall its merlons and polished
diorite coping (`yard: 3 wide dirt path to the door, walled, 3 tall,
crenellated, polished diorite coping, gate`), cell for cell with the
Python's but at the gate and the corners, where the Python stands posts
with lanterns.

| Shared with the Python (from the ground up) | Before | After |
|---|---|---|
| watch tower | 1116 of 1323 cells (0.84), 676 the same block | 1199 of 1323 (0.91), 743 the same |

Not yet: the gate's deepslate brick posts, dark oak lintel and lanterns,
the lantern posts on the yard wall's corners and the lookout's corners,
the finial. No other file's blocks changed.

### Step 119: a spire's rows a ring

Let a spire or cone climb its own number of rows to each ring (#257):
`step119_three_rows_a_ring.mason.yaml` is the step 61 house with `spire of
deepslate tiles, drum 4 tall, 3 rows a ring`: over its eave, each ring two
full blocks under a stair facing in, the point three rows too, a steeper
spire to y 26 (two rows a ring: y 22).

| Wording | Kept? | Why |
|---|---|---|
| `3 rows a ring` | yes | The spire's own unit: it steps in a ring at a time (see How a spire is built). |
| `3 rows each ring`, `3 rows per step`, `1 row a stage` | yes, the same | |
| `steeper` | no | `steep` already means twice as fast on a sloping roof; a number says how much. |
| `pitch 3` | no | A pitch is a slope, not rows. |

| Choice | Why |
|---|---|
| the eave stays one row | It hangs outside the walls; only the rings over them climb. |
| the point the same rows | A point is the last ring. |
| 1 to 4 | Steeper than 4 is a needle. |

### Refinement after step 119: one row a ring

`step119b_one_row_a_ring.mason.yaml` is the step 88 round tower with `roof:
spire, deepslate tiles, flush, 1 row a ring`: its cone a stair ring a row,
from the walls, a low cap, as the greymantle lighthouse's lantern roof.

The parsed model: `Roof` has a new field `ring_rows` (2). Reading: in
`read_roof`. Building: `_spire_on` and `_cone_on` build each ring over the
walls as that many rows (full blocks under a stair), a spire's point too;
a spire on the deck takes it on. The Build is unchanged. Every earlier file
still compiles to exactly the same blocks.

### Greymantle 72: the lighthouse's lantern cap

Step 119 gave the **lighthouse**'s lantern roof its rings 5, 3 and 1 a
row each from y 104 (`ROOF_STAGES`, `lantern roof: spire, deepslate tiles,
flush, 1 row a ring`), cell for cell but the finial.

| Shared with the Python (from the walking level up) | Before | After |
|---|---|---|
| lighthouse | 676 of 911 cells (0.74), 339 the same block | 677 of 881 (0.77), 360 the same |

Not used: the ward keep's pyramid steps 1, 2, 2, 3 and 3 rows from its
widest ring, so `3 rows a ring` shares more of its solid cells but stands
its point at y 104 to the Python's 98; it waits for rings of their own
rows. The enchanting tower's spire stages start on the bell floor's top
row and narrow by their own chamfers, which neither 2 nor 3 rows a ring
matches. No other file's blocks changed.

### Greymantle 73: the armory's forge stack inside its wall

No new word: the **armory** now stands its forge stack inside, against the
forge wall (`chimney: inside, back, stone bricks, 4 wide, with a hearth, 1
above the ridge, capped`, step 53's word), where the Python's hood and
stack are, not outside the wall where the Python has nothing. Its x 6..9,
its top and cap rows are as they were; the fire is in its foot.

| Shared with the Python (from the walking level up) | Before | After |
|---|---|---|
| armory | 324 of 567 cells (0.57), 211 the same block | 372 of 538 (0.69), 248 the same |

Not yet: the hood 6 wide and 2 deep over the hearth row, the stack in the
wall's own plane above the eaves (Mason's a block in), the blast furnaces
and lava pots. No other file's blocks changed.

### Step 120: windows at chosen blocks

Let a wall's windows go where the line says, in place of spread evenly
(#258): `step120_windows_at_chosen_blocks.mason.yaml` is the step 35 house
made 11 wide and two storeys with `windows: front at 3 and 8, back at 5,
2 tall`: the front's windows 3 and 8 blocks from the box's front left
corner (x 5 and 10), the back's 5, on both storeys, none in the sides.

| Wording | Kept? | Why |
|---|---|---|
| `front at 3 and 8` | yes | The wall, then where: the same `at` as `at: 3 from left`, and short. |
| `front at 2, 5 and 8`, `each side at 4`, `each wall at 7 and 15` | yes, the same | A list keeps its commas and `and`; `each side` is both sides, `each wall` all four. |
| `front at 3 and 7 upstairs` | yes | As every other part of the line marked `upstairs`. |
| `windows at x 5 and 10` | no | The site's x moves when the building does; counted from its own corner, a building keeps its windows wherever it stands. |
| `3 from the left at the front` | no | Longer, and `left` reads as the left wall. |

| Choice | Why |
|---|---|
| counted from the box's front left corner (0), x along the front and back, z along the sides | One frame for every wall, the frame `at:` and the Python modules use; the back is not counted from its own left as seen from behind. |
| a pair's lower block | As a door pair's. |
| no block kept beside a door | A placed window is where the line says; Python modules often have one beside the door. One on the ground storey's door or hearth, or off the wall's run between its corners, is a mistake. |
| on a storey set back past it, left out | The upper wall is shorter: the line still says one set of blocks. |
| a tower's walls ignore the blocks | They are the box's; a tower takes the wall's number or `per wall`. |

### Refinement after step 120: in YAML

`step120b_windows_at_chosen_blocks_in_yaml.mason.yaml` is the step 120
house in Mason's YAML form, its windows a mapping: `windows: {front: [3,
8], back: [5], each side: 1, tall: 2, front upstairs: [3, 7], wide
upstairs: 2}`. A wall given a list is placed at those blocks; given a
number, that many are spread along it; a key ending ` upstairs` is for
the storeys above. It reads as the line `2 tall, front at 3 and 8, back
at 5, 1 on each side, 2 wide upstairs, front at 3 and 7 upstairs` and
builds the same blocks; `python -m blockrender.mason to-yaml` writes any
line as its text, so every file still round-trips.

| Choice | Why |
|---|---|
| `[3, 8]` a list, `2` a number | YAML already tells the two apart, so a wall needs no second key. |
| a `[ ]` in a `{ }` | The one nesting the YAML reader now takes (yaml_subset.py); a `{ }` in a `{ }` or a `[ ]` in a `[ ]` is still refused. |

The parsed model: `Windows` has new fields `at` ({wall: [blocks]}), `rows`
({wall: [rows]}, `towers` too), `up` (1), `columns`, `slits` and
`heights` ({(x, y, z) of each window's lowest block: how tall}, set when
built; trim reads it); `Windows.at_of(storey, wall)` gives a wall's
blocks; `count(storey, wall, placed=True)`. Reading: in `read_windows`
(`_join_lists`, `_placed`); the YAML mapping in yaml_form.py `_windows`.
Building: geometry.py's `_spread` now hands its panes to `_panes`, which
placed windows use too (windows.py `_spots`). The Build is unchanged.
Every earlier file still compiles to exactly the same blocks.

### Step 121: windows a row higher

Start the windows two rows up from the floor (#215):
`step121_windows_up_over_a_base_course.mason.yaml` is the step 120 house 5 tall
on a base course of polished andesite (`walls: stone bricks, polished
andesite at the foot`) with `windows: front at 3 and 8, back at 5, 2 tall,
2 up`: each window from y 3, the floor at y 1, a row of wall over the
course, on both storeys.

| Wording | Kept? | Why |
|---|---|---|
| `2 up` | yes | #215's wording; with `2 tall` it reads as the window's place and size. |
| `2 up upstairs` | yes | As `2 tall upstairs`. |
| `from the second row` | no | Longer, and `row` already counts from the walking level in `at rows`. |

| Choice | Why |
|---|---|
| counted from the storey's walking level, 1 the old start | So `1 up` is what every file already builds. |
| up and tall at most the storey's height | The window stays under the floor over it. |

### Step 122: windows between the columns

`step122_windows_between_the_columns.mason.yaml` is the step 108b house, a long
block, with `windows: iron bars, 2 tall, 2 wide, between the columns`: a
pair of iron bars in the middle of each gap of its colonnade but the
door's (x 9, 12, 18 and 21), on each storey whose front wall is behind
them, as the greymantle large bank's.

| Wording | Kept? | Why |
|---|---|---|
| `between the columns` | yes | What the window is placed by; the patio line names its columns. |
| `between the posts` | no | The posts of a patio stand in the same places; one wording. |
| `front between the columns` | yes, the same | The columns stand in front of the front wall only. |

| Choice | Why |
|---|---|
| the door's gap left out, on every storey | The Python bank's first floor keeps it wall too. |
| the lower block when a gap can't centre it | As a door pair's. |
| needs a roofed front patio | Its posts are what the line counts from. |

### Step 123: windows at rows

`step123_windows_at_rows.mason.yaml` is the step 89b tower with `windows: glass
panes, 2 tall, front at rows 6 and 11, left at rows 2 and 7, back at rows
2 and 12, right at rows 1 and 10`: each face's windows at the rows the
line says, counted up from the walking level (row 0) to each window's
lowest block, not one a storey; they climb round the tower with its
stair, as the greymantle lighthouse's slits.

| Wording | Kept? | Why |
|---|---|---|
| `left at rows 2 and 7` | yes | The wall, then where up it: the same `at` as the blocks. |
| `front at 3 and 8 at rows 1 and 9` | yes | Both: those blocks, at those rows. |
| `between the columns at rows 1 and 9` | yes | The same, from the columns. |
| `at y 3 and 8` | no | The site's y moves with a raised box or a cliff; rows are the building's. |

| Choice | Why |
|---|---|
| row 0 the ground storey's walking level | `2 up` counts from it too; a tower's `31 tall` from its foot. |
| as tall as the windows of the storey it is in, which it must fit | A window across a floor is a mistake: the message names the storey's rows. |
| the wall's number or one in its middle when no blocks are said | A row needs a window; one is the plain case. |
| clear only of a door on that storey | A window over the door, upstairs, is where many towers have one. |

### Refinement after step 123: slits in the towers

`step123b_slits_in_the_towers.mason.yaml` is the step 115 house with `windows:
1 per wall, iron bars, 2 tall, slits in the towers at rows 6, 11 and 16`:
a slit of iron bars a block wide in the middle of each solid tower's two
outer faces at each row, cut into the masonry, as the greymantle large
bank's.

| Wording | Kept? | Why |
|---|---|---|
| `slits in the towers at rows 6, 11 and 16` | yes | The windows line says the windows; the towers are where. |
| `in the towers at rows ...` | yes | Windows as wide as those upstairs. |
| `tower windows: slits at rows ...` | no | A word for one part of another word: `tower` is a word, so `tower windows:` would read as a building called "tower"; one place for windows (step 13's choice). |
| `tower: ..., slits` | no | The windows line already says the block and how tall (step 75's choice). |

| Choice | Why |
|---|---|
| the two outer faces, the sides the tower's corner names | Its other faces are against the box or hidden by it. |
| in place of the towers' windows storey by storey | One way for a tower's windows on a line. |
| as tall as the windows upstairs | A slit is in a tower, above the ground storey. |
| not on a corbelled turret | Its rows start high on the wall; not needed yet. |

The Build is unchanged. Every earlier file still compiles to exactly the
same blocks.

### Greymantle 74: windows where the Python modules have them

Steps 120 to 123b put fifteen modules' windows where their Pythons
have them:

- the **large bank**: `windows: iron bars, 3 tall, 2 wide, 2 tall upstairs,
  between the columns at rows 1 and 9, back at 6, 9, 15 and 18 at row 9,
  slits in the towers at rows 15, 21 and 26` and `trim: polished
  andesite` (the quoin blocks over and under each barred window): every
  one of its 104 iron bars cell for cell;
- the **ward keep**: `each wall at 7 and 15 at rows 26, 38, 50 and 62`, its
  Gothic pairs from `WIN_SILL` 2 on the middle and upper shafts only, none
  in the base tier;
- the **tall tower house**: `each side at 3 and 6, front at 2 and 5
  upstairs, back at 2 and 5 upstairs`, flanking the breast as the Python's;
- the **stonemason**: `front at 2 and 9, back at 2, 5, 6 and 9, left at 2
  and 4, right at 3 and 8`, the back's pair beside the door;
- the **Nether portal hall**: `2 up, front at 1 and 7, each side at 2 and
  3`, its side windows a pair of single panes;
- the **logging hut**: `2 up, front at 2 and 6, right at 3`;
- the **lighthouse**: each face's windows at the Python's slit rows, where
  no stair is just inside and the cottage doesn't stand;
- the **small bank**: `front at 4 at row 7, back at 4 at rows 1 and 7, each
  side at 4 at rows 1 and 7, slits in the towers at row 19`, every iron bar
  cell for cell;
- the **armory** (`2 up, front at 2 and 7, each side at 4`), the
  **apothecary** (`2 tall, front at 1 and 5, left at 2`), the **kitchen
  house** (`back at 1, left at 3 and 4`), the **butcher** (`left at 3`),
  the **stable** (`back at 3, 6 and 9`), the **lava house** (`each side at
  2, 3, 4, 8 and 9 upstairs, front at 5 and 6 upstairs, back at 5 and 6
  upstairs`, its 3-wide upper windows as single panes side by side) and the
  **cottage** (`back at 3 and 6`; its YAML twin `windows: {per wall: 2,
  back: [3, 6], each side upstairs: 1, tall: 2}`).

| Shared with the Python (from the walking level up) | Before | After |
|---|---|---|
| bank (large) | 5378 of 6228 cells (0.86), 3397 the same block | 5378 of 6228 (0.86), 3549 the same |
| ward keep | 13988 of 19898 (0.70), 8416 the same | 14492 of 19914 (0.73), 8722 the same |
| tall tower house | 1588 of 1918 (0.83), 1043 the same | 1588 of 1918 (0.83), 1074 the same |
| stonemason | 608 of 673 (0.90), 446 the same | 608 of 673 (0.90), 459 the same |
| Nether portal hall | 490 of 636 (0.77), 248 the same | 490 of 636 (0.77), 258 the same |
| logging hut | 346 of 526 (0.66), 315 the same | 346 of 526 (0.66), 325 the same |
| lighthouse | 677 of 881 (0.77), 360 the same | 677 of 881 (0.77), 384 the same |
| bank (small) | 1845 of 2033 (0.91), 1193 the same | 1845 of 2033 (0.91), 1221 the same |
| armory | 372 of 538 (0.69), 248 the same | 372 of 538 (0.69), 255 the same |
| apothecary | 402 of 623 (0.65), 132 the same | 402 of 623 (0.65), 135 the same |
| kitchen house | 611 of 719 (0.85), 436 the same | 611 of 719 (0.85), 442 the same |
| butcher | 415 of 596 (0.70), 258 the same | 415 of 596 (0.70), 260 the same |
| stable | 279 of 462 (0.60), 204 the same | 279 of 462 (0.60), 205 the same |
| lava house | 1038 of 1334 (0.78), 760 the same | 1038 of 1334 (0.78), 764 the same |
| cottage | 385 of 492 (0.78), 350 the same | 385 of 492 (0.78), 352 the same |

Not used: the enchanting tower's windows are already one in each face's
middle; placed at rows, with none over the door or in the enchanting
room, it shares no more (457 the same either way), and its purple glass
in the top room is a block of its own. Not yet: the keep's upper shaft
pairs at 8 and 14 (one set of blocks a line: they take the middle shaft's
7 and 15), its base tier's open slits beside glass windows; the tall
tower house's ground floor slits open (one block a line); the
lighthouse's slits across a floor or behind the stair; the butcher's
loft windows level with its floor (`0 up`); the cottage's back window
over the stair's landing. No other file's blocks changed.

### Step 124: a spire in stages

Let a spire go up in stages, each its own rows and narrowing (#259):
`step124_spire_in_stages.mason.yaml` is the step 88 house as an octagon
11 wide with a floor under the roof, its spire a list of stages:

```yaml
roof:
  style: spire
  block: deepslate tiles
  stages:
    - {rows: 1, out: 1, chamfer: 4}
    - {rows: 2, chamfer: 3}
    - {rows: 3, chamfer: 3}
    - {rows: 3, chamfer: 2}
    - {rows: 3, chamfer: 2}
    - {rows: 3, chamfer: 1}
    - {rows: 3, chamfer: 0}
```

the same as the line `roof: spire, deepslate tiles, in stages of 1, 2,
3, 3, 3, 3 and 3 rows, the first 1 out, chamfers 4, 3, 3, 2, 2, 1 and 0`:
an eave row 13 wide on the floor's top row (y 10), then stages 11, 9, 7,
5, 3 and 1 wide, each a block in from the one under it, each with its own
corner cut, to the point at y 27, as the greymantle enchanting tower's.
Steps 115b (`solid`) and 119 (`N rows a ring`) could only make a spire of
rings steeper or filled; neither the keep's pyramid (no eave, three rows
a ring, a flat top) nor the tower's spire (an eave on the floor, its
chamfers its own) came out of them.

| Wording | Kept? | Why |
|---|---|---|
| `in stages of 1, 2 and 3 rows` | yes | The stages, from the bottom up, by the one number each always has; a Mason list, as `box: 6, 4 and 5 tall`. |
| `in 4 stages of 3 rows` | yes, the same as `in stages of 3, 3, 3 and 3 rows` | The keep's, said short. |
| `the first 1 out`, `the first 2 in` | yes | Only the first stage is placed against the walls; every other is placed against the stage under it. |
| `stepping in 1, 2 and 1` | yes | Each stage after the first, or one number for all; 1, the plain step, when left out. |
| `chamfers 4, 3, 3 and 2` | yes | One a stage, as the rows; an octagon's corner cut is what the Python names a stage by. |
| `stages: [{rows: 4, in: 1}, ...]` on one line | no | A `{ }` in a `[ ]` in a `{ }`: the YAML reader takes one nesting; the list goes on lines of its own under `stages:`. |
| `stages: [3, 3, 3]` | yes | The short YAML form, every stage a block in. |
| `widths 13, 11 and 9` | no | A width is the walls' less the insets; said twice, the two could disagree. |

| Choice | Why |
|---|---|
| no eave of its own, no point added | The stages are the whole spire: an eave is a first stage `1 out`, and the last stage is the top, flat (the keep's, under its beacon) or a needle (the tower's, under its finial). |
| each row from the stage's edge in to the next stage's ring | The stage above stands on it, the middle hollow, as the cone's rings are backed (step 88). |
| stairs on the top row's edge, but on 5 cells or fewer | The castle kit's `octagon_stages` rule: a plus or a needle is full blocks. |
| the first stage on a floor under the roof's top row | As a flat roof's deck is that floor (step 84); the enchanting tower's eave is the bell floor's top row. |
| any width, odd or even | A spire of stages needn't close on one block. |
| chamfers all or none | A list a stage long is read the one way; left out, each stage is cut as its width says. |

### Refinement after step 124: on a drum

`step124b_deck_spire_in_stages.mason.yaml` is the step 61 house with `spire of
deepslate tiles, drum 4 tall, solid, in 3 stages of 3 rows`: on the drum,
with no eave, stages 7, 5 and 3 wide, three rows each, filled, a flat
3 x 3 on top, as the ward keep's pyramid.

The parsed model: `Roof` has a new field `stages` (a tuple of (rows,
inset, chamfer) from the bottom up: the inset from the walls on every
side, less than 0 out; the chamfer None for as its width says), the
castle kit's own (inset, chamfer, rows). Reading: `read_stages` and
`_join_stage_lists` in roof.py; the YAML roof mapping takes `stages`,
`first`, `stepping in`, `chamfers` and `solid`, and `stages:` as a list of
`{rows, in, out, chamfer}` (yaml_form.py `_stage_maps`). Building:
`_stages_on`, `stage_cells` and `check_stages` in roof.py, from
`build_roof`, `_roof_on_plan` and `build_deck_spire`; plan.py's
`shape_cells` takes a chamfer. The Build is unchanged. Every earlier file
still compiles to exactly the same blocks.

### Greymantle 75: the keep's pyramid and the enchanting tower's spire in stages

Step 124 gave the **ward keep** its pyramid as the Python builds it (`spire,
drum 14 tall, solid, in 4 stages of 3 rows`: 12, 10, 8 and 6 wide from
`PYR_Y` 86, no eave, its top y 97 under the iron layer, cell for cell) and
the **enchanting tower** its spire (`in stages of 1, 2, 3, 3, 3, 3 and 3
rows, the first 1 out, chamfers 4, 3, 3, 2, 2, 1 and 0`: the eave on the
bell floor's top row, y 24, then `SPIRE_STAGES` from y 25, the point at y
41, the Python's top tile under its finial).

| Shared with the Python (from the walking level up) | Before | After |
|---|---|---|
| ward keep | 13988 of 19898 cells (0.70), 8416 the same block | 14148 of 19846 (0.71), 8676 the same |
| enchanting tower | 1526 of 1924 (0.79), 457 the same | 1620 of 1860 (0.87), 604 the same |

Not used: the tower's spire `solid` (1644 of 1991, 0.83, 622 the same):
the Python's bell chamber is hollow in its two lowest stages. Not yet: the
keep's iron layer and beacons, the tower's finial. The spire points: the
keep's at y 97 (98 before, a tile wall a row over the Python's tiles), the
tower's at y 41 (37 before). No other file's blocks changed.

### Greymantle 76: YAML twins to copy from

No new word: the **tall tower house**, the **small bank** and the **watch
tower** each have a YAML twin beside their `.mason` files
(`tall_tower_house.mason.yaml`, `bank_small.mason.yaml`,
`watch_tower.mason.yaml`), written with `python -m blockrender.mason
to-yaml` and tidied into the mapping forms (`box: {wide: 8, deep: 10,
tall: 4}`, `door: {wall: front, wide: 2}`, the small bank's windows as
`{block: iron bars, front: [4], front rows: [7], ...}`, the lookout's
roof `{style: hip, flush: yes, steep: no, solid: yes}`), each line's
Python source kept as a note. Each builds exactly the blocks its `.mason`
file builds (`tests/test_mason_yaml.py`). The reference now starts with a
YAML file ([Start here](#start-here-a-file-in-yaml)), and the word table
gives each mapping form beside its line. No file's blocks changed.

### Step 125: a drum 2 thick

Made a spire's drum thicker than a block (#260):
`step125_drum_two_thick.mason.yaml` is the step 61 house with `spire of
deepslate tiles, drum 4 tall, 2 thick`: the drum 7 x 7 outside, its walls
two blocks thick, 3 x 3 inside, as the greymantle ward keep's drum.

| Wording | Kept? | Why |
|---|---|---|
| `2 thick` after the drum | yes | As the walls' `3 thick` (step 109): inward from its face. |
| `drum 2 thick`, `2 blocks thick` | yes, the same | |
| `drum 14 tall and 2 thick` | yes, the same | `and` is a comma. |
| `thick drum` | no | How thick is the number. |

| Choice | Why |
|---|---|
| 1 to 3, leaving room inside | A solid drum is for later; the keep's is hollow. |
| inward from its face | The spire on it and the walk round it stay where they were. |

The parsed model: `Roof` has a new field `drum_thick` (1). Reading: in
`_deck_spire`. Building: `build_deck_spire` lays its ring that thick;
`check_deck_spire` leaves room inside. The Build is unchanged. Every
earlier file still compiles to exactly the same blocks.

### Greymantle 77: the keep's drum 2 thick

Step 125 made the **ward keep**'s drum two blocks thick (`drum 14 tall, 2
thick`), as `spire()` builds it (`min(...) < 2`), y 72..85.

| Shared with the Python (from the walking level up) | Before | After |
|---|---|---|
| ward keep | 14148 of 19846 cells (0.71), 8676 the same block | 14588 of 19910 (0.73), 8974 the same |

Not yet: the drum's belfry openings, its deepslate brick and diorite rings
and corner columns. No other file's blocks changed.

### Step 126: a roof on the deck

Stood a sloping roof on a flat roof's deck (#261):
`step126_hip_roof_on_the_deck.mason.yaml` is the step 112 house with
`roof: flat, stone bricks, parapet on polished diorite corbels,
crenellated, hip of deepslate tiles`: a low hip roof inside the parapet,
flush, not steep, on the largest rectangle of the deck its towers' tops
leave clear (12 x 6, the front row a walk): rings 12 x 6 and 10 x 4 from
y 12, a top 8 x 2 at y 14, as the greymantle gatehouse's.

| Wording | Kept? | Why |
|---|---|---|
| `hip of deepslate tiles` on the roof line | yes | As `spire of deepslate tiles` on the deck (step 61): the flat roof says what stands on it. |
| `gable of ...`, `hip on the deck`, `hip inside the parapet` | yes | The other style, the theme's block, said plainly. |
| a second building `on the roof` with a hip roof | no | It brings walls or posts and a floor; this roof sits on the deck itself. |
| `roof: hip, inside the parapet` | no | The roof line says one roof; the flat one with its parapet is the main one. |

| Choice | Why |
|---|---|
| the largest rectangle with nothing on it | A tower's top or a stair head stands on the deck; the roof keeps clear without a size to work out. |
| flush, not steep | A roof inside a parapet hides behind it; it can't overhang the walk. |
| built after the towers | Their tops are what it keeps clear of. |
| a spire or a roof | One thing stands in the middle of a deck. |

The parsed model: `Roof` has new fields `deck_roof` ('' none, 'hip',
'gable'), `deck_roof_block` and `deck_roof_top` (set when built).
Reading: in `read_roof`; the compiler gives it the theme's roof block.
Building: `deck_roof_area` and `build_deck_roof` in roof.py, called from
the compiler after the towers. The Build is unchanged. Every earlier file
still compiles to exactly the same blocks.

### Greymantle 78: the gatehouse's hip roof

Step 126 stood the **gatehouse**'s low hip roof of slate on its deck
(`roof: flat, stone bricks, parapet on polished diorite corbels,
crenellated, hip of deepslate tiles`), behind its towers, cell for cell
(the Python's top row is full tiles where Mason's is stairs).

| Shared with the Python (from the ground up) | Before | After |
|---|---|---|
| gatehouse | 1268 of 1406 cells (0.90), 758 the same block | 1340 of 1406 (0.95), 814 the same |

Not yet: the diorite surround, banners and torches. No other file's
blocks changed.

### Step 127: a finial

Topped a spire with a finial (#262):
`step127_topped_with_a_finial.mason.yaml` is the step 124 house with
`topped with: [polished diorite, amethyst block, amethyst cluster]` in its
roof mapping (the line `..., topped with polished diorite then amethyst
block then amethyst cluster`): a layer a row on the needle, y 28 to 30, as
the greymantle enchanting tower's finial.

| Wording | Kept? | Why |
|---|---|---|
| `topped with a then b` | yes | What sits on the top, bottom up; `then` as `4 then 3` on storeys, so a block's name keeps its own words. |
| `capped with`, `tipped with`, `a finial of` | yes, the same | |
| `finial: ...` | no | A word for a part of the roof; the roof line says the spire. |
| `topped with iron blocks and beacons` | no | `and` is a comma on a line: it would read as two parts. |

| Choice | Why |
|---|---|
| each layer a block in, while wider than 2 | The ward keep's 6 x 6 top carries 4 x 4 iron under 2 x 2 beacons; a point carries one block a layer. |
| on any spire's top | A spire of rings ends on its tile wall, a staged one on its last stage. |

### Refinement after step 127: a beacon on the spire

`step127b_beacon_on_the_spire.mason.yaml` is the step 124b house with
`topped with iron blocks then beacons`: on the flat 3 x 3 top an iron
block a block in, and a beacon on it, as the ward keep's.

The parsed model: `Roof` has new fields `topped` (the layers' blocks,
bottom up) and `finial_top` (set when built). Reading: in `read_roof`;
the YAML roof mapping takes `topped with` as a list. Building: `top_with`
and `spire_top_cells` in roof.py, after a spire, a cone, a spire in stages
or a spire on the deck. The Build is unchanged. Every earlier file still
compiles to exactly the same blocks.

### Greymantle 79: the keep's beacon and the enchanting tower's finial

Step 127 laid the **ward keep**'s iron layer and beacons on its pyramid
(`topped with iron blocks then beacons`: 4 x 4 at y 98, 2 x 2 at y 99)
and the **enchanting tower**'s finial on its needle (`topped with polished
diorite then amethyst block then amethyst cluster`, y 42 to 44), cell for
cell.

| Shared with the Python (from the walking level up) | Before | After |
|---|---|---|
| ward keep | 14588 of 19910 cells (0.73), 8974 the same block | 14608 of 19910 (0.73), 8994 the same |
| enchanting tower | 1620 of 1860 (0.87), 604 the same | 1623 of 1860 (0.87), 607 the same |

No other file's blocks changed.

### Step 128: corner pinnacles

Stood a pinnacle on each corner of a parapet (#263):
`step128_corner_pinnacles.mason.yaml` is the step 59 house with `roof: flat,
oak, parapet, crenellated, corner pinnacles of polished diorite with
lanterns`: on each terrace's parapet and the roof's, every corner carried
a row over its merlon, a block of polished diorite on it and a lantern on
that, as the greymantle keep's `parapet_ring`.

| Wording | Kept? | Why |
|---|---|---|
| `corner pinnacles of polished diorite with lanterns` | yes | Where, what of, and what on them, in the order they're seen. |
| `pinnacles at the corners`, `corner pinnacles` | yes, the same | Left without a block, the walls'. |
| `lanterns on the corners` | no | The lantern stands on the pinnacle; the pinnacle is the part. |

| Choice | Why |
|---|---|
| a row over the merlons, then the block, then the lantern | The keep's: the corner wall to y + 2, accent_a at y + 3, the lantern at y + 4. |
| the terraces' parapets too | As the roof line's merlons and coping run round them. |
| needs `crenellated`, a square box | The corner is a merlon carried up; a plan has no corners. |

The parsed model: `Roof` has new fields `pinnacles` ('' none, 'yes' the
walls', or a block) and `pinnacle_lanterns`. Reading: in `read_roof`.
Building: `pinnacle` in roof.py, from `build_roof` and, through its
parapet maker, `build_terraces`. The Build is unchanged. Every earlier
file still compiles to exactly the same blocks.

### Greymantle 80: the keep's corner pinnacles

Step 128 gave the **ward keep**'s three walks their corner pinnacles with
lanterns (`corner pinnacles of polished diorite with lanterns`), as
`parapet_ring` builds them, cell for cell.

| Shared with the Python (from the walking level up) | Before | After |
|---|---|---|
| ward keep | 14608 of 19910 cells (0.73), 8994 the same block | 14632 of 19910 (0.73), 9025 the same |

Not used: the watch tower's lanterns stand on its lookout's posts and its
yard wall's corners, not on a parapet's. No other file's blocks changed.

### Step 129: recessed panels

Set a wall back between its corner pilasters (#266):
`step129_recessed_panels.mason.yaml` is a house 15 x 15 in two tiers set
back 2, its walls 3 thick:

```yaml
walls:
  block: stone bricks
  foot: cobblestone
  thick: 3
  pilasters: 3
  recessed: 1
```

the same as the line `walls: stone bricks, cobblestone at the foot, 3
thick, panels recessed 1 between pilasters 3 wide`: on each face of each
tier the 3 columns at each end stay at the face, the corner pilasters,
and the wall between them is a block back, from the tier's second row to
under the floor over it, its windows and its door set back with it, as
the greymantle ward keep's tiers.

| Wording | Kept? | Why |
|---|---|---|
| `panels recessed 1 between pilasters 3 wide` | yes | What is set back, how far, and what stays proud, in the order seen. |
| `recessed panels between pilasters 3 wide`, `panels set back 1 ...` | yes, the same | 1 when the depth is left out. |
| `panels recessed 1` alone | no | The pilasters' width is the design; the error asks for it. |
| `corners: ..., standing out` with a width | no | That adds pilasters outside the box; the keep's stand in its face, the panels set in. |
| YAML `panels: {recessed: 1, pilasters: 3}` | no | A mapping in the walls mapping: the reader takes one nesting; the two keys go in the walls mapping itself. |

| Choice | Why |
|---|---|
| from the tier's second row to its top storey's last row of wall | `keep_concept.py`'s `rec_lo` to `y1 - 2`: the plinth row on the walk and the slab at the top stay at the face, framing each tier's panel. |
| through the floors between storeys | The Python clears the face through its mid-tier slab too. |
| a window, trim and a door moved back with the panel | The Python's glass is "in the panel plane"; a door cut off at the foot row would be half a door. |
| needs walls thicker than the recess | A wall 1 thick has nothing behind its face to be the panel. |

The parsed model: `Box` has new fields `panels` (the recess, 0 none) and
`pilasters` (their width). Reading: in `read_walls` (the `PANELS`
pattern; the older error for `recessed` alone now asks for the
pilasters' width as well as offering corners standing out); the YAML
walls mapping takes `thick`, `pilasters` and `recessed`. Building:
`check_panels`, `panel_tiers`, `panel_columns` and `recess_panels` in
walls.py, called from the compiler after the walls are thickened; the
weathering takes the panels' new face. The Build is unchanged. Every
earlier file still compiles to exactly the same blocks.

### Refinement after step 129: a foot 2 high

`step129b_foot_two_high.mason.yaml` is the step 129 house with `cobblestone 2
high at the foot` (YAML `foot rows: 2`): a base course of two rows, the
panels from the row above it, as the keep's `BASE_COURSE` 2.

| Wording | Kept? | Why |
|---|---|---|
| `cobblestone 2 high at the foot`, `cobblestone at the foot 2 high` | yes | As a band's `2 high`. |
| `2 rows of cobblestone at the foot` | no | The block's name goes first on the walls line, as everywhere else. |

The parsed model: `Box` has a new field `foot_rows` (1). Reading: in
`read_walls`; the YAML walls mapping takes `foot rows`. Building: the
shell lays the foot that many rows (a square box or a plan);
`panel_tiers` starts the ground tier's panels above it. The Build is
unchanged. Every earlier file still compiles to exactly the same blocks.

### Greymantle 81: the keep's recessed panels and base course

Steps 129 and 129b gave the **ward keep** its pilasters and panels
(`walls: cobblestone 2 high at the foot, 3 thick, panels recessed 1
between pilasters 3 wide`): on every tier the face between the corner
pilasters 3 wide a block back from `rec_lo` to under the tier's slab,
its windows in the panels' plane, its two rows of cobblestone under the
base tier's panels, cell for cell with `tier()`.

| Shared with the Python (from the walking level up) | Before | After |
|---|---|---|
| ward keep | 14632 of 19910 cells (0.73), 9025 the same block | 15132 of 16708 (0.91), 8783 the same |

The same-block count falls: the panels' new face is weathered by Mason's
pattern, where the hidden blocks behind the old face were plain stone
bricks that matched the Python's plain ones more often (left
unweathered, the panels share 9243). The weathered panels look like the
Python's, so they stay. Not yet: the windows at the Python's blocks and
rows (sayable since step 123, but the keep's render script labels a
ground-storey window), the gatehouse, the bands at each tier's top. No
other file's blocks changed.

### Step 130: trees

Stood trees in the yard (#269): `step130_trees.mason.yaml` is a cottage
in a fenced yard with three trees, a list of entries under `trees:`:

```yaml
trees:
  - {kind: oak, left: 4, front: 4, seed: 1}
  - {kind: oak, left: 26, front: 4, seed: 3}
  - {kind: birch, left: 27, front: 11, seed: 6}
```

each entry what a line says (`trees: oak, 4 from left, 4 from front,
seed 1`, a line a tree): a trunk 4 to 6 tall by its seed, a birch a row
taller, and ragged leaves in its top four rows, as the greymantle
castle kit's `parts.tree`, cell for cell.

| Wording | Kept? | Why |
|---|---|---|
| `trees: oak, 6 from left, 17 from front, seed 3` | yes | What, where (as stores and fountains say it) and which of its shapes. |
| `seed 3` | yes | The kit's trees differ by a seed (their height and the leaves' corners); a number keeps the same tree every time. `pattern 3` the same. |
| `5 tall` | no | Height alone leaves the leaves' corners unsaid; the seed gives both. |
| several trees on one line, `at 6 and 10 from left` | no | Lantern posts read two lists as a grid; trees stand where they stand, one a line (one an entry in YAML). |
| `spruce`, `dark oak` | not yet | The kit's conifers and 2 x 2 trunks are other shapes; no greymantle module needs one. |

| Choice | Why |
|---|---|
| the castle kit's shape, cell for cell | The greymantle stable, lighthouse and cliff dock plant `parts.tree`; the same shape lets a Mason file match them. |
| leaves only in the air | As the kit's `_leaf`: a tree by a fence or a wall leaves them standing. |
| on the ground's level | On a cliff the tree stands on the level under its trunk, as lantern posts do. |

The parsed model: a new word `trees` (repeatable, said for the whole
site, as `stores`), read into `Tree` (x, z, seed, kind; its trunk cells
and top set when built). Reading: `read_trees` in plots.py; the YAML
form takes a list of `{kind, left, front, seed}` mappings. Building:
`tree_height`, `tree_cells` and `build_tree` in plots.py, from the
compiler's yard parts. The Build is unchanged (the trees are in
`yard_things`). Every earlier file still compiles to exactly the same
blocks.

### Greymantle 82: the stable's shade oaks and the cliff dock's trees

Step 130 planted the **stable**'s two shade oaks in its paddock
(`trees: oak, 6 from left, 17 from front, seed 3` and `trees: oak, 10
from left, 9 from front, seed 5`, the style's `stable_paddock` trees)
and the **cliff dock**'s five clifftop oaks (dock.py's spots and seeds,
moved by the site's x + 6, z + 16), each cell for cell.

| Shared with the Python | Before | After |
|---|---|---|
| stable (from the walking level up) | 279 of 462 cells (0.60), 205 the same block | 392 of 462 (0.85), 318 the same |
| cliff dock (the built blocks) | 831 of 1211 (0.69), 728 the same | 1114 of 1211 (0.92), 1011 the same |

Not used: the lighthouse's five trees stand off its Mason site (only
seven of their leaves reach it). No other file's blocks changed.

### Step 131: belfry openings

Opened a spire's drum in a belfry (#270):
`step131_belfry_openings.mason.yaml` is a house 14 x 14 with a flat
roof, its spire of deepslate tiles in 5 stages on a drum 10 tall and 2
thick:

```yaml
roof:
  style: flat
  block: stone bricks
  parapet: yes
  crenellated: yes
  spire: deepslate tiles
  drum: 10
  drum thick: 2
  belfry: 2 wide by 6 tall
  belfry sills: polished diorite
  belfry heads: chiseled stone bricks
  solid: yes
  stages: [2, 2, 2, 2, 2]
```

the same as the line `roof: flat, stone bricks, parapet, crenellated,
spire of deepslate tiles, drum 10 tall, 2 thick, belfry openings 2 wide
by 6 tall, polished diorite belfry sills, chiseled stone brick belfry
heads, solid, in 5 stages of 2 rows`: in the middle of each of the
drum's faces an opening 2 wide and 6 tall from its third row, through
both blocks of its walls, a polished diorite slab under it and a
chiseled block over it, as the greymantle ward keep's belfry. The roof
mapping now also takes a flat roof's `parapet`, `crenellated`, `spire`,
`drum` and `drum thick`, so a spire on a deck is written in YAML without
a line.

| Wording | Kept? | Why |
|---|---|---|
| `belfry openings 2 wide by 8 tall` | yes | One phrase: on a roof line a bare `2 wide` is the spire's width. |
| `polished diorite belfry sills`, `belfry sills of polished diorite` | yes | As `polished diorite coping`: the block, then the part. |
| `belfry heads`, `belfry lintels` | yes, the same | |
| `belfry: ...` a word | no | `belfry` names a lookout on the deck (a building on the roof); the openings are in the drum. |

| Choice | Why |
|---|---|
| one opening a face, in its middle | The keep's `belfry_cols` default; a list of columns is for later. |
| from the drum's third row | `keep_concept.py`: the foot row, the sill row, then the opening. |
| through the drum's whole thickness | A belfry is open; the Python clears both blocks. |

The parsed model: `Roof` has new fields `belfry` ((wide, tall) or ()),
`belfry_sill` and `belfry_head`. Reading: in `_deck_spire`; the YAML
roof mapping takes `parapet`, `crenellated`, `spire`, `drum`, `drum
thick`, `belfry`, `belfry sills` and `belfry heads`. Building:
`dress_drum` in roof.py, from `build_deck_spire`; `check_deck_spire`
keeps the openings clear of the corners and under the top row. The Build
is unchanged. Every earlier file still compiles to exactly the same
blocks.

### Refinement after step 131: the drum's rings and corners

`step131b_drum_rings.mason.yaml` is the step 131 house with `deepslate brick
drum corners, deepslate brick drum foot, polished diorite drum band`
(YAML `drum corners:`, `drum foot:`, `drum band:`): the drum's outer
corners dark every row, a dark ring in its lowest row and a diorite one
in its top row, under the spire, as the keep's `spire()` lays them.

The parsed model: `Roof` has new fields `drum_foot`, `drum_band` and
`drum_corners`. Reading and building as step 131's. The Build is
unchanged. Every earlier file still compiles to exactly the same blocks.

### Greymantle 83: the keep's belfry and drum rings

Steps 131 and 131b gave the **ward keep**'s drum its belfry (`belfry
openings 2 wide by 8 tall, polished diorite belfry sills, chiseled stone
brick belfry heads`: `BELFRY_H` 8 rows from y 74 at `belfry_cols` 5 and
6 of each face) and its rings and corners (`deepslate brick drum
corners, deepslate brick drum foot, polished diorite drum band`), cell
for cell with `spire()`.

| Shared with the Python (from the walking level up) | Before | After |
|---|---|---|
| ward keep | 15132 of 16708 cells (0.91), 8783 the same block | 15132 of 16580 (0.91), 8935 the same |

The Python's 64 other cells in the drum are its render shadows (a plane
of polished blackstone behind each opening), not blocks of the keep. No
other file's blocks changed.

### Step 132: bands at every set-back

Ran a band round each tier at its set-back (#271):
`step132_bands_at_every_set_back.mason.yaml` is the step 129 house 19 x
19 in three tiers set back 2:

```yaml
walls:
  block: stone bricks
  foot: cobblestone
  thick: 3
  pilasters: 3
  recessed: 1
  set-back bands: [polished diorite, deepslate bricks]
  plinth: yes
```

the same as the line `walls: stone bricks, cobblestone at the foot, 3
thick, panels recessed 1 between pilasters 3 wide, polished diorite then
deepslate brick band at every set-back, with a plinth`: round the tier
under each set-back, in the set-back floor's two rows, a row of polished
diorite under a row of deepslate bricks, the floor under the roof
banded the same, and a row of deepslate bricks round the tier above in
its lowest row, as the greymantle ward keep's string course (`accent_a`
at `y1 - 1`), deck edge (`accent_b` at `y1`) and plinth (`accent_b` at
`y0`).

| Wording | Kept? | Why |
|---|---|---|
| `polished diorite then deepslate brick band at every set-back` | yes | The blocks bottom up, `then` as a finial's layers (step 127); the place as `at every floor` says it. |
| `with a plinth` | yes | A part of its own: the walk's first row of the tier above, the band's last block. |
| `band at every floor` at a set-back | no | `at` runs round the storey above, which at a set-back is the smaller tier; the floor's rows show on the tier under it. |
| YAML `set-back bands: polished diorite then deepslate bricks` | yes, the same as the list | |

| Choice | Why |
|---|---|
| on the tier under the set-back, in the floor's rows | Where the floor's edge shows: the deck's edge. |
| the floor under the roof too | The keep's top tier is banded under its walk as the others are. |
| laid after the walls are thickened | In the face alone, as the Python's face canvas lays it; the thickening would carry it inward. |

The parsed model: `Box` has new fields `band_more` (the band's blocks
after the first) and `band_plinth`; `band_at` may be `'setback'`.
Reading: in `read_walls`; the YAML walls mapping takes `set-back bands`
(a list) and `plinth`. Building: `setback_floors` and
`build_setback_bands` in walls.py, from the compiler after the
thickening and the panels. The Build is unchanged. Every earlier file
still compiles to exactly the same blocks.

### Greymantle 84: the keep's string courses, deck edges and plinths

Step 132 banded the **ward keep**'s tiers (`polished diorite then
deepslate brick band at every set-back, with a plinth`): the diorite
string course and the deepslate brick deck edge on each tier's slab (y
22 to 23, 46 to 47, 70 to 71) and the plinth on each walk (y 24, 48),
cell for cell with `tier()`.

| Shared with the Python (from the walking level up) | Before | After |
|---|---|---|
| ward keep | 15132 of 16580 cells (0.91), 8935 the same block | 15132 of 16580 (0.91), 9527 the same |

Not used: the quoins on the pilasters' arris (`QUOIN_ROWS` 3, every
other course counted from each tier's `rec_lo`): Mason's quoins count
from the ground and `every other row` is a row a course. No other file's
blocks changed.

### Step 133: a frontispiece

Stood a block out of the middle of the front (#274):
`step133_frontispiece.mason.yaml` is the step 132 house, its storeys 12
tall, with

```yaml
frontispiece:
  wide: 11
  tall: 7
  out: flush
  band: deepslate bricks
  parapet: yes
  crenellated: yes
  coping: polished diorite
  towers: 3 wide by 10 tall
  tower band: polished diorite
  slits: [2, 6]
  slits tall: 2
  passage: 3 wide by 4 tall
  arched: yes
  portcullis: yes
```

the same as the line `frontispiece: 11 wide, 7 tall, flush, deepslate
brick band, parapet, crenellated, polished diorite coping, towers 3
wide by 10 tall, polished diorite tower band, slits 2 tall in the
towers at rows 2 and 6, passage 3 wide by 4 tall, arched, portcullis`:
a block 11 wide in the face's row, filling the panel's recess, flush
with the pilasters; 7 rows with a deepslate brick top row, a parapet
and merlons under a polished diorite coping; its end columns towers 3
wide and 10 tall under a polished diorite row, merlons on their ends, a
slit 2 tall up each at rows 2 and 6; and a passage 3 wide and 4 tall
through it and the front wall in place of the door, stairs in its top
corners, iron bars across its top row a block in. The front's windows
are upstairs only (`front upstairs: [5, 12]`); a window behind it would
be walled up.

| Wording | Kept? | Why |
|---|---|---|
| `frontispiece:` a word | yes | The architectural name for a block standing out of a façade's middle; it covers a gatehouse front, a porch tower and a forebuilding, so `gate front:` and `forebuilding:` are the same word. |
| `wing: front, ...` | no | A wing is a room with the box's storeys, floors and roof; this is a solid block in front of the face, with its own top. |
| `tower: front, ...` | no | A tower stands in a corner, or along a wall run; this one is in the middle of the front and has towers of its own. |
| `flush` / `1 out` | yes | As `standing 2 out` on a tower; `flush` because the keep's stands in the face, filling the recess. |
| `parapet, crenellated, polished diorite coping` | yes | A flat roof's words, read the same way: a row round the top, merlons on it, slabs on merlons and gaps. |
| `towers 3 wide by 10 tall`, `passage 3 wide by 4 tall` | yes | One phrase each, `by` as the belfry's openings (step 131): a bare `3 wide` is the frontispiece's own. |
| `slits 2 tall in the towers at rows 2 and 6` | yes | The windows line's slits in the towers (step 123), the height in the phrase. |
| `polished diorite tower band` | yes | The block, then the part, as `polished diorite drum band` (step 131b). |
| `passage:` its own line | no | That word goes through a box's front and back walls; this way in goes through the frontispiece and the front wall only, so it is said on the frontispiece's line. |

| Choice | Why |
|---|---|
| the coping on the gaps too | The keep's gatehouse caps every column of its parapet and towers, as a parapet's coping does. |
| merlons counted from each corner | As every other crenellation in Mason; the Python's middle counts from the left and adds the last (2 blocks differ). |
| windows behind it walled up, not refused | A house written with windows spread along the front keeps them where the frontispiece leaves room. |

The parsed model: a new `Frontispiece` (frontispiece.py) under the word
`frontispiece`, its `cells` set when built. Reading: `read_frontispiece`;
the YAML form's `frontispiece` mapping. Building: `wall_up` and
`build_frontispiece` from the compiler, after the panels and the bands
at every set-back, its columns weathered with the walls. The Build has a
new field `frontispiece`. Every earlier file still compiles to exactly
the same blocks.

### Refinement after step 133: an arch ring, a lowered portcullis and doors

`step133b_arch_ring_and_doors.mason.yaml` is the step 133 house in Mason
lines, its passage `polished diorite arch ring, chiseled stone brick
keystones, deepslate brick springers, portcullis lowered, doors 3 in`
(YAML `arch ring:`, `keystones:`, `springers:`, `portcullis: lowered`,
`doors: 3 in`): jambs of polished diorite a column out each side from
the passage's second row, a head over it with a chiseled keystone in its
middle and a tip over that, deepslate brick springers in its top
corners and iron bar teeth between them, the portcullis lowered a block
in, every row, and a row of oak doors 3 in, as the castle kit's
`parts.arch` and the ward keep's gate.

The parsed model: `Frontispiece`'s `ring`, `keystones`, `springers`,
`portcullis` (`'raised'` or `'lowered'`) and `doors_in`. Reading and
building as step 133's. The Build is as step 133 left it. Every earlier
file still compiles to exactly the same blocks.

### Greymantle 85: the keep's gatehouse, sayable, not yet written

Steps 133 and 133b say the **ward keep**'s gatehouse: `frontispiece: 12
wide, 14 tall, flush, deepslate brick band, parapet, crenellated,
polished diorite coping, towers 3 wide by 20 tall, polished diorite
tower band, slits 3 tall in the towers at rows 6 and 12, passage 4 wide
by 5 tall, polished diorite arch ring, chiseled stone brick keystones,
deepslate brick springers, portcullis lowered, doors 3 in` in place of
its door line builds `gatehouse()` cell for cell but the middle merlons
(`tests/test_mason_frontispiece.py`).

| Shared with the Python (from the walking level up) | Now | With the frontispiece |
|---|---|---|
| ward keep | 15132 of 16580 cells (0.91), 9527 the same block | 15368 of 16547 (0.93), 9722 the same |

Not yet in `keep.mason.yaml`: the frontispiece's passage is the way in, so the
file has no front door, and the keep's render script, `keep_mason.py`,
labels the front door and stops without one. The torches beside the
arch and the paving under the passage (below the walking level) are not
sayable. No other file's blocks changed.

### Step 134: slits beside the windows

Let a wall have slits of their own beside its windows, each with its own
size, open (#275): `step134_slits_beside_the_windows.mason.yaml` is the
step 129 house made 21 x 21 with storeys 12 floor to floor, a pair of
glass windows 6 tall at 6 and 13 along every wall, and open slits a block
wide and 3 tall either side of each pair at rows 3 and 15, cut through
the walls 3 thick, as the greymantle ward keep's base tier has its arrow
slits:

```yaml
windows:
  front: [6, 13]
  back: [6, 13]
  each side: [6, 13]
  wide: 2
  tall: 6
  up: 2
  arched: yes
  slits:
    all round: [4, 9, 11, 16]
    rows: [3, 15]
    tall: 3
    open: yes
```

It reads as the line `windows: front at 6 and 13, back at 6 and 13, each
side at 6 and 13, 2 wide, 6 tall, 2 up, arched, open slits 3 tall all
round at 4, 9, 11 and 16 at rows 3 and 15`.

| Wording | Kept? | Why |
|---|---|---|
| `open slits 3 tall in the front at 4, 8, 15 and 19 at rows 6, 12 and 18` | yes | Step 123b's `slits in the towers at rows ...` and the frontispiece's `slits 3 tall in the towers`, with the wall and its blocks as a placed window's (`front at 3 and 8 at rows 1 and 9`). |
| `open` in front | yes | As `open` in place of the windows' block; left out, the slits take the windows' block. |
| `on each side`, `all round`, `in each wall` | yes | `each side` as the windows'; `all round` reads as a keep's slits do. |
| YAML `slits:` with `front:`, `rows:`, `tall:`, `open:` under it | yes | The slits are a thing of their own with four parts: one key, its parts under it, where `slits: yes` with `towers:` stays as it was. |
| `windows: {..., slits: {front: [4, 8], ...}}` on one line | no | A `{ }` in a `{ }` is still refused (yaml_subset.py); on its own lines it reads as plainly. |
| `slit windows: ...` or `slits:` as a word | no | One place for windows (step 13's choice), as step 123b's. |

| Choice | Why |
|---|---|
| a block wide, cut into the face as a window is | Walls more than 1 thick and recessed panels carry the opening through, as they do a window's; an open slit is an empty hole through the wall, as the Python keep's. |
| as tall as the line says, else as the windows of the storey they are in | Their own size is the point; a slit with none says is the windows' size, as the towers' slits. |
| rows from the walking level, on whatever storey's wall is there | As step 123's windows at rows; a slit across a floor is a mistake, the message names the storey's rows. |
| a slit into a window is a mistake, not a window moved | Mason places what the line says. A wall's spread windows may land on a slit: the message says to place that wall's windows clear of it (`front at 6 and 17`). |
| shut inside a thick wall is a mistake | The ladder up stands against the inside of the back wall: an open slit there would end in a block. |
| not in a tower | The towers' slits are step 123b's, the windows' block and size; `open slits ... in the towers` says so. |
| each wall's slits said once | Another wall's may have another size: `open slits 3 tall in the front at 4 at rows 6, slits 2 tall on each side at 5 at rows 2`. |

The parsed model: a new `Slits` (`wall`, `at`, `rows`, `tall`, `open`,
`cells`, each slit's lowest block when built) and `Windows.wall_slits`
([Slits]). Reading: in `read_windows` (`_wall_slits`, before `_placed`);
`all round` is kept out of the round-arch check; the YAML mapping in
yaml_form.py `_slit_map`. Building: windows.py `slits_in`, after the
windows. The step renders label the front's slits. The arch view, the
front wall on its own, now keeps the recessed panels' face too, so on a
house with panels it shows the windows and door it labels, not the empty
recess; no blocks change. The Build is
unchanged. Every earlier file still compiles to exactly the same blocks.

### Step 137: a roof's pitch

Replaced the roof's two marks for how fast it climbs, `steep` (step 27)
and `low pitched` (Greymantle 97), with one setting, `pitch`, and three
named values: `step137_roof_pitch.mason.yaml` is three of the step 136
cottage's houses side by side under the same spruce gable, its ridge
front to back, at each pitch:

```yaml
    roof: {style: gable, block: spruce, ridge: front to back, pitch: low}      # ridge y 6
    roof: {style: gable, block: spruce, ridge: front to back, pitch: normal}   # ridge y 8
    roof: {style: gable, block: spruce, ridge: front to back, pitch: steep}    # ridge y 13
```

On a Mason line: `roof: gable, spruce, pitch steep`.

| Word | Added | Why |
|---|---|---|
| `pitch low`, `pitch normal`, `pitch steep` | yes | One setting with three values reads as one fact about the roof, where two marks could disagree (`steep` and `low pitched` together was an error of its own). It reads the same in both forms: `pitch steep` on a line, `pitch: steep` in YAML, as `ridge front to back` is `ridge: front to back`. |
| `pitch 1/2`, `pitch 1`, `pitch 2` | yes, as other names | The rise, blocks up for each block in, is how a builder counts a slope in blocks. |
| degrees (`pitch 45`) | no, an error saying to write low, normal or steep | 22.5, 45 and 67.5 degrees are what the three look like, but a roof in blocks climbs in whole steps; a number of degrees between them would have nothing to build. |
| `steep pitch`, `low pitch` | yes | The pitch's name first is how one says it aloud. |
| `steep`, `not steep`, `low pitched` (and `steeply pitched`, `low-pitched`, `half pitch`, `half pitched`; YAML `steep: yes`, `low pitched: yes`) | removed | An old file, live-editor save or share link stops with the new spelling: "'steep' is now 'pitch steep', like 'roof: gable, oak, pitch steep'", "'steep: no' is now 'pitch: normal'". Every file in the repository was rewritten. |

| Choice | Why |
|---|---|
| normal is the default | It is every roof that said neither word: all stairs, a block up for each. |
| the rise is a gable's or hip's; a shed climbs half as fast at each pitch | Its blocks are unchanged: a shed was one up for every two back, and steep one for one. |
| a theme's roof line may carry a pitch (`roof: deepslate tiles, pitch steep`), the house's own `pitch` over it | As a theme's steep was; `pitch normal` in the house is the old `not steep`. A theme's `pitch low` leaves a shed normal, as a theme's steep left a spire. |
| a patio's lean-to: `pitch low` the default, `pitch normal` for all stairs, no `pitch steep` | By the rise, the patio's old default (a block up for every two, stairs and slabs) is low and its old `steep` (a block for every one, all stairs) is normal; calling that steep would make the same word mean two rises. A steeper lean-to would climb into the windows over it. |
| a tower's hip: steep under a steep roof, else normal | As before: a low-pitched house's tower roof was never low. |

The parsed model: `Roof.steep` and `Roof.low` are one `Roof.pitch`
('low', 'normal' or 'steep'; None until the theme gives it) and
`Patio.steep` is `Patio.pitch` ('low' or 'normal'). Reading: roof.py
`read_pitch` (the roof, the theme and the patio use it), `PITCHES` and
`OLD_PITCH`; the YAML key `pitch` in yaml_parts.py, the old keys' message
in yaml_form.py `_gone`. The theme keeps its pitch under `pitch`
(theme.py `PITCH`), given in compiler.py `given_by_theme`. Every file in
the repository compiles to exactly the same blocks as before (369
building files compared block for block). Log entries before this step
quote the old words as they were then.

### Greymantle 86: the keep's base slits, sayable, not yet written

Step 134 says the **ward keep**'s base tier slits (keep_concept.py's
`SLIT_COLS` 4, 8, 15 and 19 on each face, `SLIT_YS` 6, 12 and 18,
`SLIT_H` 3, open through `WALL_T`). Its windows line as `windows: 2 per
wall, front at 6 and 17, 2 wide, 8 tall, arched, glass panes, open slits
3 tall all round at 4, 8, 15 and 19 at rows 6, 12 and 18` opens every
Python slit cell but the front's outer row at 8 and 15, which the
Python's gatehouse covers (`tests/test_mason_wall_slits.py`). The front's
pairs are placed at 6 and 17, as the other faces' spread pairs are: spread,
the front's second pair is at 18 and 19 on the base tier, where a slit is.

| Shared with the Python (from the walking level up) | Now | With the slits |
|---|---|---|
| ward keep | 15132 of 16580 cells (0.91), 9527 the same block | 15085 of 16355 (0.92), 9392 the same |

The same block falls: the front's pairs placed at 6 and 17 move on every
storey, where the Python's shafts have theirs at blocks of their own
(`WIN_COLS`), and the base tier keeps Mason's windows, which the Python's
has none of. Not yet in `keep.mason.yaml`. No other file's blocks changed.

### Greymantle 87: a YAML twin for every module

No new word: every greymantle module's `.mason` file now has a
`.mason.yaml` twin beside it, written by `python -m blockrender.mason
to-yaml` (31 in all; the tall tower house's, the small bank's, the watch
tower's and the cottage's written again, in to-yaml's own form, in place
of the hand-tidied ones of Greymantle 76). `to-yaml` now keeps every
note: a line's note after its key, lined up, or over it when long; the
path's notes on lines of their own stay at its end. A plain `box:` and
`at:` are written as their mappings. A folder build still builds each
`.mason` and leaves its twin out, so no picture is new.

`tests/test_mason_yaml.py` (`EveryTwin`) builds every `.mason` file that
has a twin and its twin, block for block, and holds each twin `to-yaml`
wrote to exactly what `to-yaml` writes now; `to-yaml --check` says the
same from the command line. Change a `.mason` file, then write its twin
again: `python -m blockrender.mason to-yaml x.mason -o x.mason.yaml`.

| Choice | Why |
|---|---|
| The `.mason` file is the source, its twin written from it | One file to change; the twin can't drift (the test, `--check`). |
| Long values kept on one line | The YAML reader takes no value over several lines, and a word that takes one value takes no list; the keep's frontispiece, windows and roof and the path's route stay long lines. |
| `box:` and `at:` as mappings, nothing else | Theirs read back without guessing; a door, windows or roof line has parts whose order and wording the mapping would change. |

No file's blocks changed.

### Greymantle 88: the wayside chapel, written only in YAML

A new module, not a twin: `scenes/greymantle/chapel/chapel.mason.yaml`,
written from scratch in the structured YAML form, with no `.mason` file
and no Python (its `.mason` was written from it later by `to-mason`,
Greymantle 89). A nave 8 x 11 on a cobblestone plinth under a steep
deepslate gable running front to back, a chancel (`wing: {wall: back,
wide: 4, deep: 3}`) making the plan a T, a bell tower 5 wide and 16 rows
beside the front right corner (`outside`) with a spire and a light in
each outer face at row 11 (`windows: {towers: [11]}`), arched windows 3
tall and 2 wide placed at blocks 2 and 7 of each side, an arched double
door under a porch 4 wide, polished andesite corners, diorite trim, and a
walled garden on a plot 1 x 2 chunks with a fountain, an oak, a birch and
lantern posts by the path. One command builds its four pictures, viewer
and schematics in about 1.5 s on 4 cores; its sidecar holds only its title,
its `style.toml` entry lists them.

Writing it from scratch showed these rough edges; the cheap ones are fixed:

| Rough edge | Now |
|---|---|
| A place is `wall:` on a door but `where:` on a tower; `door: {side: front}` suggested `wide` | guessed keys read as the key meant (`ALIASES`, above), in the check too |
| `width:`, `depth:`, `height:` | read as `wide:`, `deep:`, `tall:` |
| `trim: {block: ...}` refused | trim takes a block mapping |
| The keys of a word's mapping only in `yaml_parts.py` | `python -m blockrender.mason keys [word ...]` |
| `the lantern posts run into what stands at x = 12, z = 6` | names it: `oak leaves` |
| `to-yaml --check chapel.mason.yaml` crashed on a YAML file with no `.mason` | left out: a YAML-only file is its own source |
| No way back from YAML to lines | `to-mason` |

Left as they are, for a later step: a whole-build mistake (`buttresses
stand along a square box's walls so far: leave out the wing`) gives the
file and line but not the column, building or key the check's mistakes
give; a window spread or placed where another part stands (`back: 1` on a
wall the chancel covers) is left out with no word, so a file can ask for
a window that never appears; the iso view looks from the side with a
wing, a side door or another building and a tower outside doesn't count,
and no sidecar key turns it (the chapel stands its tower at the front
right so the front-left view shows the nave's windows); placed window
blocks (`each side: [2, 7]`) don't reach a tower's walls, which take a
number or `towers: [rows]`; the rear picture of a small site is under
1600 px wide.

### Greymantle 89: a new building written YAML first, the bakery

A second module with no Python form before it, written in YAML alone
and built with the one command, made alongside the chapel: the bakery
(`scenes/greymantle/bakery/bakery.mason.yaml`; "Toward greymantle: the
bakery", above). What it took, each gap closed in the tooling, not in a
script:

| Gap | Closed by |
|---|---|
| No way from YAML to Mason lines: `to-yaml` only went the other way, so a YAML-first file had no `.mason` twin | `to-mason` (`blockrender/mason/to_mason.py`) writes it, notes and all, with `-o` and `--check`; the tests hold the twin to it and read every `.mason.yaml` in the repo back as its lines, the same facts. The chapel's work wrote a `to-mason` of its own at the same time; the two are one now, this one, with the chapel's dropping of a note that only starts another and each list item's own note folded in, and the chapel given its `.mason` twin too |
| A folder build built the `.mason` and left the YAML out, the source | a `.mason` that `to-mason` wrote is the twin: the folder builds the YAML (`load.sources`) |
| `corners: {quoins: yes}` refused: the quoins part took only `quoins 3 high` | `quoins: yes` is `quoins` (courses of 2) |
| The stores' goods took one text, `goods: barrels and hay`, not a list as a path's legs and a spire's top do | `goods: [barrels, hay]` is `barrels and hay` (a slot of things in turn, `{each}`); the text still reads, and `to-yaml` keeps writing it |
| No view from behind for a chimney at the back of a second building (only the house's counted), so the bakehouse's stack and hearth were in no picture | `wants_rear` counts every building's chimney at the back; no other module's views change |

Nothing else needed: no `.mason.toml` (the style's `mason.toml` names
the outputs, and there is no Python building to compare with), no
Python. The labels are clean: no leader crosses another (`label-report`:
iso 23 labels, rear 7, front 22, section 8, no crossings). No other
file's blocks changed.

### Greymantle 90: the friction found writing YAML from scratch

No new word. Writing the chapel and the bakery from scratch left four
rough edges; each is fixed, with a test (`tests/test_mason_friction.py`):

| Rough edge | Now |
|---|---|
| A small site's rear picture about 1556 px wide, under the 1600 px rule: the scale was chosen for two label columns, then the labels moved to one | the renderer draws the build bigger until the picture is at least 0.9 of its long side (`render.MIN_FILL`, with an automatic scale only); the chapel's rear is 1618 px wide, step 49's and step 73b's grow the same way |
| A window the file asks for left out with no word (the chapel's right window at 2, behind its tower) | a window placed at a block that would open onto a tower, the stairs, a wing's roof or a chimney is a mistake naming it and the part; a wall's spread windows that go in on no storey are a warning (`Build.warnings`, printed by `build`); steps 112 and 126 warn, as their front windows never appeared. The chapel now asks for `left: [2, 7], right: [7]`, the windows it always had |
| A whole-build mistake from the compiler with the file and line only | it names the building and the key, as the check's do: `in the shed, 'walls:': ...` |
| The chapel's section showing a strip of its tower's spire eaves floating over the cut (the tower stands wholly in front of it) | a section leaves out the eaves of a tower that stands wholly in front of the cut (`pictures.cut_strays`) |

The chapel's blocks are the same; no other file's blocks changed.

### Greymantle 91: rooms in YAML, the bakery furnished

Two new words, so a building's rooms can be written in the file and not
in Python: `furniture:` (said once for each thing, a list in YAML) and
`sign:`. Things are placed in the room's own coordinates, as ROOMS.md
and INTERIORS.md place a fit-out (`2 from left`, `1 from front` from the
inside faces of the walls, `upstairs`, `floor +1`), and are an oven, a
counter, a bed, a lantern or any block by name, in a row or a stack,
facing a way, lit, topped with a display. A sign is a hanging sign under a
fence bracket or a wall banner, on a wall's face, counted from its
corner. Both have YAML mappings (`python -m blockrender.mason keys
furniture`), go through `to-yaml` and `to-mason` unchanged, and stop with
a message naming the building and key for a thing outside its room, in
another, on the ladder's way up, just inside a door, too tall or with
nothing to hang from; `furnishings:` is guessed as `furniture:`, and a
misspelt thing or banner colour gets a "did you mean".

A furnished building gets its room pictures in the standard set: each
building's ground storey cut out on its own, front and left walls and
ceiling cut away (`_rooms`, `_rooms_<building>`), each storey above with
furniture cut out on its own (`_rooms_upstairs`), and a plan cut at floor
+2 (`_rooms_plan`); signs are labelled in the iso and front views. No
other file has furniture or signs, so no other file's views or blocks
changed (`tests/test_mason_furniture.py`).

The bakery (`scenes/greymantle/bakery/bakery.mason.yaml`) is furnished
with them: the brick oven at the bakehouse chimney's foot (its chimney
lost the hearth in the wall, the oven's fire now in its mouth), the shop
counter and window, the baker's loft, lanterns, the hanging sign and the
banner; `bakery.mason` (its line-form twin then) is rewritten from it by `to-mason`.

### Greymantle 92: switch-over batch 1, the watch tower, the apiary and the timber bridge

The first three greymantle modules switched to Mason: the watch tower,
the apiary and the timber covered bridge are now written only in their
`.mason.yaml` files (each with its `.mason` twin built by `to-mason`),
and their Python scripts are gone (`watch_tower.py`,
`watch_tower_export.py`, `apiary.py`, `apiary_export.py`,
`test_apiary.py`, `timber_bridge.py`, `bridge_kit.py`). Each module's
`style.toml` entry builds its Mason files and publishes every picture
and download the Python did, under the same names; the separate
`*-mason` render groups are gone. See [Toward greymantle: the watch
tower](#toward-greymantle-the-watch-tower) and [the
apiary](#toward-greymantle-the-apiary).

The timber bridge is three files in `bridges/timber/`: the long span on
two piers (`timber_bridge.mason.yaml`), the short span on its ends alone
(`timber_bridge_short.mason.yaml`, `piers: 0`) and the short span over a
dry gully (`timber_bridge_short_land.mason.yaml`, `ground: ..., dry`).
The long span's `_compare.png` puts the short span beside it (a Mason
compare). Not yet in Mason: the posts dropping through the deck's edge
row to the sills and the portal gables' plank infill.

New words and phrases, each generic (see [Words](#words)):

| Added | Why |
|---|---|
| `things:` the yard's furniture, by the site's edges; `well` | The watch tower's well, trough and woodpile, the apiary's hives on campfires, its lanterns, tall flowers and the lean-to's fittings stand in the yard, not a room. |
| `N times, N apart`, `going back`, `lying ...`, `on <block>`, tall plants' halves, a lantern hanging past a stack | A row of hives or lanterns is one line; logs and a bell lie a way. |
| `flowers:` beds | The apiary's beds: the kinds in turn, on the free grass. |
| `ladder: back right, to the roof` | The watch tower's ladder climbs the back right corner onto the deck. |
| bands `at the top of every floor between storeys`; quoins `every other 2 rows, from the foot` | The watch tower's deepslate bands and diorite quoins, cell for cell. |
| door `jambs`, `head`, `torches either side` | The guard room's door. |
| yard `gate posts`, `gate lintel`, `gate lanterns`, `corner pinnacles` | The watch tower's gate and corners. |
| roof `low pinnacles`, `a brazier at ...`, `ridge beam of ...`; a hip roof's finial on a full block | The lookout's parapet, its signal brazier and finial; the bridge's ridge. |
| piers `wider`, `cutwaters`, `caps`, `set into the bed`; `piers: 0`; `ends:`; `stringers:` | The timber bridge's piers, abutments, sills and stringer. |
| river `dry` | The short span over land. |
| walls `braced with ...`, `tie beams` | The covered bridge's truss. |
| sidecar `files`, `cuts`, `front_scale`, `placement.note`, compare `mason` and `mine` | A module keeps its pictures' names and views; the 3D note keeps its words. |
| `plans` (`plan_ground`, `plan_storeyN`, `plan_roof`, `plan_cellar`) and `cutaway` views | Per-storey plans and a cutaway for any module; later batches use them too. |

`tests/test_mason_switch_words.py` covers each; the three module tests
check the builds' sizes and parts. Blocks that changed in other files:
none.

### Greymantle 93: captions, not quoted lines

The pictures' labels read as captions: one short caption a part, never a
line split over two boxes, no coordinates (see [Seeing a
file](#seeing-a-file)). Any line may give its own with `label "..."` (a
`label:` key in the YAML form), which `to-yaml` and `to-mason` carry
across; else `blockrender/mason/captions.py` makes one from the line.
Labels whose points coincide merge, a crowd of points keeps three, and
every view keeps at most 20 labels, the watch tower included. The watch
tower, the apiary and the timber bridge name their main parts with
`label`; the apiary's sidecar labels its hives and flower beds.
`tests/test_mason_captions.py` covers the captions and the `label`
phrase.

### Greymantle 94: rooms, storey pictures, variants and stamping

Tooling for moving every module to Mason; no building is switched yet:

| Added | Why |
|---|---|
| `partition:` inner walls with a doorway or a door, on any storey | Rooms inside one building: a taproom and a back room, a barracks' rooms. |
| `cellar: ..., stairs down` | A flight down to the cellar in place of the ladder, as several modules' cellars have (#216). |
| `cutaway` for every building with a box; `cutaway_ground`, `cutaway_storeyN`, `cutaway_cellar` (`cutaways`); `plan_<name>_storeyN`; partitions labelled and their doorways shown in the plans | Per-storey pictures of any module, kept under their old names with `files`. |
| `.variant.toml` (`of`, `swap`) | A material variant built from its module's one file; a shape variant is a file of its own. |
| `blockrender/mason/stamp.py`; the ward key `"mason"` | A city's wards can place Mason buildings on their plots. |

`scenes/examples/mason/step135_rooms_and_cellar_stairs.mason.yaml`,
`step136_cottage.mason.yaml` with its two variants, and
`scenes/examples/mason_stamp_plots.py` show each;
`tests/test_mason_batch2.py` and `scenes/greymantle/test_ward_mason.py`
cover them. Blocks that changed in other files: none.

### Greymantle 95: switch-over batch 3, the cottage, the kitchen house, the food farm and the stable

| Added | Why |
|---|---|
| `blocks:` lines, each a block or box at x y z from the house's corner, with its facing and properties | The odd block no word says (a smoker column, a vault's chests, a stall's gate), so a module's file holds all of it and no script is needed beside it. |
| `roof: ..., gable walls up` | The end walls carried up to the slope with no verge and no steps, as the kitchen house's gables. |
| A stamp keeps ground over a cellar and ground a `blocks:` line sets; its dig keeps the cells `keep` leaves; the ward key `"trim": false` | The farmhouse cottage's vault stays roofed in the ward and the food farm's fence stays on its edge. |
| `Stamp.point(x, y, z)`; a ward's Mason info has `point` | A scene labels a stamped building by the file's own coordinates, however it is turned (Järngård's front row labels the stable's stalls and trough). |
| sidecar `top_scale`; a cut's `scale` | A long site's plan and close views read large (the food farm). |
| a `.obj` export lists its `.mtl` | An unchanged build counts both as current, so the render tool's check passes. |

Switched modules keep only their YAML file. `tests/test_mason_blocks.py`
covers the new words. Blocks that changed in other files: none.

### Greymantle 96: the batch 3 buildings described by words

The cottage, the kitchen house, the food farm and the stable say their
fittings in words; each file keeps a few `blocks:` lines, every one a
one-off with a comment.

| Added | Why |
|---|---|
| `vault:`, `chest walls:`, `chest spine:`, `vault stair:`, `sorting:`, `vault lanterns:` | The cottage's storage vault (see [How a storage vault is built](#how-a-storage-vault-is-built)). |
| `garden:` | The kitchen house's hurdled vegetable rows. |
| `stalls:` | The stable's stalls along its open front. |
| plots: a `+` mix, `path`, `cocoa`, `water both sides of the cane` | The food farm's beds. |
| furniture `fed smoker`, `hay rack`, `in the loft`; partition `in the loft`, `0 to 3 from front` | The kitchen house's smoker and loft, the stable's rack and tack room. |
| windows `shutters:`, `sills:`; dormers `standing out`; chimney `campfire on top`; roof `full ridge`; floor `inside the walls`; `ladder: front left` | The houses' fronts and roofs. |
| yard lane `along the front and left`, `worn with ...` | The food farm's lane and the stable's worn yard. |
| stairs `over the door` | The cottage's stairs over its back door. |

`tests/test_mason_words_batch3.py` covers each. Blocks that changed in
other files: none.

### Greymantle 97: switch-over batch 4, the tavern, the butcher and the apothecary

The tavern, the butcher and the apothecary are each one YAML file and its
sidecar, their rooms and fronts said in words (see [How shops, taverns and
kilns are said](#how-shops-taverns-and-kilns-are-said)); the tavern needs
no `blocks:` line, the butcher one, the apothecary five.

| Added | Why |
|---|---|
| cellar `climbing to the left`, `along the left wall`, `railed with`, `closed with`, its floor, courses and beams; stairs `climbing to the left`, `over the stairs down` | The tavern's scissor stair and the butcher's cold store stair. |
| partition doors at several places, `posts at its ends`; floor `ceiling at the plate` | The tavern's guest rooms off one corridor. |
| furniture `table, benches`, `barrel rack`, `in the cellar`, `hanging on a chain`, `over blue ice`, `in the floor`, `holding ...`, `ends in the walls` | The taproom, the cellar racks, the meat on chains and the cold store, the sunk fire, the item frames, the curing racks and herb beams. |
| windows `0 up upstairs`, `lintel of ... across the front`, `pentice of ... on ... brackets`; trim `round the windows`; door `left 1 back`, `left open`, log head | The butcher's open shop front and the apothecary's door hood and window surrounds. |
| walls `mixed with ...`; floor `slatted`, `... under the walls`, `ceiling over the walls` | The rubble walls, the kiln's drying floor and the footings. |
| roof `gable posts`, `gable windows`, `low pitched`, `... cowl with a vane`; jetty `on ... corbels` | The tavern's gables and jetty, the apothecary's low hip and the kiln's cowl. |
| chimney `hearth of`, `mantel` (`hood`), `foot`, `campfire between the slabs`, `3 deep above the roof`, `band at the top`, `fire on hay` | The tavern's hearth and cap, the smokehouse's deep stack. |
| sign `2 out`; a hanging sign under a pentice | The tavern's and the butcher's signs. |
| yard `walled ... along the back and sides, from N from front`, `gate ... at the back` | The butcher's and the apothecary's back yards. |

`tests/test_mason_words_batch4.py` covers each. Blocks that changed in
other files: none.

### Greymantle 98: the batch 4 buildings block for block

The tavern, the butcher and the apothecary have every part of their
designs said: the stairs at their own rows, the rubble block for block,
the kiln's curved stair, arch, grate, herbs and cone; their 3D files hold
the building, its yard and the lane (1,358, 972 and 814 blocks). The
apothecary has six `blocks:` lines.

| Added | Why |
|---|---|
| cellar `first step under the floor`; stairs `top step in the floor`, `on stringers of ...` | The tavern's and the butcher's flights at their own rows, on stringers. |
| stairs `curved`, `with ... under it, 2 high`, `railed with ...` | The apothecary's curved kiln stair, the barrels under it and its railing. |
| walls `pattern N`, `band over the corners`, `the shared wall its own`; corners `none at the back right`, quoins above the foot; no mix in the foot | The rubble walls block for block, the smokehouse's crown and the kiln's wall where it meets the range. |
| roof `valley closed`; a spire under a cowl as a shell | The smokehouse's valley and the oast's cone. |
| chimney: the stack over the roof, the breast over the mantel | The smokehouse's stack. |
| door heads for one place, `stairs beside the head` | The apothecary's door arch and back door head. |
| furniture `upside down`, `on ...` under a thing in the floor, `in the ground` in the yard | The cleric's arch, the corbels, the fire pit's base, the paths and the trough's base. |
| garden `in a checkerboard`, `on grass block` | The mushrooms and the berries. |
| sidecar `iso`, `[placement] earth = false` | The apothecary's iso from the front right; 3D files without the ground under the plot. |
| a window may stand beside a straight flight's stair in its sill row | The tavern's back window. |
| a label on a thing said twice with a gap points at one of them | The section's labels. |

`tests/test_mason_words_batch4.py` covers each. Blocks that changed in
other files: none.

### Greymantle 99: the batch 3 buildings block for block

The cottage (both finishes), the kitchen house, the food farm and the
stable have every part of their designs said: the cottage's side window
pairs and knee-wall windows, its porch, flowers, vault frames and
drop-off corner; the kitchen house's hurdle and loft ladder; the food
farm's lane, paths and fence corners; the stable's boarded loft front,
corner lantern, worn patches and lane. Their 3D files hold the building
and its yard (2,221 blocks each finish, 786, 1,142 and 871).

| Added | Why |
|---|---|
| `ladder: on the side wall` | The kitchen house's loft ladder on its left wall. |
| chimney `down through the foot` | The kitchen house's breast of stone bricks down to the ground. |
| garden: a hurdle side's end corner only where another side meets it | The kitchen garden's open back corners. |
| a slab counter's top half | The kitchen house's and the cottage's counters. |
| yard `2 clear at the right and back`; no wear behind a building | The food farm's and the stable's strips kept clear, the ground behind the range. |
| lantern posts `1 high` | The stable's lantern on its fence's corner post. |
| walls `boarded above with ...` | The stable's loft front over its open stalls. |
| windows `2 wide on each side` | The cottage's side pairs. |
| chest walls `strip frames holding ...` | The cottage vault's back strip. |
| sidecar `[placement] ground = false`, `box`, `cut` | 3D files of the building and its yard, not the plot's lawn or a neighbour's strip. |
| variant `[[within]]` | The white pale oak cottage's spruce vault ceiling and its pale oak counter and stools. |

`tests/test_mason_words_fittings.py` covers each. Blocks that changed in
other files: none.

### Greymantle 100: switch-over batch 5, the armory and the banks

The armory and smithy (with its textured variant), the small bank and the
large bank are each one Mason YAML file, built block for block as the
modules were designed: every block a download has, of the same kind, and as
many. The words they took:

- `plinth:` and `buttresses:`: a stepped skirt along named walls, and
  buttresses at named places, from the ground and with a foot of their own.
- `eaves on stone brick corbels`; a chimney inside `from the eaves`,
  `hollow`, the forge hood under it.
- A door's `threshold` and `torches beside it`; a lintel `over the door
  head`; trim `sills only` and `at the back and sides`.
- Quoins `over the bands` and `none on the set-back tiers`; the `band below
  the set-backs`; floor `lines of polished diorite every 4`.
- Solid towers `band at the top`, `banded through`, `floors into the inside
  corner`, `rooms on storeys 2 and 3` and a `stair tower`; `switching back`
  stairs `from storey 3`, each flight its storey's own rise.
- A partition's `vault door`, `2 thick` with a recess, `floored beyond`; a
  patch of furniture `3 long, 2 deep`, and furniture in a tower's room;
  frames `holding lapis then food then paper`, each its own thing in turn.
- A patio's `columns 1 in from the ends`, `steps all along the front` and
  `lanterns at the ends`; windows `behind the stairs too`; a podium `set into
  the ground`.
- A variant's `[house]` table changes the house's lines (the textured
  armory's roof, plinth and buttresses).
- The armory's `_with_curtain` files come from the ward: `ward_scene.py`
  stamps the YAML on its plot beside the curtain and exports it with the
  curtain and towers alongside.

| Wording | Kept? | Why |
|---|---|---|
| `plinth: cobblestone, at the back and sides` | yes | A skirt along some walls is not a podium under the box (`raised:`): the textured armory's plinth runs along three walls and steps up to them. |
| `rooms on storeys 2 and 3` on a solid tower | yes | The large bank's towers are solid masonry with stores in them; a room said on the tower line keeps the tower one part. |
| `in the front right tower` on a furniture line | yes | Counted from the inside of the tower's walls, as a room's furniture is from the room's. |
| `floored beyond with polished deepslate` | yes | The vault's floor is the vault's: said on its wall, it follows the wall and the tower rooms behind it. |

### Greymantle 101: switch-over batch 6, the barracks

The barracks is one Mason YAML file, built block for block as the module
was designed: every block a download has, of the same kind, and as many.
The words it took:

- `tiers:` for a set-back storey's own walls: a block, a foot, `2 thick`,
  `iron block bands at rows 1 and 4`, `corners up to the merlons` and a
  `lid over the walls`.
- Floors `smooth stone on the terraces`; a crenellated parapet's `merlons
  on the even squares`.
- Slits said at more than one row on a wall; trim `lintels only`, the slits
  trimmed as windows.
- A door's `polished diorite portal 5 high`; a plinth's `stone brick steps`.
- `hearth:` in an inside wall, with its hood, flue and cap.
- `flight:` in legs that turn, `upstairs`, `off to the back`, `solid under`
  and `railed with` a wall block.
- `ladder: outside` up the top tier to the roof deck.
- Furniture `on the terrace over storey 1` and `on the roof deck`, `dark oak
  benches`, barrels `facing up`, banners on a wall, frames holding things in
  turn along a row said many times; signs `on storey 3`.

| Wording | Kept? | Why |
|---|---|---|
| `tiers:` its own key | yes | A storey's walls that differ from the rest are said once for that storey; the `walls:` line stays the building's. |
| `hearth:` apart from `chimney:` | yes | The barracks' hearth is in an inside wall of a set-back building, its flue in the tier above: a chimney stands outside. |
| `flight:` legs as directions | yes | A person tells a stair by where it goes: 8 to the right, then 5 to the front. |

### Greymantle 102: switch-over batch 7, the curtain wall and the gatehouse

Ward 1's ring is two Mason YAML files, `curtain.mason.yaml` (the wall with
its four corner towers and three seam towers) and `gatehouse.mason.yaml`,
and ward 1 builds them where the castlekit forms stood: every block the
same, every piece keeping its own. The gatehouse's plain-arch form is
`gatehouse_plain_arch.mason.yaml`. The words it took:

- `field face:` for a wall's outer face: its foundation, plinth, band over
  the foot, buttresses under the lantern posts with their quoins and joins,
  and a slit in every bay with its head.
- `gap:` for the gatehouse's place in the front wall.
- A walk `in 2 tiers` of corbels, a `rail on the parapet`, posts of their
  own block, `starting` on the world's grid.
- A tower `railed on` corbels, with its skirt, band, slits and sills,
  floors, ladder, door, lintel, framed walk doors, banner and capped
  lanterns.
- The `gatehouse:` kind: a body with twin towers, its railed top, tower
  slits, walk doors, windows and banners.
- A passage framed by voussoirs, keystones, springers and teeth, with
  torches either side.

| Wording | Kept? | Why |
|---|---|---|
| `field face:` its own key | yes | The face a wall shows the field is said once, apart from the walk on top. |
| `gatehouse:` a kind of its own | yes | Its towers stand out of the front and flush at the sides, and the walk comes in through its side walls: a box's towers don't. |
| posts counted from a place on the run | yes | The posts line up with the world's grid, not the wall's ends; a person names where the first one stands. |


### Greymantle 103: switch-over batch 8, the windmill and the Nether portal hall

The windmill and the Nether portal hall are Mason YAML files,
`windmill/windmill.mason.yaml` and `nether-portal/nether_portal.mason.yaml`,
every block the module's own, every picture under its name. The words
they took:

- The `windmill:` kind: an octagonal base under a sloped skirt, a tower
  stepping in on a course to its band and curb, its floors, windows, doors
  and the cap; its `sails:` and `machinery:` lines; furniture in each
  floor's ring.
- The `portal hall:` kind: a stone hall with quoins, bands, a gabled door
  hood and tie beams; its `portal bay:` (a taller cross gable, the arch
  into it, lancets, roses, stepped buttresses), `portal:` (a Nether portal
  on a dais under a pointed arch), `storage vault:` (a vault under the
  whole site with its stair), `apron:` and `display:` lines; furniture in
  the hall or `in the cellar`.
- A sidecar's `[placement] folder` for the 3D files.

| Wording | Kept? | Why |
|---|---|---|
| `windmill:` a kind of its own | yes | Everything stands round the mill's axis, on octagons, not in a box's walls. |
| `portal hall:` a kind of its own | yes | Its bay, portal and vault are placed from the hall and from each other, not from a box. |
| `storage vault:`, not `cellar:` or `vault:` | yes | `cellar:` digs under a box and `vault:` is the storage vault of chest walls; this one is the site's cellar with a stair up into the hall. |

### Greymantle 104: switch-over batch 9, the round lighthouse and the lava house

The round lighthouse and the lava house are Mason YAML files,
`lighthouse/lighthouse_round.mason.yaml` and
`lava_house/lava_house.mason.yaml`, every block the module's own, every
picture under its name. The words they took:

- The `headland:` site word: a rocky sea cliff under any building, its
  land along the back and a point standing out of it, the sea round it on
  gravel, the rock by a seeded hash fixed to the world, boulders and trees.
- The `lighthouse:` kind: a round tower on round plans by their rows, its
  base, skirt, shaft, lantern and cap, its newel stair, slits, bands and
  lamp; its `keeper's cottage:` line.
- The `lava house:` kind: a stone hall 2 storeys high on slabs 2 thick, its
  double door, windows of bars, stair along the back and hipped roof; its
  `lava strips:` (cauldrons under dripstone under lava, curbs, railed
  viewing holes), `smelting hall:`, `heat vent:` and `dripstone:` lines.
  Ward 1 stamps it on its plot (`"mason"` with `"turn"`).
- A sidecar cut's `away`: a box taken out of the view, for a cutaway.

| Wording | Kept? | Why |
|---|---|---|
| `headland:` a site word, not part of the lighthouse | yes | The cliff is ground, as `ground:` and `river:` are; any building can stand on it. |
| `seed 11 placed at -16 70 -21` | yes | The rock's hash is fixed to the world, so the same file gives the same blocks wherever its pictures are cut. |
| `lava house:` a kind of its own | yes | Its columns, holes, rails and stair are placed from the hall's corner and from each other, not from a box's walls. |
| `cauldrons half full` | yes | Which cauldrons hold lava is a spread by place, not a list. |

### Greymantle 105: switch-over batch 10, the ward keep and the enchanting tower

The ward keep, its 75-block variant and the enchanting tower are Mason
YAML files, `ward-keep/keep.mason.yaml`, `ward-keep/keep75.variant.toml`
and `enchanting-tower/enchant_tower.mason.yaml`, every block the module's
own, every picture under its name, the keep's and the tower's 3D files
under their names. The words they took:

- The `keep:` kind: a square keep tower in tiers set back, its storeys on
  slabs 2 thick, pilasters with quoins and recessed panels, string courses,
  crenellated walks with lantern pinnacles, arrow slits and Gothic windows;
  its `keep gate:` (a gatehouse with towers, arch, portcullis and doors)
  and `beacon spire:` (a belfry drum, a stepped pyramid, an iron top and
  beacons) lines.
- The `enchanting tower:` kind: an octagon of storeys on checkered floors,
  quoins on its vertices, purple glass between posts round the enchanting
  room, a corbel ring; its `bell spire:` (stages with chamfers, a bell
  chamber, lucarnes, a finial), `enchanting room:` (the table in its ring
  of bookshelves) and `winding stair:` (treads up each flat face, landings
  across each chamfer, rails) lines.
- A sidecar cut's `walls_away`: the named walls taken out of the view, for
  a cutaway down into the rooms.
- A sidecar's `[sheets.<name>]`: several views side by side in one picture,
  each under its caption.

| Wording | Kept? | Why |
|---|---|---|
| `keep:` a kind of its own | yes | Its tiers, walks, pilasters and windows are placed from the keep's corner and from each other, not from a box's walls. |
| `windows: [{at: [5, 13], tier: 2}, ...]` | yes | The Gothic windows' columns change from tier to tier. |
| `bell spire:`, not `spire:` | yes | `spire:` is part of a roof; this one holds a bell chamber and stands on the tower's deck. |
| `winding stair:` its own line | yes | It runs in the lane along an octagon's wall, not in a box's corner. |

### Greymantle 106: switch-over batch 11, the stonemason and the animal pens

The stonemason and the animal pens are Mason YAML files,
`stonemason/stonemason.mason.yaml` and `animal-pens/animal_pens.mason.yaml`,
every block the module's own, every picture under its name, their 3D
files under their names; ward 1 stamps both files on their plots. The
words they took:

- The `vault workshop:` kind: a one-storey stone workshop with quoins, a
  door in a diorite surround, panes under lintels and a steep gable on tie
  beams, over a vault a storey down; its `furnace bank:` (furnaces fed from
  barrels, their output handed to the vault), `golem vault:` (the ring,
  band and cornice, chest runs on a sunken strip, posts and steps, the
  spine, the vestibule stair and its iron door) and `copper chest:` (a
  copper chest, its golem, a hopper column and a deposit barrel, one line
  for each run) lines.
- The `animal pens:` kind: a yard of pens behind a gated fence, the entry
  lane's second gate, the keeper's spur and the border lanes; its
  `animal pen:` (a pen with its airlock, trough and lanterns, `shade` or
  `coop`, its animals spread over the free floor, one line for each pen)
  and `service spot:` lines.

| Wording | Kept? | Why |
|---|---|---|
| `vault workshop:` a kind of its own | yes | The workshop, its fit-out and the vault under the whole plot are placed from the plot's corner and from each other, not from a box's walls. |
| `copper chest:` said once for each run | yes | Each copper chest has its own place, facing and golem; one line each reads better than a list. |
| `animal pens:`, not `pen yard:` | yes | A word's first word names a second building (`pen yard:` read as the yard of a building named "pen"). |
| `animal pen:` said once for each pen | yes | The pens are written front to back, as they stand. |

### Greymantle 107: switch-over batch 12, the logging hut

The logging hut is a Mason YAML file,
`logging-hut/logging_hut.mason.yaml`, every block the module's own, its
thirteen pictures under their names, its 3D files under their names in
`out/logging_hut_3d/`; ward 2 stamps the same file on its centre plot.
The words it took:

- The `hut:` kind: a one-storey timber hut on a course of the theme's
  foot, a flush 45-degree gable on tie beams with lanterns under them,
  the front door under a lintel, a double door in a side wall, windows at
  chosen places, the hearth in the back wall with its stack, cap and
  chimney fire, the frame of corner posts and wall plate, shutters,
  flower pots, torches and the path to the lane; its `log yard:` (a
  steep lean-to along a side wall on log posts over its own ground, out
  to the plot's edge), `log stacks:` (a stack of logs per wood),
  `hand cart:` and `sawbuck:` lines.
- The `storage cellar:` word: the golem-sorted cellar under the whole
  plot, its stair up into the hut, the vestibule and its one iron door,
  posts, the sunk strip and its steps, the spine, lanterns and the tool
  chest; its `chest run:` lines (columns of double chests a wood each,
  their frames labelled, each run naming the copper chest that sorts into
  it), with one `copper chest:` line for each copper chest.
- `full of water` (or `filled with water`) on a cauldron, a `things:` or
  `furniture:` line.

| Wording | Kept? | Why |
|---|---|---|
| `hut:` a kind of its own | yes | The hut, its log yard, its yard things and the cellar under the whole plot are placed from the plot's corner and from each other, not from a box's walls. |
| `log yard:`, not `lean-to:` | yes | A building may be named `lean-to` (the apiary's shed), and a word may not be a building's name. |
| `log yard:`, not a roofed `patio:` | yes | Its roof runs on past the hut's front to the plot's edge on log posts, over ground of its own, not a deck the box's depth. |
| `chest run:` naming its copper chest | yes | Two runs may share one copper chest, so the copper chests are listed once and each run says which sorts into it. |
| `dirt path to the lane` | yes | Reads as said; `dirt path path to the lane` did not. |

### Greymantle 108: switch-over batch 13, the mini gate

The mini gate is three Mason YAML files in `mini-gate/`, one for each
form on the site: `mini_gate.mason.yaml` (A, the east seam tower opened
into a gate), `mini_gate_b.mason.yaml` (B, a gate tower in the curtain)
and `mini_gate_b2.mason.yaml` (B2, a passage through the curtain), each a
stretch of ward 1's east curtain with the wards' ground, every block as
the module's own by family. Their pictures keep their names, their 3D
files their names in `out/mini_gate_3d/`, the same blocks and paste
corners in world coordinates, each with its change list against the wall
as built (`mini_gate_as_built`, `mini_gate_b_as_built.mason.yaml`).
Järngård's ward 2 now stamps gate B with ward 1's ring
(`ward2/ward1_curtain_gate.variant.toml`). The words it took:

- `site: 28x20 blocks`, a site in blocks; a wall run's site with a yard,
  paths and `blocks:` lines; paths with spans (`back 12 from left from 0
  to 5`) and widths of their own (`2 wide across 10 from front`).
- On the field face: `slits 3 tall at 7 and 26 over the band`, `plinth 1
  high to the ends`. On the walk: `second tier on odd blocks`.
- On a railed tower: `ladder ... from the first floor`, `banner ... left
  of the middle`. A storeyed tower on a wall run (`floors at` with no
  rail): `solid below the first floor`, `deepslate bricks band at the
  top`, `merlons on odd squares` with a coping, a torch in a corner, `1
  right of the middle`; the walk's parapet stops at a flush tower.
- On a passage: `spruce fence gates 2 in`, `a torch inside 3 in on the
  left`, `ceiling up to the floor`, `the field face cleared below the
  corbels`, `slits 2 tall over the jambs at row 8`, `red banners over the
  passage at row 8`, `machicolations on polished diorite corbels at row
  10`; its arch on a ring's side walls; `side: left` in YAML.
- A variant's `[house]` table takes a numbered word, `"tower 8"`, to add
  a tower to a ring.
- In a sidecar: `yaw` on a cut's iso, and `[placement] changes`, the work
  list from another file's build.

| Wording | Kept? | Why |
|---|---|---|
| a gate tower as a storeyed tower on the wall run, not a gatehouse | yes | The gatehouse is a building of its own between two runs; gate B stands in one run, flush, the walk going through it as through a railed tower. |
| the slits, banners and machicolations on the passage line | yes | Each stands over the passage, on both faces; on a run with no tower (B2) they would mean the same. |
| `ladder ... from the first floor`, not the passage taking the ladder out | yes | The file says what stands; the as-built file keeps the ladder from the ground. |
| the as-built wall a file of its own | yes | The change list compares two builds of the same frame; neither form is the other with lines left out (B's slits and paths move with the tower). |
| ward 2's ring a variant adding `tower 8` | yes | It is ward 1's ring with one more tower and a passage; a copy of the ring's file would drift from it. |

### Greymantle 109: switch-over batch 14, the tall tower house

The tall tower house is one Mason YAML file,
`tall-tower-house/tall_tower_house.mason.yaml`, which builds every block
of the module itself: the shell, its turrets and chimney fire, the
switchback stair and the furnished rooms, all 1,913 blocks the module's
own by family, their states too. Ward 1 stamps the same file onto plot
(2, 2); the ward's blocks are the same by family, only the weathering's
pattern differs. Its pictures keep their names (the sidecar's cuts and
two sheets), its 3D files their names in `out/tall_spec_3d/`, the same
1,907 blocks in world coordinates. The floor 2 workshop the module page
shows (option D, its stair at the far left) is
`tower_workshop.mason.yaml`, its 399 blocks the same but for the panes'
axis. The general-word form is a test fixture
(`tests/fixtures/mason/tall_tower_house_form.mason`). The words it took:

- `tower house:`, a kind of its own: storeys on floor slabs, its own
  ground floor, long and short quoins, a crown on corbels, upstairs
  windows and ground-storey slits, a door at the front under a lintel
  with torches, banners, a steep crow-stepped roof with garret windows.
- `corner turrets:` (corbelled corner turrets with spires and finials),
  `chimney stack:` (a stack over a side wall with a campfire in trapdoors
  and hay where it hides), `switchback stair:` (a 2-lane loop, one lap a
  storey, turning only on flat landings, rails on the ground floor and
  upstairs).
- On furniture: `open` (a trapdoor, door or fence gate); in YAML,
  `upside down` and `holding` too.
- In a sidecar: `pitch` on a cut's iso, `away` as a list of boxes; the
  sidecar's own labels now show on its cut views.

| Wording | Kept? | Why |
|---|---|---|
| `tower house:` a kind of its own, not `box:` with `tower:` and `stairs:` | yes | Its storeys, slabs, crown and roof are placed from each other and from the tower's corner; the general words cannot say the slab under the garret as the walls' deck or the stair's landings in the floors. |
| `corner turrets:`, not `turrets:` | yes | `turrets` already reads as `tower`, the general word. |
| `switchback stair:` naming its lanes, not its loop's cells | yes | The loop is 2 lanes side by side; the lanes and their length say every cell and the turns follow. |
| `hay under the fire` only where it hides | yes | The style's rule: on a 1-thick stack the hay would show, so the file leaves the phrase out. |
| the pictures in the file's frame | yes | Every Mason picture is drawn in its file's frame; the labels and captions say left and right, not compass points. |

### Greymantle 110: switch-over batch 15, the stone arch bridge

The stone arch bridge is one Mason YAML file,
`bridges/stone-arch/stone_arch_bridge.mason.yaml`, which builds every
block of the module itself: the castle wall's body on 20-block bays, the
three drawn arches, the cutwaters, buttresses and posts, the river and its
banks, all 10,785 blocks the module's own by family, their states too. Its
pictures keep their names (`arch_bridge_long_iso`, `_front`, `_closeup`,
the sidecar's cuts), and the module now has 3D files, in
`out/arch_bridge_3d/`, placed on its in-game grid. The general-word form
is a test fixture (`tests/fixtures/mason/stone_arch_bridge_form.mason`).
The words it took:

- `arch bridge:`, a kind of its own: the deck 5 wide throughout, its walk
  between kerbs, solid abutments, the site the bridge and its banks.
- `drawn arches:` (the drawn arch in every opening, its faces, keystones
  and jamb stairs), `cutwaters:` (upstream noses, footings under a stair
  ledge), `wall buttresses:` (the castle wall's stepped buttress every 20),
  `bridge posts:` (lantern posts on the 10s, block posts on the 5s) and
  `river banks:` (the river, its bed and sloping banks).

| Wording | Kept? | Why |
|---|---|---|
| `arch bridge:` a kind of its own, not `bridge:` with `arches:` | yes | The general bridge's arches step whole blocks and stand on plain piers; the drawn arch, the buttresses on the 20s and the posts on the deck's own grid are placed from each other. |
| `wall buttresses:`, not `buttresses:` | yes | `buttresses` is already the general word on a house's walls. |
| `every 20, from 10` as two phrases | yes | The YAML form allows one number in a phrase, and each says one thing. |
| the building named `house` | yes | `bridge` is a word, so it cannot name a building. |
| no in-game rulers or post guides in the pictures | yes | Mason pictures are drawn in the file's frame; the labels name in-game x and y instead. |

### Greymantle 111: switch-over batch 15, the cliff dock

The cliff dock is one Mason YAML file, `cliff-dock/cliff_dock.mason.yaml`,
which builds every block of the module itself: the cliff, its water and
bed, the stair cut down the face and its tunnel, the walkway, slips,
boats and posts, the boathouse, the hoist and the clifftop's oaks, all
12,810 blocks the module's own by family, their states too. Its lettering
variant, `cliff_dock_lettering.mason.yaml`, is the same with the cliff 7
longer and JÄRNGÅRD inlaid in its face: 14,269 blocks, the same. Their
pictures keep their names (the sidecars' cuts), the 3D files theirs in
`out/cliff_dock/`. The general-word form is a test fixture
(`tests/fixtures/mason/cliff_dock_form.mason`). `dock.py` stays for the
ship module, which builds the dock round its ship. The words it took:

- `cliff dock:`, a kind of its own: the water, the cliff's rock by a fixed
  pattern with a rough face, its soil and grass; the site the cliff and its
  water.
- `cliff stair:`, `dock walk:`, `dock slips:` (with boats), `boathouse:`,
  `hoist:`, and `trees:` read as the yard's; `lettering:` (block capitals
  inlaid in a flat panel).

| Wording | Kept? | Why |
|---|---|---|
| `cliff dock:` a kind of its own, not `ground: cliff` with `dock:` and `paths:` | yes | The rock's pattern, the stair's parapet and gateposts, the boathouse's loading bay and hoist and the boats are placed from each other; the general words lay a plainer form (now the fixture). |
| `dock slips:` and `dock walk:`, not `dock:` | yes | `dock:` is the general word on a site's water. |
| `trees:` inside the building | yes | The clifftop's oaks stand on the cliff the kind builds, so the kind lays them. |
| `lettering:` on the cliff dock only | yes | Its letter shapes are the eight the word needs so far. |
| no in-game rulers in the pictures | yes | Mason pictures are drawn in the file's frame; the labels and titles say in-game y. |

The path is not switched in this batch: its showcase is three stages of
one layout (dirt, cobblestone, the finished build) with a hashed chevron
walk, a landing pad, a terraced mound, a gate stub and the stone arch
bridge's short span over a river through it, and its pictures are composed
sheets (the stages side by side, a plan of the curves in marker colours).
It stays Python, its Mason form `nearly`, and `arch_kit.py` stays beside
the bridge for it.

### Greymantle 112: switch-over batch 16, the gate court

The gate court is one Mason YAML file, `gate_court.mason.yaml`, a yard on
its own that builds every block of the module itself: the grass and
gravel lane, the main route in dirt path, the lantern posts, the 4 x 4
basin on its stone floor with the polished diorite coping, the stores
laid cell by cell and the oak fence hitching rail, all 568 blocks the
module's own by family. Ward 1 stamps the same file on its plot (the
placement's "mason"). Its pictures keep their names, its 3D files theirs
in `out/court_spec_3d/`. The Python form (`castlekit/forms/court_gate.py`),
its JSON spec, the `.mason` twin and the comparison entry are gone. The
words it took:

- `fountain:` takes `floor`, the block under the water.
- `stores:` takes `rows`: cells front to back, left to right (`b` a
  barrel, `h` a hay bale, a number its stack's height, `-` nothing).
- a YAML route's `back: {left, from, to}`, a straight path over part of
  the site.

| Wording | Kept? | Why |
|---|---|---|
| `rows b2 h, h b, b2 -` for the stores | yes | The stores were placed cell by cell; a count of barrels and bales could not say which cell holds which. |
| the coping's slabs without `half: bottom` | yes | Bottom is the game's default for a slab; the Python wrote it out, so 12 blocks differ in their written states only. |
| the hitching rail as a `blocks:` line | yes | One fence run; a word of its own for it would serve one module. |

### Greymantle 113: switch-over batch 16, the path

The path is one Mason YAML file, `path/path.mason.yaml`, a building of the
`path network:` kind that builds every block of the showcase itself: the
ground shaped round its mound, hill and river, the 5-wide paths from their
centreline waypoints with the chevron walk mix, the weathered edge rows,
the inlays on the in-game 5s and the lantern posts in pairs on the 0s,
the landing at the foot of the gate stairs, the junctions, the gate stub
and the stone arch bridge's short span (`path_bridge.mason.yaml`, the
bridge module's own words) stamped over the river. 23,835 blocks, the
Python's own block for block, states too. Its rough stages are variants
of it (`path_dirt.variant.toml`, 23,736 blocks, and
`path_cobblestone.variant.toml`, 23,766, the same), and the curve plan a
file of marker blocks (`path_layout.mason.yaml`, the same cells inside
its views). The pictures keep their names; the stage and curve pictures
are sidecar sheets of the variants' and the plan file's views. The Python
path, its kit, the rejected proposals and their kit, `arch_kit.py` and
`test_arch_grid.py`, the `.mason` twin and `mason_compare.py` are gone;
the leg-by-leg yard paths are a test fixture
(`tests/fixtures/mason/path_legs.mason`). The words it took:

- `path network:`, a kind of its own (`finished`, `rough <block>`,
  `markers`), with `walk mix:`, `path posts:`, `route:` and `junction:`
  (repeated), `landing:`, `mound:` (repeated), `river:`, `gate stub:` and
  `path bridge:`.
- sidecar: a sheet may draw another file's view (`'file.variant.toml:cut'`)
  and stack its views (`down = true`); `rulers = "in game"` numbers the
  ortho rulers in game.

| Wording | Kept? | Why |
|---|---|---|
| `path network:` a kind of its own, not `paths:` | yes | The walk is hashed on in-game cells and the posts sit on in-game lines, the ground is shaped round the paths and the bridge; the yard's `paths:` lays legs on flat ground (now the fixture). |
| `path bridge:`, not `bridge:` | yes | `bridge:` is already the yard's word for a plank bridge. |
| the rough stages as variants, not a stage list in one file | yes | Each stage is the same layout with one line changed, which is what a variant is. |
| the stage pictures as sheets of other files' views | yes | A sheet already lays views side by side; drawing another file's view keeps one picture from three builds. |
| the curve plan's grass across its whole site | yes | The Python laid grass only round the curves; inside every view the cells are the same. |
| the labels re-sided by Mason's tidy, the sheets' captions and stacking Mason's own | yes | The pictures show the same blocks; their layout follows Mason's pictures. |

### Greymantle 114: switch-over batch 16, the ship at the crane berth

The ship at the crane berth is one Mason YAML file,
`cliff-dock/ship_g1.mason.yaml`, a building of the `ship:` kind that
builds every block of the chosen ship (G1) itself: the dark oak hull row
by row from the water up, the two-tier aftcastle and the forecastle, the
doors, hold ports, bowsprit, stern lanterns, rudder and gangway, the mast
with the pirate-flag sail drawn from its rows and the black banner, and
its decoration in three labelled groups. 846 blocks, the Python's own
block for block, states too. Its berth view,
`ship_g1_berth.variant.toml`, adds `berth:`, the cliff dock's own file
stamped round the ship with its water deepened and run on west: 18,162
blocks, the same. The pictures and 3D files keep their names
(`ship_options_g1_*`, `out/ship_options/g1/`), and the decoration
materials list is written by the Mason build beside the 3D files. The
Python ship study (its other seven options, not on the site), its kit,
renders, exporter and tests, and `dock.py`, which only the ship used, are
gone. The words it took:

- `ship:`, a kind of its own, with `ship castle:` (repeated), `ship
  doors:`, `hold ports:`, `bowsprit:`, `stern lanterns:`, `rudder:`,
  `gangway:`, `mast:`, `pattern sail:`, `pennant:`, `ship things:`
  (repeated, labelled) and `berth:`.

| Wording | Kept? | Why |
|---|---|---|
| places along the ship (*u h v*), not the site's x y z | yes | The castles, ports and things were placed from the stern and the centreline; the line `stern at` puts the ship in game. |
| `pattern sail:` rows of letters | yes | The sail is a picture; rows of letters show it as it reads. |
| `ship things:` labelled groups | yes | The labels name the rooms in the materials list. |
| the ship alone in the main file, the dock in a variant | yes | The 3D files are the ship alone, to paste into the dock's; only the berth picture needs the dock. |
| the materials list's first line titled with the file's title | yes | The Python's said "Option G1"; the options are gone. |

### Greymantle 115: switch-over batch 17, the dyehouse

The Dyehouse of Färgargården is one Mason YAML file,
`dyehouse/dyehouse.mason.yaml`, a building of the `vault house:` kind that
builds every block of the module itself: the 10 x 12 workshop's two
storeys with the polished andesite band at the loft floor, the flush gable
along z with its gable-head windows, two standard chunk vaults joined by
their hall (the second under the grass yard, its stair under a flush
hatch), the curtain's row left out over them and the outer hall row
sealed, the dye room and textile room (cauldrons, looms, the partition,
the rail, the ladder), the loft's 48 single chests in colour columns with
spruce posts between, the 16 banners outside and the 8 deposit barrels
with their 103 hoppers. 4,232 blocks, the Python's own block for block,
states too. The pictures and 3D files keep their names (`dyehouse_*`,
`out/dyehouse/`); the dye ward stamps the same file on plot (2, 1), and
no longer imports a kit for either building. The Python kit, scene,
exporter and tests are gone, and with them `vault/vault_fit.py`, which
only these two buildings used (the standard vault's own kit and renders
stay). The words are those of Greymantle 116; the Dyehouse is the first
file with two `chunk vault:` lines and a `hatch`.

| Wording | Kept? | Why |
|---|---|---|
| the loft's chests as `storage stacks:` columns, not 48 things | yes | Each column is a chest 3 high facing the room with a frame on each, the posts between; the line says it once. |
| the banners as 16 `house things:` | yes | Each is one block at its place in the colour order; the list reads as the order. |
| the second vault's stair under a `hatch` on its own line | yes | A vault whose stair comes up in the yard is the vault's business, not the house's. |
| the paths to the doors in the 3D files and the ward | yes | The Python left them out of its 3D files and the ward; they are 4 blocks of the lane, the blocks the renders always showed. |

### Greymantle 116: switch-over batch 17, the kiln house

The Kiln house of Färgargården is one Mason YAML file,
`kiln_house/kiln_house.mason.yaml`, a building of the `vault house:` kind
that builds every block of the module itself: the 10 x 8 kiln room's walls
with their base course, band and quoins, the flush gable along x with its
iron-bar vents, the standard chunk vault under the whole plot (turned
`swap`, its stair up into the kiln room), the ground over it left out under
the curtains and the corner tower and the outer hall rows sealed, the two
furnaces with a hopper above and one beside each, the brick chimney breast,
hood and stack, the barrel stacks, and the 4 deposit barrels with their
hopper lines. 2,075 blocks, the Python's own block for block, states too.
The pictures and 3D files keep their names (`kiln_house_*`,
`out/kiln_house/`); the dye ward stamps the same file on plot (2, 3). The
Python kit, scene, exporter and tests are gone. The words it took:

- `vault house:`, a kind of its own, with `chunk vault:` (repeated),
  `vault ground:`, `house doors:`, `house windows:`, `gable windows:`,
  `storage stacks:` (repeated), `house things:` (repeated, labelled) and
  `deposit feed:` (repeated); `blockrender/mason/chunk_vault.py` is the
  standard chunk vault itself.
- sidecar: a cut's `only` keeps only the blocks named inside its box (the
  hopper lines under the floor, the hoppers over the furnaces).

| Wording | Kept? | Why |
|---|---|---|
| places in the house's own frame (x, z from its corner, y the row over its walk) | yes | The Python placed everything from the building's corner; `corner at` puts the house on the site, and the vaults' corners lie outside it (-2 -2). |
| `walking level y 93` on the house's line | yes | The weathering is picked by each block's place in game; the line keeps it the same wherever the site is drawn. |
| the furnaces, chimney and rail as `house things:`, not words of their own | yes | They are blocks at places, each said once; a word for each would serve one module. |
| the grass round the house and the path to the door in the 3D files and the ward | yes | The Python left them out of its 3D files and the ward; they are 4 rows of the plot's ground, the blocks the renders always showed. |
| the labels re-sided by Mason's tidy, the rulers in game | yes | The pictures show the same blocks; their layout follows Mason's pictures. |

### Greymantle 117: switch-over batch 18, ward 1's enchanting tower and open plot

Ward 1's last two plots built by the castle kit are stamped from Mason
(the placements' "mason" in `wards/v10_ward.json`). The enchanting tower
plot stamps the module's own file, `enchanting-tower/enchant_tower.mason.yaml`:
the short tower of three storeys with the winding wall stair, 35 rows to
the finial, 1,642 blocks in the ward, in place of the kit's four-storey
tower with its ladder (45 rows, 1,995 blocks), which the module had
already left behind. The free plot (2, 1) stamps
`open-plot/open_plot.mason.yaml`: 30 blocks, the kit's staked open plot
block for block, states too. Every other block of the ward is the same.
The ward-only scene of the old tower (`enchant_tower_spec.py`, not on the
site) is gone; the kit's tower form stays for the reference ward
(`wards/v10_vision.json`) the identity checks rebuild. The word it took:

- `stakes:` (a yard's): a post at each corner of a square and a mark in the
  ground's row on every other block of its edge.

| Wording | Kept? | Why |
|---|---|---|
| the module's tower in the ward, not the kit's taller one | yes | The ward stamps the module as it is designed; the four-storey tower was only the kit's. |
| `stakes:`, not 22 `blocks:` lines | yes | The marks follow one rule round the edge; a line each would hide it. |

### Greymantle 118: switch-over batch 18, the gatehouse's curtain stubs

The view-only curtain stubs either side of a building on the front wall
(the gatehouse pictures and `gatehouse_with_curtain.*`) are stamped from
`gatehouse_curtain_stub.mason.yaml`, the plain wall as the kit first laid
it, its walk at g + 6, and beside the plain arch, a wall 7 tall, from
`gatehouse_curtain_stub_walk7.variant.toml`, its walk at g + 7: 378 and
426 blocks, the kit's by family, the 12 coping slabs saying `half: bottom`,
the game's default (the 3D files are byte for byte the same). Every block
of the gatehouse pictures is now a Mason file's.

| Wording | Kept? | Why |
|---|---|---|
| a variant for the stub beside the plain arch | yes | The kit's stubs took the walk of the build before them; the plain arch's picture drew them 7 tall, level with the arch's wall, the others 6. |
| `half: bottom` on the coping slabs | yes | Mason says a slab's half; it is the game's default, the same block in game. |

### Greymantle 119: switch-over batch 18, the rings built against ward 1

Järngård's logging ward 2 and the mini gate's staked ward 2 share a side
with ward 1, so their rings are three-sided: their curtains and towers are
now stamped from `jarngard/ward2/ward2_curtain.mason.yaml` and
`mini-gate/mini_gate_ward2_curtain.mason.yaml`, ward 1's railed ring round
their plots. Each file draws the ring whole, ward 1's side and corner
towers too, so its runs end where they meet them; the ward leaves out
everything on ward 1's footprint when it stamps it. 7,025 and 5,777 blocks,
the kit's block for block, states and owners too, and the whole ward 2 and
mini gate context worlds are unchanged. The castle kit's ward took two
keys for it: `ring_at` (the file's site corner in the design frame) and
`ring_shared` (another ward's boxes, left out).

| Wording | Kept? | Why |
|---|---|---|
| the shared side drawn and left out, not a ring open on one side | yes | Where a run meets the other ward's tower is the tower's box; drawing it places the run's ends, posts and buttresses as the kit did. |

What stays Python after this batch:

- The **standard chunk vault** (`vault/standard_vault.py`, `vault_kit.py`,
  `vault_fit.py`): its pictures are composed sheets of seven core options,
  eight turns, thirteen copper slots and a worked farmhouse example, and
  its kit (`vault_fit.py`) fits the vaults under the Dyehouse and the Kiln
  house, which are switched on their own; it stays until one vault word
  serves all three. (Switched in batch 20: Greymantle 120.)
- The **dye ward's ring**: the earlier ring (the `buttressed_wallrail`
  face, plain corner towers in two colourways and the roofed gatehouse)
  has no Mason file yet. (Switched in batch 20: Greymantle 121.)
- The **plot pads and lanes** of every ward, and ward 2's ground, plot
  fences and groves (the trees grown by `farm_kit.py`): ground and
  planting, not buildings.
- `vision.py` keeps only its builder, the reference the castle kit's
  identity checks rebuild; its pictures and the ward on a hill are gone.

### Greymantle 120: switch-over batch 20, the standard chunk vault

The standard chunk vault is Mason YAML: `vault/standard_vault.mason.yaml`
(one chunk, the corner core, the recommended slots) with a variant for
each of the seven cores, `standard_vault_orientations.mason.yaml` (the
eight turns), the slot menu and the feeds as variants, a 3 x 3 section,
the 3 x 2 network, and the farmhouse example with the cottage's own Mason
file stamped over its vault, lifted off it in a variant. Every picture
keeps its name; the sheets come from the sidecars. `vault_kit.py` and
`standard_vault.py` are gone (`vault_fit.py` went with the Dyehouse and
the Kiln house); `chunk_vault.py` is the one vault the vault houses and
the standard's own drawings build. Compared view by view, every block,
state and place: the plan and the sheet's plan 884 blocks, the cutaway
968, the slot menu 865, the feed 887, the section 2,522, the network
5,328, the farmhouse's vault 936 and the seven core panels 878 to 920:
no difference. The farmhouse's main floor (1,808 blocks) differs in 14:
13 states that are the cottage Mason file's own (a log's default axis,
pane sides, a lit campfire and candle) and its
water cauldron, which the Python drew as a cauldron with water in it (the
same block in game). The orientations panel draws the eight turns as
real vaults, where the Python drew small diagrams; the rulers on the ortho
views, the labels' sides and the sheets' layout are Mason's.

The words it took:

- The `vault plot:` kind: standard chunk vaults with no house over them,
  natural stone filled under them (`stone fill from row -9 to -11`).
- On a `chunk vault:` line: `core` (the seven positions), `no slots`,
  `golems at`, an own core (`own stair`, `stair top`, `headroom`,
  `landing`, `door`, `arches`, `approach`, `solid`, `pillars`, `building
  floor`, its `run`s of chest columns) and `copper` chests with their
  golems, feed lines and barrels.
- `stamp:`: another Mason file built and set down on the plot, mirrored,
  from a row up.
- In a sidecar's cut, `keep`, `without`, `tint`, `guides`, `marks` and
  `note`; in a sheet, `columns` (a grid of trimmed pictures), `notes`,
  `subtitle` and `footer`.

| Wording | Kept? | Why |
|---|---|---|
| `vault plot:` a kind of its own | yes | The standard's drawings are vaults alone, several on one site; a `vault house:` always has its house. |
| the core options as variants of one file | yes | Each option is the same vault with one word changed (`core in 2`), so a variant says only that. |
| the farmhouse's cottage stamped, not written again | yes | The example shows the module as it stands; its own file stays the one place it is written. |
| guides and marks in the sidecar, not in the building | yes | They are drawn on a picture, not built: a stair opening's outline or a slot's number is no block. |

### Greymantle 121: switch-over batch 20, the dye ward's ring

The dye ward's ring is Mason YAML: `jarngard/ward_dye/ward_dye_curtain.mason.yaml`
(ward 1's earlier stone-rail curtain, the `buttressed_wallrail` face, with
its four plain corner towers, the front right and back left dark with
deepslate bricks, the other two light with polished diorite, each tower's
colourway on its own lines) and `gatehouse_roofed.mason.yaml` (the
twin-tower gatehouse machicolated under a low hipped slate roof). The
ward stamps them as ward 2 stamps its ring (the castle kit's Ward,
`ring_mason` and `ring_at`, and the gatehouse's file at its `mason_at`).
Compared with the castle kit's ring, piece by piece and owner by owner:
the curtain 6,137 blocks, each tower 610 and the gatehouse 1,112, the
same blocks in the same places; the whole ward (21,270 blocks) and every
picture's world differ only in the 64 merlon caps' slabs, which Mason
writes `half: bottom` (the game's default, the same block). The castle
kit's forms stay: the identity checks rebuild ward 1's first ring from
them, and the railed curtain extends this variant.

The words it took:

- A field face's `stair on the plinth`: the battered plinth.
- A storeyed tower on a wall run `battered 1 high`: its own ring of
  stairs of the block at its foot, none in the yard or before its door.
- A tower's banner `on the right face` (any face).
- The gatehouse `machicolated on polished diorite corbels` and its `hip
  of deepslate tiles`.

| Wording | Kept? | Why |
|---|---|---|
| the colourways as each tower's own lines, not variants | yes | The ring is one file with two colourways in it; a variant would swap every tower's block at once. |
| `machicolated` beside `railed` on the gatehouse line | yes | The two tops are the gatehouse's two forms; one word each, as the castle kit's `top`. |

What stays Python after this batch:

- The **castle kit's forms** for the earlier ring (`tower_corner.py`, the
  twin-tower gatehouse's roofed top, the curtain's `buttressed_wallrail`
  features): `vision.py` and the identity checks rebuild ward 1's first
  ring from them, and the railed variants extend them.
- The **plot pads and lanes** of every ward, ward 2's ground, plot fences
  and groves, and the dye ward's garden and sheep pens: ground and
  planting, not buildings.
- `vision.py` keeps only its builder, the reference the castle kit's
  identity checks rebuild.

### Greymantle 122: the windmill's cellar and oven chimney

The greymantle windmill took in the Palespire mill's food processing and
storage, so the style has one windmill building: a cool cellar under
the base and a bake oven corner in it. Both are said in Mason.

The words it took:

- `cellar:` with `windmill:` (the box's cellar words: its block, its
  floor, `stairs down`, `along the left wall`, `railed with`, `closed
  with`): the base's octagon dug down, the flight along a straight side,
  its foot landing straight on; things `in the cellar` stand on its floor.
- `stone bricks chimney 4 right and 2 behind of the axis rising 5` on the
  `windmill:` line: a stack on the base's wall (or in a corner outside
  the tower) through the skirt, a wall of its block on top. The smoker,
  the furnace and the hood under it are `furniture:` lines.
- A `furniture:` line's own caption (`label "..."`) now names its thing in
  a sidecar cut, word for word, where a cut otherwise shortens each line
  to its block ("Barrel").

| Wording | Kept? | Why |
|---|---|---|
| the box's `cellar:` line for the windmill | yes | One word for a cellar everywhere; the windmill reads the same phrases, under its octagon. |
| the chimney on the `windmill:` line, not a `chimney:` line | yes | The box's `chimney:` stands outside a box's wall and climbs past its roof; the mill's stack stands on the base's ring, placed by the axis like the machinery. |

### Greymantle 123: one copper chest a vault

The greymantle vault rule, as the standard chunk vault got it in #442
(`copper column D2`), for the vaults that are not chunk vaults: every vault has ONE copper chest, in the golem
room inside the iron door, at the foot of one of its standard chest
columns; its hoppers come in from behind, taking the wall cell behind
that column, and the line from the deposit barrel can run along the
vault's ceiling under the floor above, so the rooms upstairs need not be
laid out round the drop. The golem prefers the ten or so double chests
nearest it and reaches the rest more slowly (Greymantle 124: the ten it
walks to first, labelled). The four older vaults follow it:
the logging hut (the vestibule wall's front column, straight down from a
barrel just inside the front door), the stonemason (the left run's back
column, the furnace bank's line along the ceiling and down the ring), the
cottage in both finishes (the spine's east middle column, the kitchen
drop through the subfloor and down the spine's core) and the workshop
vault study (U). Each module's sidecar keeps a `plan_copper` cut of it,
undrawn on the site (`python -m blockrender.mason build <file> --views
plan_copper` draws it).

The words it took:

- `copper column:` with `storage cellar:` or `golem vault:`, in place of
  the `copper chest:` lines (blockrender/mason/copper_column.py): the two
  cells of the chest column, its facing, `fed at`, `barrel at`, `barrel
  holding` and the `line`'s corners.
- `sorting: column ...` with `vault:`: the same parts, for the cottage's
  chunk-style vault.
- A chest run's `sorted by copper chest` and a spine's `sorted by copper
  chests` are left out with a copper column: every run sorts nearest it.

| Wording | Kept? | Why |
|---|---|---|
| `copper column:` rather than a `copper chest:` with more parts | yes | The old word is a chest on the floor with a straight drop over it; the new one names a chest column the copper chest takes the foot of, and its feed from behind, which reads differently. |
| the line as corners joined by straight runs | yes | As the standard chunk vault's line: a few corners say a route under the floor that never climbs. |
| the copper golem's place not said | yes | It always waits in front of the fed cell, on the walk before the column. |

### Greymantle 124: the golem bay, labelled and in reach

A copper golem drops what it carries in the first chest that holds the
item or is empty. It prefers the 10 nearest; after 10 misses it wanders
and tries others, so a farther chest still gets sorted, only slower. A
vault starts 2 high (the strip's row and the walk's); a column's third
row is a later expansion, not needed at the start, and a golem standing
in the strip can't use it anyway (2 over its feet). So a vault's **golem
bay** is the 10 double chests it walks to first in the two rows a vault
starts with (`copper_column.golem_bay`: steps over the cells it can stand
on, then straight-line distance; `later_row` tells a third row;
`golem_chests` also lists the chests it can't use; the same rule as the
chunk vault's `chunk_vault.golem_bay`, which works on that vault's layout
before its blocks are laid, where this one reads a built World), and each holds one of
the building's main goods, labelled, none spare. The third rows and the
far runs are later or further: sorted slowly, or by hand. The four older
vaults are laid out so: the logging hut (acacia, birch, oak, spruce, dark
oak, jungle; a storage cellar's wood column now keeps its planks in the
strip, its logs on the walk and its stripped logs in the third row), the
stonemason and the workshop vault study (the furnace bank's output
first), the cottage (the crops round the spine's copper column). Each
module's sidecar keeps a `plan_bay` cut (the logging hut's bay is on its
`plan_copper`), the bay numbered, undrawn on the site.

The words it took:

- `golem vault:` runs `holding` items, column by column bottom up, and
  `spine front holding` / `spine back holding`: labelled item frames.
- `storage cellar:` `spine right holding oak and spruce`: a wood a spine
  column.
- `chest spine:` `right frames holding ...` (and `left`, `front`, `back`);
  `spare` leaves a frame empty, in `chest walls` too.
- An item frame shows a block's own face when its item has no icon
  (`item: cobblestone`), as a block item does in the game; `granite` is a block.

| Wording | Kept? | Why |
|---|---|---|
| a run's items bottom up, a column at a time | yes | The way a column is built and read standing in front of it; the copper chest's row is a `spare`. |
| a spine face's items named by the face (`right`, `front`) | yes | As the runs name their wall: the reader knows which side of the core each list is. |

### Greymantle 125: two golems for a busy vault

A really busy vault, with a lot of turnaround, gets a second copper golem
at the SAME copper chest, so the chest isn't constantly full; every other
vault keeps one (most golems end up not doing much, and that's fine). The
stonemason is the busy one: its furnace bank and deposit barrel feed the
one copper chest all the time. The workshop vault study's U store houses
share that role (a furnace bank into the one chest), so they have two too.
The second golem stands on the strip in front of the chest's other cell.

The words it took:

- `golems: 2` (line `2 golems`) on `copper column:`; 1 when not said, and
  no more than 2.

### Palespire 1: the workshops

The glassmaker, the brewery and the stonemason are Mason YAML files in
`scenes/palespire/workshops/`, every block the Python builders' own
(compared block for block, position, block and state, before those were
removed), every picture under its name, their 3D files under their names
and at the same corner; the street stamps the three files. The words they
took:

- The `workshop hall:` kind: a compact stone hall with corner pilasters, a
  corbel table and a gable roof at 45 degrees or a half pitch, weathered
  low down only; its `hall opening:` (pointed or square-headed, framed,
  glazed a colour a row, with a door or a step), `quatrefoil:`, `wall kilns:`,
  `round tower:` (a two-storey round tower under a cone spire with a
  smoking flue), `stone yard:`, `gantry crane:` and `hall blocks:` lines.

| Wording | Kept? | Why |
|---|---|---|
| `workshop hall:` a kind of its own | yes | The trade's parts (kilns against a wall, a tower over a corner, a yard beside) are placed from the hall's corner, not from a box's walls. |
| `hall opening:`, not `windows:` and `door:` | yes | One line says a pointed doorway with its glass, frame and step, as the workshops are drawn; the general words place their own. |
| `hall blocks:` beside `blocks:` | yes | The fittings are set before the low weathering, which reaches the stone among them, as the design was built. |
| `round tower:`, not `tower:` | yes | `tower:` is a square tower on a box's corner; this one is round, its spire a row a radius. |

### Palespire 2: switch-over, the twin-tower castle and its tower

The palespire twin-tower castle and its tower are Mason YAML files,
`castle/castle.mason.yaml` and `castle/tower.mason.yaml`, every block the
modules' own (block for block, states included), every picture under its
name, their 3D files under their names; the castle builds its two towers
from the tower file and the workshop street stamps it. The words they took:

- The `gothic tower:` kind: a square tower with corner pilasters, a
  set-back panel under a pointed arch, an inner recess with lancets, a
  quatrefoil and stair-pair corner slits, a belfry with lit slits under
  corbelled corner turrets, eaves, a central storey and round spires, plank
  floors round a solid pier.
- The `twin towers:` kind: two towers of a tower file, a doorway from each
  onto the walk of its `curtain wall:` line (inset arched bays, slits,
  stepped sills and pier feet, machicolation corbels, a band and a
  crenellated parapet).
- `low weathering:` (random swaps low down, each from its own seed) and
  `growth:` (clumps of leaves where nothing stands).
- A sidecar cut's `note`, `guides`, `style` and `as_written` (its isos
  turned with the cuts' existing `yaw` and `pitch`).

| Wording | Kept? | Why |
|---|---|---|
| `twin towers: towers from tower.mason.yaml` | yes | One file holds the tower's numbers; a correction there changes both modules. |
| `low weathering:`, not `weathering:` | yes | `weathering` is the walls line's word (`walls: stone bricks, weathered`), which reaches the whole wall; the castle weathers only low down. |
| `corner slits ... at 2 and 8 from rows 6 and 9 and ...` | yes | A list longer than two is joined by `and` on a Mason line, as a comma splits the line's parts. |

### Frosthaven 1: switch-over, the Frosthaven buildings

(Written while the style was still called viking; renamed Frosthaven since.)
The Frosthaven style's buildings are Mason YAML files in the new `frosthaven`
theme (`scenes/frosthaven/frosthaven.theme`): the longhouse, the dwelling and its
porch and store-wing variants (shape variants, files of their own), the
smithy, the palisade with its gate and watchtower, the jetty with the
longship, and the village's ring palisade, which `village.py` stamps with
the rest. Every file builds block for block what the Python builders made
(tests/test_mason_frosthaven.py), every picture under its name; each module
now writes its 3D files too. The words they took:

- The Norse words (`norse hall:`, `long fire:`, `palisade:`, `palisade
  gate:`, `watchtower:`, `open water:`, `plank jetty:`, `longship:`,
  `woodpile:`, `lantern pole:`, `drying rack:`, `spruce tree:`): the
  Python builders moved into the library (norse_kit.py) behind word
  readers, as the workshop hall and the gothic tower were. Their roles
  come from the theme, so a theme with other woods gives the same
  buildings in them.
- What no word says (furniture, the yards' paths and gardens, the
  smithy's forge and lean-to, the porch's posts, the beach) is in each
  file's `blocks:` lines, grouped under comments.
- A sidecar cut's `without` entry may be a box with its blocks (`{blocks
  = [...], y = [2, ""]}`): the cutaways take the roof skin off above the
  wall tops as the Python scenes' copies without it did.

| Wording | Kept? | Why |
|---|---|---|
| `norse hall:`, not `hall:` | yes | A hall is a room word elsewhere (the greymantle halls); the Norse one is a whole timber building with its roof. |
| `palisade:` with `run from A to B` or `ring N across` | yes | One word for the straight module and the village's ring, the same logs, walk and gap. |
| `walls 4 tall` counting the yard's row | yes | The builders' own number (the wall's top row is 3 on the site): the files read as the designs' constants did. |
| `deck on row 7` for the watchtower | yes | A site row, as every other line counts. |

### Foundation: one word for raised and sunk

`raised:` and `sunk:` were two words for one thing, where the floor sits,
and `raised: 1 block on cobblestone` packed its height and block into a
phrase of its own. They are now one word, `foundation:`, with a key for
each part, as `roof: {style, block}` and `door: {wall, block}` have:

```yaml
    foundation:
      type: raised        # or sunk
      height: 1
      block: cobblestone  # raised only; left out, the theme's
      steps: stone brick  # raised only; left out, the plinth's block
      set into ground: yes   # raised only
```

or `foundation: {type: raised, height: 1, block: cobblestone}` on one
line (as a Mason line, `foundation: raised, 1 high, cobblestone`; a
sunk one, `foundation: sunk, 1 deep`). A
theme's line names the block alone: `foundation: cobblestone`. Every
building file and theme was rewritten to it, and every building builds
block for block what it built before.

| Wording | Kept? | Why |
|---|---|---|
| `foundation:` with `type: raised` or `type: sunk` | yes | One word for where the floor sits; a box has one foundation, so "raised or sunk, not both" needs no rule of its own (a second `foundation:` is "already set"). |
| `height:` needed, with no default | yes | A foundation of no height is no foundation; the file says how far up or down. |
| `block:`, `steps:` or `set into ground:` on a sunk foundation | no: an error | A sunk box is dug out, its steps cut in the walls' block, so none of them means anything there. |
| `raised:` and `sunk:` kept as old spellings | no | Each now stops with a message saying how to write it with `foundation:` (and, in a theme, `foundation: cobblestone`). |
| `height: 1` as `1 high` on a Mason line | yes | Reads back to the same key; `1 block` and `height 1` read too. |
| a sunk foundation's height as `1 deep` | yes | The line and its label say how far down (`foundation: sunk, 1 deep`); a raised one stays `1 high`. `1 high` still reads on a sunk line. |

