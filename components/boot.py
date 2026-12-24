"""Page bootstrap: config + CSS + sidebar logo."""
import streamlit as st

from components.styles import CSS
from components.ui import load_design_system
from utils.assets import logo_src


def boot(title: str) -> None:
    st.set_page_config(
        page_title=f"{title} | TEDx ICAR-NAARM",
        page_icon="🔴",
        layout="wide",
    )
    st.markdown(CSS, unsafe_allow_html=True)
    # Central design system loads last so its tokens and states win.
    if not load_design_system():
        st.warning("Site styles could not load. Content is still available.")
    # Sidebar: brand panel
    logo = logo_src()
    if logo:
        st.sidebar.markdown(
            f'<div style="text-align:center;padding:16px 10px 6px;">'
            f'<img src="{logo}" alt="ICAR-NAARM" '
            'style="width:72px;height:72px;border-radius:50%;background:#fff;'
            'padding:4px;box-shadow:0 2px 10px rgba(0,0,0,.3);">'
            "</div>",
            unsafe_allow_html=True,
        )
    st.sidebar.markdown(
        '<p style="text-align:center;font-family:\'Manrope\',sans-serif;'
        'font-weight:700;font-size:11px;letter-spacing:2px;text-transform:uppercase;'
        'color:rgba(255,255,255,.35);margin:4px 0 20px 0;">TEDx ICAR-NAARM</p>',
        unsafe_allow_html=True,
    )
