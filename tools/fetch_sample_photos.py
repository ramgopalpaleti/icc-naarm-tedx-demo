"""Fetch ONE free-licence sample photo into one photo slot.

Usage (from tedx_site):
    python tools/fetch_sample_photos.py --list            show slots and status
    python tools/fetch_sample_photos.py --slot 3          fill slot 3 only
    python tools/fetch_sample_photos.py --slot 3 --force  replace that sample

Sources, used in turn (slot 1 -> Wikimedia Commons, slot 2 -> Openverse, ...),
each falling back to the other:
  - Wikimedia Commons API  (public domain, CC0, CC BY, CC BY-SA)
  - Openverse API          (CC0, Public Domain Mark)
Every photo's creator, licence and page are saved in
assets/images/SAMPLE_CREDITS.json; the site shows them as "Sample photo" credits.
Real photos you add later are never overwritten.
"""
import hashlib
import io
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

from PIL import Image, ImageOps

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CREDITS = os.path.join(ROOT, "assets", "images", "SAMPLE_CREDITS.json")
UA = "TEDxICARNAARM-site/1.0 (https://github.com/ramgopalpaleti/icc-naarm-tedx-demo)"
TIMEOUT = 15
SLOTS = [  # (path, search words to try in order, shape, longest side)
    ("assets/images/hero/hero.jpg",           ["stage spotlight", "concert stage", "auditorium stage"], "wide", 2000),
    ("assets/images/hero/about.jpg",          ["university campus", "campus building", "library building"], "wide", 1400),
    ("assets/images/events/edition01.jpg",    ["microphone", "microphone stage", "podium"], "tall", 1400),
    ("assets/images/about/ted.jpg",           ["lecture", "podium speech", "presentation"], "tall", 1400),
    ("assets/images/about/tedx.jpg",          ["audience", "lecture hall", "seminar"], "wide", 1400),
    ("assets/images/about/campus.jpg",        ["agriculture field", "rice field", "crop field"], "wide", 1400),
    ("assets/images/gallery/stage.jpg",       ["conference stage", "presentation stage", "keynote"], "wide", 1600),
    ("assets/images/gallery/speakers.jpg",    ["public speaking", "speaker microphone", "speech"], "tall", 1600),
    ("assets/images/gallery/backstage.jpg",   ["stage lighting", "sound engineer", "event setup"], "wide", 1600),
    ("assets/images/gallery/audience.jpg",    ["conference audience", "audience", "crowd hall"], "wide", 1600),
    ("assets/images/gallery/performance.jpg", ["concert", "dance performance", "music stage"], "wide", 1600),
    ("assets/images/gallery/highlights.jpg",  ["conference hall", "auditorium", "convention"], "wide", 1600),
]
# no other events' branding, named speakers, artworks or historic pictures
AVOID = re.compile(r"ted[x ]|tedx|speaking at|portrait|painting|engraving|drawing|sultan|king|queen|"
                   r"(?<!\d)1[89]\d\d(?!\d)|nasa|flag|contact sheet|president|library_of|military|"
                   r"army|navy|cycling|rider|election|rally|protest|church|mosque|temple", re.I)
FREE_COMMONS = re.compile(r"^(public domain|pd|cc0|cc by(-sa)? ?[1-4]\.0)", re.I)


def fetch(url, accept="*/*"):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": accept})
    with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
        return r.read()


def strip_html(s):
    return re.sub(r"<[^>]+>", "", s or "").strip()


# ── Sources: each yields candidates {url, creator, license, license_url, page_url, title, source}

