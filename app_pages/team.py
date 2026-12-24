"""Our Team page."""
import streamlit as st

from components.cards import section_header, divider, team_card
from components.footer import render_footer
from components.navbar import render_navbar
from utils.data_loader import load_data


def render() -> None:
    data = load_data()

    render_navbar("Our Team")

    st.markdown(
        '<div class="tedx-hero" style="min-height:220px;padding:52px;">'
        '<div class="hero-content">'
        '<div class="hero-eyebrow">THE PEOPLE</div>'
        '<h1 style="font-size:clamp(28px,4vw,48px);">The People Behind the Platform</h1>'
        "</div></div>",
        unsafe_allow_html=True,
    )

    team = data.get("team", [])
    if not team:
        st.info("Team profiles will be published here.")
        render_footer(data)
        return

    for group in team:
        section_header("", group.get("group","Team"), "")
        members = group.get("members", [])
        if members:
            cols = st.columns(min(len(members), 4))
            for col, member in zip(cols, members):
                with col:
                    team_card(member)
        divider()

    render_footer(data)
