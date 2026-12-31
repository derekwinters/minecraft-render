"""Gatehouse renders: ward 1's gatehouse as the ward stamps it from Mason
(gatehouse.mason.yaml, at the placement's "mason_at" in wards/v10_ward.json),
with a stub of curtain either side, and the plain-arch form on the same plot
and opening (gatehouse_plain_arch.mason.yaml, the placement's "mason_forms").
This scene only draws: the blocks are the Mason files'.

    python -m blockrender scenes/greymantle/gatehouse_spec.py

    out/gatehouse_spec_iso.png              twin-tower gatehouse, field side
    out/gatehouse_spec_iso_ward.png         the same, ward side
    out/gatehouse_spec_front.png            front elevation with world rulers
    out/gatehouse_spec_plain_arch_iso.png   plain-arch form, same opening
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

from blockrender import render, iso, ortho, L, Style   # noqa: E402
from castlekit import Ward                             # noqa: E402
from blockrender.mason.load import load                # noqa: E402

OUT = 'out'
WARD = 'v10_ward'           # project file (wards/v10_ward.json)
BUILDING = 'gatehouse'      # placement id in the ward file
SWAP_FORMS = ('plain_arch',)   # other gate forms drawn on the same plot (the barbican is not shown)
STUB = 6                    # ESTIMATE (view only): curtain stub blocks either side
LABEL_SIZE = 30             # ESTIMATE (view only): label font px
ISO_SCALE = 34              # ESTIMATE (view only): px per block in the iso views
FRONT_SCALE = 60            # ESTIMATE (view only): px per block in the elevation


def parts(info):
    """The labels of the Mason gatehouse's (or plain arch's) parts, in the ward's frame."""
    m = load(info['mason'])
    p = m.passage
    ax0, ax1, z0, _ = info['passage']
    ah = info['opening'][1]
    xc = (ax0 + ax1 + 1) / 2
    labs = [L(f'Arch voussoirs ({p.voussoirs.replace("_", " ")})', (ax0 - 0.5, WD.g + ah + 0.5, z0), 'right'),
            L('Keystones (chiseled, a pair)' if p.wide % 2 == 0 else 'Keystone (chiseled)',
              (xc, WD.g + ah + 0.5, z0), 'right'),
            L(f'Springers ({p.springers.replace("_", " ").replace("bricks", "brick")} stairs)', (ax1 + 0.5, WD.g + ah - 0.4, z0), 'left')]
    if 'T' in info:                                   # the twin-tower gatehouse
        x0, x1, tz0, _ = info['footprint']
        T, TT = WD.g + info['T'], WD.g + info['TT']
        labs += [L('Corbels (polished diorite) under a stone parapet', (xc, T + 0.7, z0 - 1), 'left'),
                 L('Tower corbels, parapet and deepslate rail', (x0 + 1.5, TT + 0.7, tz0 - 1), 'right'),
                 L('Wall walk enters the upper floor', (x0, info['walk_y'] + 1.5, z0 + 2), 'right'),
                 L('Deepslate rail round a flat stone-brick deck', (xc + 2, T + 2.5, z0 - 1.5), 'right')]
    else:
        labs.append(L('Walk continues over the arch', (xc, info['walk_y'] + 0.5, z0 + 1.5), 'left'))
    return labs


def labels(wd, info, b, front_only=False):
    R = b.roles
    X = lambda x: wd.xz(x, 0)[0]                    # noqa: E731  world X of design column x
    Z = lambda z: wd.xz(0, z)[1]                    # noqa: E731
    Y = lambda y: y + wd.dy()                       # noqa: E731
    fp, ps = info['footprint'], info['passage']
    labs = [l for l in parts(info) if not (front_only and 'deck' in l.text)]
    labs += [
        L(f'Passage {info["opening"][0]} wide x {info["opening"][1]} high: X {X(ps[0])}..{X(ps[1])}',
          (ps[1] + 0.5, wd.g + 1, ps[2]), 'left'),
        L(f'Foundation pad ({R("base")}), top at Y {Y(wd.g - 1)}',
          (fp[0] + 2, wd.g - 0.5, fp[2]), 'right'),
        L(f'Curtain stub (context), field face Z {Z(wd.ring[2])}',
          (fp[1] + STUB - 0.5, info['walk_y'] + 1.5, wd.ring[2] + 0.5), 'left'),
    ]
    return labs


WD = None


def main():
    global WD
    os.makedirs(OUT, exist_ok=True)
    wd = WD = Ward(WARD)
    st = Style(label_size=LABEL_SIZE, label_gap=14)
    rose = wd.rose()
    w, own, infos, blds = wd.build(ids=[BUILDING], stubs=STUB)
    info, b = infos[BUILDING], blds[BUILDING]
    title = b.data.get('title', BUILDING)
    sub = f'{wd.summary()}; {len(own[BUILDING])} blocks'
    render(w, iso('front-left', yaw=30), f'{OUT}/gatehouse_spec_iso.png',
           labels=labels(wd, info, b), title=f'{title}: Mason {os.path.basename(info["mason"])}, ward 1\'s railed top',
           note=sub, scale=ISO_SCALE, style=st, compass=rose)
    render(w, iso('back-right'), f'{OUT}/gatehouse_spec_iso_ward.png',
           title=f'{title}: ward side', note=sub, scale=ISO_SCALE, style=st, compass=rose)
    render(w, ortho('front'), f'{OUT}/gatehouse_spec_front.png',
           labels=[L(l.text, l.at, 'left') for l in labels(wd, info, b, front_only=True)],
           title=f'{title}: front elevation (field side)', note=sub, scale=FRONT_SCALE,
           style=st, compass=rose, ruler=True,
           ruler_hmap=lambda x: wd.xz(x, 0)[0], ruler_vmap=lambda y: y + wd.dy(),
           ruler_hfmt=lambda v: str(wd.xz(v, 0)[0]) if wd.xz(v, 0)[0] % 5 == 0 else '',
           ruler_htitle='X (world)', ruler_vtitle='Y (world)')
    for form in SWAP_FORMS:
        w2, own2, infos2, blds2 = wd.build(ids=[BUILDING], forms={BUILDING: form}, stubs=STUB)
        render(w2, iso('front-left', yaw=30), f'{OUT}/gatehouse_spec_{form}_iso.png',
               labels=labels(wd, infos2[BUILDING], blds2[BUILDING]),
               title=f'Plain arch on the gatehouse\'s plot: the same opening, the wall straight across '
                     f'(Mason {os.path.basename(infos2[BUILDING]["mason"])})',
               note=f'{wd.summary()}; {len(own2[BUILDING])} blocks', scale=ISO_SCALE, style=st,
               compass=rose)


if __name__ == '__main__':
    main()
