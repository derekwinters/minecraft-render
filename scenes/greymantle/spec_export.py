"""Export a building from the layered tooling (style + building spec + ward
file + parts) as 3D files in the ward's world coordinates: Litematica,
structure .nbt, HTML viewer, OBJ and a JSON block snapshot.

    python scenes/greymantle/spec_export.py [BUILDING] [--ward WARD]
        [--form FORM] [--variant VARIANT] [--title TITLE] [--style STYLE] [--stub N] [--out DIR]

    python scenes/greymantle/spec_export.py                  # the gatehouse
    python scenes/greymantle/spec_export.py gatehouse --form plain_arch
    python scenes/greymantle/spec_export.py enchant --variant short_spiral --stub 0
    python scenes/greymantle/spec_export.py --list

BUILDING is a placement id in the ward file (default: gatehouse). Writes

    <id>[_<form>][_<variant>].*                 foundation pad + the building
    <id>[_<form>][_<variant>]_with_curtain.*    plus view-only curtain stubs (N blocks
                                                each side; none with --stub 0)

to out/<id>_spec_3d/ by default. The form suffix appears only when --form
differs from the building spec's form; the variant suffix only when --variant
names a variant of the building spec (buildings/<spec>.json "variants") other
than the one the ward file places. World mapping from the ward file.
"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

from blockrender import World                    # noqa: E402
from blockrender.export import export            # noqa: E402
from castlekit import Ward, forms, specs         # noqa: E402

FORMATS = ('litematic', 'nbt', 'html', 'obj', 'json')
AUTHOR = 'modular-castle'
STUB = 6                    # ESTIMATE (view only): curtain shown 6 blocks past each side


def run(bid='gatehouse', ward='v10_ward', form=None, style=None, stub=STUB, out=None,
        formats=FORMATS, quiet=False, variant=None, title=None):
    wd = Ward(ward, style)
    w, own, infos, blds = wd.build(ids=[bid], forms={bid: form} if form else None, stubs=stub,
                                   variants={bid: variant} if variant else None)
    b = blds[bid]
    tag = bid if b.form_name == b.data.get('form') else f'{bid}_{b.form_name}'
    if variant and variant != wd.placements[bid].get('variant'):
        tag = f'{tag}_{variant}'
    out = out or os.path.join('out', f'{bid}_spec_3d')
    pl = wd.placement()
    if not title:
        title = b.variant_data(variant).get('title', b.data.get('title', bid)) if variant else \
            b.data.get('title', bid)
    walk_y = wd.world()['walk_y']
    shape = f'{b.form_name}, variant {variant}' if variant else b.form_name
    note = (f'{title}: {shape} in style {wd.style.name}, {wd.summary()}. '
            f'Walking level Y {walk_y}, foundation pad top Y {walk_y - 1}.')
    alone = World()
    alone.blocks = {p: w.blocks[p] for p in own[bid]}
    res = [export(alone, os.path.join(out, tag), formats, placement=pl, name=tag, author=AUTHOR,
                  title=title, note=note, quiet=quiet)]
    if stub:
        res.append(export(w, os.path.join(out, tag + '_with_curtain'), formats, placement=pl,
                          name=tag + '_with_curtain', author=AUTHOR,
                          title=f'{title} with curtain stubs',
                          note=note + ' Curtain stubs for context.', quiet=quiet))
    return res, wd, infos[bid], b


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('building', nargs='?', default='gatehouse')
    ap.add_argument('--ward', default='v10_ward')
    ap.add_argument('--form', help='override the building\'s form')
    ap.add_argument('--variant', help='a named variant of the building spec')
    ap.add_argument('--title', help='title of the 3D files (default: the spec\'s or variant\'s)')
    ap.add_argument('--style', help='override the ward\'s style')
    ap.add_argument('--stub', type=int, default=STUB)
    ap.add_argument('--out')
    ap.add_argument('--list', action='store_true', help='list styles, forms, buildings, wards')
    a = ap.parse_args(argv)
    if a.list:
        print('styles:   ', ', '.join(specs.names(specs.STYLE_DIR)))
        print('forms:    ', ', '.join(f'{k}/{n}' for k, n in forms.available()))
        print('buildings:', ', '.join(specs.names(specs.BUILDING_DIR)))
        print('wards:    ', ', '.join(specs.names(specs.WARD_DIR)))
        return 0
    res, wd, info, b = run(a.building, a.ward, a.form, a.style, a.stub, a.out, variant=a.variant,
                           title=a.title)
    print(wd.summary())
    print(f'{a.building}: form {b.form_name}, colourway {b.roles.colourway}, '
          f'footprint X/Z (design) {info["footprint"]}' +
          (f', passage {info["passage"]}, opening {info["opening"]}, depth '
           f'{info["passage_depth"]}' if 'passage' in info else ''))
    return 0


if __name__ == '__main__':
    sys.exit(main())
