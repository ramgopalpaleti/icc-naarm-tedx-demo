"""Home page."""
import streamlit as st

from components.cards import (
    section_header, divider, stat_row, ticker, generic_card,
    speaker_card, gallery_tile, poster_frame, campus_card, nav_button,
)
from components.footer import render_footer
from components.navbar import render_navbar
from utils.data_loader import load_data

EXPLORE_ICONS = ["🎤", "📚", "🎙", "📧"]
INVOLVE_ICONS = ["🎯", "🤝", "🌐"]
INVOLVE_DESCS = [
    "Know someone with a remarkable story or idea? Nominate them.",
    "Be part of the team that makes TEDx ICAR-NAARM happen.",
    "Partner with us to amplify ideas and reach wider communities.",
]


def render() -> None:
    data = load_data()
    site = data["site"]
    edition = data["edition"]
    stats = data.get("stats", [])

    render_navbar("Home")

    # ── Hero ──────────────────────────────────────────────────────
    st.markdown(
        f"""
        <div class="tedx-hero">
          <div class="hero-content">
            <div class="hero-eyebrow">
              <span style="width:8px;height:8px;border-radius:50%;background:#E62B1E;display:inline-block;"></span>
              Edition {edition.get("number","01")} &nbsp;·&nbsp; {edition.get("year","2027")}
            </div>
            <h1>IDEAS THAT GROW.<br><span>PERSPECTIVES THAT INSPIRE.</span></h1>
            <p>{site.get("welcome","Welcome to TEDx ICAR-NAARM.")}</p>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    h1, h2 = st.columns([1, 5])
    with h1:
        nav_button("Explore Our Event", "/Events", key="hero_events", primary=True)
    with h2:
        nav_button("Discover Our Story", "/About", key="hero_about")

    # Ticker
    ticker([edition.get("theme","Ideas Worth Spreading"), "ICAR-NAARM Hyderabad",
            "Ideas Worth Spreading", site.get("name","TEDx ICAR-NAARM")])

    # Stats
    if stats:
        stat_row([(s["label"], s["value"]) for s in stats])

    divider()

    # ── About ─────────────────────────────────────────────────────
    left, right = st.columns([3, 2])
    with left:
        section_header("ABOUT THE PLATFORM", "Where Ideas Meet Possibilities")
        st.markdown(
            f'<p style="font-size:16px;line-height:1.75;color:#555;">{site.get("about_short","")}</p>',
            unsafe_allow_html=True,
        )
        nav_button("Discover Our Story →", "/About", key="about_link")
    with right:
        campus_card(data.get("institution", {}))

    divider()

    # ── Featured Event ────────────────────────────────────────────
    section_header("LATEST EDITION", "Explore Our Latest Edition",
                   "Join us for a conversation that could change the way you see the world.")
    left, right = st.columns([3, 2])
    with left:
        st.markdown(
            f'<div class="event-banner">'
            f'<div class="ev-edition">EDITION {edition.get("number","01")}</div>'
            f'<h2>{edition.get("theme","Ideas Worth Spreading")}</h2>'
            f'<div class="ev-meta">'
            f'<span>🗓 {edition.get("date","To be announced")}</span>'
            f'<span>📍 {edition.get("venue","ICAR-NAARM, Hyderabad")}</span>'
            f'</div>'
            f'<p>{edition.get("description","")}</p>'
            f"</div>",
            unsafe_allow_html=True,
        )
        b1, b2 = st.columns(2)
        with b1:
            nav_button("Explore Event →", "/Events", key="ev_explore", primary=True)
        with b2:
            if edition.get("registration_url"):
                st.link_button("Register Now", edition["registration_url"])
            else:
                nav_button("Get Notified", "/Contact", key="ev_notify")
    with right:
        poster_frame(edition.get("poster",""), "Edition poster")

    divider()

    # ── Speakers ──────────────────────────────────────────────────
    section_header("THE VOICES", "Meet the Voices Behind the Ideas",
                   "Thinkers, researchers and practitioners sharing ideas worth spreading.")
    speakers = edition.get("speakers", [])
    if speakers:
        cols = st.columns(min(len(speakers), 3))
        for col, spk in zip(cols, speakers[:3]):
            with col:
                speaker_card(spk)
    nav_button("Meet All Speakers →", "/Speakers", key="spk_all")

    divider()

    # ── Explore Ideas ─────────────────────────────────────────────
    section_header("THE TED ECOSYSTEM", "Explore Ideas",
                   "Four ways to keep ideas flowing between editions.")
    explore = data.get("explore", [])[:4]
    if explore:
        cols = st.columns(4)
        for col, item, icon in zip(cols, explore, EXPLORE_ICONS):
            with col:
                generic_card(icon, item["title"], item["desc"], item["url"], "Explore")

    divider()

    # ── Community Highlights ──────────────────────────────────────
    section_header("THE COMMUNITY", "From Our Community",
                   "Moments from the stage, backstage and beyond.")
    gallery = data.get("gallery", [])[:6]
    if gallery:
        cols = st.columns(3)
        for idx, item in enumerate(gallery):
            with cols[idx % 3]:
                gallery_tile(item)
    nav_button("Explore Gallery →", "/Gallery", key="gal_all")

    divider()

    # ── Get Involved ──────────────────────────────────────────────
    section_header("JOIN US", "Get Involved",
                   "Three ways to be part of TEDx ICAR-NAARM.")
    titles = ["Suggest a Speaker", "Join Our Team", "Collaborate With Us"]
    cols = st.columns(3)
    for col, title, icon, desc in zip(cols, titles, INVOLVE_ICONS, INVOLVE_DESCS):
        with col:
            generic_card(icon, title, desc)
    nav_button("Contact / Get Involved →", "/Contact", key="involve_cta", primary=True)

    render_footer(data)
