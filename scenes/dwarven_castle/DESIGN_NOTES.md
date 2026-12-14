# Dwarven castle: design notes (session handoff)

Read this before changing the build. It records the site, the agreed design
principles, the user's preferences and the open questions. The numbers and
the ESTIMATE table are in `README.md`.

## Site and context

- **Location:** roughly world X 436–454, Z 67–83, with the walkway at Y 63.
- **Surroundings:**
  - West (left): a village with deepslate-tile walkways and deepslate lamp
    posts, and terraced grass slopes climbing toward it.
  - East (right): a stone and cobblestone bridge and wall running off over
    water.
  - Behind: a large mountain directly behind the castle. The user may tear
    it down, or build into it with the castle set back.
- **Materials:** plenty of deepslate and tuff, and a good amount of stone.
  The user will source any block a design calls for.
- **How the user works:**
  - They iterate in game and send screenshots.
  - New ideas are tested on the **left** tower first and mirrored to the
    right tower only once the left is settled.

## Design principles (use these to judge any change)

1. **Every change needs a reason:** a floor, a load, an opening or a change
   of section. "The wall looked flat" is not a reason.
2. **Change material only where the shape changes:** at corners, ledges,
   setbacks and openings. Never as a stripe on a flat wall.
3. **Lines run fully and end against something solid.** Bands wrap corners
   and continue across the front.
4. **Once a device is used, use it everywhere it applies.** Same rank means
   same treatment.
5. **Work big to small:** masses, then connecting lines, then texture.
6. **Weight goes down.** Overhangs get support (upside-down stair brackets).
   Rough materials go low, refined materials high.
7. **Depth steps are small and regular:** 1 block for detail, 2–4 for masses.
8. **Test:** removing a detail should make the building harder to understand,
   not just plainer.
9. **Proportions:**
   - Brick panels at least about 3× the width of the frame members.
   - Dwarven means squat, massive and bottom-heavy.
   - The tall ground level, with its top ledge aligned to the lavafall line,
     gives the main horizontal line across the whole front.

## User preferences and rejected ideas

- **No protruding bands.** Bands or ledges stuck onto a flat wall feel
  tacked on. Tried and rejected:
  - stair + tuff + stair, three rows thick ("too thick");
  - flat polished rows.

  The chosen approach is the **frame system**: polished tuff corners and
  ledges in the outer plane, with brick panels recessed behind.
- **No polished deepslate band** in the main face row at the top of the
  lavafalls. The user removed it.
- **Above the lava:**
  - Chiseled tuff was worse than bricks, and bricks don't satisfy either.
    That led to variant B: lava starting just under the row 21 brackets,
    with cutout stairs.
  - Offered but not tried: a deep dark spout recess with magma, a carved
    stone head, a grille.
- **Palette:** B was chosen. D (blackstone) read too dark, and C
  (tuff-heavy) wasn't picked.
- **Floors (round 5):**
  - The user leans toward deepslate tiles outside to match the village
    walkways, but is still undecided; the worry is "too much deepslate".
  - Advice given: vary texture and value within deepslate, add tuff accents
    and living plants.
  - If the approach feels heavy, add a polished deepslate border rather than
    a new material.
- **Gold:** one gold cap per corner, never pairs.
- **Standing rules from the user:**
  - Renders must be faithful to the build: count or ask, never invent
    numbers.
  - "Only change X" means only X.
  - Ask questions in plain text; the question dialog doesn't work for them.
  - Delegate development to an agent.
  - No session links anywhere.

## In progress and open questions

These are in addition to the ESTIMATE table in `README.md`.

- **Ground-level windows:** the ground level has two stacked pairs in one
  tall panel. Options are to merge them into one tall pair ("great hall")
  or to add a ledge between them. Undecided.
- **Window fill:** shroomlight behind iron bars (recommended), behind a
  copper grate, or behind fences (rustic). Undecided. In game the windows
  currently glow only in their top cell.
- **Main face:**
  - The user plans small pillars along the top, like the tower crown.
  - They will try an empty level 3 between the row 21 and row 28 lines,
    maybe with a row of short windows across it.
  - Carrying the tuff frame across the main face (columns at the lavafall
    bay edges) was suggested but not requested; castle_v3 keeps the main
    face plain.
- **Crown:** the user is adding back the overhanging cornice: upside-down
  deepslate brick stairs, 1 out.
- **Entrance:**
  - Are the lights candles or torches? They look like torches in the
    screenshots.
  - Two lights collide with the stair shoulders at row 6.
  - Are the doors open or closed?
- **Lava cutout stairs:** in deepslate brick they are almost invisible. A
  contrasting stair material would make the pointed shape read.
- **Mountain:** keep it, tear it down, or build into it. This affects the
  crown style: spikier and taller against open sky, heavier and simpler
  against rock.
- **Full castle (proposal, `castle_full.py`):** the user asked for a full
  castle that extends backwards on the right and further left on the left,
  with the left side (village infrastructure and hill) cleared level with
  the entrance. The proposal keeps the castle_v3 (B) front unchanged and
  adds a lower left wing and minor corner tower (top line row 21), a left
  return range, a great hall across the back (top line row 28), a keep at
  the rear-right corner (tower rank) and an east range running back along
  the bridge / water side, around a tiled courtyard. All new dimensions are
  ESTIMATE constants, not yet reviewed by the user.
- **Fastest path to exact renders:** a side screenshot of a tower (for its
  projection and step-in), or a structure / WorldEdit / Litematica export.
  There's no importer yet; adding one is a good next library feature for
  main.
