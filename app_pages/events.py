"""Events page.

Default view: the current/upcoming edition in full, then the archive of
past editions. `?edition=<id>` opens that edition's own detail view.
All edition data comes from content/editions.json. Empty fields show
"To be announced"; nothing is invented.
"""
from __future__ import annotations

import html
import logging

import streamlit as st

from components.footer import render_footer
from components.navbar import render_navbar
from components.ui import image, load_css, page_button, show
from utils.data_loader import load_data

log = logging.getLogger("tedx.events")
TBA = "To be announced"
STATUS_LABEL = {"upcoming": "Upcoming", "current": "Happening now", "past": "Past edition"}


def _e(v: object) -> str:
    return html.escape(str(v or ""), quote=True)


def _head(eyebrow: str, title: str) -> None:
    show(f'<p class="ds-eyebrow">{_e(eyebrow)}</p><h2 class="ds-h2">{_e(title)}</h2>')


def _empty(title: str, text: str) -> None:
    show(f'<div class="empty"><b>{_e(title)}</b>{_e(text)}</div>')


# ── Edition detail (used for the current edition and for ?edition=<id>) ─────

def _edition_hero(ed: dict, standalone: bool) -> None:
    with st.container(key="sec_hero"):
        status = STATUS_LABEL.get(ed["status"], "Edition")
        theme = ed["theme"]
        title = _e(ed["title"])
        show(f'<p class="pg-eyebrow">Edition {_e(ed["number"])} · {status}</p>'
             f'<h1 class="pg-title">{title}</h1>'
             f'<p class="pg-lead">{"Theme: " + _e(theme) if theme else "Theme to be announced."}</p>'
             '<div class="ev-meta">'
             f'<div>Date<b>{_e(ed["date"] or TBA)}</b></div>'
             f'<div>Venue<b>{_e(ed["venue"] or TBA)}</b></div>'
             f'<div>Year<b>{_e(ed["year"] or TBA)}</b></div>'
             f'<div>Registration<b>{"Open" if ed["registration_url"] else ("Closed" if ed["status"] == "past" else "Opens soon")}</b></div>'
             "</div>")
        if standalone:
            with st.container(horizontal=True, gap="small"):
                page_button("All editions", "pages/2_Events.py", "ev_back", "l")


def _edition_body(ed: dict) -> None:
    sid = ed["id"]

    # Overview + registration + cover
    with st.container(key=f"sec_overview_{sid}"):
        left, right = st.columns([7, 5], gap="large", vertical_alignment="top")
        with left:
            _head("About this edition", ed["theme"] or "Theme to be announced")
            show(f'<p class="ds-body">{_e(ed["description"] or "The full description of this edition will be published soon.")}</p>')
            reg = ed["registration_url"]
            note = ed["registration_note"] or ("Registration for this edition has closed." if ed["status"] == "past"
                                               else "Registration details will be announced here.")
            show(f'<div class="reg-box"><p class="ds-eyebrow">Registration</p><p>{_e(note)}</p></div>')
            with st.container(horizontal=True, gap="small"):
                if reg and ed["status"] != "past":
                    st.link_button("Register Now", reg, type="primary")
                elif ed["status"] != "past":
                    page_button("Get Notified", "pages/7_Contact.py", f"notify_{sid}", "p")
                page_button("Suggest a Speaker", "pages/7_Contact.py", f"suggest_{sid}", "s", query_params={"form": "speaker"})
        with right:
            show(image(ed["cover"], f"Edition {ed['number']} cover", ratio="3x4",
                       placeholder="Edition cover coming soon"))

    # Speakers
    with st.container(key=f"sec_alt_spk_{sid}"):
        _head("Speakers", "The voices of this edition")
        speakers = ed["speakers"]
        if speakers:
            cols = st.columns(3, gap="medium")
            for i, s in enumerate(speakers):
                with cols[i % 3]:
                    role = ", ".join(x for x in (s.get("designation"), s.get("organisation")) if x)
                    talk = (f'<p class="t"><a class="ds-link" href="{_e(s["talk_url"])}" target="_blank" rel="noopener">Watch the talk ↗</a></p>'
                            if s.get("talk_url") else "")
                    show('<div class="spk-card">'
                         + image(s.get("image", ""), s["name"], ratio="4x3", mono=True, placeholder="Photo coming soon")
                         + f'<p class="n">{_e(s["name"])}</p><p class="r">{_e(role)}</p>'
                         + (f'<p class="t">{_e(s["topic"])}</p>' if s.get("topic") else "")
                         + talk + "</div>")
            page_button("All speakers", "pages/3_Speakers.py", f"spk_all_{sid}", "g")
        else:
            _empty("Line-up to be announced", " Speaker profiles appear here once they are confirmed.")

    # Schedule
    with st.container(key=f"sec_sched_{sid}"):
        _head("Programme", "Schedule")
        if ed["schedule"]:
            rows = "".join(f'<li><b>{_e(r.get("time") or "—")}</b><span>{_e(r["item"])}</span></li>' for r in ed["schedule"])
            show(f'<ul class="sched">{rows}</ul>')
        else:
            _empty("Schedule to be announced", " The programme will be published closer to the event.")

    # Photographs and videos
    with st.container(key=f"sec_alt_media_{sid}"):
        _head("Moments", "Photographs & videos")
        if ed["photos"]:
            cols = st.columns(3, gap="small")
            for i, p in enumerate(ed["photos"]):
                with cols[i % 3]:
                    show(image(p["image"], p.get("caption") or f"Edition {ed['number']} photo", ratio="4x3",
                               placeholder="Photo unavailable")
                         + (f'<p class="photo-cap">{_e(p["caption"])}</p>' if p.get("caption") else ""))
        if ed["videos"]:
            cols = st.columns(2, gap="medium")
            for i, v in enumerate(ed["videos"]):
                with cols[i % 2]:
                    try:
                        st.video(v["url"])
                    except Exception as exc:  # bad URL should not break the page
                        log.warning("video %s failed: %s", v["url"], exc)
                        show(f'<a class="ds-link" href="{_e(v["url"])}" target="_blank" rel="noopener">{_e(v.get("title") or "Watch video")} ↗</a>')
                    if v.get("title"):
                        show(f'<p class="photo-cap">{_e(v["title"])}</p>')
        if not ed["photos"] and not ed["videos"]:
            _empty("Photos and videos after the event",
                   " Stage moments, talks and highlights will be added here once the edition takes place.")


