"""Reusable card, tile, stat and layout components."""
import streamlit as st

from components.styles import RED, BLACK, BODY_TEXT, WHITE
from utils.assets import img_src

# Map display name -> pages/X.py path (relative to tedx_site root)
_PAGE_MAP: dict[str, str] = {
    "/":            "app.py",
    "/About":       "pages/1_About.py",
    "/Events":      "pages/2_Events.py",
    "/Speakers":    "pages/3_Speakers.py",
    "/Our_Team":    "pages/4_Our_Team.py",
    "/Gallery":     "pages/5_Gallery.py",
    "/Explore_TED": "pages/6_Explore_TED.py",
    "/Contact":     "pages/7_Contact.py",
}


def nav_button(label: str, page: str, key: str | None = None, primary: bool = False) -> None:
    """Render a button that navigates within the same Streamlit app (same tab)."""
    page_file = _PAGE_MAP.get(page, page)
    if primary:
        st.markdown(
            f"""<style>
            div[data-testid="stButton"] > button[kind="primary"] {{
              background:#E62B1E !important; border:none !important; border-radius:999px !important;
              color:#fff !important; font-weight:700 !important; padding:10px 24px !important;
            }}
            </style>""",
            unsafe_allow_html=True,
        )
    if st.button(label, key=key, type="primary" if primary else "secondary",
                 use_container_width=False):
        try:
            st.switch_page(page_file)
        except Exception:
            pass  # AppTest / standalone: no-op is safe


def section_header(label: str, title: str, sub: str = "") -> None:
    st.markdown(f'<p class="tedx-section-label">{label}</p>', unsafe_allow_html=True)
    st.markdown(f'<h2 class="tedx-section-title">{title}</h2>', unsafe_allow_html=True)
    if sub:
        st.markdown(f'<p class="tedx-section-sub">{sub}</p>', unsafe_allow_html=True)


def divider() -> None:
    st.markdown('<hr class="tedx-divider">', unsafe_allow_html=True)


def stat_row(items: list[tuple[str, str]]) -> None:
    chips = "".join(
        f'<div class="tedx-stat"><b>{v}</b><span>{k}</span></div>'
        for k, v in items
    )
    st.markdown(f'<div class="tedx-stats">{chips}</div>', unsafe_allow_html=True)


def ticker(words: list[str]) -> None:
    run = " &nbsp;•&nbsp; ".join(list(words) * 2)
    st.markdown(
        f'<div class="tedx-ticker"><div class="track">{run}</div></div>',
        unsafe_allow_html=True,
    )


def generic_card(icon: str, title: str, body: str, link: str = "", link_label: str = "Learn more") -> None:
    link_html = (
        f'<a class="card-link" href="{link}" target="_blank">{link_label} →</a>'
        if link else ""
    )
    st.markdown(
        f'<div class="tedx-card">'
        f'<div class="card-icon">{icon}</div>'
        f"<h3>{title}</h3><p>{body}</p>"
        f"{link_html}"
        f"</div>",
        unsafe_allow_html=True,
    )


def speaker_card(spk: dict) -> None:
    src = img_src(spk.get("image", ""))
    initials = "".join(w[0] for w in spk.get("name", "?").split()[:2]).upper() or "?"
    if src:
        media = f'<img class="sp-avatar" src="{src}" alt="{spk.get("name","")}">'
    else:
        media = f'<div class="sp-fallback">{initials}</div>'
    talk_link = ""
    if spk.get("talk_url"):
        talk_link = f'<a class="card-link" href="{spk["talk_url"]}" target="_blank">Watch the talk →</a>'
    topic_line = f'<div class="sp-topic">💡 {spk["topic"]}</div>' if spk.get("topic") else ""
    st.markdown(
        f'<div class="speaker-card">{media}'
        f'<div class="sp-body">'
        f'<p class="sp-name">{spk.get("name","")}</p>'
        f'<p class="sp-role">{spk.get("designation","")}</p>'
        f'<p class="sp-bio">{spk.get("bio","")}</p>'
        f'{topic_line}{talk_link}'
        f"</div></div>",
        unsafe_allow_html=True,
    )


