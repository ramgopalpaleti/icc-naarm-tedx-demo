"""About page: 01 About TED -> 02 About TEDx -> 03 About TEDx ICAR-NAARM.

All copy comes from data.json -> "about" (permanent content). Photos come
from the paths there; a missing file shows a labelled placeholder.
"""
from __future__ import annotations

import html

import streamlit as st

from components.footer import render_footer
from components.navbar import render_navbar
from components.ui import image, load_css, page_button, show
from utils.data_loader import load_data


def _e(v: object) -> str:
    return html.escape(str(v or ""), quote=True)


def _chapter(num: str, label: str) -> str:
    return f'<div class="chapter"><b>{num}</b><span>{_e(label)}</span></div>'


def _photo(src: str, alt: str, side: str, ratio: str = "4x3") -> None:
    show(f'<div class="photo-frame frame-{side}">'
         + image(src, alt, ratio=ratio, placeholder=f"{alt} — photo coming soon")
         + "</div>")


def _ext_button(label: str, url: str, dark: bool = False) -> None:
    kind = "secondary"
    style = ' style="color:#fff !important;border-color:#fff"' if dark else ""
    show(f'<a class="ds-btn ds-btn--{kind}" href="{_e(url)}" target="_blank" rel="noopener"{style}>{_e(label)} ↗</a>')


def render() -> None:
    data = load_data()
    about = data.get("about", {})
    ted, tedx, local = about.get("ted", {}), about.get("tedx", {}), about.get("local", {})
    inst = data.get("institution", {})
    objectives = [o for o in data.get("objectives", []) if o]

    load_css("inner.css")
    render_navbar("About")

    with st.container(key="inner_page"):
        # Hero
        with st.container(key="sec_hero"):
            show('<p class="pg-eyebrow">Our story</p>'
                 '<h1 class="pg-title">From TED to <span class="hl">TEDx ICAR-NAARM.</span></h1>'
                 '<p class="pg-lead">A global idea, a local programme, and a campus of researchers '
                 "ready to share what they have learned.</p>")

        # 01 — About TED
        with st.container(key="sec_ted"):
            left, right = st.columns([6, 5], gap="large", vertical_alignment="center")
            with left:
                show('<div class="story">' + _chapter("01", "About TED")
                     + '<h2 class="ds-h2">A nonprofit built on one simple belief.</h2>'
                     + f'<p>{_e(ted.get("history"))}</p><p>{_e(ted.get("mission"))}</p></div>'
                     + '<div class="facts"><div><b>1984</b>First TED conference</div>'
                       '<div><b>2006</b>TED Talks go online, free</div>'
                       '<div><b>Global</b>Talks shared in many languages</div></div>')
                _ext_button("Read more on ted.com", ted.get("link") or "https://www.ted.com/about")
            with right:
                _photo(ted.get("image", ""), "A TED stage", "right", "3x4")

        # Ideas Worth Spreading — pull quote
        with st.container(key="sec_dark_ideas"):
            show('<p class="ds-eyebrow">The idea</p>'
                 '<p class="pull">Ideas <span class="hl">Worth</span> Spreading.</p>'
                 f'<p class="ds-lead">{_e(ted.get("ideas"))}</p>')

        # 02 — About TEDx
        with st.container(key="sec_alt_tedx"):
            left, right = st.columns([5, 6], gap="large", vertical_alignment="center")
            with left:
                _photo(tedx.get("image", ""), "A TEDx event", "left", "4x3")
            with right:
                ticks = "".join(f"<li>{_e(p)}</li>" for p in tedx.get("points", []))
                show('<div class="story">' + _chapter("02", "About TEDx")
                     + '<h2 class="ds-h2">x = independently organised.</h2>'
                     + f'<p>{_e(tedx.get("programme"))}</p><p>{_e(tedx.get("communities"))}</p></div>'
                     + f'<ul class="ticks">{ticks}</ul>')
                _ext_button("The TEDx programme", tedx.get("link") or "https://www.ted.com/tedx")

        # 03 — About TEDx ICAR-NAARM
        with st.container(key="sec_local"):
            left, right = st.columns([6, 5], gap="large", vertical_alignment="center")
            with left:
                show('<div class="story">' + _chapter("03", "About TEDx ICAR-NAARM")
                     + '<h2 class="ds-h2">Rooted in research. Open to every idea.</h2>'
                     + f'<p>{_e(local.get("intro"))}</p>'
                     + f'<p>{_e(local.get("context"))}</p></div>'
                     + '<div class="facts">'
                       f'<div><b>{_e(inst.get("established", "1976"))}</b>ICAR-NAARM established</div>'
                       "<div><b>Hyderabad</b>Rajendranagar campus</div>"
                       "<div><b>ICAR</b>Indian Council of Agricultural Research</div></div>")
                _ext_button("Visit ICAR-NAARM", inst.get("url") or "https://www.naarm.org.in/")
            with right:
                _photo(local.get("image", ""), "The ICAR-NAARM campus", "right", "4x3")

        # Vision & mission
        with st.container(key="sec_alt_vm"):
            show('<p class="ds-eyebrow">What drives us</p><h2 class="ds-h2">Vision &amp; Mission</h2>')
            c1, c2 = st.columns(2, gap="medium")
            with c1:
                show(f'<div class="vm"><p class="ds-eyebrow">Vision</p><p>{_e(local.get("vision"))}</p></div>')
            with c2:
                show(f'<div class="vm"><p class="ds-eyebrow">Mission</p><p>{_e(local.get("mission"))}</p></div>')

        # Objectives
        if objectives:
            with st.container(key="sec_dark_obj"):
                show('<p class="ds-eyebrow">Our objectives</p><h2 class="ds-h2">What we set out to do</h2>'
                     '<div class="obj">' + "".join(f"<div>{_e(o)}</div>" for o in objectives) + "</div>")

        # Next step
        with st.container(key="sec_next"):
            show('<p class="ds-eyebrow">Be part of it</p><h2 class="ds-h2">See the edition, or join the team.</h2>')
            with st.container(horizontal=True, gap="small"):
                page_button("Explore Our Event", "pages/2_Events.py", "about_events", "p")
                page_button("Get Involved", "pages/7_Contact.py", "about_contact", "s")

    render_footer(data)
