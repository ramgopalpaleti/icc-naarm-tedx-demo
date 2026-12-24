"""Put ONE photo from a URL into one photo slot, resized, with its credit recorded.

Usage (from tedx_site):
  python tools/add_photo.py --slot 2 --url https://naarm.org.in/.../14.jpg --kind naarm \
         --title "Director's Office, ICAR-NAARM" --page https://naarm.org.in/gallery/

--kind naarm   photo from ICAR-NAARM's own website (tag: "ICAR-NAARM photo")
--kind sample  free-licence stand-in (tag: "Sample photo")
Replaces a sample/ICAR-NAARM photo already in the slot; never replaces a real event photo.
"""
import hashlib
import io
import os
import sys
import urllib.request

from PIL import Image, ImageOps

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fetch_sample_photos import ROOT, SLOTS, load_credits, save_credits  # noqa: E402


def arg(name, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


n, url = int(arg("--slot")), arg("--url")
kind, title, page = arg("--kind", "naarm"), arg("--title", ""), arg("--page", url)
path, _, _, side = SLOTS[n - 1]
full = os.path.join(ROOT, path)
credits = load_credits()
if os.path.exists(full) and path not in credits:
    sys.exit(f"slot {n} {path} holds a real photo; not replacing it")

data = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read()
with Image.open(io.BytesIO(data)) as im:
    im = ImageOps.exif_transpose(im).convert("RGB")
    im.thumbnail((side, side))
    os.makedirs(os.path.dirname(full), exist_ok=True)
    im.save(full, "JPEG", quality=82, optimize=True, progressive=True)

source = "ICAR-NAARM website (naarm.org.in)" if kind == "naarm" else "free-licence source"
credits[path] = {"sample": True, "kind": kind, "title": title,
                 "creator": "ICAR-NAARM" if kind == "naarm" else "unknown",
                 "license": "Used with permission of ICAR-NAARM" if kind == "naarm" else "",
                 "license_url": "", "source": source, "source_url": url, "page_url": page,
                 "sha1": hashlib.sha1(open(full, "rb").read()).hexdigest()}
save_credits(credits)
print(f"slot {n} {path}: {os.path.getsize(full) // 1024} KB, {Image.open(full).size} <- {url}")
