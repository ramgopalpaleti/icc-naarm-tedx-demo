"""Drop stale copies of our own modules after a redeploy.

Streamlit Community Cloud pulls new code into a running server. A module that
was imported before the pull (e.g. utils.assets) can stay cached while a page
that imports a NEW name from it is fresh -> ImportError. Every page imports
this file first: any of our modules whose file changed since it was loaded is
removed from sys.modules, so the next import reads the current file.
"""
import os
import sys

_PACKAGES = ("app_pages", "components", "utils")
_LOADED_AT = "_tedx_loaded_mtime"


def refresh() -> None:
    for name in list(sys.modules):
        if not name.split(".")[0] in _PACKAGES:
            continue
        mod = sys.modules.get(name)
        path = getattr(mod, "__file__", None)
        if not path:
            continue
        try:
            mtime = os.path.getmtime(path)
        except OSError:
            sys.modules.pop(name, None)
            continue
        seen = getattr(mod, _LOADED_AT, None)
        if seen is None:
            try:
                setattr(mod, _LOADED_AT, mtime)
            except Exception:
                pass
        elif mtime != seen:
            # drop the module and its package parents so they reload together
            for other in list(sys.modules):
                if other == name or other.startswith(name.split(".")[0] + "."):
                    sys.modules.pop(other, None)


def _purge_all() -> None:
    for name in list(sys.modules):
        if name.split(".")[0] in _PACKAGES:
            sys.modules.pop(name, None)


# First load of this file in a process (or after it changed): we cannot know how
# old the cached modules are, so start clean once. Cheap: a few small files.
_purge_all()
