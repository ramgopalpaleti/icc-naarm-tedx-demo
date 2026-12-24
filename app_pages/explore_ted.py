"""Explore TED: a discovery hub of eight official TED resources.

Cards link out to official TED sites only (new tab). Illustrations are
original drawings (components/illustrations.py); no TED content is embedded.
"""
from __future__ import annotations

import html
import logging

import streamlit as st

from components.footer import render_footer
from components.illustrations import BY_TITLE
from components.navbar import render_navbar
from components.ui import load_css, page_button, show
from utils.data_loader import load_data

log = logging.getLogger("tedx.explore")

# The official list. Order, titles and URLs are fixed; descriptions may be
# overridden from data.json -> "explore" when the title and URL match.
RESOURCES = [
    ("TED Talks", "https://www.ted.com/talks", "Watch",
     "Thousands of short talks on science, technology, culture, business and society."),
    ("TED-Ed", "https://ed.ted.com/", "Watch",
     "Animated lessons and learning resources for curious students and teachers."),
    ("TED Podcasts", "https://www.ted.com/podcasts", "Listen",
     "Conversations and audio series that take ideas further."),
    ("TED Newsletters", "https://www.ted.com/newsletters", "Read",
     "Featured talks and new ideas, curated and sent to your inbox."),
    ("TED Fellows", "https://fellows.ted.com/", "Meet",
     "A global network of innovators working on bold ideas and projects."),
    ("TED Translators", "https://www.ted.com/participate/translate", "Take part",
     "Volunteers who subtitle talks so ideas reach every language."),
    ("TED Community", "https://conferences.ted.com/community", "Take part",
     "Thinkers and doers from every field who come together through TED."),
    ("TEDx Events", "https://www.ted.com/tedx/events", "Take part",
     "Find independently organised TEDx events near you and worldwide."),
]
GROUPS = [
    ("Watch, listen, learn", "Ideas you can take in today.", RESOURCES[:4]),
    ("Take part", "Ways to join the TED world beyond watching.", RESOURCES[4:]),
]


def _e(v: object) -> str:
    return html.escape(str(v or ""), quote=True)


def resources(data: dict) -> list[tuple[str, str, str, str]]:
    """The 8 official resources; data.json may only refine descriptions."""
    overrides = {(i.get("title"), i.get("url")): i.get("desc") for i in data.get("explore", [])}
    out = []
    for title, url, verb, desc in RESOURCES:
        out.append((title, url, verb, overrides.get((title, url)) or desc))
    return out


def _card(n: int, title: str, url: str, verb: str, desc: str) -> str:
    art = BY_TITLE.get(title, lambda: "")()
    host = url.split("//", 1)[-1].split("/", 1)[0]
    return (
        '<article class="xr">'
        f'<div class="xr-art">{art}<span class="xr-num">{n:02d}</span></div>'
        '<div class="xr-body">'
        f'<p class="xr-verb">{_e(verb)}</p>'
        f'<h3 class="xr-title">{_e(title)}</h3>'
        f'<p class="xr-desc">{_e(desc)}</p>'
        f'<a class="ds-btn ds-btn--secondary xr-cta" href="{_e(url)}" target="_blank" rel="noopener noreferrer" '
        f'aria-label="Explore {_e(title)} on {_e(host)} (opens in a new tab)">Explore <span aria-hidden="true">↗</span></a>'
        f'<p class="xr-host">{_e(host)}</p>'
        "</div></article>"
    )


def render() -> None:
    data = load_data()
    items = resources(data)
    by_title = {t: (t, u, v, d) for t, u, v, d in items}

    load_css("inner.css")
    load_css("explore.css")
    render_navbar("Explore TED")

    with st.container(key="inner_page"):
        with st.container(key="sec_hero"):
            show('<p class="pg-eyebrow">Discovery hub</p>'
                 '<h1 class="pg-title">Explore Beyond <span class="hl">the Stage.</span></h1>'
                 '<p class="pg-lead">Eight official TED resources to keep the ideas going between editions.</p>')

        n = 0
        for gi, (heading, sub, group) in enumerate(GROUPS):
            with st.container(key=f"{'sec_alt_' if gi else 'sec_'}explore_{gi}"):
                cards = []
                for title, *_ in group:
                    n += 1
                    cards.append(_card(n, *by_title[title]))
                show(f'<div class="xr-head"><p class="ds-eyebrow">{_e(heading)}</p>'
                     f'<h2 class="ds-h2">{_e(sub)}</h2></div>'
                     f'<div class="xr-grid">{"".join(cards)}</div>')

        with st.container(key="sec_dark_local"):
            show('<p class="ds-eyebrow">Closer to home</p>'
                 '<h2 class="ds-h2">See ideas live at TEDx ICAR-NAARM.</h2>'
                 '<p class="ds-lead">All links above open official TED websites in a new tab. '
                 "TED content belongs to TED and is not copied here.</p>")
            with st.container(horizontal=True, gap="small"):
                page_button("Explore Our Event", "pages/2_Events.py", "x_events", "p")
                page_button("Get Involved", "pages/7_Contact.py", "x_contact", "l")

    render_footer(data)
