"""Sticky top nav bar rendered as HTML."""
import streamlit as st

from components.styles import RED, WHITE, BLACK
from utils.assets import logo_src

_PAGES = [
    ("Home", "/"),
    ("About", "/About"),
    ("Events", "/Events"),
    ("Speakers", "/Speakers"),
    ("Our Team", "/Our_Team"),
    ("Gallery", "/Gallery"),
    ("Explore TED", "/Explore_TED"),
    ("Contact", "/Contact"),
]


def render_navbar(active: str = "Home") -> None:
    logo = logo_src()
    logo_img = (
        f'<img src="{logo}" alt="ICAR-NAARM logo">'
        if logo
        else '<span style="color:#E62B1E;font-size:22px;">&#x25CF;</span>'
    )
    links = ""
    for name, href in _PAGES:
        cls = "nav-cta" if name == "Contact" else ("active" if name == active else "")
        links += f'<li><a href="{href}" class="{cls}">{name}</a></li>'

    st.markdown(
        f"""
        <nav class="tedx-nav">
          <div class="nav-logo">{logo_img} TEDx ICAR-NAARM</div>
          <ul class="nav-links">{links}</ul>
        </nav>
        """,
        unsafe_allow_html=True,
    )
