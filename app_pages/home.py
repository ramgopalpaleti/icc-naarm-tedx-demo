"""Home page — built on the design system (components/ui.py, assets/css/*).

Honesty rules for content:
- Images come only from data.json paths. A missing file shows a labelled
  placeholder, never a stock photo.
- No speaker, date or registration link is invented. Missing values show
  "To be announced" and the matching call to action changes.
"""
from __future__ import annotations

import html
import logging

import streamlit as st

from components.footer import render_footer
from components.navbar import render_navbar
from components.ui import load_css, page_button, show
from utils.assets import img_src, logo_src, sample_tag
from utils.data_loader import load_data

log = logging.getLogger("tedx.home")

HERO_HEADLINE = ("IDEAS THAT GROW.", "PERSPECTIVES THAT INSPIRE.")
HERO_SUB = (
    "Welcome to TEDx ICAR-NAARM, a platform for discovering ideas, perspectives "
    "and stories that encourage us to think differently."
)
MOMENT_SLOTS = [  # (label, category in data.json gallery)
    ("Stage moments", "On the TEDx Stage"),
    ("The audience", "Audience and Community"),
    ("Our speakers", "Meet the Speakers"),
    ("Behind the scenes", "Behind the Scenes"),
]
INVOLVE = [  # (num, title, text, cta, contact form)
    ("01", "Suggest a Speaker", "Know someone with an idea worth spreading? Nominate them for a future edition.", "Nominate a speaker", "speaker"),
    ("02", "Join Our Team", "Curation, design, media, outreach or operations. Help us build the next edition.", "Apply to join", "team"),
    ("03", "Collaborate With Us", "Institutions and organisations can partner with us, within TEDx guidelines.", "Propose a partnership", "collaborate"),
]
TBA = "To be announced"


def _e(value: object) -> str:
    return html.escape(str(value or ""), quote=True)


def _photo(src: str, alt: str, ratio: str, missing_text: str, mono: bool = False) -> str:
    url = img_src(src)
    if not url:
        if src:
            log.info("home: image slot empty (%s)", src)
        return (f'<div class="ds-ratio ds-ratio--{ratio}">'
                f'<div class="ds-img-placeholder" role="img" aria-label="{_e(alt)}">{_e(missing_text)}</div></div>')
    cls = ' class="ds-img--mono"' if mono else ""
    return (f'<div class="ds-ratio ds-ratio--{ratio} ds-hover-zoom">'
            f'<img{cls} src="{url}" alt="{_e(alt)}" loading="lazy">{sample_tag(src)}</div>')


def _head(eyebrow: str, title: str, lead: str = "") -> str:
    lead_html = f'<p class="ds-lead">{_e(lead)}</p>' if lead else ""
    return (f'<div class="home-head"><p class="ds-eyebrow">{_e(eyebrow)}</p>'
            f'<h2 class="ds-h2">{_e(title)}</h2>{lead_html}</div>')


# ── Sections ─────────────────────────────────────────────────────────────────

def _hero(site: dict, edition: dict) -> None:
    hero_url = img_src(site.get("hero_image", ""))
    if hero_url:
        st.markdown(f"<style>.st-key-home_hero{{--hero-img:url('{hero_url}');}}</style>",
                    unsafe_allow_html=True)
    else:
        log.info("home: no hero photo at %s, using stage lighting", site.get("hero_image"))

    with st.container(key="home_hero"):
        show(
            f'<p class="hero-eyebrow rise rise-1"><span class="dot"></span>'
            f'{_e(site.get("name", "TEDx ICAR-NAARM"))} &nbsp;·&nbsp; Edition {_e(edition.get("number", "01"))}</p>'
            f'<h1 class="hero-title rise rise-2">{_e(HERO_HEADLINE[0])}<br><span class="hl">{_e(HERO_HEADLINE[1])}</span></h1>'
            f'<p class="hero-sub rise rise-3">{_e(HERO_SUB)}</p>'
            + sample_tag(site.get("hero_image", "")).replace('class="sample-tag"', 'class="sample-tag top"')
        )
        with st.container(key="hero_actions", horizontal=True, gap="small"):
            page_button("Explore Our Event", "pages/2_Events.py", "hero_event", "p")
            page_button("Discover Our Story", "pages/1_About.py", "hero_story", "l")
        with st.container(key="hero_meta"):
            show(
                '<div class="hero-meta">'
                f'<div>Date<b>{_e(edition.get("date") or TBA)}</b></div>'
                f'<div>Venue<b>{_e(edition.get("venue") or TBA)}</b></div>'
                f'<div>Theme<b>{_e(edition.get("theme") or TBA)}</b></div>'
                "</div>"
            )


