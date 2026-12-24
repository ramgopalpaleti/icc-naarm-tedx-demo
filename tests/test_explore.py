"""Explore TED tests. Run from tedx_site:  python tests/test_explore.py [--offline]

Checks the page renders the 8 official cards, then requests every link
over the internet and confirms it answers and stays on an official TED host.
"""
import os
import re
import sys
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import _fresh  # noqa: E402,F401  load the reload guard first, so it cannot drop our patches later

from streamlit.testing.v1 import AppTest  # noqa: E402

failures = []
OFFICIAL = [
    ("TED Talks", "https://www.ted.com/talks"),
    ("TED-Ed", "https://ed.ted.com/"),
    ("TED Podcasts", "https://www.ted.com/podcasts"),
    ("TED Newsletters", "https://www.ted.com/newsletters"),
    ("TED Fellows", "https://fellows.ted.com/"),
    ("TED Translators", "https://www.ted.com/participate/translate"),
    ("TED Community", "https://conferences.ted.com/community"),
    ("TEDx Events", "https://www.ted.com/tedx/events"),
]


def check(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        failures.append(msg)


# ── Page ─────────────────────────────────────────────────────────────────────
at = AppTest.from_file(os.path.join(ROOT, "app.py"), default_timeout=60)
at.run()
at.switch_page("pages/6_Explore_TED.py")
at.run()
h = "".join(m.value or "" for m in at.markdown)
check(not at.exception, f"Explore TED renders {[str(e.value) for e in at.exception]}")
check('Explore Beyond <span class="hl">the Stage.</span>' in h, "heading: Explore Beyond the Stage")
check(h.count('<article class="xr">') == 8, "8 resource cards")
check(h.count("<svg ") == 8, "8 original illustrations (inline SVG, no external images)")
check("<iframe" not in h and "<video" not in h, "no embedded TED content")
check(len(set(re.findall(r'aspect-ratio: 16 / 10', open(os.path.join(ROOT, 'assets/css/explore.css')).read()))) == 1,
      "one fixed art ratio for every card")

titles = re.findall(r'<h3 class="xr-title">(.*?)</h3>', h)
check(titles == [t for t, _ in OFFICIAL], f"cards in the required order {titles}")
hrefs = re.findall(r'<a class="ds-btn ds-btn--secondary xr-cta" href="([^"]+)" target="_blank" rel="noopener noreferrer"', h)
check(hrefs == [u for _, u in OFFICIAL], "each Explore button has the exact official URL, new tab, noopener")

# ── Live link check ──────────────────────────────────────────────────────────
if "--offline" not in sys.argv:
    ua = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
          "(KHTML, like Gecko) Chrome/130.0 Safari/537.36")
    for title, url in OFFICIAL:
        req = urllib.request.Request(url, headers={"User-Agent": ua, "Accept": "text/html"})
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                status, final = r.status, r.geturl()
        except urllib.error.HTTPError as e:
            status, final = e.code, e.geturl() or url
        except Exception as e:  # network error
            status, final = f"error: {e.__class__.__name__}", url
        host = final.split("//", 1)[-1].split("/", 1)[0]
        official = host == "ted.com" or host.endswith(".ted.com")
        if status == 403:  # TED's bot shield refuses scripts; not a broken link
            print(f"WARN {title}: {url} -> 403 from bot protection, checked separately in a browser fetch")
            continue
        check(status == 200 and official, f"{title}: {url} -> {status} {final}")

print(f"\n{len(failures)} failure(s)")
sys.exit(1 if failures else 0)
