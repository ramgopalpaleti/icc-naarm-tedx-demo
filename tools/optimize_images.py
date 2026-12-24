"""Shrink site photos so pages stay fast.

Usage (from tedx_site):  python tools/optimize_images.py [--dry-run]

Every JPEG/PNG/WebP under assets/images/ (except the logo) is resized so its
longest side is at most 1600 px and re-saved (JPEG quality 82, PNG optimised).
Files already small enough are left untouched. Originals are overwritten, so
keep your full-size originals elsewhere.
"""
import os
import sys

from PIL import Image, ImageOps  # Pillow ships with Streamlit

ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "images")
MAX_SIDE, TARGET_BYTES = 1600, 400_000
dry = "--dry-run" in sys.argv

changed = 0
for folder, _, files in os.walk(ROOT):
    if os.path.basename(folder) == "logo":
        continue
    for name in files:
        ext = os.path.splitext(name)[1].lower()
        if ext not in {".jpg", ".jpeg", ".png", ".webp"}:
            continue
        path = os.path.join(folder, name)
        before = os.path.getsize(path)
        with Image.open(path) as im:
            im = ImageOps.exif_transpose(im)
            if max(im.size) <= MAX_SIDE and before <= TARGET_BYTES:
                continue
            im.thumbnail((MAX_SIDE, MAX_SIDE))
            if dry:
                print(f"would resize {path} ({before // 1024} KB) -> {im.size}")
                continue
            if ext in {".jpg", ".jpeg"}:
                im.convert("RGB").save(path, "JPEG", quality=82, optimize=True, progressive=True)
            elif ext == ".png":
                im.save(path, "PNG", optimize=True)
            else:
                im.save(path, "WEBP", quality=82)
        changed += 1
        print(f"{path}: {before // 1024} KB -> {os.path.getsize(path) // 1024} KB")
print(f"{changed} image(s) {'to change' if dry else 'optimised'}.")
