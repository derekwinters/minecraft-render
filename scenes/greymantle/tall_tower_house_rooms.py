"""The ward's tall tower house (plot (2, 2)) furnished: every floor's room round the
switchback stair, drawn world-true from the module exactly as wards/v10_ward.json builds
it (castlekit form crow_stepped with the `fit_out` measurement of
buildings/tall_tower_house.json: castlekit/fitouts.py TALL_SWITCHBACK, placed by
parts.fit_out).

The user approved the plan (Dec 2026): ground floor store, storey 1 hall, storey 2 their
bedroom (ROOMS.md, the wardrobe moved to the east wall), storey 3 personal storage
(ROOMS.md, the back-left double chest moved to the north wall), garret bunks. Furniture
only: walls, windows, door, floors, stair and rails are the shell's.

    python -m blockrender scenes/greymantle/tall_tower_house_rooms.py

Writes out/tall_tower_house_<view>.png:
    rooms_cutaway          from the north-west, the west wall, the west roof slope and the
                           north wall off: every furnished floor
    room_<k>_<floor>       one storey on its own from the north-west (the floor slab up to
                           the ceiling, west and north walls off; storey 3 cut at floor + 1,
                           the garret with the west roof slope off), the pieces labelled
    rooms_plan_<k>_<floor> one plan per floor (cut at floor + 1, storey 3 at the floor),
                           the pieces that show labelled
    rooms_plans            the plans side by side
and runs the furniture check (castlekit.fitouts.check_fit_out) and the stair check with
the furniture in place.

Every block position comes from the data files (style, building spec, fit-out table, ward
file); the constants below only choose what to show.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

import interiors as I                                  # noqa: E402
import tall_tower_house_stair as TS                    # noqa: E402
from blockrender import render, iso, ortho, Style      # noqa: E402
from castlekit import fitouts as FO                    # noqa: E402
from castlekit import handed as H                      # noqa: E402
from castlekit.handed import L                         # noqa: E402  label points mirrored

OUT = 'out/tall_tower_house'
CUT_PITCH = 30              # ESTIMATE (view only): whole-tower cutaway camera pitch
CUT_SCALE = 34              # ESTIMATE (view only): px per block, whole-tower cutaway
ROOM_PITCH = 38             # ESTIMATE (view only): one-storey view pitch, high enough to see in
ROOM_SCALE = 70             # ESTIMATE (view only): px per block, one-storey views
PLAN_SCALE = 100            # ESTIMATE (view only): px per block, every plan the same
PLAN_CUT = 1                # ESTIMATE (view only): storey plans cut at floor + 1, under the
                            # fireplace hoods (floor + 2) so the campfires show
GARRET_CUT = 1              # ESTIMATE (view only): garret plan cut lower, under the roof
STORAGE_CUT = 0             # ESTIMATE (view only): storey 3 plan cut at the floor, under the
                            # turret corbels (floor + 1) over the corner nooks' barrels
ROOM_TOP = 3                # ESTIMATE (view only): one-storey views up to floor + 3 (the ceiling)
STORAGE_TOP = 1             # ESTIMATE (view only): storey 3 view up to floor + 1, under the
                            # turret walls (floor + 2 up) that stand in its corners
GARRET_TOP = 5              # ESTIMATE (view only): the garret view up to the row under the ridge
SIDES = {'rug': 'left', 'chair': 'left', 'chests_front': 'left'}   # ESTIMATE (view only):
                            # label column for pieces whose auto side crosses other leaders
LABEL_SIZE = 22             # ESTIMATE (view only): label font px
ROOM_NAMES = ('Store', 'Hall', "the owner's bedroom", 'Personal storage / wardrobe',
              'Bunks')                        # USER plan (Dec 2026)
NOTE = ('Furniture only: shell, stair and rails unchanged. Pieces and cells from '
        'castlekit/fitouts.py TALL_SWITCHBACK (the user\'s plan; cells ESTIMATE unless ROOMS.md '
        'gives them).')


def floor_title(f, k):
    return f'{TS.FLOOR_NAMES[k]} (+{f.floors[k] - f.g}): {ROOM_NAMES[k]}'


def pieces(fit, k):
    return [pc for pc in fit['pieces'] if pc['floor'] == k and pc['label']]


def stair_label(f, k):
    land = f.landing(k)
    text = 'Stair landing (garret)' if k == len(f.floors) - 1 else 'Stair landing, up and down'
    if k == 0:
        text = 'Stair foot (landing)'
    return L(text, f.c(land[-1], f.floors[k]), 'auto')


def labels(f, fit, k, cut=None, door=True):
    """Labels of floor k's pieces; with cut (a plan cut at floor + cut) only the pieces
    that show in it."""
    F = f.floors[k]
    out = [L(pc['label'], pc['at'], SIDES.get(pc['name'], 'auto')) for pc in pieces(fit, k)
           if cut is None or min(pc['ys']) <= F + cut]
    out.append(stair_label(f, k))
    if k == 0 and door:
        out.append(L('Front door', (f.x0 + 4, f.floors[0] + 1, f.z0 + .5), 'auto'))
    return out


def lift_roof(w, f):
    """View only: TS.lift_west_roof (the roof west of the ridge off) keeping the
    furniture that stands in the garret."""
    out = TS.lift_west_roof(w, f)
    for p in f.fit['blocks']:
        out.blocks[p] = w.blocks[p]
    return out


def rooms_cutaway(w, f, wd, st):
    clip = {'x': (f.x0 + 1, None), 'z': (f.z0 + 1, None)}       # west and north walls off
    lab = [L(floor_title(f, k), (f.x0 + 1, F, f.z0 + 1), 'left')
           for k, F in enumerate(f.floors)]
    pick = {0: 'cask_rack', 1: 'fire', 2: 'bed', 3: 'chests_front', 4: 'bunk_2'}
    for pc in f.fit['pieces']:
        if pick.get(pc['floor']) == pc['name']:
            lab.append(L(pc['label'], pc['at'], 'right'))
    render(H.world(lift_roof(w, f)), iso('front-right', pitch=CUT_PITCH),
           f'{OUT}_rooms_cutaway.png', clip=H.clip(clip), labels=lab, style=st,
           scale=CUT_SCALE, compass=H.rose(wd.rose()),
           title='Tall tower house furnished: every floor, cutaway from the north-west '
                 '(west and north walls and the west roof slope off)', note=NOTE)


def room_views(w, f, wd, st):
    n = len(f.floors) - 1
    out = []
    for k, F in enumerate(f.floors):
        top = F + (GARRET_TOP if k == n else STORAGE_TOP if k == 3 else ROOM_TOP)
        clip = {'x': (f.x0 + 1, f.x1 + 1), 'z': (f.z0 + 1, f.z1 + 1), 'y': (F - 2, top)}
        p = f'{OUT}_room_{k}_{TS.FLOOR_NAMES[k].lower().replace(" ", "")}.png'
        wk = lift_roof(w, f) if k == n else w           # the garret: west slope off
        render(H.world(wk), iso('front-right', pitch=ROOM_PITCH), p, clip=H.clip(clip),
               labels=labels(f, f.fit, k, top - F, door=False), style=st, scale=ROOM_SCALE,
               compass=H.rose(wd.rose()),
               title=f'{floor_title(f, k)}, from the north-west (west and north walls off, '
                     f'cut at floor +{top - F})', note=NOTE)
        out.append(p)
    return out


def plans(w, f, wd, st):
    paths = []
    n = len(f.floors) - 1
    for k, F in enumerate(f.floors):
        cut = GARRET_CUT if k == n else STORAGE_CUT if k == 3 else PLAN_CUT
        m = 1 if k >= n - 1 else 0                              # turrets on the top storeys
        clip = {'x': (f.x0 - m, f.x1 + m), 'z': (f.z0 - m, f.z1 + m), 'y': (F - 2, F + cut)}
        p = f'{OUT}_rooms_plan_{k}_{TS.FLOOR_NAMES[k].lower().replace(" ", "")}.png'
        render(H.world(w), ortho('top'), p, clip=H.clip(clip), ruler=True, grid=True,
               labels=labels(f, f.fit, k, cut), style=st, scale=PLAN_SCALE,
               compass=H.rose(wd.rose()), ruler_hmap=f.wx, ruler_htitle='world X',
               ruler_size=24, ruler_vmap=f.wz, ruler_vtitle='world Z',
               title=f'Plan: {floor_title(f, k)} (cut at floor +{cut}), north at the bottom')
        paths.append((p, floor_title(f, k)))
    return paths


def check(w, f):
    lines = FO.check_fit_out(w, f.fit, f.st)
    print('\n'.join(['Fit-out check, tall tower house in the ward:'] + lines))
    if lines[-1] != 'RESULT: PASS':
        raise AssertionError('fit-out check failed')
    st = f.st
    res = I.check_stair(w, st['path'], st['floors'], st['floors'], st['interior'], st['solid'],
                        'tall tower house in the ward, furnished', flat_turns=True)
    print(res[0])
    print(res[-1])


def main():
    os.makedirs('out', exist_ok=True)
    wd, w, info = TS.build()
    f = TS.Frame(wd, info)
    f.fit = info['fit_out']
    check(w, f)
    st = Style(label_size=LABEL_SIZE, label_gap=12)
    rooms_cutaway(w, f, wd, st)
    room_views(w, f, wd, st)
    paths = plans(w, f, wd, st)
    TS.sheet(paths, 'Tall tower house: the furnished rooms on every floor (north at the bottom)',
             f'{OUT}_rooms_plans.png')


if __name__ == '__main__':
    main()
