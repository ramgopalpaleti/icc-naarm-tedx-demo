"""Smoke-test every page."""
import glob, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from streamlit.testing.v1 import AppTest

HERE = os.path.dirname(os.path.abspath(__file__))
targets = [os.path.join(HERE, "app.py")] + sorted(
    glob.glob(os.path.join(HERE, "pages", "*.py"))
)

for path in targets:
    try:
        at = AppTest.from_file(path, default_timeout=60)
        at.run()
        exceptions = [str(e.value) for e in at.exception]
        if exceptions:
            print(f"FAIL {os.path.basename(path)}: {exceptions}")
        else:
            print(f"PASS {os.path.basename(path)}")
    except Exception as exc:
        print(f"FAIL {os.path.basename(path)}: {exc}")
