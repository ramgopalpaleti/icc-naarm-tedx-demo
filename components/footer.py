"""Site footer: dark, full width, multi-column. Shared by every page.

Internal links are st.page_link (same tab). External links open a new tab.
Only verified details are shown: empty email or social URLs in data.json
are left out instead of linking to placeholders.
"""
from __future__ import annotations

import datetime as _dt
import html

import streamlit as st

from utils.assets import logo_src

TED_LINKS = [
    ("TED Talks", "https://www.ted.com/talks"),
    ("TED-Ed", "https://ed.ted.com/"),
    ("TED Podcasts", "https://www.ted.com/podcasts"),
    ("TEDx Programme", "https://www.ted.com/tedx"),
    ("TEDx Events", "https://www.ted.com/tedx/events"),
]


def _e(v: object) -> str:
    return html.escape(str(v or ""), quote=True)


def _title(text: str) -> None:
    st.markdown(f'<p class="ft-title">{_e(text)}</p>', unsafe_allow_html=True)


def _ext(label: str, url: str) -> str:
    return f'<a class="ft-ext" href="{_e(url)}" target="_blank" rel="noopener">{_e(label)}</a>'


def render_footer(data: dict) -> None:
    site = data.get("site", {})
    inst = data.get("institution", {})
    disclaimer = data.get("disclaimer") or "This independent TEDx event is operated under license from TED."
    email = site.get("email", "")
    socials = [s for s in site.get("socials", []) if s.get("url")]
    logo = logo_src()

    with st.container(key="site_footer"):
        brand, c1, c2, c3, c4 = st.columns([3.2, 1.4, 1.4, 1.6, 1.6], gap="medium")
        with brand:
            logo_img = f'<img class="ft-logo" src="{logo}" alt="">' if logo else ""
            contact = (f'<a class="ft-ext" href="mailto:{_e(email)}">{_e(email)}</a>' if email
                       else '<span class="ft-muted">Use the contact form to reach the team.</span>')
            st.markdown(
                f'<div class="ft-brand">{logo_img}<span class="bm-line"><span class="bm-ted">TED<sup>x</sup></span>'
                '<span class="bm-name">ICAR&#8209;NAARM</span></span></div>'
                '<p class="ft-about">An independently organised TEDx event at ICAR-NAARM, Hyderabad, '
                "bringing together ideas worth spreading.</p>"
                f'<p class="ft-muted">{_e(site.get("address") or inst.get("city", ""))}</p>'
                f"<p>{contact}</p>",
                unsafe_allow_html=True,
            )
        with c1:
            _title("Explore")
            st.page_link("app.py", label="Home")
            st.page_link("pages/2_Events.py", label="Events")
            st.page_link("pages/3_Speakers.py", label="Speakers")
            st.page_link("pages/5_Gallery.py", label="Gallery")
        with c2:
            _title("About")
            st.page_link("pages/1_About.py", label="Our Story")
            st.page_link("pages/4_Our_Team.py", label="Our Team")
            st.page_link("pages/6_Explore_TED.py", label="Explore TED")
            st.page_link("pages/7_Contact.py", label="Contact")
        with c3:
            _title("TED Ecosystem")
            st.markdown("".join(_ext(l, u) for l, u in TED_LINKS), unsafe_allow_html=True)
        with c4:
            _title("Get Involved")
            st.page_link("pages/7_Contact.py", label="Suggest a Speaker", query_params={"form": "speaker"})
            st.page_link("pages/7_Contact.py", label="Join Our Team", query_params={"form": "team"})
            st.page_link("pages/7_Contact.py", label="Collaborate With Us", query_params={"form": "collaborate"})
            _title("Connect")
            links = [_ext(s["label"], s["url"]) for s in socials]
            links.append(_ext("ICAR-NAARM website", inst.get("url") or site.get("institution_url") or "https://www.naarm.org.in/"))
            st.markdown("".join(links), unsafe_allow_html=True)

        st.markdown(
            '<div class="ft-bottom">'
            f"<span>© {_dt.date.today().year} TEDx ICAR-NAARM</span>"
            f"<span>{_e(disclaimer)}</span>"
            "</div>",
            unsafe_allow_html=True,
        )
