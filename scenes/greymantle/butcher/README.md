# Butcher

A design proposal in the `greymantle` style: a standalone build, not part of
the castle ward, on **one 16 x 16 plot** (one chunk), the job site of a butcher
villager, whose workstation is the **smoker**:

- the **shop** at the front-west: a stone-brick house 7 x 7 whose
  deepslate-tile gable faces the street. Open shop slits over a dark-oak
  lintel under a tiled pentice, a stall with meat on chains and raw meat in an
  item frame in front, a hanging sign, and a dark-oak hoist beam out of the
  gable with a side of meat on its chain. Inside: the cutting bench with meat
  hung over it, chopping blocks with a cleaver in each, and tools on the wall;
- the **loft** over the shop: the butcher's bed (the only bed), chests and a
  barrel;
- the **cold store**, a cellar under the shop reached by a stair of 3 treads
  along the west wall, railed, with two barrels against its back wall: a wall of packed ice, blue ice under two sides of meat on chains,
  barrels and chests, a soul lantern;
- the **smokehouse** at the front-east: a taller rubble-stone room 5 x 7 under
  a hipped tile roof, with the fed smoker, a campfire on hay in a hearth under
  a hood in the east wall, its flue rising in a deep chimney breast with a
  deepslate-brick band at the top, and dark-oak curing racks hung with meat;
- the walled **back yard** with a spruce gate onto the back lane: a woodpile,
  a chopping block, hay, a stone water trough on a stone-brick base, a dirt
  path from the gate and a lantern.

It is written in Mason: `butcher.mason.yaml` is the source (its notes give each
size and where it comes from) and `butcher.mason.toml` names its pictures, the
cuts and the 3D files' frame. It keeps to the plot rules (USER): everything
above grade sits on the plot's **usable 12 x 12** inside the 2-block gravel
lane border, walking level Y 93, door to the north (-z). Apart from the plot
rules, every size is an estimate.

```
python -m blockrender.mason build scenes/greymantle/butcher/butcher.mason.yaml
```

**Site**: the butcher is not on the ward map. If it is to be placed, the free
plot **(2, 1)**, chunk **167,-13**, is the candidate; the 3D files are in the
plot frame until a site is chosen.

## Renders

The build writes, in `out/`:

- `butcher_iso_front` and `butcher_iso_rear`;
- `butcher_vs_apothecary`: the butcher's plot beside the apothecary's at the
  same scale;
- `butcher_front`, the elevation;
- the plans: `butcher_plan_ground`, `butcher_plan_loft` and
  `butcher_plan_cellar`;
- the cutaways: `butcher_cutaway_shop`, `butcher_cutaway_smokehouse`,
  `butcher_cutaway_loft` and `butcher_cutaway_cellar`;
- the sections: `butcher_section` (z 7, through the cellar stair, the shop, the
  loft and the smokehouse) and `butcher_section_smoker` (x 9, through the
  smoker's hopper feed).

## 3D files

The same build writes, in `out/butcher_3d/`: `butcher.litematic`,
`butcher.nbt`, `butcher_viewer.html` (layer slider) and
`butcher_placement.txt`, in the **plot frame**: X and Z count from the plot's
north-west corner and Y is world Y. They hold 972 blocks, the building, its
yard and the lane. The cold store's floor is the lowest
block, so the paste corner is plot corner X, Y 88, plot corner Z. The item
frames are entities: the placement note lists them to hang by hand.

## Decisions and open questions

- **Shop and smokehouse as two masses**: a front-gabled shop beside a
  taller-walled hipped smokehouse with a tall stack, so it reads apart from the
  tavern (gable along the street, jettied timber storey) and the apothecary
  (round kiln, low hip).
- **The smoker is the only job block**: no cauldron, composter, grindstone or
  lectern; the trough is plain water in stone. Barrels are kept for storage in
  the cold store.
- **Hanging meat**: Minecraft has no hanging-meat block, so a side of meat is a
  nether wart block on a chain, with raw meat and chicken in item frames.
- **Hearth smoke**: the campfire sits on a hay bale, so in game its smoke
  climbs the flue.
- **Cold store from the shop**: the cellar stair is inside, along the west
  wall behind a railing, which leaves the yard free.
- **Colourway**: light (polished-diorite band); the deepslate-brick accent is
  used only where soot would be.
