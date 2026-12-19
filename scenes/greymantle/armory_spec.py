"""Armory and smithy renders from the layered tooling (style + buildings/armory.json +
ward file + castlekit parts): isometric, plan, elevation, interior cutaway and a
section through the lava pot, for each wall variant (plain, textured).

    python -m blockrender scenes/greymantle/armory_spec.py

    out/armory_<variant>_iso_ward.png     from the ward side: door, yard, roof
    out/armory_<variant>_iso_field.png    from the field side: chimney, back wall (no curtain)
    out/armory_<variant>_plan.png         plan with the roof and tie beams off
    out/armory_<variant>_elevation.png    south elevation (door side) with world rulers
    out/armory_<variant>_cutaway.png      interior: forge, work floor, racks (roof, front and east wall off)
    out/armory_<variant>_section.png      section through a lava pot: cauldron, dripstone, root, source
    out/armory_<variant>_context.png      the plot in the ward beside the curtain and the gate court

The armory is not placed in ward 1 for now (Dec 2026: the stonemason took the front-east
corner plot (3, 0)); armory_export.design_ward() shows it on that last proposed spot.

Every number comes from the data files; the constants here only say what to show.
The form's own-frame points go through Ward.module_point / module_pos, so the
ward placement's mirror (the curtain on the armory's east side) is followed.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

from blockrender import render, iso, ortho, L, Style   # noqa: E402
import armory_export as A                              # noqa: E402

OUT = 'out'
VARIANTS = ('plain', 'textured')
LABEL_SIZE = 28             # ESTIMATE (view only): label font px
ISO_SCALE = 44              # ESTIMATE (view only): px per block, isometric views
CUT_SCALE = 62              # ESTIMATE (view only): px per block, cutaway / plan / section
ELEV_SCALE = 70             # ESTIMATE (view only): px per block, elevation
CONTEXT_SCALE = 30          # ESTIMATE (view only): px per block, context view
YAW = 35                    # ESTIMATE (view only): turn toward the front face


def main():
    os.makedirs(OUT, exist_ok=True)
    wd = A.design_ward()                            # not placed in ward 1: its last proposed spot
    st = Style(label_size=LABEL_SIZE, label_gap=14)
    rose = wd.rose()
    gx, _, gz, _ = wd.module_box(A.BID)
    g = wd.g
    Y = lambda y: y + wd.dy()                       # noqa: E731  world Y of a design y
    for variant in VARIANTS:
        w, mine, ctx, info, b = A.build(wd, variant)
        f = info['local']
        P = lambda x, y, z: wd.module_point(A.BID, x, y, z)  # noqa: E731  own frame -> ward frame
        WX = lambda x: wd.module_pos(A.BID, x, 0, 0)[0]       # noqa: E731  own-frame block x -> ward x
        acc = {t: (t, pt, side) for t, pt, side in info['accents']}
        lab = lambda key, side=None: L(*(lambda t, pt, s: (t, pt, side or s))(*acc[key]))   # noqa: E731
        alone = A.sub(w, mine)
        title = f'Armory and smithy, {variant} walls'
        spot = '' if wd.armory_placed else ' (last proposed spot; not placed in ward 1 for now)'
        note = (f'{wd.summary()}; plot {tuple(wd.placements[A.BID]["plots"][0])}{spot}, '
                f'{len(mine)} blocks with the pad layer; style {wd.style.name}')
        bx0, bx1, bz0, bz1 = f['box']
        ix0, ix1, iz0, iz1 = f['interior']
        hz = f['hearth_row']
        wt = f['wall_top']
        furnace_side = 'east' if WX(ix0) > WX(ix1) else 'west'   # the own frame's -x wall
        # ---- ward side
        render(alone, iso('back-right', yaw=YAW), f'{OUT}/armory_{variant}_iso_ward.png',
               labels=[lab('Double door onto the yard', 'left'),
                       lab('Deepslate-tile gable roof', 'right'),
                       lab('Chimney stack', 'right'),
                       lab('Yard: trough, armour rack, logs', 'right'),
                       L(f'Walls: weathered stone bricks on a cobblestone base, to Y {Y(g + wt)}',
                         P(bx0 + 2.5, 4.2, bz1 + 1.0), 'left'),
                       L(f'Ridge Y {Y(g + f["ridge"])}, walking level Y {wd.world()["walk_y"]}',
                         P(bx0 + 4.5, f['ridge'] + 0.5, (bz0 + bz1) // 2 + 0.5), 'left')],
               title=f'{title}: ward side (door and yard)', note=note, scale=ISO_SCALE,
               style=st, compass=rose)
        # ---- field side (no curtain, so the chimney wall shows)
        render(alone, iso('front-left', yaw=YAW), f'{OUT}/armory_{variant}_iso_field.png',
               labels=[L('Forge chimney on the curtain side', P(bx0 + 4.5, f['stack_top'], bz0 + 1.5), 'right'),
                       L('Back wall against the curtain', P(bx0 + 2.0, 3.0, bz0), 'left'),
                       L('Lane (gravel) in the plot border', P((bx0 + bx1) / 2, 0, f['yard'][3] + 1.5), 'left')],
               title=f'{title}: field side (curtain left out)', note=note, scale=ISO_SCALE,
               style=st, compass=rose)
        # ---- plan, roof and beams off
        render(alone, ortho('top'), f'{OUT}/armory_{variant}_plan.png',
               clip={'y': (None, g + wt - 1)},
               labels=[L('Forge hood over the hearth row', P(ix0 + 1.5, 3.2, hz + 1.5), 'right'),
                       L('Flue: two campfires', P(f['flue'][0][0] + 0.5, 0.3, hz + 0.5), 'left'),
                       lab('Anvils on the work floor', 'right'),
                       lab('Water quench cauldron', 'right'),
                       lab('Smithing tables', 'left'),
                       L('Double door', P(f['door'][0] + 1.0, 0.5, bz1 + 0.5), 'left'),
                       L('Water trough', P(f['yard'][1] - 2.0, 0.5, f['yard'][3] + 0.5), 'right')],
               title=f'{title}: plan (roof and tie beams off)', note=note, scale=CUT_SCALE,
               style=st, compass=rose)
        # ---- elevation from the door side
        render(alone, ortho('back'), f'{OUT}/armory_{variant}_elevation.png',
               labels=[lab('Double door onto the yard', 'right'),
                       lab('Deepslate-tile gable roof', 'right'),
                       L('Chimney stack (behind the ridge)', P(bx0 + 4.5, f['stack_top'] - 0.5, bz0 + 1.5), 'right'),
                       lab('Yard: trough, armour rack, logs', 'left')],
               title=f'{title}: south elevation (door side)', note=note, scale=ELEV_SCALE, style=st,
               compass=rose, ruler=True, ruler_hmap=lambda x: wd.xz(x, 0)[0],
               ruler_vmap=lambda y: y + wd.dy(),
               ruler_hfmt=lambda v: str(wd.xz(v, 0)[0]) if wd.xz(v, 0)[0] % 5 == 0 else '',
               ruler_htitle='X (world)', ruler_vtitle='Y (world)')
        # ---- interior cutaway: roof, tie beams, front and east wall off
        render(alone, iso('back-right', yaw=YAW), f'{OUT}/armory_{variant}_cutaway.png',
               clip={'y': (None, g + wt - 1), 'x': (None, max(WX(ix0), WX(ix1))), 'z': (None, gz + bz1 - 1)},
               labels=[lab('Forge hood: blast furnaces, campfires under the flue', 'left'),
                       lab('Lava pot (source module, closed in the hood)', 'left'),
                       lab('Anvils on the work floor', 'right'),
                       lab('Water quench cauldron', 'left'),
                       lab('Weapon rack: item frames', 'left'),
                       lab('Smithing tables', 'right'),
                       lab('Grindstone', 'right'),
                       lab('Chests and barrels', 'right'),
                       L(f'Furnaces ({furnace_side} wall)', P(ix0 + 0.5, 1.0, 6.5), 'left')],
               title=f'{title}: interior cutaway', note=note + ' (roof, front wall and east wall off)',
               scale=CUT_SCALE, style=st, compass=rose)
        # ---- section through the first lava pot, looking from the west
        px = f['lava_pots'][0][0]
        render(alone, ortho('left'), f'{OUT}/armory_{variant}_section.png',
               clip={'x': (WX(px), WX(px))},
               labels=[L(f'Lava source Y {Y(g + 3)}, sealed in stone', P(px + 0.5, 3.5, hz + 0.5), 'right'),
                       L(f'Dripstone block root Y {Y(g + 2)}', P(px + 0.5, 2.5, hz + 0.5), 'right'),
                       L(f'Pointed dripstone Y {Y(g + 1)}', P(px + 0.5, 1.5, hz + 0.5), 'right'),
                       L(f'Lava cauldron Y {Y(g)} (fills from the drip)', P(px + 0.5, 0.5, hz + 0.5), 'right'),
                       L('Forge hood, 2 deep', P(px + 0.5, 4.5, hz + 1.5), 'right'),
                       L('Water quench cauldron', P(px + 0.5, 0.5, 6.5), 'left'),
                       L('Open rafters under the tile roof', P(px + 0.5, 7.0, 7.5), 'left')],
               title=f'{title}: section through the lava pot (X {wd.xz(WX(px), 0)[0]})',
               note=note, scale=CUT_SCALE, style=st, compass=rose)
        # ---- context in the ward
        ctxw = A.sub(w, mine | ctx)
        render(ctxw, iso('back-right', yaw=YAW), f'{OUT}/armory_{variant}_context.png',
               labels=[L(f'Armory and smithy (plot {tuple(wd.placements[A.BID]["plots"][0])}'
                         + (')' if wd.armory_placed else ', last proposed spot: not placed)'), P(7.5, f['ridge'], 7.5), 'right'),
                       L('Curtain wall, east run', (wd.ring[1] - 1.5, g + 3.5, gz + 10.5), 'left'),
                       L('NE corner tower', (wd.ring[1] - 3.5, g + 9.5, wd.ring[2] + 3.5), 'left')],
               title=f'{title}: beside the curtain wall', note=note, scale=CONTEXT_SCALE,
               style=st, compass=rose)


if __name__ == '__main__':
    main()
