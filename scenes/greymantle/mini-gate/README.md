# Mini gate between wards

A concept for growing the castle ward by ward. The question: if ward 1's wall
goes up before the castle is finished, and a second ward is added later, should
the old wall and its corner towers come down, or should they stay as an inner
wall with small gate buildings between the wards? These renders show the
second answer. Ward 1's east curtain stays as the wall between ward 1 and a new
ward 2, and a mini gate goes through it **on a plot seam**. A seam is where the
4-wide lane between two plots meets the wall, so the gate passage is that lane
carried on through the wall into the matching lane of ward 2. Everything here
is a **proposal**. Only the plot grid, the curtain and the gatehouse's
opening width come from recorded decisions.

There are three forms:

| Form | What it is | Passage | Blocks |
|---|---|---|---|
| **A: seam-tower conversion** | The east seam tower (as built) becomes the gate | 2 wide x 4 high | 15 taken out, 15 placed into air, 32 replaced (of 346, the railed seam tower) |
| **B: gate tower** | A new 8 x 4 two-storey gate block in the curtain band, on a seam with no tower | 4 wide x 4 high | 562 in its 3D files; on the wall as built: take out 97, place 241 |
| **B2: wall gate** | A plain arched passage through the curtain, nothing built up | 4 wide x 4 high | 263 in its 3D files; take out 60, place 50 |

All three have a 4-high passage. The arch's springers fill the outer blocks of
the top row, so a rider on a horse has 3 clear rows, as in the gatehouse. All
three keep the wall walk continuous at g + 7, and torches beside every arch
keep the passages lit.

The wall as built is ward 1's curtain, now the **railed** design (curtain
variant `railed`, Dec 2026): the walk at g + 7, a stone parapet on diorite corbels
with a deepslate wall rail, block posts every 5 and lantern posts every 10, deepslate
buttresses under the lantern posts (world coordinates ending in 0), a diorite base
course over a cobblestone plinth and a slit in every bay, 1 to 2 blocks out on the
ward-2 side. With the walk one row higher, the seam towers' and gate tower's first
floor slab is a row higher too (it meets the walk), so each passage gets a row of
floor blocks over it to keep its 4-high headroom (`ceiling up to the floor`). The counts here are
on that wall.
Every form is drawn on that wall, and its block counts include the texture it
takes out.

Each form is a Mason file: `mini_gate.mason.yaml` (A), `mini_gate_b.mason.yaml`
(B) and `mini_gate_b2.mason.yaml` (B2), each a stretch of the curtain 28 blocks
along it with ward 2's staked ground in front and ward 1's lane behind, every size
a line with its source in the file's notes. They are drawn in a game-true frame:
the wall seen from ward 2, north on the right, z 8 the old field face, y 0 the
walking level (world Y 93). Each file's sidecar (`<stem>.mason.toml`) draws its
views and writes its 3D files to `out/mini_gate_3d/`, in world coordinates, with a
block-by-block work list (`mini_gate_<form>_changes.txt`) against the wall as built,
`mini_gate_as_built.mason.yaml` (seam 2) or `mini_gate_b_as_built.mason.yaml`
(seam 1). `mini_gate_context.py` draws ward 1 and the staked ward 2 joined by
gate A, stamped from its file. `mini_gate_kit.py` keeps the shared geometry (the
side frame, seams, the local frame, gate B's box, ward 2 staked), which ward 2 of
Järngård uses too: it builds gate B into ward 1's west curtain, stamped from
Mason with ward 1's ring (`scenes/jarngard/ward2/ward1_curtain_gate.variant.toml`).
`tests/test_mason_mini_gate.py` checks the three forms.

## Where it goes

Use the **east curtain** (design +x; `Ward.rose()`). Its seam tower
(`seam_right`, on seam 2 between the lava house plot (3, 1) and the
farmhouse plot (3, 2)) is the only seam tower that ends a real lane. The west
seam tower backs onto the 3-plot animal pens, and the south one backs onto the
3-plot food farm, and a multi-plot module has no lane inside it. Ward 2 is
staked as **2 x 4 plots** east of ward 1 (chunks 169..170, -14..-11). That is
the same new land as the recorded push-out (usually 2 plots, 32 blocks). On the same plot
grid, ward 2's lane between its rows 1 and 2 is the same 4 cells (world Z -194..-191)
as ward 1's lane, so the passage runs straight from one lane into the other.

- **A** is at the east seam tower, passage world X 2702..2707, Z -193..-192, walking
  level Y 93.
- **B / B2** are drawn on the east curtain's seam 1 (between the stonemason (3, 0)
  and lava house (3, 1) plots), passage world X 2702..2705, Z -210..-207. They
  fit seam 3 (farmhouse | food farm) the same way.
