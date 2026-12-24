"""Image helpers: local path -> data URI (cached), remote URL passes through."""
from __future__ import annotations

import base64
import logging
import os
from functools import lru_cache

log = logging.getLogger("tedx.assets")

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOGO_PATH = "assets/images/logo/icar_naarm_logo.png"
MAX_INLINE_BYTES = 1_500_000  # larger files are skipped: run tools/optimize_images.py

_MIME = {
    ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
    ".webp": "image/webp", ".gif": "image/gif", ".svg": "image/svg+xml",
}


@lru_cache(maxsize=256)
def _encode(path: str, mtime: float, size: int) -> str:  # mtime/size bust the cache on change
    with open(path, "rb") as f:
        data = f.read()
    mime = _MIME.get(os.path.splitext(path)[1].lower(), "image/jpeg")
    return f"data:{mime};base64,{base64.b64encode(data).decode()}"


def img_src(image: str) -> str:
    """Return a usable src, or "" when the image is missing/unreadable (caller shows a placeholder)."""
    if not image or not isinstance(image, str):
        return ""
    if image.startswith(("http://", "https://", "data:")):
        return image
    path = image if os.path.isabs(image) else os.path.join(BASE, image)
    try:
        st_ = os.stat(path)
    except OSError:
        return ""
    if st_.st_size > MAX_INLINE_BYTES:
        log.warning("image %s is %d KB; optimise it (tools/optimize_images.py)", image, st_.st_size // 1024)
        return ""
    try:
        return _encode(path, st_.st_mtime, st_.st_size)
    except OSError as exc:
        log.warning("cannot read image %s: %s", image, exc)
        return ""


def logo_src() -> str:
    return img_src(LOGO_PATH)


# ── Sample photos (stand-ins until real event photos are added) ────────────
CREDITS_PATH = os.path.join(BASE, "assets", "images", "SAMPLE_CREDITS.json")


@lru_cache(maxsize=4)
def _credits(mtime: float) -> dict:
    import json
    try:
        with open(CREDITS_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def sample_credit(image: str) -> dict | None:
    """Credit info when `image` is still a downloaded sample, else None.

    A file replaced by a real photo stops counting as a sample automatically
    (its checksum no longer matches the recorded one)."""
    if not image or image.startswith(("http://", "https://", "data:")):
        return None
    try:
        info = _credits(os.stat(CREDITS_PATH).st_mtime).get(image.replace("\\", "/"))
    except OSError:
        return None
    if not info:
        return None
    path = os.path.join(BASE, image)
    try:
        import hashlib
        st_ = os.stat(path)
        if _sha1(path, st_.st_mtime, st_.st_size) != info.get("sha1"):
            return None
    except OSError:
        return None
    return info


@lru_cache(maxsize=64)
def _sha1(path: str, mtime: float, size: int) -> str:
    import hashlib
    with open(path, "rb") as f:
        return hashlib.sha1(f.read()).hexdigest()


def sample_tag(image: str) -> str:
    """Small corner tag that labels a sample photo and links to its credit."""
    import html as _html
    info = sample_credit(image)
    if not info:
        return ""
    who = _html.escape(f'{info.get("creator", "unknown")} · {info.get("license", "")} · {info.get("source", "")}', quote=True)
    href = _html.escape(info.get("page_url") or info.get("license_url") or "#", quote=True)
    label, note = sample_label(info)
    return (f'<a class="sample-tag" href="{href}" target="_blank" rel="noopener" '
            f'title="{_html.escape(note, quote=True)} Credit: {who}">{label}</a>')


def sample_label(info: dict) -> tuple[str, str]:
    """(tag text, honest note) for a stand-in photo."""
    if info.get("kind") == "naarm":
        return "ICAR-NAARM photo", "Photo from ICAR-NAARM's website, not from a TEDx event."
    return "Sample photo", "Sample photo, not from TEDx ICAR-NAARM."
