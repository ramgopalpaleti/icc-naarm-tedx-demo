"""Home page tests. Run from tedx_site:  python tests/test_home.py"""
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


def run(patch=None, edition_patch=None):
    real = dl._load_raw
    real_ed = dl._load_editions_raw
    if edition_patch:
        eds = copy.deepcopy(real_ed(dl._SCHEMA_VERSION))
        edition_patch(eds[0])
        dl._load_editions_raw = lambda v: copy.deepcopy(eds)
    if patch:
        base = real(dl._SCHEMA_VERSION)
        data = copy.deepcopy(base)
        patch(data)
        dl._load_raw = lambda v: data
    try:
        at = AppTest.from_file(os.path.join(ROOT, "app.py"), default_timeout=60)
        at.run()
    finally:
        dl._load_raw = real
        dl._load_editions_raw = real_ed
    html = "".join(m.value or "" for m in at.markdown)
    links = [(el.proto.label, el.proto.page) for el in at.get("page_link")]
    return at, html, links


# ── 1. Real data (no speakers, no registration link yet) ─────────────────────
at, html, links = run()
check(not at.exception, f"home renders without errors {[str(e.value) for e in at.exception]}")

for text in ["IDEAS THAT GROW.", "PERSPECTIVES THAT INSPIRE.", "Where Ideas Meet Possibilities",
             "Explore Our Latest Edition", "Meet the Voices Behind the Ideas", "Explore Ideas",
             "Moments That Inspire", "Get Involved", "Suggest a Speaker", "Join Our Team",
             "Collaborate With Us", "operated under license from TED"]:
    check(text in html, f"shows '{text}'")

check('class="tedx-ticker"' not in html and 'class="tedx-stats"' not in html, "no ticker or stats strip")
check("Speaker One" not in html and "Speaker Two" not in html, "no invented speakers")
check(html.count("To be announced") >= 3, "speaker slots say To be announced")
check("example.org" not in html, "no placeholder email")
check('href=""' not in html, "no empty links")

for item in dl.load_data()["explore"][:4]:
    check(f'href="{item["url"]}" target="_blank"' in html, f"Explore card -> {item['url']}")

expected = {
    "Explore Our Event": "Events", "Discover Our Story": "About", "Get Notified": "Contact",
    "Explore Event": "Events", "All speakers": "Speakers", "Suggest a Speaker": "Contact",
    "Open the gallery": "Gallery", "Nominate a speaker": "Contact", "Apply to join": "Contact",
    "Propose a partnership": "Contact",
}
for label, route in expected.items():
    targets = {pg for lab, pg in links if lab == label}
    check(targets == {route}, f"button '{label}' -> /{route} (got {sorted(targets)})")
check(not any(b.label == "Register Now" for b in at.get("link_button")),
      "no Register button while no registration link exists")

# ── 2. With confirmed speakers and a registration link ───────────────────────
def with_real_details(ed):
    ed["speakers"] = [
        {"name": f"Test Person {i}", "designation": "Role", "bio": "Bio", "image": "", "talk_url": ""}
        for i in range(3)
    ]
    ed["registration_url"] = "https://example.com/register"


at, html, links = run(edition_patch=with_real_details)
check(not at.exception, "home renders with speakers and registration")
check(sum(1 for lab, pg in links if lab == "View profile" and pg == "Speakers") == 3,
      "3 speaker cards each link to /Speakers")
reg = [b for b in at.get("link_button") if b.label == "Register Now"]
check(len(reg) == 1 and reg[0].proto.url == "https://example.com/register",
      "Register button uses the configured link")
check("Get Notified" not in [lab for lab, _ in links], "Get Notified hidden once registration is open")

# ── 3. Missing data does not crash ───────────────────────────────────────────
at, html, links = run(lambda d: (d.pop("gallery"), d.pop("explore")), lambda ed: ed.pop("date"))
check(not at.exception, "home renders with gallery, explore and date missing")
check("Photos from Edition 01 will appear here" in html, "empty moments show placeholders")

print(f"\n{len(failures)} failure(s)")
sys.exit(1 if failures else 0)
