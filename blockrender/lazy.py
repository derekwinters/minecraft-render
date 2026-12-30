"""Imports put off until first use.

`np = lazy_module('numpy')` in a module that only needs numpy inside its
functions lets the module be imported where numpy is not installed: the
Mason compiler and the 3D viewer's block list need neither numpy nor
Pillow (the docs site's live editor runs them in the browser, under
Pyodide, before either is loaded). numpy is imported the first time an
attribute such as `np.zeros` is used, then its names are copied onto the
stand-in so later lookups cost what a module's do.
"""
import importlib


class LazyModule:
    """A stand-in for a module, imported on first attribute use."""

    def __init__(self, name):
        self.__dict__['_lazy_name'] = name

    def __getattr__(self, attr):          # only for names not yet copied over
        mod = importlib.import_module(self.__dict__['_lazy_name'])
        self.__dict__.update(mod.__dict__)
        return getattr(mod, attr)

    def __repr__(self):
        return f"<lazy module {self.__dict__['_lazy_name']!r}>"


def lazy_module(name):
    return LazyModule(name)
