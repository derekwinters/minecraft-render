"""Järngård ward 1 as a whole: the settled layout (greymantle wards/v10_ward.json) built by
the layered tooling, with every greymantle plot module in place.

    python -m blockrender scenes/jarngard/ward1_scene.py

    out/ward_iso_gate.png      the whole ward from outside the gate (north-west)
    out/ward_iso_back.png      the whole ward from the back (south-east): food farm, farmhouse
    out/ward_plan.png          top view, north (gate) at the bottom, east on the left

The modules on their plots (kitchen, tall tower house, gate court, farmhouse close-ups and
the ring) are the greymantle style's: scenes/greymantle/ward_scene.py, whose
set_food_farm() and label helpers this scene reuses. The food farm placement in the ward
file is still a staked placeholder, so set_food_farm() drops it and sets food_farm.py's own
build on its three plots. Every number comes from the data files; the constants here only
say what to show.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GREY = os.path.join(os.path.dirname(HERE), 'greymantle')   # the greymantle style: kits and data
sys.path.insert(0, GREY)
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

from blockrender import render, iso, ortho, Style      # noqa: E402
from castlekit import Ward                             # noqa: E402
from castlekit import handed as H                      # noqa: E402
from castlekit.handed import L                         # noqa: E402  label points mirrored
from ward_scene import set_food_farm, centre, top, plots, _box   # noqa: E402  greymantle helpers

OUT = 'out'
WARD = 'v10_ward'
LABEL_SIZE = 26             # ESTIMATE (view only): label font px
ISO_SCALE = 14              # ESTIMATE (view only): px per block, whole-ward iso views
PLAN_SCALE = 18             # ESTIMATE (view only): px per block, plan
STABLE_RIDGE_AT = 0.05      # ESTIMATE (view only): the stable label's point this far along its ridge,
                            # clear of the north-west corner tower's railed head in the gate view


def main():
    os.makedirs(OUT, exist_ok=True)
    wd = Ward(WARD)
    w, own, infos, blds = wd.build(pads=True, curtain=True)
    set_food_farm(wd, w, own)
    st = Style(label_size=LABEL_SIZE, label_gap=12)
    rose = H.rose(wd.rose())        # every view is drawn world-true: see castlekit/handed.py
    tw = H.world(w)
    g = wd.g
    note = f'{wd.summary()}; {len(w.blocks)} blocks'
    free = tuple(p['id'] for p in wd.data['buildings'] if p['spec'] == 'open_plot')   # free plots

    def title(bid):
        if bid == 'food_farm':                           # the spec's title still says placeholder
            return 'Food farm (16 crops)'
        if bid == 'court':
            return 'Gate court + fountain'
        if bid in free:
            return 'Free plot'
        return blds[bid].data.get('title', bid) if bid in blds else bid

    def at(bid):
        """Label point from the gate side: the form's own label anchor (front face)."""
        return infos[bid]['at']

    def mid(bid, up=0.5):
        """Label point from any side: middle of the footprint, `up` of the way up the building."""
        return centre(_box(own[bid]), g + up * (top(own, bid) - g))

    # -------------------------------------------------- whole ward from the gate side
    fx0, fx1, fz0, fz1 = infos['court']['fountain']                     # court frame -> ward
    fountain_pt = wd.module_point('court', (fx0 + fx1 + 1) / 2, 1.0, (fz0 + fz1 + 1) / 2)
    kx0, kx1, kz0, kz1 = _box(own['kitchen'])
    kitchen_roof = (kx0 + 1.5, (g + top(own, 'kitchen')) / 2, (kz0 + kz1 + 1) / 2)  # its door side hides behind the tower
    sb, sl = infos['stable']['local']['box'], infos['stable']['local']
    stable_roof = wd.module_point('stable', sb[0] + STABLE_RIDGE_AT * (sb[1] - sb[0] + 1),
                                  sl['ridge'] - 0.5, (sb[2] + sb[3] + 1) / 2)   # its ridge: the walls hide the rest
    gate = [
        L(f'Stable range in the NW corner + paddock, plots {plots(wd, "stable")}', stable_roof, 'right'),
        L(f'Animal pens, plots {plots(wd, "animal_farm")}', centre(wd.plot_box(0, 1), g + 1), 'right'),
        L(f'Enchanting bell tower, plot {plots(wd, "enchant")}', at('enchant'), 'right'),
        L(f'Kitchen house, plot {plots(wd, "kitchen")}', kitchen_roof, 'right'),
        L('Gatehouse (twin towers)', infos['gatehouse']['at'], 'left'),
        L(f'Stonemason over the golem vault, NE corner plot {plots(wd, "stonemason")}', mid('stonemason', 0.9), 'left'),   # its door faces the curtain
        L(f'Tall tower house, plot {plots(wd, "tall")}', at('tall'), 'left'),
        L(f'Gate court + fountain (behind the gatehouse), plot {plots(wd, "court")}', fountain_pt, 'left'),
        L(f'Lava house, plot {plots(wd, "lava_house")}', at('lava_house'), 'left'),
        L(f'Farmhouse cottage, plot {plots(wd, "farmhouse")}', at('farmhouse'), 'left'),
    ] + [L(f'Free plot {plots(wd, b)}', centre(wd.module_box(b), g), 'left') for b in free]
    under = {'y': (g - 2, None)}       # the storage cellars and vaults under the plots are not shown
    note += '; cellars and vaults under the plots not shown'
    wl = wd.world()                                 # seed and gate position (ward file, USER)
    note += (f'\nWorld seed {wl["seed"]}; gate at X {wl["gate_point"][0]}, Y {wl["gate_point"][1]}, '
             f'Z {wl["gate_point"][2]}')
    render(tw, iso('front-right'), f'{OUT}/ward_iso_gate.png', labels=gate, clip=under,
           title='Järngård ward 1: the whole ward from outside the gate', note=note,
           scale=ISO_SCALE, style=st, compass=rose)

    # -------------------------------------------------- whole ward from the back
    # From the south-east the gate side of the ward is on the right of the picture and the
    # west side on the left, so the labels go to the side their building is on.
    back = [
        L('Gatehouse', mid('gatehouse'), 'right'),
        L('Stonemason', mid('stonemason', 0.9), 'right'),
        L('Tall tower house', mid('tall'), 'right'),
        L('Lava house: heat-vent stack on the curtain side', mid('lava_house', 0.6), 'right'),
        L('Farmhouse cottage (storage cellar under the plot)', mid('farmhouse', 0.7), 'right'),
        L('Enchanting bell tower', mid('enchant'), 'left'),
        L('Animal pens: chickens, sheep, cows', mid('animal_farm'), 'left'),
        L('Kitchen house and yard', mid('kitchen'), 'left'),
        L(f'Food farm (16 crops), plots {plots(wd, "food_farm")}', mid('food_farm'), 'left'),
    ] + [L(f'Free plot {plots(wd, b)}', centre(wd.module_box(b), g), 'right') for b in free]
    render(tw, iso('back-left'), f'{OUT}/ward_iso_back.png', labels=back, clip=under,
           title='Järngård ward 1: the whole ward from the back (south-east)', note=note,
           scale=ISO_SCALE, style=st, compass=rose)

    # -------------------------------------------------- plan in the plan orientation used for these plans
    # North (gate) at the bottom, east on the left, as ward_plan_top.py: the world-true
    # top view with the front (-z) at the bottom.
    plan_ids_r = ('stable', 'animal_farm', 'enchant', 'kitchen')
    plan_ids_l = ('court', 'stonemason', 'lava_house', 'tall', 'farmhouse', 'food_farm') + free
    plan = ([L(f'{title(b)} {plots(wd, b)}', centre(wd.module_box(b), g), 'right') for b in plan_ids_r]
            + [L(f'{title(b)} {plots(wd, b)}', centre(wd.module_box(b), g), 'left') for b in plan_ids_l])
    render(tw, ortho('top'), f'{OUT}/ward_plan.png', labels=plan,
           title='Järngård ward 1: top view (north / gate at the bottom, east on the left)', note=note,
           scale=PLAN_SCALE, style=st, compass=rose)


if __name__ == '__main__':
    main()
