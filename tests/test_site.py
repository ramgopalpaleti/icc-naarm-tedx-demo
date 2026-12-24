"""Site-wide audit. Run from tedx_site:  python tests/test_site.py

Covers what page tests do not: one header/footer/stylesheet per page,
footer links, HTML blocks that could leak as text, every page with empty
or broken data (KeyError safety), asset paths and deployment config.
"""
import copy
import json
import os
import re
import subprocess
import sys
import tomllib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import _fresh  # noqa: E402,F401  load the reload guard first, so it cannot drop our patches later

from streamlit.testing.v1 import AppTest  # noqa: E402

import utils.data_loader as dl  # noqa: E402

failures = []
PAGES = {
    "Home": "app.py", "About": "pages/1_About.py", "Events": "pages/2_Events.py",
    "Speakers": "pages/3_Speakers.py", "Our Team": "pages/4_Our_Team.py", "Gallery": "pages/5_Gallery.py",
    "Explore TED": "pages/6_Explore_TED.py", "Contact": "pages/7_Contact.py",
}
FOOTER_INTERNAL = {"Home": "", "Events": "Events", "Speakers": "Speakers", "Gallery": "Gallery",
                   "Our Story": "About", "Our Team": "Our_Team", "Explore TED": "Explore_TED", "Contact": "Contact",
                   "Suggest a Speaker": "Contact", "Join Our Team": "Contact", "Collaborate With Us": "Contact"}
FOOTER_EXTERNAL = ["https://www.ted.com/talks", "https://ed.ted.com/", "https://www.ted.com/podcasts",
                   "https://www.ted.com/tedx", "https://www.ted.com/tedx/events", "https://www.naarm.org.in/"]


def check(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        failures.append(msg)


def visit_all():
    at = AppTest.from_file(os.path.join(ROOT, "app.py"), default_timeout=60)
    at.run()
    for name, page in PAGES.items():
        if page != "app.py":
            at.switch_page(page)
        at.run()
        yield name, at


# ── 1. Every page: one header, one footer, one stylesheet, no leaking HTML ───
for name, at in visit_all():
    md = [m.value or "" for m in at.markdown]
    styles = [e.proto.body for e in at.get("html")]  # style-only blocks go through st.html
    html = "".join(md)
    labels = [el.proto.label for el in at.get("page_link")]
    check(not at.exception, f"{name}: no runtime errors {[str(e.value)[:80] for e in at.exception]}")
    check(labels.count("TEDx ICAR-NAARM") == 1, f"{name}: header rendered once")
    check(html.count('class="ft-bottom"') == 1, f"{name}: footer rendered once")
    check(sum("--tedx-red:" in m for m in md + styles) == 1, f"{name}: design system injected once")
    leaks = [m[:60] for m in md if m.lstrip().startswith("<") and re.search(r"\n\s*\n", m)]
    check(not leaks, f"{name}: no HTML block with blank lines (would show as text) {leaks}")
    check("stSidebar" not in "".join(str(e.value) for e in at.exception), f"{name}: sidebar not used")

    pl = {(el.proto.label, el.proto.page) for el in at.get("page_link")}
    for label, route in FOOTER_INTERNAL.items():
        check((label, route) in pl, f"{name}: footer '{label}' -> /{route}")
    for url in FOOTER_EXTERNAL:
        check(f'href="{url}" target="_blank"' in html, f"{name}: footer external {url}")

# ── 2. Empty and broken data never crash any page (KeyError safety) ──────────
real_raw, real_ed = dl._load_raw, dl._load_editions_raw
for label, raw, eds in [
    ("empty data", {}, []),
    ("wrong types", {"site": "x", "team": "x", "gallery": {"a": 1}, "explore": None, "stats": [{"label": 1}],
                     "about": [], "institution": 5}, [{"id": 7}, "bad", {"speakers": "x", "photos": None}]),
]:
    dl._load_raw = lambda v, r=raw: copy.deepcopy(r)
    dl._load_editions_raw = lambda v, e=eds: copy.deepcopy(e)
    try:
        for name, at in visit_all():
            check(not at.exception, f"{label}: {name} renders {[str(e.value)[:80] for e in at.exception]}")
    finally:
        dl._load_raw, dl._load_editions_raw = real_raw, real_ed

# ── 3. Asset paths referenced by content ─────────────────────────────────────
data = json.load(open(os.path.join(ROOT, "data.json"), encoding="utf-8"))
eds = json.load(open(os.path.join(ROOT, "content", "editions.json"), encoding="utf-8"))["editions"]
refs = [data["site"].get("hero_image"), data["site"].get("about_image")]
refs += [g.get("image") for g in data.get("gallery", [])]
refs += [v.get("image") for v in data.get("about", {}).values() if isinstance(v, dict)]
refs += [e.get("cover") for e in eds]
refs = [r for r in refs if r]
bad_paths = [r for r in refs if os.path.isabs(r) or "\\" in r or r.startswith("/")]
check(not bad_paths, f"asset paths are relative with forward slashes {bad_paths}")
missing = [r for r in refs if not os.path.exists(os.path.join(ROOT, r))]
print(f"INFO {len(missing)} of {len(refs)} referenced photos not added yet (placeholders shown): {missing}")
check(os.path.exists(os.path.join(ROOT, "assets/images/logo/icar_naarm_logo.png")), "logo file present")
for css in ["design_system", "home", "inner", "people", "gallery", "explore", "contact"]:
    check(os.path.exists(os.path.join(ROOT, f"assets/css/{css}.css")), f"stylesheet {css}.css present")

# ── 4. Deployment configuration ──────────────────────────────────────────────
cfg = tomllib.load(open(os.path.join(ROOT, ".streamlit/config.toml"), "rb"))
check(cfg["theme"]["primaryColor"].upper() == "#E62B1E", "config.toml: brand red")
check(cfg["client"]["showSidebarNavigation"] is False, "config.toml: default page list hidden")
req = [l.strip() for l in open(os.path.join(ROOT, "requirements.txt")) if l.strip() and not l.startswith("#")]
check(req == ["streamlit>=1.69,<2.0"], f"requirements.txt only needs streamlit {req}")
check(all(os.path.exists(os.path.join(ROOT, p)) for p in PAGES.values()), "entry point app.py + 7 pages exist")
tracked = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True).stdout.split()
check(".streamlit/secrets.toml" not in tracked and "submissions.json" not in tracked,
      "no secrets or submissions committed")
