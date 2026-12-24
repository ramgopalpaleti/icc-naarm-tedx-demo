"""Gallery tests. Run from tedx_site:  python tests/test_gallery.py"""
import copy
import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import _fresh  # noqa: E402,F401  load the reload guard first, so it cannot drop our patches later

from PIL import Image  # noqa: E402  (ships with Streamlit)
from streamlit.testing.v1 import AppTest  # noqa: E402

import utils.data_loader as dl  # noqa: E402

failures = []


def check(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        failures.append(msg)


def start():
    at = AppTest.from_file(os.path.join(ROOT, "app.py"), default_timeout=60)
    at.run()
    at.switch_page("pages/5_Gallery.py")
    at.run()
    return at


def html(at):
    return "".join(m.value or "" for m in at.markdown)


def with_data(gallery=None, editions=None):
    """Patch loaders; returns a restore function."""
    real_raw, real_ed = dl._load_raw, dl._load_editions_raw
    base = copy.deepcopy(real_raw(dl._SCHEMA_VERSION))
    if gallery is not None:
        base["gallery"] = gallery
    dl._load_raw = lambda v: copy.deepcopy(base)
    if editions is not None:
        dl._load_editions_raw = lambda v: copy.deepcopy(editions)

    def restore():
        dl._load_raw, dl._load_editions_raw = real_raw, real_ed
    return restore


# ── 1. Real data: six labelled slots, no photos yet ──────────────────────────
at = start()
h = html(at)
check(not at.exception, f"Gallery renders {[str(e.value) for e in at.exception]}")
check('Moments Worth <span class="hl">Remembering.</span>' in h, "heading: Moments Worth Remembering")
n_ph = h.count('ph-label">Placeholder<')
n_sample = h.count('class="sample-tag"')
check(n_ph + n_sample == 6, f"all 6 tiles are marked: {n_sample} sample photos + {n_ph} placeholders")
note = f" · {n_ph} placeholder{'s' if n_ph != 1 else ''}" if n_ph else ""
check(f"6 photos · 0 videos{note}" in h, "count states how many are placeholders")
for c in ["On the TEDx Stage", "Meet the Speakers", "Behind the Scenes", "Audience and Community",
          "Performances and Activities", "Event Highlights"]:
    check(c in h, f"category '{c}' present")
check('class="gtile tall' in h and 'class="gtile wide' in h and 'class="gtile square' in h, "mixed tile sizes (masonry)")

# Lightbox open / next / previous (wraps around)
at.button(key="open_m0").click().run()
h = html(at)
check(not at.exception and "lb-stage" in h and "1 / 6" in h, "tile opens the lightbox at 1 / 6")
check("has not been added yet" in h or "Sample photo, not from TEDx ICAR-NAARM" in h,
      "lightbox labels the photo as placeholder or as a credited sample")
at.button(key="lb_next").click().run()
check("2 / 6" in html(at), "Next -> 2 / 6")
at.button(key="lb_prev").click().run()
at.button(key="lb_prev").click().run()
check("6 / 6" in html(at), "Previous wraps around to 6 / 6")

# ── 2. Real images, editions, videos, filters ────────────────────────────────
tmp = tempfile.mkdtemp(dir=os.environ.get("KIROCREW_SCRATCH") or None)
paths = []
for i, size in enumerate([(800, 600), (600, 800), (700, 700)]):
    p = os.path.join(tmp, f"p{i}.png")
    Image.new("RGB", size, (17 * i, 40, 40)).save(p)
    paths.append(p)
gallery = [
    {"image": paths[0], "caption": "Stage A", "category": "On the TEDx Stage", "edition": "01"},
    {"image": paths[1], "caption": "Crowd B", "category": "Audience and Community", "edition": "02", "size": "tall"},
    {"image": "missing/file.jpg", "caption": "Missing C", "category": "Behind the Scenes", "edition": "02"},
    "not a dict", {}, {"type": "video"},
]
eds = [
    {"id": "02", "number": "02", "status": "past", "year": "2026",
     "photos": [{"image": paths[2], "caption": "Talk D", "category": "Meet the Speakers"}],
     "videos": [{"title": "Highlights film", "url": "https://www.youtube.com/watch?v=abc"}]},
    {"id": "01", "number": "01", "status": "past", "year": "2025"},
]
restore = with_data(gallery, eds)
try:
    at = start()
    h = html(at)
    check(not at.exception, "renders with real images, bad entries and a video")
    n_img = h.count('<div class="gtile') - h.count('ph"><span')
    check(n_img == 3, f"3 real photos shown (got {n_img})")
    check(h.count('loading="lazy"') >= 3, "photos lazy-load")
    check(h.count('ph-label">Placeholder<') == 2, "missing file + empty entry become placeholders")
    check("Stage A" in h and "Talk D" in h, "captions shown")
    check(len(at.get("video")) == 1 and "Highlights film" in h, "video rendered with caption")

    at.pills(key="gal_cat").set_value("Audience and Community").run()
    h = html(at)
    check("Crowd B" in h and "Stage A" not in h, "category filter")
    at.pills(key="gal_cat").set_value("All moments").run()
    at.selectbox(key="gal_ed").set_value("Edition 01").run()
    h = html(at)
    check("Stage A" in h and "Crowd B" not in h and len(at.get("video")) == 0, "edition filter (photos and videos)")
    at.selectbox(key="gal_ed").set_value("All editions").run()

    at.button(key="open_m0").click().run()
    check('<div class="lb-stage"><img src="data:image/png' in html(at), "lightbox shows the full photo")
finally:
    restore()

# ── 3. Empty gallery ─────────────────────────────────────────────────────────
restore = with_data([], [{"id": "01", "number": "01", "status": "upcoming"}])
try:
    at = start()
    check(not at.exception and "The gallery is empty for now" in html(at), "empty gallery shows a message, no crash")
finally:
    restore()

print(f"\n{len(failures)} failure(s)")
sys.exit(1 if failures else 0)
