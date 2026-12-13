"""Block-for-block check: the gatehouse from the layered tooling (style +
building spec + ward file + parts) against the original kit build.

    python scenes/modular-castle/check_gatehouse_identity.py

OLD  gatehouse_export.py's path: gatehouse_guide.build() (kit.foundation +
     kit.gatehouse + kit.curtain stubs + kit.weather), gatehouse_export.placement()
NEW  castlekit.Ward('v10_ward').build(stubs=6), Ward.placement()

Compared, for the gatehouse alone and with its curtain stubs:
  * the library World in the design frame: (x, y, z, block, properties)
  * the exported Minecraft states in world coordinates: (X, Y, Z, id, state)
    exactly as the .litematic / .nbt / viewer / .obj writers receive them
and the written files: both builds are exported to a temporary folder and
the decoded .litematic and .nbt blocks must match (the .nbt and .obj files
are also compared byte for byte; the .litematic carries a timestamp and the
note, so only its blocks are compared).
Prints the counts and every difference; exits 1 if there is any.
"""
import filecmp
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
os.environ.setdefault('GATEHOUSE_WALK_Y', '93')   # as gatehouse_export.py

import gatehouse_export as GE                    # noqa: E402
import gatehouse_guide as GG                     # noqa: E402
from blockrender import World                    # noqa: E402
from blockrender.export import Model, export, read_litematic, read_structure  # noqa: E402
from castlekit import Ward                       # noqa: E402

WARD = 'v10_ward'
STUB = GG.STUB                                   # 6: curtain stubs either side (view only)
SHOW = 20                                        # differences printed per comparison


def sub(w, keep):
    out = World()
    out.blocks = {p: w.blocks[p] for p in keep}
    return out


def lib_set(w):
    return {(*p, b.name, tuple(sorted(b.props.items()))) for p, b in w.blocks.items()}


def mc_set(w, pl):
    m = Model(w, pl)
    return {(*p, mid, props) for p, (mid, props) in m.states.items()}


def compare(label, a, b):
    only_a, only_b = sorted(a - b), sorted(b - a)
    print(f'{label}: old {len(a)}, new {len(b)}, only old {len(only_a)}, only new {len(only_b)}')
    for t in only_a[:SHOW]:
        print('   - old', t)
    for t in only_b[:SHOW]:
        print('   + new', t)
    return len(only_a) + len(only_b)


def compare_files(old, new):
    diff = 0
    with tempfile.TemporaryDirectory() as d:
        for name in old:
            paths = {}
            for tag, (w, pl) in (('old', old[name]), ('new', new[name])):
                pre = os.path.join(d, tag, name)
                export(w, pre, ('litematic', 'nbt', 'obj'), placement=pl, name=name,
                       quiet=True)
                paths[tag] = pre
            lo, ln = (read_litematic(paths[t] + '.litematic')[0] for t in ('old', 'new'))
            so, sn = (read_structure(paths[t] + '.nbt')[0] for t in ('old', 'new'))
            same = {ext: filecmp.cmp(paths['old'] + ext, paths['new'] + ext, shallow=False)
                    for ext in ('.nbt', '.obj')}
            bad = (lo != ln) + (so != sn) + (not same['.nbt']) + (not same['.obj'])
            print(f'files, {name:12s}: litematic blocks {len(lo)} / {len(ln)} '
                  f'{"equal" if lo == ln else "DIFFER"}, nbt blocks {len(so)} / {len(sn)} '
                  f'{"equal" if so == sn else "DIFFER"}, .nbt bytes '
                  f'{"identical" if same[".nbt"] else "DIFFER"}, .obj bytes '
                  f'{"identical" if same[".obj"] else "DIFFER"}')
            diff += bad
    return diff


def main():
    w0, gate0, cur0, _, _ = GG.build()
    pl0 = GE.placement()
    ward = Ward(WARD)
    w1, own, infos, _ = ward.build(stubs=STUB)
    pl1 = ward.placement()
    print(ward.summary())
    print(f'placement old {pl0}\nplacement new {pl1}')
    diff = 0 if pl0 == pl1 else 1
    if diff:
        print('placement DIFFERS')
    gate1 = own['gatehouse']
    diff += compare('design frame, gatehouse alone      ',
                    lib_set(sub(w0, gate0)), lib_set(sub(w1, gate1)))
    diff += compare('design frame, with curtain stubs   ', lib_set(w0), lib_set(w1))
    diff += compare('export states, gatehouse alone     ',
                    mc_set(sub(w0, gate0), pl0), mc_set(sub(w1, gate1), pl1))
    diff += compare('export states, with curtain stubs  ', mc_set(w0, pl0), mc_set(w1, pl1))
    diff += compare_files({'gatehouse': (sub(w0, gate0), pl0), 'with_curtain': (w0, pl0)},
                          {'gatehouse': (sub(w1, gate1), pl1), 'with_curtain': (w1, pl1)})
    print(f'TOTAL DIFF: {diff}')
    return 1 if diff else 0


if __name__ == '__main__':
    sys.exit(main())
