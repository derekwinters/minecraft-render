"""Block-for-block checks: buildings from the layered tooling (style +
building spec + ward file + castlekit parts) against the original builders
(kit.py, vision.py, vision_modules.py), which stay as the references.

    python scenes/modular-castle/check_identity.py --building gatehouse
    python scenes/modular-castle/check_identity.py --all
    python scenes/modular-castle/check_identity.py --list

Every check compares, for each named selection (a building alone, the
building in its ward context, the whole ward, ...):
  * the library World in the design frame: (x, y, z, block, properties)
  * the exported Minecraft states in world coordinates: (X, Y, Z, id, state)
    exactly as the .litematic / .nbt / viewer / .obj writers receive them
and for the selections marked `files` also the written files: the decoded
.litematic and .nbt blocks must match and the .nbt and .obj files must be
byte-identical. The world placements (design -> Minecraft) must be equal.
Prints the counts and every difference; exits 1 if there is any.
"""
import argparse
import filecmp
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
os.environ.setdefault('GATEHOUSE_WALK_Y', '93')   # as gatehouse_export.py / module_export.py

from blockrender import World                    # noqa: E402
from blockrender.export import Model, export, read_litematic, read_structure  # noqa: E402
from castlekit import Ward                       # noqa: E402

WARD = 'v10_ward'
SHOW = 20                                        # differences printed per comparison


def sub(w, keep):
    out = World()
    out.blocks = {p: w.blocks[p] for p in keep if p in w.blocks}
    return out


def lib_set(w):
    return {(*p, b.name, tuple(sorted(b.props.items()))) for p, b in w.blocks.items()}


def mc_set(w, pl):
    m = Model(w, pl)
    return {(*p, mid, props) for p, (mid, props) in m.states.items()}


def compare(label, a, b):
    only_a, only_b = sorted(a - b), sorted(b - a)
    print(f'{label:44s}: old {len(a)}, new {len(b)}, only old {len(only_a)}, '
          f'only new {len(only_b)}')
    for t in only_a[:SHOW]:
        print('   - old', t)
    for t in only_b[:SHOW]:
        print('   + new', t)
    return len(only_a) + len(only_b)


def compare_files(name, old, new, pl0, pl1):
    with tempfile.TemporaryDirectory() as d:
        paths = {}
        for tag, w, pl in (('old', old, pl0), ('new', new, pl1)):
            pre = os.path.join(d, tag, name)
            export(w, pre, ('litematic', 'nbt', 'obj'), placement=pl, name=name, quiet=True)
            paths[tag] = pre
        lo, ln = (read_litematic(paths[t] + '.litematic')[0] for t in ('old', 'new'))
        so, sn = (read_structure(paths[t] + '.nbt')[0] for t in ('old', 'new'))
        same = {ext: filecmp.cmp(paths['old'] + ext, paths['new'] + ext, shallow=False)
                for ext in ('.nbt', '.obj')}
    print(f'files, {name:37s}: litematic blocks {len(lo)} / {len(ln)} '
          f'{"equal" if lo == ln else "DIFFER"}, nbt blocks {len(so)} / {len(sn)} '
          f'{"equal" if so == sn else "DIFFER"}, .nbt bytes '
          f'{"identical" if same[".nbt"] else "DIFFER"}, .obj bytes '
          f'{"identical" if same[".obj"] else "DIFFER"}')
    return (lo != ln) + (so != sn) + (not same['.nbt']) + (not same['.obj'])


# ---------------------------------------------------------------- the checks
# Each returns (old placement, new placement, [(label, old World, new World, files)]).

def _gatehouse():
    import gatehouse_export as GE
    import gatehouse_guide as GG
    w0, gate0, _, _, _ = GG.build()                 # kit.foundation + kit.gatehouse + stubs
    ward = Ward(WARD)
    w1, own, _, _ = ward.build(ids=['gatehouse'], stubs=GG.STUB)
    return GE.placement(), ward.placement(), [
        ('gatehouse alone', sub(w0, gate0), sub(w1, own['gatehouse']), True),
        ('gatehouse with curtain stubs', w0, w1, True)]


def _stable():
    import gatehouse_export as GE
    import kit as K
    import vision as V
    w0 = World()                                    # vision.stable_module on its own
    V.stable_module(w0, V.PAD_G)
    K.weather(w0)
    ward = Ward(WARD)
    w1, own, _, _ = ward.build(ids=['stable'])
    return GE.placement(), ward.placement(), [
        ('stable alone (vision.stable_module)', w0, sub(w1, own['stable']), True)]


CHECKS = {
    'gatehouse': _gatehouse,
    'stable': _stable,
}


def run(name):
    print(f'== {name}')
    pl0, pl1, sels = CHECKS[name]()
    diff = 0 if pl0 == pl1 else 1
    if diff:
        print(f'placement DIFFERS: old {pl0}, new {pl1}')
    for label, w0, w1, files in sels:
        diff += compare(f'design frame, {label}', lib_set(w0), lib_set(w1))
        diff += compare(f'export states, {label}', mc_set(w0, pl0), mc_set(w1, pl1))
        if files:
            diff += compare_files(label.replace(' ', '_').replace('(', '').replace(')', '')
                                  .replace('.', '_'), w0, w1, pl0, pl1)
    print(f'{name} DIFF: {diff}')
    return diff


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--building', action='append', choices=sorted(CHECKS))
    ap.add_argument('--all', action='store_true')
    ap.add_argument('--list', action='store_true')
    a = ap.parse_args(argv)
    if a.list:
        print('\n'.join(CHECKS))
        return 0
    names = list(CHECKS) if a.all or not a.building else a.building
    total = sum(run(n) for n in names)
    print(f'TOTAL DIFF: {total}')
    return 1 if total else 0


if __name__ == '__main__':
    sys.exit(main())
