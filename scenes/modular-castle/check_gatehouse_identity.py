"""Block-for-block check of the gatehouse (kept for old instructions): the
same as `check_identity.py --building gatehouse`.

    python scenes/modular-castle/check_gatehouse_identity.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import check_identity as C                       # noqa: E402


def main():
    return C.main(['--building', 'gatehouse'])


if __name__ == '__main__':
    sys.exit(main())
