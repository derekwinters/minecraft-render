"""Gatehouse renders from the layered tooling: style + building spec + ward
file + parts (castlekit), not kit.gatehouse. Same blocks as the kit build
(check_identity.py --building gatehouse proves it), plus the other gate
forms (plain arch, barbican) on the same plot to show the gate forms swap
behind one contract.

    python -m blockrender scenes/modular-castle/gatehouse_spec.py

    out/gatehouse_spec_iso.png              twin-tower gatehouse, field side (spec form)
    out/gatehouse_spec_iso_ward.png         the same, ward side
    out/gatehouse_spec_front.png            front elevation with world rulers
    out/gatehouse_spec_plain_arch_iso.png   plain-arch gate form, same opening
    out/gatehouse_spec_barbican_iso.png     barbican gate form (new design), same opening
    out/gatehouse_spec_barbican_iso_ward.png  the barbican from the ward side (killing
                                            ground, side-wall walk, inner arch)

Every number comes from the data files: styles/<style>.json,
buildings/gatehouse.json, wards/v10_ward.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

from blockrender import render, iso, ortho, L, Style   # noqa: E402
from castlekit import Ward                             # noqa: E402

OUT = 'out'
WARD = 'v10_ward'           # project file (wards/v10_ward.json)
BUILDING = 'gatehouse'      # placement id in the ward file
SWAP_FORMS = ('plain_arch', 'barbican')   # other gate forms drawn for comparison
STUB = 6                    # ESTIMATE (view only): curtain stub blocks either side
LABEL_SIZE = 30             # ESTIMATE (view only): label font px
ISO_SCALE = 34              # ESTIMATE (view only): px per block in the iso views
FRONT_SCALE = 60            # ESTIMATE (view only): px per block in the elevation
WARD_SIDE = ('Killing ground', 'Walk on the side walls', 'Inner arch')  # accents seen only
                                                                       # from the ward side


def ward_side(t):
    return t.startswith(WARD_SIDE)


def labels(wd, info, b, front_only=False):
    R = b.roles
    X = lambda x: wd.xz(x, 0)[0]                    # noqa: E731  world X of design column x
    Z = lambda z: wd.xz(0, z)[1]                    # noqa: E731
    Y = lambda y: y + wd.dy()                       # noqa: E731
    fp, ps = info['footprint'], info['passage']
    labs = [L(R.text(t), pt, side) for t, pt, side in info['accents']
            if not (front_only and 'roof' in t.lower()) and not ward_side(t)]
    labs += [
        L(f'Passage {info["opening"][0]} wide x {info["opening"][1]} high: X {X(ps[0])}..{X(ps[1])}',
          (ps[1] + 0.5, wd.g + 1, ps[2]), 'right'),
        L(f'Foundation pad ({R("base")}), top at Y {Y(wd.g - 1)}',
          (fp[0] + 2, wd.g - 0.5, fp[2]), 'left'),
        L(f'Curtain stub (context), field face Z {Z(wd.ring[2])}',
          (fp[1] + STUB - 0.5, info['walk_y'] + 1.5, wd.ring[2] + 0.5), 'right'),
    ]
    return labs


def main():
    os.makedirs(OUT, exist_ok=True)
    wd = Ward(WARD)
    st = Style(label_size=LABEL_SIZE, label_gap=14)
    rose = wd.rose()
    w, own, infos, blds = wd.build(ids=[BUILDING], stubs=STUB)
    info, b = infos[BUILDING], blds[BUILDING]
    title = b.data.get('title', BUILDING)
    sub = f'{wd.summary()}; {len(own[BUILDING])} blocks'
    render(w, iso('front-left', yaw=30), f'{OUT}/gatehouse_spec_iso.png',
           labels=labels(wd, info, b), title=f'{title}: form {b.form_name}, style {wd.style.name} ({b.roles.colourway} colourway)',
           note=sub, scale=ISO_SCALE, style=st, compass=rose)
    render(w, iso('back-right'), f'{OUT}/gatehouse_spec_iso_ward.png',
           title=f'{title}: ward side', note=sub, scale=ISO_SCALE, style=st, compass=rose)
    render(w, ortho('front'), f'{OUT}/gatehouse_spec_front.png',
           labels=[L(l.text, l.at, 'right') for l in labels(wd, info, b, front_only=True)],
           title=f'{title}: front elevation (field side)', note=sub, scale=FRONT_SCALE,
           style=st, compass=rose, ruler=True,
           ruler_hmap=lambda x: wd.xz(x, 0)[0], ruler_vmap=lambda y: y + wd.dy(),
           ruler_hfmt=lambda v: str(wd.xz(v, 0)[0]) if wd.xz(v, 0)[0] % 5 == 0 else '',
           ruler_htitle='X (world)', ruler_vtitle='Y (world)')
    for form in SWAP_FORMS:
        w2, own2, infos2, blds2 = wd.build(ids=[BUILDING], forms={BUILDING: form}, stubs=STUB)
        render(w2, iso('front-left', yaw=30), f'{OUT}/gatehouse_spec_{form}_iso.png',
               labels=labels(wd, infos2[BUILDING], blds2[BUILDING]),
               title=f'Gate form swapped to {form}: same spec, same opening, style '
                     f'{wd.style.name}',
               note=f'{wd.summary()}; {len(own2[BUILDING])} blocks', scale=ISO_SCALE, style=st,
               compass=rose)
        back = [L(blds2[BUILDING].roles.text(t), pt, 'left' if side == 'right' else 'right')
                for t, pt, side in infos2[BUILDING]['accents'] if ward_side(t)]
        if back:
            render(w2, iso('back-right'), f'{OUT}/gatehouse_spec_{form}_iso_ward.png',
                   labels=back, title=f'Gate form {form}: ward side',
                   note=f'{wd.summary()}; {len(own2[BUILDING])} blocks', scale=ISO_SCALE,
                   style=st, compass=rose)

if __name__ == '__main__':
    main()
