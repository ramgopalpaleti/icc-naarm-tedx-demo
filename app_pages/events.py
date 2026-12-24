"""Events page."""
import streamlit as st

from components.cards import (
    section_header, divider, event_banner, poster_frame, timeline, map_embed,
)
from components.footer import render_footer
from components.navbar import render_navbar
from utils.data_loader import load_data


def render() -> None:
    data = load_data()
    edition = data["edition"]

    render_navbar("Events")

    st.markdown(
        f'<div class="tedx-hero" style="min-height:260px;padding:56px 52px;">'
        '<div class="hero-content">'
        '<div class="hero-eyebrow">ALL EDITIONS</div>'
        f'<h1 style="font-size:clamp(32px,4vw,52px);">{edition.get("theme","Ideas Worth Spreading")}</h1>'
        f'<p>{edition.get("date","To be announced")} &nbsp;·&nbsp; {edition.get("venue","ICAR-NAARM, Hyderabad")}</p>'
        "</div></div>",
        unsafe_allow_html=True,
    )

    section_header("CURRENT EDITION", f'Edition {edition.get("number","01")}',
                   "The event, the story, the speakers and the schedule.")

    left, right = st.columns([3, 2])
    with left:
        event_banner(edition)
        if edition.get("registration_url"):
            st.link_button("Register Now →", edition["registration_url"])
        else:
            st.info("Registration details will be announced here. Watch this space.")
        st.markdown("<br>", unsafe_allow_html=True)
        section_header("", "Event Schedule")
        sched = edition.get("schedule", [])
        if sched:
            timeline(sched)
        else:
            st.caption("Schedule will be published closer to the event date.")
    with right:
        poster_frame(edition.get("poster",""), "Edition poster")
        st.markdown("<br>", unsafe_allow_html=True)
        section_header("", "Venue")
        st.markdown(
            f'<p style="font-size:14px;color:#555;">📍 {edition.get("venue","")}</p>',
            unsafe_allow_html=True,
        )
        map_embed(edition.get("venue","ICAR-NAARM Hyderabad"), height=240)

    divider()

    section_header("PAST EDITIONS", "The Archive", "Every edition lives here.")
    past = data.get("past_editions", [])
    if past:
        cols = st.columns(3)
        for idx, p in enumerate(past):
            with cols[idx % 3]:
                st.markdown(
                    f'<div class="tedx-card">'
                    f'<div class="card-icon">📅</div>'
                    f'<h3>Edition {p.get("number","?")} — {p.get("year","")}</h3>'
                    f'<p>{p.get("theme","")}</p>'
                    f"</div>",
                    unsafe_allow_html=True,
                )
    else:
        st.markdown(
            '<div class="dark-band">'
            "<h2>Edition 01 is our first.</h2>"
            "<p>Past editions will appear here after each event, complete with photographs, speaker profiles and talk links.</p>"
            "</div>",
            unsafe_allow_html=True,
        )

    render_footer(data)