def from_commons(query):
    params = {"action": "query", "format": "json", "generator": "search", "gsrnamespace": "6",
              "gsrsearch": f"filetype:bitmap {query}", "gsrlimit": "15", "prop": "imageinfo",
              "iiprop": "url|extmetadata|size", "iiurlwidth": "1600"}
    url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(params)
    data = json.loads(fetch(url, "application/json"))
    if not data.get("query"):  # Commons sometimes answers empty under load: one retry
        time.sleep(3)
        data = json.loads(fetch(url, "application/json"))
    for page in sorted(data.get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 99)):
        info = (page.get("imageinfo") or [{}])[0]
        meta = info.get("extmetadata", {})
        lic = strip_html(meta.get("LicenseShortName", {}).get("value"))
        if not FREE_COMMONS.match(lic) or info.get("width", 0) < 900 or AVOID.search(page.get("title", "")):
            continue
        yield {"url": info.get("thumburl") or info.get("url"), "title": page.get("title", ""),
               "creator": strip_html(meta.get("Artist", {}).get("value")) or "unknown",
               "license": lic, "license_url": strip_html(meta.get("LicenseUrl", {}).get("value")),
               "page_url": info.get("descriptionurl", ""), "source": "Wikimedia Commons",
               "width": info.get("width", 0), "height": info.get("height", 0)}


def from_openverse(query):
    params = {"q": query, "license": "cc0,pdm", "category": "photograph", "page_size": "15"}
    data = json.loads(fetch("https://api.openverse.org/v1/images/?" + urllib.parse.urlencode(params),
                            "application/json"))
    for item in data.get("results", []):
        if item.get("mature") or "stocksnap" in item.get("url", "") or AVOID.search(item.get("title") or ""):
            continue
        yield {"url": item["url"], "title": item.get("title") or "",
               "creator": item.get("creator") or "unknown",
               "license": f"{item.get('license', '').upper()} {item.get('license_version') or ''}".strip(),
               "license_url": item.get("license_url") or "", "page_url": item.get("foreign_landing_url") or "",
               "source": f"Openverse ({item.get('source') or item.get('provider')})",
               "width": item.get("width") or 0, "height": item.get("height") or 0}


def from_nasa(query):
    """NASA Image and Video Library: US-government works, public domain."""
    url = "https://images-api.nasa.gov/search?" + urllib.parse.urlencode({"q": query, "media_type": "image"})
    items = json.loads(fetch(url, "application/json")).get("collection", {}).get("items", [])[:12]
    for item in items:
        meta = (item.get("data") or [{}])[0]
        nasa_id, title = meta.get("nasa_id", ""), meta.get("title", "")
        if not nasa_id or AVOID.search(title) or re.search(r"\blogo\b|astronaut", title, re.I):
            continue
        try:
            assets = json.loads(fetch(f"https://images-api.nasa.gov/asset/{urllib.parse.quote(nasa_id)}",
                                      "application/json"))["collection"]["items"]
        except Exception:
            continue
        hrefs = [a["href"] for a in assets if a.get("href", "").lower().endswith(".jpg")]
        best = next((h for tag in ("~large", "~medium", "~orig") for h in hrefs if tag in h), None)
        if best:
            yield {"url": best.replace("http://", "https://"), "title": title,
                   "creator": meta.get("photographer") or meta.get("center") or "NASA",
                   "license": "Public domain (NASA)", "license_url": "https://www.nasa.gov/nasa-brand-center/images-and-media/",
                   "page_url": f"https://images.nasa.gov/details/{nasa_id}", "source": "NASA Image Library",
                   "width": 0, "height": 0}


# NASA (from_nasa) is kept for reference but not used: its event photos carry
# US flags and NASA insignia, which do not suit an Indian TEDx site.
SOURCES = [("Wikimedia Commons", from_commons), ("Openverse", from_openverse)]


def shape_ok(c, shape):
    w, h = c.get("width") or 0, c.get("height") or 0
    if not w or not h:
        return True
    return w >= h if shape == "wide" else h >= w * 0.9


def load_credits():
    return json.load(open(CREDITS, encoding="utf-8")) if os.path.exists(CREDITS) else {}


def save_credits(credits):
    with open(CREDITS, "w", encoding="utf-8") as f:
        json.dump(credits, f, indent=2, ensure_ascii=False)


