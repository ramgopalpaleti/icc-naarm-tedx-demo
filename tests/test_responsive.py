"""Responsive layout checks on the stylesheets. Run from tedx_site:  python tests/test_responsive.py

No browser runs here, so this checks the rules that make the layout fit each
screen size, and flags anything wider than a 375px phone that could cause
sideways scrolling.
"""
import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
failures = []


def check(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        failures.append(msg)


css = {os.path.basename(p): open(p, encoding="utf-8").read() for p in glob.glob(os.path.join(ROOT, "assets/css/*.css"))}
ds = css["design_system.css"]


def block(text, query):
    """All rule text inside @media (<query>) { ... } blocks."""
    out, i = [], 0
    while (i := text.find(f"@media ({query})", i)) != -1:
        j = text.index("{", i) + 1
        depth = 1
        k = j
        while depth:
            depth += {"{": 1, "}": -1}.get(text[k], 0)
            k += 1
        out.append(text[j:k])
        i = k
    return "\n".join(out)


# Screen sizes covered
for q in ["max-width: 1366px", "max-width: 1280px", "max-width: 1180px", "max-width: 1024px",
          "max-width: 768px", "max-width: 640px", "max-width: 425px"]:
    check(f"@media ({q})" in ds, f"design system has rules for {q}")

# Header: one row on laptops, Menu button below 1180px
check(".bm-sub { display: none; }" in block(ds, "max-width: 1599px"), "below 1600px: college line hidden so the header fits")
check("flex: 1 1 auto !important" in ds and "justify-content: space-evenly !important" in ds,
      "desktop links fill the middle of the header, evenly spaced")
check("font-size: 1rem !important; font-weight: var(--fw-semi)" in ds, "desktop link text is 16px")
b1180 = block(ds, "max-width: 1180px")
check(".st-key-tedx_links, .st-key-tedx_cta { display: none !important; }" in b1180, "<=1180px: link row hidden")
check(".st-key-tedx_burger { display: block !important; }" in b1180, "<=1180px: Menu button shown")
check('.st-key-tedx_header > [data-testid="stHorizontalBlock"]' in ds and "flex-wrap: nowrap !important" in ds,
      "header row (and the flex row inside it) never wraps onto two lines")

phone = block(ds, "max-width: 640px")
check("margin-left: auto !important" in phone and ".st-key-tedx_brand { flex: 0 1 auto !important; min-width: 0;" in phone,
      "phones: Menu pinned right, brand may shrink, so the Menu stays on screen")
ui_src = open(os.path.join(ROOT, "components", "ui.py"), encoding="utf-8").read()
py_src = "".join(open(p, encoding="utf-8").read() for p in glob.glob(os.path.join(ROOT, "app_pages", "*.py"))
                 + glob.glob(os.path.join(ROOT, "components", "*.py")))
check("st.html(style_html)" in ui_src and not re.search(r'st\.markdown\(\s*f?"<style>', py_src),
      "style blocks go through st.html, which takes no space (no blank strip above the header)")
b1180 = block(ds, "max-width: 1180px")
check('[data-testid="stLayoutWrapper"]:has(> .st-key-tedx_links)' in b1180
      and '[data-testid="stLayoutWrapper"]:has(> .st-key-tedx_cta)' in b1180,
      "<=1180px: wrappers of the hidden desktop links/CTA are hidden too (no leftover gaps)")
check("margin-left: auto !important" in b1180 and "position: absolute !important; right" not in ds,
      "<=1180px: Menu button sits in the row, pushed right (not absolutely positioned)")
check("overflow: hidden" not in block(ds, "max-width: 640px").split(".st-key-tedx_brand")[1].split("}")[0],
      "phones: brand name is never clipped")
check("position: static !important" in css["home.css"], "hero sample tag sits in the text flow, never over text")
check('[data-testid="stPopoverBody"]:has([class*="st-key-navm_"])' in ds and "calc(100vw - 24px)" in ds,
      "open menu fits the screen width, scrolls if tall, Get Involved stays visible")

check("letter-spacing: .1em" in block(css["home.css"], "max-width: 640px"), "phones: hero eyebrow fits (tighter spacing)")
for name in ["home.css", "inner.css"]:
    check(not re.search(r"(hero-title|pg-title|pull) span\s*\{", css[name]),
          f"{name}: red highlight uses .hl, not every span (Streamlit wraps heading text in a span)")

# Grids
check("min-width: calc(50% - var(--sp-5))" in block(ds, "max-width: 1024px"), "tablets: 3+ column grids become 2 per row")
check("min-width: 100% !important; width: 100% !important;" in block(ds, "max-width: 640px"), "phones: columns stack to one")
check(':not(:has(> [data-testid="stColumn"])) { flex-wrap: wrap; }' in ds, "button and filter rows wrap")
check("[data-testid=\"stButtonGroup\"], [data-testid=\"stButtonGroup\"] > div { flex-wrap: wrap" in ds,
      "category chips and form switch wrap")
for name, sel in [("home.css", ".mosaic"), ("explore.css", ".xr-grid"), ("inner.css", ".obj")]:
    phone = block(css[name], "max-width: 425px") + block(css[name], "max-width: 560px") + block(css[name], "max-width: 768px")
    check(sel in phone, f"{name}: {sel} has a phone layout")

# Sideways scroll guards
check(".stApp, [data-testid=\"stAppViewContainer\"] { overflow-x: clip; }" in ds, "page clips sideways overflow")
check("img, svg, video, iframe { max-width: 100%; }" in ds, "media never wider than the screen")
check("overflow-wrap: break-word" in ds, "long words wrap")

# Anything wider than a 375px phone must be decorative (absolute, inside a clipped box)
wide = []
for name, text in css.items():
    for rule in re.findall(r"[^{}]+\{[^{}]*\}", text):
        for px in re.findall(r"(?<![-\w])(?:min-)?width:\s*(\d+)px", rule):
            decorative = "position: absolute" in rule or re.search(r"::(after|before)\s*\{", rule)
            if int(px) > 375 and not decorative:
                wide.append(f"{name}: {rule.strip()[:70]}")
check(not wide, f"no fixed width over 375px outside decorative rings {wide}")

# Touch targets
check("min-height: 44px" in ds and "min-height: 48px" in ds, "buttons are at least 44px tall for touch")

print(f"\n{len(failures)} failure(s)")
sys.exit(1 if failures else 0)
