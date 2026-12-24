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
