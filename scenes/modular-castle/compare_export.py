"""Compare two exports of one building block for block: the decoded
.litematic and .nbt block lists (position, Minecraft id, state) and, where
both exist, the .obj and .nbt bytes.

    python scenes/modular-castle/compare_export.py OLD_DIR NEW_DIR NAME [NAME ...]

e.g. the files the old builders wrote earlier against a fresh export:

    python scenes/modular-castle/module_export.py stonemason out/stonemason_3d
    python scenes/modular-castle/compare_export.py /mnt/project-files/modular-castle/3d/stonemason \
        out/stonemason_3d stonemason

Prints the counts and the first differences; exits 1 if there are any.
"""
import filecmp
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from blockrender.export import read_litematic, read_structure  # noqa: E402

SHOW = 20


def blocks(path):
    """{(x, y, z): block state} of a .litematic or .nbt (air left out)."""
    b = read_litematic(path)[0] if path.endswith('.litematic') else read_structure(path)[0]
    return dict(b) if not isinstance(b, dict) else b


def compare(old_dir, new_dir, name):
    diff = 0
    for ext in ('.litematic', '.nbt'):
        a, b = blocks(os.path.join(old_dir, name + ext)), blocks(os.path.join(new_dir, name + ext))
        only_a, only_b = sorted(set(a.items()) - set(b.items()), key=repr), \
            sorted(set(b.items()) - set(a.items()), key=repr)
        print(f'{name}{ext}: old {len(a)} blocks, new {len(b)}, only old {len(only_a)}, '
              f'only new {len(only_b)}')
        for t in only_a[:SHOW]:
            print('   - old', t)
        for t in only_b[:SHOW]:
            print('   + new', t)
        diff += len(only_a) + len(only_b)
    for ext in ('.nbt', '.obj', '.mtl'):
        f0, f1 = os.path.join(old_dir, name + ext), os.path.join(new_dir, name + ext)
        if os.path.exists(f0) and os.path.exists(f1):
            same = filecmp.cmp(f0, f1, shallow=False)
            print(f'{name}{ext}: bytes {"identical" if same else "DIFFER"}')
            diff += not same
    return diff


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 2
    total = sum(compare(argv[0], argv[1], n) for n in argv[2:])
    print(f'TOTAL DIFF: {total}')
    return 1 if total else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
