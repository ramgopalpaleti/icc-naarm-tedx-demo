"""Image helpers: local path → data-URI, with png/webp detection."""
import base64
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

_MIME = {
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
    ".gif": "image/gif",
    ".svg": "image/svg+xml",
}


def img_src(image: str) -> str:
    if not image:
        return ""
    if image.startswith(("http://", "https://", "data:")):
        return image
    path = image if os.path.isabs(image) else os.path.join(BASE, image)
    if not os.path.exists(path):
        return ""
    ext = os.path.splitext(path)[1].lower()
    mime = _MIME.get(ext, "image/jpeg")
    with open(path, "rb") as f:
        return f"data:{mime};base64,{base64.b64encode(f.read()).decode()}"


def logo_src() -> str:
    return img_src("assets/images/logo/icar_naarm_logo.png") or img_src("assets/icar_naarm_logo.png")
