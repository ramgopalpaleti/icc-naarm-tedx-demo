"""Check that every Streamlit hook our CSS targets exists in the installed front end.

Usage (from tedx_site):  python tools/check_css_hooks.py
Streamlit can rename data-testid values between releases; run this after upgrading.
"""
import glob
import os
import re
import sys

import streamlit

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
static = os.path.join(os.path.dirname(streamlit.__file__), "static")
blob = "\n".join(open(p, encoding="utf-8", errors="ignore").read()
                 for p in glob.glob(os.path.join(static, "**", "*.js"), recursive=True))

css = "\n".join(open(p, encoding="utf-8").read() for p in glob.glob(os.path.join(ROOT, "assets", "css", "*.css")))
ids = sorted(set(re.findall(r'data-testid="(st\w+)"', css)))
missing = [i for i in ids if not re.search(r"""["'`]""" + i + r"""["'`]""", blob)]
for i in ids:
    print(f"{i:<28} {'MISSING' if i in missing else 'found'}")
for token in ["st-key-", "pillsActive"]:
    print(f"{token:<28} {'found' if token in blob else 'MISSING'}")
print(f"Streamlit {streamlit.__version__}: {len(ids) - len(missing)}/{len(ids)} test ids found")
sys.exit(1 if missing else 0)