def _about(site: dict, inst: dict) -> None:
    with st.container(key="home_about"):
        left, right = st.columns([5, 6], gap="large", vertical_alignment="center")
        with left:
            url = img_src(site.get("about_image", ""))
            if url:
                inner = (f'<div class="ds-ratio ds-ratio--4x3"><img src="{url}" alt="Campus">'
                         f'{sample_tag(site.get("about_image", ""))}</div>')
            else:
                logo = logo_src()
                logo_img = f'<img src="{logo}" alt="">' if logo else ""
                inner = (f'<div class="ds-ratio ds-ratio--4x3"><div class="logo-placeholder">'
                         f'{logo_img}<span>Campus photograph coming soon</span></div></div>')
            show(f'<div class="about-photo">{inner}</div>')
        with right:
            show(
                _head("About the platform", "Where Ideas Meet Possibilities", site.get("about_short", ""))
                + '<div class="fact-row">'
                f'<div>Hosted at<b>{_e(inst.get("short_name", "ICAR-NAARM"))}</b></div>'
                f'<div>City<b>Hyderabad</b></div>'
                f'<div>Academy since<b>{_e(inst.get("established", ""))}</b></div>'
                "</div>"
            )
            page_button("Discover Our Story", "pages/1_About.py", "about_story", "s")


def _event(site: dict, edition: dict) -> None:
    with st.container(key="home_event"):
        left, right = st.columns([7, 5], gap="large", vertical_alignment="center")
        with left:
            show(
                _head(f"Edition {edition.get('number', '01')} · {edition.get('year', '')}",
                      "Explore Our Latest Edition")
                + f'<p class="event-theme">{_e(edition.get("theme") or TBA)}</p>'
                + f'<p class="ds-body">{_e(edition.get("description") or "Edition details will be published soon.")}</p>'
                + '<div class="event-details">'
                f'<div><span>Date</span><b>{_e(edition.get("date") or TBA)}</b></div>'
                f'<div><span>Venue</span><b>{_e(edition.get("venue") or TBA)}</b></div>'
                "</div>"
            )
            with st.container(key="event_actions", horizontal=True, gap="small", vertical_alignment="center"):
                reg = edition.get("registration_url", "")
                if reg:
                    st.link_button("Register Now", reg, type="primary")
                else:
                    page_button("Get Notified", "pages/7_Contact.py", "event_notify", "p")
                page_button("Explore Event", "pages/2_Events.py", "event_explore", "s")
            if not edition.get("registration_url"):
                show('<p class="event-note">Registration opens soon. Leave your details to hear first.</p>')
        with right:
            show('<div class="event-cover">'
                 + _photo(edition.get("poster", ""), f"Edition {edition.get('number', '')} cover",
                          "3x4", "Edition cover coming soon")
                 + "</div>")


