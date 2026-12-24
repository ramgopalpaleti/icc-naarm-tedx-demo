"""About page: TED -> TEDx -> TEDx ICAR-NAARM."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st

from tedx_common import boot, hero, section_title, campus_card, footer, load_data

boot("About")
data = load_data()

hero("ABOUT", "From TED to TEDx ICAR-NAARM", "The idea, the movement, and the local platform.")

section_title("About TED")
st.markdown(data["about_ted"])
st.link_button("Official reference: ted.com/about", "https://www.ted.com/about")

section_title("About TEDx")
st.markdown(data["about_tedx"])
st.link_button("Official reference: ted.com/tedx", "https://www.ted.com/tedx")

section_title("About TEDx ICAR-NAARM")
st.markdown(data["about_local"])

st.markdown("**Our objectives**")
for obj in data["objectives"]:
    st.markdown(f"- {obj}")

section_title("Rooted at ICAR-NAARM")
campus_card(data["institution"])

footer(data)
