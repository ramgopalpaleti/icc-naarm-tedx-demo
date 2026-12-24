"""Checks that the design system file is complete and loads on every page.

Run from the tedx_site folder:  python tests/test_design_system.py
"""
import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import _fresh  # noqa: E402,F401  load the reload guard first, so it cannot drop our patches later

from streamlit.testing.v1 import AppTest  # noqa: E402

from components import ui  # noqa: E402

failures = []


def check(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        failures.append(msg)


css = open(ui.CSS_PATH, encoding="utf-8").read()

# 1. Brand tokens exist with the exact values
for name, value in {
    "--tedx-red": "#E62B1E", "--tedx-red-dark": "#B91F19", "--tedx-black": "#111111",
    "--tedx-grey-900": "#1A1A1A", "--tedx-white": "#FFFFFF", "--tedx-grey-100": "#F5F5F5",
    "--tedx-body": "#555555",
}.items():
    check(re.search(rf"{name}:\s*{value}", css, re.I) is not None, f"token {name} = {value}")

# 2. Every system area is defined
for sel in [".ds-h1", ".ds-lead", ".ds-btn--primary", ".ds-btn--secondary", ".ds-card",
            ".ds-ratio", ".ds-section", ":focus-visible", "@media (max-width: 768px)",
            "@media (max-width: 425px)", "prefers-reduced-motion"]:
    check(sel in css, f"defines {sel}")

# 3. Only brand colours are used as hex literals
allowed = {"#e62b1e", "#b91f19", "#111111", "#1a1a1a", "#3a3a3a", "#8a8a8a",
           "#e4e4e4", "#f5f5f5", "#ffffff", "#555555"}
stray = {h.lower() for h in re.findall(r"#[0-9a-fA-F]{6}\b", css)} - allowed
check(not stray, f"no off-brand colours {sorted(stray) if stray else ''}")

# 3b. The injected block cannot leak onto the page as text.
# st.markdown ends an HTML block at a blank line unless it opens with <style>.
frag = ui.design_system_fragment()
check(frag.startswith("<style>"), "injected block opens with <style>")
check("\n\n" not in frag and "\n \n" not in frag, "injected block has no blank lines")
check("/*" not in frag, "comments stripped from injected CSS")
check("stSidebar" in frag, "default sidebar is hidden")

# 4. Helpers escape input and build valid fragments
check("&lt;b&gt;" in ui.heading("<b>x</b>"), "heading escapes HTML")
check('target="_blank"' in ui.button("TED", "https://ted.com"), "external button opens new tab")
check('target="_self"' in ui.button("About", "/About"), "internal button stays in tab")
check("ds-img-placeholder" in ui.image("missing.jpg", "x"), "missing image shows placeholder")

# 5. CSS reaches every page
pages = ["app.py"] + [os.path.relpath(p, ROOT).replace("\\", "/") for p in sorted(glob.glob(os.path.join(ROOT, "pages", "*.py")))]
at = AppTest.from_file(os.path.join(ROOT, "app.py"), default_timeout=60)
at.run()
for path in pages:
    if path != "app.py":
        at.switch_page(path)
    at.run()
    loaded = any(ui.CSS_MARKER in (m.value or "") for m in at.markdown) or any(ui.CSS_MARKER in e.proto.body for e in at.get("html"))
    errors = [str(e.value) for e in at.exception]
    check(loaded and not errors, f"{os.path.basename(path)} loads design system{' ' + str(errors) if errors else ''}")

print(f"\n{len(failures)} failure(s)")
sys.exit(1 if failures else 0)
