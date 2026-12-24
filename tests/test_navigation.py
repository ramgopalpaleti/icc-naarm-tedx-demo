"""Navigation tests. Run from tedx_site:  python tests/test_navigation.py

Starts the real app from app.py (so the page registry exists, as on
Streamlit Cloud), then visits every menu item with switch_page.
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import _fresh  # noqa: E402,F401  load the reload guard first, so it cannot drop our patches later
os.chdir(ROOT)

from streamlit.testing.v1 import AppTest  # noqa: E402

from components.navbar import NAV_ITEMS, CTA_LABEL, CTA_PAGE  # noqa: E402

failures = []


def check(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        failures.append(msg)


def links(at):
    out = []
    for el in at.get("page_link"):
        p = el.proto
        out.append((p.label, p.page))
    return out


expected_labels = [label for label, _, _ in NAV_ITEMS]

# 1. Every target file exists
for label, page, _ in NAV_ITEMS:
    check(os.path.exists(os.path.join(ROOT, page)), f"{label}: target {page} exists")

# 2. Visit every page from the real entry point
at = AppTest.from_file(os.path.join(ROOT, "app.py"), default_timeout=60)
at.run()
for label, page, slug in NAV_ITEMS:
    if page != "app.py":
        at.switch_page(page)
    at.run()
    errs = [str(e.value) for e in at.exception]
    check(not errs, f"{label}: page renders without errors {errs if errs else ''}")

    found = links(at)
    labels = [lab for lab, _ in found]
    # desktop menu + mobile menu = each label at least twice (brand link adds one Home)
    missing = [lab for lab in expected_labels if labels.count(lab) < 2]
    check(not missing, f"{label}: desktop and mobile menus list all 8 items {missing if missing else ''}")
    check(labels.count(CTA_LABEL) >= 2, f"{label}: Get Involved button in both menus")
    check(any(lab == "TEDx ICAR-NAARM" for lab in labels), f"{label}: logo link to Home")

    active_css = "".join(m.value or "" for m in at.markdown) + "".join(e.proto.body for e in at.get("html"))
    check(f".st-key-navd_{slug} a::after" in active_css, f"{label}: active indicator on {label}")

# 3. Links point at the right route (Streamlit URL path: "" for Home, "About" for pages/1_About.py)
def route(page):
    if page == "app.py":
        return ""
    name = os.path.splitext(os.path.basename(page))[0]
    return name.split("_", 1)[1] if name[0].isdigit() else name


at = AppTest.from_file(os.path.join(ROOT, "app.py"), default_timeout=60)
at.run()
pairs = links(at)
for label, page, _ in NAV_ITEMS:
    targets = {pg for lab, pg in pairs if lab == label}
    check(targets == {route(page)}, f"{label} -> /{route(page)} (got {sorted(targets)})")
cta_targets = {pg for lab, pg in pairs if lab == CTA_LABEL}
check(cta_targets == {route(CTA_PAGE)}, f"Get Involved -> /{route(CTA_PAGE)} (got {sorted(cta_targets)})")
print(f"\n{len(failures)} failure(s)")
sys.exit(1 if failures else 0)