def team_card(member: dict) -> None:
    src = img_src(member.get("image", ""))
    initials = "".join(w[0] for w in member.get("name", "?").split()[:2]).upper() or "?"
    if src:
        media = f'<img class="sp-avatar" src="{src}" alt="{member.get("name","")}">'
    else:
        media = f'<div class="sp-fallback">{initials}</div>'
    st.markdown(
        f'<div class="speaker-card">{media}'
        f'<div class="sp-body">'
        f'<p class="sp-name">{member.get("name","")}</p>'
        f'<p class="sp-role">{member.get("role","")}</p>'
        f'<p class="sp-bio">{member.get("intro","")}</p>'
        f"</div></div>",
        unsafe_allow_html=True,
    )


def gallery_tile(item: dict) -> None:
    src = img_src(item.get("image", ""))
    if src:
        st.markdown(
            f'<div class="gallery-tile">'
            f'<img src="{src}" alt="{item.get("title","")}">'
            f'<div class="gt-label">{item.get("title","")} <span style="opacity:.6">— {item.get("category","")}</span></div>'
            f"</div>",
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f'<div class="gallery-ph">'
            f'<span style="font-size:28px">🖼</span>'
            f'<span>{item.get("title","Photo")}</span>'
            f'<span style="font-size:11px;opacity:.6">{item.get("category","")}</span>'
            f"</div>",
            unsafe_allow_html=True,
        )


def explore_card(item: dict, icon: str = "🔴") -> None:
    st.markdown(
        f'<div class="explore-card">'
        f'<div class="ec-top">{icon}</div>'
        f'<div class="ec-body">'
        f'<h3>{item["title"]}</h3>'
        f'<p>{item["desc"]}</p>'
        f'<a href="{item["url"]}" target="_blank">Explore →</a>'
        f"</div></div>",
        unsafe_allow_html=True,
    )


def poster_frame(image: str = "", caption: str = "Event poster") -> None:
    src = img_src(image)
    if src:
        inner = f'<img src="{src}" alt="{caption}" style="width:100%;display:block;">'
    else:
        inner = (
            '<div class="poster-ph">'
            '<span style="font-size:40px">🎪</span>'
            '<span>Edition poster</span>'
            '<code style="font-size:11px">assets/images/events/edition01.jpg</code>'
            '</div>'
        )
    st.markdown(f'<div class="poster-frame">{inner}</div>', unsafe_allow_html=True)


def campus_card(inst: dict) -> None:
    from utils.assets import logo_src as get_logo
    logo = get_logo()
    if logo:
        crest = (
            f'<img src="{logo}" alt="ICAR-NAARM logo">'
        )
    else:
        crest = '<div class="cc-fallback">ICAR<br>NAARM</div>'
    st.markdown(
        f'<div class="campus-card">'
        f"{crest}"
        f'<div>'
        f'<h3>{inst.get("full_name","")}</h3>'
        f'<p>{inst.get("blurb","")}</p>'
        f'<div class="cc-meta">'
        f'<span>📍 <b>{inst.get("city","")}</b></span>'
        f'<span>🏛 Since <b>{inst.get("established","")}</b></span>'
        f'<span><a href="{inst.get("url","#")}" target="_blank" style="color:#E62B1E;">Visit website →</a></span>'
        f"</div></div></div>",
        unsafe_allow_html=True,
    )


def map_embed(query: str, height: int = 300) -> None:
    q = query.replace(" ", "+")
    st.markdown(
        f'<div class="map-embed"><iframe '
        f'src="https://maps.google.com/maps?q={q}&output=embed" '
        f'height="{height}" loading="lazy" title="Venue map"></iframe></div>',
        unsafe_allow_html=True,
    )


def timeline(rows: list[dict]) -> None:
    items = "".join(
        f'<li><span class="tl-time">{r.get("time","")}</span>'
        f'<span class="tl-item">{r.get("item","")}</span></li>'
        for r in rows
    )
    st.markdown(f'<ul class="tedx-timeline">{items}</ul>', unsafe_allow_html=True)


def event_banner(edition: dict) -> None:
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
