"""
Design-system components for TEDx ICAR-NAARM.

Every helper returns an HTML string (so helpers can be nested) and has a
`render_*` twin, or is passed to `show()`, to put it on the page.
All user text is escaped. All classes come from assets/css/design_system.css.
"""
from __future__ import annotations

import html
import logging
import os
import re
from functools import lru_cache

import streamlit as st

from utils.assets import img_src, sample_tag

log = logging.getLogger("tedx.ui")

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSS_PATH = os.path.join(BASE, "assets", "css", "design_system.css")
FONTS_URL = (
    "https://fonts.googleapis.com/css2?"
    "family=Inter:wght@400;500;600;700;800&family=Manrope:wght@600;700;800&display=swap"
)
CSS_MARKER = "--tedx-red"  # tests check for this token


def _e(text: object) -> str:
    return html.escape(str(text or ""), quote=True)


# ── Loading ──────────────────────────────────────────────────────────────────

def _compact(css: str) -> str:
    """Drop comments and blank lines.

    st.markdown treats a blank line as the end of an HTML block, so any
    blank line inside the CSS would leak the rest of it onto the page.
    """
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    return "\n".join(line.strip() for line in css.splitlines() if line.strip())


@lru_cache(maxsize=1)
def _read_css() -> str:
    try:
        with open(CSS_PATH, "r", encoding="utf-8") as f:
            css = _compact(f.read())
        log.info("design system loaded (%d bytes)", len(css))
        return css
    except OSError as exc:
        log.error("design_system.css missing: %s", exc)
        return ""


def design_system_fragment() -> str:
    """The exact HTML injected on each page. It must start with <style>."""
    css = _read_css()
    if not css:
        return ""
    return f"<style>\n@import url('{FONTS_URL}');\n{css}\n</style>"


def inject_style(style_html: str) -> None:
    """Add a <style>…</style> block without taking any space on the page.

    st.html with style-only content goes to Streamlit's hidden event container
    (Streamlit >= 1.39), so it never leaves a blank gap like st.markdown does.
    """
    st.html(style_html)


def load_design_system() -> bool:
    """Inject fonts + design-system CSS. Returns False if the file is missing."""
    fragment = design_system_fragment()
    if not fragment:
        return False
    inject_style(fragment)
    return True


@lru_cache(maxsize=8)
def _read_extra_css(name: str) -> str:
    path = os.path.join(BASE, "assets", "css", name)
    try:
        with open(path, "r", encoding="utf-8") as f:
            return _compact(f.read())
    except OSError as exc:
        log.error("stylesheet %s missing: %s", name, exc)
        return ""


def load_css(name: str) -> bool:
    """Inject a page stylesheet from assets/css/ (same safe format as the system)."""
    css = _read_extra_css(name)
    if css:
        inject_style(f"<style>\n{css}\n</style>")
    return bool(css)


def page_button(label: str, page: str, key: str, kind: str = "p",
                query_params: dict | None = None) -> None:
    """A real st.page_link styled as a button. kind: p | s | l | g."""
    with st.container(key=f"btn{kind}_{key}", width="content"):
        if query_params:
            st.page_link(page, label=label, query_params=query_params)
        else:
            st.page_link(page, label=label)


def show(fragment: str) -> None:
    """Render any HTML fragment built with the helpers below."""
    st.markdown(fragment, unsafe_allow_html=True)


# ── Typography ───────────────────────────────────────────────────────────────

def eyebrow(text: str) -> str:
    return f'<p class="ds-eyebrow">{_e(text)}</p>'


def heading(text: str, level: int = 2, accent: str = "") -> str:
    """level 0 = display, 1-4 = h1-h4. `accent` is appended in red."""
    tag = "h1" if level <= 1 else f"h{min(level, 4)}"
    cls = "ds-display" if level == 0 else f"ds-h{max(level, 1)}"
    tail = f' <span class="ds-accent">{_e(accent)}</span>' if accent else ""
    return f'<{tag} class="{cls}">{_e(text)}{tail}</{tag}>'


def lead(text: str) -> str:
    return f'<p class="ds-lead">{_e(text)}</p>'


def body(text: str) -> str:
    return f'<p class="ds-body">{_e(text)}</p>'


def section_head(label: str, title: str, sub: str = "", accent: str = "") -> str:
    parts = [eyebrow(label) if label else "", heading(title, 2, accent), lead(sub) if sub else ""]
    return f'<div class="ds-section-head">{"".join(parts)}</div>'


