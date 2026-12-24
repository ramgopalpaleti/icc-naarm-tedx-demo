"""Speakers directory + profile view.

Speakers come only from content/editions.json (each edition's "speakers").
`?speaker=<slug>` opens one profile. Nothing is invented: with no
confirmed speakers the page shows empty seats and a nomination link.
"""
from __future__ import annotations

import html
import logging
import re

import streamlit as st

from components.footer import render_footer
from components.navbar import render_navbar
from components.ui import image, load_css, page_button, show
from utils.data_loader import load_data

log = logging.getLogger("tedx.speakers")
ALL = "All editions"


def _e(v: object) -> str:
    return html.escape(str(v or ""), quote=True)


def _slug(edition_id: str, name: str) -> str:
    return f"{edition_id}-" + re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def _edition_label(ed: dict) -> str:
    year = f" · {ed['year']}" if ed.get("year") else ""
    return f"Edition {ed['number']}{year}"


def collect_speakers(editions: list[dict]) -> list[dict]:
    """Flatten speakers from every edition, newest edition first."""
    out = []
    for ed in editions:
        for s in ed.get("speakers", []):
            if not s.get("name"):
                continue
            out.append({**s, "slug": _slug(ed["id"], s["name"]), "edition_id": ed["id"],
                        "edition_label": _edition_label(ed)})
    return out


def _card(s: dict) -> None:
    role = s.get("designation", "")
    with st.container(key=f"person_{s['slug']}"):
        show(image(s.get("image", ""), f"Portrait of {s['name']}", ratio="4x5", mono=True,
                   placeholder="Portrait coming soon")
             + '<div class="pc-body">'
             + f'<p class="pc-edition"><span class="ds-tag">{_e(s["edition_label"])}</span></p>'
             + f'<p class="pc-name">{_e(s["name"])}</p>'
             + (f'<p class="pc-role">{_e(role)}</p>' if role else "")
             + (f'<p class="pc-org">{_e(s["organisation"])}</p>' if s.get("organisation") else "")
             + (f'<p class="pc-talk">{_e(s["topic"])}</p>' if s.get("topic") else "")
             + (f'<p class="pc-bio">{_e(s["bio"])}</p>' if s.get("bio") else "")
             + "</div>")
        page_button("View profile", "pages/3_Speakers.py", f"sp_{s['slug']}", "g",
                    query_params={"speaker": s["slug"]})


def _empty_seats() -> None:
    cols = st.columns(3, gap="medium")
    for i, col in enumerate(cols):
        with col:
            show('<div class="seat"><div class="shape" aria-hidden="true"></div><div class="pc-body">'
                 f'<p class="pc-edition"><span class="ds-tag ds-tag--accent">Speaker {i + 1:02d}</span></p>'
                 '<p class="pc-name">To be announced</p>'
                 '<p class="pc-bio">Profiles appear here once speakers are confirmed.</p></div></div>')


def _profile(s: dict) -> None:
    with st.container(key="sec_profile"):
        page_button("All speakers", "pages/3_Speakers.py", "sp_back", "g")
        left, right = st.columns([5, 7], gap="large", vertical_alignment="top")
        with left:
            show('<div class="profile-photo">'
                 + image(s.get("image", ""), f"Portrait of {s['name']}", ratio="4x5", placeholder="Portrait coming soon")
                 + "</div>")
        with right:
            show(f'<p class="ds-eyebrow">{_e(s["edition_label"])}</p>'
                 f'<h1 class="profile-name">{_e(s["name"])}</h1>'
                 + (f'<p class="profile-role">{_e(s["designation"])}</p>' if s.get("designation") else "")
                 + (f'<p class="profile-org">{_e(s["organisation"])}</p>' if s.get("organisation") else "")
                 + (f'<div class="profile-talk"><span>The talk</span><b>{_e(s["topic"])}</b></div>' if s.get("topic") else "")
                 + (f'<p class="profile-bio">{_e(s["bio"])}</p>' if s.get("bio")
                    else '<p class="profile-bio">A full biography will be added soon.</p>'))
            with st.container(horizontal=True, gap="small"):
                if s.get("talk_url"):
                    st.link_button("Watch the talk ↗", s["talk_url"], type="primary")
                page_button(f"View {s['edition_label'].split(' · ')[0]}", "pages/2_Events.py", "sp_edition", "s",
                            query_params={"edition": s["edition_id"]})


def render() -> None:
    data = load_data()
    editions = data.get("editions") or [data["edition"]]
    speakers = collect_speakers(editions)
    by_slug = {s["slug"]: s for s in speakers}

    load_css("inner.css")
    load_css("people.css")
    render_navbar("Speakers")

    wanted = st.query_params.get("speaker")
    with st.container(key="inner_page"):
        if wanted and wanted in by_slug:
            _profile(by_slug[wanted])
            render_footer(data)
            return
        if wanted:
            log.warning("speakers: unknown speaker %r", wanted)
            st.warning("That speaker profile was not found. Showing all speakers.")

        with st.container(key="sec_hero"):
            show('<p class="pg-eyebrow">The voices</p>'
                 '<h1 class="pg-title">Meet the Voices <span class="hl">Behind the Ideas.</span></h1>'
                 '<p class="pg-lead">Researchers, practitioners and storytellers from every edition of TEDx ICAR-NAARM.</p>')

        if not speakers:
            with st.container(key="sec_directory"):
                show('<p class="ds-eyebrow">Edition 01</p><h2 class="ds-h2">The line-up is being curated</h2>'
                     '<p class="ds-lead">Speakers are announced once they are confirmed. Know someone with an idea worth spreading?</p>')
                _empty_seats()
                page_button("Suggest a Speaker", "pages/7_Contact.py", "sp_suggest", "p", query_params={"form": "speaker"})
            render_footer(data)
            return

        with st.container(key="sec_filters"):
            labels = [_edition_label(e) for e in editions if e.get("speakers")]
            f1, f2 = st.columns([2, 1], gap="medium")
            with f1:
                query = st.text_input("Search by speaker name", key="sp_q", placeholder="Type a name")
            with f2:
                edition = st.selectbox("Edition", [ALL] + labels, key="sp_ed")
            shown = [s for s in speakers
                     if (edition == ALL or s["edition_label"] == edition)
                     and (not query or query.strip().lower() in s["name"].lower())]
            show(f'<p class="result-count">{len(shown)} of {len(speakers)} speakers</p>')

        with st.container(key="sec_directory"):
            if not shown:
                show('<div class="empty"><b>No speakers match</b> Try another name or edition.</div>')
            else:
                cols = st.columns(3, gap="medium")
                for i, s in enumerate(shown):
                    with cols[i % 3]:
                        _card(s)

        with st.container(key="sec_alt_nominate"):
            show('<p class="ds-eyebrow">Next edition</p><h2 class="ds-h2">Know a voice we should hear?</h2>')
            page_button("Suggest a Speaker", "pages/7_Contact.py", "sp_suggest", "p", query_params={"form": "speaker"})

    render_footer(data)
