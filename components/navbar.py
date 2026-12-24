"""
Site header for TEDx ICAR-NAARM.

Real Streamlit navigation only:
- every link is st.page_link -> same-tab route to a registered page
- the mobile menu is st.popover; a link inside it reruns the app on the
  new page, which closes the menu
Layout uses horizontal containers (they never stack like st.columns do on
small screens). Styling lives in assets/css/design_system.css, section
"Site header", hooked to the stable `st-key-*` classes of keyed containers.
"""
from __future__ import annotations

import logging

import streamlit as st

from utils.assets import logo_src

log = logging.getLogger("tedx.navbar")

# (label, page file, key slug) — order is the menu order
NAV_ITEMS: list[tuple[str, str, str]] = [
    ("Home",        "app.py",                 "home"),
    ("About",       "pages/1_About.py",       "about"),
    ("Events",      "pages/2_Events.py",      "events"),
    ("Speakers",    "pages/3_Speakers.py",    "speakers"),
    ("Our Team",    "pages/4_Our_Team.py",    "team"),
    ("Gallery",     "pages/5_Gallery.py",     "gallery"),
    ("Explore TED", "pages/6_Explore_TED.py", "explore"),
    ("Contact",     "pages/7_Contact.py",     "contact"),
]
CTA_LABEL, CTA_PAGE = "Get Involved", "pages/7_Contact.py"
_SLUGS = {label: slug for label, _, slug in NAV_ITEMS}


def _active_style(active: str) -> None:
    """Mark the current page in both menus (scoped to its keyed container)."""
    slug = _SLUGS.get(active)
    if not slug:
        log.warning("render_navbar: unknown active page %r", active)
        return
    st.markdown(
        "<style>"
        f".st-key-navd_{slug} a{{color:var(--tedx-black)!important;}}"
        f".st-key-navd_{slug} a::after{{transform:scaleX(1)!important;}}"
        f".st-key-navm_{slug} a{{color:var(--tedx-black)!important;"
        "border-left-color:var(--tedx-red)!important;background:var(--tedx-grey-100)!important;}"
        "</style>",
        unsafe_allow_html=True,
    )


def _link(label: str, page: str, key: str) -> None:
    with st.container(key=key, width="content"):
        st.page_link(page, label=label)


def render_navbar(active: str = "Home") -> None:
    _active_style(active)
    logo = logo_src()

    with st.container(key="tedx_header", horizontal=True, horizontal_alignment="distribute",
                      vertical_alignment="center", gap="medium"):
        # Brand: college logo | TEDx wordmark. The whole block is one real link to Home:
        # the wordmark is drawn in HTML and the st.page_link sits invisibly on top of it.
        with st.container(key="tedx_brand", width="content"):
            logo_img = (f'<img class="bm-logo" src="{logo}" alt="ICAR-NAARM logo">'
                        '<span class="bm-rule" aria-hidden="true"></span>') if logo else ""
            st.markdown(
                f'<div class="brand-mark">{logo_img}'
                '<span class="bm-text">'
                '<span class="bm-line"><span class="bm-ted">TED<sup>x</sup></span>'
                '<span class="bm-name">ICAR-NAARM</span></span>'
                '<span class="bm-sub">National Academy of Agricultural Research Management</span>'
                "</span></div>",
                unsafe_allow_html=True,
            )
            st.page_link("app.py", label="TEDx ICAR-NAARM")

        # Right side: desktop links, CTA, mobile menu
        with st.container(key="tedx_right", horizontal=True, horizontal_alignment="right",
                          vertical_alignment="center", gap="small", width="content"):
            with st.container(key="tedx_links", horizontal=True, vertical_alignment="center",
                              gap="small", width="content"):
                for label, page, slug in NAV_ITEMS:
                    _link(label, page, f"navd_{slug}")

            with st.container(key="tedx_cta", width="content"):
                st.page_link(CTA_PAGE, label=CTA_LABEL)

            with st.container(key="tedx_burger", width="content"):
                with st.popover("☰  Menu", help="Open menu"):
                    for label, page, slug in NAV_ITEMS:
                        _link(label, page, f"navm_{slug}")
                    with st.container(key="tedx_cta_m"):
                        st.page_link(CTA_PAGE, label=CTA_LABEL)
