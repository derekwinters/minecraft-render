# Viking

The *viking* style is a Norse timber look for a lakeside or fjord village:
spruce and dark oak, stripped spruce logs for posts and beams, packed-mud daub
between the posts on a mossy cobblestone sill, and steep spruce-shingle roofs
that come down almost to the yard. The roofs carry an upturned-hull line: the
ridge and the eaves lift toward both gables, and the gables end in crossed
bargeboards with carved dragon heads. Red (terracotta, banners, wool) and gold
are accents only: the finial tongues, the longship's prow and shields, the
watchtower's finial. Light comes from lanterns and campfires, kept subtle.

This is a **first design concept** (Dec 2026). No build exists yet, so every
size is an ESTIMATE and every layout a proposal; correct any number in the
named constants at the top of a scene.

## Kit

`viking_kit.py` holds the role palette (`PALETTE`) and the shared builders:

- `hall(...)`: the timber hall every building is made from. Length and width,
  wall height, eave reach, an optional bow (long walls narrower at the ends),
  the sheer (ridge lift toward the gables), gable doors, a side door with an
  eave notch, an open gable (workshops), inner roof posts and tie beams, a
  smoke hole and the finials (`'dragon'` or `'small'`).
- `palisade`, `gate`, `watchtower`: the defence.
- `jetty`, `longship`: the landing.
- small helpers: `long_hearth`, `lantern_post`, `spruce_tree`, `woodpile`,
  `merge_mirrored` (a mirrored copy, used to turn dwellings' doors toward the
  village centre).

Each module's scene has a `place(w, x0, z0, ...)` function that builds it into
any `World`; the village concept lays the modules out with those.

## Modules and renders

- **Longhouse** (`longhouse/`): the chieftain's hall, the centrepiece.
- **Dwelling** (`dwelling/`): the standard family house.
- **Smithy** (`smithy/`): an open-gabled forge shed.
- **Palisade, gate and watchtower** (`palisade/`): one straight run.
- **Jetty and longship** (`jetty/`).
- **Village concept** (`village/`, a whole-style render): all of them together
  inside a ring palisade by the water, with an iso from each side and a
  labelled site plan, plus a 3D viewer and schematic of the whole village.

```
python -m blockrender scenes/viking/longhouse/longhouse.py
python -m blockrender scenes/viking/village/village.py
python -m blockrender.tools render --style viking
```

## Open questions for the next round

- Every size (hall length and width, roof pitch, palisade height, ring size).
- Roof finish: spruce shingles now; a turf roof would need a moss or grass
  stair the palette does not have yet.
- Whether the village sits by water at all, and which side faces it.
- Logs and charcoal stacks (`log_pile`) and chopping blocks are library
  dressing with no vanilla block: the 3D exports leave them out and list them
  in the placement note.
