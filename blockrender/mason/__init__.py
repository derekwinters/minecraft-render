"""Mason: a small build language that compiles to blocks, deterministically.

    from blockrender.mason import compile_file
    r = compile_file('scenes/greymantle/logging_hut.mason')
    r.world        # a blockrender World
    r.hash()       # sha256 of the sorted block list
    r.steps        # what each line did (python -m blockrender.mason explain)

Language reference: docs/tools/mason.md. CLI: python -m blockrender.mason.
"""
from .compiler import Compiler, Result, compile_file, compile_text   # noqa: F401
from .parts import Part, Style                                      # noqa: F401
from .syntax import MasonError                                      # noqa: F401
