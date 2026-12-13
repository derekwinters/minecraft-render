"""One step: render the gatehouse guide in world coordinates and build its PDF.

    python scenes/modular-castle/gatehouse_guide_world.py [OUT_DIR] [--walk-y 64] [--facing N]

--walk-y   world Y of the walking level (passage floor surface; floor blocks
           one below). Default: GATEHOUSE_WALK_Y or 64 (gatehouse_world.py).
--facing   direction the gate faces, N / E / S / W. Default: GATEHOUSE_FACING or N.

Runs gatehouse_guide.py (renders + bill of materials into out/) and then
gatehouse_guide_pdf.py (out/gatehouse_build_guide_world.pdf, copied with the
PNGs to OUT_DIR if given), both with the same settings, passed on through
the GATEHOUSE_WALK_Y / GATEHOUSE_FACING environment variables that
gatehouse_world.py reads.
"""
import argparse
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('out_dir', nargs='?')
    ap.add_argument('--walk-y', type=int, default=None)
    ap.add_argument('--facing', choices=list('NESWnesw'), default=None)
    a = ap.parse_args()
    env = dict(os.environ)
    if a.walk_y is not None:
        env['GATEHOUSE_WALK_Y'] = str(a.walk_y)
    if a.facing is not None:
        env['GATEHOUSE_FACING'] = a.facing.upper()
    env['PYTHONPATH'] = ROOT + os.pathsep + env.get('PYTHONPATH', '')
    subprocess.run([sys.executable, '-m', 'blockrender',
                    os.path.join(HERE, 'gatehouse_guide.py')], cwd=ROOT, env=env, check=True)
    cmd = [sys.executable, os.path.join(HERE, 'gatehouse_guide_pdf.py')]
    if a.out_dir:
        cmd.append(os.path.abspath(a.out_dir))
    subprocess.run(cmd, cwd=ROOT, env=env, check=True)


if __name__ == '__main__':
    main()