# ── Buttons & links ──────────────────────────────────────────────────────────

def button(label: str, href: str, variant: str = "primary", new_tab: bool | None = None) -> str:
    """variant: primary | secondary | ghost. External links open a new tab."""
    if variant not in {"primary", "secondary", "ghost"}:
        log.warning("unknown button variant %r, using primary", variant)
        variant = "primary"
    external = href.startswith(("http://", "https://", "mailto:"))
    blank = new_tab if new_tab is not None else external and not href.startswith("mailto:")
    target = ' target="_blank" rel="noopener"' if blank else ' target="_self"'
    return f'<a class="ds-btn ds-btn--{variant}" href="{_e(href)}"{target}>{_e(label)}</a>'


def button_row(*buttons: str) -> str:
    return f'<div class="ds-btn-row">{"".join(buttons)}</div>'


def link(label: str, href: str) -> str:
    target = ' target="_blank" rel="noopener"' if href.startswith("http") else ' target="_self"'
    return f'<a class="ds-link" href="{_e(href)}"{target}>{_e(label)}</a>'


# ── Images ───────────────────────────────────────────────────────────────────

_RATIOS = {"1x1", "4x3", "3x4", "4x5", "16x9", "21x9"}


def image(src: str, alt: str, ratio: str = "4x3", mono: bool = False,
          zoom: bool = True, placeholder: str = "Photo coming soon") -> str:
    """Fixed-ratio image with a safe placeholder when the file is missing."""
    ratio = ratio if ratio in _RATIOS else "4x3"
    url = img_src(src)
    if not url:
        if src:
            log.warning("image not found: %s", src)
        return (f'<div class="ds-ratio ds-ratio--{ratio}">'
                f'<div class="ds-img-placeholder" role="img" aria-label="{_e(alt)}">{_e(placeholder)}</div></div>')
    cls = "ds-img--mono" if mono else ""
    hover = " ds-hover-zoom" if zoom else ""
    return (f'<div class="ds-ratio ds-ratio--{ratio}{hover}">'
            f'<img class="{cls}" src="{url}" alt="{_e(alt)}" loading="lazy">{sample_tag(src)}</div>')


# ── Cards ────────────────────────────────────────────────────────────────────

def card(title: str, text: str = "", meta: str = "", href: str = "", cta: str = "",
         media: str = "", variant: str = "", number: str = "") -> str:
    """variant: '' | flat | inverse | accent. `media` is an image() fragment."""
    mods = " ".join(f"ds-card--{v}" for v in variant.split() if v)
    parts = []
    if media:
        parts.append(f'<div class="ds-card__media">{media}</div>')
    if number:
        parts.append(f'<p class="ds-card__number">{_e(number)}</p>')
    if meta:
        parts.append(f'<p class="ds-card__meta">{_e(meta)}</p>')
    parts.append(f'<h3 class="ds-card__title">{_e(title)}</h3>')
    if text:
        parts.append(f'<p class="ds-card__body">{_e(text)}</p>')
    if href:
        parts.append(f'<div style="margin-top:var(--sp-4)">{button(cta or "Learn more", href, "ghost")}</div>')
    return f'<div class="ds-card {mods}">{"".join(parts)}</div>'


def stat(value: str, label: str) -> str:
    return (f'<div class="ds-stat"><div class="ds-stat__value">{_e(value)}</div>'
            f'<div class="ds-stat__label">{_e(label)}</div></div>')


def tag(text: str, accent: bool = False) -> str:
    return f'<span class="ds-tag{" ds-tag--accent" if accent else ""}">{_e(text)}</span>'


# ── Layout ───────────────────────────────────────────────────────────────────

def grid(items: list[str], cols: int = 3) -> str:
    cols = cols if cols in (2, 3, 4) else 3
    return f'<div class="ds-grid ds-grid--{cols}">{"".join(items)}</div>'


def section(inner: str, tone: str = "", size: str = "", motif: bool = False) -> str:
    """tone: '' | alt | inverse. size: '' | sm."""
    cls = ["ds-section"]
    if size == "sm":
        cls.append("ds-section--sm")
    if tone in {"alt", "inverse"}:
        cls.append(f"ds-section--{tone}")
        if tone == "inverse":
            cls.append("ds-inverse ds-bleed")
        else:
            cls.append("ds-bleed")
    if motif:
        cls.append("ds-motif")
    return f'<section class="{" ".join(cls)}">{inner}</section>'


def rule() -> str:
    return '<hr class="ds-rule">'
