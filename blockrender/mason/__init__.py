"""Mason: a small plain-text build language. Reference: docs/tools/mason.md.

compiler.py runs a file through its words in order; each word (box.py,
roof.py, chimney.py, ...) has a file of its own. See "How the compiler is
organised" in the reference.
"""
from .box import Box
from .compiler import Build, compile_file, compile_text
from .reading import MasonError
from .site import CHUNK, Site

__all__ = ['CHUNK', 'Box', 'Build', 'MasonError', 'Site', 'compile_file', 'compile_text']
