"""Reproduces the Cloud ImportError and proves _fresh fixes it.

Run from tedx_site:  python tests/test_fresh.py
"""
import os
import sys
import time
import types

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
failures = []


def check(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        failures.append(msg)


import _fresh  # noqa: E402

# 1. A stale utils.assets (old version, no sample_credit) cached before the redeploy
stale = types.ModuleType("utils.assets")
stale.__file__ = os.path.join(ROOT, "utils", "assets.py")
stale.img_src = lambda *_: ""
setattr(stale, _fresh._LOADED_AT, os.path.getmtime(stale.__file__) - 100)  # loaded before the file changed
sys.modules["utils.assets"] = stale
try:
    from utils.assets import sample_credit  # noqa: F401
    check(False, "stale module reproduces the ImportError")
except ImportError:
    check(True, "stale module reproduces the Cloud ImportError")

_fresh.refresh()
try:
    from utils.assets import sample_credit, sample_tag  # noqa: F401
    import app_pages.gallery  # noqa: F401
    check(True, "after refresh the new module loads and gallery imports")
except ImportError as exc:
    check(False, f"after refresh: {exc}")

# 2. Unchanged modules are kept (no needless reloads)
import utils.assets as a1  # noqa: E402
_fresh.refresh()
import utils.assets as a2  # noqa: E402
check(a1 is a2, "unchanged module is not reloaded")

# 3. Every page imports the guard before anything else of ours
for f in ["app.py"] + sorted(os.listdir("pages")):
    path = f if f == "app.py" else os.path.join("pages", f)
    if not path.endswith(".py"):
        continue
    src = open(path, encoding="utf-8").read()
    check(src.index("_fresh.refresh()") < src.index("from components"), f"{path}: guard runs first")

print(f"\n{len(failures)} failure(s)")
sys.exit(1 if failures else 0)