def fill(n, force=False):
    path, queries, shape, side = SLOTS[n - 1]
    if "--query" in sys.argv:  # e.g. --query "conference audience seated"
        queries = [sys.argv[sys.argv.index("--query") + 1]]
    full = os.path.join(ROOT, path)
    credits = load_credits()
    if os.path.exists(full) and not (force and path in credits):
        print(f"slot {n} {path}: already has a {'sample' if path in credits else 'real'} photo, skipped")
        return True
    used = {c["source_url"] for c in credits.values()}
    main, extra = SOURCES[:2], SOURCES[2:]  # NASA is off-theme too often: fallback only
    k = (n - 1) % len(main)
    order = main[k:] + main[:k] + extra  # alternate Commons / Openverse slot by slot
    if "--source" in sys.argv:  # e.g. --source commons
        want = sys.argv[sys.argv.index("--source") + 1].lower()
        order = [s for s in SOURCES if want in s[0].lower()] or order
    attempts = [(name, src, q) for name, src in order for q in queries]
    down = set()
    for name, source, query in attempts:
        if name in down:
            continue
        try:
            candidates = list(source(query))
        except (urllib.error.URLError, TimeoutError, ValueError) as exc:
            print(f"  {name}: unavailable ({exc.__class__.__name__}), trying next source")
            down.add(name)
            continue
        for c in [c for c in candidates if shape_ok(c, shape)] + [c for c in candidates if not shape_ok(c, shape)]:
            if c["url"] in used:
                continue
            try:
                with Image.open(io.BytesIO(fetch(c["url"]))) as im:
                    im = ImageOps.exif_transpose(im).convert("RGB")
                    if min(im.size) < 600:
                        continue
                    im.thumbnail((side, side))
                    os.makedirs(os.path.dirname(full), exist_ok=True)
                    im.save(full, "JPEG", quality=80, optimize=True, progressive=True)
            except Exception as exc:
                print(f"  {name}: skip one file ({exc.__class__.__name__})")
                continue
            credits[path] = {"sample": True, "title": c["title"], "creator": c["creator"][:120],
                             "license": c["license"], "license_url": c["license_url"], "source": c["source"],
                             "source_url": c["url"], "page_url": c["page_url"],
                             "sha1": hashlib.sha1(open(full, "rb").read()).hexdigest()}
            save_credits(credits)
            print(f"slot {n} {path}: {os.path.getsize(full) // 1024} KB from {c['source']} "
                  f"({c['license']}) {c['page_url']}")
            return True
        print(f"  {name}: no usable photo for '{query}'")
    print(f"slot {n} {path}: FAILED, placeholder stays")
    return False


if __name__ == "__main__":
    if "--drop" in sys.argv:  # --drop <slot>: delete a sample that does not fit
        path = SLOTS[int(sys.argv[sys.argv.index("--drop") + 1]) - 1][0]
        credits = load_credits()
        if path not in credits:
            sys.exit(f"{path} is not a sample; refusing to delete it")
        os.remove(os.path.join(ROOT, path))
        credits.pop(path)
        save_credits(credits)
        print(f"dropped sample {path}")
    elif "--move" in sys.argv:  # --move <from slot> <to slot>: reuse a sample in a better-fitting slot
        i = sys.argv.index("--move")
        src, dst = SLOTS[int(sys.argv[i + 1]) - 1][0], SLOTS[int(sys.argv[i + 2]) - 1][0]
        credits = load_credits()
        if src not in credits or os.path.exists(os.path.join(ROOT, dst)):
            sys.exit(f"cannot move: {src} is not a sample, or {dst} is taken")
        os.makedirs(os.path.dirname(os.path.join(ROOT, dst)), exist_ok=True)
        os.replace(os.path.join(ROOT, src), os.path.join(ROOT, dst))
        credits[dst] = credits.pop(src)
        save_credits(credits)
        print(f"moved {src} -> {dst}")
    elif "--list" in sys.argv:
        credits = load_credits()
        for i, (p, q, *_) in enumerate(SLOTS, 1):
            state = "sample" if p in credits else ("real" if os.path.exists(os.path.join(ROOT, p)) else "empty")
            print(f"{i:>2}. {state:<6} {p}  ({q})")
    elif "--slot" in sys.argv:
        ok = fill(int(sys.argv[sys.argv.index("--slot") + 1]), "--force" in sys.argv)
        sys.exit(0 if ok else 1)
    else:
        print(__doc__)
