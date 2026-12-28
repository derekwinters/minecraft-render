# Apothecary

A design proposal in the `greymantle` style: a standalone build, not part of
the castle ward, on **one 16 x 16 plot** (one chunk). An **oast house** for
brewing:

- the **drying kiln**, the landmark, in the plot's back-east corner: a round
  stone drum 7 wide and two storeys high under a cone of deepslate tiles and a
  white calcite cowl with a vane. Below, the stillroom: four cauldrons ringed
  round a fire pit sunk in the floor and a copper still whose pipe runs out
  through the east wall. Above, the slatted drying floor hung with herbs on
  spruce beams, reached by a ladder against the back wall;
- the **shop range** at the front-west: a low single-storey rubble-stone range
  (7 x 5) under a low-pitched hipped roof of deepslate tiles, with
  polished-andesite quoins and window surrounds and a tiled door hood. It
  holds the potion shop (a counter, potion shelves set into the walls, potions
  in item frames) and, in the back-west corner, the cleric's corner, where the
  one bed stands beside the one brewing stand;
- the **herb garden** walled along the left and back of the plot between the
  range and the drum: mushrooms under a glass cold frame, sweet berries and
  nether wart, a composter and a rain cauldron;
- **grass** left showing round them, with a few flowers and a soul lantern on a
  post.

It is written in Mason: `apothecary.mason.yaml` is the source (its notes give
each size and where it comes from) and `apothecary.mason.toml` names its
pictures, the cuts and the 3D files' frame. It keeps to the plot rules (USER):
everything above grade sits on the plot's **usable 12 x 12** inside the
2-block gravel lane border, and some grass stays open (USER). Apart from the
plot rules and the one bed beside the one brewing stand, every size is an
estimate.

```
python -m blockrender.mason build scenes/greymantle/apothecary/apothecary.mason.yaml
```

## Renders

The build writes, in `out/`:

- `apothecary_iso_front` and `apothecary_iso_rear`;
- `apothecary_vs_tavern`: the apothecary's plot beside the tavern's at the
  same scale;
- `apothecary_front`, the elevation;
- the plans: `apothecary_plan_ground`, `apothecary_plan_drying` and
  `apothecary_plan_garden`;
- the cutaways: `apothecary_cutaway_shop`, `apothecary_cutaway_cleric`,
  `apothecary_cutaway_stillroom` and `apothecary_cutaway_drying`;
- `apothecary_section` (z 10, through the kiln's centre).

## 3D files

The same build writes, in `out/apothecary_3d/`: `apothecary.litematic`,
`apothecary.nbt`, `apothecary_viewer.html` (layer slider) and
`apothecary_placement.txt`, in the **plot frame**: X and Z count from the
plot's north-west corner and Y is world Y (walking level Y 93). The item
frames are entities: the placement note lists them to hang by hand.

## Decisions and open questions

- **Oast house, distinct from the tavern**: round against rectangular, a cone
  and a hip against a gable, and rubble with andesite quoins against timber and
  plaster.
- **Flush cone**: the cone springs from the drum's wall top, so the kiln stays
  on the usable 12 x 12.
- **Ladder to the drying floor**: in the 5-wide drum a ladder keeps the
  stillroom's walk round the cauldrons clear.
- **Cleric's corner in the range**: the bed touches the brewing stand; it is
  the only brewing stand in the build, so a villager has one job block to
  claim.
- **Calcite** appears only in the cowl, so there is no plaster look.
- **Eerie touches**: soul lanterns, herbs hung to dry and the purple oculus;
  the glow stays subtle.