check(".streamlit/secrets.toml" in open(os.path.join(ROOT, ".gitignore")).read(), "secrets.toml is git-ignored")
if os.path.exists(os.path.join(ROOT, ".streamlit/secrets.toml")):
    sec = tomllib.load(open(os.path.join(ROOT, ".streamlit/secrets.toml"), "rb"))
    check(sec.get("forms", {}).get("backend") in {None, "webhook", "local", "none"}, "secrets.toml forms.backend valid")
ex = tomllib.load(open(os.path.join(ROOT, ".streamlit/secrets.example.toml"), "rb"))
check(set(ex["forms"]) >= {"backend", "webhook_url"}, "secrets.example.toml parses and documents forms")
imports = set()
for folder in ["app_pages", "components", "utils", "pages", "."]:
    for f in os.listdir(os.path.join(ROOT, folder)):
        if f.endswith(".py"):
            src = open(os.path.join(ROOT, folder, f), encoding="utf-8").read()
            for a, b in re.findall(r"^\s*(?:import\s+([A-Za-z_]\w*)|from\s+([A-Za-z_]\w*)[\w.]*\s+import\b)", src, re.M):
                imports.add(a or b)
third = imports - set(sys.stdlib_module_names) - {"streamlit", "app_pages", "components", "utils", "_fresh", "__future__"}
check(not third, f"app code imports nothing outside stdlib + streamlit {sorted(third)}")

hooks = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "check_css_hooks.py")],
                       capture_output=True, text=True)
check(hooks.returncode == 0, "every Streamlit test id used in CSS exists in the installed Streamlit "
      + " ".join(l.split()[0] for l in hooks.stdout.splitlines() if l.endswith("MISSING")))

print(f"\n{len(failures)} failure(s)")
sys.exit(1 if failures else 0)