# ── Archive ──────────────────────────────────────────────────────────────────

def _archive(past: list[dict]) -> None:
    with st.container(key="sec_archive"):
        _head("Archive", "Past editions")
        if not past:
            _empty("Edition 01 is our first",
                   " Each edition joins this archive after it takes place, with its theme, speakers and photos.")
            return

        years = sorted({e["year"] for e in past if e["year"]}, reverse=True)
        f1, f2 = st.columns([1, 2], gap="medium")
        with f1:
            year = st.selectbox("Year", ["All years"] + years, key="arch_year")
        with f2:
            query = st.text_input("Search theme or edition", key="arch_q", placeholder="e.g. 02 or a theme word")
        shown = [e for e in past
                 if (year == "All years" or e["year"] == year)
                 and (not query or query.lower() in f'{e["number"]} {e["theme"]} {e["title"]}'.lower())]
        if not shown:
            _empty("No editions match", " Try another year or search word.")
            return

        cols = st.columns(3, gap="medium")
        for i, ed in enumerate(shown):
            with cols[i % 3]:
                with st.container(key=f"arch_{ed['id']}"):
                    show(image(ed["cover"], f"Edition {ed['number']} cover", ratio="4x3",
                               placeholder="Cover coming soon")
                         + '<div class="arch-body">'
                         f'<p class="arch-num">{_e(ed["number"])}</p>'
                         f'<p class="arch-theme">{_e(ed["theme"] or ed["title"])}</p>'
                         f'<p class="arch-year">{_e(ed["year"] or "Year to be confirmed")}</p></div>')
                    page_button("Explore edition", "pages/2_Events.py", f"arch_go_{ed['id']}", "g",
                                query_params={"edition": ed["id"]})


# ── Page ─────────────────────────────────────────────────────────────────────

def render() -> None:
    data = load_data()
    editions = data.get("editions") or [data["edition"]]
    by_id = {e["id"]: e for e in editions}
    current = data["edition"]
    past = data.get("past_editions", [])

    load_css("inner.css")
    render_navbar("Events")

    wanted = st.query_params.get("edition")
    with st.container(key="inner_page"):
        if wanted and wanted in by_id:
            ed = by_id[wanted]
            _edition_hero(ed, standalone=True)
            _edition_body(ed)
            _archive([e for e in past if e["id"] != ed["id"]])
        else:
            if wanted:
                log.warning("events: unknown edition id %r", wanted)
                st.warning(f"Edition “{wanted}” was not found. Showing the latest edition instead.")
            _edition_hero(current, standalone=False)
            _edition_body(current)
            _archive(past)

    render_footer(data)
