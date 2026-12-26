# Mason: the greymantle inventory

Which greymantle modules Mason can write today, and what each still
needs. One row per module in `scenes/greymantle/style.toml`. "Can
Mason say it?" is about the basic form only (the shell, roof, doors,
windows, chimney), not decor or rooms:

- **yes**: every part of the form has a Mason word; what differs is decor.
- **nearly**: one or two missing words away.
- **no**: needs a kind of build Mason doesn't have yet.

The words Mason has are in the [reference](mason.md#words). Issue
numbers are the open GitHub issues for a gap.

## Modules

| Module | Its form | Mason? | Missing |
|---|---|---|---|
| Farmhouse cottage | 8 x 6, a half storey with dormers, porch on posts, inside chimney | yes (done: `cottage.mason`) | decor: battens #164, girt #165, shutters #167, sills #168, cap #169, whole-plot cellar #170 |
| Tavern | 10 x 8 stone storey, plaster storey jettied over the front, gable, chimney with hearth, cellar | yes (done: `tavern.mason`, #136) | band #165, timber frame #164 |
| Armory | one-storey stone hall, gable along x, double door, forge chimney | yes (done: `armory.mason`) | forge stack on the wall (Mason's from the ground), flush eaves, window row and spacing, forge hood, buttresses (textured variant) |
| Lava house | two-storey hall, hipped roof, heat-vent stack | nearly | its 2-wide stack a block in from the back wall (Mason's breast stands against it); a flush hip roof; viewing holes in the floor |
| Kitchen house | one storey and loft, steep gable, front and back doors, chimney breast in the gable | yes (done: `kitchen_house.mason`) | loft floor 2 thick, flush eaves, a pair beside single windows, door surrounds and sills, chimney cap #169 |
| Stonemason | 12 x 12 workshop, steep gable, 2-wide door, over a vault under the whole plot | nearly | whole-plot cellar #170, band #165 |
| Logging hut | 9 x 9 stone hut, gable, basement, covered log yard at the side | nearly | patio at a side, whole-plot cellar #170 |
| Butcher | 7 x 7 front-gabled shop with loft and cellar, taller hipped smokehouse beside | nearly | two buildings on a site, pentice over a window, yard #171 |
| Nether portal hall | 9 x 6 hall crossed by a taller 7 x 5 bay | nearly | a taller cross wing, buttresses, band #165 |
| Watch tower | 7 x 7 stone tower 31 tall, corbelled lookout, roof on posts, walled yard | nearly | top storey stepping out all round, crenellations, roof on posts, yard #171 |
| Stable | 12 x 5 range, open timber front, low gable, loft; paddock | nearly | open wall on posts, yard #171 |
| Tall tower house | four storeys, crow-stepped gables, corner turrets | nearly | crow steps, turrets at several corners #185 |
| Bank (small) | tall square block, four 3 x 3 corner towers, two-column portico | nearly | towers at several corners, portico #155, band #165 |
| Bank (large) | long block, four 5 x 5 corner towers, colonnade, attic | no | towers at several corners, colonnade, buttresses, set-back attic |
| Ward keep | 24 x 24 base in three set-back tiers, Gothic windows, spire | no | set-back tiers, spire on an even width |
| Barracks | stepped crenellated block on a battered base, outside stairs | no | set-back tiers, crenellations, battered base, outside stairs |
| Apothecary | round stone kiln under a cone, joined to a hipped shop range | no | round plan, two buildings on a site |
| Enchanting tower | 11 x 11 octagon, bell spire | no | round plan, winding stairs |
| Windmill | octagon base and tower, cap, sails | no | round plan, set-back tiers, sails |
| Lighthouse | round tower 38 tall, spiral stair, lantern, keeper's cottage | no | round plan, winding stairs, two buildings on a site |
| Apiary | open timber shed over hives, lean-to shed, fenced yard | no | open building on posts, two buildings, yard #171 |
| Animal pens | fenced pens with airlock gates, raised coop | no | yard #171, open building on posts |
| Gatehouse | twin towers flanking a gate passage in the curtain | no | gate passage, a wall run, crenellations |
| Curtain wall | 4-thick wall round the ward, corner and seam towers | no | a wall run, crenellations, buttresses |
| Mini gate | passage through the curtain | no | gate passage, a wall run |
| Gate court | paved court with a fountain and stores | no | yard #171 |
| Food farm | sixteen crop plots in a strip | no | yard #171 (crops) |
| Cliff dock | four slips at a cliff's foot, a stair cut in the face, a boathouse with a hoist on top | no | ground that isn't flat (a cliff, water), two buildings on a site |
| Stone arch bridge | 5-wide deck on 20-block arched bays | no | a bridge |
| Timber bridge | covered bridge on stone piers | no | a bridge, open building on posts |
| Path | 5-wide path network with posts | no | yard #171 (paths) |

**4 yes, 9 nearly, 18 no** (31 modules).

## Missing words, most needed first

| Missing | Modules | Issue |
|---|---|---|
| A yard: fences, paths, paving, crops | 8 (butcher, watch tower, stable, apiary, animal pens, gate court, food farm, path) | #171 |
| Two buildings on one site | 6 (butcher, apothecary, lighthouse, apiary, watch tower's shed, cliff dock) | none |
| Round or octagonal plan | 4 (apothecary, enchanting tower, windmill, lighthouse) | none |
| A band round the walls | 4 (tavern, stonemason, nether portal, bank small) | #165 |
| Set-back tiers | 4 (ward keep, barracks, windmill, bank large's attic) | none |
| Crenellations | 4 (watch tower, barracks, gatehouse, curtain) | none |
| Buttresses | 4 (armory textured, nether portal, bank large, curtain) | none |
| Open building or wall on posts | 4 (stable, apiary, animal pens, timber bridge) | none |
| Towers at several corners | 3 (tall tower house, bank small, bank large) | #185 (corbelled turrets) |
| A roof with no eaves (flush with the walls) | 3 (armory, kitchen house, lava house) | none |
| Whole-plot cellar | 3 (stonemason, logging hut, cottage) | #170 |
| A wall run and a gate passage | 3 (gatehouse, curtain, mini gate) | none |
| Winding stairs | 2 (enchanting tower, lighthouse) | none |
| A bridge | 2 (stone arch, timber) | none |

The rest are one module each: a taller cross wing (nether portal), a
patio at a side (logging hut), crow-stepped gables (tall tower house),
a portico (bank small, #155), a pentice (butcher), ground that isn't flat (cliff dock), sails
(windmill).

## Next to move

Done: the cottage, the **tavern**, the **armory** and the **kitchen
house**, each a `.mason` file beside its Python module; what each still
lacks is in its "Toward greymantle" section of the [reference](mason.md).

Next, the **lava house**: a stack a block in from its wall (or a breast,
as near as Mason comes), a flush hip roof and its viewing holes. The
**stonemason** needs the band (#165) and a whole-plot cellar (#170).
