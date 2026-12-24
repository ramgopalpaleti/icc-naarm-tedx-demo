"""Smoke-test every page, started from app.py like Streamlit Cloud does."""
import glob, os, sys
ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
from streamlit.testing.v1 import AppTest

pages = ["app.py"] + [os.path.relpath(p, ROOT).replace("\\", "/") for p in sorted(glob.glob(os.path.join(ROOT, "pages", "*.py")))]
at = AppTest.from_file(os.path.join(ROOT, "app.py"), default_timeout=60)
at.run()
bad = 0
for page in pages:
    if page != "app.py":
        at.switch_page(page)
    at.run()
    errs = [str(e.value) for e in at.exception]
    bad += bool(errs)
    print(("FAIL " if errs else "PASS ") + os.path.basename(page) + (f": {errs}" if errs else ""))
sys.exit(1 if bad else 0)
