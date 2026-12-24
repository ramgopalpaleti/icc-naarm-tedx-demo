"""Speakers + Our Team tests. Run from tedx_site:  python tests/test_people.py"""
import copy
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


def start(page, query=None):
    at = AppTest.from_file(os.path.join(ROOT, "app.py"), default_timeout=60)
    at.run()
    at.switch_page(page)
    for k, v in (query or {}).items():
        at.query_params[k] = v
    at.run()
    return at


def html(at):
    return "".join(m.value or "" for m in at.markdown)


def links(at):
    return [(el.proto.label, el.proto.page, el.proto.query_string) for el in at.get("page_link")]


# ── Speakers: real data (none confirmed) ─────────────────────────────────────
at = start("pages/3_Speakers.py")
h = html(at)
check(not at.exception, f"Speakers renders {[str(e.value) for e in at.exception]}")
check('Meet the Voices <span class="hl">Behind the Ideas.</span>' in h, "heading: Meet the Voices Behind the Ideas")
check(h.count("To be announced") == 3 and "Speaker One" not in h, "3 empty seats, no invented speakers")
check(("Suggest a Speaker", "Contact", "form=speaker") in links(at), "Suggest a Speaker -> Contact (speaker form)")

# ── Speakers: with test data ─────────────────────────────────────────────────
eds = [
    {"id": "02", "number": "02", "status": "upcoming", "year": "2027", "speakers": [
        {"name": "Asha Test", "designation": "Scientist", "organisation": "Org A", "bio": "Bio A",
         "topic": "Talk A", "talk_url": "https://www.youtube.com/watch?v=test"},
        {"name": "Ravi Test", "designation": "Farmer", "organisation": "Org B", "topic": "Talk B"}]},
    {"id": "01", "number": "01", "status": "past", "year": "2026", "speakers": [
        {"name": "Meera Test", "designation": "Designer", "organisation": "Org C", "topic": "Talk C"}]},
]
real = dl._load_editions_raw
dl._load_editions_raw = lambda v: copy.deepcopy(eds)
try:
    at = start("pages/3_Speakers.py")
    h = html(at)
    check(not at.exception, "directory renders with 3 speakers")
    for text in ["Asha Test", "Scientist", "Org A", "Talk A", "Bio A", "Edition 02 · 2027", "Edition 01 · 2026",
                 "3 of 3 speakers"]:
        check(text in h, f"card shows '{text}'")
    profiles = sorted(q for lab, pg, q in links(at) if lab == "View profile")
    check(profiles == ["speaker=01-meera-test", "speaker=02-asha-test", "speaker=02-ravi-test"],
          f"each card links to its own profile {profiles}")

    at.text_input(key="sp_q").input("asha").run()
    h = html(at)
    check("Asha Test" in h and "Ravi Test" not in h and "1 of 3 speakers" in h, "search by name")
    at.text_input(key="sp_q").input("").run()
    at.selectbox(key="sp_ed").set_value("Edition 01 · 2026").run()
    h = html(at)
    check("Meera Test" in h and "Asha Test" not in h, "filter by edition")
    at.text_input(key="sp_q").input("nobody").run()
    check("No speakers match" in html(at), "no-match message")

    at = start("pages/3_Speakers.py", {"speaker": "02-asha-test"})
    h = html(at)
    check(not at.exception and "profile-name" in h and "Asha Test" in h and "Talk A" in h, "profile view")
    talk = [b for b in at.get("link_button") if "Watch the talk" in b.label]
    check(len(talk) == 1 and talk[0].proto.url.endswith("v=test"), "published talk link")
    check(("All speakers", "Speakers", "") in links(at), "profile has back link")
    check(("View Edition 02", "Events", "edition=02") in links(at), "profile links to its edition")

    at = start("pages/3_Speakers.py", {"speaker": "02-ravi-test"})
    check(not any("Watch the talk" in b.label for b in at.get("link_button")), "no talk button without a link")

    at = start("pages/3_Speakers.py", {"speaker": "nope"})
    check(not at.exception and any("not found" in w.value for w in at.warning), "unknown profile warns")
finally:
    dl._load_editions_raw = real

# ── Our Team: real data (categories only) ────────────────────────────────────
at = start("pages/4_Our_Team.py")
h = html(at)
check(not at.exception, f"Our Team renders {[str(e.value) for e in at.exception]}")
check('The People <span class="hl">Behind the Platform.</span>' in h, "heading: The People Behind the Platform")
cats = ["Organising Committee", "Core Team", "Curation and Speaker Relations", "Design and Media",
        "Marketing and Outreach", "Operations and Logistics", "Volunteers"]
pos = [h.find(f'<h2 class="ds-h2">{c}</h2>') for c in cats]
check(all(p > -1 for p in pos) and pos == sorted(pos), "7 categories in the required order")
check(h.count("Team to be announced") == 7, "each empty category says to be announced")
check("Member One" not in h, "no invented team members")
for c in cats:
    anchor = c.lower().replace(" ", "-")
    check(f'href="#{anchor}"' in h and f'id="{anchor}"' in h, f"quick link jumps to {c}")
check(("Join Our Team", "Contact", "form=team") in links(at), "Join Our Team -> Contact (team form)")

# ── Our Team: with test members ──────────────────────────────────────────────
real_raw = dl._load_raw
base = copy.deepcopy(real_raw(dl._SCHEMA_VERSION))
base["team"][0]["members"] = [{"name": "Lead Test", "position": "Convenor", "intro": "Intro text"}]
dl._load_raw = lambda v: copy.deepcopy(base)
try:
    at = start("pages/4_Our_Team.py")
    h = html(at)
    check(not at.exception and "Lead Test" in h and "Convenor" in h and "Intro text" in h,
          "member card shows name, position, introduction")
    check("1 member" in h and h.count("Team to be announced") == 6, "member count and remaining empty states")
    check("Photo coming soon" in h, "missing photo shows placeholder")
finally:
    dl._load_raw = real_raw

print(f"\n{len(failures)} failure(s)")
sys.exit(1 if failures else 0)