- In the context render, ward 2 shares ward 1's east curtain as its west side.
  Ward 1's NE and SE corner towers become the points where three walls meet,
  ward 2 gets new corner towers on its east corners, and it gets a seam tower in
  the middle of its 68-long east side (68 is more than the spec's 48 between towers).
  Its curtain and towers are stamped from `mini_gate_ward2_curtain.mason.yaml`,
  ward 1's railed ring round its 2 x 4 plots; ward 1's side is left out.

## A: the seam tower converted

As built, the seam tower is 4 wide along the wall: the 2 + 2 borders of the
lane it closes. It is 6 deep (2 past the old field face to the curtain's inner
face) and 2 storeys high, with a deck at g + 12. Its ground storey is a 2 x 4
room right on the lane's centre line, with a 2-wide dark-oak door pair in the
ward-1 face at the end of the lane. The conversion uses that room as the
passage:

1. Open the old field face (the ward-2 face) 2 wide x 4 high, and enlarge the
   ward-1 door opening to match. Both get the gatehouse's arch: an accent ring,
   a pair of chiseled keystones, springers and a pointed tip. The tower is in
   the dark colourway, so the ring is deepslate bricks and the springers are
   diorite.
2. Take the ground storey's ladder out (it stands in the passage) and close
   its hole in the floor slab with 2 blocks. The upper storey is still reached
   from the wall walk, and its ladder to the deck stays.
3. Add a raised-portcullis row of iron bars one block in from the ward-2 face,
   as in the gatehouse (looks only; bars do not move), a pair of spruce fence
   gates on the old field-face line, and torches beside both arches plus one
   inside.

Nothing above the floor slab changes: not the walk doors, the upper storey, the
deck, the railed head or the banner. `mini_gate_a_changes.txt` lists every block
with world X, Y, Z: take out 15 (the door pair, its head, the ladder's 3
ground-storey blocks, the 6 face blocks), place 47 (15 into air: the bars,
gates and torches and 7 floor blocks over the passage under the raised slab;
32 replacing: the arch ring, keys, springers and tip, and the floor patch).

**Why 2 wide.** The tower is exactly the lane's width with 1-thick walls, so
its inside is 2 wide. Widening the passage would mean taking out the side
walls that carry the walk doors and the upper storey. That is a rebuild, not a
conversion. A 2-wide passage takes a rider on a horse, in single file. For a 4-wide gate, use B or B2 on another seam.

## B: a gate tower in the curtain

- 8 along the wall (a 4-wide passage + 2-thick solid piers) x 4 deep, the
  curtain band only (d 0..3, both wards' borders), 2 storeys, deck at g + 12
  with merlons and slab caps, a deepslate-brick course at the deck (accent B
  in the light colourway), the cobblestone base course.
- The passage is the gatehouse's (4 wide, USER v2; 4 high, the style's clear
  storey): an arch with bars as teeth on both faces, a raised portcullis row,
  spruce fence gates in the ward-1 half, and torches beside both arches.
- The upper storey is the gate room: the wall walk runs straight through it
  between two walk doors with accent surrounds, and it is lit by slits over the
  jambs and a torch. A ladder goes up to the deck.
- A corbelled machicolation over the passage on both faces projects 1 at rows
  10..13 over **lane cells only**. The ward's overhead rule lets eaves 4 or
  more above the pad pass over a lane.
- A banner pair over each arch. Light colourway (diorite ring) to contrast
  with the dark seam tower next to it.
- The curtain stops at the tower's ends, so the tower's ward-2 face is plain,
  like the seam towers': the field face (plinth, the buttress in front of
  the passage and the corbelled parapet) is not carried across its 8 columns.
  That is most of the 97 blocks it takes out of the wall as built.

## B2: a wall gate

