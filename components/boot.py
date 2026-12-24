"""Page bootstrap: page config + the central design system. Called once per page."""
import os

import streamlit as st

from components.ui import load_design_system
from utils.assets import BASE, LOGO_PATH

_ICON = os.path.join(BASE, LOGO_PATH)


def boot(title: str) -> None:
    st.set_page_config(
        page_title=f"{title} | TEDx ICAR-NAARM",
        page_icon=_ICON if os.path.exists(_ICON) else "🔴",
        layout="wide",
        initial_sidebar_state="collapsed",
    )
    if not load_design_system():
        st.warning("Site styles could not load. Content is still available.")
