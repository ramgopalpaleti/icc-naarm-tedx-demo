"""Explore TED page."""
import streamlit as st

from components.cards import section_header, divider, explore_card
from components.footer import render_footer
from components.navbar import render_navbar
from utils.data_loader import load_data

ICONS = ["🎤", "📚", "🎙", "📧", "🌍", "🌐", "👥", "📍"]


def render() -> None:
    data = load_data()
    explore = data.get("explore", [])

    render_navbar("Explore TED")

    st.markdown(
        '<div class="tedx-hero" style="min-height:220px;padding:52px;">'
        '<div class="hero-content">'
        '<div class="hero-eyebrow">DISCOVERY HUB</div>'
        '<h1 style="font-size:clamp(28px,4vw,48px);">Explore the TED Ecosystem</h1>'
        '<p>Ideas worth spreading, far beyond the stage.</p>'
        "</div></div>",
        unsafe_allow_html=True,
    )

    section_header("THE RESOURCES", "Eight ways to explore TED",
                   "Each resource opens a different dimension of the TED world.")
    cols = st.columns(2)
    for idx, (item, icon) in enumerate(zip(explore, ICONS)):
        with cols[idx % 2]:
            explore_card(item, icon)
            st.markdown("<br>", unsafe_allow_html=True)

    divider()
    st.markdown(
        '<div class="dark-band">'
        "<h2>Ideas don't stop between editions.</h2>"
        "<p>Use these resources to keep exploring, learning and sharing year-round.</p>"
        "</div>",
        unsafe_allow_html=True,
    )

    render_footer(data)