def _speakers(edition: dict) -> None:
    speakers = [s for s in edition.get("speakers", []) if s.get("name")]
    with st.container(key="home_speakers"):
        head_l, head_r = st.columns([3, 1], vertical_alignment="bottom")
        with head_l:
            show(_head("The voices", "Meet the Voices Behind the Ideas",
                       "Researchers, practitioners and storytellers with ideas worth spreading."))
        with head_r:
            with st.container(horizontal=True, horizontal_alignment="right"):
                page_button("All speakers", "pages/3_Speakers.py", "spk_all", "g")

        cols = st.columns(3, gap="medium")
        if speakers:
            for i, spk in enumerate(speakers[:3]):
                with cols[i]:
                    show(
                        '<div class="spk">'
                        + _photo(spk.get("image", ""), spk["name"], "4x3", "Photo coming soon", mono=True)
                        + f'<p class="spk-name">{_e(spk["name"])}</p>'
                        + f'<p class="spk-role">{_e(spk.get("designation", ""))}</p>'
                        + f'<p class="spk-intro">{_e(spk.get("bio", ""))}</p></div>'
                    )
                    page_button("View profile", "pages/3_Speakers.py", f"spk_{i}", "g")
        else:
            for i in range(3):
                with cols[i]:
                    show(
                        '<div class="spk"><div class="ds-ratio ds-ratio--4x3">'
                        '<div class="spk-silhouette" aria-hidden="true"></div>'
                        f'<span class="ds-tag ds-tag--accent spk-tba">Speaker {i + 1:02d}</span></div>'
                        f'<p class="spk-name">{TBA}</p>'
                        '<p class="spk-role">Edition 01 line-up</p>'
                        '<p class="spk-intro">Speakers are being curated. Profiles appear here once confirmed.</p></div>'
                    )
            page_button("Suggest a Speaker", "pages/7_Contact.py", "spk_suggest", "p", query_params={"form": "speaker"})


def _explore(explore: list[dict]) -> None:
    with st.container(key="home_explore"):
        show(_head("The TED ecosystem", "Explore Ideas",
                   "Keep the conversation going between editions."))
        cards = []
        for i, item in enumerate(explore[:4], start=1):
            cards.append(
                f'<a class="idea" href="{_e(item["url"])}" target="_blank" rel="noopener" '
                f'aria-label="{_e(item["title"])} (opens ted.com in a new tab)">'
                f'<span class="idea-num">{i:02d}</span>'
                f'<span class="idea-title">{_e(item["title"])}</span>'
                f'<span class="idea-text">{_e(item["desc"])}</span>'
                f'<span class="idea-go">Visit</span></a>'
            )
        show(f'<div class="ds-grid ds-grid--4">{"".join(cards)}</div>')


def _moments(gallery: list[dict]) -> None:
    by_cat = {g.get("category"): g for g in gallery}
    tiles = []
    for label, cat in MOMENT_SLOTS:
        item = by_cat.get(cat, {})
        url = img_src(item.get("image", ""))
        tag = sample_tag(item.get("image", "")).replace('class="sample-tag"', 'class="sample-tag top"')
        media = (f'<img src="{url}" alt="{_e(label)}" loading="lazy">{tag}' if url
                 else '<div class="tile-ph">Photos from Edition 01 will appear here</div>')
        tiles.append(f'<div class="tile">{media}<div class="tile-label"><span>{_e(cat)}</span>{_e(label)}</div></div>')
    with st.container(key="home_moments"):
        head_l, head_r = st.columns([3, 1], vertical_alignment="bottom")
        with head_l:
            show(_head("The community", "Moments That Inspire",
                       "The stage, the audience and everything in between."))
        with head_r:
            with st.container(horizontal=True, horizontal_alignment="right"):
                page_button("Open the gallery", "pages/5_Gallery.py", "moments_gallery", "g")
        show(f'<div class="mosaic">{"".join(tiles)}</div>')


def _involve() -> None:
    with st.container(key="home_involve"):
        show(_head("Join us", "Get Involved", "Three ways to be part of TEDx ICAR-NAARM."))
        cols = st.columns(3, gap="medium")
        for col, (num, title, text, cta, form) in zip(cols, INVOLVE):
            with col:
                with st.container(key=f"involve_{num}"):
                    show(f'<p class="inv-num">{num}</p><p class="inv-title">{_e(title)}</p>'
                         f'<p class="inv-text">{_e(text)}</p>')
                    page_button(cta, "pages/7_Contact.py", f"inv_{num}", "g", query_params={"form": form})


# ── Page ─────────────────────────────────────────────────────────────────────

def render() -> None:
    data = load_data()
    site, edition = data["site"], data["edition"]
    load_css("home.css")
    render_navbar("Home")
    with st.container(key="home_page"):
        _hero(site, edition)
        _about(site, data["institution"])
        _event(site, edition)
        _speakers(edition)
        _explore(data["explore"])
        _moments(data["gallery"])
        _involve()
    render_footer(data)
