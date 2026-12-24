"""About page."""
import streamlit as st

from components.cards import section_header, divider, campus_card, map_embed
from components.footer import render_footer
from components.navbar import render_navbar
from utils.data_loader import load_data


def render() -> None:
    data = load_data()

    render_navbar("About")

    st.markdown(
        '<div class="tedx-hero" style="min-height:260px;padding:56px 52px;">'
        '<div class="hero-content">'
        '<div class="hero-eyebrow">OUR STORY</div>'
        '<h1 style="font-size:clamp(32px,4vw,52px);">From TED to TEDx<br><span>ICAR-NAARM</span></h1>'
        "</div></div>",
        unsafe_allow_html=True,
    )

    # About TED
    section_header("01", "About TED", "Ideas Worth Spreading, worldwide.")
    left, right = st.columns([2, 3])
    with left:
        st.markdown(
            '<div class="dark-band" style="padding:32px;">'
            '<h2 style="font-size:24px;">TED</h2>'
            '<p style="font-size:14px;">Technology, Entertainment, Design — and far beyond since 1984.</p>'
            "</div>",
            unsafe_allow_html=True,
        )
    with right:
        st.markdown(
            f'<p style="font-size:16px;line-height:1.75;color:#444;">{data.get("about_ted","")}</p>',
            unsafe_allow_html=True,
        )
        st.link_button("Official TED website →", "https://www.ted.com/about")

    divider()

    # About TEDx
    section_header("02", "About TEDx", "The spirit of TED, in every community.")
    left, right = st.columns([3, 2])
    with left:
        st.markdown(
            f'<p style="font-size:16px;line-height:1.75;color:#444;">{data.get("about_tedx","")}</p>',
            unsafe_allow_html=True,
        )
        st.link_button("Official TEDx website →", "https://www.ted.com/tedx")
    with right:
        st.markdown(
            '<div class="dark-band" style="padding:32px;">'
            '<h2 style="font-size:24px;">TEDx</h2>'
            '<p style="font-size:14px;">Independently organised events bringing TED ideas to local communities since 2009.</p>'
            "</div>",
            unsafe_allow_html=True,
        )

    divider()

    # About TEDx ICAR-NAARM
    section_header("03", "About TEDx ICAR-NAARM", "Rooted in research, driven by ideas.")
    st.markdown(
        f'<p style="font-size:16px;line-height:1.75;color:#444;max-width:720px;">'
        f'{data.get("about_local","")}</p>',
        unsafe_allow_html=True,
    )
    st.markdown("<br>", unsafe_allow_html=True)
    objectives = data.get("objectives", [])
    if objectives:
        cols = st.columns(2)
        for idx, obj in enumerate(objectives):
            with cols[idx % 2]:
                st.markdown(
                    f'<div class="tedx-card" style="margin-bottom:12px;">'
                    f'<div style="color:#E62B1E;font-size:20px;margin-bottom:8px;">✦</div>'
                    f'<p style="margin:0;">{obj}</p></div>',
                    unsafe_allow_html=True,
                )

    divider()

    # Host institution
    section_header("OUR HOME", "ICAR-NAARM", "The academy that hosts the platform.")
    campus_card(data.get("institution", {}))
    st.markdown("<br>", unsafe_allow_html=True)
    inst = data.get("institution", {})
    map_embed(inst.get("full_name", "ICAR-NAARM Hyderabad") + " Hyderabad")

    render_footer(data)
