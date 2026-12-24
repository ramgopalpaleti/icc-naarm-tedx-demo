"""About + Events tests. Run from tedx_site:  python tests/test_about_events.py"""
import copy
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import _fresh  # noqa: E402,F401  load the reload guard first, so it cannot drop our patches later

from streamlit.testing.v1 import AppTest  # noqa: E402

import utils.data_loader as dl  # noqa: E402

failures = []


def check(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        failures.append(msg)


def open_page(page, editions=None, query=None):
    real = dl._load_editions_raw
    if editions is not None:
        dl._load_editions_raw = lambda v: copy.deepcopy(editions)
    try:
        at = AppTest.from_file(os.path.join(ROOT, "app.py"), default_timeout=60)
        at.run()
        at.switch_page(page)
        if query:
            for k, v in query.items():
                at.query_params[k] = v
        at.run()
    finally:
        dl._load_editions_raw = real
    html = "".join(m.value or "" for m in at.markdown)
    links = [(el.proto.label, el.proto.page, el.proto.query_string) for el in at.get("page_link")]
    return at, html, links


# ── About ────────────────────────────────────────────────────────────────────
at, html, links = open_page("pages/1_About.py")
check(not at.exception, f"About renders {[str(e.value) for e in at.exception]}")
i_ted, i_tedx, i_local = html.find("About TED<"), html.find("About TEDx<"), html.find("About TEDx ICAR-NAARM<")
check(-1 < i_ted < i_tedx < i_local, "order: About TED -> About TEDx -> About TEDx ICAR-NAARM")
for text in ["1984", 'Ideas <span class="hl">Worth</span> Spreading', "TEDx was created in 2009",
             "independently", "established by the Indian Council of Agricultural Research",
             "Vision", "Mission", "What we set out to do"]:
    check(text in html, f"About shows '{text}'")
objectives = json.load(open(os.path.join(ROOT, "data.json"), encoding="utf-8"))["objectives"]
check(all(o in html for o in objectives), f"About lists all {len(objectives)} objectives")
photos = html.count("photo coming soon") + html.count('class="sample-tag"')
check(photos == 3, f"3 large photo slots, each a marked sample or an honest placeholder (got {photos})")
check('href="https://www.ted.com/about" target="_blank"' in html, "ted.com/about link opens new tab")
check(("Explore Our Event", "Events", "") in links and ("Get Involved", "Contact", "") in links,
      "About buttons -> Events and Contact")

# ── Events: real data (one upcoming edition, nothing confirmed yet) ──────────
at, html, links = open_page("pages/2_Events.py")
check(not at.exception, f"Events renders {[str(e.value) for e in at.exception]}")
for text in ["Edition 01", "Upcoming", "Theme to be announced", "Line-up to be announced",
             "Schedule to be announced", "Photographs &amp; videos", "Past editions", "Edition 01 is our first"]:
    check(text in html, f"Events shows '{text}'")
check("09:00" not in html and "Ideas That Grow" not in html, "no invented schedule or theme")
check(not any(b.label == "Register Now" for b in at.get("link_button")), "no Register button without a link")
check(("Get Notified", "Contact", "") in links, "Get Notified -> Contact")

# ── Events: archive with past editions, filters, detail view ─────────────────
eds = [
    {"id": "03", "number": "03", "status": "upcoming", "title": "TEDx ICAR-NAARM — Edition 03",
     "registration_url": "https://example.com/reg"},
    {"id": "02", "number": "02", "status": "past", "theme": "Test Theme B", "year": "2026",
     "schedule": [{"time": "10:00", "item": "Talks"}], "photos": [{"image": "missing.jpg", "caption": "Cap"}],
     "speakers": [{"name": "Test Speaker", "designation": "Role"}]},
    {"id": "01", "number": "01", "status": "past", "theme": "Test Theme A", "year": "2025"},
]
_real = dl._load_editions_raw
dl._load_editions_raw = lambda v: copy.deepcopy(eds)  # stays on for the filter reruns below
at, html, links = open_page("pages/2_Events.py")
check(not at.exception, "Events renders with 3 editions")
check("Edition 03" in html and "Opens soon" not in html, "current = upcoming edition 03, registration open")
reg = [b for b in at.get("link_button") if b.label == "Register Now"]
check(len(reg) == 1 and reg[0].proto.url == "https://example.com/reg", "Register uses the configured link")
explore = sorted(q for lab, pg, q in links if lab == "Explore edition" and pg == "Events")
check(explore == ["edition=01", "edition=02"], f"archive cards link to their own detail view {explore}")

at.selectbox(key="arch_year").set_value("2026").run()
html = "".join(m.value or "" for m in at.markdown)
check("Test Theme B" in html and "Test Theme A" not in html, "year filter keeps only 2026")
at.selectbox(key="arch_year").set_value("All years").run()
at.text_input(key="arch_q").input("Theme A").run()
html = "".join(m.value or "" for m in at.markdown)
check("Test Theme A" in html and "Test Theme B" not in html, "search filter works")
dl._load_editions_raw = _real

at, html, links = open_page("pages/2_Events.py", editions=eds, query={"edition": "02"})
check(not at.exception, "detail view ?edition=02 renders")
for text in ["Past edition", "Test Theme B", "Test Speaker", "Talks", "Cap", "Registration for this edition has closed"]:
    check(text in html, f"detail view shows '{text}'")
check(("All editions", "Events", "") in links, "detail view has a way back to all editions")
check(not any(b.label == "Register Now" for b in at.get("link_button")), "past edition has no Register button")

at, html, links = open_page("pages/2_Events.py", editions=eds, query={"edition": "99"})
check(not at.exception and any("not found" in w.value for w in at.warning), "unknown edition shows a friendly warning")

print(f"\n{len(failures)} failure(s)")
sys.exit(1 if failures else 0)