The plainest form. A 4 x 4 arched passage cut through the 4-thick curtain
with the same arch, teeth, portcullis row, fence gates and torches. The curtain
keeps 2 solid rows over the passage (y 4..5), so the walk, the wall rail and
the railing run over it unchanged. In front of the passage the curtain's
field face is taken out below the corbelled parapet: the battered plinth
across the passage, and the buttress in front of it (the buttresses stand
every 10 on world coordinates ending in 0 and the seams are 20 apart, so
every 4-wide passage on a seam has one: on seam 1 it is Z -210). The lane's
gravel is laid where they stood, and the corbels over the arch stay, so the
lantern post over that buttress stands on its joining block over the arch. 60 blocks
come out (the wall and the field face) and 50 go in (among them the
lane's gravel).

## Rules it follows (and where it bends them)

- **Plot borders.** Every new block is in the curtain band (both wards'
  borders) or over a lane: the passage, B's machicolation and A's existing
  2-block projection, which in ward 2 lies in its lane. Nothing lands on a
  plot's usable area. I left out a projecting gatehouse version of B: any part
  wider than the lane that projects from the band would take 2 x 2 notches out
  of four plots' usable corners.
- **Walk continuity.** The walk stays continuous: A and B carry it through
  their upper storey at g + 7, and B2 carries it on the curtain over the
  passage.
- **Light.** Torches beside each arch and one inside A's longer passage.
- **Bedrock.** No redstone. Spruce fence gates open by hand, also from
  horseback, and keep animals in. The bars are decoration. To shut the gate
  fully, hang a pair of iron doors with buttons in place of the fence gates.
  The doors are 2 high, so the top 2 rows of a 4-high arch stay open (not
  drawn).
- **The old outer face becomes an inner face.** Ward 1's field face is now
  ward 2's side of the wall. Its wall rail and posts, which face ward 2, stay. The
  wall still divides the wards, and they are the same profile as a curtain seen
  from outside. So do the buttresses, the corbels and the battered plinth of
  the field face. The railing stays on the ward-1 side.

## Estimates and open questions

Every size here is a proposal (ESTIMATE in the forms' notes), except the
plot grid and borders (USER), the curtain profile (USER v5) and B's 4-wide
passage (the gatehouse's, USER v2). Open questions:

- Which seam? A is fixed to the east seam tower. B and B2 can go on east seam 1
  or 3.
- Fence gates, iron doors, or an open passage like the gatehouse?
- Ward 2's size (2 x 4 plots is a stake, not a plan) and whether its new
  towers use the light colourway.

## Growing the castle: the two strategies

The recorded decisions (catalog.md, *Layout: one walled ward (v5)* and
*Layout: the wall on the plot borders (v8)*):

- v5 (USER): an outer wall with towers, few or no inner walls, and no more
  tearing down of wall towers.
- Growth (USER, v5): push one side out by whole plots (usually 2 =
  32), build the lengthened sides and the new far side first, then **remove
  only the old side's curtain**. Towers are never torn down: the old side's
  corner towers stay as mid-wall towers. **No inner walls.**
- v8 (USER): the curtain stands on the plot seam in two borders, so taking it
  down frees both borders, so nothing deforms.

**Push-out (recorded).** You tear down the old side's curtain, but not its
towers: the old corner and seam towers stay as free-standing mid-ward towers.
You end with one ward and no inner walls, as decided in v5. The freed
borders become a lane, so the plot grid does not deform. The cost is
demolition (the old side's whole curtain run, 4 thick), and the old side's towers stand
in the new ward's lanes.

**Inner wall with mini gates (this concept).** Nothing is torn down. Wall
ward 1 now and add each new ward as its own ring sharing a side. The shared
side keeps its walk, towers and defence, and one mini gate (A: 15 blocks out)
joins the lanes. The cost is an inner wall, which goes against the recorded
rule of no inner walls. Traffic between the wards funnels through one 2-wide (A) or
4-wide (B, B2) gate, and the shared wall's 4-wide band stays a wall instead of
becoming a lane.

**Build out plots first, wall later.** This avoids both costs, but leaves the
plots open until the wall is built. On a 4-chunk simulation distance, a ward
is roughly what is loaded around you anyway, so walling ward 1 now keeps the
area round the base safe from mobs while you build.

This choice is still open. The concept doesn't change the recorded push-out
decision. It is an option alongside it.
